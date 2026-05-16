"""
Profile Router — candidate profile and killer question answers.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import Optional
from pydantic import BaseModel
from database import get_session, UserProfile

router = APIRouter()
USER_ID = "local"


class ProfileUpdate(BaseModel):
    name:               Optional[str] = None
    email:              Optional[str] = None
    phone:              Optional[str] = None
    linkedin:           Optional[str] = None
    github:             Optional[str] = None
    skills:             Optional[str] = None
    summary:            Optional[str] = None
    # Killer Questions
    visa_answer:        Optional[str] = None
    notice_period:      Optional[str] = None
    start_date:         Optional[str] = None
    salary_expectation: Optional[str] = None
    relocation_answer:  Optional[str] = None
    # Preferences
    min_salary_lpa:     Optional[int] = None
    min_salary_usd:     Optional[int] = None
    score_threshold:    Optional[int] = None
    daily_apply_limit:  Optional[int] = None
    target_types:       Optional[str] = None
    default_resume:     Optional[str] = None


def _get_or_create_profile(session: Session) -> UserProfile:
    profile = session.exec(
        select(UserProfile).where(UserProfile.user_id == USER_ID)
    ).first()
    if not profile:
        profile = UserProfile(id=1, user_id=USER_ID)
        session.add(profile)
        session.commit()
        session.refresh(profile)
    return profile


@router.get("/")
def get_profile(session: Session = Depends(get_session)):
    return _get_or_create_profile(session)


@router.put("/")
def update_profile(data: ProfileUpdate, session: Session = Depends(get_session)):
    profile = _get_or_create_profile(session)
    update_data = data.dict(exclude_none=True)
    for field, value in update_data.items():
        setattr(profile, field, value)
    session.add(profile)
    session.commit()
    session.refresh(profile)
    return profile


@router.post("/resume/parse")
async def parse_resume(resume_filename: str, session: Session = Depends(get_session)):
    """
    Parse a PDF from /resumes/ and update the profile skills + summary.
    Run this once after placing your PDF in /resumes/.
    """
    from fastapi.concurrency import run_in_threadpool
    from utils.resume_parser import parse_resume_pdf

    try:
        result = await run_in_threadpool(parse_resume_pdf, filename=resume_filename)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Resume '{resume_filename}' not found in /resumes/")

    profile = _get_or_create_profile(session)
    if result.get("skills"):
        profile.skills = str(result["skills"])
    if result.get("summary"):
        profile.summary = result["summary"]
    if result.get("name"):
        profile.name = result["name"]
    if result.get("email"):
        profile.email = result["email"]

    session.add(profile)
    session.commit()
    session.refresh(profile)
    return {"parsed": result, "profile": profile}
