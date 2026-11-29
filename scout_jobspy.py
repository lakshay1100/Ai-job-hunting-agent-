"""
Scout source 2: JobSpy (LinkedIn, Indeed, Naukri) - India-focused.
Install once inside the venv:   pip install -U python-jobspy

Keeps volume small on purpose: few search terms, recent jobs only,
no login, no proxies. Big volumes get your IP rate-limited.
"""
import math
import time

# ---- edit these to change what you search for ----
SEARCH_TERMS = [
    "Oracle MDM",
    "Oracle Utilities",
    "OUAF",
    "PL/SQL Developer",
    "Snowflake Developer",
]
LOCATION = "India"
SITES = ["linkedin", "indeed", "naukri"]
RESULTS_PER_TERM = 25      # per site, per search term
HOURS_OLD = 72             # only jobs posted in the last 3 days
PAUSE_BETWEEN_TERMS = 10   # seconds, to avoid rate limits
# ---------------------------------------------------


def _clean(value):
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""
    return str(value).strip()


def fetch_jobs():
    try:
        from jobspy import scrape_jobs
    except ImportError:
        print("  [jobspy] not installed. Run:  pip install -U python-jobspy")
        return []

    jobs = []
    for i, term in enumerate(SEARCH_TERMS):
        print(f"  [jobspy] searching '{term}'...")
        try:
            df = scrape_jobs(
                site_name=SITES,
                search_term=term,
                location=LOCATION,
                results_wanted=RESULTS_PER_TERM,
                hours_old=HOURS_OLD,
                country_indeed="India",
                linkedin_fetch_description=True,
            )
        except Exception as e:           # one bad term/site must not stop the run
            print(f"    failed: {e}")
            continue

        for row in df.to_dict("records"):
            url = _clean(row.get("job_url"))
            if not url:
                continue
            jobs.append({
                "source": "jobspy_" + _clean(row.get("site")),
                "company": _clean(row.get("company")),
                "title": _clean(row.get("title")),
                "location": _clean(row.get("location")),
                "url": url,
                "description": _clean(row.get("description"))[:8000],
            })
        print(f"    got {len(df)} results")

        if i < len(SEARCH_TERMS) - 1:
            time.sleep(PAUSE_BETWEEN_TERMS)
    return jobs
