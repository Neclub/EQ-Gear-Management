const SPELL_RUNE_TIERS = ["Minor", "Lesser", "Median", "Greater", "Glowing"];
const USEFUL_RANK_FILTERS = [
  { value: "", label: "All", match: "" },
  { value: "Missing", label: "Missing", match: "Missing" },
  { value: "Rk. I", label: "Rank 1", match: "Rk. I" },
  { value: "Rk. II", label: "Rank 2", match: "Rk. II" },
];

function reportSectionById(id) {
  return (REPORT.sections || []).find((section) => section.id === id) || null;
}

function spellCharacterMeta(name) {
  const chars = REPORT.meta.characters || [];
  return (
    chars.find((c) => c.name === name) ||
    chars.find((c) => c.shortName === name) ||
    null
  );
}

function spellCharacterIndex(name) {
  const chars = REPORT.meta.characters || [];
  const idx = chars.findIndex((c) => c.name === name || c.shortName === name);
  return idx >= 0 ? idx : 0;
}

function spellClassAbbr(name, listed) {
  if (listed) return listed;
  const meta = spellCharacterMeta(name);
  return (meta && meta.classAbbr) || "";
}

function applyClassBadgeTheme(badge, classAbbr) {
  const theme = typeof raidBisClassTheme === "function"
    ? raidBisClassTheme(classAbbr)
    : { color: "#c9a84c", bg: "rgba(201, 168, 76, 0.16)" };
  badge.style.setProperty("--class-color", theme.color);
  badge.style.setProperty("--class-bg", theme.bg);
}

function spellClassBadge(classAbbr) {
  const abbr = String(classAbbr || "").trim().toUpperCase();
  if (!abbr) return null;
  const badge = el("span", "spell-class-badge", abbr);
  applyClassBadgeTheme(badge, abbr);
  return badge;
}

function spellCharCell(name, classAbbr) {
  const wrap = el("span", "spell-char-cell char-head");
  const idx = spellCharacterIndex(name);
  const meta = spellCharacterMeta(name);
  const dot = el("span", "char-dot");
  const color = charColor(idx);
  dot.style.background = color.dot;
  wrap.appendChild(dot);
  wrap.appendChild(document.createTextNode((meta && meta.shortName) || name));
  const badge = spellClassBadge(classAbbr || spellClassAbbr(name));
  if (badge) wrap.appendChild(badge);
  return wrap;
}

function expansionParts(label) {
  const text = String(label || "");
  const match = text.match(/^(.*)\s+\((\d{4})\)$/);
  if (!match) return { name: text, year: "" };
  return { name: match[1], year: match[2] };
}

function expansionTitleNode(label) {
  const parts = expansionParts(label);
  const wrap = el("span", "spell-card-title");
  wrap.appendChild(document.createTextNode(parts.name || label || ""));
  if (parts.year) wrap.appendChild(el("span", "spell-expac-year", "(" + parts.year + ")"));
  return wrap;
}

function expansionCell(label) {
  const td = document.createElement("td");
  const text = String(label || "").trim();
  if (!text) {
    td.className = "rune-zero";
    td.textContent = "—";
    return td;
  }
  const parts = expansionParts(text);
  if (!parts.year) {
    td.textContent = text;
    return td;
  }
  td.appendChild(document.createTextNode(parts.name));
  td.appendChild(document.createTextNode(" "));
  td.appendChild(el("span", "spell-expac-year", "(" + parts.year + ")"));
  return td;
}

function runeItemName(pattern, tier) {
  const text = String(pattern || "");
  if (!text) return String(tier || "");
  return text.replace(/\{Tier\}/g, String(tier || ""));
}

function runeTierPill(tier, tooltip) {
  const pill = el("span", "rune-tier-pill", String(tier || ""));
  pill.dataset.tier = String(tier || "");
  if (tooltip) pill.title = tooltip;
  return pill;
}

function usefulRankKey(value) {
  const text = String(value || "").trim();
  if (text === "Missing") return "missing";
  if (text === "Rk. I" || text === "Rank 1") return "rank-1";
  if (text === "Rk. II" || text === "Rank 2") return "rank-2";
  return "";
}

function usefulRankLabel(value) {
  const key = usefulRankKey(value);
  if (key === "missing") return "Missing";
  if (key === "rank-1") return "Rank 1";
  if (key === "rank-2") return "Rank 2";
  return String(value || "");
}

function usefulRankClass(value) {
  const key = usefulRankKey(value);
  if (key === "missing") return "rank-missing";
  return key;
}

function usefulRankPill(value) {
  const cls = usefulRankClass(value);
  const pill = el("span", cls ? "spell-rank-pill " + cls : "spell-rank-pill", usefulRankLabel(value));
  return pill;
}

function spellLevelPill(level) {
  return el("span", "spell-level-pill", String(level ?? ""));
}

function spellNotPurchased(row) {
  const cell = row && row[4];
  return Boolean(cell && typeof cell === "object" && cell.chip === "Not Purchased");
}

function appendSpellNameCell(tr, val) {
  const td = document.createElement("td");
  const text = cellPlainText(val);
  if (val && typeof val === "object" && val.url) {
    const a = document.createElement("a");
    a.href = val.url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.textContent = text;
    td.appendChild(a);
  } else {
    td.appendChild(document.createTextNode(text));
  }
  if (val && typeof val === "object" && val.chip) {
    td.appendChild(el("span", "cell-chip", String(val.chip)));
  }
  tr.appendChild(td);
}

function spellKpiCard(label, value, extraClass, max) {
  const card = el("div", extraClass ? "spell-kpi " + extraClass : "spell-kpi");
  card.appendChild(el("div", "spell-kpi-label", label));
  const valueEl = el("div", "spell-kpi-value");
  if (value instanceof Node) valueEl.appendChild(value);
  else valueEl.appendChild(document.createTextNode(String(value)));
  if (max != null) valueEl.appendChild(el("span", "max", " / " + max));
  card.appendChild(valueEl);
  return card;
}

function spellFilterPill(label, count, active, onClick) {
  const btn = el("button", "spell-filter-pill" + (active ? " active" : ""));
  btn.type = "button";
  btn.setAttribute("aria-pressed", active ? "true" : "false");
  btn.appendChild(document.createTextNode(label));
  if (count != null) btn.appendChild(el("span", "spell-filter-count", String(count)));
  btn.addEventListener("click", onClick);
  return btn;
}

function bindSpellCardToggle(card, sectionId, cardKey, collapsed) {
  const btn = card.querySelector(".spell-card-toggle");
  if (!btn) return;
  btn.setAttribute("aria-expanded", collapsed ? "false" : "true");
  btn.addEventListener("click", () => {
    const next = !card.classList.contains("collapsed");
    state.spellCardCollapsed[sectionId] = state.spellCardCollapsed[sectionId] || {};
    state.spellCardCollapsed[sectionId][cardKey] = next;
    card.classList.toggle("collapsed", next);
    btn.setAttribute("aria-expanded", next ? "false" : "true");
  });
}

function spellCardIsCollapsed(section, cardKey, defaultCollapsed) {
  const store = state.spellCardCollapsed[section.id] || {};
  if (Object.prototype.hasOwnProperty.call(store, cardKey)) return Boolean(store[cardKey]);
  const expansion = activeExpansionFilter(section);
  if (expansion && expansion === cardKey) return false;
  return Boolean(defaultCollapsed);
}

function spellMatrixCharHeader(data, idx, metaText) {
  const th = el("th");
  th.setAttribute("data-col-idx", String(idx));
  const wrap = el("div", "spell-col-head");
  wrap.appendChild(spellCharCell(data.characters[idx], classAbbrForColumn(data, idx)));
  if (metaText) wrap.appendChild(el("div", "spell-char-meta", metaText));
  th.appendChild(wrap);
  return th;
}

function runeHeatClass(count) {
  const n = Number(count) || 0;
  if (n >= 6) return "rune-heat-3";
  if (n >= 3) return "rune-heat-2";
  if (n >= 1) return "rune-heat-1";
  return "";
}

function missingRunesSection() {
  return reportSectionById("missing_runes");
}

function runeInventorySection() {
  return reportSectionById("rune_inventory");
}

function matrixCountLookup(section, groupsKey) {
  const map = {};
  if (!section || !section.data) return map;
  const characters = section.data.characters || [];
  (section.data[groupsKey] || []).forEach((group) => {
    (group.rows || []).forEach((row) => {
      characters.forEach((name, idx) => {
        map[name + "\0" + group.label + "\0" + row.tier] = Number(row.counts[idx]) || 0;
      });
    });
  });
  return map;
}

function familyBagTotal(lookup, characters, colIndices, label, tier) {
  if (!lookup) return 0;
  let sum = 0;
  colIndices.forEach((idx) => {
    sum += lookup[characters[idx] + "\0" + label + "\0" + tier] || 0;
  });
  return sum;
}

function characterBagCount(lookup, name, label, tier) {
  if (!lookup || !name) return 0;
  return lookup[name + "\0" + label + "\0" + tier] || 0;
}

function runeBagChip(count) {
  const n = Number(count) || 0;
  const chip = el("span", "rune-stock-badge" + (n ? "" : " empty"), n + " in bags");
  chip.title = n
    ? n + " matching rune" + (n === 1 ? "" : "s") + " in this character's bags"
    : "No matching runes in this character's bags";
  return chip;
}

let runeNeedTip = null;
let runeNeedTipTimer = 0;

function hideRuneNeedTooltip() {
  clearTimeout(runeNeedTipTimer);
  runeNeedTipTimer = 0;
  if (runeNeedTip) runeNeedTip.remove();
  runeNeedTip = null;
}

function scheduleHideRuneNeedTooltip() {
  clearTimeout(runeNeedTipTimer);
  runeNeedTipTimer = setTimeout(hideRuneNeedTooltip, 160);
}

function cancelHideRuneNeedTooltip() {
  clearTimeout(runeNeedTipTimer);
  runeNeedTipTimer = 0;
}

function missingRuneSpellEntries() {
  const section = reportSectionById("spell_list");
  if (!section || !section.data) return [];
  return (section.data.rows || []).map((row) => ({
    character: String(row[0] || ""),
    level: row[1],
    tier: String(row[2] || ""),
    expansion: String(row[3] || "").trim(),
    spell: cellPlainText(row[4]),
  })).filter((entry) => entry.expansion && entry.tier && entry.spell);
}

function missingRuneSpellMatches(tip) {
  if (!tip) return [];
  const names = new Set(tip.characterNames || []);
  const tiers = tip.tiers && tip.tiers.length ? new Set(tip.tiers) : null;
  return missingRuneSpellEntries().filter((entry) => {
    if (names.size && !names.has(entry.character)) return false;
    if (tip.expansion && entry.expansion !== tip.expansion) return false;
    if (tip.tier && entry.tier !== tip.tier) return false;
    if (tiers && !tiers.has(entry.tier)) return false;
    return true;
  }).sort((a, b) => {
    const byChar = compareValues(a.character, b.character);
    if (byChar) return byChar;
    const byLevel = compareValues(a.level, b.level);
    if (byLevel) return byLevel;
    return compareValues(a.spell, b.spell);
  });
}

function missingRuneTipHeading(tip, count) {
  const n = Number(count) || 0;
  const names = tip.characterNames || [];
  const who = names.length === 1
    ? ((spellCharacterMeta(names[0]) && spellCharacterMeta(names[0]).shortName) || names[0])
    : "";
  const tierBit = tip.tier ? tip.tier + " " : "";
  const runeWord = n === 1 ? "rune" : "runes";
  if (who) return who + " needs " + n + " " + tierBit + runeWord;
  return n + " " + tierBit + runeWord + " needed";
}

function placeRuneNeedTooltip(tip, anchor) {
  const rect = anchor.getBoundingClientRect();
  const width = tip.offsetWidth;
  const height = tip.offsetHeight;
  let left = rect.left;
  let top = rect.bottom + 8;
  if (left + width > window.innerWidth - 8) left = Math.max(8, window.innerWidth - width - 8);
  if (left < 8) left = 8;
  if (top + height > window.innerHeight - 8) top = Math.max(8, rect.top - height - 8);
  tip.style.left = left + "px";
  tip.style.top = top + "px";
}

function showRuneNeedTooltip(anchor, tipSpec) {
  hideRuneNeedTooltip();
  const entries = missingRuneSpellMatches(tipSpec);
  if (!anchor || !entries.length) return;
  const tip = el("div", "rune-need-tip");
  tip.id = "runeNeedTip";
  tip.setAttribute("role", "tooltip");
  tip.appendChild(el("div", "rune-need-tip-head", missingRuneTipHeading(tipSpec, entries.length)));
  const list = el("ul", "rune-need-tip-list");
  const mixedChars = new Set(entries.map((entry) => entry.character)).size > 1;
  entries.forEach((entry) => {
    const item = document.createElement("li");
    if (mixedChars) {
      const meta = spellCharacterMeta(entry.character);
      item.appendChild(el("span", "rune-need-tip-char", (meta && meta.shortName) || entry.character));
    }
    if (entry.level != null && entry.level !== "") {
      item.appendChild(el("span", "rune-need-tip-level", String(entry.level)));
    }
    item.appendChild(document.createTextNode(entry.spell));
    list.appendChild(item);
  });
  tip.appendChild(list);
  tip.addEventListener("mouseenter", cancelHideRuneNeedTooltip);
  tip.addEventListener("mouseleave", scheduleHideRuneNeedTooltip);
  document.body.appendChild(tip);
  runeNeedTip = tip;
  placeRuneNeedTooltip(tip, anchor);
}

function bindRuneNeedSpellTip(node, tipSpec) {
  if (!node || !tipSpec) return;
  const entries = missingRuneSpellMatches(tipSpec);
  if (!entries.length) return;
  node.classList.add("rune-need-tip-target");
  node.tabIndex = 0;
  node.setAttribute(
    "aria-label",
    missingRuneTipHeading(tipSpec, entries.length) + ": " + entries.map((entry) => entry.spell).join(", ")
  );
  node.addEventListener("mouseenter", () => {
    cancelHideRuneNeedTooltip();
    showRuneNeedTooltip(node, tipSpec);
  });
  node.addEventListener("mouseleave", scheduleHideRuneNeedTooltip);
  node.addEventListener("focus", () => showRuneNeedTooltip(node, tipSpec));
  node.addEventListener("blur", hideRuneNeedTooltip);
}

function coveredRuneStock(needLookup, stockLookup, characters, colIndices, blocks) {
  let needed = 0;
  let covered = 0;
  (blocks || []).forEach((block) => {
    (block.rows || []).forEach((row) => {
      colIndices.forEach((idx) => {
        const name = characters[idx];
        const need = Number(row.counts[idx]) || 0;
        const stock = stockLookup ? (stockLookup[name + "\0" + block.label + "\0" + row.tier] || 0) : 0;
        needed += need;
        covered += Math.min(need, stock);
      });
    });
  });
  return { needed, covered };
}

function topRuneTier(countsByTier) {
  let best = "";
  let bestCount = 0;
  SPELL_RUNE_TIERS.forEach((tier) => {
    const n = countsByTier[tier] || 0;
    if (n > bestCount) {
      best = tier;
      bestCount = n;
    }
  });
  return bestCount ? best + " · " + bestCount : "—";
}

function characterFilteredTableRows(section, opts) {
  const data = section.data;
  let rows = (data.rows || []).slice();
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
  if (!(opts && opts.ignoreRune) && data.runeColumn != null && state.runes[section.id]) {
    rows = rows.filter((r) => r[data.runeColumn] === state.runes[section.id]);
  }
  if (!(opts && opts.ignoreNotPurchased) && state.spellNotPurchased[section.id]) {
    rows = rows.filter((r) => spellNotPurchased(r));
  }
  if (!(opts && opts.ignoreUsefulRank) && state.usefulRank[section.id]) {
    rows = rows.filter((r) => String(r[4] || "") === state.usefulRank[section.id]);
  }
  return rows;
}

function sortedSpellRows(section, rows) {
  const sort = state.sorts[section.id] || { col: null, dir: 1 };
  const out = rows.slice();
  if (sort.col != null) {
    out.sort((a, b) => sort.dir * compareValues(a[sort.col], b[sort.col]));
  }
  return out;
}

function appendSortableSpellHead(table, section, columns) {
  const sort = state.sorts[section.id] || { col: null, dir: 1 };
  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  columns.forEach((col, idx) => {
    const th = el("th", sort.col === idx ? (sort.dir > 0 ? "sort-asc" : "sort-desc") : null, col);
    if (col === "Level") th.classList.add("spell-level-col");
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
}

function updateMissingSpellsContent(content, section) {
  hideHeaderTipBalloon();
  const data = section.data || {};
  const root = el("div", "spell-view");
  const scoped = characterFilteredTableRows(section, { ignoreRune: true, ignoreNotPurchased: true });
  const afterPurchased = state.spellNotPurchased[section.id]
    ? scoped.filter((row) => spellNotPurchased(row))
    : scoped;
  const runeFilter = state.runes[section.id] || "";
  const filtered = runeFilter
    ? afterPurchased.filter((row) => row[data.runeColumn] === runeFilter)
    : afterPurchased;
  const rows = sortedSpellRows(section, filtered);

  const notPurchasedCount = scoped.filter((row) => spellNotPurchased(row)).length;
  const characters = new Set(filtered.map((row) => row[data.characterColumn]));
  const runeCounts = {};
  filtered.forEach((row) => {
    const tier = String(row[data.runeColumn] || "");
    if (tier) runeCounts[tier] = (runeCounts[tier] || 0) + 1;
  });

  const kpis = el("div", "spell-kpi-grid");
  kpis.appendChild(spellKpiCard("Missing Spells", filtered.length, "", scoped.length));
  kpis.appendChild(spellKpiCard("Not Purchased", notPurchasedCount, notPurchasedCount ? "alert" : ""));
  kpis.appendChild(spellKpiCard("Characters Affected", characters.size));
  kpis.appendChild(spellKpiCard("Top Rune Tier Needed", topRuneTier(runeCounts)));
  root.appendChild(kpis);

  const pills = el("div", "spell-pill-bar");
  const scopedRuneCounts = {};
  afterPurchased.forEach((row) => {
    const tier = String(row[data.runeColumn] || "");
    if (tier) scopedRuneCounts[tier] = (scopedRuneCounts[tier] || 0) + 1;
  });
  pills.appendChild(spellFilterPill("All", afterPurchased.length, !runeFilter, () => {
    state.runes[section.id] = "";
    renderActivePanel();
  }));
  (data.runeOptions || SPELL_RUNE_TIERS).forEach((tier) => {
    pills.appendChild(spellFilterPill(tier, scopedRuneCounts[tier] || 0, runeFilter === tier, () => {
      state.runes[section.id] = runeFilter === tier ? "" : tier;
      renderActivePanel();
    }));
  });
  pills.appendChild(spellFilterPill(
    "Not Purchased only",
    notPurchasedCount,
    Boolean(state.spellNotPurchased[section.id]),
    () => {
      state.spellNotPurchased[section.id] = !state.spellNotPurchased[section.id];
      renderActivePanel();
    }
  ));
  root.appendChild(pills);

  if (!rows.length) {
    const miss = emptyStateForFilterMiss((data.rows || []).length > 0);
    renderEmptyState(
      root,
      miss || {
        title: data.empty || "Nothing to show in this section.",
        hint: "This section has no rows for the current report.",
      }
    );
    content.appendChild(root);
    return;
  }

  const card = el("section", "spell-card");
  const head = el("div", "spell-card-head");
  const title = el("div", "spell-card-title", "Missing Rk. III spells at levels 121–130");
  head.appendChild(title);
  const badges = el("div", "spell-card-badges");
  badges.appendChild(el("span", "spell-count-badge", "Showing " + rows.length + " of " + (data.rows || []).length + " spells"));
  head.appendChild(badges);
  card.appendChild(head);

  const wrap = el("div", "table-wrap");
  const table = document.createElement("table");
  table.className = "spell-table";
  appendSortableSpellHead(table, section, data.columns || ["Character", "Level", "Rune", "Expansion", "Spell"]);
  const tbody = document.createElement("tbody");
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    if (spellNotPurchased(row)) tr.classList.add("spell-row-unpurchased");
    const charTd = document.createElement("td");
    charTd.appendChild(spellCharCell(row[0], spellClassAbbr(row[0])));
    tr.appendChild(charTd);
    const levelTd = el("td", "spell-level-cell");
    levelTd.appendChild(spellLevelPill(row[1]));
    tr.appendChild(levelTd);
    const runeTd = document.createElement("td");
    runeTd.appendChild(runeTierPill(row[2], row[2] + " rune"));
    tr.appendChild(runeTd);
    tr.appendChild(expansionCell(row[3]));
    appendSpellNameCell(tr, row[4]);
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);
  wrap.appendChild(table);
  const body = el("div", "spell-card-body");
  body.appendChild(wrap);
  card.appendChild(body);
  root.appendChild(card);
  content.appendChild(root);
}

function updateMissingUsefulSpellsContent(content, section) {
  hideHeaderTipBalloon();
  const data = section.data || {};
  const root = el("div", "spell-view");
  const scoped = characterFilteredTableRows(section, { ignoreUsefulRank: true });
  const rankFilter = state.usefulRank[section.id] || "";
  const filtered = rankFilter
    ? scoped.filter((row) => String(row[4] || "") === rankFilter)
    : scoped;
  const rows = sortedSpellRows(section, filtered);

  const missingCount = scoped.filter((row) => String(row[4] || "") === "Missing").length;
  const rank1Count = scoped.filter((row) => String(row[4] || "") === "Rk. I").length;
  const rank2Count = scoped.filter((row) => String(row[4] || "") === "Rk. II").length;

  const kpis = el("div", "spell-kpi-grid");
  kpis.appendChild(spellKpiCard("Missing Useful Spells", filtered.length, "", scoped.length));
  kpis.appendChild(spellKpiCard("Not Owned", missingCount, missingCount ? "alert" : ""));
  kpis.appendChild(spellKpiCard("Rank 1 Owned", rank1Count));
  kpis.appendChild(spellKpiCard("Rank 2 Owned", rank2Count));
  root.appendChild(kpis);

  const pills = el("div", "spell-pill-bar");
  USEFUL_RANK_FILTERS.forEach((opt) => {
    const count = opt.match
      ? scoped.filter((row) => String(row[4] || "") === opt.match).length
      : scoped.length;
    pills.appendChild(spellFilterPill(opt.label, count, rankFilter === opt.value, () => {
      state.usefulRank[section.id] = rankFilter === opt.value ? "" : opt.value;
      renderActivePanel();
    }));
  });
  root.appendChild(pills);

  if (!rows.length) {
    const miss = emptyStateForFilterMiss((data.rows || []).length > 0);
    renderEmptyState(
      root,
      miss || {
        title: data.empty || "Nothing to show in this section.",
        hint: "This section has no rows for the current report.",
      }
    );
    content.appendChild(root);
    return;
  }

  const card = el("section", "spell-card");
  const head = el("div", "spell-card-head");
  head.appendChild(el("div", "spell-card-title", "Curated useful spells still in the MissingSpells file"));
  const badges = el("div", "spell-card-badges");
  badges.appendChild(el("span", "spell-count-badge", "Showing " + rows.length + " of " + (data.rows || []).length + " spells"));
  head.appendChild(badges);
  card.appendChild(head);

  const wrap = el("div", "table-wrap");
  const table = document.createElement("table");
  table.className = "spell-table";
  appendSortableSpellHead(
    table,
    section,
    data.columns || ["Character", "Level", "Expansion", "Spell", "Current Rank", "Comments"]
  );
  const tbody = document.createElement("tbody");
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    const rankClass = usefulRankClass(row[4]);
    if (rankClass) tr.classList.add(rankClass);
    const charTd = document.createElement("td");
    charTd.appendChild(spellCharCell(row[0], spellClassAbbr(row[0])));
    tr.appendChild(charTd);
    const levelTd = el("td", "spell-level-cell");
    levelTd.appendChild(spellLevelPill(row[1]));
    tr.appendChild(levelTd);
    tr.appendChild(expansionCell(row[2]));
    appendSpellNameCell(tr, row[3]);
    const rankTd = document.createElement("td");
    rankTd.appendChild(usefulRankPill(row[4]));
    tr.appendChild(rankTd);
    tr.appendChild(el("td", "spell-comments", cellPlainText(row[5])));
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);
  wrap.appendChild(table);
  const body = el("div", "spell-card-body");
  body.appendChild(wrap);
  card.appendChild(body);
  if (data.credit && data.credit.text && data.credit.url) {
    const footer = el("div", "spell-card-footer");
    const credit = el("p", "section-credit");
    const link = document.createElement("a");
    link.href = data.credit.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = data.credit.text;
    credit.appendChild(link);
    footer.appendChild(credit);
    card.appendChild(footer);
  }
  root.appendChild(card);
  content.appendChild(root);
}

function runeNeedOrStockCell(count, kind, extraBadge, tipSpec) {
  const n = Number(count) || 0;
  const td = el("td", n ? "count-cell" : "count-cell count-zero rune-zero");
  if (!n && !extraBadge) {
    td.textContent = "—";
    return td;
  }
  const inner = el("span", "rune-total-inner");
  if (n) {
    const badge = el("span", "rune-count-badge " + (kind === "stock" ? "rune-stock" : runeHeatClass(n)), String(n));
    if (kind === "need") bindRuneNeedSpellTip(badge, tipSpec);
    inner.appendChild(badge);
  } else {
    inner.appendChild(document.createTextNode("—"));
  }
  if (extraBadge) inner.appendChild(extraBadge);
  td.appendChild(inner);
  return td;
}

function buildRuneMatrixTable(opts) {
  const data = opts.data;
  const colIndices = opts.colIndices;
  const rows = opts.rows;
  const kind = opts.kind;
  const pattern = opts.pattern;
  const stockLookup = opts.stockLookup;
  const needLookup = opts.needLookup;
  const expansionLabel = opts.expansionLabel;
  const wrap = el("div", "table-wrap");
  const table = document.createElement("table");
  table.className = "rune-matrix-table";
  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  const tierTh = el("th", "sticky-col", "Rune tier");
  tierTh.style.cursor = "default";
  headRow.appendChild(tierTh);
  colIndices.forEach((idx) => {
    let meta = "";
    let sum = 0;
    rows.forEach((row) => { sum += Number(row.counts[idx]) || 0; });
    if (kind === "need") meta = sum ? sum + " needed" : "0 needed";
    else meta = sum ? sum + " on hand" : "none";
    headRow.appendChild(spellMatrixCharHeader(data, idx, meta));
  });
  const showTotal = kind !== "need";
  if (showTotal) {
    const totalTh = el("th", "rune-total-col", "Total");
    totalTh.style.cursor = "default";
    headRow.appendChild(totalTh);
  }
  thead.appendChild(headRow);
  table.appendChild(thead);

  const visibleTiers = rows.map((row) => row.tier);
  const visibleNames = colIndices.map((idx) => data.characters[idx]);
  const tbody = document.createElement("tbody");
  const colTotals = colIndices.map(() => 0);
  let grand = 0;
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    const tierTd = el("td", "sticky-col");
    tierTd.setAttribute("data-col-idx", "tier");
    tierTd.appendChild(runeTierPill(row.tier, runeItemName(pattern, row.tier)));
    tr.appendChild(tierTd);
    let rowTotal = 0;
    colIndices.forEach((idx, pos) => {
      const count = Number(row.counts[idx]) || 0;
      rowTotal += count;
      colTotals[pos] += count;
      let extra = null;
      if (kind === "need" && count && stockLookup) {
        extra = runeBagChip(characterBagCount(
          stockLookup,
          data.characters[idx],
          expansionLabel,
          row.tier
        ));
      }
      const td = runeNeedOrStockCell(count, kind, extra, {
        characterNames: [data.characters[idx]],
        expansion: expansionLabel,
        tier: row.tier,
      });
      td.setAttribute("data-col-idx", String(idx));
      tr.appendChild(td);
    });
    grand += rowTotal;
    if (showTotal) {
      let extra = null;
      if (kind === "stock" && needLookup) {
        const need = familyBagTotal(needLookup, data.characters, colIndices, expansionLabel, row.tier);
        if (need) extra = el("span", "rune-need-badge", "need " + need);
      }
      const totalTd = runeNeedOrStockCell(rowTotal, kind, extra, {
        characterNames: visibleNames,
        expansion: expansionLabel,
        tier: row.tier,
      });
      totalTd.classList.add("rune-total-col");
      tr.appendChild(totalTd);
    }
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);

  const tfoot = document.createElement("tfoot");
  const footRow = document.createElement("tr");
  footRow.appendChild(el("td", "sticky-col", "Total"));
  colTotals.forEach((sum, pos) => {
    const td = runeNeedOrStockCell(sum, kind, null, {
      characterNames: [data.characters[colIndices[pos]]],
      expansion: expansionLabel,
      tiers: visibleTiers,
    });
    td.setAttribute("data-col-idx", String(colIndices[pos]));
    footRow.appendChild(td);
  });
  if (showTotal) {
    const grandTd = runeNeedOrStockCell(grand, kind, null, {
      characterNames: visibleNames,
      expansion: expansionLabel,
      tiers: visibleTiers,
    });
    grandTd.classList.add("rune-total-col");
    footRow.appendChild(grandTd);
  }
  tfoot.appendChild(footRow);
  table.appendChild(tfoot);
  wrap.addEventListener("scroll", hideRuneNeedTooltip);
  wrap.appendChild(table);
  return wrap;
}

function appendRuneExpansionCard(content, section, opts) {
  const collapsed = spellCardIsCollapsed(section, opts.label, opts.defaultCollapsed);
  const card = el("section", "spell-card" + (collapsed ? " collapsed" : ""));
  const head = el("div", "spell-card-head");
  const toggle = el("button", "spell-card-toggle");
  toggle.type = "button";
  toggle.appendChild(el("span", "chevron"));
  toggle.appendChild(expansionTitleNode(opts.label));
  head.appendChild(toggle);
  const badges = el("div", "spell-card-badges");
  if (opts.pattern) badges.appendChild(el("span", "spell-pattern-chip", opts.pattern));
  const countBadge = el(
    "span",
    "spell-count-badge" + (opts.total ? "" : " zero"),
    opts.totalLabel
  );
  badges.appendChild(countBadge);
  if (opts.stockLabel) badges.appendChild(el("span", "rune-stock-badge", opts.stockLabel));
  head.appendChild(badges);
  card.appendChild(head);
  const body = el("div", "spell-card-body");
  body.appendChild(opts.table);
  card.appendChild(body);
  bindSpellCardToggle(card, section.id, opts.label, collapsed);
  content.appendChild(card);
}

function updateMissingRunesContent(content, section) {
  const data = section.data || {};
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  const expansion = state.expansions[section.id] || "";
  const blocks = expansion
    ? (data.blocks || []).filter((block) => block.label === expansion)
    : (data.blocks || []);
  const colIndices = sortedColumnIndices(section, blocks);
  const root = el("div", "spell-view");
  const stockSection = runeInventorySection();
  const stockLookup = stockSection ? matrixCountLookup(stockSection, "families") : null;

  const visibleRows = [];
  const tierCounts = {};
  const needing = new Set();
  blocks.forEach((block) => {
    (block.rows || []).forEach((row) => {
      if (q && !String(row.tier || "").toLowerCase().includes(q)) return;
      visibleRows.push({ block, row });
      colIndices.forEach((idx) => {
        const count = Number(row.counts[idx]) || 0;
        if (!count) return;
        needing.add(data.characters[idx]);
        tierCounts[row.tier] = (tierCounts[row.tier] || 0) + count;
      });
    });
  });
  const coverage = coveredRuneStock(
    null,
    stockLookup,
    data.characters || [],
    colIndices,
    blocks.map((block) => ({
      label: block.label,
      rows: (block.rows || []).filter((row) => !q || String(row.tier || "").toLowerCase().includes(q)),
    }))
  );

  const kpis = el("div", "spell-kpi-grid");
  kpis.appendChild(spellKpiCard("Total Runes Needed", coverage.needed, coverage.needed ? "alert" : "ok"));
  kpis.appendChild(spellKpiCard("Needing Runes", needing.size));
  kpis.appendChild(spellKpiCard("Top Needed Tier", topRuneTier(tierCounts)));
  if (stockLookup) {
    kpis.appendChild(spellKpiCard(
      "Covered by Bag Stock",
      coverage.covered + " / " + coverage.needed + " ready",
      coverage.needed && coverage.covered >= coverage.needed ? "ok" : ""
    ));
  } else {
    kpis.appendChild(spellKpiCard("Expansions Shown", blocks.length));
  }
  root.appendChild(kpis);

  if (!colIndices.length || !visibleRows.length) {
    renderEmptyState(root, {
      title: "No rows match the current filters.",
      hint: "Clear Search, Expansion, or Character filters to see more.",
    });
    content.appendChild(root);
    return;
  }

  blocks.forEach((block) => {
    const rows = (block.rows || []).filter((row) => !q || String(row.tier || "").toLowerCase().includes(q));
    if (!rows.length) return;
    let total = 0;
    rows.forEach((row) => {
      colIndices.forEach((idx) => { total += Number(row.counts[idx]) || 0; });
    });
    const blockCoverage = coveredRuneStock(
      null,
      stockLookup,
      data.characters || [],
      colIndices,
      [{ label: block.label, rows }]
    );
    appendRuneExpansionCard(root, section, {
      label: block.label,
      pattern: block.theme || "",
      total,
      totalLabel: total ? total + " needed" : "0 needed",
      stockLabel: stockLookup && total ? blockCoverage.covered + " ready" : "",
      defaultCollapsed: total === 0,
      table: buildRuneMatrixTable({
        data,
        colIndices,
        rows,
        kind: "need",
        pattern: block.theme || "",
        stockLookup,
        expansionLabel: block.label,
      }),
    });
  });
  content.appendChild(root);
}

function updateRuneInventoryContent(content, section) {
  const data = section.data || {};
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  const expansion = state.expansions[section.id] || "";
  const families = expansion
    ? (data.families || []).filter((family) => family.label === expansion)
    : (data.families || []);
  const colIndices = sortedColumnIndices(section, families);
  const root = el("div", "spell-view");
  const needSection = missingRunesSection();
  const needLookup = needSection ? matrixCountLookup(needSection, "blocks") : null;

  const holderTotals = {};
  let onHand = 0;
  let stocked = 0;
  let matched = 0;
  families.forEach((family) => {
    let familyTotal = 0;
    (family.rows || []).forEach((row) => {
      if (q && !String(row.tier || "").toLowerCase().includes(q)) return;
      colIndices.forEach((idx) => {
        const count = Number(row.counts[idx]) || 0;
        familyTotal += count;
        onHand += count;
        const name = data.characters[idx];
        holderTotals[name] = (holderTotals[name] || 0) + count;
        if (needLookup) {
          const need = needLookup[name + "\0" + family.label + "\0" + row.tier] || 0;
          matched += Math.min(count, need);
        }
      });
    });
    if (familyTotal) stocked += 1;
  });
  let topHolder = "—";
  let topCount = 0;
  Object.keys(holderTotals).forEach((name) => {
    if (holderTotals[name] > topCount) {
      topHolder = name;
      topCount = holderTotals[name];
    }
  });

  const kpis = el("div", "spell-kpi-grid");
  kpis.appendChild(spellKpiCard("Total Runes on Hand", onHand, onHand ? "ok" : ""));
  kpis.appendChild(spellKpiCard("Stocked Expansions", stocked, "", families.length));
  const holderMeta = spellCharacterMeta(topHolder);
  const holderLabel = topCount
    ? ((holderMeta && holderMeta.shortName) || topHolder) + " · " + topCount
    : "—";
  kpis.appendChild(spellKpiCard("Top Holder", holderLabel));
  if (needLookup) {
    kpis.appendChild(spellKpiCard("Matches Team Needs", matched, matched ? "ok" : ""));
  } else {
    kpis.appendChild(spellKpiCard("Rune Families", families.length));
  }
  root.appendChild(kpis);

  const visibleFamilies = families.filter((family) =>
    (family.rows || []).some((row) => !q || String(row.tier || "").toLowerCase().includes(q))
  );
  if (!colIndices.length || !visibleFamilies.length) {
    renderEmptyState(root, {
      title: "No rows match the current filters.",
      hint: "Clear Search, Expansion, or Character filters to see more.",
    });
    content.appendChild(root);
    return;
  }

  visibleFamilies.forEach((family) => {
    const rows = (family.rows || []).filter((row) => !q || String(row.tier || "").toLowerCase().includes(q));
    if (!rows.length) return;
    let total = 0;
    rows.forEach((row) => {
      colIndices.forEach((idx) => { total += Number(row.counts[idx]) || 0; });
    });
    appendRuneExpansionCard(root, section, {
      label: family.label,
      pattern: family.itemPattern || "",
      total,
      totalLabel: total ? total + " on hand" : "None on hand",
      stockLabel: "",
      defaultCollapsed: total === 0,
      table: buildRuneMatrixTable({
        data,
        colIndices,
        rows,
        kind: "stock",
        pattern: family.itemPattern || "",
        needLookup,
        expansionLabel: family.label,
      }),
    });
  });
  content.appendChild(root);
}
