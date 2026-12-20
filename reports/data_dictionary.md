# Bluestock Mutual Fund Analytics Platform
## Database Data Dictionary

**Generated:** 19 December 2026
**Database:** `outputs/bluestock_mf.db`
**Database engine:** SQLite

## 1. Overview

This document describes the tables and columns in the Bluestock Mutual Fund Analytics database.

The database contains dimension tables and fact tables for mutual fund schemes, NAV history, performance, transactions, portfolio holdings, AUM, SIP inflows, category inflows, folio counts and benchmark indices.

## 2. Database Tables

### dim_date

**Record count:** 1,306

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `date_key` | TEXT | No | Yes | Primary identifier |
| `year` | INTEGER | Yes | No | Refer to source dataset and column name for business meaning |
| `month` | INTEGER | Yes | No | Refer to source dataset and column name for business meaning |
| `day` | INTEGER | Yes | No | Refer to source dataset and column name for business meaning |
| `quarter` | INTEGER | Yes | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- No foreign keys defined.

### dim_fund

**Record count:** 40

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `amfi_code` | INTEGER | No | Yes | Primary identifier |
| `fund_house_id` | INTEGER | Yes | No | Foreign key reference |
| `scheme_name` | TEXT | Yes | No | Refer to source dataset and column name for business meaning |
| `category` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `sub_category` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `plan` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `launch_date` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `benchmark` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `expense_ratio_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `exit_load_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `min_sip_amount` | INTEGER | No | No | Refer to source dataset and column name for business meaning |
| `min_lumpsum_amount` | INTEGER | No | No | Refer to source dataset and column name for business meaning |
| `fund_manager` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `risk_category` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `sebi_category_code` | TEXT | No | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `fund_house_id` references `dim_fund_house.fund_house_id`.

### dim_fund_house

**Record count:** 10

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `fund_house_id` | INTEGER | No | Yes | Primary identifier |
| `fund_house` | TEXT | Yes | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- No foreign keys defined.

### fact_aum

**Record count:** 90

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `aum_id` | INTEGER | No | Yes | Primary identifier |
| `date_key` | TEXT | Yes | No | Foreign key reference |
| `fund_house_id` | INTEGER | Yes | No | Foreign key reference |
| `aum_lakh_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `aum_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `num_schemes` | INTEGER | No | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `fund_house_id` references `dim_fund_house.fund_house_id`.
- `date_key` references `dim_date.date_key`.

### fact_benchmark

**Record count:** 8,050

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `benchmark_id` | INTEGER | No | Yes | Primary identifier |
| `date_key` | TEXT | Yes | No | Foreign key reference |
| `index_name` | TEXT | Yes | No | Refer to source dataset and column name for business meaning |
| `close_value` | REAL | Yes | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `date_key` references `dim_date.date_key`.

### fact_category_inflows

**Record count:** 144

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `category_inflow_id` | INTEGER | No | Yes | Primary identifier |
| `month_key` | TEXT | Yes | No | Foreign key reference |
| `category` | TEXT | Yes | No | Refer to source dataset and column name for business meaning |
| `net_inflow_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `month_key` references `dim_date.date_key`.

### fact_folio

**Record count:** 21

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `folio_id` | INTEGER | No | Yes | Primary identifier |
| `month_key` | TEXT | Yes | No | Foreign key reference |
| `total_folios_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `equity_folios_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `debt_folios_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `hybrid_folios_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `others_folios_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `month_key` references `dim_date.date_key`.

### fact_nav

**Record count:** 46,000

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `nav_id` | INTEGER | No | Yes | Primary identifier |
| `amfi_code` | INTEGER | Yes | No | Foreign key reference |
| `date_key` | TEXT | Yes | No | Foreign key reference |
| `nav` | REAL | Yes | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `date_key` references `dim_date.date_key`.
- `amfi_code` references `dim_fund.amfi_code`.

### fact_performance

**Record count:** 40

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `performance_id` | INTEGER | No | Yes | Primary identifier |
| `amfi_code` | INTEGER | Yes | No | Foreign key reference |
| `return_1yr_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `return_3yr_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `return_5yr_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `benchmark_3yr_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `alpha` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `beta` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `sharpe_ratio` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `sortino_ratio` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `std_dev_ann_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `max_drawdown_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `aum_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `expense_ratio_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `morningstar_rating` | INTEGER | No | No | Refer to source dataset and column name for business meaning |
| `risk_grade` | TEXT | No | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `amfi_code` references `dim_fund.amfi_code`.

### fact_portfolio

**Record count:** 322

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `holding_id` | INTEGER | No | Yes | Primary identifier |
| `amfi_code` | INTEGER | Yes | No | Foreign key reference |
| `stock_symbol` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `stock_name` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `sector` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `weight_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `market_value_cr` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `current_price_inr` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `date_key` | TEXT | No | No | Foreign key reference |

**Foreign key relationships:**

- `date_key` references `dim_date.date_key`.
- `amfi_code` references `dim_fund.amfi_code`.

### fact_sip

**Record count:** 48

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `sip_id` | INTEGER | No | Yes | Primary identifier |
| `month_key` | TEXT | Yes | No | Foreign key reference |
| `sip_inflow_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `active_sip_accounts_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `new_sip_accounts_lakh` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `sip_aum_lakh_crore` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `yoy_growth_pct` | REAL | No | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `month_key` references `dim_date.date_key`.

### fact_transactions

**Record count:** 32,778

| Column | Data type | Required | Primary key | Description |
|---|---|---|---|---|
| `transaction_id` | INTEGER | No | Yes | Primary identifier |
| `investor_id` | TEXT | Yes | No | Refer to source dataset and column name for business meaning |
| `date_key` | TEXT | Yes | No | Foreign key reference |
| `amfi_code` | INTEGER | Yes | No | Foreign key reference |
| `transaction_type` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `amount_inr` | INTEGER | No | No | Refer to source dataset and column name for business meaning |
| `state` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `city` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `city_tier` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `age_group` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `gender` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `annual_income_lakh` | REAL | No | No | Refer to source dataset and column name for business meaning |
| `payment_mode` | TEXT | No | No | Refer to source dataset and column name for business meaning |
| `kyc_status` | TEXT | No | No | Refer to source dataset and column name for business meaning |

**Foreign key relationships:**

- `date_key` references `dim_date.date_key`.
- `amfi_code` references `dim_fund.amfi_code`.

## 3. Database Integrity

The database was checked using SQLite integrity checks. The reported integrity result was `ok`, and no foreign key violations were reported during validation.

## 4. Data Quality Notes

- The project contains 10 source CSV datasets.
- The cleaning pipeline checks duplicates, missing values and date validity.
- The SIP dataset contains 12 missing values in `yoy_growth_pct`; these were preserved during cleaning.
- Investor transaction records are simulated project data, not verified real customer transactions.

## 5. Notes

Column descriptions should be interpreted together with the source CSV files and project documentation.
Amounts and percentages use the units indicated by their column names.
