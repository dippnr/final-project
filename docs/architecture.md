```mermaid
flowchart LR
  A[Excel UCI] --> B[Bronze Parquet]
  B --> C[Validasi]
  C --> D[Silver]
  C --> E[Karantina]
  D --> F[Star Schema DuckDB]
  F --> G[RFM dan K-Means]
```
Lineage: nama file per bulan dan kolom source_sheet terbawa sampai fact_sales.
Alur perubahan: commit, push, lint dan unit test, build image dan test DAG,
lalu deploy dengan docker compose up -d --build.