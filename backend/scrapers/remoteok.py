"""
RemoteOK + HackerNews Scraper — free public JSON APIs, no auth needed.
"""
import httpx
from datetime import datetime


# ── RemoteOK ──────────────────────────────────────────────────────────────────

REMOTEOK_URL = "https://remoteok.com/api?tags=software-engineer,python,react,ml"

TARGET_TAGS = {
    "python", "react", "node", "javascript", "typescript", "go", "golang",
    "rust", "java", "kotlin", "swift", "ml", "ai", "backend", "frontend",
    "fullstack", "devops", "cloud", "aws", "swe", "engineer",
}


def scrape(source) -> list:
    try:
        headers = {"User-Agent": "JobBot/1.0 (personal job automation)"}
        with httpx.Client(timeout=20) as client:
            resp = client.get(REMOTEOK_URL, headers=headers)
            data = resp.json()

        jobs = []
        for item in data:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            parsed = _parse_remoteok(item)
            if parsed:
                jobs.append(parsed)
        return jobs

    except Exception as e:
        return []


def _parse_remoteok(item: dict) -> dict | None:
    title = item.get("position", "")
    tags = [t.lower() for t in (item.get("tags") or [])]

    # Filter by relevant tags
    if not any(t in TARGET_TAGS for t in tags):
        return None

    salary_min_usd = None
    salary_max = item.get("salary_max")
    salary_min = item.get("salary_min")
    if salary_min:
        try:
            salary_min_usd = int(salary_min)
        except Exception:
            pass

    posted_at = None
    epoch = item.get("epoch")
    if epoch:
        try:
            posted_at = datetime.fromtimestamp(int(epoch))
        except Exception:
            pass

    return {
        "id":          f"remoteok_{item['id']}",
        "title":       title,
        "company":     item.get("company", "Unknown"),
        "location":    "Remote",
        "salary_raw":  f"${salary_min}-${salary_max}" if salary_min and salary_max else None,
        "salary_min":  salary_min_usd,
        "job_type":    "full-time",
        "posted_at":   posted_at,
        "apply_url":   item.get("apply_url") or item.get("url", ""),
        "listing_url": item.get("url", ""),
        "description": item.get("description", "")[:3000],
    }


# ── HackerNews Who's Hiring ───────────────────────────────────────────────────

HN_SEARCH_URL = "https://hn.algolia.com/api/v1/search?query=who+is+hiring&tags=story&hitsPerPage=1"
HN_ITEM_URL   = "https://hacker-news.firebaseio.com/v0/item/{id}.json"
HN_COMMENTS   = "https://hn.algolia.com/api/v1/search?tags=comment,story_{id}&hitsPerPage=200"


def scrape_hackernews() -> list:
    """Scrape the latest HN 'Who is Hiring?' thread for software roles."""
    try:
        with httpx.Client(timeout=20) as client:
            # Find the latest hiring thread
            resp = client.get(HN_SEARCH_URL)
            hits = resp.json().get("hits", [])
            if not hits:
                return []

            thread_id = hits[0]["objectID"]

            # Get all top-level comments (job postings)
            comments_resp = client.get(HN_COMMENTS.format(id=thread_id))
            comments = comments_resp.json().get("hits", [])

        jobs = []
        for comment in comments:
            parsed = _parse_hn_comment(comment)
            if parsed:
                jobs.append(parsed)

        return jobs

    except Exception:
        return []


def _parse_hn_comment(comment: dict) -> dict | None:
    text = comment.get("comment_text", "") or ""
    if not text:
        return None

    # Simple heuristic: must mention relevant role
    text_lower = text.lower()
    if not any(kw in text_lower for kw in [
        "software", "engineer", "developer", "backend", "frontend",
        "full stack", "ml engineer", "python", "react", "golang"
    ]):
        return None

    # Skip if no remote or India mention (customize as needed)
    # if "remote" not in text_lower and "india" not in text_lower:
    #     return None

    import re
    # Strip HTML
    clean_text = re.sub(r"<[^>]+>", " ", text).strip()

    # Try to extract company name (first word before | or - or /)
    first_line = clean_text.split("\n")[0]
    company = first_line.split("|")[0].split("-")[0].split("/")[0].strip()[:50]

    object_id = comment.get("objectID", "")
    return {
        "id":          f"hn_{object_id}",
        "title":       first_line[:100],
        "company":     company or "HN Company",
        "location":    "Remote (check posting)",
        "salary_raw":  None,
        "salary_min":  None,
        "job_type":    "full-time",
        "posted_at":   None,
        "apply_url":   f"https://news.ycombinator.com/item?id={object_id}",
        "listing_url": f"https://news.ycombinator.com/item?id={object_id}",
        "description": clean_text[:3000],
    }
