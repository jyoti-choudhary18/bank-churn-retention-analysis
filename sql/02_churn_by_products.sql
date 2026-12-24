-- Does holding more products mean more loyalty?
SELECT products, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_of_customers_pct,
       ROUND(100.0 * AVG(churned), 1) AS churn_pct
FROM customers GROUP BY products ORDER BY products;
