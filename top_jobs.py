"""
Show the best-scoring jobs.
    python top_jobs.py          top 10
    python top_jobs.py 25       top 25
"""
import json
import sys
sys.path.insert(0, "src")
from database import get_connection

n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
with get_connection() as conn:
    rows = conn.execute("SELECT * FROM jobs WHERE score IS NOT NULL "
                        "ORDER BY score DESC LIMIT ?", (n,)).fetchall()

if not rows:
    print("No scored jobs yet. Run the matcher first.")
for j in rows:
    try:
        info = json.loads(j["notes"] or "{}")
    except json.JSONDecodeError:
        info = {}
    print(f"[{j['score']:>3.0f}] {j['title']}  |  {j['company']}  |  {j['location']}")
    print(f"      why:      {info.get('reason', '')}")
    print(f"      missing:  {j['missing_skills'] or '-'}")
    if info.get("blockers"):
        print(f"      BLOCKERS: {', '.join(info['blockers'])}")
    print(f"      {j['url']}\n")
