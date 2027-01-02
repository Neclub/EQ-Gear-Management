function renderReportDiffBanner(content, section) {
  if (!section || section.id !== "team_gear") return;
  const diff = REPORT.reportDiff;
  if (!diff || !diff.hasChanges) return;
  const card = el("details", "report-diff-card");
  card.open = true;
  const datePart = String(diff.previousRunAt || "").slice(0, 10) || "previous run";
  const summary = document.createElement("summary");
  summary.textContent = "Changes since " + datePart;
  card.appendChild(summary);
  const body = el("div", "report-diff-body");
  (diff.gearChanges || []).forEach((row) => {
    const line = el("div", "report-diff-line");
    const upgrade = row.tierUpgrade ? " (tier upgrade)" : "";
    line.textContent = `${row.character} · ${row.slot}: ${row.oldName || "(empty)"} → ${row.newName || "(empty)"}${upgrade}`;
    body.appendChild(line);
  });
  (diff.countDeltas || []).forEach((row) => {
    const line = el("div", "report-diff-line");
    const sign = row.delta > 0 ? "+" : "";
    line.textContent = `${row.character} · ${row.label}: ${row.old} → ${row.new} (${sign}${row.delta})`;
    body.appendChild(line);
  });
  card.appendChild(body);
  content.appendChild(card);
}

const GEAR_BUCKET_KEYS = ["green", "yellow", "orange", "red", "evolver"];
const GEAR_UPGRADE_BUCKETS = { yellow: 1, orange: 1, red: 1 };

function gearFocusValue(sectionId) {
  return (state.gearFocus && state.gearFocus[sectionId]) || "";
}

function gearBucket(cell) {
  if (!cell) return "empty";
  const code = cell.tierCode || "";
  const buckets = (REPORT.theme && REPORT.theme.tierBuckets) || {};
  if (code && buckets[code]) return buckets[code];
  const color = String(((REPORT.theme && REPORT.theme.tierCodes) || {})[code] || "")
    .replace(/^#/, "")
    .toUpperCase();
  if (!color) return "red";
  const match = (REPORT.gearLegend || []).find(
    (entry) => String(entry.color || "").replace(/^#/, "").toUpperCase() === color
  );
  return (match && match.key) || "red";
}

function gearNeedsUpgrade(cell) {
  return Boolean(GEAR_UPGRADE_BUCKETS[gearBucket(cell)]);
}

function gearCellMatchesFocus(cell, focus) {
  if (!focus) return true;
  if (focus === "upgrades") return gearNeedsUpgrade(cell);
  return gearBucket(cell) === focus;
}

function gearCellSearchText(cell, slot) {
  const bits = [slot || ""];
  if (cell) {
    bits.push(cell.name || "", cell.label || "", cell.tierCode || "");
  }
  return bits.join(" ").toLowerCase();
}

function gearCharacterMeta(displayName) {
  return (REPORT.meta.characters || []).find((c) => c.name === displayName) || null;
}

function gearLegendColor(key) {
  const entry = (REPORT.gearLegend || []).find((item) => item.key === key);
  return entry && entry.color ? "#" + String(entry.color).replace(/^#/, "") : "var(--muted)";
}

function gearSlotFilteredRows(data) {
  return (data.rows || []).filter((row) => rowPassesSlotFilter(row));
}

function gearCharacterStats(rows, idx) {
  const stats = {
    green: 0,
    yellow: 0,
    orange: 0,
    red: 0,
    evolver: 0,
    empty: 0,
    equipped: 0,
    lagging: 0,
    caughtUp: 0,
    pct: 0,
  };
  (rows || []).forEach((row) => {
    const cell = row.cells[idx];
    const bucket = gearBucket(cell);
    if (bucket === "empty") {
      stats.empty += 1;
      return;
    }
    stats[bucket] = (stats[bucket] || 0) + 1;
    stats.equipped += 1;
    if (gearNeedsUpgrade(cell)) stats.lagging += 1;
    else stats.caughtUp += 1;
  });
  stats.pct = stats.equipped ? Math.round((stats.caughtUp / stats.equipped) * 100) : 0;
  return stats;
}

function gearSortedColumnIndices(section, rows) {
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
    if (mode === "upgrades") {
      const sa = gearCharacterStats(rows, a);
      const sb = gearCharacterStats(rows, b);
      if (sb.lagging !== sa.lagging) return sb.lagging - sa.lagging;
      if (sb.red !== sa.red) return sb.red - sa.red;
      if (sb.orange !== sa.orange) return sb.orange - sa.orange;
      return compareValues(nameOf(a), nameOf(b));
    }
    return 0;
  });
  return sorted;
}

function gearLegendCounts(section) {
  const counts = { green: 0, yellow: 0, orange: 0, red: 0, evolver: 0 };
  if (!section || !section.data) return counts;
  const data = section.data;
  const colIndices = filteredColumnIndices(data.characters);
  gearSlotFilteredRows(data).forEach((row) => {
    colIndices.forEach((idx) => {
      const bucket = gearBucket(row.cells[idx]);
      if (Object.prototype.hasOwnProperty.call(counts, bucket)) counts[bucket] += 1;
    });
  });
  return counts;
}

function gearRowMatchesSearch(row, colIndices, q) {
  if (!q) return true;
  const bits = [row.slot];
  colIndices.forEach((idx) => {
    const cell = row.cells[idx];
    if (!cell) return;
    bits.push(cell.name || "", cell.label || "", cell.tierCode || "");
  });
  return bits.join(" ").toLowerCase().includes(q);
}

function gearRowMatchesFocus(row, colIndices, focus) {
  if (!focus) return true;
  return colIndices.some((idx) => gearCellMatchesFocus(row.cells[idx], focus));
}

function gearSlotNeeds(row, colIndices) {
  const breakdown = { yellow: 0, orange: 0, red: 0, lagging: 0, equipped: 0 };
  colIndices.forEach((idx) => {
    const cell = row.cells[idx];
    if (!cell) return;
    breakdown.equipped += 1;
    const bucket = gearBucket(cell);
    if (!GEAR_UPGRADE_BUCKETS[bucket]) return;
    breakdown[bucket] += 1;
    breakdown.lagging += 1;
  });
  return breakdown;
}

function gearApplyCellState(td, cell, q, focus, slot) {
  const searchText = gearCellSearchText(cell, slot);
  if (q) {
    const hit = searchText.includes(q);
    td.classList.add(hit ? "gear-search-hit" : "gear-search-dim");
  }
  if (focus) {
    const hit = gearCellMatchesFocus(cell, focus);
    td.classList.add(hit ? "gear-focus-hit" : "gear-dim");
  }
}

function gearApplyTierFill(td, cell) {
  const style = gearStyle(cell);
  if (style && style !== "empty") {
    td.setAttribute("style", style);
    td.classList.add("gear-colored");
  }
}

function gearItemIcon(cell) {
  const card = cell ? itemInspectCard(cell.itemId) : null;
  const uri = card ? itemInspectIconUri(card.iconId) : "";
  if (!uri) return null;
  const img = document.createElement("img");
  img.className = "gear-item-icon";
  img.src = uri;
  img.alt = "";
  img.width = 18;
  img.height = 18;
  return img;
}

function gearCharBar(stats) {
  const bar = el("span", "gear-char-bar");
  const total = GEAR_BUCKET_KEYS.reduce((sum, key) => sum + (stats[key] || 0), 0);
  if (!total) return bar;
  GEAR_BUCKET_KEYS.forEach((key) => {
    const n = stats[key] || 0;
    if (!n) return;
    const seg = el("span", "gear-char-bar-seg");
    seg.style.width = ((n / total) * 100).toFixed(1) + "%";
    seg.style.background = gearLegendColor(key);
    bar.appendChild(seg);
  });
  return bar;
}

function gearDumpAgeBadge(meta) {
  if (!meta || !meta.dumpAgeLabel) return null;
  const cls = meta.dumpStale ? "gear-stale-badge stale" : "gear-stale-badge";
  const badge = el("span", cls, meta.dumpAgeLabel);
  const bits = [];
  if (meta.dumpExportedAt) bits.push("Exported " + meta.dumpExportedAt);
  bits.push(meta.dumpAgeLabel);
  if (meta.dumpStale) bits.push("stale dump");
  badge.title = bits.join(" · ");
  return badge;
}

function gearColumnHeader(data, idx, rows) {
  const th = el("th");
  const name = data.characters[idx];
  const stats = gearCharacterStats(rows, idx);
  const wrap = el("div", "gear-col-head");
  const head = el("span", "char-head");
  const dot = el("span", "char-dot");
  const color = charColor(idx);
  dot.style.background = color.dot;
  head.appendChild(dot);
  head.appendChild(document.createTextNode(name));
  const dumpAge = gearDumpAgeBadge(gearCharacterMeta(name));
  if (dumpAge) head.appendChild(dumpAge);
  wrap.appendChild(head);
  const meta = el(
    "div",
    "gear-char-meta",
    stats.caughtUp + "/" + stats.equipped + (stats.lagging ? " · " + stats.lagging + " need" : "")
  );
  wrap.appendChild(meta);
  wrap.appendChild(gearCharBar(stats));
  th.appendChild(wrap);
  return th;
}

function gearGroupRow(label, colSpan) {
  const tr = el("tr", "gear-group-row");
  const td = el("td", null, label);
  td.colSpan = colSpan;
  tr.appendChild(td);
  return tr;
}

function updateGearMatrixContent(content, section, tierMode) {
  const data = section.data;
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  const focus = gearFocusValue(section.id);
  const slotRows = gearSlotFilteredRows(data);
  const colIndices = gearSortedColumnIndices(section, slotRows);
  renderReportDiffBanner(content, section);

  const visibleRows = slotRows.filter(
    (row) => gearRowMatchesSearch(row, colIndices, q) && gearRowMatchesFocus(row, colIndices, focus)
  );
  if (!colIndices.length || !visibleRows.length) {
    renderEmptyState(content, {
      title: "No rows match the current filters.",
      hint: "Clear Search, Focus, Visible slots, or Character filters to see more.",
    });
    return;
  }

  const wrap = el("div", "table-wrap");
  const table = document.createElement("table");
  table.className = tierMode ? "gear-table gear-table--tiers" : "gear-table gear-table--items";
  const extraCols = (tierMode ? 1 : 0) + 1;
  const colSpan = colIndices.length + extraCols;

  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  const slotTh = el("th", "sticky-col");
  slotTh.appendChild(icon("icon-pin"));
  slotTh.appendChild(document.createTextNode(" Slot"));
  headRow.appendChild(slotTh);
  colIndices.forEach((idx) => {
    const th = gearColumnHeader(data, idx, slotRows);
    if (tierMode) th.setAttribute("data-col-idx", String(idx));
    headRow.appendChild(th);
  });
  if (tierMode) {
    const needsTh = el("th", "gear-needs-col", "Needs");
    needsTh.title = "Characters below current tier in this slot";
    headRow.appendChild(needsTh);
  }
  thead.appendChild(headRow);
  table.appendChild(thead);

  const showGroups =
    state.slotFilter === "all" &&
    visibleRows.some((row) => row.visibility === "Visible") &&
    visibleRows.some((row) => row.visibility === "Non-visible");
  let lastVisibility = "";

  const tbody = document.createElement("tbody");
  visibleRows.forEach((row) => {
    if (showGroups && row.visibility !== lastVisibility) {
      const label = row.visibility === "Visible" ? "Visible Slots" : "Non-visible Slots";
      tbody.appendChild(gearGroupRow(label, colSpan));
      lastVisibility = row.visibility;
    }

    const tr = document.createElement("tr");
    tr.appendChild(el("td", "sticky-col", row.slot));
    colIndices.forEach((idx) => {
      const cell = row.cells[idx];
      const td = document.createElement("td");
      if (tierMode) td.setAttribute("data-col-idx", String(idx));
      if (!cell) {
        td.className = "empty";
      } else if (tierMode) {
        const label = cell.label || "";
        if (cell.url) {
          const a = document.createElement("a");
          a.href = cell.url;
          a.target = "_blank";
          a.rel = "noopener";
          a.textContent = label;
          if (cell.name && !itemInspectCard(cell.itemId)) a.title = cell.name;
          td.appendChild(a);
          bindItemInspectCard(a, cell.itemId, cell.equippedAugs);
        } else {
          td.textContent = label;
          if (cell.name && !itemInspectCard(cell.itemId)) td.title = cell.name;
          bindItemInspectCard(td, cell.itemId, cell.equippedAugs);
        }
        gearApplyTierFill(td, cell);
      } else {
        const inner = el("div", "gear-item-cell");
        const iconImg = gearItemIcon(cell);
        if (iconImg) inner.appendChild(iconImg);
        const body = el("div", "gear-item-body");
        if (cell.url) {
          const a = document.createElement("a");
          a.className = "gear-item-link";
          a.href = cell.url;
          a.target = "_blank";
          a.rel = "noopener";
          a.textContent = cell.name;
          body.appendChild(a);
          bindItemInspectCard(a, cell.itemId, cell.equippedAugs);
        } else {
          const name = el("span", "gear-item-link", cell.name);
          body.appendChild(name);
          bindItemInspectCard(td, cell.itemId, cell.equippedAugs);
        }
        if (cell.tierCode) body.appendChild(el("span", "gear-tier-tag", cell.tierCode));
        inner.appendChild(body);
        td.appendChild(inner);
        gearApplyTierFill(td, cell);
      }
      gearApplyCellState(td, cell, q, focus, row.slot);
      tr.appendChild(td);
    });
    if (tierMode) {
      const needs = gearSlotNeeds(row, colIndices);
      const td = el("td", "gear-needs-col");
      td.textContent = needs.lagging + "/" + colIndices.length;
      if (!needs.lagging) td.classList.add("gear-needs-zero");
      td.title = needs.yellow + " yellow · " + needs.orange + " orange · " + needs.red + " red";
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);

  if (tierMode) {
    const tfoot = document.createElement("tfoot");
    const footRow = el("tr", "gear-tfoot-row");
    footRow.appendChild(el("td", "sticky-col", "Needs"));
    let teamLag = 0;
    colIndices.forEach((idx) => {
      const stats = gearCharacterStats(visibleRows, idx);
      const td = document.createElement("td");
      td.setAttribute("data-col-idx", String(idx));
      td.textContent = String(stats.lagging);
      if (!stats.lagging) td.classList.add("gear-needs-zero");
      footRow.appendChild(td);
      teamLag += stats.lagging;
    });
    footRow.appendChild(el("td", "gear-needs-col", String(teamLag)));
    tfoot.appendChild(footRow);
    table.appendChild(tfoot);
  }

  wrap.appendChild(table);
  content.appendChild(wrap);
}


function missingOresNameCell(url, row) {
  if (row.isTotal || !row.itemId) return el("td", row.isTotal ? "ore-total-label" : null, row.tier);
  const td = document.createElement("td");
  td.innerHTML = slot2ItemLink(url, row.tier, row.itemId);
  return td;
}

function missingOresCountCell(count, hasEvolver) {
  const hasCount = Number(count) > 0;
  const td = el(
    "td",
    hasCount || hasEvolver ? "count-cell ore-need-cell" : "count-cell count-zero ore-need-cell"
  );
  if (!hasCount && !hasEvolver) return td;
  const inner = el("span", "ore-need-inner");
  if (hasCount) inner.appendChild(document.createTextNode(String(count)));
  if (hasEvolver) {
    const gem = document.createElement("span");
    gem.className = "raid-bis-evolver raid-bis-tip";
    gem.dataset.tip = "Evolver";
    gem.tabIndex = 0;
    gem.setAttribute("aria-label", "Evolver");
    gem.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#icon-evolver"></use></svg>';
    inner.appendChild(gem);
  }
  td.appendChild(inner);
  return td;
}

function updateMissingOresContent(content, section) {
  const data = section.data;
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  const blocks = data.blocks || [];
  const colIndices = sortedColumnIndices(section, blocks);
  const url = data.eqResourceItemUrl;

  blocks.forEach((block) => {
    if (block.label) content.appendChild(el("div", "block-title", block.label));
    if (block.theme) content.appendChild(el("div", "block-sub", block.theme));
    const wrap = el("div", "table-wrap");
    const table = document.createElement("table");
    const headRow = document.createElement("tr");
    headRow.appendChild(el("th", null, "Ore"));
    colIndices.forEach((idx) => headRow.appendChild(el("th", null, data.characters[idx])));
    table.appendChild(document.createElement("thead")).appendChild(headRow);
    const tbody = document.createElement("tbody");
    (block.rows || []).forEach((row) => {
      if (q && !String(row.tier || "").toLowerCase().includes(q)) return;
      if (q && row.isTotal) return;
      const tr = document.createElement("tr");
      if (row.isTotal) tr.classList.add("ore-total-row");
      tr.appendChild(missingOresNameCell(url, row));
      colIndices.forEach((idx) => {
        const count = row.counts[idx] || 0;
        const hasEvolver = !row.isTotal && Boolean((row.evolvers || [])[idx]);
        tr.appendChild(missingOresCountCell(count, hasEvolver));
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    content.appendChild(wrap);
  });
  raidBisBindTipBalloons(content);
}


const RAID_BIS_SLOT_CLASS = {
  "Ear-1": "s-ear1",
  Head: "s-head",
  Face: "s-face",
  "Ear-2": "s-ear2",
  Chest: "s-chest",
  Neck: "s-neck",
  Arms: "s-arms",
  Back: "s-back",
  Waist: "s-waist",
  Shoulders: "s-shoulders",
  "Wrist-1": "s-wrist1",
  "Wrist-2": "s-wrist2",
  Legs: "s-legs",
  Hands: "s-hands",
  Charm: "s-charm",
  Feet: "s-feet",
  "Fingers-1": "s-fingers1",
  "Fingers-2": "s-fingers2",
  "Power Source": "s-powersource",
  Primary: "s-primary",
  Secondary: "s-secondary",
  Range: "s-range",
  Ammo: "s-ammo",
};
const RAID_BIS_LAYOUT = [
  "Ear-1", "Head", "Face", "Ear-2",
  "Chest", "Neck",
  "Arms", "Back",
  "Waist", "Shoulders",
  "Wrist-1", "Wrist-2",
  "Legs", "Hands", "Charm", "Feet",
  "Fingers-1", "Fingers-2", "Power Source",
  "Primary", "Secondary", "Range", "Ammo",
];

function raidBisMatchesChar(ch, sectionId) {
  const toolbar = state.chars[sectionId || "raid_bis"] || "";
  if (toolbar) {
    return ch.personaKey === toolbar || ch.displayName === toolbar || ch.character === toolbar;
  }
  const targets = selectedCharacterNames();
  if (!targets) return true;
  return targets.some((name) => name === ch.displayName || name === ch.character);
}

function raidBisItemHtml(url, name, id, icons, iconId) {
  if (!name) return "";
  const href = slot2ItemHref(url, id);
  const idAttr = id ? ` data-item-id="${slot2Esc(String(id))}"` : "";
  if (iconId && icons && icons[iconId]) {
    const img = `<img src="${slot2Esc(icons[iconId])}" alt="${slot2Esc(name)}">`;
    if (id) {
      return `<a href="${slot2Esc(href)}" target="_blank" rel="noopener"${idAttr}>${img}</a>`;
    }
    return img;
  }
  if (id) {
    return `<a href="${slot2Esc(href)}" target="_blank" rel="noopener"${idAttr}>${slot2Esc(name)}</a>`;
  }
  return slot2Esc(name);
}

function raidBisFormatDeltas(deltas, keys, labels) {
  const parts = [];
  (keys || []).forEach((k) => {
    if (!deltas || deltas[k] == null || !Number(deltas[k])) return;
    const label = (labels && labels[k]) || k;
    const n = Number(deltas[k]);
    parts.push(`${n > 0 ? "+" : ""}${n} ${label}`);
  });
  return parts.join(", ");
}

function raidBisFormatDeltasHtml(deltas, keys, labels) {
  const parts = [];
  (keys || []).forEach((k) => {
    if (!deltas || deltas[k] == null || !Number(deltas[k])) return;
    const label = (labels && labels[k]) || k;
    const n = Number(deltas[k]);
    const token = `${n > 0 ? "+" : ""}${n} ${label}`;
    const cls = n > 0 ? "raid-bis-delta-pos" : "raid-bis-delta-neg";
    parts.push(`<span class="${cls}">${slot2Esc(token)}</span>`);
  });
  return parts.join(", ");
}

function raidBisTierBadgeHtml(tier) {
  const t = String(tier || "").trim().toUpperCase();
  if (!t) return "";
  const extra = t === "T1" ? " raid-bis-tier-t1" : t === "T2" ? " raid-bis-tier-t2" : "";
  return `<span class="raid-bis-tier${extra}">${slot2Esc(t)}</span>`;
}

function raidBisSumDeltas(rows) {
  const totals = {};
  rows.forEach((r) => {
    Object.keys(r || {}).forEach((k) => {
      const v = Number(r[k]) || 0;
      if (!v) return;
      totals[k] = (totals[k] || 0) + v;
    });
  });
  return totals;
}

function raidBisApplyWaistChoice(ch, slot) {
  if (!slot || slot.gearSlot !== "Waist" || !(slot.choices || []).length) return slot;
  const key = ch.personaKey || ch.displayName || ch.character;
  const saved = state.raidBisWaist[key];
  let choice = null;
  if (saved != null) {
    choice = slot.choices.find((c) => String(c.itemId) === String(saved)) || null;
  }
  if (!choice) {
    choice = slot.choices.find((c) => c.itemId === slot.recommendedId)
      || slot.choices[0];
  }
  return Object.assign({}, slot, {
    recommendedName: choice.name,
    recommendedId: choice.itemId,
    recommendedTier: choice.tier || slot.recommendedTier,
    recommendedIconId: choice.iconId || slot.recommendedIconId,
    deltas: choice.deltas || {},
    deltaText: choice.deltaText || "",
    status: choice.status || slot.status,
    scoreGain: choice.scoreGain != null ? choice.scoreGain : slot.scoreGain,
    vendorCost: choice.vendorCost != null ? choice.vendorCost : slot.vendorCost,
    vendorItemName: choice.vendorItemName || slot.vendorItemName,
    vendorItemId: choice.vendorItemId || slot.vendorItemId,
    _waistChoiceId: choice.itemId,
  });
}

function raidBisResolvedSlots(ch) {
  return (ch.slots || []).map((s) =>
    s.gearSlot === "Waist" ? raidBisApplyWaistChoice(ch, s) : s
  );
}

function raidBisWaistSelectHtml(url, slot) {
  const choices = slot.choices || [];
  if (!choices.length) {
    return slot.recommendedName
      ? slot2ItemLink(url, slot.recommendedName, slot.recommendedId) + raidBisTierBadgeHtml(slot.recommendedTier)
      : '<span class="muted-cell">—</span>';
  }
  const selected = slot._waistChoiceId || slot.recommendedId;
  let opts = "";
  choices.forEach((c) => {
    const sel = String(c.itemId) === String(selected) ? " selected" : "";
    const label = `${c.name} (${c.effectLabel})`;
    opts += `<option value="${slot2Esc(String(c.itemId))}"${sel}>${slot2Esc(label)}</option>`;
  });
  const href = slot.recommendedId
    ? slot2ItemHref(url, slot.recommendedId)
    : "";
  const idAttr = slot.recommendedId
    ? ` data-item-id="${slot2Esc(String(slot.recommendedId))}"`
    : "";
  const link = href
    ? `<a class="waist-link" href="${slot2Esc(href)}" target="_blank" rel="noopener"${idAttr}>${slot2Esc(slot.recommendedName || "EQ Resource")}</a>${raidBisTierBadgeHtml(slot.recommendedTier)}`
    : "";
  return `<div class="raid-bis-waist-pick"><select data-raid-bis-waist="1">${opts}</select>${link}</div>`;
}

function raidBisSlotCurrencyName(slot, currencyName) {
  return (slot && slot.vendorCurrencyName) || currencyName || "";
}

function raidBisSlotCurrencyIconId(slot, currencyIconId) {
  return (slot && slot.vendorCurrencyIconId) || currencyIconId || "";
}

function raidBisCostTip(slot, currencyName) {
  if (slot.vendorCost == null || slot.vendorCost === "") return "";
  const amount = String(slot.vendorCost);
  const currName = raidBisSlotCurrencyName(slot, currencyName);
  const curr = currName ? ` ${currName}` : "";
  const ore = slot.vendorItemName && slot.vendorItemName !== slot.recommendedName
    ? ` · ${slot.vendorItemName}`
    : "";
  return amount + curr + ore;
}

function raidBisCoinHtml(slot, currencyName, icons, currencyIconId) {
  const tip = raidBisCostTip(slot, currencyName);
  if (!tip) return "";
  let inner = '<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#icon-coins"></use></svg>';
  const iconId = raidBisSlotCurrencyIconId(slot, currencyIconId);
  if (iconId && icons && icons[iconId]) {
    inner = `<img src="${slot2Esc(icons[iconId])}" alt="">`;
  }
  const alt = slot.vendorCurrencyName && currencyName && slot.vendorCurrencyName !== currencyName
    ? " raid-bis-coin-alt"
    : "";
  return `<span class="raid-bis-coin raid-bis-tip${alt}" data-tip="${slot2Esc(tip)}" tabindex="0">${inner}<span class="raid-bis-coin-amt">${slot2Esc(String(slot.vendorCost))}</span></span>`;
}

const RAID_BIS_WAIST_HINT = "Waist is a personal choice among Overdrive Punch, Treaded Boon of Potential, and Crippling Slicer.";

function hideRaidBisTipBalloon() {
  document.getElementById("raidBisCoinBalloon")?.remove();
}

function raidBisSectionTips(currencyName, gearMode) {
  const mode = String(gearMode || "raid").toLowerCase();
  if (mode === "group" || mode === "f2p") {
    const lines = [
      mode === "f2p"
        ? "F2P BiS uses group-content gear and skips Prestige items."
        : "Group BiS uses group-content gear for each slot.",
      "Raid vendor coins and Missing Ores appear only when Gear options is Raid.",
      "Waist belts are a personal choice — pick among the listed effect belts in Best in slot.",
    ];
    return lines;
  }
  const lines = [
    "Current raid gear for most slots; ears also compete with the previous expansion when those score higher.",
    "Evolvers outrank current-expansion T2. A worn Evolver stays until a newer Evolver for the same slot is available.",
    "Waist belts are a personal choice — pick among the three effect belts in Best in slot.",
  ];
  if (currencyName) {
    lines.push(
      `Enter this character's ${currencyName} to mark the best vendor ore purchase(s) among upgrades.`
    );
  }
  return lines;
}

function showRaidBisTipBalloon(anchor, text) {
  hideRaidBisTipBalloon();
  if (!anchor || !text || (Array.isArray(text) && !text.length)) return;
  const balloon = el("div", "copy-balloon raid-bis-coin-balloon");
  balloon.id = "raidBisCoinBalloon";
  if (Array.isArray(text)) {
    balloon.classList.add("raid-bis-title-balloon");
    const list = document.createElement("ul");
    list.className = "raid-bis-tip-list";
    text.forEach((line) => {
      const item = document.createElement("li");
      item.textContent = line;
      list.appendChild(item);
    });
    balloon.appendChild(list);
  } else {
    if (String(text).length > 80) balloon.classList.add("raid-bis-title-balloon");
    balloon.appendChild(el("div", "copy-balloon-name", text));
  }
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

function hideRaidBisCoinBalloon() {
  hideRaidBisTipBalloon();
}

function showRaidBisCoinBalloon(anchor, text) {
  showRaidBisTipBalloon(anchor, text);
}

function raidBisBindTipBalloons(root) {
  root.querySelectorAll(".raid-bis-tip").forEach((node) => {
    const tip = node.getAttribute("data-tip") || "";
    node.addEventListener("mouseenter", () => showRaidBisTipBalloon(node, tip));
    node.addEventListener("mouseleave", hideRaidBisTipBalloon);
    node.addEventListener("focus", () => showRaidBisTipBalloon(node, tip));
    node.addEventListener("blur", hideRaidBisTipBalloon);
  });
}

function raidBisBindCoinBalloons(root) {
  raidBisBindTipBalloons(root);
}

function raidBisHelpHtml(slot) {
  if (slot.gearSlot !== "Waist" || !(slot.choices || []).length) return "";
  return `<span class="raid-bis-help raid-bis-tip" data-tip="${slot2Esc(RAID_BIS_WAIST_HINT)}" tabindex="0" aria-label="Waist note"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#icon-help"></use></svg></span>`;
}

function raidBisDeltaCellHtml(slot, ch) {
  let note = slot.note || "";
  if ((slot.choices || []).length && note.includes(RAID_BIS_WAIST_HINT)) {
    note = note.replace(RAID_BIS_WAIST_HINT, "").trim();
  }
  const showNote = note && (slot.status !== "bis" || slot.petFocus);
  const noteHtml = showNote ? `<div class="muted-cell">${slot2Esc(note)}</div>` : "";
  const deltaHtml = (slot.deltas && Object.keys(slot.deltas).length)
    ? (raidBisFormatDeltasHtml(slot.deltas, ch && ch.displayDeltaKeys, ch && ch.statLabels) || "—")
    : slot2Esc(slot.deltaText || "—");
  return `<span class="raid-bis-delta-main">${deltaHtml}${raidBisHelpHtml(slot)}</span>${noteHtml}`;
}

function raidBisRecCellHtml(url, slot, currencyName, icons, currencyIconId) {
  const rec = slot.gearSlot === "Waist" && (slot.choices || []).length
    ? raidBisWaistSelectHtml(url, slot)
    : (slot.recommendedName
      ? slot2ItemLink(url, slot.recommendedName, slot.recommendedId) + raidBisTierBadgeHtml(slot.recommendedTier)
      : '<span class="muted-cell">—</span>');
  return `<div class="raid-bis-rec">${rec}${raidBisCoinHtml(slot, currencyName, icons, currencyIconId)}<span class="raid-bis-best-buy" data-best-purchase="1" hidden>Best Purchase</span></div>`;
}

function raidBisEvolverHtml(slot) {
  if (!slot.currentIsEvolver) return "";
  return `<span class="raid-bis-evolver raid-bis-tip" data-tip="Evolver" tabindex="0" aria-label="Evolver"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#icon-evolver"></use></svg></span>`;
}

function raidBisEquippedHtml(url, slot) {
  let name = slot.currentName
    ? slot2ItemLink(url, slot.currentName, slot.currentId)
    : '<span class="muted-cell">(empty)</span>';
  if (slot.currentName && slot.currentId) {
    name = name.replace(
      'data-item-id="',
      `data-equipped-slot="${slot2Esc(slot.gearSlot)}" data-item-id="`
    );
  }
  name += raidBisTierBadgeHtml(slot.currentTier);
  const gem = raidBisEvolverHtml(slot);
  if (!gem && !slot.currentTier) return name;
  return `<div class="raid-bis-equipped">${name}${gem}</div>`;
}

function raidBisPurchaseCandidates(slots, currencyName) {
  return (slots || []).filter((s) => {
    if (s.scored === false || s.status === "bis" || s.status === "weapon") return false;
    if (s.currentIsEvolver) return false;
    // Previous-expansion ear costs use a different currency — skip for this coin box.
    if (s.vendorCurrencyName && currencyName && s.vendorCurrencyName !== currencyName) {
      return false;
    }
    return Number(s.vendorCost) > 0 && Number(s.scoreGain) > 0;
  }).map((s) => ({
    gearSlot: s.gearSlot,
    cost: Number(s.vendorCost),
    scoreGain: Number(s.scoreGain) || 0,
    itemId: s.recommendedId || 0,
    name: s.recommendedName || "",
  }));
}

function raidBisOrdinal(n) {
  const mod100 = n % 100;
  if (mod100 >= 11 && mod100 <= 13) return `${n}th`;
  switch (n % 10) {
    case 1: return `${n}st`;
    case 2: return `${n}nd`;
    case 3: return `${n}rd`;
    default: return `${n}th`;
  }
}

function raidBisBuyOrder(a, b) {
  // Higher score gain per coin, then higher gain, then lower cost.
  // Keep in sync with inventory_parser.raid_bis.vendor._buy_order.
  const perA = a.scoreGain / a.cost;
  const perB = b.scoreGain / b.cost;
  if (Math.abs(perB - perA) > 1e-9) return perB - perA;
  if (Math.abs(b.scoreGain - a.scoreGain) > 1e-9) return b.scoreGain - a.scoreGain;
  return a.cost - b.cost;
}

function raidBisBestPurchases(items, coins) {
  // Keep in sync with inventory_parser.raid_bis.vendor.best_purchases.
  const budget = Math.max(0, Math.floor(Number(coins) || 0));
  if (budget <= 0) return [];
  let aff = (items || []).filter((it) => it.cost > 0 && it.scoreGain > 0 && it.cost <= budget);
  if (!aff.length) return [];
  if (aff.length > 20) {
    aff = aff.slice().sort((a, b) => (b.scoreGain / b.cost) - (a.scoreGain / a.cost)).slice(0, 20);
  }
  const n = aff.length;
  let bestGain = -1;
  let bestCount = -1;
  let bestCost = 0;
  let bestMask = 0;
  const limit = 1 << n;
  for (let mask = 1; mask < limit; mask++) {
    let cost = 0;
    let gain = 0;
    let count = 0;
    let over = false;
    for (let i = 0; i < n; i++) {
      if (!(mask & (1 << i))) continue;
      cost += aff[i].cost;
      if (cost > budget) { over = true; break; }
      gain += aff[i].scoreGain;
      count += 1;
    }
    if (over) continue;
    let better = gain > bestGain + 1e-9;
    if (!better && Math.abs(gain - bestGain) <= 1e-9) {
      if (count > bestCount) better = true;
      else if (count === bestCount && cost < bestCost) better = true;
    }
    if (better) {
      bestGain = gain;
      bestCount = count;
      bestCost = cost;
      bestMask = mask;
    }
  }
  const out = [];
  for (let i = 0; i < n; i++) {
    if (bestMask & (1 << i)) out.push(aff[i]);
  }
  out.sort(raidBisBuyOrder);
  return out;
}

function raidBisApplyPurchases(card, slots, coins, currencyName) {
  const picks = raidBisBestPurchases(
    raidBisPurchaseCandidates(slots, currencyName),
    coins
  );
  const rankBySlot = new Map(picks.map((p, i) => [p.gearSlot, i + 1]));
  card.querySelectorAll("tr[data-gear-slot]").forEach((tr) => {
    const bubble = tr.querySelector("[data-best-purchase]");
    if (!bubble) return;
    const rank = rankBySlot.get(tr.getAttribute("data-gear-slot"));
    if (!rank) {
      bubble.hidden = true;
      bubble.textContent = "Best Purchase";
      return;
    }
    bubble.hidden = false;
    bubble.textContent = picks.length === 1 ? "Best Purchase" : raidBisOrdinal(rank);
  });
  const summary = card.querySelector("[data-raid-bis-buy-summary]");
  if (!summary) return;
  const curr = currencyName || "coins";
  if (!picks.length) {
    summary.textContent = coins > 0 ? "Not enough coins for a vendor upgrade." : "";
    return;
  }
  const total = picks.reduce((sum, p) => sum + p.cost, 0);
  if (picks.length === 1) {
    summary.textContent = `Best purchase: ${picks[0].gearSlot} (${total} ${curr})`;
    return;
  }
  const order = picks.map((p, i) => `${i + 1} ${p.gearSlot}`).join(" · ");
  summary.textContent = `${order} · ${total} ${curr}`;
}

const RAID_BIS_CLASS_THEMES = {
  BER: { color: "#f97316", bg: "rgba(249, 115, 22, 0.16)" },
  BRD: { color: "#eab308", bg: "rgba(234, 179, 8, 0.16)" },
  BST: { color: "#84cc16", bg: "rgba(132, 204, 22, 0.16)" },
  CLR: { color: "#22c55e", bg: "rgba(34, 197, 94, 0.16)" },
  DRU: { color: "#10b981", bg: "rgba(16, 185, 129, 0.16)" },
  ENC: { color: "#ec4899", bg: "rgba(236, 72, 153, 0.16)" },
  MAG: { color: "#ef4444", bg: "rgba(239, 68, 68, 0.16)" },
  MNK: { color: "#f59e0b", bg: "rgba(245, 158, 11, 0.16)" },
  NEC: { color: "#a855f7", bg: "rgba(168, 85, 247, 0.16)" },
  PAL: { color: "#facc15", bg: "rgba(250, 204, 21, 0.16)" },
  RNG: { color: "#65a30d", bg: "rgba(101, 163, 13, 0.16)" },
  ROG: { color: "#94a3b8", bg: "rgba(148, 163, 184, 0.16)" },
  SHD: { color: "#9333ea", bg: "rgba(147, 51, 234, 0.16)" },
  SHM: { color: "#06b6d4", bg: "rgba(6, 182, 212, 0.16)" },
  WAR: { color: "#dc2626", bg: "rgba(220, 38, 38, 0.16)" },
  WIZ: { color: "#3b82f6", bg: "rgba(59, 130, 246, 0.16)" },
};

function raidBisClassTheme(classAbbr) {
  const key = String(classAbbr || "").toUpperCase();
  return RAID_BIS_CLASS_THEMES[key] || { color: "#c9a84c", bg: "rgba(201, 168, 76, 0.16)" };
}

function raidBisCharTitle(ch) {
  const plate = el("h3", "raid-bis-char-plate");
  const name = el("span", "raid-bis-char-name", ch.character || ch.displayName || "");
  plate.appendChild(name);
  const abbr = String(ch.classAbbr || "").trim().toUpperCase();
  if (abbr) {
    const theme = raidBisClassTheme(abbr);
    const badge = el("span", "raid-bis-class-badge", abbr);
    badge.style.setProperty("--class-color", theme.color);
    badge.style.setProperty("--class-bg", theme.bg);
    plate.appendChild(badge);
  }
  return plate;
}

function updateRaidBisContent(panel, section) {
  hideRaidBisTipBalloon();
  const data = section.data || {};
  const url = data.eqResourceItemUrl;
  const icons = data.iconDataUris || {};
  const currencyIconId = data.currencyIconId || "";
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  const root = el("div", "raid-bis");
  const currencyName = data.currencyName || "";
  const title = el("div", "raid-bis-title");
  const heading = el("h2", "raid-bis-heading");
  const bisTitle = data.sectionTitle || section.title || "Raid BiS";
  heading.textContent = bisTitle;
  heading.tabIndex = 0;
  const sectionTips = raidBisSectionTips(currencyName, data.gearMode || "raid");
  heading.addEventListener("mouseenter", () => showRaidBisTipBalloon(heading, sectionTips));
  heading.addEventListener("mouseleave", hideRaidBisTipBalloon);
  heading.addEventListener("focus", () => showRaidBisTipBalloon(heading, sectionTips));
  heading.addEventListener("blur", hideRaidBisTipBalloon);
  title.appendChild(heading);
  root.appendChild(title);
  if (data.modeGuidance) {
    root.appendChild(el("p", "empty-msg", data.modeGuidance));
  }
  if (data.warnings && data.warnings.length) {
    data.warnings.forEach((w) => root.appendChild(el("p", "empty-msg", w)));
  }
  const chars = (data.characters || []).filter((ch) => raidBisMatchesChar(ch, section.id));
  if (!chars.length) {
    renderEmptyState(root, {
      title: "No characters match the current filter.",
      hint: `Clear the Character filter to see ${bisTitle} for the full roster.`,
    });
    panel.appendChild(root);
    return;
  }
  chars.forEach((ch) => {
    const resolved = raidBisResolvedSlots(ch);
    const scored = resolved.filter((s) => s.scored !== false);
    const counted = scored;
    const deltaParts = counted
      .filter((s) => s.status === "upgrade" || s.status === "empty")
      .map((s) => s.deltas || {});
    const totalDeltas = raidBisSumDeltas(deltaParts);
    const totalHtml = raidBisFormatDeltasHtml(
      totalDeltas,
      ch.displayDeltaKeys,
      ch.statLabels
    ) || "No scored stat changes";
    const slotsChanged = counted.filter((s) => s.status === "upgrade" || s.status === "empty").length;
    const keptEvolvers = scored.filter((s) => s.currentIsEvolver && s.status === "bis").length;

    const card = el("div", "card");
    card.dataset.personaKey = ch.personaKey || ch.displayName || ch.character || "";
    const head = el("div", "card-head");
    const headMain = el("div", "raid-bis-head-main");
    const titleRow = el("div", "card-title-row");
    const charKey = card.dataset.personaKey;
    const titleEl = raidBisCharTitle(ch);
    titleRow.appendChild(titleEl);
    const legend = el("div", "raid-bis-legend");
    legend.innerHTML = '<span><i class="swatch bis"></i> Green: already BiS</span><span><i class="swatch upgrade"></i> Gold: upgrade</span><span><i class="swatch lower"></i> Gray: equipped better</span><span><i class="swatch evolver"></i> Purple: evolver</span>';
    titleRow.appendChild(legend);
    headMain.appendChild(titleRow);
    const sub = el("div", "card-sub");
    sub.className = "card-sub raid-bis-total";
    sub.innerHTML = totalHtml +
      (slotsChanged ? ` • ${slotsChanged} slot(s) to upgrade` : " • already BiS") +
      (keptEvolvers ? ` · ${keptEvolvers} evolver(s) kept` : "");
    headMain.appendChild(sub);
    head.appendChild(headMain);
    const buySummary = el("p", "raid-bis-buy-summary");
    buySummary.dataset.raidBisBuySummary = "1";
    if (currencyName) {
      const coinsWrap = el("div", "raid-bis-coins");
      const coinsLabel = el("label", "raid-bis-coins-field");
      coinsLabel.appendChild(el("span", "raid-bis-coins-label", currencyName));
      const coinsInput = document.createElement("input");
      coinsInput.type = "number";
      coinsInput.min = "0";
      coinsInput.step = "1";
      coinsInput.setAttribute("inputmode", "numeric");
      coinsInput.dataset.raidBisCoins = "1";
      coinsInput.placeholder = "0";
      const savedCoins = state.raidBisCoins[charKey];
      if (savedCoins != null && savedCoins !== "") coinsInput.value = String(savedCoins);
      coinsLabel.appendChild(coinsInput);
      coinsWrap.appendChild(coinsLabel);
      coinsWrap.appendChild(buySummary);
      head.appendChild(coinsWrap);
    } else {
      headMain.appendChild(buySummary);
    }
    card.appendChild(head);
    const body = el("div", "card-body");
    const doll = el("div", "raid-bis-paperdoll");
    const portrait = el("div", "raid-bis-portrait", ch.classAbbr || "");
    portrait.title = ch.displayName || ch.character;
    doll.appendChild(portrait);
    doll.appendChild(el("div", "raid-bis-spacer"));
    const bySlot = {};
    resolved.forEach((slot) => { bySlot[slot.gearSlot] = slot; });
    RAID_BIS_LAYOUT.forEach((slotName) => {
      const cls = RAID_BIS_SLOT_CLASS[slotName];
      if (!cls) return;
      const unscored = slotName === "Primary" || slotName === "Secondary" || slotName === "Ammo" || slotName === "Power Source";
      const slot = bySlot[slotName] || { gearSlot: slotName, status: "unknown", scored: !unscored };
      const box = el("div", `raid-bis-slot ${cls} status-${slot.status || "unknown"}`);
      if (slotName === "Waist") box.dataset.raidBisWaistSlot = "1";
      const keepEquipped = slot.status === "bis" || slot.status === "weapon" || slot.status === "lower";
      const showName = keepEquipped
        ? slot.currentName
        : (slot.recommendedName || slot.currentName);
      const showId = keepEquipped
        ? slot.currentId
        : (slot.recommendedId || slot.currentId);
      const iconId = keepEquipped
        ? slot.currentIconId
        : (slot.recommendedIconId || slot.currentIconId);
      if (showName && !(iconId && icons[iconId])) {
        console.warn("Paper doll missing icon", slotName, showName, iconId || "");
      }
      const recBit = slot.recommendedName && slot.recommendedName !== slot.currentName
        ? ` → ${slot.recommendedName}`
        : "";
      const slotCurr = raidBisSlotCurrencyName(slot, currencyName);
      const costBit = slot.vendorCost != null
        ? ` (${slot.vendorCost}${slotCurr ? ` ${slotCurr}` : ""})`
        : "";
      box.title = `${slotName}: ${showName || "empty"}${recBit}${costBit}`;
      const wrap = el("div", "slot-name");
      wrap.innerHTML = raidBisItemHtml(url, showName, showId, icons, iconId);
      if (keepEquipped && showId) {
        wrap.querySelectorAll("[data-item-id]").forEach((node) => {
          node.setAttribute("data-equipped-slot", slotName);
        });
      }
      box.appendChild(wrap);
      if (slot.petFocus) box.appendChild(el("div", "pet-focus", "✦"));
      if (slot.currentIsEvolver) {
        const gem = el("div", "evolver-gem raid-bis-tip");
        gem.dataset.tip = "Evolver";
        gem.tabIndex = 0;
        gem.setAttribute("aria-label", "Evolver");
        gem.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#icon-evolver"></use></svg>';
        box.appendChild(gem);
      }
      doll.appendChild(box);
    });
    body.appendChild(doll);
    const deltas = el("div", "raid-bis-deltas");
    let rows = scored.slice();
    if (q) {
      rows = rows.filter((s) => {
        const choiceNames = (s.choices || []).map((c) => c.name).join(" ");
        const hay = [s.gearSlot, s.currentName, s.recommendedName, s.deltaText, s.note, s.vendorItemName, choiceNames]
          .filter(Boolean).join(" ").toLowerCase();
        return hay.includes(q);
      });
    }
    let bodyRows = "";
    if (!rows.length) {
      bodyRows = '<tr><td colspan="4" class="muted-cell">No scored slots match the current filter.</td></tr>';
    } else {
      rows.forEach((s) => {
        const cur = raidBisEquippedHtml(url, s);
        const rec = raidBisRecCellHtml(url, s, currencyName, icons, currencyIconId);
        const evoCls = s.currentIsEvolver ? " is-evolver" : "";
        bodyRows += `<tr class="status-${slot2Esc(s.status || "")}${evoCls}" data-gear-slot="${slot2Esc(s.gearSlot)}"><td>${slot2Esc(s.gearSlot)}</td><td>${cur}</td><td>${rec}</td>` +
          `<td class="num raid-bis-delta-cell">${raidBisDeltaCellHtml(s, ch)}</td></tr>`;
      });
    }
    deltas.innerHTML = `<table><thead><tr><th>Slot</th><th>Equipped</th><th>Best in slot</th><th>Stat changes</th></tr></thead><tbody>${bodyRows}</tbody></table>`;
    body.appendChild(deltas);
    card.appendChild(body);
    root.appendChild(card);

    card.querySelectorAll("select[data-raid-bis-waist]").forEach((sel) => {
      sel.addEventListener("change", () => {
        const key = card.dataset.personaKey || "";
        state.raidBisWaist[key] = sel.value;
        panel.innerHTML = "";
        updateRaidBisContent(panel, section);
      });
    });
    raidBisBindTipBalloons(card);
    card.querySelectorAll("[data-item-id]").forEach((node) => {
      const eqSlot = node.getAttribute("data-equipped-slot");
      const augs = eqSlot && bySlot[eqSlot] ? bySlot[eqSlot].equippedAugs : null;
      bindItemInspectCard(node, node.getAttribute("data-item-id"), augs);
    });
    const coinsInput = card.querySelector("input[data-raid-bis-coins]");
    if (coinsInput) {
      const applyCoins = () => {
        const key = card.dataset.personaKey || "";
        const raw = String(coinsInput.value || "").trim();
        state.raidBisCoins[key] = raw;
        raidBisApplyPurchases(card, resolved, Number(raw) || 0, currencyName);
      };
      coinsInput.addEventListener("input", applyCoins);
      applyCoins();
    }
  });
  panel.appendChild(root);
}

