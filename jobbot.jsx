import { useState, useEffect, useCallback } from "react";

/* ═══════════════════════════════════════════════════════
   SEED DATA
═══════════════════════════════════════════════════════ */
const SEED_JOBS = [
  { id:1, title:"Software Engineer Intern", company:"Google", location:"Mountain View, CA", salary:"$8,500/mo", type:"Internship", posted:"2d ago", score:91, applied:false, tags:["Python","Go","Distributed Systems"], description:"Join Google's core infrastructure team. You'll collaborate with senior engineers to design and implement large-scale distributed systems serving billions of users. Strong CS fundamentals, algorithms, and data structures required. Experience with Python or Go preferred. You will work on real production systems from day one and ship meaningful code." },
  { id:2, title:"ML Engineer", company:"OpenAI", location:"San Francisco, CA", salary:"$180k–$240k", type:"Full-time", posted:"3d ago", score:88, applied:false, tags:["PyTorch","Python","LLMs","CUDA"], description:"Build and train large language models at the frontier of AI research. Requires deep expertise in PyTorch, distributed training, and transformer architectures. You'll iterate on model training pipelines, improve alignment techniques, and push the boundaries of what AI systems can do. RLHF experience is a strong plus." },
  { id:3, title:"Data Science Intern", company:"Meta", location:"Menlo Park, CA", salary:"$7,800/mo", type:"Internship", posted:"1d ago", score:74, applied:false, tags:["Python","SQL","ML","Statistics"], description:"Join Meta's data science team to analyze product metrics and user behavior at massive scale. You'll build dashboards, design and analyze A/B tests, and develop predictive models that drive product decisions. Strong Python, SQL, and statistics fundamentals are required." },
  { id:4, title:"Frontend Engineer", company:"Figma", location:"San Francisco, CA", salary:"$140k–$185k", type:"Full-time", posted:"1d ago", score:68, applied:false, tags:["React","TypeScript","WebGL","CSS"], description:"Build Figma's collaborative design platform used by millions of designers worldwide. Deep expertise in React and TypeScript required. Experience with WebGL, Canvas, or performance-critical browser rendering is a strong differentiator. You'll work on core editor features." },
  { id:5, title:"Backend Engineer", company:"Stripe", location:"New York, NY", salary:"$150k–$200k", type:"Full-time", posted:"5d ago", score:58, applied:false, tags:["Ruby","Go","APIs","Payments"], description:"Build Stripe's payment infrastructure powering millions of businesses. Requires experience with distributed systems, API design, and high-reliability engineering. Ruby or Go experience preferred. You'll design systems that process billions of dollars in transactions with extreme reliability." },
  { id:6, title:"Product Manager Intern", company:"Microsoft", location:"Seattle, WA", salary:"$7,200/mo", type:"Internship", posted:"4d ago", score:39, applied:false, tags:["Product","Strategy","Analytics"], description:"Drive product strategy for Microsoft Teams. Work with engineering, design, and marketing teams to define requirements, prioritize features, and ship products to millions of enterprise users. Strong analytical and communication skills essential." },
];

const SEED_APPS = [
  { id:101, title:"Software Engineer Intern", company:"Google", score:91, status:"interview", appliedDate:"May 10", recruiterEmail:"talent@google.com", followUpSent:true, notes:"Phone screen scheduled May 20 with hiring manager" },
  { id:102, title:"ML Research Intern", company:"Anthropic", score:88, status:"applied", appliedDate:"May 12", recruiterEmail:"recruiting@anthropic.com", followUpSent:false, notes:"" },
  { id:103, title:"Data Engineer", company:"Netflix", score:76, status:"rejected", appliedDate:"May 5", recruiterEmail:"", followUpSent:true, notes:"Feedback: need more distributed systems experience" },
  { id:104, title:"SWE Full-time", company:"Apple", score:82, status:"offer", appliedDate:"Apr 28", recruiterEmail:"", followUpSent:false, notes:"Offer: $175k base + RSUs. Deadline May 25." },
];

const DEFAULT_PROFILE = {
  name: "Alex Chen",
  email: "alex.chen@gmail.com",
  phone: "+1 (415) 555-0192",
  linkedin: "linkedin.com/in/alexchen",
  github: "github.com/alexchen",
  skills: "Python, Machine Learning, PyTorch, React, TypeScript, SQL, FastAPI, AWS",
  summary: "CS student with 2 years of ML and full-stack development experience. Passionate about AI/ML systems, scalable backend engineering, and building tools that make developers more productive.",
  dailyLimit: 10,
  scoreThreshold: 70,
};

/* ═══════════════════════════════════════════════════════
   HELPERS & SMALL COMPONENTS
═══════════════════════════════════════════════════════ */
const STATUS_CFG = {
  new:       { label:"New",        color:"#185FA5", bg:"#E6F1FB" },
  applied:   { label:"Applied",    color:"#854F0B", bg:"#FAEEDA" },
  interview: { label:"Interview",  color:"#0F6E56", bg:"#E1F5EE" },
  offer:     { label:"Offer",      color:"#3C3489", bg:"#EEEDFE" },
  rejected:  { label:"Rejected",   color:"#A32D2D", bg:"#FCEBEB" },
};

function Badge({ status }) {
  const c = STATUS_CFG[status] || STATUS_CFG.new;
  return <span style={{ fontSize:11, fontWeight:500, padding:"2px 10px", borderRadius:20, background:c.bg, color:c.color, display:"inline-block", whiteSpace:"nowrap" }}>{c.label}</span>;
}

function ScorePill({ score }) {
  const [color, bg] = score>=80 ? ["#0F6E56","#E1F5EE"] : score>=60 ? ["#854F0B","#FAEEDA"] : ["#A32D2D","#FCEBEB"];
  return <span style={{ fontSize:12, fontWeight:600, padding:"3px 10px", borderRadius:20, background:bg, color, display:"inline-block", minWidth:42, textAlign:"center" }}>{score}</span>;
}

function Spinner() {
  return <span style={{ display:"inline-block", width:14, height:14, border:"2px solid currentColor", borderTopColor:"transparent", borderRadius:"50%", animation:"jobbot-spin 0.7s linear infinite", verticalAlign:"middle" }} />;
}

function Tag({ label }) {
  return <span style={{ fontSize:11, padding:"2px 8px", background:"var(--color-background-secondary)", color:"var(--color-text-secondary)", borderRadius:6, display:"inline-block" }}>{label}</span>;
}

function SectionHeader({ eyebrow, title }) {
  return (
    <div style={{ marginBottom:"1.5rem" }}>
      <div style={{ fontSize:11, color:"var(--color-text-tertiary)", letterSpacing:"0.09em", textTransform:"uppercase", marginBottom:4 }}>{eyebrow}</div>
      <div style={{ fontSize:22, fontWeight:500, color:"var(--color-text-primary)" }}>{title}</div>
    </div>
  );
}

function Card({ children, style={} }) {
  return (
    <div style={{ background:"var(--color-background-primary)", border:"0.5px solid var(--color-border-tertiary)", borderRadius:12, ...style }}>
      {children}
    </div>
  );
}

async function callClaude(prompt, system = "") {
  const res = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model: "claude-sonnet-4-20250514",
      max_tokens: 1000,
      system: system || undefined,
      messages: [{ role:"user", content: prompt }],
    }),
  });
  const data = await res.json();
  if (data.error) throw new Error(data.error.message);
  return data.content?.find(b => b.type === "text")?.text || "";
}

/* ═══════════════════════════════════════════════════════
   MAIN APP
═══════════════════════════════════════════════════════ */
export default function App() {
  const [page, setPage]         = useState("dashboard");
  const [jobs, setJobs]         = useState(SEED_JOBS);
  const [apps, setApps]         = useState(SEED_APPS);
  const [profile, setProfile]   = useState(DEFAULT_PROFILE);
  const [modal, setModal]       = useState(null);  // { type, data }
  const [loading, setLoading]   = useState({});
  const [aiCache, setAiCache]   = useState({});
  const [toast, setToast]       = useState(null);

  useEffect(() => {
    const s = document.createElement("style");
    s.textContent = `@keyframes jobbot-spin { to { transform:rotate(360deg); } } * { box-sizing:border-box; } button,input,textarea,select { font-family:inherit; } input:focus,textarea:focus,select:focus { outline:none; border-color:var(--color-border-primary) !important; } ::-webkit-scrollbar { width:5px; height:5px; } ::-webkit-scrollbar-track { background:transparent; } ::-webkit-scrollbar-thumb { background:var(--color-border-secondary); border-radius:10px; }`;
    document.head.appendChild(s);
    return () => document.head.removeChild(s);
  }, []);

  const showToast = useCallback((msg, type="ok") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  }, []);

  const setLoad = (key, val) => setLoading(p => ({ ...p, [key]: val }));
  const setCache = (key, val) => setAiCache(p => ({ ...p, [key]: val }));

  /* ── AI: score a seed job ── */
  const aiScoreJob = async (jobId) => {
    const job = jobs.find(j => j.id === jobId);
    if (!job) return;
    const key = `score_${jobId}`;
    setLoad(key, true);
    try {
      const raw = await callClaude(
        `You are a job relevance scorer. Given a candidate and job, return ONLY valid JSON.\n\nCandidate summary: ${profile.summary}\nCandidate skills: ${profile.skills}\n\nJob title: ${job.title}\nCompany: ${job.company}\nDescription: ${job.description}\n\nReturn: {"score":<integer 0-100>,"reasoning":"<max 2 sentences explaining the score>","matched_skills":["skill1","skill2"]}`,
        "You are a job relevance scoring AI. Respond only with valid JSON. No markdown, no extra text."
      );
      const parsed = JSON.parse(raw.replace(/```json|```/g,"").trim());
      setJobs(prev => prev.map(j => j.id===jobId ? { ...j, score: parsed.score, tags: parsed.matched_skills||j.tags } : j));
      setCache(key, parsed);
      showToast(`Scored ${job.company}: ${parsed.score}/100`);
    } catch(e) {
      showToast("AI scoring failed — check API key", "err");
    }
    setLoad(key, false);
  };

  /* ── AI: add + score a pasted job ── */
  const aiAddJob = async ({ title, company, description }) => {
    const key = "add_job";
    setLoad(key, true);
    try {
      const raw = await callClaude(
        `Score this job for the candidate.\nCandidate: ${profile.summary}\nSkills: ${profile.skills}\n\nJob: ${title} at ${company}\n${description}\n\nReturn ONLY JSON: {"score":<0-100>,"reasoning":"<2 sentences>","matched_skills":["s1","s2"]}`,
        "You are a job relevance scoring AI. Respond only with valid JSON."
      );
      const parsed = JSON.parse(raw.replace(/```json|```/g,"").trim());
      const newJob = {
        id: Date.now(), title: title||"Untitled Role", company: company||"Unknown",
        location:"—", salary:"—", type:"—", posted:"Just now",
        score: parsed.score, applied:false,
        tags: parsed.matched_skills||[], description,
      };
      setJobs(prev => [newJob, ...prev]);
      setCache(`score_${newJob.id}`, parsed);
      showToast(`Added! Match score: ${parsed.score}/100`);
      return true;
    } catch(e) {
      showToast("Failed to add job", "err");
      return false;
    } finally {
      setLoad(key, false);
    }
  };

  /* ── AI: generate cover letter ── */
  const aiCoverLetter = async (job) => {
    const key = `cl_${job.id}`;
    setLoad(key, true);
    try {
      const text = await callClaude(
        `Write a concise, highly personalized cover letter (200-240 words) for:\n\nApplicant: ${profile.name}\nSummary: ${profile.summary}\nSkills: ${profile.skills}\n\nRole: ${job.title} at ${job.company}\nJob description: ${job.description}\n\nWrite a professional cover letter that:\n- Opens with a compelling hook specific to the company\n- References 2-3 specific details from the job description\n- Highlights the most relevant skills\n- Closes with a clear call to action\n- Feels human, not AI-generated\n\nOutput only the cover letter body, no subject line.`,
        "You are an expert career coach who writes compelling, specific cover letters. No filler phrases. No 'I am writing to apply for'. Make it specific and compelling."
      );
      setCache(key, text);
    } catch(e) {
      showToast("Cover letter generation failed", "err");
    }
    setLoad(key, false);
  };

  /* ── AI: generate follow-up email ── */
  const aiFollowUp = async (app) => {
    const key = `fu_${app.id}`;
    setLoad(key, true);
    try {
      const text = await callClaude(
        `Write a brief, professional recruiter follow-up email (under 120 words) for:\n\nApplicant: ${profile.name}\nApplied for: ${app.title} at ${app.company}\nApplication date: ${app.appliedDate}\nCurrent status: ${app.status}\n\nInclude:\n- Subject line\n- Brief, warm opening\n- Specific mention of the role\n- Clear ask (interview or update)\n- Professional sign-off\n\nFormat: Subject: ...\n\n[body]`,
        "You are an expert career coach. Write concise, effective, human-sounding follow-up emails. No filler. Be direct and professional."
      );
      setCache(key, text);
    } catch(e) {
      showToast("Email generation failed", "err");
    }
    setLoad(key, false);
  };

  /* ── Apply to job ── */
  const applyToJob = (job) => {
    if (apps.some(a => a.title===job.title && a.company===job.company)) {
      showToast("Already applied to this role", "err"); return;
    }
    const newApp = {
      id: Date.now(), title:job.title, company:job.company,
      score:job.score, status:"applied",
      appliedDate: new Date().toLocaleDateString("en-US",{month:"short",day:"numeric"}),
      recruiterEmail:"", followUpSent:false, notes:"",
    };
    setApps(prev => [newApp, ...prev]);
    setJobs(prev => prev.map(j => j.id===job.id ? {...j, applied:true} : j));
    setModal(null);
    showToast(`Applied to ${job.title} at ${job.company}`);
  };

  const updateAppStatus = (id, status) => setApps(prev => prev.map(a => a.id===id ? {...a, status} : a));
  const updateAppNotes  = (id, notes)  => setApps(prev => prev.map(a => a.id===id ? {...a, notes}  : a));

  /* ── Stats ── */
  const stats = {
    applied:    apps.length,
    interviews: apps.filter(a => a.status==="interview").length,
    offers:     apps.filter(a => a.status==="offer").length,
    avgScore:   apps.length ? Math.round(apps.reduce((s,a)=>s+a.score,0)/apps.length) : 0,
    newJobs:    jobs.filter(j => !j.applied && j.score >= profile.scoreThreshold).length,
  };

  const NAV = [
    { id:"dashboard",    icon:"ti-layout-dashboard", label:"Dashboard" },
    { id:"jobs",         icon:"ti-briefcase",         label:"Jobs",         badge: stats.newJobs },
    { id:"applications", icon:"ti-checklist",          label:"Applications", badge: stats.interviews },
    { id:"emails",       icon:"ti-mail",               label:"Emails" },
    { id:"settings",     icon:"ti-settings",           label:"Settings" },
  ];

  return (
    <div style={{ display:"flex", height:"100vh", fontFamily:"var(--font-sans)", background:"var(--color-background-tertiary)", overflow:"hidden" }}>

      {/* ── Sidebar ── */}
      <aside style={{ width:220, background:"var(--color-background-primary)", borderRight:"0.5px solid var(--color-border-tertiary)", display:"flex", flexDirection:"column", flexShrink:0 }}>
        <div style={{ padding:"20px 18px 16px", borderBottom:"0.5px solid var(--color-border-tertiary)" }}>
          <div style={{ display:"flex", alignItems:"center", gap:9 }}>
            <div style={{ width:28, height:28, background:"#185FA5", borderRadius:8, display:"flex", alignItems:"center", justifyContent:"center" }}>
              <i className="ti ti-robot" style={{ color:"#fff", fontSize:15 }} aria-hidden="true" />
            </div>
            <div>
              <div style={{ fontSize:14, fontWeight:500, color:"var(--color-text-primary)" }}>JobBot</div>
              <div style={{ fontSize:10, color:"var(--color-text-tertiary)" }}>AI Job Automation</div>
            </div>
          </div>
        </div>

        <nav style={{ flex:1, padding:"12px 0", overflowY:"auto" }}>
          {NAV.map(n => (
            <button key={n.id} onClick={() => setPage(n.id)} style={{
              display:"flex", alignItems:"center", gap:10, width:"100%", padding:"9px 18px",
              border:"none", borderLeft: page===n.id ? "2px solid #185FA5" : "2px solid transparent",
              background: page===n.id ? "#E6F1FB" : "transparent",
              color: page===n.id ? "#185FA5" : "var(--color-text-secondary)",
              fontSize:13, fontWeight: page===n.id ? 500 : 400, cursor:"pointer", textAlign:"left",
            }}>
              <i className={`ti ${n.icon}`} style={{ fontSize:16 }} aria-hidden="true" />
              <span style={{ flex:1 }}>{n.label}</span>
              {!!n.badge && <span style={{ fontSize:10, fontWeight:600, background:page===n.id?"#185FA5":"var(--color-background-secondary)", color:page===n.id?"#fff":"var(--color-text-secondary)", padding:"1px 7px", borderRadius:20 }}>{n.badge}</span>}
            </button>
          ))}
        </nav>

        <div style={{ padding:"14px 18px", borderTop:"0.5px solid var(--color-border-tertiary)" }}>
          <div style={{ display:"flex", alignItems:"center", gap:10 }}>
            <div style={{ width:32, height:32, borderRadius:"50%", background:"#E6F1FB", display:"flex", alignItems:"center", justifyContent:"center", fontSize:11, fontWeight:600, color:"#185FA5", flexShrink:0 }}>
              {profile.name.split(" ").map(n=>n[0]).join("")}
            </div>
            <div style={{ overflow:"hidden" }}>
              <div style={{ fontSize:12, fontWeight:500, color:"var(--color-text-primary)", whiteSpace:"nowrap", overflow:"hidden", textOverflow:"ellipsis" }}>{profile.name}</div>
              <div style={{ fontSize:10, color:"var(--color-text-tertiary)" }}>Candidate</div>
            </div>
          </div>
        </div>
      </aside>

      {/* ── Main ── */}
      <main style={{ flex:1, overflowY:"auto", position:"relative" }}>
        {page==="dashboard"    && <DashboardPage stats={stats} apps={apps} jobs={jobs} setPage={setPage} />}
        {page==="jobs"         && <JobsPage jobs={jobs} aiCache={aiCache} loading={loading} profile={profile} onScore={aiScoreJob} onAddJob={aiAddJob} onOpenApply={job => setModal({type:"apply",data:job})} />}
        {page==="applications" && <ApplicationsPage apps={apps} aiCache={aiCache} loading={loading} onStatusChange={updateAppStatus} onNotesChange={updateAppNotes} onGenFollowUp={aiFollowUp} />}
        {page==="emails"       && <EmailsPage apps={apps} aiCache={aiCache} loading={loading} onGenFollowUp={aiFollowUp} />}
        {page==="settings"     && <SettingsPage profile={profile} setProfile={setProfile} showToast={showToast} />}
      </main>

      {/* ── Toast ── */}
      {toast && (
        <div style={{
          position:"fixed", bottom:24, right:24, zIndex:900,
          padding:"11px 18px", borderRadius:10, fontSize:13, fontWeight:500,
          background: toast.type==="err" ? "#FCEBEB" : "#EAF3DE",
          color:       toast.type==="err" ? "#A32D2D"  : "#27500A",
          border:`0.5px solid ${toast.type==="err" ? "#F09595" : "#97C459"}`,
          display:"flex", alignItems:"center", gap:8, maxWidth:320,
          boxShadow:"0 4px 16px rgba(0,0,0,0.08)",
        }}>
          <i className={`ti ${toast.type==="err" ? "ti-alert-circle" : "ti-circle-check"}`} style={{ fontSize:16 }} aria-hidden="true" />
          {toast.msg}
        </div>
      )}

      {/* ── Modal ── */}
      {modal && (
        <div onClick={() => setModal(null)} style={{ position:"fixed", inset:0, background:"rgba(0,0,0,0.45)", display:"flex", alignItems:"center", justifyContent:"center", zIndex:800, padding:24 }}>
          <div onClick={e => e.stopPropagation()} style={{ background:"var(--color-background-primary)", borderRadius:14, border:"0.5px solid var(--color-border-tertiary)", width:"100%", maxWidth:620, maxHeight:"85vh", overflow:"auto", padding:28 }}>
            {modal.type==="apply" && (
              <ApplyModal
                job={modal.data} aiCache={aiCache} loading={loading}
                onGenCoverLetter={aiCoverLetter} onApply={applyToJob}
                onClose={() => setModal(null)}
              />
            )}
          </div>
        </div>
      )}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   DASHBOARD
═══════════════════════════════════════════════════════ */
function DashboardPage({ stats, apps, jobs, setPage }) {
  const recent  = apps.slice(0,5);
  const topJobs = [...jobs].filter(j=>!j.applied).sort((a,b)=>b.score-a.score).slice(0,4);

  return (
    <div style={{ padding:"2rem", maxWidth:900 }}>
      <SectionHeader eyebrow="Overview" title="Dashboard" />

      <div style={{ display:"grid", gridTemplateColumns:"repeat(5,1fr)", gap:10, marginBottom:"1.75rem" }}>
        {[
          { label:"Total applied",  val:stats.applied,    icon:"ti-send",          color:"#185FA5", bg:"#E6F1FB" },
          { label:"Interviews",     val:stats.interviews,  icon:"ti-calendar",      color:"#0F6E56", bg:"#E1F5EE" },
          { label:"Offers",         val:stats.offers,      icon:"ti-trophy",        color:"#3C3489", bg:"#EEEDFE" },
          { label:"Avg match",      val:`${stats.avgScore}`, icon:"ti-chart-bar",   color:"#854F0B", bg:"#FAEEDA" },
          { label:"High matches",   val:stats.newJobs,     icon:"ti-sparkles",      color:"#A32D2D", bg:"#FCEBEB" },
        ].map(m => (
          <Card key={m.label} style={{ padding:"14px 16px" }}>
            <div style={{ width:30, height:30, borderRadius:8, background:m.bg, display:"flex", alignItems:"center", justifyContent:"center", marginBottom:10 }}>
              <i className={`ti ${m.icon}`} style={{ fontSize:15, color:m.color }} aria-hidden="true" />
            </div>
            <div style={{ fontSize:24, fontWeight:500, color:"var(--color-text-primary)", lineHeight:1 }}>{m.val}</div>
            <div style={{ fontSize:11, color:"var(--color-text-tertiary)", marginTop:4 }}>{m.label}</div>
          </Card>
        ))}
      </div>

      <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:16 }}>
        <Card style={{ padding:18 }}>
          <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)", marginBottom:14, display:"flex", justifyContent:"space-between", alignItems:"center" }}>
            Recent applications
            <button onClick={() => setPage("applications")} style={{ fontSize:11, color:"var(--color-text-tertiary)", background:"none", border:"none", cursor:"pointer" }}>View all →</button>
          </div>
          {recent.length === 0 && <div style={{ fontSize:12, color:"var(--color-text-tertiary)", padding:"1rem 0" }}>No applications yet</div>}
          {recent.map((a,i) => (
            <div key={a.id} style={{ display:"flex", justifyContent:"space-between", alignItems:"center", padding:"10px 0", borderTop: i===0 ? "none" : "0.5px solid var(--color-border-tertiary)" }}>
              <div>
                <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)" }}>{a.title}</div>
                <div style={{ fontSize:11, color:"var(--color-text-secondary)", marginTop:2 }}>{a.company} · {a.appliedDate}</div>
                {a.notes && <div style={{ fontSize:11, color:"var(--color-text-tertiary)", marginTop:2, fontStyle:"italic" }}>{a.notes.slice(0,50)}{a.notes.length>50?"…":""}</div>}
              </div>
              <Badge status={a.status} />
            </div>
          ))}
        </Card>

        <Card style={{ padding:18 }}>
          <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)", marginBottom:14, display:"flex", justifyContent:"space-between", alignItems:"center" }}>
            Top matching jobs
            <button onClick={() => setPage("jobs")} style={{ fontSize:11, color:"var(--color-text-tertiary)", background:"none", border:"none", cursor:"pointer" }}>Browse all →</button>
          </div>
          {topJobs.map((j,i) => (
            <div key={j.id} style={{ display:"flex", justifyContent:"space-between", alignItems:"center", padding:"10px 0", borderTop: i===0?"none":"0.5px solid var(--color-border-tertiary)" }}>
              <div>
                <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)" }}>{j.title}</div>
                <div style={{ fontSize:11, color:"var(--color-text-secondary)", marginTop:2 }}>{j.company} · {j.location}</div>
              </div>
              <ScorePill score={j.score} />
            </div>
          ))}
        </Card>
      </div>

      <Card style={{ marginTop:16, padding:18 }}>
        <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)", marginBottom:4 }}>Application funnel</div>
        <div style={{ fontSize:12, color:"var(--color-text-secondary)", marginBottom:14 }}>Conversion through stages</div>
        <div style={{ display:"flex", gap:3, height:10, borderRadius:6, overflow:"hidden", marginBottom:12 }}>
          {[
            { pct:100, color:"#B5D4F4" },
            { pct: stats.applied>0 ? Math.round((stats.interviews/Math.max(stats.applied,1))*100) : 30, color:"#5DCAA5" },
            { pct: stats.applied>0 ? Math.round((stats.offers/Math.max(stats.applied,1))*100) : 10, color:"#7F77DD" },
          ].map((bar,i) => (
            <div key={i} style={{ height:"100%", width:`${bar.pct}%`, background:bar.color, borderRadius:3 }} />
          ))}
        </div>
        <div style={{ display:"flex", gap:16 }}>
          {[["Applied",stats.applied,"#B5D4F4"],["Interviews",stats.interviews,"#5DCAA5"],["Offers",stats.offers,"#7F77DD"]].map(([l,v,c]) => (
            <div key={l} style={{ display:"flex", alignItems:"center", gap:6 }}>
              <div style={{ width:10, height:10, borderRadius:3, background:c }} />
              <span style={{ fontSize:12, color:"var(--color-text-secondary)" }}>{l}: <strong style={{ color:"var(--color-text-primary)" }}>{v}</strong></span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   JOBS PAGE
═══════════════════════════════════════════════════════ */
function JobsPage({ jobs, aiCache, loading, profile, onScore, onAddJob, onOpenApply }) {
  const [filter, setFilter]       = useState("all");
  const [showAdd, setShowAdd]     = useState(false);
  const [addTitle, setAddTitle]   = useState("");
  const [addCompany, setAddCompany] = useState("");
  const [addDesc, setAddDesc]     = useState("");

  const handleAdd = async () => {
    const ok = await onAddJob({ title:addTitle, company:addCompany, description:addDesc });
    if (ok) { setAddTitle(""); setAddCompany(""); setAddDesc(""); setShowAdd(false); }
  };

  const filtered = jobs.filter(j => {
    if (filter==="high")      return j.score >= 80;
    if (filter==="medium")    return j.score >= 60 && j.score < 80;
    if (filter==="unapplied") return !j.applied;
    return true;
  });

  return (
    <div style={{ padding:"2rem", maxWidth:860 }}>
      <div style={{ display:"flex", justifyContent:"space-between", alignItems:"flex-end", marginBottom:"1.5rem" }}>
        <SectionHeader eyebrow="Browse" title={`Jobs (${jobs.length})`} />
        <button onClick={() => setShowAdd(v=>!v)} style={{
          display:"flex", alignItems:"center", gap:8, padding:"8px 16px",
          background: showAdd ? "var(--color-background-secondary)" : "#185FA5",
          color: showAdd ? "var(--color-text-primary)" : "#fff",
          border: showAdd ? "0.5px solid var(--color-border-secondary)" : "none",
          borderRadius:8, fontSize:13, fontWeight:500, cursor:"pointer", marginBottom:"1.5rem",
        }}>
          <i className={`ti ${showAdd ? "ti-x" : "ti-plus"}`} aria-hidden="true" /> {showAdd?"Cancel":"Add Job"}
        </button>
      </div>

      {/* Add job panel */}
      {showAdd && (
        <Card style={{ padding:20, marginBottom:"1.5rem" }}>
          <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)", marginBottom:14 }}>
            <i className="ti ti-sparkles" style={{ marginRight:8, color:"#185FA5" }} aria-hidden="true" />Paste a job description — AI will score it instantly
          </div>
          <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:10, marginBottom:10 }}>
            <input value={addTitle}   onChange={e=>setAddTitle(e.target.value)}   placeholder="Job title" style={{ padding:"9px 12px", fontSize:13, border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"var(--color-background-primary)", color:"var(--color-text-primary)", width:"100%" }} />
            <input value={addCompany} onChange={e=>setAddCompany(e.target.value)} placeholder="Company name" style={{ padding:"9px 12px", fontSize:13, border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"var(--color-background-primary)", color:"var(--color-text-primary)", width:"100%" }} />
          </div>
          <textarea value={addDesc} onChange={e=>setAddDesc(e.target.value)} placeholder="Paste full job description here..." rows={6} style={{ width:"100%", padding:"10px 12px", fontSize:13, border:"0.5px solid var(--color-border-secondary)", borderRadius:8, resize:"vertical", background:"var(--color-background-primary)", color:"var(--color-text-primary)", marginBottom:10, lineHeight:1.6 }} />
          <button onClick={handleAdd} disabled={loading.add_job || !addDesc.trim()} style={{
            padding:"9px 20px", background:loading.add_job||!addDesc.trim() ? "var(--color-background-secondary)" : "#1D9E75",
            color: loading.add_job||!addDesc.trim() ? "var(--color-text-tertiary)" : "#fff",
            border:"none", borderRadius:8, fontSize:13, fontWeight:500, cursor: addDesc.trim()&&!loading.add_job?"pointer":"not-allowed",
            display:"flex", alignItems:"center", gap:8,
          }}>
            {loading.add_job ? <><Spinner /> Scoring with AI...</> : <><i className="ti ti-sparkles" aria-hidden="true" /> Score & Add Job</>}
          </button>
        </Card>
      )}

      {/* Filter tabs */}
      <div style={{ display:"flex", gap:6, marginBottom:"1.25rem" }}>
        {[["all","All jobs"],["high","High match 80+"],["medium","Medium 60–79"],["unapplied","Not yet applied"]].map(([v,l]) => (
          <button key={v} onClick={() => setFilter(v)} style={{
            padding:"6px 14px", fontSize:12, fontWeight:500, borderRadius:20, cursor:"pointer",
            border:"0.5px solid var(--color-border-secondary)",
            background: filter===v ? "#185FA5" : "transparent",
            color:       filter===v ? "#fff"    : "var(--color-text-secondary)",
          }}>{l}</button>
        ))}
      </div>

      {/* Job list */}
      <div style={{ display:"flex", flexDirection:"column", gap:10 }}>
        {filtered.length===0 && <div style={{ fontSize:13, color:"var(--color-text-tertiary)", padding:"2rem", textAlign:"center" }}>No jobs match this filter</div>}
        {filtered.map(job => {
          const reasoning = aiCache[`score_${job.id}`]?.reasoning;
          return (
            <Card key={job.id} style={{ padding:"16px 18px" }}>
              <div style={{ display:"flex", gap:14, alignItems:"flex-start" }}>
                <div style={{ flex:1, minWidth:0 }}>
                  <div style={{ display:"flex", alignItems:"center", gap:10, flexWrap:"wrap", marginBottom:4 }}>
                    <div style={{ fontSize:14, fontWeight:500, color:"var(--color-text-primary)" }}>{job.title}</div>
                    {job.applied && <span style={{ fontSize:11, background:"#E1F5EE", color:"#0F6E56", padding:"1px 8px", borderRadius:10, fontWeight:500 }}>Applied ✓</span>}
                    <span style={{ fontSize:11, background:"var(--color-background-secondary)", color:"var(--color-text-tertiary)", padding:"1px 8px", borderRadius:10 }}>{job.type}</span>
                  </div>
                  <div style={{ fontSize:12, color:"var(--color-text-secondary)", marginBottom:10 }}>
                    <strong style={{ color:"var(--color-text-primary)" }}>{job.company}</strong> · {job.location} · {job.salary} · posted {job.posted}
                  </div>
                  <div style={{ display:"flex", gap:5, flexWrap:"wrap", marginBottom:10 }}>
                    {job.tags.map(t => <Tag key={t} label={t} />)}
                  </div>
                  <div style={{ fontSize:12, color:"var(--color-text-tertiary)", lineHeight:1.6 }}>
                    {job.description.slice(0,190)}…
                  </div>
                  {reasoning && (
                    <div style={{ marginTop:10, padding:"8px 12px", background:"#E6F1FB", borderRadius:8, fontSize:12, color:"#185FA5", lineHeight:1.5 }}>
                      <i className="ti ti-sparkles" style={{ marginRight:6 }} aria-hidden="true" />{reasoning}
                    </div>
                  )}
                </div>

                <div style={{ display:"flex", flexDirection:"column", alignItems:"flex-end", gap:10, flexShrink:0 }}>
                  <ScorePill score={job.score} />
                  <button onClick={() => onScore(job.id)} disabled={loading[`score_${job.id}`]} style={{
                    padding:"5px 12px", fontSize:11, border:"0.5px solid var(--color-border-secondary)",
                    borderRadius:6, background:"transparent", color:"var(--color-text-secondary)", cursor:"pointer",
                    display:"flex", alignItems:"center", gap:6, whiteSpace:"nowrap",
                  }}>
                    {loading[`score_${job.id}`] ? <><Spinner /> Scoring</> : <><i className="ti ti-refresh" aria-hidden="true" /> Re-score</>}
                  </button>
                  {!job.applied && (
                    <button onClick={() => onOpenApply(job)} style={{
                      padding:"6px 14px", fontSize:12, fontWeight:500, border:"none",
                      borderRadius:6, background:"#185FA5", color:"#fff", cursor:"pointer", whiteSpace:"nowrap",
                    }}>Apply →</button>
                  )}
                </div>
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   APPLY MODAL (cover letter + apply)
═══════════════════════════════════════════════════════ */
function ApplyModal({ job, aiCache, loading, onGenCoverLetter, onApply, onClose }) {
  const cl = aiCache[`cl_${job.id}`];
  return (
    <div>
      <div style={{ display:"flex", justifyContent:"space-between", alignItems:"flex-start", marginBottom:20 }}>
        <div>
          <div style={{ fontSize:16, fontWeight:500, color:"var(--color-text-primary)" }}>{job.title}</div>
          <div style={{ fontSize:12, color:"var(--color-text-secondary)", marginTop:3 }}>
            {job.company} · {job.location} · Match: <ScorePill score={job.score} />
          </div>
        </div>
        <button onClick={onClose} style={{ background:"none", border:"none", cursor:"pointer", color:"var(--color-text-tertiary)", padding:4 }}>
          <i className="ti ti-x" style={{ fontSize:18 }} aria-hidden="true" />
        </button>
      </div>

      <div style={{ background:"var(--color-background-secondary)", borderRadius:8, padding:"12px 14px", marginBottom:20, fontSize:12, color:"var(--color-text-secondary)", lineHeight:1.6 }}>
        {job.description}
      </div>

      {!cl ? (
        <div style={{ textAlign:"center", padding:"1.5rem 0" }}>
          <div style={{ fontSize:13, color:"var(--color-text-secondary)", marginBottom:20 }}>
            Generate a personalized AI cover letter before applying, or skip and apply directly.
          </div>
          <div style={{ display:"flex", gap:10, justifyContent:"center" }}>
            <button onClick={() => onGenCoverLetter(job)} disabled={loading[`cl_${job.id}`]} style={{
              padding:"10px 22px", background:"#1D9E75", color:"#fff", border:"none",
              borderRadius:8, fontSize:13, fontWeight:500, cursor:"pointer", display:"inline-flex", alignItems:"center", gap:8,
            }}>
              {loading[`cl_${job.id}`] ? <><Spinner /> Generating…</> : <><i className="ti ti-sparkles" aria-hidden="true" /> Generate Cover Letter</>}
            </button>
            <button onClick={() => onApply(job)} style={{
              padding:"10px 22px", background:"transparent", color:"var(--color-text-secondary)",
              border:"0.5px solid var(--color-border-secondary)", borderRadius:8, fontSize:13, cursor:"pointer",
            }}>Skip & Apply</button>
          </div>
        </div>
      ) : (
        <div>
          <div style={{ fontSize:12, color:"var(--color-text-secondary)", marginBottom:8, display:"flex", alignItems:"center", gap:6 }}>
            <i className="ti ti-sparkles" style={{ color:"#1D9E75" }} aria-hidden="true" />
            AI-generated cover letter — review and personalize before sending
          </div>
          <div style={{ background:"var(--color-background-secondary)", borderRadius:8, padding:"16px", fontSize:13, lineHeight:1.85, color:"var(--color-text-primary)", whiteSpace:"pre-wrap", maxHeight:280, overflowY:"auto", marginBottom:16, border:"0.5px solid var(--color-border-tertiary)" }}>
            {cl}
          </div>
          <div style={{ display:"flex", gap:10, flexWrap:"wrap" }}>
            <button onClick={() => onGenCoverLetter(job)} disabled={loading[`cl_${job.id}`]} style={{ padding:"8px 16px", border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"transparent", color:"var(--color-text-secondary)", fontSize:12, cursor:"pointer", display:"flex", alignItems:"center", gap:6 }}>
              {loading[`cl_${job.id}`] ? <><Spinner /> Regenerating…</> : <><i className="ti ti-refresh" aria-hidden="true" /> Regenerate</>}
            </button>
            <button onClick={() => navigator.clipboard?.writeText(cl)} style={{ padding:"8px 16px", border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"transparent", color:"var(--color-text-secondary)", fontSize:12, cursor:"pointer" }}>
              <i className="ti ti-copy" style={{ marginRight:6 }} aria-hidden="true" />Copy
            </button>
            <button onClick={() => onApply(job)} style={{ padding:"8px 22px", background:"#185FA5", color:"#fff", border:"none", borderRadius:8, fontSize:13, fontWeight:500, cursor:"pointer", marginLeft:"auto", display:"flex", alignItems:"center", gap:8 }}>
              <i className="ti ti-send" aria-hidden="true" /> Mark as Applied
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   APPLICATIONS PAGE
═══════════════════════════════════════════════════════ */
function ApplicationsPage({ apps, aiCache, loading, onStatusChange, onNotesChange, onGenFollowUp }) {
  const [expanded, setExpanded] = useState(null);
  const statuses = ["applied","interview","offer","rejected"];

  return (
    <div style={{ padding:"2rem", maxWidth:860 }}>
      <SectionHeader eyebrow="Track" title={`Applications (${apps.length})`} />

      {/* Summary row */}
      <div style={{ display:"grid", gridTemplateColumns:"repeat(4,1fr)", gap:10, marginBottom:"1.5rem" }}>
        {statuses.map(s => {
          const count = apps.filter(a=>a.status===s).length;
          const cfg = STATUS_CFG[s];
          return (
            <div key={s} style={{ background:cfg.bg, borderRadius:10, padding:"12px 14px", border:`0.5px solid ${cfg.bg}` }}>
              <div style={{ fontSize:22, fontWeight:500, color:cfg.color }}>{count}</div>
              <div style={{ fontSize:11, color:cfg.color, opacity:0.8, marginTop:2 }}>{cfg.label}</div>
            </div>
          );
        })}
      </div>

      <div style={{ display:"flex", flexDirection:"column", gap:10 }}>
        {apps.length===0 && <div style={{ fontSize:13, color:"var(--color-text-tertiary)", textAlign:"center", padding:"3rem" }}>No applications yet. Go to Jobs to start applying.</div>}
        {apps.map(app => {
          const isOpen = expanded===app.id;
          const fu = aiCache[`fu_${app.id}`];
          return (
            <Card key={app.id} style={{ overflow:"hidden" }}>
              <div style={{ padding:"14px 18px", display:"flex", alignItems:"center", gap:14 }}>
                <div style={{ flex:1, minWidth:0 }}>
                  <div style={{ fontSize:14, fontWeight:500, color:"var(--color-text-primary)", marginBottom:2 }}>{app.title}</div>
                  <div style={{ fontSize:12, color:"var(--color-text-secondary)" }}>{app.company} · Applied {app.appliedDate}</div>
                </div>
                <ScorePill score={app.score} />
                <select value={app.status} onChange={e => onStatusChange(app.id, e.target.value)} style={{
                  fontSize:12, padding:"6px 10px", border:"0.5px solid var(--color-border-secondary)",
                  borderRadius:6, background:"var(--color-background-primary)", color:"var(--color-text-primary)", cursor:"pointer",
                }}>
                  {statuses.map(s => <option key={s} value={s}>{STATUS_CFG[s].label}</option>)}
                </select>
                <button onClick={() => setExpanded(isOpen ? null : app.id)} style={{
                  background:"none", border:"none", cursor:"pointer", color:"var(--color-text-tertiary)", padding:4,
                }}>
                  <i className={`ti ${isOpen?"ti-chevron-up":"ti-chevron-down"}`} style={{ fontSize:16 }} aria-hidden="true" />
                </button>
              </div>

              {isOpen && (
                <div style={{ borderTop:"0.5px solid var(--color-border-tertiary)", padding:"14px 18px", display:"flex", flexDirection:"column", gap:14 }}>
                  <div>
                    <div style={{ fontSize:11, color:"var(--color-text-tertiary)", marginBottom:6 }}>Notes</div>
                    <textarea
                      value={app.notes}
                      onChange={e => onNotesChange(app.id, e.target.value)}
                      placeholder="Add notes about this application…"
                      rows={2}
                      style={{ width:"100%", padding:"8px 10px", fontSize:12, border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"var(--color-background-secondary)", color:"var(--color-text-primary)", resize:"vertical", lineHeight:1.6 }}
                    />
                  </div>
                  <div>
                    <div style={{ display:"flex", justifyContent:"space-between", alignItems:"center", marginBottom:8 }}>
                      <div style={{ fontSize:11, color:"var(--color-text-tertiary)" }}>Follow-up email</div>
                      <button onClick={() => onGenFollowUp(app)} disabled={loading[`fu_${app.id}`]} style={{
                        padding:"5px 12px", fontSize:11, fontWeight:500, border:"none",
                        borderRadius:6, background:"#185FA5", color:"#fff", cursor:"pointer", display:"flex", alignItems:"center", gap:6,
                      }}>
                        {loading[`fu_${app.id}`] ? <><Spinner /> Generating…</> : <><i className="ti ti-sparkles" aria-hidden="true" /> Generate</>}
                      </button>
                    </div>
                    {fu ? (
                      <div>
                        <div style={{ background:"var(--color-background-secondary)", borderRadius:8, padding:"12px 14px", fontSize:12, lineHeight:1.8, color:"var(--color-text-primary)", whiteSpace:"pre-wrap", maxHeight:180, overflowY:"auto" }}>{fu}</div>
                        <div style={{ display:"flex", gap:8, marginTop:8 }}>
                          <button onClick={() => navigator.clipboard?.writeText(fu)} style={{ padding:"5px 12px", fontSize:11, border:"0.5px solid var(--color-border-secondary)", borderRadius:6, background:"transparent", color:"var(--color-text-secondary)", cursor:"pointer" }}>
                            <i className="ti ti-copy" style={{ marginRight:5 }} aria-hidden="true" />Copy
                          </button>
                          <a href={`mailto:${app.recruiterEmail||""}?subject=${encodeURIComponent("Following up — "+app.title)}&body=${encodeURIComponent(fu)}`} style={{ padding:"5px 12px", fontSize:11, border:"none", borderRadius:6, background:"#1D9E75", color:"#fff", textDecoration:"none", display:"inline-flex", alignItems:"center", gap:5 }}>
                            <i className="ti ti-mail-forward" aria-hidden="true" />Open in Mail
                          </a>
                        </div>
                      </div>
                    ) : (
                      <div style={{ fontSize:12, color:"var(--color-text-tertiary)", padding:"10px 0" }}>Click Generate to create a personalized follow-up email</div>
                    )}
                  </div>
                </div>
              )}
            </Card>
          );
        })}
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   EMAILS PAGE
═══════════════════════════════════════════════════════ */
function EmailsPage({ apps, aiCache, loading, onGenFollowUp }) {
  const [selectedId, setSelectedId] = useState(apps[0]?.id || null);
  const selApp = apps.find(a => a.id===selectedId);
  const fu = selApp ? aiCache[`fu_${selApp.id}`] : null;

  return (
    <div style={{ padding:"2rem", maxWidth:900 }}>
      <SectionHeader eyebrow="Outreach" title="Follow-up Emails" />
      <div style={{ display:"grid", gridTemplateColumns:"250px 1fr", gap:16, height:"calc(100vh - 160px)", maxHeight:640 }}>

        {/* Sidebar list */}
        <Card style={{ overflow:"hidden", display:"flex", flexDirection:"column" }}>
          <div style={{ padding:"12px 14px", borderBottom:"0.5px solid var(--color-border-tertiary)", fontSize:12, fontWeight:500, color:"var(--color-text-secondary)" }}>
            {apps.length} applications
          </div>
          <div style={{ overflowY:"auto", flex:1 }}>
            {apps.map(a => (
              <button key={a.id} onClick={() => setSelectedId(a.id)} style={{
                width:"100%", padding:"12px 14px", background: selectedId===a.id ? "#E6F1FB" : "transparent",
                border:"none", borderBottom:"0.5px solid var(--color-border-tertiary)", cursor:"pointer", textAlign:"left",
              }}>
                <div style={{ fontSize:13, fontWeight:500, color: selectedId===a.id ? "#185FA5" : "var(--color-text-primary)" }}>{a.company}</div>
                <div style={{ fontSize:11, color:"var(--color-text-secondary)", marginTop:2 }}>{a.title}</div>
                <div style={{ marginTop:6, display:"flex", justifyContent:"space-between", alignItems:"center" }}>
                  <Badge status={a.status} />
                  {aiCache[`fu_${a.id}`] && <i className="ti ti-check" style={{ fontSize:12, color:"#1D9E75" }} aria-hidden="true" />}
                </div>
              </button>
            ))}
          </div>
        </Card>

        {/* Composer */}
        <Card style={{ display:"flex", flexDirection:"column", overflow:"hidden" }}>
          {!selApp ? (
            <div style={{ display:"flex", alignItems:"center", justifyContent:"center", flex:1, color:"var(--color-text-tertiary)", fontSize:13 }}>
              Select an application to compose a follow-up
            </div>
          ) : (
            <div style={{ display:"flex", flexDirection:"column", flex:1, overflow:"hidden" }}>
              <div style={{ padding:"16px 20px", borderBottom:"0.5px solid var(--color-border-tertiary)", display:"flex", justifyContent:"space-between", alignItems:"center" }}>
                <div>
                  <div style={{ fontSize:14, fontWeight:500, color:"var(--color-text-primary)" }}>{selApp.title}</div>
                  <div style={{ fontSize:12, color:"var(--color-text-secondary)", marginTop:2 }}>
                    {selApp.company} · Applied {selApp.appliedDate} · <Badge status={selApp.status} />
                  </div>
                </div>
                <button onClick={() => onGenFollowUp(selApp)} disabled={loading[`fu_${selApp.id}`]} style={{
                  padding:"9px 18px", background:"#1D9E75", color:"#fff", border:"none",
                  borderRadius:8, fontSize:13, fontWeight:500, cursor:"pointer", display:"flex", alignItems:"center", gap:8, flexShrink:0,
                }}>
                  {loading[`fu_${selApp.id}`] ? <><Spinner /> Generating…</> : <><i className="ti ti-sparkles" aria-hidden="true" /> Generate Email</>}
                </button>
              </div>

              <div style={{ flex:1, padding:"16px 20px", overflowY:"auto" }}>
                {!fu ? (
                  <div style={{ display:"flex", flexDirection:"column", alignItems:"center", justifyContent:"center", height:"100%", gap:12 }}>
                    <i className="ti ti-mail" style={{ fontSize:36, color:"var(--color-text-tertiary)" }} aria-hidden="true" />
                    <div style={{ fontSize:13, color:"var(--color-text-secondary)" }}>Click "Generate Email" to create a personalized follow-up</div>
                    <div style={{ fontSize:12, color:"var(--color-text-tertiary)", maxWidth:320, textAlign:"center" }}>
                      The email will be tailored to the role, company, and your application timeline
                    </div>
                  </div>
                ) : (
                  <div>
                    <div style={{ background:"var(--color-background-secondary)", borderRadius:10, padding:"18px", fontSize:13, lineHeight:1.9, color:"var(--color-text-primary)", whiteSpace:"pre-wrap", minHeight:200, border:"0.5px solid var(--color-border-tertiary)" }}>
                      {fu}
                    </div>
                    <div style={{ display:"flex", gap:10, marginTop:16, flexWrap:"wrap" }}>
                      <button onClick={() => onGenFollowUp(selApp)} disabled={loading[`fu_${selApp.id}`]} style={{ padding:"8px 16px", border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"transparent", color:"var(--color-text-secondary)", fontSize:12, cursor:"pointer" }}>
                        <i className="ti ti-refresh" style={{ marginRight:6 }} aria-hidden="true" />Regenerate
                      </button>
                      <button onClick={() => navigator.clipboard?.writeText(fu)} style={{ padding:"8px 16px", border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"transparent", color:"var(--color-text-secondary)", fontSize:12, cursor:"pointer" }}>
                        <i className="ti ti-copy" style={{ marginRight:6 }} aria-hidden="true" />Copy
                      </button>
                      <a href={`mailto:${selApp.recruiterEmail||""}?subject=${encodeURIComponent("Following up — "+selApp.title)}&body=${encodeURIComponent(fu)}`}
                        style={{ padding:"8px 18px", background:"#185FA5", color:"#fff", border:"none", borderRadius:8, fontSize:12, fontWeight:500, textDecoration:"none", display:"inline-flex", alignItems:"center", gap:8 }}>
                        <i className="ti ti-mail-forward" aria-hidden="true" />Open in Mail
                      </a>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   SETTINGS PAGE
═══════════════════════════════════════════════════════ */
function SettingsPage({ profile, setProfile, showToast }) {
  const [draft, setDraft] = useState({ ...profile });
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    setProfile({ ...draft });
    setSaved(true);
    showToast("Profile saved — AI will use updated details");
    setTimeout(() => setSaved(false), 2000);
  };

  const Field = ({ label, k, multiline=false, rows=3, hint="" }) => (
    <div style={{ marginBottom:16 }}>
      <div style={{ fontSize:11, color:"var(--color-text-secondary)", fontWeight:500, marginBottom:6 }}>{label}</div>
      {hint && <div style={{ fontSize:11, color:"var(--color-text-tertiary)", marginBottom:6 }}>{hint}</div>}
      {multiline ? (
        <textarea value={draft[k]||""} onChange={e=>setDraft(p=>({...p,[k]:e.target.value}))} rows={rows}
          style={{ width:"100%", padding:"9px 12px", fontSize:13, border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"var(--color-background-primary)", color:"var(--color-text-primary)", resize:"vertical", lineHeight:1.6 }} />
      ) : (
        <input value={draft[k]||""} onChange={e=>setDraft(p=>({...p,[k]:e.target.value}))}
          style={{ width:"100%", padding:"9px 12px", fontSize:13, border:"0.5px solid var(--color-border-secondary)", borderRadius:8, background:"var(--color-background-primary)", color:"var(--color-text-primary)" }} />
      )}
    </div>
  );

  return (
    <div style={{ padding:"2rem", maxWidth:580 }}>
      <SectionHeader eyebrow="Configure" title="Settings" />

      <Card style={{ padding:"20px 22px", marginBottom:16 }}>
        <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)", marginBottom:16 }}>
          <i className="ti ti-user" style={{ marginRight:8, color:"var(--color-text-secondary)" }} aria-hidden="true" />Candidate profile
        </div>
        <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:0 }}>
          <div style={{ paddingRight:12 }}><Field label="Full name" k="name" /></div>
          <div><Field label="Email" k="email" /></div>
        </div>
        <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:0 }}>
          <div style={{ paddingRight:12 }}><Field label="LinkedIn URL" k="linkedin" /></div>
          <div><Field label="GitHub URL" k="github" /></div>
        </div>
        <Field label="Phone" k="phone" />
        <Field label="Skills" k="skills" hint="Comma-separated. Used by AI for job scoring and cover letters." />
        <Field label="Profile summary" k="summary" multiline rows={4} hint="2-3 sentences. This is what the AI uses to match and write about you." />
      </Card>

      <Card style={{ padding:"20px 22px", marginBottom:16 }}>
        <div style={{ fontSize:13, fontWeight:500, color:"var(--color-text-primary)", marginBottom:16 }}>
          <i className="ti ti-adjustments" style={{ marginRight:8, color:"var(--color-text-secondary)" }} aria-hidden="true" />Automation settings
        </div>
        <div style={{ marginBottom:16 }}>
          <div style={{ fontSize:11, color:"var(--color-text-secondary)", fontWeight:500, marginBottom:6 }}>Daily application limit</div>
          <div style={{ display:"flex", alignItems:"center", gap:14 }}>
            <input type="range" min={1} max={20} value={draft.dailyLimit} onChange={e=>setDraft(p=>({...p,dailyLimit:+e.target.value}))} step={1} style={{ flex:1 }} />
            <span style={{ fontSize:14, fontWeight:500, color:"var(--color-text-primary)", minWidth:50 }}>{draft.dailyLimit}/day</span>
          </div>
          <div style={{ fontSize:11, color:"var(--color-text-tertiary)", marginTop:6 }}>Keep under 10 to avoid ATS rate-limit detection</div>
        </div>
        <div>
          <div style={{ fontSize:11, color:"var(--color-text-secondary)", fontWeight:500, marginBottom:6 }}>Minimum score threshold to apply</div>
          <div style={{ display:"flex", alignItems:"center", gap:14 }}>
            <input type="range" min={30} max={95} value={draft.scoreThreshold} onChange={e=>setDraft(p=>({...p,scoreThreshold:+e.target.value}))} step={5} style={{ flex:1 }} />
            <span style={{ fontSize:14, fontWeight:500, color:"var(--color-text-primary)", minWidth:50 }}>{draft.scoreThreshold}+</span>
          </div>
          <div style={{ fontSize:11, color:"var(--color-text-tertiary)", marginTop:6 }}>Jobs below this score are flagged in the jobs list</div>
        </div>
      </Card>

      <div style={{ background:"#FAEEDA", border:"0.5px solid #EF9F27", borderRadius:10, padding:"12px 16px", marginBottom:20, fontSize:12, color:"#633806", lineHeight:1.6 }}>
        <i className="ti ti-alert-triangle" style={{ marginRight:7 }} aria-hidden="true" />
        <strong>Ethics reminder:</strong> This tool auto-fills only information you provide. Never use it to falsify credentials, bypass security measures, or spam recruiters. Review every application before submitting.
      </div>

      <button onClick={handleSave} style={{
        padding:"10px 28px", fontSize:13, fontWeight:500, border:"none",
        borderRadius:8, cursor:"pointer", display:"flex", alignItems:"center", gap:8,
        background: saved ? "#1D9E75" : "#185FA5", color:"#fff",
      }}>
        {saved ? <><i className="ti ti-check" aria-hidden="true" /> Saved!</> : "Save settings"}
      </button>
    </div>
  );
}