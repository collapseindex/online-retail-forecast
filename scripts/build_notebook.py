"""Builds online_retail_forecast.ipynb and verifies every code cell runs.

    python scripts/build_notebook.py   (from the repo root)
"""
import json

cells = []
md = lambda t: cells.append(("markdown", t))
code = lambda t: cells.append(("code", t))

md("""# The Bar Was Seasonal-Naive
## Audit-first sales analysis and demand forecast of Online Retail II

The narrative walkthrough of the pipeline in `scripts/01-05` and
`sql/01-03`: every headline number in REPORT.md re-derives here. Data:
[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
(UCI #502, CC BY 4.0), loaded to parquet by `scripts/01_load.py`.

The honesty rules were registered in the SOW **before the data was
opened**: baselines first, the train/test split written down before
fitting, seasonal-naive as the bar, MAE in pounds + MAPE together.""")

code('''import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect()
con.sql("""
CREATE VIEW s1 AS SELECT * FROM 'data/year_2009-2010.parquet';
CREATE VIEW s2 AS SELECT * FROM 'data/year_2010-2011.parquet';
CREATE VIEW u AS SELECT * FROM s1
  UNION ALL SELECT * FROM s2 WHERE InvoiceDate >= '2010-12-10';
""")
print(con.sql("SELECT COUNT(*) AS rows_, MIN(InvoiceDate) AS mn, MAX(InvoiceDate) AS mx FROM u").df().to_string(index=False))''')

md("""## The audit's headline: the file overlaps itself

Sheet 1 ends 2010-12-09; sheet 2 begins 2010-12-01. `EXCEPT ALL` in
both directions is empty, so the overlap is a byte-identical
republication and the dedupe above (sheet 1 + sheet 2 from 12-10) is
lossless. A naive concat double-counts nine days.""")

code('''print(con.sql("""WITH a AS (SELECT * FROM s1 WHERE InvoiceDate >= '2010-12-01'),
b AS (SELECT * FROM s2 WHERE InvoiceDate < '2010-12-10')
SELECT (SELECT COUNT(*) FROM b) AS overlap_rows,
  (SELECT ROUND(SUM(Quantity*Price),2) FROM b) AS overlap_gross,
  (SELECT COUNT(*) FROM (SELECT * FROM a EXCEPT ALL SELECT * FROM b))
+ (SELECT COUNT(*) FROM (SELECT * FROM b EXCEPT ALL SELECT * FROM a)) AS rows_differing
""").df().to_string(index=False))''')

md("""## The other findings, in one sweep each

Three invoice populations (numeric sales, C cancellations, A bad-debt
accounting); zero-priced warehouse write-offs on numeric invoices; and
admin codes posing as products. Full evidence and dispositions:
[FINDINGS.md](FINDINGS.md).""")

code('''print(con.sql("""SELECT CASE WHEN Invoice ~ '^[0-9]+$' THEN 'numeric' ELSE LEFT(Invoice,1) END AS population,
COUNT(*) AS n, ROUND(SUM(Quantity*Price),2) AS gross FROM u GROUP BY 1 ORDER BY n DESC""").df().to_string(index=False))
print()
print("write-offs (neg qty, numeric invoice, all zero-price):",
      con.sql("SELECT COUNT(*) FROM u WHERE Quantity<0 AND Invoice ~ '^[0-9]+$'").fetchone()[0])
print("in-data full-row duplicate rows:",
      con.sql("""SELECT COUNT(*) - COUNT(DISTINCT (Invoice,StockCode,Description,Quantity,InvoiceDate,Price,"Customer ID",Country)) FROM u""").fetchone()[0])''')

md("""## Freeze the target series

Weekly (Mon-Sun) net merchandise revenue after dispositions: A-invoices
and 14 named admin codes out, C-invoices netted, partial edge weeks
dropped. This is the series the models see; it was frozen (committed as
`series/weekly_net_revenue.csv`) before any model existed.""")

code('''ADMIN = ['POST','DOT','M','C2','D','S','B','BANK CHARGES',
         'ADJUST','ADJUST2','AMAZONFEE','CRUK','TEST001','TEST002']
codes = ",".join(f"'{c}'" for c in ADMIN)
weekly = con.sql(f"""
SELECT date_trunc('week', InvoiceDate) AS week_start,
       ROUND(SUM(Quantity*Price),2) AS net_revenue
FROM u WHERE NOT Invoice LIKE 'A%' AND StockCode NOT IN ({codes})
GROUP BY 1 ORDER BY 1""").df().iloc[1:-1].reset_index(drop=True)
frozen = pd.read_csv("series/weekly_net_revenue.csv", parse_dates=["week_start"])
assert np.allclose(weekly.net_revenue, frozen.net_revenue), "re-derivation drifted from the frozen series"
print(len(weekly), "full weeks | total", f"{weekly.net_revenue.sum():,.2f}",
      "| matches frozen series: True")''')

md("""## The pre-registered backtest

Split: train < 2011-09-05 (89 weeks), holdout = final 13 weeks (the
Sep-Nov 2011 Christmas ramp). Seasonal Holt-Winters needs two full
52-week cycles and training has 89 weeks, so the ETS slot is
damped-trend Holt, hand-rolled and grid-fit on training one-step MAE
only.""")

code('''SPLIT = pd.Timestamp("2011-09-05"); H = 13; SEASON = 52
y = frozen.net_revenue.to_numpy()
ytr = frozen[frozen.week_start < SPLIT].net_revenue.to_numpy()
yho = frozen[frozen.week_start >= SPLIT].net_revenue.to_numpy()
assert len(yho) == H

def holt_damped(z, alpha, beta, phi, h):
    level, trend = z[0], z[1] - z[0]
    for t in range(1, len(z)):
        prev = level
        level = alpha * z[t] + (1 - alpha) * (prev + phi * trend)
        trend = beta * (level - prev) + (1 - beta) * phi * trend
    return level + np.cumsum(phi ** np.arange(1, h + 1)) * trend

def holt_mae(z, a, b, p):
    level, trend, e = z[0], z[1] - z[0], []
    for t in range(1, len(z)):
        e.append(abs(z[t] - (level + p * trend)))
        prev = level
        level = a * z[t] + (1 - a) * (prev + p * trend)
        trend = b * (level - prev) + (1 - b) * p * trend
    return float(np.mean(e))

best = min(((a, b, p) for a in np.arange(.05, 1, .05)
            for b in np.arange(.05, 1, .05) for p in np.arange(.8, 1, .02)),
           key=lambda g: holt_mae(ytr, *g))
F = {"naive": np.repeat(ytr[-1], H),
     "seasonal_naive": y[len(ytr)-SEASON : len(ytr)-SEASON+H],
     "moving_avg_4": np.repeat(ytr[-4:].mean(), H),
     "holt_damped": holt_damped(ytr, *best, H)}
assert len(ytr) - SEASON + H <= len(ytr)  # leakage guard
for name, f in sorted(F.items(), key=lambda kv: np.mean(np.abs(yho - kv[1]))):
    mae = np.mean(np.abs(yho - f)); mape = np.mean(np.abs(yho - f) / yho) * 100
    print(f"{name:15s} MAE {mae:10,.0f}  MAPE {mape:5.1f}%")''')

md("""## The verdict, as registered

**Nothing beat seasonal-naive** (MAE £52,948, MAPE 20.0%), and per the
SOW that is the published finding, not a failure: only the seasonal
method knows Christmas exists. The lead not taken: seasonal-naive
under-forecast the holdout total by 9.2%, the year-over-year growth it
cannot see; a growth-scaled seasonal baseline is future work rather
than a post-hoc addition, because it was not pre-registered.

*Audit method: the same checklist as the
[e-commerce](https://github.com/collapseindex/ecommerce-case-study),
[MovieLens](https://github.com/collapseindex/movielens-case-study), and
[ACNH](https://github.com/collapseindex/acnh-villager-audit) case
studies, extended with time-series and forecasting boxes. Analysis:
Alex Kwon.*""")


def build():
    nb = {"nbformat": 4, "nbformat_minor": 5,
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python", "version": "3.13"}},
          "cells": []}
    for kind, text in cells:
        c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
        if kind == "code":
            c.update({"execution_count": None, "outputs": []})
        nb["cells"].append(c)
    with open("online_retail_forecast.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("wrote notebook,", len(nb["cells"]), "cells")


def verify():
    src = "\n\n".join(t for k, t in cells if k == "code")
    exec(compile(src, "notebook_cells", "exec"), {})
    print("--- all cells ran clean ---")


if __name__ == "__main__":
    build()
    verify()
