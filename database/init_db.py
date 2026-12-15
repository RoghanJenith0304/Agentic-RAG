
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "app.db"


def initialize_database():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]

    if count == 0:
        products = [
            ("Gaming Laptop", "Electronics", 75000, 12),
            ("Mechanical Keyboard", "Accessories", 4500, 25),
            ("Gaming Mouse", "Accessories", 1800, 40),
            ("Monitor", "Electronics", 15000, 8),
            ("Headphones", "Audio", 3200, 18)
        ]

        cursor.executemany("""
            INSERT INTO products (name, category, price, stock)
            VALUES (?, ?, ?, ?)
        """, products)

    connection.commit()
    connection.close()

    print(f"Database initialized: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()
