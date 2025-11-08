from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from cooperativa.models import Cooperado, AtividadeProfissional, Documentacao

import datetime
import openpyxl


FIELD_MAP = {
    # basic direct mappings: lowercase header -> model field name
    'cpf': 'cpf',
    'nome': 'nome_completo',
    'nome_completo': 'nome_completo',
    'rg': 'rg',
    'data_nascimento': 'data_nascimento',
    'data de nascimento': 'data_nascimento',
    'email': 'email',
    'celular': 'celular',
    'telefone': 'tel_residencial',
    'tel_residencial': 'tel_residencial',
    'estado civil': 'estado_civil',
    'naturalidade': 'naturalidade',
    'nacionalidade': 'nacionalidade',
    'sexo': 'sexo',
    'escolaridade': 'escolaridade',
    'nome_pai': 'nome_pai',
    'nome do pai': 'nome_pai',
    'nome_mae': 'nome_mãe',
    'nome da mãe': 'nome_mãe',
    'nome_conjuge': 'nome_conjuge',
    'nome do cônjuge': 'nome_conjuge',
    'cpf_conjuge': 'cpf_conjuge',
    'endereco': 'endereço',
    'endereço': 'endereço',
    'bairro': 'bairro',
    'complemento': 'complemento',
    'cep': 'cep',
    'cidade': 'cidade',
    'estado': 'estado',
    'banco': 'banco',
    'agencia': 'agencia',
    'conta': 'conta',
    'empresa': 'empresa',
    'cargo': 'cargo',
    'data_admissao': 'data_admissao',
    'salario': 'salario',
    'nome_indicador': 'nome_indicador',
    'celular_indicador': 'celular_indicador',
    'email_indicador': 'email_indicador',
    # variações detectadas na sua planilha
    'cpf cooperado': 'cpf',
    'nome do cooperado': 'nome_completo',
    'e-mail cooperado': 'email',
    'celular cooperado': 'celular',
    'telefone residencial': 'tel_residencial',
    'nascimento': 'data_nascimento',
    'data de admissão': 'data_admissao',
    'data de cadastro': None,  # ignorar / metadata
    'nome do conjuge': 'nome_conjuge',
    'cpf conjuge': 'cpf_conjuge',
    'nome da mãe': 'nome_mãe',
    'nome do pai': 'nome_pai',
    'conta corrente': 'conta',
    'cargo pretendido': 'cargo',
    'cargo contratado': None,  # preferir cargo pretendido quando presente
    'ctps/série': 'ctps_serie',
    'nis/pis': 'nis_pis',
    'matrícula': 'matricula',
    'local de cadastro': 'local_de_cadastro',
    'capital social': 'capital_social',
    'e-mail gestor': 'email_gestor',
    'parcela': 'parcela',
    'pix': 'pix',
    'parcelas': 'parcelas',
}


def parse_date(value):
    if value is None:
        return None
    if isinstance(value, datetime.date):
        return value
    s = str(value).strip()
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except Exception:
            continue
    return None


class Command(BaseCommand):
    help = 'Importa/atualiza cooperados a partir de uma planilha Excel (.xlsx) baseada no CPF como chave única.'

    def add_arguments(self, parser):
        parser.add_argument('file', type=str, help='Caminho para o arquivo .xlsx')
        parser.add_argument('--sheet', type=str, default=None, help='Nome da planilha (padrão: primeira)')
        parser.add_argument('--dry-run', action='store_true', help='Não grava no banco; só mostra o que seria feito')

    def handle(self, *args, **options):
        path = options['file']
        sheet = options.get('sheet')
        dry = options.get('dry_run')

        try:
            wb = openpyxl.load_workbook(path, data_only=True)
        except Exception as e:
            raise CommandError(f'Erro ao abrir o arquivo Excel: {e}')

        ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]

        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            self.stdout.write(self.style.WARNING('Planilha vazia'))
            return

        headers = [str(h).strip().lower() if h is not None else '' for h in rows[0]]
        self.stdout.write(self.style.NOTICE(f'Colunas detectadas: {headers}'))

        updated = 0
        created = 0
        skipped = 0

        for idx, row in enumerate(rows[1:], start=2):
            data = {headers[i]: row[i] for i in range(len(headers))}
            # tentar localizar coluna do CPF usando o mapeamento (mais robusto que checar somente 'cpf')
            cpf_raw = ''
            for hk, hv in data.items():
                if hk in FIELD_MAP and FIELD_MAP[hk] == 'cpf' and hv:
                    cpf_raw = hv
                    break
            # fallbacks comuns
            if not cpf_raw:
                cpf_raw = data.get('cpf') or data.get('cpf:') or ''
            cpf = str(cpf_raw).strip()
            if not cpf:
                self.stdout.write(self.style.WARNING(f'Linha {idx}: sem CPF — pula'))
                skipped += 1
                continue

            # Prepare kwargs
            kwargs = {}
            for h, v in data.items():
                if not h:
                    continue
                if h not in FIELD_MAP:
                    # header not mapped — skip (ask case-by-case per your instruction)
                    continue
                mapped = FIELD_MAP[h]
                # explicit None means: ignore this header
                if mapped is None:
                    continue
                # normalize common empty markers
                empty_markers = ('', '-', '—', 'NA', 'N/A', 'n/a', None)
                # parse dates
                if mapped in ('data_nascimento', 'data_admissao'):
                    v = parse_date(v)
                else:
                    # normalize strings
                    if isinstance(v, str):
                        s = v.strip()
                    else:
                        s = v

                    if s in empty_markers:
                        # treat numeric fields differently
                        if mapped in ('capital_social', 'salario'):
                            v = None
                        else:
                            # for textual fields avoid None to prevent NOT NULL DB errors
                            v = ''
                    else:
                        # attempt to normalize numeric formats for decimal fields
                        if mapped in ('capital_social', 'salario'):
                            sval = str(s)
                            # handle Brazilian formats like '1.234,56' -> '1234.56'
                            sval = sval.replace('\u00A0', '').replace(' ', '')
                            sval = sval.replace('.', '').replace(',', '.')
                            try:
                                from decimal import Decimal
                                v = Decimal(sval)
                            except Exception:
                                # fallback: keep raw string and let model validation handle it
                                v = None
                        else:
                            v = s
                kwargs[mapped] = v

            try:
                if dry:
                    # simulate: try to infer existence but do not write anything
                    try:
                        exists = Cooperado.objects.filter(cpf=cpf).exists()
                    except Exception:
                        exists = None
                    if exists is True:
                        action = 'ATUALIZADO (simulado)'
                    elif exists is False:
                        action = 'CRIADO (simulado)'
                    else:
                        action = 'CRIADO/ATUALIZADO (simulado)'

                    # show which kwargs would be applied and M2M/documentacao that would be associated
                    self.stdout.write(f'Linha {idx}: CPF {cpf} -> {action} | campos: {list(kwargs.keys())}')
                    # show activities/doc preview
                    atividades_val = data.get('atividades profissionais') or data.get('atividades') or data.get('outras atividades profissionais')
                    if atividades_val:
                        vals = [s.strip() for s in str(atividades_val).split(';') if s.strip()]
                        self.stdout.write(f'  - atividades detectadas (simulado): {vals}')
                    if data.get('atestados técnicos'):
                        self.stdout.write('  - atestados técnicos: marcado (simulado)')
                    if data.get('carteira de registro'):
                        self.stdout.write('  - carteira de registro: marcado (simulado)')
                    if data.get('currículo'):
                        self.stdout.write('  - currículo: marcado (simulado)')
                    # continue to next row without saving
                    continue

                with transaction.atomic():
                    obj, created_flag = Cooperado.objects.update_or_create(
                        cpf=cpf,
                        defaults=kwargs
                    )
                    if created_flag:
                        created += 1
                        action = 'CRIADO'
                    else:
                        updated += 1
                        action = 'ATUALIZADO'

                    # Associate M2M activities if present in the row
                    atividades_val = data.get('atividades profissionais') or data.get('atividades') or data.get('outras atividades profissionais')
                    if atividades_val:
                        vals = [s.strip() for s in str(atividades_val).split(';') if s.strip()]
                        for nome in vals:
                            atv, _ = AtividadeProfissional.objects.get_or_create(nome=nome, defaults={'codigo': nome[:30]})
                            obj.atividades.add(atv)

                    # Documentacao fields (checkboxes / lists)
                    # If the cell is present and non-empty we add a corresponding Documentacao entry
                    def _add_doc(tipo_key):
                        d, _ = Documentacao.objects.get_or_create(tipo=tipo_key)
                        obj.documentacao.add(d)

                    if data.get('atestados técnicos'):
                        _add_doc('CERTIFICADOS')
                    if data.get('carteira de registro'):
                        _add_doc('CARTEIRA_CONSELHO')
                    if data.get('currículo'):
                        _add_doc('CURRICULO')

                    self.stdout.write(f'Linha {idx}: CPF {cpf} -> {action}')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Linha {idx}: erro ao salvar CPF {cpf}: {e}'))
                skipped += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Linha {idx}: erro ao salvar CPF {cpf}: {e}'))
                skipped += 1

        self.stdout.write(self.style.SUCCESS(f'Import concluído. Criados: {created}, Atualizados: {updated}, Pulados: {skipped}'))
