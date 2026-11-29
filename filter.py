"""
FILTER AGENT  (no AI)
Reads jobs with status NEW and moves each one to:
    FILTERED  -> passed the rules, goes to the Analyzer agent next
    REJECTED  -> failed a rule (reason saved in the notes column)

Usage:
    python src\\agents\\filter.py            filter all NEW jobs
    python src\\agents\\filter.py --reset    move FILTERED/REJECTED back to NEW,
                                            then filter again (use after editing
                                            filter_config.py)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from database import create_tables, get_connection, get_jobs, update_job, status_summary  # noqa: E402
import filter_config as cfg                                                            # noqa: E402


def _pattern(keyword):
    # word boundaries: "sql" won't match inside "mysql",
    # but "pl/sql" and "cc&b" still work
    return re.compile(r"(?<![a-z0-9])" + re.escape(keyword.lower()) + r"(?![a-z0-9])")


def _matches(text, keywords):
    text = (text or "").lower()
    return [k for k in keywords if _pattern(k).search(text)]


def check(job):
    """Returns (keep, reason)."""
    title, desc = job["title"] or "", job["description"] or ""

    bad_title = _matches(title, cfg.EXCLUDE_TITLE_KEYWORDS)
    if bad_title:
        return False, f"excluded title word: {bad_title[0]}"

    bad_desc = _matches(desc, cfg.EXCLUDE_DESCRIPTION_KEYWORDS)
    if bad_desc:
        return False, f"excluded description phrase: {bad_desc[0]}"

    title_hits = _matches(title, cfg.TITLE_KEYWORDS)
    if title_hits:
        return True, "title match: " + ", ".join(title_hits)

    desc_hits = _matches(desc, cfg.DESCRIPTION_KEYWORDS)
    if len(desc_hits) >= cfg.MIN_DESCRIPTION_HITS:
        return True, "description match: " + ", ".join(desc_hits)

    return False, f"not relevant ({len(desc_hits)} skill match)"


def reset():
    with get_connection() as conn:
        n = conn.execute("UPDATE jobs SET status='NEW', notes=NULL "
                         "WHERE status IN ('FILTERED','REJECTED')").rowcount
    print(f"Reset {n} jobs back to NEW.")


def run():
    create_tables()
    jobs = get_jobs("NEW")
    kept = 0
    for job in jobs:
        keep, reason = check(job)
        update_job(job["id"], status="FILTERED" if keep else "REJECTED", notes=reason)
        if keep:
            kept += 1
            print(f"  KEEP  {(job['title'] or '')[:60]:<60} | {(job['company'] or '')[:25]}")

    print(f"\nFilter finished: {len(jobs)} checked, {kept} kept, {len(jobs) - kept} rejected.")
    print("Database status:")
    for row in status_summary():
        print(f"  {row['status']:<10} {row['total']}")


if __name__ == "__main__":
    if "--reset" in sys.argv:
        reset()
    run()
