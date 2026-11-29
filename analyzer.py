"""
ANALYZER AGENT  (uses AI)
Reads FILTERED jobs, asks the LLM to turn each job description into
structured JSON, saves it in skills_json, and moves the job to ANALYZED.

Usage:
    python src\\agents\\analyzer.py           analyze all FILTERED jobs
    python src\\agents\\analyzer.py --limit 3 analyze only 3 (for testing)
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from database import get_jobs, update_job, status_summary  # noqa: E402
from llm import LLM                                        # noqa: E402

SYSTEM = """You extract structured data from job postings.
Reply with ONLY one JSON object, no other text, using exactly these keys:
{
  "role": "short normalized job title",
  "required_skills": ["must-have technical skills"],
  "nice_to_have": ["optional skills"],
  "min_experience_years": number or null,
  "seniority": "junior" | "mid" | "senior" | "unknown",
  "location": "city/country or Remote",
  "remote": "remote" | "hybrid" | "onsite" | "unknown",
  "visa_sponsorship": "yes" | "no" | "unknown",
  "language_requirements": ["e.g. German C1"],
  "summary": "one sentence about what the job is"
}
Use only facts from the posting. Use null or "unknown" when not stated."""

DELAY_SECONDS = 3   # pause between calls to stay inside free-tier limits


def analyze(llm, job):
    text = (f"Title: {job['title']}\nCompany: {job['company']}\n"
            f"Location: {job['location']}\n\nDescription:\n{(job['description'] or '')[:6000]}")
    return llm.ask_json(SYSTEM, text)


def run(limit=None):
    llm = LLM()
    jobs = get_jobs("FILTERED")
    if limit:
        jobs = jobs[:limit]
    print(f"Analyzer using {llm.provider} / {llm.model} on {len(jobs)} jobs\n")

    done = failed = 0
    for i, job in enumerate(jobs, 1):
        print(f"[{i}/{len(jobs)}] {(job['title'] or '')[:70]}")
        try:
            data = analyze(llm, job)
            update_job(job["id"], skills_json=json.dumps(data), status="ANALYZED")
            print(f"    skills: {', '.join(data.get('required_skills', [])[:6])}")
            print(f"    exp: {data.get('min_experience_years')}  "
                  f"remote: {data.get('remote')}  lang: {data.get('language_requirements')}")
            done += 1
        except Exception as e:      # job stays FILTERED, so a re-run retries it
            print(f"    FAILED: {e}")
            failed += 1
        time.sleep(DELAY_SECONDS)

    print(f"\nAnalyzer finished: {done} analyzed, {failed} failed (will retry next run).")
    for row in status_summary():
        print(f"  {row['status']:<10} {row['total']}")


if __name__ == "__main__":
    lim = None
    if "--limit" in sys.argv:
        lim = int(sys.argv[sys.argv.index("--limit") + 1])
    run(lim)
