"""
Playwright Scraper — for JS-heavy sites (Naukri, LinkedIn, Instahyre, Glassdoor).
Runs headless. Never used for applying — only for discovery.
All these sites are "Manual Apply" — bot just fetches the listings.
"""
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import hashlib
import re
from datetime import datetime

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
}

TARGET_KEYWORDS = [
    "software", "engineer", "developer", "sde", "backend", "frontend",
    "full stack", "fullstack", "ml", "machine learning", "data", "intern",
]
EXCLUDE_KEYWORDS = ["manager", "director", "vp", "sales", "marketing", "hr", "recruiter"]


def scrape(source) -> list:
    SITE_SCRAPERS = {
        "naukri":    _scrape_naukri,
        "linkedin":  _scrape_linkedin,
        "instahyre": _scrape_instahyre,
        "glassdoor": _scrape_glassdoor,
        "wellfound": _scrape_wellfound,
    }
    scraper_fn = SITE_SCRAPERS.get(source.id)
    if scraper_fn:
        return scraper_fn(source)
    return _scrape_generic(source)


def _scrape_naukri(source) -> list:
    url = "https://www.naukri.com/software-developer-jobs?experience=3&salary=15"
    jobs = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(user_agent=HEADERS["User-Agent"])
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector(".jobTuple", timeout=15000)

            cards = page.query_selector_all(".jobTuple")
            for card in cards[:20]:
                try:
                    title   = card.query_selector(".title")
                    company = card.query_selector(".companyName")
                    salary  = card.query_selector(".salary")
                    loc     = card.query_selector(".location")
                    link    = card.query_selector("a.title")

                    title_text = title.inner_text().strip() if title else ""
                    if not _is_relevant(title_text):
                        continue

                    href = link.get_attribute("href") if link else ""
                    uid  = hashlib.md5(href.encode()).hexdigest()[:12]

                    jobs.append({
                        "id":          f"naukri_{uid}",
                        "title":       title_text,
                        "company":     company.inner_text().strip() if company else "",
                        "location":    loc.inner_text().strip() if loc else "",
                        "salary_raw":  salary.inner_text().strip() if salary else None,
                        "salary_min":  None,
                        "job_type":    "full-time",
                        "posted_at":   None,
                        "apply_url":   href,
                        "listing_url": href,
                        "description": card.inner_text()[:2000],
                    })
                except Exception:
                    continue

            browser.close()
    except Exception:
        pass
    return jobs


def _scrape_linkedin(source) -> list:
    url = "https://www.linkedin.com/jobs/search/?keywords=software+engineer&location=India&f_E=3,4"
    jobs = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(user_agent=HEADERS["User-Agent"])
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector(".job-search-card", timeout=15000)

            cards = page.query_selector_all(".job-search-card")
            for card in cards[:20]:
                try:
                    title   = card.query_selector(".base-search-card__title")
                    company = card.query_selector(".base-search-card__subtitle")
                    loc     = card.query_selector(".job-search-card__location")
                    link    = card.query_selector("a.base-card__full-link")

                    title_text = title.inner_text().strip() if title else ""
                    if not _is_relevant(title_text):
                        continue

                    href = link.get_attribute("href") if link else ""
                    uid  = hashlib.md5(href.encode()).hexdigest()[:12]

                    jobs.append({
                        "id":          f"linkedin_{uid}",
                        "title":       title_text,
                        "company":     company.inner_text().strip() if company else "",
                        "location":    loc.inner_text().strip() if loc else "India",
                        "salary_raw":  None,
                        "salary_min":  None,
                        "job_type":    "internship" if "intern" in title_text.lower() else "full-time",
                        "posted_at":   None,
                        "apply_url":   href,
                        "listing_url": href,
                        "description": "",
                    })
                except Exception:
                    continue

            browser.close()
    except Exception:
        pass
    return jobs


def _scrape_instahyre(source) -> list:
    url = "https://www.instahyre.com/search-jobs/?keywords=software+engineer&min_salary=1500000"
    return _scrape_generic_playwright(url, "instahyre", ".job-card", {
        "title":   ".job-title",
        "company": ".company-name",
        "link":    "a",
    })


def _scrape_glassdoor(source) -> list:
    url = "https://www.glassdoor.co.in/Job/india-software-engineer-jobs-SRCH_IL.0,5_IN115_KO6,23.htm"
    return _scrape_generic_playwright(url, "glassdoor", ".react-job-listing", {
        "title":   "[data-test='job-title']",
        "company": "[data-test='employer-name']",
        "link":    "a[data-test='job-link']",
    })


def _scrape_wellfound(source) -> list:
    url = "https://wellfound.com/jobs?role=software-engineer&locations=IN&remote=true"
    return _scrape_generic_playwright(url, "wellfound", ".styles_component__UCLp3", {
        "title":   ".styles_title__xpQDw",
        "company": ".styles_company__yFRkt",
        "link":    "a",
    })


def _scrape_generic(source) -> list:
    """Fallback — scrape any Playwright-method source with generic selectors."""
    import json
    selectors = {}
    if source.css_selectors:
        try:
            selectors = json.loads(source.css_selectors)
        except Exception:
            pass

    return _scrape_generic_playwright(
        source.source_url,
        source.id,
        selectors.get("job_card", ".job"),
        {
            "title":   selectors.get("title", "h2"),
            "company": selectors.get("company", ".company"),
            "link":    selectors.get("link", "a"),
        }
    )


def _scrape_generic_playwright(url, source_id, card_sel, field_sels) -> list:
    jobs = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(user_agent=HEADERS["User-Agent"])
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_selector(card_sel, timeout=10000)
            except PlaywrightTimeout:
                browser.close()
                return []

            cards = page.query_selector_all(card_sel)
            for card in cards[:20]:
                try:
                    title_el   = card.query_selector(field_sels.get("title", "h2"))
                    company_el = card.query_selector(field_sels.get("company", ".company"))
                    link_el    = card.query_selector(field_sels.get("link", "a"))

                    title_text = title_el.inner_text().strip() if title_el else ""
                    if not _is_relevant(title_text):
                        continue

                    href = link_el.get_attribute("href") if link_el else ""
                    if href and not href.startswith("http"):
                        from urllib.parse import urlparse
                        base = urlparse(url)
                        href = f"{base.scheme}://{base.netloc}{href}"

                    uid = hashlib.md5((href or title_text).encode()).hexdigest()[:12]
                    jobs.append({
                        "id":          f"{source_id}_{uid}",
                        "title":       title_text,
                        "company":     company_el.inner_text().strip() if company_el else "",
                        "location":    "",
                        "salary_raw":  None,
                        "salary_min":  None,
                        "job_type":    "internship" if "intern" in title_text.lower() else "full-time",
                        "posted_at":   None,
                        "apply_url":   href,
                        "listing_url": href,
                        "description": card.inner_text()[:2000],
                    })
                except Exception:
                    continue

            browser.close()
    except Exception:
        pass
    return jobs


def _is_relevant(title: str) -> bool:
    t = title.lower()
    if any(ex in t for ex in EXCLUDE_KEYWORDS):
        return False
    return any(kw in t for kw in TARGET_KEYWORDS)
