# The Bar Was Seasonal-Naive

**To:** anyone evaluating a demand forecast, or about to build one
**From:** Alex Kwon, Data Analysis
**Date:** 2026-08-20
**Scope:** Online Retail II in full: 1,067,371 raw invoice lines, 2009-12-01 to 2011-12-09; audit, sales analysis, and a backtested weekly revenue forecast
**Dataset:** [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (UCI ML Repository #502, CC BY 4.0); download sha256-pinned in [INTAKE.md](INTAKE.md)
**Full workings:** [FINDINGS.md](FINDINGS.md) · [sql/](sql/) · [scripts/](scripts/) · frozen series and scores in [series/](series/)

## Executive summary

1. **The forecast's honesty rules were registered before the data was
   opened** (SOW): baselines first, the train/test split written down
   before fitting, seasonal-naive as the bar, errors in pounds and
   percent together. The result honors them: **nothing beat
   seasonal-naive, and that is the finding, not a failure.**
2. **Seasonal-naive forecast the 13-week holdout at MAE £52,948
   (MAPE 20.0%)**; a 4-week moving average, damped-trend Holt, and naive
   landed at 39-47% MAPE. The holdout is the Sep-Nov 2011 Christmas
   ramp; only the seasonal method knows Christmas exists.
3. **The audit changed the number being forecast.** A nine-day
   byte-identical overlap between the file's two sheets (£377k
   double-count), six bad-debt accounting rows (-£147,614), 14 admin
   codes posing as products (Amazon fees, bank charges, literal test
   products), and 3,393 zero-priced warehouse write-offs were all
   removed or excluded, with dispositions, before "weekly net revenue"
   meant anything.
4. **The business under the data**: £18.42M net merchandise revenue
   over 102 full weeks; UK 85.5% of it; merchandise returns 3.65% of
   gross; a long tail (top 10 of 5,291 products carry only 7.6% of
   revenue); Nov-Dec carries ~21-24% of the year; peak week 2011-11-14
   at £370,687.
5. **The one lead worth pursuing next**: seasonal-naive under-forecast
   the holdout total by 9.2% (£3.22M vs £3.55M actual), which is the
   year-over-year growth it cannot see. A growth-scaled seasonal
   baseline would likely win, and is reported here as future work
   rather than quietly added after seeing the holdout.

## Corrections and dispositions

| finding | disposition |
|---|---|
| Two sheets overlap 2010-12-01..09, byte-identically (22,523 rows, £377k) | deduped losslessly: sheet 1 + sheet 2 from 12-10 |
| 11,812 full-row duplicates inside the data (£54k, 0.29%) | kept; per-week dedup sensitivity column published |
| 6 "A"-invoice bad-debt rows (-£147,614) | excluded: accounting, not commerce |
| 3,393 negative-qty, zero-price warehouse notes ("damages", "found") | excluded from units; zero revenue impact |
| 14 admin stock codes (POST, AMAZONFEE, BANK CHARGES, TEST001...) | excluded by named blocklist |
| 1,232 stock codes with conflicting descriptions | all product logic keys on StockCode |
| 74,215- and 80,995-unit orders | fat-finger pairs, cancelled 12-16 min later; kept, self-cancelling |
| Console showed "�" in voucher names | byte-checked: valid £ (U+00A3); instrument artifact, not a finding |

## The backtest

Frozen target: weekly (Mon-Sun) net merchandise revenue, 102 full
weeks (partial edge weeks dropped). Pre-registered split: train <
2011-09-05 (89 weeks), holdout = final 13 weeks.

| method | MAE (£) | MAPE |
|---|--:|--:|
| **seasonal-naive** (this week last year) | **52,948** | **20.0%** |
| moving average (last 4 training weeks) | 114,202 | 39.1% |
| Holt, damped trend | 128,101 | 44.4% |
| naive (last training week) | 135,199 | 47.2% |

Honesty notes. Seasonal Holt-Winters with a 52-week period needs at
least two full cycles; training has 89 weeks, so the seasonal variant
is infeasible *by construction*, and the ETS slot went to damped-trend
Holt (hand-rolled, ~15 lines, grid-fit on training one-step MAE only;
no dependency, no black box). A leakage guard asserts seasonal-naive's
source weeks sit inside training. The 20% MAPE bar is what any future
model on this series must beat, out of sample, to claim anything.

## What we cannot conclude

- Annual seasonality rests on **two Christmases** (n=2 cycles): the
  peak's shape is reliable, its amplitude is not.
- The final weeks' net revenue is a **ceiling**: cancellations of late
  2011 sales that arrived after 2011-12-09 do not exist in the file.
- Whether the 11,812 in-data duplicates are re-entries or artifacts
  (bounded either way at 0.29% of revenue).
- Anything beyond this one retailer and channel.

## Appendix: definitions

Net merchandise revenue = sum of Quantity x Price over merchandise rows
(named admin codes and A-invoices excluded), cancellations (C-invoices)
netted. Weeks are Mon-Sun, `date_trunc('week', ...)`. MAE and MAPE are
computed on the 13 holdout weeks against the frozen series. Every
number re-derives from `scripts/02_audit.py`, `scripts/03_series.py`,
and `scripts/04_forecast.py`; the same logic is runnable as SQL in
`sql/01-03`.

## Citing this work

> Kwon, A. (2026). The Bar Was Seasonal-Naive: an audit-first sales
> analysis and demand forecast of Online Retail II.
> https://github.com/collapseindex/online-retail-forecast

Disclosure: AI-assisted implementation; methodology and validation
framework developed in prior research; every figure recomputed from raw
data by the runnable code in this repository.
License: this report is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
the code in this repository is Apache-2.0.
Machine-readable metadata: [CITATION.cff](CITATION.cff). All case studies:
[collapseindex.org/#case-studies](https://collapseindex.org/#case-studies) ·
[github.com/collapseindex](https://github.com/collapseindex).
