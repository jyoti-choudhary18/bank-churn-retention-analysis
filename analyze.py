"""Run the SQL analysis, customer segments and churn model. Usage: python analyze.py"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).parent
BLUE, GREY = "#1F4E79", "#B8C4D0"
SEED = 42


def save_table(table: pd.DataFrame, name: str) -> None:
    table.to_csv(ROOT / "results" / f"{name}.csv", index=False)
    print(f"\n== {name} ==\n{table.to_string(index=False)}")


def save_chart(fig, name: str) -> None:
    for ax in fig.axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "charts" / name, dpi=150)
    plt.close(fig)


def run_sql(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    con = sqlite3.connect(ROOT / "bank.db")
    df.to_sql("customers", con, if_exists="replace", index=False)
    results = {}
    for path in sorted((ROOT / "sql").glob("*.sql")):
        results[path.stem] = pd.read_sql_query(path.read_text(), con)
        save_table(results[path.stem], path.stem)
    con.close()
    return results


def segment(df: pd.DataFrame) -> pd.Series:
    """Four groups from age, balance, products and activity. Churn is not used to form them."""
    features = ["age", "balance", "products", "is_active"]
    scaled = StandardScaler().fit_transform(df[features])
    cluster = pd.Series(KMeans(4, n_init=10, random_state=SEED).fit_predict(scaled), df.index)
    centres = df.groupby(cluster)[features].mean()
    # Name clusters by their averages, so names do not depend on K-Means numbering.
    names = {centres["age"].idxmax(): "Older customers",
             centres["balance"].idxmin(): "Low balance, multi-product"}
    rest = centres.drop(index=list(names))
    names[rest["is_active"].idxmax()] = "Active high-balance"
    names[rest["is_active"].idxmin()] = "Inactive high-balance"
    assert len(names) == 4
    return cluster.map(names)


def forest(class_weight=None) -> RandomForestClassifier:
    return RandomForestClassifier(n_estimators=300, min_samples_leaf=5, class_weight=class_weight,
                                  random_state=SEED, n_jobs=-1)


def main() -> None:
    for folder in ("results", "charts", "dashboard"):
        (ROOT / folder).mkdir(exist_ok=True)
    df = pd.read_csv(ROOT / "data" / "customers.csv")
    assert df["customer_id"].is_unique and not df.isna().any().any()
    sql = run_sql(df)

    df["segment"] = segment(df)
    segments = (df.groupby("segment").agg(
        customers=("churned", "size"), avg_age=("age", "mean"), avg_balance=("balance", "mean"),
        avg_products=("products", "mean"), active_pct=("is_active", "mean"),
        churn_pct=("churned", "mean")).reset_index())
    segments[["active_pct", "churn_pct"]] *= 100
    save_table(segments.round(1).sort_values("churn_pct", ascending=False), "segments")

    # Gender is left out so that outreach does not depend on it.
    X = pd.get_dummies(df.drop(columns=["customer_id", "gender", "segment", "churned"]), dtype=int)
    y = df["churned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED)
    rows = []
    for label, weight in [("Baseline", None), ("With class weights", "balanced")]:
        model = forest(weight).fit(X_train, y_train)
        predicted = model.predict(X_test)
        rows.append({"model": label,
                     "roc_auc": round(roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]), 3),
                     "recall_pct": round(100 * recall_score(y_test, predicted), 1),
                     "precision_pct": round(100 * precision_score(y_test, predicted), 1),
                     "customers_flagged": int(predicted.sum())})
    metrics = pd.DataFrame(rows)
    save_table(metrics, "model_metrics")
    save_table(pd.Series(model.feature_importances_, X.columns).sort_values(ascending=False)
               .round(3).rename("importance").rename_axis("feature").reset_index(),
               "feature_importance")

    # Scores for the dashboard: each customer is scored by a model that never saw them.
    folds = StratifiedKFold(5, shuffle=True, random_state=SEED)
    df["churn_risk_score"] = cross_val_predict(
        forest("balanced"), X, y, cv=folds, method="predict_proba")[:, 1].round(3)
    df["risk_band"] = pd.cut(df["churn_risk_score"], [-0.01, 0.3, 0.5, 1.0],
                             labels=["Low", "Medium", "High"])
    df["age_band"] = pd.cut(df["age"], [17, 29, 44, 60, 120],
                            labels=["18-29", "30-44", "45-60", "61+"])
    df.drop(columns="gender").to_csv(ROOT / "dashboard" / "customers_scored.csv", index=False)
    save_table(df.groupby("risk_band", observed=True)["churned"].agg(["size", "mean"])
               .mul([1, 100]).round(1).reset_index()
               .set_axis(["risk_band", "customers", "actual_churn_pct"], axis=1), "risk_bands")

    t = sql["01_churn_by_country"]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar_label(ax.bar(t["country"], t["churn_pct"],
                        color=[GREY if c == "All" else BLUE for c in t["country"]]),
                 fmt="%.1f%%", padding=2)
    ax.set(title="Germany's churn is about double France and Spain", ylabel="Churn (%)")
    save_chart(fig, "churn_by_country.png")

    t = sql["04_highest_risk_groups"].nlargest(6, "share_of_all_churn_pct")[::-1]
    labels = (t["age_band"] + ", " + t["activity"] + ", " + t["products"] + " product"
              + t["products"].ne("1").map({True: "s", False: ""}))
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bars = ax.barh(labels, t["share_of_all_churn_pct"], color=BLUE)
    ax.bar_label(bars, [f"{s:.0f}% ({r:.0f}% churn)" for s, r in
                        zip(t["share_of_all_churn_pct"], t["churn_pct"])], padding=3)
    ax.set(title="Where churn sits among the ten highest-risk groups",
           xlabel="Share of all churned customers (%)", xlim=(0, 29))
    save_chart(fig, "where_churn_comes_from.png")

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for i, (column, color) in enumerate([("recall_pct", BLUE), ("precision_pct", GREY)]):
        bars = ax.bar([x + 0.38 * i for x in range(2)], metrics[column], 0.36, color=color,
                      label={"recall_pct": "Churners caught (recall)",
                             "precision_pct": "Flags that were right (precision)"}[column])
        ax.bar_label(bars, fmt="%.0f%%", padding=2)
    ax.set(title="Class weights catch more churners, with more false alarms",
           xticks=[0.19, 1.19], xticklabels=metrics["model"], ylim=(0, 105))
    ax.legend(frameon=False, loc="upper right")
    save_chart(fig, "model_tradeoff.png")


if __name__ == "__main__":
    main()
