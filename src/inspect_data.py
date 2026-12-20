
from pathlib import Path
import pandas as pd

# Locate the raw datasets
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM")
print("DATASET INSPECTION REPORT")
print("=" * 70)

csv_files = sorted(DATA_DIR.glob("*.csv"))

print(f"\nTotal datasets found: {len(csv_files)}")

for file in csv_files:
    print("\n" + "=" * 70)
    print("DATASET:", file.name)

    try:
        df = pd.read_csv(file)

        print("Rows:", df.shape[0])
        print("Columns:", df.shape[1])
        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nData types:")
        print(df.dtypes)

        print("\nMissing values:")
        print(df.isnull().sum())

        print("\nSample records:")
        print(df.head(3).to_string(index=False))

    except Exception as error:
        print("ERROR:", error)

print("\n" + "=" * 70)
print("DATASET INSPECTION COMPLETED")
print("=" * 70)
