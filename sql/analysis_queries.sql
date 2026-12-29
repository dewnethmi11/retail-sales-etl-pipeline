-- =====================================================
-- Retail Sales Data Warehouse
-- Business Analytics Queries
-- =====================================================
-- Database: PostgreSQL
-- Schema: Star Schema
-- Fact grain: One cleaned transaction line
--
-- Metric definitions:
-- Gross sales: Line amounts classified as 'sale'
-- Cancellation amount: Line amounts classified as
-- 'cancellation'
-- Total line amount: Sum across all transaction types
-- =====================================================

-- 01. Overall sales KPIs

SELECT
    COUNT(*) AS sales_lines,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(quantity) AS units_sold,
    SUM(line_amount) AS gross_sales,
    COUNT(DISTINCT customer_key) FILTER (
        WHERE customer_key <> 0
    ) AS known_customers
FROM fact_transactions
WHERE transaction_type = 'sale';

-- 02. Monthly sales performance

SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT f.invoice_no) AS total_orders,
    SUM(f.quantity) AS units_sold,
    SUM(f.line_amount) AS gross_sales
FROM fact_transactions f
JOIN dim_date d
    ON f.date_key = d.date_key
WHERE f.transaction_type = 'sale'
GROUP BY
    d.year,
    d.month,
    d.month_name
ORDER BY
    d.year,
    d.month;

-- 03. Top 10 countries by gross sales

SELECT
    c.country,
    COUNT(DISTINCT f.invoice_no) AS total_orders,
    SUM(f.line_amount) AS gross_sales,
    ROUND(
        100.0 * SUM(f.line_amount)
        / NULLIF(SUM(SUM(f.line_amount)) OVER (), 0),
        2
    ) AS sales_percentage
FROM fact_transactions f
JOIN dim_country c
    ON f.country_key = c.country_key
WHERE f.transaction_type = 'sale'
GROUP BY c.country
ORDER BY gross_sales DESC, c.country
LIMIT 10;

-- 04. Top 10 products by gross sales

SELECT
    p.stock_code,
    p.description,
    SUM(f.quantity) AS units_sold,
    SUM(f.line_amount) AS gross_sales
FROM fact_transactions f
JOIN dim_product p
    ON f.product_key = p.product_key
WHERE f.transaction_type = 'sale'
GROUP BY
    p.stock_code,
    p.description
ORDER BY gross_sales DESC, p.stock_code
LIMIT 10;

-- 05. Top 10 customers by gross spending

SELECT
    c.customer_id,
    COUNT(DISTINCT f.invoice_no) AS total_orders,
    SUM(f.quantity) AS units_purchased,
    SUM(f.line_amount) AS gross_spending
FROM fact_transactions f
JOIN dim_customer c
    ON f.customer_key = c.customer_key
WHERE f.transaction_type = 'sale'
    AND c.customer_key <> 0
GROUP BY c.customer_id
ORDER BY gross_spending DESC, c.customer_id
LIMIT 10;

-- 06. Average order value

WITH order_totals AS (
    SELECT
        invoice_no,
        SUM(line_amount) AS order_value
    FROM fact_transactions
    WHERE transaction_type = 'sale'
    GROUP BY invoice_no
)

SELECT
    COUNT(*) AS total_orders,
    ROUND(AVG(order_value), 2) AS average_order_value,
    MIN(order_value) AS minimum_order_value,
    MAX(order_value) AS maximum_order_value
FROM order_totals;

-- 07. Cancellation line analysis

SELECT
    COUNT(*) AS total_transaction_lines,

    COUNT(*) FILTER (
        WHERE transaction_type = 'cancellation'
    ) AS cancellation_lines,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE transaction_type = 'cancellation'
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_line_percentage,

    ABS(SUM(line_amount) FILTER (
        WHERE transaction_type = 'cancellation'
    )) AS cancellation_amount

FROM fact_transactions;

-- 08. Month-over-month gross sales growth

WITH monthly_sales AS (
    SELECT
        d.year,
        d.month,
        SUM(f.line_amount) AS gross_sales
    FROM fact_transactions f
    JOIN dim_date d
        ON f.date_key = d.date_key
    WHERE f.transaction_type = 'sale'
    GROUP BY d.year, d.month
),

sales_comparison AS (
    SELECT
        year,
        month,
        gross_sales,
        LAG(gross_sales) OVER (
            ORDER BY year, month
        ) AS previous_month_sales
    FROM monthly_sales
)

SELECT
    year,
    month,
    gross_sales,
    previous_month_sales,
    ROUND(
        100.0 * (gross_sales - previous_month_sales)
        / NULLIF(previous_month_sales, 0),
        2
    ) AS growth_percentage
FROM sales_comparison
ORDER BY year, month;

-- 09. Repeat customer analysis

WITH customer_orders AS (
    SELECT
        customer_key,
        COUNT(DISTINCT invoice_no) AS order_count
    FROM fact_transactions
    WHERE transaction_type = 'sale'
        AND customer_key <> 0
    GROUP BY customer_key
)

SELECT
    COUNT(*) AS total_purchasing_customers,

    COUNT(*) FILTER (
        WHERE order_count = 1
    ) AS one_time_customers,

    COUNT(*) FILTER (
        WHERE order_count > 1
    ) AS repeat_customers,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE order_count > 1
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_percentage

FROM customer_orders;

-- 10. Customer data completeness analysis

SELECT
    COUNT(*) AS total_transaction_lines,

    COUNT(*) FILTER (
        WHERE is_customer_missing
    ) AS unknown_customer_lines,

    COUNT(*) FILTER (
        WHERE NOT is_customer_missing
    ) AS known_customer_lines,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE is_customer_missing
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS missing_customer_percentage,

    SUM(line_amount) FILTER (
        WHERE is_customer_missing
    ) AS unknown_customer_line_amount

FROM fact_transactions;

