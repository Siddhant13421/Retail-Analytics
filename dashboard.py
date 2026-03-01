"""
dashboard.py
Generates a comprehensive visual business insights dashboard (saved as PNG)
plus individual charts — ready to present to an interviewer.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import seaborn as sns
import sqlite3
import os

os.makedirs("reports", exist_ok=True)

# ── Style ─────────────────────────────────────────────────────────────────────
PALETTE   = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"]
BG        = "#F8FAFC"
CARD      = "#FFFFFF"
sns.set_theme(style="whitegrid", font="DejaVu Sans")
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": CARD,
                     "axes.spines.top": False, "axes.spines.right": False})

# ── Load data ─────────────────────────────────────────────────────────────────
conn = sqlite3.connect("data/retail_sales.db")

monthly = pd.read_csv("data/kpi_results/monthly_revenue.csv")
cat_perf = pd.read_csv("data/kpi_results/category_performance.csv")
region   = pd.read_csv("data/kpi_results/regional_performance.csv")
channel  = pd.read_csv("data/kpi_results/channel_analysis.csv")
products = pd.read_csv("data/kpi_results/top_products.csv")
cust_seg = pd.read_csv("data/kpi_results/customer_segmentation.csv")
ret_canc = pd.read_csv("data/kpi_results/return_cancellation.csv")

# Build a proper date axis for monthly
monthly["date"] = pd.to_datetime(
    monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2) + "-01"
)

df_clean = pd.read_csv("data/retail_sales_completed.csv", parse_dates=["order_date"])
conn.close()

# ─────────────────────────────────────────────────────────────────────────────
# MAIN DASHBOARD  (3 × 3 grid)
# ─────────────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(22, 18))
fig.patch.set_facecolor(BG)
fig.suptitle("Retail Sales · Business Insights Dashboard",
             fontsize=22, fontweight="bold", y=0.98, color="#1E293B")

gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.35)

# ── KPI Cards row ──────────────────────────────────────────────────────────────
total_rev   = df_clean["revenue"].sum()
total_ord   = df_clean["order_id"].nunique()
avg_order   = df_clean["revenue"].mean()
unique_cust = df_clean["customer_id"].nunique()

kpi_labels  = ["Total Revenue", "Total Orders", "Avg Order Value", "Unique Customers"]
kpi_vals    = [f"₹{total_rev:,.0f}", f"{total_ord:,}", f"₹{avg_order:,.1f}", f"{unique_cust:,}"]
kpi_colors  = PALETTE[:4]

for i, (lbl, val, col) in enumerate(zip(kpi_labels, kpi_vals, kpi_colors)):
    ax = fig.add_subplot(gs[0, i if i < 3 else 2])  # max 3 cols
    if i < 3:
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor(col)
        ax.text(0.5, 0.60, val,  ha="center", va="center", fontsize=20,
                fontweight="bold", color="white", transform=ax.transAxes)
        ax.text(0.5, 0.25, lbl, ha="center", va="center", fontsize=11,
                color="white", alpha=0.9, transform=ax.transAxes)
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

# 4th KPI card
ax4 = fig.add_subplot(gs[0, :])   # re-use full row trick — actually place 4th separately
# Workaround: place 4th in a small inset
ax_kpi4 = fig.add_axes([0.755, 0.73, 0.215, 0.115])
ax_kpi4.set_facecolor(PALETTE[3])
ax_kpi4.text(0.5, 0.60, kpi_vals[3], ha="center", va="center", fontsize=20,
             fontweight="bold", color="white", transform=ax_kpi4.transAxes)
ax_kpi4.text(0.5, 0.25, kpi_labels[3], ha="center", va="center", fontsize=11,
             color="white", alpha=0.9, transform=ax_kpi4.transAxes)
ax_kpi4.set_xticks([]); ax_kpi4.set_yticks([])
for spine in ax_kpi4.spines.values():
    spine.set_visible(False)

# ── 1: Monthly Revenue Trend ──────────────────────────────────────────────────
ax1 = fig.add_subplot(gs[1, :2])
for yr, grp in monthly.groupby("year"):
    ax1.plot(grp["date"], grp["total_revenue"], marker="o", linewidth=2.5,
             label=str(yr), color=PALETTE[0] if yr == 2023 else PALETTE[1])
    ax1.fill_between(grp["date"], grp["total_revenue"], alpha=0.08,
                     color=PALETTE[0] if yr == 2023 else PALETTE[1])
ax1.set_title("Monthly Revenue Trend (2023 vs 2024)", fontweight="bold")
ax1.set_ylabel("Revenue (₹)")
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e3:.0f}K"))
ax1.legend()
ax1.set_xlabel("")

# ── 2: Category Revenue Share (donut) ────────────────────────────────────────
ax2 = fig.add_subplot(gs[1, 2])
wedges, texts, autotexts = ax2.pie(
    cat_perf["total_revenue"], labels=cat_perf["category"],
    autopct="%1.1f%%", colors=PALETTE, startangle=140,
    wedgeprops={"width": 0.55}, pctdistance=0.75,
    textprops={"fontsize": 8}
)
for at in autotexts:
    at.set_fontsize(8)
ax2.set_title("Revenue by Category", fontweight="bold")

# ── 3: Regional Revenue Bar ───────────────────────────────────────────────────
ax3 = fig.add_subplot(gs[2, 0])
bars = ax3.barh(region["region"], region["total_revenue"],
                color=PALETTE, edgecolor="none")
ax3.set_title("Revenue by Region", fontweight="bold")
ax3.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e3:.0f}K"))
ax3.set_xlabel("Total Revenue")
for bar in bars:
    ax3.text(bar.get_width() + 500, bar.get_y() + bar.get_height()/2,
             f"₹{bar.get_width():,.0f}", va="center", fontsize=8)

# ── 4: Top 5 Products ─────────────────────────────────────────────────────────
ax4b = fig.add_subplot(gs[2, 1])
top5 = products.head(5)
ax4b.barh(top5["product"][::-1], top5["total_revenue"][::-1],
          color=PALETTE, edgecolor="none")
ax4b.set_title("Top 5 Products by Revenue", fontweight="bold")
ax4b.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e3:.0f}K"))
ax4b.set_xlabel("Total Revenue")

# ── 5: Customer Segmentation ──────────────────────────────────────────────────
ax5 = fig.add_subplot(gs[2, 2])
seg_colors = [PALETTE[0], PALETTE[1], PALETTE[2]]
bars5 = ax5.bar(cust_seg["customer_type"], cust_seg["avg_lifetime_revenue"],
                color=seg_colors, edgecolor="none", width=0.5)
ax5.set_title("Avg Lifetime Revenue by\nCustomer Segment", fontweight="bold")
ax5.set_ylabel("Avg Revenue (₹)")
for bar in bars5:
    ax5.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10,
             f"₹{bar.get_height():,.0f}", ha="center", fontsize=9, fontweight="bold")

# ── Save ──────────────────────────────────────────────────────────────────────
plt.savefig("reports/business_dashboard.png", dpi=150, bbox_inches="tight",
            facecolor=BG)
plt.close()
print("✅  Dashboard saved → reports/business_dashboard.png")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 2: MoM Growth Rate
# ─────────────────────────────────────────────────────────────────────────────
fig2, ax = plt.subplots(figsize=(14, 5))
fig2.patch.set_facecolor(BG)
mom = monthly.dropna(subset=["mom_growth_pct"])
colors_mom = [PALETTE[1] if v >= 0 else PALETTE[3] for v in mom["mom_growth_pct"]]
ax.bar(mom["date"], mom["mom_growth_pct"], color=colors_mom, width=20, edgecolor="none")
ax.axhline(0, color="#94A3B8", linewidth=1)
ax.set_title("Month-over-Month Revenue Growth (%)", fontsize=14, fontweight="bold")
ax.set_ylabel("Growth (%)")
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f%%"))
ax.set_facecolor(CARD)
fig2.patch.set_facecolor(BG)
plt.tight_layout()
plt.savefig("reports/mom_growth.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("✅  MoM Growth chart → reports/mom_growth.png")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 3: Channel × Category heatmap
# ─────────────────────────────────────────────────────────────────────────────
pivot = df_clean.pivot_table(
    values="revenue", index="channel", columns="category", aggfunc="sum"
).round(0)
fig3, ax3 = plt.subplots(figsize=(10, 4))
fig3.patch.set_facecolor(BG)
sns.heatmap(pivot, annot=True, fmt=",.0f", cmap="Blues", ax=ax3,
            linewidths=0.5, cbar_kws={"label": "Revenue (₹)"})
ax3.set_title("Revenue Heatmap: Channel × Category", fontsize=13, fontweight="bold")
ax3.set_xlabel(""); ax3.set_ylabel("")
plt.tight_layout()
plt.savefig("reports/channel_category_heatmap.png", dpi=150,
            bbox_inches="tight", facecolor=BG)
plt.close()
print("✅  Heatmap saved → reports/channel_category_heatmap.png")

# ─────────────────────────────────────────────────────────────────────────────
# CHART 4: Return & Cancellation Rate
# ─────────────────────────────────────────────────────────────────────────────
fig4, ax4 = plt.subplots(figsize=(10, 5))
fig4.patch.set_facecolor(BG)
x = range(len(ret_canc))
width = 0.35
ax4.bar([i - width/2 for i in x], ret_canc["return_rate_pct"],
        width, label="Return Rate %", color=PALETTE[3])
ax4.bar([i + width/2 for i in x], ret_canc["cancel_rate_pct"],
        width, label="Cancel Rate %", color=PALETTE[2])
ax4.set_xticks(list(x))
ax4.set_xticklabels(ret_canc["category"])
ax4.set_ylabel("Rate (%)")
ax4.set_title("Return & Cancellation Rate by Category", fontsize=13, fontweight="bold")
ax4.legend()
ax4.set_facecolor(CARD)
plt.tight_layout()
plt.savefig("reports/return_cancellation.png", dpi=150,
            bbox_inches="tight", facecolor=BG)
plt.close()
print("✅  Return/Cancellation chart → reports/return_cancellation.png")

print("\n🎉  All charts generated in reports/")
