import { useState, useEffect, useCallback } from "react";
import { jobsApi, appsApi, profileApi, sourcesApi, applyApi, connectBotStatus } from "./api.js";

/* ── Design tokens (match existing jobbot.jsx palette) ── */
const STATUS_CFG = {
  saved:           { label:"Saved",           color:"#185FA5", bg:"#E6F1FB" },
  bot_running:     { label:"Bot Running",     color:"#854F0B", bg:"#FAEEDA" },
  awaiting_review: { label:"Review Now",      color:"#3C3489", bg:"#EEEDFE" },
  applied:         { label:"Applied",         color:"#0F6E56", bg:"#E1F5EE" },
  manual_pending:  { label:"Manual Pending",  color:"#854F0B", bg:"#FAEEDA" },
  interview:       { label:"Interview",       color:"#0F6E56", bg:"#E1F5EE" },
  offer:           { label:"Offer 🎉",        color:"#3C3489", bg:"#EEEDFE" },
  rejected:        { label:"Rejected",        color:"#A32D2D", bg:"#FCEBEB" },
};

/* ── Small reusable components ── */
function Badge({ status }) {
  const c = STATUS_CFG[status] || STATUS_CFG.saved;
  return <span style={{ fontSize:11, fontWeight:500, padding:"2px 10px", borderRadius:20, background:c.bg, color:c.color, display:"inline-block", whiteSpace:"nowrap" }}>{c.label}</span>;
}
function ScorePill({ score }) {
  const [color,bg] = score>=80 ? ["#0F6E56","#E1F5EE"] : score>=60 ? ["#854F0B","#FAEEDA"] : ["#A32D2D","#FCEBEB"];
  return <span style={{ fontSize:12, fontWeight:600, padding:"3px 10px", borderRadius:20, background:bg, color, display:"inline-block", minWidth:42, textAlign:"center" }}>{score ?? "—"}</span>;
}
function Spinner() {
  return <span style={{ display:"inline-block", width:14, height:14, border:"2px solid currentColor", borderTopColor:"transparent", borderRadius:"50%", animation:"jobbot-spin 0.7s linear infinite", verticalAlign:"middle" }} />;
}
function Tag({ label }) {
  return <span style={{ fontSize:11, padding:"2px 8px", background:"var(--color-background-secondary)", color:"var(--color-text-secondary)", borderRadius:6, display:"inline-block" }}>{label}</span>;
}
function AutoApplyBadge({ supported }) {
  return supported
    ? <span style={{ fontSize:11, fontWeight:500, padding:"2px 8px", borderRadius:6, background:"#E1F5EE", color:"#0F6E56" }}>✅ Auto Apply</span>
    : <span style={{ fontSize:11, fontWeight:500, padding:"2px 8px", borderRadius:6, background:"#FAEEDA", color:"#854F0B" }}>⚠️ Manual Only</span>;
}

/* ── Bot Status Bar ── */
function BotStatusBar({ botState, onCancel }) {
  if (!botState || botState.status === "idle") return null;
  const isRunning = botState.status === "running";
  const isError   = botState.status === "error";
  const isDone    = botState.status === "done";
  const bg = isDone ? "#E1F5EE" : isError ? "#FCEBEB" : "#EEEDFE";
  const color = isDone ? "#0F6E56" : isError ? "#A32D2D" : "#3C3489";
  return (
    <div style={{ position:"fixed", bottom:24, left:"50%", transform:"translateX(-50%)", background:bg, color, border:`1px solid ${color}30`, borderRadius:12, padding:"12px 20px", display:"flex", alignItems:"center", gap:12, boxShadow:"0 4px 24px #0002", zIndex:1000, maxWidth:480, width:"calc(100% - 48px)" }}>
      {isRunning && <Spinner />}
      <span style={{ fontSize:13, fontWeight:500, flex:1 }}>{botState.message}</span>
      {isRunning && <button onClick={onCancel} style={{ fontSize:11, padding:"4px 10px", borderRadius:6, border:"1px solid currentColor", background:"transparent", cursor:"pointer", color }}>Cancel</button>}
    </div>
  );
}

/* ── Job Card ── */
function JobCard({ job, onApply, onManualOpen, onDismiss, onSave }) {
  const [expanded, setExpanded] = useState(false);
  const skills = (() => { try { return JSON.parse(job.matched_skills || "[]"); } catch { return []; } })();

  return (
    <div style={{ background:"var(--color-background-primary)", border:"1px solid var(--color-border-tertiary)", borderRadius:12, padding:"16px 18px", display:"flex", flexDirection:"column", gap:10, transition:"box-shadow .2s", cursor:"pointer" }}
      onMouseEnter={e => e.currentTarget.style.boxShadow="0 4px 20px #0001"}
      onMouseLeave={e => e.currentTarget.style.boxShadow="none"}>

      {/* Header row */}
      <div style={{ display:"flex", alignItems:"flex-start", gap:10 }}>
        <div style={{ flex:1 }}>
          <div style={{ display:"flex", alignItems:"center", gap:8, flexWrap:"wrap" }}>
            <span style={{ fontWeight:600, fontSize:15, color:"var(--color-text-primary)" }}>{job.title}</span>
            <AutoApplyBadge supported={job.auto_apply_supported} />
          </div>
          <div style={{ fontSize:13, color:"var(--color-text-secondary)", marginTop:2 }}>
            {job.company}{job.location ? ` · ${job.location}` : ""}{job.salary_raw ? ` · ${job.salary_raw}` : ""}
            {job.job_type ? ` · ${job.job_type}` : ""}
          </div>
        </div>
        <ScorePill score={job.score} />
      </div>

      {/* Skills tags */}
      {skills.length > 0 && (
        <div style={{ display:"flex", gap:6, flexWrap:"wrap" }}>
          {skills.map(s => <Tag key={s} label={s} />)}
        </div>
      )}

      {/* AI reasoning */}
      {job.ai_reasoning && (
        <p style={{ fontSize:12, color:"var(--color-text-tertiary)", margin:0, fontStyle:"italic" }}>"{job.ai_reasoning}"</p>
      )}

      {/* Description (expandable) */}
      {expanded && job.description && (
        <p style={{ fontSize:12, color:"var(--color-text-secondary)", margin:0, lineHeight:1.6, whiteSpace:"pre-wrap" }}>
          {job.description.slice(0, 800)}{job.description.length > 800 ? "…" : ""}
        </p>
      )}

      {/* Action row */}
      <div style={{ display:"flex", gap:8, alignItems:"center", marginTop:4 }}>
        {job.auto_apply_supported
          ? <button onClick={() => onApply(job)} style={btnStyle("#185FA5","#fff")}>✅ Auto Apply →</button>
          : <button onClick={() => onManualOpen(job)} style={btnStyle("#854F0B","#fff")}>Open Application →</button>
        }
        <button onClick={() => onSave(job)} style={btnStyle("#F0F2F5","var(--color-text-secondary)")}>Save</button>
        <button onClick={() => setExpanded(v => !v)} style={btnStyle("#F0F2F5","var(--color-text-secondary)")}>{expanded ? "Less" : "More"}</button>
        <button onClick={() => onDismiss(job)} style={{ ...btnStyle("#F0F2F5","var(--color-text-tertiary)"), marginLeft:"auto" }}>✕</button>
        {!job.auto_apply_supported && (
          <span style={{ fontSize:11, color:"#854F0B", marginLeft:8 }}>Auto Apply Not Supported</span>
        )}
      </div>
    </div>
  );
}

function btnStyle(bg, color) {
  return { background:bg, color, border:"none", borderRadius:8, padding:"7px 14px", fontSize:12, fontWeight:500, cursor:"pointer", whiteSpace:"nowrap" };
}

/* ── Filter Panel ── */
function FilterPanel({ filters, onChange, sources }) {
  return (
    <div style={{ display:"flex", gap:10, flexWrap:"wrap", alignItems:"center" }}>
      <select value={filters.source_id || ""} onChange={e => onChange("source_id", e.target.value || null)} style={selectStyle}>
        <option value="">All Sources</option>
        {sources.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
      </select>
      <select value={filters.job_type || ""} onChange={e => onChange("job_type", e.target.value || null)} style={selectStyle}>
        <option value="">All Types</option>
        <option value="full-time">Full-time</option>
        <option value="internship">Internship</option>
        <option value="contract">Contract</option>
      </select>
      <input type="number" placeholder="Min score" value={filters.min_score || ""} onChange={e => onChange("min_score", e.target.value ? Number(e.target.value) : null)}
        style={{ ...selectStyle, width:100 }} />
      <label style={{ display:"flex", alignItems:"center", gap:6, fontSize:13, cursor:"pointer", userSelect:"none" }}>
        <input type="checkbox" checked={filters.auto_apply_only || false} onChange={e => onChange("auto_apply_only", e.target.checked)} />
        Auto-apply only
      </label>
      <select value={filters.sort_by || "score"} onChange={e => onChange("sort_by", e.target.value)} style={selectStyle}>
        <option value="score">Sort: Score</option>
        <option value="posted_at">Sort: Newest</option>
        <option value="salary_min">Sort: Salary</option>
      </select>
    </div>
  );
}
const selectStyle = { padding:"7px 10px", borderRadius:8, border:"1px solid var(--color-border-secondary)", background:"var(--color-background-primary)", fontSize:12, cursor:"pointer", color:"var(--color-text-primary)" };

/* ── Applications Tab ── */
function ApplicationsTab({ apps, onStatusChange }) {
  const stats = {
    total:      apps.length,
    applied:    apps.filter(a => a.status==="applied").length,
    interviews: apps.filter(a => a.status==="interview").length,
    offers:     apps.filter(a => a.status==="offer").length,
  };
  const STATUSES = ["saved","applied","manual_pending","interview","offer","rejected"];

  return (
    <div style={{ display:"flex", flexDirection:"column", gap:16 }}>
      {/* Stats row */}
      <div style={{ display:"flex", gap:12 }}>
        {[["Total",stats.total,"#185FA5","#E6F1FB"],["Applied",stats.applied,"#854F0B","#FAEEDA"],["Interviews",stats.interviews,"#0F6E56","#E1F5EE"],["Offers",stats.offers,"#3C3489","#EEEDFE"]].map(([l,v,c,bg]) => (
          <div key={l} style={{ background:bg, border:`1px solid ${c}30`, borderRadius:10, padding:"10px 18px", flex:1, textAlign:"center" }}>
            <div style={{ fontSize:22, fontWeight:700, color:c }}>{v}</div>
            <div style={{ fontSize:11, color:c, opacity:0.8 }}>{l}</div>
          </div>
        ))}
      </div>

      {/* App list */}
      {apps.map(app => (
        <div key={app.id} style={{ background:"var(--color-background-primary)", border:"1px solid var(--color-border-tertiary)", borderRadius:10, padding:"14px 16px", display:"flex", alignItems:"center", gap:12 }}>
          <div style={{ flex:1 }}>
            <div style={{ fontWeight:600, fontSize:14 }}>{app.job?.title || "Unknown"}</div>
            <div style={{ fontSize:12, color:"var(--color-text-secondary)" }}>{app.job?.company} · {app.applied_at ? new Date(app.applied_at).toLocaleDateString() : "—"}</div>
            {app.notes && <div style={{ fontSize:12, color:"var(--color-text-tertiary)", marginTop:4, fontStyle:"italic" }}>{app.notes}</div>}
          </div>
          <ScorePill score={app.job?.score} />
          <select value={app.status} onChange={e => onStatusChange(app.id, e.target.value)} style={{ ...selectStyle, fontSize:11 }}>
            {STATUSES.map(s => <option key={s} value={s}>{STATUS_CFG[s]?.label || s}</option>)}
          </select>
          <Badge status={app.status} />
        </div>
      ))}

      {apps.length === 0 && (
        <div style={{ textAlign:"center", padding:48, color:"var(--color-text-tertiary)", fontSize:14 }}>No applications yet. Apply to some jobs!</div>
      )}
    </div>
  );
}

/* ── Profile Tab ── */
function ProfileTab({ profile, onSave }) {
  const [form, setForm] = useState(profile || {});
  useEffect(() => { if (profile) setForm(profile); }, [profile]);
  const f = (k, v) => setForm(p => ({ ...p, [k]: v }));

  return (
    <div style={{ display:"flex", flexDirection:"column", gap:16, maxWidth:640 }}>
      <h3 style={{ margin:0, fontSize:16, fontWeight:600 }}>Candidate Profile</h3>
      {[["Name","name"],["Email","email"],["Phone","phone"],["LinkedIn","linkedin"],["GitHub","github"]].map(([label,key]) => (
        <label key={key} style={{ display:"flex", flexDirection:"column", gap:4, fontSize:13 }}>
          {label}
          <input value={form[key] || ""} onChange={e => f(key, e.target.value)} style={{ padding:"8px 10px", borderRadius:8, border:"1px solid var(--color-border-secondary)", fontSize:13, background:"var(--color-background-primary)" }} />
        </label>
      ))}
      <label style={{ display:"flex", flexDirection:"column", gap:4, fontSize:13 }}>
        Skills (comma-separated)
        <input value={form.skills || ""} onChange={e => f("skills", e.target.value)} style={{ padding:"8px 10px", borderRadius:8, border:"1px solid var(--color-border-secondary)", fontSize:13 }} />
      </label>
      <label style={{ display:"flex", flexDirection:"column", gap:4, fontSize:13 }}>
        Professional Summary
        <textarea rows={3} value={form.summary || ""} onChange={e => f("summary", e.target.value)} style={{ padding:"8px 10px", borderRadius:8, border:"1px solid var(--color-border-secondary)", fontSize:13, resize:"vertical" }} />
      </label>

      <h3 style={{ margin:"8px 0 0", fontSize:16, fontWeight:600 }}>Killer Questions (Pre-filled — bot never lets AI answer these)</h3>
      {[["Visa/Work Authorization Answer","visa_answer"],["Notice Period","notice_period"],["Start Date","start_date"],["Salary Expectation","salary_expectation"],["Relocation Answer","relocation_answer"]].map(([label,key]) => (
        <label key={key} style={{ display:"flex", flexDirection:"column", gap:4, fontSize:13 }}>
          {label}
          <input value={form[key] || ""} onChange={e => f(key, e.target.value)} style={{ padding:"8px 10px", borderRadius:8, border:"1px solid var(--color-border-secondary)", fontSize:13, background:"var(--color-background-primary)" }} />
        </label>
      ))}

      <h3 style={{ margin:"8px 0 0", fontSize:16, fontWeight:600 }}>Preferences</h3>
      <div style={{ display:"flex", gap:12 }}>
        {[["Min Score Threshold","score_threshold"],["Daily Apply Limit","daily_apply_limit"],["Min Salary (LPA)","min_salary_lpa"]].map(([label,key]) => (
          <label key={key} style={{ display:"flex", flexDirection:"column", gap:4, fontSize:13, flex:1 }}>
            {label}
            <input type="number" value={form[key] || ""} onChange={e => f(key, Number(e.target.value))} style={{ padding:"8px 10px", borderRadius:8, border:"1px solid var(--color-border-secondary)", fontSize:13 }} />
          </label>
        ))}
      </div>

      <button onClick={() => onSave(form)} style={{ ...btnStyle("#185FA5","#fff"), alignSelf:"flex-start", padding:"10px 24px", fontSize:13 }}>Save Profile</button>
    </div>
  );
}

/* ══════════════════════════════════════════════
   MAIN APP
══════════════════════════════════════════════ */
export default function App() {
  const [tab, setTab]         = useState("jobs");
  const [jobs, setJobs]       = useState([]);
  const [apps, setApps]       = useState([]);
  const [profile, setProfile] = useState(null);
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [scraping, setScraping] = useState(false);
  const [botState, setBotState] = useState(null);
  const [toast, setToast]     = useState(null);
  const [filters, setFilters] = useState({ sort_by:"score", min_score: 60 });

  const showToast = (msg, type="info") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 4000);
  };

  /* Load data */
  const loadJobs = useCallback(async () => {
    setLoading(true);
    try {
      const res = await jobsApi.list(filters);
      setJobs(res.jobs || []);
    } catch (e) { showToast(`Failed to load jobs: ${e.message}`, "error"); }
    finally { setLoading(false); }
  }, [filters]);

  const loadApps = useCallback(async () => {
    try { const res = await appsApi.list(); setApps(res.applications || []); } catch {}
  }, []);

  const loadProfile = useCallback(async () => {
    try { const res = await profileApi.get(); setProfile(res); } catch {}
  }, []);

  const loadSources = useCallback(async () => {
    try { const res = await sourcesApi.list(); setSources(res.sources || []); } catch {}
  }, []);

  useEffect(() => { loadJobs(); }, [loadJobs]);
  useEffect(() => { loadApps(); loadProfile(); loadSources(); }, []);

  /* WebSocket bot status */
  useEffect(() => {
    const ws = connectBotStatus(setBotState);
    return () => ws.close();
  }, []);

  /* Actions */
  const handleAutoApply = async (job) => {
    try {
      await applyApi.start(job.id);
      showToast(`Bot launched for ${job.company}. Watch the browser window!`, "success");
      setTimeout(loadJobs, 2000);
    } catch (e) { showToast(e.message, "error"); }
  };

  const handleManualOpen = async (job) => {
    try {
      const res = await applyApi.openManual(job.id);
      window.open(res.apply_url, "_blank");
      showToast(`Opened ${job.company} in browser. Marked as manual pending.`, "info");
      setTimeout(loadJobs, 1000);
    } catch (e) { window.open(job.apply_url || job.listing_url, "_blank"); }
  };

  const handleDismiss = async (job) => {
    await jobsApi.dismiss(job.id);
    setJobs(prev => prev.filter(j => j.id !== job.id));
  };

  const handleSaveJob = async (job) => {
    try { await appsApi.create(job.id); showToast(`${job.title} saved to applications.`, "success"); loadApps(); }
    catch (e) { showToast(e.message, "error"); }
  };

  const handleScrape = async () => {
    setScraping(true);
    try { await jobsApi.scrapeAll(); showToast("Scraping all sources… new jobs will appear shortly.", "info"); setTimeout(loadJobs, 10000); }
    catch (e) { showToast(e.message, "error"); }
    finally { setScraping(false); }
  };

  const handleFilterChange = (key, val) => setFilters(prev => ({ ...prev, [key]: val }));

  const handleStatusChange = async (appId, status) => {
    await appsApi.updateStatus(appId, status);
    loadApps();
  };

  const handleProfileSave = async (data) => {
    try { const res = await profileApi.update(data); setProfile(res); showToast("Profile saved.", "success"); }
    catch (e) { showToast(e.message, "error"); }
  };

  const handleCancelBot = async () => {
    if (botState?.job_id) await applyApi.cancel(botState.job_id);
  };

  /* ── Render ── */
  return (
    <div style={{ minHeight:"100vh", background:"var(--color-background-tertiary)", fontFamily:"var(--font-sans)" }}>
      {/* Header */}
      <header style={{ background:"var(--color-background-primary)", borderBottom:"1px solid var(--color-border-tertiary)", padding:"0 24px", display:"flex", alignItems:"center", gap:20, height:56, position:"sticky", top:0, zIndex:100 }}>
        <span style={{ fontWeight:700, fontSize:16, color:"var(--color-brand)", letterSpacing:"-0.3px" }}>🤖 JobBot</span>
        <nav style={{ display:"flex", gap:4 }}>
          {[["jobs","Jobs"],["applications","Applications"],["profile","Profile"],["sources","Sources"]].map(([id,label]) => (
            <button key={id} onClick={() => setTab(id)} style={{ padding:"6px 14px", borderRadius:8, border:"none", background: tab===id ? "#E6F1FB" : "transparent", color: tab===id ? "#185FA5" : "var(--color-text-secondary)", fontWeight: tab===id ? 600 : 400, cursor:"pointer", fontSize:13 }}>{label}</button>
          ))}
        </nav>
        <div style={{ marginLeft:"auto", display:"flex", alignItems:"center", gap:10 }}>
          {tab === "jobs" && (
            <button onClick={handleScrape} disabled={scraping} style={{ ...btnStyle("#185FA5","#fff"), display:"flex", alignItems:"center", gap:6 }}>
              {scraping ? <><Spinner /> Scraping…</> : "🔄 Scrape Now"}
            </button>
          )}
          <span style={{ fontSize:12, color:"var(--color-text-tertiary)" }}>{jobs.length} jobs</span>
        </div>
      </header>

      {/* Toast */}
      {toast && (
        <div style={{ position:"fixed", top:68, right:24, background: toast.type==="error" ? "#FCEBEB" : toast.type==="success" ? "#E1F5EE" : "#E6F1FB", color: toast.type==="error" ? "#A32D2D" : toast.type==="success" ? "#0F6E56" : "#185FA5", border:"1px solid currentColor", borderRadius:10, padding:"10px 16px", fontSize:13, fontWeight:500, zIndex:200, maxWidth:360, boxShadow:"0 4px 16px #0002", animation:"jobbot-fadeIn .2s ease" }}>
          {toast.msg}
        </div>
      )}

      {/* Main */}
      <main style={{ maxWidth:900, margin:"0 auto", padding:"24px 16px", display:"flex", flexDirection:"column", gap:16 }}>

        {/* Jobs Tab */}
        {tab === "jobs" && (
          <>
            <FilterPanel filters={filters} onChange={handleFilterChange} sources={sources} />
            {loading
              ? <div style={{ textAlign:"center", padding:48, color:"var(--color-text-tertiary)" }}><Spinner /> Loading jobs…</div>
              : jobs.length === 0
              ? <div style={{ textAlign:"center", padding:64, color:"var(--color-text-tertiary)", fontSize:14 }}>No jobs found. Click "Scrape Now" to fetch fresh listings.</div>
              : jobs.map(job => (
                <JobCard key={job.id} job={job}
                  onApply={handleAutoApply}
                  onManualOpen={handleManualOpen}
                  onDismiss={handleDismiss}
                  onSave={handleSaveJob} />
              ))
            }
          </>
        )}

        {/* Applications Tab */}
        {tab === "applications" && <ApplicationsTab apps={apps} onStatusChange={handleStatusChange} />}

        {/* Profile Tab */}
        {tab === "profile" && <ProfileTab profile={profile} onSave={handleProfileSave} />}

        {/* Sources Tab */}
        {tab === "sources" && (
          <div style={{ display:"flex", flexDirection:"column", gap:10 }}>
            <h3 style={{ margin:0, fontSize:16, fontWeight:600 }}>Job Sources</h3>
            {sources.map(src => (
              <div key={src.id} style={{ background:"var(--color-background-primary)", border:"1px solid var(--color-border-tertiary)", borderRadius:10, padding:"12px 16px", display:"flex", alignItems:"center", gap:12 }}>
                <span style={{ width:8, height:8, borderRadius:"50%", background: src.is_enabled ? "#0F6E56" : "#C0C8D8", flexShrink:0 }} />
                <div style={{ flex:1 }}>
                  <div style={{ fontWeight:500, fontSize:14 }}>{src.name} {src.is_custom && <span style={{ fontSize:10, padding:"2px 6px", background:"#EEEDFE", color:"#3C3489", borderRadius:4, marginLeft:6 }}>Custom</span>}</div>
                  <div style={{ fontSize:11, color:"var(--color-text-tertiary)" }}>{src.fetch_method} · Last scraped: {src.last_scraped ? new Date(src.last_scraped).toLocaleString() : "Never"}</div>
                </div>
                <AutoApplyBadge supported={src.auto_apply} />
                <button onClick={() => { sourcesApi.toggle(src.id, !src.is_enabled); loadSources(); }} style={btnStyle(src.is_enabled ? "#FCEBEB" : "#E1F5EE", src.is_enabled ? "#A32D2D" : "#0F6E56")}>
                  {src.is_enabled ? "Disable" : "Enable"}
                </button>
                <button onClick={() => { sourcesApi.scrapeNow(src.id); showToast(`Scraping ${src.name}…`); }} style={btnStyle("#E6F1FB","#185FA5")}>Scrape Now</button>
              </div>
            ))}
          </div>
        )}

      </main>

      {/* Bot status bar */}
      <BotStatusBar botState={botState} onCancel={handleCancelBot} />
    </div>
  );
}
