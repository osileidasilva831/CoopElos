import pandas as pd
import sys

path = r"c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\05 - Coop Elos\bd_coopelos_02-11-25.xlsx"
try:
    xls = pd.ExcelFile(path)
    print('Sheets:', xls.sheet_names)
    for sheet in xls.sheet_names:
        print('\n--- Sheet:', sheet)
        df = xls.parse(sheet, nrows=10)
        print('Columns:', list(df.columns))
        print(df.head(5).to_string(index=False))
except Exception as e:
    print('Error reading Excel:', e)
    sys.exit(1)
