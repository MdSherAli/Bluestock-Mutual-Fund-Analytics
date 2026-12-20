"""Stage 1: verify that all ten source CSV files are present and readable."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
EXPECTED = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def main() -> None:
    print("BLUESTOCK DATASET CHECK")
    print("=" * 72)
    missing = [name for name in EXPECTED if not (RAW / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing source files: {missing}")

    for name in EXPECTED:
        path = RAW / name
        df = pd.read_csv(path)
        print(f"\n{name}")
        print(f"  Rows: {len(df):,} | Columns: {len(df.columns)}")
        print(f"  Fields: {', '.join(map(str, df.columns))}")
        print(f"  Missing cells: {int(df.isna().sum().sum()):,}")

    print("\nSUCCESS: all 10 datasets were found and read successfully.")


if __name__ == "__main__":
    main()
