# Getting Started

**Requirements:** Windows 10/11 with **[WebView2](https://developer.microsoft.com/en-us/microsoft-edge/webview2/)** (Microsoft Edge runtime — usually already installed).

## 1. Get output files in-game

On each character, run in EverQuest chat:

| Command | What it creates |
|---------|-----------------|
| `/outputfile inventory` | Required — `Name_server-Inventory.txt` |
| `/outputfile inventory CHR_Server-CLASS-Inventory.txt` | Optional — persona inventory (`Name_server-CLASS-Inventory.txt`). A hotkey per persona is suggested. |
| `/outputfile missingspells` | Optional — spell and rune tabs |
| `/outputfile achievements` | Optional — achievement tabs |

EQ writes those files to the root of your **EverQuest** folder (not the Logs subfolder). Details: [[In-Game Output Files]].

## 2. Install and run the app

1. Download **`EQGM-install-x.y.z.exe`** from [Releases](https://github.com/Neclub/EQ-Gear-Management/releases).
2. Run the installer. Windows may ask for administrator permission. Default install location is `C:\Program Files\EQ Gear Management\`. Choose a Desktop icon if you want one.
3. Open **EQ Gear Management** from the Start Menu (or Desktop shortcut).

If a newer GitHub Release exists, a popup asks whether to install it. **Yes** downloads the installer, launches it (Windows may ask for administrator permission), and closes EQGM so the upgrade can replace Program Files in place. Settings under `%LOCALAPPDATA%\EQGM\` are kept across upgrades. Uninstall from Windows Apps & features removes Program Files and shortcuts only.

## 3. Generate the report

1. Click **EQ Folder** and pick the root of your EverQuest folder; select which characters to import.
2. Drag names in **Team characters** to set column order if you want. Choose **Gear up to** under **Expansion** if you are working on an older expansion (defaults to Favors of Fortune). Under **Gear options**, pick **Raid** (default), **Group**, or **F2P** BiS — Group and F2P are experimental and a work in progress; F2P skips Prestige items and lists Rank 1 spells only. Under **Gear tier colors**, click a swatch to customize Team Gear / Gear T-Level colors — they persist the next time you open the app. **Browse…** under **Output folder** picks where to save; the file is always named `{Server}_Team Inventory.xlsx` (or `{Character}_…` for a single character).
3. Choose **Excel**, **HTML**, or **Both**, then click **Generate Report**. The first generate (and after Clear Cache) may briefly download the shared catalog cache from GitHub, then only fetches true misses from EQ Resource / raidloot. Item pages are saved after the first lookup. If export fails, an error dialog stays until **OK**; details of the last run (including cache vs website fetches and fetch problems) are in `%LOCALAPPDATA%\EQGM\last_report.log`.

<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-setup.png" alt="EQ Gear Management setup screen" width="720">
</p>

Output: `{Server}_Team Inventory.xlsx` (and `{Server}_Team_Inventory.html` if HTML is included). When HTML is included, the report opens in your default browser. The setup screen stays open.

If Excel already has the file open, the app saves as `Team Inventory_1.xlsx`, etc.

Online manual (same content, hosted with the product page): [User Manual](https://neclub.github.io/EQ-Gear-Management/manual.html) — also **Help → User Manual…** in the app.

More on the UI: [[Setup Screen]]. Reading each section: [[Gear]], [[Spells]], [[Augs]], [[Quests and Achievements]], [[HTML Report]]. Stuck? [[Troubleshooting]].
