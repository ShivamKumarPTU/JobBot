/**
 * api.js — All fetch() calls to the FastAPI backend.
 * Vite proxies /api → http://localhost:8000
 * 
 * SaaS note: When adding auth, attach JWT token here in headers.
 */

const BASE = "/api";

// ─── Generic helpers ──────────────────────────────────────────────────────────

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

const get  = (path)         => request(path);
const post = (path, body)   => request(path, { method: "POST",  body: body ? JSON.stringify(body) : undefined });
const patch= (path, body)   => request(path, { method: "PATCH", body: body ? JSON.stringify(body) : undefined });
const del  = (path)         => request(path, { method: "DELETE" });

// ─── Jobs ─────────────────────────────────────────────────────────────────────

export const jobsApi = {
  list: ({ sourceId, jobType, minScore, autoApplyOnly, showDismissed, sortBy, limit, offset } = {}) => {
    const params = new URLSearchParams();
    if (sourceId)      params.set("source_id", sourceId);
    if (jobType)       params.set("job_type", jobType);
    if (minScore)      params.set("min_score", minScore);
    if (autoApplyOnly) params.set("auto_apply_only", "true");
    if (showDismissed) params.set("show_dismissed", "true");
    if (sortBy)        params.set("sort_by", sortBy);
    if (limit)         params.set("limit", limit);
    if (offset)        params.set("offset", offset);
    return get(`/jobs?${params}`);
  },
  get:       (jobId)    => get(`/jobs/${jobId}`),
  dismiss:   (jobId)    => patch(`/jobs/${jobId}/dismiss`),
  scrapeAll: ()         => post("/jobs/scrape"),
  scrape:    (sourceId) => post(`/jobs/scrape?source_id=${sourceId}`),
  rescore:   (jobId)    => post(`/jobs/${jobId}/rescore`),
};

// ─── Applications ─────────────────────────────────────────────────────────────

export const appsApi = {
  list:       (status) => get(`/applications${status ? `?status=${status}` : ""}`),
  create:     (jobId)  => post(`/applications?job_id=${jobId}`),
  updateStatus: (appId, status) => patch(`/applications/${appId}?status=${status}`),
  updateNotes:  (appId, notes)  => patch(`/applications/${appId}?notes=${encodeURIComponent(notes)}`),
  setRecruiterEmail: (appId, email) => patch(`/applications/${appId}?recruiter_email=${encodeURIComponent(email)}`),
  getFollowup: (appId) => get(`/applications/${appId}/followup`),
  stats:       ()      => get("/applications/stats/summary"),
};

// ─── Profile ──────────────────────────────────────────────────────────────────

export const profileApi = {
  get:    ()     => get("/profile"),
  update: (data) => request("/profile", { method: "PUT", body: JSON.stringify(data) }),
  parseResume: (filename) => post(`/profile/resume/parse?resume_filename=${filename}`),
};

// ─── Sources ──────────────────────────────────────────────────────────────────

export const sourcesApi = {
  list:       ()                => get("/sources"),
  add:        (data)            => post("/sources", data),
  toggle:     (id, enabled)     => patch(`/sources/${id}`, { is_enabled: enabled }),
  update:     (id, data)        => patch(`/sources/${id}`, data),
  delete:     (id)              => del(`/sources/${id}`),
  test:       (id)              => post(`/sources/${id}/test`),
  scrapeNow:  (id)              => post(`/sources/${id}/scrape`),
  detectATS:  (url)             => post(`/sources/detect-ats?url=${encodeURIComponent(url)}`),
};

// ─── Apply ────────────────────────────────────────────────────────────────────

export const applyApi = {
  start:       (jobId) => post(`/apply/${jobId}`),
  cancel:      (jobId) => post(`/apply/${jobId}/cancel`),
  getStatus:   ()      => get("/apply/status"),
  openManual:  (jobId) => post(`/apply/${jobId}/manual-open`),
};

// ─── WebSocket: Live bot status ────────────────────────────────────────────────

export function connectBotStatus(onMessage) {
  const ws = new WebSocket(`ws://localhost:8000/api/apply/ws/status`);
  ws.onmessage = (e) => onMessage(JSON.parse(e.data));
  ws.onerror   = () => {};   // Silently retry
  return ws;
}
