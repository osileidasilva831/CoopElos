import os
import django


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
django.setup()

from cooperativa.models import Documentacao

documentos = [
    ("CARTEIRA_CONSELHO", "Carteira de registro no Conselho Profissional"),
    ("CERTIFICADOS", "Atestados técnicos, certificados de cursos, palestras, etc."),
    ("CURRICULO", "Currículo profissional adaptado ao padrão Engecoop"),
    ("DESCRICAO_ESPECIALIDADES", "Descrição sucinta de sua(s) especialidade(s), associando às atividades acima"),
]

for tipo, nome in documentos:
    obj, created = Documentacao.objects.get_or_create(tipo=tipo)
    if created:
        print(f"Cadastrado: {nome}")
    else:
        print(f"Já existe: {nome}")