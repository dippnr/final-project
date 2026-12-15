import pandas as pd
import pytest

from src.validation.validate import split


def sample():
    base = {"invoice": "500000", "stock_code": "85123A", "description": "LAMP",
            "quantity": 2, "invoice_date": pd.Timestamp("2010-01-01"),
            "price": 3.0, "customer_id": 1, "country": "France"}
    rows = [base, base, {**base, "invoice": "C500001"},
            {**base, "price": 0.0}, {**base, "stock_code": "POST"}]
    df = pd.DataFrame(rows)
    return df.astype({"invoice": "string", "stock_code": "string", "description": "string"})


def test_karantina_dengan_alasan():
    good, bad = split(sample())
    assert len(good) == 1
    assert list(bad["reject_reason"]) == [
        "duplikat", "pembatalan", "harga_tidak_positif", "bukan_produk"]
    assert good["revenue"].iloc[0] == 6.0


def test_kolom_hilang_ditolak():
    with pytest.raises(ValueError):
        split(sample().drop(columns=["price"]))