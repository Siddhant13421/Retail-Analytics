"""
insights.py
Reads all KPI CSVs and prints a structured business insights report to the
terminal — mirrors the kind of summary you'd present to a stakeholder.
"""

import pandas as pd
import textwrap

SEP = "─" * 65

def section(title: str):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)

# ── Load ──────────────────────────────────────────────────────────────────────
monthly  = pd.read_csv("data/kpi_results/monthly_revenue.csv")
cat      = pd.read_csv("data/kpi_results/category_performance.csv")
region   = pd.read_csv("data/kpi_results/regional_performance.csv")
channel  = pd.read_csv("data/kpi_results/channel_analysis.csv")
products = pd.read_csv("data/kpi_results/top_products.csv")
cust_seg = pd.read_csv("data/kpi_results/customer_segmentation.csv")
ret_canc = pd.read_csv("data/kpi_results/return_cancellation.csv")
qtr      = pd.read_csv("data/kpi_results/quarterly_trend.csv")

# ── Overall KPIs ──────────────────────────────────────────────────────────────
section("EXECUTIVE SUMMARY — OVERALL KPIs")
total_rev  = monthly["total_revenue"].sum()
total_ord  = monthly["total_orders"].sum()
avg_mom    = monthly["mom_growth_pct"].mean()
best_month = monthly.loc[monthly["total_revenue"].idxmax()]
print(f"  Total Revenue (all periods) : ₹{total_rev:>12,.2f}")
print(f"  Total Completed Orders      : {int(total_ord):>12,}")
print(f"  Avg Month-over-Month Growth : {avg_mom:>11.2f}%")
print(f"  Best Month                  : {int(best_month['year'])}-{int(best_month['month']):02d}  "
      f"(₹{best_month['total_revenue']:,.0f})")

# ── Revenue Trends ────────────────────────────────────────────────────────────
section("INSIGHT 1 · REVENUE TRENDS")
y2023 = monthly[monthly["year"]==2023]["total_revenue"].sum()
y2024 = monthly[monthly["year"]==2024]["total_revenue"].sum()
yoy   = (y2024 - y2023) / y2023 * 100
print(f"  2023 Total Revenue : ₹{y2023:>12,.0f}")
print(f"  2024 Total Revenue : ₹{y2024:>12,.0f}")
print(f"  YoY Growth         : {yoy:>11.1f}%")

q_best = qtr.loc[qtr["quarterly_revenue"].idxmax()]
print(f"  Best Quarter       : {int(q_best['year'])} Q{int(q_best['quarter'])} "
      f"(₹{q_best['quarterly_revenue']:,.0f})")

# ── Category Insights ─────────────────────────────────────────────────────────
section("INSIGHT 2 · TOP-PERFORMING CATEGORIES")
for _, row in cat.iterrows():
    bar = "█" * int(row["revenue_share_pct"] / 2)
    print(f"  {row['category']:<18} ₹{row['total_revenue']:>10,.0f}  "
          f"({row['revenue_share_pct']:4.1f}%)  {bar}")

# ── Regional Insights ─────────────────────────────────────────────────────────
section("INSIGHT 3 · REGIONAL PERFORMANCE")
top_reg = region.iloc[0]
bot_reg = region.iloc[-1]
print(f"  Highest Revenue Region : {top_reg['region']} (₹{top_reg['total_revenue']:,.0f})")
print(f"  Lowest  Revenue Region : {bot_reg['region']} (₹{bot_reg['total_revenue']:,.0f})")
print(f"  Gap                    : ₹{top_reg['total_revenue'] - bot_reg['total_revenue']:,.0f}")
print()
print(region[["region","unique_customers","total_orders","avg_order_value"]].to_string(index=False))

# ── Channel Insights ──────────────────────────────────────────────────────────
section("INSIGHT 4 · SALES CHANNEL PERFORMANCE")
top_ch = channel.iloc[0]
print(f"  Leading channel : {top_ch['channel']} "
      f"({top_ch['revenue_share_pct']}% revenue share)")
print()
print(channel[["channel","total_orders","total_revenue","avg_order_value","revenue_share_pct"]].to_string(index=False))

# ── Customer Retention ────────────────────────────────────────────────────────
section("INSIGHT 5 · CUSTOMER RETENTION & SEGMENTATION")
loyal = cust_seg[cust_seg["customer_type"]=="Loyal"].iloc[0]
one   = cust_seg[cust_seg["customer_type"]=="One-Time"].iloc[0]
print(f"  Loyal customers bring {loyal['avg_lifetime_revenue']/one['avg_lifetime_revenue']:.1f}× "
      f"more revenue than one-time buyers.")
print()
print(cust_seg.to_string(index=False))

# ── Return / Cancellation ─────────────────────────────────────────────────────
section("INSIGHT 6 · RETURN & CANCELLATION RATES")
worst_ret = ret_canc.loc[ret_canc["return_rate_pct"].idxmax()]
print(f"  Highest return rate  : {worst_ret['category']} ({worst_ret['return_rate_pct']}%)")
print()
print(ret_canc[["category","return_rate_pct","cancel_rate_pct"]].to_string(index=False))

# ── Recommendations ───────────────────────────────────────────────────────────
section("STRATEGIC RECOMMENDATIONS")
recs = [
    f"1. Focus marketing spend on {cat.iloc[0]['category']} — it drives "
     f"{cat.iloc[0]['revenue_share_pct']}% of revenue.",
    f"2. Invest in retention for one-time buyers in the {bot_reg['region']} "
     f"region — both metrics lag behind.",
    f"3. Boost {top_ch['channel']} channel (already top performer) with "
     f"personalized promotions.",
    f"4. Investigate high return rates in {worst_ret['category']} — "
     f"could indicate product-quality or expectation-mismatch issues.",
    "5. Introduce loyalty tiers to convert 'Occasional' customers into 'Loyal' "
     "buyers — they represent the largest untapped LTV pool.",
]
for r in recs:
    print()
    print(textwrap.fill(f"  {r}", width=65))

print(f"\n{SEP}")
print("  Report complete. Charts available in reports/")
print(SEP)
