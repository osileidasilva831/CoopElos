from pathlib import Path
import os, sys
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE','coop_elos_project.settings')
import django; django.setup()
import pandas as pd

path = r"c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx"
df = pd.read_excel(path)
df.columns = [str(c).strip() for c in df.columns]

print('All headers:')
for h in df.columns:
    print('-', h)

# test matching for estado
cands = ['estado','estado:']
found = None
for cand in cands:
    for hdr in df.columns:
        if cand in str(hdr):
            found = hdr
            break
    if found:
        break
print('\nFound for estado candidates:', found)

# show the value for our CPF row for that header
import re

def normalize_cpf(s):
    if s is None:
        return ''
    return re.sub(r'[^0-9]', '', str(s))

target = '027.726.842-70'
nt = normalize_cpf(target)
row = None
for idx, r in df.iterrows():
    for col in df.columns:
        if 'cpf' in str(col).lower():
            v = r.get(col)
            if pd.isna(v):
                continue
            if normalize_cpf(v) == nt:
                row = r
                break
    if row:
        break

if row is not None and found:
    print('\nValue at header', found, 'for CPF', target, '->', row.get(found))
else:
    print('\nRow or header not found')
