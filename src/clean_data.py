

from pathlib import Path
import pandas as pd
import numpy as np

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
OUTPUT_DIR = PROJECT_DIR / "outputs"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. DATE COLUMN CONFIGURATION
# --------------------------------------------------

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


# --------------------------------------------------
# 3. SORTING CONFIGURATION
# --------------------------------------------------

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


# --------------------------------------------------
# 4. BUSINESS KEY CONFIGURATION
# --------------------------------------------------

# These keys are used to REPORT duplicate combinations.
# They are not used to delete records.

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


# --------------------------------------------------
# 5. INSPECT SUSPICIOUS VALUES
# --------------------------------------------------

def identify_anomalies(df, filename):

    anomalies = []

    if filename == "04_monthly_sip_inflows.csv":

        if "new_sip_accounts_lakh" in df.columns:

            unusual = df[df["new_sip_accounts_lakh"] > 20]

            for _, row in unusual.iterrows():
                anomalies.append(
                    f"Unusual new SIP accounts value: "
                    f"{row['new_sip_accounts_lakh']} "
                    f"in {row['month']}"
                )

    if filename == "07_scheme_performance.csv":

        for column, threshold in [
            ("sharpe_ratio", 3),
            ("sortino_ratio", 4)
        ]:

            if column in df.columns:

                unusual = df[df[column] > threshold]

                for _, row in unusual.iterrows():
                    anomalies.append(
                        f"High {column}: {row[column]} "
                        f"for AMFI code {row['amfi_code']}"
                    )

    return anomalies


# --------------------------------------------------
# 6. CLEAN ONE DATASET
# --------------------------------------------------

def clean_dataset(file_path):

    print("\n" + "=" * 70)
    print("PROCESSING:", file_path.name)
    print("=" * 70)

    df = pd.read_csv(file_path)

    original_rows = len(df)

    # Remove leading and trailing spaces
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

    # Count missing values before cleaning
    missing_before = int(df.isna().sum().sum())

    # Remove exact duplicate records only
    exact_duplicates = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Convert configured date columns
    invalid_dates = 0

    for column in DATE_COLUMNS.get(file_path.name, []):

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

        # Count only non-empty values that failed conversion
        invalid_dates += int(
            (original_values.notna() & converted.isna()).sum()
        )

        df[column] = converted

    # Check numeric columns for infinite values
    infinite_values = 0

    numeric_columns = df.select_dtypes(include="number").columns

    for column in numeric_columns:

        infinite_values += int(
            np.isinf(df[column].to_numpy(dtype=float)).sum()
        )

        # Replace invalid infinite values with missing values
        df[column] = df[column].replace(
            [np.inf, -np.inf], np.nan
        )

    # Check duplicate business keys without deleting them
    business_duplicates = 0

    key_columns = BUSINESS_KEYS.get(file_path.name, [])

    if key_columns and all(
        column in df.columns for column in key_columns
    ):

        business_duplicates = int(
            df.duplicated(subset=key_columns).sum()
        )

    # Check whether the data is already sorted
    sort_columns = SORT_COLUMNS.get(file_path.name, [])

    sort_columns = [
        column for column in sort_columns
        if column in df.columns
    ]

    was_sorted = False

    if sort_columns:

        sorted_check = df.sort_values(
            by=sort_columns,
            kind="mergesort",
            na_position="last"
        ).reset_index(drop=True)

        was_sorted = df.reset_index(drop=True).equals(
            sorted_check
        )

        # Sort the processed dataset
        df = sorted_check

    # Identify suspicious values without modifying them
    anomaly_list = identify_anomalies(df, file_path.name)

    # Save only to processed folder
    output_file = PROCESSED_DIR / file_path.name

    df.to_csv(
        output_file,
        index=False,
        date_format="%Y-%m-%d"
    )

    # Generate report
    report = {
        "dataset": file_path.name,
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "exact_duplicates_removed": exact_duplicates,
        "business_key_duplicates": business_duplicates,
        "missing_values_before": missing_before,
        "missing_values_after": int(df.isna().sum().sum()),
        "invalid_dates": invalid_dates,
        "infinite_values_found": infinite_values,
        "already_sorted_before_cleaning": was_sorted,
        "sorted_after_cleaning": True,
        "anomalies_flagged": len(anomaly_list),
        "status": "Completed"
    }

    print("Original rows:", original_rows)
    print("Cleaned rows:", len(df))
    print("Exact duplicates removed:", exact_duplicates)
    print("Business key duplicates:", business_duplicates)
    print("Missing values:", report["missing_values_after"])
    print("Invalid dates:", invalid_dates)
    print("Infinite values:", infinite_values)
    print("Already sorted:", was_sorted)
    print("Sorted successfully:", True)
    print("Anomalies flagged:", len(anomaly_list))
    print("Saved:", output_file)

    for anomaly in anomaly_list:
        print("REVIEW:", anomaly)

    return report, anomaly_list


# --------------------------------------------------
# 7. PROCESS ALL DATASETS
# --------------------------------------------------

def main():

    print("=" * 70)
    print("BLUESTOCK - IMPROVED DATA CLEANING PIPELINE")
    print("=" * 70)

    if not RAW_DIR.exists():

        print("ERROR: Raw data folder not found.")
        return

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:

        print("ERROR: No CSV files found.")
        return

    reports = []
    all_anomalies = []
    failed_files = []

    for file_path in csv_files:

        try:

            report, anomalies = clean_dataset(file_path)

            reports.append(report)

            for anomaly in anomalies:

                all_anomalies.append({
                    "dataset": file_path.name,
                    "issue": anomaly
                })

        except Exception as error:

            failed_files.append(file_path.name)

            print(
                "ERROR processing",
                file_path.name,
                ":",
                error
            )

    # Save quality report
    if reports:

        report_df = pd.DataFrame(reports)

        report_path = OUTPUT_DIR / "data_quality_report.csv"

        report_df.to_csv(report_path, index=False)

        print("\nQUALITY REPORT SAVED:", report_path)

    # Save anomaly report
    anomaly_path = OUTPUT_DIR / "data_anomaly_report.csv"

    if all_anomalies:

        anomaly_df = pd.DataFrame(all_anomalies)

        anomaly_df.to_csv(anomaly_path, index=False)

    else:

        pd.DataFrame(
            columns=["dataset", "issue"]
        ).to_csv(anomaly_path, index=False)

    print("\nANOMALY REPORT SAVED:", anomaly_path)

    # Final summary
    print("\n" + "=" * 70)
    print("FINAL CLEANING SUMMARY")
    print("=" * 70)

    print("Total CSV files found:", len(csv_files))
    print("Successfully processed:", len(reports))
    print("Failed files:", len(failed_files))

    if failed_files:
        print("Files requiring attention:", failed_files)

    print("\nOriginal raw datasets were not modified.")
    print("Processed datasets saved separately.")

    if failed_files:
        print("\nPIPELINE FINISHED WITH ERRORS")
    else:
        print("\nDATA CLEANING PIPELINE FINISHED SUCCESSFULLY")


# --------------------------------------------------
# 8. EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    main()
