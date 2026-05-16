"""
Resume Parser — parses PDF resume into structured JSON profile data.
Run once: python utils/resume_parser.py --pdf ../resumes/resume.pdf
"""
import fitz  # PyMuPDF
import re
import json
import os


def parse_resume_pdf(filename: str) -> dict:
    """
    Parse a PDF resume. Filename is relative to /resumes/ directory.
    Returns a dict with name, email, phone, skills, summary.
    """
    filepath = os.path.join("resumes", filename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Resume not found: {filepath}")

    doc = fitz.open(filepath)
    full_text = "\n".join(page.get_text() for page in doc)
    doc.close()

    return {
        "name":    _extract_name(full_text),
        "email":   _extract_email(full_text),
        "phone":   _extract_phone(full_text),
        "linkedin":_extract_linkedin(full_text),
        "github":  _extract_github(full_text),
        "skills":  _extract_skills(full_text),
        "summary": _extract_summary(full_text),
        "raw_text": full_text[:5000],
    }


def _extract_email(text: str) -> str | None:
    match = re.search(r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else None


def _extract_phone(text: str) -> str | None:
    match = re.search(r"(\+91[\s\-]?)?[6-9]\d{9}", text)
    return match.group(0) if match else None


def _extract_linkedin(text: str) -> str | None:
    match = re.search(r"linkedin\.com/in/[\w\-]+", text, re.IGNORECASE)
    return f"https://{match.group(0)}" if match else None


def _extract_github(text: str) -> str | None:
    match = re.search(r"github\.com/[\w\-]+", text, re.IGNORECASE)
    return f"https://{match.group(0)}" if match else None


def _extract_name(text: str) -> str | None:
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if lines:
        first = lines[0]
        if len(first.split()) <= 4 and first.replace(" ", "").isalpha():
            return first
    return None


def _extract_skills(text: str) -> list[str]:
    KNOWN_SKILLS = [
        "Python", "JavaScript", "TypeScript", "Go", "Golang", "Rust", "Java", "Kotlin",
        "C++", "C#", "React", "Next.js", "Node.js", "FastAPI", "Django", "Flask",
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite",
        "AWS", "GCP", "Azure", "Docker", "Kubernetes", "Terraform",
        "GraphQL", "REST", "gRPC", "Kafka", "RabbitMQ",
        "Git", "CI/CD", "Linux", "Bash",
        "Machine Learning", "Deep Learning", "PyTorch", "TensorFlow", "scikit-learn",
        "Playwright", "Selenium", "BeautifulSoup",
        "Tailwind", "CSS", "HTML",
    ]
    found = []
    text_lower = text.lower()
    for skill in KNOWN_SKILLS:
        if skill.lower() in text_lower:
            found.append(skill)
    return found


def _extract_summary(text: str) -> str:
    # Try to find a summary/objective section
    patterns = [
        r"(?:summary|objective|profile|about me)[:\s]*([^\n]{50,500})",
        r"(?:^|\n)([A-Z][^.\n]{80,300}\.)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()[:400]
    return ""


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    args = parser.parse_args()

    result = parse_resume_pdf(os.path.basename(args.pdf))
    print(json.dumps(result, indent=2))
