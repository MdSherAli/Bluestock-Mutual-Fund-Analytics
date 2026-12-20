
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_FILES = [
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


def main():

    print("=" * 75)
    print("BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM")
    print("DAY 1 - DATA INGESTION REPORT")
    print("=" * 75)

    # STEP 1: Verify source files
    print("\nSTEP 1: VERIFYING SOURCE FILES")

    missing_files = [
        name for name in EXPECTED_FILES
        if not (RAW_DIR / name).exists()
    ]

    if missing_files:
        raise FileNotFoundError(
            f"Missing source files: {missing_files}"
        )

    print("All 10 expected CSV files are present.")

    # STEP 2: Load and inspect all datasets
    print("\nSTEP 2: LOADING DATASETS")

    datasets = {}

    for filename in EXPECTED_FILES:

        path = RAW_DIR / filename
        df = pd.read_csv(path)

        datasets[filename] = df

        print("\n" + "-" * 75)
        print(f"DATASET: {filename}")
        print("-" * 75)

        print("Shape:", df.shape)

        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nData types:")
        print(df.dtypes.to_string())

        print("\nFirst 3 records:")
        print(df.head(3).to_string(index=False))

    # STEP 3: Unique fund master values
    print("\nSTEP 3: FUND MASTER SUMMARY")

    fund_master = datasets["01_fund_master.csv"]

    summary_columns = [
        "fund_house",
        "category",
        "sub_category",
        "risk_category"
    ]

    for column in summary_columns:

        print(f"\nUnique values in {column}:")

        values = sorted(
            fund_master[column]
            .dropna()
            .astype(str)
            .unique()
        )

        for value in values:
            print(" -", value)

        print("Total unique values:", len(values))

    # STEP 4: Validate AMFI codes
    print("\nSTEP 4: AMFI CODE VALIDATION")

    nav_history = datasets["02_nav_history.csv"]

    master_codes = set(
        pd.to_numeric(
            fund_master["amfi_code"],
            errors="coerce"
        ).dropna().astype("int64")
    )

    nav_codes = set(
        pd.to_numeric(
            nav_history["amfi_code"],
            errors="coerce"
        ).dropna().astype("int64")
    )

    missing_codes = sorted(master_codes - nav_codes)

    if missing_codes:
        validation_status = "FAILED"
        validation_message = (
            f"AMFI codes missing from NAV history: {missing_codes}"
        )
    else:
        validation_status = "PASSED"
        validation_message = (
            "All AMFI codes in fund master exist in NAV history."
        )

    print("Fund master unique AMFI codes:", len(master_codes))
    print("NAV history unique AMFI codes:", len(nav_codes))
    print("Missing AMFI codes:", missing_codes)
    print("Validation status:", validation_status)

    # STEP 5: Save ingestion report
    report_path = REPORT_DIR / "day1_ingestion_report.txt"

    with open(report_path, "w", encoding="utf-8") as report:

        report.write("BLUESTOCK DAY 1 DATA INGESTION REPORT\n")
        report.write("=" * 60 + "\n\n")

        report.write("DATASET SUMMARY\n")

        for filename, df in datasets.items():
            report.write(
                f"{filename}: "
                f"{df.shape[0]} rows, "
                f"{df.shape[1]} columns\n"
            )

        report.write("\nAMFI CODE VALIDATION\n")
        report.write(validation_message + "\n")

        report.write(
            f"Fund master unique codes: {len(master_codes)}\n"
        )

        report.write(
            f"NAV history unique codes: {len(nav_codes)}\n"
        )

    print("\n" + "=" * 75)
    print("DATA INGESTION COMPLETED")
    print("Report saved to:", report_path)
    print("=" * 75)

    if validation_status == "FAILED":
        raise ValueError(validation_message)


if __name__ == "__main__":
    main()
