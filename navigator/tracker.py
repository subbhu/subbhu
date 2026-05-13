import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "prices.db")


def _connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS price_log (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            recorded_at TEXT NOT NULL,
            travel_date TEXT NOT NULL,
            airline     TEXT NOT NULL,
            price_inr   INTEGER NOT NULL
        )
    """)
    conn.commit()
    return conn


def log_prices(flights: list[dict]):
    conn = _connect()
    now = datetime.utcnow().isoformat(timespec="seconds")
    conn.executemany(
        "INSERT INTO price_log (recorded_at, travel_date, airline, price_inr) VALUES (?,?,?,?)",
        [(now, f["date"], f["airline"], f["price_inr"]) for f in flights],
    )
    conn.commit()
    conn.close()


def get_history() -> list[dict]:
    conn = _connect()
    rows = conn.execute(
        "SELECT recorded_at, travel_date, airline, price_inr FROM price_log ORDER BY recorded_at DESC LIMIT 500"
    ).fetchall()
    conn.close()
    return [{"recorded_at": r[0], "travel_date": r[1], "airline": r[2], "price_inr": r[3]} for r in rows]


def get_cheapest_history() -> list[dict]:
    conn = _connect()
    rows = conn.execute("""
        SELECT recorded_at, MIN(price_inr) as price_inr
        FROM price_log
        GROUP BY recorded_at
        ORDER BY recorded_at ASC
        LIMIT 200
    """).fetchall()
    conn.close()
    return [{"recorded_at": r[0], "price_inr": r[1]} for r in rows]


def check_drop(current_min: int) -> dict | None:
    from config import PRICE_DROP_THRESHOLD
    history = get_cheapest_history()
    if len(history) < 2:
        return None
    prev = history[-2]["price_inr"]
    if prev > 0 and (prev - current_min) / prev >= PRICE_DROP_THRESHOLD:
        return {"previous": prev, "current": current_min, "drop_pct": round((prev - current_min) / prev * 100, 1)}
    return None
