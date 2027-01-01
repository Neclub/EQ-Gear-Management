# EQ Gear Management — System Documentation

Developer-oriented map of **EQ Gear Management (EQGM)**: what it is, how data flows, where code lives, and how releases work. User-facing help lives in the [README](README.md), [Wiki](https://github.com/Neclub/EQ-Gear-Management/wiki), and [online manual](https://neclub.github.io/EQ-Gear-Management/manual.html). Expansion launch checklists live under [`Expansion Update Plan/`](Expansion%20Update%20Plan/README.md).

**Version source of truth:** `src/inventory_parser/__init__.py` → `__version__` (also the setuptools dynamic version).

---

## 1. Product identity

| | |
|---|---|
| **Purpose** | Turn EverQuest Live `/outputfile` dumps into a team **Excel** workbook and optional interactive **HTML** report (Gear, Spells, Augs, Quests & Achievements). |
| **Not** | A game client mod, network service, multi-user server, database app, or TLP/progression tracker. |
| **Runtime** | Local Windows desktop (PyWebView GUI) or CLI. Optional HTTPS only to public EQ Resource / raidloot / GitHub. |
| **Package name** | `inventory-parser` (`pyproject.toml`); product name **EQ Gear Management** / **EQGM**. |
| **Python** | ≥ 3.10. Main deps: `openpyxl`, `pywebview`. Dev: `pytest`. |
| **License** | Apache-2.0. |

Console scripts (`pyproject.toml`):

- `eqgm` / `inventory-parser` → `inventory_parser.cli:main`
- `eqgm-gui` / `inventory-parser-gui` → `inventory_parser.web_gui:main`

---

## 2. High-level architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Entry points                                                │
│  web_gui.py (PyWebView)  │  cli.py  │  __main__.py           │
└───────────────┬─────────────────────┴───────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│  web_api.py  (GUI bridge)  →  same pipeline as CLI           │
└───────────────┬─────────────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│  export_bundle.build_export_bundle()                         │
│  • seed AppData from EQGM-Web prebuilt cache                 │
│  • parse inventories / personas                              │
│  • resolve class + gear T-levels                             │
│  • build section reports (spells, augs, raid BiS, …)         │
│  • cap everything to “Gear up to” expansion                  │
└───────────────┬─────────────────────────────────────────────┘
                │
        ┌───────┴────────┐
        ▼                ▼
 excel_export.py    html_export.py
 (openpyxl .xlsx)   (self-contained .html)
```

**Orchestration rule:** `export_bundle.py` owns the shared `ExportBundle`. Excel and HTML writers only serialize; they should not re-fetch catalogs. CLI and GUI both call `build_export_bundle`, then write outputs.

---

## 3. End-to-end data flow

### 3.1 Inputs (EverQuest folder root)

| Pattern | Required? | Used for |
|---------|-----------|----------|
| `{Char}_{Server}-Inventory.txt` | Yes (at least one) | Equipped gear, bags, augs, unmade mats, rune inventory |
| `{Char}_{Server}-{CLASS}-Inventory.txt` | Optional | Alternate Persona inventory |
| `{Char}_{Server}-MissingSpells.txt` / with `-CLASS-` | Optional | Missing Runes / Spells / Useful Spells |
| `{Char}_{Server}-Achievements.txt` (and persona variants) | Optional | Collections, Quests, Raids, Hunters, Slayer, Tradeskills, Heroic AA |

Discovery: `team_report.discover_*`, `missing_spells.split_input_paths` / `discover_persona_bindings`, `achievement_files`.

**Persona key:** `character_server` or `character_server_CLASS` (`missing_spells.persona_key`). Duplicate personas warn and keep one file.

### 3.2 Pipeline steps (`build_export_bundle`)

1. **Normalize** `target_expansion` (“Gear up to”); set Excel theme expansion context.
2. **Split** paths into inventory / MissingSpells / Achievements.
3. **Seed prebuilt cache** from GitHub Release **Neclub/EQGM-Web** tag `cache-latest` (`eqgm-cache.zip`) into `%LOCALAPPDATA%\EQGM\` (unless `skip_prebuilt_cache`). Gear mode (**Raid** / **Group** / **F2P**) selects which BiS catalog the report uses; F2P also filters Prestige augs and Rank 1–only Missing Spells (no Missing Runes).
4. **`build_team_report`** — parse inventories → `TeamGearReport` (`CharacterGear` per persona + equipped slots).
5. **Resolve class** from chest item / overrides (`slot2_augs.chest_class`) when missing from filename.
6. **Resolve gear T-levels** from EQ Resource (`slot2_augs.eqresource_gear_tier`).
7. **Apply column order** from settings / GUI roster.
8. **Build optional reports** (flags): spells, useful spells, achievements, unmade gear, rune inventory, Type 7/8 (`slot2`), Type 5, Type 18/19, Raid BiS, HTML item-inspect cards. Independent local builders run concurrently.
9. **Cap** each report to target expansion and older (`expansion_cap.py`).
10. Return `ExportBundle` → writers → optional `release_export_memory()` (GC). GUI generate can be cancelled; a second generate while one is running is rejected.

### 3.3 Outputs

| Format | Writer | Typical name |
|--------|--------|--------------|
| Excel | `excel_export.write_team_workbook` | `{Server}_Team Inventory.xlsx` |
| HTML | `html_export.write_team_html` | `{Server}_Team_Inventory.html` (paired via `output_paths.html_path_for_workbook`) |

Last-run diagnostics: `%LOCALAPPDATA%\EQGM\` generate log (`generate_log.py`), including target expansion, gear mode, and per-stage **Timings**. HTML writers also compare the new team snapshot with the previous run (`report_diff.py`) and, when something changed, embed a **Changes since** card in Team Gear.

---

## 4. Report sections (what the bundle fills)

Grouped like the HTML sidebar / Excel sheets.

### Gear

| Section | Builder / notes |
|---------|-----------------|
| **Team Gear** | Equipped items by `TEAM_GEAR_SLOTS` (`slots.py`); tier colors via `gear_tiers` / `excel_theme` / `appearance` |
| **Gear T-Level** | Expansion tier codes per slot; EQ Resource lookup when unknown |
| **Unmade Gear** | `unmade_gear.py` — raid craft mats / T1 containers still in bags |
| **Raid BiS** | `raid_bis/` — catalog from EQ Resource raidarmor/raidgear/raidvendor; weighted compare; ore needs; icons |
| **Missing Ores** | Part of Raid BiS export (`raid_bis.ore_needs`) |

### Spells

| Section | Builder |
|---------|---------|
| **Missing Runes** / **Missing Spells** | `spell_report.py` + `spell_runes.py` + catalogs under `data/spell_catalogs/` |
| **Missing Useful Spells** | `useful_spells.py` + bundled `useful_spells.json` |
| **Rune Inventory** | `rune_inventory.py` — runes in bags/bank |

### Augs

| Section | Package |
|---------|---------|
| **Type 7/8** | `slot2_augs/` — weights (`data/weights/`), EQ Resource / raidloot catalogs, FoF Type 7 list (`fof_type7.py`) |
| **Type 5** | `type5_augs/` — equipped holes, Vanquisher labels, FoF catalog |
| **Type 18/19** | `type18_augs/` — Zarax cheat sheet (`data/type18_cheat_sheet.json`) + live catalog scrape |

### Quests & Achievements

| Section | Builder |
|---------|---------|
| Collections, Quests, Raid Achievements, Hunters, Slayer, Tradeskills, Heroic AA, Summary | `achievement_parser.py` + `achievement_report.py`; drops helper `collection_drops.py`; Heroic AA data `data/heroic_aas.json` |

### HTML-only polish

- **Item inspect cards** — `item_inspect.py` (hover cards for Team Gear / T-Level / Raid BiS, plus Type 7/8 Current / Upgrade to / Need to farm / Ranked reference augs and Type 5 equipped / Recommended names when HTML is requested). Extra IDs from those aug sections and from equipped augs merge into `REPORT.itemCards`. Team Gear and Gear T-Level cards for a currently worn item fill socket wells with the equipped aug icon and name (`dumpSlot` from `getAugs` / item-socket cache, plus leftover dump slots for ornament and Evolver holes). Raid BiS cards keep empty catalog sockets. Aug pages parse `Augmentation`, `Lore Equipped`, and `fits in slot types`. Aug inspect cards show **Fits sockets:** instead of gear socket wells.
- Template: `package_data.render_team_report_template()` stitches `data/report/` (`shell.html`, `base.css`, `themes.css`, `js/*.js`) into one self-contained file with embedded JSON (`/*__REPORT_JSON__*/`).
- Dump freshness: inventory files older than `STALE_DUMP_DAYS` (7) show amber age pills in the folder picker / roster and a stale chip in the HTML character tooltip.

---

## 5. Module map

### Entry & GUI

| Module | Role |
|--------|------|
| `__main__.py` | Delegates to CLI |
| `cli.py` | Argparse; `generate_workbook` → bundle → Excel/HTML |
| `web_gui.py` | Creates PyWebView window, binds `WebApi` |
| `web_api.py` | JS↔Python API: folder pick, generate, cancel, themes, updates, clear cache, weights |
| `web_bridge.py` | `setup.html` file URL, window defaults, logo data URI |
| `data/gui/` | `setup.html`, `setup_core.js`, `setup_roster.js`, `setup_options.js`, `setup_generate.js`, `setup.js`, `shared.css`, `themes.css`, `class_visuals.js` |

### Core parse & team model

| Module | Role |
|--------|------|
| `parser.py` | Inventory dump lines → `InventoryData` / equipped items / aug slot rows |
| `items.py` | `EquippedItem`, EQ Resource item URL helpers |
| `slots.py` | Visible vs non-visible slots, filters, Type 7 claim order |
| `team_report.py` | `CharacterGear`, `TeamGearReport`, folder discovery |
| `missing_spells.py` | MissingSpells parse + persona binding |
| `evolver.py` | Evolver / “keep equipped” style special cases for BiS |

### Export

| Module | Role |
|--------|------|
| `export_bundle.py` | **Central orchestrator** + `ExportBundle` |
| `excel_export.py` | Workbook sheet order and writers |
| `html_export.py` | Single-file HTML + nav groups |
| `report_diff.py` | Team snapshot + HTML progress diff against the previous matching run |
| `excel_theme.py` | Dark workbook styling, tier colors, expansion-aware fills (ContextVar per export) |
| `output_paths.py` | Default filenames / HTML sibling path |
| `settings_store.py` | Atomic, lock-guarded `settings.json` reads/writes with mtime cache |
| `character_column_order.py` | Column roster stored in `settings.json` |

### Expansions & caps

| Module | Role |
|--------|------|
| `target_expansion.py` | Gear-up-to list, Raid BiS host config, persisted choice |
| `expansion_cap.py` | Filter reports to target and older |
| `eqresource_expansions.py` | Expansion metadata / Raid BiS URL map builder |
| `gear_tiers.py` / `gear_sets.py` / `sor_tier.py` | Tier codes and set coloring |

### Networking & cache

| Module | Role |
|--------|------|
| `http_fetch.py` | HTTPS allowlist (`*.eqresource.com`, `raidloot.com`), keep-alive pooling, and bounded retries for transient failures |
| `eqresource_item_page.py` | Item page fetch + AppData `item_pages/` |
| `prebuilt_cache.py` | Seed/merge from **EQGM-Web** GitHub Release `eqgm-cache.zip` (published by EQ Item Scraper) |
| `slot2_augs/paths.py` | AppData root, cache filename allowlist, clear caches |
| `app_updates.py` | Check **EQ-Gear-Management** GitHub Releases; download installer |

### Feature packages

| Package | Role |
|---------|------|
| `slot2_augs/` | Type 7/8 BiS: search, raidloot, weights, compare, Excel/HTML |
| `type5_augs/` | Type 5 listing / recommend / Vanquisher |
| `type18_augs/` | Type 18/19 catalog + per-class suggestions |
| `raid_bis/` | Catalog fetch, models, weighted compare, vendor/ores, icons, Excel/HTML |

### Bundled data (`package_data.py`)

Resolved via `data_dir()` / `assets_dir()` / `gui_dir()` (supports PyInstaller `_MEIPASS` and Nuitka).

Notable files under `src/inventory_parser/data/`:

- Vendor / craft JSON: `*_r1_vendor_items.json`, `ani27_raid_items.json`
- Spells: `spell_rune_*.json`, `spell_expansions_121_130.json`, `spell_catalogs/*.json`, `useful_spells.json`
- Augs: `weights/*.json`, `type18_cheat_sheet.json`
- Achievements: `collection_drops.json`, `heroic_aas.json`
- HTML report partials: `report/shell.html`, `report/base.css`, `report/themes.css`, `report/js/*.js`
- GUI: `gui/*`

Assets: `src/inventory_parser/assets/` (icons, etc.).

---

## 6. Settings, cache, and side files

**Root (Windows):** `%LOCALAPPDATA%\EQGM\`  
(Non-Windows: `~/.local/share/EQGM/`. Legacy `Inventory Parser` settings may be copied once.)

| Path | Purpose |
|------|---------|
| `settings.json` | EQ folder, output format, column order, theme, tier colors, target expansion, etc. |
| `*.json` caches | See `CACHE_FILENAMES` in `slot2_augs/paths.py` (aug/search/gear-tier/Raid BiS/FoF catalogs, …) |
| `raid_bis_catalog.json` / `raid_bis_catalog_{slug}.json` | Per-expansion Raid BiS catalogs |
| `item_icons/` | Cached item icon PNGs |
| `item_pages/` | Cached EQ Resource item HTML |
| `prebuilt_cache_meta.json` | Last EQGM-Web seed metadata |
| `group_bis_catalog.json` / `group_bis_catalog_{slug}.json` | Per-expansion Group BiS catalogs (F2P filters out Prestige) |
| `report_snapshots/` | Compact per-team snapshots (capped at 20) used for the HTML Changes card |
| Generate log | Written by `generate_log.py` after CLI/GUI runs |

**Clear Cache** (GUI) deletes catalog/icon/item-page caches; it does **not** wipe `settings.json` or weight overrides.

**Prebuilt seed source (desktop):** GitHub Release tag `cache-latest` on `https://github.com/Neclub/EQGM-Web` — assets `eqgm-cache.zip` + `eqgm-cache.sha256` (zip members are `cache/...`, same layout as the in-repo tree kept for EQGM-Web/Render). Meta stores that SHA-256 in `prebuilt_cache_meta.json`. Local wins on item-id map conflicts; catalogs prefer newer `fetched_at`.

**Who publishes scrapes:** **EQ Item Scraper** (separate project) is the only maintainer scrape + Push tool. It writes AppData catalogs, pushes unzipped `cache/` to EQGM-Web (web/Render), and uploads the Release zip desktop EQGM seeds. EQGM does **not** ship scrape scripts.

| Artifact | Produced by EQ Item Scraper | Consumed by EQGM |
|----------|----------------------------|------------------|
| `raid_bis_catalog*.json`, `group_bis_catalog*.json`, `raid_bis_item_cache.json`, FoF Type 5/7, Type 7/8/18 caches, icons, item maps | Push → EQGM-Web `cache/` + `cache-latest` zip | `prebuilt_cache.seed_prebuilt_cache` → `%LOCALAPPDATA%\EQGM\` |
| Packaged `*_r1_vendor_items.json`, `spell_catalogs/*.json`, `spell_expansions_121_130.json` | Written under Item Scraper’s `eqgm/src/inventory_parser/data/` (not in the web zip) | Copy into this repo’s `src/inventory_parser/data/` when they change, then commit with the release |

---

## 7. External network surface

Outbound HTTPS only (no inbound server):

| Host / repo | Why |
|-------------|-----|
| `*.eqresource.com` | Item pages, searches, raidarmor/raidgear/raidvendor, spells, achievements |
| `raidloot.com` | Supplemental aug/item data |
| `api.github.com` / `github.com` / release CDN hosts | App updates (EQ-Gear-Management releases); prebuilt cache zip (EQGM-Web `cache-latest`) |

`http_fetch.py` enforces HTTPS + host allowlist (including redirects). Update/cache code has size and URL checks.

---

## 8. Target expansion (“Gear up to”)

- Default newest finished expansion is configured in `target_expansion.py` (currently **Favors of Fortune**).
- Dropdown lists expansions that have Raid BiS host config (minus a few legacy exclusions).
- `expansion_cap` strips content newer than the selection from spells, augs, achievements, unmade gear, etc.
- Raid BiS uses `raid_bis_config(target)` for hosts/abbrev; WIP expansions can warn “not available yet.”
- Team Gear “current green” tier codes: `CURRENT_RAID_TIER_BY_EXPANSION`.

When adding a new expansion, follow [`Expansion Update Plan/`](Expansion%20Update%20Plan/README.md) (EQ Item Scraper for catalogs, then EQGM config + packaged data copy, tests) — do not invent launch data during beta.

---

## 9. GUI vs CLI

| Concern | GUI | CLI |
|---------|-----|-----|
| Entry | `web_gui` → `WebApi` | `cli.main` |
| Progress | `on_progress` callbacks into JS | Terminal / silent |
| Settings | Read/write `settings.json` | Paths mostly from args |
| Output format | excel / html / both | `-o` xlsx; `--html` for also HTML |
| Updates | Startup / Help → Check for Updates | N/A |
| Manual | Opens GitHub Pages `manual.html` | N/A |

Both share `build_export_bundle` and the same writers. Prefer fixing bugs in the shared layer unless the issue is bridge/UI-only.

---

## 10. Build, install, and release

| Piece | Role |
|-------|------|
| `run_gui.bat` | Local GUI launch |
| `build_exe.bat` | Nuitka standalone build into `dist/pyinstaller_gui.dist/` (stem from `scripts/pyinstaller_gui.py`), then packages + signs both MSI and legacy EXE |
| `installer/EQGM.wixproj` + `installer/EQGM.wxs` | WiX v6 (via `.NET SDK` `dotnet build`) → `EQGM-install-x.y.z.msi` (preferred by in-app updater; silently removes legacy Inno install before copying files; keep 3-part `x.y.z` within MSI `ProductVersion` bounds) |
| `installer/EQGM.iss` | Inno Setup 6 → `EQGM-install-x.y.z.exe` (transitional fallback for older `1.35.x` clients) |
| `publish_release.bat` | After clean tree + pushed source: build installers, `gh release create` with both `.msi` and `.exe` |
| `.github/workflows/` | Discord notify on release / test notify, plus `ci.yml` pytest on Windows for pushes and pull requests — **not** installer CI on push to `main` |

**Publish sequence** (also in `.cursor/rules/publish-new-build.mdc`): bump `__version__` → changelog → docs/wiki/Pages → tests → push `main` (+ wiki repo if needed) → **then** `publish_release.bat`. Do not commit `dist/`. Do not treat `git push` alone as a release.

Related repos:

- **EQ-Gear-Management** — this app source + GitHub Releases installers + Pages (`docs/`).
- **EQGM-Web** — shared prebuilt `cache/` (in-repo for web/Render; Release zip for desktop EQGM).

---

## 11. Tests and local development

```bat
py -3 -m pip install -e ".[dev]"
py -3 -m pytest -q
```

- Tests live in `tests/`; fixtures under `tests/fixtures/` (saved EQ Resource / raidloot HTML snippets).
- `pythonpath = ["src"]` in pytest config.
- Network-heavy paths accept overrides (`html_overrides`, `item_html_by_id`, `allow_network=False`) so unit tests stay offline.
- After substantive Python edits, run pytest before publishing.

Maintainer tooling in this repo: `scripts/` convert helpers and user-manual builders. **Scrapes and EQGM-Web Push:** use **EQ Item Scraper** (see its `SYSTEM.md`).

---

## 12. Design invariants (keep these)

1. **Live only** — no TLP seasons or progression servers.
2. **Local-first** — all user data on disk; AppData for settings/cache; no accounts.
3. **One bundle, two writers** — Excel and HTML stay feature-aligned via `ExportBundle`.
4. **Expansion cap is global** — “Gear up to” filters every capped section consistently.
5. **Cache then network** — prefer AppData / EQGM-Web seed; fetch when missing; Clear Cache forces rebuild.
6. **Allowlisted HTTPS** — only known public game-data / GitHub hosts.
7. **Personas are first-class** — class-suffixed inventories and spell files map through `persona_key`.
8. **User docs ≠ system docs** — README/wiki/manual for players; this file + Expansion Update Plan for maintainers.

---

## 13. Quick “where do I change X?”

| Want to… | Start here |
|----------|------------|
| Change inventory parsing | `parser.py`, `slots.py` |
| Add an Excel/HTML section | Builder module → hook in `export_bundle.py` → `excel_export.py` / `html_export.py` (+ package excel/html helpers) |
| Change Type 7/8 scoring | `slot2_augs/weights.py`, `data/weights/`, `slot2_augs/compare.py` |
| Change Raid BiS scoring / slots | `raid_bis/compare.py`, `raid_bis/models.py`, `raid_bis/catalog.py` |
| Add Gear-up-to expansion | `Expansion Update Plan/` + EQ Item Scraper + `target_expansion.py` + bundled JSON copy |
| Change setup UI | `data/gui/setup.html` + split `setup_*.js` / `setup.js` + `web_api.py` |
| Change HTML report UI | `data/report/` partials assembled by `render_team_report_template()` |
| Change themes | `appearance.py`, `data/gui/themes.css`, `data/report/themes.css` |
| Change AppData cache names | `slot2_augs/paths.py` **and** EQGM-Web `cache/` allowlist |
| Bump version / ship | Publish-new-build rule → `publish_release.bat` |

---

*This document describes the codebase as of the Unreleased tree after EQ Item Scraper became the sole scrape publisher. Update it when architecture, cache layout, or release process changes.*
