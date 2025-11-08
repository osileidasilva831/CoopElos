import os, sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
import django
django.setup()

import pandas as pd
from django.utils.timezone import make_aware
import re

path = r"c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx"
target_cpf = '027.726.842-70'

df = pd.read_excel(path)
df.columns = [str(c).strip() for c in df.columns]

def find_col(df, candidates):
    for cand in candidates:
        for hdr in df.columns:
            if cand in str(hdr):
                return hdr
    return None

col_map = {
    'cpf': find_col(df, ['cpf cooperado', 'cpf cooperado', 'cpf conjuge', 'cpf']),
    'nome_completo': find_col(df, ['nome do cooperado', 'nome cooperado', 'nome']),
    'email': find_col(df, ['e-mail cooperado', 'email cooperado', 'e-mail', 'email']),
    'nacionalidade': find_col(df, ['nacionalidade']),
    'celular': find_col(df, ['celular cooperado', 'celular cooperado', 'celular']),
    'celular_indicador': find_col(df, ['celular indicador', 'celular_indicador', 'celular indicador', 'celular']),
    'tel_residencial': find_col(df, ['telefone residencial', 'telefone_residencial', 'telefone residencial', 'telefone']),
    'atividades': find_col(df, ['atividades profissionais', 'atividades', 'ATIVIDADES PROFISSIONAIS']),
    'documentacao': find_col(df, ['documentacao']),
    'nome_mae': find_col(df, ['nome da mãe', 'nome_mae', 'nome da mae', 'nome mãe']),
    'nome_pai': find_col(df, ['nome do pai', 'nome_pai', 'nome do pai']),
    'endereco': find_col(df, ['endereço', 'endereco', 'endereço:','endereco:','endereço ']),
    'bairro': find_col(df, ['bairro']),
    'cep': find_col(df, ['cep']),
    'cidade': find_col(df, ['cidade']),
    'estado': find_col(df, ['estado','estado:']),
    'rg': find_col(df, ['rg', 'registro geral']),
    'data_nascimento': find_col(df, ['nascimento', 'data de nascimento', 'data_nascimento', 'nascimento:']),
    'data_admissao': find_col(df, ['data de admissão', 'data de admissao', 'data_admissao']),
    'nome_conjuge': find_col(df, ['nome do conjuge', 'nome do conjuge', 'nome do cônjuge']),
    'cpf_conjuge': find_col(df, ['cpf conjuge', 'cpf conjuge', 'cpf do conjuge']),
    'nome_indicador': find_col(df, ['nome do indicador', 'nome indicador']),
    'empresa': find_col(df, ['empresa', 'empresa/trabalho', 'empresa/trabalho']),
    'cargo': find_col(df, ['cargo', 'cargo pretendido', 'cargo pretendido', 'cargo contratado']),
    'ctps_serie': find_col(df, ['ctps/serie','ctps/série','ctps serie']),
    'nis_pis': find_col(df, ['nis/pis','nis pis']),
    'matricula': find_col(df, ['matrícula','matricula']),
}

# find row
import pandas as pd
import re

def normalize_cpf(s):
    if s is None:
        return ''
    return re.sub(r'[^0-9]', '', str(s))

n_target = normalize_cpf(target_cpf)
row = None
for idx, r in df.iterrows():
    for col in df.columns:
        if 'cpf' in str(col).lower():
            v = r.get(col)
            if pd.isna(v):
                continue
            if normalize_cpf(v) == n_target:
                row = r
                break
    if row is not None:
        break

if row is None:
    print('CPF not found in sheet')
    sys.exit(1)

# compute defaults like importer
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
    if field_key in ('data_nascimento', 'data_admissao'):
        try:
            naive_dt = pd.to_datetime(val)
            defaults[field_key] = make_aware(naive_dt)
        except Exception:
            defaults[field_key] = str(val).strip()
    else:
        defaults[field_key] = str(val).strip()

print('\nComputed defaults that would be applied for CPF', target_cpf, '\n')
for k,v in defaults.items():
    print(f"{k}: {v}")
