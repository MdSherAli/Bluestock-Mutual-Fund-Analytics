

-- ============================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM
-- DAY 2: 10 ANALYTICAL SQL QUERIES
-- ============================================================

-- 1. Top 5 funds by AUM
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house_id,
    p.aum_crore
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
WHERE p.aum_crore IS NOT NULL
ORDER BY p.aum_crore DESC
LIMIT 5;


-- 2. Average NAV per month
SELECT
    substr(date_key, 1, 7) AS month,
    ROUND(AVG(nav), 4) AS average_nav
FROM fact_nav
GROUP BY substr(date_key, 1, 7)
ORDER BY month;


-- 3. SIP year-over-year growth
SELECT
    current.month_key,
    current.sip_inflow_crore,
    previous.sip_inflow_crore AS previous_year_inflow,
    ROUND(
        (current.sip_inflow_crore - previous.sip_inflow_crore)
        * 100.0 / NULLIF(previous.sip_inflow_crore, 0),
        2
    ) AS calculated_yoy_growth_pct
FROM fact_sip current
LEFT JOIN fact_sip previous
    ON date(previous.month_key) = date(current.month_key, '-1 year')
ORDER BY current.month_key;


-- 4. Investor transactions by state
SELECT
    state,
    COUNT(*) AS total_transactions,
    SUM(amount_inr) AS total_transaction_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC;


-- 5. Funds with expense ratio below 1%
SELECT
    f.amfi_code,
    f.scheme_name,
    f.category,
    f.plan,
    p.expense_ratio_pct
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
WHERE p.expense_ratio_pct < 1.0
ORDER BY p.expense_ratio_pct ASC;


-- 6. Average 3-year return by fund category
SELECT
    f.category,
    ROUND(AVG(p.return_3yr_pct), 2) AS average_3yr_return_pct
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
GROUP BY f.category
ORDER BY average_3yr_return_pct DESC;


-- 7. Direct vs Regular plan performance comparison
SELECT
    f.plan,
    COUNT(*) AS number_of_funds,
    ROUND(AVG(p.return_1yr_pct), 2) AS avg_1yr_return_pct,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_3yr_return_pct,
    ROUND(AVG(p.expense_ratio_pct), 2) AS avg_expense_ratio_pct
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
GROUP BY f.plan
ORDER BY avg_3yr_return_pct DESC;


-- 8. Latest AUM by fund house
WITH latest_date AS (
    SELECT MAX(date_key) AS max_date
    FROM fact_aum
)
SELECT
    fh.fund_house,
    a.aum_crore,
    a.num_schemes,
    a.date_key
FROM fact_aum a
JOIN dim_fund_house fh
    ON a.fund_house_id = fh.fund_house_id
JOIN latest_date ld
    ON a.date_key = ld.max_date
ORDER BY a.aum_crore DESC;


-- 9. Category-wise net inflows
SELECT
    category,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore
FROM fact_category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;


-- 10. Portfolio allocation by sector
SELECT
    sector,
    COUNT(*) AS number_of_holdings,
    ROUND(SUM(weight_pct), 2) AS total_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM fact_portfolio
GROUP BY sector
ORDER BY total_weight_pct DESC;


-- ============================================================
-- END OF DAY 2 ANALYTICAL QUERIES
-- ============================================================
