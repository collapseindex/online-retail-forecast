-- 02: the M3 audit sweeps (run after 01_views.sql). Each block maps to a
-- FINDINGS.md entry; scripts/02_audit.py runs the same logic with asserts.

-- Q1: is the overlap byte-identical? (both EXCEPT ALL counts must be 0)
WITH a AS (SELECT * FROM s1 WHERE InvoiceDate >= '2010-12-01'),
     b AS (SELECT * FROM s2 WHERE InvoiceDate < '2010-12-10')
SELECT (SELECT COUNT(*) FROM (SELECT * FROM a EXCEPT ALL SELECT * FROM b)) AS a_not_b,
       (SELECT COUNT(*) FROM (SELECT * FROM b EXCEPT ALL SELECT * FROM a)) AS b_not_a;

-- Q2: in-data full-row duplicates and the gross they carry
SELECT SUM(c - 1) AS extra_rows, ROUND(SUM((c - 1) * Quantity * Price), 2) AS extra_gross
FROM (SELECT Quantity, Price, COUNT(*) AS c FROM u
      GROUP BY Invoice, StockCode, Description, Quantity, InvoiceDate, Price, "Customer ID", Country
      HAVING COUNT(*) > 1);

-- Q3: invoice populations (numeric sales / C cancellations / A bad debt)
SELECT CASE WHEN Invoice ~ '^[0-9]+$' THEN 'numeric' ELSE LEFT(Invoice, 1) END AS population,
       COUNT(*) AS n, ROUND(SUM(Quantity * Price), 2) AS gross
FROM u GROUP BY 1 ORDER BY n DESC;

-- Q4: write-offs (negative qty on numeric invoices; all zero-price)
SELECT COUNT(*) AS n, COUNTIF(Price = 0) AS zero_price
FROM u WHERE Quantity < 0 AND Invoice ~ '^[0-9]+$';

-- Q5: zero-price rows / null descriptions
SELECT COUNT(*) AS zero_price_rows, COUNTIF("Customer ID" IS NULL) AS no_customer
FROM u WHERE Price = 0;

-- Q6: admin codes in the product column
SELECT StockCode, MIN(Description) AS example, COUNT(*) AS n,
       ROUND(SUM(Quantity * Price), 2) AS gross
FROM u
WHERE StockCode IN ('POST','DOT','M','C2','D','S','B','BANK CHARGES',
                    'ADJUST','ADJUST2','AMAZONFEE','CRUK','TEST001','TEST002')
GROUP BY StockCode ORDER BY n DESC;

-- Q7: stock codes with conflicting descriptions
SELECT COUNT(*) AS codes_with_conflicts
FROM (SELECT StockCode FROM u WHERE Description IS NOT NULL
      GROUP BY StockCode HAVING COUNT(DISTINCT Description) > 1);

-- Q8: absence structure (Saturdays; missing non-Saturday dates)
SELECT dayname(InvoiceDate) AS dow,
       COUNT(DISTINCT CAST(InvoiceDate AS DATE)) AS trading_days
FROM u GROUP BY 1 ORDER BY trading_days DESC;
WITH d AS (SELECT DISTINCT CAST(InvoiceDate AS DATE) AS dt FROM u),
     cal AS (SELECT CAST(t.r AS DATE) AS dt
             FROM range(DATE '2009-12-01', DATE '2011-12-10', INTERVAL 1 DAY) t(r))
SELECT strftime(cal.dt, '%Y-%m') AS mo, COUNT(*) AS missing_days
FROM cal LEFT JOIN d ON cal.dt = d.dt
WHERE d.dt IS NULL AND dayname(cal.dt) != 'Saturday'
GROUP BY 1 ORDER BY 1;

-- Q10: null Customer ID carries real revenue
SELECT COUNT(*) AS rows_, ROUND(SUM(Quantity * Price)) AS gross
FROM u WHERE "Customer ID" IS NULL;

-- Q11: extreme-quantity purchase/cancel pairs
SELECT Invoice, StockCode, Description, Quantity, Price, InvoiceDate
FROM u WHERE ABS(Quantity) > 19000 ORDER BY InvoiceDate;
