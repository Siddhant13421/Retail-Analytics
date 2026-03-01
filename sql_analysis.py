"""
sql_analysis.py
Runs complex SQL queries (JOINs, GROUP BY, aggregations, subqueries, CTEs,
window functions) against the SQLite database to compute business KPIs.
Results are printed and exported to data/kpi_results/.
"""

import sqlite3
import pandas as pd
import os

os.makedirs("data/kpi_results", exist_ok=True)

conn = sqlite3.connect("data/retail_sales.db")

def run_query(title: str, sql: str, save_as: str | None = None) -> pd.DataFrame:
    df = pd.read_sql_query(sql, conn)
    print(f"\n{'='*65}")
    print(f"📊  {title}")
    print('='*65)
    print(df.to_string(index=False))
    if save_as:
        df.to_csv(f"data/kpi_results/{save_as}", index=False)
    return df

# ─────────────────────────────────────────────────────────────────────────────
# KPI 1 — Monthly Revenue & MoM Growth (CTE + window function)
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 1 · Monthly Revenue & Month-over-Month Growth",
    """
    WITH monthly AS (
        SELECT
            CAST(strftime('%Y', order_date) AS INTEGER) AS year,
            CAST(strftime('%m', order_date) AS INTEGER) AS month,
            ROUND(SUM(revenue), 2)                        AS total_revenue,
            COUNT(DISTINCT order_id)                       AS total_orders,
            ROUND(AVG(revenue), 2)                         AS avg_order_value
        FROM sales
        WHERE order_status = 'Completed'
        GROUP BY year, month
    )
    SELECT
        year,
        month,
        total_revenue,
        total_orders,
        avg_order_value,
        ROUND(
            (total_revenue - LAG(total_revenue) OVER (ORDER BY year, month))
            / LAG(total_revenue) OVER (ORDER BY year, month) * 100, 2
        ) AS mom_growth_pct
    FROM monthly
    ORDER BY year, month;
    """,
    "monthly_revenue.csv"
)

# ─────────────────────────────────────────────────────────────────────────────
# KPI 2 — Top-Performing Categories by Revenue
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 2 · Top-Performing Categories by Revenue",
    """
    SELECT
        category,
        COUNT(DISTINCT order_id)          AS total_orders,
        SUM(quantity)                      AS units_sold,
        ROUND(SUM(revenue), 2)             AS total_revenue,
        ROUND(AVG(revenue), 2)             AS avg_order_value,
        ROUND(AVG(discount_pct), 1)        AS avg_discount_pct,
        ROUND(SUM(revenue) * 100.0 /
            SUM(SUM(revenue)) OVER(), 2)   AS revenue_share_pct
    FROM sales
    WHERE order_status = 'Completed'
    GROUP BY category
    ORDER BY total_revenue DESC;
    """,
    "category_performance.csv"
)

# ─────────────────────────────────────────────────────────────────────────────
# KPI 3 — Top 10 Products by Revenue
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 3 · Top 10 Products by Revenue",
    """
    SELECT
        product,
        category,
        SUM(quantity)              AS units_sold,
        ROUND(SUM(revenue), 2)     AS total_revenue,
        ROUND(AVG(unit_price), 2)  AS avg_price
    FROM sales
    WHERE order_status = 'Completed'
    GROUP BY product, category
    ORDER BY total_revenue DESC
    LIMIT 10;
    """,
    "top_products.csv"
)

# ─────────────────────────────────────────────────────────────────────────────
# KPI 4 — Regional Performance (JOIN with customers table)
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 4 · Regional Performance",
    """
    SELECT
        s.region,
        COUNT(DISTINCT s.customer_id)   AS unique_customers,
        COUNT(DISTINCT s.order_id)      AS total_orders,
        ROUND(SUM(s.revenue), 2)        AS total_revenue,
        ROUND(AVG(s.revenue), 2)        AS avg_order_value
    FROM sales s
    JOIN customers c ON s.customer_id = c.customer_id
    WHERE s.order_status = 'Completed'
    GROUP BY s.region
    ORDER BY total_revenue DESC;
    """,
    "regional_performance.csv"
)

# ─────────────────────────────────────────────────────────────────────────────
# KPI 5 — Sales Channel Analysis
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 5 · Sales Channel Analysis",
    """
    SELECT
        channel,
        COUNT(DISTINCT order_id)      AS total_orders,
        ROUND(SUM(revenue), 2)        AS total_revenue,
        ROUND(AVG(revenue), 2)        AS avg_order_value,
        ROUND(SUM(revenue) * 100.0 /
            SUM(SUM(revenue)) OVER(), 2) AS revenue_share_pct
    FROM sales
    WHERE order_status = 'Completed'
    GROUP BY channel
    ORDER BY total_revenue DESC;
    """,
    "channel_analysis.csv"
)

# ─────────────────────────────────────────────────────────────────────────────
# KPI 6 — Customer Retention: Repeat vs One-time buyers (subquery)
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 6 · Customer Segmentation — Repeat vs One-Time Buyers",
    """
    SELECT
        customer_type,
        COUNT(*)                          AS customer_count,
        ROUND(AVG(total_orders), 1)       AS avg_orders,
        ROUND(AVG(total_revenue), 2)      AS avg_lifetime_revenue
    FROM (
        SELECT
            customer_id,
            COUNT(DISTINCT order_id)       AS total_orders,
            ROUND(SUM(revenue), 2)         AS total_revenue,
            CASE
                WHEN COUNT(DISTINCT order_id) = 1 THEN 'One-Time'
                WHEN COUNT(DISTINCT order_id) BETWEEN 2 AND 4 THEN 'Occasional'
                ELSE 'Loyal'
            END AS customer_type
        FROM sales
        WHERE order_status = 'Completed'
        GROUP BY customer_id
    ) sub
    GROUP BY customer_type
    ORDER BY avg_lifetime_revenue DESC;
    """,
    "customer_segmentation.csv"
)

# ─────────────────────────────────────────────────────────────────────────────
# KPI 7 — Return / Cancellation Rate by Category
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 7 · Return & Cancellation Rate by Category",
    """
    SELECT
        category,
        COUNT(*) AS total_orders,
        SUM(CASE WHEN order_status = 'Returned'  THEN 1 ELSE 0 END) AS returns,
        SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancellations,
        ROUND(SUM(CASE WHEN order_status = 'Returned'  THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS return_rate_pct,
        ROUND(SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS cancel_rate_pct
    FROM sales
    GROUP BY category
    ORDER BY return_rate_pct DESC;
    """,
    "return_cancellation.csv"
)

# ─────────────────────────────────────────────────────────────────────────────
# KPI 8 — Quarterly Revenue Trend
# ─────────────────────────────────────────────────────────────────────────────
run_query(
    "KPI 8 · Quarterly Revenue Trend",
    """
    SELECT
        CAST(strftime('%Y', order_date) AS INTEGER)             AS year,
        CAST((CAST(strftime('%m', order_date) AS INTEGER)+2)/3 AS INTEGER) AS quarter,
        ROUND(SUM(revenue), 2)   AS quarterly_revenue,
        COUNT(DISTINCT order_id) AS total_orders
    FROM sales
    WHERE order_status = 'Completed'
    GROUP BY year, quarter
    ORDER BY year, quarter;
    """,
    "quarterly_trend.csv"
)

conn.close()
print("\n\n✅  All KPI queries complete. Results saved to data/kpi_results/")
