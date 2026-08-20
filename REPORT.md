# The Bar Was Seasonal-Naive

**To:** anyone evaluating a demand forecast, or about to build one
**From:** Alex Kwon, Data Analysis
**Date:** 2026-08-20
**Scope:** Online Retail II in full: 1,067,371 raw order lines, 2009-12-01 to 2011-12-09; data-quality check, sales analysis, and a weekly revenue forecast graded on held-back weeks
**Dataset:** [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (UCI ML Repository #502, CC BY 4.0); download sha256-pinned in [INTAKE.md](INTAKE.md)
**Full workings:** [FINDINGS.md](FINDINGS.md) · [sql/](sql/) · [scripts/](scripts/) · frozen series and scores in [series/](series/)

## Executive summary

1. **The rules for judging the forecast were written down before the
   data was opened**: simple reference methods first, the test weeks
   chosen in advance and hidden from every model, and errors reported in
   pounds and percent together. The result honors those rules: **the
   simplest seasonal method won, and that is the finding, not a
   failure.**
2. **"Predict the same week as last year" (seasonal-naive) missed the
   13 test weeks by £52,948 per week on average (20.0%)**; a 4-week
   moving average, a trend model, and "repeat last week" missed by
   39-47%. The test period is the Sep-Nov 2011 Christmas ramp, and only
   the seasonal method has any memory of Christmas.
3. **The cleanup changed the number being forecast.** The file's two
   sheets repeat the same nine days of data (£377k that would have been
   counted twice), six accounting entries for unpaid debts (-£147,614),
   14 fee codes posing as products (Amazon fees, bank charges, a literal
   test product), and 3,393 warehouse notes filed as orders were all
   removed or excluded, each with a logged reason, before "weekly
   revenue" meant anything.
4. **The business under the data**: £18.42M in product revenue over
   102 full weeks; the UK is 85.5% of it; returns run 3.65% of sales; a
   long tail (the top 10 of 5,291 products carry only 7.6% of revenue);
   Nov-Dec carries ~21-24% of the year; the biggest week (Nov 14, 2011)
   took in £370,687.
5. **The obvious next idea, deliberately not taken**: the winner still
   under-predicted the test period by 9.2% (£3.22M vs £3.55M actual),
   because the business grew year over year and "same as last year"
   cannot see growth. A growth adjustment would probably win, and it is
   listed as future work rather than quietly added after peeking at the
   answers.

## Problems found, and what was done

| problem found | what was done |
|---|---|
| The two sheets repeat the same nine days as exact copies (22,523 rows, £377k) | removed the repeat; nothing lost |
| 11,812 identical rows inside the data (£54k, 0.29%): real repeats or a glitch, undecidable | kept; numbers also published without them |
| 6 accounting entries for unpaid debts (-£147,614) mixed in with sales | excluded: bookkeeping, not sales |
| 3,393 warehouse notes ("damages", "found") filed as if they were orders | excluded from unit counts; zero revenue impact |
| 14 fee/adjustment codes posing as products (postage, Amazon fees, bank charges, test products) | excluded, by a published list |
| 1,232 product codes whose names changed over time | all product logic uses the code, never the name |
| The two largest "orders" ever (74,215 and 80,995 units) | typos, cancelled 12-16 minutes later; purchase and cancellation cancel out |
| Gift voucher names looked corrupted on screen | checked the raw bytes: the data was fine; the display was wrong |

## How each method scored

The number being forecast: weekly product revenue, 102 full weeks.
The final 13 weeks were set aside in advance, hidden from every method,
and used only for grading; that decision was written down before any
model existed.

| method | avg weekly miss (£) | avg miss (%) |
|---|--:|--:|
| **"same week last year"** (seasonal-naive) | **52,948** | **20.0%** |
| average of the last 4 weeks | 114,202 | 39.1% |
| trend model (damped Holt) | 128,101 | 44.4% |
| "repeat last week" (naive) | 135,199 | 47.2% |

Honesty notes. One planned model (a seasonal smoothing model) needs at
least two full years of history to fit; only 89 weeks of training data
existed, so it was impossible to fit honestly and its slot went to the
simpler trend model (about 15 lines of code, fitted only on training
data; no black box). A built-in check confirms no method ever saw the
test weeks. The 20% bar is what any future model on this series has to
beat, on data it has not seen, to claim anything.

## What we cannot conclude

- The data holds only **two Christmases**, so the holiday pattern's
  shape is trustworthy but its exact size is not.
- The final weeks look slightly better than they really were: any
  cancellations arriving after the file ends are missing.
- Whether the 11,812 identical rows are real purchases or a glitch
  (either way, the difference is 0.29% of revenue).
- Anything beyond this one retailer.

## Appendix: definitions

Product revenue = quantity x price over product rows (the 14 fee codes
and the bad-debt entries excluded), with cancellations subtracted.
Weeks run Monday-Sunday. "Average weekly miss" is the mean absolute
error over the 13 test weeks; the percent version divides each week's
miss by that week's actual. Every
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
