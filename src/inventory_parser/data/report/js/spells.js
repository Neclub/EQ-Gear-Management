function updateMissingRunesContent(content, section) {
  const data = section.data;
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  const expansion = state.expansions[section.id] || "";
  const blocks = expansion
    ? data.blocks.filter((block) => block.label === expansion)
    : data.blocks;
  const colIndices = sortedColumnIndices(section, blocks);

  blocks.forEach((block) => {
    content.appendChild(el("div", "block-title", block.label));
    content.appendChild(el("div", "block-sub", block.theme));
    const wrap = el("div", "table-wrap");
    const table = document.createElement("table");
    const headRow = document.createElement("tr");
    headRow.appendChild(el("th", null, "Rune tier"));
    colIndices.forEach((idx) => headRow.appendChild(el("th", null, data.characters[idx])));
    table.appendChild(document.createElement("thead")).appendChild(headRow);
    const tbody = document.createElement("tbody");
    block.rows.forEach((row) => {
      if (q && !row.tier.toLowerCase().includes(q)) return;
      const tr = document.createElement("tr");
      const tierTd = el("td", null, row.tier);
      const tierColor = REPORT.theme.spellTiers[row.tier];
      if (tierColor) tierTd.style.background = "#" + tierColor;
      tr.appendChild(tierTd);
      colIndices.forEach((idx) => {
        const count = row.counts[idx];
        const td = el("td", count ? "count-cell" : "count-cell count-zero", count ? String(count) : "");
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    content.appendChild(wrap);
  });
}


function updateRuneInventoryContent(content, section) {
  const data = section.data;
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  const expansion = state.expansions[section.id] || "";
  const colIndices = filteredColumnIndices(data.characters);
  const families = expansion
    ? data.families.filter((family) => family.label === expansion)
    : data.families;

  families.forEach((family) => {
    content.appendChild(el("div", "block-title", family.label));
    content.appendChild(el("div", "block-sub", `${family.label} · ${family.itemPattern}`));
    const wrap = el("div", "table-wrap");
    const table = document.createElement("table");
    const headRow = document.createElement("tr");
    headRow.appendChild(el("th", null, "Rune tier"));
    colIndices.forEach((idx) => headRow.appendChild(el("th", null, data.characters[idx])));
    table.appendChild(document.createElement("thead")).appendChild(headRow);
    const tbody = document.createElement("tbody");
    family.rows.forEach((row) => {
      if (q && !row.tier.toLowerCase().includes(q)) return;
      const tr = document.createElement("tr");
      const tierTd = el("td", null, row.tier);
      const tierColor = REPORT.theme.spellTiers[row.tier];
      if (tierColor) tierTd.style.background = "#" + tierColor;
      tr.appendChild(tierTd);
      colIndices.forEach((idx) => {
        const count = row.counts[idx];
        const td = el("td", count ? "count-cell" : "count-cell count-zero", count ? String(count) : "");
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    content.appendChild(wrap);
  });
}

