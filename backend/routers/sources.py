"""
Sources Router — manage built-in and custom job sources.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import Optional
from pydantic import BaseModel
from database import get_session, Source
import uuid

router = APIRouter()
USER_ID = "local"


class SourceCreate(BaseModel):
    name:               str
    source_url:         str
    css_selectors:      Optional[str] = None    # JSON: {job_card, title, company, salary}
    fetch_interval_hrs: int = 8


class SourceUpdate(BaseModel):
    is_enabled:         Optional[bool] = None
    css_selectors:      Optional[str]  = None
    fetch_interval_hrs: Optional[int]  = None


@router.get("/")
def list_sources(session: Session = Depends(get_session)):
    sources = session.exec(select(Source).where(Source.user_id == USER_ID)).all()
    return {"sources": sources}


@router.post("/")
async def add_custom_source(data: SourceCreate, session: Session = Depends(get_session)):
    """
    Add a custom career page. Auto-detects ATS (Greenhouse / Lever / Workday).
    If Greenhouse or Lever detected → auto_apply = True automatically.
    """
    from fastapi.concurrency import run_in_threadpool
    from scrapers.ats_detector import detect_ats

    ats_type = await run_in_threadpool(detect_ats, url=data.source_url)
    auto_apply = ats_type in ("greenhouse", "lever")

    source = Source(
        id=f"custom_{uuid.uuid4().hex[:8]}",
        user_id=USER_ID,
        name=data.name,
        source_url=data.source_url,
        ats_type=ats_type,
        auto_apply=auto_apply,
        fetch_method="api" if auto_apply else "playwright",
        is_custom=True,
        is_enabled=True,
        css_selectors=data.css_selectors,
        fetch_interval_hrs=data.fetch_interval_hrs,
    )
    session.add(source)
    session.commit()
    session.refresh(source)
    return {
        "source": source,
        "detected_ats": ats_type,
        "auto_apply_enabled": auto_apply,
        "message": (
            f"✅ Auto-apply enabled ({ats_type} detected)" if auto_apply
            else "⚠️ Auto Apply Not Supported — manual apply only for this source"
        )
    }


@router.patch("/{source_id}")
def update_source(source_id: str, data: SourceUpdate, session: Session = Depends(get_session)):
    source = session.exec(
        select(Source).where(Source.id == source_id, Source.user_id == USER_ID)
    ).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    update_data = data.dict(exclude_none=True)
    for field, value in update_data.items():
        setattr(source, field, value)
    session.add(source)
    session.commit()
    session.refresh(source)
    return source


@router.delete("/{source_id}")
def delete_source(source_id: str, session: Session = Depends(get_session)):
    source = session.exec(
        select(Source).where(Source.id == source_id, Source.user_id == USER_ID, Source.is_custom == True)
    ).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found or not deletable (built-in sources cannot be deleted)")
    session.delete(source)
    session.commit()
    return {"ok": True}


@router.post("/{source_id}/test")
async def test_source(source_id: str, session: Session = Depends(get_session)):
    """Test scrape a source — returns first 3 jobs found without saving to DB."""
    source = session.exec(
        select(Source).where(Source.id == source_id, Source.user_id == USER_ID)
    ).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    from fastapi.concurrency import run_in_threadpool
    from scrapers.scheduler import test_scrape_source

    jobs = await run_in_threadpool(test_scrape_source, source=source)
    return {"preview_jobs": jobs[:3], "total_found": len(jobs)}


@router.post("/{source_id}/scrape")
async def scrape_source_now(source_id: str, session: Session = Depends(get_session)):
    """Manually trigger a scrape for a single source."""
    source = session.exec(
        select(Source).where(Source.id == source_id, Source.user_id == USER_ID)
    ).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    from fastapi.concurrency import run_in_threadpool
    from scrapers.scheduler import run_scrape_now

    count = await run_in_threadpool(run_scrape_now, source_id=source_id, user_id=USER_ID)
    return {"ok": True, "new_jobs_found": count}


@router.post("/detect-ats")
async def detect_ats_type(url: str):
    """Detect which ATS a URL uses — used by the Add Custom Source modal."""
    from fastapi.concurrency import run_in_threadpool
    from scrapers.ats_detector import detect_ats

    ats_type = await run_in_threadpool(detect_ats, url=url)
    auto_apply = ats_type in ("greenhouse", "lever")
    return {
        "url": url,
        "ats_type": ats_type,
        "auto_apply_supported": auto_apply,
        "message": (
            f"✅ {ats_type.title()} detected — auto-apply will be enabled"
            if auto_apply else
            "⚠️ Unknown ATS — manual apply only"
        )
    }
