import pandas as pd

# Ler a planilha
df = pd.read_excel(r'c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx')

# Procurar pelo CPF
cpf = '027.726.842-70'
mask = df['CPF Cooperado'].astype(str).str.strip() == cpf

if mask.any():
    row = df[mask].iloc[0]
    print(f"\nDados do cooperado com CPF {cpf}:")
    print(f"Nome: {row['Nome do Cooperado']}")
    print(f"Cidade: {row['Cidade']}")
    print(f"Estado: {row['estado']}")
    print(f"Endereço: {row['endereço']}")
else:
    print(f"CPF {cpf} não encontrado na planilha")