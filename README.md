# 🤖 JobBot — AI-Powered Semi-Automated Job Applier

> **I vibe coded this entire thing with AI.** No cap. Every scraper, every router, every form filler — all of it generated in one session. It actually works though. 🚀

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![Playwright](https://img.shields.io/badge/Playwright-1.40-2EAD33?style=flat&logo=playwright&logoColor=white)](https://playwright.dev)
[![Claude AI](https://img.shields.io/badge/Claude-3.5%20Sonnet-D97706?style=flat)](https://anthropic.com)

---

## What This Does

JobBot is a **personal semi-automated job application engine**. It:

- 🔍 **Scrapes jobs** from 20+ Indian & global portals every 8 hours
- 🧠 **Scores every job** against your profile using Claude AI (0–100)
- 🤖 **Auto-fills applications** on Greenhouse & Lever ATS (bot types, you click Submit)
- ⚠️ **Flags unsupported sites** with "Auto Apply Not Supported" + manual open button
- 📝 **Generates cover letters** personalized to each job
- 📧 **Drafts follow-up emails** 7 days after applying
- 🔔 **Pings Discord** when high-match jobs land

**The philosophy:** Bot handles 90% of the work. You spend 2 minutes reviewing, then click Submit. Human stays in the loop. No account bans.

---

## Architecture

```
React UI (Vite :5173)
    │
    ▼  /api proxy
FastAPI (:8000)
    ├── APScheduler → Scrapers (every 8h)
    │       ├── Greenhouse API  ✅ (20 companies)
    │       ├── Lever API       ✅ (22 companies)
    │       ├── RemoteOK API    ✅
    │       ├── RSS Feeds       ✅ (We Work Remotely, HN)
    │       ├── Playwright      👻 (Naukri, LinkedIn, Glassdoor...)
    │       └── BeautifulSoup   🍜 (iimjobs, hirist.tech...)
    │
    ├── Claude AI → Score + Form Fill + Cover Letter
    └── Playwright (HEADED) → Fill Form → PAUSE → You Submit
    │
SQLite (zero setup, local)
```

---

## Two-Tier Apply System

| Tier | Sources | What Happens |
|---|---|---|
| ✅ **Auto-Apply** | Greenhouse, Lever | Bot fills form visibly → pauses → you review → you click Submit |
| ⚠️ **Manual Only** | Naukri, LinkedIn, Glassdoor, iimjobs... | JobBot still scores & tracks it → you click "Open Application →" |

---

## Source Coverage

### Auto-Apply Supported (Greenhouse API)
PhonePe · Zomato · Swiggy · Meesho · BrowserStack · Postman · ShareChat · Atlassian · Nutanix · Chargebee · Sprinklr · Nykaa · Hasura · Lenskart · Uber · PayPal + more

### Auto-Apply Supported (Lever API)
Flipkart · Razorpay · CRED · Dream11 · Groww · Zerodha · Freshworks · Stripe · Notion · Linear · Vercel · Supabase + more

### Fetch Only (Discovery + Manual Apply)
Naukri · LinkedIn · Glassdoor · iimjobs · Hirist.tech · Cutshort · Wellfound · Instahyre · RemoteOK · We Work Remotely · HackerNews

### Custom Sources
Add any company career page URL → JobBot auto-detects if it's Greenhouse/Lever → enables auto-apply automatically.

---

## Tech Stack

| Layer | Tech |
|---|---|
| **Backend** | Python 3.11, FastAPI, SQLModel, SQLite |
| **AI** | Anthropic Claude 3.5 Sonnet |
| **Browser Automation** | Playwright (headed for apply, headless for scraping) |
| **Scraping** | BeautifulSoup4, HTTPX, Feedparser |
| **Scheduler** | APScheduler (8h interval) |
| **Frontend** | React 18, Vite, Vanilla CSS |
| **Notifications** | Discord Webhooks |

---

## Quick Start

### 1. Clone
```bash
git clone https://github.com/ShivamKumarPTU/JobBot.git
cd JobBot
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
playwright install chromium

# Copy env and fill in your API keys
copy .env.example .env
```

Edit `backend/.env`:
```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...   # optional
```

### 3. Add Your Resume
```bash
# Drop your PDF here:
resumes/resume_swe.pdf

# Parse it into your profile (run once):
cd backend
python utils/resume_parser.py --pdf ../resumes/resume_swe.pdf
```

### 4. Start Backend
```bash
cd backend
python main.py
# API running at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### 5. Start Frontend
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

---

## Project Structure

```
JobBot/
├── backend/
│   ├── main.py                  ← FastAPI entry point
│   ├── database.py              ← SQLite models (SaaS-ready with user_id)
│   ├── requirements.txt
│   ├── routers/
│   │   ├── jobs.py              ← GET/filter/scrape jobs
│   │   ├── applications.py     ← Application pipeline
│   │   ├── profile.py          ← Your profile + killer questions
│   │   ├── sources.py          ← Add/manage job sources
│   │   └── apply.py            ← Launch bot + WebSocket status
│   ├── scrapers/
│   │   ├── greenhouse.py       ← ✅ Public API, 20 companies
│   │   ├── lever.py            ← ✅ Public API, 22 companies
│   │   ├── remoteok.py         ← RemoteOK + HackerNews
│   │   ├── rss_feeds.py        ← RSS feeds
│   │   ├── playwright_scraper.py ← Naukri, LinkedIn, Glassdoor
│   │   ├── bs4_scraper.py      ← iimjobs, hirist.tech
│   │   ├── custom_scraper.py   ← User-added career pages
│   │   ├── ats_detector.py     ← Detects 10 ATS platforms
│   │   └── scheduler.py        ← Orchestrates all scrapers
│   ├── appliers/
│   │   ├── base_applier.py     ← Headed browser + pause-for-review
│   │   ├── greenhouse_apply.py ← Greenhouse form filler
│   │   └── lever_apply.py      ← Lever form filler
│   ├── ai/
│   │   ├── scorer.py           ← 0-100 job scoring
│   │   ├── form_filler.py      ← Killer question overrides + Claude
│   │   ├── cover_letter.py     ← 200-word personalized letters
│   │   └── followup.py         ← 7-day follow-up emails
│   └── utils/
│       ├── resume_parser.py    ← PDF → JSON profile
│       └── notifier.py         ← Discord notifications
├── frontend/
│   └── src/
│       ├── App.jsx             ← Full UI (4 tabs)
│       └── api.js              ← All API calls
├── resumes/                    ← Put your PDFs here
├── data/                       ← SQLite DB lives here
└── README.md
```

---

## Key Design Decisions

### ✅ Human Always Clicks Submit
The bot fills everything, then stops. You review the form in the visible browser window. You click Submit. This is the key difference from spammy auto-appliers that get accounts banned.

### ✅ Killer Questions Use Pre-filled Text
Questions about visa status, salary, notice period, relocation → bot uses **your exact pre-approved answer**, never lets Claude answer these. Claude hallucinates on these. Your pre-fills don't.

### ✅ Official APIs Over Scraping Where Possible
Greenhouse and Lever have free public APIs → zero bot detection, zero CSS selector maintenance, zero CAPTCHAs.

### ✅ SaaS-Ready Architecture
Every DB table has `user_id = Field(default="local")`. When converting to multi-tenant SaaS: swap `USER_ID = "local"` for an Auth0/Clerk UUID. One line change. SQLite → PostgreSQL is also one line.

---

## Monetization Path (When Ready)
1. **Month 1-3:** Use it yourself, perfect it
2. **Month 3-6:** Sell to 2-3 staffing agencies at $500/month each (zero infra change)
3. **Month 6+:** Wrap Stripe + Clerk + PostgreSQL + Railway → SaaS launch

---

## Disclaimer

This tool is for personal use. Respect each job platform's Terms of Service. Don't spam applications — apply only to jobs you actually want. The "human-in-the-loop" design exists for a reason.

---

## Built With

Vibe coding is real. This entire codebase — scrapers, AI engine, form fillers, API, UI — was architected and generated with AI assistance in a single session.

**Does it work?** Yes.  
**Did I write every line manually?** No.  
**Am I ashamed?** Absolutely not.

> *"The best code is code that works. The second best is code you didn't have to write."*

---

Made with ❤️, caffeine, and Claude AI by [@ShivamKumarPTU](https://github.com/ShivamKumarPTU)
