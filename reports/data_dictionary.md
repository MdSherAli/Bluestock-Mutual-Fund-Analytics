# Bluestock Mutual Fund Analytics Platform
## Database Data Dictionary

**Generated:** 21 December 2026  
**Database:** `outputs/bluestock_mf.db`  
**Database engine:** SQLite  
**Data source:** 10 project CSV datasets

## 1. Overview

This document defines the database tables, columns, data types, business meanings and relationships used in the Bluestock Mutual Fund Analytics Platform.

The database follows a dimensional structure containing fund and date dimensions alongside fact tables for NAV, performance, transactions, portfolio holdings, AUM, SIP inflows, category inflows, folio counts and benchmark indices.

## 2. Database Tables

### dim_date

**Record count:** 1,306  
**Source:** Derived from date columns across the source datasets.

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `date_key` | TEXT | No | Yes | Unique date identifier stored in YYYY-MM-DD format. |
| `year` | INTEGER | Yes | No | Calendar year extracted from the date. |
| `month` | INTEGER | Yes | No | Calendar month number, from 1 to 12. |
| `day` | INTEGER | Yes | No | Day of the month. |
| `quarter` | INTEGER | Yes | No | Calendar quarter, from 1 to 4. |

**Foreign key relationships:**
- No foreign keys defined.

### dim_fund

**Record count:** 40  
**Source:** `01_fund_master.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `amfi_code` | INTEGER | No | Yes | AMFI scheme code identifying a mutual fund scheme. |
| `fund_house_id` | INTEGER | Yes | No | Identifier of the asset management company or fund house. |
| `scheme_name` | TEXT | Yes | No | Official or supplied name of the mutual fund scheme. |
| `category` | TEXT | No | No | Broad classification of the mutual fund scheme. |
| `sub_category` | TEXT | No | No | More specific classification within the fund category. |
| `plan` | TEXT | No | No | Scheme plan classification, such as Direct or Regular where supplied. |
| `launch_date` | TEXT | No | No | Date on which the scheme was launched, as supplied in the source. |
| `benchmark` | TEXT | No | No | Benchmark index associated with the scheme. |
| `expense_ratio_pct` | REAL | No | No | Scheme expense ratio expressed as a percentage. |
| `exit_load_pct` | REAL | No | No | Exit load expressed as a percentage, as supplied in the source. |
| `min_sip_amount` | INTEGER | No | No | Minimum investment amount for a SIP, in INR. |
| `min_lumpsum_amount` | INTEGER | No | No | Minimum lump-sum investment amount, in INR. |
| `fund_manager` | TEXT | No | No | Name of the fund manager, as supplied in the source. |
| `risk_category` | TEXT | No | No | Risk classification assigned to the scheme. |
| `sebi_category_code` | TEXT | No | No | SEBI category code associated with the scheme. |

**Foreign key relationships:**
- `fund_house_id` references `dim_fund_house.fund_house_id`.

### dim_fund_house

**Record count:** 10  
**Source:** `01_fund_master.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `fund_house_id` | INTEGER | No | Yes | Unique identifier assigned to a fund house. |
| `fund_house` | TEXT | Yes | No | Name of the mutual fund house or asset management company. |

**Foreign key relationships:**
- No foreign keys defined.

### fact_aum

**Record count:** 90  
**Source:** `03_aum_by_fund_house.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `aum_id` | INTEGER | No | Yes | Unique identifier for an AUM observation. |
| `date_key` | TEXT | Yes | No | Date associated with the AUM observation. |
| `fund_house_id` | INTEGER | Yes | No | Fund house associated with the AUM observation. |
| `aum_lakh_crore` | REAL | No | No | Assets under management expressed in lakh crore INR. |
| `aum_crore` | REAL | No | No | Assets under management expressed in crore INR. |
| `num_schemes` | INTEGER | No | No | Number of schemes reported for the fund house. |

**Foreign key relationships:**
- `fund_house_id` references `dim_fund_house.fund_house_id`.
- `date_key` references `dim_date.date_key`.

### fact_benchmark

**Record count:** 8,050  
**Source:** `10_benchmark_indices.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `benchmark_id` | INTEGER | No | Yes | Unique identifier for a benchmark observation. |
| `date_key` | TEXT | Yes | No | Date of the benchmark observation. |
| `index_name` | TEXT | Yes | No | Name of the benchmark market index. |
| `close_value` | REAL | Yes | No | Closing index value recorded for the date. |

**Foreign key relationships:**
- `date_key` references `dim_date.date_key`.

### fact_category_inflows

**Record count:** 144  
**Source:** `05_category_inflows.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `category_inflow_id` | INTEGER | No | Yes | Unique identifier for a category inflow observation. |
| `month_key` | TEXT | Yes | No | Date key representing the reporting month. |
| `category` | TEXT | Yes | No | Mutual fund category associated with the inflow. |
| `net_inflow_crore` | REAL | No | No | Net fund inflow expressed in crore INR. |

**Foreign key relationships:**
- `month_key` references `dim_date.date_key`.

### fact_folio

**Record count:** 21  
**Source:** `06_industry_folio_count.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `folio_id` | INTEGER | No | Yes | Unique identifier for a folio-count observation. |
| `month_key` | TEXT | Yes | No | Date key representing the reporting month. |
| `total_folios_crore` | REAL | No | No | Total folio count expressed in crore. |
| `equity_folios_crore` | REAL | No | No | Equity folio count expressed in crore. |
| `debt_folios_crore` | REAL | No | No | Debt folio count expressed in crore. |
| `hybrid_folios_crore` | REAL | No | No | Hybrid folio count expressed in crore. |
| `others_folios_crore` | REAL | No | No | Other-category folio count expressed in crore. |

**Foreign key relationships:**
- `month_key` references `dim_date.date_key`.

### fact_nav

**Record count:** 46,000  
**Source:** `02_nav_history.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `nav_id` | INTEGER | No | Yes | Unique identifier for a NAV observation. |
| `amfi_code` | INTEGER | Yes | No | AMFI scheme code identifying the mutual fund scheme. |
| `date_key` | TEXT | Yes | No | Date on which the NAV was recorded. |
| `nav` | REAL | Yes | No | Net Asset Value of the scheme for the specified date. |

**Foreign key relationships:**
- `date_key` references `dim_date.date_key`.
- `amfi_code` references `dim_fund.amfi_code`.

### fact_performance

**Record count:** 40  
**Source:** `07_scheme_performance.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `performance_id` | INTEGER | No | Yes | Unique identifier for a scheme performance record. |
| `amfi_code` | INTEGER | Yes | No | AMFI scheme code identifying the mutual fund scheme. |
| `return_1yr_pct` | REAL | No | No | Scheme return over one year, expressed as a percentage. |
| `return_3yr_pct` | REAL | No | No | Scheme return over three years, expressed as a percentage. |
| `return_5yr_pct` | REAL | No | No | Scheme return over five years, expressed as a percentage. |
| `benchmark_3yr_pct` | REAL | No | No | Three-year benchmark return, expressed as a percentage. |
| `alpha` | REAL | No | No | Alpha performance measure supplied by the source dataset. |
| `beta` | REAL | No | No | Beta measure indicating sensitivity to benchmark movements. |
| `sharpe_ratio` | REAL | No | No | Risk-adjusted return measure using total volatility. |
| `sortino_ratio` | REAL | No | No | Risk-adjusted return measure using downside volatility. |
| `std_dev_ann_pct` | REAL | No | No | Annualised standard deviation expressed as a percentage. |
| `max_drawdown_pct` | REAL | No | No | Maximum observed peak-to-trough decline, expressed as a percentage. |
| `aum_crore` | REAL | No | No | Scheme assets under management expressed in crore INR. |
| `expense_ratio_pct` | REAL | No | No | Scheme expense ratio expressed as a percentage. |
| `morningstar_rating` | INTEGER | No | No | Morningstar rating value supplied by the source dataset. |
| `risk_grade` | TEXT | No | No | Risk grade assigned to the scheme in the source dataset. |

**Foreign key relationships:**
- `amfi_code` references `dim_fund.amfi_code`.

### fact_portfolio

**Record count:** 322  
**Source:** `09_portfolio_holdings.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `holding_id` | INTEGER | No | Yes | Unique identifier for a portfolio holding record. |
| `amfi_code` | INTEGER | Yes | No | AMFI scheme code identifying the mutual fund scheme. |
| `stock_symbol` | TEXT | No | No | Stock market symbol of the portfolio holding. |
| `stock_name` | TEXT | No | No | Name of the stock or security held. |
| `sector` | TEXT | No | No | Industry sector associated with the holding. |
| `weight_pct` | REAL | No | No | Holding weight in the portfolio, expressed as a percentage. |
| `market_value_cr` | REAL | No | No | Market value of the holding expressed in crore INR. |
| `current_price_inr` | REAL | No | No | Current or reported security price in INR. |
| `date_key` | TEXT | No | No | Date associated with the portfolio holding record. |

**Foreign key relationships:**
- `date_key` references `dim_date.date_key`.
- `amfi_code` references `dim_fund.amfi_code`.

### fact_sip

**Record count:** 48  
**Source:** `04_monthly_sip_inflows.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `sip_id` | INTEGER | No | Yes | Unique identifier for a monthly SIP observation. |
| `month_key` | TEXT | Yes | No | Date key representing the reporting month. |
| `sip_inflow_crore` | REAL | No | No | Monthly SIP inflow expressed in crore INR. |
| `active_sip_accounts_crore` | REAL | No | No | Active SIP account count expressed in crore. |
| `new_sip_accounts_lakh` | REAL | No | No | New SIP account count expressed in lakh. |
| `sip_aum_lakh_crore` | REAL | No | No | SIP assets under management expressed in lakh crore INR. |
| `yoy_growth_pct` | REAL | No | No | Year-over-year growth rate expressed as a percentage. |

**Foreign key relationships:**
- `month_key` references `dim_date.date_key`.

### fact_transactions

**Record count:** 32,778  
**Source:** `08_investor_transactions.csv`

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `transaction_id` | INTEGER | No | Yes | Unique identifier for an investor transaction record. |
| `investor_id` | TEXT | Yes | No | Identifier assigned to the investor in the project dataset. |
| `date_key` | TEXT | Yes | No | Date on which the transaction was recorded. |
| `amfi_code` | INTEGER | Yes | No | AMFI scheme code associated with the transaction. |
| `transaction_type` | TEXT | No | No | Standardised transaction classification: SIP, Lumpsum or Redemption. |
| `amount_inr` | INTEGER | No | No | Transaction amount expressed in INR. |
| `state` | TEXT | No | No | State associated with the investor transaction record. |
| `city` | TEXT | No | No | City associated with the investor transaction record. |
| `city_tier` | TEXT | No | No | City-tier classification supplied in the dataset. |
| `age_group` | TEXT | No | No | Investor age-group category supplied in the dataset. |
| `gender` | TEXT | No | No | Gender category supplied in the dataset. |
| `annual_income_lakh` | REAL | No | No | Annual income expressed in lakh INR. |
| `payment_mode` | TEXT | No | No | Payment method recorded for the transaction. |
| `kyc_status` | TEXT | No | No | KYC status, standardised as Verified or Pending. |

**Foreign key relationships:**
- `date_key` references `dim_date.date_key`.
- `amfi_code` references `dim_fund.amfi_code`.

## 3. Database Integrity

The database was validated using SQLite integrity checks.

- SQLite integrity result: `ok`.
- Foreign key violations reported during validation: 0.
- All 10 source CSV row counts matched their corresponding loaded database tables.
- The database contains 12 tables.

## 4. Data Quality Notes

- The project uses 10 source CSV datasets.
- Cleaning includes duplicate checks, date conversion, text standardisation and numeric validation.
- NAV values were checked for missing and non-positive values.
- Transaction types were standardised to SIP, Lumpsum and Redemption.
- Transaction amounts were validated to be positive.
- KYC status values were standardised to Verified and Pending.
- Expense ratios were checked against the project validation range of 0.1% to 2.5%.
- Seven observations were flagged for anomaly review. These flags are not confirmed errors, and original values were retained.
- The SIP dataset contains 12 missing values in `yoy_growth_pct`; these were preserved rather than replaced.
- Investor transaction records are simulated project data and are not verified real customer transactions.

## 5. Units and Interpretation

- `_pct` indicates a percentage value.
- `_inr` indicates Indian Rupees.
- `_crore` indicates values expressed in crore.
- `_lakh` indicates values expressed in lakh.
- Date keys use the `YYYY-MM-DD` representation.
- Column definitions describe the fields as represented in the supplied project datasets. They do not independently verify the underlying financial data.

## 6. Source Dataset Reference

| Source file | Database table |
|---|---|
| `01_fund_master.csv` | `dim_fund`, `dim_fund_house` |
| `02_nav_history.csv` | `fact_nav` |
| `03_aum_by_fund_house.csv` | `fact_aum` |
| `04_monthly_sip_inflows.csv` | `fact_sip` |
| `05_category_inflows.csv` | `fact_category_inflows` |
| `06_industry_folio_count.csv` | `fact_folio` |
| `07_scheme_performance.csv` | `fact_performance` |
| `08_investor_transactions.csv` | `fact_transactions` |
| `09_portfolio_holdings.csv` | `fact_portfolio` |
| `10_benchmark_indices.csv` | `fact_benchmark` |