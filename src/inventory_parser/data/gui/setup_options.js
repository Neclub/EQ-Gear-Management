function syncOutputFormatChips() {
  OUTPUT_FORMATS.forEach((fmt) => {
    const chip = $(`chipFormat${fmt[0].toUpperCase()}${fmt.slice(1)}`);
    if (chip) toggleChip(chip, state.outputFormat === fmt);
  });
}

function buildingStatusText() {
  if (state.outputFormat === "html") return "Building HTML…";
  if (state.outputFormat === "excel") return "Building workbook…";
  return "Building workbook and HTML…";
}

async function setOutputFormat(format, { persist = true } = {}) {
  if (!OUTPUT_FORMATS.includes(format)) return;
  state.outputFormat = format;
  syncOutputFormatChips();
  if (!persist) return;
  try {
    const result = await api("set_output_format", format);
    if (result && result.outputFormat) state.outputFormat = result.outputFormat;
    syncOutputFormatChips();
  } catch (_) {
    /* preference save is best-effort */
  }
}

function fillExpansionSelect() {
  const sel = $("targetExpansion");
  if (!sel) return;
  const choices = state.expansionChoices.length
    ? state.expansionChoices
    : [{ name: "Favors of Fortune", label: "Favors of Fortune (2026)", wip: false }];
  // Build options via DOM so apostrophes in names (e.g. Laurion's Song) stay exact.
  sel.innerHTML = "";
  choices.forEach((entry) => {
    const opt = document.createElement("option");
    opt.value = entry.name;
    opt.textContent = entry.label;
    sel.appendChild(opt);
  });
  const names = new Set(choices.map((c) => c.name));
  if (!names.has(state.targetExpansion)) {
    state.targetExpansion = choices.find((c) => !c.wip)?.name || choices[0].name;
  }
  sel.value = state.targetExpansion;
}

function targetAllowsAugOptions(name) {
  const choices = state.expansionChoices || [];
  const entry = choices.find((c) => c.name === name);
  if (entry && typeof entry.augOptions === "boolean") {
    return entry.augOptions;
  }
  // Fallback: choices are newest-first; Laurion's Song and earlier indices qualify.
  const min = "Laurion's Song";
  const names = choices.map((c) => c.name);
  const ti = names.indexOf(name);
  const mi = names.indexOf(min);
  if (ti < 0 || mi < 0) return true;
  return ti <= mi;
}

async function setTargetExpansion(name, { persist = true } = {}) {
  if (!name) return;
  state.targetExpansion = name;
  const sel = $("targetExpansion");
  if (sel && sel.value !== name) sel.value = name;
  if (persist) {
    try {
      const result = await api("set_target_expansion", name);
      if (result && result.targetExpansion) {
        state.targetExpansion = result.targetExpansion;
        if (sel) sel.value = result.targetExpansion;
      }
    } catch (_) {
      /* preference save is best-effort */
    }
  }
  // Refresh Gear tier color labels so buckets match the selected expansion.
  await loadTierColorPanel();
  syncSlot2Options();
}

function normalizeGearMode(value) {
  const text = String(value || "").trim().toLowerCase();
  if (text === "group" || text === "f2p" || text === "raid") return text;
  return "raid";
}

function fillGearModeSelect() {
  const sel = $("gearMode");
  if (!sel) return;
  sel.value = normalizeGearMode(state.gearMode);
}

async function setGearMode(mode, { persist = true } = {}) {
  const normalized = normalizeGearMode(mode);
  state.gearMode = normalized;
  const sel = $("gearMode");
  if (sel && sel.value !== normalized) sel.value = normalized;
  if (persist) {
    try {
      const result = await api("set_gear_mode", normalized);
      if (result && result.gearMode) {
        state.gearMode = normalizeGearMode(result.gearMode);
        if (sel) sel.value = state.gearMode;
      }
    } catch (_) {
      /* preference save is best-effort */
    }
  }
  refreshUI();
  void loadTierColorPanel();
}


function themeId(value) {
  return THEME_OPTIONS.some(([id]) => id === value) ? value : "current";
}

function fillThemeSelect(select, value) {
  if (!select) return;
  select.innerHTML = THEME_OPTIONS.map(([id, label]) =>
    `<option value="${id}">${label}</option>`
  ).join("");
  select.value = themeId(value);
}

function applyGuiTheme(id) {
  const theme = themeId(id);
  state.guiTheme = theme;
  document.documentElement.dataset.theme = theme;
  const select = $("guiTheme");
  if (select && select.value !== theme) select.value = theme;
}

async function setGuiTheme(id, { persist = true } = {}) {
  applyGuiTheme(id);
  if (!persist) return;
  try {
    const result = await api("set_gui_theme", state.guiTheme);
    if (result && result.guiTheme) applyGuiTheme(result.guiTheme);
  } catch (_) {
    /* preference save is best-effort */
  }
}


function hideInfoBubble() {
  const bubble = $("infoBubble");
  if (bubble) bubble.classList.add("hidden");
}

function bindAdvancedWeightsTip() {
  const wrap = $("tabAdvancedWeightsWrap");
  if (!wrap || wrap.dataset.tipBound) return;
  wrap.dataset.tipBound = "1";
  wrap.addEventListener("mouseenter", () => {
    if (!wrap.classList.contains("show-tip")) return;
    let bubble = $("infoBubble");
    if (!bubble) {
      bubble = document.createElement("div");
      bubble.id = "infoBubble";
      bubble.className = "info-bubble hidden";
      document.body.appendChild(bubble);
    }
    bubble.textContent = wrap.dataset.tip || "Only used for single characters.";
    bubble.classList.remove("hidden");
    const r = wrap.getBoundingClientRect();
    bubble.style.left = `${Math.round(r.left + r.width / 2)}px`;
    bubble.style.top = `${Math.round(r.bottom + 8)}px`;
  });
  wrap.addEventListener("mouseleave", hideInfoBubble);
}

function syncSlot2Options() {
  const wrap = $("slot2Options");
  if (!wrap) return;
  const allowAugOptions = targetAllowsAugOptions(state.targetExpansion);
  const show =
    !!state.includeSlot2 &&
    !!state.filePaths.length &&
    allowAugOptions;
  wrap.classList.toggle("hidden", !show);
  if (!allowAugOptions) {
    state.includeAnniversary = false;
    const cb = $("includeAnniversary");
    if (cb) cb.checked = false;
    if (state.optionsTab === "advanced") {
      state.optionsTab = "options";
      state.useWeightOverrides = false;
      state.weightDefaults = null;
      state.weightEdits = null;
      state.weightsClassKey = null;
    }
  }
  syncOptionsTabs(state.roster.length === 1);
}

function setOptionsTab(tab) {
  const single = state.roster.length === 1;
  if (tab === "advanced" && !single) tab = "options";
  state.optionsTab = tab;
  syncOptionsTabs(single);
  if (tab === "advanced") void ensureWeightDefaultsLoaded();
}

function syncOptionsTabs(single) {
  const tabOptions = $("tabAugOptions");
  const tabAdvanced = $("tabAdvancedWeights");
  const paneOptions = $("paneAugOptions");
  const paneAdvanced = $("paneAdvancedWeights");
  const hint = $("advancedWeightsHint");
  if (!tabOptions || !tabAdvanced || !paneOptions || !paneAdvanced) return;

  if (!single && state.optionsTab === "advanced") {
    state.optionsTab = "options";
    state.useWeightOverrides = false;
    state.weightDefaults = null;
    state.weightEdits = null;
    state.weightsClassKey = null;
  }

  tabAdvanced.disabled = !single || state.generating || !state.includeSlot2;
  const useOv = $("useWeightOverrides");
  if (useOv) {
    useOv.disabled = !single || state.generating || !state.includeSlot2;
    useOv.checked = state.useWeightOverrides && single;
  }
  const resetBtn = $("btnResetWeights");
  if (resetBtn) {
    resetBtn.disabled = !single || state.generating || !state.useWeightOverrides;
  }
  const onAdvanced = state.optionsTab === "advanced" && single && state.includeSlot2;
  tabOptions.classList.toggle("on", !onAdvanced);
  tabAdvanced.classList.toggle("on", onAdvanced);
  tabOptions.setAttribute("aria-selected", String(!onAdvanced));
  tabAdvanced.setAttribute("aria-selected", String(onAdvanced));
  const tipWrap = $("tabAdvancedWeightsWrap");
  if (tipWrap) {
    const showMultiTip = !single && state.includeSlot2 && state.filePaths.length;
    tipWrap.classList.toggle("show-tip", showMultiTip);
    if (showMultiTip) {
      tipWrap.dataset.tip = "Only used for single characters.";
    } else {
      delete tipWrap.dataset.tip;
      hideInfoBubble();
    }
  }
  paneOptions.classList.toggle("hidden", onAdvanced);
  paneAdvanced.classList.toggle("hidden", !onAdvanced);
  if (hint) {
    hint.textContent = single
      ? "Edit class default scoring weights for this file. 0-10"
      : "Available with exactly one character on the roster.";
  }
  if (onAdvanced) void ensureWeightDefaultsLoaded();
  scheduleFitSetupWindow();
}

async function ensureWeightDefaultsLoaded() {
  if (state.optionsTab !== "advanced" || state.roster.length !== 1) return;
  const entry = state.roster[0];
  const classKey = entry.classAbbr || "";
  if (state.weightsClassKey === classKey && state.weightDefaults && state.weightEdits) {
    renderWeightGrid();
    return;
  }
  try {
    const info = await api("get_class_weight_defaults", classKey || null, null);
    state.weightDefaults = info;
    state.weightEdits = { ...(info.weights || {}) };
    state.weightsClassKey = classKey;
    renderWeightGrid();
  } catch (err) {
    showToast(String(err.message || err), true);
  }
}

function renderWeightGrid() {
  const grid = $("weightGrid");
  const meta = $("advancedWeightsMeta");
  if (!grid || !meta) return;
  const info = state.weightDefaults;
  if (!info) {
    meta.textContent = "Loading defaults…";
    grid.innerHTML = "";
    return;
  }
  const cls = info.classAbbr || "unknown";
  const role = info.role || "—";
  meta.innerHTML = `Profile: <strong>${escapeHtml(info.profileLabel || info.profile)}</strong>
    · Class: <strong>${escapeHtml(cls)}</strong>
    · Role: <strong>${escapeHtml(role)}</strong>`;
  const labels = info.labels || {};
  const edits = state.weightEdits || {};
  const keys = Object.keys(info.weights || {});
  grid.innerHTML = "";
  keys.forEach((key) => {
    const row = document.createElement("label");
    row.className = "weight-row";
    const label = labels[key] || key;
    const val = edits[key] != null ? edits[key] : 0;
    row.innerHTML = `<span title="${escapeAttr(key)}">${escapeHtml(label)}</span>
      <input type="number" step="0.1" data-stat="${escapeAttr(key)}" value="${escapeAttr(val)}">`;
    const input = row.querySelector("input");
    input.disabled = !state.useWeightOverrides || state.generating;
    input.addEventListener("change", () => {
      const n = Number(input.value);
      if (!Number.isFinite(n)) return;
      state.weightEdits = state.weightEdits || {};
      state.weightEdits[key] = n;
    });
    grid.appendChild(row);
  });
  scheduleFitSetupWindow();
}

async function resetWeightDefaults() {
  if (state.optionsTab !== "advanced" || state.roster.length !== 1) return;
  state.weightsClassKey = null;
  await ensureWeightDefaultsLoaded();
  const status = $("advancedResetStatus");
  if (!status) return;
  status.textContent = "Weights reset to class defaults";
  status.classList.add("on");
  clearTimeout(resetWeightDefaults._timer);
  resetWeightDefaults._timer = setTimeout(() => {
    status.classList.remove("on");
  }, 2200);
}


async function loadTierColorPanel() {
  const grid = $("tierColorGrid");
  if (!grid) return;
  let data;
  try {
    data = await api("tier_legend", state.targetExpansion, state.gearMode);
  } catch (_) {
    return;
  }
  renderTierColorPanel(data);
}

function renderTierColorPanel(data) {
  const grid = $("tierColorGrid");
  const resetBtn = $("btnResetTierColors");
  if (!grid) return;
  const rows = data && data.rows ? data.rows : [];
  grid.innerHTML = rows.map((r) => {
    const key = escapeHtml(r.key);
    const hex = escapeHtml(String(r.color || "").toLowerCase());
    const label = escapeHtml(r.label || "");
    return `
      <div class="tier-color-item">
        <input type="color" class="legend-swatch-input" data-tier-key="${key}"
          value="#${hex}" title="Change color for ${label}" aria-label="Color for ${label}">
        <span class="tier-color-label">${label}</span>
      </div>`;
  }).join("");
  if (resetBtn) resetBtn.disabled = !data.isCustom;
  grid.querySelectorAll(".legend-swatch-input").forEach((input) => {
    input.addEventListener("change", async () => {
      const key = input.getAttribute("data-tier-key");
      if (!key) return;
      try {
        const result = await api(
          "set_tier_color", key, input.value, state.targetExpansion, state.gearMode
        );
        applyTierColorPanelResult(result);
      } catch (err) {
        showToast(err && err.message ? err.message : String(err), true);
      }
    });
  });
}

function applyTierColorPanelResult(result) {
  if (!result || !result.rows) return;
  renderTierColorPanel(result);
}

async function resetTierColorsFromPanel() {
  try {
    const result = await api("reset_tier_colors", state.targetExpansion, state.gearMode);
    applyTierColorPanelResult(result);
  } catch (err) {
    showToast(err && err.message ? err.message : String(err), true);
  }
}
