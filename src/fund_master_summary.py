import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
FILE_PATH = PROJECT_DIR / "data" / "raw" / "01_fund_master.csv"

df = pd.read_csv(FILE_PATH)

columns = [
    "fund_house",
    "category",
    "sub_category",
    "risk_category"
]

print("=" * 60)
print("FUND MASTER - UNIQUE VALUE SUMMARY")
print("=" * 60)

for column in columns:
    print(f"\n{column.upper()}")
    print("-" * 40)

    values = sorted(df[column].dropna().astype(str).unique())

    for value in values:
        print(value)

    print("Total unique values:", len(values))