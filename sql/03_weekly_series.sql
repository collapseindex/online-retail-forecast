-- 03: the frozen target series (run after 01_views.sql).
-- Dispositions applied: Q3 (A-invoices out), Q6 (admin codes out),
-- Q9 (partial edge weeks dropped downstream). Q2 duplicates KEPT; the
-- dedup column is the sensitivity check. scripts/03_series.py writes
-- series/weekly_net_revenue.csv from this same logic.
CREATE OR REPLACE VIEW merch AS
  SELECT * FROM u
  WHERE NOT Invoice LIKE 'A%'
    AND StockCode NOT IN ('POST','DOT','M','C2','D','S','B','BANK CHARGES',
                          'ADJUST','ADJUST2','AMAZONFEE','CRUK','TEST001','TEST002');

SELECT date_trunc('week', InvoiceDate) AS week_start,
       ROUND(SUM(Quantity * Price), 2) AS net_revenue,
       SUM(Quantity) AS net_units,
       COUNT(*) AS line_items
FROM merch
GROUP BY 1 ORDER BY 1;
