<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-banner.png" alt="EQ Gear Management — Track, Organize, Optimize, Dominate Norrath">
</p>

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/releases/latest"><img src="https://img.shields.io/github/v/release/Neclub/EQ-Gear-Management?label=latest%20release&color=dfb317" alt="Latest release"></a>
  <a href="https://github.com/Neclub/EQ-Gear-Management/releases"><img src="https://img.shields.io/github/downloads/Neclub/EQ-Gear-Management/total?label=downloads&color=007ec6" alt="Downloads"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D6" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/game-EverQuest%20Live-6f42c1" alt="Game: EverQuest Live">
</p>

<h3 align="center">Your whole team's gear, spells, augs, and achievements — in one report.</h3>

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/releases/latest"><b>Download the latest installer</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Getting-Started"><b>Getting Started</b></a>
  &nbsp;·&nbsp;
  <a href="https://neclub.github.io/EQ-Gear-Management/manual.html"><b>User Manual</b></a>
  &nbsp;·&nbsp;
  <a href="https://neclub.github.io/EQ-Gear-Management/changelog.html"><b>Changelog</b></a>
</p>

---

**EQ Gear Management (EQGM)** turns the text files EverQuest writes with `/outputfile` into a team **Excel workbook** and an interactive **HTML report**. Load every character on your account (or your whole raid), click **Generate Report**, and see who needs what — gear upgrades, raid vendor ores, missing spells and runes, aug holes, collections, hunters, and more.

> [!IMPORTANT]
> Built for **EverQuest Live** only (not TLP or progression servers). **Gear up to** covers **Favors of Fortune** back through **Rain of Fear**.

## What you get

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Gear</h3>
      Team Gear and Gear T-Level grids color-coded by tier, a <b>Raid / Group / F2P BiS</b> paperdoll with upgrade picks, a raid-coin <b>Best Purchase</b> planner in Raid mode, <b>Missing Ores</b> in Raid mode, and <b>Unmade Gear</b> with the right tradeskill container for each drop.
      <br><br><a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Gear">Read the Gear guide →</a>
    </td>
    <td width="50%" valign="top">
      <h3>Spells</h3>
      Every missing Rk. III spell at levels 121–130, rune counts per expansion, Raccoo's <b>Useful Spells</b> list checked against each character, and the raid runes already sitting in your bags and bank.
      <br><br><a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Spells">Read the Spells guide →</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Augs</h3>
      Class-weighted <b>Type 7/8</b> slot recommendations (including the Favors of Fortune list), a <b>Type 5</b> hole-by-hole view with a recommended aug, and <b>Type 18/19</b> primary / optional / filler picks.
      <br><br><a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Augs">Read the Augs guide →</a>
    </td>
    <td width="50%" valign="top">
      <h3>Quests &amp; Achievements</h3>
      Missing collection items (and who on the team already has them), Mercenary / Partisan quests, raid achievements, hunters, Megadeath, tradeskill levels, and <b>Heroic AA</b> progress.
      <br><br><a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Quests-and-Achievements">Read the Quests guide →</a>
    </td>
  </tr>
</table>

## Up and running in three steps

| | Step | Details |
|:-:|------|---------|
| **1** | **Install** | Download **`EQGM-install-x.y.z.msi`** from [Releases](https://github.com/Neclub/EQ-Gear-Management/releases/latest) and run it. It installs to Program Files and adds a Start Menu shortcut (Desktop icon optional). No Python needed. |
| **2** | **Dump your files** | On each character, type `/outputfile inventory` in EQ chat. Add `/outputfile missingspells` and `/outputfile achievements` for the spell and achievement tabs. → [[In-Game Output Files]] |
| **3** | **Generate** | Open EQGM, click **EQ Folder**, pick your EverQuest folder, choose your characters, and click **Generate Report**. Cancel if you need to stop a run. Dump ages of 7 days or more are highlighted. → [[Getting Started]] |

<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-setup.png" alt="EQ Gear Management setup screen" width="720">
</p>

## What's new in 1.35.26

- **Cancel generate** — while a report is running, **Cancel** stops it. A second Generate click is ignored until the current run finishes. → [Setup Screen](https://github.com/Neclub/EQ-Gear-Management/wiki/Setup-Screen)
- **Stale dump warnings** — the folder picker and roster show how old each `/outputfile` dump is. Ages of 7 days or more are highlighted so you can refresh files before generating. → [Getting Started](https://github.com/Neclub/EQ-Gear-Management/wiki/Getting-Started)
- **HTML Changes card** — after the first generate for a team, Team Gear can show **Changes since YYYY-MM-DD** with gear swaps and missing-count deltas. → [Gear](https://github.com/Neclub/EQ-Gear-Management/wiki/Gear)
- **Group / F2P BiS** — Raid, Group, and F2P are supported catalogs. Group and F2P hide raid-coin boxes and omit Missing Ores. → [Gear](https://github.com/Neclub/EQ-Gear-Management/wiki/Gear#raid-bis--group-bis--f2p-bis)

Full history: [changelog](https://neclub.github.io/EQ-Gear-Management/changelog.html).

## Staying up to date

Installed copies check GitHub Releases when they open. If a newer version is out, a popup asks whether to install it — **Yes** downloads the installer, launches it (Windows may ask for administrator permission), and closes EQGM so the upgrade can finish. You can also use **Help → Check for Updates** any time.

> [!TIP]
> Your settings and caches live in `%LOCALAPPDATA%\EQGM\` and carry over across upgrades. The app version is in the window title and under **Help → About EQGM**. **Help → User Manual…** opens the [online manual](https://neclub.github.io/EQ-Gear-Management/manual.html).

## Wiki map

| Page | What's inside |
|------|---------------|
| [[Getting Started]] | Requirements, install, EQ Folder, generate Excel / HTML / Both |
| [[In-Game Output Files]] | `/outputfile` commands, file naming, personas, SpellData / AchievementData folders |
| [[Setup Screen]] | Roster, Expansion / Gear up to, Gear options (Raid / Group / F2P), Theme, gear tier colors, output format |
| [[Gear]] | Team Gear, Gear T-Level, Unmade Gear, Raid / Group / F2P BiS, Missing Ores |
| [[Spells]] | Missing Runes, Missing Spells, Useful Spells, Rune Inventory |
| [[Augs]] | Type 7/8, Type 5, Type 18/19 |
| [[Quests and Achievements]] | Collections, Quests, Raid Achievements, Hunters, Slayer, Tradeskills, Heroic AA, Summary |
| [[HTML Report]] | Sidebar groups, character chips, filters, inspect cards |
| [[Quick Reference]] | One-page cheat sheet: commands, file names, folders, where things are saved |
| [[Troubleshooting]] | Common problems and fixes |

<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-icon.png" alt="EQGM" width="120" height="120">
  <br>
  <sub>Free and open source under the <a href="https://github.com/Neclub/EQ-Gear-Management/blob/main/LICENSE">Apache License 2.0</a>.</sub>
</p>
