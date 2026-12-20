"""Step 1: Clean the Superstore dataset and engineer features."""
import pandas as pd, numpy as np, re

RAW, OUT = "data/superstore_raw.csv", "data/superstore_clean.csv"
df = pd.read_csv(RAW, encoding="latin-1")
print(f"Raw: {df.shape[0]:,} rows x {df.shape[1]} cols")

# 1. Standardize column names -> snake_case lowercase
df.columns = [c.strip().lower() for c in df.columns]

# 2. Parse mixed-format dates. Validated: both formats are month-first
#    (dash style is MM-DD-YYYY too; checked via ship-date gap and order_id year).
def parse(s):
    return pd.to_datetime(s, format="%m/%d/%Y", errors="coerce").fillna(
           pd.to_datetime(s, format="%m-%d-%Y", errors="coerce"))
for c in ["order_date", "ship_date"]:
    df[c] = parse(df[c])

# 3. Validation checks
assert df[["order_date", "ship_date"]].notna().all().all(), "unparsed dates"
df["ship_days"] = (df["ship_date"] - df["order_date"]).dt.days
assert df["ship_days"].between(0, 7).all(), "ship gap outside 0-7 days"
id_year = df["order_id"].str.extract(r"-(\d{4})-")[0].astype(int)
yr_diff = (id_year - df["order_date"].dt.year)
assert yr_diff.between(0, 1).all(), "order_id year inconsistent"
print(f"Date checks passed: ship gap 0-{df.ship_days.max()} days; "
      f"{(yr_diff != 0).sum()} orders on 12/31/2016 carry a 2017 order_id (source quirk, kept)")

# 4. Text hygiene + postal code as 5-char string
for c in df.select_dtypes(include=["object", "string"]).columns:
    df[c] = df[c].str.strip()
df["postal_code"] = df["postal_code"].astype(str).str.zfill(5)

# 5. Duplicates / nulls
print("Nulls:", int(df.isna().sum().sum()),
      "| duplicate rows:", int(df.duplicated().sum()),
      "| duplicate row_id:", int(df.row_id.duplicated().sum()))

# 6. Feature engineering
df["year"] = df.order_date.dt.year
df["month"] = df.order_date.dt.month
df["year_month"] = df.order_date.dt.to_period("M").astype(str)
df["quarter"] = df.order_date.dt.quarter
df["profit_margin"] = (df.profit / df.sales).round(4)
df["is_loss"] = df.profit < 0
df["discount_band"] = pd.cut(df.discount, [-0.01, 0, 0.2, 0.4, 1.0],
                             labels=["No discount", "Low (0-20%)", "Medium (20-40%)", "High (40%+)"])
df["unit_price"] = (df.sales / df.quantity / (1 - df.discount)).round(2)

# 7. Outlier scan (flagged, not removed: large orders are real)
q1, q3 = df.profit.quantile([.25, .75]); iqr = q3 - q1
out = ((df.profit < q1 - 3*iqr) | (df.profit > q3 + 3*iqr))
df["profit_outlier"] = out
print(f"Profit outliers flagged (3xIQR): {out.sum()} rows (kept)")

df.to_csv(OUT, index=False)
print(f"Clean: {df.shape[0]:,} rows x {df.shape[1]} cols -> {OUT}")
print(df.dtypes.to_string())
print(df[["sales", "quantity", "discount", "profit", "ship_days"]].describe().round(2))
