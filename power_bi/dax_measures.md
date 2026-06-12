# Power BI DAX Measures Reference Guide

This document lists and explains the DAX (Data Analysis Expressions) measures designed for the **Retail Sales Performance & Customer Insights Dashboard**. These measures support key business questions, enable time intelligence, and drive interactive KPI visuals.

---

## 1. Core Financial & Volume Metrics

### Total Revenue
Calculates the aggregate gross sales amount.
```dax
Total Revenue = SUM('FactSales'[Sales Amount])
```
* **Format**: Currency (`$#,##0.00`)

### Total Cost
Calculates the aggregate product costs.
```dax
Total Cost = SUMX('FactSales', 'FactSales'[Quantity] * 'FactSales'[Cost Price])
```
* **Format**: Currency (`$#,##0.00`)

### Total Profit
Calculates the aggregate profit (Revenue minus Cost).
```dax
Total Profit = SUM('FactSales'[Profit])
```
* **Format**: Currency (`$#,##0.00`)

### Profit Margin %
Expresses profit as a percentage of total revenue. Uses `DIVIDE` to safely handle zero-division scenarios.
```dax
Profit Margin % = DIVIDE([Total Profit], [Total Revenue], 0)
```
* **Format**: Percentage (`0.0%`)

---

## 2. Order & Customer Averages

### Total Orders
Counts the unique number of sales transactions.
```dax
Total Orders = DISTINCTCOUNT('FactSales'[Order ID])
```
* **Format**: Whole Number (`#,##0`)

### Total Customers
Counts the unique number of active customers.
```dax
Total Customers = DISTINCTCOUNT('FactSales'[Customer ID])
```
* **Format**: Whole Number (`#,##0`)

### Average Order Value (AOV)
Calculates the average transaction value.
```dax
Average Order Value = DIVIDE([Total Revenue], [Total Orders], 0)
```
* **Format**: Currency (`$#,##0.00`)

### Average Unit Price
Calculates the average price per unit across sales lines.
```dax
Average Unit Price = AVERAGE('FactSales'[Unit Price])
```
* **Format**: Currency (`$#,##0.00`)

---

## 3. Time Intelligence Measures
> [!IMPORTANT]
> Time intelligence measures require a marked Date Table (`DimCalendar`) in the model with a 1-to-many relationship linking `DimCalendar[Date]` to `FactSales[Order Date]`.

### Month-to-Date (MTD) Sales
Calculates the accumulated revenue from the start of the current month.
```dax
MTD Sales = TOTALMTD([Total Revenue], 'DimCalendar'[Date])
```
* **Format**: Currency (`$#,##0.00`)

### Year-to-Date (YTD) Sales
Calculates the accumulated revenue from the start of the current calendar year.
```dax
YTD Sales = TOTALYTD([Total Revenue], 'DimCalendar'[Date])
```
* **Format**: Currency (`$#,##0.00`)

### Prior Year Sales (Same Period Last Year)
Calculates the sales in the equivalent period of the previous calendar year.
```dax
Prior Year Sales = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('DimCalendar'[Date]))
```
* **Format**: Currency (`$#,##0.00`)

### Year-over-Year (YoY) Revenue Growth %
Calculates the percentage change in sales comparing the current period to the same period in the previous year.
```dax
YoY Revenue Growth % = 
VAR CurrentSales = [Total Revenue]
VAR LYSales = [Prior Year Sales]
RETURN
    DIVIDE(CurrentSales - LYSales, LYSales, 0)
```
* **Format**: Percentage (`0.0%`)

### Prior Quarter Sales (Same Period Last Quarter)
Calculates the sales in the previous quarter.
```dax
Prior Quarter Sales = CALCULATE([Total Revenue], DATEADD('DimCalendar'[Date], -1, QUARTER))
```
* **Format**: Currency (`$#,##0.00`)

### Quarter-over-Quarter (QoQ) Revenue Growth %
Calculates the percentage change in sales comparing the current quarter to the previous quarter.
```dax
QoQ Revenue Growth % = 
VAR CurrentSales = [Total Revenue]
VAR LQSales = [Prior Quarter Sales]
RETURN
    DIVIDE(CurrentSales - LQSales, LQSales, 0)
```
* **Format**: Percentage (`0.0%`)

---

## 4. Advanced Analytics & Retention Metrics

### Customer Retention Rate (CRR)
Calculates the percentage of customers active in the current month who were also active in the previous month.
```dax
Customer Retention Rate = 
VAR CurrentPeriodCustomers = 
    VALUES('FactSales'[Customer ID])
VAR PriorPeriodCustomers = 
    CALCULATE(
        VALUES('FactSales'[Customer ID]),
        DATEADD('DimCalendar'[Date], -1, MONTH)
    )
VAR RetainedCustomers = 
    COUNTROWS(
        INTERSECT(CurrentPeriodCustomers, PriorPeriodCustomers)
    )
VAR PriorCustomerCount = 
    COUNTROWS(PriorPeriodCustomers)
RETURN
    DIVIDE(RetainedCustomers, PriorCustomerCount, 0)
```
* **Format**: Percentage (`0.0%`)

### 3-Month Moving Average (Rolling 3M Revenue)
Calculates a rolling average of revenue over the last three completed months to smooth out short-term fluctuations.
```dax
Rolling 3M Revenue = 
AVERAGEX(
    DATESINPERIOD('DimCalendar'[Date], LASTDATE('DimCalendar'[Date]), -3, MONTH),
    [Total Revenue]
)
```
* **Format**: Currency (`$#,##0.00`)

---

## 5. Forecasting & Target Metrics

### Next Year Revenue Target (5% Growth)
Establishes a baseline target for future performance.
```dax
Next Year Revenue Target = [Total Revenue] * 1.05
```
* **Format**: Currency (`$#,##0.00`)

### Forecast Revenue Upper Bound
Calculates a mock upper confidence interval bound (e.g., +10% target) to represent optimistic forecasting ranges.
```dax
Forecast Upper Limit = [Total Revenue] * 1.10
```

### Forecast Revenue Lower Bound
Calculates a mock lower confidence interval bound (e.g., -5% target) to represent conservative forecasting ranges.
```dax
Forecast Lower Limit = [Total Revenue] * 0.95
```
