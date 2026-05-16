"""
AI Scorer — uses Claude to score job relevance against the user's profile.
Score 0-100. Returns score + reasoning + matched_skills.
"""
import anthropic
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Killer question patterns — if a question matches these, NEVER use Claude
# Use the user's pre-filled answer from their profile instead.
KILLER_QUESTION_PATTERNS = {
    "visa":        "visa_answer",
    "sponsorship": "visa_answer",
    "work authori":"visa_answer",
    "notice":      "notice_period",
    "start date":  "start_date",
    "available":   "start_date",
    "salary":      "salary_expectation",
    "compensat":   "salary_expectation",
    "relocat":     "relocation_answer",
}


def score_job(job, profile) -> dict:
    """
    Score a job against the user profile.
    Returns: {score: int, reasoning: str, matched_skills: list}
    """
    if not profile or not job.description:
        return {"score": 50, "reasoning": "No description or profile to score against.", "matched_skills": []}

    prompt = f"""You are a job relevance scorer. Score how well this job matches the candidate.

CANDIDATE:
Name: {profile.name}
Summary: {profile.summary}
Skills: {profile.skills}

JOB:
Title: {job.title}
Company: {job.company}
Location: {job.location}
Description: {job.description[:2000]}

Return ONLY valid JSON, no markdown:
{{"score": <integer 0-100>, "reasoning": "<max 2 sentences explaining the score>", "matched_skills": ["skill1", "skill2"]}}

Scoring guide:
- 90-100: Near-perfect match, most skills align, role suits experience level
- 70-89: Good match, core skills align, minor gaps
- 50-69: Partial match, some skills align
- 0-49: Poor match"""

    try:
        msg = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            system="You are a job relevance scoring AI. Respond only with valid JSON. No markdown, no extra text.",
            messages=[{"role": "user", "content": prompt}],
        )
        raw = msg.content[0].text.strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"score": 50, "reasoning": "Could not parse AI response.", "matched_skills": []}
    except Exception as e:
        return {"score": 50, "reasoning": f"Scoring failed: {str(e)[:100]}", "matched_skills": []}
