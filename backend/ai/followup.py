"""
Follow-up Email Generator — 7-day post-application follow-up email via Claude.
"""
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def generate_followup(app, job, profile) -> str:
    prompt = f"""Write a brief, professional follow-up email (100-120 words) for a job application.

APPLICANT: {profile.name} | {profile.email}
ROLE: {job.title} at {job.company}
APPLIED: {app.applied_at.strftime('%B %d, %Y') if app.applied_at else '7 days ago'}
RECRUITER: {app.recruiter_email or 'Hiring Manager'}

Requirements:
- Subject line: "Following up — {job.title} Application | {profile.name}"
- Reference the specific role and company
- Express continued interest
- Offer to provide any additional information
- Polite, confident tone — not desperate
- 100-120 words max

Output format:
Subject: [subject line]

[email body]"""

    try:
        msg = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text.strip()
    except Exception as e:
        return f"[Follow-up email generation failed: {e}]"
