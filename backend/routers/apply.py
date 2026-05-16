"""
Apply Router — trigger the Playwright auto-apply bot and get live status.
"""
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlmodel import Session, select
from database import get_session, Job, Application, UserProfile
from datetime import datetime
import asyncio

router = APIRouter()
USER_ID = "local"

# ── Bot state (in-memory for personal use) ──
# When going SaaS, replace with Redis pub/sub keyed on user_id
_bot_state: dict = {"status": "idle", "job_id": None, "message": "", "step": 0}


@router.post("/{job_id}")
async def start_auto_apply(job_id: str, session: Session = Depends(get_session)):
    """
    Launch the Playwright bot for a Greenhouse or Lever job.
    Bot will:
      1. Open Chromium (visible)
      2. Navigate to apply URL
      3. Fill all fields
      4. Pause before submit → status becomes "awaiting_review"
      5. User clicks Submit manually in the browser
      6. Bot detects success → marks as "applied"
    """
    job = session.exec(select(Job).where(Job.id == job_id, Job.user_id == USER_ID)).first()
    if not job:
        raise HTTPException(404, "Job not found")
    if not job.auto_apply_supported:
        raise HTTPException(400, f"Auto Apply Not Supported for jobs from '{job.source_id}'. Use manual apply.")
    if _bot_state["status"] == "running":
        raise HTTPException(409, "Bot is already running. Wait for it to finish or cancel.")

    # Create or update application record
    app = session.exec(
        select(Application).where(Application.job_id == job_id, Application.user_id == USER_ID)
    ).first()
    if not app:
        app = Application(user_id=USER_ID, job_id=job_id, status="bot_running", apply_method="auto")
        session.add(app)
    else:
        app.status = "bot_running"
    session.commit()

    # Run bot in background thread (non-blocking)
    profile = session.exec(select(UserProfile).where(UserProfile.user_id == USER_ID)).first()
    asyncio.get_event_loop().run_in_executor(
        None, _run_bot_thread, job, app, profile
    )

    return {"ok": True, "message": f"Bot launched for {job.company} — {job.title}. Watch the browser window."}


@router.post("/{job_id}/cancel")
def cancel_bot(job_id: str, session: Session = Depends(get_session)):
    """Cancel a running bot session."""
    global _bot_state
    _bot_state = {"status": "idle", "job_id": None, "message": "Cancelled by user", "step": 0}
    app = session.exec(
        select(Application).where(Application.job_id == job_id, Application.user_id == USER_ID)
    ).first()
    if app and app.status in ("bot_running", "awaiting_review"):
        app.status = "saved"
        session.add(app)
        session.commit()
    return {"ok": True}


@router.get("/status")
def get_bot_status():
    """Poll this to get current bot state (also available via WebSocket /ws/bot-status)."""
    return _bot_state


@router.post("/{job_id}/manual-open")
def open_manual_apply(job_id: str, session: Session = Depends(get_session)):
    """
    For non-auto-apply sites: mark as manual_pending and return the apply URL.
    Frontend opens the URL in the user's browser.
    """
    job = session.exec(select(Job).where(Job.id == job_id, Job.user_id == USER_ID)).first()
    if not job:
        raise HTTPException(404, "Job not found")

    app = session.exec(
        select(Application).where(Application.job_id == job_id, Application.user_id == USER_ID)
    ).first()
    if not app:
        app = Application(user_id=USER_ID, job_id=job_id, status="manual_pending", apply_method="manual")
        session.add(app)
    else:
        app.status = "manual_pending"
    session.commit()

    return {
        "apply_url": job.apply_url or job.listing_url,
        "status": "manual_pending",
        "message": "Open this URL in your browser to apply manually. JobBot will remind you in 7 days.",
    }


# ── WebSocket for live bot status updates ────────────────────────────────────

@router.websocket("/ws/status")
async def websocket_bot_status(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await websocket.send_json(_bot_state)
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass


# ── Bot Thread ────────────────────────────────────────────────────────────────

def _run_bot_thread(job, app, profile):
    """Runs in a thread pool — calls the correct applier based on ATS type."""
    global _bot_state
    _bot_state = {"status": "running", "job_id": job.id, "message": "Opening browser...", "step": 1}

    try:
        from appliers.greenhouse_apply import run as gh_run
        from appliers.lever_apply import run as lv_run
        from database import engine
        from sqlmodel import Session

        if job.source_id == "greenhouse" or (job.source_id and "greenhouse" in (job.source_id or "")):
            success, ai_answers = gh_run(job=job, profile=profile, state_callback=_update_state)
        elif job.source_id == "lever" or (job.source_id and "lever" in (job.source_id or "")):
            success, ai_answers = lv_run(job=job, profile=profile, state_callback=_update_state)
        else:
            _bot_state = {"status": "error", "job_id": job.id, "message": "Unknown ATS type", "step": 0}
            return

        # Update application record in DB
        with Session(engine) as session:
            db_app = session.get(Application, app.id)
            if db_app:
                db_app.status = "applied" if success else "saved"
                db_app.ai_answers = str(ai_answers)
                if success:
                    db_app.applied_at = datetime.utcnow()
                session.add(db_app)
                session.commit()

        _bot_state = {
            "status": "done" if success else "error",
            "job_id": job.id,
            "message": "✅ Applied successfully! Check your email for confirmation." if success else "❌ Bot failed. Check the browser.",
            "step": 10,
        }

    except Exception as e:
        _bot_state = {"status": "error", "job_id": job.id, "message": str(e), "step": 0}


def _update_state(step: int, message: str):
    """Called by applier scripts to push progress back to the status endpoint."""
    _bot_state["step"] = step
    _bot_state["message"] = message
