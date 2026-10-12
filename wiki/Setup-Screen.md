# Setup Screen

The app uses a **dark HTML interface** with a split-pane setup screen. When HTML export is selected, the saved report opens in your default browser after generation; the setup screen stays open.

## Layout

| Area | Contents |
|------|----------|
| **Left** | **Team characters** roster with class icons; **EQ Folder** below the list |
| **Right (top)** | **Export options** — **Spells**, **Achievements**, **Type 7/8 Augs**, **Type 5 Augs**, **Type 18/19 Augs**, and **Raid BiS** chips |
| **Right (bottom)** | **Output folder** path and **Browse…**; **Up** / **Down** / **Remove** / **Clear** for the roster |
| **Footer** | Status line; **Excel** / **HTML** / **Both** output chips; **Generate Report** |

The main window grows (within the Windows work area, above the taskbar) so Export options stay fully visible, including **Include Anniversary augs**.

**Window** and **Report** (top right, next to Help) pick one of ten appearance themes. **Window** restyles this screen and is saved for the next launch. **Report** is the theme a newly generated HTML file opens in. Gear tier colors are separate and stay the same in every theme.

<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-setup.png" alt="EQ Gear Management setup screen" width="720">
</p>

## Add your files

**EQ Folder** (under the roster) — pick the root of your **EverQuest** folder (not `Logs`); in the picker, check the characters you want (optional **Server** filter), then **Add selected**. Inventory, MissingSpells, and Achievements files are grouped per character.

## Manage the roster

- **Drag** names in **Team characters** — a gap opens to show where the name will land; that order is used for Excel and HTML columns (including Unmade Gear row order)
- **Up** / **Down** — move the selected character the same way
- **Remove** — take the selected character off the export list
- **Clear** — empty the roster and start over

## Export options

- **Spells** chip — checked automatically when matching spell files are found; uncheck to skip spell tabs
- **Achievements** chip — checked automatically when matching achievement files are found; uncheck to skip achievement tabs
- **Type 7/8 Augs** chip — on by default when inventories are loaded; uncheck to skip type 7/8 aug sheets (no catalog fetch). When on, optional **Include Anniversary augs** appears, plus **Advanced weights** for a single-character roster. Generate shows a progress bar; the status line names the step (`Downloading catalog cache from GitHub…`, `Fetching from EQ Resource…`, cached catalog, or raidloot fallback). First generate (and after Clear Cache) seeds catalogs from the shared GitHub cache; later runs reuse `%LOCALAPPDATA%\EQGM\`.
- **Type 5 Augs** chip — on by default when inventories are loaded; uncheck to skip the Type 5 display sheet. Uses parent-item socket maps (cached with Type 7/8).
- **Type 18/19 Augs** chip — on by default when inventories are loaded; uncheck to skip Type 18/19 sheets. First generate seeds from GitHub; later runs reuse the `%LOCALAPPDATA%\EQGM\` search cache.
- **Raid BiS** chip — on by default when inventories are loaded; uncheck to skip the Raid BiS sheet and catalog fetch. Only items that class can wear are recommended. First generate seeds from GitHub; later runs reuse the `%LOCALAPPDATA%\EQGM\` catalog cache (usable classes are stored per item). After updating to **1.35.5** or newer, regenerate once so class lists stay current and armor stubs get real names and icons.

Details for each report type: [[Gear]], [[Spells]], [[Augs]], [[Quests and Achievements]].

## Gear tier colors

Between Export options and Output folder. Click a swatch to change the five Team Gear / Gear T-Level bucket colors (color wheel). Your choices are saved under `%LOCALAPPDATA%\EQGM\` and apply the next time you open the app and when you generate Excel or HTML reports. **Reset to default** restores the built-in palette. **Help → Gear tier colors** shows the same palette (including your custom colors) with more detail.

## Output

- Default save location: **Downloads\\{Server}_Team Inventory.xlsx** (server slug from your inventory, MissingSpells, or `eqlog_*` files — e.g. `Bristlebane_Team Inventory.xlsx` from `*_bristle-Inventory.txt`). A single character uses that character’s name instead.
- Use **Browse…** to pick another folder. The file name is always the default above; it updates if you change which server/characters are loaded.
- **Excel** / **HTML** / **Both** chips next to **Generate Report** — choose workbook only, HTML only, or both (default **Both**). The choice is remembered for next time.

Click **Generate Report** — when HTML is included, the saved `.html` file opens in your default browser. The setup screen stays open. If export fails, an error dialog stays on screen until you click **OK**. Each run overwrites `%LOCALAPPDATA%\EQGM\last_report.log` with status, files, options, cache vs website fetches, warnings, fetch problems, and errors.

If Excel already has the file open, the app saves as `Team Inventory_1.xlsx`, etc.

## Tips

- **Whole raid in one folder** — use **EQ Folder** after everyone copies output files into the same directory.
- **Spell files in SpellData** — keeps the inventory folder organized; the app finds them automatically.
- **Achievement files in AchievementData** — same pattern for `/outputfile achievements` files.
- **Status bar** — shows how many inventory, MissingSpells, and achievement files are loaded.
- **Warnings** — if a character has inventory but no spell file, you’ll get a message after export; the workbook still builds.
- **Help** (top right) — gear tier colors legend, **Check for Updates** (downloads and runs the installer when you choose Yes; EQGM closes so the upgrade can finish), **Clear Cache** (deletes catalog, item, icon, and saved EQ Resource item-page caches, plus the prebuilt-cache marker; next Generate Report re-seeds from GitHub then fetches only true misses; `last_report.log` is kept), **View last report log…** (opens `%LOCALAPPDATA%\EQGM\last_report.log` in your default editor), and **About EQGM** (shows the app version; **Website** opens the product page).
