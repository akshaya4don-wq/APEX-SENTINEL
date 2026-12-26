import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "sentinel.db"

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                method TEXT NOT NULL,
                status_code INTEGER,
                latency_ms REAL,
                error TEXT,
                checked_at TEXT NOT NULL
            )
        """)

def save_check(result: dict):
    with _connect() as conn:
        conn.execute(
            "INSERT INTO checks (url, method, status_code, latency_ms, error, checked_at) VALUES (?, ?, ?, ?, ?, ?)",
            (result["url"], result["method"], result["status_code"], result["latency_ms"], result["error"], result["checked_at"])
        )

def load_checks(limit: int = 200) -> pd.DataFrame:
    with _connect() as conn:
        return pd.read_sql_query(
            "SELECT url, method, status_code, latency_ms, error, checked_at FROM checks ORDER BY id DESC LIMIT ?",
            conn, params=(limit,)
        )

def clear_checks():
    with _connect() as conn:
        conn.execute("DELETE FROM checks")
