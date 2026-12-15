# Pipeline Data Retail: Segmentasi Pelanggan

## Masalah
Segmen pelanggan apa saja yang ada dan mana penyumbang pendapatan terbesar?

## Dataset
- Online Retail II, Daqing Chen, UCI (https://doi.org/10.24432/C5CG6D)
- Lisensi CC BY 4.0, diakses 14 Desember 2026
- Periode 01/12/2009 sampai 09/12/2011, satu baris = satu item pada invoice
- Keterbatasan: satu peritel, data lama, sekitar 23% tanpa Customer ID,
  Desember 2011 tidak penuh

## Menjalankan
1. Letakkan online_retail_II.xlsx di data/raw
2. docker compose up -d --build
3. Buka http://localhost:8080 dan trigger sales_pipeline (terjadwal harian)

## Testing
pip install -r requirements.txt, lalu pytest dan ruff check .


## Arsitektur dan Teknologi
Lihat docs/architecture.md. Python, DuckDB, scikit-learn, Airflow, Docker, GitHub Actions.

## Hasil
1.003.213 baris valid, 64.158 dikarantina. Segmen pelanggan utama (1.191 orang)
menyumbang 73,51% pendapatan pelanggan teridentifikasi.