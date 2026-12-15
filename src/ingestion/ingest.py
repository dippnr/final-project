import argparse
import json
import logging
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/raw/online_retail_II.xlsx"
CACHE = ROOT / "data/raw/source_cache.parquet"
BRONZE = ROOT / "data/bronze"
STATE = ROOT / "data/state/watermark.json"

log = logging.getLogger("ingestion")


def write_parquet(df: pd.DataFrame, path: Path) -> None:
    """Tulis ke file sementara dulu agar tidak ada file setengah jadi."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, path)


def load_source() -> pd.DataFrame:
    if CACHE.exists() and CACHE.stat().st_mtime >= SOURCE.stat().st_mtime:
        return pd.read_parquet(CACHE)

    log.info("Membaca Excel (beberapa menit, hanya sekali)")
    sheets = pd.read_excel(SOURCE, sheet_name=None)
    df = pd.concat(
        [d.assign(source_sheet=name) for name, d in sheets.items()],
        ignore_index=True,
    )
    df = df.rename(columns={
        "Invoice": "invoice", "StockCode": "stock_code",
        "Description": "description", "Quantity": "quantity",
        "InvoiceDate": "invoice_date", "Price": "price",
        "Customer ID": "customer_id", "Country": "country",
    })
    for col in ["invoice", "stock_code", "description", "country"]:
        df[col] = df[col].astype("string")
    df["customer_id"] = df["customer_id"].astype("Int64")

    write_parquet(df, CACHE)
    return df


def read_watermark() -> str | None:
    if STATE.exists():
        return json.loads(STATE.read_text())["last_month"]
    return None


def save_watermark(month: str) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"last_month": month}))


def run(months: int | None = None) -> list[str]:
    df = load_source()
    period = df["invoice_date"].dt.strftime("%Y-%m")
    last = read_watermark()
    pending = sorted(m for m in period.unique() if last is None or m > last)
    if months:
        pending = pending[:months]

    if not pending:
        log.info("Tidak ada data baru (watermark=%s)", last)

    for month in pending:
        part = df[period == month]
        write_parquet(part, BRONZE / f"sales_{month}.parquet")
        save_watermark(month)
        log.info("Bulan %s: %s baris", month, len(part))

    return pending


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--months", type=int, help="jumlah bulan yang diambil")
    run(parser.parse_args().months)