# Setup Screen

The app uses a **dark HTML interface** with a split-pane setup screen. When HTML export is selected, the saved report opens in your default browser after generation; the setup screen stays open.

## Layout

| Area | Contents |
|------|----------|
| **Left** | **Team characters** roster with class icons; **EQ Folder** below the list |
| **Right (top)** | **Expansion** — **Gear up to** dropdown (defaults to the newest finished expansion) |
| **Right (middle)** | **Gear tier colors**; when inventories are loaded and Gear-up-to is Laurion’s Song or later, **Aug options** (Anniversary augs) and **Advanced weights** |
| **Right (bottom)** | **Output folder** path and **Browse…**; **Up** / **Down** / **Remove** / **Clear** for the roster |
| **Footer** | Status line; **Excel** / **HTML** / **Both** output chips; **Generate Report** |

**Theme** (top right, next to Help) restyles this screen. The choice is saved for the next launch. Report colors are chosen in the HTML file. Gear tier colors are separate and stay the same in every theme.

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

## Expansion

**Gear up to** — choose the expansion you are working toward. Choices match expansions that have Raid BiS catalogs (Favors of Fortune through Rain of Fear; Veil of Alaris, House of Thule, and The Serpent’s Spine are omitted). That choice is treated as **current**: the report includes that expansion and older content only for spells, runes, achievements, Raid BiS, Type 7/8 recommendations, Type 18/19 catalog/suggestions, Unmade Gear, and gear “current” coloring. Inventory-truth views still show what you have equipped (Team Gear, Type 5 Augs, Item Inspect); Type 5 blanks the Expansion label when an equipped aug is newer than Gear-up-to. The newest expansion (**Favors of Fortune**) is the default. Your last choice is saved under `%LOCALAPPDATA%\EQGM\` and restored the next time you open the app.

Spells and Achievements tabs are included automatically when matching files are found. Type 5 / 7/8 / 18/19 augs and Raid BiS are included whenever inventories are loaded.

## Gear tier colors

Click a swatch to change the five Team Gear / Gear T-Level bucket colors (color wheel). Your choices are saved under `%LOCALAPPDATA%\EQGM\` and apply the next time you open the app and when you generate Excel or HTML reports. **Reset to default** restores the built-in palette. **Help → Gear tier colors** shows the same palette (including your custom colors) with more detail.

When inventories are loaded **and Gear-up-to is Laurion’s Song or later**, **Aug options** appears here:

- **Include Anniversary augs** — Gems of Distant Echoes for Type 7/8 (off by default)
- **Advanced weights** — available for a single-character roster; edit class scoring weights for that generate

For Night of Shadows and older, Aug options stay hidden and Anniversary augs stay off.

Generate shows a progress bar; the status line names the step (`Downloading catalog cache from GitHub…`, `Fetching from EQ Resource…`, or cached catalog). First generate (and after Clear Cache) seeds catalogs from the shared GitHub cache; later runs reuse `%LOCALAPPDATA%\EQGM\`.

Details for each report type: [[Gear]], [[Spells]], [[Augs]], [[Quests and Achievements]].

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
- **Help** (top right) — **User Manual…** (opens the [online manual](https://neclub.github.io/EQ-Gear-Management/manual.html) in your browser), gear tier colors legend, **Check for Updates** (downloads and runs the installer when you choose Yes; EQGM closes so the upgrade can finish), **Clear Cache** (deletes catalog, item, icon, and saved EQ Resource item-page caches, plus the prebuilt-cache marker; next Generate Report re-seeds from GitHub then fetches only true misses; `last_report.log` is kept), **View last report log…** (opens `%LOCALAPPDATA%\EQGM\last_report.log` in your default editor), and **About EQGM** (shows the app version; **User Manual** and **Website** open the online docs).
