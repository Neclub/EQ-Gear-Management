"""Tests for Type 5 aug display export."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from openpyxl import load_workbook

from inventory_parser.excel_export import write_team_workbook
from inventory_parser.export_bundle import build_export_bundle
from inventory_parser.html_export import serialize_report
from inventory_parser.type5_augs.build import TYPE5_CATALOG_URL
from inventory_parser.type5_augs.excel import SHEET_NAME
from inventory_parser.type5_augs.html import serialize_type5_section
from inventory_parser.type5_augs.vanquisher import (
    VANQUISHER_AUGS,
    lookup_vanquisher_aug,
    vanquisher_label,
)

EXAMPLES = Path(__file__).resolve().parents[1] / "Examples"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_include_type5_false_omits_section_and_sheet(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_type5=False,
    )
    assert bundle.type5 is None
    payload = serialize_report(bundle)
    assert all(s["type"] != "type5_augs" for s in payload["sections"])
    out = tmp_path / "no_type5.xlsx"
    write_team_workbook(bundle.team, out, type5=None)
    assert SHEET_NAME not in load_workbook(out).sheetnames


def test_include_type5_offline_adds_section(tmp_path: Path) -> None:
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    aug_html = (FIXTURES / "eqresource_aug_173378.html").read_text(encoding="utf-8")
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_type5=True,
        type5_slot_by_parent_id={},
        type5_fetch_eqr_augs=False,
        type5_eqr_aug_html_by_id={173378: aug_html},
        fetch_chest_class=False,
    )
    assert bundle.type5 is not None
    payload = serialize_report(bundle)
    section = next(s for s in payload["sections"] if s["type"] == "type5_augs")
    assert section["title"] == "Type 5 Augs"
    assert section["data"]["catalogUrl"] == TYPE5_CATALOG_URL

    data = serialize_type5_section(bundle.type5)
    assert "rows" in data
    assert data["eqResourceItemUrl"]

    out = tmp_path / "with_type5.xlsx"
    write_team_workbook(bundle.team, out, type5=bundle.type5)
    assert SHEET_NAME in load_workbook(out).sheetnames


def test_type5_html_template_has_per_character_cards() -> None:
    from inventory_parser.package_data import render_team_report_template

    html = render_team_report_template()
    assert "function updateType5AugsContent" in html
    assert "raidBisCharTitle(ch)" in html
    assert "type5PersonaKey" in html
    assert "empty of" in html
    assert ".type5-augs .card" in html
    assert ".type5-augs .card-head" in html
    assert "raid-bis-char-plate" in html
    assert "expansionUrl" in html
    assert "expansionTitle" in html


def test_type5_serialize_empty_and_stats() -> None:
    from inventory_parser.parser import InventoryData, InventoryItem
    from inventory_parser.team_report import CharacterGear, TeamGearReport
    from inventory_parser.type5_augs.build import build_type5_export

    data = InventoryData(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WAR",
        items=[
            InventoryItem("Head", "Helm of Tests", 175860, 1, 3),
            InventoryItem("Head-Slot1", "Immovable Green Gem", 173378, 1, 0),
            InventoryItem("Ear", "Earring A", 175914, 1, 4),
            InventoryItem("Ear-Slot2", "Empty", 0, 0, 0),
        ],
    )
    char = CharacterGear(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WAR",
        inventory_data=data,
    )
    team = TeamGearReport(characters=[char], warnings=[])
    aug_html = (FIXTURES / "eqresource_aug_173378.html").read_text(encoding="utf-8")
    export = build_type5_export(
        team,
        type5_slot_by_parent_id={175860: 1, 175914: 2},
        eqr_aug_html_by_id={173378: aug_html},
        fetch_eqr_augs=False,
        fetch_expansions=False,
    )
    payload = serialize_type5_section(export)
    by_slot = {r["gearSlot"]: r for r in payload["rows"]}
    assert by_slot["Head"]["name"] == "Immovable Green Gem"
    assert by_slot["Head"]["empty"] is False
    assert by_slot["Head"]["expansion"] == "The Outer Brood"
    assert by_slot["Head"]["expansionUrl"] is None
    assert by_slot["Head"]["hsta"] == 135
    assert by_slot["Head"]["hstr"] == 41
    assert by_slot["Ear-1"]["empty"] is True
    assert by_slot["Ear-1"]["name"] is None
    assert by_slot["Ear-1"]["expansion"] is None
    assert payload["catalogUrl"] == TYPE5_CATALOG_URL


def test_vanquisher_catalog_labels() -> None:
    assert len(VANQUISHER_AUGS) == 6
    lucky = vanquisher_label(None, "Lucky Deck")
    assert lucky is not None
    assert lucky[0] == "Vanq FoF"
    assert lucky[2] == "Vanquisher of Favors of Fortune"
    assert "achievements.php?id=34010009" in lucky[1]
    expected = {
        163995: ("Vanq ToL", "Vanquisher of Terror of Luclin"),
        164196: ("Vanq NoS", "Vanquisher of Night of Shadows"),
        151234: ("Vanq LS", "Vanquisher of Laurion's Song"),
        151793: ("Vanq ToB", "Vanquisher of The Outer Brood"),
        153972: ("Vanq SoR", "Vanquisher of Shattering of Ro"),
    }
    for item_id, (label, title) in expected.items():
        hit = vanquisher_label(item_id)
        assert hit is not None
        assert hit[0] == label
        assert hit[2] == title
        assert "achievements.php?id=" in hit[1]

    by_name = vanquisher_label(None, "divine medallion")
    assert by_name is not None
    assert by_name[0] == "Vanq NoS"

    assert lookup_vanquisher_aug(999999, "Immovable Green Gem") is None
    assert vanquisher_label(173378, "Immovable Green Gem") is None


def test_type5_vanquisher_expansion_override(tmp_path: Path) -> None:
    from inventory_parser.parser import InventoryData, InventoryItem
    from inventory_parser.team_report import CharacterGear, TeamGearReport
    from inventory_parser.type5_augs.build import build_type5_export

    data = InventoryData(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WAR",
        items=[
            InventoryItem("Head", "Helm of Tests", 175860, 1, 3),
            InventoryItem("Head-Slot1", "Divine Medallion", 164196, 1, 0),
            InventoryItem("Ear", "Earring A", 175914, 1, 4),
            InventoryItem("Ear-Slot2", "Immovable Green Gem", 173378, 1, 0),
        ],
    )
    char = CharacterGear(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WAR",
        inventory_data=data,
    )
    team = TeamGearReport(characters=[char], warnings=[])
    aug_html = (FIXTURES / "eqresource_aug_173378.html").read_text(encoding="utf-8")
    export = build_type5_export(
        team,
        type5_slot_by_parent_id={175860: 1, 175914: 2},
        eqr_aug_html_by_id={173378: aug_html},
        fetch_eqr_augs=False,
        fetch_expansions=False,
    )
    payload = serialize_type5_section(export)
    by_slot = {r["gearSlot"]: r for r in payload["rows"]}

    vanq = by_slot["Head"]
    assert vanq["name"] == "Divine Medallion"
    assert vanq["expansion"] == "Vanq NoS"
    assert vanq["expansionTitle"] == "Vanquisher of Night of Shadows"
    assert vanq["expansionUrl"] == (
        "https://achievements.eqresource.com/achievements.php?id=3001009"
    )

    other = by_slot["Ear-1"]
    assert other["name"] == "Immovable Green Gem"
    assert other["expansion"] == "The Outer Brood"
    assert other["expansionUrl"] is None

    out = tmp_path / "vanq_type5.xlsx"
    write_team_workbook(team, out, type5=export)
    ws = load_workbook(out)[SHEET_NAME]
    rows = {ws.cell(r, 2).value: r for r in range(2, ws.max_row + 1)}
    head_row = rows["Head"]
    assert ws.cell(head_row, 3).value == "Vanq NoS"
    assert "achievements.php?id=3001009" in str(ws.cell(head_row, 3).hyperlink.target)
    ear_row = rows["Ear-1"]
    assert ws.cell(ear_row, 3).value == "The Outer Brood"
    assert ws.cell(ear_row, 3).hyperlink is None


# --- Favors of Fortune Type 5 recommendations ---------------------------------


def _fof_type5_catalog():
    from inventory_parser.slot2_augs.eqresource_search import parse_eqresource_search_html
    from inventory_parser.type5_augs.recommend import build_type5_catalog

    rows = parse_eqresource_search_html(
        (FIXTURES / "eqresource_type5_fof_search.html").read_text(encoding="utf-8")
    )
    pages = {
        178174: "eqresource_fof_type5_nonlore_178174.html",
        178376: "eqresource_fof_type5_lore_178376.html",
    }
    html = {i: (FIXTURES / n).read_text(encoding="utf-8") for i, n in pages.items()}
    catalog = build_type5_catalog(rows, item_html_by_id=html, allow_network=False)
    # Item pages for the other augs are not saved as fixtures. These ids carry the
    # Lore flag on the live EQ Resource pages (checked when this list was captured).
    lore_ids = {
        178577, 178582, 178374, 178583, 178580, 178377, 178375,
        178378, 178379, 178376, 178578, 178579, 178581, 178380,
    }
    return [replace(a, lore=a.item_id in lore_ids) for a in catalog]


def test_type5_catalog_url_is_fof_search() -> None:
    assert TYPE5_CATALOG_URL == "https://items.eqresource.com/itemsearch.php?searchid=519280"


def test_cached_type5_catalog_covers_saved_search() -> None:
    from inventory_parser.type5_augs.recommend import (
        fetch_type5_catalog,
        load_cached_type5_catalog,
    )

    load_cached_type5_catalog.cache_clear()
    catalog = fetch_type5_catalog(allow_network=False, prefer_bundled=True)
    by_id = {a.item_id: a for a in catalog}
    assert len(by_id) == 21
    assert by_id[178376].name == "Mark of Undying Cruelty"
    assert by_id[178376].lore is True
    assert by_id[178174].name == "Totem of Reckless Luck"
    assert by_id[178174].lore is False
    assert by_id[178175].lore is False


def test_lore_flag_reads_flag_line_not_item_lore_text() -> None:
    from inventory_parser.slot2_augs.eqresource_augs import (
        parse_eqresource_item_flags,
        parse_eqresource_lore_flag,
    )

    lore = (FIXTURES / "eqresource_fof_type5_lore_178376.html").read_text(encoding="utf-8")
    plain = (FIXTURES / "eqresource_fof_type5_nonlore_178174.html").read_text(encoding="utf-8")
    assert "lore" in parse_eqresource_item_flags(lore)
    assert parse_eqresource_lore_flag(lore) is True
    assert parse_eqresource_lore_flag(plain) is False
    equipped = (FIXTURES / "eqresource_fof_type7_lore_equipped_178370.html").read_text(
        encoding="utf-8"
    )
    assert parse_eqresource_lore_flag(equipped) is True


def test_type5_catalog_marks_lore_from_item_page() -> None:
    by_id = {a.item_id: a for a in _fof_type5_catalog()}
    assert len(by_id) == 21
    assert by_id[178376].name == "Mark of Undying Cruelty"
    assert by_id[178376].lore is True
    assert by_id[178174].name == "Totem of Reckless Luck"
    assert by_id[178174].lore is False


def test_type5_lore_best_aug_goes_in_one_slot_rest_non_lore() -> None:
    from inventory_parser.type5_augs.recommend import recommend_type5_slots

    catalog = _fof_type5_catalog()
    # Melee class focuses on HDex. Best HDex aug is Lore, so it can be used once.
    picks = recommend_type5_slots(["Head", "Chest", "Legs"], catalog, "WAR")
    names = [picks[k].name for k in ("Head", "Chest", "Legs")]
    assert names[0] == "Nimble Gem of Mirrored Coins"
    assert names[1] == names[2] == "Totem of Reckless Luck"


def test_type5_lore_home_slot_uses_slot_that_wears_it() -> None:
    from inventory_parser.type5_augs.recommend import recommend_type5_slots

    catalog = _fof_type5_catalog()
    picks = recommend_type5_slots(
        ["Head", "Chest", "Legs"], catalog, "WAR", lore_home_slot="Legs"
    )
    assert picks["Legs"].name == "Nimble Gem of Mirrored Coins"
    assert picks["Head"].name == picks["Chest"].name == "Totem of Reckless Luck"


def test_type5_non_lore_best_aug_fills_every_slot() -> None:
    from inventory_parser.type5_augs.recommend import Type5CatalogAug, recommend_type5_slots

    catalog = [
        Type5CatalogAug(1, "Plain Best", {"hdex": 200}, lore=False),
        Type5CatalogAug(2, "Lore Second", {"hdex": 150}, lore=True),
    ]
    picks = recommend_type5_slots(["A", "B", "C"], catalog, "ROG")
    assert {p.name for p in picks.values()} == {"Plain Best"}


def test_type5_focus_stat_follows_class() -> None:
    from inventory_parser.type5_augs.recommend import focus_stat_for_class

    assert focus_stat_for_class("WAR") == "hdex"
    assert focus_stat_for_class("WIZ") == "hint"
    assert focus_stat_for_class("CLR") == "hwis"


def test_type5_skips_vanquisher_slots() -> None:
    from inventory_parser.type5_augs.recommend import recommend_type5_slots

    catalog = _fof_type5_catalog()
    picks = recommend_type5_slots(
        ["Head", "Chest"], catalog, "WIZ", skip_slots=frozenset({"Head"})
    )
    assert picks["Head"] is None
    assert picks["Chest"] is not None


def test_type5_export_adds_recommendations_to_html_and_excel(tmp_path: Path) -> None:
    from inventory_parser.parser import InventoryData, InventoryItem
    from inventory_parser.team_report import CharacterGear, TeamGearReport
    from inventory_parser.type5_augs.build import build_type5_export

    data = InventoryData(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WAR",
        items=[
            InventoryItem("Head", "Helm of Tests", 175860, 1, 3),
            InventoryItem("Head-Slot1", "Empty", 0, 0, 0),
            InventoryItem("Ear", "Earring A", 175914, 1, 4),
            InventoryItem("Ear-Slot2", "Empty", 0, 0, 0),
        ],
    )
    char = CharacterGear(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WAR",
        inventory_data=data,
    )
    team = TeamGearReport(characters=[char], warnings=[])
    export = build_type5_export(
        team,
        type5_slot_by_parent_id={175860: 1, 175914: 2},
        fetch_eqr_augs=False,
        fetch_expansions=False,
        catalog=_fof_type5_catalog(),
    )
    payload = serialize_type5_section(export)
    by_slot = {r["gearSlot"]: r for r in payload["rows"]}
    assert by_slot["Head"]["recommendedName"] == "Nimble Gem of Mirrored Coins"
    assert by_slot["Ear-1"]["recommendedName"] == "Totem of Reckless Luck"
    assert by_slot["Head"]["recommendedId"] == 178579

    out = tmp_path / "type5_rec.xlsx"
    write_team_workbook(team, out, type5=export)
    ws = load_workbook(out)[SHEET_NAME]
    assert ws.cell(1, 12).value == "Recommended"
    values = {ws.cell(r, 2).value: ws.cell(r, 12).value for r in range(2, 4)}
    assert values["Head"] == "Nimble Gem of Mirrored Coins"
    assert values["Ear-1"] == "Totem of Reckless Luck"


def test_type5_html_template_shows_recommended_column() -> None:
    from inventory_parser.package_data import render_team_report_template

    html = render_team_report_template()
    assert 'label: "Recommended"' in html
    assert "recommendedName" in html
