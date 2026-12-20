
from pathlib import Path
import sqlite3
import pandas as pd

# ============================================================
# BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM
# DAY 2 - DATABASE CREATION AND DATA LOADING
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
    """Convert dates and YYYY-MM monthly values to YYYY-MM-DD."""
    value = str(value).strip()

    if len(value) == 7:
        value += "-01"

    return pd.to_datetime(value, errors="raise").strftime("%Y-%m-%d")


def main():

    print("=" * 65)
    print("BLUESTOCK SQLITE DATABASE CREATION")
    print("=" * 65)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError("schema.sql not found.")

    # Read all datasets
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

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Create database tables
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)

        # ----------------------------------------------------
        # 1. FUND HOUSE DIMENSION
        # ----------------------------------------------------

        fund_houses = sorted(fund["fund_house"].dropna().unique())

        connection.executemany(
            "INSERT INTO dim_fund_house (fund_house_id, fund_house) VALUES (?, ?)",
            [(i + 1, name) for i, name in enumerate(fund_houses)]
        )

        house_map = {
            name: i + 1
            for i, name in enumerate(fund_houses)
        }

        # ----------------------------------------------------
        # 2. FUND DIMENSION
        # ----------------------------------------------------

        fund_rows = []

        for _, r in fund.iterrows():
            fund_rows.append((
                int(r["amfi_code"]),
                house_map[r["fund_house"]],
                r["scheme_name"],
                r["category"],
                r["sub_category"],
                r["plan"],
                r["launch_date"],
                r["benchmark"],
                r["expense_ratio_pct"],
                r["exit_load_pct"],
                int(r["min_sip_amount"]),
                int(r["min_lumpsum_amount"]),
                r["fund_manager"],
                r["risk_category"],
                r["sebi_category_code"]
            ))

        connection.executemany("""
            INSERT INTO dim_fund VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, fund_rows)

        # ----------------------------------------------------
        # 3. BUILD DATE DIMENSION
        # ----------------------------------------------------

        all_dates = set()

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

        for dataframe, column in date_sources:
            for value in dataframe[column].dropna():
                all_dates.add(normalize_date(value))

        date_rows = []

        for date_string in sorted(all_dates):
            dt = pd.Timestamp(date_string)

            date_rows.append((
                date_string,
                dt.year,
                dt.month,
                dt.day,
                (dt.month - 1) // 3 + 1
            ))

        connection.executemany("""
            INSERT INTO dim_date
            (date_key, year, month, day, quarter)
            VALUES (?, ?, ?, ?, ?)
        """, date_rows)

        # ----------------------------------------------------
        # 4. NAV FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_nav (amfi_code, date_key, nav)
            VALUES (?, ?, ?)
        """, [
            (int(r.amfi_code), normalize_date(r.date), float(r.nav))
            for r in nav.itertuples(index=False)
        ])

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

        connection.executemany("""
            INSERT INTO fact_performance (
                amfi_code, return_1yr_pct, return_3yr_pct,
                return_5yr_pct, benchmark_3yr_pct, alpha,
                beta, sharpe_ratio, sortino_ratio,
                std_dev_ann_pct, max_drawdown_pct, aum_crore,
                expense_ratio_pct, morningstar_rating, risk_grade
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            tuple(None if pd.isna(v) else v for v in row)
            for row in performance[performance_columns].itertuples(
                index=False, name=None
            )
        ])

        # ----------------------------------------------------
        # 6. TRANSACTION FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_transactions (
                investor_id, date_key, amfi_code, transaction_type,
                amount_inr, state, city, city_tier, age_group,
                gender, annual_income_lakh, payment_mode, kyc_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                r.investor_id,
                normalize_date(r.transaction_date),
                int(r.amfi_code),
                r.transaction_type,
                int(r.amount_inr),
                r.state, r.city, r.city_tier, r.age_group,
                r.gender, r.annual_income_lakh,
                r.payment_mode, r.kyc_status
            )
            for r in transactions.itertuples(index=False)
        ])

        # ----------------------------------------------------
        # 7. PORTFOLIO FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_portfolio (
                amfi_code, stock_symbol, stock_name, sector,
                weight_pct, market_value_cr, current_price_inr, date_key
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                int(r.amfi_code), r.stock_symbol, r.stock_name,
                r.sector, r.weight_pct, r.market_value_cr,
                r.current_price_inr, normalize_date(r.portfolio_date)
            )
            for r in portfolio.itertuples(index=False)
        ])

        # ----------------------------------------------------
        # 8. AUM FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_aum (
                date_key, fund_house_id, aum_lakh_crore,
                aum_crore, num_schemes
            ) VALUES (?, ?, ?, ?, ?)
        """, [
            (
                normalize_date(r.date),
                house_map[r.fund_house],
                r.aum_lakh_crore,
                r.aum_crore,
                int(r.num_schemes)
            )
            for r in aum.itertuples(index=False)
        ])

        # ----------------------------------------------------
        # 9. SIP FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_sip (
                month_key, sip_inflow_crore,
                active_sip_accounts_crore,
                new_sip_accounts_lakh,
                sip_aum_lakh_crore, yoy_growth_pct
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (
                normalize_date(r.month),
                r.sip_inflow_crore,
                r.active_sip_accounts_crore,
                r.new_sip_accounts_lakh,
                r.sip_aum_lakh_crore,
                None if pd.isna(r.yoy_growth_pct) else r.yoy_growth_pct
            )
            for r in sip.itertuples(index=False)
        ])

        # ----------------------------------------------------
        # 10. CATEGORY INFLOWS FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_category_inflows (
                month_key, category, net_inflow_crore
            ) VALUES (?, ?, ?)
        """, [
            (
                normalize_date(r.month),
                r.category,
                r.net_inflow_crore
            )
            for r in category.itertuples(index=False)
        ])

        # ----------------------------------------------------
        # 11. FOLIO FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_folio (
                month_key, total_folios_crore,
                equity_folios_crore, debt_folios_crore,
                hybrid_folios_crore, others_folios_crore
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (
                normalize_date(r.month),
                r.total_folios_crore,
                r.equity_folios_crore,
                r.debt_folios_crore,
                r.hybrid_folios_crore,
                r.others_folios_crore
            )
            for r in folio.itertuples(index=False)
        ])

        # ----------------------------------------------------
        # 12. BENCHMARK FACT
        # ----------------------------------------------------

        connection.executemany("""
            INSERT INTO fact_benchmark (
                date_key, index_name, close_value
            ) VALUES (?, ?, ?)
        """, [
            (
                normalize_date(r.date),
                r.index_name,
                r.close_value
            )
            for r in benchmark.itertuples(index=False)
        ])

        connection.commit()

        # ----------------------------------------------------
        # 13. VERIFY ALL TABLES
        # ----------------------------------------------------

        print("\nDATABASE TABLE VERIFICATION")
        print("-" * 65)

        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        total_records = 0

        for (table_name,) in tables:
            count = connection.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]

            total_records += count
            print(f"{table_name:<28} {count:>10,} records")

        print("-" * 65)
        print("Tables created:", len(tables))
        print("Total records loaded:", f"{total_records:,}")
        print("Database:", DB_PATH)
        print("\nDATABASE CREATION COMPLETED SUCCESSFULLY")

    except Exception as error:
        connection.rollback()
        print("\nDATABASE CREATION FAILED:", error)
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()
