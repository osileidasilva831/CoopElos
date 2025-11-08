from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from cooperativa.models import Cooperado, AtividadeProfissional, Documentacao
from django.utils.text import slugify
from django.utils.timezone import make_aware

try:
    import pandas as pd
except Exception:
    pd = None

try:
    import phonenumbers
except Exception:
    phonenumbers = None


class Command(BaseCommand):
    help = 'Importa/atualiza cooperados a partir de uma planilha Excel. Chame: manage.py import_cooperados_excel <caminho_do_arquivo.xlsx>'

    def add_arguments(self, parser):
        parser.add_argument('path', type=str, help='Caminho para o arquivo .xlsx a importar')
        parser.add_argument('--sheet', type=str, default=None, help='Nome da aba (opcional)')
        parser.add_argument('--dry-run', action='store_true', help='Não salva nada, apenas mostra o que seria feito')

    def handle(self, *args, **options):
        path = options['path']
        sheet = options.get('sheet')
        dry_run = options.get('dry_run', False)

        if pd is None:
            raise CommandError('pandas não está instalado. Instale com: pip install pandas openpyxl')

        try:
            if sheet:
                df = pd.read_excel(path, sheet_name=sheet)
            else:
                df = pd.read_excel(path)
        except Exception as e:
            raise CommandError(f'Erro abrindo o arquivo Excel: {e}')

        # Normalizar colnames: lower stripped
        df.columns = [str(c).strip().lower() for c in df.columns]

        # Resolver nomes de coluna comuns na planilha (várias variantes esperadas)
        def find_col(candidates):
            for cand in candidates:
                for hdr in df.columns:
                    if cand in hdr:
                        return hdr
            return None

        col_map = {
            'cpf': find_col(['cpf cooperado', 'cpf cooperado', 'cpf conjuge', 'cpf']),
            'nome_completo': find_col(['nome do cooperado', 'nome cooperado', 'nome']),
            'email': find_col(['e-mail cooperado', 'email cooperado', 'e-mail', 'email']),
            'nacionalidade': find_col(['nacionalidade']),
            'celular': find_col(['celular cooperado', 'celular cooperado', 'celular']),
            'celular_indicador': find_col(['celular indicador', 'celular_indicador', 'celular indicador', 'celular']),
            'tel_residencial': find_col(['telefone residencial', 'telefone_residencial', 'telefone residencial', 'telefone']),
            'atividades': find_col(['atividades profissionais', 'atividades', 'ATIVIDADES PROFISSIONAIS']),
            'documentacao': find_col(['documentacao']),
            # common personal fields
            'nome_mae': find_col(['nome da mãe', 'nome_mae', 'nome da mae', 'nome mãe']),
            'nome_pai': find_col(['nome do pai', 'nome_pai', 'nome do pai']),
            'endereco': find_col(['endereço', 'endereco', 'endereço:','endereco:','endereço ']),
            'bairro': find_col(['bairro']),
            'cep': find_col(['cep']),
            'cidade': find_col(['cidade']),
            'estado': find_col(['estado','estado:']),
            'rg': find_col(['rg', 'registro geral']),
            'data_nascimento': find_col(['nascimento', 'data de nascimento', 'data_nascimento', 'nascimento:']),
            'data_admissao': find_col(['data de admissão', 'data de admissao', 'data_admissao']),
            'nome_conjuge': find_col(['nome do conjuge', 'nome do conjuge', 'nome do cônjuge']),
            'cpf_conjuge': find_col(['cpf conjuge', 'cpf conjuge', 'cpf do conjuge']),
            'nome_indicador': find_col(['nome do indicador', 'nome indicador']),
            'empresa': find_col(['empresa', 'empresa/trabalho', 'empresa/trabalho']),
            'cargo': find_col(['cargo', 'cargo pretendido', 'cargo pretendido', 'cargo contratado']),
            'ctps_serie': find_col(['ctps/serie','ctps/série','ctps serie']),
            'nis_pis': find_col(['nis/pis','nis pis']),
            'matricula': find_col(['matrícula','matricula']),
        }

        # Se não encontramos o CPF, aborta — CPF é chave primária necessária
        if not col_map.get('cpf'):
            raise CommandError('Não foi possível localizar uma coluna de CPF na planilha. Cabeçalhos encontrados: %s' % ', '.join(list(df.columns)))

        # Colunas esperadas (assunções): nome_completo, cpf, email, nacionalidade,
        # celular, celular_indicador, tel_residencial, atividades, documentacao
        created = 0
        updated = 0
        skipped = 0

        for idx, row in df.iterrows():
            cpf = (row.get(col_map.get('cpf')) or '')
            try:
                cpf = str(cpf).strip()
            except Exception:
                cpf = ''
            if not cpf:
                self.stdout.write(self.style.WARNING(f'Linha {idx+1}: CPF vazio — pulando'))
                skipped += 1
                continue

            # Build defaults mapping for Cooperado fields we commonly expect
            defaults = {}
            field_candidates = {
                'nome_completo': col_map.get('nome_completo'),
                'email': col_map.get('email'),
                'nacionalidade': col_map.get('nacionalidade'),
                'nome_mae': col_map.get('nome_mae'),
                'nome_pai': col_map.get('nome_pai'),
                'endereco': col_map.get('endereco'),
                'bairro': col_map.get('bairro'),
                'cep': col_map.get('cep'),
                'cidade': col_map.get('cidade'),
                'estado': col_map.get('estado'),
                'rg': col_map.get('rg'),
                'data_nascimento': col_map.get('data_nascimento'),
                'data_admissao': col_map.get('data_admissao'),
                'nome_conjuge': col_map.get('nome_conjuge'),
                'cpf_conjuge': col_map.get('cpf_conjuge'),
                'nome_indicador': col_map.get('nome_indicador'),
                'empresa': col_map.get('empresa'),
                'cargo': col_map.get('cargo'),
                'ctps_serie': col_map.get('ctps_serie'),
                'nis_pis': col_map.get('nis_pis'),
                'matricula': col_map.get('matricula'),
            }
            for field_key, colname in field_candidates.items():
                if not colname:
                    continue
                val = row.get(colname)
                if pd.isna(val):
                    continue
                # dates handled specially
                if field_key in ('data_nascimento', 'data_admissao'):
                    try:
                        naive_dt = pd.to_datetime(val)
                        defaults[field_key] = make_aware(naive_dt)
                    except Exception:
                        # keep as string fallback
                        defaults[field_key] = str(val).strip()
                else:
                    defaults[field_key] = str(val).strip()

            # Handle phones separately (need normalization)
            for phone_field in ('celular', 'celular_indicador', 'tel_residencial'):
                colname = col_map.get(phone_field)
                raw = row.get(colname) if colname else None
                if pd.notna(raw) and str(raw).strip():
                    parsed = self._parse_phone(str(raw).strip())
                    if parsed is not None:
                        defaults[phone_field] = parsed
                    else:
                        # store raw as fallback
                        defaults[phone_field] = str(raw).strip()

            # Use transaction for each row to avoid partial saves
            try:
                with transaction.atomic():
                    obj, created_flag = Cooperado.objects.update_or_create(
                        cpf=cpf,
                        defaults=defaults,
                    )

                    # Process atividades (expecting comma-separated codes or names)
                    atividades_cell = row.get(col_map.get('atividades')) if col_map.get('atividades') else None
                    if pd.notna(atividades_cell) and str(atividades_cell).strip():
                        codes = [c.strip() for c in str(atividades_cell).split(',') if c.strip()]
                        # Resolve and add
                        atividade_objs = []
                        for code in codes:
                            # Normalize code to reduce duplicates: slugify, lowercase, truncate
                            normalized_code = slugify(code)[:30]
                            # Try to get by codigo (case-insensitive), then by nome
                            a, created_a = AtividadeProfissional.objects.get_or_create(
                                codigo__iexact=normalized_code,
                                defaults={'codigo': normalized_code, 'nome': code}
                            )
                            # get_or_create with lookup on codigo__iexact isn't supported directly; fallback logic
                            if a is None:
                                # try explicit lookups
                                a = AtividadeProfissional.objects.filter(codigo__iexact=normalized_code).first()
                                if not a:
                                    a = AtividadeProfissional.objects.filter(nome__iexact=code).first()
                                if not a:
                                    a = AtividadeProfissional.objects.create(codigo=normalized_code, nome=code)
                            atividade_objs.append(a)
                        obj.atividades.set(atividade_objs)

                    # Process documentacao (expecting comma-separated tipos)
                    # documentacao: try generic column first; also inspect specific doc columns
                    doc_cell = row.get(col_map.get('documentacao')) if col_map.get('documentacao') else None
                    doc_objs = []
                    if pd.notna(doc_cell) and str(doc_cell).strip():
                        tipos = [t.strip() for t in str(doc_cell).split(',') if t.strip()]
                        for tipo in tipos:
                            d = Documentacao.objects.filter(tipo__iexact=tipo).first()
                            if not d:
                                d = Documentacao.objects.create(tipo=tipo)
                            doc_objs.append(d)

                    # Also check for well-known individual document columns indicating presence; set boolean flags accordingly
                    doc_column_candidates = {
                        'atestados técnicos, certificados de cursos, palestras, etc. (cópias em um único arquivo pdf)': 'has_atestados',
                        'carteira de registro no conselho profissional (cópia vice-verso em arquivo pdf)': 'has_carteira_conselho',
                        'currículo profissional adaptado ao padrão engecoop (cópia em arquivo pdf)': 'has_curriculo',
                        'descrição sucinta de sua(s) especialidade(s), associando às atividades acima (arquivo pdf)': 'has_descricao_especialidades',
                        'imagens': 'has_imagens',
                    }
                    for cand, flag_field in doc_column_candidates.items():
                        # match header keys case-insensitive & stripped
                        matched = None
                        for hdr in df.columns:
                            if cand.lower() in hdr.lower():
                                matched = hdr
                                break
                        if matched:
                            val = row.get(matched)
                            if pd.notna(val) and str(val).strip().lower() in ('sim', 's', 'yes', 'y', '1', 'true'):
                                # set boolean flag on object later
                                try:
                                    setattr(obj, flag_field, True)
                                except Exception:
                                    pass
                                # Also create a Documentacao record for traceability
                                d = Documentacao.objects.filter(tipo__iexact=cand).first()
                                if not d:
                                    d = Documentacao.objects.create(tipo=cand)
                                doc_objs.append(d)

                    if doc_objs:
                        obj.documentacao.set(doc_objs)

                    # Map other fields from spreadsheet to model if available
                    # external id
                    ext_col = None
                    for hdr in df.columns:
                        if 'unique id' in hdr.lower() or 'uniqueid' in hdr.lower() or 'unique id' == hdr.lower().strip():
                            ext_col = hdr
                            break
                    if ext_col:
                        val = row.get(ext_col)
                        if pd.notna(val):
                            obj.external_id = str(val).strip()

                    # cargos
                    if col_map.get('cargo_contratado') and pd.notna(row.get(col_map.get('cargo_contratado'))):
                        obj.cargo_contratado = str(row.get(col_map.get('cargo_contratado'))).strip()
                    else:
                        # try common headers
                        for hdr in df.columns:
                            if 'cargo contratado' in hdr.lower():
                                v = row.get(hdr)
                                if pd.notna(v):
                                    obj.cargo_contratado = str(v).strip()
                                    break
                    if col_map.get('cargo_pretendido') and pd.notna(row.get(col_map.get('cargo_pretendido'))):
                        obj.cargo_pretendido = str(row.get(col_map.get('cargo_pretendido'))).strip()
                    else:
                        for hdr in df.columns:
                            if 'cargo pretend' in hdr.lower() or 'cargo pretendido' in hdr.lower():
                                v = row.get(hdr)
                                if pd.notna(v):
                                    obj.cargo_pretendido = str(v).strip()
                                    break

                    # valor integralizado
                    for hdr in df.columns:
                        if 'valor integralizado' in hdr.lower():
                            v = row.get(hdr)
                            if pd.notna(v):
                                obj.valor_integralizado = str(v).strip()
                            break

                    # created/modified/usuario
                    for hdr in df.columns:
                        lh = hdr.lower()
                        if 'criad' in lh or 'created' in lh:
                            v = row.get(hdr)
                            if pd.notna(v):
                                try:
                                    naive_dt = pd.to_datetime(v)
                                    obj.criado_em_import = make_aware(naive_dt)
                                except Exception:
                                    pass
                        if 'modific' in lh or 'modified' in lh:
                            v = row.get(hdr)
                            if pd.notna(v):
                                try:
                                    naive_dt = pd.to_datetime(v)
                                    obj.modificado_em_import = make_aware(naive_dt)
                                except Exception:
                                    pass
                        if 'usuario' in lh or 'user' in lh:
                            v = row.get(hdr)
                            if pd.notna(v):
                                obj.usuario_import = str(v).strip()

                    # Save object (it may already be new or updated)
                    obj.save()

                    if dry_run:
                        # rollback via exception to prevent commit
                        raise RuntimeError('dry-run: rollback')

            except RuntimeError as re:
                if str(re) == 'dry-run: rollback':
                    # dry-run expected rollback; count as updated/created for summary
                    if created_flag:
                        created += 1
                    else:
                        updated += 1
                    continue
                else:
                    self.stderr.write(f'Linha {idx+1}: erro durante salvar — {re}')
                    skipped += 1
                    continue
            except Exception as e:
                self.stderr.write(f'Linha {idx+1}: erro não esperado — {e}')
                skipped += 1
                continue

            if created_flag:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(f'Importação finalizada — criados: {created}, atualizados: {updated}, pulados: {skipped}'))

    def _parse_phone(self, raw):
        """Tentativa de normalizar número de telefone para E.164 usando phonenumbers.

        Se phonenumbers não estiver disponível, retorna raw.
        Em caso de falha de parsing, retorna None para usar fallback raw.
        """
        if not raw:
            return None
        if phonenumbers is None:
            return raw

        try:
            # Tenta interpretar como número BR por padrão
            pn = phonenumbers.parse(raw, 'BR')
            if phonenumbers.is_valid_number(pn):
                return phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.E164)
            else:
                return None
        except phonenumbers.NumberParseException:
            # tenta sem região
            try:
                pn = phonenumbers.parse(raw, None)
                if phonenumbers.is_valid_number(pn):
                    return phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.E164)
            except Exception:
                return None
        except Exception:
            return None
