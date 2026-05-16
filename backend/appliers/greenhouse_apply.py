"""
Greenhouse Form Filler — fills standard Greenhouse application forms.
Greenhouse forms are predictable: name, email, phone, LinkedIn, GitHub,
resume upload, cover letter, then custom questions at the end.
"""
from appliers.base_applier import BaseApplier
from ai.form_filler import fill_form_fields
from ai.cover_letter import generate_cover_letter
import os
import re


def run(job, profile, state_callback=None) -> tuple[bool, list]:
    """
    Fill and submit a Greenhouse job application.
    Returns (success: bool, ai_answers: list)
    """
    applier = BaseApplier(job, profile, state_callback)
    ai_answers = []

    try:
        applier.launch()
        applier.navigate(job.apply_url)
        applier.cb(2, "📋 Loading Greenhouse application form...")

        page = applier.page

        # ── Standard fields ────────────────────────────────────────────────
        applier.cb(3, "✍️ Filling personal information...")

        _try_fill(page, ['input[name="name"]', 'input[id*="name"]'], profile.name)
        _try_fill(page, ['input[type="email"]', 'input[name*="email"]'], profile.email)
        _try_fill(page, ['input[type="tel"]', 'input[name*="phone"]'], profile.phone or "")
        _try_fill(page, ['input[name*="linkedin"]', 'input[id*="linkedin"]'], profile.linkedin or "")
        _try_fill(page, ['input[name*="github"]', 'input[id*="github"]'], profile.github or "")
        _try_fill(page, ['input[name*="website"]', 'input[id*="website"]'], profile.github or "")

        # ── Resume upload ──────────────────────────────────────────────────
        applier.cb(4, "📎 Uploading resume...")
        resume_path = os.path.join("resumes", profile.default_resume or "resume.pdf")
        if os.path.exists(resume_path):
            try:
                page.set_input_files('input[type="file"]', resume_path)
            except Exception:
                applier.cb(4, "⚠️ Resume upload selector not found — attach manually")

        # ── Cover letter ───────────────────────────────────────────────────
        applier.cb(5, "📝 Generating cover letter...")
        cover = generate_cover_letter(job, profile)
        _try_fill(page, ['textarea[name*="cover"]', 'textarea[id*="cover"]', 'div[data-placeholder*="cover"]'], cover)

        # ── Custom questions ───────────────────────────────────────────────
        applier.cb(6, "🤖 Answering custom questions...")
        custom_qs = _find_custom_questions(page)
        if custom_qs:
            answers = fill_form_fields([q["text"] for q in custom_qs], job, profile)
            ai_answers = answers
            for i, qa in enumerate(answers):
                try:
                    q_el = custom_qs[i]
                    if q_el.get("input"):
                        q_el["input"].fill(qa["answer"])
                except Exception:
                    pass

        # ── Pause for human review ─────────────────────────────────────────
        submitted = applier.pause_for_review()
        success = submitted and applier.detect_success()

        return success, ai_answers

    except Exception as e:
        applier.cb(0, f"❌ Error: {str(e)}")
        return False, []
    finally:
        applier.close()


def _try_fill(page, selectors: list, value: str):
    """Try multiple selectors until one works."""
    if not value:
        return
    for sel in selectors:
        try:
            el = page.query_selector(sel)
            if el and el.is_visible():
                el.click()
                el.fill("")
                el.type(value, delay=40)
                return
        except Exception:
            continue


def _find_custom_questions(page) -> list:
    """Find custom question textareas/inputs in the Greenhouse form."""
    questions = []
    try:
        # Greenhouse custom questions are inside .custom-question divs
        q_containers = page.query_selector_all(".custom-question, .field")
        for container in q_containers:
            label_el = container.query_selector("label")
            input_el = container.query_selector("textarea, input[type='text']")
            if label_el and input_el:
                label_text = label_el.inner_text().strip()
                # Skip standard fields
                if not any(s in label_text.lower() for s in
                           ["name", "email", "phone", "resume", "cover", "linkedin", "github"]):
                    questions.append({"text": label_text, "input": input_el})
    except Exception:
        pass
    return questions
