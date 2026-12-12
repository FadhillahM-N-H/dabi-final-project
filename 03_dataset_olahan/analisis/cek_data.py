import pandas as pd
from pathlib import Path

# Path dihitung dari lokasi skrip, jadi aman dijalankan dari mana saja
STG = Path(__file__).resolve().parent.parent / "stg"

for f in sorted(STG.glob("stg_nasional_*.csv")):
    print("=====", f.name)
    print(pd.read_csv(f).to_string())