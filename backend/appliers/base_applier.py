"""
Base Applier — shared Playwright logic for all ATS form fillers.
Handles: browser launch, pause-for-review, success detection.
"""
from playwright.sync_api import sync_playwright, Page, Browser
import time
import os


class BaseApplier:
    def __init__(self, job, profile, state_callback=None):
        self.job = job
        self.profile = profile
        self.cb = state_callback or (lambda step, msg: None)
        self.browser: Browser = None
        self.page: Page = None

    def launch(self):
        """Launch Chromium in HEADED mode so user can see + review."""
        self.cb(1, "🚀 Opening browser...")
        self._playwright = sync_playwright().start()
        self.browser = self._playwright.chromium.launch(
            headless=False,              # ALWAYS headed — user must see the bot
            slow_mo=500,                 # Slow so it looks human
            args=["--start-maximized"],
        )
        context = self.browser.new_context(
            viewport={"width": 1440, "height": 900},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
        )
        self.page = context.new_page()

    def navigate(self, url: str):
        self.cb(2, f"🌐 Navigating to application page...")
        self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
        time.sleep(1)

    def fill_text(self, selector: str, value: str, label: str = ""):
        """Type into a field with human-like delay."""
        try:
            el = self.page.wait_for_selector(selector, timeout=5000)
            el.click()
            el.fill("")
            el.type(value, delay=50)
            self.cb(3, f"✍️ Filled: {label or selector}")
        except Exception as e:
            self.cb(3, f"⚠️ Could not fill {label}: {e}")

    def select_option(self, selector: str, value: str, label: str = ""):
        try:
            self.page.select_option(selector, value=value)
            self.cb(3, f"📋 Selected: {label}")
        except Exception:
            pass

    def upload_file(self, selector: str, filepath: str):
        """Upload resume PDF."""
        try:
            self.cb(4, "📎 Uploading resume...")
            el = self.page.wait_for_selector(selector, timeout=5000)
            el.set_input_files(filepath)
        except Exception as e:
            self.cb(4, f"⚠️ Resume upload failed: {e}")

    def pause_for_review(self):
        """
        CRITICAL: Pause and wait for user to review the form.
        The user must manually click Submit in the browser.
        Bot waits up to 10 minutes.
        """
        self.cb(7, "⏸️ Bot paused. REVIEW the browser window, then click SUBMIT manually.")
        print("\n" + "="*60)
        print("⏸️  JOBBOT PAUSED FOR HUMAN REVIEW")
        print("1. Review all filled fields in the browser")
        print("2. Make any corrections you want")
        print("3. Click SUBMIT in the browser")
        print("The bot will detect submission automatically.")
        print("="*60 + "\n")

        # Wait for URL to change (indicates form submission)
        start_url = self.page.url
        for _ in range(600):   # 10 minutes max
            time.sleep(1)
            if self.page.url != start_url:
                return True    # URL changed → form submitted
        return False  # Timed out

    def detect_success(self) -> bool:
        """Check if submission was successful."""
        success_texts = [
            "application submitted", "thank you for applying",
            "application received", "we've received your application",
            "your application has been submitted",
        ]
        try:
            content = self.page.content().lower()
            return any(t in content for t in success_texts)
        except Exception:
            return False

    def close(self):
        try:
            if self.browser:
                self.browser.close()
            if self._playwright:
                self._playwright.stop()
        except Exception:
            pass
