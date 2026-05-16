"""
Cover Letter Generator — personalized 200-word cover letters via Claude.
"""
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def generate_cover_letter(job, profile) -> str:
    prompt = f"""Write a concise, highly personalized cover letter (200-230 words) for:

APPLICANT:
Name: {profile.name}
Summary: {profile.summary}
Skills: {profile.skills}

ROLE: {job.title} at {job.company}
Location: {job.location}
Job Description: {(job.description or "")[:1500]}

Requirements:
- Open with a compelling hook specific to {job.company} (not "I am writing to apply for")
- Reference 2-3 specific details from the job description
- Highlight the 2-3 most relevant skills
- Close with a clear, confident call to action
- Sound human, not AI-generated
- 200-230 words, no subject line, just the body

Output only the cover letter body."""

    try:
        msg = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            system="You are an expert career coach who writes compelling, specific cover letters. No filler phrases. Be specific and human.",
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text.strip()
    except Exception as e:
        return f"[Cover letter generation failed: {e}]"
