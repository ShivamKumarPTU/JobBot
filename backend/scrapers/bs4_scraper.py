"""
BeautifulSoup Scraper — for simple HTML job sites (iimjobs, hirist.tech).
Uses CSS selectors defined in the Source record.
"""
import httpx
import hashlib
from bs4 import BeautifulSoup
from datetime import datetime
import json
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

# Hardcoded configs for known BS4 sites
SITE_CONFIGS = {
    "iimjobs": {
        "url":     "https://www.iimjobs.com/j/technology-it-software-jobs?minsal=1500000",
        "card":    ".job-container",
        "title":   ".job-title a",
        "company": ".company-name",
        "location":".location",
        "salary":  ".salary",
        "link":    ".job-title a",
        "base":    "https://www.iimjobs.com",
    },
    "hirist": {
        "url":     "https://www.hirist.tech/it-jobs?salary=1500000&exp=3",
        "card":    ".job-card",
        "title":   "h2.title, .job-title",
        "company": ".company, .company-name",
        "location":".location, .city",
        "salary":  ".salary-range, .salary",
        "link":    "a",
        "base":    "https://www.hirist.tech",
    },
}

TARGET_KEYWORDS = [
    "software", "engineer", "developer", "sde", "backend", "frontend",
    "full stack", "fullstack", "ml", "machine learning", "intern",
]
EXCLUDE_KEYWORDS = ["manager", "director", "vp", "sales", "marketing", "hr", "recruiter"]


def scrape(source) -> list:
    """Scrape using either hardcoded config or CSS selectors stored in Source."""
    site_id = source.id.replace("custom_", "")

    if site_id in SITE_CONFIGS:
        config = SITE_CONFIGS[site_id]
        return _scrape_with_config(source.id, config)

    # Try user-defined CSS selectors
    if source.css_selectors:
        try:
            selectors = json.loads(source.css_selectors)
            config = {
                "url":     source.source_url,
                "card":    selectors.get("job_card", ".job"),
                "title":   selectors.get("title", "h2"),
                "company": selectors.get("company", ".company"),
                "location":selectors.get("location", ".location"),
                "salary":  selectors.get("salary", ".salary"),
                "link":    selectors.get("link", "a"),
                "base":    _get_base_url(source.source_url),
            }
            return _scrape_with_config(source.id, config)
        except Exception:
            return []
    return []


def _scrape_with_config(source_id: str, config: dict) -> list:
    try:
        with httpx.Client(timeout=20, headers=HEADERS, follow_redirects=True) as client:
            resp = client.get(config["url"])
            soup = BeautifulSoup(resp.text, "lxml")

        cards = soup.select(config["card"])
        jobs = []
        for card in cards[:30]:  # Max 30 per source
            job = _extract_job(source_id, card, config)
            if job:
                jobs.append(job)
        return jobs
    except Exception:
        return []


def _extract_job(source_id: str, card, config: dict) -> dict | None:
    title_el   = card.select_one(config["title"])
    company_el = card.select_one(config["company"])
    location_el= card.select_one(config.get("location", ""))
    salary_el  = card.select_one(config.get("salary", ""))
    link_el    = card.select_one(config.get("link", "a"))

    title = title_el.get_text(strip=True) if title_el else ""
    if not title:
        return None

    title_lower = title.lower()
    if any(ex in title_lower for ex in EXCLUDE_KEYWORDS):
        return None
    if not any(kw in title_lower for kw in TARGET_KEYWORDS):
        return None

    company  = company_el.get_text(strip=True)  if company_el  else "Unknown"
    location = location_el.get_text(strip=True) if location_el else ""
    salary   = salary_el.get_text(strip=True)   if salary_el   else None

    link = ""
    if link_el:
        href = link_el.get("href", "")
        link = href if href.startswith("http") else config.get("base", "") + href

    uid = hashlib.md5(link.encode() or title.encode()).hexdigest()[:12]
    job_id = f"{source_id}_{uid}"

    return {
        "id":          job_id,
        "title":       title,
        "company":     company,
        "location":    location,
        "salary_raw":  salary,
        "salary_min":  _parse_salary_lpa(salary),
        "job_type":    "internship" if "intern" in title_lower else "full-time",
        "posted_at":   None,
        "apply_url":   link,
        "listing_url": link,
        "description": card.get_text(separator=" ", strip=True)[:2000],
    }


def _parse_salary_lpa(salary_str: str | None) -> int | None:
    if not salary_str:
        return None
    nums = re.findall(r"\d+(?:\.\d+)?", salary_str)
    if nums:
        try:
            return int(float(nums[0]))
        except Exception:
            pass
    return None


def _get_base_url(url: str) -> str:
    from urllib.parse import urlparse
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"
