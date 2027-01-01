"""Tests for EQ Resource aug stat fallback."""

from __future__ import annotations

from pathlib import Path

from inventory_parser.slot2_augs.compare import compare_character
from inventory_parser.slot2_augs.eqresource_augs import (
    parse_eqresource_aug_html,
    parse_eqresource_lore_group,
    parse_expansion_from_eqr_html,
    resolve_item_expansions,
)
from inventory_parser.parser import InventoryData, InventoryItem
from inventory_parser.slot2_augs.raidloot import CatalogResult, parse_raidloot_html

FIXTURES = Path(__file__).resolve().parent / "fixtures"
RAIDLOOT = FIXTURES / "raidloot_dex_sample.html"


def _catalog() -> CatalogResult:
    augs = parse_raidloot_html(RAIDLOOT.read_text(encoding="utf-8"), "dex")
    return CatalogResult(
        profile="dex",
        augs=augs,
        fetched_at="test",
        from_cache=False,
        url="http://test",
    )


def test_parse_eqresource_aug_acrobat_dex():
    html = (FIXTURES / "eqresource_aug_175572.html").read_text(encoding="utf-8")
    aug = parse_eqresource_aug_html(html, "dex", item_id=175572)
    assert aug is not None
    assert aug.name.startswith("Acrobat")
    assert aug.focus_heroic == 61
    assert aug.ac == 115
    assert aug.hp == 1750
    assert aug.atk == 68
    assert aug.stats.get("hdex") == 61
    assert aug.stats.get("mana") == 1750
    assert aug.stats.get("spell_damage") == 114
    assert aug.stats.get("heal_amount") == 108
    assert aug.stats.get("clairvoyance") == 139
    assert "Head" in aug.allowed_bases
    assert "Charm" not in aug.allowed_bases
    assert "Range" not in aug.allowed_bases
    assert aug.aug_types == frozenset({7, 8})


def test_parse_eqresource_aug_phantasmal_no_dex_focus():
    html = (FIXTURES / "eqresource_aug_169570.html").read_text(encoding="utf-8")
    aug = parse_eqresource_aug_html(html, "dex", item_id=169570)
    assert aug is not None
    assert "Vigor" in aug.name
    assert aug.focus_heroic == 0  # STR/STA gem, not DEX
    assert aug.ac == 85
    assert aug.hp == 1460


def test_parse_eqresource_joy_fits_charm_range():
    html = (FIXTURES / "eqresource_aug_175169.html").read_text(encoding="utf-8")
    aug = parse_eqresource_aug_html(html, "dex", item_id=175169)
    assert aug is not None
    assert "Charm" in aug.allowed_bases
    assert "Range" in aug.allowed_bases


def test_parse_eqresource_all_except_excludes_ammo():
    """Raidloot-style Slot: All except … must set excluded_bases, not fit everything."""
    html = """
    <font size="+1"><b><center>Test Gem<br></center></b></font>
    Slot: All except Charm, Range, Primary, Secondary, Ammo<br>
    AC: 10<br>HP: 100<br>
    This augmentation fits in slot types: 7 (General: Group), 8 (General: Raid)
    Stamina: 0 + 10
    """
    aug = parse_eqresource_aug_html(html, "dex", item_id=999001)
    assert aug is not None
    assert "Ammo" in aug.excluded_bases
    assert "Charm" in aug.excluded_bases
    assert not aug.fits_gear_slot("Ammo")
    assert not aug.fits_gear_slot("Range")
    assert aug.fits_gear_slot("Head")


def test_parse_type78_focus_aug_with_no_combat_stats():
    """Weapon/focus Type 7/8 augs often lack AC/HP; still parse for equipped compares."""
    html = (FIXTURES / "eqresource_aug_164647_focus.html").read_text(encoding="utf-8")
    aug = parse_eqresource_aug_html(html, "int", item_id=164647)
    assert aug is not None
    assert aug.name.startswith("Complimentary Velium Infused Gem of Striking")
    assert aug.aug_types == frozenset({4, 7, 8})
    assert aug.allowed_bases == frozenset({"Primary", "Range", "Secondary"})
    assert aug.stats == {}
    assert aug.lore is True
    assert aug.lore_group == "Velium Infused Gem of Striking"


def test_focus_aug_range_slot_kept_with_remove_note():
    """Casters keep Velium Infused Gem of Striking in Range; skip upgrade suggestions."""
    from inventory_parser.slot2_augs.profiles import VELIUM_STRIKING_RANGE_NOTE

    html = (FIXTURES / "eqresource_aug_164647_focus.html").read_text(encoding="utf-8")
    data = InventoryData(
        character="Focuslub",
        server="test",
        filepath="Focuslub_test-Inventory.txt",
        class_abbr="WIZ",
        items=[
            InventoryItem("Range", "Test Range", 2, 1, 6),
            InventoryItem(
                "Range-Slot1",
                "Complimentary Velium Infused Gem of Striking",
                164647,
                1,
                0,
            ),
        ],
    )
    report = compare_character(
        data,
        _catalog(),
        artisans_prize_owned=False,
        profile="int",
        class_abbr="WIZ",
        type78_slot_by_parent_id={2: 1},
        fetch_eqr_augs=False,
        eqr_aug_html_by_id={164647: html},
    )
    rng = next(c for c in report.comparisons if c.gear_slot == "Range")
    assert rng.status == "bis"
    assert rng.note == VELIUM_STRIKING_RANGE_NOTE
    assert "not in raidloot catalog" not in (rng.note or "")


def test_unknown_aug_compared_via_eqresource():
    html = (FIXTURES / "eqresource_aug_169570.html").read_text(encoding="utf-8")
    data = InventoryData(
        character="Eqrlub",
        server="test",
        filepath="Eqrlub_test-Inventory.txt",
        items=[
            InventoryItem("Arms", "Test Arms", 1, 1, 6),
            InventoryItem(
                "Arms-Slot2",
                "Phantasmal Luclinite Gem of Vigor",
                169570,
                1,
                0,
            ),
        ],
    )
    report = compare_character(
        data,
        _catalog(),
        artisans_prize_owned=False,
        profile="dex",
        fetch_eqr_augs=False,
        eqr_aug_html_by_id={169570: html},
    )
    arms = next(c for c in report.comparisons if c.gear_slot == "Arms")
    assert arms.status == "upgrade"
    assert arms.recommended_id == 175572
    assert "stats via EQ Resource" not in arms.note
    # 61 HDex - 0 from Phantasmal on dex profile
    assert "+61 HDex" in arms.note
    assert "not in raidloot catalog" not in arms.note


def test_parse_expansion_from_fixtures():
    sor = (FIXTURES / "eqresource_aug_175169.html").read_text(encoding="utf-8")
    nos = (FIXTURES / "eqresource_aug_169570.html").read_text(encoding="utf-8")
    tob = (FIXTURES / "eqresource_chest_173849_mnk.html").read_text(encoding="utf-8")
    assert parse_expansion_from_eqr_html(sor) == "Shattering of Ro"
    assert parse_expansion_from_eqr_html(nos) == "Night of Shadows"
    assert parse_expansion_from_eqr_html(tob) == "The Outer Brood"


def test_resolve_item_expansions_from_overrides():
    html = (FIXTURES / "eqresource_aug_175169.html").read_text(encoding="utf-8")
    result = resolve_item_expansions(
        [175169, 999],
        html_overrides={175169: html},
        allow_network=False,
    )
    assert result[175169] == "Shattering of Ro"
    assert 999 not in result


def test_recommended_owned_when_aug_in_bags():
    """Recommended upgrade present in bags counts as owned (not farm)."""
    html = (FIXTURES / "eqresource_aug_169570.html").read_text(encoding="utf-8")
    data = InventoryData(
        character="Baglub",
        server="test",
        filepath="Baglub_test-Inventory.txt",
        items=[
            InventoryItem("Arms", "Test Arms", 1, 1, 6),
            InventoryItem(
                "Arms-Slot2",
                "Phantasmal Luclinite Gem of Vigor",
                169570,
                1,
                0,
            ),
            InventoryItem("General 1-Slot1", "Acrobat's Gem of Uprising", 175572, 1, 0),
        ],
    )
    report = compare_character(
        data,
        _catalog(),
        artisans_prize_owned=False,
        profile="dex",
        fetch_eqr_augs=False,
        eqr_aug_html_by_id={169570: html},
    )
    arms = next(c for c in report.comparisons if c.gear_slot == "Arms")
    assert arms.status == "upgrade"
    assert arms.recommended_id == 175572
    assert arms.recommended_owned is True
    assert 175572 in report.owned_item_ids


def test_recommended_not_owned_when_missing_from_inventory():
    html = (FIXTURES / "eqresource_aug_169570.html").read_text(encoding="utf-8")
    data = InventoryData(
        character="Needlub",
        server="test",
        filepath="Needlub_test-Inventory.txt",
        items=[
            InventoryItem("Arms", "Test Arms", 1, 1, 6),
            InventoryItem(
                "Arms-Slot2",
                "Phantasmal Luclinite Gem of Vigor",
                169570,
                1,
                0,
            ),
        ],
    )
    report = compare_character(
        data,
        _catalog(),
        artisans_prize_owned=False,
        profile="dex",
        fetch_eqr_augs=False,
        eqr_aug_html_by_id={169570: html},
    )
    arms = next(c for c in report.comparisons if c.gear_slot == "Arms")
    assert arms.recommended_id == 175572
    assert arms.recommended_owned is False
    assert 175572 not in report.owned_item_ids


def test_parse_eqresource_lore_group_name():
    snippet = (
        'Lore Group: <a href="itemsearch.php?loregroup=Intellect or Might of '
        'Unraveling Order">Intellect or Might of Unraveling Order</a>'
    )
    assert (
        parse_eqresource_lore_group(snippet)
        == "Intellect or Might of Unraveling Order"
    )
    encoded = (
        'Lore Group: <a href="itemsearch.php?loregroup=Intellect+or+Might+'
        'of+Unraveling+Order">Intellect or Might of Unraveling Order</a>'
    )
    assert (
        parse_eqresource_lore_group(encoded)
        == "Intellect or Might of Unraveling Order"
    )
    apostrophe = (
        'Lore Group: <a href="itemsearch.php?loregroup=Cloak of Fortune\'s Fool">'
        "Cloak of Fortune's Fool</a>"
    )
    assert parse_eqresource_lore_group(apostrophe) == "Cloak of Fortune's Fool"
    html = """
    <font size="+1"><b><center>Mystic's Gem of Unraveling Order<br><br></center></b></font>
    Slot: Arms, Back, Chest, Ear, Face, Feet, Finger, Hands, Head
    <td>AC:<br>HP:<br>Mana:<br>End:<br></td>
    <td>115<br>1470<br>2040<br>2040<br></td>
    Lore Group: <a href="itemsearch.php?loregroup=Intellect or Might of Unraveling Order">Intellect or Might of Unraveling Order</a>
    """
    aug = parse_eqresource_aug_html(html, "int", item_id=175573)
    assert aug is not None
    assert aug.lore_group == "Intellect or Might of Unraveling Order"


def test_parse_eqresource_type5_green_gem():
    html = (FIXTURES / "eqresource_aug_173378.html").read_text(encoding="utf-8")
    aug = parse_eqresource_aug_html(html, "wis", item_id=173378)
    assert aug is not None
    assert aug.name == "Immovable Green Gem"
    assert aug.aug_types == frozenset({5})
    assert aug.stats.get("hwis") == 63
    from inventory_parser.slot2_augs.raidloot import is_type78_aug

    assert not is_type78_aug(aug)
    assert not is_type78_aug(aug, require_known=True)


def test_type5_equipped_is_not_recommended_to_other_slots():
    html = (FIXTURES / "eqresource_aug_173378.html").read_text(encoding="utf-8")
    data = InventoryData(
        character="Shamlub",
        server="test",
        filepath="Shamlub_test-Inventory.txt",
        class_abbr="SHM",
        items=[
            InventoryItem("Head", "Test Helm", 1, 1, 6),
            InventoryItem("Head-Slot2", "Immovable Green Gem", 173378, 1, 0),
            InventoryItem("Charm", "Test Charm", 2, 1, 6),
            InventoryItem("Charm-Slot2", "Empty", 0, 0, 0),
        ],
    )
    report = compare_character(
        data,
        _catalog(),
        artisans_prize_owned=False,
        profile="wis",
        class_abbr="SHM",
        fetch_eqr_augs=False,
        eqr_aug_html_by_id={173378: html},
        type78_slot_by_parent_id={1: 2, 2: 2},
    )
    rec_ids = {c.recommended_id for c in report.comparisons}
    assert 173378 not in rec_ids
    head = next(c for c in report.comparisons if c.gear_slot == "Head")
    assert head.current_id == 173378
    assert head.recommended_id != 173378


def test_resolve_eqresource_augs_fetches_missing_pages_in_parallel(monkeypatch) -> None:
    import threading
    import time

    from inventory_parser.slot2_augs.eqresource_augs import resolve_eqresource_augs

    html = (FIXTURES / "eqresource_aug_175572.html").read_text(encoding="utf-8")
    pages = {175572: html, 175573: html}
    lock = threading.Lock()
    active = 0
    max_active = 0

    def fake_get(item_id: int) -> str:
        nonlocal active, max_active
        with lock:
            active += 1
            max_active = max(max_active, active)
        time.sleep(0.05)
        with lock:
            active -= 1
        return pages[item_id]

    monkeypatch.setattr(
        "inventory_parser.slot2_augs.eqresource_augs.get_eqresource_item_html",
        fake_get,
    )
    monkeypatch.setattr(
        "inventory_parser.slot2_augs.eqresource_augs._load_cache",
        lambda: {},
    )
    saved = {}

    def fake_save(data):
        saved.update(data)

    monkeypatch.setattr(
        "inventory_parser.slot2_augs.eqresource_augs._save_cache",
        fake_save,
    )
    result = resolve_eqresource_augs(
        [175572, 175573],
        "dex",
        polite_delay_s=0,
        allow_network=True,
    )
    assert set(result) == {175572, 175573}
    assert max_active >= 2
    assert "dex:175572" in saved
