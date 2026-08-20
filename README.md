# Iowa Liquor Sales + Demand Forecast

*A case study by [Alex Kwon](https://collapseindex.org). Status: SOW
stage; data not yet touched.*

Audit-first sales analysis and a backtested demand forecast of Iowa's
public wholesale spirits purchase records (2012-present, tens of
millions of rows), via the BigQuery public mirror
`bigquery-public-data.iowa_liquor_sales.sales`.

Honesty rules, committed before the data was opened (see the SOW):
baselines first; the train/test split date written down before fitting;
seasonal-naive is the bar; if nothing beats it, that is the result.
Errors reported as MAE in dollars alongside MAPE, never one alone.

## Status

- [x] SOW written (internal repo) before touching data, 2026-08-20
- [x] Checklist copied forward with time-series amendments
- [ ] M1 intake: mirror freshness, license, schema (BigQuery console)
- [ ] M2 extraction (sql/01_extracts.sql -> data/, gitignored)
- [ ] M3 audit dry
- [ ] M4 forecast backtested
- [ ] M5 reports (REPORT.md, report.html, FINDINGS.md, notebook)
- [ ] M6 close-out

## Provenance note

The State of Iowa's own Socrata endpoints for this dataset
(data.iowa.gov, resource m3tr-qhgy) are dead as of 2026-08-20; the
portal migrated and blocks automated access. The BigQuery mirror's
freshness is therefore verified at M1, not assumed.
