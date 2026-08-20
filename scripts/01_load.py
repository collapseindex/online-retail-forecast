"""M2 load: Online Retail II xlsx -> parquet, one file per sheet.

Identifier and text columns are cast explicitly because the raw sheets
mix types: Invoice holds integers and C-prefixed cancellation strings,
and Description holds occasional numeric values. Both breaks were found
by the load itself (pyarrow refused the mixed columns), which is the
type-census check firing at the door.

    pip install pandas openpyxl pyarrow
    python scripts/01_load.py
"""
import time

import pandas as pd

T0 = time.time()
SHEETS = pd.read_excel(
    "data/online_retail_II.xlsx",
    sheet_name=None,
    dtype={"Invoice": str, "StockCode": str},
)
for name, df in SHEETS.items():
    for col in ["Invoice", "StockCode", "Description", "Country"]:
        df[col] = df[col].astype("string")
    out = f"data/{name.replace(' ', '_').lower()}.parquet"
    df.to_parquet(out)
    print(name, df.shape, "->", out)
print(f"done in {time.time() - T0:.0f}s")
