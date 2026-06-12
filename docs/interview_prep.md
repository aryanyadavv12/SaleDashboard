# Project Interview Q&A Preparation Guide

This guide compiles **20 interview questions and answers** based on the **Retail Sales Performance & Customer Insights Dashboard** project. Use this to prepare for technical and behavioral interviews for entry-level and mid-level Data Analyst roles.

---

## Part 1: Data Cleaning & Database (SQL) Questions

### Q1: Can you describe the raw dataset's condition and the data quality issues you resolved?
**Answer**: The raw dataset was dirty, simulating real-world warehouse conditions. It had **1.5% exact duplicates** (representing network or input retries), **missing values** in columns like `Age` (1.5%), `Gender` (1.2%), and `Discount` (2.0%), and **date formatting issues** with mixed formats (e.g. `YYYY-MM-DD`, `DD/MM/YYYY`, and datetime strings). Furthermore, there were **price entry errors** resulting in massive negative profits and **quantity outliers** (quantities up to 500 units, representing wholesale bulk data entry anomalies in a retail set).

### Q2: How did you handle the mixed date formats in your MySQL database?
**Answer**: I used a conditional `CASE` statement combined with the `STR_TO_DATE()` function in the cleaning script. I evaluated string patterns:
* If the date contained `/` and had a 4-digit year at the end, I parsed it using `STR_TO_DATE(order_date, '%d/%m/%Y')`.
* If the date had the 4-digit year at the beginning, I used `%Y/%m/%d`.
* If the date was a standard timestamp with `-`, I extracted the date part and parsed it using `%Y-%m-%d`.
This dynamic parsing ensured that every date was correctly converted to MySQL's standard `DATE` format (`YYYY-MM-DD`) without throwing errors.

### Q3: Why did you import all columns as VARCHAR in the staging table instead of importing them directly into target types?
**Answer**: Raw CSV files often contain values that violate target datatypes, such as empty strings for null numbers, spelling errors, or non-standard date formats. If you attempt to load this directly into standard `INT`, `DECIMAL`, or `DATE` fields, the database load process (`LOAD DATA INFILE` or ETL script) will fail or corrupt the data. By loading all fields as `VARCHAR` into a staging table (`raw_sales`), we ensure 100% of rows are imported, allowing us to use SQL to validate, clean, and cast data safely into the production table (`cleaned_sales`).

### Q4: How did you handle duplicate records in SQL, and why is this method preferred?
**Answer**: I used the `ROW_NUMBER()` window function in a Common Table Expression (CTE):
```sql
WITH DeduplicatedSales AS (
    SELECT *,
           ROW_NUMBER() OVER(
               PARTITION BY order_id, customer_id, product_name, quantity, sales_amount, order_date
               ORDER BY order_id
           ) as rn
    FROM raw_sales
)
```
I partitioned by key transaction fields and selected only rows where `rn = 1`. This method is superior to `SELECT DISTINCT` because it gives you control over which duplicate row to keep (e.g. sorting by import timestamp or id) and handles partial duplicates where only a subset of columns are identical.

### Q5: Can you explain your SQL query for calculating Year-over-Year (YoY) revenue growth?
**Answer**: I used a CTE to aggregate sales by year, and then used the `LAG()` window function to fetch the sales of the previous year:
```sql
WITH AnnualSales AS (
    SELECT YEAR(order_date) AS sales_year, SUM(sales_amount) AS annual_revenue
    FROM cleaned_sales
    GROUP BY YEAR(order_date)
)
SELECT sales_year, annual_revenue,
       LAG(annual_revenue) OVER (ORDER BY sales_year) AS prev_year_revenue,
       ((annual_revenue - LAG(annual_revenue) OVER (ORDER BY sales_year)) / 
        LAG(annual_revenue) OVER (ORDER BY sales_year)) * 100 AS yoy_growth_pct
FROM AnnualSales;
```
`LAG()` allows comparing current row values to a previous row's value, which is perfect for time-series growth analysis without requiring self-joins.

### Q6: How did you implement Cohort Retention Analysis in SQL?
**Answer**: Cohort retention was computed in three steps:
1. I found the customer's acquisition cohort year using a CTE with `MIN(YEAR(order_date))`.
2. I joined this back to the transactions table to identify every active year for each customer and calculate the difference in years (`activity_year - cohort_year`).
3. I used conditional aggregation (`SUM(CASE WHEN year_diff = X THEN 1 ELSE 0 END)`) grouped by cohort year. This gave us the count of retained customers for Year 0, Year 1, and Year 2, which I converted to a percentage of the starting cohort size.

---

## Part 2: Python (Pandas & NumPy) Questions

### Q7: How did you handle missing values in the Customer Name column using Pandas?
**Answer**: Since customer details should be consistent across orders, I built a reference dictionary mapping `Customer ID` to their longest non-empty `Customer Name`. I then filled missing names by mapping the customer's ID against this reference dictionary:
```python
name_map = df[df['Customer Name'] != ''][['Customer ID', 'Customer Name']] \
    .sort_values(by='Customer Name', key=lambda x: x.str.len(), ascending=False) \
    .drop_duplicates(subset=['Customer ID']) \
    .set_index('Customer ID')['Customer Name'].to_dict()

df['Customer Name'] = df.apply(
    lambda r: name_map.get(r['Customer ID'], 'Unknown Customer') if r['Customer Name'] == '' else r['Customer Name'], 
    axis=1
)
```
This ensured that if "John Smith" left his name blank on his 5th order, Python populated it using his name from previous orders.

### Q8: What statistical technique did you use to detect outliers in Python?
**Answer**: I used the Interquartile Range (IQR) method. The IQR is calculated as the difference between the 75th percentile ($Q3$) and the 25th percentile ($Q1$). Outliers are defined as observations falling below $Q1 - 1.5 \times IQR$ or above $Q3 + 1.5 \times IQR$. By analyzing the distribution of `Quantity`, I flagged transactions with massive quantities (e.g. 500) as extreme entries that skew the mean, deciding to exclude them from the retail consumer analysis.

### Q9: Can you explain the logic behind your RFM customer segmentation code in Pandas?
**Answer**: 
* **Recency**: Calculated the difference between the max order date in the dataset and each customer's latest order date.
* **Frequency**: Counted the unique number of `Order ID`s per customer.
* **Monetary**: Calculated the sum of `Sales Amount` per customer.
I then used `pd.qcut()` to divide each metric into 5 quantiles, assigning scores from 1 to 5 (R was inverted since fewer days since purchase is better). I combined these to form an RFM score (out of 15) and grouped customers: scores $\ge 13$ were "Champions", $\ge 10$ "Loyal Customers", $\ge 8$ "Promising", $\ge 5$ "At Risk", and $< 5$ "Lost".

### Q10: Why is vectorization preferred over loops in Pandas?
**Answer**: Pandas is built on top of NumPy, which uses optimized C-code for vectorized operations. Applying operations to an entire Series (e.g., `df['Sales Amount'] * 0.15`) executes in parallel, whereas using a `for` loop or `.iterrows()` forces Pandas to process rows sequentially in Python, which is slow. Vectorization runs hundreds of times faster on large datasets like our 100k+ record set.

### Q11: What Python visualization libraries did you choose and why?
**Answer**: I used **Matplotlib** as the base library and **Seaborn** on top of it. Matplotlib provides raw plotting power and granular layout control, while Seaborn offers high-level interfaces to create complex plots like correlation heatmaps and styled bar charts with minimal code and cleaner default themes.

---

## Part 3: Power BI & DAX Questions

### Q12: Why is it important to create a dedicated Calendar/Date table in Power BI?
**Answer**: Power BI's built-in time intelligence functions (like `SAMEPERIODLASTYEAR`, `TOTALYTD`, and `DATEADD`) require a continuous, contiguous date key table with no gaps or duplicates. If you use the date column directly from a transaction fact table, which has gaps (days with no sales) or duplicate dates, time intelligence calculations will return incorrect values or fail. A marked Date Table guarantees calculation accuracy.

### Q13: What is the difference between Row Context and Filter Context in DAX?
**Answer**:
* **Row Context** is the active row processing environment. It occurs automatically in calculated columns or during iterative functions like `SUMX` and `FILTER`. It looks at values in the current row.
* **Filter Context** is the filtering applied to the model. It is defined by visual elements (row headers, column headers, slicers, filter panels). It determines which rows of the underlying data are aggregated.
* Calculations like `CALCULATE()` modify or override the active Filter Context.

### Q14: How does the CALCULATE function perform Context Transition?
**Answer**: Context Transition occurs when a Row Context is transformed into a Filter Context. This happens when you call a measure or wrap a formula inside `CALCULATE()` inside a row-iterator function like `SUMX` or `ADDCOLUMNS`. `CALCULATE` takes the values of all columns in the current row and applies them as filters to the entire data model, filtering the table to only matching records.

### Q15: Walk me through your DAX measure for Customer Retention Rate.
**Answer**:
```dax
Customer Retention Rate = 
VAR CurrentPeriodCustomers = VALUES('FactSales'[Customer ID])
VAR PriorPeriodCustomers = CALCULATE(VALUES('FactSales'[Customer ID]), DATEADD('DimCalendar'[Date], -1, MONTH))
VAR RetainedCustomers = COUNTROWS(INTERSECT(CurrentPeriodCustomers, PriorPeriodCustomers))
VAR PriorCustomerCount = COUNTROWS(PriorPeriodCustomers)
RETURN
    DIVIDE(RetainedCustomers, PriorCustomerCount, 0)
```
* `VALUES` returns a unique table of active customer IDs.
* `DATEADD` shifts the Calendar table back by 1 month to get the prior month's active customers.
* `INTERSECT` finds the overlapping customers active in both periods (retained).
* `DIVIDE` calculates the retention percentage safely.

### Q16: How did you implement forecasting in your Power BI dashboard?
**Answer**: I used Power BI's native forecasting feature in the **Analytics Pane** of the line chart visual. This uses **Exponential Smoothing** models to project future values based on historical trends and seasonality. I configured a 12-month forecast horizon with a 95% confidence interval, setting a seasonality cycle of 12 (since our data exhibits monthly repeating patterns) to account for annual seasonality.

---

## Part 4: Business Insights & Behavioral Questions

### Q17: Which product category has the highest margin, and which represents the biggest risk?
**Answer**: **Apparel** had the highest profit margin (**~62%**), representing a strong profit opportunity, though it contributed less to overall revenue. The biggest risk was the **Furniture** category: while it contributed **~24% of sales**, its net profit margin was only **~21%** due to high product costs, shipping logistics, and aggressive discounting (up to 35% off), resulting in several negative-margin transactions.

### Q18: What is the business value of the RFM analysis you performed?
**Answer**: Instead of treating all customers identically, RFM allows the marketing team to align resources based on value:
* **Champions** should receive loyalty rewards and early access.
* **Loyal Customers** can be cross-sold higher-value items.
* **At-Risk** customers can be targeted with automated reactivation discounts.
This optimization reduces customer acquisition costs (CAC) and increases Customer Lifetime Value (CLV).

### Q19: If the business wants to increase its profit margin by 3% next quarter, where would you recommend they focus?
**Answer**: Based on the data, I would recommend:
1. **Promotional Guardrails**: Place a hard cap of 15% on discounts for the Furniture category.
2. **Apparel Cross-Selling**: Boost promotional visibility for Apparel (62% margin) during high-value Tech checkouts.
3. **South Region Expansion**: Direct marketing spend to the South region, which is growing at +8.4% YoY.

### Q20: How did you verify that your data calculations were consistent across SQL, Python, and Power BI?
**Answer**: I verified consistency by double-checking core KPIs—Total Revenue, Total Profit, and Customer Counts—across all three environments:
1. Running SQL queries on the database.
2. Running `.sum()` operations in Pandas.
3. Building DAX measures in Power BI.
Ensuring the numbers matched confirmed that the cleaning, transformation, and calculations were identical across platforms.
