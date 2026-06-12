# Power BI Dashboard Design Specifications

This document serves as the visual and structural design specification for the **Retail Sales Performance & Customer Insights Dashboard**. It outlines the data model, global design system, and detailed visual wireframes for each dashboard page.

---

## 1. Data Model (Star Schema)

To ensure maximum performance and clean filter propagation, the dataset is modeled as a **Star Schema** with one fact table and four dimension tables.

```mermaid
erDiagram
    DimCustomers ||--o{ FactSales : "Customer ID (1:N)"
    DimGeography ||--o{ FactSales : "Geography Key (1:N)"
    DimProducts ||--o{ FactSales : "Product ID (1:N)"
    DimCalendar ||--o{ FactSales : "Order Date (1:N)"

    FactSales {
        VARCHAR order_id PK
        VARCHAR customer_id FK
        VARCHAR product_id FK
        VARCHAR geography_key FK
        DATE order_date FK
        INT quantity
        DECIMAL unit_price
        DECIMAL discount
        DECIMAL sales_amount
        DECIMAL cost_price
        DECIMAL profit
        VARCHAR payment_method
    }

    DimCustomers {
        VARCHAR customer_id PK
        VARCHAR customer_name
        INT age
        VARCHAR gender
        VARCHAR customer_segment
        VARCHAR customer_segment_label
    }

    DimGeography {
        VARCHAR geography_key PK
        VARCHAR city
        VARCHAR state
        VARCHAR region
    }

    DimProducts {
        VARCHAR product_name PK
        VARCHAR product_category
        VARCHAR product_sub_category
        DECIMAL unit_price
    }

    DimCalendar {
        DATE date PK
        INT year
        INT quarter
        VARCHAR quarter_name
        INT month_number
        VARCHAR month_name
        INT week_number
        VARCHAR day_of_week
    }
```

### Relationship Properties
* **DimCustomers ➔ FactSales**: 1-to-many (`1:*`), single cross-filter direction (DimCustomers filters FactSales).
* **DimGeography ➔ FactSales**: 1-to-many (`1:*`), single cross-filter direction.
* **DimProducts ➔ FactSales**: 1-to-many (`1:*`), single cross-filter direction.
* **DimCalendar ➔ FactSales**: 1-to-many (`1:*`), single cross-filter direction.

---

## 2. Global Design System

We employ a premium, corporate **Dark Mode** aesthetic to give the dashboard a modern, command-center feel.

| Design Element | Token Value | Description |
| :--- | :--- | :--- |
| **Canvas Background** | `#0F172A` | Slate Dark (Solid background) |
| **Card Background** | `#1E293B` | Lighter Slate (For containers and card panels) |
| **Primary Accent** | `#38BDF8` | Cyan Blue (For main values and primary series) |
| **Secondary Accent** | `#818CF8` | Indigo Purple (For comparisons and secondary series) |
| **Success / Positive**| `#34D399` | Emerald Green (For margins, positive YoY growth) |
| **Warning / Loss** | `#FB7185` | Rose Red (For losses, negative outliers) |
| **Primary Text** | `#F8FAFC` | Ice White (Titles, KPIs, data labels) |
| **Secondary Text** | `#94A3B8` | Cool Gray (Subtitles, axis labels, legends) |
| **Typography** | `Inter` or `Outfit` | Clean, modern sans-serif fonts |

---

## 3. Page-by-Page Layouts & Wireframes

### Page 1: Executive Summary (Core Business Performance)
* **Purpose**: Overview of high-level performance metrics for senior executives.
* **Visual Structure**:
  * **Top Row (KPI Cards)**: 
    * `Total Revenue` (Large value: `$XX.XM`, small text underneath: `+X.X% YoY`)
    * `Total Profit` (`$X.XM`, `+X.X% YoY`)
    * `Profit Margin %` (`XX.X%`, Green/Red KPI indicator)
    * `Total Orders` (`XXX,XXX`, `+X.X% YoY`)
    * `Average Order Value` (`$XX.XX`)
  * **Middle Left**: *Revenue & Profit Monthly Trend* (Line chart with dual-axis: Revenue on column, Profit on line).
  * **Middle Right**: *Sales by Region* (Donut chart splitting East, West, Midwest, South).
  * **Bottom Row**: *Sales by State* (Horizontal bar chart showing Top 10 states by sales).
  * **Filters Pane (Right-Slide)**: Filter by `Year`, `Region`, `Segment`.

---

### Page 2: Customer Analytics & Segmentation
* **Purpose**: Profiling customer segments, lifetime value, and behavior.
* **Visual Structure**:
  * **KPI Cards**: `Total Customers`, `New Customers YTD`, `Repeat Customer Rate %` (Donut or gauge).
  * **Top Visual**: *Customer Distribution by RFM Segment* (Treemap or horizontal bar chart showing "Champions", "Loyal", "Promising", "At Risk", "Lost").
  * **Center Left**: *Customer Lifetime Value (CLV) Scatter Plot* (X-axis: Frequency, Y-axis: Recency, Bubble Size: Monetary).
  * **Center Right**: *Cohort Retention Matrix* (Table matrix of Cohort Year vs. Years Active, color-scaled).
  * **Bottom Table**: *Top 15 Customers by Revenue* (Columns: Customer Name, Segment, State, Total Orders, Total Revenue, Avg Order Value).

---

### Page 3: Product Analytics (Pareto & Profitability)
* **Purpose**: Evaluating product assortments and categorizing margin contributions.
* **Visual Structure**:
  * **KPI Cards**: `Active SKU Count`, `Best Seller Sub-Category`, `Avg Discount %`.
  * **Top Visual**: *Category & Sub-Category Contribution* (Decomposition Tree or Treemap showing Category ➔ Sub-Category ➔ Product Sales).
  * **Center Main (Pareto 80/20 Rule)**: *Cumulative Revenue by Product* (Combo Chart: Column showing product revenue sorted descending; Line showing Cumulative Sales % with a constant line at 80%).
  * **Bottom Left**: *Top 10 Products by Profit* (Bar chart).
  * **Bottom Right**: *Bottom 10 Products by Profit* (Bar chart, highlighting negative profit SKUs in Rose Red).

---

### Page 4: Regional Performance
* **Purpose**: Geographical deep-dive for regional managers.
* **Visual Structure**:
  * **Main Visual**: *Geographic Map Visual* (Filled map or bubble map of the United States. Bubble size represents Sales Amount; bubble color represents Profit Margin % - green to red).
  * **Left Side Table**: *State-wise Performance Matrix* (State, Sales, Profit, YoY Growth, Profit Margin, Sparkline trend).
  * **Right Top**: *Sales by Customer Segment & Region* (Stacked bar chart showing Consumer/Corporate/Home Office splits across East/West/Midwest/South).
  * **Right Bottom**: *Payment Method Preferences* (Clustered column chart showing Cash vs. Credit Card vs. PayPal vs. Debit Card).

---

### Page 5: Sales Forecasting
* **Purpose**: Future revenue planning and forward-looking analytics.
* **Visual Structure**:
  * **Main Visual**: *12-Month Revenue & Profit Forecast* (Line chart extending historical sales to 12 months in the future. Shade represents 95% Confidence Interval. Features Power BI Exponential Smoothing algorithm).
  * **Side Table**: *Forecast Table* (Forecast month, Projected Revenue, Upper Confidence Bound, Lower Confidence Bound).
  * **Bottom Row Cards**: 
    * `Projected Q1 Revenue` (DAX forecast target)
    * `Annual Growth Forecast %`
    * `Forecast Accuracy Rate` (Based on backtesting metrics)

---

## 4. Implementation Guide: Pareto 80/20 Chart in Power BI

To create the Pareto chart visual:
1. **Sort Products**: Add `Product Name` to the Shared Axis of a Line and Clustered Column Chart, sorted by `Total Revenue` descending.
2. **DAX for Cumulative Revenue %**:
   ```dax
   Cumulative Revenue % = 
   VAR TotalRev = CALCULATE([Total Revenue], ALLSELECTED('DimProducts'))
   VAR CurrentRev = [Total Revenue]
   VAR CumulativeRev = 
       CALCULATE(
           [Total Revenue],
           FILTER(
               ALLSELECTED('DimProducts'),
               [Total Revenue] >= CurrentRev
           )
       )
   RETURN
       DIVIDE(CumulativeRev, TotalRev, 0)
   ```
3. **Configure Visual**: Assign `Total Revenue` to Column Values, `Cumulative Revenue %` to Line Values, and format the Line Values axis as a Percentage (0% to 100%). Add a constant reference line at 80% on the Y-axis.
