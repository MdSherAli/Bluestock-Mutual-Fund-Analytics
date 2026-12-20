
-- ============================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM
-- DAY 2: 10 BUSINESS ANALYTICAL SQL QUERIES
-- ============================================================

-- 1. Top 10 funds by 3-year return
SELECT
    f.scheme_name,
    f.category,
    p.return_3yr_pct,
    p.risk_grade
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- 2. Average 3-year return by fund category
SELECT
    f.category,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_return_3yr
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
GROUP BY f.category
ORDER BY avg_return_3yr DESC;


-- 3. Direct vs Regular plan comparison
SELECT
    f.category,
    f.plan,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_return_3yr,
    ROUND(AVG(p.expense_ratio_pct), 2) AS avg_expense_ratio
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
GROUP BY f.category, f.plan
ORDER BY f.category, f.plan;


-- 4. Fund houses ranked by total AUM

-- QUERY 4: Latest AUM by Fund House

WITH latest_date AS (
    SELECT MAX(date_key) AS date_key
    FROM fact_aum
)

SELECT
    h.fund_house,
    a.aum_crore AS latest_aum_crore,
    a.num_schemes
FROM fact_aum AS a
JOIN latest_date AS d
    ON a.date_key = d.date_key
JOIN dim_fund_house AS h
    ON a.fund_house_id = h.fund_house_id
ORDER BY a.aum_crore DESC;



-- 5. Monthly SIP inflow trend
SELECT
    month_key,
    sip_inflow_crore,
    yoy_growth_pct
FROM fact_sip
ORDER BY month_key;


-- 6. Category-wise net inflows
SELECT
    category,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore
FROM fact_category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;


-- 7. Investor transaction analysis by transaction type
SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;


-- 8. Portfolio allocation by sector
SELECT
    sector,
    ROUND(SUM(weight_pct), 2) AS total_weight_pct,
    COUNT(*) AS holding_count
FROM fact_portfolio
GROUP BY sector
ORDER BY total_weight_pct DESC;


-- 9. Risk and return comparison
SELECT
    f.scheme_name,
    f.category,
    p.return_3yr_pct,
    p.sharpe_ratio,
    p.sortino_ratio,
    p.std_dev_ann_pct,
    p.max_drawdown_pct,
    p.risk_grade
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
ORDER BY p.sharpe_ratio DESC;


-- 10. Benchmark index performance summary

-- QUERY 10: Benchmark Performance Summary

WITH ranked_data AS (
    SELECT
        index_name,
        date_key,
        close_value,
        ROW_NUMBER() OVER (
            PARTITION BY index_name
            ORDER BY date_key ASC
        ) AS first_rank,
        ROW_NUMBER() OVER (
            PARTITION BY index_name
            ORDER BY date_key DESC
        ) AS last_rank
    FROM fact_benchmark
),

first_values AS (
    SELECT
        index_name,
        date_key AS first_date,
        close_value AS first_close
    FROM ranked_data
    WHERE first_rank = 1
),

last_values AS (
    SELECT
        index_name,
        date_key AS last_date,
        close_value AS last_close
    FROM ranked_data
    WHERE last_rank = 1
)

SELECT
    f.index_name,
    f.first_date,
    l.last_date,
    f.first_close,
    l.last_close,
    ROUND(
        ((l.last_close - f.first_close)
        / f.first_close) * 100,
        2
    ) AS total_return_pct
FROM first_values AS f
JOIN last_values AS l
    ON f.index_name = l.index_name
ORDER BY total_return_pct DESC;

-- ============================================================
-- END OF ANALYTICAL QUERIES
-- ============================================================
