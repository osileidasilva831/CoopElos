import os
import django

# Configura o Django para rodar fora do manage.py
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
django.setup()

from cooperativa.models import AtividadeProfissional

atividades = [
    ("ENFERMAGEM", "Atividades de enfermagem"),
    ("APOIO_EDIFICIOS", "Serviços combinados para apoio a edifícios, exceto condomínios prediais"),
    ("LIMPEZA_PREDIOS", "Limpeza em prédios e em domicílios"),
    ("VIGILANCIA", "Atividades de vigilância e segurança privada"),
    ("CONTABILIDADE", "Atividades de contabilidade"),
    ("APOIO_ADMIN", "Serviços combinados de escritório e apoio administrativo"),
    ("PRONTO_SOCORRO", "Atividades de atendimento em pronto socorro e unidades hospitalares para atendimento a urgências"),
    ("NUTRICAO", "Atividades de profissionais da nutrição"),
    ("PSICOLOGIA", "Atividades de psicologia e psicanálise"),
    ("FISIOTERAPIA", "Atividades de fisioterapia"),
    ("SAUDE", "Atividades de profissionais da área de saúde"),
    ("LIMPEZA", "Atividades de limpeza"),
    ("CONDOMINIOS", "Condomínios prediais"),
    ("LIMPEZA_DOMICILIOS", "Limpeza em prédios e em domicílios"),
    ("JARDINS", "Manutenção de jardins e gramados"),
    ("DOMESTICOS", "Serviços domésticos"),
    ("DOCS_ADMIN", "Preparação de documentos e serviços especializados de apoio administrativo"),
    ("SEGURANCA_SERVICOS", "Outras atividades de serviços de segurança"),
    ("GESTAO_SAUDE", "Atividades de apoio à gestão de saúde"),
    ("PRATICAS_INTEGRATIVAS", "Atividades de práticas integrativas e complementares em saúde humana"),
    ("MEDICA_AMBULATORIAL", "Atividade médica ambulatorial com recursos para realização de exames complementares"),
    ("ODONTOLOGIA", "Atividade odontológica"),
    ("ASSISTENCIA_SOCIAL", "Atividades de assistência social prestadas em residências coletivas e particulares"),
    ("LAVANDERIAS", "Lavanderias"),
    ("SERVICOS_EMPRESAS", "Outras atividades de serviços prestados principalmente às empresas"),
    ("CORRETORES", "Corretores e agentes de seguros, de planos de previdência complementar e de saúde"),
    ("CONSULTORIA_GESTAO", "Atividades de consultoria em gestão empresarial, exceto consultoria técnica específica"),
    ("AUDITORIA_ATUARIAL", "Auditoria e consultoria atuarial"),
    ("AUDITORIA_CONTABIL", "Atividades de consultoria e auditoria contábil e tributária"),
    ("APOIO_EDUCACAO", "Atividades de apoio à educação, exceto caixas escolares"),
    ("ASSISTENCIA_DEFICIENTES", "Atividades de assistência a deficientes físicos, imunodeprimidos e convalescentes"),
    ("INFRA_DOMICILIO", "Atividades de fornecimento de infraestrutura de apoio e assistência a paciente no domicílio"),
    ("OUTROS", "Outros"),
]

for codigo, nome in atividades:
    obj, created = AtividadeProfissional.objects.get_or_create(codigo=codigo, 
    defaults={'nome': nome})
    if created:
        print(f"Cadastrado: {nome}")
    else:
        print(f"Já existe: {nome}")