"""
Notifier — send Discord and (optionally) Slack notifications.
"""
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_URL = os.getenv("DISCORD_WEBHOOK_URL")
SLACK_URL   = os.getenv("SLACK_WEBHOOK_URL")


def send_discord(message: str, embed: dict | None = None):
    if not DISCORD_URL:
        return
    payload = {"content": message}
    if embed:
        payload["embeds"] = [embed]
    try:
        httpx.post(DISCORD_URL, json=payload, timeout=5)
    except Exception:
        pass


def notify_new_jobs(source_name: str, count: int, top_jobs: list):
    """Send a rich Discord embed when new high-score jobs are found."""
    if not DISCORD_URL or count == 0:
        return

    job_lines = ""
    for job in top_jobs[:3]:
        score = job.get("score", "?")
        title = job.get("title", "")
        company = job.get("company", "")
        job_lines += f"• [{score}] **{title}** @ {company}\n"

    embed = {
        "title": f"🤖 JobBot — {count} New Jobs from {source_name}",
        "color": 0x185FA5,
        "description": job_lines or "Check your dashboard.",
        "footer": {"text": "JobBot • Open dashboard to apply"},
    }
    send_discord("", embed=embed)


def notify_applied(job_title: str, company: str, method: str):
    """Notify when an application is submitted."""
    emoji = "✅" if method == "auto" else "📋"
    send_discord(f"{emoji} **Applied** to **{job_title}** at **{company}** ({method})")


def notify_bot_error(message: str):
    send_discord(f"⚠️ **JobBot Error:** {message}")
