"""
Quick viewer for jobs.db
    python show_jobs.py                 list FILTERED jobs
    python show_jobs.py REJECTED        list jobs with another status
    python show_jobs.py REJECTED 50     show up to 50 rows
"""
import sys
sys.path.insert(0, "src")
from database import get_jobs

status = sys.argv[1].upper() if len(sys.argv) > 1 else "FILTERED"
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 30

jobs = get_jobs(status)
print(f"{len(jobs)} jobs with status {status} (showing up to {limit})\n")
for j in jobs[:limit]:
    print(f"[{j['id']}] {j['title']}  |  {j['company']}  |  {j['location']}")
    print(f"      {j['notes']}")
    print(f"      {j['url']}\n")
