import os
import sys
import django
import pandas as pd
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coop_elos_project.settings')
django.setup()

from cooperativa.models import Cooperado

def format_phone(phone):
    """Formata número de telefone para o padrão (00) 00000-0000 ou (00) 0000-0000"""
    if not phone:
        return None
    # Remove todos os caracteres não numéricos
    numeros = ''.join(filter(str.isdigit, str(phone)))
    
    # Se começa com +55, remove
    if numeros.startswith('55'):
        numeros = numeros[2:]
        
    # Se o número já está no tamanho correto (DDD + número)
    if len(numeros) == 11:  # Celular
        return f"({numeros[:2]}) {numeros[2:7]}-{numeros[7:]}"
    elif len(numeros) == 10:  # Telefone fixo
        return f"({numeros[:2]}) {numeros[2:6]}-{numeros[6:]}"
    else:
        return None

def format_value(val, field_name=None):
    """Formata valores para importação"""
    if pd.isna(val) or not val or val == 'None':
        # Campos que devem ser preenchidos com zeros
        campos_numericos = ['RG', 'CPF_Cooperado', 'CPF_Conjuge', 'CEP', 'Telefone_Residencial', 
                          'Celular_Cooperado', 'Agencia', 'Conta_Corrente', 'Capital_social', 
                          'CTPS_Serie', 'NIS_PIS', 'Matricula', 'Celular_Indicador']
        
        # Campos de data
        campos_data = ['Nascimento']
        
        # Campos de telefone
        campos_telefone = ['Telefone_Residencial', 'Celular_Cooperado', 'Celular_Indicador']
        
        if field_name in campos_data:
            return '0001-01-01'  # Data padrão no formato do Django
        
        elif field_name in campos_telefone:
            if field_name == 'Telefone_Residencial':
                return '(00) 0000-0000'
            else:
                return '(00) 00000-0000'
        
        elif field_name in campos_numericos:
            # Para campos numéricos específicos
            if field_name == 'Capital_social':
                return '0'  # Zero para capital social
            
            # Define tamanhos específicos para diferentes campos
            tamanhos = {
                'CPF_Cooperado': 11,
                'CPF_Conjuge': 11,
                'CEP': 8,
                'RG': 10,
                'Agencia': 4,
                'Conta_Corrente': 8,
                'CTPS_Serie': 8,
                'NIS_PIS': 11,
                'Matricula': 6
            }
            tamanho = tamanhos.get(field_name, 8)  # 8 dígitos como padrão
            return '0' * tamanho
            
        return 'Pendente'  # Valor padrão para campos de texto
        
    if isinstance(val, (int, float)):
        if float(val).is_integer():
            return str(int(val))
        return str(val)
    if isinstance(val, datetime):
        return val.strftime('%Y-%m-%d')  # Data no formato do Django
    
    # Se for um campo de telefone, formata o número
    if field_name in ['Telefone_Residencial', 'Celular_Cooperado', 'Celular_Indicador']:
        formatted_phone = format_phone(val)
        return formatted_phone if formatted_phone else val
        
    return str(val).strip()

def main():
    # Carregar planilha
    xlsx_path = r'c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx'
    print(f"\nCarregando planilha: {xlsx_path}")
    df = pd.read_excel(xlsx_path)
    
    # Mapear colunas da planilha para campos do modelo
    field_mapping = {
        'Nome_do_Cooperado': 'Nome do Cooperado',
        'RG': 'RG',
        'CPF_Cooperado': 'CPF Cooperado',
        'Nascimento': 'Nascimento',
        'Estado_Civil': 'Estado Civil',
        'Naturalidade': 'Naturalidade',
        'Nacionalidade': 'Nacionalidade',
        'Sexo': 'Sexo',
        'Escolaridade': 'Escolaridade',
        'Nome_do_Pai': 'Nome do Pai',
        'Nome_da_Mãe': 'Nome da Mãe',
        'Nome_do_Conjuge': 'Nome do Conjuge',
        'CPF_Conjuge': 'CPF Conjuge',
        'endereco': 'Endereço',
        'bairro': 'Bairro',
        'complemento': 'Complemento',
        'CEP': 'CEP',
        'cidade': 'Cidade',
        'estado': 'Estado',
        'Telefone_Residencial': 'Telefone Residencial',
        'Celular_Cooperado': 'Celular Cooperado',
        'email_cooperado': 'e-mail cooperado',
        'Banco': 'Banco',
        'Agencia': 'Agencia',
        'Conta_Corrente': 'Conta Corrente',
        'Empresa_Trabalho': 'Empresa/Trabalho',
        'Cargo': 'Cargo',
        'Cargo_Contratado': 'Cargo Contratado',
        'Cargo_Pretendido': 'Cargo Pretendido',
        'Capital_social': 'Capital social',
        'CTPS_Serie': 'CTPS/Série',
        'NIS_PIS': 'NIS/PIS',
        'Matricula': 'Matrícula',
        'Local_de_Cadastro': 'Local de Cadastro',
        'Nome_do_Indicador': 'Nome do Indicador',
        'Celular_Indicador': 'Celular Indicador',
        'email_indicador': 'e-mail indicador'
    }

    print("\nImportando cooperados...")
    total_importados = 0
    for _, row in df.iterrows():
        # Criar dicionário com os dados do cooperado
        cooperado_data = {}
        for model_field, xlsx_field in field_mapping.items():
            if xlsx_field in df.columns:
                cooperado_data[model_field] = format_value(row[xlsx_field], model_field)
        
        # Criar ou atualizar cooperado
        try:
            cooperado, created = Cooperado.objects.get_or_create(
                CPF_Cooperado=cooperado_data['CPF_Cooperado'],
                defaults=cooperado_data
            )
            
            if not created:
                # Atualizar os dados do cooperado existente
                for key, value in cooperado_data.items():
                    setattr(cooperado, key, value)
                cooperado.save()
                
            total_importados += 1
            if created:
                print(f"Importado: {cooperado_data.get('Nome_do_Cooperado', 'N/A')} - {cooperado_data.get('CPF_Cooperado', 'N/A')}")
            else:
                print(f"Atualizado: {cooperado_data.get('Nome_do_Cooperado', 'N/A')} - {cooperado_data.get('CPF_Cooperado', 'N/A')}")
                
        except Exception as e:
            print(f"Erro ao importar cooperado: {cooperado_data.get('Nome_do_Cooperado', 'N/A')} - {cooperado_data.get('CPF_Cooperado', 'N/A')}")
            print(f"Erro: {str(e)}")
            continue
    
    print(f"\nTotal de cooperados importados: {total_importados}")

if __name__ == '__main__':
    main()