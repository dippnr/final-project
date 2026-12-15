import logging

import pandas as pd

from src.ingestion.ingest import BRONZE, ROOT, write_parquet

SILVER = ROOT / "data/silver"
QUARANTINE = ROOT / "data/quarantine"
REPORT = ROOT / "reports/quality_report.csv"

# Kontrak data: kolom wajib
REQUIRED = ["invoice", "stock_code", "description", "quantity",
            "invoice_date", "price", "customer_id", "country"]

log = logging.getLogger("validation")


def split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"Kontrak data dilanggar, kolom hilang: {sorted(missing)}")

    reason = pd.Series("", index=df.index)

    def mark(mask, label):
        reason.loc[mask.fillna(False) & (reason == "")] = label

    mark(df.duplicated(subset=REQUIRED), "duplikat")
    mark(df["invoice"].str.upper().str.startswith("C"), "pembatalan")
    mark(df["quantity"] <= 0, "quantity_tidak_positif")
    mark(df["price"] <= 0, "harga_tidak_positif")
    mark(~df["stock_code"].str.fullmatch(r"\d{5}[A-Za-z]*", na=False), "bukan_produk")
    mark(df["invoice_date"].isna() | df["country"].isna(), "kolom_wajib_kosong")

    bad = df[reason != ""].assign(reject_reason=reason[reason != ""])
    good = df[reason == ""].copy()
    good["stock_code"] = good["stock_code"].str.upper()
    good["description"] = good["description"].fillna("UNKNOWN").str.strip()
    good["revenue"] = good["quantity"] * good["price"]
    good["is_outlier"] = (good["quantity"] > 10000) | (good["price"] > 10000)
    return good, bad


def run() -> None:
    rows = []
    for path in sorted(BRONZE.glob("sales_*.parquet")):
        df = pd.read_parquet(path)
        good, bad = split(df)
        write_parquet(good, SILVER / path.name)
        write_parquet(bad, QUARANTINE / path.name)
        counts = bad["reject_reason"].value_counts().to_dict()
        rows.append({"file": path.name, "masuk": len(df), "valid": len(good),
                     "karantina": len(bad), **counts})
        log.info("%s valid=%s karantina=%s", path.name, len(good), len(bad))

    if not rows:
        raise ValueError("Tidak ada data bronze, jalankan ingestion dulu")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).fillna(0).to_csv(REPORT, index=False)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run()