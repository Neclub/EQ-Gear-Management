<p align="center">
  <img src="https://neclub.github.io/EQ-Gear-Management/img/eqgm-title-bar.png" alt="EQ Gear Management" width="100%">
</p>

# Spells

> [!NOTE]
> **In short:** which Rk. III spells each character is missing, how many runes of each tier that takes per expansion, which curated "useful" spells are still unbought, and what runes you already have banked.

**On this page:** [Missing Runes](#missing-runes) · [Missing Spells](#missing-spells) · [Missing Useful Spells](#missing-useful-spells) · [Rune Inventory](#rune-inventory)

Spell and rune tabs use **MissingSpells** files. **Rune Inventory** also reads bags from inventory files. Spell names link to [EQ Resource spells](https://spells.eqresource.com).

These tabs are included automatically when matching MissingSpells files are loaded. The report keeps the [[Setup Screen]] **Gear up to** expansion and older content only (newer spell expansions are omitted). CLI users can skip spell tabs with `--no-spells`.

**F2P** gear mode (under [[Setup Screen]] **Gear options**) lists only never-purchased Rank 1 spells on Missing Spells / Useful Spells and omits Missing Runes.

---

## Missing Runes

How many Minor / Lesser / Median / Greater / Glowing runes each character still needs, grouped by the **spell expansion** each missing Rk. III spell comes from:

| Expansion | Rk. III rune item |
|-----------|-------------------|
| Laurion's Song (LS) | `{Tier} Emblem of the Forge` |
| The Outer Brood (ToB) | `Energized {Tier} Engram` |
| Shattering of Ro (SoR) | `{Tier} Mirrorshard of Relic` |
| Favors of Fortune (FoF) | `{Tier} Artful Strategem` |

`{Tier}` = Minor, Lesser, Median, Greater, or Glowing (one per spell level). Each expansion gets its own matrix on the **Missing Runes** sheet and HTML tab — a character missing both LS and ToB spells at level 123 shows separate LS and ToB rune counts. In HTML, KPI cards summarize total runes needed, characters needing runes, the top needed tier, and how many needed runes that character already has in bags. Expansion cards collapse. **Sort** reorders character columns (roster, name, class, or most missing); **Expansion** narrows to one expansion. Hover a need-count pill to see the missing spells behind that number. Next to each needed count, a bag chip shows how many matching runes that character already has. Runes are no-drop, so bag stock is counted per character rather than as a team total.

---

## Missing Spells

Every missing **Rk. III** spell at levels 121–130, including missing **Rk. II** and spells that were **never purchased**, displayed as Rk. III. Columns: character, level, rune tier, **expansion**, and spell name. Never-purchased spells show a **Not Purchased** chip in HTML, or the same label after the name in Excel. HTML KPI cards count missing spells, never-purchased spells, characters affected, and the top rune tier. Click a rune-tier pill or **Not Purchased only** to narrow the table. Spell names link to [EQ Resource](https://spells.eqresource.com) (direct spell page when the catalog has an id; otherwise a name search).

**Columns:** Character · Level · Rune · Expansion · Spell

Expansion is looked up from a bundled EQ Resource catalog for levels **121–130** (levels 126–130 now include Favors of Fortune spells next to Shattering of Ro). The same level band can mix expansions — e.g. a level 123 wizard may need Laurion's Song runes for some spells and The Outer Brood runes for others. Use Excel or HTML filters on **Expansion** or **Rune type** to narrow the list.

Missing Rk. II lines and never-purchased rank 1 spells at rune-relevant levels count toward **Missing Runes** the same as Rk. III. Spells not in the catalog (gates, Mastery lines, etc.) may list with a blank expansion and are not counted on **Missing Runes**.

Older level bands (111–120) are in config but not shown until enabled in `spell_rune_bands.json`.

---

## Missing Useful Spells

Useful spells from [Raccoo’s curated list](https://docs.google.com/spreadsheets/d/1ZqUFZ-WTZvfcBfwu5g6GGEQroEwNLSfK1LMOdMHVHcA/htmlview) that still appear in each character’s MissingSpells file — **all levels**, not just 121–130.

**Columns:** Character · Level · Expansion · Spell · Current Rank · Comments

**Current Rank** is the rank already owned. The MissingSpells file lists the next rank to buy. A spell listed by name only, with no rank, is **Missing**. **Rk. II** in the log means the current rank is **Rk. I**. **Rk. III** in the log means the current rank is **Rk. II**. Rank III is the maximum, so a finished spell is not in the file.

Matching is by class (worn Chest when known, otherwise the MissingSpells filename) against the bundled useful-spell catalog. The spell name in the report is the one from the MissingSpells log, including when the curated list is off by a typo, punctuation, or line numeral. Spell names link to EQ Resource the same way as **Missing Spells**. Use Excel auto-filter or the HTML **Character** / **Expansion** dropdowns to focus on one persona. HTML KPI cards count missing useful spells, spells not owned, Rank 1 owned, and Rank 2 owned; click a rank pill to filter. Comments wrap in the HTML table. The sheet includes a credit link: **Based on "SOR - Raccoo's list of useful spells"**.

---

## Rune Inventory

On-hand raid spell rune items in **General**, **Bank**, and **Shared Bank** — no MissingSpells file required.

Five sections (NoS, LS, ToB, SoR, FoF), each with a tier × character matrix. Cells show the stack count when > 0; otherwise blank. In HTML, KPI cards count runes on hand, stocked expansions, the top holder, and matches to team needs. Expansion cards collapse. **Sort** reorders character columns (roster, name, class, or most on hand); **Expansion** narrows to one family. A **need Y** badge appears when that character still needs the same rune. Inert and Covariant Engrams are not counted (ToB uses **Energized** engrams only).

| Family | Item pattern |
|--------|----------------|
| NoS | `{Tier} Symbol of Shar Vahl` |
| LS | `{Tier} Emblem of the Forge` |
| ToB | `Energized {Tier} Engram` |
| SoR | `{Tier} Mirrorshard of Relic` |
| FoF | `{Tier} Artful Strategem` |

See also: [[In-Game Output Files]], [[HTML Report]].

---

<p align="center">
  <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Gear">← Gear</a>
  &nbsp;|&nbsp;
  <b>Next:</b> <a href="https://github.com/Neclub/EQ-Gear-Management/wiki/Augs">Augs →</a>
</p>
