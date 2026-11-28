"""Build the sample shop database used by the data quality checks."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "shop.db"

SCHEMA = """
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS order_items;

CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    country TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    status TEXT NOT NULL CHECK (status IN ('pending', 'paid', 'shipped', 'cancelled')),
    ordered_at TEXT NOT NULL
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    sku TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price >= 0)
);
"""

CUSTOMERS = [
    (1, "Mariam Adel", "mariam@example.com", "EG", "2026-01-05"),
    (2, "Omar Khalil", "omar@example.com", "EG", "2026-01-12"),
    (3, "Sara Nabil", "sara@example.com", "AE", "2026-02-01"),
]

ORDERS = [
    (1, 1, "paid", "2026-02-10"),
    (2, 1, "shipped", "2026-02-20"),
    (3, 2, "pending", "2026-03-02"),
]

ITEMS = [
    (1, 1, "MUG-01", 2, 150.0),
    (2, 1, "TEE-02", 1, 300.0),
    (3, 2, "MUG-01", 1, 150.0),
    (4, 3, "CAP-03", 3, 90.0),
]


def build(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", CUSTOMERS)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", ORDERS)
    conn.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", ITEMS)
    conn.commit()
    conn.close()
    return db_path


if __name__ == "__main__":
    print(f"Built {build()}")
