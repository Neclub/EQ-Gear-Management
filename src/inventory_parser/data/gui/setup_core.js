/* EQ Gear Management — HTML setup page */

const state = {
  filePaths: [],
  roster: [],
  selectedRoster: new Set(),
  includeSpells: false,
  includeAchievements: false,
  includeSlot2: true,
  includeType5: true,
  includeType18: true,
  includeRaidBis: true,
  includeAnniversary: false,
  optionsTab: "options",
  useWeightOverrides: false,
  weightDefaults: null,
  weightEdits: null,
  weightsClassKey: null,
  outputFormat: "both",
  guiTheme: "current",
  targetExpansion: "Favors of Fortune",
  gearMode: "raid",
  expansionChoices: [],
  generating: false,
};

const THEME_OPTIONS = [
  ["current", "Default"],
  ["classic", "Classic EQ"],
  ["velious", "Velious"],
  ["luclin", "Luclin"],
  ["planes", "Planes"],
  ["leather", "Leather"],
  ["stone", "Stone"],
  ["emerald", "Emerald"],
  ["crimson", "Crimson"],
  ["brass", "Brass"],
];

const OUTPUT_FORMATS = ["excel", "html", "both"];
const DEFAULT_WINDOW_WIDTH = 982;
const DEFAULT_WINDOW_HEIGHT = 765;

const $ = (id) => document.getElementById(id);

function api(method, ...args) {
  if (!window.pywebview || !pywebview.api || !pywebview.api[method]) {
    return Promise.reject(new Error("App API not available."));
  }
  return Promise.resolve(pywebview.api[method](...args));
}

function showToast(message, isError = false) {
  const el = $("toast");
  el.textContent = message;
  el.classList.toggle("error", isError);
  el.classList.remove("hidden");
  clearTimeout(showToast._timer);
  const ms = isError ? 4500 : 2200;
  showToast._timer = setTimeout(() => el.classList.add("hidden"), ms);
}

function errorText(err) {
  if (err == null) return "";
  if (typeof err === "string") return err.trim();
  if (err && err.message) return String(err.message).trim();
  return String(err).trim();
}

function showErrorDialog(message, title = "Error") {
  const text = errorText(message);
  if (!text) return;
  showModal(`
    <div class="modal">
      <div class="modal-header"><h2>${escapeHtml(title)}</h2></div>
      <div class="modal-body">
        <p class="error-dialog-message">${escapeHtml(text)}</p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-primary" id="modalClose">OK</button>
      </div>
    </div>`);
  const closeBtn = $("modalClose");
  if (closeBtn) {
    closeBtn.addEventListener("click", closeModal);
    closeBtn.focus();
  }
}

function showModal(html) {
  $("modalRoot").innerHTML = `<div class="modal-backdrop" id="modalBackdrop">${html}</div>`;
  const backdrop = $("modalBackdrop");
  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) closeModal();
  });
  const modalHeader = document.querySelector("#modalRoot .modal-header");
  if (modalHeader) modalHeader.addEventListener("mousedown", startWindowDrag);
}

function closeModal() {
  $("modalRoot").innerHTML = "";
}

async function fitWindowTo(size) {
  if (!size) return;
  const availW = screen.availWidth || screen.width || 0;
  const availH = screen.availHeight || screen.height || 0;
  if (
    availW &&
    availH &&
    window.outerWidth >= availW - 16 &&
    window.outerHeight >= availH - 16
  ) {
    return;
  }
  try {
    await api("fit_window", size.width, size.height);
  } catch (_) {
    /* window resize is best-effort outside pywebview */
  }
}

function folderPickerNeededSize() {
  const modal = document.querySelector("#modalRoot .modal");
  const list = $("pickerList");
  if (!modal || !list) return null;
  const header = modal.querySelector(".modal-header");
  const footer = modal.querySelector(".modal-footer");
  const filter = modal.querySelector(".picker-filter");
  const toolbar = modal.querySelector(".modal-body .toolbar");
  const labels = modal.querySelectorAll(".modal-body .field-label");
  let labelH = 0;
  labels.forEach((el) => { labelH += el.offsetHeight; });
  const chrome =
    (header ? header.offsetHeight : 0) +
    (footer ? footer.offsetHeight : 0) +
    (filter ? filter.offsetHeight : 0) +
    (toolbar ? toolbar.offsetHeight : 0) +
    labelH +
    56;
  const frame = Math.max(0, (window.outerHeight || 0) - (window.innerHeight || 0)) || 72;
  const availH = screen.availHeight || screen.height || 1080;
  return {
    width: Math.max(DEFAULT_WINDOW_WIDTH, Math.ceil((modal.scrollWidth || 600) + 64)),
    height: Math.min(availH, Math.ceil(chrome + list.scrollHeight + frame)),
  };
}

function columnContentHeight(el) {
  if (!el) return 0;
  const style = getComputedStyle(el);
  const gap = parseFloat(style.rowGap || style.gap) || 0;
  const kids = [...el.children].filter((c) => !c.classList.contains("hidden"));
  let h = 0;
  kids.forEach((child, i) => {
    h += Math.max(child.scrollHeight, child.offsetHeight);
    if (i) h += gap;
  });
  return h;
}

function setupNeededSize() {
  const app = $("app");
  if (!app) return null;
  const header = document.querySelector(".app-header");
  const action = document.querySelector(".action-bar");
  const settings = document.querySelector(".settings-column");
  const appStyle = getComputedStyle(app);
  const padY =
    (parseFloat(appStyle.paddingTop) || 0) + (parseFloat(appStyle.paddingBottom) || 0);
  const gap = parseFloat(appStyle.rowGap || appStyle.gap) || 0;
  const workspaceH = Math.max(columnContentHeight(settings), 280);
  const inner =
    (header ? header.offsetHeight : 0) +
    workspaceH +
    (action ? action.offsetHeight : 0) +
    padY +
    gap * 2 +
    8;
  const frame = Math.max(0, (window.outerHeight || 0) - (window.innerHeight || 0)) || 72;
  const availH = screen.availHeight || screen.height || 1080;
  return {
    width: Math.max(DEFAULT_WINDOW_WIDTH, window.outerWidth || DEFAULT_WINDOW_WIDTH),
    height: Math.min(availH, Math.ceil(inner + frame)),
  };
}

function rosterNeededSize() {
  const list = $("rosterList");
  const shell = $("rosterShell");
  if (!list || !shell || !state.roster.length) return null;
  const overflow = list.scrollHeight - shell.clientHeight;
  if (overflow <= 8) return null;
  const frame = Math.max(0, (window.outerHeight || 0) - (window.innerHeight || 0)) || 72;
  const availH = screen.availHeight || screen.height || 1080;
  return {
    width: Math.max(DEFAULT_WINDOW_WIDTH, window.outerWidth || DEFAULT_WINDOW_WIDTH),
    height: Math.min(availH, Math.ceil((window.innerHeight || DEFAULT_WINDOW_HEIGHT) + overflow + frame)),
  };
}

function fitSetupWindow() {
  const setup = setupNeededSize();
  const roster = rosterNeededSize();
  const size = {
    width: Math.max(setup?.width || 0, roster?.width || 0, DEFAULT_WINDOW_WIDTH),
    height: Math.max(setup?.height || 0, roster?.height || 0, DEFAULT_WINDOW_HEIGHT),
  };
  return fitWindowTo(size);
}

let fitSetupTimer = 0;
function scheduleFitSetupWindow() {
  clearTimeout(fitSetupTimer);
  fitSetupTimer = setTimeout(() => {
    void fitSetupWindow();
  }, 16);
}

function resetUI() {
  closeModal();
  const helpMenu = $("helpMenu");
  if (helpMenu) helpMenu.classList.add("hidden");
  clearTimeout(showToast._timer);
  const toast = $("toast");
  if (toast) toast.classList.add("hidden");
}

function toggleChip(el, on) {
  el.classList.toggle("on", on);
}

function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
  );
}

function escapeAttr(s) {
  return escapeHtml(s).replace(/`/g, "&#96;");
}

function formatElapsed(seconds) {
  const s = Number(seconds);
  if (!Number.isFinite(s) || s < 0) return "";
  if (s < 60) return `${s.toFixed(1)}s`;
  const m = Math.floor(s / 60);
  const rem = Math.round(s % 60);
  return `${m}m ${String(rem).padStart(2, "0")}s`;
}

function showGenProgress(fraction, message) {
  const wrap = $("genProgress");
  const bar = $("genProgressBar");
  if (!wrap || !bar) return;
  const pct = Math.max(0, Math.min(100, Math.round((Number(fraction) || 0) * 1000) / 10));
  wrap.classList.remove("hidden");
  wrap.setAttribute("aria-hidden", "false");
  wrap.setAttribute("aria-valuenow", String(Math.round(pct)));
  bar.style.width = `${pct}%`;
  if (message) {
    $("status").textContent = message;
    $("status").classList.remove("ok");
  }
}

function hideGenProgress() {
  const wrap = $("genProgress");
  const bar = $("genProgressBar");
  if (wrap) {
    wrap.classList.add("hidden");
    wrap.setAttribute("aria-hidden", "true");
    wrap.setAttribute("aria-valuenow", "0");
  }
  if (bar) bar.style.width = "0%";
}

