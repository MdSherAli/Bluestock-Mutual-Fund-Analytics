
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

print("=" * 80)
print("BLUESTOCK - DATA QUALITY INSPECTION")
print("=" * 80)

for file in sorted(RAW.glob("*.csv")):

    df = pd.read_csv(file)

    print("\n" + "=" * 80)
    print("DATASET:", file.name)
    print("=" * 80)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    print("\nMissing values:")
    print(df.isna().sum().to_string())

    print("\nDuplicate complete rows:", df.duplicated().sum())

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    if len(numeric_columns) > 0:
        print("\nNumeric column summary:")
        print(
            df[numeric_columns]
            .describe()
            .round(3)
            .to_string()
        )

print("\n" + "=" * 80)
print("QUALITY INSPECTION COMPLETED")
print("=" * 80)
