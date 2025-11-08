import os
import sys
import django
import pandas as pd
from decimal import Decimal
from django.utils.timezone import make_aware
from django.utils.text import slugify
import phonenumbers
import datetime

PATH = r"c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx"

# configure django environment (when running as standalone script)
# make sure project root is on sys.path so Django app packages are importable
proj_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
django.setup()

# now that Django is configured and project root is in sys.path, import models
from cooperativa.models import Cooperado, AtividadeProfissional, Documentacao

# Heurística de mapeamento: lista de substrings a buscar nas colunas (lowercased)
FIELD_CANDIDATES = {
    'nome_completo': ['nome do cooperado', 'nome cooperado', 'nome completo', 'nome'],
    'nome_mãe': ['nome mãe', 'nome da mãe', 'nome mae', 'nome_mae'],
    'nome_pai': ['nome pai', 'nome do pai', 'nome_pai'],
    'endereço': ['endereço', 'endereco', 'logradouro', 'rua'],
    'bairro': ['bairro'],
    'cep': ['cep', 'código postal', 'codigo postal'],
    'cidade': ['cidade', 'municipio'],
    'estado': ['estado', 'uf'],
    'complemento': ['complemento'],
    'data_nascimento': ['data de nascimento', 'nascimento', 'data_nasc'],
    'email': ['email cooperado', 'e-mail', 'email'],
    'celular': ['celular cooperado', 'celular', 'telefone celular', 'telefone'],
    'tel_residencial': ['telefone residencial', 'telefone_residencial', 'tel residencial', 'telefone residencial'],
    'nome_indicador': ['nome indicador', 'nome_indicador', 'indicador'],
    'celular_indicador': ['celular indicador', 'celular_indicador'],
    'email_indicador': ['email indicador', 'email_indicador'],
    'banco': ['banco'],
    'agencia': ['agencia', 'agência'],
    'conta': ['conta', 'conta corrente', 'conta_corrente'],
    'empresa': ['empresa', 'empresa atual'],
    'cargo': ['cargo', 'cargo pretendido', 'cargo pretendido', 'cargo atual'],
    'cargo_contratado': ['cargo contratado', 'cargo contratado', 'cargo_contratado'],
    'cargo_pretendido': ['cargo pretendido', 'cargo_pretendido'],
    'valor_integralizado': ['valor integralizado', 'valor_integralizado'],
    'external_id': ['unique id', 'external id', 'external_id', 'id externo'],
    'ctps_serie': ['ctps', 'ctps/serie', 'ctps serie'],
    'nis_pis': ['nis', 'pis', 'nis/pis', 'nis_pis'],
    'matricula': ['matrícula', 'matricula'],
    'local_de_cadastro': ['local de cadastro', 'local_cadastro'],
    'capital_social': ['capital social'],
    'email_gestor': ['email gestor', 'e-mail gestor'],
    'parcela': ['parcela'],
    'parcelas': ['parcelas'],
    'pix': ['pix'],
    'data_admissao': ['data de admissão', 'data_admissao', 'admissao'],
    'salario': ['salario', 'salário'],
    'atividades': ['atividades profissionais', 'atividades'],
    # document flags will be matched specially
}

# document flag candidates mapping substring -> model flag and doc tipo
DOC_CANDIDATES = [
    ("atestados", 'has_atestados', 'CERTIFICADOS'),
    ("carteira", 'has_carteira_conselho', 'CARTEIRA_CONSELHO'),
    ("currícul", 'has_curriculo', 'CURRICULO'),
    ("descriç", 'has_descricao_especialidades', 'DESCRICAO_ESPECIALIDADES'),
    ("imagem", 'has_imagens', 'OUTROS'),
]


def find_header_for(df_cols, candidates):
    for cand in candidates:
        for col in df_cols:
            if cand in col:
                return col
    return None


def parse_phone(raw):
    if raw is None:
        return None
    try:
        pn = phonenumbers.parse(str(raw), 'BR')
        if phonenumbers.is_valid_number(pn):
            return phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        try:
            pn = phonenumbers.parse(str(raw), None)
            if phonenumbers.is_valid_number(pn):
                return phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.E164)
        except Exception:
            return None
    return None


def to_decimal(val):
    try:
        s = str(val).replace('\u00A0','').replace(' ','')
        s = s.replace('.', '').replace(',', '.')
        return Decimal(s)
    except Exception:
        try:
            return Decimal(val)
        except Exception:
            return None


df = pd.read_excel(PATH)
# normalize columns to lowercase stripped
orig_columns = list(df.columns)
cols = [str(c).strip().lower() for c in orig_columns]
df.columns = cols

# build found mapping: model_field -> header name or None
found = {}
for field, cands in FIELD_CANDIDATES.items():
    found[field] = find_header_for(cols, cands)

# Document column generic
doc_col = None
for c in cols:
    if 'document' in c or 'documentacao' in c or 'documentação' in c:
        doc_col = c
        break

# report ambiguous/unmapped headers
unmapped_headers = [c for c in cols if c not in sum([([found[f]] if found[f] else []) for f in found], []) and c != doc_col]

print('Columns detected:', cols)
print('Mapped fields:', {k:v for k,v in found.items() if v})
print('Document column:', doc_col)
print('Unmapped headers (sample):', unmapped_headers[:10])

updated_count = 0
problems = []

for idx, row in df.iterrows():
    cpf_raw = None
    # Try some cpf header candidates
    for candidate in ['cpf cooperado', 'cpf', 'cpf_cooperado', 'cpf cooperado ']:
        if candidate in cols:
            cpf_raw = row.get(candidate)
            break
    # fallback: find any col with 'cpf' substring
    if cpf_raw is None:
        for c in cols:
            if 'cpf' in c:
                cpf_raw = row.get(c)
                break
    if cpf_raw is None or pd.isna(cpf_raw) or str(cpf_raw).strip()=='':
        problems.append((idx+1, 'sem cpf'))
        continue
    cpf = str(cpf_raw).strip()
    # normalize CPF formatting: keep as in db (with dots) or just compare
    try:
        coop = Cooperado.objects.get(cpf=cpf)
    except Cooperado.DoesNotExist:
        # try without punctuation
        cpf_plain = ''.join([ch for ch in cpf if ch.isdigit()])
        coop = Cooperado.objects.filter(cpf__contains=cpf_plain).first()
        if not coop:
            problems.append((idx+1, f'CPF {cpf} não encontrado'))
            continue
    changed = {}
    # for each mapped field, if header present and value not na, compare and update
    for field, hdr in found.items():
        if not hdr:
            continue
        val = row.get(hdr)
        if pd.isna(val) or str(val).strip()=='' :
            continue
        # convert and compare based on field type
        current = getattr(coop, field, None)
        new_val = None
        if field in ('celular','celular_indicador'):
            parsed = parse_phone(val)
            new_val = parsed or str(val).strip()
        elif field in ('tel_residencial', 'email', 'nome_completo', 'nome_mãe', 'nome_pai', 'endereço', 'bairro', 'complemento', 'cidade', 'estado', 'nome_indicador', 'email_indicador', 'banco', 'agencia', 'conta', 'empresa', 'cargo', 'cargo_contratado', 'cargo_pretendido', 'valor_integralizado', 'external_id', 'ctps_serie', 'nis_pis', 'matricula', 'local_de_cadastro','nome_conjuge','cpf_conjuge'):
            new_val = str(val).strip()
        elif field in ('data_nascimento','data_admissao'):
            try:
                dt = pd.to_datetime(val)
                if isinstance(dt, pd.Timestamp):
                    # store date
                    new_val = dt.date()
            except Exception:
                new_val = None
        elif field in ('capital_social','salario'):
            dec = to_decimal(val)
            new_val = dec
        else:
            new_val = str(val).strip()

        # compare, treat None/blank
        if new_val is None:
            continue
        # for phone fields current may be PhoneNumber or string
        cur_norm = current
        if isinstance(current, str):
            cur_norm = current.strip()
        if field in ('celular','celular_indicador') and current:
            cur_norm = str(current)
        if (not current and new_val) or (current and str(cur_norm) != str(new_val)):
            try:
                setattr(coop, field, new_val)
                changed[field] = (cur_norm, new_val)
            except Exception as e:
                problems.append((idx+1, f'erro set {field}: {e}'))

    # atividades
    if found.get('atividades'):
        av = row.get(found['atividades'])
        if pd.notna(av) and str(av).strip():
            codes = [c.strip() for c in str(av).split(',') if c.strip()]
            atividade_objs = []
            for code in codes:
                normalized = slugify(code)[:30]
                a = AtividadeProfissional.objects.filter(codigo__iexact=normalized).first()
                if not a:
                    a = AtividadeProfissional.objects.create(codigo=normalized, nome=code)
                atividade_objs.append(a)
            # compare sets
            old_codes = set([a.codigo for a in coop.atividades.all()])
            new_codes = set([a.codigo for a in atividade_objs])
            if old_codes != new_codes:
                coop.atividades.set(atividade_objs)
                changed['atividades'] = (list(old_codes), list(new_codes))

    # documentacao generic
    if doc_col:
        dv = row.get(doc_col)
        if pd.notna(dv) and str(dv).strip():
            tipos = [t.strip() for t in str(dv).split(',') if t.strip()]
            doc_objs = []
            for tipo in tipos:
                d = Documentacao.objects.filter(tipo__iexact=tipo).first()
                if not d:
                    try:
                        d = Documentacao.objects.create(tipo=tipo)
                    except Exception:
                        d = None
                if d:
                    doc_objs.append(d)
            if doc_objs:
                old = set([d.tipo for d in coop.documentacao.all()])
                new = set([d.tipo for d in doc_objs])
                if old != new:
                    coop.documentacao.set(doc_objs)
                    changed['documentacao'] = (list(old), list(new))

    # specific doc flags
    for substr, flag_field, tipo in DOC_CANDIDATES:
        for c in cols:
            if substr in c:
                val = row.get(c)
                if pd.notna(val) and str(val).strip().lower() in ('sim','s','yes','y','1','true'):
                    try:
                        if not getattr(coop, flag_field):
                            setattr(coop, flag_field, True)
                            # create doc entry
                            d = Documentacao.objects.filter(tipo__iexact=tipo).first()
                            if not d:
                                d = Documentacao.objects.create(tipo=tipo)
                            coop.documentacao.add(d)
                            changed[flag_field] = (False, True)
                    except Exception as e:
                        problems.append((idx+1, f'erro flag {flag_field}: {e}'))

    if changed:
        try:
            coop.save()
            updated_count += 1
            print(f'Linha {idx+1} CPF {coop.cpf} atualizado: {changed}')
        except Exception as e:
            problems.append((idx+1, f'erro ao salvar: {e}'))

# final summary
print('--- resumo ---')
print('linhas processadas:', len(df))
print('registros atualizados:', updated_count)
print('problemas (amostra):', problems[:20])

# show details for specific CPF requested
cpf_target = '027.726.842-70'
co = Cooperado.objects.filter(cpf=cpf_target).first()
if co:
    print('\nRegistro do CPF', cpf_target)
    for f in ['nome_completo','nome_mãe','nome_pai','endereço','bairro','cep','cidade','estado','celular','email']:
        print(f, ':', getattr(co,f))
else:
    print('CPF não encontrado no DB:', cpf_target)
