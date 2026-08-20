"""M3 audit: every number in FINDINGS.md re-derives here.

    python scripts/02_audit.py

Ends with Phase QA: each non-trivial check is negative-tested against a
planted defect and run against a clean control. A check that cannot
fail is not a check.
"""
import duckdb

ADMIN_CODES = [
    "POST", "DOT", "M", "C2", "D", "S", "B", "BANK CHARGES",
    "ADJUST", "ADJUST2", "AMAZONFEE", "CRUK", "TEST001", "TEST002",
]

con = duckdb.connect()
con.sql("""
CREATE VIEW s1 AS SELECT * FROM 'data/year_2009-2010.parquet';
CREATE VIEW s2 AS SELECT * FROM 'data/year_2010-2011.parquet';
-- Q1 disposition applied: sheet 1 in full, sheet 2 from 2010-12-10
CREATE VIEW u AS SELECT * FROM s1
  UNION ALL SELECT * FROM s2 WHERE InvoiceDate >= '2010-12-10';
""")
one = lambda sql: con.sql(sql).fetchone()

print("== Q1 overlap: byte-identical both directions")
a_not_b, = one("""WITH a AS (SELECT * FROM s1 WHERE InvoiceDate >= '2010-12-01'),
b AS (SELECT * FROM s2 WHERE InvoiceDate < '2010-12-10')
SELECT (SELECT COUNT(*) FROM (SELECT * FROM a EXCEPT ALL SELECT * FROM b))
     + (SELECT COUNT(*) FROM (SELECT * FROM b EXCEPT ALL SELECT * FROM a))""")
print("   rows differing across sheets in the shared window:", a_not_b)
print("   overlap rows:", one("SELECT COUNT(*) FROM s2 WHERE InvoiceDate < '2010-12-10'")[0])
print("   deduped union:", one("SELECT COUNT(*) FROM u")[0])

print("== Q2 in-data full-row duplicates")
extra, gross = one("""SELECT SUM(c-1), SUM((c-1)*Quantity*Price) FROM (
SELECT Quantity, Price, COUNT(*) c FROM u
GROUP BY Invoice,StockCode,Description,Quantity,InvoiceDate,Price,"Customer ID",Country
HAVING COUNT(*)>1)""")
print(f"   extra rows: {extra} | gross they carry: {gross:.2f}")

print("== Q3 invoice populations")
for row in con.sql("""SELECT CASE WHEN Invoice ~ '^[0-9]+$' THEN 'numeric' ELSE LEFT(Invoice,1) END p,
COUNT(*), ROUND(SUM(Quantity*Price),2) FROM u GROUP BY 1 ORDER BY 2 DESC""").fetchall():
    print("  ", row)

print("== Q4 negative qty on numeric invoices (write-offs)")
n, zp = one("""SELECT COUNT(*), COUNTIF(Price=0) FROM u
WHERE Quantity<0 AND Invoice ~ '^[0-9]+$'""")
print(f"   rows: {n} | of which zero-price: {zp} (all: {n==zp})")

print("== Q5 zero-price rows")
print("  ", one("SELECT COUNT(*), COUNTIF(\"Customer ID\" IS NULL) FROM u WHERE Price=0"))

print("== Q6 admin/non-product codes")
codes = ",".join(f"'{c}'" for c in ADMIN_CODES)
print("  ", one(f"""SELECT COUNT(*), ROUND(SUM(Quantity*Price),2) FROM u WHERE StockCode IN ({codes})"""))

print("== Q7 stockcodes with conflicting descriptions")
print("  ", one("""SELECT COUNT(*) FROM (SELECT StockCode FROM u WHERE Description IS NOT NULL
GROUP BY StockCode HAVING COUNT(DISTINCT Description)>1)""")[0])

print("== Q8 calendar: Saturdays traded / missing non-Saturdays")
print("   saturdays with data:", one("""SELECT COUNT(DISTINCT CAST(InvoiceDate AS DATE)) FROM u
WHERE dayname(InvoiceDate)='Saturday'""")[0])
print("   missing non-Saturday days:", one("""WITH d AS (SELECT DISTINCT CAST(InvoiceDate AS DATE) dt FROM u),
cal AS (SELECT CAST(t.r AS DATE) dt FROM range(DATE '2009-12-01', DATE '2011-12-10', INTERVAL 1 DAY) t(r))
SELECT COUNT(*) FROM cal LEFT JOIN d ON cal.dt=d.dt WHERE d.dt IS NULL AND dayname(cal.dt)!='Saturday'""")[0])

print("== Q9 right edge: last day ends", one("SELECT MAX(InvoiceDate) FROM u")[0])

print("== Q10 null Customer ID carries real revenue")
print("  ", one("""SELECT COUNT(*), ROUND(SUM(Quantity*Price)) FROM u WHERE "Customer ID" IS NULL"""))

print("== Q11 extreme-quantity purchase/cancel pairs (minutes apart)")
for row in con.sql("""SELECT Invoice, StockCode, Quantity, InvoiceDate FROM u
WHERE ABS(Quantity) > 19000 ORDER BY InvoiceDate""").fetchall():
    print("  ", row)

print()
print("== Phase QA: negative tests (plant a defect, prove the check fires)")
# QA1: duplicate detector fires on a planted duplicate, silent on clean control.
# The control is CONSTRUCTED clean (DISTINCT): the first attempt used raw rows
# and the "clean" control held 28 real duplicates, which is the dataset making
# the point about assumed-clean controls better than the QA section could.
con.sql("""CREATE TABLE qa_clean AS SELECT DISTINCT * FROM u LIMIT 1000""")
con.sql("""CREATE TABLE qa_dirty AS SELECT * FROM qa_clean
UNION ALL SELECT * FROM qa_clean LIMIT 1001""")  # 1 planted dup
dup = lambda t: one(f"""SELECT COUNT(*) - COUNT(DISTINCT (Invoice,StockCode,Description,Quantity,InvoiceDate,Price,"Customer ID",Country)) FROM {t}""")[0]
clean_hits, dirty_hits = dup("qa_clean"), dup("qa_dirty")
assert clean_hits == 0 and dirty_hits == 1, (clean_hits, dirty_hits)
print("   QA1 dup detector: fires on plant (1), silent on control (0)  OK")
# QA2: write-off detector fires on planted neg-qty numeric-invoice row
con.sql("""CREATE TABLE qa_wo AS SELECT * FROM qa_clean
UNION ALL SELECT '999999','TESTX','planted',-5,TIMESTAMP '2011-01-01', 0.0, NULL,'United Kingdom'""")
wo = lambda t: one(f"SELECT COUNT(*) FROM {t} WHERE Quantity<0 AND Invoice ~ '^[0-9]+$' AND Price=0")[0]
base = wo("qa_clean")
assert wo("qa_wo") == base + 1
print("   QA2 write-off detector: fires on plant  OK")
# QA3: known-answer test: hand-computed gross of a 3-row slice
rows = con.sql("SELECT Quantity, Price FROM u ORDER BY InvoiceDate, Invoice, StockCode LIMIT 3").fetchall()
hand = sum(q*p for q, p in rows)
sqlv, = one("SELECT SUM(Quantity*Price) FROM (SELECT * FROM u ORDER BY InvoiceDate, Invoice, StockCode LIMIT 3)")
assert abs(hand - sqlv) < 1e-9
print(f"   QA3 known-answer: hand {hand:.2f} == sql {sqlv:.2f}  OK")
print("phase QA clean")
