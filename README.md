# 🛒 Retail Sales Data Analysis & Business Insights Engine

> **Tech Stack:** Python · Pandas · SQL (SQLite) · Matplotlib · Seaborn

---

## 📌 Project Overview

End-to-end retail analytics pipeline that processes **10,500+ sales records**, performs
systematic data cleaning, runs complex SQL queries to compute KPIs, and generates
a visual business insights dashboard — all from raw data to actionable recommendations.

---

## 📁 Project Structure

```
retail_project/
│
├── generate_data.py           # Generates 10,500-row realistic sales dataset + SQLite DB
├── data_cleaning.py           # Pandas cleaning: missing values, outliers, feature engineering
├── sql_analysis.py            # 8 complex SQL KPI queries (JOINs, CTEs, window functions)
├── dashboard.py               # Matplotlib/Seaborn charts & business dashboard
├── insights.py                # Structured business insights & strategic recommendations
├── run_pipeline.py            # ▶ Master runner — executes full pipeline
│
├── data/
│   ├── retail_sales_raw.csv           ← raw generated dataset
│   ├── retail_sales_clean.csv         ← cleaned dataset
│   ├── retail_sales_completed.csv     ← completed orders only
│   ├── retail_sales.db                ← SQLite database (tables: sales, customers)
│   └── kpi_results/
│       ├── monthly_revenue.csv
│       ├── category_performance.csv
│       ├── top_products.csv
│       ├── regional_performance.csv
│       ├── channel_analysis.csv
│       ├── customer_segmentation.csv
│       ├── return_cancellation.csv
│       └── quarterly_trend.csv
│
└── reports/
    ├── business_dashboard.png         ← main 9-panel dashboard
    ├── mom_growth.png                 ← month-over-month growth
    ├── channel_category_heatmap.png   ← revenue heatmap
    └── return_cancellation.png        ← return/cancel rates
```

---

## ⚡ Quick Start

### 1. Install dependencies
```bash
pip install pandas numpy matplotlib seaborn
```

### 2. Run the full pipeline
```bash
python run_pipeline.py
```

Or run each step individually:
```bash
python generate_data.py    # Step 1 — Generate data
python data_cleaning.py    # Step 2 — Clean & preprocess
python sql_analysis.py     # Step 3 — SQL KPI analysis
python dashboard.py        # Step 4 — Charts & dashboard
python insights.py         # Step 5 — Business insights report
```

---

## 🔍 Key Features

### 1. Data Generation (`generate_data.py`)
- Generates **10,500 realistic retail records** across 2 years (2023–2024)
- 5 product categories × 25 products, 5 regions, 3 sales channels
- Intentional **~3% missing values** in quantity and **~2%** in price for cleaning demo
- Saves as CSV and loads into a **SQLite database** with `sales` + `customers` tables

### 2. Data Cleaning (`data_cleaning.py`)
- **Missing value imputation** using category/product medians (not simple mean)
- **Duplicate detection** and removal
- **Data type enforcement** and validation
- **Derived feature engineering**: year, month, quarter, weekday columns
- **IQR-based outlier flagging** (flag, not delete — preserves data for analysis)
- Zero NaN verification assertion before saving

### 3. SQL Analysis (`sql_analysis.py`)
8 production-quality queries showcasing:
| KPI | SQL Techniques Used |
|-----|-------------------|
| Monthly Revenue + MoM Growth | CTE + `LAG()` window function |
| Category Performance + Share | `GROUP BY` + `SUM() OVER()` |
| Top 10 Products | Aggregation + `ORDER BY` + `LIMIT` |
| Regional Performance | `JOIN` (sales × customers) |
| Channel Analysis | Aggregation + window % share |
| Customer Segmentation | Subquery + `CASE WHEN` |
| Return/Cancellation Rates | Conditional aggregation |
| Quarterly Trend | Multi-level `GROUP BY` |

### 4. Dashboard (`dashboard.py`)
- **9-panel business dashboard** with KPI cards, trend lines, donut chart
- Month-over-Month growth bar chart (green/red for positive/negative)
- Revenue heatmap (Channel × Category)
- Return & Cancellation rate comparison

### 5. Business Insights (`insights.py`)
- Executive summary with top-level KPIs
- YoY growth comparison
- Category, regional, channel, and customer retention insights
- **5 strategic recommendations** backed by data

---

## 📊 Sample KPIs Computed

| Metric | Value |
|--------|-------|
| Total Revenue | ₹ computed from data |
| YoY Growth (2023→2024) | % computed from data |
| Top Category | Electronics |
| Leading Sales Channel | Online / In-Store |
| Loyal Customer LTV | ~Xх vs One-Time buyers |

*(Exact values printed when you run the pipeline)*

---

## 🛠 Tech Stack

| Tool | Usage |
|------|-------|
| **Python 3.10+** | Core language |
| **Pandas** | Data loading, cleaning, preprocessing |
| **NumPy** | Numerical operations, random data generation |
| **SQLite3** | Embedded SQL database |
| **Matplotlib** | Charts, dashboard layout |
| **Seaborn** | Heatmap, statistical visualizations |

---

## 👤 Author

Built as a data analysis portfolio project demonstrating end-to-end skills:
data engineering → cleaning → SQL analytics → visualization → business insights.
