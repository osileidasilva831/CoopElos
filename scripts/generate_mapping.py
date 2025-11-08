import re
import pandas as pd
from pathlib import Path

path = Path(r'c:/Users/osile/OneDrive/Documentos/#Osilei/Consultnos/05 - Coop Elos/bd_coopelos_02-11-25.xlsx')
# read headers
try:
    df = pd.read_excel(path, nrows=0)
    headers = [str(c).strip() for c in df.columns]
except Exception as e:
    print('Erro lendo planilha:', e)
    headers = []

# parse model fields
model_file = Path('cooperativa/models.py')
text = model_file.read_text(encoding='utf-8')
# find class Cooperado block
m = re.search(r'class Cooperado\(models.Model\):([\s\S]*?)\n\n', text)
block = m.group(1) if m else text
fields = []
for line in block.splitlines():
    line = line.strip()
    if line.startswith('#') or not line:
        continue
    # match patterns like 'nome_completo = models.CharField('
    mm = re.match(r"^(\w+)\s*=\s*models\.([A-Za-z_]+)\b", line)
    if mm:
        fields.append(mm.group(1))

# simple matching
import unicodedata
import re

def normalize(s):
    s = s.lower()
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    s = re.sub(r'[^a-z0-9 ]+', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

n_headers = [(h, normalize(h)) for h in headers]
n_fields = [(f, normalize(f)) for f in fields]

mapping = {}
used_fields = set()
for h,nh in n_headers:
    best = None
    best_score = 0
    for f,nf in n_fields:
        tokens_h = set(nh.split())
        tokens_f = set(nf.split())
        inter = tokens_h & tokens_f
        score = len(inter)
        if nf in nh or nh in nf:
            score += 2
        if score > best_score:
            best_score = score
            best = f
    mapping[h] = (best, best_score)
    if best:
        used_fields.add(best)

unmatched_fields = [f for f in fields if f not in used_fields]

print('\nSugestões de mapeamento (planilha -> modelo) com pontuação (maior = melhor):\n')
for h,(f,score) in mapping.items():
    print(f"'{h}' -> {f} (score={score})")

print('\nCampos do modelo não mapeados automaticamente:')
for f in unmatched_fields:
    print('-', f)

print('\nCampos do modelo (lista completa):')
print(', '.join(fields))
