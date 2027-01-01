async function browseFolder() {
  try {
    const folder = await api("pick_folder");
    if (!folder) return;
    const data = await api("discover_folder_choices", folder);
    if (!data.choices.length) {
      showToast(`No inventory, spell, or achievement files found in:\n${folder}`, true);
      return;
    }
    showFolderPicker(data);
  } catch (err) {
    showToast(String(err), true);
  }
}

function showFolderPicker(data) {
  const serverOptions = ['<option value="">All servers</option>']
    .concat(data.servers.map((s) => `<option value="${escapeAttr(s.slug)}">${escapeHtml(s.label)} (${escapeHtml(s.slug)})</option>`))
    .join("");

  const rows = data.choices.map((c, i) => `
    <label class="picker-item" data-server="${escapeAttr(c.server)}" data-index="${i}">
      <input type="checkbox" checked data-index="${i}">
      <div class="picker-body">
        <div class="char-card-host" data-choice-index="${i}"></div>
        ${c.summary ? `<div class="picker-summary">${escapeHtml(c.summary)}${agePillHtml(c)}</div>` : agePillHtml(c)}
      </div>
    </label>`).join("");

  showModal(`
    <div class="modal wide">
      <div class="modal-header">
        <h2>Characters in folder</h2>
        <div class="path">${escapeHtml(data.folder)}</div>
        <p style="margin:8px 0 0;font-size:12px;color:var(--muted)">Choose which characters to add. Spell files in SpellData are grouped with each character.</p>
      </div>
      <div class="modal-body">
        <div class="picker-filter">
          <div class="field-label">Server</div>
          <select id="pickerServer">${serverOptions}</select>
        </div>
        <div class="field-label">Characters</div>
        <div class="picker-list" id="pickerList">${rows}</div>
        <div class="toolbar" style="margin-top:10px">
          <button type="button" class="btn btn-secondary" id="pickerAll">Select all</button>
          <button type="button" class="btn btn-secondary" id="pickerNone">Select none</button>
        </div>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" id="pickerCancel">Cancel</button>
        <button type="button" class="btn btn-primary" id="pickerAdd">Add selected</button>
      </div>
    </div>`);

  data.choices.forEach((c, i) => {
    const host = document.querySelector(`.char-card-host[data-choice-index="${i}"]`);
    if (!host) return;
    host.appendChild(
      ClassVisuals.createCard({
        character: c.character,
        classAbbr: c.classAbbr,
        server: c.server,
        serverDisplay: c.serverDisplay,
      })
    );
  });

  const visiblePickerItems = () =>
    Array.from(document.querySelectorAll(".picker-item:not(.hidden-row)"));

  const filterRows = () => {
    const slug = $("pickerServer").value;
    document.querySelectorAll(".picker-item").forEach((row) => {
      const match = !slug || row.dataset.server.toLowerCase() === slug.toLowerCase();
      row.classList.toggle("hidden-row", !match);
    });
    void fitWindowTo(folderPickerNeededSize());
  };
  $("pickerServer").addEventListener("change", filterRows);
  filterRows();

  $("pickerAll").addEventListener("click", () => {
    visiblePickerItems().forEach((row) => {
      row.querySelector("input").checked = true;
    });
  });
  $("pickerNone").addEventListener("click", () => {
    visiblePickerItems().forEach((row) => {
      row.querySelector("input").checked = false;
    });
  });
  $("pickerCancel").addEventListener("click", closeModal);
  $("pickerAdd").addEventListener("click", () => {
    const selected = [];
    visiblePickerItems().forEach((row) => {
      const cb = row.querySelector("input");
      if (!cb || !cb.checked) return;
      const idx = Number(cb.dataset.index);
      selected.push(data.choices[idx]);
    });
    if (!selected.length) {
      showToast("Select at least one character.", true);
      return;
    }
    const newPaths = [];
    selected.forEach((c) => newPaths.push(...c.paths));
    addPaths(newPaths);
    closeModal();
  });
}

async function addPaths(paths) {
  let added = false;
  for (const raw of paths) {
    if (!state.filePaths.includes(raw)) {
      state.filePaths.push(raw);
      added = true;
    }
  }
  if (!added) return;
  state.filePaths.sort((a, b) => a.localeCompare(b, undefined, { sensitivity: "base" }));
  await rebuildRoster();
  await refreshToggles();
  await refreshOutputDefault();
  refreshUI();
}

async function rebuildRoster() {
  if (!state.filePaths.length) {
    state.roster = [];
    return;
  }
  state.roster = await api("build_roster", state.filePaths);
}

async function refreshToggles() {
  if (!state.filePaths.length) {
    state.includeSpells = false;
    state.includeAchievements = false;
    state.includeSlot2 = false;
    state.includeType5 = false;
    state.includeType18 = false;
    state.includeRaidBis = false;
    syncSlot2Options();
    return;
  }
  const spellInfo = await api("spell_bindings", state.filePaths);
  const achInfo = await api("achievement_info", state.filePaths);
  state.includeSpells = !!spellInfo.hasSpells;
  state.includeAchievements = !!achInfo.hasAchievements;
  state.includeSlot2 = true;
  state.includeType5 = true;
  state.includeType18 = true;
  state.includeRaidBis = true;
  syncSlot2Options();
}

async function refreshOutputDefault() {
  const current = $("outputPath").value;
  const next = await api("default_output_path", state.filePaths, current);
  $("outputPath").value = next;
}

let rosterSuppressClick = false;
let rosterDragFrom = null;
let rosterDropInsert = null;

function canDragRoster() {
  return !state.generating && state.roster.length > 1;
}

function rosterNameItems() {
  return [...document.querySelectorAll("#rosterList .roster-item")];
}

function clearRosterDropSlot() {
  document.querySelectorAll("#rosterList .roster-drop-slot").forEach((el) => el.remove());
  document.querySelectorAll(".drop-spread-above, .drop-spread-below, .drop-pair").forEach((el) => {
    el.classList.remove("drop-spread-above", "drop-spread-below", "drop-pair");
  });
  const list = $("rosterList");
  if (list) list.classList.remove("roster-dragging");
}

function rosterInsertIndexAt(clientY) {
  const items = rosterNameItems();
  for (let i = 0; i < items.length; i++) {
    const rect = items[i].getBoundingClientRect();
    if (clientY < rect.top + rect.height / 2) return i;
  }
  return items.length;
}

function showRosterDropSlot(insertIndex) {
  const list = $("rosterList");
  if (!list) return;
  const items = rosterNameItems();
  const from = rosterDragFrom;
  const samePlace = from != null && (insertIndex === from || insertIndex === from + 1);
  list.classList.add("roster-dragging");

  if (samePlace) {
    document.querySelectorAll("#rosterList .roster-drop-slot").forEach((el) => el.remove());
    document.querySelectorAll(".drop-spread-above, .drop-spread-below, .drop-pair").forEach((el) => {
      el.classList.remove("drop-spread-above", "drop-spread-below", "drop-pair");
    });
    rosterDropInsert = from;
    return;
  }

  if (rosterDropInsert === insertIndex && list.querySelector(".roster-drop-slot")) return;
  rosterDropInsert = insertIndex;

  document.querySelectorAll(".drop-spread-above, .drop-spread-below, .drop-pair").forEach((el) => {
    el.classList.remove("drop-spread-above", "drop-spread-below", "drop-pair");
  });

  let slot = list.querySelector(".roster-drop-slot");
  if (!slot) {
    slot = document.createElement("li");
    slot.className = "roster-drop-slot";
    slot.setAttribute("aria-hidden", "true");
  }
  const target = items[insertIndex] || null;
  if (target) list.insertBefore(slot, target);
  else list.appendChild(slot);

  const above = insertIndex > 0 ? items[insertIndex - 1] : null;
  const below = insertIndex < items.length ? items[insertIndex] : null;
  if (above) above.classList.add("drop-spread-below");
  if (below) below.classList.add("drop-spread-above");
  if (above && below) {
    above.classList.add("drop-pair");
    below.classList.add("drop-pair");
  }
}

function onRosterDragOver(e) {
  if (rosterDragFrom == null) return;
  e.preventDefault();
  if (e.dataTransfer) e.dataTransfer.dropEffect = "move";
  showRosterDropSlot(rosterInsertIndexAt(e.clientY));
}

function moveRosterEntry(entries, from, insertAt) {
  const next = entries.slice();
  const [item] = next.splice(from, 1);
  let dest = insertAt;
  if (from < insertAt) dest -= 1;
  dest = Math.max(0, Math.min(next.length, dest));
  next.splice(dest, 0, item);
  return { next, dest };
}

function agePillHtml(entry) {
  if (!entry || !entry.ageLabel) return "";
  const stale = entry.isStale ? " stale" : "";
  const title = entry.modifiedLabel
    ? `Inventory dump modified ${entry.modifiedLabel}`
    : "Inventory dump age";
  return `<span class="age-pill${stale}" title="${escapeAttr(title)}">${escapeHtml(entry.ageLabel)}</span>`;
}

function renderRoster() {
  const list = $("rosterList");
  list.innerHTML = "";
  const servers = new Set(state.roster.map((e) => (e.server || "").toLowerCase()));
  const showServer = servers.size > 1;
  const draggable = canDragRoster();
  state.roster.forEach((entry, idx) => {
    const li = document.createElement("li");
    li.className = "roster-item";
    li.dataset.index = String(idx);
    li.draggable = draggable;
    if (draggable) li.title = "Drag to reorder";
    if (state.selectedRoster.has(idx)) li.classList.add("selected");
    if (draggable) {
      const grip = document.createElement("span");
      grip.className = "roster-grip";
      grip.setAttribute("aria-hidden", "true");
      li.appendChild(grip);
    }
    li.appendChild(
      ClassVisuals.createCard({
        character: entry.character,
        classAbbr: entry.classAbbr,
        server: showServer ? entry.server : null,
      })
    );
    if (entry.ageLabel) {
      const pill = document.createElement("span");
      pill.className = "age-pill" + (entry.isStale ? " stale" : "");
      pill.textContent = entry.ageLabel;
      pill.title = entry.modifiedLabel
        ? `Inventory dump modified ${entry.modifiedLabel}`
        : "Inventory dump age";
      li.appendChild(pill);
    }
    li.addEventListener("click", (e) => {
      if (rosterSuppressClick) {
        rosterSuppressClick = false;
        return;
      }
      if (e.ctrlKey || e.metaKey) {
        if (state.selectedRoster.has(idx)) state.selectedRoster.delete(idx);
        else state.selectedRoster.add(idx);
      } else {
        state.selectedRoster.clear();
        state.selectedRoster.add(idx);
      }
      renderRoster();
    });
    if (draggable) bindRosterItemDrag(li);
    list.appendChild(li);
  });
  $("emptyState").classList.toggle("hidden", state.roster.length > 0);
}

function bindRosterItemDrag(li) {
  li.addEventListener("dragstart", (e) => {
    if (!canDragRoster()) {
      e.preventDefault();
      return;
    }
    rosterSuppressClick = true;
    rosterDragFrom = Number(li.dataset.index);
    rosterDropInsert = rosterDragFrom;
    li.classList.add("dragging");
    $("rosterList")?.classList.add("roster-dragging");
    e.dataTransfer.effectAllowed = "move";
    e.dataTransfer.setData("text/plain", li.dataset.index || "");
  });
  li.addEventListener("dragover", onRosterDragOver);
  li.addEventListener("drop", (e) => {
    e.preventDefault();
  });
  li.addEventListener("dragend", () => {
    void finishRosterDrag();
    setTimeout(() => {
      rosterSuppressClick = false;
    }, 0);
  });
}

async function finishRosterDrag() {
  const from = rosterDragFrom;
  const insertAt = rosterDropInsert;
  const dragged = document.querySelector("#rosterList .roster-item.dragging");
  if (dragged) dragged.classList.remove("dragging");
  clearRosterDropSlot();
  rosterDragFrom = null;
  rosterDropInsert = null;

  if (from == null || insertAt == null || from === insertAt) {
    renderRoster();
    return;
  }
  const { next, dest } = moveRosterEntry(state.roster, from, insertAt);
  const unchanged = next.every((entry, i) => entry === state.roster[i]);
  state.roster = next;
  state.selectedRoster.clear();
  state.selectedRoster.add(dest);
  if (!unchanged) {
    await api("save_roster_order", state.roster.map((e) => e.personaKey));
  }
  renderRoster();
}

async function moveRoster(delta) {
  if (state.selectedRoster.size !== 1) return;
  const index = [...state.selectedRoster][0];
  const newIndex = index + delta;
  if (newIndex < 0 || newIndex >= state.roster.length) return;
  const [item] = state.roster.splice(index, 1);
  state.roster.splice(newIndex, 0, item);
  state.selectedRoster.clear();
  state.selectedRoster.add(newIndex);
  await api("save_roster_order", state.roster.map((e) => e.personaKey));
  renderRoster();
}

async function removeSelected() {
  if (!state.selectedRoster.size) return;
  const removing = [...state.selectedRoster].map((i) => state.roster[i]);
  const removingKeys = removing.map((e) => e.personaKey);
  const dropPaths = await api("paths_for_removal", removingKeys, state.roster, state.filePaths);
  state.filePaths = state.filePaths.filter((p) => !dropPaths.includes(p));
  state.selectedRoster.clear();
  await rebuildRoster();
  await refreshToggles();
  await refreshOutputDefault();
  refreshUI();
}

async function clearAll() {
  if (!state.filePaths.length) return;
  if (!confirm("Remove all characters from the list?")) return;
  state.filePaths = [];
  state.roster = [];
  state.selectedRoster.clear();
  await refreshToggles();
  refreshUI();
}

async function browseOutput() {
  try {
    const folder = await api("pick_output_folder", $("outputPath").value);
    if (!folder) return;
    const next = await api("default_output_path", state.filePaths, folder);
    $("outputPath").value = next;
  } catch (err) {
    showToast(String(err), true);
  }
}

async function updateStatus() {
  const status = $("status");
  status.classList.remove("ok");
  if (!state.filePaths.length) {
    status.textContent = "Ready • No files loaded";
    return;
  }
  const split = await api("split_paths", state.filePaths);
  const parts = [];
  if (split.inventory.length) parts.push(`${split.inventory.length} inventory`);
  if (split.spells.length) parts.push(`${split.spells.length} MissingSpells`);
  if (split.achievements.length) parts.push(`${split.achievements.length} Achievements`);
  const summary = parts.join(", ") || `${state.filePaths.length} files`;
  let text = state.filePaths.length === 1
    ? `Ready • ${basename(state.filePaths[0])} (${summary})`
    : `Ready • ${state.filePaths.length} files (${summary})`;

  if (state.includeSpells) {
    const spellInfo = await api("spell_bindings", state.filePaths);
    if (spellInfo.spellCount) {
      const label = spellInfo.usePersonaLabel ? "persona" : "character";
      const plural = spellInfo.spellCount !== 1 ? "s" : "";
      text += ` • ${spellInfo.spellCount} spell ${label}${plural}`;
    }
    if (spellInfo.warnings.length) {
      text += ` • ${spellInfo.warnings.length} warning(s)`;
    }
  }
  if (state.includeAchievements) {
    const achInfo = await api("achievement_info", state.filePaths);
    if (achInfo.achievementCount) {
      const label = achInfo.achievementCount === 1 ? "achievement file" : "achievement files";
      text += ` • ${achInfo.achievementCount} ${label}`;
    }
  }
  if (state.includeSlot2) text += " • Type 7/8 Augs";
  if (state.includeType5) text += " • Type 5 Augs";
  if (state.includeType18) text += " • Type 18/19 Augs";
  if (state.includeRaidBis) {
    const mode = normalizeGearMode(state.gearMode);
    const bisLabel =
      mode === "group" ? "Group BiS" : mode === "f2p" ? "F2P BiS" : "Raid BiS";
    text += ` • ${bisLabel}`;
  }
  status.textContent = text;
}

