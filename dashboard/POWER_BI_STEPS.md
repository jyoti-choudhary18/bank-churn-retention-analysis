# Build the Power BI dashboard (about one page)

Power BI Desktop runs only on Windows. On a Mac, use app.powerbi.com in a browser with a work or college account, or use Tableau Public.

1. Load `dashboard/customers_scored.csv`.
2. Add these measures:

   Customers = COUNTROWS(customers_scored)
   Churned = SUM(customers_scored[churned])
   Churn Rate = DIVIDE([Churned], [Customers])
   High Risk Customers = CALCULATE([Customers], customers_scored[risk_band] = "High")

3. Format Churn Rate as a percentage.
4. Add these visuals:
   - Cards: Customers, Churned, Churn Rate, High Risk Customers
   - Bar chart: Churn Rate by country
   - Column chart: Churn Rate by products
   - Matrix: age_band in rows, is_active in columns, Churn Rate in values
   - Bar chart: Customers and Churn Rate by segment
   - Slicers: country, segment, risk_band
5. Check the totals: 10,000 customers, 2,037 churned, 20.4% churn, 2,567 high risk.
6. Save a screenshot as `dashboard/dashboard.png`, add it to the repo and show it in the README.
