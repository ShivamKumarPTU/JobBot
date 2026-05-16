"""
JobBot FastAPI Backend — Entry Point
SaaS-ready: user_id="local" for personal use. Replace with auth middleware for multi-tenant.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import create_db_and_tables
from scrapers.scheduler import start_scheduler, stop_scheduler
from routers import jobs, applications, profile, sources, apply


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_db_and_tables()   # Creates tables + seeds default sources
    start_scheduler()         # Start 8-hour scraping loop
    yield
    # Shutdown
    stop_scheduler()


app = FastAPI(
    title="JobBot API",
    description="Semi-automated job application engine. SaaS-ready.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router,         prefix="/api/jobs",         tags=["Jobs"])
app.include_router(applications.router, prefix="/api/applications", tags=["Applications"])
app.include_router(profile.router,      prefix="/api/profile",      tags=["Profile"])
app.include_router(sources.router,      prefix="/api/sources",      tags=["Sources"])
app.include_router(apply.router,        prefix="/api/apply",        tags=["Apply"])


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "jobbot-api", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
