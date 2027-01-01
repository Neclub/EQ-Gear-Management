<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-title-bar.png" alt="EQ Gear Management" width="100%">
</p>

# Setup Screen

> [!NOTE]
> **In short:** load characters on the left, pick **Gear up to** and **Gear options** on the right, choose **Excel** / **HTML** / **Both**, and click **Generate Report**. While a report is running, **Cancel** stops it. Every choice here is remembered for next time.

**On this page:** [Layout](#layout) · [Add your files](#add-your-files) · [Manage the roster](#manage-the-roster) · [Expansion](#expansion) · [Gear options](#gear-options) · [Gear tier colors](#gear-tier-colors) · [Output](#output) · [Tips](#tips)

The app uses a **dark HTML interface** with a split-pane setup screen. When HTML export is selected, the saved report opens in your default browser after generation; the setup screen stays open.

## Layout

| Area | Contents |
|------|----------|
| **Left** | **Team characters** roster with class icons; **EQ Folder** below the list |
| **Right (top)** | **Expansion** — **Gear up to** dropdown (defaults to the newest finished expansion); **Gear options** — Raid / Group / F2P BiS catalog (Raid default) |
| **Right (middle)** | **Gear tier colors**; when inventories are loaded and Gear-up-to is Laurion’s Song or later, **Aug options** (Anniversary augs) and **Advanced weights** |
| **Right (bottom)** | **Output folder** path and **Browse…**; **Up** / **Down** / **Remove** / **Clear** for the roster |
| **Footer** | Status line; **Excel** / **HTML** / **Both** output chips; **Cancel** while generating; **Generate Report** |

**Theme** (top right, next to Help) restyles this screen. The choice is saved for the next launch. Report colors are chosen in the HTML file. Gear tier colors are separate and stay the same in every theme.

<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-setup.png" alt="EQ Gear Management setup screen" width="720">
</p>

## Add your files

**EQ Folder** (under the roster) — pick the root of your **EverQuest** folder (not `Logs`); in the picker, check the characters you want (optional **Server** filter), then **Add selected**. Inventory, MissingSpells, and Achievements files are grouped per character. Each row shows dump age; ages of 7 days or more are highlighted in amber. Hover the age pill for the file’s modified date. The roster uses the same age pills.

## Manage the roster

- **Drag** names in **Team characters** — a gap opens to show where the name will land; that order is used for Excel and HTML columns (including Unmade Gear row order)
- **Up** / **Down** — move the selected character the same way
- **Remove** — take the selected character off the export list
- **Clear** — empty the roster and start over

## Expansion

**Gear up to** — choose the expansion you are working toward. Choices match expansions that have Raid BiS catalogs (Favors of Fortune through Rain of Fear; Veil of Alaris, House of Thule, and The Serpent’s Spine are omitted). That choice is treated as **current**: the report includes that expansion and older content only for spells, runes, achievements, Raid BiS, Type 7/8 recommendations, Type 18/19 catalog/suggestions, Unmade Gear, and gear “current” coloring. Inventory-truth views still show what you have equipped (Team Gear, Type 5 Augs, Item Inspect); Type 5 blanks the Expansion label when an equipped aug is newer than Gear-up-to. The newest expansion (**Favors of Fortune**) is the default. Your last choice is saved under `%LOCALAPPDATA%\EQGM\` and restored the next time you open the app.

Spells and Achievements tabs are included automatically when matching files are found. Type 5 / 7/8 / 18/19 augs and Raid BiS are included whenever inventories are loaded.

## Gear options

**BiS catalog** — choose **Raid** (default), **Group**, or **F2P** for gear recommendations.

- **Raid** — current raid armor/jewelry BiS (vendor coins and Missing Ores when available)
- **Group** — group-content BiS from the shared group catalog
- **F2P** — same group catalog, but only items without the Prestige tag (Prestige is for subscribed accounts). Type 5 / 7/8 / 18/19 recommendations also skip Prestige augs. Spells are Rank 1 only (never-purchased bare names from MissingSpells); Missing Runes is omitted because Rk. III rune turn-ins do not apply.

Your last choice is saved under `%LOCALAPPDATA%\EQGM\` with the other setup prefs.

## Gear tier colors

Click a swatch to change the five Team Gear / Gear T-Level bucket colors (color wheel). Your choices are saved under `%LOCALAPPDATA%\EQGM\` and apply the next time you open the app and when you generate Excel or HTML reports. **Reset to default** restores the built-in palette. **Help → Gear tier colors** shows the same palette (including your custom colors) with more detail. Which tiers land in each bucket follows **Gear options**: Raid is unchanged; Group colors by group tiers (G3 / G2 / G1); F2P colors any current-expansion tier green. Panel labels update as soon as you change the dropdown. Details: [[Gear]].

When inventories are loaded **and Gear-up-to is Laurion’s Song or later**, **Aug options** appears here:

- **Include Anniversary augs** — Gems of Distant Echoes for Type 7/8 (off by default)
- **Advanced weights** — available for a single-character roster; edit class scoring weights for that generate

For Night of Shadows and older, Aug options stay hidden and Anniversary augs stay off.

Generate shows a progress bar; the status line names the step (`Downloading catalog cache release from GitHub…`, `Fetching from EQ Resource…`, or cached catalog). First generate (and after Clear Cache) seeds catalogs from the shared GitHub Release zip; later runs reuse `%LOCALAPPDATA%\EQGM\`.

Details for each report type: [[Gear]], [[Spells]], [[Augs]], [[Quests and Achievements]].

## Output

- Default save location: **Downloads\\{Server}_Team Inventory.xlsx** (server slug from your inventory, MissingSpells, or `eqlog_*` files — e.g. `Bristlebane_Team Inventory.xlsx` from `*_bristle-Inventory.txt`). A single character uses that character’s name instead.
- Use **Browse…** to pick another folder. The file name is always the default above; it updates if you change which server/characters are loaded.
- **Excel** / **HTML** / **Both** chips next to **Generate Report** — choose workbook only, HTML only, or both (default **Both**). The choice is remembered for next time.

Click **Generate Report** — when HTML is included, the saved `.html` file opens in your default browser. The setup screen stays open. While a report is running, **Cancel** appears next to Generate Report; click it to stop the run. If export fails, an error dialog stays on screen until you click **OK**. Each run overwrites `%LOCALAPPDATA%\EQGM\last_report.log` with status, files, options, cache vs website fetches, warnings, fetch problems, timings, and errors.

If Excel already has the file open, the app saves as `Team Inventory_1.xlsx`, etc.

## Tips

- **Whole raid in one folder** — use **EQ Folder** after everyone copies output files into the same directory.
- **Spell files in SpellData** — keeps the inventory folder organized; the app finds them automatically.
- **Achievement files in AchievementData** — same pattern for `/outputfile achievements` files.
- **Status bar** — shows how many inventory, MissingSpells, and achievement files are loaded.
- **Warnings** — if a character has inventory but no spell file, you’ll get a message after export; the workbook still builds.
- **Help** (top right) — **User Manual…** (opens the [online manual](https://neclub.github.io/EQ-Gear-Management/manual.html) in your browser), gear tier colors legend, **Check for Updates** (downloads and runs the installer when you choose Yes; EQGM closes so the upgrade can finish), **Clear Cache** (deletes catalog, item, icon, and saved EQ Resource item-page caches, plus the prebuilt-cache marker; next Generate Report re-seeds from GitHub then fetches only true misses; `last_report.log` is kept), **View last report log…** (opens `%LOCALAPPDATA%\EQGM\last_report.log` in your default editor), and **About EQGM** (shows the app version; **User Manual** and **Website** open the online docs).

---

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/In-Game-Output-Files">← In-Game Output Files</a>
  &nbsp;|&nbsp;
  <b>Next:</b> <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Gear">Gear →</a>
</p>
