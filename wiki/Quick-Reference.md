<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-title-bar.png" alt="EQ Gear Management" width="100%">
</p>

# Quick Reference

Everything you usually go looking for, on one page. Each section links to the full explanation.

---

## In-game commands

Type these in EverQuest chat on **each** character. → [[In-Game Output Files]]

| Command | Creates | Needed for |
|---------|---------|------------|
| `/outputfile inventory` | `Name_server-Inventory.txt` | **Required** — every report |
| `/outputfile inventory CHR_Server-CLASS-Inventory.txt` | `Name_server-CLASS-Inventory.txt` | Optional — one Team Gear column per persona (a hotkey per persona helps) |
| `/outputfile missingspells` | `Name_server-CLASS-MissingSpells.txt` | Optional — [[Spells]] tabs |
| `/outputfile achievements` | `Name_server-Achievements.txt` | Optional — [[Quests and Achievements]] tabs |

> [!TIP]
> EQ writes these to the **root** of your EverQuest folder, not `Logs`. You can tidy spell files into a `SpellData` subfolder and achievement files into `AchievementData` — EQGM finds them automatically.

---

## Where things live

| What | Where |
|------|-------|
| App install | `C:\Program Files\EQ Gear Management\` |
| Settings, catalogs, item and icon caches | `%LOCALAPPDATA%\EQGM\` (kept across upgrades and uninstall) |
| Details of the last Generate Report | `%LOCALAPPDATA%\EQGM\last_report.log` (**Help → View last report log…**) |
| HTML progress snapshots | `%LOCALAPPDATA%\EQGM\report_snapshots\` (used for the Team Gear **Changes since** card) |
| Excel report | `Downloads\{Server}_Team Inventory.xlsx` by default (**Browse…** to change the folder) |
| HTML report | `{Server}_Team_Inventory.html`, next to the Excel file |
| Single-character report | Same names, with the character name in place of the server |

If Excel already has the workbook open, EQGM saves as `Team Inventory_1.xlsx`, and so on.

---

## Help menu

| Item | What it does |
|------|--------------|
| **User Manual…** | Opens the [online manual](https://neclub.github.io/EQ-Gear-Management/manual.html) |
| **Gear tier colors** | Shows the tier color legend, including your custom colors |
| **Check for Updates** | Downloads and runs the newest installer when you choose **Yes** |
| **Clear Cache** | Deletes catalog, item, icon, and item-page caches; the next generate re-seeds from GitHub |
| **View last report log…** | Opens `last_report.log` in your default editor |
| **About EQGM** | Shows the app version, with **User Manual** and **Website** buttons |

→ [[Setup Screen]]

---

## Expansions and tier codes

**Gear up to** covers these expansions (Veil of Alaris, House of Thule, and The Serpent's Spine are omitted):

| Code | Expansion |
|------|-----------|
| `FOF` | Favors of Fortune *(default)* |
| `SOR` | Shattering of Ro |
| `TOB` | The Outer Brood |
| `LS` | Laurion's Song |
| `NoS` | Night of Shadows |
| … | Back through Rain of Fear |

Gear T-Level cells read **expansion + G (group) or R (raid) + tier number** — for example `FOF-R2`, `SOR-R1`, `LS-G2`. `Evolver` marks an evolving item; `???` means the item could not be recognized. → [Gear T-Level](https://github.com/Neclub/EQ-Gear-Management/wiki/Gear#gear-t-level)

| Default color | Raid (Gear up to Favors of Fortune) |
|---------------|-------------------------------------|
| Green | `FOF-R2` |
| Yellow | `FOF-R1` |
| Orange | Previous expansion (`SOR-*`) |
| Red | Lower tier / unknown (`???`) |
| Purple | `Evolver` |

Group and F2P use their own ladders — see [Gear T-Level](https://github.com/Neclub/EQ-Gear-Management/wiki/Gear#gear-t-level).

---

## Raid spell runes

| Expansion | Rune item (`{Tier}` = Minor, Lesser, Median, Greater, Glowing) |
|-----------|-----------------------------------------------------------------|
| Favors of Fortune | `{Tier} Artful Strategem` |
| Shattering of Ro | `{Tier} Mirrorshard of Relic` |
| The Outer Brood | `Energized {Tier} Engram` |
| Laurion's Song | `{Tier} Emblem of the Forge` |
| Night of Shadows | `{Tier} Symbol of Shar Vahl` *(Rune Inventory only)* |

HTML **Missing Runes** shows a bag chip next to each needed count for that character. Hover the count to see the missing spells behind it. → [[Spells]]

---

## Command-line switches

For people running the Python package directly:

| Switch | Skips |
|--------|-------|
| `--no-raid-bis` | Raid BiS |
| `--no-spells` | Spell tabs |
| `--no-achievements` | Quests and Achievements tabs |

---

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/HTML-Report">← HTML Report</a>
  &nbsp;|&nbsp;
  <b>Next:</b> <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Troubleshooting">Troubleshooting →</a>
</p>
