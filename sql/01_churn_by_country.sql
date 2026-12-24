-- Overall churn, then each country's rate and its gap to the overall rate.
WITH overall AS (SELECT AVG(churned) AS rate FROM customers)
SELECT country, COUNT(*) AS customers, SUM(churned) AS churned,
       ROUND(100.0 * AVG(churned), 1) AS churn_pct,
       ROUND(100.0 * (AVG(churned) - (SELECT rate FROM overall)), 1) AS gap_to_overall_pts
FROM customers GROUP BY country
UNION ALL
SELECT 'All', COUNT(*), SUM(churned), ROUND(100.0 * AVG(churned), 1), 0 FROM customers
ORDER BY churn_pct DESC;
