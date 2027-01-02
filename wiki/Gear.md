<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-title-bar.png" alt="EQ Gear Management" width="100%">
</p>

# Gear

> [!NOTE]
> **In short:** see what everyone is wearing and at what tier, what to buy next with raid coins, which vendor ores you still need, and which unmade drops are sitting in bags.

**On this page:** [Team Gear](#team-gear) · [Gear T-Level](#gear-t-level) · [Unmade Gear](#unmade-gear) · [Raid BiS / Group BiS / F2P BiS](#raid-bis--group-bis--f2p-bis) · [Missing Ores](#missing-ores)

Excel uses a **dark theme** on every sheet. Item names and Gear T-Level codes link to [EQ Resource](https://items.eqresource.com/) when the inventory file includes item IDs. In the **HTML** report, hover a Team Gear name or Gear T-Level code for an EQ Resource–style inspect card that shows currently equipped augs in their sockets; Excel still shows the item name on T-code hover.

Sections below come from **inventory files**.

---

## Team Gear

- After the first generate for a team, the HTML Team Gear view can show a **Changes since YYYY-MM-DD** card with gear swaps and missing-count deltas since the previous report
- One **column per character**, one **row per equipped slot**
- Rows are grouped **visible** gear first, then **non-visible**
- **Colors** show tier bucket — same rules as Gear T-Level; see legend on the sheet (rows 26–30), the **Gear tier colors** panel in the app, or **Help** → gear tier colors
- **Evolver** bucket (purple by default) = Evolver (special augment slot, not the “6” in the Slots column)
- **HTML:** each cell shows the item icon, wrapping name, and a T-code tag. Column headers show dump age, caught-up / equipped counts, how many slots still need an upgrade, and a color bar. **Focus** and **Sort** (roster, most upgrades needed, name, class) sit on the toolbar; click a footer legend tier to dim everything else. Hover an item name for an EQ Resource–style inspect card with currently equipped aug icon and name in each filled socket

---

## Gear T-Level

Same layout as Team Gear, but cells show **what tier is equipped** in each slot. Tier codes link to [EQ Resource](https://items.eqresource.com/) when the inventory includes item IDs. In HTML, the same Focus / Sort / dump-age headers / clickable legend apply, **Search** matches item names or T-codes, and a **Needs** column plus footer totals show who is still below current tier. Hover a code for the inspect card (same as Team Gear, including currently equipped augs); in Excel, hover a cell to see the item name.

| Cell value | Meaning |
|------------|---------|
| *(blank)* | Empty slot |
| `FOF-R2` | Favors of Fortune R2 (Gilded Thorns) |
| `FOF-R1` | Favors of Fortune R1 (Veiled Whispers) |
| `SOR-R2` | Shattering of Ro R2 (Resonant Fracture) |
| `Evolver` | Evolver item (final augment row in the inventory file; includes Favors of Fortune Cloaks of Fortune's Fool) |
| `FOF-G3`, `SOR-R1`, `TOB-R2`, `LS-G2`, etc. | Expansion tier code (`FOF`, `SOR`, `TOB`, `LS`, `NoS` + `G` group or `R` raid + tier number) |
| `???` | Equipped but not recognized after name matching and EQ Resource lookup (e.g. pre-LS expansions) |

See the legend on the Gear T-Level sheet for the full code list. Items whose names are not in the bundled patterns are looked up on EQ Resource; if the page lists an expansion and Raid/Group tier that maps to a known code, that T-code is used instead of `???`.

**Cell colors** (Team Gear and Gear T-Level — same rules). Buckets follow the **Gear up to** expansion as if it were current:

| Default color | When Gear up to is Favors of Fortune | When an older expansion is selected |
|---------------|--------------------------------------|-------------------------------------|
| Green | `FOF-R2` (current raid) | That expansion’s `*-R2` |
| Yellow | `FOF-R1` | That expansion’s `*-R1` (plus `ANI27` for Shattering of Ro) |
| Orange | All previous-expansion tiers (`SOR-*`) | All tiers from the expansion before the selection |
| Red | Lower tier / unknown (`???`) | Lower tier / unknown (`???`) |
| Purple | `Evolver` | `Evolver` |

Example: **Gear up to The Outer Brood** → green `TOB-R2`, yellow `TOB-R1`, orange all `LS-*`, red includes `SOR-*` and `TOB-G*`.

The table above is for **Raid** under **Gear options**. The buckets change with the BiS catalog (examples with Gear up to Favors of Fortune):

| Default color | Group | F2P |
|---------------|-------|-----|
| Green | `FOF-G3` or any `FOF` raid tier | Any `FOF-*` tier (F2P cannot go past it) |
| Yellow | `FOF-G2` | `SOR-G3` |
| Orange | `FOF-G1` | Other `SOR-*` tiers |
| Red | Older gear / unknown (`???`) | Older gear / unknown (`???`) |
| Purple | `Evolver` | `Evolver` |

Defaults are muted so tier code text stays easy to read. Change any bucket in the **Gear tier colors** panel; the new colors persist the next time you open the app and are used in new Excel and HTML reports. Panel labels update when you change **Gear up to** or **Gear options** (Raid / Group / F2P).

The **Secondary** row only appears if someone had a secondary weapon on the gear sheet.

---

## Unmade Gear

Craft materials and T1 containers sitting in **General** bags (FoF / SoR / ToB). Favors of Fortune T1 containers are the **Forlorn … Armor of Veiled Whispers** bags; T2 mats are the **Gilded** tradeskill items. Every recognized unmade raid item is listed so you can see it is still in inventory; Equipped Tier is shown for context and does not hide rows. Two of the same mat in one inventory stay as separate rows. Personas (same character name, different class) share bags, so that character is listed once, without a class, from the first persona’s inventory. Rows follow the same character order as Team Gear. Night of Shadows Apparitional and Laurion’s Song Valiant raid drops are listed too.

**Recommended Container** (after Target Slot) links to the EQ Traders page for the container that raid drop goes in (Night of Shadows through Favors of Fortune). Armor linings use their slot’s armor container. Gear and weapon drops use the container that makes the character’s Raid BiS item for that slot; a weapon drop with only one class-fitting container uses that one. Otherwise the cell is blank. T1 containers are already the container, so their cell stays blank.

---

## Raid BiS / Group BiS / F2P BiS

The setup **Gear options** panel chooses which BiS catalog to use (**Raid** default). Group uses the shared group BiS catalogs; F2P uses those catalogs but skips Prestige (subscription-only) gear, and related aug recommendations also skip Prestige augs. Group and F2P hide raid-coin boxes and omit **Missing Ores**; those vendor tools apply only in Raid mode.

**Raid** comparison for the selected **Gear up to** expansion (everything comes from EQ Resource: that expansion’s `raidvendor`, `raidarmor`, and `raidgear` pages, plus the Favors of Fortune [Cloak of Fortune's Fool](https://items.eqresource.com/itemsearch.php?loregroup=Cloak%20of%20Fortune%27s%20Fool) evolver search): that expansion’s raid T1 and T2 armor and jewelry vs what each character is wearing, scored with the same class/slot weights as Type 7/8 augs. T1 can beat T2. **Only items that character’s class can wear are recommended.** Jewelry with no parsed class list is skipped rather than treated as Class: All. MAG, BST, and NEC keep a pet-focus ear (`Enhanced Minion` or `Summoner` in the name); that ear is ranked by **Enhanced Minion** level only (highest roman numeral wins; other stats are ignored). Other classes are not assigned those ears. **Ears** also compete with the previous Gear-up-to expansion’s catalog when those score higher; those picks note “Previous-expansion ear” and show that expansion’s vendor currency/cost on hover. **Evolvers:** a catalog Evolver for a slot outranks current-expansion T2, even when weighted stats are lower. A worn Evolver stays until a newer same-slot Evolver is available. **Rings:** when a finger wears an Evolver and no catalog Evolver ring exists, the other finger gets the best remaining ring and the Evolver finger is left as-is. MAG/BST/NEC pet-focus ears skip a slot that already wears an Evolver. A pulsing magenta gem next to the equipped item marks an Evolver. Evolver slots are skipped when choosing coin purchases. Primary, Secondary, Ammo, and Power Source are shown on the paperdoll but not scored. Wrist items are not Lore, so both wrist slots can recommend the same bracer. An item already equipped is not suggested as BiS for a different slot.

**Waist belts** are a personal choice. The HTML report’s **Best in slot** column shows a dropdown of the three best-statted raid belts — one each for **Overdrive Punch**, **Treaded Boon of Potential**, and **Crippling Slicer**. The default selection is the highest class-weighted of those three; picking another belt updates that row’s **Stat changes**, the character total, and the paperdoll. A **?** next to the Waist stat changes explains the three-belt choice on hover. Excel shows the class-weighted default and notes that Waist is a personal choice (use the HTML report to compare).

**Raid coins:** each HTML character card has a coin box on the right, labeled with the current expansion’s raid currency (**Duplicitous Mark** for Favors of Fortune, **Forgotten Ruined Coin** for Shattering of Ro). That value is only used for that character. Best in slot rows show a coin after the recommended item (including Evolver slots); hover it for the raid vendor cost — T2 recommendations use the slot’s vendor **ore** (Gilded for Favors of Fortune; Fractured lining/clasp/fastener for Shattering of Ro); T1 jewelry that is sold on the vendor shows that item’s cost. Enter how many coins you have: the report marks the best affordable upgrade with a **Best Purchase** bubble. If you can afford more than one, it picks the combination that gains the most weighted stats for the coins you have, then ranks that set by stats gained per coin: the rows show **1st**, **2nd**, **3rd**, and the coin box lists the same order. Evolver slots are not included in those purchase picks.

**Excel:** a **Raid BiS** sheet with current item, recommended item, tier, vendor cost/item, and stat changes.

**HTML:** an inventory-window paperdoll (green outline = already BiS, gold = upgrade, purple = Evolver kept) plus a table of every scored slot. Equipped and recommended names show T1/T2 badges; stat changes are colored; coin badges show the cost. Character names use a gold nameplate with a class badge. Hover **Raid BiS** for scoring notes. Hover an equipped or recommended item (paperdoll or table) for an EQ Resource–style inspect card (icon, flags, stats, socket wells, effects). Equipped cards show currently equipped augs in their sockets. A **Character** dropdown filters to one persona (`Name ( CLASS )`). Stat changes list HP, the class’s primary HStat, AC for tanks (WAR/PAL/SHD), Mana except for WAR/ROG/MNK/BER, and Spell Damage for casters. Armor icons use the real item name and EQ Resource icon (not a `PAL Chest` stub).

Needs a network connection the first time (seeds catalogs/icons from the shared GitHub cache, then EQ Resource only for true misses; raidloot.com is no longer used for Raid BiS); later runs reuse the `%LOCALAPPDATA%\EQGM\` catalog cache. That cache stores each item’s usable class list (`Class: All` is stored as every class). After updating to **1.35.5** or newer, regenerate once so class lists stay current and cached armor stubs get real names and icons. Item icons are cached at generate time. Included automatically when inventories are loaded (CLI `--no-raid-bis` skips it).

---

## Missing Ores

*(shown in Raid mode when inventories are loaded)*

Character × ore matrix of the Gear-up-to expansion’s **raid vendor ores** (Fractured linings, clasps, fasteners, polishing cloths, etc.) still needed for **Raid BiS** upgrades — same layout idea as Missing Runes. Each upgrade or empty scored slot whose BiS maps to a vendor ore adds 1 to that ore’s count. Paired slots (wrists, ears, fingers) share one ore row and can count up to 2. Already-BiS slots and T1 finished vendor items / Diminished containers are omitted. **Waist:** if a T2 ore belt is already equipped, the belt-buckle ore is omitted (belt effect is a personal choice; the ore is already spent).

**Evolver** slots do not add to the ore count or the **Total**. They show the same pulsing magenta crystal as Raid BiS (Excel uses the purple Evolver fill and the word `Evolver`). Mixed cells can show a count plus the gem when one paired slot is an Evolver and the other still needs the ore.

Bag stock is **not** subtracted — ores and mats already in General bags stay on **Unmade Gear**. A **Total** row sums ore needs only (Evolver slots excluded).

**HTML:** search by ore name; **Sort** reorders character columns (roster, name, class, most missing). Ore names link to EQ Resource.

**Excel:** **Missing Ores** sheet immediately after Raid BiS.

See also: [[Setup Screen]], [[HTML Report]].

---

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Setup-Screen">← Setup Screen</a>
  &nbsp;|&nbsp;
  <b>Next:</b> <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Spells">Spells →</a>
</p>
