# Expansion Update Plan

Maintainer documentation for adding a new EverQuest expansion to EQ Gear Management.

## Contents

| Document | Purpose |
|----------|---------|
| [Scrapes-Needed.md](Scrapes-Needed.md) | What EQ Item Scraper must refresh, and which packaged files to copy into EQGM |
| [December-2026-Expansion-Update.md](December-2026-Expansion-Update.md) | Historical FoF worksheet (identity, code touch list). Scrape commands there are obsolete |

FoF beta draft snapshots (armor / spell / vendor JSON) were removed after launch; keep new beta diffs outside git or under a throwaway local folder until the next expansion ships.

## When to use

Official name is **Favors of Fortune** (FoF / fof / FOF), EQ Resource’s 33rd expansion. Use the December plan as the pattern for the next expansion’s **code** checklist. **Do not invent launch data during beta.** Run scrapes only when the raid vendor lists items and spell search is `source=live`.

## Quick workflow

1. Fill in the Phase 1 checklist in the expansion plan doc (URLs, skip rules, tier names).
2. **Scrape in EQ Item Scraper** (Run Scrape → Push Cache to EQGM-Web). That refreshes AppData catalogs and publishes EQGM-Web `cache/` + `cache-latest` zip. See Scrapes-Needed.
3. **Copy packaged data into EQGM** from Item Scraper’s `eqgm/src/inventory_parser/data/` when vendor lists or spell catalogs changed (`*_r1_vendor_items.json`, `spell_catalogs/*.json`, `spell_expansions_121_130.json`).
4. Update gear/rune/achievement config in this repo (`target_expansion.py`, `gear_tiers.py`, etc.).
5. Run `py -3 -m pytest` and smoke-test exports.

Desktop EQGM seeds AppData from the Release zip on Generate Report / Clear Cache; it does not run scrapers.
