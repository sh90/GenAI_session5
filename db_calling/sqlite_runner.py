from __future__ import annotations
import os, sqlite3
from typing import List, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "example.db")

def run_select(sql: str) -> List[Dict[str, Any]]:
    if not sql.strip().lower().startswith("select"):
        raise ValueError("Only SELECT statements are allowed")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute(sql)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        result = [dict(zip(cols, r)) for r in rows]
        return result
    finally:
        conn.close()

if __name__ == "__main__":
    print(run_select("SELECT * FROM customers"))
