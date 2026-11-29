"""
SCOUT AGENT
Collects jobs from every source and saves new ones with status NEW.

Usage:
    python src\\agents\\scout.py              all sources
    python src\\agents\\scout.py jobspy       only JobSpy
    python src\\agents\\scout.py arbeitnow    only Arbeitnow
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from database import create_tables, add_job, status_summary   # noqa: E402
from agents import scout_arbeitnow, scout_jobspy               # noqa: E402

SOURCES = {
    "arbeitnow": scout_arbeitnow.fetch_jobs,
    "jobspy": scout_jobspy.fetch_jobs,
}


def run(only=None):
    create_tables()
    total_new = 0
    for name, fetch in SOURCES.items():
        if only and name != only:
            continue
        print(f"Scouting {name}...")
        jobs = fetch()
        new = sum(add_job(**j) for j in jobs if j["url"])
        total_new += new
        print(f"  found {len(jobs)} jobs, {new} new\n")

    print(f"Scout finished: {total_new} new jobs added.")
    print("Database status:")
    for row in status_summary():
        print(f"  {row['status']:<10} {row['total']}")


if __name__ == "__main__":
    run(sys.argv[1].lower() if len(sys.argv) > 1 else None)
