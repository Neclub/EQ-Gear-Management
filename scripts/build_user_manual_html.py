"""Build docs/manual.html — GitHub Pages user manual for EQGM."""

from __future__ import annotations

import html
from pathlib import Path

from inventory_parser import APP_NAME, APP_NAME_SHORT, __version__

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "manual.html"


def e(text: str) -> str:
    return html.escape(text, quote=True)


def p(text: str, *, cls: str | None = None) -> str:
    c = f' class="{cls}"' if cls else ""
    return f"<p{c}>{e(text)}</p>"


def h(level: int, text: str, *, id_: str | None = None) -> str:
    attrs = f' id="{e(id_)}"' if id_ else ""
    return f"<h{level}{attrs}>{e(text)}</h{level}>"


def ul(items: list[str]) -> str:
    lis = "".join(f"<li>{item}</li>" for item in items)
    return f"<ul>{lis}</ul>"


def ol(items: list[str]) -> str:
    lis = "".join(f"<li>{item}</li>" for item in items)
    return f"<ol>{lis}</ol>"


def table(headers: list[str], rows: list[list[str]]) -> str:
    th = "".join(f"<th>{e(h)}</th>" for h in headers)
    body = []
    for row in rows:
        tds = "".join(f"<td>{cell}</td>" for cell in row)
        body.append(f"<tr>{tds}</tr>")
    return (
        '<div class="table-wrap"><table>'
        f"<thead><tr>{th}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody>"
        "</table></div>"
    )


def section(id_: str, title: str, body: str, *, level: int = 2) -> str:
    return f'<section class="doc-section" id="{e(id_)}" aria-labelledby="{e(id_)}-h">{h(level, title, id_=f"{id_}-h")}{body}</section>'


def build_body() -> str:
    parts: list[str] = []

    parts.append(
        section(
            "intro",
            "1. Introduction",
            p(
                f"{APP_NAME} ({APP_NAME_SHORT}) reads EverQuest /outputfile dumps and builds a team "
                "report so you can see gear tiers, missing spells and runes, augment upgrades, "
                "raid BiS recommendations, and achievement progress in one place."
            )
            + p("What the app produces:", cls="lead-label")
            + ul(
                [
                    "<strong>Excel workbook</strong> — dark-themed sheets for every included section",
                    "<strong>HTML report</strong> — searchable, filterable browser view with the same data (optional)",
                    "<strong>Both</strong> — default option; writes Excel and HTML side by side",
                ]
            )
            + p("Who it is for:", cls="lead-label")
            + ul(
                [
                    "EverQuest Live players and guilds tracking a roster (not TLP or progression)",
                    "Windows 10/11 with WebView2 (Microsoft Edge runtime — usually already installed)",
                    "No Python install required when using the GitHub installer",
                ]
            )
            + p(
                "Gear up to covers Favors of Fortune back through Rain of Fear.",
                cls="note",
            ),
        )
    )

    parts.append(
        section(
            "download",
            "2. Download and Install",
            ol(
                [
                    'Open <a href="https://github.com/Neclub/EQ-Gear-Management/releases">Releases</a> on GitHub.',
                    "Download <code>EQGM-install-x.y.z.msi</code> from the latest release.",
                    "Run the installer. Windows may ask for administrator permission.",
                    "The app installs under Program Files (default: <code>C:\\Program Files\\EQ Gear Management\\</code>), "
                    "adds a Start Menu shortcut, and can optionally create a Desktop icon.",
                    "Open <strong>EQ Gear Management</strong> from the Start Menu or Desktop shortcut.",
                ]
            )
            + p(
                "Installed copies check GitHub Releases when they open. If a newer version is available, "
                "a popup asks whether to install it. Choosing Yes downloads the installer, launches it, "
                "and closes EQGM so the upgrade can finish. You can also use <strong>Help → Check for Updates</strong>. "
                "Settings stay under <code>%LOCALAPPDATA%\\EQGM\\</code> across installs."
            )
            + p(
                "Uninstall from Windows Apps &amp; features removes Program Files and shortcuts only. "
                "Settings and caches under <code>%LOCALAPPDATA%\\EQGM\\</code> are kept by design."
            ),
        )
    )

    parts.append(
        section(
            "output-files",
            "3. In-Game Output Files",
            p(
                "On each character, run these chat commands in EverQuest. EQ writes the files to the root "
                "of your EverQuest folder (not the Logs subfolder)."
            )
            + table(
                ["Command", "What it creates"],
                [
                    [
                        "<code>/outputfile inventory</code>",
                        "Required — <code>Name_server-Inventory.txt</code>",
                    ],
                    [
                        "<code>/outputfile inventory CHR_Server-CLASS-Inventory.txt</code>",
                        "Optional — persona inventory (<code>Name_server-CLASS-Inventory.txt</code>). "
                        "A hotkey per persona is suggested.",
                    ],
                    [
                        "<code>/outputfile missingspells</code>",
                        "Optional — spell and rune tabs (<code>Name_server-CLASS-MissingSpells.txt</code>)",
                    ],
                    [
                        "<code>/outputfile achievements</code>",
                        "Optional — achievement tabs (<code>Name_server-Achievements.txt</code>)",
                    ],
                ],
            )
            + h(3, "3.1 Inventory files (required)")
            + p(
                "At least one file named like <code>CharacterName_server-Inventory.txt</code> "
                "(example: <code>CharN_bristle-Inventory.txt</code>). The file reflects equipped items "
                "for the active persona only. Class-tagged inventories use "
                "<code>CharacterName_server-CLASS-Inventory.txt</code>."
            )
            + h(3, "3.2 Alternate personas")
            + p(
                "Each persona’s worn gear can be its own Team Gear column when you have a separate inventory "
                "per class. Achievements and collections are shared — once per character, not per class column."
            )
            + ul(
                [
                    "<strong>Class-tagged inventories (preferred):</strong> matching "
                    "<code>…-CLASS-Inventory.txt</code> and <code>…-CLASS-MissingSpells.txt</code> files. "
                    "If any class-tagged inventory exists, the generic inventory for that character is ignored.",
                    "<strong>Generic inventory only:</strong> add the spell file for the active persona to label "
                    "the Team Gear column. Multiple spell files with only a generic inventory skips Team Gear.",
                    "<strong>Subfolders:</strong> e.g. <code>PAL/CharN_bristle-Inventory.txt</code> — same-folder "
                    "class-tagged names are preferred when available.",
                    "<strong>Class label:</strong> from the worn Chest when it can be resolved; otherwise from "
                    "filenames.",
                ]
            )
            + h(3, "3.3 Missing Spells files (optional)")
            + p(
                "Named like <code>CharacterName_server-CLASS-MissingSpells.txt</code>. Place them next to "
                "inventories or in a <code>SpellData</code> subfolder. Never-purchased rank 1 and missing "
                "Rk. II are treated as missing Rk. III. You still need at least one inventory file."
            )
            + h(3, "3.4 Achievement files (optional)")
            + p(
                "Named like <code>CharacterName_server-Achievements.txt</code>. Place them next to inventories "
                "or in an <code>AchievementData</code> subfolder. Named by character only (no class segment)."
            ),
        )
    )

    parts.append(
        section(
            "getting-started",
            "4. Getting Started — Generate a Report",
            ol(
                [
                    "Open EQ Gear Management.",
                    "Click <strong>EQ Folder</strong> and pick the root of your EverQuest folder; select characters. "
                    "Each row shows dump age; ages of 7 days or more are highlighted.",
                    "Drag names in <strong>Team characters</strong> to set column order if you want.",
                    "Choose <strong>Gear up to</strong> under Expansion if you are working on an older expansion "
                    "(defaults to Favors of Fortune). Under <strong>Gear options</strong>, pick Raid (default), "
                    "Group, or F2P BiS.",
                    "Optionally customize <strong>Gear tier colors</strong> and <strong>Theme</strong>.",
                    "Use <strong>Browse…</strong> under Output folder to pick where to save. The file is always "
                    "named <code>{Server}_Team Inventory.xlsx</code> (or <code>{Character}_…</code> for one character).",
                    "Choose <strong>Excel</strong>, <strong>HTML</strong>, or <strong>Both</strong>, then click "
                    "<strong>Generate Report</strong>. While a report is running you can click <strong>Cancel</strong>.",
                ]
            )
            + p(
                "When HTML is included, the report opens in your default browser. The setup screen stays open. "
                "The first generate (and after Clear Cache) may download the shared catalog cache from GitHub, "
                "then fetches true misses from EQ Resource. If Excel already has the file open, the app saves as "
                "<code>Team Inventory_1.xlsx</code>, etc."
            )
            + """
            <figure class="screenshot">
              <div class="screenshot-frame">
                <img src="img/eqgm-setup.png" alt="EQ Gear Management setup screen" width="720" height="480">
              </div>
              <figcaption>EQGM setup screen — roster, Expansion, and output format</figcaption>
            </figure>
            """,
        )
    )

    parts.append(
        section(
            "setup",
            "5. Setup Screen",
            table(
                ["Area", "Contents"],
                [
                    ["Left", "Team characters roster with class icons; EQ Folder below the list"],
                    ["Right (top)", "Expansion — Gear up to dropdown; Gear options — Raid / Group / F2P BiS"],
                    [
                        "Right (middle)",
                        "Gear tier colors; Aug options / Advanced weights when inventories are loaded "
                        "and Gear-up-to is Laurion’s Song or later",
                    ],
                    [
                        "Right (bottom)",
                        "Output folder and Browse…; Up / Down / Remove / Clear",
                    ],
                    ["Footer", "Status line; Excel / HTML / Both chips; Cancel while generating; Generate Report"],
                ],
            )
            + p(
                "<strong>Theme</strong> (top right) restyles the setup screen and is saved for next launch. "
                "HTML report Theme is separate (chosen in the report). Gear tier colors stay the same in every theme."
            )
            + h(3, "5.1 Expansion (Gear up to)")
            + p(
                "Choose the expansion you are working toward (Favors of Fortune through Rain of Fear). "
                "The report includes that expansion and older content for spells, runes, achievements, "
                "Raid BiS, Type 7/8, Type 18/19, Unmade Gear, and gear “current” coloring. "
                "Inventory-truth views still show what you have equipped."
            )
            + h(3, "5.2 Gear tier colors &amp; Aug options")
            + p(
                "Click a swatch to change the five Team Gear / Gear T-Level bucket colors. "
                "<strong>Reset to default</strong> restores the built-in palette. When Aug options appear: "
                "<strong>Include Anniversary augs</strong> (off by default) and <strong>Advanced weights</strong> "
                "(single-character roster)."
            )
            + h(3, "5.3 Gear options")
            + p(
                "Choose Raid (default), Group, or F2P "
                "for BiS recommendations. Raid uses raid T1/T2 armor and jewelry. Group uses the shared "
                "group catalogs. F2P uses those catalogs but skips Prestige items and lists Rank 1 spells only. "
                "Group and F2P hide raid-coin boxes and omit Missing Ores."
            )
            + h(3, "5.4 Output &amp; tips")
            + ul(
                [
                    "Default save: <code>Downloads\\{Server}_Team Inventory.xlsx</code>.",
                    "Output format choice is remembered.",
                    "Dump ages of 7 days or more are highlighted in the folder picker and roster.",
                    "While a report is running, <strong>Cancel</strong> stops it.",
                    "If export fails, details are in <code>%LOCALAPPDATA%\\EQGM\\last_report.log</code>.",
                    "Whole raid in one folder works — everyone copies output files into the same directory.",
                    "SpellData / AchievementData subfolders are found automatically.",
                ]
            ),
        )
    )

    parts.append(
        section(
            "gear",
            "6. Gear",
            p(
                "From inventory files. Item names and T-codes link to EQ Resource when IDs are present. "
                "In HTML, hover a Team Gear name, T-code, or Raid BiS equipped/recommended item for an inspect card. "
                "Team Gear, Gear T-Level, and equipped Raid BiS cards show the equipped aug icon and name in each socket."
            )
            + h(3, "6.1 Team Gear")
            + ul(
                [
                    "One column per character, one row per equipped slot (visible first, then non-visible).",
                    "Colors show tier bucket — same rules as Gear T-Level.",
                    "Evolver bucket (purple by default) = Evolver special augment slot.",
                    "HTML cells show the item icon, wrapping name, and a T-code tag. Column headers show dump age, caught-up / equipped counts, and a color bar.",
                    "HTML Focus, Sort, and the footer legend can dim slots that already match.",
                    "HTML inspect cards show currently equipped aug icon and name in each filled socket.",
                    "After the first generate for a team, HTML Team Gear can show a "
                    "<strong>Changes since YYYY-MM-DD</strong> card with gear swaps and missing-count deltas.",
                ]
            )
            + h(3, "6.2 Gear T-Level")
            + p(
                "Same layout as Team Gear; cells show equipped tier codes. In HTML, Focus, Sort, dump-age headers, "
                "and the clickable legend apply. Search matches item names or T-codes. A Needs column plus footer "
                "totals show who is still below current tier."
            )
            + table(
                ["Cell value", "Meaning"],
                [
                    ["(blank)", "Empty slot"],
                    ["FOF-R2", "Favors of Fortune R2 (Gilded Thorns)"],
                    ["FOF-R1", "Favors of Fortune R1 (Veiled Whispers)"],
                    ["SOR-R2", "Shattering of Ro R2 (Resonant Fracture)"],
                    ["Evolver", "Evolver item (includes FoF Cloaks of Fortune's Fool)"],
                    ["FOF-G3, TOB-R2, LS-G2, …", "Expansion + group/raid tier"],
                    ["???", "Equipped but not recognized after lookup"],
                ],
            )
            + table(
                ["Default color", "When Gear up to is FoF", "Older expansion selected"],
                [
                    ["Green", "FOF-R2 (current raid)", "That expansion’s *-R2"],
                    ["Yellow", "FOF-R1", "That expansion’s *-R1"],
                    ["Orange", "Previous expansion (SOR-*)", "Expansion before the selection"],
                    ["Red", "Lower tier / unknown (???)", "Lower tier / unknown (???)"],
                    ["Purple", "Evolver", "Evolver"],
                ],
            )
            + p(
                "The table above is for <strong>Raid</strong> under Gear options. Group and F2P change "
                "the buckets (examples with Gear up to FoF):"
            )
            + table(
                ["Default color", "Group", "F2P"],
                [
                    ["Green", "FOF-G3 or any FOF raid tier", "Any FOF-* tier (F2P cannot go past it)"],
                    ["Yellow", "FOF-G2", "SOR-G3"],
                    ["Orange", "FOF-G1", "Other SOR-* tiers"],
                    ["Red", "Older gear / unknown (???)", "Older gear / unknown (???)"],
                    ["Purple", "Evolver", "Evolver"],
                ],
            )
            + h(3, "6.3 Unmade Gear")
            + p(
                "Craft mats and T1 containers still in General bags. Personas sharing a name are listed once "
                "without a class. Duplicate mats stay as separate rows. Bag stock is not subtracted from Missing Ores."
            )
            + h(3, "6.4 Raid BiS / Group BiS / F2P BiS")
            + p(
                "Gear options chooses the catalog. Raid uses T1/T2 armor and jewelry for the selected "
                "Gear up to expansion vs equipped gear. Group uses group-content gear. F2P uses the group "
                "catalog and skips Prestige items. All catalogs are "
                "scored with class/slot weights. Only items that class can wear are recommended. "
                "MAG/BST/NEC keep a pet-focus ear ranked by Enhanced Minion. Ears also compete with the "
                "previous expansion when those score higher (vendor tip uses that expansion’s currency). "
                "A catalog Evolver for a slot outranks current-expansion T2. A worn Evolver stays until a newer "
                "same-slot Evolver is available (magenta gem on hover). When a finger wears an Evolver and no "
                "catalog Evolver ring exists, the other finger gets the best ring and the Evolver finger is left as-is. "
                "Evolver slots are skipped for coin purchases."
            )
            + ul(
                [
                    "<strong>Waist:</strong> HTML dropdown of three best raid belts (Overdrive Punch, "
                    "Treaded Boon of Potential, Crippling Slicer). Excel shows the class-weighted default.",
                    "<strong>Raid coins (HTML, Raid mode):</strong> enter coins to highlight Best Purchase; multiple "
                    "affordable upgrades rank as 1st / 2nd / 3rd by stats per coin. Group and F2P hide raid-coin boxes.",
                    "<strong>HTML:</strong> paperdoll (green = already BiS, gold = upgrade, purple = Evolver kept) plus scored-slot table. "
                    "Equipped inspect cards show currently equipped augs in their sockets. T1/T2 badges, colored stat changes, and coin amounts appear on the table.",
                    "<strong>Excel:</strong> current item, recommended item, tier, vendor cost, stat changes.",
                ]
            )
            + h(3, "6.5 Missing Ores")
            + p(
                "Character × ore matrix of raid-vendor ores still needed for Raid BiS upgrades. "
                "Evolver slots are excluded from counts. Waist ore is omitted when a T2 ore belt is already equipped. "
                "Shown in Raid mode only."
            ),
        )
    )

    parts.append(
        section(
            "spells",
            "7. Spells",
            p(
                "From MissingSpells files (Rune Inventory also reads bags). Keeps Gear up to and older content only."
            )
            + h(3, "7.1 Missing Runes")
            + table(
                ["Expansion", "Rk. III rune item"],
                [
                    ["Laurion's Song (LS)", "{Tier} Emblem of the Forge"],
                    ["The Outer Brood (ToB)", "Energized {Tier} Engram"],
                    ["Shattering of Ro (SoR)", "{Tier} Mirrorshard of Relic"],
                    ["Favors of Fortune (FoF)", "{Tier} Artful Strategem"],
                ],
            )
            + p(
                "Minor / Lesser / Median / Greater / Glowing per expansion. HTML KPI cards summarize runes needed "
                "and bag coverage. Expansion cards collapse. Sort reorders columns; Expansion filter narrows the view. "
                "Hover a need-count pill to see the missing spells behind that number. A bag chip next to each needed "
                "count shows how many matching runes that character already has."
            )
            + h(3, "7.2 Missing Spells")
            + p(
                "Missing Rk. III at levels 121–130 (including never purchased). Columns: Character · Level · "
                "Rune · Expansion · Spell. Never-purchased spells show a Not Purchased label. HTML KPI cards and "
                "a Not Purchased only filter sit above the table."
            )
            + h(3, "7.3 Missing Useful Spells")
            + p(
                "Raccoo’s useful list still in the MissingSpells file (all levels). "
                "<strong>Current Rank</strong> is the rank already owned; the log lists the next rank to buy. "
                "HTML KPI cards and rank pills can filter the table."
            )
            + h(3, "7.4 Rune Inventory")
            + p(
                "Raid runes on hand in General, Bank, and Shared Bank (NoS / LS / ToB / SoR / FoF). "
                "No MissingSpells file required. HTML KPI cards summarize stock; Sort can put the character "
                "with the most runes first. Inert/Covariant Engrams are not counted."
            ),
        )
    )

    parts.append(
        section(
            "augs",
            "8. Augs",
            p("Included automatically when inventories are loaded. Catalogs cache under %LOCALAPPDATA%\\EQGM\\.")
            + h(3, "8.1 Type 7/8 Augs")
            + p(
                "Recommendations for type 7/8 holes vs EQ Resource catalog. Class weights: tanks AC→HDex; "
                "melee HDex; priests HWis; INT casters Spell Damage; DRU Spell Damage then HWis. "
                "Velium Empowered Gem of Freezing is kept if equipped. Velium Infused Gem of Striking in Range "
                "is left alone with a remove-if-wanted note. Slot recommendations compare Current "
                "to Upgrade to; Move from badges show when an aug should relocate. FoF Type 7 list is merged "
                "with lore-safe rules (AppData catalog snapshots preferred at generate time). "
                "In HTML, hover Current, Upgrade to, Need to farm, or Ranked reference aug names "
                "for an inspect card. Aug cards show Fits sockets: instead of gear socket wells."
            )
            + h(3, "8.2 Type 5 Augs")
            + p(
                "Equipped type 5 augs and Empty holes; expansion + heroic stats. Vanquisher rewards use short "
                "labels (Vanq ToL, Vanq FoF, …). Recommended column uses focus stat (HDex / HInt / HWis) "
                "with Lore-once rules. No upgrade suggestions for Vanquisher holes. "
                "In HTML, hover an equipped or Recommended name for an inspect card. Aug cards show Fits sockets instead of gear socket wells."
            )
            + h(3, "8.3 Type 18/19 Augs")
            + p(
                "Per-class Primary / Optional suggestions from the Zarax cheat sheet. Unused Fortifications "
                "append to Optional; Enhancements under Filler. Anniversary picks (Jubilation / Enduring Harmony) "
                "are marked with non-anniversary Alternatives. HTML Suggestions view shows Owned + slot chips; "
                "Full catalog view also available."
            ),
        )
    )

    parts.append(
        section(
            "quests",
            "9. Quests and Achievements",
            p(
                "From achievement files. Gear up to and older content only. Personas share one achievement file."
            )
            + h(3, "9.1 Missing Collections")
            + p(
                "Incomplete collection items with zone, progress, and Char Has. In HTML, hover Collection for "
                "drop location; click a missing item name to copy it. Stalking Fear is omitted."
            )
            + h(3, "9.2 Quests")
            + p(
                "Unfinished Mercenary and Partisan zone lines. HTML cards with checklists. Filters: Character, "
                "Expansion, Zone."
            )
            + h(3, "9.3 Raid Achievements")
            + p(
                "Incomplete raid event objectives under Conqueror lines. Filters: Character, Expansion, Event."
            )
            + h(3, "9.4 Hunters")
            + p(
                "Incomplete zone hunter kill lists (rank metas omitted). Filters: Character, Expansion, Zone."
            )
            + h(3, "9.5 Slayer")
            + p(
                "Megadeath checklist: A Force of Nature, Highly Decorated, Progressive. Completed Megadeath "
                "still listed."
            )
            + h(3, "9.6 Tradeskills")
            + p(
                "Levels from completed Skill (N) achievements — milestones, not live skill. Always listed: "
                "Baking, Blacksmithing, Brewing, Fishing, Fletching, Jewelcrafting, Pottery, Tailoring, Research. "
                "Special when present: Alchemy, Tinkering, Poisonmaking."
            )
            + h(3, "9.7 Heroic AA")
            + p(
                "Hero's Fortitude / Resolution / Vitality ranks. HTML totals banner and F / R / V chips. "
                "Character filter shows that character’s totals."
            )
            + h(3, "9.8 Achievement Summary")
            + p("Completed vs incomplete counts per section, with completion percentage."),
        )
    )

    parts.append(
        section(
            "html-report",
            "10. HTML Report",
            p(
                "Saved as <code>{prefix}_Team_Inventory.html</code>. Opens in your default browser. "
                "The sidebar shows the EQGM version and character count under Team Inventory Report; "
                "hover that title for the generation date. The main area uses an EQGM title banner that "
                "links to the GitHub repo."
            )
            + ul(
                [
                    "<strong>Sidebar:</strong> Theme menu, collapsible Gear / Spells / Augs / Quests &amp; "
                    "Achievements groups, Character filter chips with dump age. Hover a chip for the inventory dump time. "
                    "Use the panel button left of the title "
                    "banner to hide or show the sidebar (remembered in the browser).",
                    "<strong>Toolbar:</strong> Search, Visible slots, Focus on gear tabs, Character / Expansion / Zone / Event / "
                    "Rune type / Sort filters as appropriate per section. The footer legend on Team Gear and Gear T-Level "
                    "can focus one tier bucket.",
                    "Empty sections are omitted (same rules as Excel). Filtered-empty views show a clearer empty state.",
                    "Hover a Team Gear name, T-code, Raid BiS item, Type 7/8 Current / Upgrade to / Need to farm / Ranked reference aug, or Type 5 equipped / Recommended name for an inspect card. Team Gear, Gear T-Level, and equipped Raid BiS cards show equipped augs in their sockets.",
                    "Missing Runes, Missing Spells, Missing Useful Spells, and Rune Inventory show KPI cards. Hover a Missing Runes need-count pill to see the spells behind that number.",
                    "After the first generate for a team, Team Gear can show a Changes since YYYY-MM-DD card "
                    "with gear swaps and missing-count deltas.",
                    "If HTML looks outdated after an app update, regenerate the report.",
                ]
            ),
        )
    )

    parts.append(
        section(
            "excel",
            "11. Excel Workbook",
            p(
                "Dark theme on every sheet. Sheets mirror the HTML sections and are omitted when empty. "
                "Many sheets support AutoFilter. Hover T-Level cells for the item name."
            )
            + ul(
                [
                    "Gear: Team Gear, Gear T-Level, Unmade Gear, Raid BiS, Missing Ores",
                    "Spells: Missing Runes, Missing Spells, Missing Useful Spells, Rune Inventory",
                    "Augs: Type 7/8 sheets, Type 5, Type 18-19 Augs + Catalog",
                    "Quests &amp; Achievements: Collections, Quests, Raids, Hunters, Slayer, Tradeskills, "
                    "Heroic AA, Summary",
                ]
            ),
        )
    )

    parts.append(
        section(
            "help-menu",
            "12. Help Menu, Updates, and Cache",
            ul(
                [
                    "<strong>User Manual…</strong> — opens this page in your browser.",
                    "<strong>Gear tier colors…</strong> — legend with your custom palette.",
                    "<strong>Check for Updates…</strong> — downloads and runs the installer when you choose Yes.",
                    "<strong>Clear Cache…</strong> — deletes catalog/item/icon caches; next generate re-seeds from GitHub.",
                    "<strong>View last report log…</strong> — opens <code>last_report.log</code>.",
                    "<strong>About EQGM…</strong> — version; Website opens the product page.",
                ]
            ),
        )
    )

    parts.append(
        section(
            "troubleshooting",
            "13. Troubleshooting",
            table(
                ["Problem", "What to do"],
                [
                    [
                        "“Add at least one *-Inventory.txt”",
                        "Spell files alone are not enough — add inventory files.",
                    ],
                    [
                        "GUI blank or fails to start",
                        'Install the <a href="https://developer.microsoft.com/en-us/microsoft-edge/webview2/">WebView2</a> runtime.',
                    ],
                    [
                        "Spell / achievement tabs empty",
                        "Confirm filenames match the patterns above and character/server names align.",
                    ],
                    [
                        "Aug options hidden",
                        "No inventories loaded, or Gear up to is older than Laurion’s Song.",
                    ],
                    [
                        "Permission denied / save failed",
                        "Close the workbook in Excel and try again.",
                    ],
                    [
                        "Generate Report error",
                        "Read the dialog; check <code>last_report.log</code> for details.",
                    ],
                    [
                        "Generate seems stuck or started by mistake",
                        "Click Cancel next to Generate Report.",
                    ],
                    [
                        "Dump age pills are amber",
                        "Those output files are 7 days old or older. Re-run the in-game commands, then generate again.",
                    ],
                    [
                        "Stale catalog / aug / Raid BiS data",
                        "Help → Clear Cache, then Generate Report.",
                    ],
                    [
                        "Update download fails",
                        "Check network access to GitHub, or download the installer from Releases manually.",
                    ],
                    [
                        "Uninstall left settings behind",
                        "By design. Delete <code>%LOCALAPPDATA%\\EQGM\\</code> for a clean slate.",
                    ],
                ],
            ),
        )
    )

    parts.append(
        section(
            "settings",
            "14. Where Settings Are Stored",
            p("All user settings and caches live under <code>%LOCALAPPDATA%\\EQGM\\</code>, including:")
            + ul(
                [
                    "Last Gear up to, Theme, output format, Gear options, and Gear tier colors",
                    "Catalog and item-page caches",
                    "<code>last_report.log</code> from the most recent Generate Report",
                    "<code>report_snapshots\\</code> used for the HTML Changes since card",
                ]
            )
            + p("These persist across installs and upgrades. Uninstall does not remove this folder."),
        )
    )

    parts.append(
        section(
            "links",
            "License and links",
            p("Apache License 2.0.")
            + ul(
                [
                    '<a href="https://github.com/Neclub/EQ-Gear-Management/releases">Releases</a>',
                    '<a href="index.html">Product page</a>',
                    '<a href="changelog.html">Changelog</a>',
                    '<a href="https://github.com/Neclub/EQ-Gear-Management/wiki">Wiki</a>',
                    '<a href="EQGM-User-Manual.docx">Download Word manual (.docx)</a>',
                ]
            ),
        )
    )

    return "\n".join(parts)


def build() -> Path:
    toc = [
        ("intro", "1. Introduction"),
        ("download", "2. Download and Install"),
        ("output-files", "3. In-Game Output Files"),
        ("getting-started", "4. Getting Started"),
        ("setup", "5. Setup Screen"),
        ("gear", "6. Gear"),
        ("spells", "7. Spells"),
        ("augs", "8. Augs"),
        ("quests", "9. Quests &amp; Achievements"),
        ("html-report", "10. HTML Report"),
        ("excel", "11. Excel Workbook"),
        ("help-menu", "12. Help Menu"),
        ("troubleshooting", "13. Troubleshooting"),
        ("settings", "14. Settings"),
        ("links", "License and links"),
    ]
    toc_html = "".join(
        f'<li><a href="#{tid}">{title}</a></li>' for tid, title in toc
    )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="EQ Gear Management ({APP_NAME_SHORT}) user manual — install, in-game files, setup, Gear, Spells, Augs, Quests &amp; Achievements, HTML report, and troubleshooting.">
  <title>{e(APP_NAME_SHORT)} User Manual — {e(APP_NAME)}</title>
  <link rel="icon" type="image/png" href="img/eqgm-icon.png">
  <link rel="apple-touch-icon" href="img/eqgm-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&amp;display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #0a0f1e;
      --panel: #141820;
      --panel-hover: #1a2030;
      --text: #d1d5dd;
      --muted: #8b93a7;
      --accent: #3b6fd4;
      --link: #8cb4ff;
      --border: #2a3140;
      --gold: #c9a84c;
      --gold-soft: rgba(201, 168, 76, 0.25);
      --thead: #1a3a5c;
      --sidebar-w: 260px;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font: 16px/1.65 "Segoe UI", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
    }}
    a {{ color: var(--link); }}
    a:hover {{ color: #a8c4ff; }}
    code {{
      font-family: Consolas, "Cascadia Mono", monospace;
      font-size: 0.9em;
      background: rgba(255,255,255,0.06);
      padding: 0.1em 0.35em;
      border-radius: 4px;
    }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 20;
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 10px 20px;
      background: rgba(10, 15, 30, 0.92);
      border-bottom: 1px solid var(--border);
      backdrop-filter: blur(8px);
    }}
    .topbar img {{ width: 36px; height: 36px; border-radius: 6px; }}
    .topbar .brand {{
      font-family: Cinzel, "Times New Roman", serif;
      font-weight: 600;
      color: var(--gold);
      text-decoration: none;
      font-size: 1.05rem;
    }}
    .topbar .brand:hover {{ color: #dfc06a; }}
    .topbar nav {{
      margin-left: auto;
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      font-size: 0.9rem;
    }}
    .topbar nav a {{ color: var(--muted); text-decoration: none; }}
    .topbar nav a:hover {{ color: var(--link); }}
    .layout {{
      display: grid;
      grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
      gap: 0;
      max-width: 1180px;
      margin: 0 auto;
      padding: 0 20px 64px;
    }}
    .toc {{
      position: sticky;
      top: 58px;
      align-self: start;
      max-height: calc(100vh - 70px);
      overflow: auto;
      padding: 24px 16px 24px 0;
      border-right: 1px solid var(--border);
    }}
    .toc h2 {{
      margin: 0 0 12px;
      font-size: 0.75rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--muted);
      font-weight: 600;
    }}
    .toc ul {{ list-style: none; margin: 0; padding: 0; }}
    .toc li {{ margin: 0; }}
    .toc a {{
      display: block;
      padding: 5px 8px;
      border-radius: 4px;
      color: var(--muted);
      text-decoration: none;
      font-size: 0.875rem;
      line-height: 1.35;
    }}
    .toc a:hover, .toc a:focus {{
      color: var(--text);
      background: var(--panel-hover);
    }}
    .content {{
      padding: 28px 0 0 32px;
      min-width: 0;
    }}
    .hero-doc {{
      margin-bottom: 28px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }}
    .hero-doc .banner {{
      display: block;
      width: 100%;
      max-height: 180px;
      object-fit: cover;
      object-position: center;
      border-radius: 8px;
      margin-bottom: 18px;
      border: 1px solid var(--border);
    }}
    .hero-doc h1 {{
      margin: 0 0 6px;
      font-family: Cinzel, "Times New Roman", serif;
      font-size: 1.85rem;
      color: var(--gold);
      font-weight: 700;
    }}
    .hero-doc .meta {{
      margin: 0;
      color: var(--muted);
      font-size: 0.95rem;
    }}
    .doc-section {{
      margin: 0 0 36px;
      scroll-margin-top: 72px;
    }}
    .doc-section h2 {{
      margin: 0 0 12px;
      font-family: Cinzel, "Times New Roman", serif;
      font-size: 1.35rem;
      color: var(--gold);
      font-weight: 600;
    }}
    .doc-section h3 {{
      margin: 22px 0 8px;
      font-size: 1.05rem;
      color: #e8ecf4;
      font-weight: 600;
    }}
    .doc-section p {{ margin: 0 0 12px; }}
    .doc-section ul, .doc-section ol {{
      margin: 0 0 14px;
      padding-left: 1.35rem;
    }}
    .doc-section li {{ margin: 0 0 6px; }}
    .lead-label {{
      font-weight: 600;
      color: #e8ecf4;
      margin-bottom: 4px !important;
    }}
    .note {{
      color: var(--muted);
      font-size: 0.95rem;
    }}
    .table-wrap {{
      overflow-x: auto;
      margin: 0 0 16px;
      border: 1px solid var(--border);
      border-radius: 8px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
    }}
    th, td {{
      padding: 10px 12px;
      text-align: left;
      vertical-align: top;
      border-bottom: 1px solid var(--border);
    }}
    th {{
      background: var(--thead);
      color: #fff;
      font-weight: 600;
      white-space: nowrap;
    }}
    tr:last-child td {{ border-bottom: none; }}
    tbody tr:nth-child(even) td {{ background: rgba(255,255,255,0.02); }}
    .screenshot {{ margin: 16px 0 8px; text-align: center; }}
    .screenshot-frame {{
      display: inline-block;
      max-width: 100%;
      padding: 8px;
      border: 1px solid var(--gold);
      border-radius: 8px;
      background: #05050a;
      box-shadow: 0 0 0 1px var(--gold-soft), 0 12px 32px rgba(0,0,0,0.4);
    }}
    .screenshot-frame img {{
      display: block;
      max-width: 100%;
      height: auto;
      border-radius: 4px;
    }}
    figcaption {{
      margin-top: 10px;
      font-size: 0.875rem;
      color: var(--muted);
    }}
    footer.doc-foot {{
      margin-top: 24px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
      color: var(--muted);
      font-size: 0.875rem;
      text-align: center;
    }}
    .toc-toggle {{
      display: none;
      margin-left: auto;
      background: var(--panel);
      border: 1px solid var(--border);
      color: var(--text);
      border-radius: 6px;
      padding: 6px 12px;
      font: inherit;
      cursor: pointer;
    }}
    @media (max-width: 900px) {{
      .layout {{
        grid-template-columns: 1fr;
        padding: 0 16px 48px;
      }}
      .toc {{
        position: static;
        max-height: none;
        border-right: none;
        border-bottom: 1px solid var(--border);
        padding: 16px 0;
        display: none;
      }}
      .toc.open {{ display: block; }}
      .toc-toggle {{ display: inline-block; }}
      .content {{ padding: 20px 0 0; }}
      .topbar nav .hide-sm {{ display: none; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ scroll-behavior: auto !important; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="index.html"><img src="img/eqgm-icon.png" alt="" width="36" height="36"> {e(APP_NAME_SHORT)}</a>
    <nav>
      <a class="hide-sm" href="index.html">Product page</a>
      <a class="hide-sm" href="changelog.html">Changelog</a>
      <a href="https://github.com/Neclub/EQ-Gear-Management/releases">Download</a>
    </nav>
    <button type="button" class="toc-toggle" id="tocToggle" aria-expanded="false">Contents</button>
  </header>

  <div class="layout">
    <nav class="toc" id="toc" aria-label="Manual contents">
      <h2>Contents</h2>
      <ul>{toc_html}</ul>
    </nav>

    <main class="content" id="main">
      <header class="hero-doc">
        <img class="banner" src="img/eqgm-banner.png" alt="EQ Gear Management">
        <h1>User Manual</h1>
        <p class="meta">{e(APP_NAME)} · Version {e(__version__)} · EverQuest Live</p>
      </header>

      {build_body()}

      <footer class="doc-foot">
        <p>&copy; <span id="year"></span> EQGM · Apache License 2.0</p>
      </footer>
    </main>
  </div>

  <script>
    document.getElementById("year").textContent = new Date().getFullYear();
    const toc = document.getElementById("toc");
    const btn = document.getElementById("tocToggle");
    if (btn && toc) {{
      btn.addEventListener("click", () => {{
        const open = toc.classList.toggle("open");
        btn.setAttribute("aria-expanded", open ? "true" : "false");
      }});
      toc.querySelectorAll("a").forEach((a) => {{
        a.addEventListener("click", () => {{
          if (window.matchMedia("(max-width: 900px)").matches) {{
            toc.classList.remove("open");
            btn.setAttribute("aria-expanded", "false");
          }}
        }});
      }});
    }}
  </script>
</body>
</html>
"""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(page, encoding="utf-8", newline="\n")
    return OUT_PATH


if __name__ == "__main__":
    path = build()
    print(f"Wrote {path}")
