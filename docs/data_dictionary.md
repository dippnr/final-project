| Tabel | Kolom |
|---|---|
| fact_sales | date_key, stock_code, country_key, customer_key, invoice, quantity, price (GBP), revenue, is_outlier, source_sheet |
| dim_date | date_key, full_date, year, month, day_of_week |
| dim_product | stock_code, description |
| dim_country | country_key, country |
| dim_customer | customer_key (-1 = tidak diketahui) |