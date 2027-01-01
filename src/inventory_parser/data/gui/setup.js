let eventsBound = false;
let startupUpdateChecked = false;

let prefsLoaded = false;

async function initApp() {
  resetUI();
  fillThemeSelect($("guiTheme"), state.guiTheme);
  applyGuiTheme(state.guiTheme);
  bindEvents();
  syncOutputFormatChips();
  if (!state.expansionChoices.length) fillExpansionSelect();
  refreshUI();

  if (!window.pywebview || !pywebview.api) return;
  if (prefsLoaded) return;
  prefsLoaded = true;

  try {
    const info = await api("get_version");
    $("versionBadge").textContent = `v${info.version}`;
    if (info.logoDataUri) {
      $("logo").src = info.logoDataUri;
      const favicon = $("favicon");
      if (favicon) favicon.href = info.logoDataUri;
    }
  } catch (_) {
    $("versionBadge").textContent = "";
  }

  try {
    const prefs = await api("get_gui_prefs");
    if (prefs && prefs.expansions && prefs.expansions.length) {
      state.expansionChoices = prefs.expansions;
    }
    // Prefer the last saved expansion; fall back to newest non-WIP default.
    const saved =
      (prefs && prefs.targetExpansion) ||
      (prefs && prefs.defaultTargetExpansion) ||
      state.targetExpansion;
    state.targetExpansion = saved;
    fillExpansionSelect();
    await setTargetExpansion(state.targetExpansion, { persist: false });
    state.gearMode = normalizeGearMode(
      (prefs && prefs.gearMode) || (prefs && prefs.defaultGearMode) || state.gearMode
    );
    fillGearModeSelect();
    await setGearMode(state.gearMode, { persist: false });
    if (prefs && prefs.outputFormat) {
      await setOutputFormat(prefs.outputFormat, { persist: false });
    }
    if (prefs && prefs.guiTheme) {
      await setGuiTheme(prefs.guiTheme, { persist: false });
    }
  } catch (_) {
    /* defaults already applied */
    fillExpansionSelect();
    fillGearModeSelect();
    prefsLoaded = false;
  }

  void loadTierColorPanel();
  void checkForUpdatesOnStartup();
}

function startWindowDrag(event) {
  if (event.button !== 0) return;
  if (event.target.closest("button, a, input, select, textarea, label")) return;
  event.preventDefault();
  void api("start_window_drag");
}

function bindEvents() {
  if (eventsBound) return;
  eventsBound = true;

  const header = document.querySelector(".app-header");
  if (header) header.addEventListener("mousedown", startWindowDrag);

  $("guiTheme").addEventListener("change", () => setGuiTheme($("guiTheme").value));

  $("helpBtn").addEventListener("click", (e) => {
    e.stopPropagation();
    $("helpMenu").classList.toggle("hidden");
  });
  document.addEventListener("click", () => $("helpMenu").classList.add("hidden"));
  $("helpMenu").addEventListener("click", (e) => e.stopPropagation());

  $("helpManual").addEventListener("click", () => {
    $("helpMenu").classList.add("hidden");
    openUserManual();
  });
  $("helpTiers").addEventListener("click", () => {
    $("helpMenu").classList.add("hidden");
    showHelpTiers();
  });
  $("helpUpdates").addEventListener("click", () => {
    $("helpMenu").classList.add("hidden");
    checkForUpdates();
  });
  $("helpClearCache").addEventListener("click", () => {
    $("helpMenu").classList.add("hidden");
    showClearCacheConfirm();
  });
  $("helpViewLog").addEventListener("click", async () => {
    $("helpMenu").classList.add("hidden");
    try {
      const result = await api("open_last_report_log");
      if (!result || !result.ok) {
        showToast((result && result.error) || "Could not open last_report.log.", true);
      }
    } catch (err) {
      showToast(String(err.message || err), true);
    }
  });
  $("helpAbout").addEventListener("click", async () => {
    $("helpMenu").classList.add("hidden");
    showAbout();
  });

  $("btnFolder").addEventListener("click", browseFolder);
  $("rosterList").addEventListener("dragover", onRosterDragOver);
  $("rosterList").addEventListener("drop", (e) => e.preventDefault());
  $("btnUp").addEventListener("click", () => moveRoster(-1));
  $("btnDown").addEventListener("click", () => moveRoster(1));
  $("btnRemove").addEventListener("click", removeSelected);
  $("btnClear").addEventListener("click", clearAll);
  $("btnBrowse").addEventListener("click", browseOutput);
  $("btnGenerate").addEventListener("click", generateReport);
  $("btnCancelGenerate").addEventListener("click", cancelGenerate);
  $("btnResetTierColors").addEventListener("click", resetTierColorsFromPanel);

  $("targetExpansion").addEventListener("change", () => {
    void setTargetExpansion($("targetExpansion").value);
  });
  $("gearMode").addEventListener("change", () => {
    void setGearMode($("gearMode").value);
  });
  $("includeAnniversary").addEventListener("change", () => {
    state.includeAnniversary = $("includeAnniversary").checked;
  });
  $("tabAugOptions").addEventListener("click", () => setOptionsTab("options"));
  $("tabAdvancedWeights").addEventListener("click", () => setOptionsTab("advanced"));
  bindAdvancedWeightsTip();
  $("useWeightOverrides").addEventListener("change", () => {
    state.useWeightOverrides = $("useWeightOverrides").checked;
    renderWeightGrid();
    syncOptionsTabs(state.roster.length === 1);
  });
  $("btnResetWeights").addEventListener("click", () => { void resetWeightDefaults(); });
  OUTPUT_FORMATS.forEach((fmt) => {
    const chip = $(`chipFormat${fmt[0].toUpperCase()}${fmt.slice(1)}`);
    if (!chip) return;
    chip.addEventListener("click", () => {
      void setOutputFormat(fmt);
    });
  });
}


function basename(p) {
  const parts = p.replace(/\\/g, "/").split("/");
  return parts[parts.length - 1] || p;
}

function bootApp() {
  void initApp();
}

window.initApp = initApp;
document.addEventListener("DOMContentLoaded", bootApp);
window.addEventListener("pywebviewready", bootApp);
if (document.readyState !== "loading") bootApp();
