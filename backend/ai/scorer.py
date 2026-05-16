"""
AI Scorer — scores job relevance against the user profile (0-100).
Uses whichever AI provider is set in AI_PROVIDER env variable.
"""
import json
import re
from ai.provider import chat


def score_job(job, profile) -> dict:
    if not profile or not job.description:
        return {"score": 50, "reasoning": "No description or profile to score against.", "matched_skills": []}

    system = "You are a job relevance scoring AI. Respond ONLY with valid JSON. No markdown, no extra text."

    user = f"""Score how well this job matches the candidate. Return ONLY valid JSON.

CANDIDATE:
Name: {profile.name}
Summary: {profile.summary}
Skills: {profile.skills}

JOB:
Title: {job.title}
Company: {job.company}
Location: {job.location}
Description: {(job.description or "")[:2000]}

Return this exact JSON shape:
{{"score": <integer 0-100>, "reasoning": "<max 2 sentences>", "matched_skills": ["skill1", "skill2"]}}

Scoring guide:
90-100: Near-perfect match | 70-89: Good match | 50-69: Partial | 0-49: Poor"""

    try:
        raw = chat(system=system, user=user, max_tokens=300)
        raw = re.sub(r"```json|```", "", raw).strip()
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"score": 50, "reasoning": "Could not parse AI response.", "matched_skills": []}
    except Exception as e:
        return {"score": 50, "reasoning": f"Scoring failed: {str(e)[:100]}", "matched_skills": []}
