import sqlite3
import pandas as pd
import numpy as np

# connect to database
conn = sqlite3.connect("business_data.db")
cursor = conn.cursor()

# -----------------------------
# Create Tables
# -----------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT,
    category TEXT,
    price REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    month TEXT,
    region TEXT,
    units_sold INTEGER,
    revenue REAL,
    marketing_spend REAL,
    discount REAL,
    FOREIGN KEY(product_id) REFERENCES products(product_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    stock_level INTEGER,
    reorder_point INTEGER,
    warehouse_location TEXT,
    FOREIGN KEY(product_id) REFERENCES products(product_id)
)
""")

conn.commit()

# -----------------------------
# Insert Dummy Products
# -----------------------------

products = [
    ("T-shirt", "Apparel", 20),
    ("Jacket", "Apparel", 60),
    ("Sneakers", "Footwear", 80),
    ("Cap", "Accessories", 15),
    ("Hoodie", "Apparel", 45)
]

cursor.executemany(
    "INSERT INTO products (product_name, category, price) VALUES (?, ?, ?)",
    products
)

conn.commit()

# -----------------------------
# Generate Sales Data
# -----------------------------

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
regions = ["North", "South", "East", "West"]

sales_data = []

for _ in range(200):

    product_id = np.random.randint(1,6)
    month = np.random.choice(months)
    region = np.random.choice(regions)

    units = np.random.randint(50,700)
    price = products[product_id-1][2]

    revenue = units * price
    marketing = np.random.randint(500,5000)
    discount = np.random.randint(0,25)

    sales_data.append(
        (product_id, month, region, units, revenue, marketing, discount)
    )

cursor.executemany("""
INSERT INTO sales 
(product_id, month, region, units_sold, revenue, marketing_spend, discount)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", sales_data)

conn.commit()

# -----------------------------
# Generate Inventory Data
# -----------------------------

inventory_data = []

for product_id in range(1,6):

    stock = np.random.randint(50,500)
    reorder = np.random.randint(100,300)

    inventory_data.append(
        (product_id, stock, reorder, "Warehouse-A")
    )

cursor.executemany("""
INSERT INTO inventory
(product_id, stock_level, reorder_point, warehouse_location)
VALUES (?, ?, ?, ?)
""", inventory_data)

conn.commit()

print("Database created successfully!")

conn.close()