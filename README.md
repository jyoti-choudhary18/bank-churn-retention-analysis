# Bank Churn and Retention Analysis

Which bank customers leave, and who should a retention team contact first? This project answers that with SQL, customer segments and a churn model, using 10,000 customers in France, Germany and Spain.

**Tools:** SQL (CTEs, window functions), SQLite, Python, Pandas, Scikit-learn, Matplotlib

## Key findings

| Question | Answer |
|---|---|
| How many customers left? | 20.4% overall. Germany lost 32.4%, about double France (16.2%) and Spain (16.7%) |
| Who is most likely to leave? | Inactive customers aged 45-60 with 3 or more products. All 70 of them left |
| Which group matters most? | Inactive customers aged 45-60 with one product. They are 6% of customers but 22% of all churn |
| Do more products mean more loyalty? | Only up to two. Churn is 27.7% with one product, 7.6% with two and 82.7% with three |
| Which segments need attention? | Older customers (36.0% churn) and inactive high-balance customers (28.7%) |
| Can churn be predicted? | A random forest reached a ROC-AUC of 0.855. Class weights raised recall from 46.4% to 70.0% |

![Churn by country](charts/churn_by_country.png)
![Where churn comes from](charts/where_churn_comes_from.png)
![Model trade-off](charts/model_tradeoff.png)

## Recommendations

1. Start with inactive customers aged 45-60 who hold one product. It is a far larger group than the one with the highest churn rate.
2. Test offering a second product to customers who have one, because two-product customers leave least.
3. Find out why customers with 3 or more products leave. Check whether those products were a good fit.
4. Investigate Germany separately, because its churn is high enough to suggest a local cause.

## Method

- **Segments:** K-Means on age, balance, products and activity gives four groups. More clusters scored slightly better, but four are easier for a team to act on. Churn is not used to form the groups.
- **Model:** Random forest tested on 2,000 customers it had not seen. Both versions use the same settings except for class weights.
- **Trade-off:** Higher recall costs precision, which falls from 80.4% to 54.7%. That suits cheap contact such as email, but not expensive offers.
- **Gender is left out** of the model so that outreach does not depend on it.

## Limits

- The data is a single snapshot with no dates, so it cannot show when customers leave or prove what causes it.
- This is a public practice dataset, and its origin is not documented. Treat the findings as a demonstration.
- The group with 100% churn has only 70 customers.

## Run it

```bash
pip install -r requirements.txt
python analyze.py
```

The script writes tables to `results/`, charts to `charts/` and scored customers to `dashboard/customers_scored.csv`, ready for Power BI or Tableau.

## Credits

Data: public "Bank Customer Churn" dataset (also shared as `Churn_Modelling.csv`), listed as public domain by [Maven Analytics](https://mavenanalytics.io/data-playground/bank-customer-churn). Surnames were removed.

Code and write-up developed with AI assistance (Claude).
