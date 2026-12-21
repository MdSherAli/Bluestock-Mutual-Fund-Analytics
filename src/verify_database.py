

from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "outputs" / "bluestock_mf.db"

# CSV file to corresponding database table
TABLE_MAPPING = {
    "01_fund_master.csv": "dim_fund",
    "02_nav_history.csv": "fact_nav",
    "03_aum_by_fund_house.csv": "fact_aum",
    "04_monthly_sip_inflows.csv": "fact_sip",
    "05_category_inflows.csv": "fact_category_inflows",
    "06_industry_folio_count.csv": "fact_folio",
    "07_scheme_performance.csv": "fact_performance",
    "08_investor_transactions.csv": "fact_transactions",
    "09_portfolio_holdings.csv": "fact_portfolio",
    "10_benchmark_indices.csv": "fact_benchmark"
}

connection = sqlite3.connect(DB_PATH)

print("=" * 75)
print("BLUESTOCK CSV VS SQLITE ROW COUNT VALIDATION")
print("=" * 75)

all_passed = True

for csv_file, table_name in TABLE_MAPPING.items():

    csv_path = DATA_DIR / csv_file

    if not csv_path.exists():
        print(f"MISSING CSV: {csv_file}")
        all_passed = False
        continue

    csv_count = len(pd.read_csv(csv_path))

    db_count = connection.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()[0]

    status = "PASS" if csv_count == db_count else "FAIL"

    if status == "FAIL":
        all_passed = False

    print(
        f"{csv_file:<32} "
        f"CSV: {csv_count:>8,} | "
        f"DB: {db_count:>8,} | "
        f"{status}"
    )

connection.close()

print("-" * 75)

if all_passed:
    print("FINAL RESULT: ALL ROW COUNTS MATCH")
else:
    print("FINAL RESULT: VALIDATION FAILED - INVESTIGATE MISMATCHES")
