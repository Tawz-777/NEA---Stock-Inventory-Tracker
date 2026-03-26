import sqlite3

# Connect to database (creates file if it doesn't exist)
conn = sqlite3.connect('inventory.db')
cursor = conn.cursor()

# Create Category table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Category (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL
)
''')

# Create Supplier table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Supplier (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact TEXT
)
''')

# Create Product table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Product (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER,
    supplier_id INTEGER,
    quantity INTEGER DEFAULT 0,
    price REAL,
    FOREIGN KEY (category_id) REFERENCES Category(category_id),
    FOREIGN KEY (supplier_id) REFERENCES Supplier(supplier_id)
)
''')

# Create Transaction table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Transaction (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    type TEXT CHECK(type IN ('IN', 'OUT')),
    quantity INTEGER,
    timestamp TEXT,
    FOREIGN KEY (product_id) REFERENCES Product(product_id)
)
''')

# Create Customer Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Customers (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    customer_id INTEGER,,
    type TEXT CHECK(type IN ('OUT')),
    quantity INTEGER,
    timestamp TEXT,
    FOREIGN KEY (product_id) REFERENCES Product(product_id),
    FOREIGN KEY (customer_id) REFERENCES Customer(customer_id)
)
''')

conn.commit()
conn.close()