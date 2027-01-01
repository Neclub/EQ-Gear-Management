function itemInspectCard(itemId) {
  return (REPORT.itemCards || {})[String(itemId)] || null;
}

function itemInspectIconUri(iconId) {
  if (!iconId) return "";
  const key = String(iconId);
  const extra = (REPORT.itemCardIcons || {})[key];
  if (extra) return extra;
  for (const section of REPORT.sections || []) {
    if (section.type === "raid_bis") {
      const uri = (section.data && section.data.iconDataUris || {})[key];
      if (uri) return uri;
    }
  }
  return "";
}

function itemInspectExpacUri(code) {
  if (!code) return "";
  return (REPORT.itemCardExpansions || {})[String(code)] || "";
}

function hideItemInspectCard() {
  if (state.inspectCardTimer) {
    clearTimeout(state.inspectCardTimer);
    state.inspectCardTimer = 0;
  }
  const node = document.getElementById("itemInspectCard");
  if (node) node.remove();
}

function inspectValueHtml(raw) {
  const text = String(raw || "");
  const parts = text.split(/\s+\+\s+/);
  if (parts.length === 2 && /^\d+$/.test(parts[0]) && /^\d+$/.test(parts[1])) {
    return `${escHtml(parts[0])} <span class="item-inspect-heroic">+ ${escHtml(parts[1])}</span>`;
  }
  return escHtml(text);
}

function normalizeInspectStatBlock(block) {
  // New compact cache: [[label, value], ...]; legacy: {labels, values}.
  if (Array.isArray(block)) {
    const labels = [];
    const values = [];
    block.forEach((pair) => {
      if (!Array.isArray(pair) || !pair.length) return;
      const lab = String(pair[0] || "").trim();
      if (!lab) return;
      labels.push(lab);
      values.push(pair.length > 1 ? String(pair[1] ?? "") : "");
    });
    return { labels, values };
  }
  if (block && typeof block === "object") {
    return {
      labels: block.labels || [],
      values: block.values || [],
    };
  }
  return { labels: [], values: [] };
}

function inspectStatColHtml(block) {
  const normalized = normalizeInspectStatBlock(block);
  const labels = normalized.labels || [];
  if (!labels.length) return "";
  const values = normalized.values || [];
  let html = `<div class="item-inspect-col">`;
  labels.forEach((lab, i) => {
    const name = String(lab || "").replace(/:$/, "") + ":";
    html += `<span class="lab">${escHtml(name)}</span><span class="val">${inspectValueHtml(values[i] || "")}</span>`;
  });
  html += "</div>";
  return html;
}

function inspectStatsRowHtml(cols) {
  const parts = (cols || []).filter(Boolean);
  if (!parts.length) return "";
  return `<div class="item-inspect-stats" style="grid-template-columns:repeat(${parts.length}, minmax(0, 1fr))">${parts.join("")}</div>`;
}

function inspectSocketWells(card, which) {
  const structured = which === "top" ? card.augSocketsTop : card.augSocketsBottom;
  if (Array.isArray(structured) && structured.length) return structured;
  const labels = which === "top" ? card.augSlotsTop : card.augSlotsBottom;
  return (labels || []).map((label) => ({ label: String(label || "") }));
}

function inspectEquippedAugByDumpSlot(equippedAugs) {
  const bySlot = {};
  (equippedAugs || []).forEach((aug) => {
    const dump = Number(aug && aug.dumpSlot) || 0;
    if (dump > 0) bySlot[dump] = aug;
  });
  return bySlot;
}

function inspectAugHtml(well, equippedBySlot) {
  const label = typeof well === "string" ? well : String((well && well.label) || "");
  const dump = typeof well === "object" && well ? Number(well.dumpSlot) || 0 : 0;
  const equipped = dump > 0 && equippedBySlot ? equippedBySlot[dump] : null;
  if (equipped && equipped.name) {
    const iconUri = itemInspectIconUri(equipped.iconId);
    const wellHtml = iconUri
      ? `<span class="item-inspect-aug-well"><img alt="" src="${escHtml(iconUri)}"></span>`
      : `<span class="item-inspect-aug-well"></span>`;
    return `<div class="item-inspect-aug">${wellHtml}<span>${escHtml(equipped.name)}</span></div>`;
  }
  return `<div class="item-inspect-aug"><span class="item-inspect-aug-well"></span><span>${escHtml(label)}</span></div>`;
}

function inspectIsAugmentation(card) {
  return (card.flags || []).some((flag) => String(flag).toLowerCase() === "augmentation");
}

function inspectFitSocketNumbers(card) {
  const labels = [...(card.augSlotsTop || []), ...(card.augSlotsBottom || [])];
  const nums = [];
  const seen = new Set();
  labels.forEach((label) => {
    const match = String(label).match(/Type\s+(\d+)/i);
    if (!match || seen.has(match[1])) return;
    seen.add(match[1]);
    nums.push(match[1]);
  });
  return nums;
}

function inspectFitsSocketsHtml(card) {
  const nums = inspectFitSocketNumbers(card);
  if (!nums.length) return "";
  let text = nums[0];
  if (nums.length === 2) text = `${nums[0]} and ${nums[1]}`;
  else if (nums.length > 2) text = `${nums.slice(0, -1).join(", ")}, and ${nums[nums.length - 1]}`;
  return `<div class="item-inspect-line"><span class="item-inspect-k">Fits sockets:</span> ${escHtml(text)}</div>`;
}

function inspectMetaHtml(card) {
  const rows = [
    ["Size", card.size],
    ["Weight", card.weight],
    ["Tribute", card.tribute],
    ["Req Lvl", card.reqLevel],
  ].filter((row) => row[1]);
  if (!rows.length) return "";
  return inspectStatColHtml({
    labels: rows.map((row) => row[0]),
    values: rows.map((row) => row[1]),
  });
}

function showItemInspectCard(anchor, itemId, equippedAugs) {
  hideItemInspectCard();
  const card = itemInspectCard(itemId);
  if (!anchor || !card) return;
  state.inspectCardTimer = setTimeout(() => {
    state.inspectCardTimer = 0;
    hideItemInspectCard();
    const balloon = el("div", "item-inspect");
    balloon.id = "itemInspectCard";
    const iconUri = itemInspectIconUri(card.iconId);
    const expacUri = itemInspectExpacUri(card.expansionCode);
    const blocks = (card.statBlocks || []).map(normalizeInspectStatBlock);
    const vitals = blocks[0] && String(blocks[0].labels[0] || "").toUpperCase() === "AC" ? blocks[0] : null;
    const rest = vitals ? blocks.slice(1) : blocks;
    const equippedBySlot = inspectEquippedAugByDumpSlot(equippedAugs);
    let html = `<div class="item-inspect-head"><div class="item-inspect-name">${escHtml(card.name)}</div><div class="item-inspect-expac">`;
    if (expacUri) html += `<img alt="" src="${escHtml(expacUri)}">`;
    if (card.tier) html += `<div class="item-inspect-tier">${escHtml(card.tier)}</div>`;
    html += `</div></div><div class="item-inspect-identity">`;
    html += iconUri
      ? `<img class="item-inspect-icon" alt="" src="${escHtml(iconUri)}">`
      : `<span class="item-inspect-icon-empty"></span>`;
    html += `<div>`;
    if ((card.flags || []).length) html += `<div class="item-inspect-flags">${escHtml(card.flags.join(", "))}</div>`;
    if (card.classes) html += `<div class="item-inspect-line"><span class="item-inspect-k">Class:</span> ${escHtml(card.classes)}</div>`;
    if (card.races) html += `<div class="item-inspect-line"><span class="item-inspect-k">Race:</span> ${escHtml(card.races)}</div>`;
    if (card.slot) html += `<div class="item-inspect-line"><span class="item-inspect-k">Slot:</span> ${escHtml(card.slot)}</div>`;
    html += `</div></div>`;
    const isAug = inspectIsAugmentation(card);
    if (isAug) {
      html += inspectFitsSocketsHtml(card);
    } else {
      inspectSocketWells(card, "top").forEach((aug) => {
        const label = String((aug && aug.label) || aug || "");
        if (label.toLowerCase().includes("power source")) return;
        html += inspectAugHtml(aug, equippedBySlot);
      });
    }
    html += inspectStatsRowHtml([inspectMetaHtml(card), vitals ? inspectStatColHtml(vitals) : ""]);
    html += inspectStatsRowHtml(rest.map((block) => inspectStatColHtml(block)));
    if (card.effect || card.focus) {
      html += `<div class="item-inspect-spells">`;
      if (card.effect) html += `<div><span class="item-inspect-k">Effect:</span> ${escHtml(card.effect)}</div>`;
      if (card.focus) html += `<div><span class="item-inspect-k">Focus:</span> ${escHtml(card.focus)}</div>`;
      html += `</div>`;
    }
    if (!isAug) {
      inspectSocketWells(card, "bottom").forEach((aug) => {
        const label = String((aug && aug.label) || aug || "");
        if (label.toLowerCase().includes("power source")) return;
        html += inspectAugHtml(aug, equippedBySlot);
      });
    }
    if (card.lore) html += `<div class="item-inspect-lore">Item Lore: ${escHtml(card.lore)}</div>`;
    balloon.innerHTML = html;
    document.body.appendChild(balloon);
    const rect = anchor.getBoundingClientRect();
    const width = balloon.offsetWidth;
    const height = balloon.offsetHeight;
    let left = rect.left + rect.width / 2 - width / 2;
    left = Math.max(8, Math.min(left, window.innerWidth - width - 8));
    let top = rect.top - height - 8;
    if (top < 8) top = Math.min(rect.bottom + 8, window.innerHeight - height - 8);
    balloon.style.left = left + "px";
    balloon.style.top = Math.max(8, top) + "px";
  }, 200);
}

function bindItemInspectCard(node, itemId, equippedAugs) {
  const id = Number(itemId) || 0;
  if (!node || id <= 0 || !itemInspectCard(id)) return;
  node.addEventListener("mouseenter", () => showItemInspectCard(node, id, equippedAugs));
  node.addEventListener("mouseleave", hideItemInspectCard);
  node.addEventListener("focus", () => showItemInspectCard(node, id, equippedAugs));
  node.addEventListener("blur", hideItemInspectCard);
}

function bindItemInspectIn(root) {
  if (!root || !root.querySelectorAll) return;
  root.querySelectorAll("[data-item-id]").forEach((node) => {
    bindItemInspectCard(node, node.getAttribute("data-item-id"));
  });
}

