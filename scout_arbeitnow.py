"""Scout source 1: Arbeitnow free job API (no key needed)."""
import re
import time
import requests

API_URL = "https://www.arbeitnow.com/api/job-board-api"


def clean_html(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", text).strip()


def fetch_jobs(max_pages=3):
    """Returns a list of job dicts. Stops early if a page fails."""
    jobs = []
    url = API_URL
    for page in range(1, max_pages + 1):
        try:
            r = requests.get(url, timeout=30,
                             headers={"User-Agent": "Mozilla/5.0 JobAgentV2"})
            r.raise_for_status()
            data = r.json()
        except Exception as e:
            print(f"  [arbeitnow] page {page} failed: {e}")
            break

        for item in data.get("data", []):
            jobs.append({
                "source": "arbeitnow",
                "company": item.get("company_name", ""),
                "title": item.get("title", ""),
                "location": ("Remote" if item.get("remote") else item.get("location", "")),
                "url": item.get("url", ""),
                "description": clean_html(item.get("description", ""))[:8000],
            })

        url = (data.get("links") or {}).get("next")
        if not url:
            break
        time.sleep(1)  # be polite to the free API
    return jobs
