
-- ============================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM
-- DAY 2: RELATIONAL DATABASE SCHEMA
-- Database: bluestock_mf.db
-- ============================================================

PRAGMA foreign_keys = ON;

-- ============================================================
-- 1. DIMENSION TABLES
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_fund_house (
    fund_house_id INTEGER PRIMARY KEY,
    fund_house TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_fund (
    amfi_code INTEGER PRIMARY KEY,
    fund_house_id INTEGER NOT NULL,
    scheme_name TEXT NOT NULL,
    category TEXT,
    sub_category TEXT,
    plan TEXT,
    launch_date TEXT,
    benchmark TEXT,
    expense_ratio_pct REAL,
    exit_load_pct REAL,
    min_sip_amount INTEGER,
    min_lumpsum_amount INTEGER,
    fund_manager TEXT,
    risk_category TEXT,
    sebi_category_code TEXT,

    FOREIGN KEY (fund_house_id)
        REFERENCES dim_fund_house(fund_house_id)
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key TEXT PRIMARY KEY,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    day INTEGER NOT NULL,
    quarter INTEGER NOT NULL
);

-- ============================================================
-- 2. FUND NAV FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_nav (
    nav_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code INTEGER NOT NULL,
    date_key TEXT NOT NULL,
    nav REAL NOT NULL,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    UNIQUE (amfi_code, date_key)
);

-- ============================================================
-- 3. FUND PERFORMANCE FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_performance (
    performance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code INTEGER NOT NULL,
    return_1yr_pct REAL,
    return_3yr_pct REAL,
    return_5yr_pct REAL,
    benchmark_3yr_pct REAL,
    alpha REAL,
    beta REAL,
    sharpe_ratio REAL,
    sortino_ratio REAL,
    std_dev_ann_pct REAL,
    max_drawdown_pct REAL,
    aum_crore REAL,
    expense_ratio_pct REAL,
    morningstar_rating INTEGER,
    risk_grade TEXT,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    UNIQUE (amfi_code)
);

-- ============================================================
-- 4. INVESTOR TRANSACTIONS FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id TEXT NOT NULL,
    date_key TEXT NOT NULL,
    amfi_code INTEGER NOT NULL,
    transaction_type TEXT,
    amount_inr INTEGER,
    state TEXT,
    city TEXT,
    city_tier TEXT,
    age_group TEXT,
    gender TEXT,
    annual_income_lakh REAL,
    payment_mode TEXT,
    kyc_status TEXT,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

-- ============================================================
-- 5. PORTFOLIO HOLDINGS FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_portfolio (
    holding_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code INTEGER NOT NULL,
    stock_symbol TEXT,
    stock_name TEXT,
    sector TEXT,
    weight_pct REAL,
    market_value_cr REAL,
    current_price_inr REAL,
    date_key TEXT,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

-- ============================================================
-- 6. AUM FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key TEXT NOT NULL,
    fund_house_id INTEGER NOT NULL,
    aum_lakh_crore REAL,
    aum_crore REAL,
    num_schemes INTEGER,

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    FOREIGN KEY (fund_house_id)
        REFERENCES dim_fund_house(fund_house_id),

    UNIQUE (date_key, fund_house_id)
);

-- ============================================================
-- 7. MONTHLY SIP FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_sip (
    sip_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month_key TEXT NOT NULL UNIQUE,
    sip_inflow_crore REAL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh REAL,
    sip_aum_lakh_crore REAL,
    yoy_growth_pct REAL,

    FOREIGN KEY (month_key)
        REFERENCES dim_date(date_key)
);

-- ============================================================
-- 8. CATEGORY INFLOWS FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_category_inflows (
    category_inflow_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month_key TEXT NOT NULL,
    category TEXT NOT NULL,
    net_inflow_crore REAL,

    FOREIGN KEY (month_key)
        REFERENCES dim_date(date_key),

    UNIQUE (month_key, category)
);

-- ============================================================
-- 9. INDUSTRY FOLIO FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_folio (
    folio_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month_key TEXT NOT NULL UNIQUE,
    total_folios_crore REAL,
    equity_folios_crore REAL,
    debt_folios_crore REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL,

    FOREIGN KEY (month_key)
        REFERENCES dim_date(date_key)
);

-- ============================================================
-- 10. BENCHMARK FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_benchmark (
    benchmark_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key TEXT NOT NULL,
    index_name TEXT NOT NULL,
    close_value REAL NOT NULL,

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    UNIQUE (date_key, index_name)
);

-- ============================================================
-- 11. INDEXES FOR QUERY PERFORMANCE
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_nav_fund_date
ON fact_nav(amfi_code, date_key);

CREATE INDEX IF NOT EXISTS idx_transactions_fund
ON fact_transactions(amfi_code);

CREATE INDEX IF NOT EXISTS idx_transactions_date
ON fact_transactions(date_key);

CREATE INDEX IF NOT EXISTS idx_portfolio_fund
ON fact_portfolio(amfi_code);

CREATE INDEX IF NOT EXISTS idx_benchmark_date
ON fact_benchmark(date_key);

CREATE INDEX IF NOT EXISTS idx_aum_date
ON fact_aum(date_key);

-- ============================================================
-- END OF SCHEMA
-- ============================================================
