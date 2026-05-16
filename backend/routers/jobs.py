"""
Jobs Router — GET /api/jobs, POST /api/jobs/scrape, etc.
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select
from typing import Optional, List
from database import get_session, Job, Source

router = APIRouter()

USER_ID = "local"  # Hardcoded for personal use. Replace with auth token when going SaaS.


@router.get("/")
def list_jobs(
    session: Session = Depends(get_session),
    source_id: Optional[str] = Query(None),
    job_type: Optional[str] = Query(None),        # full-time / internship / contract
    min_score: Optional[int] = Query(None),
    auto_apply_only: bool = Query(False),
    show_dismissed: bool = Query(False),
    sort_by: str = Query("score"),                 # score / posted_at / salary_min
    limit: int = Query(50),
    offset: int = Query(0),
):
    """List jobs with filters. Default: sorted by score desc, not dismissed."""
    query = select(Job).where(Job.user_id == USER_ID)

    if not show_dismissed:
        query = query.where(Job.is_dismissed == False)
    if source_id:
        query = query.where(Job.source_id == source_id)
    if job_type:
        query = query.where(Job.job_type == job_type)
    if min_score is not None:
        query = query.where(Job.score >= min_score)
    if auto_apply_only:
        query = query.where(Job.auto_apply_supported == True)

    jobs = session.exec(query).all()

    # Sort
    reverse = True
    if sort_by == "score":
        jobs = sorted(jobs, key=lambda j: j.score or 0, reverse=reverse)
    elif sort_by == "posted_at":
        jobs = sorted(jobs, key=lambda j: j.posted_at or "", reverse=reverse)
    elif sort_by == "salary_min":
        jobs = sorted(jobs, key=lambda j: j.salary_min or 0, reverse=reverse)

    return {"jobs": jobs[offset: offset + limit], "total": len(jobs)}


@router.get("/{job_id}")
def get_job(job_id: str, session: Session = Depends(get_session)):
    job = session.exec(select(Job).where(Job.id == job_id, Job.user_id == USER_ID)).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.patch("/{job_id}/dismiss")
def dismiss_job(job_id: str, session: Session = Depends(get_session)):
    job = session.exec(select(Job).where(Job.id == job_id, Job.user_id == USER_ID)).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    job.is_dismissed = True
    session.add(job)
    session.commit()
    return {"ok": True}


@router.post("/scrape")
async def trigger_scrape(source_id: Optional[str] = None, session: Session = Depends(get_session)):
    """
    Trigger a manual scrape. If source_id given, scrape only that source.
    Otherwise scrape all enabled sources.
    Returns immediately — scraping runs as a background task.
    """
    from fastapi.concurrency import run_in_threadpool
    from scrapers.scheduler import run_scrape_now

    await run_in_threadpool(run_scrape_now, source_id=source_id, user_id=USER_ID)
    return {"ok": True, "message": f"Scrape triggered for {'all sources' if not source_id else source_id}"}


@router.post("/{job_id}/rescore")
async def rescore_job(job_id: str, session: Session = Depends(get_session)):
    """Re-run Claude scoring on a single job."""
    from fastapi.concurrency import run_in_threadpool
    from ai.scorer import score_job

    job = session.exec(select(Job).where(Job.id == job_id, Job.user_id == USER_ID)).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    profile = session.get(UserProfile := __import__("database", fromlist=["UserProfile"]).UserProfile, 1)
    result = await run_in_threadpool(score_job, job=job, profile=profile)
    job.score = result.get("score")
    job.ai_reasoning = result.get("reasoning")
    job.matched_skills = str(result.get("matched_skills", []))
    session.add(job)
    session.commit()
    session.refresh(job)
    return job
