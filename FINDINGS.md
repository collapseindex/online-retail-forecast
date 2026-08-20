# Findings

Data quality (Q), limitations (L). Every number re-derives from
`scripts/02_audit.py`; dispositions feed the frozen target series in
`scripts/03_series.py`.

## Data quality

### Q1. The two sheets overlap by nine days, byte-identically

Sheet 1 ends 2010-12-09; sheet 2 begins 2010-12-01. The shared window
holds 22,523 rows per sheet, and `EXCEPT ALL` in both directions returns
zero: the overlap is a pure republication. A naive concat double-counts
£377,488 of gross across those nine days.

**Disposition:** corrected. The working table is sheet 1 in full plus
sheet 2 from 2010-12-10 (1,044,848 rows).

### Q2. 11,812 full-row duplicate rows inside the deduped data

Identical on all eight columns including timestamp, carrying £54,228 of
gross (0.26% of total). Two identical lines on one invoice *can* be a
real double purchase entered twice, or an export artifact; the data
cannot adjudicate.

**Disposition:** flagged, kept, and sensitivity-tested: every headline
aggregate is computed with and without them; the frozen series keeps
them and says so.

### Q3. Three invoice populations under one column

Numeric invoices: 1,025,677 rows, +£20.52M (sales). C-prefixed: 19,165
rows, -£1.47M (cancellations/returns). A-prefixed: 6 rows, -£147,614,
all StockCode `B` "Adjust bad debt" with prices to -£53,594: accounting
entries, not commerce.

**Disposition:** C rows kept (returns net against demand); A rows
excluded from all sales and demand figures, disclosed.

### Q4. 3,393 negative-quantity rows on *numeric* invoices

All 3,393 are zero-price, and their descriptions are warehouse notes in
lowercase: "check", "damages", "damaged", "found", "missing", "thrown
away", "?". These are inventory adjustments wearing the sales table's
schema, not cancelled sales.

**Disposition:** excluded from demand units (zero revenue impact by
construction); flagged as a source-system hygiene issue.

### Q5. Zero-price rows and null descriptions

6,024 zero-price rows (5,954 of them with no customer id); all 4,275
null-Description rows are zero-price, no-customer.

**Disposition:** no revenue effect; excluded from unit-demand counts.

### Q6. Admin codes inside the product column

14 non-product stock codes (POST, DOT, M, C2, D, S, B, BANK CHARGES,
ADJUST, ADJUST2, AMAZONFEE, CRUK, TEST001, TEST002): 5,706 rows,
-£73,201 net, including AMAZONFEE at -£221,521 gross and literal test
products ("This is a test product.", 15 rows) living in production data.

**Disposition:** excluded from merchandise revenue and demand by a named
blocklist (auditable in `scripts/03_series.py`); postage and fees are
real money but not product demand.

### Q7. 1,232 stock codes carry conflicting descriptions

Catalog drift: the same code with multiple names over time.

**Disposition:** all product logic keys on StockCode, never Description;
noted for anyone tempted to GROUP BY the name.

### Q8. Absence has structure: Saturdays and holidays

Exactly one Saturday in two years has any data (402 rows); the 31
missing non-Saturday days cluster on Christmas breaks, Easter, and UK
bank holidays. The retailer does not trade Saturdays; the absence is
operations, not data loss.

**Disposition:** weekly aggregation (Mon-Sun) absorbs the closed days;
no imputation.

### Q9. Both edges of the series are partial

The data opens Tuesday 2009-12-01 and ends Friday 2011-12-09 at 12:50,
mid-day and mid-week.

**Disposition:** first and last partial weeks excluded from the modeling
series.

### Q10. A quarter of rows have no customer id, and they are real revenue

235,287 rows (22.5%) with null Customer ID carry £2.57M of gross:
guest/unregistered channel, not junk.

**Disposition:** kept in all revenue and demand figures; excluded only
from customer-level views (which are out of scope anyway).

### Q11. The two largest orders in the dataset are fat-finger pairs

74,215 units (2011-01-18) reversed by a C-invoice 16 minutes later;
80,995 units (2011-12-09) reversed 12 minutes later. Netting them keeps
both legs. A third extreme (19,152 units at £0.10, 2010-02-15) has no
reversal and stands.

**Disposition:** kept (they self-cancel in net revenue); named here by
invoice id because any gross-revenue or units view they would dominate.

## Limitations

- **L1. Two years is two Christmases**: annual seasonality is estimated
  from n=2 cycles; the December peak's *shape* is reliable, its
  amplitude is not.
- **L2. Right-censoring at the edge**: late cancellations of
  November/December 2011 sales may be missing (a C-row after 2011-12-09
  would never appear), so the final weeks' net revenue is a ceiling.
- **L3. One retailer, one channel**: nothing here generalizes beyond
  this business.

## Scorecard

Sweeps run: overlap settlement, full-row duplicates, invoice-population
census, negative-value decision, zero-price and null census, sentinel
scan, description-conflict scan, country census (clean: no casing
splits), calendar absence scan, right-edge check, extreme-outlier ids,
type census (fired at load: mixed-type Invoice and Description).
Phase QA: duplicate detector and write-off detector negative-tested
against planted defects and a constructed-clean control; one known-answer
test. The first QA control was assumed clean and held 28 real
duplicates, which is the checklist's "false-alarm control" box earning
its keep against the auditor's own setup. Instrument checks: one console
mojibake (£ in voucher names) byte-checked and dismissed before it
became a finding.
