-- ============================================================================
-- PROJECT: Retail Sales Performance & Customer Insights Dashboard
-- PHASE: 3. Analytical Queries (MySQL)
-- FILE: 03_analytical_queries.sql
-- DESCRIPTION: Provides structured queries to answer key business questions
--              and calculate core KPIs for reporting.
-- ============================================================================

USE retail_sales_db;

-- ----------------------------------------------------------------------------
-- 1. OVERALL BUSINESS KPIs
-- ----------------------------------------------------------------------------
-- Calculates Total Revenue, Total Profit, overall Profit Margin %, 
-- total orders, total customers, and Average Order Value (AOV).
SELECT 
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND((SUM(profit) / SUM(sales_amount)) * 100, 2) AS overall_profit_margin_pct,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(SUM(sales_amount) / COUNT(DISTINCT order_id), 2) AS average_order_value
FROM cleaned_sales;


-- ----------------------------------------------------------------------------
-- 2. TOP 10 BEST-PERFORMING PRODUCTS BY REVENUE
-- ----------------------------------------------------------------------------
SELECT 
    product_name,
    product_category,
    product_sub_category,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    SUM(quantity) AS total_quantity_sold,
    ROUND((SUM(profit) / SUM(sales_amount)) * 100, 2) AS product_profit_margin_pct
FROM cleaned_sales
GROUP BY product_name, product_category, product_sub_category
ORDER BY total_revenue DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- 3. BOTTOM 10 PERFORMING PRODUCTS BY REVENUE (MINIMUM 1 ORDER)
-- ----------------------------------------------------------------------------
SELECT 
    product_name,
    product_category,
    product_sub_category,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    SUM(quantity) AS total_quantity_sold
FROM cleaned_sales
GROUP BY product_name, product_category, product_sub_category
ORDER BY total_revenue ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- 4. MONTHLY SALES AND PROFIT TREND
-- ----------------------------------------------------------------------------
SELECT 
    DATE_FORMAT(order_date, '%Y-%m') AS sales_month,
    ROUND(SUM(sales_amount), 2) AS monthly_revenue,
    ROUND(SUM(profit), 2) AS monthly_profit,
    ROUND((SUM(profit) / SUM(sales_amount)) * 100, 2) AS monthly_margin_pct,
    COUNT(DISTINCT order_id) AS monthly_orders
FROM cleaned_sales
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY sales_month;


-- ----------------------------------------------------------------------------
-- 5. QUARTER-OVER-QUARTER (QoQ) REVENUE GROWTH
-- ----------------------------------------------------------------------------
WITH QuarterlySales AS (
    SELECT 
        YEAR(order_date) AS sales_year,
        QUARTER(order_date) AS sales_quarter,
        ROUND(SUM(sales_amount), 2) AS quarterly_revenue
    FROM cleaned_sales
    GROUP BY YEAR(order_date), QUARTER(order_date)
)
SELECT 
    sales_year,
    sales_quarter,
    quarterly_revenue,
    LAG(quarterly_revenue) OVER (ORDER BY sales_year, sales_quarter) AS prev_quarter_revenue,
    ROUND(
        ((quarterly_revenue - LAG(quarterly_revenue) OVER (ORDER BY sales_year, sales_quarter)) / 
        LAG(quarterly_revenue) OVER (ORDER BY sales_year, sales_quarter)) * 100, 
        2
    ) AS qoq_growth_pct
FROM QuarterlySales
ORDER BY sales_year, sales_quarter;


-- ----------------------------------------------------------------------------
-- 6. YEAR-OVER-YEAR (YoY) REVENUE GROWTH
-- ----------------------------------------------------------------------------
WITH AnnualSales AS (
    SELECT 
        YEAR(order_date) AS sales_year,
        ROUND(SUM(sales_amount), 2) AS annual_revenue,
        ROUND(SUM(profit), 2) AS annual_profit
    FROM cleaned_sales
    GROUP BY YEAR(order_date)
)
SELECT 
    sales_year,
    annual_revenue,
    LAG(annual_revenue) OVER (ORDER BY sales_year) AS prev_year_revenue,
    ROUND(
        ((annual_revenue - LAG(annual_revenue) OVER (ORDER BY sales_year)) / 
        LAG(annual_revenue) OVER (ORDER BY sales_year)) * 100, 
        2
    ) AS yoy_growth_pct,
    annual_profit,
    LAG(annual_profit) OVER (ORDER BY sales_year) AS prev_year_profit,
    ROUND(
        ((annual_profit - LAG(annual_profit) OVER (ORDER BY sales_year)) / 
        LAG(annual_profit) OVER (ORDER BY sales_year)) * 100, 
        2
    ) AS yoy_profit_growth_pct
FROM AnnualSales
ORDER BY sales_year;


-- ----------------------------------------------------------------------------
-- 7. REGIONAL PERFORMANCE ANALYSIS
-- ----------------------------------------------------------------------------
SELECT 
    region,
    COUNT(DISTINCT state) AS states_active,
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND((SUM(profit) / SUM(sales_amount)) * 100, 2) AS regional_margin_pct
FROM cleaned_sales
GROUP BY region
ORDER BY total_revenue DESC;


-- ----------------------------------------------------------------------------
-- 8. CUSTOMER LIFETIME VALUE (CLV) - TOP 10 CUSTOMERS
-- ----------------------------------------------------------------------------
SELECT 
    customer_id,
    customer_name,
    customer_segment,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(sales_amount), 2) AS customer_clv_revenue,
    ROUND(SUM(profit), 2) AS customer_clv_profit,
    ROUND(AVG(sales_amount), 2) AS avg_transaction_value
FROM cleaned_sales
GROUP BY customer_id, customer_name, customer_segment
ORDER BY customer_clv_revenue DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- 9. REPEAT CUSTOMER ANALYSIS
-- ----------------------------------------------------------------------------
WITH CustomerOrderCounts AS (
    SELECT 
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM cleaned_sales
    GROUP BY customer_id
)
SELECT 
    SUM(CASE WHEN order_count = 1 THEN 1 ELSE 0 END) AS single_order_customers,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    COUNT(customer_id) AS total_customers,
    ROUND(
        (SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) / COUNT(customer_id)) * 100, 
        2
    ) AS repeat_customer_rate_pct
FROM CustomerOrderCounts;


-- ----------------------------------------------------------------------------
-- 10. CUSTOMER RETENTION COHORT ANALYSIS (ANNUAL RETENTION)
-- ----------------------------------------------------------------------------
-- Identifies the year of the customer's first purchase (Cohort Year) 
-- and calculates the percentage of customers who purchase again in subsequent years.
WITH CohortFirstPurchase AS (
    SELECT 
        customer_id,
        MIN(YEAR(order_date)) AS cohort_year
    FROM cleaned_sales
    GROUP BY customer_id
),
CohortActivity AS (
    SELECT DISTINCT
        c.customer_id,
        c.cohort_year,
        YEAR(s.order_date) AS activity_year,
        YEAR(s.order_date) - c.cohort_year AS year_index
    FROM CohortFirstPurchase c
    JOIN cleaned_sales s ON c.customer_id = s.customer_id
)
SELECT 
    cohort_year,
    COUNT(DISTINCT customer_id) AS cohort_size,
    
    -- Year 0 Active (should be 100%)
    SUM(CASE WHEN year_index = 0 THEN 1 ELSE 0 END) AS year_0_active,
    
    -- Year 1 Active and Retention Rate
    SUM(CASE WHEN year_index = 1 THEN 1 ELSE 0 END) AS year_1_active,
    ROUND(
        (SUM(CASE WHEN year_index = 1 THEN 1 ELSE 0 END) / COUNT(DISTINCT customer_id)) * 100, 
        2
    ) AS year_1_retention_pct,
    
    -- Year 2 Active and Retention Rate
    SUM(CASE WHEN year_index = 2 THEN 1 ELSE 0 END) AS year_2_active,
    ROUND(
        (SUM(CASE WHEN year_index = 2 THEN 1 ELSE 0 END) / COUNT(DISTINCT customer_id)) * 100, 
        2
    ) AS year_2_retention_pct
FROM CohortActivity
GROUP BY cohort_year
ORDER BY cohort_year;


-- ----------------------------------------------------------------------------
-- 11. CATEGORY AND SUB-CATEGORY PERFORMANCE (BEST & WORST PERFORMING)
-- ----------------------------------------------------------------------------
-- Shows performance at category and sub-category levels, sorted by profit margin %
-- to highlight operational efficiency and product profitability.
SELECT 
    product_category,
    product_sub_category,
    ROUND(SUM(sales_amount), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND((SUM(profit) / SUM(sales_amount)) * 100, 2) AS profit_margin_pct,
    SUM(quantity) AS total_items_sold
FROM cleaned_sales
GROUP BY product_category, product_sub_category
ORDER BY profit_margin_pct DESC;
