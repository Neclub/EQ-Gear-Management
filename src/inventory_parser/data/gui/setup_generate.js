function setGenerating(on) {
  state.generating = on;
  $("btnGenerate").disabled = on;
  const cancelBtn = $("btnCancelGenerate");
  if (cancelBtn) {
    cancelBtn.hidden = !on;
    cancelBtn.disabled = false;
    cancelBtn.textContent = "Cancel";
  }
  $("btnFolder").disabled = on;
  $("btnUp").disabled = on;
  $("btnDown").disabled = on;
  $("btnRemove").disabled = on;
  $("btnClear").disabled = on;
  $("btnBrowse").disabled = on;
  const expansionSel = $("targetExpansion");
  if (expansionSel) expansionSel.disabled = on;
  const gearModeSel = $("gearMode");
  if (gearModeSel) gearModeSel.disabled = on;
  OUTPUT_FORMATS.forEach((fmt) => {
    const chip = $(`chipFormat${fmt[0].toUpperCase()}${fmt.slice(1)}`);
    if (chip) chip.disabled = on;
  });
  renderRoster();
  syncSlot2Options();
}


async function cancelGenerate() {
  if (!state.generating) return;
  const cancelBtn = $("btnCancelGenerate");
  if (cancelBtn) {
    cancelBtn.disabled = true;
    cancelBtn.textContent = "Cancelling…";
  }
  $("status").textContent = "Cancelling…";
  try {
    await api("cancel_generate");
  } catch (err) {
    showToast(errorText(err) || String(err), true);
  }
}

async function generateReport() {
  if (state.generating) return;
  const outputPath = $("outputPath").value.trim();
  const split = await api("split_paths", state.filePaths);
  if (!split.inventory.length) {
    showToast("Add at least one *-Inventory.txt file (MissingSpells alone is not enough).", true);
    return;
  }
  if (!outputPath) {
    showToast("Choose where to save the report.", true);
    return;
  }

  setGenerating(true);
  $("status").classList.remove("ok");
  $("status").textContent = buildingStatusText();
  if (state.includeSlot2) showGenProgress(0, "Fetching from EQ Resource…");
  else if (state.includeType5) showGenProgress(0, "Fetching from EQ Resource…");
  else if (state.includeType18) showGenProgress(0, "Fetching from EQ Resource…");
  else if (state.includeRaidBis) showGenProgress(0, "Fetching from EQ Resource…");

  const expansionSel = $("targetExpansion");
  if (expansionSel && expansionSel.value) {
    state.targetExpansion = expansionSel.value;
  }
  const gearModeSel = $("gearMode");
  if (gearModeSel && gearModeSel.value) {
    state.gearMode = normalizeGearMode(gearModeSel.value);
  }
  const allowAugOptions = targetAllowsAugOptions(state.targetExpansion);
  if (!allowAugOptions) {
    state.includeAnniversary = false;
    const cb = $("includeAnniversary");
    if (cb) cb.checked = false;
  }
  const useAdvanced =
    allowAugOptions &&
    state.includeSlot2 &&
    state.roster.length === 1 &&
    state.useWeightOverrides &&
    state.weightEdits &&
    Object.keys(state.weightEdits).length > 0;
  // Keep the last Gear-up-to / gear-mode choices for the next launch.
  void setTargetExpansion(state.targetExpansion, { persist: true });
  void setGearMode(state.gearMode, { persist: true });

  const config = {
    paths: state.filePaths,
    outputPath,
    slotFilter: "all",
    includeSpells: state.includeSpells,
    includeAchievements: state.includeAchievements,
    includeSlot2: state.includeSlot2,
    includeType5: state.includeType5,
    includeType18: state.includeType18,
    includeRaidBis: state.includeRaidBis,
    includeAnniversary: allowAugOptions && state.includeAnniversary,
    targetExpansion: state.targetExpansion,
    gearMode: normalizeGearMode(state.gearMode),
    advancedWeights: !!useAdvanced,
    sessionWeights: useAdvanced ? { ...(state.weightEdits || {}) } : null,
    outputFormat: state.outputFormat,
    characterColumnOrder: state.roster.map((e) => e.personaKey),
  };

  try {
    await api("generate_report", config);
  } catch (err) {
    setGenerating(false);
    hideGenProgress();
    resetUI();
    $("status").textContent = "Export failed.";
    showErrorDialog(err, "Export failed");
  }
}

window.onGenerateProgress = function (payload) {
  if (!payload) return;
  showGenProgress(payload.fraction, payload.message);
};

window.onGenerateComplete = async function (result) {
  setGenerating(false);
  hideGenProgress();
  resetUI();
  if (result.cancelled) {
    $("status").textContent = result.message || "Report generation cancelled.";
    showToast(result.message || "Report generation cancelled.");
    return;
  }
  if (!result.ok) {
    $("status").textContent = "Export failed.";
    const msg = result.error || "Export failed.";
    showErrorDialog(msg, "Export failed");
    return;
  }
  $("status").classList.add("ok");
  const n = (state.roster && state.roster.length) || 0;
  const elapsed = formatElapsed(result.elapsedSeconds);
  const doneName = result.xlsx
    ? basename(result.xlsx)
    : result.html
      ? basename(result.html)
      : "report";
  const extra = elapsed
    ? `Done • ${n} character(s) • ${elapsed}`
    : `Done — ${doneName}`;
  $("status").textContent = extra;

  const savedLines = [];
  if (result.xlsx) savedLines.push(result.xlsx);
  if (result.html) savedLines.push(result.html);
  let msg = savedLines.length ? `Saved:\n${savedLines.join("\n")}` : "Saved.";
  if (result.warnings && result.warnings.length) {
    msg += "\n\n" + result.warnings.join("\n");
  }
  showToast(msg.replace(/\n/g, " • "));

  if (result.html) {
    try {
      await api("open_html_report", result.html);
    } catch (err) {
      const detail = errorText(err) || String(err);
      showErrorDialog(`Report saved but browser failed to open: ${detail}`, "Could not open report");
    }
  }
};

function refreshUI() {
  renderRoster();
  syncSlot2Options();
  updateStatus();
  scheduleFitSetupWindow();
}

function modalAlreadyOpen() {
  return Boolean($("modalRoot") && $("modalRoot").innerHTML.trim());
}

function showUpdateAvailableModal(info) {
  if (!info || !info.downloadUrl) return;
  const latest = escapeHtml(info.latest || "");
  const current = escapeHtml(info.current || "");
  showModal(`
    <div class="modal">
      <div class="modal-header"><h2>Update available</h2></div>
      <div class="modal-body">
        <p>A newer version of EQGM is available.</p>
        <p style="margin-top:12px">Current version: <strong>${current}</strong></p>
        <p>Newest version: <strong>${latest}</strong></p>
        <p style="margin-top:12px">Would you like to install it? EQGM will download the installer, close, and upgrade. Windows may ask for administrator permission.</p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" id="updateNo">No</button>
        <button type="button" class="btn btn-primary" id="updateYes">Yes</button>
      </div>
    </div>`);
  $("updateNo").addEventListener("click", closeModal);
  $("updateYes").addEventListener("click", async () => {
    showModal(`
      <div class="modal">
        <div class="modal-header"><h2>Downloading update</h2></div>
        <div class="modal-body"><p>Downloading the installer…</p></div>
      </div>`);
    try {
      const result = await api("apply_update", info.downloadUrl);
      if (!result || !result.ok) {
        showToast((result && result.error) || "Could not install the update.", true);
        showUpdateAvailableModal(info);
        return;
      }
      // Window should close after the installer launches.
    } catch (err) {
      showToast(err && err.message ? err.message : String(err), true);
      showUpdateAvailableModal(info);
    }
  });
}

async function checkForUpdatesOnStartup() {
  if (startupUpdateChecked) return;
  startupUpdateChecked = true;
  let info;
  try {
    info = await api("check_for_updates");
  } catch (_) {
    return;
  }
  if (!info || info.status !== "update" || !info.downloadUrl) return;
  if (modalAlreadyOpen()) return;
  showUpdateAvailableModal(info);
}

async function checkForUpdates() {
  showModal(`
    <div class="modal">
      <div class="modal-header"><h2>Check for Updates</h2></div>
      <div class="modal-body"><p>Checking for updates…</p></div>
    </div>`);
  let info;
  try {
    info = await api("check_for_updates");
  } catch (err) {
    info = { ok: false, status: "error", message: err && err.message ? err.message : String(err) };
  }
  if (!info || info.status === "error" || info.ok === false) {
    const detail = info && info.message ? escapeHtml(info.message) : "Could not reach GitHub Releases.";
    showModal(`
      <div class="modal">
        <div class="modal-header"><h2>Check for Updates</h2></div>
        <div class="modal-body">
          <p>Could not check for updates.</p>
          <p style="margin-top:12px;color:var(--muted);font-size:12px">${detail}</p>
        </div>
        <div class="modal-footer"><button type="button" class="btn" id="modalClose">Close</button></div>
      </div>`);
    $("modalClose").addEventListener("click", closeModal);
    return;
  }
  if (info.status === "latest") {
    const current = escapeHtml(info.current || "");
    const latest = escapeHtml(info.latest || current);
    showModal(`
      <div class="modal">
        <div class="modal-header"><h2>Check for Updates</h2></div>
        <div class="modal-body">
          <p>You have the latest version.</p>
          <p style="margin-top:12px">Current version: <strong>${current}</strong></p>
          <p>Newest version: <strong>${latest}</strong></p>
        </div>
        <div class="modal-footer"><button type="button" class="btn" id="modalClose">Close</button></div>
      </div>`);
    $("modalClose").addEventListener("click", closeModal);
    return;
  }
  showUpdateAvailableModal(info);
}

function showClearCacheConfirm() {
  showModal(`
    <div class="modal">
      <div class="modal-header"><h2>Clear Cache</h2></div>
      <div class="modal-body">
        <p>EQGM stores catalog, item, and icon data under <code>%LOCALAPPDATA%\\EQGM\\</code>
          so Generate Report can skip re-fetching. Clearing it deletes that data.</p>
        <p style="margin-top:12px">Settings, folder, colors, weight overrides, and last_report.log are kept.</p>
        <p style="margin-top:12px"><strong>The next Generate Report</strong> re-seeds catalogs from the
          shared GitHub cache when possible, then only fetches true misses from EQ Resource / raidloot
          (needs network).</p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" id="clearCacheCancel">Cancel</button>
        <button type="button" class="btn btn-primary" id="clearCacheConfirm">Clear Cache</button>
      </div>
    </div>`);
  $("clearCacheCancel").addEventListener("click", closeModal);
  $("clearCacheConfirm").addEventListener("click", async () => {
    try {
      const result = await api("clear_cache");
      if (!result || !result.ok) {
        showToast((result && result.error) || "Could not clear the cache.", true);
        return;
      }
      closeModal();
      const n = Array.isArray(result.deleted) ? result.deleted.length : 0;
      if (n === 0) {
        showToast("No cache files to clear.");
      } else {
        showToast(`Cleared ${n} cache item${n === 1 ? "" : "s"}. Rebuilds on next Generate Report.`);
      }
      if (result.errors && result.errors.length) {
        showToast(result.errors[0], true);
      }
    } catch (err) {
      showToast(err && err.message ? err.message : String(err), true);
    }
  });
}

async function openWebsite() {
  try {
    const result = await api("open_website");
    if (!result || !result.ok) {
      showToast((result && result.error) || "Could not open the website.", true);
    }
  } catch (err) {
    showToast(err && err.message ? err.message : String(err), true);
  }
}

async function openUserManual() {
  try {
    const result = await api("open_user_manual");
    if (!result || !result.ok) {
      showToast((result && result.error) || "Could not open the user manual.", true);
    }
  } catch (err) {
    showToast(err && err.message ? err.message : String(err), true);
  }
}

async function showAbout() {
  const info = await api("get_version");
  const version = escapeHtml(info.version || "");
  showModal(`
    <div class="modal">
      <div class="modal-header"><h2>About EQ Gear Management</h2></div>
      <div class="modal-body">
        <p><strong>EQGM ${version}</strong></p>
        <p style="margin-top:12px;color:var(--muted);font-size:12px">
          Builds team Excel workbooks and optional HTML reports from EverQuest
          /outputfile inventory, spell, and achievement files.
        </p>
        <p style="margin-top:8px;font-size:12px;color:var(--muted)">
          Sheets include Team Gear, Gear T-Level, Missing Runes, Missing Spells,
          Rune Inventory, Unmade Gear, achievements, augs, Raid BiS, Missing Ores, and more.
        </p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-primary" id="aboutManual">User Manual</button>
        <button type="button" class="btn" id="aboutWebsite">Website</button>
        <button type="button" class="btn" id="modalClose">Close</button>
      </div>
    </div>`);
  $("modalClose").addEventListener("click", closeModal);
  $("aboutManual").addEventListener("click", () => openUserManual());
  $("aboutWebsite").addEventListener("click", () => openWebsite());
}

async function showHelpTiers() {
  const data = await api("tier_legend", state.targetExpansion, state.gearMode);
  const modeLabel = { raid: "Raid", group: "Group", f2p: "F2P" }[normalizeGearMode(state.gearMode)];
  const rows = (data.rows || []).map((r) => `
    <div class="legend-row">
      <div class="legend-swatch" style="background:#${escapeHtml(String(r.color || ""))}"></div>
      <span>${escapeHtml(r.label)}</span>
    </div>`).join("");

  showModal(`
    <div class="modal wide">
      <div class="modal-header"><h2>Gear tier colors</h2></div>
      <div class="modal-body">
        <p style="color:var(--muted);font-size:12px;margin-top:0">Semantic tier buckets for <strong>${escapeHtml(state.targetExpansion)}</strong> as current (<strong>${escapeHtml(modeLabel)}</strong> BiS catalog). Team Gear and Gear T-Level use the same cell colors.${data.isCustom ? " Showing your custom palette." : ""}</p>
        ${rows}
        <p style="margin-top:12px;font-size:12px;color:var(--muted)">
          Evolver: equipped items whose inventory file includes the final augment row. Tier is resolved first;
          Evolver only when the item has no recognized tier pattern.
        </p>
        <p style="font-size:12px;color:var(--muted)">Unlisted items show as red (???). Team Gear names and Gear T-Level codes link to EQ Resource; hover a name or T-code for an inspect card.</p>
        <p style="margin-top:12px;font-size:12px;color:var(--muted)">Change colors in the Gear tier colors panel on the main screen.</p>
        <p style="margin-top:16px;font-weight:600">Visible vs non-visible slots</p>
        <p style="font-size:12px">Visible: ${data.visibleSlots.join(", ")}</p>
        <p style="font-size:12px">Non-visible: ${data.nonVisibleSlots.join(", ")}</p>
      </div>
      <div class="modal-footer"><button type="button" class="btn" id="modalClose">Close</button></div>
    </div>`);
  $("modalClose").addEventListener("click", closeModal);
}

