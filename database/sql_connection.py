
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "app.db"


def get_connection():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run: python database/init_db.py"
        )

    connection = sqlite3.connect(
        f"{DB_PATH.resolve().as_uri()}?mode=ro",
        uri=True
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only = ON")

    return connection


def get_database_schema():
    connection = get_connection()

    cursor = connection.execute("""
        SELECT name, sql
        FROM sqlite_master
        WHERE type = 'table'
          AND name NOT LIKE 'sqlite_%'
    """)

    schema = cursor.fetchall()
    connection.close()

    return "\n".join(
        f"Table: {row['name']}\n{row['sql']}"
        for row in schema
    )
