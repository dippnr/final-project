import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src.ingestion.ingest import ROOT
from src.modeling.build_warehouse import DB

OUT = ROOT / "reports"


def run() -> None:
    OUT.mkdir(exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)
    rfm = con.execute("""
        SELECT f.customer_key,
          date_diff('day', max(d.full_date), (SELECT max(full_date) FROM dim_date)) + 1 AS recency,
          count(DISTINCT f.invoice) AS frequency,
          sum(f.revenue) AS monetary
        FROM fact_sales f JOIN dim_date d USING (date_key)
        WHERE f.customer_key <> -1
        GROUP BY f.customer_key ORDER BY f.customer_key""").df()
    monthly = con.execute("""
        SELECT strftime(d.full_date, '%Y-%m') AS month, sum(f.revenue) AS revenue
        FROM fact_sales f JOIN dim_date d USING (date_key)
        GROUP BY 1 ORDER BY 1""").df()
    con.close()

    x = StandardScaler().fit_transform(np.log1p(rfm[["recency", "frequency", "monetary"]]))
    scores = []
    for k in range(2, 7):
        labels = KMeans(k, n_init=10, random_state=42).fit_predict(x)
        score = silhouette_score(x, labels, sample_size=3000, random_state=42)
        scores.append({"k": k, "silhouette": score})
    pd.DataFrame(scores).to_csv(OUT / "silhouette.csv", index=False)

    rfm["cluster"] = KMeans(4, n_init=10, random_state=42).fit_predict(x)
    order = rfm.groupby("cluster")["monetary"].mean().sort_values(ascending=False).index
    rfm["segment"] = rfm["cluster"].map({c: i + 1 for i, c in enumerate(order)})

    summary = rfm.groupby("segment").agg(
        pelanggan=("customer_key", "count"), recency=("recency", "mean"),
        frequency=("frequency", "mean"), monetary=("monetary", "mean"),
        total_revenue=("monetary", "sum"))
    summary["persen_revenue"] = 100 * summary["total_revenue"] / summary["total_revenue"].sum()

    rfm.to_csv(OUT / "rfm_customers.csv", index=False)
    summary.round(2).to_csv(OUT / "segment_summary.csv")
    print(pd.DataFrame(scores).to_string(index=False))
    print(summary.round(2).to_string())

    for name, data in [("monthly_revenue", monthly.set_index("month")["revenue"]),
                       ("segment_revenue", summary["total_revenue"])]:
        data.plot(kind="bar", figsize=(12, 5), title=name)
        plt.tight_layout()
        plt.savefig(OUT / f"{name}.png")
        plt.close()


if __name__ == "__main__":
    run()