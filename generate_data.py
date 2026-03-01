"""
generate_data.py
Generates a realistic retail sales dataset with 10,000+ records and saves it
to CSV + loads it into a local SQLite database.
"""

import pandas as pd
import numpy as np
import sqlite3
import os

np.random.seed(42)
N = 10_500  # records

# ── Reference data ───────────────────────────────────────────────────────────
CATEGORIES = {
    "Electronics":   ["Laptop", "Smartphone", "Headphones", "Tablet", "Smartwatch"],
    "Clothing":      ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Dress"],
    "Home & Kitchen":["Coffee Maker", "Blender", "Cookware Set", "Vacuum Cleaner", "Air Fryer"],
    "Books":         ["Fiction Novel", "Self-Help Book", "Textbook", "Cookbook", "Biography"],
    "Sports":        ["Yoga Mat", "Dumbbells", "Running Shoes", "Bicycle", "Tennis Racket"],
}
REGIONS   = ["North", "South", "East", "West", "Central"]
CHANNELS  = ["Online", "In-Store", "Mobile App"]
PAYMENT   = ["Credit Card", "Debit Card", "Cash", "UPI", "Net Banking"]
STATUS    = ["Completed", "Completed", "Completed", "Returned", "Cancelled"]  # weighted

PRICE_RANGE = {
    "Electronics":    (200, 1500),
    "Clothing":       (20,  200),
    "Home & Kitchen": (30,  400),
    "Books":          (10,  80),
    "Sports":         (15,  600),
}

# ── Generate base columns ─────────────────────────────────────────────────────
categories = np.random.choice(list(CATEGORIES.keys()), N)
products   = [np.random.choice(CATEGORIES[c]) for c in categories]

prices = np.array([
    round(np.random.uniform(*PRICE_RANGE[c]), 2) for c in categories
])
quantities = np.random.randint(1, 6, N)

# Introduce ~3 % missing values in quantity and ~2 % in price (for cleaning demo)
qty_miss  = np.random.choice(N, int(N * 0.03), replace=False)
price_miss = np.random.choice(N, int(N * 0.02), replace=False)
quantities = quantities.astype(float)
quantities[qty_miss]  = np.nan
prices[price_miss]    = np.nan

dates = pd.date_range("2023-01-01", "2024-12-31", periods=N)
dates_arr = dates.to_numpy().copy()
np.random.shuffle(dates_arr)
dates = pd.DatetimeIndex(dates_arr)

discount_pct = np.random.choice([0, 5, 10, 15, 20], N, p=[0.50, 0.20, 0.15, 0.10, 0.05])

customer_ids = [f"CUST{np.random.randint(1000, 5000):04d}" for _ in range(N)]

df = pd.DataFrame({
    "order_id":       [f"ORD{i+1:05d}" for i in range(N)],
    "customer_id":    customer_ids,
    "order_date":     dates,
    "category":       categories,
    "product":        products,
    "region":         np.random.choice(REGIONS, N),
    "channel":        np.random.choice(CHANNELS, N),
    "payment_method": np.random.choice(PAYMENT, N),
    "quantity":       quantities,
    "unit_price":     prices,
    "discount_pct":   discount_pct,
    "order_status":   np.random.choice(STATUS, N),
})

# Compute revenue (leave NaN rows as NaN — cleaned later)
df["revenue"] = (
    df["quantity"] * df["unit_price"] * (1 - df["discount_pct"] / 100)
).round(2)

# ── Save CSV ──────────────────────────────────────────────────────────────────
os.makedirs("data", exist_ok=True)
df.to_csv("data/retail_sales_raw.csv", index=False)
print(f"✅  Raw CSV saved → data/retail_sales_raw.csv  ({len(df):,} rows)")

# ── Load into SQLite ──────────────────────────────────────────────────────────
conn = sqlite3.connect("data/retail_sales.db")
df.to_sql("sales", conn, if_exists="replace", index=False)

# Create a customers dimension table
customers = (
    df[["customer_id", "region", "channel"]]
    .drop_duplicates("customer_id")
    .rename(columns={"region": "home_region", "channel": "preferred_channel"})
)
customers.to_sql("customers", conn, if_exists="replace", index=False)
conn.close()
print("✅  SQLite DB saved  → data/retail_sales.db  (tables: sales, customers)")
