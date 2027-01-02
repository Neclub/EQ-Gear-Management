<p align="center">
  <img src="docs/img/eqgm-banner.png" alt="EQ Gear Management — Inventory & Augment Tracker">
</p>

# EQ Gear Management (EQGM)

Turn EverQuest inventory output files into a team **Excel workbook** and optional **HTML report** covering **Gear**, **Spells**, **Augs**, and **Quests & Achievements**.

Built for **EverQuest Live** only (not TLP or progression). **Gear up to** covers Favors of Fortune back through Rain of Fear.

---

## Download

Product page: **[neclub.github.io/EQ-Gear-Management](https://neclub.github.io/EQ-Gear-Management/)** · Changelog: **[neclub.github.io/EQ-Gear-Management/changelog.html](https://neclub.github.io/EQ-Gear-Management/changelog.html)**

1. Open **[Releases](https://github.com/Neclub/EQ-Gear-Management/releases)** on GitHub.
2. Download **`EQGM-install-x.y.z.msi`** from the latest release.
3. Run the installer (Windows may ask for administrator permission). It installs to **Program Files**, adds a Start Menu shortcut, and can optionally create a Desktop icon. No Python install needed.

Installed copies check GitHub Releases when they open. If a newer version is available, a popup asks whether to install it. **Yes** downloads the installer, launches it (Windows may ask for administrator permission), and closes EQGM so the upgrade can finish. You can also use **Help → Check for Updates**. Settings stay under `%LOCALAPPDATA%\EQGM\` across installs.

---

## How to use

### 1. Get output files in-game

On each character, run in EverQuest chat:

| Command | What it creates |
|---------|-----------------|
| `/outputfile inventory` | Required — `Name_server-Inventory.txt` |
| `/outputfile inventory CHR_Server-CLASS-Inventory.txt` | Optional — persona inventory (`Name_server-CLASS-Inventory.txt`). A hotkey per persona is suggested. |
| `/outputfile missingspells` | Optional — spell and rune tabs |
| `/outputfile achievements` | Optional — achievement tabs |

EQ writes those files to the root of your **EverQuest** folder (not the Logs subfolder).

### 2. Generate the report

1. Open **EQ Gear Management**.
2. Click **EQ Folder** and pick the root of your EverQuest folder; select which characters to import. Character rows show dump age; ages of 7 days or more are highlighted.
3. Drag names in **Team characters** to set column order if you want. Choose **Gear up to** under **Expansion** if you are working on an older expansion (defaults to Favors of Fortune). Reports keep that expansion and older content. Under **Gear options**, choose **Raid** (default), **Group**, or **F2P** BiS. F2P skips Prestige items and lists Rank 1 spells only. **Theme** (top right) restyles the window and is saved for the next launch; an HTML report has its own **Theme** menu in the sidebar, and the browser remembers that choice. Under **Gear tier colors**, click a swatch to customize Team Gear / Gear T-Level colors — they follow the Gear up to expansion and Gear options (Raid / Group / F2P), and persist the next time you open the app. **Browse…** under **Output folder** picks where to save; the file is always named `{Server}_Team Inventory.xlsx` (or `{Character}_…` for a single character).
4. Choose **Excel**, **HTML**, or **Both**, then click **Generate Report**. While a report is running you can click **Cancel**.

<p align="center">
  <img src="docs/img/eqgm-setup.png" alt="EQ Gear Management setup screen" width="720">
</p>

Output: `{Server}_Team Inventory.xlsx` (and `{Server}_Team_Inventory.html` if HTML is included). When HTML is included, the report opens in your default browser.

### What you get

Choose **Excel**, **HTML**, or **Both**. Excel uses a dark theme on every sheet. HTML is the same data in a browser — searchable and filterable, with a collapsible sidebar grouped like the sections below. Character filter chips show each name, class, and dump age; dumps 7 days or older are marked stale. The sidebar shows the EQGM version and character count (hover Team Inventory Report for the generation date). Filtered-empty views use a clearer empty state. Type 7/8, Type 5, Type 18/19, and Raid BiS catalogs seed from the shared GitHub prebuilt cache on first generate (and after Clear Cache), then reuse `%LOCALAPPDATA%\EQGM\` afterward. EQ Resource item pages are saved after the first lookup and reused until Clear Cache.

#### Gear *(inventory files)*

- **Team Gear** — equipped items by slot, color-coded by tier. In HTML, each cell shows the item icon and a T-code tag. Column headers show dump age, caught-up / equipped counts, and a color bar. **Focus**, **Sort**, and the footer legend can dim slots that already match. Hover an item name for an inspect card that shows currently equipped augs in their sockets. After the first generate for a team, HTML Team Gear can show a **Changes since YYYY-MM-DD** card with gear swaps and missing-count deltas
- **Gear T-Level** — expansion tier codes per slot (unknown items looked up on EQ Resource); codes link to the item. In HTML, the same Focus / Sort / legend tools apply, search matches item names or T-codes, and a **Needs** column plus footer totals show who is still below current tier. Hover a T-code for an inspect card with currently equipped augs; Excel shows the item name on hover
- **Unmade Gear** — raid craft mats and T1 containers still sitting in bags. Personas that share a name are listed once, without a class; two of the same mat in that inventory stay as separate rows. **Recommended Container** links to the EQ Traders page for the container each raid drop goes in (NoS through FoF)
- **Raid BiS / Group BiS / F2P BiS** — BiS armor and jewelry for the selected **Gear up to** expansion vs equipped gear, using the **Gear options** catalog. Raid mode uses raid T1/T2. Group uses group-content gear. F2P uses the group catalog and skips Prestige items. Only items that class can wear are recommended. MAG/BST/NEC keep a pet-focus ear ranked by Enhanced Minion level. In Raid mode, ears also compete with the previous expansion when those score higher (vendor tip uses that expansion’s currency). A catalog Evolver for a slot outranks current-expansion T2. A worn Evolver stays until a newer same-slot Evolver is available (magenta gem on hover). When a finger wears an Evolver and no catalog Evolver ring exists, the other finger gets the best ring and the Evolver finger is left as-is. Evolver slots are skipped for coin purchases. Gold nameplate and Character filter. In Raid mode, enter raid coins to highlight the best vendor upgrade; when coins cover more than one, rows show **1st**, **2nd**, **3rd** (best stats per coin first). Group and F2P hide raid-coin boxes. In HTML, hover an equipped or recommended item for an inspect card; equipped cards show currently equipped augs in their sockets.
- **Missing Ores** — how many raid-vendor ores (linings, clasps, cloths, etc.) each character still needs for Raid BiS upgrades. Same character-column matrix as Missing Runes; Evolver slots show the purple crystal and are excluded from counts and Total. Waist ore is omitted when a T2 ore belt is already equipped. Bag stock is not subtracted (see Unmade Gear). Shown in **Raid** mode only.

#### Spells *(MissingSpells files; Rune Inventory also uses bags)*

- **Missing Runes** — Minor / Lesser / Median / Greater / Glowing runes still needed, by spell expansion. HTML shows KPI cards and collapsible expansion tables, can sort columns (roster, name, class, most missing), and can filter by expansion. Hover a need-count pill to see the missing spells behind that number. A bag chip next to each needed count shows how many matching runes that character has. Omitted in **F2P** mode
- **Missing Spells** — missing Rk. III spells at 121–130, including spells that were never purchased; names link to EQ Resource. HTML adds KPI cards and **Not Purchased only**. In **F2P** mode, only never-purchased Rank 1 spells
- **Missing Useful Spells** — Raccoo’s useful list still in the MissingSpells file (all levels). **Current Rank** is the rank already owned (the log lists the next rank to buy). HTML can filter by current rank. In **F2P** mode, Rank 1 only
- **Rune Inventory** — raid runes on hand in bags, bank, and shared bank. HTML can sort columns (roster, name, class, most on hand) and filter by expansion

#### Augs *(included when inventories are loaded)*

- **Type 7/8 Augs** — recommendations ranked by class weights (**DRU** Spell Damage first, then HWis); only augs that fit type 7/8 holes; equipped Velium Empowered Gem of Freezing is kept as a must-have; Velium Infused Gem of Striking in Range is left alone with a remove-if-wanted note; for Favors of Fortune the full Type 7 list can fill holes (Lore / Lore Equipped Group limits); if an aug should move to another slot, **Upgrade to** lists the replacement for the hole it leaves. In HTML, hover Current, Upgrade to, Need to farm, or Ranked reference aug names for an inspect card
- **Type 5 Augs** — equipped type 5 augs and Empty holes; expansion + heroic stats; Vanquisher rewards use short labels (`Vanq ToL`, `Vanq NoS`, etc.) linked to the achievement; sortable HTML columns; no upgrade suggestions; link to the EQ Resource Type 5 list. In HTML, hover an equipped or Recommended name for an inspect card. Aug cards show **Fits sockets:** instead of gear socket wells.
- **Type 18/19 Augs** — per-class suggestions from the Zarax cheat sheet. Pick a character to set class and see **Owned** (with a gear-slot chip when equipped). **Alternative** shows Owned + slot when equipped, otherwise the craft anvil. Unused Fortifications append to Optional; Enhancement augs under **Filler**. Anniversary picks (Jubilation / Enduring Harmony) marked on the item name with non-anniversary alternatives. Full catalog view still available.

#### Quests & Achievements *(achievement files)*

- **Missing Collections** — incomplete collection items; **Zone** from a `(Zone)` suffix or a `{Zone} Scavenger` grouping; in HTML, hover a collection name for where it drops, and click a missing item name to copy it
- **Quests** — unfinished Mercenary and Partisan zone quest lines
- **Raid Achievements** — incomplete raid event objectives
- **Hunters** — incomplete zone hunter kill lists
- **Slayer** — Megadeath checklist (A Force of Nature, Highly Decorated, Progressive); completed Megadeath still listed
- **Tradeskills** — skill levels from completed `Skill (N)` achievements; one card/row per character; Alchemy / Tinkering / Poisonmaking only when present; HTML **Achievements** chip notes levels are not live skill
- **Heroic AA** — Fortitude / Resolution / Vitality ranks; the left-panel character filter shows that character's totals, the same as the Character dropdown; hover **F** / **R** / **V**; click a name to open EQ Resource
- **Achievement Summary** — completed vs incomplete counts per section

Full user guide (web): **[User Manual](https://neclub.github.io/EQ-Gear-Management/manual.html)** — also **Help → User Manual…** in the app. For file naming, Alternate Personas, reading each sheet, and troubleshooting, see the **[Wiki](https://github.com/Neclub/EQ-Gear-Management/wiki)**.

<p align="center">
  <img src="docs/img/eqgm-icon.png" alt="EQGM" width="160" height="160">
</p>

## For developers

System map (architecture, modules, cache, release flow): **[SYSTEM.md](SYSTEM.md)**.

## License

Apache License 2.0. See [LICENSE](LICENSE).
