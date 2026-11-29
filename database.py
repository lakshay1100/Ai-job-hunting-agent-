import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.db"

# Status queue between agents:
# NEW -> FILTERED -> ANALYZED -> SCORED -> SHORTLISTED -> DRAFTED -> APPLIED
#          \-> REJECTED


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                source         TEXT,
                company        TEXT,
                title          TEXT,
                location       TEXT,
                url            TEXT UNIQUE,
                description    TEXT,
                skills_json    TEXT,
                score          REAL,
                missing_skills TEXT,
                status         TEXT DEFAULT 'NEW',
                notes          TEXT,
                created_at     TEXT,
                updated_at     TEXT
            )
        """)


def now():
    return datetime.now().isoformat(timespec="seconds")


def add_job(source, company, title, location, url, description=""):
    """Returns True if the job is new, False if the URL already exists."""
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT OR IGNORE INTO jobs
            (source, company, title, location, url, description, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 'NEW', ?, ?)
        """, (source, company, title, location, url, description, now(), now()))
        return cur.rowcount == 1


def get_jobs(status):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM jobs WHERE status = ? ORDER BY id", (status,)
        ).fetchall()


def update_job(job_id, **fields):
    fields["updated_at"] = now()
    cols = ", ".join(f"{k} = ?" for k in fields)
    with get_connection() as conn:
        conn.execute(f"UPDATE jobs SET {cols} WHERE id = ?", (*fields.values(), job_id))


def status_summary():
    with get_connection() as conn:
        return conn.execute(
            "SELECT status, COUNT(*) AS total FROM jobs GROUP BY status"
        ).fetchall()


if __name__ == "__main__":
    create_tables()
    print(f"Database ready: {DB_PATH}")
