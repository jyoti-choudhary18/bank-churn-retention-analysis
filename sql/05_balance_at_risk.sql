-- How much money left with churned customers in each country?
SELECT country, ROUND(SUM(balance) / 1e6, 1) AS total_balance_m,
       ROUND(SUM(balance * churned) / 1e6, 1) AS churned_balance_m,
       ROUND(100.0 * SUM(balance * churned) / SUM(balance), 1) AS churned_balance_pct
FROM customers GROUP BY country ORDER BY churned_balance_pct DESC;
