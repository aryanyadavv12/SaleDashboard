-- ============================================================================
-- PROJECT: Retail Sales Performance & Customer Insights Dashboard
-- PHASE: 1. SQL Database and Table Setup (MySQL)
-- FILE: 01_db_table_setup.sql
-- DESCRIPTION: Sets up the database, raw staging table, and cleaned production table.
-- ============================================================================

-- 1. Create Database
CREATE DATABASE IF NOT EXISTS retail_sales_db;
USE retail_sales_db;

-- 2. Drop Staging Table if exists to allow re-runs
DROP TABLE IF EXISTS raw_sales;

-- 3. Create Staging Table (raw_sales)
-- Using VARCHAR for numeric and date fields to accommodate raw formats, 
-- missing values, and inconsistent entries during initial load.
CREATE TABLE raw_sales (
    order_id VARCHAR(100),
    customer_id VARCHAR(100),
    customer_name VARCHAR(255),
    age VARCHAR(50),
    gender VARCHAR(50),
    city VARCHAR(255),
    state VARCHAR(255),
    region VARCHAR(100),
    order_date VARCHAR(100),
    product_category VARCHAR(255),
    product_sub_category VARCHAR(255),
    product_name VARCHAR(255),
    quantity VARCHAR(50),
    unit_price VARCHAR(50),
    discount VARCHAR(50),
    sales_amount VARCHAR(50),
    cost_price VARCHAR(50),
    profit VARCHAR(50),
    payment_method VARCHAR(100),
    customer_segment VARCHAR(100)
);

-- 4. Instruction for Data Import (MySQL LOAD DATA INFILE)
-- NOTE: Update the file path to point to your local raw_sales_data.csv.
-- In a MySQL environment, secure_file_priv configuration may require placing 
-- the CSV in a specific folder (e.g., /var/lib/mysql-files/ or C:/ProgramData/MySQL/MySQL Server X.X/Uploads/).
-- If importing via GUI (e.g., MySQL Workbench or DBeaver), use the Import Wizard.

/*
LOAD DATA INFILE 'D:/.thumbnails/Desktop/SaleDashboard/data/raw_sales_data.csv'
INTO TABLE raw_sales
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(order_id, customer_id, customer_name, age, gender, city, state, region, 
 order_date, product_category, product_sub_category, product_name, quantity, 
 unit_price, discount, sales_amount, cost_price, profit, payment_method, customer_segment);
*/

-- 5. Create Cleaned Production Table (cleaned_sales)
-- This table contains strict data types, indexes, and primary keys for analysis.
DROP TABLE IF EXISTS cleaned_sales;

CREATE TABLE cleaned_sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    customer_id VARCHAR(50) NOT NULL,
    customer_name VARCHAR(150) DEFAULT 'Unknown',
    age INT,
    gender VARCHAR(20) DEFAULT 'Unknown',
    city VARCHAR(150),
    state VARCHAR(150),
    region VARCHAR(50),
    order_date DATE NOT NULL,
    product_category VARCHAR(100),
    product_sub_category VARCHAR(100),
    product_name VARCHAR(255),
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    discount DECIMAL(5, 2) DEFAULT 0.00,
    sales_amount DECIMAL(10, 2) NOT NULL,
    cost_price DECIMAL(10, 2) NOT NULL,
    profit DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(50) DEFAULT 'Unknown',
    customer_segment VARCHAR(50) DEFAULT 'Consumer',
    
    -- Indexes for performance tuning
    INDEX idx_order_date (order_date),
    INDEX idx_customer (customer_id),
    INDEX idx_product (product_name),
    INDEX idx_region (region)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SELECT "Setup script completed. Staging and cleaned tables created successfully." AS Status;
