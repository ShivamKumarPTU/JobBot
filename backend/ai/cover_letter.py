"""
Cover Letter Generator — 200-word personalized cover letters.
Uses whichever AI provider is set in AI_PROVIDER env variable.
"""
from ai.provider import chat


def generate_cover_letter(job, profile) -> str:
    system = "You are an expert career coach who writes compelling, specific cover letters. No filler phrases. Sound human."

    user = f"""Write a concise, highly personalized cover letter (200-230 words) for:

APPLICANT:
Name: {profile.name}
Summary: {profile.summary}
Skills: {profile.skills}

ROLE: {job.title} at {job.company}
Location: {job.location}
Job Description: {(job.description or "")[:1500]}

Requirements:
- Open with a compelling hook specific to {job.company} (NOT "I am writing to apply for")
- Reference 2-3 specific details from the job description
- Highlight the 2-3 most relevant skills
- Close with a confident call to action
- 200-230 words, no subject line, just the body

Output only the cover letter body."""

    try:
        return chat(system=system, user=user, max_tokens=500)
    except Exception as e:
        return f"[Cover letter generation failed: {e}]"
