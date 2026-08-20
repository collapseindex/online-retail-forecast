# M1 Intake — recorded 2026-08-20

- **Source:** UCI ML Repository dataset 502, Online Retail II,
  https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **License:** CC BY 4.0 (stated on the UCI dataset page)
- **Download:** online+retail+ii.zip, 45,622,418 bytes
  sha256 `572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb`
- **Contents:** one file, online_retail_II.xlsx, two sheets
- **Rows:** Year 2009-2010: 525,461 · Year 2010-2011: 541,910
  (total 1,067,371 raw lines; NOT summable, see overlap below)
- **Spans:** sheet 1: 2009-12-01 07:45 to 2010-12-09 20:01;
  sheet 2: 2010-12-01 08:26 to 2011-12-09 12:50
- **Columns:** Invoice, StockCode, Description, Quantity, InvoiceDate,
  Price, Customer ID, Country

## Flags raised at the door (to be settled in the M3 audit)

1. **The sheets overlap 2010-12-01 to 2010-12-09.** A naive concat
   double-counts up to nine days. Whether the overlap rows are
   byte-identical duplicates is an M3 question.
2. **Mixed-type columns:** Invoice mixes integers with C-prefixed
   cancellation strings; Description holds occasional numeric values.
   Found because the parquet writer refused both columns; cast to
   string at load (scripts/01_load.py).
3. **Missing values at volume:** Customer ID null on 107,927 rows
   (sheet 1) and 135,080 rows (sheet 2), ~20-25%; Description null on
   2,928 / 1,454. Meaning to be decided, not assumed.
