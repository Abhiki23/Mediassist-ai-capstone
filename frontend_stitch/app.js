// MediAssist AI — Wired Stitch Frontend Controller with Login/Registration
const API_BASE = window.location.port === "3000" || window.location.hostname !== "localhost"
  ? "/api"
  : "http://localhost:8000";

let attachedImagePath = null;
let lastResult = null;

function switchAuthTab(tab) {
  const loginForm = document.getElementById("login-form");
  const regForm = document.getElementById("register-form");
  const tabLogin = document.getElementById("tab-login");
  const tabReg = document.getElementById("tab-register");
  document.getElementById("auth-error").classList.add("hidden");

  if (tab === "login") {
    loginForm.classList.remove("hidden");
    regForm.classList.add("hidden");
    tabLogin.className = "py-2 rounded-lg text-xs font-semibold bg-surface-container-lowest text-primary shadow-sm transition";
    tabReg.className = "py-2 rounded-lg text-xs font-medium text-on-surface-variant hover:text-on-surface transition";
  } else {
    regForm.classList.remove("hidden");
    loginForm.classList.add("hidden");
    tabReg.className = "py-2 rounded-lg text-xs font-semibold bg-surface-container-lowest text-primary shadow-sm transition";
    tabLogin.className = "py-2 rounded-lg text-xs font-medium text-on-surface-variant hover:text-on-surface transition";
  }
}

function showAuthError(msg) {
  const el = document.getElementById("auth-error");
  el.textContent = msg;
  el.classList.remove("hidden");
}

function enterWorkspace(user) {
  document.getElementById("auth-screen").classList.add("hidden");
  document.getElementById("app-shell").classList.remove("hidden");
  document.getElementById("user-name-label").textContent = user.full_name || "Clinical Staff";
  document.getElementById("user-role-label").textContent = user.role || "Doctor";
  const initials = (user.full_name || "DR")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map(w => w[0].toUpperCase())
    .join("");
  document.getElementById("user-initials").textContent = initials || "DR";
  checkHealth();
}

async function handleLogin(event) {
  event.preventDefault();
  const email = document.getElementById("login-email").value.trim();
  const password = document.getElementById("login-password").value;
  try {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Login failed");
    localStorage.setItem("mediassist_token", data.token);
    enterWorkspace(data.user);
  } catch (err) {
    showAuthError(err.message);
  }
}

async function handleRegister(event) {
  event.preventDefault();
  const full_name = document.getElementById("reg-name").value.trim();
  const email = document.getElementById("reg-email").value.trim();
  const role = document.getElementById("reg-role").value;
  const password = document.getElementById("reg-password").value;
  try {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ full_name, email, password, role })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Registration failed");
    localStorage.setItem("mediassist_token", data.token);
    enterWorkspace(data.user);
  } catch (err) {
    showAuthError(err.message);
  }
}

function logout() {
  localStorage.removeItem("mediassist_token");
  document.getElementById("app-shell").classList.add("hidden");
  document.getElementById("auth-screen").classList.remove("hidden");
}

async function restoreSession() {
  const token = localStorage.getItem("mediassist_token");
  if (!token) return;
  try {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!res.ok) {
      localStorage.removeItem("mediassist_token");
      return;
    }
    const data = await res.json();
    enterWorkspace(data.user);
  } catch (err) {
    console.warn("Session restore skipped:", err);
  }
}

async function checkHealth() {
  const dot = document.getElementById("health-dot");
  const label = document.getElementById("health-label");
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (res.ok) {
      dot.className = "w-2.5 h-2.5 rounded-full bg-emerald-500";
      label.textContent = "FastAPI Connected";
      return;
    }
  } catch (err) {
    console.warn("Health check error:", err);
  }
  dot.className = "w-2.5 h-2.5 rounded-full bg-error";
  label.textContent = "Backend Offline";
}

function switchView(view) {
  const ws = document.getElementById("view-workspace");
  const ev = document.getElementById("view-evaluation");
  const navWs = document.getElementById("nav-workspace");
  const navEv = document.getElementById("nav-eval");
  const title = document.getElementById("header-title");

  if (view === "workspace") {
    ws.classList.remove("hidden");
    ev.classList.add("hidden");
    navWs.className = "flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-semibold bg-primary-container text-on-primary-container transition";
    navEv.className = "flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium text-on-surface-variant hover:bg-surface-container-low transition";
    title.textContent = "Clinical Workspace";
  } else {
    ws.classList.add("hidden");
    ev.classList.remove("hidden");
    navEv.className = "flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-semibold bg-primary-container text-on-primary-container transition";
    navWs.className = "flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium text-on-surface-variant hover:bg-surface-container-low transition";
    title.textContent = "Evaluation & Trace Dashboard";
  }
}

function setQuickQuery(text) {
  document.getElementById("chat-input").value = text;
  document.getElementById("chat-input").focus();
}

async function uploadPdf() {
  const input = document.getElementById("pdf-upload-input");
  const status = document.getElementById("pdf-status");
  if (!input.files.length) return alert("Please select a PDF, DOCX, or TXT file first.");

  status.classList.remove("hidden");
  status.textContent = "Chunking & indexing into Vector DB...";
  const fd = new FormData();
  fd.append("file", input.files[0]);

  try {
    const res = await fetch(`${API_BASE}/upload/pdf`, { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed");
    status.className = "text-xs font-medium text-primary";
    status.textContent = `Indexed ${data.chunks_indexed} chunks (${data.category})`;
  } catch (err) {
    status.className = "text-xs font-medium text-error";
    status.textContent = `Error: ${err.message}`;
  }
}

async function uploadImage() {
  const input = document.getElementById("img-upload-input");
  const wrap = document.getElementById("img-preview-wrap");
  const preview = document.getElementById("img-preview");
  const status = document.getElementById("img-status");
  if (!input.files.length) return alert("Please select a prescription or lab image first.");

  const file = input.files[0];
  preview.src = URL.createObjectURL(file);
  wrap.classList.remove("hidden");
  status.textContent = "Uploading image...";

  const fd = new FormData();
  fd.append("file", file);
  try {
    const res = await fetch(`${API_BASE}/upload/image`, { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Image upload failed");
    attachedImagePath = data.image_path;
    status.textContent = `Attached: ${data.filename}`;
  } catch (err) {
    status.textContent = `Error: ${err.message}`;
  }
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\n/g, "<br/>");
}

function renderMarkdown(str) {
  if (typeof marked !== "undefined") {
    return `<div class="md-content">${marked.parse(String(str || ""))}</div>`;
  }
  return escapeHtml(str);
}

function appendBubble(role, htmlContent, badges = []) {
  const container = document.getElementById("chat-messages");
  const wrapper = document.createElement("div");
  if (role === "user") {
    wrapper.className = "self-end max-w-2xl bg-primary text-on-primary rounded-2xl rounded-tr-sm px-4 py-3 text-sm shadow-sm";
    wrapper.innerHTML = htmlContent;
  } else {
    wrapper.className = "self-start max-w-3xl bg-surface-container-low border border-outline-variant/40 rounded-2xl rounded-tl-sm p-4 text-sm text-on-surface shadow-sm";
    const badgeRow = badges.length
      ? `<div class="flex flex-wrap gap-1.5 mt-3 pt-2.5 border-t border-outline-variant/30">${badges.map(b => `<span class="px-2 py-0.5 rounded-md bg-surface-container-lowest border border-outline-variant/50 font-mono text-[11px] text-primary">${b}</span>`).join("")}</div>`
      : "";
    wrapper.innerHTML = `<div class="leading-relaxed">${htmlContent}</div>${badgeRow}`;
  }
  container.appendChild(wrapper);
  container.scrollTop = container.scrollHeight;
  return wrapper;
}

async function sendMessage(event) {
  event.preventDefault();
  const input = document.getElementById("chat-input");
  const btn = document.getElementById("btn-send");
  const query = input.value.trim();
  if (!query) return;

  const patientId = document.getElementById("patient-id-input").value.trim() || null;
  appendBubble("user", escapeHtml(query));
  input.value = "";
  btn.disabled = true;

  const loadingBubble = appendBubble("assistant", `<span class="text-outline italic">Running LangGraph Multi-Agent Pipeline (Planner → Vision → RAG → MCP → Reasoning → Judge)...</span>`);

  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        patient_id: patientId,
        uploaded_image_path: attachedImagePath
      })
    });
    const text = await res.text();
    let data;
    try { data = JSON.parse(text); } catch { throw new Error(text); }
    if (!res.ok) throw new Error(data.detail || "Backend error");

    lastResult = data;
    attachedImagePath = null;
    document.getElementById("img-preview-wrap").classList.add("hidden");

    const badges = [];
    (data.mcp_results || []).forEach(m => badges.push(`MCP: ${m.tool}`));
    (data.rag_results || []).slice(0, 3).forEach(r => badges.push(`RAG: ${r.citation}`));
    if (data.vision_output && data.vision_output.backend) badges.push(`Vision: ${data.vision_output.backend}`);
    if ((data.guardrail_flags || []).length) badges.push(`Guardrail Flagged`);

    loadingBubble.remove();
    appendBubble("assistant", renderMarkdown(data.answer || "No response returned."), badges);
    renderTelemetry(data);
  } catch (err) {
    loadingBubble.innerHTML = `<span class="text-error font-medium">Request failed: ${escapeHtml(err.message)}</span>`;
  } finally {
    btn.disabled = false;
  }
}

function renderTelemetry(data) {
  const ev = data.evaluation || {};
  const fmt = (v) => (typeof v === "number" ? `${Math.round(v * 100)}%` : "--");

  ["mini-faith", "kpi-faith"].forEach(id => document.getElementById(id).textContent = fmt(ev.faithfulness));
  ["mini-ground", "kpi-ground"].forEach(id => document.getElementById(id).textContent = fmt(ev.grounding_score));
  ["mini-rel", "kpi-rel"].forEach(id => document.getElementById(id).textContent = fmt(ev.response_relevance));
  ["mini-halluc", "kpi-halluc"].forEach(id => document.getElementById(id).textContent = (ev.hallucination_risk || "N/A").toUpperCase());
  document.getElementById("kpi-rationale").textContent = ev.rationale || "Audit completed.";

  const traces = data.agent_trace || [];
  const miniList = document.getElementById("mini-trace-list");
  const evalList = document.getElementById("eval-trace-list");
  miniList.innerHTML = traces.map((t, i) => `<li class="p-2 rounded-lg bg-surface-container-low font-mono text-[11px]">${i + 1}. ${escapeHtml(t)}</li>`).join("");
  evalList.innerHTML = traces.map((t, i) => `<li class="p-3 rounded-xl bg-surface-container-low border-l-4 border-primary font-mono text-xs">${i + 1}. ${escapeHtml(t)}</li>`).join("");

  const timings = data.timings_ms || {};
  const maxMs = Math.max(...Object.values(timings), 1);
  document.getElementById("eval-latency-bars").innerHTML = Object.entries(timings).map(([agent, ms]) => {
    const pct = Math.max(8, Math.round((ms / maxMs) * 100));
    return `<div>
      <div class="flex justify-between mb-1 font-mono"><span>${escapeHtml(agent)}</span><span>${ms} ms</span></div>
      <div class="w-full h-2 bg-surface-container rounded-full overflow-hidden"><div class="h-full bg-primary" style="width:${pct}%"></div></div>
    </div>`;
  }).join("") || `<div class="text-outline italic">No timing data recorded.</div>`;

  const rags = data.rag_results || [];
  document.getElementById("eval-rag-list").innerHTML = rags.map(r => `
    <div class="p-3 rounded-xl bg-surface-container-low border border-outline-variant/40">
      <div class="flex justify-between font-mono text-[11px] font-semibold text-primary mb-1">
        <span>${escapeHtml(r.citation)}</span><span>score: ${r.score}</span>
      </div>
      <p class="text-xs text-on-surface-variant">${escapeHtml((r.content || "").slice(0, 240))}...</p>
    </div>
  `).join("") || `<div class="text-outline italic">No RAG chunks retrieved for this query.</div>`;

  document.getElementById("eval-mcp-json").textContent = JSON.stringify(data.mcp_results || [], null, 2);
}

function exportLastTrace() {
  if (!lastResult) return alert("Run at least one query first to export its trace JSON.");
  const blob = new Blob([JSON.stringify(lastResult, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "mediassist_trace_audit.json";
  a.click();
}

restoreSession();
setInterval(checkHealth, 15000);
