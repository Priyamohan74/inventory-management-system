import sqlite3
from flask import g
import os

DATABASE = os.path.join(os.path.dirname(__file__), 'instance', 'inventory.db')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email    TEXT,
            role     TEXT DEFAULT 'staff'
        );

        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            sku         TEXT UNIQUE NOT NULL,
            category    TEXT NOT NULL,
            quantity    INTEGER DEFAULT 0,
            price       REAL DEFAULT 0.0,
            min_stock   INTEGER DEFAULT 5,
            description TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id  INTEGER NOT NULL,
            type        TEXT NOT NULL,
            quantity    INTEGER NOT NULL,
            total_price REAL NOT NULL,
            date        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
    ''')

    # Seed admin user
    existing = cur.execute("SELECT id FROM users WHERE username='admin'").fetchone()
    if not existing:
        cur.execute("INSERT INTO users (username,password,email,role) VALUES ('admin','admin123','admin@store.com','admin')")

    # Seed sample products
    count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        products = [
            ('Wireless Keyboard', 'SKU-001', 'Electronics', 45, 1299.99, 10, 'Mechanical wireless keyboard'),
            ('USB-C Hub',         'SKU-002', 'Electronics', 3,  899.00,  5,  '7-in-1 USB-C hub'),
            ('Office Chair',      'SKU-003', 'Furniture',   12, 8500.00, 3,  'Ergonomic office chair'),
            ('Notebook A4',       'SKU-004', 'Stationery',  200,25.00,  20, 'Ruled A4 notebook'),
            ('HDMI Cable 2m',     'SKU-005', 'Electronics', 60, 299.00,  15, '4K HDMI 2.0 cable'),
            ('Desk Lamp LED',     'SKU-006', 'Furniture',   4,  1150.00, 5,  'Adjustable LED desk lamp'),
            ('Pen Set (12)',      'SKU-007', 'Stationery',  500,45.00,  50, 'Blue ball point pens'),
            ('Monitor 24"',      'SKU-008', 'Electronics', 8,  15999.0, 3,  'Full HD IPS monitor'),
        ]
        cur.executemany(
            'INSERT INTO products (name,sku,category,quantity,price,min_stock,description) VALUES (?,?,?,?,?,?,?)',
            products)

        # Seed transactions
        from datetime import datetime, timedelta
        import random
        for i in range(20):
            pid = random.randint(1, 8)
            qty = random.randint(1, 5)
            price = [1299.99,899.00,8500.00,25.00,299.00,1150.00,45.00,15999.0][pid-1]
            day = (datetime.now() - timedelta(days=random.randint(0,6))).strftime('%Y-%m-%d %H:%M:%S')
            cur.execute('INSERT INTO transactions (product_id,type,quantity,total_price,date) VALUES (?,?,?,?,?)',
                        (pid, 'sale', qty, price*qty, day))

    conn.commit()
    conn.close()
