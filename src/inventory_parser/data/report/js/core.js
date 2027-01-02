function escHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[c]);
}
function optionHtml(value, label) {
  return `<option value="${escHtml(value)}">${escHtml(label)}</option>`;
}
const SECTION_ICONS = {
  team_gear: "icon-shield",
  gear_t_level: "icon-chart",
  missing_runes: "icon-rune",
  rune_inventory: "icon-rune-stack",
  spell_list: "icon-book",
  missing_useful_spells: "icon-book",
  unmade_gear: "icon-anvil",
  missing_collections: "icon-chest",
  quests: "icon-scroll",
  raid_achievements: "icon-trophy",
  hunters: "icon-trophy",
  slayer: "icon-trophy",
  tradeskills: "icon-anvil",
  heroic_aas: "icon-trophy",
  achievement_summary: "icon-trophy",
  slot2_augs: "icon-gem",
  type5_augs: "icon-gem",
  type18_augs: "icon-gem",
  raid_bis: "icon-armor",
  missing_ores: "icon-anvil",
};

function sectionIconName(sectionId) {
  if (SECTION_ICONS[sectionId]) return SECTION_ICONS[sectionId];
  if (sectionId && String(sectionId).startsWith("raid_bis")) return "icon-armor";
  if (sectionId && String(sectionId).startsWith("missing_ores")) return "icon-anvil";
  return "icon-chest";
}
const CHAR_COLORS = [
  { border: "#3b82f6", dot: "#3b82f6" },
  { border: "#22c55e", dot: "#22c55e" },
  { border: "#a855f7", dot: "#a855f7" },
  { border: "#eab308", dot: "#eab308" },
  { border: "#f97316", dot: "#f97316" },
  { border: "#06b6d4", dot: "#06b6d4" },
  { border: "#ec4899", dot: "#ec4899" },
  { border: "#84cc16", dot: "#84cc16" },
];
const state = {
  activeTab: 0,
  characterFilters: [],
  slotFilter: "all",
  sorts: {},
  colSorts: {},
  searches: {},
  chars: {},
  expansions: {},
  zones: {},
  events: {},
  blocks: {},
  runes: {},
  status: {},
  raidBisWaist: {},
  raidBisCoins: {},
  gearFocus: {},
  spellNotPurchased: {},
  usefulRank: {},
  spellCardCollapsed: {},
  copyBalloonTimer: 0,
  inspectCardTimer: 0,
};
function uniqueExpansionLabels(values) {
  const seen = new Set();
  const out = [];
  for (const value of values) {
    if (value && !seen.has(value)) {
      seen.add(value);
      out.push(value);
    }
  }
  return out;
}

function orderExpansionLabels(labels) {
  const seen = new Set(labels);
  const fromOrder = (REPORT.expansionOrder || []).filter((label) => seen.has(label));
  const rest = labels.filter((label) => !fromOrder.includes(label));
  return fromOrder.concat(rest);
}

function sectionExpansions(section) {
  if (
    (section.type !== "table" && section.type !== "heroic_aas") ||
    section.data.expansionColumn == null
  ) return [];
  const col = section.data.expansionColumn;
  return orderExpansionLabels(uniqueExpansionLabels(section.data.rows.map((r) => r[col])));
}

function expansionFilterOptions(section) {
  if (
    (section.type === "table" || section.type === "heroic_aas") &&
    section.data.expansionColumn != null
  ) {
    return sectionExpansions(section);
  }
  if (section.data?.expansionOptions?.length) {
    return orderExpansionLabels(section.data.expansionOptions);
  }
  return [];
}

function activeExpansionFilter(section) {
  if (Object.prototype.hasOwnProperty.call(state.expansions, section.id)) {
    return state.expansions[section.id];
  }
  return "";
}

function nestedColumnOptions(section, columnField) {
  if (section.type !== "table" || section.data[columnField] == null) return [];
  const col = section.data[columnField];
  const expansionCol = section.data.expansionColumn;
  const expansionFilter = activeExpansionFilter(section);
  const seen = new Set();
  const out = [];
  for (const row of section.data.rows) {
    if (expansionFilter && expansionCol != null && row[expansionCol] !== expansionFilter) continue;
    const value = row[col];
    if (value && !seen.has(value)) {
      seen.add(value);
      out.push(value);
    }
  }
  out.sort((a, b) => String(a).localeCompare(String(b)));
  return out;
}

function zoneFilterOptions(section) {
  return nestedColumnOptions(section, "zoneColumn");
}

function eventFilterOptions(section) {
  return nestedColumnOptions(section, "eventColumn");
}

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
}

function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  use.setAttribute("href", "#" + name);
  svg.appendChild(use);
  return svg;
}

function charColor(index) {
  return CHAR_COLORS[index % CHAR_COLORS.length];
}

function filterChipLabel(character, all) {
  const abbr = String(character.classAbbr || "").trim().toUpperCase();
  const name = character.shortName || character.name;
  if (abbr) return `${name} ( ${abbr} )`;
  const shared = (all || []).some(
    (other) => other !== character && other.shortName === character.shortName
  );
  return shared ? character.name : name;
}

function resolveCharacter(filterKey) {
  if (!filterKey || filterKey === "all") return null;
  const chars = REPORT.meta.characters || [];
  return (
    chars.find((c) => c.name === filterKey) ||
    chars.find((c) => c.shortName === filterKey) ||
    null
  );
}

function selectedCharacterFilters() {
  const keys = state.characterFilters || [];
  if (!keys.length) return null;
  return keys.map((key) => {
    const match = resolveCharacter(key);
    return match ? { name: match.name, shortName: match.shortName } : { name: key, shortName: key };
  });
}

function selectedCharacterNames() {
  const filters = selectedCharacterFilters();
  return filters ? filters.map((f) => f.name) : null;
}

function rowMatchesCharacterFilter(rowValue) {
  const filters = selectedCharacterFilters();
  if (!filters) return true;
  return filters.some((f) => rowValue === f.name || rowValue === f.shortName);
}

function filteredColumnIndices(characters) {
  const targets = selectedCharacterNames();
  if (!targets) return characters.map((_, i) => i);
  const wanted = new Set(targets);
  return characters.map((name, i) => (wanted.has(name) ? i : -1)).filter((i) => i >= 0);
}

function classAbbrForColumn(data, idx) {
  const listed = (data.classAbbrs || [])[idx];
  if (listed) return listed;
  const name = data.characters[idx];
  const match = (REPORT.meta.characters || []).find((c) => c.name === name);
  return (match && match.classAbbr) || "";
}

function columnMissingTotal(data, idx, blocks) {
  let sum = 0;
  blocks.forEach((block) => {
    (block.rows || []).forEach((row) => {
      if (row.isTotal) return;
      sum += row.counts[idx] || 0;
    });
  });
  return sum;
}

function sortedColumnIndices(section, blocks) {
  const data = section.data;
  const indices = filteredColumnIndices(data.characters);
  const mode = state.colSorts[section.id] || "roster";
  if (mode === "roster" || indices.length < 2) return indices;

  const nameOf = (idx) => data.characters[idx] || "";
  const sorted = indices.slice();
  sorted.sort((a, b) => {
    if (mode === "name") return compareValues(nameOf(a), nameOf(b));
    if (mode === "class") {
      const byClass = compareValues(classAbbrForColumn(data, a), classAbbrForColumn(data, b));
      return byClass || compareValues(nameOf(a), nameOf(b));
    }
    if (mode === "missing" || mode === "onhand") {
      const byCount = columnMissingTotal(data, b, blocks) - columnMissingTotal(data, a, blocks);
      return byCount || compareValues(nameOf(a), nameOf(b));
    }
    return 0;
  });
  return sorted;
}

function rowPassesSlotFilter(row) {
  if (state.slotFilter === "all") return true;
  if (state.slotFilter === "visible") return row.visibility === "Visible";
  return row.visibility === "Non-visible";
}

function gearStyle(cell) {
  if (!cell) return "empty";
  const code = cell.tierCode || "";
  return REPORT.theme.tierCodes[code] ? `background:#${REPORT.theme.tierCodes[code]}` : "";
}

function cellText(val) {
  if (val == null) return "";
  if (typeof val === "object") {
    const bits = [];
    if (val.text != null) bits.push(String(val.text));
    if (val.chip) bits.push(String(val.chip));
    if (val.drop) bits.push(String(val.drop));
    return bits.join(" ");
  }
  return String(val);
}

function cellPlainText(val) {
  if (val == null) return "";
  if (typeof val === "object" && val.text != null) return String(val.text);
  return String(val);
}

function compareValues(a, b) {
  const av = typeof a === "object" && a && "text" in a ? a.text : a;
  const bv = typeof b === "object" && b && "text" in b ? b.text : b;
  if (av == null && bv == null) return 0;
  if (av == null) return -1;
  if (bv == null) return 1;
  if (typeof av === "number" && typeof bv === "number") return av - bv;
  return String(av).localeCompare(String(bv), undefined, { numeric: true, sensitivity: "base" });
}

function activeSection() {
  return REPORT.sections[state.activeTab];
}

function characterFilterOptions(section) {
  const col = section.data.characterColumn;
  const namesInRows = new Set(section.data.rows.map((r) => r[col]));
  const options = [{ value: "", label: "All characters" }];
  const matched = (REPORT.meta.characters || []).filter((c) => namesInRows.has(c.name));
  if (matched.length) {
    matched.forEach((c) =>
      options.push({ value: c.name, label: filterChipLabel(c, matched) })
    );
    return options;
  }
  [...namesInRows].sort().forEach((name) => options.push({ value: name, label: name }));
  return options;
}

function updateToolbar() {
  const toolbar = document.getElementById("toolbar");
  toolbar.innerHTML = "";
  const section = activeSection();
  if (!section) return;

  const searchWrap = el("div", "search-wrap");
  searchWrap.appendChild(icon("icon-search"));
  const search = document.createElement("input");
  search.type = "search";
  if (section.type === "gear_matrix") {
    search.placeholder = section.id === "gear_t_level" ? "Filter items or tiers…" : "Filter items…";
  } else if (section.type === "missing_runes") {
    search.placeholder = "Search rune tiers…";
  } else if (section.type === "missing_ores") {
    search.placeholder = "Search ores…";
  } else if (section.type === "rune_inventory") {
    search.placeholder = "Search rune tiers…";
  } else if (section.type === "slot2_augs") {
    search.placeholder = "Search augs…";
  } else if (section.type === "type5_augs") {
    search.placeholder = "Search type 5 augs…";
  } else if (section.type === "type18_augs") {
    search.placeholder = "Search type 18/19 augs…";
  } else if (section.type === "raid_bis") {
    search.placeholder = "Search items…";
  } else if (section.id === "quests") {
    search.placeholder = "Search quests…";
  } else if (section.id === "raid_achievements") {
    search.placeholder = "Search raids…";
  } else if (section.id === "hunters") {
    search.placeholder = "Search hunters…";
  } else if (section.id === "slayer") {
    search.placeholder = "Search slayer…";
  } else if (section.id === "tradeskills") {
    search.placeholder = "Search tradeskills…";
  } else if (section.id === "heroic_aas") {
    search.placeholder = "Search Heroic AAs…";
  } else {
    search.placeholder = "Search…";
  }
  search.value = state.searches[section.id] || "";
  search.addEventListener("input", () => {
    state.searches[section.id] = search.value;
    refreshContent();
  });
  searchWrap.appendChild(search);
  toolbar.appendChild(searchWrap);

  if (section.type === "gear_matrix") {
    const label = el("label", null, "Visible slots");
    const sel = document.createElement("select");
    sel.innerHTML =
      '<option value="all">All slots</option>' +
      '<option value="visible">Visible</option>' +
      '<option value="hidden">Non-visible</option>';
    sel.value = state.slotFilter;
    sel.addEventListener("change", () => {
      state.slotFilter = sel.value;
      refreshContent();
    });
    toolbar.appendChild(label);
    toolbar.appendChild(sel);

    const focusSel = document.createElement("select");
    const focusOptions = [
      ["", "All tiers"],
      ["upgrades", "Below current"],
    ];
    (REPORT.gearLegend || []).forEach((entry) => {
      if (entry && entry.key) focusOptions.push([entry.key, entry.label]);
    });
    focusSel.innerHTML = focusOptions.map(([value, text]) => optionHtml(value, text)).join("");
    focusSel.value = (state.gearFocus && state.gearFocus[section.id]) || "";
    if (focusSel.value !== ((state.gearFocus && state.gearFocus[section.id]) || "")) {
      state.gearFocus[section.id] = "";
      focusSel.value = "";
    }
    focusSel.addEventListener("change", () => {
      state.gearFocus[section.id] = focusSel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Focus"));
    toolbar.appendChild(focusSel);

    if ((section.data.characters || []).length > 1) {
      const sortSel = document.createElement("select");
      const sortOptions = [
        ["roster", "Roster order"],
        ["upgrades", "Most upgrades needed"],
        ["name", "Name"],
        ["class", "Class"],
      ];
      sortSel.innerHTML = sortOptions.map(([value, text]) => optionHtml(value, text)).join("");
      sortSel.value = state.colSorts[section.id] || "roster";
      sortSel.addEventListener("change", () => {
        state.colSorts[section.id] = sortSel.value;
        refreshContent();
      });
      toolbar.appendChild(el("label", null, "Sort"));
      toolbar.appendChild(sortSel);
    }
  }

  if (section.type === "slot2_augs" && (section.data.characters || []).length > 1) {
    const sel = document.createElement("select");
    const chars = section.data.characters;
    const options = [{ value: "", label: "All characters" }].concat(
      chars.map((c) => ({
        value: c.personaKey || c.displayName || c.columnLabel,
        label: c.displayName || c.columnLabel || c.character,
      }))
    );
    sel.innerHTML = options.map((opt) => optionHtml(opt.value, opt.label)).join("");
    let selected = state.chars[section.id] || "";
    if (!selected) {
      const targets = selectedCharacterNames();
      if (targets && targets.length === 1) {
        const match = chars.find(
          (c) =>
            c.displayName === targets[0] ||
            c.character === targets[0] ||
            c.columnLabel === targets[0]
        );
        if (match) selected = match.personaKey || match.displayName;
      }
    }
    sel.value = selected;
    sel.addEventListener("change", () => {
      state.chars[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Character"));
    toolbar.appendChild(sel);
  }

  if (section.type === "type5_augs" && (section.data.characters || []).length > 1) {
    const wrap = el("div", "toolbar-char-wrap");
    const sel = document.createElement("select");
    const chars = section.data.characters;
    const options = [{ value: "", label: "All characters" }].concat(
      chars.map((c) => ({
        value: c.personaKey || c.displayName || c.columnLabel,
        label: c.displayName || c.columnLabel || c.character,
      }))
    );
    sel.innerHTML = options.map((opt) => optionHtml(opt.value, opt.label)).join("");
    let selected = state.chars[section.id] || "";
    if (!selected) {
      const targets = selectedCharacterNames();
      if (targets && targets.length === 1) {
        const match = chars.find(
          (c) =>
            c.displayName === targets[0] ||
            c.character === targets[0] ||
            c.columnLabel === targets[0]
        );
        if (match) selected = match.personaKey || match.displayName;
      }
    }
    sel.value = selected;
    sel.addEventListener("change", () => {
      state.chars[section.id] = sel.value;
      refreshContent();
    });
    wrap.appendChild(el("label", null, "Character"));
    wrap.appendChild(sel);
    toolbar.appendChild(wrap);
  }

  if (section.type === "type18_augs" && (section.data.characters || []).length) {
    const wrap = el("div", "toolbar-char-wrap");
    const sel = document.createElement("select");
    const chars = section.data.characters;
    const options = chars.map((c) => ({
      value: c.key || c.name || c.displayName || "",
      label: c.displayName || c.name || c.key || "",
    }));
    sel.innerHTML = options.map((opt) => optionHtml(opt.value, opt.label)).join("");
    let selected = state.chars[section.id] || "";
    if (!selected || !options.some((opt) => opt.value === selected)) {
      const targets = selectedCharacterNames();
      if (targets && targets.length === 1) {
        const match = chars.find(
          (c) => c.displayName === targets[0] || c.name === targets[0]
        );
        if (match) selected = match.key || match.name || match.displayName;
      }
      if (!selected || !options.some((opt) => opt.value === selected)) {
        selected = options[0] ? options[0].value : "";
      }
      state.chars[section.id] = selected;
    }
    sel.value = selected;
    sel.addEventListener("change", () => {
      state.chars[section.id] = sel.value;
      refreshContent();
    });
    wrap.appendChild(el("label", null, "Character"));
    wrap.appendChild(sel);
    toolbar.appendChild(wrap);
  }

  if (
    (section.type === "table" ||
      section.type === "heroic_aas" ||
      section.type === "tradeskills") &&
    section.data.characterColumn != null &&
    section.data.rows.length
  ) {
    const sel = document.createElement("select");
    const options = characterFilterOptions(section);
    sel.innerHTML = options.map((opt) => optionHtml(opt.value, opt.label)).join("");
    let selected = state.chars[section.id] || "";
    if (!selected) {
      const targets = selectedCharacterNames();
      if (targets && targets.length === 1) {
        const candidate = targets[0];
        if (options.some((opt) => opt.value === candidate)) selected = candidate;
      }
    }
    sel.value = selected;
    sel.addEventListener("change", () => {
      state.chars[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Character"));
    toolbar.appendChild(sel);
  }

  if (section.id === "spell_list" && section.data.rows.length) {
    const data = section.data;
    if (data.runeOptions && data.runeOptions.length) {
      const sel = document.createElement("select");
      sel.innerHTML =
        optionHtml("", "All runes") +
        data.runeOptions.map((r) => optionHtml(r, r)).join("");
      sel.value = state.runes[section.id] || "";
      sel.addEventListener("change", () => {
        state.runes[section.id] = sel.value;
        refreshContent();
      });
      toolbar.appendChild(el("label", null, "Rune type"));
      toolbar.appendChild(sel);
    }
  }

  if (
    (section.type === "rune_inventory" || section.type === "missing_runes") &&
    expansionFilterOptions(section).length
  ) {
    const sel = document.createElement("select");
    const expansions = expansionFilterOptions(section);
    sel.innerHTML =
      optionHtml("", "All expansions") +
      expansions.map((x) => optionHtml(x, x)).join("");
    sel.value = activeExpansionFilter(section);
    sel.addEventListener("change", () => {
      state.expansions[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Expansion"));
    toolbar.appendChild(sel);
  }

  if (
    (section.type === "missing_runes" || section.type === "missing_ores") &&
    (section.data.characters || []).length
  ) {
    const sel = document.createElement("select");
    const options = [
      ["roster", "Roster order"],
      ["name", "Name"],
      ["class", "Class"],
      ["missing", "Most missing"],
    ];
    sel.innerHTML = options.map(([value, label]) => optionHtml(value, label)).join("");
    sel.value = state.colSorts[section.id] || "roster";
    sel.addEventListener("change", () => {
      state.colSorts[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Sort"));
    toolbar.appendChild(sel);
  }

  if (section.type === "rune_inventory" && (section.data.characters || []).length) {
    const sel = document.createElement("select");
    const options = [
      ["roster", "Roster order"],
      ["name", "Name"],
      ["class", "Class"],
      ["onhand", "Most on hand"],
    ];
    sel.innerHTML = options.map(([value, label]) => optionHtml(value, label)).join("");
    sel.value = state.colSorts[section.id] || "roster";
    sel.addEventListener("change", () => {
      state.colSorts[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Sort"));
    toolbar.appendChild(sel);
  }

  if (section.type === "raid_bis" && (section.data.characters || []).length) {
    const sel = document.createElement("select");
    const chars = section.data.characters;
    const options = [{ value: "", label: "All characters" }].concat(
      chars.map((c) => ({
        value: c.personaKey || c.displayName || c.character,
        label: c.displayName || c.character,
      }))
    );
    sel.innerHTML = options.map((opt) => optionHtml(opt.value, opt.label)).join("");
    let selected = state.chars[section.id] || "";
    if (!selected) {
      const targets = selectedCharacterNames();
      if (targets && targets.length === 1) {
        const match = chars.find(
          (c) => c.displayName === targets[0] || c.character === targets[0]
        );
        if (match) selected = match.personaKey || match.displayName;
      }
    }
    sel.value = selected;
    sel.addEventListener("change", () => {
      state.chars[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Character"));
    toolbar.appendChild(sel);
  }

  if (
    (section.type === "table" || section.type === "heroic_aas") &&
    section.data.expansionColumn != null &&
    section.data.rows.length
  ) {
    const sel = document.createElement("select");
    const expansions = expansionFilterOptions(section);
    sel.innerHTML =
      optionHtml("", "All expansions") +
      expansions.map((x) => optionHtml(x, x)).join("");
    const selected = activeExpansionFilter(section);
    sel.value = selected;
    sel.addEventListener("change", () => {
      state.expansions[section.id] = sel.value;
      let nestedChanged = false;
      if (section.data.zoneColumn != null) {
        const zones = zoneFilterOptions(section);
        if (state.zones[section.id] && !zones.includes(state.zones[section.id])) {
          state.zones[section.id] = "";
          nestedChanged = true;
        }
      }
      if (section.data.eventColumn != null) {
        const events = eventFilterOptions(section);
        if (state.events[section.id] && !events.includes(state.events[section.id])) {
          state.events[section.id] = "";
          nestedChanged = true;
        }
      }
      if (nestedChanged || section.data.zoneColumn != null || section.data.eventColumn != null) {
        renderActivePanel();
      } else {
        refreshContent();
      }
    });
    toolbar.appendChild(el("label", null, "Expansion"));
    toolbar.appendChild(sel);
  }

  if (section.type === "heroic_aas") {
    const sel = document.createElement("select");
    sel.innerHTML =
      optionHtml("", "All") +
      optionHtml("Completed", "Completed") +
      optionHtml("Incomplete", "Incomplete");
    sel.value = state.status[section.id] || "";
    sel.addEventListener("change", () => {
      state.status[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Achievements"));
    toolbar.appendChild(sel);
  }

  if (section.type === "table" && section.data.zoneColumn != null && section.data.rows.length) {
    const sel = document.createElement("select");
    const zones = zoneFilterOptions(section);
    sel.innerHTML =
      optionHtml("", "All zones") +
      zones.map((x) => optionHtml(x, x)).join("");
    if (state.zones[section.id] && !zones.includes(state.zones[section.id])) {
      state.zones[section.id] = "";
    }
    sel.value = state.zones[section.id] || "";
    sel.addEventListener("change", () => {
      state.zones[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Zone"));
    toolbar.appendChild(sel);
  }

  if (section.type === "table" && section.data.eventColumn != null && section.data.rows.length) {
    const sel = document.createElement("select");
    const events = eventFilterOptions(section);
    sel.innerHTML =
      optionHtml("", "All events") +
      events.map((x) => optionHtml(x, x)).join("");
    if (state.events[section.id] && !events.includes(state.events[section.id])) {
      state.events[section.id] = "";
    }
    sel.value = state.events[section.id] || "";
    sel.addEventListener("change", () => {
      state.events[section.id] = sel.value;
      refreshContent();
    });
    toolbar.appendChild(el("label", null, "Event"));
    toolbar.appendChild(sel);
  }
}

function updateTierLegend() {
  const footer = document.getElementById("tierLegend");
  const section = activeSection();
  if (!section || section.type !== "gear_matrix" || !REPORT.gearLegend) {
    footer.classList.add("hidden");
    footer.innerHTML = "";
    return;
  }
  footer.classList.remove("hidden");
  footer.innerHTML = "";
  footer.appendChild(el("h3", null, "Gear tier legend"));
  const row = el("div", "legend-items");
  const focus = (state.gearFocus && state.gearFocus[section.id]) || "";
  const counts = typeof gearLegendCounts === "function" ? gearLegendCounts(section) : {};
  REPORT.gearLegend.forEach((entry) => {
    const item = el("button", "legend-item legend-btn");
    item.type = "button";
    item.dataset.bucket = entry.key;
    const active = focus === entry.key;
    item.classList.toggle("active", active);
    item.setAttribute("aria-pressed", active ? "true" : "false");
    const sw = el("span", "legend-swatch");
    sw.style.background = "#" + entry.color;
    item.appendChild(sw);
    item.appendChild(document.createTextNode(entry.label));
    item.appendChild(el("span", "legend-count", String(counts[entry.key] || 0)));
    item.addEventListener("click", () => {
      const current = (state.gearFocus && state.gearFocus[section.id]) || "";
      state.gearFocus[section.id] = current === entry.key ? "" : entry.key;
      renderActivePanel();
    });
    row.appendChild(item);
  });
  if (focus) {
    const clear = el("button", "legend-clear", "Clear focus");
    clear.type = "button";
    clear.addEventListener("click", () => {
      state.gearFocus[section.id] = "";
      renderActivePanel();
    });
    row.appendChild(clear);
  }
  const note = el("span", "legend-note", "Click a tier to focus it; click again to clear.");
  row.appendChild(note);
  footer.appendChild(row);
}


function filteredTableRows(section) {
  const data = section.data;
  const sort = state.sorts[section.id] || { col: null, dir: 1 };
  let rows = data.rows.slice();
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  if (q) rows = rows.filter((r) => r.map(cellText).join(" ").toLowerCase().includes(q));

  const charFilter = state.chars[section.id] || "";
  if (data.characterColumn != null) {
    if (charFilter) {
      rows = rows.filter((r) => r[data.characterColumn] === charFilter);
    } else {
      rows = rows.filter((r) => rowMatchesCharacterFilter(r[data.characterColumn]));
    }
  }
  if (data.expansionColumn != null) {
    const expansionFilter = activeExpansionFilter(section);
    if (expansionFilter) {
      rows = rows.filter((r) => r[data.expansionColumn] === expansionFilter);
    }
  }
  if (data.zoneColumn != null && state.zones[section.id]) {
    rows = rows.filter((r) => r[data.zoneColumn] === state.zones[section.id]);
  }
  if (data.eventColumn != null && state.events[section.id]) {
    rows = rows.filter((r) => r[data.eventColumn] === state.events[section.id]);
  }
  if (data.blockColumn != null && state.blocks[section.id]) {
    rows = rows.filter((r) => r[data.blockColumn] === state.blocks[section.id]);
  }
  if (data.runeColumn != null && state.runes[section.id]) {
    rows = rows.filter((r) => r[data.runeColumn] === state.runes[section.id]);
  }
  if (sort.col != null) {
    rows.sort((a, b) => sort.dir * compareValues(a[sort.col], b[sort.col]));
  }
  return rows;
}

function copyTextToClipboard(text) {
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(text);
  }
  return new Promise((resolve, reject) => {
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    try {
      if (!document.execCommand("copy")) reject(new Error("copy failed"));
      else resolve();
    } catch (err) {
      reject(err);
    } finally {
      area.remove();
    }
  });
}

function showCopyBalloon(anchor, itemName) {
  document.getElementById("copyBalloon")?.remove();
  if (state.copyBalloonTimer) clearTimeout(state.copyBalloonTimer);
  const balloon = el("div", "copy-balloon");
  balloon.id = "copyBalloon";
  balloon.appendChild(el("div", "copy-balloon-label", "Copied to clipboard"));
  balloon.appendChild(el("div", "copy-balloon-name", itemName));
  document.body.appendChild(balloon);
  const rect = anchor.getBoundingClientRect();
  const width = balloon.offsetWidth;
  const height = balloon.offsetHeight;
  let left = rect.left + rect.width / 2 - width / 2;
  left = Math.max(8, Math.min(left, window.innerWidth - width - 8));
  let top = rect.top - height - 8;
  if (top < 8) top = rect.bottom + 8;
  balloon.style.left = left + "px";
  balloon.style.top = top + "px";
  state.copyBalloonTimer = setTimeout(() => balloon.remove(), 1800);
}

const COPY_COL_TIP = "Clicking the link copies the name to your clipboard.";
const TRADESKILL_LEVEL_TIP =
  "These levels are from completed achievements, not your live skill.";

function hideHeaderTipBalloon() {
  document.getElementById("headerTipBalloon")?.remove();
}

function showHeaderTipBalloon(anchor, text, extraClass) {
  hideHeaderTipBalloon();
  if (!anchor || !text) return;
  const balloon = el("div", extraClass ? "copy-balloon " + extraClass : "copy-balloon");
  balloon.id = "headerTipBalloon";
  balloon.appendChild(el("div", "copy-balloon-name", text));
  document.body.appendChild(balloon);
  const rect = anchor.getBoundingClientRect();
  const width = balloon.offsetWidth;
  const height = balloon.offsetHeight;
  let left = rect.left + rect.width / 2 - width / 2;
  left = Math.max(8, Math.min(left, window.innerWidth - width - 8));
  let top = rect.top - height - 8;
  if (top < 8) top = rect.bottom + 8;
  balloon.style.left = left + "px";
  balloon.style.top = top + "px";
}

function renderEmptyState(container, opts) {
  const wrap = el("div", "empty-state");
  wrap.appendChild(el("p", "empty-state-title", (opts && opts.title) || "Nothing to show"));
  if (opts && opts.hint) wrap.appendChild(el("p", "empty-state-hint", opts.hint));
  container.appendChild(wrap);
  return wrap;
}

function emptyStateForFilterMiss(hasAnyRows) {
  if (hasAnyRows) {
    return {
      title: "No rows match the current filters.",
      hint: "Clear Character, Expansion, Zone, Event, or Search filters to see more.",
    };
  }
  return null;
}

function updateTableContent(content, section) {
  hideHeaderTipBalloon();
  const data = section.data;
  const sort = state.sorts[section.id] || { col: null, dir: 1 };
  const rows = filteredTableRows(section);
  if (!rows.length) {
    const miss = emptyStateForFilterMiss((data.rows || []).length > 0);
    if (miss) {
      renderEmptyState(content, miss);
    } else {
      renderEmptyState(content, {
        title: data.empty || "Nothing to show in this section.",
        hint: "This section has no rows for the current report.",
      });
    }
    return;
  }

  const wrap = el("div", "table-wrap");
  const table = document.createElement("table");
  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  data.columns.forEach((col, idx) => {
    const th = el("th", sort.col === idx ? (sort.dir > 0 ? "sort-asc" : "sort-desc") : null, col);
    if (data.copyColumn === idx) {
      th.classList.add("copy-col-head");
      th.tabIndex = 0;
      th.addEventListener("mouseenter", () => showHeaderTipBalloon(th, COPY_COL_TIP));
      th.addEventListener("mouseleave", hideHeaderTipBalloon);
      th.addEventListener("focus", () => showHeaderTipBalloon(th, COPY_COL_TIP));
      th.addEventListener("blur", hideHeaderTipBalloon);
    }
    th.addEventListener("click", () => {
      if (sort.col === idx) sort.dir *= -1;
      else { sort.col = idx; sort.dir = 1; }
      state.sorts[section.id] = sort;
      refreshContent();
    });
    headRow.appendChild(th);
  });
  thead.appendChild(headRow);
  table.appendChild(thead);

  const tbody = document.createElement("tbody");
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    row.forEach((val, idx) => {
      if (data.copyColumn === idx && cellPlainText(val)) {
        const text = cellPlainText(val);
        const td = document.createElement("td");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "copy-item";
        btn.textContent = text;
        btn.title = "Click to copy";
        btn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          copyTextToClipboard(text).then(() => {
            btn.classList.add("copied");
            showCopyBalloon(btn, text);
            setTimeout(() => btn.classList.remove("copied"), 900);
          }).catch(() => {});
        });
        td.appendChild(btn);
        tr.appendChild(td);
      } else if (val && typeof val === "object" && val.drop) {
        const td = document.createElement("td");
        const name = el("span", "collection-drop", cellPlainText(val));
        const tip = String(val.drop);
        name.tabIndex = 0;
        name.addEventListener("mouseenter", () => showHeaderTipBalloon(name, tip, "drop-chip-balloon"));
        name.addEventListener("mouseleave", hideHeaderTipBalloon);
        name.addEventListener("focus", () => showHeaderTipBalloon(name, tip, "drop-chip-balloon"));
        name.addEventListener("blur", hideHeaderTipBalloon);
        td.appendChild(name);
        tr.appendChild(td);
      } else if (val && typeof val === "object" && (val.chip || val.url)) {
        const td = document.createElement("td");
        const text = cellPlainText(val);
        if (val.url) {
          const a = document.createElement("a");
          a.href = val.url;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
          a.textContent = text;
          td.appendChild(a);
        } else {
          td.appendChild(document.createTextNode(text));
        }
        if (val.chip) td.appendChild(el("span", "cell-chip", String(val.chip)));
        tr.appendChild(td);
      } else {
        tr.appendChild(el("td", null, cellPlainText(val)));
      }
    });
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);
  wrap.appendChild(table);
  content.appendChild(wrap);
  if (data.credit && data.credit.text && data.credit.url) {
    const credit = el("p", "section-credit");
    const link = document.createElement("a");
    link.href = data.credit.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = data.credit.text;
    credit.appendChild(link);
    content.appendChild(credit);
  }
}

