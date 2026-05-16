"""
Applications Router — track the full pipeline of job applications.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import Optional
from datetime import datetime
from database import get_session, Application, Job

router = APIRouter()
USER_ID = "local"


@router.get("/")
def list_applications(
    session: Session = Depends(get_session),
    status: Optional[str] = Query(None),
    sort_by: str = Query("applied_at"),
):
    query = select(Application).where(Application.user_id == USER_ID)
    if status:
        query = query.where(Application.status == status)

    apps = session.exec(query).all()

    if sort_by == "applied_at":
        apps = sorted(apps, key=lambda a: a.applied_at or datetime.min, reverse=True)

    # Enrich with job data
    result = []
    for app in apps:
        job = session.get(Job, app.job_id)
        result.append({**app.dict(), "job": job.dict() if job else None})

    return {"applications": result, "total": len(result)}


@router.post("/")
def create_application(job_id: str, session: Session = Depends(get_session)):
    """Save a job to the pipeline (status: saved)."""
    job = session.exec(select(Job).where(Job.id == job_id, Job.user_id == USER_ID)).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    existing = session.exec(
        select(Application).where(Application.job_id == job_id, Application.user_id == USER_ID)
    ).first()
    if existing:
        return existing  # Idempotent

    app = Application(
        user_id=USER_ID,
        job_id=job_id,
        status="saved",
        apply_method="auto" if job.auto_apply_supported else "manual",
    )
    session.add(app)
    session.commit()
    session.refresh(app)
    return app


@router.patch("/{app_id}")
def update_application(
    app_id: int,
    status: Optional[str] = None,
    notes: Optional[str] = None,
    recruiter_email: Optional[str] = None,
    session: Session = Depends(get_session),
):
    app = session.exec(
        select(Application).where(Application.id == app_id, Application.user_id == USER_ID)
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    if status:
        app.status = status
        if status == "applied" and not app.applied_at:
            app.applied_at = datetime.utcnow()
    if notes is not None:
        app.notes = notes
    if recruiter_email is not None:
        app.recruiter_email = recruiter_email

    session.add(app)
    session.commit()
    session.refresh(app)
    return app


@router.get("/{app_id}/followup")
async def get_followup_email(app_id: int, session: Session = Depends(get_session)):
    """Generate or retrieve a follow-up email draft for this application."""
    app = session.exec(
        select(Application).where(Application.id == app_id, Application.user_id == USER_ID)
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    if app.follow_up_email:
        return {"email": app.follow_up_email, "cached": True}

    from fastapi.concurrency import run_in_threadpool
    from ai.followup import generate_followup
    from database import UserProfile

    job = session.get(Job, app.job_id)
    profile = session.get(UserProfile, 1)
    email_text = await run_in_threadpool(generate_followup, app=app, job=job, profile=profile)

    app.follow_up_email = email_text
    session.add(app)
    session.commit()
    return {"email": email_text, "cached": False}


@router.get("/stats/summary")
def get_stats(session: Session = Depends(get_session)):
    apps = session.exec(select(Application).where(Application.user_id == USER_ID)).all()
    return {
        "total":      len(apps),
        "applied":    sum(1 for a in apps if a.status == "applied"),
        "interviews": sum(1 for a in apps if a.status == "interview"),
        "offers":     sum(1 for a in apps if a.status == "offer"),
        "rejected":   sum(1 for a in apps if a.status == "rejected"),
        "pending":    sum(1 for a in apps if a.status in ("saved", "manual_pending")),
        "avg_score":  round(sum(a for a in [x.id for x in apps] if a) / max(len(apps), 1)),
    }
