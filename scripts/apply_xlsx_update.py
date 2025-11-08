import os
import sys
import django
import re

# configure django
proj_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
django.setup()

import pandas as pd
from cooperativa.models import Cooperado, AtividadeProfissional, Documentacao

EXCEL_PATH = r"c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx"
SHEET = 'Planilha1'

# mappings
escolaridade_map = {
    'Ensino Médio Completo': 'ENSINO_MEDIO_COMPLETO',
    'Ensino Técnico': 'ENSINO_TECNICO',
    'Graduação Completa': 'GRADUACAO_COMPLETA',
    'Graduação Incompleta': 'GRADUACAO_INCOMPLETA',
    'Pós-Graduação Completa': 'POS_GRADUACAO_COMPLETA',
    'Pós-Graduação Incompleta': 'POS_GRADUACAO_INCOMPLETA',
}

estado_civil_map = {
    'Casado(a)': 'CASADO',
    'Solteiro(a)': 'SOLTEIRO',
    'Viúvo(a)': 'VIUVO',
    'Viúvo': 'VIUVO',
    'Outro': 'OUTRO',
}

DOC_COLS = {
    'Carteira de registro no Conselho Profissional (cópia vice-verso em arquivo pdf)': 'CARTEIRA_CONSELHO',
    'Atestados técnicos, certificados de cursos, palestras, etc. (cópias em um único arquivo pdf)': 'CERTIFICADOS',
    'Currículo profissional adaptado ao padrão Engecoop (cópia em arquivo pdf)': 'CURRICULO',
    'Descrição sucinta de sua(s) especialidade(s), associando às atividades acima (arquivo pdf)': 'DESCRICAO_ESPECIALIDADES',
}

DIGITS_RE = re.compile(r"\D+")

def normalize_digits(s):
    if s is None:
        return ''
    return DIGITS_RE.sub('', str(s))


def find_by_cpf(cpf_value):
    target = normalize_digits(cpf_value)
    if not target:
        return None
    for coop in Cooperado.objects.all():
        if normalize_digits(coop.CPF_Cooperado) == target:
            return coop
    return None


def main():
    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET, dtype=str)
    df = df.fillna('')
    updated = 0
    skipped = 0
    missing = []

    for i, row in df.iterrows():
        cpf = row.get('CPF Cooperado', '') or row.get('CPF_Cooperado', '')
        if not cpf or str(cpf).strip()=='':
            skipped += 1
            continue
        coop = find_by_cpf(cpf)
        if not coop:
            missing.append(cpf)
            continue
        changed = False
        # Nome
        nome = row.get('Nome do Cooperado', '').strip()
        if nome and coop.Nome_do_Cooperado != nome:
            coop.Nome_do_Cooperado = nome
            changed = True
        # Emails
        email = row.get('e-mail cooperado', '').strip()
        if email and coop.email_cooperado != email:
            coop.email_cooperado = email
            changed = True
        # Celular
        cel = row.get('Celular Cooperado', '').strip()
        if cel and coop.Celular_Cooperado != cel:
            coop.Celular_Cooperado = cel
            changed = True
        # Escolaridade
        esc = row.get('escolaridade', '').strip()
        if esc:
            mapped = escolaridade_map.get(esc)
            if mapped and coop.Escolaridade != mapped:
                coop.Escolaridade = mapped
                changed = True
        # Estado civil
        ec = row.get('estado civil', '').strip()
        if ec:
            mapped = estado_civil_map.get(ec)
            if mapped and coop.Estado_Civil != mapped:
                coop.Estado_Civil = mapped
                changed = True
        # Atividades
        atv = row.get('ATIVIDADES PROFISSIONAIS', '')
        if atv and str(atv).strip():
            parts = [p.strip() for p in re.split(r';|,', str(atv)) if p.strip()]
            atividade_objs = []
            for p in parts:
                a = AtividadeProfissional.objects.filter(nome__iexact=p).first()
                if not a:
                    a = AtividadeProfissional.objects.filter(nome__icontains=p).first()
                if a:
                    atividade_objs.append(a)
            if atividade_objs:
                coop.atividades.set(atividade_objs)
                changed = True
        # Documentação flags
        docs = []
        for col, tipo in DOC_COLS.items():
            v = row.get(col, '')
            if isinstance(v, str) and v.strip().lower().startswith('s'):
                doc = Documentacao.objects.filter(tipo=tipo).first()
                if doc:
                    docs.append(doc)
        if docs:
            coop.documentacao.set(docs)
            changed = True
        if changed:
            coop.save()
            updated += 1
    print('Updated:', updated)
    print('Skipped (no cpf):', skipped)
    print('Missing CPF count:', len(missing))
    if missing:
        print('Missing sample:', missing[:10])

if __name__ == '__main__':
    main()
