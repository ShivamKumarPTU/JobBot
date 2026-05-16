"""
Follow-up Email Generator.
Uses whichever AI provider is set in AI_PROVIDER env variable.
"""
from ai.provider import chat


def generate_followup(app, job, profile) -> str:
    system = "You write brief, professional follow-up emails. Polite and confident, not desperate."

    user = f"""Write a follow-up email (100-120 words) for a job application.

APPLICANT: {profile.name} | {profile.email}
ROLE: {job.title} at {job.company}
APPLIED: {app.applied_at.strftime('%B %d, %Y') if app.applied_at else '7 days ago'}

Requirements:
- Subject line: "Following up — {job.title} Application | {profile.name}"
- Reference the specific role and company
- Express continued interest concisely
- Offer to provide additional information
- 100-120 words max

Output format:
Subject: [subject line]

[email body]"""

    try:
        return chat(system=system, user=user, max_tokens=300)
    except Exception as e:
        return f"[Follow-up generation failed: {e}]"
