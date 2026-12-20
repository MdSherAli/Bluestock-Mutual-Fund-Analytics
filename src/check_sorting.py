
import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

sorting_rules = {
    "01_fund_master.csv": ["amfi_code"],
    "03_aum_by_fund_house.csv": ["fund_house", "date"],
    "04_monthly_sip_inflows.csv": ["month"],
    "05_category_inflows.csv": ["category", "month"],
    "06_industry_folio_count.csv": ["month"],
    "07_scheme_performance.csv": ["amfi_code"],
    "08_investor_transactions.csv": ["transaction_date"],
    "09_portfolio_holdings.csv": ["amfi_code", "portfolio_date"],
    "10_benchmark_indices.csv": ["index_name", "date"],
}

print("=" * 75)
print("DATASET SORTING INSPECTION")
print("=" * 75)

for filename, columns in sorting_rules.items():

    df = pd.read_csv(RAW_DIR / filename)

    for column in columns:
        if column in ["date", "month", "transaction_date", "portfolio_date"]:
            df[column] = pd.to_datetime(df[column], errors="coerce")

    sorted_df = df.sort_values(columns).reset_index(drop=True)
    original_df = df.reset_index(drop=True)

    print(f"\nDataset: {filename}")
    print("Sorting columns:", columns)
    print("Already sorted:", original_df.equals(sorted_df))

print("\nSORTING INSPECTION COMPLETED")
