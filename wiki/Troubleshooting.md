<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-title-bar.png" alt="EQ Gear Management" width="100%">
</p>

# Troubleshooting

> [!TIP]
> **Two fixes solve most problems:** regenerate the report after updating, and if data still looks stale, use **Help → Clear Cache** and generate again. Every run writes details to `%LOCALAPPDATA%\EQGM\last_report.log` (**Help → View last report log…**).

**On this page:** [Install & updates](#install--updates) · [Loading files](#loading-files) · [Generating & saving](#generating--saving) · [Gear & aug sheets](#gear--aug-sheets) · [Fixed in newer versions](#fixed-in-newer-versions)

---

## Install & updates

| Problem | What to do |
|---------|------------|
| GUI window is blank or fails to start | Install the [WebView2 runtime](https://developer.microsoft.com/en-us/microsoft-edge/webview2/) (Evergreen bootstrapper). |
| Installer or update asks for administrator permission | Expected — the app installs under Program Files. Allow UAC, finish the wizard, then open EQ Gear Management from the Start Menu if it does not relaunch. |
| Update download fails | Check network access to GitHub. **Help → Check for Updates** again, or download `EQGM-install-x.y.z.msi` from [Releases](https://github.com/Neclub/EQ-Gear-Management/releases) and run it manually. |
| Still using an old portable `EQGM-x.y.z.exe` | Install once from the latest Release (`EQGM-install-x.y.z.msi`). Settings in `%LOCALAPPDATA%\EQGM\` carry over. You can delete the old portable exe afterward. |
| Uninstall left settings behind | By design. Uninstall removes Program Files and shortcuts; `%LOCALAPPDATA%\EQGM\` (settings and caches) stays. Delete that folder manually if you want a clean slate. |

## Loading files

| Problem | What to do |
|---------|------------|
| “Add at least one *-Inventory.txt” | Spell files alone are not enough — add inventory files. |
| Spell tabs empty | Confirm spell file names match `Name_server-CLASS-MissingSpells.txt` and character names match inventory files. |
| Achievement tabs empty | Confirm achievement file names match `Name_server-Achievements.txt` and character/server match inventory files. |
| Wrong characters in columns | Each inventory file should be one character; check filenames. |
| Aug options hidden | No inventory files in the roster yet, or **Gear up to** is older than Laurion’s Song (Night of Shadows and earlier). |

File naming rules: [[In-Game Output Files]].

## Generating & saving

| Problem | What to do |
|---------|------------|
| “Permission denied” / save failed | Close the workbook in Excel and try again. |
| Generate Report error dialog | Read the message (it stays until **OK**). Common causes: Excel has the file open, no inventory files, or a network/catalog fetch failed. Details of the last run — including what was served from cache vs fetched from EQ Resource/raidloot, and fetch problems — are in `%LOCALAPPDATA%\EQGM\last_report.log`. |
| Generate seems stuck or you started it by mistake | Click **Cancel** next to Generate Report. The status line reports that generation was cancelled. |
| Dump age pills are amber | Those `/outputfile` files are 7 days old or older. Re-run the in-game commands, then generate again. |
| Stale or wrong catalog / aug / Raid BiS / item-page data after an update | **Help → Clear Cache**, then Generate Report (re-seeds from GitHub, then fetches true misses into `%LOCALAPPDATA%\EQGM\`, including saved item pages). |
| HTML looks outdated after an update | Regenerate the report. |

## Gear & aug sheets

| Problem | What to do |
|---------|------------|
| Raid BiS sheet missing or slots look empty | Raid BiS is included automatically when inventories are loaded; first generate seeds from GitHub, later runs reuse `%LOCALAPPDATA%\EQGM\`. |
| Type 7/8 Augs sheets missing or empty | Type 7/8 is included automatically when inventories are loaded; first generate seeds from the GitHub prebuilt cache (needs network), then reuses `%LOCALAPPDATA%\EQGM\`. |
| Type 5 Augs sheet missing or empty | Type 5 is included automatically when inventories are loaded; sockets and aug stats use the same `%LOCALAPPDATA%\EQGM\` cache as Type 7/8 (first generate may seed from GitHub). |
| Type 18/19 Augs sheet missing or empty | Type 18/19 is included automatically when inventories are loaded; first generate seeds from GitHub, later runs reuse `%LOCALAPPDATA%\EQGM\`. |

## Fixed in newer versions

If you see one of these, update (**Help → Check for Updates**) and regenerate.

| Problem | Fixed in |
|---------|----------|
| Type 7/8 catalog empty — older searches mixed `augslot` with `augtype` and returned no rows | **1.35.7** |
| Raid BiS paperdoll shows `PAL Chest` (or similar) instead of an icon — older caches kept armor stubs and skipped names, stats, and icons | **1.35.5** |
| Raid BiS suggests an item your class cannot wear — older caches treated jewelry with no class list as wearable by everyone | **1.35.4** |
| Type 7/8 note says to move an aug, but **Upgrade to** is blank — older builds marked that donor hole as BiS | **1.30.3** |

---

Still stuck? Check [[Getting Started]], [[In-Game Output Files]], [[Setup Screen]], or the [User Manual](https://neclub.github.io/EQ-Gear-Management/manual.html). Download: [Releases](https://github.com/Neclub/EQ-Gear-Management/releases) · Product page: [neclub.github.io/EQ-Gear-Management](https://neclub.github.io/EQ-Gear-Management/)

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Quick-Reference">← Quick Reference</a>
  &nbsp;|&nbsp;
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki">Back to Home</a>
</p>
