-- M1 intake: run in BigQuery console (sandbox), paste results into intake notes.
-- Source: bigquery-public-data.iowa_liquor_sales.sales
-- 1. Freshness + span + row count (one cheap query)
SELECT
  MIN(date) AS first_date,
  MAX(date) AS last_date,
  COUNT(*) AS row_count
FROM `bigquery-public-data.iowa_liquor_sales.sales`;

-- 2. Schema echo: column names + types come from the table's Schema tab; note them.

-- 3. Grain probe: is invoice_line the grain? Duplicate invoice ids?
SELECT
  COUNT(*) AS rows_,
  COUNT(DISTINCT invoice_and_item_number) AS distinct_invoice_items
FROM `bigquery-public-data.iowa_liquor_sales.sales`;
