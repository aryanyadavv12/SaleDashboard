import os
import json
import pandas as pd
import numpy as np

# Set directories
current_dir = os.path.dirname(os.path.abspath(__file__))
workspace_dir = os.path.dirname(current_dir)
raw_csv_path = os.path.join(workspace_dir, "data", "raw_sales_data.csv")
clean_csv_path = os.path.join(workspace_dir, "data", "cleaned_sales_data.csv")
notebook_path = os.path.join(workspace_dir, "python", "sales_analytics.ipynb")

print("Starting python data cleaning and notebook generation...")

# ----------------------------------------------------------------------------
# 1. RUN ACTUAL DATA CLEANING (to generate cleaned_sales_data.csv)
# ----------------------------------------------------------------------------
if not os.path.exists(raw_csv_path):
    raise FileNotFoundError(f"Raw sales data not found at: {raw_csv_path}")

print(f"Loading raw dataset from {raw_csv_path}...")
df = pd.read_csv(raw_csv_path, dtype={
    'Order ID': str, 'Customer ID': str, 'Customer Name': str, 'Age': str, 
    'Gender': str, 'City': str, 'State': str, 'Region': str, 'Order Date': str,
    'Product Category': str, 'Product Sub-Category': str, 'Product Name': str,
    'Quantity': str, 'Unit Price': str, 'Discount': str, 'Sales Amount': str,
    'Cost Price': str, 'Profit': str, 'Payment Method': str, 'Customer Segment': str
})

original_shape = df.shape
print(f"Original shape: {original_shape}")

# Deduplication (Exact duplicates)
# Group by all columns and drop duplicates
df.drop_duplicates(inplace=True)
shape_after_dedup = df.shape
duplicates_removed = original_shape[0] - shape_after_dedup[0]
print(f"Duplicates removed: {duplicates_removed}")

# Trimming whitespaces and standardizing strings
string_cols = ['Customer Name', 'Gender', 'City', 'State', 'Payment Method', 'Customer Segment']
for col in string_cols:
    df[col] = df[col].fillna('').astype(str).str.strip()

# Standardize Gender
def clean_gender(val):
    val_lower = val.lower()
    if val_lower in ['male', 'm', 'males']:
        return 'Male'
    elif val_lower in ['female', 'f', 'females']:
        return 'Female'
    elif val_lower in ['other', 'non-binary']:
        return 'Other'
    else:
        return 'Unknown'

df['Gender'] = df['Gender'].apply(clean_gender)

# Standardize City Casing
df['City'] = df['City'].str.title()

# Impute Missing Customer Names using matching Customer IDs
# Map Customer ID to the longest (and non-empty) Customer Name
name_map = df[df['Customer Name'] != ''][['Customer ID', 'Customer Name']] \
    .sort_values(by='Customer Name', key=lambda x: x.str.len(), ascending=False) \
    .drop_duplicates(subset=['Customer ID']) \
    .set_index('Customer ID')['Customer Name'] \
    .to_dict()

def fill_name(row):
    name = row['Customer Name']
    cust_id = row['Customer ID']
    if name == '' or name == 'Unknown Customer':
        return name_map.get(cust_id, 'Unknown Customer')
    return name

df['Customer Name'] = df.apply(fill_name, axis=1)

# Parsing Numeric Columns
numeric_cols = ['Age', 'Quantity', 'Unit Price', 'Discount', 'Sales Amount', 'Cost Price', 'Profit']
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Impute Age with Average Age
avg_age = int(round(df['Age'].dropna().mean()))
df['Age'] = df['Age'].fillna(avg_age).astype(int)

# Impute Discount with 0.00
df['Discount'] = df['Discount'].fillna(0.0)

# Impute Payment Method with 'Unknown'
df['Payment Method'] = df['Payment Method'].replace('', 'Unknown')

# Parse Dates with mixed format support
df['Order Date'] = pd.to_datetime(df['Order Date'], format='mixed', errors='coerce')

# Filter Outliers and Severe Errors
# - Filter out quantities > 100 (extreme bulk order errors)
# - Filter out negative sales amounts
df = df[df['Quantity'] <= 100]
df = df[df['Sales Amount'] >= 0]

# Standardize float format and re-calculate profit
# to ensure it strictly matches sales_amount - qty * cost_price
df['Sales Amount'] = df['Sales Amount'].round(2)
df['Unit Price'] = df['Unit Price'].round(2)
df['Cost Price'] = df['Cost Price'].round(2)
df['Profit'] = (df['Sales Amount'] - (df['Quantity'] * df['Cost Price'])).round(2)

# Export cleaned data
df.to_csv(clean_csv_path, index=False)
print(f"Cleaned dataset exported to {clean_csv_path}. Shape: {df.shape}")


# ----------------------------------------------------------------------------
# 2. WRITE PORTFOLIO-READY JUPYTER NOTEBOOK (.ipynb)
# ----------------------------------------------------------------------------
print("Generating sales_analytics.ipynb JSON structure...")

notebook_content = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Retail Sales Performance & Customer Insights Dashboard\n",
    "### Python Phase: Data Cleaning, EDA, and Customer Segmentation (RFM Analysis)\n",
    "\n",
    "**Project Description:**  \n",
    "This notebook demonstrates the end-to-end Python workflow for a retail sales performance dataset containing over 100,000 transaction records. As a Data Analyst, the goal is to perform data profiling, cleaning, outlier treatment, feature engineering, and segmenting customers using the RFM (Recency, Frequency, Monetary) model.\n",
    "\n",
    "**Objective:**  \n",
    "1. **Data Profiling & Preprocessing**: Handle duplicates, parse inconsistent dates, trim formatting errors, and impute missing fields.\n",
    "2. **Outlier Identification**: Identify and filter transactional system errors (e.g., negative sales, extreme quantities).\n",
    "3. **Feature Engineering (RFM Analysis)**: Build recency, frequency, and monetary scores to segment the customer base.\n",
    "4. **Exploratory Visualizations**: Analyze monthly revenue trends, product category profitability, correlations, and customer distribution.\n",
    "5. **Export Data**: Save the cleaned dataset for visualization in Power BI."
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 1: Import Libraries and Load Data"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import os\n",
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "from datetime import datetime\n",
    "\n",
    "# Set plotting aesthetics\n",
    "sns.set_theme(style=\"whitegrid\")\n",
    "plt.rcParams[\"figure.figsize\"] = (12, 6)\n",
    "plt.rcParams[\"font.size\"] = 12\n",
    "\n",
    "print(\"Libraries successfully imported!\")"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Load raw sales dataset\n",
    "raw_data_path = \"../data/raw_sales_data.csv\"\n",
    "df_raw = pd.read_csv(raw_data_path)\n",
    "print(f\"Raw dataset dimensions: {df_raw.shape[0]:,} rows and {df_raw.shape[1]} columns.\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 2: Data Quality & Profiling"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Inspect column data types and missing values\n",
    "df_raw.info()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Check counts of null/missing values in each column\n",
    "print(\"Missing values per column:\")\n",
    "df_raw.isnull().sum()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Find exact duplicate rows\n",
    "duplicate_count = df_raw.duplicated().sum()\n",
    "print(f\"Total exact duplicate records: {duplicate_count:,} ({duplicate_count/len(df_raw)*100:.2f}% of data)\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 3: Data Cleaning & Preprocessing"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Copy raw dataframe for cleaning\n",
    "df_clean = df_raw.copy()\n",
    "\n",
    "# 1. Remove exact duplicates\n",
    "df_clean.drop_duplicates(inplace=True)\n",
    "print(f\"Dimensions after deduplication: {df_clean.shape[0]:,} rows.\")"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# 2. Clean up trailing/leading spaces in categorical columns\n",
    "categorical_cols = ['Customer Name', 'Gender', 'City', 'State', 'Payment Method', 'Customer Segment']\n",
    "for col in categorical_cols:\n",
    "    df_clean[col] = df_clean[col].fillna('').astype(str).str.strip()\n",
    "\n",
    "# 3. Standardize 'Gender' format ('MALE', 'male', 'M' -> 'Male'; 'FEMALE', 'female', 'F' -> 'Female')\n",
    "gender_mapping = {\n",
    "    'male': 'Male', 'male ': 'Male', 'm': 'Male', 'male': 'Male', 'male  ': 'Male', 'male   ': 'Male', 'males': 'Male', 'male': 'Male', 'male': 'Male',\n",
    "    'female': 'Female', 'female ': 'Female', 'f': 'Female', 'female': 'Female', 'female  ': 'Female', 'female   ': 'Female', 'females': 'Female',\n",
    "    'other': 'Other', 'non-binary': 'Other', '': 'Unknown'\n",
    "}\n",
    "\n",
    "def standardize_gender(val):\n",
    "    val_clean = str(val).lower().strip()\n",
    "    if val_clean in ['male', 'm', 'males']:\n",
    "        return 'Male'\n",
    "    elif val_clean in ['female', 'f', 'females']:\n",
    "        return 'Female'\n",
    "    elif val_clean in ['other', 'non-binary']:\n",
    "        return 'Other'\n",
    "    else:\n",
    "        return 'Unknown'\n",
    "\n",
    "df_clean['Gender'] = df_clean['Gender'].apply(standardize_gender)\n",
    "print(\"Standardized Gender Counts:\")\n",
    "print(df_clean['Gender'].value_counts())"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# 4. Standardize City and State casing (Title Case)\n",
    "df_clean['City'] = df_clean['City'].str.title()\n",
    "df_clean['State'] = df_clean['State'].str.title()\n",
    "\n",
    "# 5. Standardize Date parsing (handles mixed date formatting in raw file)\n",
    "df_clean['Order Date'] = pd.to_datetime(df_clean['Order Date'], format='mixed', errors='coerce')\n",
    "print(f\"Failed date parsing count: {df_clean['Order Date'].isna().sum()}\")"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# 6. Imputing Missing Customer Names using matching Customer IDs\n",
    "# Map each customer ID to their most frequent name\n",
    "name_ref_map = df_clean[df_clean['Customer Name'] != ''][['Customer ID', 'Customer Name']] \\\n",
    "    .sort_values(by='Customer Name', key=lambda x: x.str.len(), ascending=False) \\\n",
    "    .drop_duplicates(subset=['Customer ID']) \\\n",
    "    .set_index('Customer ID')['Customer Name'] \\\n",
    "    .to_dict()\n",
    "\n",
    "df_clean['Customer Name'] = df_clean.apply(\n",
    "    lambda r: name_ref_map.get(r['Customer ID'], 'Unknown Customer') if r['Customer Name'] == '' else r['Customer Name'], \n",
    "    axis=1\n",
    ")\n",
    "\n",
    "# 7. Imputing Age, Discount, and Payment Method\n",
    "mean_age = int(round(pd.to_numeric(df_clean['Age'], errors='coerce').mean()))\n",
    "df_clean['Age'] = pd.to_numeric(df_clean['Age'], errors='coerce').fillna(mean_age).astype(int)\n",
    "df_clean['Discount'] = pd.to_numeric(df_clean['Discount'], errors='coerce').fillna(0.0)\n",
    "df_clean['Payment Method'] = df_clean['Payment Method'].replace('', 'Unknown')\n",
    "\n",
    "print(\"Imputations complete!\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 4: Outlier Treatment & Business Rules Validation"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Convert metrics to numbers\n",
    "metrics = ['Quantity', 'Unit Price', 'Sales Amount', 'Cost Price', 'Profit']\n",
    "for col in metrics:\n",
    "    df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')\n",
    "\n",
    "# Check for outliers\n",
    "print(df_clean[['Quantity', 'Sales Amount', 'Profit']].describe())"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Filter Outliers based on business constraints:\n",
    "# Exclude bulk order errors (quantity > 100)\n",
    "# Exclude negative sales entries (system input errors)\n",
    "df_clean = df_clean[(df_clean['Quantity'] <= 100) & (df_clean['Sales Amount'] >= 0)]\n",
    "\n",
    "# Recalculate Profit based on strict business logic: Sales Amount - (Quantity * Cost Price)\n",
    "df_clean['Profit'] = (df_clean['Sales Amount'] - (df_clean['Quantity'] * df_clean['Cost Price'])).round(2)\n",
    "\n",
    "print(f\"Final clean data dimensions: {df_clean.shape[0]:,} rows.\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 5: Feature Engineering - RFM Customer Segmentation\n",
    "RFM Analysis is a database marketing segmentation technique based on customer behavior. We segment customers based on:\n",
    "- **Recency (R)**: How recently did the customer purchase? (Days since last purchase)\n",
    "- **Frequency (F)**: How often do they purchase? (Number of unique transactions)\n",
    "- **Monetary Value (M)**: How much money do they spend? (Sum of purchase values)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Define reference date as the maximum date in our dataset\n",
    "reference_date = df_clean['Order Date'].max()\n",
    "print(f\"Reference date for Recency: {reference_date.strftime('%Y-%m-%d')}\")\n",
    "\n",
    "# Aggregate metrics per customer\n",
    "rfm = df_clean.groupby('Customer ID').agg({\n",
    "    'Order Date': lambda x: (reference_date - x.max()).days,  # Recency\n",
    "    'Order ID': 'nunique',                                    # Frequency\n",
    "    'Sales Amount': 'sum'                                     # Monetary\n",
    "}).rename(columns={\n",
    "    'Order Date': 'Recency',\n",
    "    'Order ID': 'Frequency',\n",
    "    'Sales Amount': 'Monetary'\n",
    "})\n",
    "\n",
    "print(\"RFM Table Sample:\")\n",
    "print(rfm.head())"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Divide customers into quintiles (1-5 scores) for R, F, M\n",
    "# Note: For Recency, a lower number of days is better, so it gets a higher score.\n",
    "rfm['R_Score'] = pd.qcut(rfm['Recency'], q=5, labels=[5, 4, 3, 2, 1])\n",
    "rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5])\n",
    "rfm['M_Score'] = pd.qcut(rfm['Monetary'], q=5, labels=[1, 2, 3, 4, 5])\n",
    "\n",
    "# Combine RFM Scores\n",
    "rfm['RFM_Segment'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)\n",
    "rfm['RFM_Score'] = rfm[['R_Score', 'F_Score', 'M_Score']].astype(int).sum(axis=1)\n",
    "\n",
    "# Map scores to business segments\n",
    "def segment_customer(row):\n",
    "    r = row['R_Score']\n",
    "    f = row['F_Score']\n",
    "    m = row['M_Score']\n",
    "    score = row['RFM_Score']\n",
    "    \n",
    "    if score >= 13:\n",
    "        return 'Champions'\n",
    "    elif score >= 10:\n",
    "        return 'Loyal Customers'\n",
    "    elif score >= 8:\n",
    "        return 'Promising / Potential'\n",
    "    elif score >= 5:\n",
    "        return 'At Risk / Sleeping'\n",
    "    else:\n",
    "        return 'Lost Customers'\n",
    "\n",
    "rfm['Customer Segment Label'] = rfm.apply(segment_customer, axis=1)\n",
    "print(\"RFM Customer Segment Distribution:\")\n",
    "print(rfm['Customer Segment Label'].value_counts(normalize=True)*100)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Merge customer RFM segment back to main dataset for reporting\n",
    "df_final = df_clean.merge(rfm[['Customer Segment Label']], on='Customer ID', how='left')\n",
    "print(f\"Final Dataset Shape: {df_final.shape}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 6: Exploratory Data Visualization"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# A. Monthly Revenue Trend\n",
    "df_trend = df_final.set_index('Order Date').resample('M')['Sales Amount'].sum().reset_index()\n",
    "plt.figure(figsize=(14, 6))\n",
    "plt.plot(df_trend['Order Date'], df_trend['Sales Amount'], marker='o', linewidth=2.5, color='#1f77b4')\n",
    "plt.title('Monthly Sales Trend (2023 - 2025)', fontsize=16, fontweight='bold')\n",
    "plt.xlabel('Date', fontsize=12)\n",
    "plt.ylabel('Total Sales ($)', fontsize=12)\n",
    "plt.grid(True, linestyle='--', alpha=0.6)\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# B. Customer RFM Segments Distribution\n",
    "segment_counts = rfm['Customer Segment Label'].value_counts().reset_index()\n",
    "plt.figure(figsize=(10, 6))\n",
    "sns.barplot(x='count', y='Customer Segment Label', data=segment_counts, palette='viridis')\n",
    "plt.title('Customer Distribution by RFM Segment', fontsize=16, fontweight='bold')\n",
    "plt.xlabel('Number of Customers', fontsize=12)\n",
    "plt.ylabel('Segment', fontsize=12)\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# C. Correlation Matrix of Numerical Metrics\n",
    "numeric_df = df_final[['Age', 'Quantity', 'Unit Price', 'Discount', 'Sales Amount', 'Cost Price', 'Profit']]\n",
    "plt.figure(figsize=(8, 6))\n",
    "sns.heatmap(numeric_df.corr(), annot=True, cmap='coolwarm', fmt='.2f', linewidths=0.5)\n",
    "plt.title('Correlation Heatmap of Transaction Metrics', fontsize=16, fontweight='bold')\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# D. Profit Margin by Product Category\n",
    "category_perf = df_final.groupby('Product Category').agg({\n",
    "    'Sales Amount': 'sum',\n",
    "    'Profit': 'sum'\n",
    "}).reset_index()\n",
    "category_perf['Profit Margin %'] = (category_perf['Profit'] / category_perf['Sales Amount']) * 100\n",
    "\n",
    "plt.figure(figsize=(10, 5))\n",
    "sns.barplot(x='Product Category', y='Profit Margin %', data=category_perf, palette='crest')\n",
    "plt.title('Average Profit Margin % by Product Category', fontsize=16, fontweight='bold')\n",
    "plt.ylabel('Profit Margin (%)', fontsize=12)\n",
    "plt.ylim(0, max(category_perf['Profit Margin %']) + 5)\n",
    "for index, row in category_perf.iterrows():\n",
    "    plt.text(index, row['Profit Margin %'] + 0.5, f\"{row['Profit Margin %']:.1f}%\", color='black', ha=\"center\", fontweight='bold')\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 7: Export Cleaned Dataset"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Save cleaned dataset to CSV\n",
    "output_path = \"../data/cleaned_sales_data.csv\"\n",
    "df_final.to_csv(output_path, index=False)\n",
    "print(f\"Cleaned dataset saved successfully at '{output_path}' with {df_final.shape[0]:,} rows and {df_final.shape[1]} columns!\")"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 2
}

with open(notebook_path, "w", encoding="utf-8") as f:
    json.dump(notebook_content, f, indent=1)

print(f"Jupyter notebook file written to {notebook_path}!")
print("Notebook generation completed successfully!")
