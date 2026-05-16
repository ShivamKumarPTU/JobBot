"""
Greenhouse Scraper — Uses the free public Greenhouse API.
Fetches jobs from all companies listed in config.py INDIA_COMPANY_CAREERS
that use Greenhouse as their ATS.
No API key needed. No bot detection. Official endpoint.
"""
import httpx
import hashlib
from datetime import datetime
from typing import Optional


GREENHOUSE_API = "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true"

# All companies using Greenhouse (from config.py + known slugs)
GREENHOUSE_COMPANIES = [
    {"company": "PhonePe",        "slug": "phonepe"},
    {"company": "Zomato",         "slug": "zomato"},
    {"company": "Swiggy",         "slug": "swiggy"},
    {"company": "Meesho",         "slug": "meesho"},
    {"company": "BrowserStack",   "slug": "browserstack"},
    {"company": "Postman",        "slug": "postman"},
    {"company": "ShareChat",      "slug": "sharechat"},
    {"company": "Cars24",         "slug": "cars24"},
    {"company": "Ola",            "slug": "ola"},
    {"company": "InMobi",         "slug": "inmobi"},
    {"company": "Chargebee",      "slug": "chargebee"},
    {"company": "Sprinklr",       "slug": "sprinklr"},
    {"company": "GreyOrange",     "slug": "greyorange"},
    {"company": "Hexaware",       "slug": "hexaware"},
    {"company": "Uber",           "slug": "uber"},
    {"company": "PayPal",         "slug": "paypal"},
    {"company": "Atlassian",      "slug": "atlassian"},
    {"company": "Nutanix",        "slug": "nutanix"},
    {"company": "Lenskart",       "slug": "lenskart"},
    {"company": "Nykaa",          "slug": "nykaa"},
    {"company": "Hasura",         "slug": "hasura"},
]

TARGET_KEYWORDS = [
    "software", "engineer", "developer", "sde", "backend", "frontend",
    "full stack", "fullstack", "ml", "machine learning", "data", "platform",
    "intern", "internship",
]

EXCLUDE_KEYWORDS = [
    "manager", "director", "vp ", "president", "sales", "marketing",
    "hr ", "recruiter", "accountant", "finance", "legal",
]


def scrape(source) -> list:
    """
    Fetch jobs from all known Greenhouse companies.
    Returns list of raw job dicts ready for the scheduler to process.
    """
    all_jobs = []
    with httpx.Client(timeout=15) as client:
        for co in GREENHOUSE_COMPANIES:
            jobs = _fetch_company(client, co["company"], co["slug"])
            all_jobs.extend(jobs)
    return all_jobs


def _fetch_company(client: httpx.Client, company: str, slug: str) -> list:
    try:
        url = GREENHOUSE_API.format(slug=slug)
        resp = client.get(url)
        if resp.status_code != 200:
            return []
        data = resp.json()
        jobs = data.get("jobs", [])
        return [_parse_job(j, company, slug) for j in jobs if _is_relevant(j)]
    except Exception:
        return []


def _is_relevant(job: dict) -> bool:
    title = (job.get("title") or "").lower()
    if any(ex in title for ex in EXCLUDE_KEYWORDS):
        return False
    return any(kw in title for kw in TARGET_KEYWORDS)


def _parse_job(job: dict, company: str, slug: str) -> dict:
    job_id = f"greenhouse_{slug}_{job.get('id', '')}"
    location = ""
    offices = job.get("offices", [])
    if offices:
        location = offices[0].get("name", "")

    posted_raw = job.get("updated_at") or job.get("created_at")
    posted_at = None
    if posted_raw:
        try:
            posted_at = datetime.fromisoformat(posted_raw.replace("Z", "+00:00"))
        except Exception:
            pass

    description = job.get("content", "") or ""
    # Strip HTML tags (basic)
    import re
    description = re.sub(r"<[^>]+>", " ", description).strip()

    return {
        "id":          job_id,
        "title":       job.get("title", ""),
        "company":     company,
        "location":    location,
        "salary_raw":  None,
        "salary_min":  None,
        "job_type":    _infer_job_type(job.get("title", "")),
        "posted_at":   posted_at,
        "apply_url":   job.get("absolute_url", ""),
        "listing_url": job.get("absolute_url", ""),
        "description": description[:3000],  # Truncate for Claude
    }


def _infer_job_type(title: str) -> str:
    t = title.lower()
    if "intern" in t:
        return "internship"
    if "contract" in t or "freelance" in t:
        return "contract"
    return "full-time"
