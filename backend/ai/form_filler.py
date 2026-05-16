"""
AI Form Filler — answers custom ATS questions.
Uses whichever AI provider is set in AI_PROVIDER env variable.

CRITICAL RULE: Killer questions (visa, salary, notice) ALWAYS use pre-filled
profile answers. AI is only called for open-ended questions.
"""
from ai.provider import chat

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
    q_lower = question.lower()

    # Step 1: Killer question override — never let AI answer these
    for keyword, profile_field in KILLER_OVERRIDES.items():
        if keyword in q_lower:
            pre_filled = getattr(profile, profile_field, None)
            if pre_filled:
                return {"answer": pre_filled, "source": "pre_filled"}

    # Step 2: Use configured AI for open-ended questions
    system = "You are an expert job application assistant. Write concise, professional answers."
    user = f"""Answer this job application question for the candidate.
2-4 sentences max. Specific and professional. No filler phrases.

CANDIDATE:
Name: {profile.name}
Summary: {profile.summary}
Skills: {profile.skills}

JOB: {job.title} at {job.company}
Description excerpt: {(job.description or "")[:400]}

QUESTION: {question}

Answer (plain text only):"""

    try:
        answer = chat(system=system, user=user, max_tokens=200)
        return {"answer": answer, "source": "ai_generated"}
    except Exception as e:
        return {"answer": f"[Could not generate answer: {e}]", "source": "error"}


def fill_form_fields(questions: list, job, profile) -> list:
    return [{"question": q, **answer_question(q, job, profile)} for q in questions]
