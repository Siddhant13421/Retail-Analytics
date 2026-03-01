"""
run_pipeline.py
Master script — runs the full pipeline end-to-end:
  1. Generate dataset
  2. Clean & preprocess
  3. SQL KPI analysis
  4. Dashboard & charts
  5. Business insights report
"""

import subprocess, sys, time

steps = [
    ("🗂️   Generating dataset",          "generate_data.py"),
    ("🧹  Cleaning & preprocessing",      "data_cleaning.py"),
    ("📊  Running SQL KPI queries",       "sql_analysis.py"),
    ("📈  Building dashboard & charts",   "dashboard.py"),
    ("💡  Generating insights report",    "insights.py"),
]

print("=" * 65)
print("   RETAIL SALES DATA ANALYSIS & BUSINESS INSIGHTS ENGINE")
print("=" * 65)

start_total = time.time()
for label, script in steps:
    print(f"\n{label} ...")
    t0 = time.time()
    result = subprocess.run([sys.executable, script], capture_output=False)
    if result.returncode != 0:
        print(f"\n❌  {script} failed — stopping pipeline.")
        sys.exit(1)
    print(f"   ✔  done ({time.time()-t0:.1f}s)")

elapsed = time.time() - start_total
print(f"\n{'='*65}")
print(f"   ✅  Pipeline complete in {elapsed:.1f}s")
print(f"{'='*65}")
print("\nOutputs:")
print("  data/retail_sales_raw.csv          — 10,500-row raw dataset")
print("  data/retail_sales_clean.csv        — cleaned dataset")
print("  data/retail_sales_completed.csv    — completed orders only")
print("  data/retail_sales.db               — SQLite database")
print("  data/kpi_results/*.csv             — 8 KPI result tables")
print("  reports/business_dashboard.png     — main dashboard")
print("  reports/mom_growth.png             — MoM growth chart")
print("  reports/channel_category_heatmap.png")
print("  reports/return_cancellation.png")
