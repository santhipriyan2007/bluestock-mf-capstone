-- ============================================
-- Bluestock MF Capstone: 10 Analytical Queries
-- ============================================

-- 1. Top 5 Funds by AUM
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.aum_crore,
    p.return_3yr_pct,
    p.sharpe_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- 2. Average NAV per Month (across all schemes, sample recent 12 months)
SELECT
    d.year,
    d.month,
    ROUND(AVG(n.nav), 2) AS avg_nav,
    COUNT(DISTINCT n.amfi_code) AS active_schemes
FROM fact_nav n
JOIN dim_date d ON n.nav_date = d.date_id
GROUP BY d.year, d.month
ORDER BY d.year DESC, d.month DESC
LIMIT 12;

-- 3. Monthly SIP Inflow & YoY Growth
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM fact_sip_industry
WHERE yoy_growth_pct IS NOT NULL
ORDER BY month DESC
LIMIT 12;

-- 4. Investor Transactions by State (Total Volume & Value)
SELECT
    state,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_amount_cr,
    ROUND(AVG(amount_inr), 2) AS avg_tx_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_cr DESC;

-- 5. Funds with Expense Ratio < 1%
SELECT
    f.scheme_name,
    f.fund_house,
    f.plan,
    f.category,
    f.expense_ratio_pct,
    p.return_3yr_pct
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
WHERE f.expense_ratio_pct < 1.0
ORDER BY f.expense_ratio_pct ASC;

-- 6. Top 5 Risk-Adjusted Funds (by Sharpe Ratio)
SELECT
    f.scheme_name,
    f.category,
    p.return_3yr_pct,
    p.std_dev_ann_pct,
    p.sharpe_ratio,
    p.sortino_ratio,
    p.max_drawdown_pct
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.sharpe_ratio DESC
LIMIT 5;

-- 7. Latest Quarter AUM by Fund House (Top 10 AMCs)
SELECT
    fund_house,
    date,
    aum_lakh_crore,
    aum_crore,
    num_schemes
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC
LIMIT 10;

-- 8. T30 vs B30 City Tier Transaction Breakdown
SELECT
    city_tier,
    transaction_type,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_amount_cr
FROM fact_transactions
GROUP BY city_tier, transaction_type
ORDER BY city_tier, total_amount_cr DESC;

-- 9. Top 10 Equity Sectors by Average Portfolio Weight
SELECT
    sector,
    COUNT(*) AS stock_entries,
    ROUND(AVG(weight_pct), 2) AS avg_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_mkt_value_cr
FROM fact_portfolio
GROUP BY sector
ORDER BY total_mkt_value_cr DESC
LIMIT 10;

-- 10. KYC Status & Payment Mode Summary
SELECT
    kyc_status,
    payment_mode,
    COUNT(*) AS tx_count,
    ROUND(AVG(amount_inr), 2) AS avg_amount_inr
FROM fact_transactions
GROUP BY kyc_status, payment_mode
ORDER BY kyc_status, tx_count DESC;