<div align="center">

# 🛒 Electronic Sales — End-to-End Customer Analysis

### Python · SQL Server · Power BI

**20,000 orders → cleaned, validated, queried and visualised — the full analytics workflow in one project.**

![Python](https://img.shields.io/badge/Python-Pandas-3776AB?logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-T--SQL-CC2927?logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX-F2C811?logo=powerbi&logoColor=black)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

![Customer Analysis Dashboard](images/dashboard.png)

</div>

---

## 📌 Executive Summary

An electronics retailer sold **$63.6M** worth of orders between Sep 2023 and Sep 2024 — but **one in three orders was cancelled**, so only **$42.6M** became real revenue. This project cleans the raw data, stores it in SQL Server, answers ten business questions in T-SQL, and presents the results in an interactive Power BI dashboard.

| 💰 Completed revenue | ❌ Cancellation rate | 📦 Orders | 👥 Customers | ⭐ Avg. rating |
|:---:|:---:|:---:|:---:|:---:|
| **$42.63M** | **32.84%** | **19,999** | **12,135** | **3.09 / 5** |

**The three findings that matter most**
1. **Cancellations are the biggest lever.** ~$21.0M (33% of order value) was cancelled — and the rate stays within ~31–34% in *every* product, shipping, payment, loyalty and gender segment, so it is a systemic process problem, not a one-product problem.
2. **Smartphones carry the business** (34% of revenue); headphones are the smallest category (6%).
3. **The loyalty programme is not paying off** — members spend slightly *less* per order than non-members and rate the experience the same.

---

## 📑 Table of Contents
- [Business Problem](#-business-problem)
- [Architecture](#-architecture)
- [Dataset](#-dataset)
- [Methodology](#-methodology) — Python · SQL · Power BI
- [Key Findings](#-key-findings)
- [Recommendations](#-recommendations)
- [Data Quality & Limitations](#-data-quality--limitations)
- [Repository Structure](#-repository-structure)
- [How to Reproduce](#-how-to-reproduce)
- [Skills Demonstrated](#-skills-demonstrated)
- [Roadmap](#-roadmap)
- [Author](#-author)

---

## 🎯 Business Problem

Management wants to understand **who buys what, how they pay and ship, and where revenue is leaking**. Specifically:

1. How much revenue do we really earn — and how much do cancellations cost us?
2. Which products, customer segments, payment methods and shipping options drive revenue?
3. Does the loyalty programme change customer behaviour?
4. How is revenue trending over time?

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A[Raw CSV<br/>20,000 rows] --> B[Python / Pandas<br/>audit · clean · validate]
    B --> C[(Cleaned CSV<br/>19,999 rows)]
    C --> D[(SQL Server<br/>Fact_Sales)]
    D --> E[T-SQL<br/>10 business queries]
    D --> F[Power BI<br/>DAX measures + dashboard]
    B -. cross-check .-> E
```

| Layer | Tool | Output |
|---|---|---|
| Extract & clean | Python (Pandas) | `data/processed/electronic_sales_clean.csv` |
| Store | SQL Server via SQLAlchemy + pyodbc | `Fact_Sales` table |
| Analyse | T-SQL (CTEs, window functions) | `sql/01_business_queries.sql` |
| Visualise | Power BI (DAX) | `powerbi/*.pbix` |
| Verify | Pandas ↔ SQL cross-check | Notebook §9 |

---

## 📂 Dataset

| | |
|---|---|
| **Source file** | `data/raw/Electronic_sales_Sep2023-Sep2024.csv` |
| **Size** | 20,000 rows × 16 columns |
| **Period** | 24 Sep 2023 → 23 Sep 2024 |
| **Grain** | One row per order line |
| **Content** | Customer demographics, product, price, quantity, payment, shipping, add-ons, order status, rating |

Full column descriptions and business rules → **[docs/data_dictionary.md](docs/data_dictionary.md)**.

> The dataset appears to be synthetic, so the project demonstrates the analytical process; the findings should not be read as claims about a real company.

---

## 🔬 Methodology

### 1 · Python — audit, clean, validate  ([notebook](notebooks/01_cleaning_eda_sql_validation.ipynb))

The notebook is written as a readable report. It first **measures** every problem, then fixes each one with a documented reason, then **proves** the fix with assertions.

| # | Issue found | Decision | Evidence / reason |
|---|---|---|---|
| 1 | 1 row with missing `Gender` | Dropped | 0.005% of data; cannot be imputed honestly |
| 2 | 4,867 missing `Add-ons Purchased` | Filled with `"None"` | **Proved** that every one has `Add-on Total = 0` → nulls mean "no add-on", not lost data |
| 3 | `PayPal` vs `Paypal` | Standardised | Same method; would otherwise split in any case-sensitive `GROUP BY` |
| 4 | `Purchase Date` stored as text | Converted to `datetime` | Enables time-series and date functions |
| 5 | Mixed-case, spaced column names | `snake_case` | SQL- and DAX-friendly |

**Integrity checks that passed:** no duplicates · ages 18–80 · ratings 1–5 · quantities > 0 · `total_price = unit_price × quantity` on **every** row (so add-ons are separate revenue, never included in `total_price`).

### 2 · SQL Server — load and query  ([queries](sql/01_business_queries.sql))

The cleaned data is loaded with [`src/load_to_sql_server.py`](src/load_to_sql_server.py) (SQLAlchemy + pyodbc, Windows or SQL authentication, credentials only via environment variables). Ten queries answer the business questions:

| # | Business question | Techniques |
|---|---|---|
| Q1 | Revenue: male vs female | `GROUP BY`, `SUM` |
| Q2 | Revenue per product type | `GROUP BY`, `ROUND` |
| Q3 | Top 3 products within each product type | **CTE**, **`DENSE_RANK() OVER (PARTITION BY …)`** |
| Q4 | Avg unit price: Standard vs Express shipping | `AVG`, `IN` |
| Q5 | Revenue contribution (%) by age group | `CASE`, **`SUM(SUM()) OVER ()`** |
| Q6 | Cancellation rate by product type | Conditional aggregation |
| Q7 | Revenue & order value by payment method | `AVG`, `COUNT` |
| Q8 | Loyalty members vs non-members | Aggregation, `CAST` |
| Q9 | Monthly revenue and month-over-month growth | CTE, **`LAG()`** |
| Q10 | Share of repeat customers | CTE, conditional aggregation |

**How the SQL was verified.** The notebook loads the same cleaned data into an in-memory database, executes the **actual query file**, and asserts that the results equal an independent pandas calculation (Q1–Q6, Q8, Q10 match exactly). The only dialect swap is Q9's date formatting (`CONVERT` ↔ `strftime`); the SQL Server versions themselves were not executed in that test.

### 3 · Power BI — measures and dashboard  ([report design & DAX](docs/powerbi_measures.md))

A one-page executive dashboard built on the `Fact_Sales` table:

- **8 DAX measures** — `Completed Revenue`, `Total / Completed / Cancelled Orders`, `Cancellation Rate %`, `Unique Customers`, `Average Rating`, `Units Sold`.
- **6 KPI cards + 7 visuals** (column, bar and donut charts) in a consistent purple theme.
- **One revenue definition across the page:** every revenue visual uses `Completed Revenue`, so all figures reconcile to **$42.63M** (a plain sum would show $63.6M, inflated by cancelled orders).

---

## 📊 Key Findings

> Revenue = completed orders only. Every number below is reproduced by the notebook.

### 1 · Cancellations cost ~$21M, and they are everywhere
32.8% of orders are cancelled. The rate barely moves across segments (product 32.3–33.1%, shipping 32.2–33.8%, loyalty 32.8–32.9%), so there is no "problem product" to fix — the cause sits in the shared checkout / fulfilment process.

![Cancellation rate by product](images/eda_cancellation_rate.png)

### 2 · Smartphones and smartwatches are over half of revenue
| Product | Revenue | Share |
|---|---:|---:|
| Smartphone | $14.41M | 33.8% |
| Smartwatch | $9.40M | 22.0% |
| Laptop | $8.37M | 19.6% |
| Tablet | $7.72M | 18.1% |
| Headphones | $2.73M | 6.4% |

Smartphones also have the best satisfaction (avg. rating **3.33** vs ≤ 3.03 for every other category).

![Revenue by product](images/eda_revenue_by_product.png)

### 3 · Revenue stepped up ~3× in January 2024 and has been flat since
Oct–Dec 2023 averaged ~$1.4M and ~560 completed orders a month; Jan–Aug 2024 runs at ~$3.9–4.5M and ~1,200–1,400 orders. A jump this sharp usually reflects **data coverage** (when tracking began, or channels added) more than real demand, so it should be confirmed with the data owner before being read as growth. *(Sep-23 and Sep-24 are partial months, shown lighter.)*

![Monthly trend](images/eda_monthly_trend.png)

### 4 · Older customers generate more revenue — because there are more of them, not because they spend more
The 60+ band contributes 31.8% of revenue **and** 31.8% of orders; average order value is flat (~$3,150–3,200) across all age bands.

![Revenue share by age](images/eda_age_group_revenue.png)

### 5 · Customer behaviour
| Insight | Value |
|---|---|
| Revenue split by gender | Male $21.37M · Female $21.26M (balanced) |
| Loyalty members' avg. order value | **$3,117** vs $3,190 for non-members — no uplift |
| Loyalty members' share of completed orders | 21.7% |
| Repeat customers (2+ orders) | 45.3% |
| Completed orders that include an add-on | 75.5% (≈ $0.84M extra, tracked separately) |
| Leading payment methods | PayPal $12.66M · Credit Card $12.58M |
| Highest order value by payment | Bank Transfer ($3,742) · lowest: Cash ($2,543) |
| Most-used shipping option | Standard (highest avg. unit price: $574 vs $468 for Express) |

---

## 💡 Recommendations

| Priority | Action | Rationale |
|:---:|---|---|
| 🔴 1 | **Investigate cancellations end-to-end** (checkout friction, delivery promise, payment failures, stock). Track cancellation reason codes. | ~$21M at stake; uniform across segments → process-level cause |
| 🟠 2 | **Rework the loyalty programme** so it raises order value or frequency. | Members spend no more and rate no higher |
| 🟠 3 | **Explore why order value differs by payment method** — cash and debit orders are ~15–20% below the average order, bank transfer ~18% above. | Largest order-value gap in the data (correlation, not proven cause) |
| 🟡 4 | **Investigate low satisfaction outside smartphones** (laptops 2.97, headphones 2.99). | Rating is 3.09 overall |
| 🟡 5 | **Confirm the Jan-2024 step-change** with the data owner before forecasting. | Possible coverage artefact |

---

## ⚠️ Data Quality & Limitations

- **Synthetic-looking data** — flat distributions (e.g. uniform cancellation rate) suggest simulation; treat results as a demonstration of method.
- **`Total Price` excludes add-ons** by construction (`unit_price × quantity`); add-on revenue is reported separately.
- **Inconsistent SKU codes** — two naming conventions co-exist and some generic SKUs appear under several product types, so SKU-level results (Q3) should be read with care.
- **Loyalty status is stored per order**, so a customer can appear in both groups; the "unique customers by loyalty" donut therefore sums to more than total unique customers.
- **Partial first and last months** (Sep-23, Sep-24) — month-over-month growth for those months is not meaningful.
- Hyphenated columns (`add-ons_purchased`, `add-on_total`) are kept to stay compatible with the existing Power BI model; in T-SQL they need brackets, e.g. `[add-on_total]`.

---

## 🗂️ Repository Structure

```
Electronic-Sales-Customer-Analysis/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example                       # connection settings template (no secrets)
├── data/
│   ├── raw/                           # original CSV (untouched)
│   └── processed/                     # cleaned CSV loaded to SQL Server
├── notebooks/
│   └── 01_cleaning_eda_sql_validation.ipynb   # audit → clean → validate → EDA → SQL cross-check
├── sql/
│   ├── 00_create_database.sql
│   └── 01_business_queries.sql        # Q1–Q10
├── src/
│   └── load_to_sql_server.py          # pandas → SQL Server loader
├── powerbi/
│   └── Electronic_Sales_Customer_Analysis.pbix
├── docs/
│   ├── data_dictionary.md
│   └── powerbi_measures.md            # DAX measures + report design
└── images/                            # dashboard + analysis charts
```

---

## ▶️ How to Reproduce

**Requirements:** Python 3.9+, SQL Server (Express is enough) with [ODBC Driver 17](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server), Power BI Desktop (Windows).

```bash
git clone https://github.com/AhmedNasser5/Electronic-Sales-Customer-Analysis.git
cd Electronic-Sales-Customer-Analysis
pip install -r requirements.txt
```

1. **Clean & analyse** — open `notebooks/01_cleaning_eda_sql_validation.ipynb` and *Run All*. It regenerates `data/processed/electronic_sales_clean.csv` and all charts. (No SQL Server needed for this step.)
2. **Create the database** — run `sql/00_create_database.sql` in SSMS.
3. **Load the data**
   ```bash
   # Windows authentication (default)
   python src/load_to_sql_server.py
   # or SQL authentication — set SQL_USER / SQL_PASSWORD first (see .env.example)
   python src/load_to_sql_server.py --sql-auth
   ```
4. **Query** — run `sql/01_business_queries.sql`.
5. **Dashboard** — open the `.pbix`, point it at your server (*Transform data → Data source settings*), and *Refresh*.

> 🔐 Credentials are read from environment variables and are never stored in the repository.

---

## 🏆 Skills Demonstrated

| Area | What this project shows |
|---|---|
| **Data cleaning** | Auditing before fixing, evidence-based imputation, label standardisation, type conversion, assertion-based validation |
| **Python** | Pandas, Matplotlib, SQLAlchemy/pyodbc, reproducible notebooks, environment-based configuration |
| **SQL (T-SQL)** | CTEs, window functions (`DENSE_RANK`, `LAG`, `SUM() OVER`), `CASE`, conditional aggregation, percentage-of-total |
| **Power BI / DAX** | Measures with `CALCULATE`/`DIVIDE`, consistent business definitions, KPI + chart dashboard design |
| **Analytical thinking** | Separating gross vs realised revenue, avoiding misleading comparisons (unequal age bands, partial months), testing hypotheses (is cancellation concentrated?) |
| **Engineering hygiene** | Secrets kept out of code, cross-validating SQL against pandas, documented data dictionary and DAX, clean repo layout |

---

## 🗺️ Roadmap
- [ ] Add a monthly revenue trend and date slicers to the dashboard
- [ ] Add cancellation-reason data and run a root-cause analysis
- [ ] Customer segmentation (RFM) and repeat-purchase analysis
- [ ] Automate the pipeline (scheduled load + Power BI refresh)

---

## 👤 Author

**Ahmed Nasser** — Data Analyst

[![GitHub](https://img.shields.io/badge/GitHub-AhmedNasser5-181717?logo=github)](https://github.com/AhmedNasser5)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?logo=linkedin)](https://www.linkedin.com/in/ahmed-nasser-sayed-897445263)

⭐ *If you found this project useful, please give it a star.*
