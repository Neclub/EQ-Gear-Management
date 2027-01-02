"""Build EQGM User Manual.docx from product documentation."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from inventory_parser import APP_NAME, APP_NAME_SHORT, __version__

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "EQGM-User-Manual.docx"
BANNER = ROOT / "docs" / "img" / "eqgm-banner.png"
ICON = ROOT / "docs" / "img" / "eqgm-icon.png"
SETUP_IMG = ROOT / "docs" / "img" / "eqgm-setup.png"


def set_run_font(run, *, size=11, bold=False, color=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_heading(doc: Document, text: str, level: int = 1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = RGBColor(0x1A, 0x3A, 0x5C)
        if level == 1:
            run.font.size = Pt(18)
        elif level == 2:
            run.font.size = Pt(14)
        else:
            run.font.size = Pt(12)
    return p


def add_para(doc: Document, text: str, *, bold=False, italic=False, space_after=8):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, bold=bold)
    run.italic = italic
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    return p


def add_bullets(doc: Document, items: list[str], *, level: int = 0):
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.25 + 0.25 * level)
        p.paragraph_format.space_after = Pt(2)
        for run in p.runs:
            set_run_font(run, size=11)


def add_numbered(doc: Document, items: list[str]):
    for item in items:
        p = doc.add_paragraph(item, style="List Number")
        p.paragraph_format.space_after = Pt(2)
        for run in p.runs:
            set_run_font(run, size=11)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        run = p.add_run(h)
        set_run_font(run, size=10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

        tc = hdr[i]._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "1A3A5C")
        shd.set(qn("w:val"), "clear")
        tcPr.append(shd)

    for r_idx, row in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row):
            cells[c_idx].text = ""
            p = cells[c_idx].paragraphs[0]
            run = p.add_run(val)
            set_run_font(run, size=10)
    doc.add_paragraph()
    return table


def add_page_break(doc: Document):
    doc.add_page_break()


def configure_styles(doc: Document):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")


def build() -> Path:
    doc = Document()
    configure_styles(doc)

    section = doc.sections[0]
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

    # ---- Cover ----
    if BANNER.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(BANNER), width=Inches(6.2))

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(f"{APP_NAME} ({APP_NAME_SHORT})")
    set_run_font(run, size=26, bold=True, color=RGBColor(0x1A, 0x3A, 0x5C))

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("User Manual")
    set_run_font(run, size=18, bold=True, color=RGBColor(0x3D, 0x5A, 0x80))

    ver = doc.add_paragraph()
    ver.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = ver.add_run(f"Version {__version__}")
    set_run_font(run, size=12, color=RGBColor(0x55, 0x55, 0x55))

    blurb = doc.add_paragraph()
    blurb.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = blurb.add_run(
        "Turn EverQuest inventory output files into a team Excel workbook "
        "and optional HTML report covering Gear, Spells, Augs, and Quests & Achievements."
    )
    set_run_font(run, size=11, color=RGBColor(0x33, 0x33, 0x33))

    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = note.add_run(
        "Built for EverQuest Live only (not TLP or progression). "
        "Gear up to covers Favors of Fortune back through Rain of Fear."
    )
    set_run_font(run, size=10, color=RGBColor(0x66, 0x66, 0x66))
    run.italic = True

    if ICON.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(ICON), width=Inches(1.1))

    add_page_break(doc)

    # ---- TOC (manual outline) ----
    add_heading(doc, "Contents", 1)
    toc_items = [
        "1. Introduction",
        "2. Download and Install",
        "3. In-Game Output Files",
        "4. Getting Started — Generate a Report",
        "5. Setup Screen",
        "6. Gear",
        "7. Spells",
        "8. Augs",
        "9. Quests and Achievements",
        "10. HTML Report",
        "11. Excel Workbook",
        "12. Help Menu, Updates, and Cache",
        "13. Troubleshooting",
        "14. Where Settings Are Stored",
    ]
    for item in toc_items:
        add_para(doc, item, space_after=4)

    add_page_break(doc)

    # ---- 1. Introduction ----
    add_heading(doc, "1. Introduction", 1)
    add_para(
        doc,
        "EQ Gear Management (EQGM) reads EverQuest /outputfile dumps and builds a team "
        "report so you can see gear tiers, missing spells and runes, augment upgrades, "
        "raid BiS recommendations, and achievement progress in one place.",
    )
    add_para(doc, "What the app produces:", bold=True)
    add_bullets(
        doc,
        [
            "Excel workbook — dark-themed sheets for every included section",
            "HTML report — searchable, filterable browser view with the same data (optional)",
            "Both — default option; writes Excel and HTML side by side",
        ],
    )
    add_para(doc, "Who it is for:", bold=True)
    add_bullets(
        doc,
        [
            "EverQuest Live players and guilds tracking a roster",
            "Windows 10/11 (WebView2 / Microsoft Edge runtime — usually already installed)",
            "No Python install required when using the GitHub installer",
        ],
    )

    # ---- 2. Download ----
    add_heading(doc, "2. Download and Install", 1)
    add_numbered(
        doc,
        [
            "Open Releases on GitHub: https://github.com/Neclub/EQ-Gear-Management/releases",
            "Download EQGM-install-x.y.z.msi from the latest release.",
            "Run the installer. Windows may ask for administrator permission.",
            "The app installs under Program Files (default: C:\\Program Files\\EQ Gear Management\\), "
            "adds a Start Menu shortcut, and can optionally create a Desktop icon.",
            "Open EQ Gear Management from the Start Menu or Desktop shortcut.",
        ],
    )
    add_para(
        doc,
        "Product page: https://neclub.github.io/EQ-Gear-Management/  ·  "
        "Changelog: https://neclub.github.io/EQ-Gear-Management/changelog.html",
    )
    add_para(
        doc,
        "Installed copies check GitHub Releases when they open. If a newer version is available, "
        "a popup asks whether to install it. Choosing Yes downloads the installer, launches it "
        "(Windows may ask for administrator permission), and closes EQGM so the upgrade can finish. "
        "You can also use Help → Check for Updates. Settings stay under %LOCALAPPDATA%\\EQGM\\ across installs.",
    )
    add_para(
        doc,
        "Uninstall from Windows Apps & features removes Program Files and shortcuts only. "
        "Settings and caches under %LOCALAPPDATA%\\EQGM\\ are kept by design.",
    )

    # ---- 3. In-game files ----
    add_heading(doc, "3. In-Game Output Files", 1)
    add_para(
        doc,
        "On each character, run these chat commands in EverQuest. EQ writes the files to the root "
        "of your EverQuest folder (not the Logs subfolder).",
    )
    add_table(
        doc,
        ["Command", "What it creates"],
        [
            [
                "/outputfile inventory",
                "Required — Name_server-Inventory.txt",
            ],
            [
                "/outputfile inventory CHR_Server-CLASS-Inventory.txt",
                "Optional — persona inventory (Name_server-CLASS-Inventory.txt). A hotkey per persona is suggested.",
            ],
            [
                "/outputfile missingspells",
                "Optional — spell and rune tabs (Name_server-CLASS-MissingSpells.txt)",
            ],
            [
                "/outputfile achievements",
                "Optional — achievement tabs (Name_server-Achievements.txt)",
            ],
        ],
    )

    add_heading(doc, "3.1 Inventory files (required)", 2)
    add_para(
        doc,
        "At least one file named like CharacterName_server-Inventory.txt "
        "(example: CharN_bristle-Inventory.txt). Tab-separated text from /outputfile inventory. "
        "The file reflects equipped items for the active persona only.",
    )
    add_para(
        doc,
        "You can also write a class-tagged inventory with "
        "/outputfile inventory CHR_Server-CLASS-Inventory.txt "
        "(example: CharN_bristle-PAL-Inventory.txt).",
    )

    add_heading(doc, "3.2 Alternate personas", 2)
    add_para(
        doc,
        "EQ’s Alternate Persona system lets one character swap class while sharing bank, bags, "
        "and other data. Each persona’s worn gear can be tracked as its own Team Gear column when "
        "you have a separate inventory file per class. Achievements and collections are shared "
        "across personas — they appear once per character, not once per class column.",
    )
    add_bullets(
        doc,
        [
            "Class-tagged inventories (preferred): put CharacterName_server-CLASS-Inventory.txt "
            "files in the same folder with matching MissingSpells files. Each class file becomes "
            "its own column (e.g. CharN ( PAL ), CharN ( SHD )). If any class-tagged inventory "
            "exists for a character, the generic Inventory.txt for that character is ignored.",
            "Same folder with only a generic inventory: one inventory plus MissingSpells file(s). "
            "Add the spell file for the active persona to get a Team Gear column labeled with that class. "
            "If you add only the inventory and multiple spell files are auto-discovered, Team Gear is skipped.",
            "Subfolders: each persona’s folder can contain the standard inventory name plus its spell file "
            "(e.g. PAL/CharN_bristle-Inventory.txt). Same-folder class-tagged names are preferred when available.",
            "How class is determined: reports label each column from the worn Chest (breastplate) in that "
            "inventory file (looked up and cached). MissingSpells and class-tagged filenames still pair "
            "personas when the chest is empty or the lookup cannot name a class.",
        ],
    )

    add_heading(doc, "3.3 Missing Spells files (optional)", 2)
    add_para(
        doc,
        "Named like CharacterName_server-CLASS-MissingSpells.txt "
        "(example: Healub_bristle-CLR-MissingSpells.txt). One line per spell: level + tab + spell name. "
        "Rank 1 spells that were never purchased are listed by name only (EverQuest does not write Rk. I). "
        "EQGM treats never-purchased rank 1 and missing Rk. II as missing Rk. III.",
    )
    add_para(
        doc,
        "You can put spell files in the same folder as inventories, or in a subfolder named SpellData. "
        "You still need at least one inventory file to build the workbook.",
    )

    add_heading(doc, "3.4 Achievement files (optional)", 2)
    add_para(
        doc,
        "Named like CharacterName_server-Achievements.txt "
        "(example: Shamlub_xegony-Achievements.txt). Tab-separated text with section headers and "
        "status lines (C completed, I incomplete).",
    )
    add_para(
        doc,
        "You can put achievement files in the same folder as inventories, or in a subfolder named "
        "AchievementData. Achievement files are named by character only (no class segment); with "
        "multiple persona inventories, those tabs still list each character once.",
    )

    add_page_break(doc)

    # ---- 4. Getting started ----
    add_heading(doc, "4. Getting Started — Generate a Report", 1)
    add_para(doc, "Requirements: Windows 10/11 with WebView2 (Microsoft Edge runtime).", italic=True)
    add_numbered(
        doc,
        [
            "Open EQ Gear Management.",
            "Click EQ Folder and pick the root of your EverQuest folder; select which characters to import. "
            "Each row shows dump age; ages of 7 days or more are highlighted.",
            "Drag names in Team characters to set column order if you want.",
            "Choose Gear up to under Expansion if you are working on an older expansion "
            "(defaults to Favors of Fortune). Under Gear options, pick Raid (default), Group, or F2P BiS.",
            "Optionally customize Gear tier colors and Theme.",
            "Use Browse… under Output folder to pick where to save. The file is always named "
            "{Server}_Team Inventory.xlsx (or {Character}_… for a single character).",
            "Choose Excel, HTML, or Both, then click Generate Report. While a report is running you can click Cancel.",
        ],
    )
    add_para(
        doc,
        "Output: {Server}_Team Inventory.xlsx (and {Server}_Team_Inventory.html if HTML is included). "
        "When HTML is included, the report opens in your default browser. The setup screen stays open.",
    )
    add_para(
        doc,
        "The first generate (and after Clear Cache) may briefly download the shared catalog cache from "
        "GitHub, then only fetches true misses from EQ Resource. Item pages are saved after the first lookup. "
        "If Excel already has the file open, the app saves as Team Inventory_1.xlsx, etc.",
    )
    if SETUP_IMG.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(SETUP_IMG), width=Inches(5.8))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run("Figure: EQ Gear Management setup screen")
        set_run_font(run, size=9, color=RGBColor(0x66, 0x66, 0x66))
        run.italic = True

    add_page_break(doc)

    # ---- 5. Setup screen ----
    add_heading(doc, "5. Setup Screen", 1)
    add_para(
        doc,
        "The app uses a dark HTML interface with a split-pane setup screen.",
    )
    add_table(
        doc,
        ["Area", "Contents"],
        [
            ["Left", "Team characters roster with class icons; EQ Folder below the list"],
            [
                "Right (top)",
                "Expansion — Gear up to dropdown (defaults to the newest finished expansion); "
                "Gear options — Raid / Group / F2P BiS catalog (Raid default)",
            ],
            [
                "Right (middle)",
                "Gear tier colors; when inventories are loaded and Gear-up-to is Laurion’s Song or later, "
                "Aug options (Anniversary augs) and Advanced weights",
            ],
            [
                "Right (bottom)",
                "Output folder path and Browse…; Up / Down / Remove / Clear for the roster",
            ],
            [
                "Footer",
                "Status line; Excel / HTML / Both output chips; Cancel while generating; Generate Report",
            ],
        ],
    )
    add_para(
        doc,
        "Theme (top right, next to Help) restyles this screen. The choice is saved for the next launch. "
        "Report colors are chosen in the HTML file. Gear tier colors are separate and stay the same in every theme.",
    )

    add_heading(doc, "5.1 Add your files", 2)
    add_para(
        doc,
        "EQ Folder (under the roster) — pick the root of your EverQuest folder (not Logs); in the picker, "
        "check the characters you want (optional Server filter), then Add selected. Inventory, MissingSpells, "
        "and Achievements files are grouped per character. Each row shows dump age; ages of 7 days or more "
        "are highlighted. Hover the age pill for the file’s modified date.",
    )

    add_heading(doc, "5.2 Manage the roster", 2)
    add_bullets(
        doc,
        [
            "Drag names in Team characters — a gap opens to show where the name will land; that order is used "
            "for Excel and HTML columns (including Unmade Gear row order).",
            "Up / Down — move the selected character.",
            "Remove — take the selected character off the export list.",
            "Clear — empty the roster and start over.",
        ],
    )

    add_heading(doc, "5.3 Expansion (Gear up to)", 2)
    add_para(
        doc,
        "Choose the expansion you are working toward. Choices match expansions that have Raid BiS catalogs "
        "(Favors of Fortune through Rain of Fear; Veil of Alaris, House of Thule, and The Serpent’s Spine "
        "are omitted). That choice is treated as current: the report includes that expansion and older content "
        "only for spells, runes, achievements, Raid BiS, Type 7/8 recommendations, Type 18/19, Unmade Gear, "
        "and gear “current” coloring.",
    )
    add_para(
        doc,
        "Inventory-truth views still show what you have equipped (Team Gear, Type 5 Augs, Item Inspect). "
        "Type 5 blanks the Expansion label when an equipped aug is newer than Gear-up-to. "
        "The newest expansion (Favors of Fortune) is the default. Your last choice is saved and restored "
        "the next time you open the app.",
    )
    add_para(
        doc,
        "Spells and Achievements tabs are included automatically when matching files are found. "
        "Type 5 / 7/8 / 18/19 augs and Raid BiS are included whenever inventories are loaded.",
    )

    add_heading(doc, "5.4 Gear options", 2)
    add_para(
        doc,
        "Choose Raid (default), Group, or F2P for BiS recommendations. Raid uses raid T1/T2 armor and "
        "jewelry, with vendor coins and Missing Ores. Group uses the shared group catalogs. F2P uses those "
        "catalogs but skips Prestige items, lists Rank 1 spells only, and omits Missing Runes. Group and "
        "F2P hide raid-coin boxes and omit Missing Ores.",
    )

    add_heading(doc, "5.5 Gear tier colors", 2)
    add_para(
        doc,
        "Click a swatch to change the five Team Gear / Gear T-Level bucket colors. Your choices are saved "
        "and apply the next time you open the app and when you generate Excel or HTML reports. "
        "Reset to default restores the built-in palette. Help → Gear tier colors shows the same palette "
        "with more detail. Panel labels update when you change Gear up to.",
    )

    add_heading(doc, "5.6 Aug options", 2)
    add_para(
        doc,
        "When inventories are loaded and Gear-up-to is Laurion’s Song or later:",
    )
    add_bullets(
        doc,
        [
            "Include Anniversary augs — Gems of Distant Echoes for Type 7/8 (off by default).",
            "Advanced weights — available for a single-character roster; edit class scoring weights for that generate.",
        ],
    )
    add_para(
        doc,
        "For Night of Shadows and older, Aug options stay hidden and Anniversary augs stay off.",
    )

    add_heading(doc, "5.7 Output", 2)
    add_bullets(
        doc,
        [
            "Default save location: Downloads\\{Server}_Team Inventory.xlsx "
            "(server slug from your inventory, MissingSpells, or eqlog_* files).",
            "A single character uses that character’s name instead of the server slug.",
            "Browse… picks another folder; the file name is always the default pattern above.",
            "Excel / HTML / Both chips next to Generate Report — choice is remembered for next time.",
            "While a report is running, Cancel appears next to Generate Report; click it to stop the run.",
            "If export fails, an error dialog stays until OK. Details of the last run are in "
            "%LOCALAPPDATA%\\EQGM\\last_report.log.",
        ],
    )

    add_heading(doc, "5.8 Tips", 2)
    add_bullets(
        doc,
        [
            "Whole raid in one folder — use EQ Folder after everyone copies output files into the same directory.",
            "Spell files in SpellData — keeps the inventory folder organized; the app finds them automatically.",
            "Achievement files in AchievementData — same pattern for achievement dumps.",
            "Status bar — shows how many inventory, MissingSpells, and achievement files are loaded.",
            "Warnings — if a character has inventory but no spell file, you’ll get a message after export; "
            "the workbook still builds.",
        ],
    )

    add_page_break(doc)

    # ---- 6. Gear ----
    add_heading(doc, "6. Gear", 1)
    add_para(
        doc,
        "Gear sections come from inventory files. Excel uses a dark theme on every sheet. "
        "Item names and Gear T-Level codes link to EQ Resource when the inventory includes item IDs. "
        "In HTML, hover a Team Gear name, Gear T-Level code, or Raid BiS equipped/recommended item "
        "for an EQ Resource–style inspect card; Excel shows the item name on T-code hover. "
        "Team Gear, Gear T-Level, and equipped Raid BiS cards show the equipped aug icon and name in each socket.",
    )

    add_heading(doc, "6.1 Team Gear", 2)
    add_bullets(
        doc,
        [
            "One column per character, one row per equipped slot.",
            "Rows are grouped visible gear first, then non-visible.",
            "Colors show tier bucket — same rules as Gear T-Level.",
            "Evolver bucket (purple by default) = Evolver (special augment slot).",
            "HTML: each cell shows the item icon, wrapping name, and a T-code tag. Column headers show dump age, "
            "caught-up / equipped counts, and a color bar. Focus, Sort, and the footer legend can dim slots that already match.",
            "HTML: hover an item name for an inspect card that shows currently equipped augs in their sockets.",
            "After the first generate for a team, HTML Team Gear can show a Changes since YYYY-MM-DD card "
            "with gear swaps and missing-count deltas.",
        ],
    )

    add_heading(doc, "6.2 Gear T-Level", 2)
    add_para(
        doc,
        "Same layout as Team Gear, but cells show what tier is equipped in each slot. "
        "In HTML, Focus, Sort, dump-age headers, and the clickable legend apply, Search matches item names or T-codes, "
        "and a Needs column plus footer totals show who is still below current tier.",
    )
    add_table(
        doc,
        ["Cell value", "Meaning"],
        [
            ["(blank)", "Empty slot"],
            ["FOF-R2", "Favors of Fortune R2 (Gilded Thorns)"],
            ["FOF-R1", "Favors of Fortune R1 (Veiled Whispers)"],
            ["SOR-R2", "Shattering of Ro R2 (Resonant Fracture)"],
            ["Evolver", "Evolver item (final augment row; includes FoF Cloaks of Fortune's Fool)"],
            ["FOF-G3, SOR-R1, TOB-R2, LS-G2, etc.", "Expansion tier code (FOF/SOR/TOB/LS/NoS + G or R + number)"],
            ["???", "Equipped but not recognized after matching and EQ Resource lookup"],
        ],
    )
    add_para(doc, "Cell colors (Team Gear and Gear T-Level) follow Gear up to as if it were current:", bold=True)
    add_table(
        doc,
        ["Default color", "When Gear up to is Favors of Fortune", "When an older expansion is selected"],
        [
            ["Green", "FOF-R2 (current raid)", "That expansion’s *-R2"],
            ["Yellow", "FOF-R1", "That expansion’s *-R1 (plus ANI27 for Shattering of Ro)"],
            ["Orange", "All previous-expansion tiers (SOR-*)", "All tiers from the expansion before the selection"],
            ["Red", "Lower tier / unknown (???)", "Lower tier / unknown (???)"],
            ["Purple", "Evolver", "Evolver"],
        ],
    )
    add_para(
        doc,
        "Example: Gear up to The Outer Brood → green TOB-R2, yellow TOB-R1, orange all LS-*, "
        "red includes SOR-* and TOB-G*. The Secondary row only appears if someone had a secondary "
        "weapon on the gear sheet.",
    )
    add_para(
        doc,
        "The table above is for Raid under Gear options. Group and F2P change the buckets "
        "(examples with Gear up to Favors of Fortune):",
        bold=True,
    )
    add_table(
        doc,
        ["Default color", "Group", "F2P"],
        [
            ["Green", "FOF-G3 or any FOF raid tier", "Any FOF-* tier (F2P cannot go past it)"],
            ["Yellow", "FOF-G2", "SOR-G3"],
            ["Orange", "FOF-G1", "Other SOR-* tiers"],
            ["Red", "Older gear / unknown (???)", "Older gear / unknown (???)"],
            ["Purple", "Evolver", "Evolver"],
        ],
    )

    add_heading(doc, "6.3 Unmade Gear", 2)
    add_para(
        doc,
        "Craft materials and T1 containers sitting in General bags (FoF / SoR / ToB). "
        "Favors of Fortune T1 containers are the Forlorn … Armor of Veiled Whispers bags; "
        "T2 mats are the Gilded tradeskill items. Every recognized unmade raid item is listed; "
        "Equipped Tier is shown for context and does not hide rows. Two of the same mat in one "
        "inventory stay as separate rows. Personas (same character name, different class) share bags, "
        "so that character is listed once, without a class. Rows follow the same character order as Team Gear.",
    )

    add_heading(doc, "6.4 Raid BiS / Group BiS / F2P BiS", 2)
    add_para(
        doc,
        "Gear options chooses the catalog. Raid comparison for the selected Gear up to expansion "
        "(from EQ Resource raidvendor, raidarmor, and raidgear pages, plus FoF Cloak of Fortune's Fool "
        "evolver search): that expansion’s raid T1 and T2 armor and jewelry vs what each character is "
        "wearing. Group uses the shared group catalogs. F2P uses those catalogs but skips Prestige items. "
        "Recommendations are scored with the same class/slot weights as Type 7/8 augs. T1 can beat T2. "
        "Only items that character’s class can wear are recommended. "
        "Jewelry with no parsed class list is skipped rather than treated as Class: All.",
    )
    add_bullets(
        doc,
        [
            "MAG, BST, and NEC keep a pet-focus ear (Enhanced Minion or Summoner in the name), ranked by "
            "Enhanced Minion level only.",
            "Ears also compete with the previous Gear-up-to expansion when those score higher; those picks "
            "note Previous-expansion ear and show that expansion’s vendor currency/cost on hover.",
            "A catalog Evolver for a slot outranks current-expansion T2. A worn Evolver stays until a newer "
            "same-slot Evolver is available. A pulsing magenta gem marks an Evolver on hover.",
            "When a finger wears an Evolver and no catalog Evolver ring exists, the other finger gets the best "
            "ring and the Evolver finger is left as-is. MAG/BST/NEC pet-focus ears skip a slot that already wears an Evolver.",
            "Evolver slots are skipped when choosing coin purchases.",
            "Primary, Secondary, Ammo, and Power Source are shown on the paperdoll but not scored.",
            "Wrist items are not Lore, so both wrist slots can recommend the same bracer.",
            "An item already equipped is not suggested as BiS for a different slot.",
        ],
    )
    add_para(doc, "Waist belts:", bold=True)
    add_para(
        doc,
        "Waist is a personal choice. In HTML, Best in slot shows a dropdown of the three best-statted raid "
        "belts — one each for Overdrive Punch, Treaded Boon of Potential, and Crippling Slicer. "
        "The default is the highest class-weighted of those three; picking another updates Stat changes, "
        "the character total, and the paperdoll. Excel shows the class-weighted default and notes that "
        "Waist is a personal choice.",
    )
    add_para(doc, "Raid coins (HTML):", bold=True)
    add_para(
        doc,
        "In Raid mode, each character card has a coin box labeled with the current expansion’s raid currency "
        "(Duplicitous Mark for Favors of Fortune, Forgotten Ruined Coin for Shattering of Ro). "
        "Enter how many coins you have: the report marks the best affordable upgrade with a Best Purchase "
        "bubble. If you can afford more than one, it ranks that set by stats gained per coin as 1st, 2nd, 3rd. "
        "Evolver slots are not included in purchase picks. Hover the coin after a recommended item for vendor cost. "
        "Group and F2P hide raid-coin boxes.",
    )
    add_para(
        doc,
        "Excel: a Raid BiS sheet with current item, recommended item, tier, vendor cost/item, and stat changes. "
        "HTML: inventory-window paperdoll (green outline = already BiS, gold = upgrade, purple = Evolver kept) "
        "plus a table of every scored slot. Equipped and recommended names show T1/T2 badges; stat changes are colored; "
        "coin badges show the cost. Character names use a gold nameplate with a class badge. Hover equipped or recommended "
        "items for an EQ Resource–style inspect card. Equipped cards show currently equipped augs in their sockets.",
    )

    add_heading(doc, "6.5 Missing Ores", 2)
    add_para(
        doc,
        "Shown in Raid mode when Raid BiS is on and inventories are loaded. Character × ore matrix of the "
        "Gear-up-to expansion’s raid vendor ores (linings, clasps, fasteners, polishing cloths, etc.) still "
        "needed for Raid BiS upgrades — same layout idea as Missing Runes.",
    )
    add_bullets(
        doc,
        [
            "Each upgrade or empty scored slot whose BiS maps to a vendor ore adds 1 to that ore’s count.",
            "Paired slots (wrists, ears, fingers) share one ore row and can count up to 2.",
            "Already-BiS slots and T1 finished vendor items / Diminished containers are omitted.",
            "Waist: if a T2 ore belt is already equipped, the belt-buckle ore is omitted.",
            "Evolver slots do not add to the ore count or the Total; they show the magenta crystal.",
            "Bag stock is not subtracted — ores and mats in General bags stay on Unmade Gear.",
            "HTML: search by ore name; Sort reorders character columns. Ore names link to EQ Resource.",
        ],
    )

    add_page_break(doc)

    # ---- 7. Spells ----
    add_heading(doc, "7. Spells", 1)
    add_para(
        doc,
        "Spell and rune tabs use MissingSpells files. Rune Inventory also reads bags from inventory files. "
        "Spell names link to EQ Resource spells. These tabs are included automatically when matching "
        "MissingSpells files are loaded. The report keeps the Gear up to expansion and older content only.",
    )

    add_heading(doc, "7.1 Missing Runes", 2)
    add_para(
        doc,
        "How many Minor / Lesser / Median / Greater / Glowing runes each character still needs, "
        "grouped by the spell expansion each missing Rk. III spell comes from:",
    )
    add_table(
        doc,
        ["Expansion", "Rk. III rune item"],
        [
            ["Laurion's Song (LS)", "{Tier} Emblem of the Forge"],
            ["The Outer Brood (ToB)", "Energized {Tier} Engram"],
            ["Shattering of Ro (SoR)", "{Tier} Mirrorshard of Relic"],
            ["Favors of Fortune (FoF)", "{Tier} Artful Strategem"],
        ],
    )
    add_para(
        doc,
        "Each expansion gets its own matrix. In HTML, KPI cards summarize runes needed and bag coverage. "
        "Expansion cards collapse. Sort reorders character columns (roster, name, class, or most missing); "
        "Expansion narrows to one expansion. Hover a need-count pill to see the missing spells behind that number. "
        "A bag chip next to each needed count shows how many matching runes that character already has.",
    )

    add_heading(doc, "7.2 Missing Spells", 2)
    add_para(
        doc,
        "Every missing Rk. III spell at levels 121–130, including missing Rk. II and spells that were "
        "never purchased, displayed as Rk. III. Columns: Character · Level · Rune · Expansion · Spell. "
        "Never-purchased spells show a Not Purchased label. HTML KPI cards and a Not Purchased only filter "
        "sit above the table. Expansion is looked up from a bundled catalog "
        "for levels 121–130 (levels 126–130 can mix Favors of Fortune and Shattering of Ro). "
        "Spells not in the catalog may list with a blank expansion and are not counted on Missing Runes.",
    )

    add_heading(doc, "7.3 Missing Useful Spells", 2)
    add_para(
        doc,
        "Useful spells from Raccoo’s curated list that still appear in each character’s MissingSpells file — "
        "all levels, not just 121–130. Columns: Character · Level · Expansion · Spell · Current Rank · Comments.",
    )
    add_para(
        doc,
        "Current Rank is the rank already owned. The MissingSpells file lists the next rank to buy. "
        "A spell listed by name only is Missing. Rk. II in the log means current rank is Rk. I; "
        "Rk. III in the log means current rank is Rk. II. Matching is by class against the bundled catalog. "
        "HTML KPI cards and rank pills can filter the table. The sheet includes a credit link to Raccoo’s list.",
    )

    add_heading(doc, "7.4 Rune Inventory", 2)
    add_para(
        doc,
        "On-hand raid spell rune items in General, Bank, and Shared Bank — no MissingSpells file required. "
        "Five sections (NoS, LS, ToB, SoR, FoF), each with a tier × character matrix. Cells show the stack "
        "count when > 0. In HTML, KPI cards summarize stock, Sort can put the character with the most runes first, "
        "and Expansion narrows to one family. Inert and Covariant Engrams are not counted (ToB uses Energized engrams only).",
    )
    add_table(
        doc,
        ["Family", "Item pattern"],
        [
            ["NoS", "{Tier} Symbol of Shar Vahl"],
            ["LS", "{Tier} Emblem of the Forge"],
            ["ToB", "Energized {Tier} Engram"],
            ["SoR", "{Tier} Mirrorshard of Relic"],
            ["FoF", "{Tier} Artful Strategem"],
        ],
    )

    add_page_break(doc)

    # ---- 8. Augs ----
    add_heading(doc, "8. Augs", 1)
    add_para(
        doc,
        "Aug sections are included automatically when inventories are loaded. Anniversary augs and "
        "Advanced weights live under Setup Screen Gear tier colors. Catalogs reuse disk cache under "
        "%LOCALAPPDATA%\\EQGM\\ after the first fetch.",
    )

    add_heading(doc, "8.1 Type 7/8 Augs", 2)
    add_para(
        doc,
        "Type 7/8 (usually inventory Slot2) recommendations vs an EQ Resource catalog. Only augs that "
        "fit type 7/8 holes are recommended. Artisan's Prize is treated as owned when it appears in the "
        "inventory file. If Velium Empowered Gem of Freezing is equipped, it is kept and assigned to the "
        "legal slot with the best weighted trade-off. If Velium Infused Gem of Striking (including "
        "Complimentary) is in Range, that slot is left alone with a note to remove it if you want a "
        "suggested aug there. Favors of Fortune Type 7 augs prefer an AppData catalog snapshot at generate time.",
    )
    add_para(doc, "Scoring uses class weights:", bold=True)
    add_bullets(
        doc,
        [
            "Tanks: AC then HDex",
            "Melee: HDex",
            "Priests (CLR, SHM): HWis",
            "INT casters: Spell Damage",
            "DRU: Spell Damage first (weight 9), HWis secondary (weight 1)",
            "Override for one character under Advanced weights",
        ],
    )
    add_para(
        doc,
        "Slot recommendations compare Current to Upgrade to. BiS leaves Upgrade to blank — that hole "
        "already has the suggested aug. If a note says to move an aug to another slot, Upgrade to lists "
        "what should replace it in the hole being vacated; the destination row shows a Move from badge. "
        "When a recommended aug still needs a Focus of Fortitude or Ensanguined ore, HTML shows a Need "
        "or Have chip that links to EQ Resource.",
    )
    add_para(
        doc,
        "Favors of Fortune Type 7 augs from the EQ Resource FoF Type 7 list are merged into the catalog. "
        "Recommendations can use every lore-safe FoF aug: plain Lore items may each be used once, and only "
        "one aug from each Lore Equipped Group is kept. Remaining holes are filled from the older catalog.",
    )
    add_para(
        doc,
        "Excel adds Stat Summary, Augs, Need to Farm, Ranked Augs, and Aug Legend. "
        "HTML adds a Type 7/8 Augs section with the same cards.",
    )
    add_para(
        doc,
        "In HTML, hover a Current, Upgrade to, Need to farm, or Ranked reference aug name "
        "for an EQ Resource–style inspect card (icon, flags, stats, augs, effects). "
        "Aug cards show Fits sockets: instead of gear socket wells. "
        "Need/Have craft chips stay links to EQ Resource. Unique Type 7/8 aug pages are "
        "saved after the first lookup and reused until Help → Clear Cache.",
    )

    add_heading(doc, "8.2 Type 5 Augs", 2)
    add_para(
        doc,
        "List of what is in each type 5 hole. Empty holes show as Empty. Columns include Expansion "
        "(from EQ Resource) and heroic stats (HStr through HCha) when an aug is equipped. "
        "Vanquisher raid-achievement augs show short labels (Vanq ToL, Vanq NoS, Vanq LS, Vanq ToB, "
        "Vanq SoR, Vanq FoF) linked to the achievement page.",
    )
    add_para(
        doc,
        "A Recommended column shows the best Type 5 aug for each character’s focus stat "
        "(HDex for melee, HInt for INT casters, HWis for priests) from the EQ Resource Type 5 list. "
        "A Lore aug can only be used once — when the best is Lore it is recommended for one hole and "
        "other holes get the best non-Lore; if the best is not Lore it is recommended for every hole. "
        "Vanquisher holes get no recommendation.",
    )
    add_para(
        doc,
        "Excel: Type 5 Augs sheet. HTML: one card per character, Character filter, sortable columns, "
        "and a link to the EQ Resource Type 5 list. In HTML, hover an equipped aug name or "
        "Recommended name for an EQ Resource–style inspect card. Aug cards show Fits sockets: "
        "instead of gear socket wells.",
    )

    add_heading(doc, "8.3 Type 18/19 Augs", 2)
    add_para(
        doc,
        "Per-class Primary and Optional suggestions from the Zarax Type 18/19 cheat sheet, resolved "
        "against the EQ Resource catalog. Defense-family picks are moved to Optional. The top two unused "
        "Fortification augs from the catalog are appended to Optional. Unused Enhancement augs are listed "
        "under Filler. If a better aug exists in the same category, type, and expansion series, that pick "
        "is used.",
    )
    add_bullets(
        doc,
        [
            "Anniversary augs (Jubilation / Enduring Harmony) are marked on the item name and always get "
            "a non-anniversary Alternative. Selenelion augs are crafts, not anniversary.",
            "Non-anniversary augs show a craft (anvil) icon in HTML; click copies the name for pasting into "
            "EQ Traders or chat.",
            "Caster classes show Mana / Spell Damage instead of AC / HP.",
            "MNK, ROG, BER, BRD, BST, and RNG show HDEX / HP instead of AC / HP.",
            "HTML Suggestions view: Character select sets class; Owned when that character has the aug, "
            "with a location chip when equipped. Full catalog view keeps lore/category filters.",
            "Excel: Type 18-19 Augs (suggestions per character) and Type 18-19 Catalog.",
        ],
    )

    add_page_break(doc)

    # ---- 9. Quests ----
    add_heading(doc, "9. Quests and Achievements", 1)
    add_para(
        doc,
        "These tabs use /outputfile achievements files. They are included automatically when matching "
        "files are loaded. The report keeps the Gear up to expansion and older content only. "
        "Personas of the same character share one achievement file — rows are once per character, "
        "not per class column.",
    )

    add_heading(doc, "9.1 Missing Collections", 2)
    add_para(
        doc,
        "Every incomplete collection item: character, expansion/category, zone (from a (Zone) suffix or "
        "{Zone} Scavenger grouping), collection name, missing item, progress, which team member has the "
        "item in inventory (Char Has), and total needed. Personas share one inventory for collections. "
        "Stalking Fear (Rain of Fear) is omitted. In HTML, hover Collection for where it drops; click a "
        "missing item name to copy it.",
    )

    add_heading(doc, "9.2 Quests", 2)
    add_para(
        doc,
        "Unfinished Mercenary and Partisan zone quest lines. Fully complete lines are omitted. "
        "If a line is still in progress, every child quest is listed. Excel columns: Character · Expansion · "
        "Zone · Type · Quest · Status (Done / Missing). HTML: each line is a card with child quests as a "
        "checklist. Expansions show release year and rows are sorted newest to oldest. Filters: Character, "
        "Expansion, Zone.",
    )

    add_heading(doc, "9.3 Raid Achievements", 2)
    add_para(
        doc,
        "Incomplete raid lines from each expansion’s Raids section. Fully complete lines are omitted. "
        "Excel columns: Character · Expansion · Raid · Event · Objective · Status. HTML: each raid is a "
        "card headed by the Conqueror line with child event objectives as a checklist. Filters: Character, "
        "Expansion, Event.",
    )

    add_heading(doc, "9.4 Hunters", 2)
    add_para(
        doc,
        "Incomplete zone hunter lines. Fully complete zones are omitted. Rank metas (Novice / Adept / "
        "Veteran / Expert / Master) and region grouping parents are omitted — only zone kill lists appear. "
        "Excel columns: Character · Expansion · Hunter · Zone · Target · Status. HTML: Hunter of cards with "
        "NPC names. Filters: Character, Expansion, Zone.",
    )

    add_heading(doc, "9.5 Slayer", 2)
    add_para(
        doc,
        "Megadeath progress from Slayer: General. The three required metas are listed: A Force of Nature, "
        "Highly Decorated, and Progressive. Skill / Special / Conquest kill-count lines are not listed. "
        "Fully complete Megadeath still appears so finished characters stay visible. HTML: one card per "
        "character. Character dropdown only (no expansion filter).",
    )

    add_heading(doc, "9.6 Tradeskills", 2)
    add_para(
        doc,
        "Skill levels inferred from completed Skill (N) achievements under Tradeskill. The value shown is "
        "the highest completed milestone — not the live skill window — so a character at 175 baking still "
        "shows 150.",
    )
    add_para(doc, "Always listed:", bold=True)
    add_para(
        doc,
        "Baking · Blacksmithing (dump name Smithing) · Brewing · Fishing · Fletching · Jewelcrafting · "
        "Pottery · Tailoring · Research.",
    )
    add_para(doc, "Special (only if present in the dump):", bold=True)
    add_para(doc, "Alchemy · Tinkering · Poisonmaking.")
    add_para(
        doc,
        "HTML: one card per character; an Achievements chip reminds you the numbers are from completed "
        "achievements, not live skill.",
    )

    add_heading(doc, "9.7 Heroic AA", 2)
    add_para(
        doc,
        "Ranks of Hero's Fortitude, Hero's Resolution, and Hero's Vitality from completing Hero's Special AAs. "
        "Incomplete entries stay listed. Not every achievement awards all three ranks — HTML only shows "
        "F / R / V chips for ranks that achievement grants. Achievement names link to EQ Resource when "
        "the catalog includes an id. Favors of Fortune adds eight Hero / Savior rows.",
    )
    add_para(
        doc,
        "Excel columns: Character · Expansion · Achievement · Fortitude · Resolution · Vitality · Status. "
        "HTML: totals banner and expansion-grouped list. The left-panel character filter shows that "
        "character's totals. Filters: Expansion, Achievements (All / Completed / Incomplete). "
        "Credit links to Fanra’s wiki.",
    )

    add_heading(doc, "9.8 Achievement Summary", 2)
    add_para(
        doc,
        "Top-level achievement counts per section (expansion or category): completed, incomplete, total, "
        "and completion percentage.",
    )

    add_page_break(doc)

    # ---- 10. HTML ----
    add_heading(doc, "10. HTML Report", 1)
    add_para(
        doc,
        "When HTML or Both is selected (default Both), the app saves {prefix}_Team_Inventory.html next "
        "to the Excel path stem. The .html opens in your default browser when generation finishes. "
        "HTML reports show the EQGM version and character count under Team Inventory Report in the sidebar. "
        "Hover Team Inventory Report for the generation date.",
    )

    add_heading(doc, "10.1 Layout", 2)
    add_bullets(
        doc,
        [
            "Left sidebar — EQGM crest, Team Inventory Report (hover for generation date) with version "
            "and character count under it, Theme menu, collapsible section groups (Gear, Spells, Augs, "
            "Quests & Achievements), gold-rail section buttons, then Character filter chips. Each open "
            "starts with Gear expanded on Team Gear; other groups start collapsed. Theme changes report "
            "colors immediately and is remembered in that browser. Use the panel button left of the title "
            "banner to hide or show the sidebar (also remembered).",
            "Main area — EQGM title banner (links to the GitHub repo), toolbar, and the active section’s table.",
            "Footer — gear-tier color legend when viewing Team Gear or Gear T-Level. Click a tier to focus it.",
        ],
    )

    add_heading(doc, "10.2 Sections", 2)
    add_bullets(
        doc,
        [
            "Gear — Team Gear, Gear T-Level, Raid BiS, Missing Ores, Unmade Gear",
            "Spells — Missing Spells, Missing Useful Spells, Missing Runes, Rune Inventory",
            "Augs — Type 7/8 Augs, Type 5 Augs, Type 18/19 Augs",
            "Quests & Achievements — Missing Collections, Quests, Raid Achievements, Hunters, "
            "Slayer, Tradeskills, Heroic AA, Achievement Summary",
        ],
    )
    add_para(doc, "Empty sections are omitted, same rules as the Excel workbook.")

    add_heading(doc, "10.3 Filters and tools", 2)
    add_table(
        doc,
        ["Control", "Where", "What it does"],
        [
            [
                "Character filter (chips)",
                "Sidebar",
                "Multi-select filter for gear columns, table rows, and Heroic AA totals. "
                "All clears the filter. Chips show name, class, and dump age.",
            ],
            ["Search", "Toolbar", "Filters the active section"],
            ["Visible slots", "Toolbar (gear tabs)", "All / Visible / Non-visible"],
            [
                "Character dropdown",
                "Toolbar (table tabs, Type 7/8, Type 5, Raid BiS)",
                "Filter to one character or persona",
            ],
            ["Rune type", "Missing Spells", "All / Minor / Lesser / Median / Greater / Glowing"],
            ["Focus", "Team Gear, Gear T-Level", "All tiers, below current, or one legend bucket"],
            ["Not Purchased only", "Missing Spells", "Show only spells that were never purchased"],
            [
                "Expansion",
                "Table tabs / Missing Runes / Rune Inventory",
                "Filter by expansion; defaults to Gear up to on first open for achievements",
            ],
            ["Zone", "Quests, Hunters", "Filter to one zone (follows Expansion)"],
            ["Event", "Raid Achievements", "Filter to one event (follows Expansion)"],
            ["Achievements", "Heroic AA", "All / Completed / Incomplete"],
            [
                "Sort",
                "Team Gear, Gear T-Level, Missing Runes, Missing Ores, Rune Inventory",
                "Reorder character columns. Gear: roster, most upgrades needed, name, class. "
                "Missing Runes / Missing Ores: roster, name, class, most missing. "
                "Rune Inventory: roster, name, class, most on hand",
            ],
            ["Column headers", "Tables", "Click to sort"],
            ["Collection / Missing Item", "Missing Collections", "Hover for drop info; click item to copy"],
        ],
    )
    add_para(
        doc,
        "Hover a Team Gear name, Gear T-Level code, Raid BiS equipped/recommended item, "
        "Type 7/8 Current / Upgrade to / Need to farm / Ranked reference aug, or Type 5 "
        "equipped / Recommended name for an EQ Resource–style inspect card. "
        "Team Gear, Gear T-Level, and equipped Raid BiS cards show equipped augs in their sockets. "
        "Hover a Missing Runes need-count pill to see the spells behind that number. "
        "Character filter chips and Team Gear / Gear T-Level column headers show each inventory dump age; dumps 7 days or older are marked stale. "
        "After the first generate for a team, Team Gear can show a Changes since YYYY-MM-DD card. "
        "If HTML looks outdated after an app update, regenerate the report.",
    )

    # ---- 11. Excel ----
    add_heading(doc, "11. Excel Workbook", 1)
    add_para(
        doc,
        "The workbook uses a dark theme on every sheet. Sheets mirror the HTML sections above and are "
        "omitted when empty. Item names, T-codes, and spell names link to EQ Resource when IDs are known. "
        "Many sheets support Excel AutoFilter. Hover T-Level cells to see the item name.",
    )
    add_para(doc, "Typical sheet set when all file types are loaded:", bold=True)
    add_bullets(
        doc,
        [
            "Gear: Team Gear, Gear T-Level, Unmade Gear, Raid BiS, Missing Ores",
            "Spells: Missing Runes, Missing Spells, Missing Useful Spells, Rune Inventory",
            "Augs: Type 7/8 (Stat Summary, Augs, Need to Farm, Ranked Augs, Aug Legend), "
            "Type 5 Augs, Type 18-19 Augs, Type 18-19 Catalog",
            "Quests & Achievements: Missing Collections, Quests, Raid Achievements, Hunters, "
            "Slayer, Tradeskills, Heroic AA, Achievement Summary",
        ],
    )

    add_page_break(doc)

    # ---- 12. Help ----
    add_heading(doc, "12. Help Menu, Updates, and Cache", 1)
    add_para(doc, "Help (top right) includes:", bold=True)
    add_bullets(
        doc,
        [
            "Gear tier colors — legend with your custom palette and more detail.",
            "Check for Updates — downloads and runs the installer when you choose Yes; EQGM closes "
            "so the upgrade can finish.",
            "Clear Cache — deletes catalog, item, icon, and saved EQ Resource item-page caches, plus "
            "the prebuilt-cache marker. Next Generate Report re-seeds from GitHub then fetches only "
            "true misses. last_report.log is kept.",
            "View last report log… — opens %LOCALAPPDATA%\\EQGM\\last_report.log in your default editor.",
            "About EQGM — shows the app version; Website opens the product page.",
        ],
    )
    add_para(
        doc,
        "The app version also appears in the window title. Type 7/8, Type 5, Type 18/19, and Raid BiS "
        "catalogs seed from the shared GitHub prebuilt cache on first generate (and after Clear Cache), "
        "then reuse %LOCALAPPDATA%\\EQGM\\ afterward.",
    )

    # ---- 13. Troubleshooting ----
    add_heading(doc, "13. Troubleshooting", 1)
    add_table(
        doc,
        ["Problem", "What to do"],
        [
            [
                "“Add at least one *-Inventory.txt”",
                "Spell files alone are not enough — add inventory files.",
            ],
            [
                "GUI window is blank or fails to start",
                "Install the WebView2 runtime (Evergreen bootstrapper from Microsoft).",
            ],
            [
                "Spell tabs empty",
                "Confirm spell file names match Name_server-CLASS-MissingSpells.txt and "
                "character names match inventory files.",
            ],
            [
                "Achievement tabs empty",
                "Confirm achievement file names match Name_server-Achievements.txt and "
                "character/server match inventory files.",
            ],
            [
                "Aug options hidden",
                "No inventory files in the roster yet, or Gear up to is older than Laurion’s Song.",
            ],
            [
                "“Permission denied” / save failed",
                "Close the workbook in Excel and try again.",
            ],
            [
                "Generate Report error dialog",
                "Read the message (stays until OK). Check last_report.log for cache vs fetch details.",
            ],
            [
                "Generate seems stuck or you started it by mistake",
                "Click Cancel next to Generate Report.",
            ],
            [
                "Dump age pills are amber",
                "Those output files are 7 days old or older. Re-run the in-game commands, then generate again.",
            ],
            [
                "Wrong characters in columns",
                "Each inventory file should be one character; check filenames.",
            ],
            [
                "Type 7/8, Type 5, Type 18/19, or Raid BiS missing/empty",
                "Included when inventories are loaded; first generate needs network for GitHub cache. "
                "Use Clear Cache then regenerate if data looks stale after an update.",
            ],
            [
                "Raid BiS suggests an item your class cannot wear",
                "Use 1.35.4 or newer and regenerate.",
            ],
            [
                "HTML looks outdated after an update",
                "Regenerate the report.",
            ],
            [
                "Installer or update asks for administrator permission",
                "Expected — the app installs under Program Files. Allow UAC, then open from Start Menu.",
            ],
            [
                "Update download fails",
                "Check network access to GitHub, use Help → Check for Updates again, or download "
                "the installer from Releases manually.",
            ],
            [
                "Still using an old portable EQGM-x.y.z.exe",
                "Install once from the latest Release. Settings in %LOCALAPPDATA%\\EQGM\\ carry over.",
            ],
            [
                "Uninstall left settings behind",
                "By design. Delete %LOCALAPPDATA%\\EQGM\\ manually for a clean slate.",
            ],
        ],
    )

    # ---- 14. Settings ----
    add_heading(doc, "14. Where Settings Are Stored", 1)
    add_para(
        doc,
        "All user settings and caches live under %LOCALAPPDATA%\\EQGM\\, including:",
    )
    add_bullets(
        doc,
        [
            "Last Gear up to expansion, Theme, output format, Gear options, and Gear tier colors",
            "Catalog and item-page caches (Type 7/8, Type 5, Type 18/19, Raid BiS, icons)",
            "last_report.log — status, files, options, cache vs website fetches, warnings, timings, and errors "
            "from the most recent Generate Report",
            "report_snapshots\\ — compact team snapshots used for the HTML Changes since card",
        ],
    )
    add_para(
        doc,
        "These files persist across installs and upgrades. Uninstall does not remove this folder.",
    )

    add_heading(doc, "License and links", 1)
    add_para(doc, "Apache License 2.0.")
    add_bullets(
        doc,
        [
            "Releases: https://github.com/Neclub/EQ-Gear-Management/releases",
            "Product page: https://neclub.github.io/EQ-Gear-Management/",
            "Changelog: https://neclub.github.io/EQ-Gear-Management/changelog.html",
            "Wiki: https://github.com/Neclub/EQ-Gear-Management/wiki",
        ],
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_PATH))
    return OUT_PATH


if __name__ == "__main__":
    import runpy
    import sys

    path = build()
    print(f"Wrote {path}")
    html_mod = ROOT / "scripts" / "build_user_manual_html.py"
    sys.path.insert(0, str(html_mod.parent))
    html_path = runpy.run_path(str(html_mod))["build"]()
    print(f"Wrote {html_path}")
