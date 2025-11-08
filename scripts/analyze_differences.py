import pandas as pd
from decimal import Decimal
from django.utils.timezone import make_aware
from cooperativa.models import Cooperado, AtividadeProfissional, Documentacao
import phonenumbers
from pprint import pprint

# Planilha e CPF alvo
XLSX_PATH = r"c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx"
TARGET_CPFS = ['027.726.842-70']  # podemos adicionar mais CPFs aqui

# Lista completa de campos do modelo que queremos verificar
MODEL_FIELDS = [
    'nome_completo', 'nome_mãe', 'nome_pai', 'endereço', 'bairro', 'cep', 
    'cidade', 'estado', 'complemento', 'data_nascimento', 'email',
    'celular', 'tel_residencial', 'nome_indicador', 'celular_indicador',
    'email_indicador', 'banco', 'agencia', 'conta', 'empresa', 'cargo',
    'cargo_contratado', 'cargo_pretendido', 'valor_integralizado',
    'ctps_serie', 'nis_pis', 'matricula', 'local_de_cadastro',
    'capital_social', 'email_gestor', 'parcela', 'parcelas', 'pix',
    'data_admissao', 'salario', 'nome_conjuge', 'cpf_conjuge'
]

# Cabeçalhos da planilha que podem corresponder a cada campo
FIELD_VARIANTS = {
    'nome_completo': ['nome do cooperado', 'nome cooperado', 'nome completo', 'nome'],
    'nome_mãe': ['nome mãe', 'nome da mãe', 'nome mae'],
    'nome_pai': ['nome pai', 'nome do pai'],
    'endereço': ['endereço', 'endereco', 'logradouro', 'rua'],
    'bairro': ['bairro'],
    'cep': ['cep', 'código postal'],
    'cidade': ['cidade', 'municipio'],
    'estado': ['estado', 'uf'],
    'complemento': ['complemento'],
    'data_nascimento': ['data de nascimento', 'nascimento', 'data_nasc'],
    'email': ['email cooperado', 'e-mail cooperado', 'e-mail', 'email'],
    'celular': ['celular cooperado', 'celular', 'telefone celular'],
    'tel_residencial': ['telefone residencial', 'telefone_residencial', 'tel residencial'],
    'nome_indicador': ['nome indicador', 'nome do indicador'],
    'celular_indicador': ['celular indicador', 'celular_indicador'],
    'email_indicador': ['email indicador', 'email_indicador', 'e-mail indicador'],
    'banco': ['banco'],
    'agencia': ['agencia', 'agência'],
    'conta': ['conta', 'conta corrente'],
    'empresa': ['empresa', 'empresa atual', 'empresa/trabalho'],
    'cargo': ['cargo', 'cargo atual'],
    'cargo_contratado': ['cargo contratado'],
    'cargo_pretendido': ['cargo pretendido'],
    'valor_integralizado': ['valor integralizado'],
    'ctps_serie': ['ctps', 'ctps/série', 'ctps/serie'],
    'nis_pis': ['nis', 'pis', 'nis/pis'],
    'matricula': ['matrícula', 'matricula'],
    'local_de_cadastro': ['local de cadastro'],
    'capital_social': ['capital social'],
    'email_gestor': ['email gestor', 'e-mail gestor'],
    'parcela': ['parcela'],
    'parcelas': ['parcelas'],
    'pix': ['pix'],
    'data_admissao': ['data de admissão', 'data_admissao', 'admissao'],
    'salario': ['salario', 'salário'],
    'nome_conjuge': ['nome conjuge', 'nome do conjuge'],
    'cpf_conjuge': ['cpf conjuge', 'cpf do conjuge'],
}

def find_header_for_field(field, df_cols):
    """Localiza cabeçalho na planilha que corresponde ao campo do modelo."""
    variants = FIELD_VARIANTS.get(field, [field])
    for variant in variants:
        for col in df_cols:
            if variant.lower() in col.lower():
                return col
    return None

def format_value(v):
    """Formata valor para comparação, tratando None/NA."""
    if pd.isna(v):
        return None
    if isinstance(v, str):
        return v.strip()
    return v

print('\n=== Iniciando análise de diferenças ===\n')

# Ler planilha
df = pd.read_excel(XLSX_PATH)
# Normalizar colunas
df.columns = [str(c).strip().lower() for c in df.columns]

# Para cada CPF alvo
for target_cpf in TARGET_CPFS:
    print(f'\n--- Analisando CPF {target_cpf} ---\n')
    
    # Localizar cooperado no banco
    try:
        coop = Cooperado.objects.get(cpf=target_cpf)
        print(f'Registro encontrado no banco: {coop.nome_completo}')
    except Cooperado.DoesNotExist:
        print(f'CPF {target_cpf} não encontrado no banco!')
        continue

    # Localizar linha na planilha
    cpf_variants = ['cpf cooperado', 'cpf', 'cpf_cooperado']
    row = None
    for variant in cpf_variants:
        if variant in df.columns:
            mask = df[variant].astype(str).str.strip() == target_cpf
            if mask.any():
                row = df[mask].iloc[0]
                break
    
    if row is None:
        print('CPF não encontrado na planilha!')
        continue

    # Comparar valores
    print('\nDiferenças encontradas:')
    print('campo | valor no banco | valor na planilha')
    print('-' * 60)
    
    diffs = {}
    for field in MODEL_FIELDS:
        # Valor atual no banco
        db_val = getattr(coop, field)
        if isinstance(db_val, str):
            db_val = db_val.strip()
        
        # Tentar localizar coluna correspondente na planilha
        xlsx_col = find_header_for_field(field, df.columns)
        if not xlsx_col:
            continue
            
        # Valor na planilha
        xlsx_val = format_value(row[xlsx_col])
        
        # Se diferentes, registrar
        if xlsx_val and (not db_val or str(db_val) != str(xlsx_val)):
            diffs[field] = {
                'campo': field,
                'banco': db_val or '(vazio)',
                'planilha': xlsx_val
            }
            print(f"{field:20} | {db_val or '(vazio)':20} | {xlsx_val}")
    
    if not diffs:
        print('Nenhuma diferença encontrada.')
    else:
        print(f'\nTotal de {len(diffs)} campo(s) com diferenças.')
        
    # Mostrar também colunas não mapeadas
    print('\nColunas da planilha sem mapeamento:')
    mapped_cols = set()
    for field in MODEL_FIELDS:
        col = find_header_for_field(field, df.columns)
        if col:
            mapped_cols.add(col)
    unmapped = set(df.columns) - mapped_cols
    print('\n'.join(sorted(unmapped)))

print('\n=== Análise concluída ===')