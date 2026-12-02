# Expansion Update Plan

Maintainer documentation for adding a new EverQuest expansion to EQ Gear Management.

## Contents

| Document | Purpose |
|----------|---------|
| [Scrapes-Needed.md](Scrapes-Needed.md) | Concrete list of EQ Resource scrapes (and useful-spells convert) for the next expansion |
| [December-2026-Expansion-Update.md](December-2026-Expansion-Update.md) | Fill-in worksheet for Favors of Fortune (FoF): identity, remaining blanks, code touch list, validation |
| [FoF-Armor-Draft.md](FoF-Armor-Draft.md) | Beta snapshot of 560 group and raid armor ids, names, and item stats. Not loaded by the app |
| [FoF-Spell-Draft.md](FoF-Spell-Draft.md) | Beta snapshot of FoF spell rows for all 16 classes. Not loaded by the app |
| [FoF-Vendor-Draft.json](FoF-Vendor-Draft.json) | In-game raid vendor costs + EQ Resource item ids (finished, ores, T1 containers, spell runes). Not loaded by the app |

## When to use

Official name is **Favors of Fortune** (FoF / fof / FOF), EQ Resource’s 33rd expansion. Beta notes from the logged-in [fof.eqresource.com](https://fof.eqresource.com/) pages are in the December plan. Armor stats, the beta spell catalog, and the vendor-cost draft are ready for a launch diff. **Do not change production code, scrapers, or bundled JSON during beta prep.** Run scrapers only when the raid vendor lists items and spell search is `source=live`. Use [Scrapes-Needed.md](Scrapes-Needed.md) as the launch-day scrape checklist.

## Quick workflow

1. Fill in the Phase 1 checklist in the main plan doc (and the scrape URL records in Scrapes-Needed).
2. Run scrapers (`build_vendor_json.py`, `scrape_spell_expansions.py`) — see Scrapes-Needed for exact commands.
3. Update gear/rune/achievement config files.
4. Run `py -3 -m pytest` and smoke-test exports.

See the main plan for copy-paste prompts and the master checklist.
