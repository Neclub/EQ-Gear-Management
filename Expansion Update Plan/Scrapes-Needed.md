# Scrapes Needed for the Next Expansion

**EQ Item Scraper** (sibling project) owns all EQ Resource scrapes and EQGM-Web Push. EQ Gear Management only **consumes** those results.

Full FoF code checklist (historical): [`December-2026-Expansion-Update.md`](December-2026-Expansion-Update.md).

## Workflow

1. In **EQ Item Scraper**: choose expansions / mode → **Run Scrape** → **Push Cache to EQGM-Web**.
2. Desktop EQGM picks up AppData catalogs from the Release zip (`cache-latest` / `eqgm-cache.zip`) on Generate Report or after Clear Cache.
3. If vendor lists or spell catalogs changed, **copy packaged files** from Item Scraper into this repo and commit:

| From (EQ Item Scraper) | To (EQGM) |
|------------------------|-----------|
| `eqgm/src/inventory_parser/data/*_r1_vendor_items.json` | `src/inventory_parser/data/` |
| `eqgm/src/inventory_parser/data/ani27_raid_items.json` | same |
| `eqgm/src/inventory_parser/data/spell_catalogs/*.json` | `src/inventory_parser/data/spell_catalogs/` |
| `eqgm/src/inventory_parser/data/spell_expansions_121_130.json` | `src/inventory_parser/data/` |

Vendor skip rules live in Item Scraper’s `eqgm/scripts/build_vendor_json.py` (`should_skip`).

## What the scrape refreshes (AppData / EQGM-Web cache)

| Catalog | Notes |
|---------|--------|
| `raid_bis_catalog*.json` | Raid armor / jewelry / weapons |
| `group_bis_catalog*.json` | Group BiS (includes `prestige` for F2P filter) |
| `raid_bis_item_cache.json` | Hydrated item + inspect (v10 lean `statBlocks`) |
| `fof_type5_catalog.json` / `fof_type7_catalog.json` | FoF saved searches `519280` / `519279` |
| Type 7/8, Type 18/19, item maps, icons | Same AppData filenames EQGM already allowlists |

## FoF reference (launch records)

| Item | Value |
|------|--------|
| R1 vendor URL | `https://fof.eqresource.com/raidvendor.php` |
| R1 tier code | `FOF-R1` |
| Currency | Duplicitous Mark (`178972`) |
| Packaged vendor | `fof_r1_vendor_items.json` (55 items at launch) |
| Spell band | levels 126–130, image `fof.jpg`, 56 FoF Rk. III rows |
| Type 5 search | `searchid=519280` |
| Type 7 search | `searchid=519279` |

FoF vendor skip rules (Item Scraper): Gilded + tradeskill suffix; Artful Strategem; Forlorn … Armor of Veiled Whispers; Trunk of Treachery. Keep wearable Gilded Claymore of the Covetous.

## Useful spells / Heroic AA (EQGM-side converts)

These are not part of the Item Scraper Push zip:

- Useful spells list → `scripts/convert_useful_spells.py` when a new expansion sheet exists
- Heroic AA EQ Resource ids → `scripts/enrich_heroic_aa_eqresource_ids.py` when needed
