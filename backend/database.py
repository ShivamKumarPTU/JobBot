"""
Database models and connection — SQLite via SQLModel
SaaS-ready: every table has user_id (defaults to "local" for personal use).
When going multi-tenant, user_id becomes the Auth0/Clerk UUID — zero migration.
"""
from typing import Optional
from datetime import datetime
from sqlmodel import Field, SQLModel, create_engine, Session
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/jobbot.db")
engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})

# ─── Models ──────────────────────────────────────────────────────────────────

class Source(SQLModel, table=True):
    """A job portal or career page to scrape from."""
    id:                 str             = Field(primary_key=True)
    user_id:            str             = Field(default="local", index=True)  # SaaS-ready
    name:               str
    source_url:         Optional[str]   = None
    ats_type:           Optional[str]   = None   # greenhouse/lever/workday/custom/unknown
    auto_apply:         bool            = False
    fetch_method:       Optional[str]   = None   # api/rss/playwright/bs4
    is_custom:          bool            = False
    is_enabled:         bool            = True
    css_selectors:      Optional[str]   = None   # JSON string
    last_scraped:       Optional[datetime] = None
    fetch_interval_hrs: int             = 8


class Job(SQLModel, table=True):
    """A job listing scraped from any source."""
    id:                   str              = Field(primary_key=True)
    user_id:              str              = Field(default="local", index=True)  # SaaS-ready
    source_id:            Optional[str]    = Field(default=None, foreign_key="source.id")
    title:                Optional[str]    = None
    company:              Optional[str]    = None
    location:             Optional[str]    = None
    salary_raw:           Optional[str]    = None
    salary_min:           Optional[int]    = None
    job_type:             Optional[str]    = None   # full-time/internship/contract
    posted_at:            Optional[datetime] = None
    apply_url:            Optional[str]    = None
    listing_url:          Optional[str]    = None
    description:          Optional[str]    = None
    score:                Optional[int]    = None   # 0-100 from Claude
    ai_reasoning:         Optional[str]    = None
    matched_skills:       Optional[str]    = None   # JSON array string
    auto_apply_supported: bool             = False
    scraped_at:           datetime         = Field(default_factory=datetime.utcnow)
    is_dismissed:         bool             = False


class Application(SQLModel, table=True):
    """An application record — one per job the user acts on."""
    id:              Optional[int]    = Field(default=None, primary_key=True)
    user_id:         str              = Field(default="local", index=True)  # SaaS-ready
    job_id:          str              = Field(foreign_key="job.id")
    status:          str              = "saved"
    # Status flow:
    # saved → bot_running → awaiting_review → applied
    # saved → manual_pending (for non-auto-apply sites)
    # applied → interview → offer | rejected
    apply_method:    Optional[str]    = None      # auto / manual
    resume_used:     Optional[str]    = None      # filename from /resumes/
    cover_letter:    Optional[str]    = None
    ai_answers:      Optional[str]    = None      # JSON [{question, answer, source}]
    applied_at:      Optional[datetime] = None
    notes:           Optional[str]    = None
    follow_up_sent:  bool             = False
    follow_up_email: Optional[str]    = None
    recruiter_email: Optional[str]    = None


class UserProfile(SQLModel, table=True):
    """Candidate profile — single row for personal use (id=1, user_id="local")."""
    id:                  int              = Field(default=1, primary_key=True)
    user_id:             str              = Field(default="local", index=True)  # SaaS-ready
    name:                Optional[str]    = None
    email:               Optional[str]    = None
    phone:               Optional[str]    = None
    linkedin:            Optional[str]    = None
    github:              Optional[str]    = None
    skills:              Optional[str]    = None   # JSON array string
    summary:             Optional[str]    = None
    # ── Killer Questions (pre-approved text — bot NEVER uses Claude for these) ──
    visa_answer:         Optional[str]    = None
    notice_period:       Optional[str]    = None
    start_date:          Optional[str]    = None
    salary_expectation:  Optional[str]    = None
    relocation_answer:   Optional[str]    = None
    # ── Job Preferences ──
    min_salary_lpa:      int              = 15
    min_salary_usd:      int              = 50000
    score_threshold:     int              = 70
    daily_apply_limit:   int              = 10
    target_types:        str              = '["full-time", "internship"]'
    default_resume:      str              = "resume_swe.pdf"


# ─── DB Helpers ───────────────────────────────────────────────────────────────

def create_db_and_tables():
    """Create all tables. Safe to call on every startup."""
    import os
    os.makedirs("data", exist_ok=True)
    SQLModel.metadata.create_all(engine)
    _seed_default_sources()


def get_session():
    with Session(engine) as session:
        yield session


def _seed_default_sources():
    """Populate built-in sources on first run."""
    from sqlmodel import select
    with Session(engine) as session:
        existing = session.exec(select(Source)).first()
        if existing:
            return  # Already seeded

        defaults = [
            # ── Auto-apply supported ─────────────────────────────────────────
            Source(id="greenhouse", name="Greenhouse API",
                   source_url="https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
                   ats_type="greenhouse", auto_apply=True, fetch_method="api",
                   is_custom=False, is_enabled=True),
            Source(id="lever", name="Lever API",
                   source_url="https://api.lever.co/v0/postings/{slug}?mode=json",
                   ats_type="lever", auto_apply=True, fetch_method="api",
                   is_custom=False, is_enabled=True),
            # ── Fetch only (manual apply) ─────────────────────────────────────
            Source(id="remoteok", name="RemoteOK",
                   source_url="https://remoteok.com/api?tags=software-engineer",
                   ats_type="unknown", auto_apply=False, fetch_method="api",
                   is_custom=False, is_enabled=True),
            Source(id="weworkremotely", name="We Work Remotely",
                   source_url="https://weworkremotely.com/categories/remote-programming-jobs.rss",
                   ats_type="unknown", auto_apply=False, fetch_method="rss",
                   is_custom=False, is_enabled=True),
            Source(id="hackernews", name="HackerNews Who's Hiring",
                   source_url="https://hacker-news.firebaseio.com/v0/",
                   ats_type="unknown", auto_apply=False, fetch_method="api",
                   is_custom=False, is_enabled=True),
            Source(id="naukri", name="Naukri.com",
                   source_url="https://www.naukri.com/software-developer-jobs",
                   ats_type="custom", auto_apply=False, fetch_method="playwright",
                   is_custom=False, is_enabled=True),
            Source(id="linkedin", name="LinkedIn Jobs",
                   source_url="https://www.linkedin.com/jobs/search/?keywords=software+engineer",
                   ats_type="custom", auto_apply=False, fetch_method="playwright",
                   is_custom=False, is_enabled=True),
            Source(id="iimjobs", name="iimjobs.com",
                   source_url="https://www.iimjobs.com/j/technology-it-software-jobs",
                   ats_type="custom", auto_apply=False, fetch_method="bs4",
                   is_custom=False, is_enabled=True),
            Source(id="hirist", name="Hirist.tech",
                   source_url="https://www.hirist.tech/it-jobs",
                   ats_type="custom", auto_apply=False, fetch_method="bs4",
                   is_custom=False, is_enabled=True),
            Source(id="cutshort", name="Cutshort.io",
                   source_url="https://cutshort.io/api/v1/public/jobs",
                   ats_type="custom", auto_apply=False, fetch_method="api",
                   is_custom=False, is_enabled=True),
            Source(id="wellfound", name="Wellfound (AngelList)",
                   source_url="https://wellfound.com/jobs?role=software-engineer",
                   ats_type="custom", auto_apply=False, fetch_method="playwright",
                   is_custom=False, is_enabled=True),
            Source(id="glassdoor", name="Glassdoor",
                   source_url="https://www.glassdoor.co.in/Job/india-software-engineer-jobs",
                   ats_type="custom", auto_apply=False, fetch_method="playwright",
                   is_custom=False, is_enabled=True),
            Source(id="instahyre", name="Instahyre",
                   source_url="https://www.instahyre.com/search-jobs/",
                   ats_type="custom", auto_apply=False, fetch_method="playwright",
                   is_custom=False, is_enabled=True),
            Source(id="foundit", name="Foundit (Monster India)",
                   source_url="https://www.foundit.in/srp/results?query=software+engineer",
                   ats_type="custom", auto_apply=False, fetch_method="playwright",
                   is_custom=False, is_enabled=False),
            Source(id="internshala", name="Internshala",
                   source_url="https://internshala.com/jobs/software-development",
                   ats_type="custom", auto_apply=False, fetch_method="playwright",
                   is_custom=False, is_enabled=False),
        ]
        for src in defaults:
            session.add(src)
        session.commit()
