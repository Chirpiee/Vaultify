const ROLE_META = {
  ADMIN: {
    character: "BLOSSOM",
    label: "ADMIN — Blossom",
    sub: "Clearance: 5/5 Resources",
    desc: "Full 5/5 RBAC clearance across all Townsville Vault resources.",
    asset: "/assets/webp/04_module_rbac_admin.webp",
    previewBg: "bg-pink",
    speech: "BLOSSOM // FULL ADMIN!",
    rowIndex: 0,
  },
  MANAGER: {
    character: "BUTTERCUP",
    label: "MANAGER — Buttercup",
    sub: "Clearance: 4/5 Resources",
    desc: "High-level security monitoring & reports access (no System Settings).",
    asset: "/assets/webp/05_module_detection_manager.webp",
    previewBg: "bg-green",
    speech: "BUTTERCUP // ON RADAR!",
    rowIndex: 1,
  },
  EMPLOYEE: {
    character: "BUBBLES",
    label: "EMPLOYEE — Bubbles",
    sub: "Clearance: 2/5 Resources",
    desc: "Standard access to Public Notices & General Docs.",
    asset: "/assets/webp/03_module_info_data.webp",
    previewBg: "bg-cyan",
    speech: "BUBBLES // DATA READY!",
    rowIndex: 2,
  },
  GUEST: {
    character: "MOJO JOJO",
    label: "GUEST — Mojo Jojo",
    sub: "Clearance: 1/5 Resources",
    desc: "Restricted Guest clearance — sensitive access attempts trigger alerts!",
    asset: "/assets/webp/06_module_locked_guest.webp",
    previewBg: "bg-purple text-white",
    speech: "MOJO // WATCHED CLOSELY!",
    rowIndex: 3,
  },
};

const ROLES = ["ADMIN", "MANAGER", "EMPLOYEE", "GUEST"];
const RESOURCES = [
  "PUBLIC_NOTICES",
  "GENERAL_DOCS",
  "EMPLOYEE_RECORDS",
  "FINANCIAL_REPORTS",
  "SYSTEM_SETTINGS",
];

const state = {
  selectedRole: "ADMIN",
  operatorName: "Commander Blossom",
  recaptchaVerified: false,
  loaded: false,
  users: [],
  permissions: [],
  alerts: [],
  lockedIds: [],
  history: [],
  requestCount: 0,
};

// =========================================================
// STAGE 1: LOGIN SCREEN + ROLE CHARACTER DROPDOWN + reCAPTCHA
// =========================================================
function toggleRoleDropdown() {
  document.getElementById("roleDropdownMenu").classList.toggle("hidden");
}

function selectLoginRole(role) {
  state.selectedRole = role;
  const meta = ROLE_META[role];

  // Update dropdown trigger
  document.getElementById("selectedRoleThumb").src = meta.asset;
  document.getElementById("selectedRoleLabel").textContent = meta.label;
  document.getElementById("selectedRoleSub").textContent = meta.sub;

  // Update live preview card
  const card = document.getElementById("loginRolePreview");
  card.className = `role-preview-card neo-card ${meta.previewBg}`;
  document.getElementById("loginPreviewImg").src = meta.asset;
  document.getElementById("loginPreviewTitle").textContent = `${meta.character} // ${role}`;
  document.getElementById("loginPreviewDesc").textContent = meta.desc;

  // Update default codename if user hasn't typed a custom one
  const nameInput = document.getElementById("loginUsername");
  const defaults = [
    "Commander Blossom",
    "Manager Buttercup",
    "Agent Bubbles",
    "Intruder Mojo Jojo",
  ];
  if (!nameInput.value.trim() || defaults.includes(nameInput.value.trim())) {
    const map = {
      ADMIN: "Commander Blossom",
      MANAGER: "Manager Buttercup",
      EMPLOYEE: "Agent Bubbles",
      GUEST: "Intruder Mojo Jojo",
    };
    nameInput.value = map[role];
  }

  // Highlight active option
  document.querySelectorAll(".custom-option").forEach((el) => {
    el.classList.toggle("active", el.textContent.includes(role));
  });
  document.getElementById("roleDropdownMenu").classList.add("hidden");
}

function triggerRecaptcha() {
  if (state.recaptchaVerified) return;
  const btn = document.getElementById("recaptchaBtn");
  const icon = document.getElementById("recaptchaIcon");
  const label = document.getElementById("recaptchaLabel");
  const sub = document.getElementById("recaptchaSub");

  btn.classList.add("verifying");
  label.textContent = "Verifying Powerpuff DNA...";
  sub.textContent = "Scanning for Mojo Jojo bots...";

  setTimeout(() => {
    btn.classList.remove("verifying");
    btn.classList.add("verified");
    icon.textContent = "✓";
    label.textContent = "Verified! Townsville Human Confirmed";
    sub.textContent = "reCAPTCHA clearance passed";
    state.recaptchaVerified = true;
    document.getElementById("loginError").classList.add("hidden");
  }, 650);
}

// =========================================================
// STAGE 2: LOGIN -> 0% TO 100% BATTLE LOADING SCREEN
// =========================================================
async function handleLogin() {
  const errBox = document.getElementById("loginError");
  const nameVal = document.getElementById("loginUsername").value.trim();

  if (!nameVal) {
    errBox.textContent = "Please enter an Operator Codename before logging in.";
    errBox.classList.remove("hidden");
    return;
  }
  if (!state.recaptchaVerified) {
    errBox.textContent = "Please complete the reCAPTCHA verification box first!";
    errBox.classList.remove("hidden");
    return;
  }

  errBox.classList.add("hidden");
  state.operatorName = nameVal;
  applyRoleTheme(state.selectedRole, state.operatorName);

  // Switch from Login Screen to 0-100% Battle Boot Loader
  document.getElementById("loginScreen").classList.add("hidden");
  const bootScreen = document.getElementById("bootLoaderScreen");
  bootScreen.classList.remove("hidden");

  const meta = ROLE_META[state.selectedRole];
  document.getElementById("bootRoleTag").textContent = `${state.selectedRole} // ${meta.character}`;

  // Kick off C++ data load & detection in parallel with the 0->100% animation
  const loadPromise = loadAllData(false);

  const bootSteps = [
    { pct: 18, step: "STEP 1/5", msg: "Connecting Python bridge to pure C++ vaultify.exe..." },
    { pct: 42, step: "STEP 2/5", msg: "Loading users.txt, permissions.txt, requests.txt, rules.txt..." },
    { pct: 68, step: "STEP 3/5", msg: "Evaluating 4×5 RBAC Matrix & 3 Suspicious Detection Rules..." },
    { pct: 89, step: "STEP 4/5", msg: `Authorizing ${state.selectedRole} (${meta.character}) workspace...` },
    { pct: 100, step: "STEP 5/5", msg: "100% READY! Launching Vaultify Command Center..." },
  ];

  await animateBootProgress(bootSteps, async () => {
    await loadPromise;
    await runDetectionEngine(false, false);
  });

  // Reveal Main Dashboard
  bootScreen.classList.add("hidden");
  document.getElementById("appShell").classList.remove("hidden");
  switchTab("dashboard");
  showToast(`Welcome, ${state.operatorName} (${meta.character})!`);
}

function animateBootProgress(steps, onMidpoint) {
  return new Promise(async (resolve) => {
    const fill = document.getElementById("bootProgressFill");
    const pctLabel = document.getElementById("bootPercentLabel");
    const stepLabel = document.getElementById("bootStepLabel");
    const statusText = document.getElementById("bootStatusText");

    let current = 0;
    for (let i = 0; i < steps.length; i++) {
      const target = steps[i].pct;
      stepLabel.textContent = steps[i].step;
      statusText.textContent = steps[i].msg;

      while (current < target) {
        current = Math.min(target, current + 3);
        fill.style.width = `${current}%`;
        pctLabel.textContent = `${current}%`;
        await sleep(24);
      }
      if (i === 2 && onMidpoint) {
        await onMidpoint();
      }
      await sleep(140);
    }
    await sleep(260);
    resolve();
  });
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function applyRoleTheme(role, operatorName) {
  const meta = ROLE_META[role];
  document.body.setAttribute("data-role", role);

  // Sidebar character card
  document.getElementById("sidebarRoleBadge").textContent = role;
  document.getElementById("sidebarAgentName").textContent = operatorName;
  document.getElementById("sidebarRoleMascot").src = meta.asset;

  // Topbar role pill
  document.getElementById("topbarRoleThumb").src = meta.asset;
  document.getElementById("topbarRoleText").textContent = `${role} // ${meta.character}`;

  // Floating role companion around the app
  document.getElementById("companionImg").src = meta.asset;
  document.getElementById("companionSpeech").textContent = meta.speech;

  // Dashboard welcome hero
  document.getElementById("dashEyebrow").textContent = `WELCOME BACK // ${role} SESSION`;
  document.getElementById("dashWelcomeTitle").textContent = `COMMAND CENTER: ${operatorName.toUpperCase()}`;
  document.getElementById("dashWelcomeDesc").textContent =
    `Logged in as ${meta.character} (${role}). ${meta.desc}`;
  document.getElementById("dashHeroMascot").src = meta.asset;
  document.getElementById("dashClearanceTitle").textContent = `YOUR ROLE CLEARANCE (${role})`;

  // Also reflect logged-in character on Manual Access Check card
  document.getElementById("accessCheckMascot").src = meta.asset;
}

function logoutToLogin() {
  document.getElementById("appShell").classList.add("hidden");
  document.getElementById("loginScreen").classList.remove("hidden");
  // Reset reCAPTCHA so user can verify again on next login
  state.recaptchaVerified = false;
  const btn = document.getElementById("recaptchaBtn");
  btn.classList.remove("verified", "verifying");
  document.getElementById("recaptchaIcon").textContent = "";
  document.getElementById("recaptchaLabel").textContent = "I'm not a villainous bot";
  document.getElementById("recaptchaSub").textContent = "Click to verify Townsville clearance";
  document.getElementById("bootProgressFill").style.width = "0%";
  document.getElementById("bootPercentLabel").textContent = "0%";
}

// Close custom dropdown if clicking outside
document.addEventListener("click", (e) => {
  const dd = document.getElementById("roleDropdown");
  if (dd && !dd.contains(e.target)) {
    document.getElementById("roleDropdownMenu").classList.add("hidden");
  }
});

// =========================================================
// UI HELPERS & NAVIGATION
// =========================================================
function showLoader(message = "Executing vaultify.exe via subprocess") {
  document.getElementById("loadingMessage").textContent = message;
  document.getElementById("loadingOverlay").classList.remove("hidden");
}

function hideLoader() {
  document.getElementById("loadingOverlay").classList.add("hidden");
}

let toastTimer = null;
function showToast(msg, isError = false) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.toggle("error", isError);
  el.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 3400);
}

function switchTab(tabName) {
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  const target = document.getElementById(`tab-${tabName}`);
  const btn = document.querySelector(`.nav-btn[data-tab="${tabName}"]`);
  if (target) target.classList.add("active");
  if (btn) btn.classList.add("active");

  if (tabName === "heatmap" && state.loaded) {
    loadHeatmap(false);
  }
}

function updateTopStats() {
  const statusEl = document.getElementById("statDataStatus");
  statusEl.textContent = state.loaded ? "LOADED" : "EMPTY";
  statusEl.className = `stat-val badge-pill ${state.loaded ? "bg-green" : "bg-yellow"}`;
  document.getElementById("statTotalUsers").textContent = state.users.length;
  document.getElementById("statTotalAlerts").textContent = state.alerts.length;
  document.getElementById("statLockedUsers").textContent = state.lockedIds.length;

  // Dashboard KPI cards
  document.getElementById("kpiUsers").textContent = state.users.length;
  document.getElementById("kpiRequests").textContent = state.requestCount;
  document.getElementById("kpiAlerts").textContent = state.alerts.length;
  document.getElementById("kpiLocked").textContent = state.lockedIds.length;
}

function renderDashboardClearance() {
  const container = document.getElementById("dashClearanceList");
  const meta = ROLE_META[state.selectedRole];
  const row = state.permissions[meta.rowIndex];
  if (!row) {
    container.innerHTML = `<div class="empty-cell">No permissions loaded yet.</div>`;
    return;
  }
  container.innerHTML = RESOURCES.map((res, idx) => {
    const allowed = row[idx] === 1;
    return `
      <div class="clearance-row">
        <span class="mono">${res}</span>
        <span class="status-badge ${allowed ? "status-ACTIVE" : "status-LOCKED"}">
          ${allowed ? "GRANTED" : "DENIED"}
        </span>
      </div>`;
  }).join("");
}

async function apiCall(url, method = "POST", body = null, loaderText = null) {
  if (loaderText) showLoader(loaderText);
  try {
    const opts = { method, headers: { "Content-Type": "application/json" } };
    if (body !== null) opts.body = JSON.stringify(body);
    const res = await fetch(url, opts);
    return await res.json();
  } catch (err) {
    showToast(`Bridge error: ${err.message}`, true);
    return { ok: false, error: err.message };
  } finally {
    if (loaderText) setTimeout(hideLoader, 200);
  }
}

// =========================================================
// OPTION 1: DATA LOADER
// =========================================================
async function loadAllData(withOverlay = true) {
  const data = await apiCall(
    "/api/load",
    "POST",
    null,
    withOverlay ? "Loading users, permissions, requests & rules in C++..." : null
  );
  if (!data.ok) {
    if (withOverlay) showToast(data.error || "Failed to load data", true);
    return;
  }

  state.loaded = true;
  state.users = data.users || [];
  state.permissions = data.permissions || [];
  state.history = data.history || [];
  state.requestCount = data.requestCount || 0;

  renderLoadSummary(data.summary || []);
  renderValidationConsole(data.logs || []);
  renderUsersTable();
  renderPermissionMatrix();
  renderDashboardClearance();
  renderUserDropdown();
  renderAccessHistory();
  updateTopStats();
  if (withOverlay) {
    showToast(`Loaded ${state.users.length} users & ${state.requestCount} requests from C++!`);
  }
}

function renderLoadSummary(summary) {
  const grid = document.getElementById("loadSummaryGrid");
  grid.innerHTML = summary
    .map(
      (item) => `
      <div class="neo-card summary-card bg-white">
        <div class="mono card-kicker">${item.file}</div>
        <div class="summary-nums">
          <span class="num-good">${item.loaded}</span> loaded /
          <span class="num-skip">${item.skipped}</span> skipped
        </div>
      </div>`
    )
    .join("");
}

function renderValidationConsole(logs) {
  const box = document.getElementById("validationConsole");
  if (!logs.length) {
    box.innerHTML = "&gt; No log output.";
    return;
  }
  box.innerHTML = logs
    .map((line) => {
      const cls = line.includes("skipped:")
        ? "log-warn"
        : line.includes("Cannot open")
        ? "log-err"
        : "log-ok";
      return `<div class="${cls}">&gt; ${escapeHtml(line)}</div>`;
    })
    .join("");
}

// =========================================================
// OPTIONS 2 & 3: USERS & RBAC MATRIX
// =========================================================
function renderUsersTable() {
  const tbody = document.getElementById("usersTableBody");
  document.getElementById("usersCountBadge").textContent = `${state.users.length} USERS`;
  if (!state.users.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-cell">No users loaded yet.</td></tr>`;
    return;
  }
  tbody.innerHTML = state.users
    .map((u) => {
      const status = u.locked ? "LOCKED" : "ACTIVE";
      const options = ROLES.map(
        (r) => `<option value="${r}" ${r === u.role ? "selected" : ""}>${r}</option>`
      ).join("");
      return `
        <tr>
          <td class="mono">${u.id}</td>
          <td>${escapeHtml(u.name)}</td>
          <td><span class="role-badge role-${u.role}">${u.role}</span></td>
          <td>
            <select class="inline-select" onchange="changeUserRole(${u.id}, this.value)">
              ${options}
            </select>
          </td>
          <td class="mono">${u.failedCount ?? 0}</td>
          <td class="mono">${u.riskScore ?? 0}</td>
          <td><span class="status-badge status-${status}">${status}</span></td>
        </tr>`;
    })
    .join("");
}

function renderPermissionMatrix() {
  const tbody = document.getElementById("matrixTableBody");
  if (!state.permissions.length) {
    tbody.innerHTML = `<tr><td colspan="6" class="empty-cell">No permissions loaded.</td></tr>`;
    return;
  }
  tbody.innerHTML = ROLES.map((role, rIdx) => {
    const row = state.permissions[rIdx] || [];
    const cells = RESOURCES.map((_, cIdx) => {
      const allowed = row[cIdx] === 1;
      return `<td class="${allowed ? "cell-grant" : "cell-deny"}">${allowed ? "GRANTED (1)" : "DENIED (0)"}</td>`;
    }).join("");
    return `<tr><td><span class="role-badge role-${role}">${role}</span></td>${cells}</tr>`;
  }).join("");
}

function openRegisterModal() {
  document.getElementById("regError").classList.add("hidden");
  document.getElementById("regId").value = "";
  document.getElementById("regName").value = "";
  document.getElementById("registerModal").classList.remove("hidden");
}

function closeRegisterModal() {
  document.getElementById("registerModal").classList.add("hidden");
}

async function submitRegisterUser() {
  const id = document.getElementById("regId").value.trim();
  const name = document.getElementById("regName").value.trim();
  const role = document.getElementById("regRole").value;
  const errBox = document.getElementById("regError");

  const data = await apiCall("/api/register", "POST", { id, name, role }, "Registering user in C++ backend...");
  if (!data.ok) {
    errBox.textContent = data.error || "Registration failed";
    errBox.classList.remove("hidden");
    return;
  }
  state.loaded = true;
  state.users = data.users || state.users;
  renderUsersTable();
  renderUserDropdown();
  updateTopStats();
  closeRegisterModal();
  showToast(data.message || "User registered!");
}

async function changeUserRole(userId, newRole) {
  const data = await apiCall("/api/changerole", "POST", { id: userId, role: newRole }, `Updating user ${userId} role in C++...`);
  if (!data.ok) {
    showToast(data.error || "Role update failed", true);
    return;
  }
  state.users = data.users || state.users;
  renderUsersTable();
  renderUserDropdown();
  showToast(data.message || "Role updated!");
}

// =========================================================
// OPTION 4: MANUAL ACCESS CHECK
// =========================================================
function renderUserDropdown() {
  const select = document.getElementById("checkUserSelect");
  if (!state.users.length) {
    select.innerHTML = `<option value="">-- Load data first --</option>`;
    return;
  }
  select.innerHTML = state.users
    .map((u) => `<option value="${u.id}">${u.id} — ${escapeHtml(u.name)} (${u.role})</option>`)
    .join("");
}

async function runManualAccessCheck() {
  const userId = document.getElementById("checkUserSelect").value;
  const resource = document.getElementById("checkResourceSelect").value;
  if (!userId) {
    showToast("Load data and select a user first!", true);
    return;
  }
  const data = await apiCall("/api/check", "POST", { userId, resource }, "Checking 2D RBAC matrix in C++...");
  if (!data.ok) {
    showToast(data.error || "Access check failed", true);
    return;
  }

  const area = document.getElementById("accessStampArea");
  const badge = document.getElementById("accessStampBadge");
  const reason = document.getElementById("accessStampReason");
  const isGrant = data.decision === "GRANTED";

  badge.textContent = isGrant ? "[ GRANTED ]" : "[ DENIED ]";
  badge.className = "stamp";
  void badge.offsetWidth; // replay comic slam animation
  badge.className = `stamp ${isGrant ? "stamp-granted" : "stamp-denied"}`;
  reason.textContent = `${data.userName} (${data.role}) → ${data.resource}: ${data.reason}`;
  area.classList.remove("hidden");

  state.history = data.history || [];
  renderAccessHistory();
}

function renderAccessHistory() {
  const feed = document.getElementById("accessHistoryFeed");
  document.getElementById("historyCountBadge").textContent = `${state.history.length} ENTRIES`;
  if (!state.history.length) {
    feed.innerHTML = `<div class="empty-cell">No manual access checks logged yet.</div>`;
    return;
  }
  feed.innerHTML = state.history
    .map((h) => {
      const cls = h.decision === "GRANTED" ? "status-ACTIVE" : "status-LOCKED";
      return `
        <div class="history-item">
          <div class="history-meta">
            <span class="mono">#${h.userId}</span> ${escapeHtml(h.userName)}
            <span class="role-badge role-${h.role}">${h.role}</span>
            → <code class="mono">${h.resource}</code>
          </div>
          <span class="status-badge ${cls}">${h.decision}</span>
        </div>`;
    })
    .join("");
}

// =========================================================
// OPTIONS 5 & 6: DETECTION & RISK LOCKOUT
// =========================================================
async function runDetectionEngine(triggerModal = true, withOverlay = true) {
  if (!state.loaded) {
    await loadAllData(false);
  }
  const data = await apiCall(
    "/api/detect",
    "POST",
    null,
    withOverlay ? "Running 3 C++ Detection Rules & Risk Engine..." : null
  );
  if (!data.ok) {
    if (withOverlay) showToast(data.error || "Detection failed", true);
    return;
  }

  state.users = data.users || [];
  state.alerts = data.alerts || [];
  state.lockedIds = data.lockedIds || [];
  state.requestCount = data.requestCount || state.requestCount;

  renderUsersTable();
  renderAlerts();
  renderRiskLeaderboard();
  updateTopStats();

  if (state.lockedIds.length > 0) {
    showMojoBanner();
    if (triggerModal) openMojoModal();
  }
  if (withOverlay) {
    showToast(`Detection complete: ${state.alerts.length} alerts, ${state.lockedIds.length} locked user(s).`);
  }
}

function renderAlerts() {
  const list = document.getElementById("alertsList");
  document.getElementById("alertsCountBadge").textContent = `${state.alerts.length} ALERTS`;
  if (!state.alerts.length) {
    list.innerHTML = `<div class="empty-cell">No suspicious alerts detected.</div>`;
    return;
  }
  list.innerHTML = state.alerts
    .map(
      (a) => `
      <div class="alert-card">
        <span class="tag sev-${a.severity}">${a.severity} (+${a.points})</span>
        <span class="tag bg-white">${a.ruleName}</span>
        <div>
          <strong>User #${a.userId}</strong> — ${escapeHtml(a.reason)}
        </div>
        <div class="mono" style="text-align:right; font-weight:900;">${a.time}</div>
      </div>`
    )
    .join("");
}

function renderRiskLeaderboard() {
  const board = document.getElementById("riskLeaderboard");
  if (!state.users.length) {
    board.innerHTML = `<div class="empty-cell">No users loaded.</div>`;
    return;
  }
  const sorted = [...state.users].sort((a, b) => b.riskScore - a.riskScore || a.id - b.id);
  board.innerHTML = sorted
    .map((u) => {
      const pct = Math.min(100, Math.round((u.riskScore / 10) * 100));
      const barCls = u.riskScore >= 10 ? "risk-danger" : u.riskScore >= 4 ? "risk-warn" : "risk-safe";
      const status = u.locked ? "LOCKED" : "ACTIVE";
      return `
        <div class="risk-row">
          <div>
            <div class="mono" style="font-weight:900;">#${u.id} ${escapeHtml(u.name)}</div>
            <span class="role-badge role-${u.role}">${u.role}</span>
          </div>
          <div class="risk-bar-track">
            <div class="risk-bar-fill ${barCls}" style="width:${pct}%"></div>
          </div>
          <div class="mono" style="font-weight:900; text-align:center;">${u.riskScore} / 10 pts</div>
          <div style="text-align:right;"><span class="status-badge status-${status}">${status}</span></div>
        </div>`;
    })
    .join("");
}

function showMojoBanner() {
  const banner = document.getElementById("mojoLockBanner");
  const detail = document.getElementById("mojoBannerDetail");
  const lockedNames = state.users
    .filter((u) => state.lockedIds.includes(u.id))
    .map((u) => `#${u.id} ${u.name} (Risk ${u.riskScore})`);
  detail.textContent = `Locked IDs saved to locked_users.txt: ${lockedNames.join(", ")}`;
  banner.classList.remove("hidden");

  const modalList = document.getElementById("mojoLockedList");
  modalList.innerHTML = lockedNames
    .map((label) => `<span class="status-badge status-LOCKED">${escapeHtml(label)}</span>`)
    .join("");
}

function openMojoModal() {
  document.getElementById("mojoModal").classList.remove("hidden");
}

function closeMojoModal() {
  document.getElementById("mojoModal").classList.add("hidden");
}

// =========================================================
// OPTIONS 7 & 8: SEARCH & SORT LAB
// =========================================================
async function runSearch(mode) {
  const inputMap = { id: "searchIdInput", name: "searchNameInput", locked: "searchLockedInput" };
  const query = document.getElementById(inputMap[mode]).value.trim();
  if (!query) {
    showToast("Enter a search value first!", true);
    return;
  }
  const data = await apiCall("/api/search", "POST", { mode, query }, `Running C++ ${mode} search...`);
  const out = document.getElementById("searchResultBox");
  if (!data.ok) {
    out.textContent = `> ERROR: ${data.error}`;
    return;
  }

  if (mode === "locked") {
    out.textContent =
      `> ALGORITHM : ${data.algorithm}\n` +
      `> SORTED LIST: [${(data.lockedIds || []).join(", ")}]\n` +
      `> STEPS      : ${data.steps}\n` +
      `> RESULT     : ${data.isLocked ? `LOCKED (found at index ${data.index})` : "NOT LOCKED (returned -1)"}`;
    return;
  }

  const matches = data.matches || [];
  if (!matches.length) {
    out.textContent =
      `> ALGORITHM  : ${data.algorithm}\n` +
      `> COMPARISONS: ${data.comparisons}\n` +
      `> RESULT     : Not found (-1)`;
    return;
  }
  const lines = matches.map(
    (u) => `  • ID ${u.id} | ${u.name} | ${u.role} | Failed: ${u.failedCount} | Risk: ${u.riskScore} | ${u.locked ? "LOCKED" : "ACTIVE"}`
  );
  out.textContent =
    `> ALGORITHM  : ${data.algorithm}\n` +
    `> COMPARISONS: ${data.comparisons}\n` +
    `> MATCHES (${matches.length}):\n` +
    lines.join("\n");
}

async function runSortUsers(key) {
  const data = await apiCall("/api/sort/users", "POST", { key }, `Running C++ Bubble Sort by ${key}...`);
  if (!data.ok) {
    showToast(data.error || "Sort failed", true);
    return;
  }
  const meta = document.getElementById("sortMeta");
  meta.textContent = `${data.algorithm} | Key: ${key.toUpperCase()} | Swaps: ${data.swaps}`;
  meta.classList.remove("hidden");

  const wrap = document.getElementById("sortResultWrap");
  const rows = (data.users || [])
    .map(
      (u) => `
      <tr>
        <td class="mono">${u.id}</td>
        <td>${escapeHtml(u.name)}</td>
        <td><span class="role-badge role-${u.role}">${u.role}</span></td>
        <td class="mono">${u.failedCount}</td>
        <td class="mono">${u.riskScore}</td>
      </tr>`
    )
    .join("");
  wrap.innerHTML = `
    <table class="neo-table">
      <thead><tr><th>ID</th><th>NAME</th><th>ROLE</th><th>FAILED</th><th>RISK</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
}

async function runSortAlerts() {
  const data = await apiCall("/api/sort/alerts", "POST", null, "Running C++ Alert Sort (Severity DESC, Time ASC)...");
  if (!data.ok) {
    showToast(data.error || "Sort alerts failed", true);
    return;
  }
  const meta = document.getElementById("sortMeta");
  meta.textContent = `${data.algorithm} | Swaps: ${data.swaps}`;
  meta.classList.remove("hidden");

  const wrap = document.getElementById("sortResultWrap");
  const rows = (data.alerts || [])
    .map(
      (a) => `
      <tr>
        <td><span class="tag sev-${a.severity}">${a.severity}</span></td>
        <td class="mono">${a.time}</td>
        <td class="mono">${a.ruleName}</td>
        <td class="mono">#${a.userId}</td>
      </tr>`
    )
    .join("");
  wrap.innerHTML = `
    <table class="neo-table">
      <thead><tr><th>SEVERITY</th><th>TIME</th><th>RULE</th><th>USER</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="4" class="empty-cell">No alerts to sort.</td></tr>'}</tbody>
    </table>`;
}

// =========================================================
// OPTION 9: 2D ACCESS HEATMAP
// =========================================================
async function loadHeatmap(withLoader = true) {
  const data = await apiCall(
    "/api/heatmap",
    "GET",
    null,
    withLoader ? "Calculating 5×6 Heatmap in C++..." : null
  );
  if (!data.ok) {
    showToast(data.error || "Heatmap failed", true);
    return;
  }
  const tbody = document.getElementById("heatmapBody");
  tbody.innerHTML = (data.resources || [])
    .map((resName, rIdx) => {
      const row = data.matrix[rIdx] || [];
      const offRow = data.offHours[rIdx] || [];
      const cells = row
        .map((val, bIdx) => {
          const isOff = offRow[bIdx];
          let cls = "heat-0";
          if (isOff) cls = "heat-off";
          else if (val >= 4) cls = "heat-4";
          else if (val === 3) cls = "heat-3";
          else if (val === 2) cls = "heat-2";
          else if (val === 1) cls = "heat-1";
          return `<td class="${cls}">${val}${isOff ? " ⚠" : ""}</td>`;
        })
        .join("");
      return `<tr><td>${resName}</td>${cells}</tr>`;
    })
    .join("");
}

// =========================================================
// OPTION 10: SECURITY REPORT
// =========================================================
async function exportReport() {
  const data = await apiCall("/api/report/export", "POST", null, "Writing security_report.txt in C++...");
  if (!data.ok) {
    showToast(data.error || "Report export failed", true);
    return;
  }
  document.getElementById("reportPathLabel").textContent = data.path;
  document.getElementById("reportPreview").textContent = data.content || "(Empty report)";
  showToast("security_report.txt generated by C++!");
}

async function openReportFile() {
  const data = await apiCall("/api/report/open", "POST");
  if (!data.ok) {
    showToast(data.error || "Could not open report file", true);
  } else {
    showToast("Opened security_report.txt!");
  }
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
