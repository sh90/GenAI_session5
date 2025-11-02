from __future__ import annotations
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "example.db")

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def setup_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        signup_date DATE
    )
    """)

    # check if already has rows
    cur.execute("SELECT COUNT(*) FROM customers")
    count = cur.fetchone()[0]

    if count == 0:
        cur.executemany("""
        INSERT INTO customers (id, name, email, signup_date)
        VALUES (?, ?, ?, ?)
        """, [
            (1, "Alice Johnson", "alice@example.com", "2025-06-15"),
            (2, "Bob Smith", "bob@example.com", "2024-07-01"),
            (3, "Clara White", "clara@example.com", "2024-07-10"),
            (4, "David Green", "david@example.com", "2025-01-20"),
        ])
        print("[sqlite_setup] Seeded sample customers")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    setup_db()
    print(f"DB created at {DB_PATH}")
