-- 01: working views over the raw parquets (DuckDB; run from repo root)
-- Q1 disposition: sheet 1 in full + sheet 2 from 2010-12-10 (the nine-day
-- overlap is a byte-identical republication; see FINDINGS.md Q1).
CREATE OR REPLACE VIEW s1 AS SELECT * FROM 'data/year_2009-2010.parquet';
CREATE OR REPLACE VIEW s2 AS SELECT * FROM 'data/year_2010-2011.parquet';
CREATE OR REPLACE VIEW u AS
  SELECT * FROM s1
  UNION ALL
  SELECT * FROM s2 WHERE InvoiceDate >= '2010-12-10';
