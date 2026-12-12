import pandas as pd
from pathlib import Path

OLAH = Path(__file__).resolve().parent.parent

for nama in ["dm_kabkot.csv", "dm_provinsi.csv"]:
    df = pd.read_csv(OLAH / nama)
    print("=====", nama, df.shape)
    print(list(df.columns))
    print(df.head(3).to_string())