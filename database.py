
import sqlite3
import os
from contextlib import closing

DATABASE = "database/inventory.db"


def connect_db():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():

    with closing(connect_db()) as connection:
        try:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers (
                    supplier_id INTEGER PRIMARY KEY,
                    supplier_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    contact TEXT,
                    email TEXT UNIQUE COLLATE NOCASE
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    product_id INTEGER PRIMARY KEY,
                    product_name TEXT NOT NULL,
                    price REAL CHECK (price > 0),
                    quantity INTEGER CHECK (quantity >= 0),
                    supplier_id INTEGER,
                    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    sale_id INTEGER PRIMARY KEY,
                    product_id INTEGER NOT NULL,
                    quantity_sold INTEGER NOT NULL CHECK (quantity_sold > 0),
                    unit_price REAL NOT NULL CHECK (unit_price > 0),
                    total_amount REAL NOT NULL CHECK (total_amount > 0),
                    sale_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products(product_id)
                )
            """)

            connection.commit()

        except Exception:
            connection.rollback()
            raise

if __name__ == "__main__":
    create_tables()
    print("Tables created successfully!")













