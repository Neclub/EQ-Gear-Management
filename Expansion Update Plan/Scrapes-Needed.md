# Scrapes Needed for the Next Expansion

Target: **December 2026** EQ expansion — **Favors of Fortune** (official; EQ Resource 33rd expansion). Codes: **FoF** / **fof** / **FOF**. EQ Gear Management does not scrape at runtime — these are **dev-only** refreshes that produce bundled JSON under [`src/inventory_parser/data/`](../src/inventory_parser/data/).

Full phased procedure (gear regex, runes, achievements, tests): [`December-2026-Expansion-Update.md`](December-2026-Expansion-Update.md).

**Launch status (2026-12-01):** scrapes **1** (`fof_r1_vendor_items.json`, 55 items) and **3** (spell catalog, 56 FoF rows at 126–130) were run against the live pages. Scrape **2** (anniversary) was not checked. Scrape **4** was skipped (no FoF useful-spell list). The Type 5 list is now `searchid=519280` and the Type 7 list is `searchid=519279`; both are read when a report is generated, not scraped into JSON. Heroic AA ids were filled with `enrich_heroic_aa_eqresource_ids.py` (base `3400`). The notes below are the original beta-era status.

**Status (2026-10-12):** Logged-in [fof.eqresource.com](https://fof.eqresource.com/) has a live home page and armor matrices. **Raid Vendor `raidvendor.php` is 404.** `raidvendorgood.php` is not in the FoF menu. Beta spell rows use `images/fof.jpg` (levels 126–130). Item pages use `expacimages/fof.jpg`. **Do not change production code or run scrapes during beta prep.** Run scrapes **1** and **3** only when those live pages list finished items. Armor and beta-spell drafts below are launch diffs, not scraper inputs.

Existing vendor pages were re-scraped successfully (SoR 64, ToB 63, LS 60, NoS 63, ANI27 14). Added SoR skip for `Mirrorshard of Relic` spell runes that appeared on the raid vendor page. New `fof_r1_vendor_items.json` **PAGES** entry and `should_skip()` rules remain blocked until `raidvendor.php` lists `items.php?id=` links (section 1.2). Do not invent those skip rules from the armor draft.

Spell catalog re-scraped from cache (1016 Rk. III spells across 16 classes) using current `EXPANSION_BY_IMAGE` (`ls.jpg` / `tob.jpg` / `sor.jpg`). `fof.jpg` is confirmed on the beta draft. The parser drops any icon that is not in that map, so FoF rows stay out of the shipping catalog until `source=live` shows them and the mapping is added (section 1.4).

---

## Actual scrapes (run these)

### 1. FoF R1 raid vendor page

| | |
|--|--|
| **Script** | [`scripts/build_vendor_json.py`](../scripts/build_vendor_json.py) |
| **Source** | Menu URL `https://fof.eqresource.com/raidvendor.php` (404 as of 2026-10-09). `raidvendorgood.php` is not in the FoF menu — re-check before scraping in case Good/Evil pages appear |
| **Output** | `fof_r1_vendor_items.json` |
| **Why** | Exact-name → `FOF-R1` for vendor gear that subtitle regex does not catch |

**Prep before scrape:** add a `PAGES` entry and `should_skip()` rules (tradeskill mats, runes, containers) from December plan 1.2 / 1.5 / 1.6.

**Template `PAGES` entry:**
```python
"fof_r1_vendor_items.json": (
    "https://fof.eqresource.com/raidvendor.php",  # or raidvendorgood.php
    "FOF-R1",
    "fof",
),
```

**Command:**
```powershell
py -3 scripts/build_vendor_json.py
```

Re-scrapes all existing vendor pages too: SoR, ToB, LS, NoS, ANI27.

**Phase 1 record:**
- R1 vendor URL: `https://fof.eqresource.com/raidvendor.php` (404 as of 2026-10-12; content not confirmed)
- Tier code: `FOF-R1`
- Raid currency: **Duplicitous Mark** (item id `178972`, [EQ Resource](https://items.eqresource.com/items.php?id=178972); beta 2026-11-19). Use as `currency_fallback` when FoF enters Raid BiS
- Skip rules (drafted from [FoF-Vendor-Draft.json](FoF-Vendor-Draft.json); not in `should_skip()` yet):
  - Tradeskill: `Gilded` + suffix list (`Lining`, `Polishing Cloth`, `Fastener`, `Clasp`, `Buckle`, `Enarmes`, `String Serving`, `Essence of`). Do not skip `Gilded Claymore of the Covetous`
  - Containers: `Forlorn {slot} Armor of Veiled Whispers`
  - Runes: `{Tier} Artful Strategem`

The armor matrices are not this scrape. Anonymous fetches of `grouparmor.php` / `raidarmor.php` return the construction page. `build_vendor_json.py` does not read them.

---

### 2. Anniversary / special raid event (if applicable)

| | |
|--|--|
| **Script** | Same `build_vendor_json.py` |
| **Source** | `https://items.eqresource.com/itemsearch.php?raidevent=...` |
| **Output** | e.g. `ani##_raid_items.json` |
| **Why** | Distinct anniversary gear set (like current ANI27 Ice Dragon) |

Mark **N/A** if the December patch has no separate raid-event gear set. See December plan **1.3**.

**Phase 1 record:**
- Raid event search URL: `TBD` (or N/A)
- Name keyword / tier code: `TBD`

---

### 3. Spell expansion catalog (all 16 classes)

| | |
|--|--|
| **Script** | [`scripts/scrape_spell_expansions.py`](../scripts/scrape_spell_expansions.py) |
| **URLs** | 16 class spellsearch links in [`Examples/SpellData/Class120_130.txt`](../Examples/SpellData/Class120_130.txt) |
| **Output** | [`spell_expansions_121_130.json`](../src/inventory_parser/data/spell_expansions_121_130.json) |
| **Why** | Tags Missing Spells / Missing Runes with the correct expansion |

**Prep before scrape:**
- Leave [`Examples/SpellData/Class120_130.txt`](../Examples/SpellData/Class120_130.txt) on `level=121&range=greater&expac=&source=live`. Those 16 URLs already include 126–130. Do not point them at `source=beta` or `expac=fof`. The production script uses urllib with no login; beta search returns no rows that way.
- After one live class page shows `images/fof.jpg`, add the mapping in [`spell_scrape.py`](../src/inventory_parser/spell_scrape.py) `EXPANSION_BY_IMAGE`. Until that line exists, the parser skips FoF rows.
- `LEVEL_MAX` stays `130` unless a live page shows a level above 130. The class file does not need a new minimum.
- Do not pass `--cache` for this refresh. `--cache` reuses `Examples/SpellData/scrape_cache/*.html` and will keep the pre-FoF pages.

**Template `EXPANSION_BY_IMAGE` entry:**
```python
"fof.jpg": "Favors of Fortune",  # add only after source=live shows this icon
```

**Command:**
```powershell
py -3 scripts/scrape_spell_expansions.py
```

That is **16 HTTP fetches** (one per class).

**Phase 1 record:**
- Image filename: `fof.jpg` (beta, 2026-10-11). Not in `EXPANSION_BY_IMAGE` yet
- Canonical expansion name: `Favors of Fortune`
- `LEVEL_MAX`: `130` (beta has no spell above 130; confirm on `source=live`)
- Spell level block for FoF: `126–130`
- Beta diff target: [FoF-Spell-Draft.json](FoF-Spell-Draft.json) — 359 rows, 56 Rk. III. Monk, Paladin, and Shadow Knight had no level 130 heading in that snapshot

The parser only keeps Rk. III rows, and it matches unquoted `href=spells.php?id=`. Check the script fetch, not a browser-saved copy of the page.

---

## Not a web scrape (still refresh if source updates)

### 4. Useful-spells list (Raccoo xlsx → JSON)

December plan **1.14**.

| | |
|--|--|
| **Script** | [`scripts/convert_useful_spells.py`](../scripts/convert_useful_spells.py) |
| **Input** | Manually download updated xlsx into `Examples/SpellData/` |
| **Output** | [`useful_spells.json`](../src/inventory_parser/data/useful_spells.json) |
| **Source sheet** | [Raccoo useful spells](https://docs.google.com/spreadsheets/d/1ZqUFZ-WTZvfcBfwu5g6GGEQroEwNLSfK1LMOdMHVHcA/htmlview) |

**Command:**
```powershell
py -3 scripts/convert_useful_spells.py
```

**Status:** Skip until Raccoo publishes a list for Favors of Fortune. Current file remains `SOR - Raccoo's list of useful spells.xlsx`. Convert re-run 2026-07-27 against that xlsx (612 spells / 16 classes; no catalog change).

---

## Scrape count summary

| # | What | Pages / fetches | Script | Ready? |
|---|------|-----------------|--------|--------|
| 1 | FoF R1 raid vendor | 1 new page | `build_vendor_json.py fof_r1_vendor_items.json` | Done 2026-12-01 |
| 2 | Anniversary raid (optional) | 0 or 1 | `build_vendor_json.py` | Not checked |
| 3 | Spell catalog by class | **16** | `scrape_spell_expansions.py` | Done 2026-12-01 |
| 4 | Useful spells | 0 (manual xlsx + convert) | `convert_useful_spells.py` | Skipped — no FoF xlsx |

**Minimum for launch day:** scrapes **1** and **3**. Add **2** if there is an anniversary set; add **4** when Raccoo’s list is updated.

---

## Already captured (diff at launch — do not ship)

These files are not loaded by the app and are not outputs of the scripts above.

| Draft | Captured | Launch check |
|---|---|---|
| [FoF-Armor-Draft.json](FoF-Armor-Draft.json) | 2026-10-11 names; 2026-10-12 stats. 560 group/raid armor pieces | Diff `item_id`, `name`, and `stats` against the logged-in item pages. Anonymous item pages hide beta stats. Required level 130; group purity 50; raid purity 75 |
| [FoF-Spell-Draft.json](FoF-Spell-Draft.json) | 2026-10-11 beta search, 16 classes | Diff against the same class URLs with `source=live` before scrape **3**. Expect `fof.jpg` and levels 126–130 |
| [FoF-Vendor-Draft.json](FoF-Vendor-Draft.json) | 2026-11-20 in-game costs + Firefox EQ Resource ids. 88 rows (finished / ore / T1 container / spell rune) | Diff costs and ids against live `raidvendor.php` before scrape **1**. Finished list may be incomplete. Spell rune costs were not on the screenshot |

## Do not retarget these searches

| Search | Status | Leave production on |
|---|---|---|
| [Type 5 `searchid=519280`](https://items.eqresource.com/itemsearch.php?searchid=519280) | 21 finished augs at launch | Now `TYPE5_CATALOG_URL` in [`type5_augs/recommend.py`](../src/inventory_parser/type5_augs/recommend.py) |
| [Type 7/8 `searchid=519279`](https://items.eqresource.com/itemsearch.php?searchid=519279) | 22 finished augs at launch | Read at report time by [`slot2_augs/fof_type7.py`](../src/inventory_parser/slot2_augs/fof_type7.py) |

## Not scrapes (gather by hand — needed but separate)

These are **in-game / EQ Resource inspection**, not scraper runs. See Phase 1 in the December plan:

- **1.1** Identity — Favors of Fortune / FoF / fof / FOF (official; site map in the December plan)
- **1.5** Spell rune turn-in names — `{Tier} Artful Strategem` (Minor–Glowing; ids `160695`–`160699`). Level band still open. Not in [`spell_rune_inventory.json`](../src/inventory_parser/data/spell_rune_inventory.json) yet
- **1.6** Gear tier subtitle keywords — 560 armor ids, names, and stats are in the armor draft; do not edit [`gear_tiers.py`](../src/inventory_parser/gear_tiers.py) yet
- **1.6** Tradeskill exclusion patterns — `Gilded` + suffix list from the vendor draft (separate from matrix Tradeskill tags on Mirrored Coins / Gilded Thorns wearable armor)
- **1.7** Unmade bag mats / containers — `Forlorn … Armor of Veiled Whispers` + `Gilded` mats / essences in the vendor draft; do not edit [`unmade_gear.py`](../src/inventory_parser/unmade_gear.py) yet
- **1.8** Achievement section header → [`achievement_parser.py`](../src/inventory_parser/achievement_parser.py)
- **1.9–1.13** Colors, Vanquisher, EXPAC maps (`fof` observed, code unchanged), Heroic AA (base `3400`), Raid BiS source

---

## When to run

| When | Action |
|------|--------|
| **Now (beta prep)** | Armor, beta-spell, and vendor-cost drafts are saved. Do not scrape. Do not edit production code |
| **Vendor page lists `items.php` links, and spell search is `source=live`** | Diff the two drafts. Fill 1.2 skip rules. Add `fof.jpg` only after a live row shows it. Then scrapes **1** and **3** (add the `PAGES` entry first). Add **2** only if 1.3 is not N/A |
| **+1–3 days** | Patch skip rules / regex from real bags (re-scrape only if vendor pages change) |
| **When Raccoo updates** | Convert **4** |

---

## Launch-day command sequence

After Phase 1 values are filled and code prep is done:

```powershell
py -3 scripts/build_vendor_json.py
py -3 scripts/scrape_spell_expansions.py
# only if xlsx updated:
py -3 scripts/convert_useful_spells.py
```

Spell scrape **3** is without `--cache`. Add `"fof.jpg": "Favors of Fortune"` before that command, and only after a live class page shows the icon.

Then continue with Phase 3–4 in [`December-2026-Expansion-Update.md`](December-2026-Expansion-Update.md).
