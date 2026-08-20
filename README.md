# Online Retail II: Sales + Demand Forecast

*A case study by [Alex Kwon](https://collapseindex.org). Status: audit (M3).*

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
- [ ] M3 audit dry; target series frozen
- [ ] M4 forecast backtested
- [ ] M5 reports (REPORT.md, report.html, FINDINGS.md, notebook)
- [ ] M6 close-out

## Reproduce

Download `online+retail+ii.zip` from the
[UCI repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
into `data/` (gitignored) and run the numbered scripts.
