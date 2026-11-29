"""Run once to remove the test job created by test_db.py."""
import sys
sys.path.insert(0, "src")
from database import get_connection

with get_connection() as conn:
    n = conn.execute("DELETE FROM jobs WHERE source = 'test'").rowcount
print(f"Removed {n} test job(s).")
