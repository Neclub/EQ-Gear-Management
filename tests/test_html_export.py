from pathlib import Path
import json

from dataclasses import replace

from inventory_parser.achievement_parser import EVERQUEST_BASE_LABEL, expansion_sort_key
from inventory_parser.achievement_report import build_achievement_report
from inventory_parser.cli import generate_workbook
from inventory_parser.export_bundle import build_export_bundle
from inventory_parser.excel_export import (
    MISSING_SPELLS_SHEET_NAME,
    MISSING_USEFUL_SPELLS_SHEET_NAME,
    HUNTERS_SHEET_NAME,
    SLAYER_SHEET_NAME,
    TRADESKILLS_SHEET_NAME,
)
from inventory_parser.html_export import extract_report_json, write_team_html
from inventory_parser.output_paths import html_path_for_workbook

EXAMPLES = Path(__file__).resolve().parents[1] / "Examples"
SPELL_DATA = EXAMPLES / "SpellData"
ACHIEVEMENTS = EXAMPLES / "Achievements"
SHAMLUB_ACH = ACHIEVEMENTS / "Shamlub_xegony-Achievements.txt"
HUNTERS_FIXTURE = (
    Path(__file__).resolve().parent / "fixtures" / "achievements_hunters_snip.txt"
)
SLAYER_FIXTURE = (
    Path(__file__).resolve().parent / "fixtures" / "achievements_slayer_snip.txt"
)
SLAYER_COMPLETE_FIXTURE = (
    Path(__file__).resolve().parent
    / "fixtures"
    / "achievements_slayer_complete_snip.txt"
)
TRADESKILLS_FIXTURE = (
    Path(__file__).resolve().parent / "fixtures" / "achievements_tradeskills_snip.txt"
)


def test_html_path_for_workbook() -> None:
    xlsx = Path("D:/out/Bristlebane_Team Inventory.xlsx")
    assert html_path_for_workbook(xlsx) == Path("D:/out/Bristlebane_Team_Inventory.html")


def test_write_team_html_structure(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    spell = SPELL_DATA / "Deflub_bristle-PAL-MissingSpells.txt"
    bundle = build_export_bundle([inv, spell], include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)

    text = out.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in text
    assert "Team Inventory Report" in text
    assert "const REPORT =" in text
    assert 'id="sidebar"' in text
    assert 'id="sidebarToggle"' in text
    assert "function bindSidebarToggle" in text
    assert "eqgm-html-sidebar" in text
    assert "sidebar-hidden" in text
    assert "width 0.28s ease" in text
    assert 'id="icon-panel-left"' in text
    assert 'id="reportTheme"' in text
    assert 'data-theme="current"' in text
    assert "eqgm-report-theme" in text
    assert 'id="navList"' in text
    assert 'id="characterFilter"' in text
    assert 'id="tierLegend"' in text
    assert "function paintTitleGraphic" in text
    assert "--gold:" in text
    assert "chip.dataset.key = character.name" in text
    assert "function filterChipLabel" in text
    assert "char-chip-class" in text
    assert "grid-template-columns: repeat(2, minmax(0, 1fr))" in text
    assert "function rowMatchesCharacterFilter" in text
    assert "function sortedColumnIndices" in text
    assert "function cellText" in text
    assert "cell-chip" in text
    assert "Most missing" in text
    assert "Roster order" in text
    assert ">Visibility<" not in text
    for symbol_id in (
        "icon-shield",
        "icon-chart",
        "icon-rune",
        "icon-rune-stack",
        "icon-book",
        "icon-anvil",
        "icon-chest",
        "icon-trophy",
        "icon-gem",
        "icon-armor",
        "icon-chevron",
    ):
        assert f'id="{symbol_id}"' in text
    assert "nav-group-toggle" in text
    assert "function groupedNavEntries" in text
    assert "function navGroupStartsExpanded" in text
    assert "group.items.some(({ idx }) => idx === 0)" in text
    assert "eqgm-html-nav-groups" not in text
    assert 'id="sidebarVersion"' in text
    assert 'id="sidebarBrandTitle"' in text
    assert 'id="sidebarCharCount"' in text
    assert 'id="sidebarBrandSep"' in text
    assert "sidebar-brand-version" in text
    assert "sidebar-brand-chars" in text
    assert "sidebar-brand-sep" in text
    assert 'const generatedTip = "Generated " + datePart;' in text
    assert "showHeaderTipBalloon(brandTitle, generatedTip)" in text
    assert "sidebarGenerated" not in text
    assert 'charsEl.textContent = charCount + " Character"' in text
    assert "nav-badge" not in text
    assert "function sectionNavCount" not in text
    assert "function renderEmptyState" in text
    assert "empty-state" in text
    assert "padding: 5px 9px" in text
    assert 'font: 14px/1.45 "Segoe UI"' in text
    assert "prefers-reduced-motion" in text
    assert "titlePlaqueGrad" in text
    assert "vector-effect: non-scaling-stroke" in text

    report = extract_report_json(text)
    assert report["meta"]["version"]
    assert report["meta"]["appNameShort"] == "EQGM"
    assert 'versionEl.textContent = hasVersion ? "v" + meta.version : ""' in text
    assert "sepEl.hidden = !hasVersion" in text
    assert "${appShort} v${meta.version}" not in text
    assert "characters · generated" not in text
    assert report["meta"]["reportTitle"]
    assert report["meta"]["characterCount"] >= 1
    assert report["meta"]["characters"]
    assert report["meta"]["logoDataUri"].startswith("data:image/png;base64,")
    assert report["meta"]["titleBarDataUri"].startswith("data:image/png;base64,")
    assert report["meta"]["projectUrl"] == "https://github.com/Neclub/EQ-Gear-Management"
    assert 'rel="icon"' in text
    assert report["meta"]["logoDataUri"] in text
    assert report["meta"]["titleBarDataUri"] in text
    assert "favicon.href = meta.logoDataUri" in text
    assert "title-bar-banner" in text
    assert "title-bar-link" in text
    assert "meta.titleBarDataUri" in text
    assert "meta.projectUrl" in text
    titles = [section["title"] for section in report["sections"]]
    assert "Team Gear" in titles
    assert "Gear T-Level" in titles
    assert "Missing Runes" in titles
    assert MISSING_SPELLS_SHEET_NAME in titles
    assert MISSING_USEFUL_SPELLS_SHEET_NAME in titles
    assert report["meta"]["characters"][0]["classAbbr"]
    assert "dumpExportedAt" in report["meta"]["characters"][0]
    assert "dumpStale" in report["meta"]["characters"][0]
    assert "dumpAgeLabel" in report["meta"]["characters"][0]
    missing_runes = next(s for s in report["sections"] if s["id"] == "missing_runes")
    assert missing_runes["data"]["classAbbrs"]
    assert missing_runes["data"]["expansionOptions"][0] == "Favors of Fortune (2026)"
    assert "Shattering of Ro (2025)" in missing_runes["data"]["expansionOptions"]
    assert "The Outer Brood (2024)" in missing_runes["data"]["expansionOptions"]
    assert "Laurion's Song (2023)" in missing_runes["data"]["expansionOptions"]


def test_html_nav_groups(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    spell = SPELL_DATA / "Deflub_bristle-PAL-MissingSpells.txt"
    bundle = build_export_bundle([inv, spell], include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    groups = {group["id"]: group for group in report["navGroups"]}
    assert groups["gear"]["title"] == "Gear"
    assert groups["gear"]["sectionIds"] == [
        "team_gear",
        "gear_t_level",
        "raid_bis",
        "missing_ores",
        "unmade_gear",
    ]
    assert groups["spells"]["title"] == "Spells"
    assert groups["spells"]["sectionIds"] == [
        "spell_list",
        "missing_useful_spells",
        "missing_runes",
        "rune_inventory",
    ]
    assert groups["augs"]["title"] == "Augs"
    assert groups["augs"]["sectionIds"] == ["slot2_augs", "type5_augs", "type18_augs"]
    assert groups["quests"]["title"] == "Quests & Achievements"
    assert groups["quests"]["sectionIds"] == [
        "missing_collections",
        "quests",
        "raid_achievements",
        "hunters",
        "slayer",
        "tradeskills",
        "heroic_aas",
        "achievement_summary",
    ]
    present = {section["id"] for section in report["sections"]}
    grouped = {sid for group in report["navGroups"] for sid in group["sectionIds"]}
    assert present <= grouped


def test_html_rune_inventory_present(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    assert "Expansion" in text
    report = extract_report_json(text)
    section = next(s for s in report["sections"] if s["id"] == "rune_inventory")
    assert section["type"] == "rune_inventory"
    assert section["title"] == "Rune Inventory"
    options = section["data"]["expansionOptions"]
    assert "The Outer Brood (2024)" in options
    assert options == sorted(options, key=expansion_sort_key)
    tob = next(f for f in section["data"]["families"] if f["label"] == "The Outer Brood (2024)")
    deflub_idx = section["data"]["characters"].index("Deflub ( PAL )")
    minor_row = next(r for r in tob["rows"] if r["tier"] == "Minor")
    assert minor_row["counts"][deflub_idx] == 1
    assert section["data"]["classAbbrs"]
    assert section["data"]["classAbbrs"][deflub_idx] == "PAL"
    assert "Most on hand" in text
    assert "function updateMissingSpellsContent" in text
    assert "function updateMissingUsefulSpellsContent" in text
    assert "function updateMissingRunesContent" in text
    assert "function updateRuneInventoryContent" in text
    assert "spell-kpi-grid" in text
    assert "rune-tier-pill" in text
    assert "rank-missing" in text
    assert "function usefulRankClass" in text
    assert "function showRuneNeedTooltip" in text
    assert "rune-need-tip" in text
    assert "function characterBagCount" in text
    assert "function runeBagChip" in text
    assert "col-hover" not in text
    assert "bindGearCrosshair" not in text


def test_html_rune_inventory_omitted_without_runes(tmp_path: Path) -> None:
    inv = EXAMPLES / "Stablub_bristle-Inventory.txt"
    bundle = build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    assert not any(section["id"] == "rune_inventory" for section in report["sections"])


def test_html_includes_item_link(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    assert "items.eqresource.com/items.php?id=175940" in text


def test_html_team_gear_and_t_level_ui_hooks(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    assert report["theme"]["tierBuckets"]
    assert 'section.type !== "gear_matrix"' in text
    assert "legend-btn" in text
    assert "gearFocus" in text
    assert "function gearSortedColumnIndices" in text
    assert "function gearLegendCounts" in text
    assert "function renderEmptyState" in text
    assert "gear-table--items" in text
    assert "gear-table--tiers" in text
    assert "gear-needs-col" in text
    assert "gear-char-bar" in text
    assert "gear-stale-badge" in text
    assert "function gearDumpAgeBadge" in text
    assert "if (!meta || !meta.dumpAgeLabel) return null;" in text
    assert "char-chip-age" in text
    assert "gear-group-row" in text
    assert "Click a tier to focus it; click again to clear." in text
    assert "Most upgrades needed" in text
    assert "bindItemInspectCard(a, cell.itemId, cell.equippedAugs)" in text


def test_html_gear_t_level_item_link_and_name(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    section = next(s for s in report["sections"] if s["id"] == "gear_t_level")
    charm = next(row for row in section["data"]["rows"] if row["slot"] == "Charm")
    cell = charm["cells"][0]
    assert cell["label"] == "SOR-R2"
    assert cell["name"] == "Duelist's Charm of Resonant Fracture"
    assert cell["url"] == "https://items.eqresource.com/items.php?id=175940"


def test_html_achievement_expansion_labels(tmp_path: Path) -> None:
    inv = EXAMPLES / "Shamlub_bristle-Inventory.txt"
    bundle = build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False)
    ach_report = build_achievement_report(
        bundle.team,
        achievement_paths={"shamlub_bristle": SHAMLUB_ACH},
    )
    assert ach_report is not None
    bundle = replace(bundle, achievement_report=ach_report)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    assert report["meta"]["currentExpansion"] == "Favors of Fortune (2026)"
    assert "Rain of Fear (2012)" in report["expansionOrder"]
    assert EVERQUEST_BASE_LABEL in report["expansionOrder"]
    raid = next(s for s in report["sections"] if s["title"] == "Raid Achievements")
    expansions = {row[1] for row in raid["data"]["rows"]}
    assert any("Rain of Fear (2012)" in value for value in expansions)
    assert raid["data"]["columns"] == ["Character", "Expansion", "Raid", "Event", "Objective", "Status"]
    assert raid["data"]["eventColumn"] == 3
    assert raid["data"]["group"]["descriptionKind"] == "raids"
    assert any(
        row[2] == "Conqueror of Vulak`Aerr" and row[4] == "None Shall Pass"
        for row in raid["data"]["rows"]
    )
    assert any(row[3] == "Echo of Hate" for row in raid["data"]["rows"])
    quests = next(s for s in report["sections"] if s["id"] == "quests")
    data = quests["data"]
    assert data["characterColumn"] == 0
    assert data["expansionColumn"] == 1
    assert data["zoneColumn"] == 2
    assert data["columns"] == ["Character", "Expansion", "Zone", "Type", "Quest", "Status"]
    assert data["group"]["descriptionKind"] == "quests"
    assert any(
        row[2] == "Arcstone, Shattered Isles" and row[4] == "Quench the Fire"
        for row in data["rows"]
    )
    text = out.read_text(encoding="utf-8")
    assert "function updateAchievementGroupsContent" in text
    assert "quest-card" in text
    assert "Not Completed" in text
    heroic = next(s for s in report["sections"] if s["id"] == "heroic_aas")
    assert heroic["title"] == "Heroic AA"
    assert heroic["type"] == "heroic_aas"
    assert heroic["data"]["maxFortitude"] == 122
    assert heroic["data"]["maxResolution"] == 61
    assert heroic["data"]["maxVitality"] == 122
    assert heroic["data"]["statusColumn"] == 6
    assert any(
        isinstance(row[2], dict)
        and row[2].get("text") == "Savior of The Hero's Forge: Heroes Are Forged"
        and row[2].get("url", "").startswith(
            "https://achievements.eqresource.com/achievements.php?id="
        )
        and row[6] == "Completed"
        for row in heroic["data"]["rows"]
    )
    assert any(
        isinstance(row[2], dict)
        and row[2].get("text") == "Savior of West Karana (Ethernere)"
        and row[6] == "Incomplete"
        for row in heroic["data"]["rows"]
    )
    assert "function updateHeroicAasContent" in text
    assert 'a.rel = "noopener noreferrer"' in text
    assert "All" in text
    assert "chip.title = chipTips[letter]" in text
    assert 'F: labelOf("fortitude", "Hero\'s Fortitude")' in text
    assert 'R: labelOf("resolution", "Hero\'s Resolution")' in text
    assert 'V: labelOf("vitality", "Hero\'s Vitality")' in text


def test_html_hunters_section(tmp_path: Path) -> None:
    inv = EXAMPLES / "Shamlub_bristle-Inventory.txt"
    bundle = build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False)
    ach_report = build_achievement_report(
        bundle.team,
        achievement_paths={"shamlub_bristle": HUNTERS_FIXTURE},
    )
    assert ach_report is not None
    bundle = replace(bundle, achievement_report=ach_report)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    hunters = next(s for s in report["sections"] if s["id"] == "hunters")
    assert hunters["title"] == HUNTERS_SHEET_NAME
    data = hunters["data"]
    assert data["columns"] == ["Character", "Expansion", "Hunter", "Zone", "Target", "Status"]
    assert data["characterColumn"] == 0
    assert data["expansionColumn"] == 1
    assert data["zoneColumn"] == 3
    assert data["group"]["descriptionKind"] == "hunters"
    assert data["group"]["zoneColumn"] == 3
    assert any(
        row[2] == "Hunter of Arcstone, Shattered Isles"
        and row[3] == "Arcstone, Shattered Isles"
        and row[4] == "Broj the Devourer"
        and row[5] == "Missing"
        for row in data["rows"]
    )
    assert not any(row[3] == "Scarred Grove" for row in data["rows"])
    assert "Search hunters…" in text
    assert "following hunts in" in text


def test_html_slayer_section(tmp_path: Path) -> None:
    inv = EXAMPLES / "Shamlub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv], include_spells=False, include_achievements=False, include_slot2=False
    )
    ach_report = build_achievement_report(
        bundle.team,
        achievement_paths={"shamlub_bristle": SLAYER_FIXTURE},
    )
    assert ach_report is not None
    bundle = replace(bundle, achievement_report=ach_report)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    slayer = next(s for s in report["sections"] if s["id"] == "slayer")
    assert slayer["title"] == SLAYER_SHEET_NAME
    data = slayer["data"]
    assert data["columns"] == ["Character", "Achievement", "Objective", "Status"]
    assert data["characterColumn"] == 0
    assert data.get("expansionColumn") is None
    assert data["group"]["descriptionKind"] == "slayer"
    assert data["group"]["titleColumn"] == 1
    assert data["group"]["itemColumn"] == 2
    assert any(
        row[1] == "Megadeath"
        and row[2] == "Highly Decorated"
        and row[3] == "Missing"
        for row in data["rows"]
    )
    assert "Search slayer…" in text
    assert "following slayer achievements" in text
    assert "slayer" in report["navGroups"][3]["sectionIds"]

    complete_report = build_achievement_report(
        bundle.team,
        achievement_paths={"shamlub_bristle": SLAYER_COMPLETE_FIXTURE},
    )
    assert complete_report is not None
    bundle = replace(bundle, achievement_report=complete_report)
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    slayer = next(s for s in report["sections"] if s["id"] == "slayer")
    assert len(slayer["data"]["rows"]) == 3
    assert all(row[3] == "Done" for row in slayer["data"]["rows"])


def test_html_tradeskills_section(tmp_path: Path) -> None:
    inv = EXAMPLES / "Shamlub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv], include_spells=False, include_achievements=False, include_slot2=False
    )
    ach_report = build_achievement_report(
        bundle.team,
        achievement_paths={"shamlub_bristle": TRADESKILLS_FIXTURE},
    )
    assert ach_report is not None
    bundle = replace(bundle, achievement_report=ach_report)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    section = next(s for s in report["sections"] if s["id"] == "tradeskills")
    assert section["title"] == TRADESKILLS_SHEET_NAME
    assert section["type"] == "tradeskills"
    data = section["data"]
    assert data["characterColumn"] == 0
    assert len(data["cards"]) == 1
    card = data["cards"][0]
    assert card["character"] == "Shamlub"
    by_name = {skill["name"]: skill for skill in card["skills"]}
    assert by_name["Baking"]["level"] == 150
    assert by_name["Blacksmithing"]["level"] == 100
    assert by_name["Brewing"]["level"] == 0
    assert by_name["Alchemy"]["group"] == "special"
    assert "Poisonmaking" not in by_name
    assert "Search tradeskills…" in text
    assert "updateTradeskillsContent" in text
    assert "tradeskill-ach-chip" in text
    assert "These levels are from completed achievements, not your live skill." in text
    assert "tradeskills" in report["navGroups"][3]["sectionIds"]


def test_html_unmade_gear_omitted_when_empty(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = replace(build_export_bundle([inv], include_spells=False, include_achievements=False, include_slot2=False), unmade_entries=[])
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    assert not any(section["title"] == "Unmade Gear" for section in report["sections"])


def test_html_spell_list_has_character_filter(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    spell = SPELL_DATA / "Deflub_bristle-PAL-MissingSpells.txt"
    bundle = build_export_bundle([inv, spell], include_achievements=False, include_slot2=False)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    assert "All characters" in text
    assert "All expansions" in text
    assert "function refreshContent()" in text
    assert "function orderExpansionLabels" in text
    assert "activeExpansionFilter" in text
    assert "expansionFilterOptions" in text
    assert "zoneFilterOptions" in text
    assert "eventFilterOptions" in text
    assert "Rune type" in text
    report = extract_report_json(text)
    spell_section = next(s for s in report["sections"] if s["id"] == "spell_list")
    data = spell_section["data"]
    assert data["characterColumn"] == 0
    assert data["runeColumn"] == 2
    assert data["expansionColumn"] == 3
    assert "blockColumn" not in data
    assert "blockOptions" not in data
    assert data["runeOptions"]
    assert data["rows"]
    assert any(row[3] for row in data["rows"])
    assert "cell-chip" in text
    assert "spells.eqresource.com/spells.php?id=" in text
    assert "val.url" in text
    assert spell_section["type"] == "table"
    assert "Not Purchased only" in text
    assert "function characterFilteredTableRows" in text


def test_cli_also_html_flag(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    xlsx = tmp_path / "crew.xlsx"
    saved, warnings, html_saved = generate_workbook(
        [inv],
        xlsx,
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=False,
        also_html=True,
        item_inspect_allow_network=False,
        item_inspect_embed_icons=False,
    )
    assert saved == xlsx
    assert html_saved == html_path_for_workbook(xlsx)
    assert html_saved.is_file()
    assert not warnings or isinstance(warnings, list)


def test_embedded_json_row_counts_match_bundle(tmp_path: Path) -> None:
    inv = EXAMPLES / "Shamlub_bristle-Inventory.txt"
    spell = SPELL_DATA / "Shamlub_bristle-SHM-MissingSpells.txt"
    bundle = build_export_bundle([inv, spell], include_achievements=False, include_slot2=False)
    ach_report = build_achievement_report(
        bundle.team,
        achievement_paths={"shamlub_bristle": SHAMLUB_ACH},
    )
    if ach_report is not None:
        bundle = replace(bundle, achievement_report=ach_report)
    out = tmp_path / "crew.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))

    if bundle.spell_report is not None:
        spell_section = next(s for s in report["sections"] if s["title"] == MISSING_SPELLS_SHEET_NAME)
        assert len(spell_section["data"]["rows"]) == len(bundle.spell_report.entries)

    if bundle.achievement_report and bundle.achievement_report.missing_collections:
        missing = next(s for s in report["sections"] if s["title"] == "Missing Collections")
        assert len(missing["data"]["rows"]) == len(bundle.achievement_report.missing_collections)
        assert missing["data"]["copyColumn"] == 4
        assert "function copyTextToClipboard" in out.read_text(encoding="utf-8")
        assert "function showCopyBalloon" in out.read_text(encoding="utf-8")
        assert "Copied to clipboard" in out.read_text(encoding="utf-8")
        assert "copy-col-head" in out.read_text(encoding="utf-8")
        assert "Clicking the link copies the name to your clipboard." in out.read_text(encoding="utf-8")
        html_text = out.read_text(encoding="utf-8")
        assert "collection-drop" in html_text
        assert "drop-chip-balloon" in html_text
        flora = next(
            row
            for row in missing["data"]["rows"]
            if (row[3].get("text") if isinstance(row[3], dict) else row[3])
            == "Flora of Hodstock Hills"
        )
        assert flora[3]["drop"] == (
            "groundspawn - Typically Found All over, more common near water / trees"
        )


def test_json_for_html_script_blocks_script_breakout() -> None:
    from inventory_parser.html_export import escape_json_for_script, json_for_html_script

    payload = json_for_html_script({"name": "</script><script>alert(1)</script>"})
    assert "</script>" not in payload
    assert "\\u003c" in payload
    restored = json.loads(payload)
    assert restored["name"] == "</script><script>alert(1)</script>"
    already = json.dumps({"x": "</script>"}, ensure_ascii=False)
    assert "</script>" not in escape_json_for_script(already)


def test_html_report_escapes_script_breakout_in_item_name(tmp_path: Path) -> None:
    from inventory_parser.html_export import extract_report_json, write_team_html

    inv = tmp_path / "Xsslub_bristle-Inventory.txt"
    inv.write_text(
        "Location\tName\tID\tCount\tSlots\n"
        "Chest\t</script><script>alert(1)</script>\t168096\t1\t5\n",
        encoding="utf-8",
    )
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=False,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
    )
    out = tmp_path / "xss.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    script_json = text.split("const REPORT = ", 1)[1].split(";\n", 1)[0]
    assert "</script>" not in script_json
    report = extract_report_json(text)
    names = [
        cell.get("name")
        for section in report["sections"]
        if section.get("type") == "gear_matrix"
        for row in section["data"]["rows"]
        for cell in row["cells"]
        if cell
    ]
    assert "</script><script>alert(1)</script>" in names


def test_html_not_purchased_spell_chip(tmp_path: Path) -> None:
    inv = tmp_path / "Zenbane_bristle-Inventory.txt"
    inv.write_text(
        "Location\tName\tID\tCount\tSlots\nChest\tCloth Shirt\t1001\t1\t5\n",
        encoding="utf-8",
    )
    spell = tmp_path / "Zenbane_bristle-CLR-MissingSpells.txt"
    spell.write_text(
        "126\tAppeasement\n126\tAwestruck XVII\n126\tWord of Wellbeing Rk. II\n",
        encoding="utf-8",
    )
    bundle = build_export_bundle(
        [inv, spell],
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=False,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
    )
    out = tmp_path / "zenbane.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    spell_section = next(s for s in report["sections"] if s["id"] == "spell_list")
    by_spell = {row[4]["text"] if isinstance(row[4], dict) else row[4]: row[4] for row in spell_section["data"]["rows"]}
    assert by_spell["Appeasement Rk. III"] == {
        "text": "Appeasement Rk. III",
        "url": "https://spells.eqresource.com/spells.php?id=71168",
        "chip": "Not Purchased",
    }
    assert by_spell["Awestruck XVII Rk. III"]["chip"] == "Not Purchased"
    assert by_spell["Awestruck XVII Rk. III"]["url"] == "https://spells.eqresource.com/spells.php?id=71056"
    assert by_spell["Word of Wellbeing Rk. III"] == {
        "text": "Word of Wellbeing Rk. III",
        "url": "https://spells.eqresource.com/spells.php?id=71171",
    }


def test_html_item_cards_are_shared_lookup(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    fixture = (
        Path(__file__).resolve().parent / "fixtures" / "eqresource_item_inspect_175821.html"
    ).read_text(encoding="utf-8")
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=False,
        include_item_cards=True,
        item_inspect_html_by_id={175807: fixture},
        item_inspect_allow_network=False,
        item_inspect_embed_icons=False,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
    )
    out = tmp_path / "cards.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    cards = report["itemCards"]
    assert "175807" in cards
    card = cards["175807"]
    assert card["name"] == "Exarch Breastplate of Resonant Fracture"
    assert card["reqLevel"] == "130"
    def _block_first_label(block: object) -> str:
        if isinstance(block, list) and block and isinstance(block[0], list):
            return str(block[0][0] or "")
        if isinstance(block, dict):
            labels = block.get("labels") or []
            return str(labels[0] or "") if labels else ""
        return ""

    assert any(_block_first_label(block) == "AC" for block in card["statBlocks"])
    assert any(_block_first_label(block) == "Magic" for block in card["statBlocks"])
    assert "function normalizeInspectStatBlock" in text
    gear = next(s for s in report["sections"] if s["id"] == "team_gear")
    for row in gear["data"]["rows"]:
        for cell in row["cells"]:
            if cell:
                assert "statBlocks" not in cell
    assert "item-inspect" in text
    assert "item-inspect-col" in text
    assert "item-inspect-heroic" in text
    assert "function inspectStatColHtml" in text
    assert "function bindItemInspectIn" in text
    assert "Fits sockets:" in text
    assert "function inspectFitsSocketsHtml" in text
    assert "data-item-id=" in text
    assert "var(--panel)" in text
    assert "var(--gold)" in text
    assert "var(--heroic)" in text


def _gear_cell(section: dict, slot: str, character: str) -> dict | None:
    chars = section["data"]["characters"]
    idx = chars.index(character)
    row = next(r for r in section["data"]["rows"] if r["slot"] == slot)
    return row["cells"][idx]


def test_html_gear_inspect_cards_include_equipped_augs(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    fixture = (
        Path(__file__).resolve().parent / "fixtures" / "eqresource_item_inspect_175821.html"
    ).read_text(encoding="utf-8")
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=False,
        include_item_cards=True,
        item_inspect_html_by_id={175807: fixture},
        item_inspect_allow_network=False,
        item_inspect_embed_icons=False,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
    )
    out = tmp_path / "equipped_augs.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    gear = next(s for s in report["sections"] if s["id"] == "team_gear")
    tlevel = next(s for s in report["sections"] if s["id"] == "gear_t_level")
    character = gear["data"]["characters"][0]
    chest = _gear_cell(gear, "Chest", character)
    t_chest = _gear_cell(tlevel, "Chest", character)
    assert chest is not None and t_chest is not None
    chest_augs = [(a["dumpSlot"], a["name"]) for a in chest["equippedAugs"]]
    assert chest_augs == [
        (1, "Rift-Touched Cereous Bar"),
        (2, "Gleaming Emblem of the Overseer"),
        (3, "Extra Planar Potential Shard"),
        (4, "Di`Zok Plate Chest Ornament"),
    ]
    assert t_chest["equippedAugs"] == chest["equippedAugs"]
    card = report["itemCards"]["175807"]
    top = card["augSocketsTop"]
    bottom = {well["dumpSlot"]: well["augType"] for well in card["augSocketsBottom"]}
    assert top[0]["dumpSlot"] == 4
    assert bottom[1] == 5
    assert bottom[2] == 8
    assert bottom[3] == 14
    assert "function inspectAugHtml" in text
    assert "function inspectSocketWells" in text
    assert "bindItemInspectCard(a, cell.itemId, cell.equippedAugs)" in text
    assert "function raidBisBindInspectCards" not in text


def test_html_raid_bis_inspect_cards_include_equipped_augs(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    fixtures = Path(__file__).resolve().parent / "fixtures"
    fixture = (fixtures / "eqresource_item_inspect_175821.html").read_text(encoding="utf-8")
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=True,
        include_item_cards=True,
        item_inspect_html_by_id={175807: fixture},
        item_inspect_allow_network=False,
        item_inspect_embed_icons=False,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
        raid_bis_html_overrides={
            "raidarmor": (fixtures / "eqresource_raidarmor_sor.html").read_text(encoding="utf-8"),
            "raidgear:back": (fixtures / "eqresource_raidgear_sor.html").read_text(encoding="utf-8"),
            "raidvendor": (fixtures / "eqresource_raidvendor_sor.html").read_text(encoding="utf-8"),
        },
        raid_bis_allow_network=False,
        raid_bis_hydrate=False,
        raid_bis_embed_icons=False,
    )
    out = tmp_path / "raid_bis_equipped_augs.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    raid = next(s for s in report["sections"] if s["id"] == "raid_bis")
    chest = next(
        s
        for ch in raid["data"]["characters"]
        for s in ch["slots"]
        if s["gearSlot"] == "Chest" and s.get("currentId") == 175807
    )
    chest_augs = [(a["dumpSlot"], a["name"]) for a in chest["equippedAugs"]]
    assert chest_augs == [
        (1, "Rift-Touched Cereous Bar"),
        (2, "Gleaming Emblem of the Overseer"),
        (3, "Extra Planar Potential Shard"),
        (4, "Di`Zok Plate Chest Ornament"),
    ]
    assert "data-equipped-slot" in text
    assert "function raidBisBindInspectCards" not in text


def test_html_same_item_id_keeps_per_character_equipped_augs(tmp_path: Path) -> None:
    left = tmp_path / "Left_bristle-Inventory.txt"
    right = tmp_path / "Right_bristle-Inventory.txt"
    header = "Location\tName\tID\tCount\tSlots\n"
    left.write_text(
        header
        + "Chest\tShared Chest\t175807\t1\t6\n"
        + "Chest-Slot1\tLeft Slot One Aug\t111\t1\t0\n"
        + "Chest-Slot2\tEmpty\t0\t0\t0\n",
        encoding="utf-8",
    )
    right.write_text(
        header
        + "Chest\tShared Chest\t175807\t1\t6\n"
        + "Chest-Slot1\tRight Slot One Aug\t222\t1\t0\n"
        + "Chest-Slot2\tEmpty\t0\t0\t0\n",
        encoding="utf-8",
    )
    fixture = (
        Path(__file__).resolve().parent / "fixtures" / "eqresource_item_inspect_175821.html"
    ).read_text(encoding="utf-8")
    bundle = build_export_bundle(
        [left, right],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=False,
        include_item_cards=True,
        item_inspect_html_by_id={175807: fixture},
        item_inspect_allow_network=False,
        item_inspect_embed_icons=False,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
    )
    out = tmp_path / "two_chests.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    gear = next(s for s in report["sections"] if s["id"] == "team_gear")
    names = gear["data"]["characters"]
    left_name = next(n for n in names if n.startswith("Left"))
    right_name = next(n for n in names if n.startswith("Right"))
    left_chest = _gear_cell(gear, "Chest", left_name)
    right_chest = _gear_cell(gear, "Chest", right_name)
    assert left_chest is not None and right_chest is not None
    assert left_chest["itemId"] == right_chest["itemId"] == 175807
    assert left_chest["equippedAugs"][0]["name"] == "Left Slot One Aug"
    assert right_chest["equippedAugs"][0]["name"] == "Right Slot One Aug"


def test_html_aug_item_cards_include_type5_and_slot2_ids(tmp_path: Path) -> None:
    from inventory_parser.item_inspect import collect_slot2_item_ids, collect_type5_item_ids

    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    fixtures = Path(__file__).resolve().parent / "fixtures"
    type5_html = (fixtures / "eqresource_aug_173378.html").read_text(encoding="utf-8")
    inspect_html = (fixtures / "eqresource_fof_type5_lore_178376.html").read_text(
        encoding="utf-8"
    )
    slot2_html = (fixtures / "raidloot_dex_sample.html").read_text(encoding="utf-8")
    probe = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=True,
        include_type5=True,
        catalog_html=slot2_html,
        fetch_eqr_augs=False,
        fetch_chest_class=False,
        fetch_expansions=False,
        type78_slot_by_parent_id={},
        type5_slot_by_parent_id={175860: 1, 175914: 2},
        type5_fetch_eqr_augs=False,
        type5_eqr_aug_html_by_id={173378: type5_html},
        fetch_eqr_gear_tiers=False,
    )
    aug_ids = [
        *collect_slot2_item_ids(probe.slot2),
        *collect_type5_item_ids(probe.type5),
    ]
    assert aug_ids
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=True,
        include_type5=True,
        include_raid_bis=False,
        include_item_cards=True,
        catalog_html=slot2_html,
        fetch_eqr_augs=False,
        fetch_chest_class=False,
        fetch_expansions=False,
        type78_slot_by_parent_id={},
        type5_slot_by_parent_id={175860: 1, 175914: 2},
        type5_fetch_eqr_augs=False,
        type5_eqr_aug_html_by_id={173378: type5_html},
        fetch_eqr_gear_tiers=False,
        item_inspect_html_by_id={iid: inspect_html for iid in aug_ids},
        item_inspect_allow_network=False,
        item_inspect_embed_icons=False,
    )
    out = tmp_path / "aug_cards.html"
    write_team_html(bundle, out)
    text = out.read_text(encoding="utf-8")
    report = extract_report_json(text)
    cards = report["itemCards"]
    for item_id in aug_ids:
        assert str(item_id) in cards
        assert cards[str(item_id)]["name"] == "Mark of Undying Cruelty"
    assert "bindItemInspectIn(root)" in text
    slot2 = next(s for s in report["sections"] if s["id"] == "slot2_augs")
    type5 = next(s for s in report["sections"] if s["id"] == "type5_augs")
    assert slot2["data"]["upgrades"] or slot2["data"]["rankedAugs"]
    assert type5["data"]["rows"]
