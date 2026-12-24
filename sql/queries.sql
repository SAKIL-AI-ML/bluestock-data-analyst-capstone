-- 1. Top 5 funds by AUM
SELECT scheme_name, fund_house, aum_crore
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month
SELECT substr(date, 1, 7) AS month, ROUND(AVG(nav), 2) AS avg_nav
FROM fact_nav
GROUP BY month
ORDER BY month;

-- 3. SIP YoY growth
SELECT month, sip_inflow_crore, yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;

-- 4. Transactions by state
SELECT state, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- 5. Funds with expense_ratio < 1%
SELECT amfi_code, scheme_name, fund_house, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- 6. Average 3Y return by category
SELECT category, ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return
FROM fact_performance
GROUP BY category
ORDER BY avg_3yr_return DESC;

-- 7. Transaction type breakdown
SELECT transaction_type, COUNT(*) AS tx_count, SUM(amount_inr) AS total_inr
FROM fact_transactions
GROUP BY transaction_type;

-- 8. Top 5 fund houses by latest AUM
SELECT fund_house, SUM(aum_crore) AS total_aum_crore
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
GROUP BY fund_house
ORDER BY total_aum_crore DESC
LIMIT 5;

-- 9. High Sharpe ratio Direct plans
SELECT scheme_name, fund_house, sharpe_ratio, return_3yr_pct
FROM fact_performance
WHERE plan = 'Direct'
ORDER BY sharpe_ratio DESC
LIMIT 10;

-- 10. KYC status distribution
SELECT kyc_status, COUNT(*) AS cnt
FROM fact_transactions
GROUP BY kyc_status;