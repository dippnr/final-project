import pandas as pd

sheets = pd.read_excel("data/raw/online_retail_II.xlsx", sheet_name=None)

total = 0
for name, df in sheets.items():
    print(name, df.shape)
    total += len(df)

df = pd.concat(sheets.values(), ignore_index=True)
print("Total baris:", total)
print("Kolom:", list(df.columns))
print("Missing value:\n", df.isna().sum())