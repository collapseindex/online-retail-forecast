# Online Retail II: Sales + Demand Forecast

*A case study by [Alex Kwon](https://collapseindex.org). Status: reports (M5).*

Audit-first sales analysis and a backtested demand forecast of the
Online Retail II dataset (UCI ML Repository #502, CC BY 4.0): every
transaction of a UK online giftware retailer, 2009-12-01 to 2011-12-09,
~1.06M invoice lines.

Honesty rules, committed in the SOW before the data was opened:
baselines first; the train/test split date written down before fitting;
seasonal-naive is the bar; if nothing beats it, that is the result.
Holdout: the final 13 weeks (adapted from 52 at dataset-switch time,
before any data was seen, because the series is only ~105 weeks).
Errors reported as MAE in pounds alongside MAPE, never one alone.

## Status

- [x] SOW written before touching data (2026-08-20; dataset switched
      from Iowa liquor pre-data, discipline intact)
- [x] M1 intake: hashed, spans + license recorded ([INTAKE.md](INTAKE.md));
      flag: **the two sheets overlap 2010-12-01 to 2010-12-09**
- [x] M2 loaded: xlsx -> parquet (scripts/01_load.py); mixed-type Invoice
      and Description columns cast at the door
- [x] M3 audit dry ([FINDINGS.md](FINDINGS.md): Q1-Q11 + Phase QA);
      target series frozen at [series/weekly_net_revenue.csv](series/weekly_net_revenue.csv)
      (102 full weeks, 2009-12-07 .. 2011-11-28, GBP 18,416,294 net merchandise revenue);
      **pre-registered split: train < 2011-09-05, holdout = final 13 weeks**
- [x] M4 forecast backtested (scripts/04_forecast.py): **seasonal-naive
      wins** (MAE GBP 52,948, MAPE 20.0%); moving-avg, damped-trend Holt,
      and naive all lose badly to the Christmas ramp (39-47% MAPE).
      Nothing beat the bar; per the SOW, that is the result. Seasonal
      Holt-Winters was infeasible by construction (89 training weeks <
      2 cycles of 52). Scores: series/backtest_scores.csv
- [ ] M5 reports (REPORT.md, report.html, FINDINGS.md, notebook)
- [ ] M6 close-out

## Reproduce

Download `online+retail+ii.zip` from the
[UCI repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
into `data/` (gitignored), then run the numbered scripts
(`scripts/01_load.py` .. `04_forecast.py`). The SQL behind the audit and
the frozen series is also runnable directly: `sql/01_views.sql`,
`sql/02_audit_sweeps.sql`, `sql/03_weekly_series.sql` (DuckDB, from the
repo root).
