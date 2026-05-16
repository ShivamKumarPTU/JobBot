"""
Custom Scraper — handles user-added career pages with their own CSS selectors.
Tries BS4 first (fast), falls back to Playwright if JS-heavy.
"""
from scrapers.bs4_scraper import scrape as bs4_scrape
from scrapers.playwright_scraper import _scrape_generic_playwright
import json


def scrape(source) -> list:
    """Route custom sources: BS4 for simple HTML, Playwright for JS-heavy."""
    # Try BS4 first (faster, no browser overhead)
    jobs = bs4_scrape(source)
    if jobs:
        return jobs

    # Fall back to Playwright
    selectors = {}
    if source.css_selectors:
        try:
            selectors = json.loads(source.css_selectors)
        except Exception:
            pass

    return _scrape_generic_playwright(
        url=source.source_url,
        source_id=source.id,
        card_sel=selectors.get("job_card", ".job, article, [class*='job']"),
        field_sels={
            "title":   selectors.get("title", "h2, h3, [class*='title']"),
            "company": selectors.get("company", "[class*='company']"),
            "link":    selectors.get("link", "a"),
        }
    )
