# Data Dictionary

**Table:** `Fact_Sales` (SQL Server) · **File:** `data/processed/electronic_sales_clean.csv`
**Grain:** one row = one order line · **Rows:** 19,999 · **Period:** 2023-09-24 → 2024-09-23

| Column | Type | Description | Notes |
|---|---|---|---|
| `customer_id` | int | Customer identifier | 12,135 distinct; 45.3% of customers have 2+ orders |
| `age` | int | Customer age (18–80) | Bucketed in SQL/analysis into 18-25, 26-35, 36-45, 46-60, 60+ |
| `gender` | text | `Male` / `Female` | |
| `loyalty_member` | text | `Yes` / `No` | Recorded **per order** — the same customer can appear as both |
| `product_type` | text | Smartphone, Smartwatch, Laptop, Tablet, Headphones | |
| `sku` | text | Product code | Two naming conventions exist (`SKU1001–1005` and `SMP234`, `LTP123`, …); some generic SKUs appear under several product types |
| `rating` | int | Customer rating 1–5 | |
| `order_status` | text | `Completed` / `Cancelled` | 67.2% / 32.8% |
| `payment_method` | text | Credit Card, PayPal, Bank Transfer, Debit Card, Cash | `Paypal` standardised to `PayPal` during cleaning |
| `total_price` | decimal | Order value = `unit_price × quantity` | **Excludes add-ons** (verified on every row) |
| `unit_price` | decimal | Price per unit | |
| `quantity` | int | Units in the order | |
| `purchase_date` | date | Order date | Converted from text to a real date type |
| `shipping_type` | text | Standard, Expedited, Express, Overnight, Same Day | |
| `add-ons_purchased` | text | Comma-separated add-on items, or `None` | Types: Accessory, Impulse Item, Extended Warranty |
| `add-on_total` | decimal | Value of add-ons (separate from `total_price`) | Hyphenated name kept for compatibility with the existing Power BI model; in T-SQL reference it as `[add-on_total]` |

## Business rules
- **Revenue** = `SUM(total_price)` where `order_status = 'Completed'`.
- **Cancellation rate** = cancelled orders ÷ all orders.
- **Add-on revenue** is reported separately and is never added to `total_price`.

## Cleaning applied to the raw file
| Issue | Action |
|---|---|
| 1 row with missing `Gender` | Dropped (0.005%) |
| 4,867 missing `Add-ons Purchased` (all with `Add-on Total = 0`) | Filled with `None` |
| `PayPal` / `Paypal` | Standardised to `PayPal` |
| `Purchase Date` stored as text | Converted to date |
| Column names | Converted to `snake_case` |
