<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-title-bar.png" alt="EQ Gear Management" width="100%">
</p>

# HTML Report

> [!NOTE]
> **In short:** a single `.html` file that opens in any browser — themed, filterable by character, with hover inspect cards on gear. Nothing to install; share it with your team like any other file.

**On this page:** [Layout](#layout) · [Sections](#sections) · [Filters & tools](#filters--tools)

When **HTML** or **Both** is selected next to **Generate Report** (default **Both**), the app saves `{prefix}_Team_Inventory.html` next to the Excel path stem (e.g. `Bristlebane_Team_Inventory.html`). HTML-only mode writes that file without creating a workbook. The `.html` opens in your default browser when generation finishes; you can also double-click it later in Chrome, Edge, Firefox, etc.

HTML reports show the EQGM version and character count under **Team Inventory Report** in the sidebar. Hover **Team Inventory Report** for the generation date (for example `Generated 2026-12-12`). Character filter chips and Team Gear / Gear T-Level column headers show each inventory dump age; dumps 7 days or older are marked stale. After the first generate for a team, **Team Gear** can show a **Changes since YYYY-MM-DD** card with gear swaps and missing-count deltas.

---

## Layout

- **Left sidebar** — EQGM crest, **Team Inventory Report** (hover for generation date) with version and character count under it, **Theme** menu, collapsible section groups (**Gear**, **Spells**, **Augs**, **Quests & Achievements**), gold-rail section buttons, Lucide-style icons, then **Character filter** chips (directly under the nav, not at the bottom of the window). Each open starts with **Gear** expanded on **Team Gear**; the other groups start collapsed. Click a group heading to expand or collapse its tabs. **Theme** changes the report colors immediately. The choice is remembered in that browser. Use the panel button left of the title banner to hide or show the sidebar (also remembered).
- **Main area** — cinematic EQGM title banner (fixed height; links to the GitHub repo), toolbar, and the active section’s table
- **Footer** — gear-tier color legend when viewing **Team Gear** or **Gear T-Level**. Click a tier to focus it; click again or **Clear focus** to show every slot. Counts follow the current character and slot filters.

---

## Sections

Same sections as Excel (omitted when empty, same rules as the workbook), grouped in the sidebar:

- **Gear** — Team Gear, Gear T-Level, Raid / Group / F2P BiS, Missing Ores (Raid mode), Unmade Gear → [[Gear]]
- **Spells** — Missing Spells, Missing Useful Spells, Missing Runes, Rune Inventory → [[Spells]]
- **Augs** — Type 7/8 Augs, Type 5 Augs, Type 18/19 Augs (included when inventories are loaded) → [[Augs]]
- **Quests & Achievements** — Missing Collections, Quests, Raid Achievements, Hunters, Slayer, Tradeskills, Heroic AA, Achievement Summary → [[Quests and Achievements]]

---

## Filters & tools

| Control | Where | What it does |
|---------|-------|----------------|
| **Character filter** (chips) | Sidebar | Multi-select filter for gear columns, table rows, and Heroic AA totals. Toggle any combination of characters/personas; **All** clears the filter. Chips sit in a two-column grid and show the character name, class when known, and dump age. Hover a chip for the inventory dump time. Dumps 7 days or older are marked stale. Unselected chips dim only while a filter is active |
| **Search** | Toolbar | Filters the active section (keeps keyboard focus while typing) |
| **Visible slots** | Toolbar (gear tabs) | All / Visible / Non-visible — replaces the old Visibility column in HTML |
| **Character** dropdown | Toolbar (table tabs, Type 7/8 Augs, Type 5 Augs, and Raid BiS) | Filter Missing Spells, Missing Useful Spells, Raid Achievements, Hunters, Slayer, Tradeskills, Missing Collections, Quests, etc. to one character; on **Type 5 Augs** / **Type 7/8 Augs** / **Raid BiS**, filter to one persona |
| **Rune type** | Toolbar (Missing Spells) | All / Minor / Lesser / Median / Greater / Glowing. The same tiers also appear as clickable pills above the table |
| **Not Purchased only** | Missing Spells pills | Show only spells that were never purchased |
| **Current Rank** | Missing Useful Spells pills | Filter to Missing, Rk. I, or Rk. II |
| **Focus** | Toolbar (Team Gear, Gear T-Level) | Show all tiers, slots below current, or one legend bucket. Matches the footer legend click |
| **Expansion** dropdown | Toolbar (table tabs) | Filter **Missing Spells**, **Missing Useful Spells**, and achievement tables by expansion (full name plus year; defaults to the **Gear up to** expansion on first open for achievements); on **Missing Runes** and **Rune Inventory**, filter to one expansion / rune family |
| **Zone** | Toolbar (Quests, Hunters) | Filter Mercenary/Partisan rows or hunter cards to one zone (options follow the current Expansion filter) |
| **Event** | Toolbar (Raid Achievements) | Filter raid cards to one event (e.g. Echo of Hate). Options follow the current Expansion filter |
| **Achievements** | Toolbar (Heroic AA) | All / Completed / Incomplete |
| **Sort** | Toolbar (Team Gear, Gear T-Level, Missing Runes, Missing Ores, Rune Inventory) | Reorder character columns. Gear tabs: roster, most upgrades needed, name, class. Missing Runes / Missing Ores: roster, name, class, most missing. Rune Inventory: roster, name, class, most on hand. Missing Runes uses the Expansion filter when one is selected |
| **Need-count pill** | Missing Runes | Hover a number pill to see the missing spells that add up to that rune count. A bag chip beside it shows how many matching runes that character has |
| **KPI cards** | Spell and rune tabs | Summary counts for the current filters, such as missing spells, runes needed, or runes on hand |
| **Expansion cards** | Missing Runes, Rune Inventory | Collapse or expand one expansion table |
| **Column headers** | Table | Click to sort |
| **Collection** | Missing Collections | Hover the name for a chip with where that collection drops |
| **Missing Item** | Missing Collections | Hover the header for a copy reminder; click an item name to copy it |

Gear-set and tier colors match the Excel theme. Item names, Gear T-Level codes, and Missing Spells / Missing Useful Spells names link to EQ Resource. Hover a Team Gear name, Gear T-Level code, Raid BiS equipped/recommended item, Type 7/8 Current / Upgrade to / Need to farm / Ranked reference aug, or Type 5 equipped / Recommended name for an EQ Resource–style inspect card (icon, flags, stats, augs, effects). Team Gear, Gear T-Level, and equipped Raid BiS cards show socket wells with the equipped aug icon and name. Recommended Raid BiS cards keep empty catalog sockets. Aug cards show **Fits sockets:** instead (for example `7 and 8`). The first HTML generate after updating fetches unique equipped, Raid BiS, Type 7/8, Type 5, and equipped-aug item pages; later runs reuse the item cache. Any EQ Resource item page, including an odd Range item or an old augment, is saved after the first lookup and is not downloaded again until **Help → Clear Cache**. Inspect cards omit Power Source.

Tables are denser than earlier builds. When filters hide every row, the section shows a clearer empty state instead of a blank table. Motion on icons and the title plaque respects reduced-motion settings.

If HTML looks outdated after an app update, regenerate the report.

---

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Quests-and-Achievements">← Quests and Achievements</a>
  &nbsp;|&nbsp;
  <b>Next:</b> <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Quick-Reference">Quick Reference →</a>
</p>
