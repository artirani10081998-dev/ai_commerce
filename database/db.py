
import sqlite3
from pathlib import Path


# --------------------------------
# 1. Database Connection
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "ecommerce.db"


def get_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# --------------------------------
# 2. Create Database Tables
# --------------------------------

def create_tables():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT,
            description TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_amount REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            subtotal REAL NOT NULL,

            FOREIGN KEY (order_id)
                REFERENCES orders(order_id),

            FOREIGN KEY (product_id)
                REFERENCES products(id)
        )
    """)

    conn.commit()

    conn.close()


# --------------------------------
# 3. Insert Products
# --------------------------------

def insert_products(products):

    conn = get_connection()

    cursor = conn.cursor()

    for product in products:

        cursor.execute("""
            INSERT OR REPLACE INTO products
            (id, name, price, category, description)
            VALUES (?, ?, ?, ?, ?)
        """, (
            product["id"],
            product["name"],
            product["price"],
            product["category"],
            product["description"]
        ))

    conn.commit()

    conn.close()


# --------------------------------
# 4. Get All Products
# --------------------------------

def get_all_products():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")

    products = cursor.fetchall()

    conn.close()

    return products


# --------------------------------
# 5. Save Customer Order
# --------------------------------

def save_order(customer_name, cart):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        total_amount = sum(
            item["price"] * item["quantity"]
            for item in cart
        )

        cursor.execute("""
            INSERT INTO orders
            (customer_name, total_amount)
            VALUES (?, ?)
        """, (customer_name, total_amount))

        order_id = cursor.lastrowid

        for item in cart:

            subtotal = item["price"] * item["quantity"]

            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity, price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                item["id"],
                item["quantity"],
                item["price"],
                subtotal
            ))

        conn.commit()

        return order_id

    except Exception:

        conn.rollback()

        raise

    finally:

        conn.close()


# --------------------------------
# 6. Get All Orders
# --------------------------------

def get_all_orders():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM orders
        ORDER BY order_id DESC
    """)

    orders = cursor.fetchall()

    conn.close()

    return orders
