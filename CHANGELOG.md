# Changelog

All notable changes to EQ Gear Management (EQGM) are documented here. Version numbers follow [Semantic Versioning](https://semver.org/).


## [Unreleased]

## [1.35.27] - 2027-01-01

### Added

- **HTML Team Gear polish:** item icons, wrapping names, and T-code tags. Column headers show caught-up / equipped counts, how many slots still need an upgrade, a color bar, and dump age. **Focus** and **Sort** (roster, most upgrades needed, name, class) sit on the toolbar. Click a footer legend tier to dim everything else.
- **HTML Gear T-Level polish:** the same Focus, Sort, dump-age headers, and clickable legend. A **Needs** column counts characters below current tier in each slot, with a footer total per character. Search matches item names or T-codes.
- **HTML spell and rune tabs:** Missing Spells, Missing Useful Spells, Missing Runes, and Rune Inventory show KPI strips, clickable filter pills, and collapsible expansion cards. Missing Spells can filter **Not Purchased only**; Useful Spells can filter by current rank. Missing Runes and Rune Inventory keep expansion totals, and Rune Inventory **Sort** includes **Most on hand**.
- **HTML Missing Runes spell tooltips:** hover a need-count pill to see the missing spells that make up that rune count.
- **HTML Raid BiS inspect augs:** equipped Raid BiS items now show currently equipped augs in their sockets, the same as Team Gear.

### Changed

- **HTML Missing Runes bag stock:** the team Total column is gone. Each needed-count pill now shows how many matching runes that character has in bags, since runes are no-drop and cannot be shared.
- **HTML table hover glow:** Gear T-Level, Missing Runes, and Rune Inventory no longer highlight cells or columns on mouseover.
- **HTML dump age stamps:** character chips and Team Gear / Gear T-Level column headers show dump age for every persona (`today`, `2d`, `53d`, …). Ages of 7 days or more stay highlighted as stale.
- **Raid BiS Evolvers:** a catalog Evolver for a slot outranks current-expansion T2. A worn Evolver stays until a newer same-slot Evolver is available. When a finger wears an Evolver and no catalog Evolver ring exists, the other finger gets the best ring and the Evolver finger is left as-is. MAG/BST/NEC pet-focus ears skip a slot that already wears an Evolver.
- **HTML Raid BiS cards:** equipped and recommended names show T1/T2 badges, stat changes are colored, coin badges show the cost, and the legend includes a purple Evolver key.
- **Report speed:** inspect cards, item sockets, and icons read from in-memory caches instead of reloading disk on every lookup.

### Docs

- **README / wiki / product page / User Manual / Discord:** HTML Team Gear, Gear T-Level, spell/rune tab polish, Missing Runes tooltips and bag chips, Raid BiS Evolver rules, and dump-age stamps.

## [1.35.26] - 2027-01-01

### Added

- **Windows pytest CI:** GitHub Actions runs the unit tests on pushes to `main` and `improvements/**`, and on pull requests. Pushing `main` still does not build installers.
- **Cancelable generate:** the GUI **Cancel** button stops a running report. A second Generate click while one is running is rejected.
- **Stale dump warnings:** folder-picker and roster rows show dump age, with amber highlighting after 7 days. HTML character chips include the inventory dump time.
- **HTML progress diff:** after the first generate for a team, Team Gear can show a **Changes since YYYY-MM-DD** card with gear swaps and missing-count deltas. Snapshots live under `%LOCALAPPDATA%\EQGM\report_snapshots\` (capped at 20).
- **Generate timings:** `last_report.log` records target expansion, gear mode, and per-stage timings.

### Changed

- **Settings store:** `settings.json` is written atomically behind a lock and reused from an mtime cache. Excel theme/expansion state is isolated per export thread.
- **Report speed:** HTTPS keep-alive and transient retries, in-memory item-cache reuse, parallel item/aug/icon hydration, concurrent local report builders, and concurrent Excel+HTML writers in Both mode.
- **Group / F2P BiS:** Raid vendor coins and Missing Ores stay Raid-only. Group and F2P reports show guidance instead of raid-coin controls.
- **Frontend modules:** the HTML report is assembled from `data/report/` partials; the setup GUI loads split `setup_*.js` files. The exported HTML remains a single self-contained file.

### Docs

- **README / wiki / product page / User Manual / Discord:** Cancel during generate, stale dump age warnings, HTML Changes card, and Group / F2P as supported BiS catalogs.

## [1.35.25] - 2026-12-28

### Added

- **Type 7/8 and Type 5 HTML inspect cards:** hover Current, Upgrade to, Need to farm, and Ranked reference aug names on Type 7/8, and equipped or Recommended names on Type 5, for the same EQ Resource–style inspect card as Team Gear. Unique aug IDs hydrate into the existing item cache; names without a card stay EQ Resource links. Aug cards show **Fits sockets:** (for example `7 and 8`) instead of gear socket wells.
- **Equipped augs on gear inspect cards:** HTML Team Gear and Gear T-Level inspect cards show the equipped aug icon and name in the matching socket. Empty sockets keep the type label. Change advice stays in the Augs sections.

### Changed

- **R1 vendor lists:** packaged LS / NoS / SoR / ToB vendor JSON drops non-gear rows (currency, crates, emblems, and similar) and stores `Commander's Mask` without a double space so Gear T-Level name matches stay accurate.

### Docs

- **README / wiki / product page / User Manual / Discord:** HTML Team Gear and Gear T-Level inspect cards show currently equipped augs; Type 7/8 and Type 5 inspect cards documented.

## [1.35.24] - 2026-12-23

### Added

- **Unmade Gear: Recommended Container** (Excel + HTML): a new column after Target Slot links to the EQ Traders page for the container each raid drop goes in (Night of Shadows through Favors of Fortune). Armor linings use their slot's armor container. Gear and weapon drops use the container that makes the character's Raid BiS item for that slot; a weapon drop with only one class-fitting container uses that one. Otherwise the cell is blank. T1 containers (Veiled Whispers, Bound, Diminished Shattered) are already the container and stay blank. Unmade Gear now also lists NoS Apparitional and LS Valiant raid drops. The drop-to-container map is `data/unmade_containers.json`, built from EQ Traders' No Skill pages by `scripts/build_unmade_containers.py`.

### Changed

- **Windows MSI installer & auto-update transition:** GitHub Releases now ship **`EQGM-install-x.y.z.msi`** (WiX v6) alongside the legacy `EQGM-install-x.y.z.exe` installer. **Help → Check for Updates** and the startup update check prefer the `.msi` asset and fall back to `.exe` when needed. Installing the `.msi` over an older Inno Setup copy silently removes the legacy uninstaller entry so only one **EQ Gear Management** entry remains in Windows Installed Apps while keeping `%LOCALAPPDATA%\EQGM\` settings and caches intact.
- **Gear tier colors follow Gear options:** the five bucket colors (and your saved custom colors) stay the same, but which tiers land in each bucket now depends on the BiS catalog. Raid is unchanged. **Group:** green = current group G3 or raid tiers, yellow = G2, orange = G1. **F2P:** green = any current-expansion tier (F2P cannot go past it), yellow = previous expansion G3, orange = other previous-expansion tiers. The setup panel relabels as soon as you change the dropdown; Excel and HTML Team Gear / Gear T-Level colors and legends match.
- **Simpler red label:** "{N} group, older/newer, ???, other" is now "Lower tier / unknown (???)" in Raid and "Older gear / unknown (???)" in Group and F2P.

### Docs

- **README / wiki / product page / User Manual / Discord:** download instructions point to `EQGM-install-x.y.z.msi`; Unmade Gear Recommended Container and Gear options–aware tier colors documented.

## [1.35.23] - 2026-12-14

### Added

- **Gear options (Raid / Group / F2P):** setup panel under Expansion selects which BiS catalog to use. Raid is default; Group and F2P are experimental and a work in progress. Group uses `group_bis_catalog*`; F2P uses the group catalog but excludes Prestige (subscription-only) items, and Type 5 / 7/8 / 18/19 recommendations also skip Prestige augs. F2P Missing Spells / Useful Spells list Rank 1 only (never-purchased bare names) and omit the Missing Runes sheet. Choice is saved in settings.

### Changed

- **Prebuilt catalog cache:** desktop Generate Report seeds from the EQGM-Web GitHub Release zip (`cache-latest` / `eqgm-cache.zip`, SHA-256 verified) instead of the whole-repo zipball / Contents tree check. Group BiS catalogs are allowlisted for seed/merge/Clear Cache.
- **Item inspect cache:** accept compact `raid_bis_item_cache` `statBlocks` as `[label, value]` pair lists (and still read legacy `{labels, values}`); `ITEM_CACHE_VERSION` aligned to 10.
- **Scrapes:** removed in-repo scrape / cache-warm tooling (`scrape_all_raid_expansions`, `build_vendor_json`, FoF aug scrape, spell scrape scripts, `cache_warm.py`). **EQ Item Scraper** publishes AppData catalogs to EQGM-Web; EQGM only seeds and consumes them. Packaged vendor/spell JSON is copied from Item Scraper’s `eqgm/.../data/` when those files change.
- **FoF vendor names:** packaged `fof_r1_vendor_items.json` stores real apostrophes (not `&#039;`) so Gear T-Level exact-name matches work.

### Docs

- **User Manual / wiki / product page / Discord:** Gear options (Raid / Group / F2P); Group and F2P marked experimental / work in progress; F2P spell and Prestige notes.

## [1.35.22] - 2026-12-12

### Changed

- **HTML report title bar:** cinematic EQGM banner plaque (fixed 78px height); banner links to the GitHub repo.
- **HTML sidebar:** version and character count on one row under **Team Inventory Report**; hover the title for `Generated YYYY-MM-DD`. Toggle button hides/shows the left pane with a short slide/fade (remembered in the browser; respects reduced-motion).
- **Raid BiS ears:** ear recommendations also compete with the previous Gear-up-to expansion’s catalog when those score higher. Previous-expansion picks note that fact and show that expansion’s vendor currency/cost on hover.
- **Raid BiS rings:** when one finger wears an Evolver, the free finger gets the best ring and the Evolver finger gets the second-best (replace-evolver reference only).

### Docs

- **User Manual / wiki / product page / Discord:** HTML title banner and collapsible sidebar meta; Raid BiS previous-expansion ears and Evolver finger fill order.

## [1.35.21] - 2026-12-11

### Added

- **Raid BiS HTML:** hover item inspect cards on equipped and recommended gear (same cards as Team Gear), including recommended BiS pieces that are not yet equipped.

### Changed

- **HTML report polish:** denser tables; clearer empty states when filters hide everything; smoother icons, title plaque, and motion (respects reduced-motion).
- **HTML sidebar:** app version under Team Inventory Report.
- **Dev scrape (`scrape_all_raid_expansions`):** refreshes packaged `fof_r1_vendor_items.json` (with the same FoF skip rules as `build_vendor_json.py`) and FoF Type 5 / Type 7 AppData catalogs alongside the other expansions.

### Docs

- **User Manual / wiki / product page / Discord:** Raid BiS inspect-card hover, sidebar version under Team Inventory Report, and clearer HTML empty-state notes.

## [1.35.20] - 2026-12-09

### Added

- **Help → User Manual…:** opens the online user manual (`https://neclub.github.io/EQ-Gear-Management/manual.html`) in the default browser. About also has a **User Manual** button.

### Changed

- **Type 7 (Favors of Fortune):** when Gear up to is Favors of Fortune, the full FoF Type 7 list is merged into the Type 7/8 catalog (not a single “best” pin). Recommendations can use every lore-safe FoF aug — one per Lore Equipped Group, plus each plain Lore piece once — and fill remaining holes from the older Type 7/8 catalog. Slot restrictions still apply.
- **Type 7/8 Range proc:** when **Velium Infused Gem of Striking** (including Complimentary) is equipped in Range, that slot is left alone (BiS) with the note “Remove if you want a suggested aug for this slot,” so casters can keep the only Range proc stick. Other holes still get normal suggestions.
- **FoF Type 5 / Type 7 catalogs:** report generation prefers AppData snapshots (`fof_type5_catalog.json`, `fof_type7_catalog.json`, seeded from EQGM-Web `cache/`) instead of hitting the EQ Resource saved searches at runtime. Refresh with `scripts/scrape_fof_aug_catalogs.py`. Cache warm includes those FoF Type 7 item ids with other aug pages.

### Fixed

- **Type 7/8 EQ Resource miss:** equipped Type 7/8 weapon/focus augs that have no AC/HP/heroics on EQ Resource (for example Complimentary Velium Infused Gem of Striking) now parse from the item page, so Range no longer shows “Current aug not in raidloot catalog (EQ Resource miss)” for that miss alone.

### Docs

- **User Manual:** full web guide at `docs/manual.html` (GitHub Pages: [manual](https://neclub.github.io/EQ-Gear-Management/manual.html)); **Help → User Manual…** and About open it. Word copy at `docs/EQGM-User-Manual.docx`. Product page, README, wiki, and Discord instructions link to it.
- Wiki **Augs**, site help (`docs/index.html`), and Discord instructions updated for multi-FoF Type 7 recommendations and the Range striking-gem keep note.

## [1.35.19] - 2026-12-01

### Added

- **Themes:** the setup window and HTML reports each have ten looks — Default, Classic EQ, Velious, Luclin, Planes, Leather, Stone, Emerald, Crimson, and Brass. **Theme** (top right, next to Help) restyles the window; that choice is saved and restored on the next launch. Gear tier colors are separate and stay the same in every theme. In an HTML report, the sidebar **Theme** menu changes the open file immediately, and the browser remembers that choice for later reports.
- **Gear up to:** a setup-screen dropdown replaces the Export options Include chips. Choices are the expansions that have Raid BiS catalogs, newest first, from **Favors of Fortune** back through **Rain of Fear**. Veil of Alaris, House of Thule, and The Serpent’s Spine are omitted. The selection is treated as current. Spells, runes, rune inventory, collections, quests, raid achievements, hunters, Heroic AA, the achievement summary, Unmade Gear, Type 7/8 recommendations, and Type 18/19 suggestions keep that expansion and older content only. Team Gear, Gear T-Level, and Type 5 still show what is equipped; a Type 5 aug newer than the selection has a blank Expansion label. The default is Favors of Fortune, and the last choice is restored on the next launch. Spells and Achievements turn on when those files are loaded. Type 5, Type 7/8, Type 18/19, and Raid BiS run whenever inventories are loaded. CLI: `--expansion` (alias `--target-expansion`). The HTML Expansion filter opens on the Gear up to expansion.
- **Gear colors follow Gear up to:** Team Gear and Gear T-Level keep the same green / yellow / orange / red / purple buckets, remapped so the selected expansion is current. Green is that expansion’s R2. Yellow is its R1 (plus `ANI27` when the selection is Shattering of Ro). Orange is every tier from the expansion just before it. Red is that expansion’s group tiers, older or newer codes, `???`, and anything else. Purple stays Evolver. The Gear tier colors panel and **Help → Gear tier colors** use that expansion’s prefixes (Night of Shadows shows ToL as the previous expansion; Terror of Luclin shows CoV).
- **Favors of Fortune gear:** new default expansion. Tier codes are `FOF-R2` Gilded Thorns, `FOF-R1` Veiled Whispers (vendor names such as Band of Fortune and Shoulders of Fortune map here too), `FOF-G3` Mirrored Coins, `FOF-G2` Unraveling Mind, and `FOF-G1` Sworn Devotion. Unmade Gear lists the Forlorn armor bags of Veiled Whispers (T1 containers) and Gilded tradeskill mats (T2). Group Sworn Devotion bags are not tracked. Cloaks of Fortune's Fool stay on the Evolver rule.
- **Favors of Fortune spells and runes:** 56 spells at levels 126–130, across all 16 classes, sit in the Missing Spells catalog beside Shattering of Ro in that level band. Missing Runes adds the **Artful Strategem** family (Minor, Lesser, Median, Greater, Glowing). Rune Inventory includes that family when Gear up to is Favors of Fortune; an older selection omits it with the other newer rune families.
- **Favors of Fortune achievements:** achievement sections for Favors of Fortune are included when Gear up to is FoF. Heroic AA adds eight ranks: Hero and Savior of Plane of Love (Queen of Thorns), Plane of Greed (Hostile Acquisition, also matched as The Doorman), Plane of Luck (Test of Fate, also matched as Xev Tests Fate), and Averness, Plane of Guile (Affirmation of Zek). Type 5 shows **Vanq FoF** for Lucky Deck, matched by name until EQ Resource publishes an item id, and the label links to the achievement.
- **Type 5 recommendations:** Type 5 Augs gains a **Recommended** column. It picks the best aug from the Favors of Fortune Type 5 list for the character’s focus stat (HDex for melee, HInt for INT casters, HWis for priests). A Lore or Lore Equipped aug is recommended for one hole, and the best non-Lore aug fills the rest. If the best aug is not Lore, it is recommended for every hole. Vanquisher holes are left blank.
- **Type 7 (Favors of Fortune):** when Gear up to is Favors of Fortune, the best aug from the FoF Type 7 list is placed first in its best legal slot. Those augs are Lore or Lore Equipped, and many share a Lore Equipped Group, so that first pick blocks the aug and every other aug in the group. The remaining holes are filled from the older Type 7/8 catalog, skipping FoF rows and anything the group blocks. Slot restrictions still apply.

### Changed

- **Raid BiS:** one tab uses the Gear up to expansion’s catalog (EQ Resource `raidvendor`, `raidarmor`, and `raidgear` for that expansion, plus the Cloak of Fortune's Fool evolver search when the selection is FoF). The raidloot.com fallback was removed, and parsing supports the newer EQ Resource page layout. FoF raid currency is the **Duplicitous Mark**; T2 purchase cost uses that slot’s Gilded ore. Vendor ore names for Laurion’s Song, Night of Shadows, The Outer Brood, and Shattering of Ro are bundled as well, so an older Gear up to choice can still show vendor cost and Missing Ores.
- **Setup screen:** the Include chips for spells, achievements, Type 5, Type 7/8, Type 18/19, and Raid BiS are gone. Anniversary augs and Advanced weights still appear under Gear tier colors when inventories are loaded and Gear up to is Laurion’s Song or later. For Night of Shadows and older, those controls stay hidden and Anniversary augs stay off.

## [1.35.18] - 2026-10-10

### Changed

- **Missing Useful Spells:** the rank column is **Current Rank**, the rank already owned. The MissingSpells file lists the next rank to buy: a name with no rank is **Missing**, **Rk. II** means rank 1 is owned, and **Rk. III** means rank 2 is owned. The listed spell follows the log when the curated name is off by a typo, punctuation, or line numeral.

### Fixed

- **Heroic AA:** the left-panel character filter shows that character's Fortitude, Resolution, Vitality, and achievement totals, the same as the Character dropdown on the tab.

## [1.35.17] - 2026-10-09

### Added

- **Missing Collections:** hover a collection name in HTML for a chip with where it drops (dropped or groundspawn).

## [1.35.16] - 2026-10-04

### Added

- **EQ Resource item pages:** the first lookup of an item id (odd Range gear, old augments, inspect cards, and other item pages) is saved under `%LOCALAPPDATA%\EQGM\item_pages\`. Later Generate Report runs reuse that file instead of downloading it again. **Help → Clear Cache** deletes these pages.

### Changed

- **Raid BiS:** when coins cover more than one vendor upgrade, those rows show **1st**, **2nd**, **3rd** (best stats per coin first) and the coin box lists that buy order. A single affordable upgrade still says **Best Purchase**.
- **Unmade Gear:** personas that share a character name are listed once, without a class, from one inventory. Duplicate mats in that inventory, such as two bracers, are still shown.

## [1.35.15] - 2026-09-20

### Added

- **Help → View last report log…:** opens `%LOCALAPPDATA%\EQGM\last_report.log` in the default text editor (written after each Generate Report).
- **Prebuilt catalog cache:** Generate Report seeds `%LOCALAPPDATA%\EQGM\` from the shared [EQGM-Web `cache/`](https://github.com/Neclub/EQGM-Web/tree/main/cache) on GitHub (catalogs and item icons) so first runs and post-Clear-Cache runs skip most EQ Resource / raidloot fetches. Existing local entries are kept when newer; true misses still fetch live.

### Changed

- **Type 7/8 Augs:** Shield Only Secondary augs from raidloot (`Aug_Shield`) use `%LOCALAPPDATA%\EQGM\raidloot_cache.json` on later generates instead of fetching every run. **Help → Clear Cache** still rebuilds them.
- **Generate Report log:** `%LOCALAPPDATA%\EQGM\last_report.log` now lists what came from disk cache vs EQ Resource/raidloot (counts and live URLs) and records fetch problems from the last run, in addition to status, files, options, warnings, and errors.
- **Help → Clear Cache:** next Generate Report re-seeds from the GitHub prebuilt cache when possible, then only fetches true misses.

### Fixed

- **Missing Ores:** Waist no longer counts the belt-buckle ore when the character already wears a T2 ore belt (any of the three effect belts). Raid BiS still shows other belts as a personal-choice upgrade; the ore itself is already spent.
- **Character column order:** saved roster order still applies when chest-class resolve adds a class suffix to a persona key (e.g. `Stablub_bristle` → `Stablub_bristle_ROG`).

## [1.35.14] - 2026-09-18

### Added

- **Tradeskills** (Excel + HTML, Quests & Achievements): one card/row per character with skill levels inferred from completed `Skill (N)` achievements. Core skills always listed (Baking, Blacksmithing, Brewing, Fishing, Fletching, Jewelcrafting, Pottery, Tailoring, Research); Alchemy / Tinkering / Poisonmaking appear only when that skill is in the dump. Levels are the highest completed milestone (not live skill). HTML cards show an **Achievements** chip next to the anvil; hover it for a reminder that the numbers are from achievements, not live skill.

## [1.35.13] - 2026-09-17

### Added

- **Slayer** (Excel + HTML, Quests & Achievements): Megadeath checklist from **Slayer: General** (A Force of Nature, Highly Decorated, Progressive). Completed Megadeath still appears so finished characters stay visible. HTML uses the same card layout as Raid Achievements with a **Character** filter (no expansion/event filters).
- **Hunters** (Excel + HTML, Quests & Achievements): incomplete zone hunter kill lists from each expansion’s **Hunter** / **Hunts** section. Fully complete zones are omitted; partial zones keep Done and Missing NPCs. HTML uses the same card layout as Raid Achievements with **Character**, **Expansion**, and **Zone** filters. Rank metas (Novice/Adept/Veteran/…) and region grouping parents are skipped.

## [1.35.12] - 2026-09-16

### Added

- **Missing Ores** (Excel + HTML, Gear section): character × ore matrix of raid-vendor ores still needed from **Raid BiS** upgrades (same idea as Missing Runes). Evolver slots show the purple crystal and are excluded from counts and Total. Appears when the Raid BiS chip is on. Bag stock is not subtracted (see Unmade Gear).

### Changed

- HTML sidebar: each open starts with **Gear** expanded on **Team Gear**; Spells, Augs, and Quests & Achievements start collapsed (previous group open/closed state is no longer restored).

## [1.35.11] - 2026-09-14

### Added

- **Windows installer:** GitHub Releases ship **`EQGM-install-x.y.z.exe`** (Nuitka standalone + Inno Setup). Default install is `C:\Program Files\EQ Gear Management\` with a Start Menu shortcut and an optional Desktop icon. Settings and caches stay under `%LOCALAPPDATA%\EQGM\`.
- **In-app updates:** **Help → Check for Updates** (and the startup check) can install a newer release. Choosing **Yes** downloads the installer to `%LOCALAPPDATA%\EQGM\updates\`, launches it, and closes EQGM so the upgrade can replace Program Files in place. Windows may ask for administrator permission.

### Changed

- GitHub Releases are published from a local `publish_release.bat` build. Pushing `main` no longer builds the Windows package on Actions.

### Removed

- Portable single-file **`EQGM-x.y.z.exe`** as the release download; use the installer instead.
- Unused in-app HTML report viewer leftovers (reports already open in the browser), duplicate root `assets/eq-icon.png`, and unused helper functions.
- **HowToUse.md** as a second full user guide. It now points at the [GitHub wiki](https://github.com/Neclub/EQ-Gear-Management/wiki).

## [1.35.10] - 2026-09-13

### Changed

- GitHub release builds use Python 3.14.

## [1.35.7] - 2026-09-13

### Added

- **Help → About:** Website button opens the GitHub Pages product site.
- **HTML Team Gear / Gear T-Level:** hover an item name or T-code to show an EQ Resource–style inspect card (icon, flags, stats, augs, effects). Cards are stored once per unique item in the report.
- **Generate Report log:** `%LOCALAPPDATA%\EQGM\last_report.log` is overwritten with the latest run (status, files, options, warnings, and errors). Clear Cache does not delete it.

### Fixed

- **Type 7/8 Augs:** EQ Resource catalog search used ``augslot`` together with ``augtype`` (7 then 8), which returns no rows. Fits Aug Slot is ``augtype`` only; the raidloot fallback warning no longer fires on a working parse.

### Changed

- Inspect cards omit the Power Source slot (Raid BiS paperdoll still shows it).
- **Generate Report:** export failures open a dialog that stays until you click OK (successful runs still use the brief toast).

## [1.35.6] - 2026-09-09

### Added

- **Help → Clear Cache:** confirmation dialog explains that catalog, item, and icon caches under `%LOCALAPPDATA%\EQGM\` are deleted; settings and weight overrides stay. The next Generate Report rebuilds the cache (needs network).

### Changed

- **Help / About:** removed the Website menu item and About Website button (product docs stay in the app wiki).
- **Raid BiS pet ears:** MAG, BST, and NEC pin the ear with the highest **Enhanced Minion** roman-numeral level (stats are ignored for that slot). Vendor purchase scoring for that ear uses the EM level gain.
- **Docs:** Type 18/19 Augs are no longer labeled work in progress in How-to, wiki, README, and the product page.

## [1.35.5] - 2026-09-04

### Fixed

- **Raid BiS paperdoll:** armor rows cached as class/slot stubs (`PAL Chest`) are hydrated for real names, stats, and icons instead of being skipped because they already had a class list. Incomplete stubs are not written into the item cache.
- **Generate progress:** the status line names the current step and source (`Fetching from EQ Resource…`, `Fetching from raidloot.com…`, `Using cached …`, item details, icons) instead of a generic catalog message while those steps run.
- **Downloads:** catalog, item, and icon fetches only follow HTTPS to EQ Resource and raidloot; item icons must be PNG. Opening a saved report only accepts `.html` / `.htm` files.

### Changed

- Type 7/8 catalog progress no longer says “raidloot” when the live source is EQ Resource.
- **Windows exe:** the PyInstaller build embeds an `asInvoker` manifest, skips UPX, and puts the GitHub project URL in the file properties. GitHub Releases can Authenticode-sign when `IP_SIGN_PFX_B64` is set.

## [1.35.4] - 2026-09-03

### Fixed

- **Raid BiS class restrictions:** items are only recommended for classes that can wear them. Jewelry with an unknown class list is no longer treated as Class: All (that previously assigned pet-focus ears and other restricted jewelry to the wrong classes, including Enchanters). Pet-focus ears stay MAG, BST, and NEC only. Catalog and item caches store each item’s usable class list (`Class: All` is stored as every class). Regenerate reports after updating.

## [1.35.3] - 2026-08-29

### Added

- **Wiki:** Getting Started, Setup Screen, report-type pages, and Troubleshooting.

### Changed

- **Setup GUI:** dark-fantasy theme with gold titles, cyan and lavender section labels, and glowing recessed panels. Header tagline removed. Default window size is 982×765.
- **Docs:** How-to links on the README and product page now go to the [GitHub wiki](https://github.com/Neclub/EQ-Gear-Management/wiki).

## [1.35.2] - 2026-08-27

### Added

- **Heroic AA EQ Resource links:** Achievement names in the Heroic AA HTML tab and Excel sheet link to their EQ Resource achievement page when the catalog has an id.

## [1.35.1] - 2026-08-27

### Changed

- **Heroic AA:** F / R / V chips and Excel Fortitude / Resolution / Vitality cells only show ranks that achievement awards (for example Hero of Arcstone, Shattered Isles: Colossus has no Resolution). Lit chips mean Completed; muted chips mean still Incomplete; omitted / blank means not awarded.

## [1.35.0] - 2026-08-27

### Added

- **Heroic AA tab:** Quests & Achievements now includes **Heroic AA** (HTML and Excel), matching the Fanra wiki list to `/outputfile achievements` dumps. Totals show Hero's Fortitude, Resolution, and Vitality ranks, with All / Completed / Incomplete and character filters. Hover **F** / **R** / **V** chips for Fortitude, Resolution, and Vitality.
- **Type 5 Augs — Vanquisher labels:** Expansion-wide Vanquisher reward augs (Master's Curio, Divine Medallion, Mythic Charm, Defiant Claw, Arcane Tome) show short Expansion labels (`Vanq ToL`, `Vanq NoS`, `Vanq LS`, `Vanq ToB`, `Vanq SoR`) linked to the achievement page in HTML and Excel.

## [1.34.11] - 2026-08-26

### Added

- **Custom gear tier colors:** New **Gear tier colors** panel (between Export options and Output folder) lets you click each bucket swatch and pick a color. Choices persist in AppData for the next launch and apply to Excel and HTML reports; **Reset to default** restores the built-in palette. Help → Gear tier colors shows your current palette.

### Changed

- **Docs:** EQ Folder instructions now point at the EverQuest install root, not the Logs subfolder. How-to docs cover custom tier colors and that they persist across launches.

## [1.34.10] - 2026-08-26

### Changed

- **Faster Generate Report:** Type 7/8 and Raid BiS catalogs reuse the disk cache instead of re-querying EQ Resource on every run. Failed gear T-level lookups are remembered so unknown items are not fetched again. Remaining live item lookups run in parallel.

## [1.34.9] - 2026-08-26

### Changed

- **DRU weights:** Type 7/8 and Raid BiS scoring now weights Spell Damage 9 and HWis 1 (was HWis 10).

## [1.34.8] - 2026-08-26

### Changed

- **HTML Character filter:** chips always show class when known (not only for shared-name personas) and sit in a two-column grid so names and class labels line up.

## [1.34.7] - 2026-08-25

### Changed

- **App icon:** Windows executable, GUI header badge, HTML report logo/favicon, and the product page now use the circular EQGM emblem.

## [1.34.6] - 2026-08-25

### Added

- **HTML report:** sidebar tabs collapse into **Gear**, **Spells**, **Augs**, and **Quests & Achievements** groups (collapsed by default). Click a group heading to hide or show its tabs; open/closed state is remembered in the browser.

## [1.34.5] - 2026-08-25

### Added

- **Missing Spells / Missing Useful Spells:** Spell names link to EQ Resource in Excel and HTML (direct spell page when the bundled catalog has an id; otherwise a name search).

### Changed

- **Expansion labels:** Short codes such as SOR, ToB, and LS (and labels that already include a year) now display as full expansion names with release year, so Missing Useful Spells matches Missing Spells.

## [1.34.4] - 2026-08-23

### Added

- **HTML report:** title graphic subtitle includes the EQGM version after the generated date (e.g. `9 characters · generated 2026-08-24 · EQGM v1.34.4`).
- **Gear T-Level:** tier-code cells link to EQ Resource; hover shows the equipped item name (Excel and HTML).

## [1.34.3] - 2026-08-23

### Fixed

- **Missing Spells:** EQGM now recognizes missing spells that were never purchased. Rank 1 appears in `/outputfile missingspells` by name only (EverQuest does not write `Rk. I`); those spells are listed as missing Rk. III with a **Not Purchased** chip. Spell-line roman numerals such as Yaulp XIX are not ranks.

## [1.34.2] - 2026-08-23

### Changed

- **Type 18/19 Augs:** For an **Alternative**, if it is owned and equipped, show Owned plus a gear-slot chip next to the name; otherwise show the craft (anvil) copy icon.
- **Type 18/19 Augs:** Catalog builds reuse the disk search cache under `%LOCALAPPDATA%\EQGM\` instead of re-querying EQ Resource on every run (Type 19 alone was dozens of sequential POSTs). Cold/refresh fetches run Type 19 name searches and item-meta downloads in parallel.

## [1.34.1] - 2026-08-23

### Added

- **Type 18/19 Augs:** When a suggested aug is owned and equipped in a gear slot, the **Owned** chip is followed by a location chip (HTML) or slot name in parentheses (Excel), e.g. Chest or Fingers-1.

## [1.34.0] - 2026-08-23

### Changed

- **Type 18/19 Augs:** Renamed the unused Fortification section to **Filler** (Enhancement augs, greatest→least). The top two unused Fortification augs now append to **Optional**.
- **Type 18/19 Augs:** Selenelion augs are no longer treated as anniversary. They are jeweler crafts from Focus recipes ([Acolyte](https://www.eqtraders.com/search/reverse_recipe_search.php?item=71853&menustr=010000000000) / [Devotee](https://www.eqtraders.com/search/reverse_recipe_search.php?item=71872&menustr=010000000000)); anniversary markers are Jubilation and Enduring Harmony only.
- **Type 18/19 Augs:** Non-anniversary augs show a craft (anvil) icon in HTML; click copies the item name to the clipboard. The icon is a filled side-profile anvil with a glowing purple style.
- **Type 18/19 Augs:** Suggestion card titles include a hover tip: suggestions are advisory, and the anvil icon copies names for EQ Traders / Sharecraft recipes.
- **Type 18/19 Augs:** When an **Alternative** is owned by the selected character, an Owned chip is shown next to it instead of the craft copy icon.

## [1.33.1] - 2026-08-23

### Changed

- **Type 18/19 Augs:** Dropped the Anniversary column from Suggestions (HTML) and Excel sheets; anniversary augs are marked on the item name (HTML chip / Excel highlight).
- **Excel:** All workbook tabs use the same dark-mode styling (headers, body text, links, sheet chrome). Type 7/8, Type 5, Type 18/19, and Raid BiS sheets share the muted status palette with Team Gear.

## [1.33.0] - 2026-08-23

### Added

- **Type 18/19 Augs** *(work in progress)*: Excel and HTML tab with per-class suggestions from the [Zarax cheat sheet](https://docs.google.com/spreadsheets/d/1kwLn79RtRPGlUNssOPp8weE5RlQHXizX3c7Y1d9iuBw/edit?gid=1352580018), matched to the EQ Resource catalog. Expect further changes to suggestions, Owned logic, and layout. Anniversary picks are marked and always get a non-anniversary **Alternative**. HTML **Suggestions** uses the toolbar **Character** select (class and **Owned** come from that character); **Full catalog** remains available. Excel: **Type 18-19 Augs** (per character) + **Type 18-19 Catalog**. Dual-slot ``18, 19`` → **18/19**; ``19`` only → **19**. Toggle with the **Type 18/19 Augs** Include chip (on by default) or CLI `--type18` / `--no-type18`. Catalog is cached under `%LOCALAPPDATA%\EQGM\`.

### Changed

- **Docs:** HowToUse troubleshooting notes that the PyInstaller “Failed to remove temporary directory …\_MEI…” warning is harmless and unrelated to EQ Folder / Logs selection.
- **Type 18/19 Augs:** Defense-family picks move from Primary to Optional. Unused Fortification augs are listed under Optional (greatest→least). Caster classes show Mana / Spell Damage instead of AC / HP. Excel columns auto-size to content.

### Fixed

- **Type 18/19 Augs:** Type 19 catalog search used EQ Resource ``augslot`` together with ``augtype=19``, which returns no rows. Fits Aug Slot is ``augtype`` only; raid-only augs such as [Devotee's Defense of the Harbinger](https://items.eqresource.com/items.php?id=169790) are included again.
- **Type 18/19 Augs:** Anniversary augs (Selenelion / Jubilation / Enduring Harmony) are always pulled via focused name searches. EQ Resource member search caps at 50 rows and ignores POST ``page``, so broad Type 19 queries alone missed some. Back cloaks from the Enduring Harmony name list (Mantle / Cloak / Cape of Enduring Harmony) are ignored.
- **Type 18/19 Augs:** Spell Damage is read from EQ Resource item pages (label/value in adjacent table cells). Stale item-meta cache entries are refreshed so caster suggestions no longer show 0.
- **Type 18/19 Augs:** Wizard primary suggestions match Magician. HTML suggestions view no longer shows the intro blurb or Type 18/19 EQ Resource links.
- **Type 18/19 Augs:** Suggestions **Note** column replaced with **Owned** (chip when the selected character has the suggested aug in inventory). Status notes such as “Unused Fortification (catalog)” are removed.

## [1.32.0] - 2026-08-22

### Added

- **GUI:** drag names in **Team characters** to set column order in Excel and HTML. Names stay in place while you drag; a dashed empty slot opens between them to show the drop target. Up/Down still work.

### Removed

- **GUI:** **Slots** dropdown (`all` / `visible` / `non_visible`). Reports always include all gear slots.

### Changed

- **Docs:** Discord paste files live under [docs/Instructions](docs/Instructions) (`Discord_Instructions.txt`, `DiscordAdvertisement.txt`).

## [1.31.4] - 2026-08-22

### Fixed

- **GUI:** choosing an **Output folder** no longer crashes (`TypeError` from the folder dialog returning a tuple). Browse picks a folder only; the file is always named `{Server}_Team Inventory.xlsx` (or `{Character}_…` for a single character) in that folder.

## [1.31.3] - 2026-08-22

### Changed

- **Raid BiS:** HTML still shows vendor coin cost on the suggested item when the slot has an Evolver; those slots remain excluded from coin purchase picks.

## [1.31.2] - 2026-08-21

### Added

- **Type 7/8 Augs:** HTML **Slot recommendations** has a **?** note: these are suggestions, and some classes already sit at a stat cap.
- **Type 7/8 Augs:** **Need** and **Have** Focus of Fortitude chips (and Ensanguined ore) in **Slot recommendations** and **Need to farm** link to EQ Resource. Missing Focus now shows **Need** on Slot recommendations as well as Need to farm.

## [1.31.1] - 2026-08-21

### Added

- **Website:** a [Changelog](https://neclub.github.io/EQ-Gear-Management/changelog.html) page lists recent releases by date (last five days, or last five releases if that is more).

### Changed

- **Type 5 Augs:** HTML report uses one card per character with the same gold nameplate and class badge as Raid BiS (Character filter and sortable columns unchanged).

## [1.31.0] - 2026-08-21

### Added

- **Raid BiS:** Waist is a personal choice. HTML **Best in slot** offers a dropdown of the three best-statted belts (Overdrive Punch, Treaded Boon of Potential, and Crippling Slicer). A **?** in **Stat changes** shows that note on hover. Changing the selection updates that row’s stat changes, the character total, and the paperdoll using the same class display rules. Item pages that list both a click effect and a worn effect/focus are fully parsed so each line gets its own belt.
- **Raid BiS:** HTML character cards have a current-expansion raid coin box (Shattering of Ro: **Forgotten Ruined Coin**) on the right. A coin icon after each Best in slot name shows vendor cost on hover (T2 ore/lining, or the finished T1 vendor item). Entering coins marks the best affordable purchase(s) with a **Best Purchase** bubble; leftover coins can fund a second upgrade when that combination scores higher. Equipped Evolvers still show a Best in slot pick but are skipped for coin purchases; a pulsing magenta gem marks them with an **Evolver** hover balloon. Hover **Raid BiS** for scoring notes as line items. Character names use a gold nameplate with a class badge.
- **Missing Collections:** hover **Missing Item** in HTML for a tooltip that clicking the link copies the name to the clipboard. Zone is filled from a `(Zone)` suffix on the collection name, or from a `{Zone} Scavenger` grouping when the title has no zone.

## [1.30.4] - 2026-08-20

### Added

- **Advanced weights:** HP and Mana can be scored (0–10) along with AC and the focus stats.

### Changed

- **Advanced weights** hint: “Edit class default scoring weights for this file. 0-10”.

## [1.30.3] - 2026-08-20

### Fixed

- **Type 7/8 Augs:** when a priority slot claims an aug from another hole, that donor row still lists the replacement in **Upgrade to**. It was marked BiS (blank Upgrade to) while the note still said to move the current aug.

## [1.30.2] - 2026-08-20

### Added

- **GUI:** remember the last **EQ Folder** path in `%LOCALAPPDATA%\EQGM\settings.json` so the folder picker opens there again after updates.
- **Help:** **Website…** menu item and **About** Website button open the GitHub Pages product site.

### Changed

- **HowToUse.md:** end-user guide for the `.exe` only (CLI and build steps removed).

## [1.30.1] - 2026-08-20

### Changed

- **Missing Collections:** omit **Stalking Fear** (Rain of Fear). It still counts toward Achievement Summary totals.

## [1.30.0] - 2026-08-20

### Added

- **Type 5 Augs** tab (Excel and HTML): display-only list of equipped type 5 augs (and Empty holes) per gear slot, with expansion, heroic stats, and sortable HTML columns. No upgrade suggestions. Character filter on the HTML toolbar. Link to the current [EQ Resource Type 5 list](https://items.eqresource.com/itemsearch.php?searchid=481762). Toggle with the **Type 5 Augs** Include chip (on by default) or CLI `--type5` / `--no-type5`. Socket maps and aug/expansion lookups reuse the `%LOCALAPPDATA%\EQGM\` cache shared with Type 7/8.

## [1.29.0] - 2026-08-20

### Added

- **GUI:** checks GitHub Releases when the app opens. If a newer `EQGM-x.y.z.exe` is available, a popup shows the current and newest versions and asks whether to download. Offline or up-to-date launches stay quiet. **Help → Check for Updates** still runs the same check on demand. Download links must be this repo's HTTPS GitHub Release asset; the app opens the link in the browser and never runs the file.

## [1.28.3] - 2026-08-20

### Changed

- **Raid BiS:** stat changes and overall totals include **AC** for tank classes (WAR, PAL, SHD) and omit **Mana** for WAR, ROG, MNK, and BER.

### Fixed

- **Raid BiS:** an item already equipped is not recommended as BiS for a different slot. Wrists can still share a bracer.

## [1.28.2] - 2026-08-19

### Fixed

- **Unmade Gear:** raid craft mats and T1 containers in General bags were omitted when the matching slot was already at (or above) the material's target, or was an Evolver. Every recognized unmade item is now listed so you can see it is still in inventory. Equipped Tier remains for context. For rings, ears, and wrists, Target Slot prefers a paired slot that is still below the material's target when one exists.

## [1.28.1] - 2026-08-19

### Changed

- **HTML reports:** item names and filter labels with special characters display correctly.
- **GUI:** failed exports show a short status message.

### Docs

- Discord guide rewritten as four paste-ready messages (what EQGM is, what the report shows, in-game files, using the program).
- HowToUse, README, and Discord note that Raid BiS does not score Evolvers (they may still be BiS).

## [1.28.0] - 2026-08-19

### Changed

- **HTML sidebar:** section buttons match the Lub Inventory index cards — dark plates, gold hover ring, blue active state, and high-contrast labels.
- **HTML title:** the report title is drawn as a rounded nameplate (EQGM crest, gold underline, character count and date) in the same gold-and-dark theme.

## [1.27.0] - 2026-08-17

### Added

- **Raid BiS** tab (Excel and HTML) compares equipped armor and jewelry to current-expansion raid T1 and T2, scored with the same class/slot weights as Type 7/8 augs. T1 can beat T2. MAG/BST/NEC keep a pet-focus ear (`Enhanced Minion` or `Summoner` in the name). Weapons, Ammo, and Power Source are shown but not scored. Wrists are not Lore, so both slots can recommend the same bracer. HTML uses an in-game inventory paperdoll (green = already BiS, gold = upgrade) with a **Character** dropdown (`Name ( CLASS )`). Stat changes list HP, Mana, primary HStat, and Spell Damage for casters. Catalog is EQ Resource (raidloot fallback); icons are cached at generate time under `%LOCALAPPDATA%\EQGM\`.

### Fixed

- EQ Resource item pages that include **Purity**, or **Luck** / **Backstab** in the combat block, now parse AC, HP, Mana, and Spell Damage.

## [1.26.0] - 2026-08-17

### Added

- **Quests** tab (Excel and HTML) lists unfinished Mercenary and Partisan zone quest lines from `/outputfile achievements`. Partial lines show each child quest as **Done** or **Missing**. HTML groups each line under an achievement header with a checklist, plus Character, Expansion, and Zone filters.
- **Raid Achievements** HTML matches the Quests layout. Each unfinished raid is grouped under the **Conqueror** header; child rows are the event achievements (the text after the event name). HTML adds an **Event** filter. Excel includes **Event** and **Status** columns.
- **Missing Collections** HTML: click a missing item name to copy it; a small balloon confirms it was added to the clipboard.

## [1.25.1] - 2026-08-16

### Changed

- User-facing copy uses **output files** / **inventory files** instead of **dumps**, and drops casual wording such as **toon** in docs and the GUI.

## [1.25.0] - 2026-08-16

### Added

- **HTML Missing Runes:** **Sort** dropdown reorders character columns (roster order, name, class, most missing). **Expansion** filter matches Rune Inventory so “most missing” can target one expansion.

### Changed

- Windows `.exe` file properties now list **Lubworks** as company and copyright (`Copyright © 2026 Lubworks`).

## [1.24.1] - 2026-08-16

### Fixed

- Type 7/8 recommendations ignore augs that fit only other hole types (for example type 5 **Immovable Green Gem**). EQ Resource item pages are parsed for `fits in slot types`, and equipped non-7/8 augs are not reused as recommendations for other slots.

## [1.24.0] - 2026-08-16

### Added

- Equipped **Velium Empowered Gem of Freezing** (item 163584) is treated as a must-have type 7/8 aug. It stays in the loadout on a legal slot (Arms, Back, Charm, Chest, Ear, Face, Feet, Finger, Hands, Head, Legs, Neck, Range, Shoulder, Waist, Wrist). The hole is the one that keeps the best weighted stat trade-off versus true BiS for the rest of the set.

## [1.23.2] - 2026-08-15

### Removed

- Local `Examples/` inventory dumps are no longer in the GitHub repository (kept on disk for development only).

## [1.23.1] - 2026-08-15

### Fixed

- The setup window grows to fit **Export options** (including **Include Anniversary augs** and Advanced weights) instead of clipping those controls.

## [1.23.0] - 2026-08-15

### Added

- Equipped items with no name/vendor T-code are looked up on EQ Resource (expansion + Raid/Group tier). Known codes such as `SOR-R2` replace `???`; older or unmapped pages stay `???`.

### Changed

- Character class is taken from the **worn Chest (BP)** on each inventory dump (raidloot, then EQ Resource). MissingSpells and class-tagged inventory filenames are fallback when the chest is empty or the lookup has no class.
- **Docs:** README, HowToUse, and Discord guide note Live-only / Laurion's Song scope, class from worn Chest, and EQ Resource T-codes for unknown gear.

## [1.22.0] - 2026-08-15

### Added

- **Help → Check for Updates:** compares the running app version to the latest GitHub Release. If a newer `EQGM-x.y.z.exe` is available, asks **Would you like to download?** (Yes / No); otherwise reports **You have the latest version.**

## [1.21.0] - 2026-08-14

### Changed

- Rebranded the app to **EQ Gear Management** (**EQGM**). Settings and caches now live under `%LOCALAPPDATA%\EQGM\` (existing Inventory Parser settings are copied on first run). Release exe is `EQGM-x.y.z.exe`.
- Replaced the Windows icon, GUI header badge, and HTML report logo/favicon with the EQGM crest.
- **Docs:** README, HowToUse, Discord guide, and expansion-update notes updated for EQGM, Type 7/8 Augs, Unmade Gear, CLI flags, and current GUI labels.

### Removed

- Unused design mockups, class-icon reference sets, local backup snapshots, and generated example workbooks from the repository.

## [1.20.0] - 2026-08-14

### Added

- **Type 7/8 Augs** optional export: type 7/8 BiS recommendations, Need to farm, ranked reference, and stat summary. Toggle with the **Type 7/8 Augs** Include chip (on by default when inventories are loaded). Extra Excel sheets and an HTML section are added only when the chip is on.
- **Artisan's Prize** Ear recommendations use the inventory dump (no checkbox). **Include Anniversary augs** plus session-only Advanced weights for a single character.
- Generate progress bar while Slot2 catalogs and sockets are fetched (EQ Resource, with raidloot fallback). Caches live under `%LOCALAPPDATA%\EQGM\`.
- CLI: `--slot2` / `--no-slot2`, `--include-anniversary`.
- **Type 7/8 Augs HTML:** Character dropdown when the report includes more than one character; sidebar chips filter those rows by persona display name.
- **Type 7/8 Augs HTML:** Need to farm table columns are sortable (click Aug to group the same item). Missing Focus/ore components show **Need** plus the item name; owned components still show **Have**. The Include chip and HTML tab are labeled **Type 7/8 Augs**.
- **GUI:** Folder picker and roster grow with the window, but stay inside the Windows work area (above the taskbar). Drag the EQGM header or a dialog title to move the window.

## [1.19.0] - 2026-07-27

### Added

- **Output format selector** next to **Generate Report**: Excel, HTML, or Both. Choice is remembered between sessions.

### Changed

- Removed the Export-options **HTML** chip (format is chosen beside Generate).
- HTML-only export writes the `.html` report without creating an Excel workbook.
- **Docs:** HowToUse and Discord guide updated for the output format selector.

## [1.18.2] - 2026-07-15

### Changed

- **HTML Character filter** chips support multi-select. Unselected chips dim only while a filter is active; default (All) stays full strength.
- Persona chips use full display names when the same character has multiple classes (e.g. `Deflub ( PAL )`), so each persona can be toggled independently.
- **Docs:** HowToUse and Discord guide updated for multi-select and persona filter chips.

### Fixed

- Selecting a multi-persona character no longer collapses to the first persona only.

## [1.18.1] - 2026-07-15

### Changed

- **HTML export filename** uses underscores throughout (e.g. `Bristlebane_Team_Inventory.html`). Excel names are unchanged (`Bristlebane_Team Inventory.xlsx`).
- **Docs:** HowToUse, README, and Discord guide updated for HTML naming and shared persona achievements.

### Fixed

- **Missing Collections / Achievement Summary / Raid Achievements** are counted once per character when multiple Alternate Persona inventory dumps exist. Classes share achievements and collections; Char Has also lists each character once.

## [1.18.0] - 2026-07-15

### Added

- **Class-tagged inventory filenames** for Alternate Personas: `CharacterName_server-CLASS-Inventory.txt` (same pattern as MissingSpells). Each class dump is its own Team Gear column with that persona’s equipped gear.
- When any class-tagged inventory exists for a character, the generic `CharacterName_server-Inventory.txt` for that character is ignored.
- Class-tagged inventory without a Matching MissingSpells file still produces a labeled gear column.
- Example dumps under `Examples/SpecialNaming/`.

### Changed

- **Docs:** HowToUse, README, and Discord guide updated for class-tagged inventory naming and persona columns.

## [1.17.0] - 2026-07-10

### Added

- **Missing Useful Spells** tab (Excel + HTML): intersects each character’s MissingSpells dump with Raccoo’s curated useful-spell list (all levels), with Character / Expansion filters and a credit link to the source spreadsheet.
- Bundled `useful_spells.json` plus `scripts/convert_useful_spells.py` to refresh the list from the Raccoo xlsx (`SHK` sheet maps to `SHD`).

### Changed

- **Docs:** README, HowToUse, Discord guide, and changelog updated for the new tab.

## [1.16.3] - 2026-07-10

### Changed

- **Export performance:** each inventory dump is parsed once per report and reused for Unmade Gear, Rune Inventory, and achievement “Char Has” lookups (including shared-inventory personas).
- **Excel styling:** sheet backgrounds use end-of-sheet padding instead of painting every cell up front; tier/spell `PatternFill` colors are cached singletons.

### Fixed

- **Unmade Gear column order:** Excel now uses the same prebuilt, roster-ordered Unmade Gear rows as HTML (no second rebuild that ignored **Up** / **Down** order).

## [1.16.2] - 2026-07-07

### Changed

- **GUI HTML export:** after generation, the saved `.html` file opens in the system default browser. The setup screen stays open so **Help** and other controls remain available.
- **Docs:** README, HowToUse, and Discord guide updated for browser-based HTML opening.

### Fixed

- **Help menu** no longer stops working after report generation (setup page re-initializes reliably on load).
- **pywebview errors** when opening large in-app HTML reports (`load_html` / API callback race on Windows).

### Removed

- **In-app report viewer** from the post-export GUI flow (the HTML file is still written; the GUI opens it in your default browser instead).

## [1.16.1] - 2026-06-18

### Changed

- **Missing Runes** (Excel + HTML) now groups rune counts by spell expansion (Laurion's Song, The Outer Brood, Shattering of Ro) instead of level bands.
- **Docs:** HowToUse, README, and Discord guide updated for expansion-based runes and spells.

## [1.16.0] - 2026-06-17

### Added

- **Spell expansion catalog (121-130):** EQ Resource scraper and bundled spell data now tag Missing Spells entries with the exact expansion each Rk. III spell comes from (Laurion's Song, The Outer Brood, or Shattering of Ro).

### Changed

- **Missing Spells** (Excel + HTML) now shows **Character / Level / Rune / Expansion / Spell**; the old **Block / level band** column is removed from that detail list.
- **HTML Missing Spells filters:** removed the **Level range** dropdown; **Character**, **Rune type**, and **Expansion** remain.
- **Single-character GUI exports:** when HTML export is enabled, the `.html` file is still written, but the app no longer switches into the in-app report viewer for solo reports.

### Fixed

- **Unmade Gear target slots:** **Fractured Idol Polishing Cloth** now maps to **Range** instead of **Charm**; **Fractured Charm Polishing Cloth** still maps to **Charm**.

## [1.15.0] - 2026-06-14

### Added

- **HTML GUI (pywebview):** desktop app uses a web-based setup page and in-app report viewer that mirrors the interactive HTML export design (sidebar navigation, filters, tier colors).
- **Class icons** on roster cards — per-class SVG glyphs with color-themed badges.
- **GitHub rollback backup:** branch `backup/pre-pywebview-gui` and tag `backup/pre-pywebview-gui-2026-06-14` preserve the tkinter GUI.
- **Tests** for `web_api` helpers and team report HTML mount paths.

### Changed

- **GUI technology:** replaced tkinter + Pillow with pywebview + bundled HTML/CSS/JS. Entry point is now `inventory_parser.web_gui`.
- **Setup layout:** split pane — **Team characters** sidebar on the left; **Export options** and **Output folder** stacked on the right; roster **Up** / **Down** / **Remove** / **Clear** below Output folder; **EQ Folder** under the roster list.
- **Default window size** 860×640 for the compact setup layout.
- **pywebview file dialogs** use `FileDialog.FOLDER` / `FileDialog.SAVE` (replaces deprecated constants).
- **Dependencies:** added `pywebview`; removed `Pillow` (no longer required).

### Removed

- Tkinter GUI modules (`gui.py`, `pill_button.py`, `gui_theme.py`, `window_chrome.py`) from the active package.

## [1.14.0] - 2026-06-14

### Added

- **GitHub Releases automation:** every push to `main` builds `InventoryParser-x.y.z.exe` on Windows and publishes it to [GitHub Releases](https://github.com/Neclub/Inventory-Parser/releases).

### Changed

- **README** simplified for download and quick start; full usage remains in [HowToUse.md](HowToUse.md).
- **HTML report:** **Expansion** filters on achievement tabs default to the **current expansion** (newest configured) instead of **All**, so large raid lists load a smaller view first.
- **GUI polish:** refined panel layout and pill-button rendering.

## [1.13.0] - 2026-06-12

### Added

- **Rune Inventory tab** (Excel + HTML): tier × character matrix of raid rune items on hand (NoS Symbol, LS Emblem, ToB Energized Engram, SoR Mirrorshard) from General, Bank, and Shared Bank. Blank cells when count is zero; tab omitted when the team has no matching runes. No MissingSpells file required.
- **HTML Rune Inventory expansion filter:** **Expansion** dropdown (NoS, LS, ToB, SoR) on the Rune Inventory toolbar.

### Fixed

- **HTML search focus:** typing in the search box no longer blurs the input on each keystroke (only table content refreshes; toolbar controls stay mounted).

### Changed

- **Spell List renamed to Missing Spells** in Excel sheet tab, HTML sidebar, and docs (internal section id `spell_list` unchanged).
- **Gear T-Level colors:** tier code cells use semantic buckets — green (`SOR-R2`), yellow (`SOR-R1`, `ANI27`), orange (all `TOB-*`), red (everything else), purple (`Evolver` unchanged). **Team Gear** now uses the same bucket colors (replacing per gear-set hues).
- **HTML Missing Spells filters:** **Level range** (`121-125`, `126-130`) and **Rune type** (Minor → Glowing) dropdowns on the Missing Spells toolbar.
- **HTML sidebar icons:** Lucide-style stroke icons (including a dedicated Rune Inventory stack icon); active nav uses a darker blue highlight.

## [1.12.0] - 2026-06-13

### Changed

- **HTML report redesign (sidebar navigator):** dark-themed browser report with a left **sidebar** (EQ logo, section icons, navigation), main content area (server title, search, filters), and footer **gear-tier legend** on Team Gear. Still a single self-contained `.html` file — no web server required.
- **HTML navigation & filters:**
  - **Character filter** chips directly under the section list (filters gear columns and table rows)
  - **Visible slots** dropdown on gear tabs (replaces the old Visibility column)
  - **Character** and **Expansion** dropdowns on table tabs (Spell List, Raid Achievements, Missing Collections, etc.)
  - Sticky, compact **Slot** column; item names link to EQ Resource
- **HTML export metadata:** report title (`{Server} Team Inventory`), character count, and embedded EQ icon.
- Renamed Excel/HTML section label **Team gear** → **Team Gear** in the HTML export.

### Added

- Backup snapshot before HTML redesign (later removed from the tree; git history still has it).

## [1.11.0] - 2026-06-13

### Changed

- **GUI redesign (calm unified layout):** unified blue accent, subtle panel cards, **Team characters** list with side action buttons (Add files / Add folder, Remove, Up, Down, Clear), horizontal **Spells** / **Achievements** / **HTML** chip toggles, layered dark backgrounds (window, cards, recessed list/path fields), EQ app icon, dark Windows title bar, and **Help** link in the header.
- **Generate Report** — primary action button renamed from **Generate Excel** (still writes the `.xlsx` workbook; HTML too when enabled).
- **HTML export** is **on by default** in the GUI (**HTML** chip); uncheck to skip the browser report.
- Shared GUI palette in `gui_theme.py` (later replaced by the HTML GUI).

## [1.10.0] - 2026-06-12

### Changed

- **Crew → Team rename:** user-facing labels, default export filenames (`Team Inventory.xlsx`), Excel/HTML tab **Team gear**, GUI **Team characters (column order)**, and internal module names (`team_report.py`, `TeamGearReport`, etc.). Legacy `Crew Inventory` output paths are still recognized for auto-default save locations.
- **GUI buttons** use anti-aliased **pill-shaped** controls (color-coded: blue primary actions, teal secondary, red destructive, green **Generate Excel**).
- **Slots** checkboxes use teal hover text instead of bright white on mouseover.
- **Dependencies:** [Pillow](https://pypi.org/project/Pillow/) (`>=10.0`) for smooth button rendering in the GUI (installed automatically with `pip install -e .` and bundled in the `.exe` build).
- **Export memory:** parsed report data and large HTML/Excel intermediates are released after each generate; pill-button images are cleaned up on redraw.

### Fixed

- **PyInstaller build:** Pillow is no longer excluded from the frozen executable (`scripts/run_pyinstaller.py`).

## [1.9.1] - 2026-05-26

### Added

- **Character column order:** the main file list is now a **Crew characters (column order)** roster showing toon names (e.g. `Deflub ( PAL )`) instead of log file paths.
  - **Move up** / **Move down** choose which character appears in the first Excel/HTML column — useful when you always want your tank (or main) first.
  - Order is saved automatically to `%LOCALAPPDATA%\EQGM\settings.json` (Windows) and restored the next time you run the app.
  - New characters are appended at the bottom until you reorder them.

### Changed

- **Remove selected** and **Clear all** operate on characters in the roster; associated inventory, MissingSpells, and achievement files for that character are removed from the export.
- Column order applies to **Crew Gear**, **Gear T-Level**, spell tabs, **Unmade Gear**, and the interactive HTML report when enabled.

## [1.9.0] - 2026-05-26

### Added

- **Interactive HTML report (optional):** checkbox **Also generate HTML report** in the GUI and CLI flag **`--also-html`** write a self-contained `{prefix}_Crew Inventory.html` next to the Excel file.
  - Same data as the workbook: Crew gear, Gear T-Level, spells, Unmade Gear, and achievement tabs when enabled.
  - Tab navigation, search, sortable columns, character/expansion filters, gear-set colors, and EQ Resource item links.
  - Opens locally in any browser — no web server required.

### Changed

- Export assembly refactored into [`export_bundle.py`](src/inventory_parser/export_bundle.py) shared by Excel and HTML writers.
- [HowToUse.md](HowToUse.md) and [Discord_Instructions.txt](docs/Instructions/Discord_Instructions.txt) document the HTML export option.

### Fixed

- HTML report search and filter controls keep keyboard focus while typing (only table content refreshes, not the control bar).

## [1.8.0] - 2026-05-25

### Added

- **Achievements export (Phase 1):** optional achievement tabs when `*-Achievements.txt` Output logs from `/outputfile achievements` are included.
  - **Missing Collections** — incomplete collection items under **Collections** sections; **Char Has** shows which crew member has the item in inventory.
  - **Raid Achievements** — incomplete raid objectives only (no duplicate parent raid rows).
  - **Achievement Summary** — top-level achievement completion counts per section (expansion or category).
  - Achievement files can sit next to inventory Output logs or in an **`AchievementData/`** subfolder (same pattern as `SpellData/`).
  - GUI checkbox **Include achievements** and CLI flag **`--no-achievements`**.
  - Expansion columns use release-year labels (e.g. `Shattering of Ro (2025)`) and sort **newest to oldest**.

### Fixed

- **Add folder…** **Add selected** now only adds characters visible for the current server filter (hidden rows are no longer included).

### Changed

- [HowToUse.md](HowToUse.md) and [Discord_Instructions.txt](docs/Instructions/Discord_Instructions.txt) document `/outputfile achievements` and the new tabs.

## [1.7.5] - 2026-05-25

### Added

- **Unmade Gear** Excel tab: scans **General** bags for SoR/ToB craft mats and T1 containers, listing only items where the character still needs that tier upgrade in the target slot.
  - SoR T2: **Fractured** tradeskill mats (target `SOR-R2`)
  - ToB T2: **of Rebellion** tradeskill mats (target `TOB-R2`)
  - SoR T1: **Diminished Shattered** armor containers (target `SOR-R1`)
  - ToB T1: **Obscured … Armor of the Bound** containers (target `TOB-R1`)
  - Excludes literal **Ore** items and finished gear in bags (e.g. `Defender's Charm of Rebellion`, `Legionnaire Helm of the Bound`).
  - Tab is omitted when no matching rows are found.
- Optional **Authenticode code signing** after `build_exe.bat` completes (`scripts/sign_exe.py`, `codesign.local.bat.example`). Copy to `codesign.local.bat` and set `IP_SIGN_PFX` or `IP_SIGN_THUMBPRINT` to sign release builds; skipped when not configured.

### Changed

- [HowToUse.md](HowToUse.md) and [Discord_Instructions.txt](docs/Instructions/Discord_Instructions.txt) document the **Unmade Gear** tab and optional code signing setup.

## [1.7.4] - 2026-05-25

### Added

- **Add folder…** now opens a character picker with checkboxes instead of loading every file at once. Select which characters to include before adding them to the export list.
- Server filter dropdown in the picker (e.g. **All servers**, **Bristlebane (bristle)**, **Xegony (xegony)**) to narrow a large mixed folder down to one server at a time.
- **Select all** / **Select none** apply to the characters visible for the current server filter.

### Changed

- MissingSpells files in a **`SpellData/`** subfolder are grouped with the matching character when scanning a folder for the picker.
- Picker dialog layout and styling: fixed footer with **Add selected** and **Cancel** always visible, scrollable character list, and improved combobox/scrollbar colors for dark mode.

## [1.7.3] - 2026-05-25

### Changed

- Missing Rk. II spells at rune-relevant levels (121–130) are now counted in Missing Runes / Spell List the same as missing Rk. III; duplicate entries are suppressed when both ranks appear for the same spell at the same level.
- Spell List / rune reports always show **Rk. III** in the spell name, even when the Output log lists the character as missing **Rk. II** (since missing Rk. II implies they also lack the Rk. III rune turn-in).
- Arie hates his alts so much he doesn't put Rk II spells on them.

## [1.7.2] - 2026-05-24

### Fixed

- Explicitly selected MissingSpells files now produce a Crew Gear / Gear T-Level column labeled with that class (e.g. `Deflub ( PAL )` or `Deflub ( WAR )`), even when other spell files for the same character exist in the folder. Only the files you add to the export are used for persona pairing when any MissingSpells files are selected.

### Changed

- Auto-discovered spell files (inventory only, no MissingSpells in the file list) still omit Crew Gear when multiple classes share one inventory Output log.

## [1.7.1] - 2026-05-24

### Fixed

- Crew Gear and Gear T-Level no longer show columns for personas that share one inventory Output log with other spell files; equipped gear reflects only the active persona when the Output log was generated. Spell tabs still include every selected MissingSpells class. Use subfolders with separate inventory Output logs per persona for multi-class gear tracking.

## [1.7.0] - 2026-05-24

### Changed

- **Spell-driven persona pairing:** inventory files always use `CharacterName_server-Inventory.txt` (no class suffix); MissingSpells filenames are the sole source of class/persona identity
- Multiple MissingSpells files for one character in the same folder now produce multiple persona columns sharing one inventory Output log (no rename required)
- Subfolder layout supported: standard inventory filename co-located with each persona’s spell file (e.g. `PAL/Deflub_bristle-Inventory.txt` + `PAL/Deflub_bristle-PAL-MissingSpells.txt`)

## [1.6.0] - 2026-05-24

### Added

- **Alternate persona support:** multiple inventory Output logs per character when filenames include an optional class suffix (e.g. `Deflub_bristle-PAL-Inventory.txt`), paired with matching `*-CLASS-MissingSpells.txt` files; Excel columns show `Deflub ( PAL )` and `Deflub ( SHD )` side by side
- Warning when multiple MissingSpells files exist for one character but the inventory file lacks a class suffix (rename inventory using the class from the spell log)

## [1.5.0] - 2026-05-21

### Added

- Character class abbreviation in Excel column headers and spell sheets (e.g. `Deflub ( PAL )`), resolved from matching `*-CLASS-MissingSpells.txt` files in the inventory folder or `SpellData` subfolder

## [1.4.0] - 2026-05-21

### Changed

- Default export filename uses the character name when only one inventory Output log is selected (e.g. `Deflub_Crew Inventory.xlsx`); multi-character exports still use the server display name (e.g. `Bristlebane_Crew Inventory.xlsx`)

### Fixed

- Equipped Resonant Fracture (SoR-R2) gear is no longer misclassified as Evolver when the final augment slot appears in the inventory Output log; tier codes and Fracture coloring now take precedence over Evolver detection

## [1.3.0] - 2026-05-21

### Changed

- Default export filename includes server display name from input log filenames (inventory, MissingSpells, and `eqlog_*` in the same folder), mapped via official EQ server slugs (e.g. `Bristlebane_Crew Inventory.xlsx`)

## [1.2.0] - 2026-05-20

### Changed

- Renamed Excel sheet **SOR gaps** to **Gear T-Level**
- Gear T-Level sheet now shows `SOR-R2` for equipped Resonant Fracture (current SoR raid) gear; blank cells mean empty slots only

## [1.1.0] - 2026-05-19

### Added

- SOR gaps sheet uses expansion tier codes (e.g. `TOB-R2`, `LS-G1`) instead of legacy markers
- Vendor/raid equipment lists for SOR, TOB, LS, NoS R1 non-visible gear and ANI27 (Enduring Harmony)
- `Evolver` label on SOR gaps for Evolver slots
- `???` label for unrecognized equipped gear

### Changed

- Secondary weapons are no longer classified as Evolvers

## [1.0.0] - 2026-05-19

### Added

- Version numbering in GUI title, About dialog, CLI `--version`, and Windows `.exe` properties
- Crew gear, SOR gaps, Missing Runes, and Spell List Excel export
- GUI and CLI; optional missing-spells support from `/outputfile missingspells`
