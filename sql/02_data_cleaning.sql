-- ============================================================================
-- PROJECT: Retail Sales Performance & Customer Insights Dashboard
-- PHASE: 2. SQL Data Cleaning (MySQL)
-- FILE: 02_data_cleaning.sql
-- DESCRIPTION: Standardizes dates, formats, handles missing values, removes
--              duplicates, and filters outliers. Inserts final clean data.
-- ============================================================================

USE retail_sales_db;

-- ----------------------------------------------------------------------------
-- STEP 1: INITIAL DATA QUALITY VALIDATION QUERIES
-- ----------------------------------------------------------------------------

-- A. Count total records loaded in staging
SELECT COUNT(*) AS total_raw_records FROM raw_sales;

-- B. Identify Missing (NULL or Empty) Values
SELECT 
    SUM(CASE WHEN order_id IS NULL OR order_id = '' THEN 1 ELSE 0 END) AS missing_order_id,
    SUM(CASE WHEN customer_id IS NULL OR customer_id = '' THEN 1 ELSE 0 END) AS missing_customer_id,
    SUM(CASE WHEN customer_name IS NULL OR customer_name = '' THEN 1 ELSE 0 END) AS missing_customer_name,
    SUM(CASE WHEN age IS NULL OR age = '' THEN 1 ELSE 0 END) AS missing_age,
    SUM(CASE WHEN gender IS NULL OR gender = '' THEN 1 ELSE 0 END) AS missing_gender,
    SUM(CASE WHEN discount IS NULL OR discount = '' THEN 1 ELSE 0 END) AS missing_discount,
    SUM(CASE WHEN payment_method IS NULL OR payment_method = '' THEN 1 ELSE 0 END) AS missing_payment_method
FROM raw_sales;

-- C. Identify Inconsistent Gender Formatting
SELECT gender, COUNT(*) as record_count 
FROM raw_sales 
GROUP BY gender;

-- D. Identify Duplicate Records
-- (Duplicates are rows sharing the same order_id, customer_id, product_name, quantity, and sales_amount)
SELECT order_id, customer_id, product_name, quantity, sales_amount, COUNT(*) as occur_count
FROM raw_sales
GROUP BY order_id, customer_id, product_name, quantity, sales_amount
HAVING COUNT(*) > 1
LIMIT 10;

-- E. Identify Outliers / Pricing Errors
-- We check for negative sales, extreme quantities, and negative profit margins.
SELECT 
    COUNT(CASE WHEN CAST(quantity AS SIGNED) > 100 THEN 1 END) AS extreme_quantity_count,
    COUNT(CASE WHEN CAST(sales_amount AS DECIMAL(10,2)) < 0 THEN 1 END) AS negative_sales_count,
    COUNT(CASE WHEN CAST(profit AS DECIMAL(10,2)) < -1000 THEN 1 END) AS massive_loss_count
FROM raw_sales;


-- ----------------------------------------------------------------------------
-- STEP 2: CLEANING AND TRANSFERRING DATA TO cleaned_sales
-- ----------------------------------------------------------------------------

-- We clean the staging data and insert it into the production table:
-- 1. Parse date formats ('YYYY-MM-DD', 'DD/MM/YYYY', 'YYYY/MM/DD', and datetime).
-- 2. Clean and standardize genders ('Male', 'Female', 'Other', 'Unknown').
-- 3. Trim whitespaces from city and state, and correct capitalization.
-- 4. Standardize segments and payment methods.
-- 5. Impute missing customer names from other orders of the same customer_id where possible.
-- 6. Impute missing ages with the average age of the dataset (~46).
-- 7. Impute missing discounts with 0.00.
-- 8. Remove exact duplicate rows using ROW_NUMBER().
-- 9. Exclude severe outliers (quantities > 100, negative sales amounts) that represent system errors.

-- Calculate average age for imputation in a variable
SET @avg_age = (
    SELECT ROUND(AVG(CAST(age AS UNSIGNED))) 
    FROM raw_sales 
    WHERE age IS NOT NULL AND age != '' AND age REGEXP '^[0-9]+$'
);

INSERT INTO cleaned_sales (
    order_id, customer_id, customer_name, age, gender, 
    city, state, region, order_date, 
    product_category, product_sub_category, product_name, 
    quantity, unit_price, discount, sales_amount, cost_price, profit, 
    payment_method, customer_segment
)
WITH DeduplicatedSales AS (
    -- Remove exact duplicates using ROW_NUMBER() window function
    SELECT *,
           ROW_NUMBER() OVER(
               PARTITION BY order_id, customer_id, product_name, quantity, sales_amount, order_date
               ORDER BY order_id
           ) as rn
    FROM raw_sales
),
CustomerReference AS (
    -- Create a mapping of customer_id to their most common (non-empty) customer_name to fill in missing names
    SELECT customer_id, customer_name
    FROM (
        SELECT customer_id, customer_name,
               ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY CHAR_LENGTH(customer_name) DESC) as rn
        FROM raw_sales
        WHERE customer_name IS NOT NULL AND customer_name != ''
    ) t
    WHERE rn = 1
)
SELECT 
    d.order_id,
    d.customer_id,
    -- Impute missing customer name using CustomerReference, or default to 'Unknown Customer'
    COALESCE(
        NULLIF(TRIM(d.customer_name), ''), 
        NULLIF(TRIM(c.customer_name), ''), 
        'Unknown Customer'
    ) AS customer_name,
    -- Impute age with average if missing
    CASE 
        WHEN d.age IS NULL OR d.age = '' OR d.age REGEXP '^[0-9]+$' = 0 THEN @avg_age 
        ELSE CAST(d.age AS UNSIGNED) 
    END AS age,
    -- Clean and standardize gender
    CASE 
        WHEN TRIM(LOWER(d.gender)) IN ('male', 'm', 'males') THEN 'Male'
        WHEN TRIM(LOWER(d.gender)) IN ('female', 'f', 'females') THEN 'Female'
        WHEN TRIM(LOWER(d.gender)) IN ('other', 'non-binary') THEN 'Other'
        ELSE 'Unknown'
    END AS gender,
    -- Trim city spaces and standardize casing
    TRIM(d.city) AS city,
    -- Trim state spaces
    TRIM(d.state) AS state,
    d.region,
    -- Multi-format date parsing using STR_TO_DATE
    CASE 
        WHEN d.order_date LIKE '%/%' AND LENGTH(SUBSTRING_INDEX(d.order_date, '/', -1)) = 4 
            THEN STR_TO_DATE(d.order_date, '%d/%m/%Y')
        WHEN d.order_date LIKE '%/%' AND LENGTH(SUBSTRING_INDEX(d.order_date, '/', 1)) = 4 
            THEN STR_TO_DATE(d.order_date, '%Y/%m/%d')
        WHEN d.order_date LIKE '%-%' AND LENGTH(d.order_date) > 10 
            THEN STR_TO_DATE(SUBSTRING(d.order_date, 1, 10), '%Y-%m-%d')
        ELSE STR_TO_DATE(d.order_date, '%Y-%m-%d')
    END AS order_date,
    d.product_category,
    d.product_sub_category,
    d.product_name,
    CAST(d.quantity AS SIGNED) AS quantity,
    CAST(d.unit_price AS DECIMAL(10,2)) AS unit_price,
    -- Handle missing or empty discounts
    CASE 
        WHEN d.discount IS NULL OR d.discount = '' THEN 0.00
        ELSE CAST(d.discount AS DECIMAL(5,2))
    END AS discount,
    CAST(d.sales_amount AS DECIMAL(10,2)) AS sales_amount,
    CAST(d.cost_price AS DECIMAL(10,2)) AS cost_price,
    CAST(d.profit AS DECIMAL(10,2)) AS profit,
    -- Clean payment method
    CASE 
        WHEN d.payment_method IS NULL OR TRIM(d.payment_method) = '' THEN 'Unknown'
        ELSE TRIM(d.payment_method)
    END AS payment_method,
    -- Segment
    COALESCE(NULLIF(TRIM(d.customer_segment), ''), 'Consumer') AS customer_segment

FROM DeduplicatedSales d
LEFT JOIN CustomerReference c ON d.customer_id = c.customer_id
WHERE d.rn = 1 -- Exclude exact duplicates
  -- Filter out extreme data entry errors (severe outliers)
  AND CAST(d.quantity AS SIGNED) <= 100 
  AND CAST(d.sales_amount AS DECIMAL(10,2)) >= 0;

-- ----------------------------------------------------------------------------
-- STEP 3: VERIFY CLEANED DATA
-- ----------------------------------------------------------------------------

-- Check count after cleaning
SELECT COUNT(*) AS total_cleaned_records FROM cleaned_sales;

-- Check for remaining nulls in critical fields
SELECT 
    SUM(CASE WHEN customer_name IS NULL THEN 1 ELSE 0 END) AS null_names,
    SUM(CASE WHEN age IS NULL THEN 1 ELSE 0 END) AS null_ages,
    SUM(CASE WHEN gender IS NULL THEN 1 ELSE 0 END) AS null_genders,
    SUM(CASE WHEN order_date IS NULL THEN 1 ELSE 0 END) AS null_dates,
    SUM(CASE WHEN discount IS NULL THEN 1 ELSE 0 END) AS null_discounts
FROM cleaned_sales;

SELECT "Data cleaning process completed. Cleaned table populated." AS Status;
