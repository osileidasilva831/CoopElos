import os
import sys
from pathlib import Path

# ensure project base on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
import django
django.setup()

import pandas as pd
from cooperativa.models import Cooperado
from django.db import connection
import re

path = r"c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx"
target_cpf = '027.726.842-70'

print('Opening Excel:', path)
df = pd.read_excel(path)
# normalize headers
orig_columns = list(df.columns)
columns = [str(c).strip() for c in orig_columns]
df.columns = columns

# helper to normalize cpf strings
def normalize_cpf(s):
    if s is None:
        return ''
    return re.sub(r'[^0-9]', '', str(s))

n_target = normalize_cpf(target_cpf)

# find row
found = None
for idx, row in df.iterrows():
    v = None
    for col in df.columns:
        if 'cpf' in col.lower():
            v = row.get(col)
            if pd.isna(v):
                continue
            if normalize_cpf(v) == n_target:
                found = (idx, row)
                break
    if found:
        break

if not found:
    print('Row with CPF', target_cpf, 'not found in spreadsheet.')
else:
    idx, row = found
    print('\n--- Spreadsheet row found at index', idx, '---')
    for col in df.columns:
        val = row.get(col)
        if pd.isna(val):
            v = None
        else:
            v = val
        print(f'{col}: {v}')

# Now check DB
cpf_plain = target_cpf
c = Cooperado.objects.filter(cpf__iexact=cpf_plain).first()
if not c:
    print('\nNo Cooperado in DB with CPF', target_cpf)
else:
    print('\n--- Cooperado in DB ---')
    # list key fields
    fields = ['nome_completo','cpf','email','nacionalidade','celular','celular_indicador','tel_residencial','nome_mae','nome_pai','endereco','endereço','bairro','cep','cidade','estado','rg','data_nascimento','external_id','cargo_contratado','cargo_pretendido','valor_integralizado']
    model_fields = [f.name for f in c._meta.get_fields() if hasattr(f, 'name')]
    show_fields = list(dict.fromkeys(fields + model_fields))
    for f in show_fields:
        try:
            val = getattr(c, f)
        except Exception:
            val = None
        print(f'{f}: {val}')

    # show documentacao and atividades
    print('\nDocumentacao types:', [d.tipo for d in c.documentacao.all()])
    print('Atividades:', [a.codigo for a in c.atividades.all()])

# show DB file path
print('\nDatabase file path (sqlite):')
print(connection.settings_dict.get('NAME'))
