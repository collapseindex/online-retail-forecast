-- M2 extraction: each SELECT gets saved as CSV (BigQuery: Save results > CSV).
-- Aggregates stay small enough for the local DuckDB/pandas workflow.

-- E1. Statewide daily series (the forecasting spine)
SELECT
  date,
  COUNT(*) AS line_items,
  SUM(sale_dollars) AS sale_dollars,
  SUM(CASE WHEN sale_dollars < 0 THEN sale_dollars ELSE 0 END) AS negative_dollars,
  SUM(bottles_sold) AS bottles_sold,
  SUM(volume_sold_liters) AS liters
FROM `bigquery-public-data.iowa_liquor_sales.sales`
GROUP BY date
ORDER BY date;

-- E2. Category name census over time (instrument-change scan)
SELECT
  EXTRACT(YEAR FROM date) AS yr,
  category,
  category_name,
  COUNT(*) AS n,
  SUM(sale_dollars) AS dollars
FROM `bigquery-public-data.iowa_liquor_sales.sales`
GROUP BY yr, category, category_name
ORDER BY yr, dollars DESC;

-- E3. County census over time (casing/rename drift)
SELECT
  EXTRACT(YEAR FROM date) AS yr,
  county,
  COUNT(*) AS n,
  SUM(sale_dollars) AS dollars
FROM `bigquery-public-data.iowa_liquor_sales.sales`
GROUP BY yr, county
ORDER BY yr, dollars DESC;

-- E4. Row-level audit slice: one mid-size county, one full year
--     (small enough to eyeball, real enough to audit)
SELECT *
FROM `bigquery-public-data.iowa_liquor_sales.sales`
WHERE county = 'Story' AND date BETWEEN '2023-01-01' AND '2023-12-31';

-- E5. Negative-value inventory
SELECT
  EXTRACT(YEAR FROM date) AS yr,
  COUNTIF(sale_dollars < 0) AS neg_dollar_rows,
  COUNTIF(bottles_sold < 0) AS neg_bottle_rows,
  SUM(CASE WHEN sale_dollars < 0 THEN sale_dollars ELSE 0 END) AS neg_dollars
FROM `bigquery-public-data.iowa_liquor_sales.sales`
GROUP BY yr ORDER BY yr;
