# Power BI — Measures & Report Design

**File:** `powerbi/Electronic_Sales_Customer_Analysis.pbix` · **Source table:** `Fact_Sales` · **Page:** 1 (1920 × 1080)

## Measures used by the report
The report contains these DAX measures (names read directly from the report definition). Below are **reference implementations** that produce the dashboard's values; the exact expressions stored inside the `.pbix` may be written slightly differently.

```DAX
Total Orders       = COUNTROWS ( Fact_Sales )

Completed Orders   = CALCULATE ( COUNTROWS ( Fact_Sales ), Fact_Sales[order_status] = "Completed" )

Cancelled Orders   = CALCULATE ( COUNTROWS ( Fact_Sales ), Fact_Sales[order_status] = "Cancelled" )

Cancellation Rate % = DIVIDE ( [Cancelled Orders], [Total Orders] )

Completed Revenue  = CALCULATE ( SUM ( Fact_Sales[total_price] ), Fact_Sales[order_status] = "Completed" )

Unique Customers   = DISTINCTCOUNT ( Fact_Sales[customer_id] )

Average Rating     = AVERAGE ( Fact_Sales[rating] )

Units Sold         = SUM ( Fact_Sales[quantity] )
```

> **Why `Completed Revenue` and not a plain `SUM`?** A plain sum of `total_price` gives $63.6M, which includes ~$21.0M of cancelled orders. Every revenue visual uses `Completed Revenue` so the whole page reconciles to **$42.63M**.

## Expected values (validation)
| Measure | Value |
|---|---|
| Total Orders | 19,999 |
| Completed Orders | 13,431 |
| Cancelled Orders | 6,568 |
| Cancellation Rate % | 32.84% |
| Completed Revenue | $42,628,941 |
| Unique Customers | 12,135 |
| Average Rating | 3.09 |

## Page layout
| Area | Visual | Fields |
|---|---|---|
| KPI row | 6 cards (multi-row card) | Completed Revenue · Total Orders · Unique Customers · Completed Orders · Average Rating · Cancellation Rate % |
| Row 1 | Column chart | `product_type` × Completed Revenue |
| Row 1 | Column chart | `payment_method` × Completed Revenue |
| Row 1 | Bar chart | `shipping_type` × Completed Revenue |
| Row 1 | Donut | `loyalty_member` × Unique Customers |
| Row 2 | Donut | Completed Orders vs Cancelled Orders |
| Row 2 | Bar chart | `product_type` × Units Sold |
| Row 2 | Donut | `gender` × Completed Revenue |

## Reading notes
- **Unique Customers by loyalty** adds up to more than the unique total, because loyalty status is stored per order and some customers appear in both groups.
- Power BI matches text case-insensitively, so it already merged `PayPal`/`Paypal`; the cleaned data now does this at the source too.

## Refreshing the report
The report reads the `Fact_Sales` table in SQL Server. After loading data (`src/load_to_sql_server.py`), open the `.pbix`, adjust the server name under **Transform data → Data source settings**, and click **Refresh**.
