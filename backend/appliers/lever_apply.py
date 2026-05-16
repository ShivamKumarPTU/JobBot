"""
Lever Form Filler — fills standard Lever application forms.
Lever forms: name, email, phone, org (company), resume, cover letter, custom questions.
"""
from appliers.base_applier import BaseApplier
from ai.form_filler import fill_form_fields
from ai.cover_letter import generate_cover_letter
import os


def run(job, profile, state_callback=None) -> tuple[bool, list]:
    applier = BaseApplier(job, profile, state_callback)
    ai_answers = []

    try:
        applier.launch()
        applier.navigate(job.apply_url)
        applier.cb(2, "📋 Loading Lever application form...")

        page = applier.page

        # ── Standard Lever fields ──────────────────────────────────────────
        applier.cb(3, "✍️ Filling personal details...")

        _try_fill(page, ['input[name="name"]', '#name'], profile.name or "")
        _try_fill(page, ['input[name="email"]', '#email', 'input[type="email"]'], profile.email or "")
        _try_fill(page, ['input[name="phone"]', '#phone', 'input[type="tel"]'], profile.phone or "")
        _try_fill(page, ['input[name="org"]', '#org', 'input[placeholder*="company"]'], "")  # current org — leave blank or add to profile
        _try_fill(page, ['input[name="urls[LinkedIn]"]', 'input[placeholder*="LinkedIn"]'], profile.linkedin or "")
        _try_fill(page, ['input[name="urls[GitHub]"]', 'input[placeholder*="GitHub"]'], profile.github or "")

        # ── Resume ─────────────────────────────────────────────────────────
        applier.cb(4, "📎 Uploading resume...")
        resume_path = os.path.join("resumes", profile.default_resume or "resume.pdf")
        if os.path.exists(resume_path):
            try:
                page.set_input_files('input[type="file"]', resume_path)
            except Exception:
                applier.cb(4, "⚠️ Could not auto-upload resume — do it manually")

        # ── Cover letter ───────────────────────────────────────────────────
        applier.cb(5, "📝 Generating and filling cover letter...")
        cover = generate_cover_letter(job, profile)
        _try_fill(page, [
            'textarea[name="comments"]',
            'textarea[placeholder*="cover"]',
            '#comments',
        ], cover)

        # ── Custom questions ───────────────────────────────────────────────
        applier.cb(6, "🤖 Answering custom questions...")
        custom_qs = _find_lever_questions(page)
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

        submitted = applier.pause_for_review()
        success = submitted and applier.detect_success()
        return success, ai_answers

    except Exception as e:
        applier.cb(0, f"❌ Error: {str(e)}")
        return False, []
    finally:
        applier.close()


def _try_fill(page, selectors: list, value: str):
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


def _find_lever_questions(page) -> list:
    questions = []
    try:
        # Lever custom questions inside .application-question
        q_containers = page.query_selector_all(".application-question, .section-wrapper")
        for container in q_containers:
            label_el = container.query_selector("label, .question-basic-label")
            input_el = container.query_selector("textarea, input[type='text']")
            if label_el and input_el:
                label_text = label_el.inner_text().strip()
                if not any(s in label_text.lower() for s in
                           ["name", "email", "phone", "resume", "cover", "linkedin", "github", "company"]):
                    questions.append({"text": label_text, "input": input_el})
    except Exception:
        pass
    return questions
