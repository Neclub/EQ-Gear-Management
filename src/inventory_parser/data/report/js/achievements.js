function achievementGroupTitle(row, spec) {
  if (spec.titleColumns && spec.titleColumns.length) {
    return spec.titleColumns.map((idx) => String(row[idx] || "")).join(spec.titleJoin || " ");
  }
  return String(row[spec.titleColumn] || "");
}

function achievementGroupDescription(row, spec) {
  if (spec.descriptionKind === "quests") {
    return (
      "This achievement is gained upon completing the following story quests in " +
      String(row[spec.zoneColumn] || "") +
      "."
    );
  }
  if (spec.descriptionKind === "hunters") {
    return (
      "This achievement is gained upon completing the following hunts in " +
      String(row[spec.zoneColumn] || "") +
      "."
    );
  }
  if (spec.descriptionKind === "slayer") {
    return "This achievement is gained upon completing the following slayer achievements.";
  }
  return "This achievement is gained upon completing the following raid objectives.";
}

function updateAchievementGroupsContent(content, section) {
  const spec = section.data.group || {};
  const rows = filteredTableRows(section);
  const list = el("div", "quest-list");
  if (!rows.length) {
    const miss = emptyStateForFilterMiss((section.data.rows || []).length > 0);
    renderEmptyState(
      list,
      miss || {
        title: spec.empty || "No matching achievements.",
        hint: "Nothing incomplete for this section in the current report.",
      }
    );
    content.appendChild(list);
    return;
  }

  const keyColumns = spec.keyColumns || [0, 1, 2];
  const itemColumn = spec.itemColumn != null ? spec.itemColumn : 3;
  const statusColumn = spec.statusColumn != null ? spec.statusColumn : 4;
  const groups = [];
  const index = new Map();
  rows.forEach((row) => {
    const key = keyColumns.map((idx) => String(row[idx] || "")).join("\0");
    let group = index.get(key);
    if (!group) {
      group = {
        character: String(row[0] || ""),
        expansion:
          section.data.expansionColumn != null
            ? String(row[section.data.expansionColumn] || "")
            : "",
        title: achievementGroupTitle(row, spec),
        description: achievementGroupDescription(row, spec),
        items: [],
      };
      index.set(key, group);
      groups.push(group);
    }
    group.items.push({
      name: String(row[itemColumn] || ""),
      done: String(row[statusColumn] || "") === "Done",
    });
  });

  groups.forEach((group) => {
    const missing = group.items.filter((item) => !item.done).length;
    const done = group.items.length - missing;
    const card = el("article", "quest-card");
    const head = el("div", "quest-head");
    head.appendChild(icon(spec.icon || SECTION_ICONS[section.id] || "icon-trophy"));
    head.appendChild(el("div", "quest-title", group.title));
    const metaBits = [group.character];
    if (group.expansion && !activeExpansionFilter(section)) metaBits.push(group.expansion);
    metaBits.push(done + "/" + group.items.length);
    head.appendChild(el("div", "quest-meta", metaBits.join(" · ")));
    card.appendChild(head);

    const body = el("div", "quest-body");
    body.appendChild(el("div", "quest-status", missing ? "Not Completed" : "Completed"));
    body.appendChild(el("p", "quest-desc", group.description));
    const items = el("ul", "quest-items");
    group.items.forEach((item) => {
      const li = el("li", item.done ? "quest-item done" : "quest-item");
      li.appendChild(el("span", "quest-check", item.done ? "X" : ""));
      li.appendChild(document.createTextNode(item.name));
      items.appendChild(li);
    });
    body.appendChild(items);
    card.appendChild(body);
    list.appendChild(card);
  });
  content.appendChild(list);
}

function filteredTradeskillCards(section) {
  const data = section.data;
  let cards = (data.cards || []).slice();
  const q = (state.searches[section.id] || "").trim().toLowerCase();
  if (q) {
    cards = cards.filter((card) => {
      const hay = [
        card.character,
        ...(card.skills || []).map((skill) => skill.name + " " + skill.level),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }
  const charFilter = state.chars[section.id] || "";
  if (charFilter) {
    cards = cards.filter((card) => card.character === charFilter);
  } else {
    const names = selectedCharacterNames();
    if (names) {
      const wanted = new Set(names);
      cards = cards.filter((card) => wanted.has(card.character));
    }
  }
  return cards;
}

function updateTradeskillsContent(content, section) {
  const data = section.data;
  const cards = filteredTradeskillCards(section);
  const list = el("div", "quest-list");
  if (!cards.length) {
    const miss = emptyStateForFilterMiss((data.cards || []).length > 0);
    renderEmptyState(
      list,
      miss || {
        title: data.empty || "No tradeskill achievements found.",
        hint: "Tradeskill levels come from completed achievements in the dump.",
      }
    );
    content.appendChild(list);
    return;
  }
  cards.forEach((card) => {
    const article = el("article", "quest-card");
    const head = el("div", "quest-head");
    const iconWrap = el("div", "tradeskill-icon-wrap");
    iconWrap.appendChild(icon(SECTION_ICONS.tradeskills || "icon-anvil"));
    const chip = el("span", "tradeskill-ach-chip", "Achievements");
    chip.tabIndex = 0;
    chip.setAttribute("aria-label", "Achievement-based levels");
    chip.title = TRADESKILL_LEVEL_TIP;
    chip.addEventListener("mouseenter", () => showHeaderTipBalloon(chip, TRADESKILL_LEVEL_TIP));
    chip.addEventListener("mouseleave", hideHeaderTipBalloon);
    chip.addEventListener("focus", () => showHeaderTipBalloon(chip, TRADESKILL_LEVEL_TIP));
    chip.addEventListener("blur", hideHeaderTipBalloon);
    iconWrap.appendChild(chip);
    head.appendChild(iconWrap);
    head.appendChild(el("div", "quest-title", card.character));
    article.appendChild(head);
    const body = el("div", "quest-body");
    const skills = el("ul", "tradeskill-skills");
    let specialStarted = false;
    (card.skills || []).forEach((skill) => {
      if (skill.group === "special" && !specialStarted) {
        specialStarted = true;
        const label = el("li", "tradeskill-special-label", "Special");
        skills.appendChild(label);
      }
      const li = el("li", "tradeskill-skill");
      li.appendChild(el("span", "tradeskill-skill-name", skill.name));
      li.appendChild(el("span", "tradeskill-skill-level", String(skill.level)));
      skills.appendChild(li);
    });
    body.appendChild(skills);
    article.appendChild(body);
    list.appendChild(article);
  });
  content.appendChild(list);
}

function filteredHeroicRows(section) {
  const data = section.data;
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
  const expansionFilter = activeExpansionFilter(section);
  if (expansionFilter && data.expansionColumn != null) {
    rows = rows.filter((r) => r[data.expansionColumn] === expansionFilter);
  }
  const statusFilter = state.status[section.id] || "";
  if (statusFilter && data.statusColumn != null) {
    rows = rows.filter((r) => r[data.statusColumn] === statusFilter);
  }
  return rows;
}

function selectedHeroicTotals(section) {
  const data = section.data;
  const totals = data.totals || [];
  const charFilter = state.chars[section.id] || "";
  if (charFilter) {
    return totals.filter((row) => row.character === charFilter);
  }
  // Sidebar chips use the display name; Heroic AA totals are stored by short name.
  return totals.filter((row) => rowMatchesCharacterFilter(row.character));
}

function heroicStatCard(label, value, max, description) {
  const card = el("div", "heroic-stat");
  card.title = description || "";
  card.appendChild(el("div", "heroic-stat-label", label));
  const valueEl = el("div", "heroic-stat-value");
  valueEl.appendChild(document.createTextNode(String(value)));
  if (max != null) {
    const maxEl = el("span", "max", " / " + max);
    valueEl.appendChild(maxEl);
  }
  card.appendChild(valueEl);
  return card;
}

function updateHeroicAasContent(content, section) {
  const data = section.data;
  if (data.intro) content.appendChild(el("p", "heroic-intro", data.intro));

  const selectedTotals = selectedHeroicTotals(section);
  const abilities = data.abilities || [];
  const desc = (id) => {
    const match = abilities.find((item) => item.id === id);
    return match ? match.description : "";
  };
  const labelOf = (id, fallback) => {
    const match = abilities.find((item) => item.id === id);
    return match ? match.label : fallback;
  };

  if (selectedTotals.length === 1) {
    const total = selectedTotals[0];
    const banner = el("div", "heroic-totals");
    banner.appendChild(
      heroicStatCard(
        labelOf("fortitude", "Hero's Fortitude"),
        total.fortitude,
        data.maxFortitude,
        desc("fortitude")
      )
    );
    banner.appendChild(
      heroicStatCard(
        labelOf("resolution", "Hero's Resolution"),
        total.resolution,
        data.maxResolution,
        desc("resolution")
      )
    );
    banner.appendChild(
      heroicStatCard(
        labelOf("vitality", "Hero's Vitality"),
        total.vitality,
        data.maxVitality,
        desc("vitality")
      )
    );
    banner.appendChild(
      heroicStatCard("Achievements", total.completed, total.total, "")
    );
    content.appendChild(banner);
  } else if (selectedTotals.length) {
    const wrap = el("div", "table-wrap heroic-totals-table");
    const table = document.createElement("table");
    const head = document.createElement("tr");
    ["Character", "Fortitude", "Resolution", "Vitality", "Achievements"].forEach((label) => {
      head.appendChild(el("th", null, label));
    });
    table.appendChild(document.createElement("thead")).appendChild(head);
    const tbody = document.createElement("tbody");
    selectedTotals.forEach((total) => {
      const tr = document.createElement("tr");
      tr.appendChild(el("td", null, total.character));
      tr.appendChild(el("td", "count-cell", total.fortitude + " / " + data.maxFortitude));
      tr.appendChild(el("td", "count-cell", total.resolution + " / " + data.maxResolution));
      tr.appendChild(el("td", "count-cell", total.vitality + " / " + data.maxVitality));
      tr.appendChild(el("td", "count-cell", total.completed + " / " + total.total));
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    content.appendChild(wrap);
  }

  const rows = filteredHeroicRows(section);
  if (!rows.length) {
    const miss = emptyStateForFilterMiss((section.data.rows || []).length > 0);
    renderEmptyState(
      content,
      miss || {
        title: "No matching Heroic AAs.",
        hint: "Nothing incomplete for this section in the current report.",
      }
    );
  } else {
    const groups = [];
    const index = new Map();
    rows.forEach((row) => {
      const expansion = String(row[1] || "");
      let group = index.get(expansion);
      if (!group) {
        group = { expansion, items: [] };
        index.set(expansion, group);
        groups.push(group);
      }
      group.items.push(row);
    });
    groups.forEach((group) => {
      const block = el("div", "heroic-group");
      if (!activeExpansionFilter(section)) {
        block.appendChild(el("div", "block-title", group.expansion));
      }
      const wrap = el("div", "table-wrap");
      group.items.forEach((row) => {
        const done = String(row[6] || "") === "Completed";
        const line = el("div", done ? "heroic-row" : "heroic-row incomplete");
        const nameWrap = el("div", "heroic-row-name");
        const achievement = row[2];
        const nameEl = el("div", null, "");
        if (achievement && typeof achievement === "object" && achievement.url) {
          const a = document.createElement("a");
          a.href = achievement.url;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
          a.textContent = String(achievement.text || "");
          nameEl.appendChild(a);
        } else {
          nameEl.textContent = cellPlainText(achievement);
        }
        nameWrap.appendChild(nameEl);
        if (selectedTotals.length !== 1) {
          nameWrap.appendChild(el("div", "heroic-row-meta", String(row[0] || "")));
        }
        line.appendChild(nameWrap);
        const chips = el("div", "heroic-chips");
        const chipTips = {
          F: labelOf("fortitude", "Hero's Fortitude"),
          R: labelOf("resolution", "Hero's Resolution"),
          V: labelOf("vitality", "Hero's Vitality"),
        };
        [["F", row[3]], ["R", row[4]], ["V", row[5]]].forEach(([letter, awarded]) => {
          // Catalog 0 = not awarded for this achievement — omit the chip.
          if (!awarded) return;
          const chip = el("span", done ? "heroic-chip on" : "heroic-chip", letter);
          chip.title = chipTips[letter];
          chips.appendChild(chip);
        });
        line.appendChild(chips);
        line.appendChild(
          el("div", done ? "heroic-status completed" : "heroic-status incomplete", done ? "Completed" : "Incomplete")
        );
        wrap.appendChild(line);
      });
      block.appendChild(wrap);
      content.appendChild(block);
    });
  }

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

