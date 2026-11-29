"""
MATCHER AGENT  (uses AI)
Compares each ANALYZED job with your resume (data\\resume.txt).
Saves score (0-100), missing skills and a short reason, then moves
the job to SCORED.

Usage:
    python src\\agents\\matcher.py             score all ANALYZED jobs
    python src\\agents\\matcher.py --limit 3   score only 3 (for testing)
    python src\\agents\\matcher.py --rescore   move SCORED jobs back to
                                              ANALYZED and score again
                                              (use after updating resume.txt)
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
from database import get_connection, get_jobs, update_job, status_summary  # noqa: E402
from llm import LLM                                                         # noqa: E402

RESUME_FILE = ROOT / "data" / "resume.txt"
DELAY_SECONDS = 3

SYSTEM = """You are a strict, realistic technical recruiter.
Compare the CANDIDATE RESUME with the JOB and score how likely the
candidate is to be shortlisted.

Scoring guide:
 85-100  strong fit: most required skills present, experience level fits
 65-84   good fit: core skills present, a few gaps that can be learned quickly
 40-64   partial fit: some overlap, important gaps
 0-39    poor fit: wrong domain, much more experience needed, or a hard
         blocker (required language the candidate does not have,
         no visa sponsorship for a foreign candidate, etc.)

Treat related terms as matches (e.g. "Meter Data Management" = Oracle MDM,
"PL/SQL" covers Oracle SQL). Do not invent skills the resume does not show.

Reply with ONLY one JSON object, no other text:
{
  "score": integer 0-100,
  "matching_skills": ["skills the candidate clearly has"],
  "missing_skills": ["required skills the candidate lacks"],
  "blockers": ["hard blockers, or empty list"],
  "reason": "one or two sentences explaining the score"
}"""


def load_resume():
    if not RESUME_FILE.exists():
        raise SystemExit(f"Resume not found: {RESUME_FILE}")
    text = RESUME_FILE.read_text(encoding="utf-8", errors="ignore").strip()
    if len(text) < 200:
        raise SystemExit("resume.txt looks too short. Paste your full resume text.")
    return text[:8000]


def build_prompt(resume, job):
    try:
        analysis = json.dumps(json.loads(job["skills_json"] or "{}"), indent=1)
    except json.JSONDecodeError:
        analysis = "{}"
    return (f"CANDIDATE RESUME:\n{resume}\n\n"
            f"JOB:\nTitle: {job['title']}\nCompany: {job['company']}\n"
            f"Location: {job['location']}\n"
            f"Structured analysis:\n{analysis}\n\n"
            f"Description (excerpt):\n{(job['description'] or '')[:3000]}")


def rescore():
    with get_connection() as conn:
        n = conn.execute("UPDATE jobs SET status='ANALYZED', score=NULL "
                         "WHERE status='SCORED'").rowcount
    print(f"Moved {n} jobs back to ANALYZED.\n")


def run(limit=None):
    resume = load_resume()
    llm = LLM()
    jobs = get_jobs("ANALYZED")
    if limit:
        jobs = jobs[:limit]
    print(f"Matcher using {llm.provider} / {llm.model} on {len(jobs)} jobs\n")

    done = failed = 0
    for i, job in enumerate(jobs, 1):
        print(f"[{i}/{len(jobs)}] {(job['title'] or '')[:70]}")
        try:
            r = llm.ask_json(SYSTEM, build_prompt(resume, job))
            score = max(0, min(100, int(r.get("score", 0))))
            update_job(job["id"], score=score, status="SCORED",
                       missing_skills=", ".join(r.get("missing_skills", [])),
                       notes=json.dumps({"matching": r.get("matching_skills", []),
                                         "blockers": r.get("blockers", []),
                                         "reason": r.get("reason", "")}))
            print(f"    score {score}  | missing: {', '.join(r.get('missing_skills', [])[:5])}")
            done += 1
        except Exception as e:          # stays ANALYZED, retried next run
            print(f"    FAILED: {e}")
            failed += 1
        time.sleep(DELAY_SECONDS)

    print(f"\nMatcher finished: {done} scored, {failed} failed (will retry next run).")
    for row in status_summary():
        print(f"  {row['status']:<10} {row['total']}")


if __name__ == "__main__":
    if "--rescore" in sys.argv:
        rescore()
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    run(lim)
