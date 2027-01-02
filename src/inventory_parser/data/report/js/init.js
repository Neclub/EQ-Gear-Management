function updatePanelContent(panel, section) {
  panel.innerHTML = "";
  if (section.type === "gear_matrix") {
    updateGearMatrixContent(panel, section, section.id === "gear_t_level");
  } else if (section.type === "tradeskills") {
    updateTradeskillsContent(panel, section);
  } else if (section.data && section.data.group) {
    updateAchievementGroupsContent(panel, section);
  } else if (section.type === "heroic_aas") {
    updateHeroicAasContent(panel, section);
  } else if (section.id === "spell_list") {
    updateMissingSpellsContent(panel, section);
  } else if (section.id === "missing_useful_spells") {
    updateMissingUsefulSpellsContent(panel, section);
  } else if (section.type === "table") {
    updateTableContent(panel, section);
  } else if (section.type === "missing_runes") {
    updateMissingRunesContent(panel, section);
  } else if (section.type === "missing_ores") {
    updateMissingOresContent(panel, section);
  } else if (section.type === "rune_inventory") {
    updateRuneInventoryContent(panel, section);
  } else if (section.type === "slot2_augs") {
    updateSlot2AugsContent(panel, section);
  } else if (section.type === "type5_augs") {
    updateType5AugsContent(panel, section);
  } else if (section.type === "type18_augs") {
    updateType18AugsContent(panel, section);
  } else if (section.type === "raid_bis") {
    updateRaidBisContent(panel, section);
  }
}

function refreshContent() {
  hideItemInspectCard();
  if (typeof hideRuneNeedTooltip === "function") hideRuneNeedTooltip();
  const section = activeSection();
  const panel = document.getElementById("panel-" + state.activeTab);
  if (section && panel) updatePanelContent(panel, section);
  updateTierLegend();
}

function renderActivePanel() {
  refreshContent();
  updateToolbar();
}

function navGroupStartsExpanded(group) {
  return group.items.some(({ idx }) => idx === 0);
}

function syncNavActive() {
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.classList.toggle("active", Number(btn.dataset.idx) === state.activeTab);
  });
  document.querySelectorAll(".nav-group").forEach((group) => {
    group.classList.toggle("has-active", Boolean(group.querySelector(".nav-btn.active")));
  });
}

function toggleNavGroup(group) {
  group.classList.toggle("collapsed");
  const expanded = !group.classList.contains("collapsed");
  const toggle = group.querySelector(".nav-group-toggle");
  if (toggle) toggle.setAttribute("aria-expanded", expanded ? "true" : "false");
}

function groupedNavEntries() {
  const byId = new Map(REPORT.sections.map((section, idx) => [section.id, { section, idx }]));
  const used = new Set();
  const groups = [];
  for (const spec of REPORT.navGroups || []) {
    const items = (spec.sectionIds || [])
      .map((id) => byId.get(id))
      .filter(Boolean);
    items.forEach((item) => used.add(item.section.id));
    if (items.length) groups.push({ ...spec, items });
  }
  const leftovers = REPORT.sections
    .map((section, idx) => ({ section, idx }))
    .filter((item) => !used.has(item.section.id));
  if (leftovers.length) {
    groups.push({
      id: "other",
      title: "Other",
      icon: "icon-chest",
      items: leftovers,
    });
  }
  return groups;
}

function setActiveTab(idx) {
  state.activeTab = idx;
  document.querySelectorAll(".panel").forEach((p, i) => p.classList.toggle("active", i === idx));
  syncNavActive();
  renderActivePanel();
}

function syncCharacterChips() {
  const filters = state.characterFilters || [];
  const allActive = filters.length === 0;
  const container = document.getElementById("characterFilter");
  if (container) container.classList.toggle("has-filter", !allActive);
  document.querySelectorAll(".char-chip").forEach((chip) => {
    const key = chip.dataset.key;
    const active = key === "all" ? allActive : filters.includes(key);
    chip.classList.toggle("active", active);
  });
}

function setCharacterFilter(key) {
  if (key === "all") {
    state.characterFilters = [];
  } else {
    const filters = state.characterFilters || [];
    const idx = filters.indexOf(key);
    if (idx >= 0) filters.splice(idx, 1);
    else filters.push(key);
    state.characterFilters = filters;
  }
  syncCharacterChips();
  refreshContent();
}

function initCharacterFilter() {
  const container = document.getElementById("characterFilter");
  const characters = REPORT.meta.characters || [];
  characters.forEach((character, idx) => {
    const chip = el("button", "char-chip");
    chip.type = "button";
    chip.dataset.key = character.name;
    chip.dataset.idx = String(idx);
    const label = filterChipLabel(character, characters);
    const dumpBits = [];
    if (character.dumpExportedAt) dumpBits.push("Exported " + character.dumpExportedAt);
    if (character.dumpAgeLabel) dumpBits.push(character.dumpAgeLabel);
    if (character.dumpStale) dumpBits.push("stale dump");
    chip.title = dumpBits.length ? label + " · " + dumpBits.join(" · ") : label;
    if (character.dumpStale) chip.classList.add("stale");
    chip.appendChild(el("span", "char-chip-name", character.shortName || character.name));
    const meta = el("span", "char-chip-meta");
    const abbr = String(character.classAbbr || "").trim().toUpperCase();
    if (abbr) meta.appendChild(el("span", "char-chip-class", abbr));
    if (character.dumpAgeLabel) {
      const age = el("span", "char-chip-age", character.dumpAgeLabel);
      if (character.dumpStale) age.classList.add("stale");
      meta.appendChild(age);
    }
    if (meta.childNodes.length) chip.appendChild(meta);
    const color = charColor(idx);
    chip.style.borderColor = color.border;
    chip.addEventListener("click", () => setCharacterFilter(character.name));
    container.appendChild(chip);
  });
  const allChip = el("button", "char-chip");
  allChip.type = "button";
  allChip.dataset.key = "all";
  allChip.dataset.idx = "all";
  allChip.textContent = "All";
  allChip.addEventListener("click", () => setCharacterFilter("all"));
  container.appendChild(allChip);
  syncCharacterChips();
}

function cssToken(name, fallback) {
  const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return value || fallback;
}

function measureTextWidth(text, font) {
  const canvas = measureTextWidth.canvas || (measureTextWidth.canvas = document.createElement("canvas"));
  const ctx = canvas.getContext("2d");
  if (!ctx) return text.length * 8;
  ctx.font = font;
  return ctx.measureText(text).width;
}

function svgEl(name, attrs) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", name);
  Object.entries(attrs || {}).forEach(([key, value]) => {
    if (value != null) node.setAttribute(key, String(value));
  });
  return node;
}

let titlePaintArgs = null;

function paintTitleGraphic(title, subtitle, logoUri, titleBarUri, projectUrl) {
  titlePaintArgs = { title, subtitle, logoUri, titleBarUri, projectUrl };
  const h1 = document.getElementById("reportTitle");
  const metaEl = document.getElementById("reportMeta");
  if (!h1) return;

  if (titleBarUri) {
    const img = document.createElement("img");
    img.className = "title-bar-banner";
    img.src = titleBarUri;
    img.alt = "";
    img.width = 420;
    img.height = 78;
    img.decoding = "async";
    let banner = img;
    if (projectUrl) {
      const link = document.createElement("a");
      link.className = "title-bar-link";
      link.href = projectUrl;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.title = "Open EQGM on GitHub";
      link.setAttribute("aria-label", "EQ Gear Management on GitHub");
      link.appendChild(img);
      banner = link;
    }
    const sr = el("span", "sr-only", subtitle ? `${title}. ${subtitle}` : title);
    h1.classList.add("title-graphic");
    h1.style.setProperty("--title-graphic-w", "420px");
    h1.replaceChildren(banner, sr);
    if (metaEl) {
      metaEl.textContent = subtitle || "";
      metaEl.classList.toggle("hidden", !subtitle);
    }
    return;
  }

  const gold = cssToken("--gold", "#c9a84c");
  const panel = cssToken("--panel", "#141820");
  const border = cssToken("--border", "#2a3140");
  const text = cssToken("--text", "#eef0f4");
  const muted = cssToken("--muted", "#8b93a7");

  const titleFont = '700 26px "Segoe UI", system-ui, sans-serif';
  const subFont = '12px "Segoe UI", system-ui, sans-serif';
  const titleW = measureTextWidth(title, titleFont);
  const subW = measureTextWidth(subtitle, subFont);
  const crest = logoUri ? 40 : 0;
  const gap = logoUri ? 12 : 0;
  const padX = 18;
  const width = Math.ceil(Math.max(titleW, subW) + padX * 2 + crest + gap + 8);
  const height = 78;
  const textX = padX + crest + gap;
  const titleY = subtitle ? 34 : 44;
  const subY = 56;

  const svg = svgEl("svg", {
    viewBox: `0 0 ${width} ${height}`,
    width: String(width),
    height: String(height),
    role: "presentation",
    "aria-hidden": "true",
  });

  const defs = svgEl("defs");
  const filter = svgEl("filter", {
    id: "titleGoldPop",
    x: "-12%",
    y: "-50%",
    width: "124%",
    height: "200%",
    "color-interpolation-filters": "sRGB",
  });
  filter.appendChild(svgEl("feDropShadow", {
    in: "SourceGraphic",
    dx: "0",
    dy: "0.5",
    stdDeviation: "0.35",
    "flood-color": gold,
    "flood-opacity": "0.75",
    result: "edge",
  }));
  filter.appendChild(svgEl("feDropShadow", {
    in: "SourceGraphic",
    dx: "0",
    dy: "0",
    stdDeviation: "3.2",
    "flood-color": gold,
    "flood-opacity": "0.28",
    result: "glow",
  }));
  const merge = svgEl("feMerge");
  merge.appendChild(svgEl("feMergeNode", { in: "glow" }));
  merge.appendChild(svgEl("feMergeNode", { in: "edge" }));
  merge.appendChild(svgEl("feMergeNode", { in: "SourceGraphic" }));
  filter.appendChild(merge);
  const plaqueGrad = svgEl("linearGradient", {
    id: "titlePlaqueGrad",
    x1: "0%",
    y1: "0%",
    x2: "0%",
    y2: "100%",
  });
  plaqueGrad.appendChild(svgEl("stop", { offset: "0%", "stop-color": panel, "stop-opacity": "1" }));
  plaqueGrad.appendChild(svgEl("stop", { offset: "100%", "stop-color": panel, "stop-opacity": "0.92" }));
  defs.appendChild(filter);
  defs.appendChild(plaqueGrad);
  svg.appendChild(defs);

  svg.appendChild(svgEl("rect", {
    x: "0.5",
    y: "0.5",
    width: String(width - 1),
    height: String(height - 1),
    rx: "16",
    fill: "url(#titlePlaqueGrad)",
    stroke: border,
    "stroke-width": "1",
  }));
  svg.appendChild(svgEl("rect", {
    x: String(textX),
    y: String(titleY + 7),
    width: String(Math.max(titleW, 48)),
    height: "2.5",
    rx: "1.25",
    fill: gold,
    opacity: "0.85",
  }));

  if (logoUri) {
    const crestY = Math.round((height - crest) / 2);
    svg.appendChild(svgEl("image", {
      href: logoUri,
      x: String(padX),
      y: String(crestY),
      width: String(crest),
      height: String(crest),
      preserveAspectRatio: "xMidYMid meet",
    }));
  }

  const titleNode = svgEl("text", {
    x: String(textX),
    y: String(titleY),
    fill: text,
    "font-family": '"Segoe UI", system-ui, sans-serif',
    "font-size": "26",
    "font-weight": "700",
    "letter-spacing": "0.02em",
    filter: "url(#titleGoldPop)",
  });
  titleNode.textContent = title;
  svg.appendChild(titleNode);

  if (subtitle) {
    const subNode = svgEl("text", {
      x: String(textX),
      y: String(subY),
      fill: muted,
      "font-family": '"Segoe UI", system-ui, sans-serif',
      "font-size": "12",
    });
    subNode.textContent = subtitle;
    svg.appendChild(subNode);
  }

  const sr = el("span", "sr-only", subtitle ? `${title}. ${subtitle}` : title);
  h1.classList.add("title-graphic");
  h1.style.setProperty("--title-graphic-w", width + "px");
  h1.replaceChildren(svg, sr);
  if (metaEl) metaEl.classList.add("hidden");
}

function bindReportTheme() {
  const sel = document.getElementById("reportTheme");
  if (!sel) return;
  const current = document.documentElement.dataset.theme || "current";
  if ([...sel.options].some((opt) => opt.value === current)) sel.value = current;
  sel.addEventListener("change", () => {
    const id = sel.value;
    document.documentElement.dataset.theme = id;
    try { localStorage.setItem("eqgm-report-theme", id); } catch (e) {}
    if (titlePaintArgs) {
      paintTitleGraphic(
        titlePaintArgs.title,
        titlePaintArgs.subtitle,
        titlePaintArgs.logoUri,
        titlePaintArgs.titleBarUri,
        titlePaintArgs.projectUrl,
      );
    }
  });
}

const SIDEBAR_STORAGE_KEY = "eqgm-html-sidebar";

function setSidebarHidden(hidden) {
  const app = document.getElementById("app");
  const btn = document.getElementById("sidebarToggle");
  if (!app) return;
  app.classList.toggle("sidebar-hidden", hidden);
  if (btn) {
    const label = hidden ? "Show sidebar" : "Hide sidebar";
    btn.setAttribute("aria-expanded", hidden ? "false" : "true");
    btn.setAttribute("aria-label", label);
    btn.title = label;
    btn.replaceChildren(icon("icon-panel-left"));
  }
  try {
    localStorage.setItem(SIDEBAR_STORAGE_KEY, hidden ? "hidden" : "shown");
  } catch (e) {}
}

function bindSidebarToggle() {
  const btn = document.getElementById("sidebarToggle");
  if (!btn) return;
  let hidden = false;
  try {
    hidden = localStorage.getItem(SIDEBAR_STORAGE_KEY) === "hidden";
  } catch (e) {}
  setSidebarHidden(hidden);
  btn.addEventListener("click", () => {
    setSidebarHidden(!document.getElementById("app")?.classList.contains("sidebar-hidden"));
  });
}

function init() {
  bindReportTheme();
  bindSidebarToggle();
  const meta = REPORT.meta;
  if (meta.logoDataUri) {
    document.getElementById("logo").src = meta.logoDataUri;
    const favicon = document.getElementById("favicon");
    if (favicon) favicon.href = meta.logoDataUri;
  }
  const versionEl = document.getElementById("sidebarVersion");
  const hasVersion = Boolean(meta.version);
  if (versionEl) {
    versionEl.textContent = hasVersion ? "v" + meta.version : "";
    versionEl.hidden = !hasVersion;
  }
  const charCount = meta.characterCount || 0;
  const charsEl = document.getElementById("sidebarCharCount");
  if (charsEl) {
    charsEl.textContent = charCount + " Character" + (charCount === 1 ? "" : "s");
    charsEl.hidden = false;
  }
  const sepEl = document.getElementById("sidebarBrandSep");
  if (sepEl) sepEl.hidden = !hasVersion;
  const datePart = (meta.generatedAt || "").split(" ")[0];
  const brandTitle = document.getElementById("sidebarBrandTitle");
  if (brandTitle && datePart) {
    const generatedTip = "Generated " + datePart;
    brandTitle.tabIndex = 0;
    brandTitle.setAttribute("aria-label", "Team Inventory Report. " + generatedTip);
    brandTitle.addEventListener("mouseenter", () => showHeaderTipBalloon(brandTitle, generatedTip));
    brandTitle.addEventListener("mouseleave", hideHeaderTipBalloon);
    brandTitle.addEventListener("focus", () => showHeaderTipBalloon(brandTitle, generatedTip));
    brandTitle.addEventListener("blur", hideHeaderTipBalloon);
  }
  const title = meta.reportTitle || "Team Inventory";
  const metaEl = document.getElementById("reportMeta");
  if (metaEl) {
    metaEl.textContent = "";
    metaEl.classList.add("hidden");
  }
  paintTitleGraphic(
    title,
    "",
    meta.logoDataUri || "",
    meta.titleBarDataUri || "",
    meta.projectUrl || "",
  );

  const nav = document.getElementById("navList");
  const content = document.getElementById("content");
  groupedNavEntries().forEach((group) => {
    const wrap = el("div", "nav-group");
    wrap.dataset.group = group.id;
    const expanded = navGroupStartsExpanded(group);
    if (!expanded) wrap.classList.add("collapsed");

    const toggle = el("button", "nav-group-toggle");
    toggle.type = "button";
    toggle.setAttribute("aria-expanded", expanded ? "true" : "false");
    toggle.appendChild(icon(group.icon || "icon-chest"));
    toggle.appendChild(el("span", null, group.title));
    const chevron = icon("icon-chevron");
    chevron.classList.add("nav-chevron");
    toggle.appendChild(chevron);
    toggle.addEventListener("click", () => toggleNavGroup(wrap));
    wrap.appendChild(toggle);

    const items = el("div", "nav-group-items");
    group.items.forEach(({ section, idx }) => {
      const btn = el("button", "nav-btn");
      btn.type = "button";
      btn.dataset.idx = String(idx);
      btn.appendChild(icon(sectionIconName(section.id)));
      btn.appendChild(el("span", "nav-btn-label", section.title));
      btn.addEventListener("click", () => setActiveTab(idx));
      items.appendChild(btn);
    });
    wrap.appendChild(items);
    nav.appendChild(wrap);
  });

  REPORT.sections.forEach((section, idx) => {
    const panel = el("div", "panel" + (idx === 0 ? " active" : ""));
    panel.id = "panel-" + idx;
    content.appendChild(panel);
    if (idx === 0) updatePanelContent(panel, section);
  });
  syncNavActive();

  initCharacterFilter();
  updateToolbar();
  updateTierLegend();
}

if (REPORT) {
  init();
}
