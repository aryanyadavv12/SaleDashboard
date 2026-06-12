import os
import random
import csv
from datetime import datetime, timedelta

# Define output path
output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(output_dir, exist_ok=True)
output_file = os.path.join(output_dir, "raw_sales_data.csv")

print(f"Generating synthetic dataset. Output path: {output_file}")

# Set random seed for reproducibility
random.seed(42)

# Define product catalog: (Category, Sub-Category, Product Name, Base Price, Cost Percentage)
product_catalog = [
    # Technology
    ("Technology", "Laptops", "Dell XPS 15", 1500.0, 0.70),
    ("Technology", "Laptops", "MacBook Pro 16", 2499.0, 0.65),
    ("Technology", "Laptops", "Lenovo ThinkPad X1", 1299.0, 0.68),
    ("Technology", "Smartphones", "iPhone 15 Pro", 999.0, 0.60),
    ("Technology", "Smartphones", "Samsung Galaxy S24", 899.0, 0.62),
    ("Technology", "Smartphones", "Google Pixel 8", 699.0, 0.65),
    ("Technology", "Accessories", "Logitech MX Master 3", 99.0, 0.45),
    ("Technology", "Accessories", "Apple AirPods Pro", 249.0, 0.50),
    ("Technology", "Accessories", "Anker PowerBank 20k", 49.0, 0.40),
    
    # Furniture
    ("Furniture", "Chairs", "Herman Miller Aeron", 1200.0, 0.55),
    ("Furniture", "Chairs", "Ergonomic Office Chair", 249.0, 0.50),
    ("Furniture", "Chairs", "Gaming Chair", 199.0, 0.48),
    ("Furniture", "Tables", "Standing Desk", 499.0, 0.50),
    ("Furniture", "Tables", "Wooden Dining Table", 599.0, 0.45),
    ("Furniture", "Tables", "Glass Coffee Table", 149.0, 0.40),
    ("Furniture", "Storage", "3-Drawer File Cabinet", 89.0, 0.50),
    ("Furniture", "Storage", "Wooden Bookshelf", 179.0, 0.45),
    ("Furniture", "Storage", "Wardrobe Organizer", 129.0, 0.40),
    
    # Office Supplies
    ("Office Supplies", "Paper", "A4 Copy Paper", 7.5, 0.30),
    ("Office Supplies", "Paper", "Premium Cardstock", 15.0, 0.35),
    ("Office Supplies", "Paper", "Sticky Notes 12-Pack", 9.9, 0.25),
    ("Office Supplies", "Art Supplies", "Sharpie Markers Pack", 12.0, 0.30),
    ("Office Supplies", "Art Supplies", "Colored Pencils Set", 18.0, 0.35),
    ("Office Supplies", "Art Supplies", "Sketchbook Medium", 10.5, 0.30),
    ("Office Supplies", "Organizers", "Desk Organizer Tray", 14.9, 0.40),
    ("Office Supplies", "Organizers", "Heavy Duty Stapler", 19.9, 0.35),
    ("Office Supplies", "Organizers", "Ring Binder 1-inch", 4.5, 0.20),
    
    # Apparel
    ("Apparel", "Men's Wear", "Slim Fit Chinos", 45.0, 0.35),
    ("Apparel", "Men's Wear", "Casual Denim Shirt", 39.0, 0.30),
    ("Apparel", "Men's Wear", "Crewneck Sweater", 49.0, 0.35),
    ("Apparel", "Women's Wear", "Summer Floral Dress", 59.0, 0.30),
    ("Apparel", "Women's Wear", "High-Waisted Leggings", 35.0, 0.25),
    ("Apparel", "Women's Wear", "Classic Blazer", 79.0, 0.35),
    ("Apparel", "Footwear", "Running Sneakers", 89.0, 0.40),
    ("Apparel", "Footwear", "Leather Loafers", 110.0, 0.45),
    ("Apparel", "Footwear", "Canvas Skate Shoes", 55.0, 0.35)
]

# Geographic setup
geography = [
    # (City, State, Region)
    ("New York", "New York", "East"),
    ("Boston", "Massachusetts", "East"),
    ("Philadelphia", "Pennsylvania", "East"),
    ("Miami", "Florida", "South"),
    ("Atlanta", "Georgia", "South"),
    ("Dallas", "Texas", "South"),
    ("Houston", "Texas", "South"),
    ("Chicago", "Illinois", "Midwest"),
    ("Detroit", "Michigan", "Midwest"),
    ("Minneapolis", "Minnesota", "Midwest"),
    ("Los Angeles", "California", "West"),
    ("San Francisco", "California", "West"),
    ("Seattle", "Washington", "West"),
    ("Denver", "Colorado", "West"),
    ("Phoenix", "Arizona", "West")
]

# Customer Names (first, last)
first_names = ["John", "Jane", "Robert", "Mary", "Michael", "Patricia", "William", "Jennifer", "David", "Elizabeth",
               "Richard", "Barbara", "Joseph", "Susan", "Thomas", "Jessica", "Charles", "Sarah", "Christopher", "Karen",
               "Daniel", "Lisa", "Matthew", "Nancy", "Anthony", "Betty", "Mark", "Sandra", "Donald", "Ashley",
               "Steven", "Dorothy", "Paul", "Kimberly", "Andrew", "Emily", "Joshua", "Donna", "Kenneth", "Michelle"]
last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
              "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
              "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
              "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores"]

# Payment methods and customer segments
payment_methods = ["Credit Card", "Debit Card", "PayPal", "Cash"]
segments = ["Consumer", "Corporate", "Home Office"]

# Generate Customer Master (to ensure repeat customers)
num_customers = 5000
customers = []
for i in range(num_customers):
    cust_id = f"CUST-{10000 + i}"
    first = random.choice(first_names)
    last = random.choice(last_names)
    name = f"{first} {last}"
    age = random.randint(18, 75)
    gender = random.choices(["Male", "Female", "Other"], weights=[48, 48, 4], k=1)[0]
    
    # Associate a home geography and segment
    geo = random.choice(geography)
    segment = random.choices(segments, weights=[60, 25, 15], k=1)[0]
    
    customers.append({
        "Customer ID": cust_id,
        "Customer Name": name,
        "Age": age,
        "Gender": gender,
        "City": geo[0],
        "State": geo[1],
        "Region": geo[2],
        "Customer Segment": segment
    })

# Time parameters
start_date = datetime(2023, 1, 1)
end_date = datetime(2025, 12, 31)
date_delta = (end_date - start_date).days

# Target size
target_records = 105000
data_rows = []

print(f"Creating base transaction data...")

# Generate rows
for i in range(target_records):
    # Select customer
    cust = random.choice(customers)
    
    # Pick a random date
    days_to_add = random.randint(0, date_delta)
    order_date = start_date + timedelta(days=days_to_add)
    
    # Order ID format: ORD-YYYY-Sequential
    # To represent multiple items in an order, we will share Order ID sometimes
    # (let's say 25% of orders have multiple items)
    
    # Choose product
    product = random.choice(product_catalog)
    category, sub_cat, prod_name, unit_price, cost_pct = product
    
    # Business logic calculations
    qty = random.choices(
        list(range(1, 11)) + [15, 20],  # Mostly 1-10, occasional slightly larger quantities
        weights=[30, 25, 15, 10, 8, 5, 3, 2, 1, 1, 0.5, 0.5],
        k=1
    )[0]
    
    # Discount (0 to 0.35)
    discount = random.choices(
        [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35],
        weights=[50, 15, 10, 10, 5, 5, 3, 2],
        k=1
    )[0]
    
    # Calculations
    sales_amount = round((qty * unit_price) * (1 - discount), 2)
    cost_price = round(unit_price * cost_pct, 2)
    profit = round(sales_amount - (qty * cost_price), 2)
    
    pay_method = random.choice(payment_methods)
    
    # Create base dictionary
    row = {
        "Order ID": "", # Will fill in second pass to allow multi-item orders
        "Customer ID": cust["Customer ID"],
        "Customer Name": cust["Customer Name"],
        "Age": cust["Age"],
        "Gender": cust["Gender"],
        "City": cust["City"],
        "State": cust["State"],
        "Region": cust["Region"],
        "Order Date": order_date,
        "Product Category": category,
        "Product Sub-Category": sub_cat,
        "Product Name": prod_name,
        "Quantity": qty,
        "Unit Price": unit_price,
        "Discount": discount,
        "Sales Amount": sales_amount,
        "Cost Price": cost_price,
        "Profit": profit,
        "Payment Method": pay_method,
        "Customer Segment": cust["Customer Segment"]
    }
    data_rows.append(row)

# Sort by date to assign order IDs sequentially
data_rows.sort(key=lambda x: x["Order Date"])

# Assign Order IDs (approx. 20% order aggregation)
current_order_id = 100001
current_date = None
last_cust_id = None
order_seq = 1

for idx, row in enumerate(data_rows):
    # Decide whether to reuse order ID (same day, same customer)
    if idx > 0 and random.random() < 0.20 and data_rows[idx-1]["Customer ID"] == row["Customer ID"] and data_rows[idx-1]["Order Date"].date() == row["Order Date"].date():
        row["Order ID"] = f"ORD-{row['Order Date'].year}-{current_order_id}"
    else:
        current_order_id += 1
        row["Order ID"] = f"ORD-{row['Order Date'].year}-{current_order_id}"

# Let's inject anomalies into ~15% of records to make it interesting
print("Injecting anomalies (missing values, duplicates, outliers, inconsistent formatting)...")

# 1. Duplicate records (approx 1.5% exact duplicates)
num_duplicates = int(target_records * 0.015)
duplicate_indices = random.sample(range(target_records), num_duplicates)
duplicates_to_append = []
for idx in duplicate_indices:
    # Append exact duplicates
    dup_row = data_rows[idx].copy()
    duplicates_to_append.append(dup_row)

# 2. Inconsistent Date formats
# Normally YYYY-MM-DD
# We will change some to DD/MM/YYYY, YYYY/MM/DD, or Datetime strings
date_anomalies_cnt = 0
for idx in range(target_records):
    row = data_rows[idx]
    dt = row["Order Date"]
    r = random.random()
    if r < 0.01: # 1% DD/MM/YYYY
        row["Order Date"] = dt.strftime("%d/%m/%Y")
        date_anomalies_cnt += 1
    elif r < 0.02: # 1% YYYY/MM/DD
        row["Order Date"] = dt.strftime("%Y/%m/%d")
        date_anomalies_cnt += 1
    elif r < 0.03: # 1% Datetime string
        row["Order Date"] = dt.strftime("%Y-%m-%d %H:%M:%S")
        date_anomalies_cnt += 1
    else:
        row["Order Date"] = dt.strftime("%Y-%m-%d")

# 3. Missing values (Nulls)
for idx in range(target_records):
    # Customer Name: ~0.8% nulls
    if random.random() < 0.008:
        data_rows[idx]["Customer Name"] = ""
    # Age: ~1.5% nulls
    if random.random() < 0.015:
        data_rows[idx]["Age"] = ""
    # Gender: ~1.2% nulls
    if random.random() < 0.012:
        data_rows[idx]["Gender"] = ""
    # Discount: ~2.0% nulls
    if random.random() < 0.020:
        data_rows[idx]["Discount"] = ""
    # Payment Method: ~1.0% nulls
    if random.random() < 0.010:
        data_rows[idx]["Payment Method"] = ""

# 4. Inconsistent Formatting
for idx in range(target_records):
    row = data_rows[idx]
    # Gender capitalization and abbreviations: 'MALE', 'male', 'M', 'FEMALE', 'female', 'F', '  Female  '
    if row["Gender"]:
        r = random.random()
        if r < 0.05:
            if row["Gender"] == "Male":
                row["Gender"] = random.choice(["MALE", "male", "M", " Male "])
            elif row["Gender"] == "Female":
                row["Gender"] = random.choice(["FEMALE", "female", "F", " Female "])
    
    # State trimming issues: trailing spaces (e.g. 'California ', ' Texas')
    r_state = random.random()
    if r_state < 0.05:
        row["State"] = f" {row['State']} "
    
    # City trimming or casing issues
    r_city = random.random()
    if r_city < 0.03:
        row["City"] = row["City"].upper()
    elif r_city < 0.06:
        row["City"] = f"  {row['City']}"

# 5. Outliers (Quantity & profit anomalies)
outlier_cnt = 0
for idx in range(target_records):
    row = data_rows[idx]
    r = random.random()
    if r < 0.0015: # 0.15% extreme quantity outliers
        row["Quantity"] = random.choice([250, 500, 1000])
        # Recalculate Sales Amount & Profit based on outlier quantity to keep it mathematically matching
        qty = row["Quantity"]
        # Find product in catalog to get pricing
        # We can just use the row's unit price
        row["Sales Amount"] = round((qty * row["Unit Price"]) * (1 - (row["Discount"] if row["Discount"] else 0.0)), 2)
        row["Profit"] = round(row["Sales Amount"] - (qty * row["Cost Price"]), 2)
        outlier_cnt += 1
        
    elif r < 0.003: # 0.15% pricing error resulting in huge losses (outlier profit)
        # set Cost Price to 3x Unit Price
        row["Cost Price"] = round(row["Unit Price"] * 3.0, 2)
        row["Profit"] = round(row["Sales Amount"] - (row["Quantity"] * row["Cost Price"]), 2)
        outlier_cnt += 1
        
    elif r < 0.0045: # 0.15% negative sales amount or zero sales amount (erroneous entries)
        row["Sales Amount"] = -100.00
        row["Profit"] = round(row["Sales Amount"] - (row["Quantity"] * row["Cost Price"]), 2)
        outlier_cnt += 1

# Append duplicates at the end
data_rows.extend(duplicates_to_append)
# Shuffle a tiny bit or leave them at the end (leaving them at the end makes it clear, but let's mix them slightly)
random.shuffle(data_rows)

print(f"Total rows generated: {len(data_rows)}")
print(f"Injected anomalies counts: Date anomalies, Outliers, duplicates: {len(duplicates_to_append)}")

# Write to CSV
headers = [
    "Order ID", "Customer ID", "Customer Name", "Age", "Gender", 
    "City", "State", "Region", "Order Date", "Product Category", 
    "Product Sub-Category", "Product Name", "Quantity", "Unit Price", 
    "Discount", "Sales Amount", "Cost Price", "Profit", "Payment Method", 
    "Customer Segment"
]

with open(output_file, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    for row in data_rows:
        writer.writerow(row)

print("Data generation complete!")
