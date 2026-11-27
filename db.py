import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "inventory.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock_qty INTEGER NOT NULL,
            low_stock_threshold INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sales (
            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL REFERENCES products(product_id),
            quantity INTEGER NOT NULL,
            sale_date TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS restocks (
            restock_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL REFERENCES products(product_id),
            quantity INTEGER NOT NULL,
            restock_date TEXT NOT NULL
        );
                CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        );
    """)
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:      # pehli baar: do default users bana do
        conn.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                     ("admin", hash_password("admin123"), "admin"))
        conn.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                     ("staff", hash_password("staff123"), "staff"))
    conn.commit()
    conn.close()


def add_product(name, price, stock, threshold):
    conn = get_connection()
    conn.execute(
        "INSERT INTO products (name, price, stock_qty, low_stock_threshold) VALUES (?, ?, ?, ?)",
        (name, price, stock, threshold))
    conn.commit()
    conn.close()


def get_products():
    conn = get_connection()
    rows = conn.execute(
        "SELECT product_id, name, price, stock_qty, low_stock_threshold FROM products").fetchall()
    conn.close()
    return rows


def update_product(product_id, name, price, threshold):
    conn = get_connection()
    conn.execute(
        "UPDATE products SET name=?, price=?, low_stock_threshold=? WHERE product_id=?",
        (name, price, threshold, product_id))
    conn.commit()
    conn.close()


def delete_product(product_id):
    conn = get_connection()
    conn.execute("DELETE FROM sales WHERE product_id=?", (product_id,))
    conn.execute("DELETE FROM restocks WHERE product_id=?", (product_id,))
    conn.execute("DELETE FROM products WHERE product_id=?", (product_id,))
    conn.commit()
    conn.close()


def record_sale(product_id, qty):
    """Returns (new_stock, is_low). Raises ValueError for invalid sales."""
    if qty <= 0:
        raise ValueError("Quantity must be greater than 0.")
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT stock_qty, low_stock_threshold FROM products WHERE product_id=?",
            (product_id,)).fetchone()
        if row is None:
            raise ValueError("Product not found.")
        stock, threshold = row
        if qty > stock:
            raise ValueError(f"Only {stock} units in stock.")
        new_stock = stock - qty
        conn.execute("UPDATE products SET stock_qty=? WHERE product_id=?", (new_stock, product_id))
        conn.execute("INSERT INTO sales (product_id, quantity, sale_date) VALUES (?, ?, ?)",
                     (product_id, qty, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        return new_stock, new_stock < threshold
    finally:
        conn.close()


def record_restock(product_id, qty):
    """Returns (new_stock, is_low)."""
    if qty <= 0:
        raise ValueError("Quantity must be greater than 0.")
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT stock_qty, low_stock_threshold FROM products WHERE product_id=?",
            (product_id,)).fetchone()
        if row is None:
            raise ValueError("Product not found.")
        stock, threshold = row
        new_stock = stock + qty
        conn.execute("UPDATE products SET stock_qty=? WHERE product_id=?", (new_stock, product_id))
        conn.execute("INSERT INTO restocks (product_id, quantity, restock_date) VALUES (?, ?, ?)",
                     (product_id, qty, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        return new_stock, new_stock < threshold
    finally:
        conn.close()
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def authenticate(username, password):
    """Sahi login par role ('admin'/'staff') return karta hai, warna None."""
    conn = get_connection()
    row = conn.execute("SELECT role FROM users WHERE username=? AND password_hash=?",
                       (username, hash_password(password))).fetchone()
    conn.close()
    return row[0] if row else None


def get_sales_summary():
    """Har product ki total bechi hui quantity (report ke liye)."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.name, SUM(s.quantity)
        FROM sales s JOIN products p ON p.product_id = s.product_id
        GROUP BY p.product_id ORDER BY SUM(s.quantity) DESC""").fetchall()
    conn.close()
    return rows

if __name__ == "__main__":      # quick test: python db.py
    init_db()
    add_product("Biscuit", 10, 20, 10)
    pid = get_products()[-1][0]
    print(record_sale(pid, 5))        # (15, False)
    print(record_restock(pid, 10))    # (25, False)
    print(record_sale(pid, 17))       # (8, True)  -> low stock
    print(get_products())