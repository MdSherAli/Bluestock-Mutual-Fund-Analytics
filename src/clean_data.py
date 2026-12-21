


from pathlib import Path
import pandas as pd
import numpy as np

# ==========================================================
# BLUESTOCK - DAY 2 DATA CLEANING AND VALIDATION
# ==========================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
OUTPUT_DIR = PROJECT_DIR / "outputs"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


DATE_COLUMNS = {
    "01_fund_master.csv": ["launch_date"],
    "02_nav_history.csv": ["date"],
    "03_aum_by_fund_house.csv": ["date"],
    "04_monthly_sip_inflows.csv": ["month"],
    "05_category_inflows.csv": ["month"],
    "06_industry_folio_count.csv": ["month"],
    "07_scheme_performance.csv": [],
    "08_investor_transactions.csv": ["transaction_date"],
    "09_portfolio_holdings.csv": ["portfolio_date"],
    "10_benchmark_indices.csv": ["date"]
}

SORT_COLUMNS = {
    "01_fund_master.csv": ["amfi_code"],
    "02_nav_history.csv": ["amfi_code", "date"],
    "03_aum_by_fund_house.csv": ["fund_house", "date"],
    "04_monthly_sip_inflows.csv": ["month"],
    "05_category_inflows.csv": ["category", "month"],
    "06_industry_folio_count.csv": ["month"],
    "07_scheme_performance.csv": ["amfi_code"],
    "08_investor_transactions.csv": ["transaction_date"],
    "09_portfolio_holdings.csv": ["amfi_code", "portfolio_date"],
    "10_benchmark_indices.csv": ["index_name", "date"]
}

BUSINESS_KEYS = {
    "01_fund_master.csv": ["amfi_code"],
    "02_nav_history.csv": ["amfi_code", "date"],
    "03_aum_by_fund_house.csv": ["fund_house", "date"],
    "04_monthly_sip_inflows.csv": ["month"],
    "05_category_inflows.csv": ["category", "month"],
    "06_industry_folio_count.csv": ["month"],
    "07_scheme_performance.csv": ["amfi_code"],
    "09_portfolio_holdings.csv": [
        "amfi_code", "stock_symbol", "portfolio_date"
    ],
    "10_benchmark_indices.csv": ["index_name", "date"]
}

PERFORMANCE_NUMERIC_COLUMNS = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct",
    "morningstar_rating"
]

validation_results = []


def record_validation(dataset, check, issue_count, status):
    validation_results.append({
        "dataset": dataset,
        "validation": check,
        "issue_count": int(issue_count),
        "status": status
    })


def clean_dataset(file_path):

    filename = file_path.name

    print("\n" + "=" * 70)
    print("PROCESSING:", filename)
    print("=" * 70)

    df = pd.read_csv(file_path)
    original_rows = len(df)

    # Trim text columns
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

    missing_before = int(df.isna().sum().sum())

    # Remove exact duplicate rows only
    exact_duplicates = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Convert dates
    invalid_dates = 0

    for column in DATE_COLUMNS.get(filename, []):

        if column not in df.columns:
            continue

        original_values = df[column].copy()

        if column == "month":
            converted = pd.to_datetime(
                original_values,
                format="%Y-%m",
                errors="coerce"
            )
        else:
            converted = pd.to_datetime(
                original_values,
                errors="coerce"
            )

        invalid_dates += int(
            (original_values.notna() & converted.isna()).sum()
        )

        df[column] = converted

    # Replace infinite numeric values with missing values
    numeric_columns = df.select_dtypes(include="number").columns
    infinite_values = 0

    for column in numeric_columns:
        count = np.isinf(
            df[column].to_numpy(dtype=float)
        ).sum()

        infinite_values += int(count)
        df[column] = df[column].replace(
            [np.inf, -np.inf], np.nan
        )

    # ------------------------------------------------------
    # NAV VALIDATION AND FORWARD FILL
    # ------------------------------------------------------

    if filename == "02_nav_history.csv":

        df["date"] = pd.to_datetime(
            df["date"], errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"], errors="coerce"
        )

        df = df.sort_values(
            ["amfi_code", "date"]
        ).reset_index(drop=True)

        missing_nav_before = int(df["nav"].isna().sum())

        # Forward-fill only within each AMFI code.
        df["nav"] = df.groupby(
            "amfi_code"
        )["nav"].ffill()

        missing_nav_after = int(df["nav"].isna().sum())

        nonpositive_nav = int(
            (df["nav"].notna() & (df["nav"] <= 0)).sum()
        )

        record_validation(
            filename,
            "Missing NAV after forward-fill",
            missing_nav_after,
            "PASS" if missing_nav_after == 0 else "REVIEW"
        )

        record_validation(
            filename,
            "Zero or negative NAV",
            nonpositive_nav,
            "PASS" if nonpositive_nav == 0 else "REVIEW"
        )

        print("Missing NAV before fill:", missing_nav_before)
        print("Missing NAV after fill:", missing_nav_after)
        print("Non-positive NAV:", nonpositive_nav)

    # ------------------------------------------------------
    # TRANSACTION VALIDATION
    # ------------------------------------------------------

    if filename == "08_investor_transactions.csv":

        allowed_types = [
            "SIP", "Lumpsum", "Redemption"
        ]

        df["transaction_type"] = (
            df["transaction_type"]
            .astype("string")
            .str.strip()
            .str.lower()
            .map({
                "sip": "SIP",
                "lumpsum": "Lumpsum",
                "redemption": "Redemption"
            })
        )

        df["amount_inr"] = pd.to_numeric(
            df["amount_inr"], errors="coerce"
        )

        invalid_types = int(
            (~df["transaction_type"].isin(allowed_types)).sum()
        )

        invalid_amounts = int(
            (df["amount_inr"].isna() |
             (df["amount_inr"] <= 0)).sum()
        )

        allowed_kyc = ["Verified", "Pending"]

        df["kyc_status"] = (
            df["kyc_status"].astype("string").str.strip().str.title()
        )

        invalid_kyc = int(
            (~df["kyc_status"].isin(allowed_kyc)).sum()
        )

        record_validation(
            filename, "Transaction types", invalid_types,
            "PASS" if invalid_types == 0 else "REVIEW"
        )

        record_validation(
            filename, "Positive transaction amounts", invalid_amounts,
            "PASS" if invalid_amounts == 0 else "REVIEW"
        )

        record_validation(
            filename, "KYC status values", invalid_kyc,
            "PASS" if invalid_kyc == 0 else "REVIEW"
        )

        print("Invalid transaction types:", invalid_types)
        print("Invalid transaction amounts:", invalid_amounts)
        print("Invalid KYC statuses:", invalid_kyc)

    # ------------------------------------------------------
    # PERFORMANCE VALIDATION
    # ------------------------------------------------------

    if filename == "07_scheme_performance.csv":

        for column in PERFORMANCE_NUMERIC_COLUMNS:

            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column], errors="coerce"
                )

        return_columns = [
            "return_1yr_pct",
            "return_3yr_pct",
            "return_5yr_pct",
            "benchmark_3yr_pct"
        ]

        invalid_returns = sum(
            int(df[column].isna().sum())
            for column in return_columns
            if column in df.columns
        )

        expense_outside_range = int(
            (~df["expense_ratio_pct"].between(
                0.1, 2.5, inclusive="both"
            )).sum()
        )

        record_validation(
            filename, "Numeric return values", invalid_returns,
            "PASS" if invalid_returns == 0 else "REVIEW"
        )

        record_validation(
            filename, "Expense ratio 0.1%-2.5%",
            expense_outside_range,
            "PASS" if expense_outside_range == 0 else "REVIEW"
        )

        print("Invalid return values:", invalid_returns)
        print("Expense ratios outside range:", expense_outside_range)

    # ------------------------------------------------------
    # BUSINESS KEY DUPLICATE REPORT
    # ------------------------------------------------------

    key_columns = BUSINESS_KEYS.get(filename, [])
    business_duplicates = 0

    if key_columns and all(
        column in df.columns for column in key_columns
    ):
        business_duplicates = int(
            df.duplicated(subset=key_columns).sum()
        )

    # ------------------------------------------------------
    # SORT DATA
    # ------------------------------------------------------

    sort_columns = [
        column
        for column in SORT_COLUMNS.get(filename, [])
        if column in df.columns
    ]

    if sort_columns:
        df = df.sort_values(
            sort_columns,
            kind="mergesort",
            na_position="last"
        ).reset_index(drop=True)

    # Save processed CSV
    output_file = PROCESSED_DIR / filename

    df.to_csv(
        output_file,
        index=False,
        date_format="%Y-%m-%d"
    )

    report = {
        "dataset": filename,
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "exact_duplicates_removed": exact_duplicates,
        "business_key_duplicates": business_duplicates,
        "missing_values_before": missing_before,
        "missing_values_after": int(df.isna().sum().sum()),
        "invalid_dates": invalid_dates,
        "infinite_values_found": infinite_values,
        "status": "Completed"
    }

    print("Original rows:", original_rows)
    print("Processed rows:", len(df))
    print("Exact duplicates removed:", exact_duplicates)
    print("Business-key duplicates:", business_duplicates)
    print("Saved:", output_file)

    return report


def main():

    print("=" * 70)
    print("BLUESTOCK DAY 2 CLEANING PIPELINE")
    print("=" * 70)

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    reports = []
    failed_files = []

    for file_path in csv_files:
        try:
            reports.append(clean_dataset(file_path))
        except Exception as error:
            failed_files.append(file_path.name)
            print("ERROR:", file_path.name, error)

    if reports:
        pd.DataFrame(reports).to_csv(
            OUTPUT_DIR / "data_quality_report.csv",
            index=False
        )

    pd.DataFrame(validation_results).to_csv(
        OUTPUT_DIR / "data_validation_report.csv",
        index=False
    )

    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    print("Datasets found:", len(csv_files))
    print("Successfully processed:", len(reports))
    print("Failed datasets:", len(failed_files))
    print("Validation report saved:")
    print(OUTPUT_DIR / "data_validation_report.csv")

    if failed_files:
        print("PIPELINE FINISHED WITH ERRORS")
        print("Failed files:", failed_files)
    else:
        print("DATA CLEANING PIPELINE FINISHED SUCCESSFULLY")


if __name__ == "__main__":
    main()
