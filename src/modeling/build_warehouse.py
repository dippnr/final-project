import duckdb

from src.ingestion.ingest import ROOT

DB = ROOT / "data/warehouse/retail.duckdb"
SILVER = ROOT / "data/silver"

TABLES = {
    "dim_date": """SELECT DISTINCT CAST(strftime(invoice_date, '%Y%m%d') AS INTEGER) AS date_key,
        CAST(invoice_date AS DATE) AS full_date, year(invoice_date) AS year,
        month(invoice_date) AS month, dayofweek(invoice_date) AS day_of_week FROM s""",
    "dim_product": """SELECT stock_code, mode(description) AS description
        FROM s GROUP BY stock_code""",
    "dim_country": """SELECT row_number() OVER (ORDER BY country) AS country_key, country
        FROM (SELECT DISTINCT country FROM s)""",
    "dim_customer": "SELECT DISTINCT coalesce(customer_id, -1) AS customer_key FROM s",
    "fact_sales": """SELECT CAST(strftime(s.invoice_date, '%Y%m%d') AS INTEGER) AS date_key,
        s.stock_code, c.country_key, coalesce(s.customer_id, -1) AS customer_key,
        s.invoice, s.quantity, s.price, s.revenue, s.is_outlier, s.source_sheet
        FROM s JOIN dim_country c ON s.country = c.country""",
}


def run() -> int:
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB))
    try:
        source = (SILVER / "*.parquet").as_posix()
        con.execute(f"CREATE TEMP VIEW s AS SELECT * FROM read_parquet('{source}')")
        con.execute("BEGIN")
        for name, query in TABLES.items():
            con.execute(f"CREATE OR REPLACE TABLE {name} AS {query}")
        expected = con.execute("SELECT count(*) FROM s").fetchone()[0]
        actual = con.execute("SELECT count(*) FROM fact_sales").fetchone()[0]
        if expected != actual:
            con.execute("ROLLBACK")
            raise ValueError(f"Jumlah baris beda: silver={expected}, fact={actual}")
        con.execute("COMMIT")
        print("fact_sales:", actual)
        return actual
    finally:
        con.close()


if __name__ == "__main__":
    run()