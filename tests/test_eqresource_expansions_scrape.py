"""Registry, multi-tier raidgear, weapons, and spell-search parsing."""

from __future__ import annotations

from inventory_parser.eqresource_expansions import scrapable_slugs
from inventory_parser.raid_bis.catalog import (
    _merge_raidgear_candidates,
    fetch_raidgear_slot,
    merge_hydrated,
    parse_item_page,
    parse_raidgear_html,
)
from inventory_parser.raid_bis.models import RaidGearCandidate, WEAPON_TYPE_SLOTS
from inventory_parser.slot2_augs.paths import (
    is_cache_json_filename,
    is_raid_bis_catalog_filename,
)
from inventory_parser.spell_scrape import parse_spell_search_html, spell_search_url
from inventory_parser.target_expansion import raid_bis_config


def test_registry_lists_fof_and_live_slugs() -> None:
    from inventory_parser.eqresource_expansions import EQRESOURCE_BY_SLUG

    slugs = scrapable_slugs()
    assert slugs[0] == "fof"
    assert "sor" in slugs
    assert "nos" in slugs
    assert "voa" in slugs
    assert "hot" in slugs
    assert EQRESOURCE_BY_SLUG["sor"].raidvendor.endswith("raidvendorgood.php")
    assert EQRESOURCE_BY_SLUG["tob"].raidvendor.endswith("raidvendor.php")
    assert EQRESOURCE_BY_SLUG["hot"].raidvendor == ""
    assert EQRESOURCE_BY_SLUG["fof"].raidvendor.endswith("raidvendor.php")
    assert EQRESOURCE_BY_SLUG["fof"].currency_fallback == "Duplicitous Mark"
    assert "loregroup=Cloak%20of%20Fortune%27s%20Fool" in EQRESOURCE_BY_SLUG["fof"].evolver
    fof = raid_bis_config("Favors of Fortune")
    assert fof is not None
    assert fof["slug"] == "fof"
    assert fof["evolver"] == EQRESOURCE_BY_SLUG["fof"].evolver
    assert "evolver" not in (raid_bis_config("Shattering of Ro") or {})
    assert raid_bis_config("House of Thule") is not None
    assert raid_bis_config("House of Thule")["slug"] == "hot"
    assert "raidvendor" not in raid_bis_config("House of Thule")


def test_cache_filenames_match_eqgm_web_layout() -> None:
    assert is_cache_json_filename("raid_bis_catalog.json")
    assert is_cache_json_filename("raid_bis_catalog_tob.json")
    assert is_cache_json_filename("raid_bis_catalog_nos.json")
    assert is_cache_json_filename("raid_bis_item_cache.json")
    assert is_raid_bis_catalog_filename("raid_bis_catalog_ls.json")
    assert not is_raid_bis_catalog_filename("raid_bis_item_cache.json")
    assert not is_cache_json_filename("evil.json")


def test_weapon_type_slots_cover_eqresource_dropdown() -> None:
    types = {t for t, _slot in WEAPON_TYPE_SLOTS}
    assert {"1hs", "1hb", "1hp", "2hs", "2hb", "2hp", "hth", "bow", "shield"} <= types


def test_parse_item_page_raid_tier_3_and_4() -> None:
    html_t3 = """
    <html><body>
    <h2>Sample Blade</h2>
    Slot: Primary<br>
    Class: WAR<br>
    Raid - Tier 3
    <img src="itemimages/123.png">
    </body></html>
    """
    item = parse_item_page(html_t3, 999001, name_hint="Sample Blade")
    assert item is not None
    assert item.tier == "T3"

    html_t4 = html_t3.replace("Tier 3", "Tier 4")
    item4 = parse_item_page(html_t4, 999002, name_hint="Sample Blade")
    assert item4 is not None
    assert item4.tier == "T4"


def test_merge_hydrated_preserves_raidgear_source() -> None:
    base = RaidGearCandidate(
        item_id=1,
        name="Ear Stub",
        slots=frozenset({"Ear"}),
        source="EQ Resource raidgear",
    )
    extra = RaidGearCandidate(
        item_id=1,
        name="Fancy Ear",
        stats={"ac": 12},
        slots=frozenset({"Ear"}),
        source="EQ Resource",
    )
    merged = merge_hydrated(base, extra)
    assert merged.source == "EQ Resource raidgear"
    assert merged.name == "Fancy Ear"
    assert merged.stats.get("ac") == 12


def test_merge_raidgear_candidates_prefers_richer_row() -> None:
    a = RaidGearCandidate(item_id=1, name="Item 1", slots=frozenset({"Ear"}), tier="T1")
    b = RaidGearCandidate(
        item_id=1,
        name="Real Ear",
        stats={"ac": 10},
        slots=frozenset({"Ear"}),
        tier="T2",
        icon_id="5",
        source="EQ Resource raidgear",
    )
    merged = _merge_raidgear_candidates([a, b])
    assert len(merged) == 1
    assert merged[0].name == "Real Ear"
    assert merged[0].tier == "T2"
    assert merged[0].stats.get("ac") == 10


def test_fetch_raidgear_slot_merges_multi_tier_overrides() -> None:
    html_t1 = """
    <table><tr><td>Item Name</td><td>AC</td></tr>
    <tr><td><a href="items.php?id=1001">Ear One</a></td><td>5</td></tr>
    </table>
    Search results for <b><font>Ear</font></b>
    """
    html_t2 = """
    <table><tr><td>Item Name</td><td>AC</td></tr>
    <tr><td><a href="items.php?id=1001">Ear One Better</a></td><td>9</td></tr>
    <tr><td><a href="items.php?id=1002">Ear Two</a></td><td>7</td></tr>
    </table>
    Search results for <b><font>Ear</font></b>
    """
    urls, items = fetch_raidgear_slot(
        "ear",
        "Ear",
        allow_network=False,
        html_overrides={
            "raidgear:ear:t1": html_t1,
            "raidgear:ear:t2": html_t2,
        },
        tiers=("1", "2"),
    )
    assert len(urls) == 2
    by_id = {i.item_id: i for i in items}
    assert set(by_id) == {1001, 1002}
    assert by_id[1001].name == "Ear One Better"
    assert by_id[1001].stats.get("ac") == 9


def test_parse_spell_search_accepts_levels_below_121_with_hint() -> None:
    html = """
    <h2><center>Level 95</center></h2>
    <tr>
      <td><a href=spells.php?id=55501>Ancient Bolt Rk. III</a></td>
      <td><img src="images/voa.jpg"></td>
    </tr>
    <tr>
      <td><a href=spells.php?id=55502>Ancient Bolt Rk. II</a></td>
      <td><img src="images/voa.jpg"></td>
    </tr>
    """
    # Default 121–130 filter drops level 95.
    assert parse_spell_search_html(html) == []

    spells = parse_spell_search_html(html, level_min=None, level_max=None)
    assert len(spells) == 1
    assert spells[0]["spell_id"] == 55501
    assert spells[0]["expansion"] == "Veil of Alaris"
    assert spells[0]["level"] == 95

    # Icon missing but expansion_hint provided.
    html_no_img = """
    <h2><center>Level 80</center></h2>
    <tr><td><a href=spells.php?id=60001>Old Spell Rk. III</a></td></tr>
    """
    hinted = parse_spell_search_html(
        html_no_img,
        level_min=None,
        level_max=None,
        expansion_hint="Rain of Fear",
    )
    assert len(hinted) == 1
    assert hinted[0]["expansion"] == "Rain of Fear"


def test_spell_search_url_includes_expac() -> None:
    url = spell_search_url(class_abbr="WIZ", expac="nos")
    assert "spells.eqresource.com/spellsearch.php?" in url
    assert "class=wiz" in url
    assert "expac=nos" in url
    assert "source=live" in url


def test_parse_raidgear_weapon_row() -> None:
    html = """
    <table><tr><td>Item Name</td><td>AC</td></tr>
    <tr><td><a href="items.php?id=2001">Raid Sword</a></td><td>0</td></tr>
    </table>
    """
    items = parse_raidgear_html(html, default_slot="Primary", default_tier="T2")
    assert len(items) == 1
    assert items[0].item_id == 2001
    assert items[0].slots == frozenset({"Primary"})
    assert items[0].tier == "T2"
