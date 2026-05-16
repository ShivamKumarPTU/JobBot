"""
Lever Scraper — Uses the free public Lever postings API.
No API key needed. Official endpoint.
"""
import httpx
import re
from datetime import datetime

LEVER_API = "https://api.lever.co/v0/postings/{slug}?mode=json"

LEVER_COMPANIES = [
    {"company": "Flipkart",      "slug": "flipkart"},
    {"company": "Razorpay",      "slug": "razorpay"},
    {"company": "Paytm",         "slug": "paytm"},
    {"company": "CRED",          "slug": "cred"},
    {"company": "Dream11",       "slug": "dream11"},
    {"company": "Groww",         "slug": "groww"},
    {"company": "Zerodha",       "slug": "zerodha"},
    {"company": "PolicyBazaar",  "slug": "policybazaar"},
    {"company": "Lenskart",      "slug": "lenskart"},
    {"company": "Udaan",         "slug": "udaan"},
    {"company": "Freshworks",    "slug": "freshworks"},
    {"company": "Postman",       "slug": "postman"},
    {"company": "Hasura",        "slug": "hasura"},
    {"company": "ShareChat",     "slug": "sharechat"},
    {"company": "Nykaa",         "slug": "nykaa"},
    {"company": "Ola",           "slug": "ola"},
    {"company": "Stripe",        "slug": "stripe"},
    {"company": "Notion",        "slug": "notion"},
    {"company": "Linear",        "slug": "linear"},
    {"company": "Vercel",        "slug": "vercel"},
    {"company": "Supabase",      "slug": "supabase"},
    {"company": "PlanetScale",   "slug": "planetscale"},
]

TARGET_KEYWORDS = [
    "software", "engineer", "developer", "sde", "backend", "frontend",
    "full stack", "fullstack", "ml", "machine learning", "data", "platform",
    "intern", "internship",
]

EXCLUDE_KEYWORDS = [
    "manager", "director", "vp ", "president", "sales", "marketing",
    "hr ", "recruiter",
]


def scrape(source) -> list:
    all_jobs = []
    with httpx.Client(timeout=15) as client:
        for co in LEVER_COMPANIES:
            jobs = _fetch_company(client, co["company"], co["slug"])
            all_jobs.extend(jobs)
    return all_jobs


def _fetch_company(client: httpx.Client, company: str, slug: str) -> list:
    try:
        url = LEVER_API.format(slug=slug)
        resp = client.get(url)
        if resp.status_code != 200:
            return []
        postings = resp.json()
        if not isinstance(postings, list):
            return []
        return [_parse_job(j, company, slug) for j in postings if _is_relevant(j)]
    except Exception:
        return []


def _is_relevant(job: dict) -> bool:
    title = (job.get("text") or "").lower()
    if any(ex in title for ex in EXCLUDE_KEYWORDS):
        return False
    return any(kw in title for kw in TARGET_KEYWORDS)


def _parse_job(job: dict, company: str, slug: str) -> dict:
    job_id = f"lever_{slug}_{job.get('id', '')}"

    location = ""
    categories = job.get("categories", {})
    if isinstance(categories, dict):
        location = categories.get("location", "") or categories.get("office", "") or ""

    posted_at = None
    created_ts = job.get("createdAt")
    if created_ts:
        try:
            posted_at = datetime.fromtimestamp(created_ts / 1000)
        except Exception:
            pass

    # Extract description from lists
    description_parts = []
    for section in job.get("lists", []):
        description_parts.append(section.get("text", ""))
        for item in section.get("content", []):
            description_parts.append(f"• {item}")
    if job.get("descriptionPlain"):
        description_parts.insert(0, job["descriptionPlain"])
    description = "\n".join(description_parts)[:3000]

    apply_url = job.get("applyUrl") or f"https://jobs.lever.co/{slug}/{job.get('id', '')}/apply"

    return {
        "id":          job_id,
        "title":       job.get("text", ""),
        "company":     company,
        "location":    location,
        "salary_raw":  None,
        "salary_min":  None,
        "job_type":    _infer_job_type(job.get("text", ""), categories),
        "posted_at":   posted_at,
        "apply_url":   apply_url,
        "listing_url": job.get("hostedUrl", ""),
        "description": description,
    }


def _infer_job_type(title: str, categories: dict) -> str:
    t = title.lower()
    commitment = (categories.get("commitment") or "").lower() if isinstance(categories, dict) else ""
    if "intern" in t or "intern" in commitment:
        return "internship"
    if "contract" in commitment or "freelance" in t:
        return "contract"
    return "full-time"
