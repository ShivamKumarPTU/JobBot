"""
AI Form Filler — uses Claude to answer custom ATS questions.
CRITICAL RULE: Killer questions (visa, salary, notice) ALWAYS use the user's
pre-filled answers. Claude is only used for open-ended questions.
"""
import anthropic
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Maps question keywords → profile field to use
KILLER_OVERRIDES = {
    "visa":          "visa_answer",
    "sponsorship":   "visa_answer",
    "work author":   "visa_answer",
    "notice period": "notice_period",
    "notice":        "notice_period",
    "start date":    "start_date",
    "when can you":  "start_date",
    "available":     "start_date",
    "salary expect": "salary_expectation",
    "compensat":     "salary_expectation",
    "ctc":           "salary_expectation",
    "relocat":       "relocation_answer",
}


def answer_question(question: str, job, profile) -> dict:
    """
    Generate an answer for a single ATS form question.
    Returns: {answer: str, source: "pre_filled" | "ai_generated"}
    """
    q_lower = question.lower()

    # Step 1: Check killer question overrides
    for keyword, profile_field in KILLER_OVERRIDES.items():
        if keyword in q_lower:
            pre_filled = getattr(profile, profile_field, None)
            if pre_filled:
                return {"answer": pre_filled, "source": "pre_filled"}

    # Step 2: Use Claude for open-ended questions
    prompt = f"""Answer this job application question for the candidate below.
Write a concise, specific, professional answer (2-4 sentences max).

CANDIDATE:
Name: {profile.name}
Summary: {profile.summary}
Skills: {profile.skills}

JOB:
Title: {job.title} at {job.company}
Description (excerpt): {(job.description or "")[:500]}

QUESTION: {question}

Answer (plain text, no bullet points, no "Dear Hiring Manager"):"""

    try:
        msg = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}],
        )
        answer = msg.content[0].text.strip()
        return {"answer": answer, "source": "ai_generated"}
    except Exception as e:
        return {"answer": f"[Could not generate answer: {e}]", "source": "error"}


def fill_form_fields(questions: list[str], job, profile) -> list[dict]:
    """
    Answer a list of custom questions for a job application.
    Returns list of {question, answer, source} dicts.
    """
    results = []
    for q in questions:
        result = answer_question(q, job, profile)
        results.append({"question": q, **result})
    return results
