"""
Scheduler — runs all enabled scrapers on a timer.
Also seeds the Sources table with all companies from config.py on first run.
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlmodel import Session, select
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def start_scheduler():
    """Call this from main.py startup. Runs scrape every 8 hours."""
    scheduler.add_job(
        func=lambda: run_scrape_now(source_id=None, user_id="local"),
        trigger=IntervalTrigger(hours=8),
        id="full_scrape",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started — scraping every 8 hours")


def stop_scheduler():
    scheduler.shutdown(wait=False)


def run_scrape_now(source_id: str | None = None, user_id: str = "local") -> int:
    """
    Run scrapers for all enabled sources (or one specific source).
    Returns count of new jobs found.
    """
    from database import engine, Source, Job
    from scrapers.greenhouse import scrape as gh_scrape
    from scrapers.lever import scrape as lv_scrape
    from scrapers.remoteok import scrape as ro_scrape
    from scrapers.rss_feeds import scrape as rss_scrape
    from ai.scorer import score_job
    from database import UserProfile

    with Session(engine) as session:
        profile = session.exec(select(UserProfile).where(UserProfile.user_id == user_id)).first()

        query = select(Source).where(Source.user_id == user_id, Source.is_enabled == True)
        if source_id:
            query = query.where(Source.id == source_id)
        sources = session.exec(query).all()

    total_new = 0

    for source in sources:
        try:
            raw_jobs = _dispatch_scraper(source)
            if not raw_jobs:
                continue

            with Session(engine) as session:
                new_count = 0
                for raw in raw_jobs:
                    # Check for duplicates
                    existing = session.exec(
                        select(Job).where(Job.id == raw["id"])
                    ).first()
                    if existing:
                        continue

                    # Build Job object
                    job = Job(
                        id=raw["id"],
                        user_id=user_id,
                        source_id=source.id,
                        title=raw.get("title"),
                        company=raw.get("company") or source.name,
                        location=raw.get("location"),
                        salary_raw=raw.get("salary_raw"),
                        salary_min=raw.get("salary_min"),
                        job_type=raw.get("job_type"),
                        posted_at=raw.get("posted_at"),
                        apply_url=raw.get("apply_url"),
                        listing_url=raw.get("listing_url"),
                        description=raw.get("description", ""),
                        auto_apply_supported=source.auto_apply,
                    )

                    # Score with Claude
                    if profile and job.description:
                        result = score_job(job=job, profile=profile)
                        job.score = result.get("score", 0)
                        job.ai_reasoning = result.get("reasoning", "")
                        job.matched_skills = str(result.get("matched_skills", []))

                    # Apply score threshold filter
                    if profile and job.score is not None and job.score < profile.score_threshold:
                        continue  # Skip low-score jobs

                    session.add(job)
                    new_count += 1

                session.commit()

                # Update last_scraped timestamp
                src = session.get(Source, source.id)
                if src:
                    src.last_scraped = datetime.utcnow()
                    session.add(src)
                    session.commit()

                total_new += new_count
                logger.info(f"[{source.name}] {new_count} new jobs added")

                # Discord notification if high-match jobs found
                if new_count > 0:
                    _notify_new_jobs(source.name, new_count)

        except Exception as e:
            logger.error(f"Scrape failed for {source.name}: {e}")

    return total_new


def test_scrape_source(source) -> list:
    """Test scrape — returns raw jobs without saving. Used by /sources/{id}/test."""
    try:
        return _dispatch_scraper(source)[:5]
    except Exception as e:
        logger.error(f"Test scrape failed: {e}")
        return []


def _dispatch_scraper(source) -> list:
    """Route to the correct scraper based on source.fetch_method."""
    from scrapers.greenhouse import scrape as gh_scrape
    from scrapers.lever import scrape as lv_scrape
    from scrapers.remoteok import scrape as ro_scrape
    from scrapers.rss_feeds import scrape as rss_scrape
    from scrapers.playwright_scraper import scrape as pw_scrape
    from scrapers.bs4_scraper import scrape as bs4_scrape
    from scrapers.custom_scraper import scrape as custom_scrape

    method = source.fetch_method
    sid = source.id

    if sid == "greenhouse" or source.ats_type == "greenhouse":
        return gh_scrape(source)
    elif sid == "lever" or source.ats_type == "lever":
        return lv_scrape(source)
    elif sid == "remoteok":
        return ro_scrape(source)
    elif method == "rss":
        return rss_scrape(source)
    elif method == "bs4":
        return bs4_scrape(source)
    elif method == "playwright":
        return pw_scrape(source)
    elif source.is_custom:
        return custom_scrape(source)
    else:
        logger.warning(f"No scraper matched for source: {source.id}")
        return []


def _notify_new_jobs(source_name: str, count: int):
    try:
        from utils.notifier import send_discord
        send_discord(f"🤖 **JobBot** found **{count} new jobs** from {source_name}")
    except Exception:
        pass
