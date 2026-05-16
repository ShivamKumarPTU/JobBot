"""
RSS Feed Scraper — Indeed RSS, We Work Remotely, Remote.co
No auth, no scraping, just RSS XML parsing.
"""
import feedparser
import hashlib
from datetime import datetime
import re


RSS_SOURCES = {
    "weworkremotely": {
        "url": "https://weworkremotely.com/categories/remote-programming-jobs.rss",
        "company_default": "We Work Remotely",
    },
    "remotehabits": {
        "url": "https://remotehabits.com/jobs/feed/",
        "company_default": "Remote Habits",
    },
}

# Indeed doesn't have a public RSS anymore — skip it
# Wellfound doesn't have RSS — skip it

TARGET_KEYWORDS = [
    "software", "engineer", "developer", "sde", "backend", "frontend",
    "full stack", "ml", "machine learning", "data engineer", "intern",
]
EXCLUDE_KEYWORDS = ["manager", "director", "vp", "sales", "marketing", "hr"]


def scrape(source) -> list:
    """Scrape all configured RSS feeds."""
    all_jobs = []
    for feed_id, config in RSS_SOURCES.items():
        jobs = _parse_feed(feed_id, config["url"], config["company_default"])
        all_jobs.extend(jobs)
    return all_jobs


def _parse_feed(feed_id: str, url: str, company_default: str) -> list:
    try:
        feed = feedparser.parse(url)
        jobs = []
        for entry in feed.entries:
            parsed = _parse_entry(feed_id, entry, company_default)
            if parsed:
                jobs.append(parsed)
        return jobs
    except Exception:
        return []


def _parse_entry(feed_id: str, entry, company_default: str) -> dict | None:
    title = entry.get("title", "")
    if not title:
        return None

    title_lower = title.lower()
    if any(ex in title_lower for ex in EXCLUDE_KEYWORDS):
        return None
    if not any(kw in title_lower for kw in TARGET_KEYWORDS):
        return None

    # Generate stable ID from URL
    link = entry.get("link", "")
    uid = hashlib.md5(link.encode()).hexdigest()[:12]
    job_id = f"{feed_id}_{uid}"

    # Extract description
    summary = entry.get("summary", "") or entry.get("description", "")
    description = re.sub(r"<[^>]+>", " ", summary).strip()[:3000]

    # Try to get company from title (format: "Job Title at Company")
    company = company_default
    if " at " in title:
        parts = title.split(" at ")
        company = parts[-1].strip()[:60]
        title = parts[0].strip()

    # Parse date
    posted_at = None
    published = entry.get("published_parsed")
    if published:
        try:
            posted_at = datetime(*published[:6])
        except Exception:
            pass

    return {
        "id":          job_id,
        "title":       title,
        "company":     company,
        "location":    "Remote",
        "salary_raw":  None,
        "salary_min":  None,
        "job_type":    "internship" if "intern" in title.lower() else "full-time",
        "posted_at":   posted_at,
        "apply_url":   link,
        "listing_url": link,
        "description": description,
    }
