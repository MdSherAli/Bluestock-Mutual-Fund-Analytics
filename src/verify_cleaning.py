
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

print("=" * 65)
print("BLUESTOCK - FINAL CLEANING VERIFICATION")
print("=" * 65)

all_passed = True

for raw_file in sorted(RAW.glob("*.csv")):

    processed_file = PROCESSED / raw_file.name

    print("\nDataset:", raw_file.name)

    if not processed_file.exists():
        print("FAIL: Processed file missing")
        all_passed = False
        continue

    raw_df = pd.read_csv(raw_file)
    processed_df = pd.read_csv(processed_file)

    # Verify row counts
    rows_match = len(raw_df) == len(processed_df)

    print("Raw rows:", len(raw_df))
    print("Processed rows:", len(processed_df))
    print("Row counts match:", rows_match)

    if not rows_match:
        all_passed = False

    # Verify processed sorting
    sort_rules = {
        "01_fund_master.csv": ["amfi_code"],
        "02_nav_history.csv": ["amfi_code", "date"],
        "03_aum_by_fund_house.csv": ["fund_house", "date"],
        "04_monthly_sip_inflows.csv": ["month"],
        "05_category_inflows.csv": ["category", "month"],
        "06_industry_folio_count.csv": ["month"],
        "07_scheme_performance.csv": ["amfi_code"],
        "08_investor_transactions.csv": ["transaction_date"],
        "09_portfolio_holdings.csv": [
            "amfi_code", "portfolio_date"
        ],
        "10_benchmark_indices.csv": ["index_name", "date"]
    }

    columns = sort_rules[raw_file.name]

    check_df = processed_df.copy()

    for col in columns:
        if col in [
            "date", "month", "transaction_date", "portfolio_date"
        ]:
            check_df[col] = pd.to_datetime(
                check_df[col], errors="coerce"
            )

    expected = check_df.sort_values(
        columns,
        kind="mergesort",
        na_position="last"
    ).reset_index(drop=True)

    actual = check_df.reset_index(drop=True)

    sorted_correctly = actual.equals(expected)

    print("Sorted correctly:", sorted_correctly)

    if not sorted_correctly:
        all_passed = False

print("\n" + "=" * 65)

if all_passed:
    print("FINAL RESULT: ALL DATASETS VERIFIED SUCCESSFULLY")
else:
    print("FINAL RESULT: SOME CHECKS FAILED")

print("=" * 65)
