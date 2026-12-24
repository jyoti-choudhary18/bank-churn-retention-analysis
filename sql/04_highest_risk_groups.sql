-- Rank groups by age band, activity and products. Groups under 30 customers are dropped.
WITH grouped AS (
    SELECT CASE WHEN age < 30 THEN '18-29' WHEN age < 45 THEN '30-44'
                WHEN age <= 60 THEN '45-60' ELSE '61+' END AS age_band,
           CASE is_active WHEN 1 THEN 'active' ELSE 'inactive' END AS activity,
           CASE WHEN products >= 3 THEN '3+' ELSE CAST(products AS TEXT) END AS products,
           COUNT(*) AS customers, SUM(churned) AS churned, AVG(churned) AS rate
    FROM customers GROUP BY 1, 2, 3 HAVING COUNT(*) >= 30
)
SELECT RANK() OVER (ORDER BY rate DESC) AS risk_rank, age_band, activity, products, customers,
       ROUND(100.0 * rate, 1) AS churn_pct,
       ROUND(100.0 * churned / (SELECT SUM(churned) FROM customers), 1) AS share_of_all_churn_pct
FROM grouped ORDER BY risk_rank LIMIT 10;
