
-- 1. Top 5 funds by AUM
SELECT scheme_name, fund_house, aum_crore
FROM "07_scheme_performance"
ORDER BY aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month
SELECT strftime('%Y-%m', date) AS month,
       AVG(nav) AS average_nav
FROM "02_nav_history"
GROUP BY strftime('%Y-%m', date)
ORDER BY month;

-- 3. SIP year-over-year growth
SELECT month, sip_inflow_crore, yoy_growth_pct
FROM "04_monthly_sip_inflows"
ORDER BY month;

-- 4. Transactions by state
SELECT state,
       COUNT(*) AS total_transactions,
       SUM(amount_inr) AS total_amount_inr
FROM "08_investor_transactions"
GROUP BY state
ORDER BY total_transactions DESC;

-- 5. Funds with expense ratio below 1%
SELECT scheme_name, fund_house, expense_ratio_pct
FROM "07_scheme_performance"
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct;

-- 6. Number of funds by category
SELECT category, COUNT(*) AS total_funds
FROM "01_fund_master"
GROUP BY category
ORDER BY total_funds DESC;

-- 7. Average 1-year return by fund house
SELECT fund_house, AVG(return_1yr_pct) AS average_1yr_return
FROM "07_scheme_performance"
GROUP BY fund_house
ORDER BY average_1yr_return DESC;

-- 8. Transaction amount by transaction type
SELECT transaction_type,
       COUNT(*) AS transaction_count,
       SUM(amount_inr) AS total_amount_inr
FROM "08_investor_transactions"
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;

-- 9. Top 5 schemes by 3-year return
SELECT scheme_name, fund_house, return_3yr_pct
FROM "07_scheme_performance"
ORDER BY return_3yr_pct DESC
LIMIT 5;

-- 10. Monthly SIP inflow summary
SELECT month, sip_inflow_crore,
       active_sip_accounts_crore,
       new_sip_accounts_lakh
FROM "04_monthly_sip_inflows"
ORDER BY month;
