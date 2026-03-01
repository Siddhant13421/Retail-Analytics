"""
data_cleaning.py
Loads the raw CSV, performs systematic cleaning & preprocessing with Pandas,
and saves a clean version ready for analysis.
"""

import pandas as pd
import numpy as np

# ── Load ──────────────────────────────────────────────────────────────────────
df = pd.read_csv("data/retail_sales_raw.csv", parse_dates=["order_date"])
print(f"📂  Loaded raw data: {df.shape[0]:,} rows × {df.shape[1]} columns")

# ── 1. Inspect missing values ─────────────────────────────────────────────────
missing = df.isnull().sum()
missing = missing[missing > 0]
print("\n🔍  Missing values before cleaning:")
print(missing.to_string())

# ── 2. Handle missing quantity (impute with category median) ──────────────────
qty_median = df.groupby("category")["quantity"].transform("median")
df["quantity"] = df["quantity"].fillna(qty_median)
print(f"\n✅  quantity: NaNs filled with category median")

# ── 3. Handle missing unit_price (impute with product median) ─────────────────
price_median = df.groupby("product")["unit_price"].transform("median")
df["unit_price"] = df["unit_price"].fillna(price_median)
print("✅  unit_price: NaNs filled with product median")

# ── 4. Recompute revenue after imputation ─────────────────────────────────────
df["revenue"] = (
    df["quantity"] * df["unit_price"] * (1 - df["discount_pct"] / 100)
).round(2)

# ── 5. Remove duplicates ──────────────────────────────────────────────────────
before = len(df)
df.drop_duplicates(subset="order_id", inplace=True)
print(f"✅  Duplicates removed: {before - len(df)}")

# ── 6. Data-type enforcement ──────────────────────────────────────────────────
df["quantity"]     = df["quantity"].astype(int)
df["order_date"]   = pd.to_datetime(df["order_date"])
df["discount_pct"] = df["discount_pct"].astype(float)
print("✅  Dtypes enforced")

# ── 7. Derived time columns (useful for SQL & analysis) ───────────────────────
df["year"]    = df["order_date"].dt.year
df["month"]   = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.strftime("%b")
df["quarter"] = df["order_date"].dt.quarter
df["weekday"] = df["order_date"].dt.day_name()
print("✅  Derived time columns added (year, month, quarter, weekday)")

# ── 8. Outlier check on revenue (IQR method — flag, not remove) ───────────────
Q1, Q3 = df["revenue"].quantile([0.25, 0.75])
IQR = Q3 - Q1
outlier_mask = (df["revenue"] < Q1 - 1.5 * IQR) | (df["revenue"] > Q3 + 1.5 * IQR)
df["is_outlier"] = outlier_mask
print(f"✅  Revenue outliers flagged: {outlier_mask.sum():,} rows")

# ── 9. Filter to Completed orders for KPI analysis ───────────────────────────
df_clean = df.copy()
df_completed = df[df["order_status"] == "Completed"].copy()

# ── 10. Verify no remaining NaNs ─────────────────────────────────────────────
assert df_clean.isnull().sum().sum() == 0, "Still has NaNs!"
print("\n✅  Zero NaNs remaining — dataset is clean.")

# ── Save ──────────────────────────────────────────────────────────────────────
df_clean.to_csv("data/retail_sales_clean.csv", index=False)
df_completed.to_csv("data/retail_sales_completed.csv", index=False)
print(f"\n💾  Saved → data/retail_sales_clean.csv     ({len(df_clean):,} rows)")
print(f"💾  Saved → data/retail_sales_completed.csv ({len(df_completed):,} rows)")

# ── Summary stats ─────────────────────────────────────────────────────────────
print("\n📊  Quick summary (completed orders):")
print(df_completed[["quantity", "unit_price", "discount_pct", "revenue"]].describe().round(2).to_string())
