
from pathlib import Path
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, event, text

# ============================================================
# BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM
# SQLALCHEMY DATABASE LOADER
# Uses create_engine() and DataFrame.to_sql()
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
SQL_DIR = BASE_DIR / "sql"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

DB_PATH = OUTPUT_DIR / "bluestock_mf.db"
SCHEMA_PATH = SQL_DIR / "schema.sql"


def read_csv(filename):
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")
    return pd.read_csv(path)


def normalize_date(value):
    value = str(value).strip()
    if len(value) == 7:
        value += "-01"
    return pd.to_datetime(value, errors="raise").strftime("%Y-%m-%d")


def prepare_date_column(df, column):
    df[column] = df[column].dropna().map(normalize_date)
    return df


def main():
    print("=" * 65)
    print("BLUESTOCK SQLALCHEMY DATABASE LOADER")
    print("=" * 65)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError("schema.sql not found.")

    if DB_PATH.exists():
        raise FileExistsError(
            f"Database already exists: {DB_PATH}\n"
            "Use the existing verified database or choose a new database path before running again."
        )

    # Read all ten processed datasets
    fund = read_csv("01_fund_master.csv")
    nav = read_csv("02_nav_history.csv")
    aum = read_csv("03_aum_by_fund_house.csv")
    sip = read_csv("04_monthly_sip_inflows.csv")
    category = read_csv("05_category_inflows.csv")
    folio = read_csv("06_industry_folio_count.csv")
    performance = read_csv("07_scheme_performance.csv")
    transactions = read_csv("08_investor_transactions.csv")
    portfolio = read_csv("09_portfolio_holdings.csv")
    benchmark = read_csv("10_benchmark_indices.csv")

    # Create the schema first, preserving SQL constraints.
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(
            SCHEMA_PATH.read_text(encoding="utf-8")
        )

    # SQLAlchemy engine
    engine = create_engine(f"sqlite:///{DB_PATH}")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    try:
        # ----------------------------------------------------
        # 1. FUND HOUSE DIMENSION
        # ----------------------------------------------------
        fund_houses = sorted(fund["fund_house"].dropna().unique())

        house_df = pd.DataFrame({
            "fund_house_id": range(1, len(fund_houses) + 1),
            "fund_house": fund_houses
        })

        house_map = dict(zip(
            house_df["fund_house"],
            house_df["fund_house_id"]
        ))

        # ----------------------------------------------------
        # 2. FUND DIMENSION
        # ----------------------------------------------------
        fund_df = fund.copy()
        fund_df["fund_house_id"] = fund_df["fund_house"].map(house_map)

        fund_df = fund_df[[
            "amfi_code", "fund_house_id", "scheme_name", "category",
            "sub_category", "plan", "launch_date", "benchmark",
            "expense_ratio_pct", "exit_load_pct", "min_sip_amount",
            "min_lumpsum_amount", "fund_manager", "risk_category",
            "sebi_category_code"
        ]].copy()

        fund_df["amfi_code"] = fund_df["amfi_code"].astype("int64")

        # ----------------------------------------------------
        # 3. DATE DIMENSION
        # ----------------------------------------------------
        date_sources = [
            (nav, "date"),
            (aum, "date"),
            (transactions, "transaction_date"),
            (portfolio, "portfolio_date"),
            (benchmark, "date"),
            (sip, "month"),
            (category, "month"),
            (folio, "month")
        ]

        all_dates = set()

        for dataframe, column in date_sources:
            all_dates.update(
                normalize_date(value)
                for value in dataframe[column].dropna()
            )

        date_rows = []

        for value in sorted(all_dates):
            dt = pd.Timestamp(value)
            date_rows.append({
                "date_key": value,
                "year": dt.year,
                "month": dt.month,
                "day": dt.day,
                "quarter": (dt.month - 1) // 3 + 1
            })

        date_df = pd.DataFrame(date_rows)

        # ----------------------------------------------------
        # 4. NAV FACT
        # ----------------------------------------------------
        nav_df = nav[["amfi_code", "date", "nav"]].copy()
        nav_df["date_key"] = nav_df["date"].map(normalize_date)
        nav_df = nav_df[["amfi_code", "date_key", "nav"]]

        # ----------------------------------------------------
        # 5. PERFORMANCE FACT
        # ----------------------------------------------------
        performance_columns = [
            "amfi_code", "return_1yr_pct", "return_3yr_pct",
            "return_5yr_pct", "benchmark_3yr_pct", "alpha",
            "beta", "sharpe_ratio", "sortino_ratio",
            "std_dev_ann_pct", "max_drawdown_pct", "aum_crore",
            "expense_ratio_pct", "morningstar_rating", "risk_grade"
        ]

        performance_df = performance[performance_columns].copy()

        # ----------------------------------------------------
        # 6. TRANSACTION FACT
        # ----------------------------------------------------
        transaction_df = transactions.copy()
        transaction_df["date_key"] = (
            transaction_df["transaction_date"].map(normalize_date)
        )

        transaction_df = transaction_df[[
            "investor_id", "date_key", "amfi_code",
            "transaction_type", "amount_inr", "state", "city",
            "city_tier", "age_group", "gender", "annual_income_lakh",
            "payment_mode", "kyc_status"
        ]]

        # ----------------------------------------------------
        # 7. PORTFOLIO FACT
        # ----------------------------------------------------
        portfolio_df = portfolio.copy()
        portfolio_df["date_key"] = (
            portfolio_df["portfolio_date"].map(normalize_date)
        )

        portfolio_df = portfolio_df[[
            "amfi_code", "stock_symbol", "stock_name", "sector",
            "weight_pct", "market_value_cr", "current_price_inr",
            "date_key"
        ]]

        # ----------------------------------------------------
        # 8. AUM FACT
        # ----------------------------------------------------
        aum_df = aum.copy()
        aum_df["date_key"] = aum_df["date"].map(normalize_date)
        aum_df["fund_house_id"] = aum_df["fund_house"].map(house_map)

        aum_df = aum_df[[
            "date_key", "fund_house_id", "aum_lakh_crore",
            "aum_crore", "num_schemes"
        ]]

        # ----------------------------------------------------
        # 9. SIP FACT
        # ----------------------------------------------------
        sip_df = sip.copy()
        sip_df["month_key"] = sip_df["month"].map(normalize_date)

        sip_df = sip_df[[
            "month_key", "sip_inflow_crore",
            "active_sip_accounts_crore", "new_sip_accounts_lakh",
            "sip_aum_lakh_crore", "yoy_growth_pct"
        ]]

        # ----------------------------------------------------
        # 10. CATEGORY INFLOWS FACT
        # ----------------------------------------------------
        category_df = category.copy()
        category_df["month_key"] = category_df["month"].map(normalize_date)
        category_df = category_df[[
            "month_key", "category", "net_inflow_crore"
        ]]

        # ----------------------------------------------------
        # 11. FOLIO FACT
        # ----------------------------------------------------
        folio_df = folio.copy()
        folio_df["month_key"] = folio_df["month"].map(normalize_date)
        folio_df = folio_df[[
            "month_key", "total_folios_crore",
            "equity_folios_crore", "debt_folios_crore",
            "hybrid_folios_crore", "others_folios_crore"
        ]]

        # ----------------------------------------------------
        # 12. BENCHMARK FACT
        # ----------------------------------------------------
        benchmark_df = benchmark.copy()
        benchmark_df["date_key"] = (
            benchmark_df["date"].map(normalize_date)
        )
        benchmark_df = benchmark_df[[
            "date_key", "index_name", "close_value"
        ]]

        # ----------------------------------------------------
        # LOAD TABLES USING PANDAS to_sql()
        # ----------------------------------------------------
        tables = [
            ("dim_fund_house", house_df),
            ("dim_fund", fund_df),
            ("dim_date", date_df),
            ("fact_nav", nav_df),
            ("fact_performance", performance_df),
            ("fact_transactions", transaction_df),
            ("fact_portfolio", portfolio_df),
            ("fact_aum", aum_df),
            ("fact_sip", sip_df),
            ("fact_category_inflows", category_df),
            ("fact_folio", folio_df),
            ("fact_benchmark", benchmark_df)
        ]

        print("\nLOADING DATA WITH SQLALCHEMY + PANDAS")

        with engine.begin() as connection:
            for table_name, dataframe in tables:
                dataframe.to_sql(
                    name=table_name,
                    con=connection,
                    if_exists="append",
                    index=False,
                    chunksize=1000
                )
                print(
                    f"{table_name:<28} "
                    f"{len(dataframe):>10,} rows loaded"
                )

        # ----------------------------------------------------
        # VERIFY DATABASE TABLES
        # ----------------------------------------------------
        print("\nDATABASE VERIFICATION")
        print("-" * 65)

        total_records = 0

        with engine.connect() as connection:
            table_names = connection.execute(text("""
                SELECT name
                FROM sqlite_master
                WHERE type='table'
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)).scalars().all()

            for table_name in table_names:
                count = connection.execute(
                    text(f'SELECT COUNT(*) FROM "{table_name}"')
                ).scalar_one()

                total_records += count
                print(f"{table_name:<28} {count:>10,} records")

            integrity = connection.execute(
                text("PRAGMA integrity_check")
            ).scalar_one()

            fk_errors = connection.execute(
                text("PRAGMA foreign_key_check")
            ).fetchall()

        print("-" * 65)
        print("Tables:", len(table_names))
        print("Total records:", f"{total_records:,}")
        print("Integrity:", integrity)
        print("Foreign-key errors:", len(fk_errors))
        print("Database:", DB_PATH)

        if integrity != "ok" or fk_errors:
            raise RuntimeError("Database integrity verification failed.")

        print("\nSQLALCHEMY DATABASE CREATION SUCCESSFUL")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()

