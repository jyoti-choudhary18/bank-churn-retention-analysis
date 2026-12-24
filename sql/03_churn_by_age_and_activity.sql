-- Churn by age band, active against inactive customers.
WITH banded AS (
    SELECT *, CASE WHEN age < 30 THEN '18-29' WHEN age < 45 THEN '30-44'
                   WHEN age <= 60 THEN '45-60' ELSE '61+' END AS age_band
    FROM customers
)
SELECT age_band, COUNT(*) AS customers,
       ROUND(100.0 * AVG(CASE WHEN is_active = 1 THEN churned END), 1) AS active_churn_pct,
       ROUND(100.0 * AVG(CASE WHEN is_active = 0 THEN churned END), 1) AS inactive_churn_pct
FROM banded GROUP BY age_band ORDER BY age_band;
