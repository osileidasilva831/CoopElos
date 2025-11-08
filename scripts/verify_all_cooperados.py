import os
import sys
import django
import pandas as pd
from decimal import Decimal
from datetime import datetime

# Configurar ambiente Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
django.setup()

from cooperativa.models import Cooperado

def format_value(val):
    """Formata valores para comparação"""
    if pd.isna(val):
        return None
    if isinstance(val, (int, float)):
        if float(val).is_integer():
            return str(int(val))
        return str(val)
    if isinstance(val, datetime):
        return val.strftime('%Y-%m-%d')
    return str(val).strip() if val else None

def compare_values(db_val, xlsx_val, field):
    """Compara valores considerando tipos específicos"""
    if db_val is None and xlsx_val is None:
        return True
        
    db_val = format_value(db_val)
    xlsx_val = format_value(xlsx_val)
    
    # Para campos monetários, remover símbolos e formatação
    if field in ['Capital_social', 'salario']:
        if db_val:
            db_val = str(db_val).replace('R$', '').replace('.', '').replace(',', '.').strip()
        if xlsx_val:
            xlsx_val = str(xlsx_val).replace('R$', '').replace('.', '').replace(',', '.').strip()
    
    # Para campos de telefone, remover formatação
    if field in ['Telefone_Residencial', 'Celular_Cooperado', 'Celular_Indicador']:
        if db_val:
            db_val = ''.join(filter(str.isdigit, str(db_val)))
        if xlsx_val:
            xlsx_val = ''.join(filter(str.isdigit, str(xlsx_val)))
    
    return db_val == xlsx_val

def main():
    # Carregar planilha
    xlsx_path = r'c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx'
    print(f"\nCarregando planilha: {xlsx_path}")
    df = pd.read_excel(xlsx_path)
    
    # Campos para verificar
    fields_to_check = [
        'Nome_do_Cooperado',
        'RG',
        'CPF_Cooperado',
        'Nascimento',
        'Estado_Civil',
        'Naturalidade',
        'Nacionalidade',
        'Sexo',
        'Escolaridade',
        'Nome_do_Pai',
        'Nome_da_Mãe',
        'Nome_do_Conjuge',
        'CPF_Conjuge',
        'endereco',
        'bairro',
        'complemento',
        'CEP',
        'cidade',
        'estado',
        'Telefone_Residencial',
        'Celular_Cooperado',
        'email_cooperado',
        'Banco',
        'Agencia',
        'Conta_Corrente',
        'Empresa_Trabalho',
        'Cargo',
        'Cargo_Contratado',
        'Cargo_Pretendido',
        'Capital_social',
        'CTPS_Serie',
        'NIS_PIS',
        'Matricula',
        'Local_de_Cadastro',
        'Nome_do_Indicador',
        'Celular_Indicador',
        'email_indicador'
    ]
    
    # Mapear nomes de campos da planilha para campos do modelo
    field_mapping = {
        'Nome_do_Cooperado': ['nome do cooperado', 'nome cooperado'],
        'RG': ['rg'],
        'CPF_Cooperado': ['cpf cooperado', 'cpf'],
        'Nascimento': ['nascimento', 'data nascimento'],
        'Estado_Civil': ['estado civil'],
        'Naturalidade': ['naturalidade'],
        'Nacionalidade': ['nacionalidade'],
        'Sexo': ['sexo'],
        'Escolaridade': ['escolaridade'],
        'Nome_do_Pai': ['nome do pai'],
        'Nome_da_Mãe': ['nome da mãe'],
        'Nome_do_Conjuge': ['nome do conjuge'],
        'CPF_Conjuge': ['cpf conjuge'],
        'endereco': ['endereço', 'endereco'],
        'bairro': ['bairro'],
        'complemento': ['complemento'],
        'CEP': ['cep'],
        'cidade': ['cidade'],
        'estado': ['estado', 'uf'],
        'Telefone_Residencial': ['telefone residencial'],
        'Celular_Cooperado': ['celular cooperado', 'celular'],
        'email_cooperado': ['e-mail cooperado', 'email cooperado', 'email'],
        'Banco': ['banco'],
        'Agencia': ['agencia'],
        'Conta_Corrente': ['conta corrente', 'conta'],
        'Empresa_Trabalho': ['empresa/trabalho', 'empresa'],
        'Cargo': ['cargo'],
        'Cargo_Contratado': ['cargo contratado'],
        'Cargo_Pretendido': ['cargo pretendido'],
        'Capital_social': ['capital social'],
        'CTPS_Serie': ['ctps/série', 'ctps serie'],
        'NIS_PIS': ['nis/pis', 'nis pis'],
        'Matricula': ['matrícula', 'matricula'],
        'Local_de_Cadastro': ['local de cadastro'],
        'Nome_do_Indicador': ['nome do indicador'],
        'Celular_Indicador': ['celular indicador'],
        'email_indicador': ['e-mail indicador', 'email indicador']
    }

    def find_column(field):
        """Encontra a coluna correspondente na planilha"""
        possible_names = field_mapping.get(field, [field.lower()])
        for col in df.columns:
            if col.lower().strip() in possible_names:
                return col
        return None

    # Mapear colunas da planilha para campos do modelo
    column_mapping = {}
    for field in fields_to_check:
        col = find_column(field)
        if col:
            column_mapping[field] = col
        else:
            print(f"Aviso: Coluna não encontrada para o campo {field}")

    # Verificar cada cooperado
    cooperados = Cooperado.objects.all()
    total_cooperados = cooperados.count()
    print(f"\nVerificando {total_cooperados} cooperados...")
    
    discrepancias = []
    for cooperado in cooperados:
        # Encontrar registro correspondente na planilha
        mask = df['CPF Cooperado'].astype(str).str.strip() == cooperado.CPF_Cooperado
        if not mask.any():
            print(f"\nAtenção: CPF {cooperado.CPF_Cooperado} não encontrado na planilha!")
            continue
            
        row = df[mask].iloc[0]
        
        # Verificar cada campo
        diffs = []
        for field in fields_to_check:
            if field not in column_mapping:
                continue
                
            db_val = getattr(cooperado, field)
            xlsx_val = row[column_mapping[field]]
            
            if not compare_values(db_val, xlsx_val, field):
                diffs.append({
                    'campo': field,
                    'valor_banco': format_value(db_val),
                    'valor_planilha': format_value(xlsx_val)
                })
        
        if diffs:
            discrepancias.append({
                'cpf': cooperado.CPF_Cooperado,
                'nome': cooperado.Nome_do_Cooperado,
                'diferencas': diffs
            })
    
    # Imprimir resultados
    print("\n=== Resultado da Verificação ===")
    print(f"Total de cooperados verificados: {total_cooperados}")
    print(f"Total de cooperados com discrepâncias: {len(discrepancias)}")
    
    if discrepancias:
        print("\nDetalhes das discrepâncias encontradas:")
        for disc in discrepancias:
            print(f"\nCPF: {disc['cpf']}")
            print(f"Nome: {disc['nome']}")
            print("Diferenças encontradas:")
            for diff in disc['diferencas']:
                print(f"- Campo: {diff['campo']}")
                print(f"  Valor no banco: {diff['valor_banco']}")
                print(f"  Valor na planilha: {diff['valor_planilha']}")
    else:
        print("\nNenhuma discrepância encontrada! Todos os dados estão corretos.")

if __name__ == '__main__':
    main()