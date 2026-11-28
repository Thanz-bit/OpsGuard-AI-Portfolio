
import sqlite3

from pathlib import Path
from datetime import datetime, timezone, timedelta
from contextlib import contextmanager


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "alert_history.db"

WIB = timezone(timedelta(hours=7))


# 1. Manage database connection
@contextmanager
def get_connection():

    conn = sqlite3.connect(DB_PATH)

    try:

        yield conn
        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# 2. Initialize database
def initialize_database():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS alert_history (
                alert_date TEXT PRIMARY KEY,
                alert_level TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


# 3. Reserve daily alert
def reserve_alert(alert_level):

    initialize_database()

    now = datetime.now(WIB)
    today = now.date().isoformat()

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT OR IGNORE INTO alert_history
            (alert_date, alert_level, status, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            today,
            alert_level,
            "PENDING",
            now.isoformat()
        ))

        reserved = cursor.rowcount == 1

    return today, reserved


# 4. Update delivery status
def update_alert_status(alert_date, status):

    with get_connection() as conn:

        conn.execute("""
            UPDATE alert_history
            SET status = ?
            WHERE alert_date = ?
        """, (status, alert_date))


# 5. Retrieve alert history
def get_alert_history():

    initialize_database()

    with get_connection() as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT *
            FROM alert_history
            ORDER BY alert_date DESC
        """).fetchall()

        return [dict(row) for row in rows]


# 6. Terminal testing
if __name__ == "__main__":

    initialize_database()

    print("Alert database initialized successfully!")

    print(get_alert_history())
