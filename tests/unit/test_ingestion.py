import pandas as pd

from src.ingestion import ingest


def test_rerun_tidak_duplikat(tmp_path, monkeypatch):
    df = pd.DataFrame({"invoice_date": pd.to_datetime(["2010-01-05", "2010-02-05"])})
    monkeypatch.setattr(ingest, "load_source", lambda: df)
    monkeypatch.setattr(ingest, "BRONZE", tmp_path / "bronze")
    monkeypatch.setattr(ingest, "STATE", tmp_path / "state.json")
    assert ingest.run() == ["2010-01", "2010-02"]
    assert ingest.run() == []