"""Favors of Fortune launch checks: gear tiers, vendor, raid BiS layout, unmade, runes, spells."""

from __future__ import annotations

import json
from pathlib import Path

from inventory_parser.achievement_parser import EXPANSIONS_NEWEST_FIRST, parse_achievements_file
from inventory_parser.gear_tiers import classify_gear_tier, tier_rank
from inventory_parser.package_data import read_data_text
from inventory_parser.raid_bis.catalog import (
    parse_evolver_search_html,
    parse_raidarmor_html,
    parse_raidgear_html,
    should_skip_name,
)
from inventory_parser.raid_bis.vendor import (
    diminished_for_slot,
    ore_for_slot,
    parse_raidvendor_html,
)
from inventory_parser.rune_inventory import load_rune_inventory_config
from inventory_parser.spell_catalog import load_spell_catalog
from inventory_parser.spell_runes import load_rune_config, missing_rune_expansion_groups
from inventory_parser.target_expansion import CURRENT_RAID_TIER_BY_EXPANSION
from inventory_parser.unmade_gear import parse_unmade_material

FIXTURES = Path(__file__).resolve().parent / "fixtures"
FOF_VENDOR_URL = "https://fof.eqresource.com/raidvendor.php"


def _read(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


# --- gear tiers --------------------------------------------------------------


def test_fof_gear_tiers_by_name() -> None:
    assert classify_gear_tier("Gilded Thorns Helm").code == "FOF-R2"
    assert classify_gear_tier("Plate of Veiled Whispers").code == "FOF-R1"
    assert classify_gear_tier("Mirrored Coins Bracer").code == "FOF-G3"
    assert classify_gear_tier("Gem of Unraveling Mind").code == "FOF-G2"
    assert classify_gear_tier("Gem of Sworn Devotion").code == "FOF-G1"


def test_fof_tiers_rank_above_sor_and_current_raid_is_r2() -> None:
    assert tier_rank("FOF-R2") > tier_rank("FOF-R1") > tier_rank("FOF-G3")
    assert tier_rank("FOF-G1") > tier_rank("SOR-R2")
    assert CURRENT_RAID_TIER_BY_EXPANSION["Favors of Fortune"] == "FOF-R2"


def test_fof_vendor_json_names_are_r1() -> None:
    data = json.loads(read_data_text("fof_r1_vendor_items.json"))
    names = {item["name"] for item in data["items"]}
    assert len(names) >= 50
    assert all(item.get("tier_code", data.get("tier_code")) == "FOF-R1" for item in data["items"])
    assert all("&#" not in name and "&amp;" not in name for name in names)
    assert classify_gear_tier("Band of Fortune").code == "FOF-R1"
    assert classify_gear_tier("Shoulders of Fortune").code == "FOF-R1"
    assert classify_gear_tier("Heart's Gambit").code == "FOF-R1"
    assert classify_gear_tier("Summoner's Golden Bangle").code == "FOF-R1"
    assert not any("Fortune's Fool" in n for n in names)


def test_fortunes_fool_cloak_matches_no_tier() -> None:
    # Evolver rule: final augment row and no gear tier. Do not invent a pattern for it.
    assert classify_gear_tier("Glinting Cloak of Fortune's Fool") is None


# --- raid vendor / armor / gear (new EQ Resource layout) ----------------------


def test_fof_raidvendor_layout_parses() -> None:
    vendor = parse_raidvendor_html(_read("eqresource_raidvendor_fof.html"), url=FOF_VENDOR_URL)
    assert vendor.currency_name == "Duplicitous Mark"
    assert vendor.currency_id == 178972
    assert len(vendor.items) >= 80
    wrist = diminished_for_slot(vendor, "Wrist")
    assert wrist is not None
    assert wrist.name == "Forlorn Wrist Armor of Veiled Whispers"
    ore = ore_for_slot(vendor, "Back")
    assert ore is not None
    assert ore.name == "Gilded Cloak Fastener"


def test_fof_raidarmor_layout_parses_both_tiers() -> None:
    items = parse_raidarmor_html(_read("eqresource_raidarmor_fof.html"))
    assert len(items) == 224
    assert {i.tier for i in items} == {"T1", "T2"}
    assert sum(1 for i in items if i.tier == "T1") == 112
    wrist = next(i for i in items if i.name == "WAR Wrist")
    assert wrist.classes == frozenset({"WAR"})
    assert wrist.slots == frozenset({"Wrist"})


def test_fof_raidgear_back_page_parses_with_stats() -> None:
    items = parse_raidgear_html(_read("eqresource_raidgear_fof_back.html"), default_slot="Back")
    names = {i.name for i in items}
    assert "Cloak of Divine Burden" in names
    assert "Cloak of Scorn's Echo" in names
    assert all(i.stats for i in items)


def test_fortunes_fool_cloaks_parse_as_evolver_back_items() -> None:
    assert not should_skip_name("Glinting Cloak of Fortune's Fool")
    assert not should_skip_name("Cloak of Divine Burden")
    html = """
    <table>
    <tr><td>Icon</td><td>Item Name</td><td>AC</td><td>HP</td><td>HCha</td></tr>
    <tr>
      <td><img src="itemimages/14624.png"></td>
      <td><a href=items.php?id=174830>Glinting Cloak of Fortune's Fool</a></td>
      <td>985</td><td>28000</td><td>75</td>
    </tr>
    <tr>
      <td><img src="itemimages/14617.png"></td>
      <td><a href=items.php?id=174816>Drained Rusted Cloak of Fortune's Fool</a></td>
      <td>567</td><td>17500</td><td>53</td>
    </tr>
    </table>
    """
    url = (
        "https://items.eqresource.com/itemsearch.php"
        "?loregroup=Cloak%20of%20Fortune%27s%20Fool"
    )
    items = parse_evolver_search_html(html, url=url)
    by_id = {item.item_id: item for item in items}
    assert set(by_id) == {174830, 174816}
    glinting = by_id[174830]
    assert glinting.name == "Glinting Cloak of Fortune's Fool"
    assert glinting.slots == frozenset({"Back"})
    assert glinting.stats["ac"] == 985
    assert glinting.stats["hp"] == 28000
    assert glinting.stats["hcha"] == 75
    assert glinting.lore_group == "Cloak of Fortune's Fool"
    assert glinting.icon_id == "14624"
    assert glinting.source == "EQ Resource evolver"
    assert glinting.tier == ""


def test_raid_bis_has_no_raidloot_fallback() -> None:
    import inventory_parser.raid_bis.catalog as catalog

    assert not hasattr(catalog, "_raidloot_fallback")
    assert not hasattr(catalog, "parse_raidloot_armor_html")


# --- unmade gear --------------------------------------------------------------


def test_fof_unmade_forlorn_container_is_t1() -> None:
    mat = parse_unmade_material("Forlorn Wrist Armor of Veiled Whispers")
    assert mat is not None
    assert (mat.expansion, mat.material, mat.target_tier) == ("FoF", "T1", "FOF-R1")
    assert mat.target_slot == "Wrist-1"  # same slot naming as the ToB bound containers
    head = parse_unmade_material("Forlorn Head Armor of Veiled Whispers")
    assert head is not None
    assert head.target_slot == "Head"


def test_fof_unmade_gilded_tradeskill_mat_is_t2() -> None:
    mat = parse_unmade_material("Gilded Essence of Power")
    assert mat is not None
    assert (mat.expansion, mat.material, mat.target_tier) == ("FoF", "T2", "FOF-R2")
    assert mat.target_slot == "Primary"


def test_fof_gilded_ore_is_not_unmade() -> None:
    assert parse_unmade_material("Gilded Cloak Fastener Ore") is None


# --- runes and spells ---------------------------------------------------------


def test_fof_rune_family_and_band() -> None:
    families = {f.id: f for f in load_rune_inventory_config().families}
    assert families["fof"].suffix == "Artful Strategem"
    groups = {g.key: g for g in missing_rune_expansion_groups()}
    assert groups["fof"].turn_in_theme == "{Tier} Artful Strategem"
    assert missing_rune_expansion_groups()[0].key == "fof"
    band = next(b for b in load_rune_config().blocks if b.level_start == 126)
    assert band.level_end == 130
    assert "Favors of Fortune (FoF)" in band.expansions
    assert "Artful Strategem" in band.turn_in_theme


def test_fof_spell_catalog_has_live_rows() -> None:
    catalog = load_spell_catalog()
    fof = [
        entry
        for class_spells in catalog.spells_by_class.values()
        for entry in class_spells.values()
        if entry.expansion == "Favors of Fortune"
    ]
    assert len(fof) == 56
    assert all(126 <= e.level <= 130 for e in fof)
    hit = catalog.lookup("WAR", 127, "Enigmatic Expanse Rk. III")
    assert hit is not None
    assert hit.expansion == "Favors of Fortune"
    assert hit.spell_id == 74019


# --- achievements -------------------------------------------------------------


def test_fof_is_newest_achievement_expansion(tmp_path: Path) -> None:
    assert EXPANSIONS_NEWEST_FIRST[0] == ("Favors of Fortune", 2026)
    path = tmp_path / "Test_server-Achievements.txt"
    path.write_text(
        "Favors of Fortune: General\n"
        "C\tAmaranth, Plane of Love Traveler\n"
        "I\tAvarice, Plane of Greed Traveler\n",
        encoding="utf-8",
    )
    parsed = parse_achievements_file(path)
    names = {(a.name, a.complete) for a in parsed.top_level}
    assert ("Amaranth, Plane of Love Traveler", True) in names
    assert ("Avarice, Plane of Greed Traveler", False) in names
