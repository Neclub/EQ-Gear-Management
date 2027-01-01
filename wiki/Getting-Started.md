<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-title-bar.png" alt="EQ Gear Management" width="100%">
</p>

# Getting Started

From zero to your first team report in about five minutes.

> [!NOTE]
> **Requirements:** Windows 10/11 with **[WebView2](https://developer.microsoft.com/en-us/microsoft-edge/webview2/)** (the Microsoft Edge runtime — usually already installed). No Python install needed.

---

## 1. Get output files in-game

On each character, run in EverQuest chat:

| Command | What it creates |
|---------|-----------------|
| `/outputfile inventory` | **Required** — `Name_server-Inventory.txt` |
| `/outputfile inventory CHR_Server-CLASS-Inventory.txt` | Optional — persona inventory (`Name_server-CLASS-Inventory.txt`). A hotkey per persona is suggested. |
| `/outputfile missingspells` | Optional — spell and rune tabs |
| `/outputfile achievements` | Optional — achievement tabs |

EQ writes those files to the root of your **EverQuest** folder (not the Logs subfolder). Details: [[In-Game Output Files]].

> [!TIP]
> Make an EQ social hotkey with all three commands so refreshing a character before a report is one click.

---

## 2. Install and run the app

1. Download **`EQGM-install-x.y.z.msi`** from [Releases](https://github.com/Neclub/EQ-Gear-Management/releases/latest).
2. Run the installer. Windows may ask for administrator permission. Default install location is `C:\Program Files\EQ Gear Management\`. Choose a Desktop icon if you want one.
3. Open **EQ Gear Management** from the Start Menu (or Desktop shortcut).

If a newer GitHub Release exists, a popup asks whether to install it. **Yes** downloads the installer, launches it (Windows may ask for administrator permission), and closes EQGM so the upgrade can replace Program Files in place. Settings under `%LOCALAPPDATA%\EQGM\` are kept across upgrades. Uninstall from Windows Apps & features removes Program Files and shortcuts only.

---

## 3. Generate the report

<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-setup.png" alt="EQ Gear Management setup screen" width="720">
</p>

1. **Load characters** — click **EQ Folder**, pick the root of your EverQuest folder, and select which characters to import. Each row shows dump age; ages of 7 days or more are highlighted so you can refresh the files first.
2. **Set the order** — drag names in **Team characters** to set column order if you want.
3. **Pick your target** — choose **Gear up to** under **Expansion** if you are working on an older expansion (defaults to Favors of Fortune). Under **Gear options**, pick **Raid** (default), **Group**, or **F2P** BiS. F2P skips Prestige items and lists Rank 1 spells only.
4. **Make it yours** *(optional)* — under **Gear tier colors**, click a swatch to customize Team Gear / Gear T-Level colors; they persist the next time you open the app. **Browse…** under **Output folder** picks where to save; the file is always named `{Server}_Team Inventory.xlsx` (or `{Character}_…` for a single character).
5. **Generate** — choose **Excel**, **HTML**, or **Both**, then click **Generate Report**. While a report is running, click **Cancel** to stop it.

The first generate (and the first one after **Clear Cache**) may briefly download the shared catalog cache from GitHub, then only fetches true misses from EQ Resource / raidloot. Item pages are saved after the first lookup, so later runs are faster.

**Output:** `{Server}_Team Inventory.xlsx` (and `{Server}_Team_Inventory.html` if HTML is included). When HTML is included, the report opens in your default browser. The setup screen stays open so you can tweak and regenerate. If Excel already has the file open, the app saves as `Team Inventory_1.xlsx`, etc.

> [!IMPORTANT]
> If export fails, an error dialog stays until you click **OK**. Details of the last run — including cache vs website fetches and fetch problems — are in `%LOCALAPPDATA%\EQGM\last_report.log` (**Help → View last report log…**). See [[Troubleshooting]].

---

## Where to next?

| I want to… | Go to |
|------------|-------|
| Understand file names, personas, and folders | [[In-Game Output Files]] |
| Learn every control on the setup screen | [[Setup Screen]] |
| Read the gear, spell, aug, and achievement tabs | [[Gear]] · [[Spells]] · [[Augs]] · [[Quests and Achievements]] |
| Get the most out of the HTML report | [[HTML Report]] |
| Read the same guide outside GitHub | [User Manual](https://neclub.github.io/EQ-Gear-Management/manual.html) (also **Help → User Manual…** in the app) |

---

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki">← Home</a>
  &nbsp;|&nbsp;
  <b>Next:</b> <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/In-Game-Output-Files">In-Game Output Files →</a>
</p>
