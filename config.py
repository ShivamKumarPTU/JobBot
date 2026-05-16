# ═══════════════════════════════════════════════════════════════════════════
#  config.py  —  JobBot Master Configuration
#  Covers: Indian job portals + Top company career pages + International
#  Salary filter: 15 LPA+ (India) | $50k+ (Abroad)
# ═══════════════════════════════════════════════════════════════════════════

# ─── YOUR PROFILE ────────────────────────────────────────────────────────────
CANDIDATE = {
    "name":       "Alex Chen",
    "email":      "alex@gmail.com",
    "phone":      "+91-9876543210",
    "linkedin":   "linkedin.com/in/alexchen",
    "github":     "github.com/alexchen",
    "location":   "Bangalore, India",
    "skills":     ["Python", "Machine Learning", "React", "Node.js", "SQL",
                   "AWS", "Docker", "Kubernetes", "FastAPI", "PyTorch"],
    "summary":    "Software engineer with 3 years of ML and full-stack experience.",
    "resume_path":"./resumes/resume_swe.pdf",
    "resume_versions": {
        "swe":       "./resumes/resume_swe.pdf",
        "ml":        "./resumes/resume_ml.pdf",
        "backend":   "./resumes/resume_backend.pdf",
        "frontend":  "./resumes/resume_frontend.pdf",
        "data":      "./resumes/resume_data.pdf",
    }
}

# ─── SALARY FILTER ───────────────────────────────────────────────────────────
SALARY_FILTER = {
    "india_min_lpa":     15,        # Minimum 15 LPA in India
    "abroad_min_usd":    50000,     # Minimum $50k/year abroad
    "currency":          "INR",
}

# ─── NLP SCORING ─────────────────────────────────────────────────────────────
SCORE_THRESHOLD  = 65    # Skip jobs below this score (0–100)
DAILY_APP_LIMIT  = 10    # Max applications per day (ATS safety)
SCRAPE_INTERVAL  = 8     # Hours between scrape runs

# ─── API KEYS (get these from the links in scraper_guide.md) ─────────────────
API_KEYS = {
    # ── Indian Portals ──────────────────────────────────────────────────────
    "naukri":          "YOUR_NAUKRI_API_KEY",        # RapidAPI Naukri endpoint
    "linkedin":        "YOUR_LINKEDIN_ACCESS_TOKEN", # LinkedIn OAuth2 token
    "indeed":          "YOUR_INDEED_PUBLISHER_ID",   # Indeed Publisher API
    "foundit":         "YOUR_FOUNDIT_API_KEY",        # Foundit (ex-Monster India)
    "cutshort":        "YOUR_CUTSHORT_API_KEY",       # cutshort.io API
    "instahyre":       "YOUR_INSTAHYRE_TOKEN",        # Instahyre scraper token
    "wellfound":       "YOUR_WELLFOUND_TOKEN",        # AngelList/Wellfound

    # ── Email Tools ──────────────────────────────────────────────────────────
    "hunter_io":       "YOUR_HUNTER_IO_KEY",          # Email finder
    "rocketreach":     "YOUR_ROCKETREACH_KEY",         # Email finder backup
    "sendgrid":        "YOUR_SENDGRID_KEY",            # Email sending

    # ── AI ───────────────────────────────────────────────────────────────────
    "anthropic":       "YOUR_ANTHROPIC_KEY",           # Claude for scoring/CL

    # ── Notifications ────────────────────────────────────────────────────────
    "discord_webhook": "YOUR_DISCORD_WEBHOOK_URL",
    "slack_webhook":   "YOUR_SLACK_WEBHOOK_URL",
}

# ═══════════════════════════════════════════════════════════════════════════
#  INDIAN JOB PORTALS  (Priority 1)
# ═══════════════════════════════════════════════════════════════════════════
INDIA_PORTALS = [
    {
        "name":       "Naukri.com",
        "enabled":    True,
        "method":     "api+scrape",          # Use RapidAPI unofficial endpoint
        "base_url":   "https://www.naukri.com/jobapi/v3/search",
        "search_url": "https://www.naukri.com/software-developer-jobs?experience=3&salary=15",
        "params":     {"keyword":"software engineer","location":"India","experience":"3-8","salary":"15-50"},
        "scrape_css": {"job_card":".jobTuple","title":".title","company":".companyName","salary":".salary"},
        "priority":   1,
        "notes":      "Largest Indian job portal. Use RapidAPI Naukri endpoint for structured data.",
    },
    {
        "name":       "LinkedIn Jobs",
        "enabled":    True,
        "method":     "api",
        "base_url":   "https://api.linkedin.com/v2/jobSearch",
        "search_url": "https://www.linkedin.com/jobs/search/?keywords=software+engineer&location=India&f_SB2=4",
        "params":     {"keywords":"software engineer","location":"India","f_E":"3,4","f_SB2":"4"},
        "priority":   2,
        "notes":      "f_SB2=4 filters 80k-100k INR/month (≈15LPA). Use OAuth2 token.",
    },
    {
        "name":       "iimjobs.com",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://www.iimjobs.com/j/technology-it-software-jobs?minsal=1500000",
        "scrape_css": {"job_card":".job-container","title":".job-title","company":".company-name","salary":".salary"},
        "priority":   2,
        "notes":      "Premium jobs portal, frequently lists 15LPA+ tech roles. Scrape only.",
    },
    {
        "name":       "Hirist.tech",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://www.hirist.tech/it-jobs?salary=1500000&exp=3",
        "scrape_css": {"job_card":".job-card","title":"h2.title","company":".company","salary":".salary-range"},
        "priority":   2,
        "notes":      "Tech-specific Indian portal. Good quality SWE jobs. Scraped with BeautifulSoup.",
    },
    {
        "name":       "Cutshort.io",
        "enabled":    True,
        "method":     "api",
        "base_url":   "https://cutshort.io/api/v1/public/jobs",
        "params":     {"skills":"Python,React,Node.js","min_salary":1500000,"roles":"software-engineer"},
        "priority":   3,
        "notes":      "Has a public API. Good for startup/product company listings.",
    },
    {
        "name":       "Instahyre",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://www.instahyre.com/search-jobs/?keywords=software+engineer&min_salary=1500000",
        "scrape_css": {"job_card":".job-card","title":".job-title","company":".company-name"},
        "priority":   3,
        "notes":      "AI-powered matching. Good Bangalore/Hyderabad tech jobs.",
    },
    {
        "name":       "Foundit (Monster India)",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://www.foundit.in/srp/results?query=software+engineer&experienceRanges=3~8&salaryRange=1500000~5000000",
        "scrape_css": {"job_card":".card-apply-content","title":".position-title","company":".company-name","salary":".salary"},
        "priority":   3,
        "notes":      "Formerly Monster India. Large database. Scrape with Playwright (JS-heavy).",
    },
    {
        "name":       "Wellfound (AngelList)",
        "enabled":    True,
        "method":     "api",
        "base_url":   "https://api.wellfound.com/graphql",
        "search_url": "https://wellfound.com/jobs?role=software-engineer&locations=IN",
        "priority":   4,
        "notes":      "Best for Indian startup equity + salary listings. GraphQL API available.",
    },
    {
        "name":       "Shine.com",
        "enabled":    False,
        "method":     "scrape",
        "search_url": "https://www.shine.com/job-search/software-engineer-jobs?salMin=1500000",
        "priority":   5,
        "notes":      "Disable by default, overlap with Naukri. Enable if needed.",
    },
    {
        "name":       "TimesJobs",
        "enabled":    False,
        "method":     "scrape",
        "search_url": "https://www.timesjobs.com/candidate/job-search.html?txtKeywords=software+engineer&txtLocation=&cboWorkExp1=3",
        "priority":   6,
        "notes":      "Lower quality but large database. Disable unless needed.",
    },
    {
        "name":       "Internshala",
        "enabled":    False,
        "method":     "scrape",
        "search_url": "https://internshala.com/jobs/software-development",
        "priority":   7,
        "notes":      "Enable only if targeting internships/fresher roles.",
    },
    {
        "name":       "Indeed India",
        "enabled":    True,
        "method":     "api+scrape",
        "search_url": "https://in.indeed.com/jobs?q=software+engineer&l=India&salary=1500000",
        "base_url":   "https://api.indeed.com/ads/apisearch",
        "params":     {"q":"software engineer","l":"India","co":"in","radius":"50","userip":"1.2.3.4","useragent":"Mozilla"},
        "priority":   2,
        "notes":      "Use Indeed Publisher API (free tier: 500 queries/day). Need publisher ID.",
    },
    {
        "name":       "Glassdoor",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://www.glassdoor.co.in/Job/india-software-engineer-jobs-SRCH_IL.0,5_IN115_KO6,23.htm?minSalary=1500000",
        "priority":   3,
        "notes":      "Glassdoor API discontinued. Must scrape. Use Playwright. Good for salary data.",
    },
]

# ═══════════════════════════════════════════════════════════════════════════
#  TOP INDIAN COMPANY CAREER PAGES  (Direct scraping — most reliable)
#  Tier 1: IT Services Giants
#  Tier 2: Indian Product Companies (15LPA+ likely)
#  Tier 3: MNC India Offices
# ═══════════════════════════════════════════════════════════════════════════
INDIA_COMPANY_CAREERS = [

    # ── Tier 1: IT Services ─────────────────────────────────────────────────
    {"name":"TCS",              "url":"https://ibegin.tcs.com/iBegin/jobs/search?jobType=fulltime&keyword=software",    "ats":"custom",    "salary_likely":True,  "tier":1},
    {"name":"Infosys",          "url":"https://career.infosys.com/jobdesc?jobReferenceCode=INFSYS-EXTERNAL-JOBPOSTING", "ats":"custom",    "salary_likely":True,  "tier":1},
    {"name":"Wipro",            "url":"https://careers.wipro.com/careers-home/jobs?keywords=software+engineer",         "ats":"workday",   "salary_likely":True,  "tier":1},
    {"name":"HCL Technologies", "url":"https://www.hcltech.com/careers/job-search?search=software+engineer",           "ats":"custom",    "salary_likely":True,  "tier":1},
    {"name":"Tech Mahindra",    "url":"https://careers.techmahindra.com/search/?q=software+engineer",                  "ats":"taleo",     "salary_likely":True,  "tier":1},
    {"name":"Cognizant",        "url":"https://careers.cognizant.com/global/en/search-results?keywords=software",      "ats":"workday",   "salary_likely":True,  "tier":1},
    {"name":"Accenture India",  "url":"https://www.accenture.com/in-en/careers/jobsearch?jk=software+engineer",        "ats":"workday",   "salary_likely":True,  "tier":1},
    {"name":"IBM India",        "url":"https://www.ibm.com/in-en/employment/newhire/index.html#jobs?q=software",       "ats":"kenexa",    "salary_likely":True,  "tier":1},
    {"name":"Capgemini India",  "url":"https://www.capgemini.com/in-en/careers/job-search/?keyword=software+engineer", "ats":"custom",    "salary_likely":True,  "tier":1},
    {"name":"L&T Technology",   "url":"https://www.ltts.com/careers/job-openings?search=software",                     "ats":"successfactors","salary_likely":True,"tier":1},
    {"name":"Mphasis",          "url":"https://careers.mphasis.com/search/?q=software+engineer&locationsearch=India",  "ats":"taleo",     "salary_likely":True,  "tier":2},
    {"name":"Persistent",       "url":"https://www.persistent.com/careers/current-openings/?keyword=software",         "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"Hexaware",         "url":"https://hexaware.com/careers/?search=software+engineer",                        "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"LTIMindtree",      "url":"https://www.ltimindtree.com/careers/job-search/?keyword=software",              "ats":"workday",   "salary_likely":True,  "tier":2},
    {"name":"Zensar",           "url":"https://www.zensar.com/careers/job-openings?search=software",                   "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"Coforge",          "url":"https://www.coforge.com/careers/job-openings?search=software",                  "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"KPIT Technologies","url":"https://www.kpit.com/careers/job-search/?keyword=software",                     "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"Cyient",           "url":"https://www.cyient.com/careers/job-openings?keyword=software",                  "ats":"custom",    "salary_likely":False, "tier":2},
    {"name":"Birlasoft",        "url":"https://www.birlasoft.com/careers/job-search?keyword=software",                 "ats":"custom",    "salary_likely":False, "tier":2},

    # ── Tier 2: Indian Product/Unicorn Companies ─────────────────────────────
    {"name":"Flipkart",         "url":"https://www.flipkartcareers.com/#!/joblist?keyword=software",                   "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"Razorpay",         "url":"https://razorpay.com/jobs/#open-positions",                                     "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"PhonePe",          "url":"https://www.phonepe.com/en/careers/",                                           "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Paytm",            "url":"https://jobs.lever.co/paytm?team=Engineering",                                  "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"Zomato",           "url":"https://www.zomato.com/careers",                                                "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Swiggy",           "url":"https://careers.swiggy.com/#careers",                                           "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"CRED",             "url":"https://careers.cred.club/",                                                    "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"Dream11",          "url":"https://careers.dream11.com/",                                                  "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"Meesho",           "url":"https://meesho.io/jobs",                                                        "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Groww",            "url":"https://groww.in/careers#open-positions",                                       "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"Zerodha",          "url":"https://zerodha.com/careers/",                                                  "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"Freshworks",       "url":"https://careers.freshworks.com/jobs#!",                                         "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Zoho",             "url":"https://www.zoho.com/careers/job-openings.html?dept=Engineering",               "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"BrowserStack",     "url":"https://www.browserstack.com/careers#open-positions",                           "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Postman",          "url":"https://www.postman.com/company/careers/",                                      "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"ShareChat",        "url":"https://sharechat.com/careers",                                                 "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"Nykaa",            "url":"https://careers.nykaa.com/",                                                    "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"PolicyBazaar",     "url":"https://www.policybazaar.com/careers/",                                         "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"Cars24",           "url":"https://www.cars24.com/careers/",                                               "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Ola",              "url":"https://www.ola.careers/#jobs",                                                 "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Lenskart",         "url":"https://jobs.lever.co/lenskart?team=Engineering",                               "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"InMobi",           "url":"https://www.inmobi.com/company/careers/",                                       "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Chargebee",        "url":"https://www.chargebee.com/jobs/",                                               "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"HasuraHQ",         "url":"https://hasura.io/careers/",                                                    "ats":"lever",     "salary_likely":True,  "tier":2},
    {"name":"Sprinklr",         "url":"https://www.sprinklr.com/careers/?department=Engineering",                      "ats":"greenhouse","salary_likely":True,  "tier":2},
    {"name":"Udaan",            "url":"https://udaan.com/careers.html",                                                "ats":"custom",    "salary_likely":True,  "tier":2},
    {"name":"GreyOrange",       "url":"https://www.greyorange.com/careers/",                                           "ats":"greenhouse","salary_likely":True,  "tier":3},

    # ── Tier 3: MNC India Offices ────────────────────────────────────────────
    {"name":"Google India",     "url":"https://careers.google.com/jobs/results/?location=India&category=SOFTWARE_ENGINEERING", "ats":"google","salary_likely":True,"tier":1},
    {"name":"Microsoft India",  "url":"https://careers.microsoft.com/us/en/search-results?keywords=software&country=India",   "ats":"microsoft","salary_likely":True,"tier":1},
    {"name":"Amazon India",     "url":"https://www.amazon.jobs/en/search?base_query=software+engineer&loc_query=India",       "ats":"amazon","salary_likely":True,"tier":1},
    {"name":"Meta India",       "url":"https://www.metacareers.com/jobs?offices[0]=India",                                    "ats":"meta",  "salary_likely":True,"tier":1},
    {"name":"Apple India",      "url":"https://jobs.apple.com/en-in/search?search=software+engineer&sort=&location=india-IND","ats":"apple","salary_likely":True,"tier":1},
    {"name":"Adobe India",      "url":"https://careers.adobe.com/us/en/search-results?keywords=software&country=India",       "ats":"workday","salary_likely":True,"tier":2},
    {"name":"Salesforce India", "url":"https://careers.salesforce.com/en/jobs/?keyword=software+engineer&location=India",     "ats":"workday","salary_likely":True,"tier":2},
    {"name":"SAP India",        "url":"https://jobs.sap.com/search/?q=software+engineer&locname=India",                      "ats":"successfactors","salary_likely":True,"tier":2},
    {"name":"Oracle India",     "url":"https://eeho.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/jobsearch/requisitions?keyword=software&location=India","ats":"oracle","salary_likely":True,"tier":2},
    {"name":"Cisco India",      "url":"https://jobs.cisco.com/jobs/SearchJobs/software%20engineer?21178=%5B169482%5D&21178_format=6020&listFilterMode=1","ats":"taleo","salary_likely":True,"tier":2},
    {"name":"Intel India",      "url":"https://jobs.intel.com/en/search-jobs/software%20engineer/India/252/2/3163/33.77041/77.12303/50/2",                        "ats":"custom","salary_likely":True,"tier":2},
    {"name":"Qualcomm India",   "url":"https://careers.qualcomm.com/careers/search?query=software+engineer&location=India",   "ats":"workday","salary_likely":True,"tier":2},
    {"name":"Nvidia India",     "url":"https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite?q=software+engineer&locationHierarchy1=2fcb99c455831013ea52fb338f2932d8","ats":"workday","salary_likely":True,"tier":2},
    {"name":"Goldman Sachs India","url":"https://higher.gs.com/roles?q=software+engineer&regions=4",                         "ats":"custom","salary_likely":True,"tier":2},
    {"name":"JPMorgan India",   "url":"https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/requisitions?keyword=software+engineer&location=India","ats":"oracle","salary_likely":True,"tier":2},
    {"name":"Deutsche Bank India","url":"https://careers.db.com/professionals/search-roles/#/india/software",                  "ats":"custom","salary_likely":True,"tier":2},
    {"name":"Barclays India",   "url":"https://search.jobs.barclays/search-jobs/software%20engineer/India/22545/1",           "ats":"custom","salary_likely":True,"tier":2},
    {"name":"VMware India",     "url":"https://careers.vmware.com/main/jobs?keywords=software+engineer&categories=Engineering&locations=India","ats":"workday","salary_likely":True,"tier":2},
    {"name":"PayPal India",     "url":"https://careers.pypl.com/job-search-results/?keyword=software+engineer&location=India","ats":"greenhouse","salary_likely":True,"tier":2},
    {"name":"Uber India",       "url":"https://www.uber.com/us/en/careers/list/?query=software+engineer&location=India",      "ats":"greenhouse","salary_likely":True,"tier":2},
    {"name":"Atlassian India",  "url":"https://www.atlassian.com/company/careers/all-jobs?team=Engineering&location=India",   "ats":"greenhouse","salary_likely":True,"tier":2},
    {"name":"Intuit India",     "url":"https://jobs.intuit.com/search-jobs/software%20engineer/India/884/1",                  "ats":"custom","salary_likely":True,"tier":2},
    {"name":"NetApp India",     "url":"https://careers.netapp.com/job-search-results/?keywords=software+engineer&location=India","ats":"workday","salary_likely":True,"tier":3},
    {"name":"Nutanix India",    "url":"https://jobs.jobvite.com/nutanix/search?q=software+engineer&l=India",                  "ats":"jobvite","salary_likely":True,"tier":3},
    {"name":"Thoughtworks India","url":"https://www.thoughtworks.com/careers/jobs?keyword=software+developer&location=India", "ats":"custom","salary_likely":True,"tier":2},
]

# ═══════════════════════════════════════════════════════════════════════════
#  INTERNATIONAL JOB PORTALS  (Priority 2 — Remote/Abroad roles)
# ═══════════════════════════════════════════════════════════════════════════
INTERNATIONAL_PORTALS = [
    {
        "name":       "LinkedIn Global",
        "enabled":    True,
        "method":     "api",
        "search_url": "https://www.linkedin.com/jobs/search/?keywords=software+engineer&f_WT=2&f_SB2=4",
        "notes":      "f_WT=2 = Remote. f_SB2=4 = 80k-100k USD. Use same LinkedIn token.",
    },
    {
        "name":       "Indeed Global",
        "enabled":    True,
        "method":     "api",
        "base_url":   "https://api.indeed.com/ads/apisearch",
        "params":     {"q":"software engineer","l":"Remote","radius":"0","sort":"date"},
        "notes":      "Publisher API supports remote job search globally.",
    },
    {
        "name":       "Glassdoor Global",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://www.glassdoor.com/Job/remote-software-engineer-jobs-SRCH_IL.0,6_IS11047_KO7,24.htm",
        "notes":      "Scrape only. Good salary transparency for abroad roles.",
    },
    {
        "name":       "We Work Remotely",
        "enabled":    True,
        "method":     "scrape+rss",
        "search_url": "https://weworkremotely.com/categories/remote-programming-jobs",
        "rss_url":    "https://weworkremotely.com/categories/remote-programming-jobs.rss",
        "notes":      "Has RSS feed — easiest to parse. No API key needed.",
    },
    {
        "name":       "Remote.co",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://remote.co/remote-jobs/developer/",
        "notes":      "Curated remote dev jobs. Simple HTML scrape.",
    },
    {
        "name":       "RemoteOK",
        "enabled":    True,
        "method":     "api",
        "base_url":   "https://remoteok.com/api?tags=software-engineer",
        "notes":      "Public JSON API — no auth needed. Best free remote API.",
    },
    {
        "name":       "Turing.com",
        "enabled":    True,
        "method":     "scrape",
        "search_url": "https://turing.com/jobs/software-engineer",
        "notes":      "Remote US-pay jobs for India-based engineers. Good for high salaries.",
    },
    {
        "name":       "Toptal",
        "enabled":    False,
        "method":     "scrape",
        "search_url": "https://www.toptal.com/careers",
        "notes":      "Elite remote network. Requires application. Disable unless applying.",
    },
    {
        "name":       "Wellfound Global",
        "enabled":    True,
        "method":     "api",
        "base_url":   "https://api.wellfound.com/graphql",
        "search_url": "https://wellfound.com/jobs?role=software-engineer&remote=true",
        "notes":      "Strong for funded startups with equity.",
    },
    {
        "name":       "HackerNews Who's Hiring",
        "enabled":    True,
        "method":     "api",
        "base_url":   "https://hacker-news.firebaseio.com/v0/item/{post_id}.json",
        "notes":      "Monthly HN thread. Parse with HN Firebase API. No auth needed. High quality.",
    },
    {
        "name":       "GitHub Jobs (via search)",
        "enabled":    False,
        "method":     "scrape",
        "search_url": "https://github.com/about/careers",
        "notes":      "GitHub deprecated Jobs API. Scrape their direct careers page instead.",
    },
]

# ═══════════════════════════════════════════════════════════════════════════
#  ATS DETECTION — Which Applicant Tracking System each company uses
#  This determines how to scrape and how to auto-fill forms
# ═══════════════════════════════════════════════════════════════════════════
ATS_CONFIGS = {
    "greenhouse": {
        "api_base":    "https://boards-api.greenhouse.io/v1/boards/{company_slug}/jobs",
        "auth":        "none",          # Public API — no auth needed!
        "notes":       "Greenhouse has a free public API. Best ATS to target.",
        "form_fields": {"first_name":"first_name","last_name":"last_name","email":"email","phone":"phone","resume":"resume","linkedin":"linkedin_profile_url"},
    },
    "lever": {
        "api_base":    "https://api.lever.co/v0/postings/{company_slug}?mode=json",
        "auth":        "none",          # Public API — no auth needed!
        "notes":       "Lever also has a public postings API. Very common at startups.",
        "form_fields": {"name":"name","email":"email","phone":"phone","resume":"resume","urls[LinkedIn]":"linkedin"},
    },
    "workday": {
        "api_base":    None,            # No public API
        "auth":        "scrape",
        "notes":       "Must scrape. Heavy JS. Use Playwright. Dynamic URLs per company.",
        "form_fields": {"legal-name--firstName":"fname","legal-name--lastName":"lname","email":"email"},
    },
    "taleo": {
        "api_base":    None,
        "auth":        "scrape",
        "notes":       "Oracle Taleo. Very form-heavy. Use Playwright with waits.",
    },
    "successfactors": {
        "api_base":    None,
        "auth":        "scrape",
        "notes":       "SAP SuccessFactors. Complex. Manual review recommended.",
    },
    "google":    {"api_base": None, "auth":"scrape", "notes":"Google careers uses custom system."},
    "microsoft": {"api_base": None, "auth":"scrape", "notes":"Microsoft careers uses custom React app."},
    "amazon":    {"api_base": None, "auth":"scrape", "notes":"Amazon jobs uses custom system. No API."},
    "meta":      {"api_base": None, "auth":"scrape", "notes":"Meta careers custom system."},
    "custom":    {"api_base": None, "auth":"scrape", "notes":"Company-specific. Inspect manually."},
}

# ─── Job Role Keywords ───────────────────────────────────────────────────────
TARGET_ROLES = [
    "software engineer", "software developer", "backend engineer",
    "frontend engineer", "full stack developer", "ml engineer",
    "machine learning engineer", "data engineer", "platform engineer",
    "sde", "sde-2", "senior software engineer", "software development engineer",
]

EXCLUDE_KEYWORDS = [
    "manager", "director", "vp", "president", "intern", "trainee",
    "non-technical", "sales", "marketing", "hr", "recruiter",
]