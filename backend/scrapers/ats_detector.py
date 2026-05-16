"""
ATS Detector — auto-detect which ATS a URL or page uses.
Used when user adds a custom career page.
"""
import re
import httpx


ATS_FINGERPRINTS = {
    "greenhouse": [
        r"boards\.greenhouse\.io",
        r"greenhouse\.io/embed",
        r"grnh\.se",
    ],
    "lever": [
        r"jobs\.lever\.co",
        r"lever\.co/apply",
        r"cdn\.lever\.co",
    ],
    "workday": [
        r"myworkdayjobs\.com",
        r"workday\.com/[^/]+/jobs",
    ],
    "taleo": [
        r"taleo\.net",
        r"taleocloudg\.com",
    ],
    "successfactors": [
        r"successfactors\.(com|eu|cn)",
        r"sapsf\.com",
    ],
    "icims": [
        r"icims\.com",
        r"careers\.icims\.com",
    ],
    "smartrecruiters": [
        r"smartrecruiters\.com",
        r"careers\.smartrecruiters",
    ],
    "ashby": [
        r"ashbyhq\.com",
        r"jobs\.ashbyhq\.com",
    ],
    "rippling": [
        r"rippling\.com/careers",
    ],
    "google":    [r"careers\.google\.com"],
    "microsoft": [r"careers\.microsoft\.com"],
    "amazon":    [r"amazon\.jobs"],
    "meta":      [r"metacareers\.com"],
}


def detect_ats(url: str) -> str:
    """
    Step 1: Check the URL itself against known patterns.
    Step 2: If no URL match, fetch the page and scan HTML for fingerprints.
    Returns the ATS type string, or "unknown".
    """
    # Step 1: URL pattern match
    for ats_name, patterns in ATS_FINGERPRINTS.items():
        for pattern in patterns:
            if re.search(pattern, url, re.IGNORECASE):
                return ats_name

    # Step 2: Fetch page and scan HTML
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = httpx.get(url, headers=headers, timeout=10, follow_redirects=True)
        html = response.text

        # Check final URL after redirects
        final_url = str(response.url)
        for ats_name, patterns in ATS_FINGERPRINTS.items():
            for pattern in patterns:
                if re.search(pattern, final_url, re.IGNORECASE):
                    return ats_name

        # Scan HTML body
        for ats_name, patterns in ATS_FINGERPRINTS.items():
            for pattern in patterns:
                if re.search(pattern, html, re.IGNORECASE):
                    return ats_name

    except Exception:
        pass  # Network error — return unknown

    return "unknown"


def is_auto_apply_supported(ats_type: str) -> bool:
    """Only Greenhouse and Lever have reliable auto-apply support currently."""
    return ats_type in ("greenhouse", "lever")
