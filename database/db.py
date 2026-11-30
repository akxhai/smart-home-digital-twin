
import sqlite3
from config.settings import DATABASE_PATH

DB_PATH = DATABASE_PATH


def get_connection():
    """Create a connection to the SQLite database."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH, timeout=5)


def initialize_database():
    """Create the readings table."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            entity TEXT NOT NULL,
            metric TEXT NOT NULL,
            value REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_readings_timestamp
        ON readings(timestamp)
    """)

    conn.commit()
    conn.close()

    print("Database initialized successfully!")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()
