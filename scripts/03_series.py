"""M3 close: freeze the target series.

Weekly (Mon-Sun) net merchandise revenue, per the FINDINGS dispositions:
Q1 overlap dedupe; Q3 A-invoices excluded, C-invoices netted; Q6 admin
codes excluded by blocklist; Q9 partial first/last weeks dropped.
Q2 in-data duplicates KEPT (sensitivity column shows the without-case).

Writes series/weekly_net_revenue.csv (the frozen modeling artifact) and
prints the pre-registered backtest split.

    python scripts/03_series.py
"""
import duckdb

ADMIN_CODES = [
    "POST", "DOT", "M", "C2", "D", "S", "B", "BANK CHARGES",
    "ADJUST", "ADJUST2", "AMAZONFEE", "CRUK", "TEST001", "TEST002",
]

con = duckdb.connect()
codes = ",".join(f"'{c}'" for c in ADMIN_CODES)
con.sql(f"""
CREATE VIEW u AS
  SELECT * FROM 'data/year_2009-2010.parquet'
  UNION ALL
  SELECT * FROM 'data/year_2010-2011.parquet' WHERE InvoiceDate >= '2010-12-10';
CREATE VIEW merch AS
  SELECT * FROM u
  WHERE NOT Invoice LIKE 'A%'           -- Q3: bad-debt accounting out
    AND StockCode NOT IN ({codes});     -- Q6: admin codes out
""")

weekly = con.sql("""
WITH lines AS (
  SELECT date_trunc('week', InvoiceDate) AS week_start,   -- Monday
         Quantity * Price AS revenue,
         Quantity AS units
  FROM merch
),
dedup_lines AS (
  SELECT date_trunc('week', InvoiceDate) AS week_start,
         Quantity * Price AS revenue
  FROM (SELECT DISTINCT * FROM merch)
)
SELECT l.week_start,
       ROUND(SUM(l.revenue), 2)  AS net_revenue,
       SUM(l.units)              AS net_units,
       COUNT(*)                  AS line_items,
       ROUND((SELECT SUM(d.revenue) FROM dedup_lines d
              WHERE d.week_start = l.week_start), 2) AS net_revenue_dedup
FROM lines l
GROUP BY l.week_start
ORDER BY l.week_start
""").df()

# Q9: drop partial edge weeks (first week starts Tue; last week ends mid-Friday)
full = weekly.iloc[1:-1].reset_index(drop=True)
full.to_csv("series/weekly_net_revenue.csv", index=False)

n = len(full)
holdout = 13
split = full.week_start.iloc[n - holdout]
print(f"weeks (full): {n} | span {full.week_start.iloc[0].date()} .. {full.week_start.iloc[-1].date()}")
print(f"PREREGISTERED SPLIT: train < {split.date()} <= holdout ({holdout} weeks)")
print(f"total net merchandise revenue: {full.net_revenue.sum():,.2f}")
print(f"dup sensitivity, total: {full.net_revenue_dedup.sum():,.2f} "
      f"(delta {full.net_revenue.sum()-full.net_revenue_dedup.sum():,.2f})")
print(full.head(3).to_string(index=False))
print(full.tail(3).to_string(index=False))
