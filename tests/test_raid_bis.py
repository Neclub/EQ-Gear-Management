from pathlib import Path

from inventory_parser.export_bundle import build_export_bundle
from inventory_parser.html_export import extract_report_json, write_team_html
from inventory_parser.items import EquippedItem
from inventory_parser.raid_bis.catalog import parse_raidarmor_html, parse_raidgear_html, parse_item_page
from inventory_parser.raid_bis.compare import (
    CharacterRaidBis,
    build_ideal_loadout,
    collect_paperdoll_icon_ids,
    compare_character,
    format_stat_deltas,
    merge_previous_expansion_ears,
    missing_paperdoll_icons,
    rank_tuple,
    score_stats,
)
from inventory_parser.raid_bis.models import (
    RaidGearCandidate,
    RaidVendorCatalog,
    RaidVendorItem,
)
from inventory_parser.slot2_augs.weights import resolve_weights
from inventory_parser.team_report import CharacterGear

FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLES = Path(__file__).resolve().parents[1] / "Examples"
ARMOR_HTML = FIXTURES / "eqresource_raidarmor_sor.html"
GEAR_HTML = FIXTURES / "eqresource_raidgear_sor.html"
VENDOR_HTML = FIXTURES / "eqresource_raidvendor_sor.html"


def _cand(**kwargs) -> RaidGearCandidate:
    return RaidGearCandidate(**kwargs)


def test_parse_raidarmor_class_locked_chest():
    items = parse_raidarmor_html(ARMOR_HTML.read_text(encoding="utf-8"))
    war = [i for i in items if i.fits_slot("Chest") and i.fits_class("WAR")]
    clr = [i for i in items if i.fits_slot("Chest") and i.fits_class("CLR")]
    assert war
    assert clr
    assert {i.item_id for i in war}.isdisjoint({i.item_id for i in clr})
    loadout = build_ideal_loadout(items, class_abbr="WAR")
    chest = loadout.get("Chest")
    assert chest is not None
    assert chest.fits_class("WAR")
    assert not chest.fits_class("CLR")


def test_parse_raidgear_back_table():
    items = parse_raidgear_html(
        GEAR_HTML.read_text(encoding="utf-8"),
        default_slot="Back",
    )
    names = {i.name for i in items}
    assert "Ice Veined Fire Cloak" in names
    cloak = next(i for i in items if i.item_id == 175726)
    assert cloak.stats.get("ac") == 879
    assert cloak.icon_id == "3684"
    assert "Back" in cloak.slots
    assert cloak.classes is None
    assert not cloak.fits_class("ENC")


def test_t1_can_beat_t2_on_weights():
    t1 = _cand(
        item_id=1,
        name="T1 Chest",
        stats={"ac": 1200, "hdex": 20},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T1",
    )
    t2 = _cand(
        item_id=2,
        name="T2 Chest",
        stats={"ac": 800, "hdex": 40},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    weights = resolve_weights("WAR", "Chest")
    assert score_stats(t1.stats, weights) > score_stats(t2.stats, weights)
    loadout = build_ideal_loadout([t1, t2], class_abbr="WAR")
    assert loadout["Chest"].item_id == 1


def test_displayed_stat_deltas_are_trimmed():
    deltas = {
        "ac": 75,
        "hp": 4047,
        "mana": 4206,
        "endurance": 4206,
        "hdex": 17,
        "hint": 6,
        "hwis": 5,
        "spell_damage": -54,
        "heal_amount": 79,
    }
    pal = format_stat_deltas(deltas, class_abbr="PAL")
    assert pal == "+75 AC, +4047 HP, +4206 Mana, +17 HDex"
    assert "Spell Damage" not in pal
    war = format_stat_deltas(deltas, class_abbr="WAR")
    assert war == "+75 AC, +4047 HP, +17 HDex"
    assert "Mana" not in war
    shd = format_stat_deltas(deltas, class_abbr="SHD")
    assert shd == pal
    mnk = format_stat_deltas(deltas, class_abbr="MNK")
    assert mnk == "+4047 HP, +17 HDex"
    assert "AC" not in mnk
    assert "Mana" not in mnk
    rog = format_stat_deltas(deltas, class_abbr="ROG")
    assert rog == mnk
    ber = format_stat_deltas(deltas, class_abbr="BER")
    assert ber == mnk
    mag = format_stat_deltas(deltas, class_abbr="MAG")
    assert mag == "+4047 HP, +4206 Mana, +6 HInt, -54 Spell Damage"
    clr = format_stat_deltas(deltas, class_abbr="CLR")
    assert clr == "+4047 HP, +4206 Mana, +5 HWis, -54 Spell Damage"


def test_mag_pins_pet_focus_ear():
    focus = _cand(
        item_id=175913,
        name="Summoner's Earring of Resonant Fracture",
        stats={"spell_damage": 170, "hint": 71, "ac": 515},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        tier="T2",
        focus="Enhanced Minion XXXVIII",
        lore_group="summoner-t2",
    )
    t1_focus = _cand(
        item_id=175713,
        name="Flame-Dipped Jasper Ear Spike",
        stats={"spell_damage": 400, "hint": 90, "ac": 900, "hp": 25000, "mana": 26000},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        tier="T1",
        focus="Enhanced Minion XXXVII",
        lore_group="flame-t1",
    )
    fancy = _cand(
        item_id=99,
        name="Fancy Caster Stud",
        stats={"spell_damage": 400, "hint": 90, "ac": 900},
        classes=frozenset({"MAG", "WIZ", "ENC"}),
        slots=frozenset({"Ear"}),
        tier="T2",
        lore_group="fancy",
    )
    loadout = build_ideal_loadout([focus, t1_focus, fancy], class_abbr="MAG")
    ear_ids = {loadout[s].item_id for s in ("Ear-1", "Ear-2") if s in loadout}
    assert 175913 in ear_ids
    pin = loadout["Ear-1"] if loadout["Ear-1"].is_pet_focus_ear() else loadout["Ear-2"]
    assert pin.item_id == 175913
    assert pin.enhanced_minion_level() == 38
    # Weighted stats prefer the T1 ear; EM rank must still pin T2.
    assert rank_tuple(t1_focus, "MAG", "Ear-1") < rank_tuple(focus, "MAG", "Ear-1")
    assert focus.pet_focus_rank_tuple() < t1_focus.pet_focus_rank_tuple()


def test_bst_picks_highest_em_over_better_stats():
    from inventory_parser.raid_bis.models import roman_to_int

    assert roman_to_int("XXXVIII") == 38
    assert roman_to_int("XXXVII") == 37
    assert roman_to_int("XL") == 40
    assert roman_to_int("38") == 38

    low_em = _cand(
        item_id=10,
        name="Fat Stats Pet Ear",
        stats={"spell_damage": 500, "hint": 99, "ac": 999, "hp": 30000, "mana": 30000},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        tier="T1",
        focus="Enhanced Minion XXXVII",
        lore_group="fat-t1",
    )
    high_em = _cand(
        item_id=20,
        name="Thin Stats Pet Ear",
        stats={"spell_damage": 100, "hint": 40, "ac": 400, "hp": 10000, "mana": 10000},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        tier="T2",
        focus="Enhanced Minion XXXVIII",
        lore_group="thin-t2",
    )
    loadout = build_ideal_loadout([low_em, high_em], class_abbr="BST")
    pin = next(loadout[s] for s in ("Ear-1", "Ear-2") if s in loadout and loadout[s].is_pet_focus_ear())
    assert pin.item_id == 20
    assert pin.enhanced_minion_level() == 38


def test_pet_focus_score_gain_uses_em_delta():
    low = _cand(
        item_id=10,
        name="Old Pet Ear",
        stats={"spell_damage": 500, "hint": 99, "hp": 30000},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        focus="Enhanced Minion XXXVII",
    )
    high = _cand(
        item_id=20,
        name="New Pet Ear",
        stats={"spell_damage": 100, "hint": 40, "hp": 10000},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        focus="Enhanced Minion XXXVIII",
    )
    ch = CharacterGear(
        character="Maglub",
        server="test",
        filepath="x",
        class_abbr="MAG",
    )
    ch.slots["Ear-1"] = EquippedItem(name=low.name, item_id=low.item_id)
    report = compare_character(ch, [low, high], equipped_stats={10: low})
    pin = next(s for s in report.slots if s.pet_focus)
    assert pin.recommended_id == 20
    assert pin.status == "upgrade"
    assert pin.score_gain == 1.0


def test_war_is_not_pinned_to_pet_focus():
    focus = _cand(
        item_id=175913,
        name="Summoner's Earring of Resonant Fracture",
        stats={"ac": 515, "hdex": 41},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        focus="Enhanced Minion XXXVIII",
    )
    war_ear = _cand(
        item_id=50,
        name="Plate Stud",
        stats={"ac": 900, "hdex": 50},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
    )
    loadout = build_ideal_loadout([focus, war_ear], class_abbr="WAR")
    for slot in ("Ear-1", "Ear-2"):
        if slot in loadout:
            assert loadout[slot].item_id != 175913
            assert not loadout[slot].is_pet_focus_ear()


def test_enc_is_not_recommended_pet_focus_ear():
    focus = _cand(
        item_id=175913,
        name="Summoner's Earring of Resonant Fracture",
        stats={"spell_damage": 400, "hint": 90, "ac": 900, "hp": 20000, "mana": 22000},
        classes=frozenset({"MAG", "BST", "NEC"}),
        slots=frozenset({"Ear"}),
        focus="Enhanced Minion XXXVIII",
    )
    unknown = _cand(
        item_id=175713,
        name="Flame-Dipped Jasper Ear Spike",
        stats={"spell_damage": 380, "hint": 88, "ac": 800, "hp": 19000, "mana": 21000},
        classes=None,
        slots=frozenset({"Ear"}),
        focus="Enhanced Minion XXXVII",
    )
    caster = _cand(
        item_id=99,
        name="Fancy Caster Stud",
        stats={"spell_damage": 200, "hint": 70, "ac": 500, "hp": 15000, "mana": 16000},
        classes=frozenset({"MAG", "WIZ", "ENC"}),
        slots=frozenset({"Ear"}),
        lore_group="fancy",
    )
    loadout = build_ideal_loadout([focus, unknown, caster], class_abbr="ENC")
    ear_ids = {loadout[s].item_id for s in ("Ear-1", "Ear-2") if s in loadout}
    assert ear_ids == {99}
    for slot in ("Ear-1", "Ear-2"):
        if slot in loadout:
            assert not loadout[slot].is_pet_focus_ear()

    ch = CharacterGear(
        character="Maenii",
        server="bristle",
        filepath="x",
        class_abbr="ENC",
    )
    report = compare_character(ch, [focus, unknown, caster])
    recommended = [
        row.recommended_id
        for row in report.slots
        if row.gear_slot.startswith("Ear")
    ]
    assert 99 in recommended
    assert 175913 not in recommended
    assert 175713 not in recommended
    for row in report.slots:
        if row.gear_slot.startswith("Ear"):
            assert row.pet_focus is False
            assert "pet focus" not in (row.note or "").casefold()


def test_class_all_roundtrips_in_catalog_cache():
    from inventory_parser.raid_bis.catalog import (
        _candidate_from_dict,
        _candidate_to_dict,
    )

    all_class = _cand(
        item_id=10,
        name="Everyone Cloak",
        stats={"ac": 1},
        classes=frozenset(),
        slots=frozenset({"Back"}),
    )
    unknown = _cand(
        item_id=11,
        name="Mystery Ear",
        stats={"ac": 1},
        classes=None,
        slots=frozenset({"Ear"}),
    )
    stored_all = _candidate_to_dict(all_class)
    stored_unknown = _candidate_to_dict(unknown)
    stored_pet = _candidate_to_dict(
        _cand(
            item_id=175913,
            name="Summoner's Earring of Resonant Fracture",
            classes=frozenset({"MAG", "BST", "NEC"}),
            slots=frozenset({"Ear"}),
        )
    )
    assert stored_all["class_all"] is True
    assert stored_all["classes"] == sorted(
        {
            "WAR",
            "PAL",
            "SHD",
            "MNK",
            "RNG",
            "ROG",
            "BST",
            "BRD",
            "BER",
            "ENC",
            "WIZ",
            "MAG",
            "NEC",
            "SHM",
            "CLR",
            "DRU",
        }
    )
    assert "ENC" in stored_all["classes"]
    assert stored_unknown["classes"] is None
    assert stored_unknown["class_all"] is False
    assert stored_pet["classes"] == ["BST", "MAG", "NEC"]
    assert stored_pet["class_all"] is False
    assert _candidate_from_dict(stored_all).fits_class("ENC")
    assert not _candidate_from_dict(stored_unknown).fits_class("ENC")
    assert _candidate_from_dict(stored_pet).fits_class("MAG")
    assert not _candidate_from_dict(stored_pet).fits_class("ENC")
    legacy_empty = _candidate_from_dict(
        {"item_id": 12, "name": "Legacy", "classes": [], "slots": ["Ear"]}
    )
    assert legacy_empty.classes is None
    assert not legacy_empty.fits_class("ENC")
    legacy_all_token = _candidate_from_dict(
        {"item_id": 13, "name": "Legacy All", "classes": ["ALL"], "slots": ["Back"]}
    )
    assert legacy_all_token.fits_class("ENC")
    assert legacy_all_token.fits_class("WAR")


def test_unknown_classes_are_not_treated_as_all():
    ear = _cand(
        item_id=1,
        name="Summoner's Earring of Resonant Fracture",
        stats={"spell_damage": 400, "hint": 90},
        classes=None,
        slots=frozenset({"Ear"}),
        focus="Enhanced Minion XXXVIII",
    )
    assert not ear.fits_class("ENC")
    assert not ear.fits_class("MAG")
    assert not ear.is_pet_focus_ear()
    loadout = build_ideal_loadout([ear], class_abbr="ENC")
    assert "Ear-1" not in loadout
    assert "Ear-2" not in loadout


def test_lore_uniqueness_for_dual_ears():
    a = _cand(
        item_id=10,
        name="Shared Lore Ear",
        stats={"ac": 100, "hdex": 10},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        lore_group="same-lore",
    )
    b = _cand(
        item_id=11,
        name="Shared Lore Ear Twin",
        stats={"ac": 90, "hdex": 9},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        lore_group="same-lore",
    )
    c = _cand(
        item_id=12,
        name="Other Ear",
        stats={"ac": 80, "hdex": 8},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        lore_group="other",
    )
    loadout = build_ideal_loadout([a, b, c], class_abbr="WAR")
    keys = {loadout[s].lore_key() for s in ("Ear-1", "Ear-2") if s in loadout}
    assert "same-lore" in keys
    assert len(keys) == len(loadout.keys() & {"Ear-1", "Ear-2"})


def test_equipped_bis_ear_is_not_recommended_for_the_other_ear() -> None:
    best = _cand(
        item_id=10,
        name="Best Ear",
        stats={"ac": 100, "hdex": 20},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
    )
    second = _cand(
        item_id=11,
        name="Second Ear",
        stats={"ac": 90, "hdex": 15},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
    )
    third = _cand(
        item_id=12,
        name="Third Ear",
        stats={"ac": 80, "hdex": 10},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
    )
    equipped = {
        "Ear-2": EquippedItem(name=best.name, item_id=best.item_id),
    }
    loadout = build_ideal_loadout(
        [best, second, third], class_abbr="WAR", equipped=equipped
    )
    assert loadout["Ear-2"].item_id == 10
    assert loadout["Ear-1"].item_id == 11


def test_equipped_second_ear_is_not_suggested_for_the_other_slot() -> None:
    best = _cand(
        item_id=10,
        name="Best Ear",
        stats={"ac": 100, "hdex": 20},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
    )
    second = _cand(
        item_id=11,
        name="Second Ear",
        stats={"ac": 90, "hdex": 15},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
    )
    third = _cand(
        item_id=12,
        name="Third Ear",
        stats={"ac": 80, "hdex": 10},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
    )
    equipped = {
        "Ear-1": EquippedItem(name=second.name, item_id=second.item_id),
    }
    loadout = build_ideal_loadout(
        [best, second, third], class_abbr="WAR", equipped=equipped
    )
    assert loadout["Ear-1"].item_id == 10
    assert loadout["Ear-2"].item_id == 12
    ch = CharacterGear(character="Warlub", server="test", filepath="x", class_abbr="WAR")
    ch.slots["Ear-1"] = EquippedItem(name=second.name, item_id=second.item_id)
    report = compare_character(ch, [best, second, third])
    by_slot = {row.gear_slot: row for row in report.slots}
    assert by_slot["Ear-1"].recommended_id == 10
    assert by_slot["Ear-2"].recommended_id == 12
    assert by_slot["Ear-2"].recommended_id != second.item_id


def test_equipped_ring_is_not_recommended_for_the_other_finger() -> None:
    best = _cand(
        item_id=30,
        name="Best Ring",
        stats={"ac": 100, "hdex": 20},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Fingers"}),
    )
    second = _cand(
        item_id=31,
        name="Second Ring",
        stats={"ac": 90, "hdex": 15},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Fingers"}),
    )
    equipped = {
        "Fingers-2": EquippedItem(name=best.name, item_id=best.item_id),
    }
    loadout = build_ideal_loadout([best, second], class_abbr="WAR", equipped=equipped)
    assert loadout["Fingers-2"].item_id == 30
    assert loadout["Fingers-1"].item_id == 31


def test_evolver_finger_keeps_evolver_and_other_finger_gets_best_ring() -> None:
    """Best ring goes on the free finger; the evolver finger keeps the evolver."""
    best = _cand(
        item_id=40,
        name="Best Ring",
        stats={"ac": 100, "hdex": 20},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Fingers"}),
    )
    second = _cand(
        item_id=41,
        name="Second Ring",
        stats={"ac": 90, "hdex": 15},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Fingers"}),
    )
    third = _cand(
        item_id=42,
        name="Third Ring",
        stats={"ac": 80, "hdex": 10},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Fingers"}),
    )
    catalog = [best, second, third]

    # Evolver on Fingers-1 → best on Fingers-2, keep evolver on Fingers-1
    equipped_left = {
        "Fingers-1": EquippedItem(name="Evolver Ring", item_id=99, is_evolver=True),
    }
    loadout = build_ideal_loadout(catalog, class_abbr="WAR", equipped=equipped_left)
    assert loadout["Fingers-2"].item_id == 40
    assert "Fingers-1" not in loadout

    # Evolver on Fingers-2 → best on Fingers-1, keep evolver on Fingers-2
    equipped_right = {
        "Fingers-2": EquippedItem(name="Evolver Ring", item_id=99, is_evolver=True),
    }
    loadout = build_ideal_loadout(catalog, class_abbr="WAR", equipped=equipped_right)
    assert loadout["Fingers-1"].item_id == 40
    assert "Fingers-2" not in loadout

    ch = CharacterGear(character="Warlub", server="test", filepath="x", class_abbr="WAR")
    ch.slots["Fingers-1"] = EquippedItem(name="Evolver Ring", item_id=99, is_evolver=True)
    report = compare_character(ch, catalog)
    by_slot = {row.gear_slot: row for row in report.slots}
    assert by_slot["Fingers-2"].recommended_id == 40
    assert by_slot["Fingers-1"].recommended_id == 99
    assert by_slot["Fingers-1"].recommended_name == "Evolver Ring"
    assert by_slot["Fingers-1"].status == "bis"
    assert by_slot["Fingers-1"].current_is_evolver is True


def test_previous_expansion_ear_wins_with_that_expansion_vendor_cost() -> None:
    """Ears compete with the previous expansion; coin tip uses that vendor currency."""
    current_ear = _cand(
        item_id=100,
        name="Current Ear",
        stats={"ac": 80, "hdex": 10, "hp": 1000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        tier="T2",
    )
    previous_ear = _cand(
        item_id=200,
        name="Previous Ear",
        stats={"ac": 120, "hdex": 25, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        tier="T2",
    )
    other_ear = _cand(
        item_id=101,
        name="Other Current Ear",
        stats={"ac": 70, "hdex": 8, "hp": 900},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        tier="T1",
    )
    items = [current_ear, other_ear]
    prev_ids = merge_previous_expansion_ears(items, [previous_ear])
    assert prev_ids == frozenset({200})
    assert any(c.item_id == 200 for c in items)

    current_vendor = RaidVendorCatalog(
        currency_name="Duplicitous Mark",
        currency_icon_id="1",
        items=[
            RaidVendorItem(
                item_id=901, name="Gilded Earring Clasp", cost=500, is_ore=True
            ),
        ],
    )
    previous_vendor = RaidVendorCatalog(
        currency_name="Forgotten Ruined Coin",
        currency_icon_id="2",
        items=[
            RaidVendorItem(
                item_id=902, name="Fractured Earring Clasp", cost=321, is_ore=True
            ),
        ],
    )

    ch = CharacterGear(character="Warlub", server="test", filepath="x", class_abbr="WAR")
    report = compare_character(
        ch,
        items,
        vendor=current_vendor,
        previous_ear_ids=prev_ids,
        previous_vendor=previous_vendor,
    )
    by_slot = {row.gear_slot: row for row in report.slots}
    # Best ear is previous expansion; 2nd ear is best current.
    assert by_slot["Ear-1"].recommended_id == 200
    assert by_slot["Ear-1"].vendor_cost == 321
    assert by_slot["Ear-1"].vendor_item_name == "Fractured Earring Clasp"
    assert by_slot["Ear-1"].vendor_currency_name == "Forgotten Ruined Coin"
    assert by_slot["Ear-1"].vendor_currency_icon_id == "2"
    assert "Previous-expansion ear" in by_slot["Ear-1"].note
    assert by_slot["Ear-2"].recommended_id == 100
    assert by_slot["Ear-2"].vendor_currency_name is None
    assert by_slot["Ear-2"].vendor_cost == 500


def test_current_ear_still_wins_when_stronger_than_previous() -> None:
    current_ear = _cand(
        item_id=110,
        name="Strong Current Ear",
        stats={"ac": 200, "hdex": 40, "hp": 3000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        tier="T2",
    )
    previous_ear = _cand(
        item_id=210,
        name="Weak Previous Ear",
        stats={"ac": 50, "hdex": 5, "hp": 500},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        tier="T2",
    )
    items = [current_ear]
    prev_ids = merge_previous_expansion_ears(items, [previous_ear])
    loadout = build_ideal_loadout(items, class_abbr="WAR")
    assert loadout["Ear-1"].item_id == 110
    assert 210 in prev_ids


def test_wrists_can_equip_the_same_item():
    bracer = _cand(
        item_id=20,
        name="Exarch Bracer of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"PAL"}),
        slots=frozenset({"Wrist"}),
        lore_group="exarch-bracer",
    )
    weaker = _cand(
        item_id=21,
        name="Lesser Bracer",
        stats={"ac": 50, "hdex": 5, "hp": 500},
        classes=frozenset({"PAL"}),
        slots=frozenset({"Wrist"}),
        lore_group="lesser-bracer",
    )
    loadout = build_ideal_loadout([bracer, weaker], class_abbr="PAL")
    assert loadout["Wrist-1"].item_id == 20
    assert loadout["Wrist-2"].item_id == 20


def test_paperdoll_follows_inventory_window():
    from inventory_parser.raid_bis.models import PAPERDOLL_SLOTS

    assert PAPERDOLL_SLOTS[:4] == ("Ear-1", "Head", "Face", "Ear-2")
    assert PAPERDOLL_SLOTS[4:6] == ("Chest", "Neck")
    assert PAPERDOLL_SLOTS[12:16] == ("Legs", "Hands", "Charm", "Feet")
    assert PAPERDOLL_SLOTS[-4:] == ("Primary", "Secondary", "Range", "Ammo")
    assert "Power Source" in PAPERDOLL_SLOTS
    catalog = [
        _cand(
            item_id=2,
            name="BiS Chest",
            stats={"ac": 100, "hdex": 10},
            classes=frozenset({"WAR"}),
            slots=frozenset({"Chest"}),
        )
    ]
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Old Chest", item_id=1)
    ch.slots["Power Source"] = EquippedItem(name="Glowing Orb", item_id=99)
    ch.slots["Ammo"] = EquippedItem(name="Arrow", item_id=88)
    report = compare_character(
        ch,
        catalog,
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Chest",
                stats={"ac": 40, "hdex": 4},
                slots=frozenset({"Chest"}),
                icon_id="10",
            ),
            99: _cand(item_id=99, name="Glowing Orb", icon_id="50"),
            88: _cand(item_id=88, name="Arrow", icon_id="20"),
        },
    )
    order = [s.gear_slot for s in report.slots]
    assert order == list(PAPERDOLL_SLOTS)
    power = next(s for s in report.slots if s.gear_slot == "Power Source")
    assert power.status == "weapon"
    assert power.scored is False
    assert power.current_name == "Glowing Orb"
    assert power.current_icon_id == "50"
    ammo = next(s for s in report.slots if s.gear_slot == "Ammo")
    assert ammo.current_name == "Arrow"
    chest = next(s for s in report.slots if s.gear_slot == "Chest")
    assert chest.status == "upgrade"
    assert chest.deltas["ac"] == 60
    assert chest.deltas["hdex"] == 6
    assert report.total_deltas["ac"] == 60
    assert missing_paperdoll_icons(
        [report], {"10": "data:x", "50": "data:y", "20": "data:z"}
    ) == []
    assert any(
        "Power Source" in msg and "50" in msg
        for msg in missing_paperdoll_icons([report], {})
    )
    no_power_icon = compare_character(
        ch, catalog, equipped_stats={1: _cand(item_id=1, name="Old Chest", icon_id="10")}
    )
    assert any(
        "Power Source" in msg and "no icon id" in msg
        for msg in missing_paperdoll_icons(
            [no_power_icon], require_embedded=False
        )
    )


def test_hydrate_power_source_icon_from_item_page():
    from inventory_parser.raid_bis.catalog import hydrate_item_ids, should_skip_name

    html = """
    <font size="+1"><b><center>Riven Arcana Slayer Source<br><br></center></b></font>
    Class: All
    Slot: Power Source
    <img src="itemimages/1234.png">
    """
    assert should_skip_name("Riven Arcana Slayer Source")
    item = parse_item_page(html, 175189)
    assert item is not None
    assert item.icon_id == "1234"
    assert "Power Source" in item.slots
    hydrated = hydrate_item_ids(
        [175189], item_html_by_id={175189: html}, allow_network=False
    )
    assert hydrated[175189].icon_id == "1234"
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Power Source"] = EquippedItem(
        name="Riven Arcana Slayer Source", item_id=175189
    )
    report = compare_character(ch, [], equipped_stats=hydrated)
    power = next(s for s in report.slots if s.gear_slot == "Power Source")
    assert power.current_icon_id == "1234"
    assert collect_paperdoll_icon_ids([report]) == {"1234"}
    assert missing_paperdoll_icons([report], {"1234": "data:image/png;base64,xx"}) == []


def test_collect_paperdoll_icon_ids_includes_waist_choices():
    from inventory_parser.raid_bis.compare import CharacterRaidBis, SlotComparison, WaistChoice

    ch = CharacterRaidBis(
        character="Warlub",
        server="test",
        class_abbr="WAR",
        display_name="Warlub ( WAR )",
        persona_key="warlub|test|WAR",
        slots=[
            SlotComparison(
                gear_slot="Waist",
                status="upgrade",
                current_name="Old Belt",
                current_icon_id="1",
                recommended_name="New Belt",
                recommended_icon_id="2",
                choices=[
                    WaistChoice(
                        effect_label="Overdrive Punch",
                        item_id=3,
                        name="Choice Belt",
                        icon_id="9",
                    )
                ],
            )
        ],
    )
    assert collect_paperdoll_icon_ids([ch]) == {"1", "2", "9"}


def test_build_raid_bis_export_warns_when_power_source_icon_missing():
    from inventory_parser.raid_bis.build import build_raid_bis_export
    from inventory_parser.team_report import TeamGearReport

    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Power Source"] = EquippedItem(name="Glowing Orb", item_id=99)
    export = build_raid_bis_export(
        TeamGearReport(characters=[ch]),
        allow_network=False,
        html_overrides={
            "raidarmor": ARMOR_HTML.read_text(encoding="utf-8"),
            "raidgear:back": GEAR_HTML.read_text(encoding="utf-8"),
            "raidvendor": VENDOR_HTML.read_text(encoding="utf-8"),
        },
        hydrate=False,
        embed_icons=True,
    )
    assert any(
        "Power Source" in msg and "no icon id" in msg for msg in export.warnings
    )


def test_html_section_present(tmp_path: Path):
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=True,
        raid_bis_html_overrides={
            "raidarmor": ARMOR_HTML.read_text(encoding="utf-8"),
            "raidgear:back": GEAR_HTML.read_text(encoding="utf-8"),
            "raidvendor": VENDOR_HTML.read_text(encoding="utf-8"),
        },
        raid_bis_allow_network=False,
        raid_bis_hydrate=False,
        raid_bis_embed_icons=False,
    )
    out = tmp_path / "raid.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    ids = [s["id"] for s in report["sections"]]
    assert "raid_bis" in ids
    section = next(s for s in report["sections"] if s["id"] == "raid_bis")
    assert section["data"]["characters"]
    assert section["data"].get("expansion") == "Favors of Fortune"
    html = out.read_text(encoding="utf-8")
    assert "raid-bis-legend" in html
    assert "raid-bis-heading" in html
    assert "raidBisSectionTips" in html
    assert "Current raid gear for most slots; ears also compete with the previous expansion when those score higher." in html
    assert "Evolvers outrank current-expansion T2. A worn Evolver stays until a newer Evolver for the same slot is available." in html
    assert "vendorCurrencyName" in html
    assert "s.vendorCurrencyName !== currencyName" in html
    assert "Waist belts are a personal choice — pick among the three effect belts in Best in slot." in html
    assert "Enter this character's ${currencyName} to mark the best vendor ore purchase(s) among upgrades." in html
    assert "raid-bis-tip-list" in html
    assert "Green: already BiS" in html
    assert "Gold: upgrade" in html
    assert "s-powersource" in html
    assert "Paper doll missing icon" in html
    assert "s-fingers1 { grid-column: 2; grid-row: 7; }" in html
    assert "section.type === \"raid_bis\" && (section.data.characters || []).length" in html
    assert "function raidBisMatchesChar(ch, sectionId)" in html
    assert "state.raidBisWaist" in html
    assert "state.raidBisCoins" in html
    assert "data-raid-bis-waist" in html
    assert "data-raid-bis-coins" in html
    assert "raid-bis-char-plate" in html
    assert "raid-bis-char-name" in html
    assert "raid-bis-class-badge" in html
    assert "raidBisCharTitle" in html
    assert "raid-bis-coins-field" in html
    assert "raidBisApplyWaistChoice" in html
    assert "raidBisBestPurchases" in html
    assert "raidBisOrdinal" in html
    assert "raidBisBuyOrder" in html
    assert "Best Purchase" in html
    assert "raid-bis-coin" in html
    assert "icon-coins" in html
    assert "showRaidBisCoinBalloon" in html
    assert "raid-bis-help" in html
    assert "icon-help" in html
    assert "raid-bis-evolver" in html
    assert "icon-evolver" in html
    assert "currentIsEvolver" in html
    assert "raidBisEvolverHtml" in html
    assert "raidBisCoinHtml" in html
    assert "raidBisFormatDeltasHtml" in html
    assert "raidBisTierBadgeHtml" in html
    assert "raid-bis-delta-pos" in html
    assert "raid-bis-delta-neg" in html
    assert "raid-bis-coin-amt" in html
    assert "raid-bis-tier" in html
    assert "data-equipped-slot" in html
    assert "currentTier" in html
    assert "evolver(s) kept" in html
    assert ".raid-bis-deltas tbody tr.status-upgrade" in html
    assert ".raid-bis-deltas tbody tr.is-evolver" in html
    assert "Purple: evolver" in html
    assert "if (s.currentIsEvolver) return false;" in html
    assert "if (slot.currentIsEvolver) return \"\";" not in html
    assert 'data-tip="Evolver"' in html
    assert "Waist is a personal choice among Overdrive Punch, Treaded Boon of Potential, and Crippling Slicer." in html
    assert "raidBisCostHtml" not in html
    assert section["data"]["currencyName"] == "Forgotten Ruined Coin"
    assert section["data"]["currencyIconId"] == "5755"
    assert any(
        slot.get("vendorCost")
        for ch in section["data"]["characters"]
        for slot in ch.get("slots") or []
    )
    assert "Forgotten Ruined Coin" in html


def test_parse_item_page_effect():
    html = """
    <font size="+1"><b><center>Defender's Waistguard of Resonant Fracture<br><br></center></b></font>
    Class: All
    Slot: Waist
    Effect: <a href="spells.php?id=100">Expanding Mind XXIX</a> - Casting Time: 0.5s
    Effect: <a href="spells.php?id=123">Crippling Slicer</a> - Worn
    Focus: <a href="spells.php?id=456">Expanding Mind XXIX</a>
    <img src="itemimages/5001.png">
    <td>AC:<br>HP:<br></td>
    <td>729<br>20000<br></td>
    Raid - Tier 2
    """
    item = parse_item_page(html, 175935)
    assert item is not None
    assert "Crippling Slicer" in item.effect
    assert "Expanding Mind XXIX" in item.effect
    assert "Expanding Mind" in item.focus
    assert "Waist" in item.slots
    assert item.classes == frozenset()
    assert item.fits_class("ENC")
    assert item.fits_class("WAR")


def test_parse_item_page_collects_worn_and_click_effects():
    html = """
    Class: All
    Slot: Waist
    Effect: Expanding Mind XXIX- Casting Time: 0.5s
    Effect: Overdrive Punch- Worn
    Focus: Boon of the Seeress
    Raid - Tier 2
    <font size="+1"><b><center>Acrobat's Belt<br><br></center></b></font>
    """
    item = parse_item_page(html, 175937, name_hint="Acrobat's Belt")
    assert item is not None
    assert "Overdrive Punch" in item.effect
    assert "Expanding Mind XXIX" in item.effect
    assert item.focus == "Boon of the Seeress"


def test_waist_choices_one_per_effect_and_class_default():
    acrobat = _cand(
        item_id=175937,
        name="Acrobat's Belt of Resonant Fracture",
        stats={"ac": 729, "hp": 21000, "hdex": 47, "hagi": 47},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        effect="Overdrive Punch",
    )
    mystic = _cand(
        item_id=175936,
        name="Mystic's Sash of Resonant Fracture",
        stats={"ac": 729, "hp": 21000, "hint": 47, "hwis": 47, "spell_damage": 148},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        focus="Treaded Boon of Potential",
    )
    defender = _cand(
        item_id=175935,
        name="Defender's Waistguard of Resonant Fracture",
        stats={"ac": 729, "hp": 21000, "hstr": 47, "hdex": 44, "spell_damage": 166},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        effect="Crippling Slicer",
    )
    weak_acrobat = _cand(
        item_id=175737,
        name="Acrobat's Belt (T1)",
        stats={"ac": 600, "hp": 18000, "hdex": 30},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T1",
        effect="Overdrive Punch",
    )
    catalog = [acrobat, mystic, defender, weak_acrobat]

    from inventory_parser.raid_bis.compare import waist_choices_for_class

    choices = waist_choices_for_class(catalog, class_abbr="WAR")
    assert len(choices) == 3
    by_label = {label: item for label, item in choices}
    assert by_label["Overdrive Punch"].item_id == 175937
    assert by_label["Treaded Boon of Potential"].item_id == 175936
    assert by_label["Crippling Slicer"].item_id == 175935

    war_loadout = build_ideal_loadout(catalog, class_abbr="WAR")
    assert war_loadout["Waist"].item_id == 175937

    wiz_loadout = build_ideal_loadout(catalog, class_abbr="WIZ")
    assert wiz_loadout["Waist"].item_id == 175935

    clr_loadout = build_ideal_loadout(catalog, class_abbr="CLR")
    assert clr_loadout["Waist"].item_id == 175936


def test_waist_choices_serialized_with_delta_text():
    acrobat = _cand(
        item_id=175937,
        name="Acrobat's Belt of Resonant Fracture",
        stats={"ac": 729, "hp": 21000, "hdex": 47},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        effect="Overdrive Punch",
    )
    mystic = _cand(
        item_id=175936,
        name="Mystic's Sash of Resonant Fracture",
        stats={"ac": 729, "hp": 20500, "hwis": 47, "mana": 20000, "spell_damage": 148},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        focus="Treaded Boon of Potential",
    )
    defender = _cand(
        item_id=175935,
        name="Defender's Waistguard of Resonant Fracture",
        stats={"ac": 729, "hp": 20800, "hint": 47, "mana": 20000, "spell_damage": 166},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        effect="Crippling Slicer",
    )
    character = CharacterGear(
        character="Testmage",
        server="test",
        filepath="Testmage_test-Inventory.txt",
        class_abbr="WIZ",
    )
    character.slots["Waist"] = EquippedItem(name="Old Belt", item_id=1)
    equipped = {
        1: _cand(
            item_id=1,
            name="Old Belt",
            stats={"ac": 500, "hp": 15000, "hint": 20, "mana": 10000, "spell_damage": 50},
            slots=frozenset({"Waist"}),
        ),
    }
    report = compare_character(
        character, [acrobat, mystic, defender], equipped_stats=equipped
    )
    waist = next(s for s in report.slots if s.gear_slot == "Waist")
    assert len(waist.choices) == 3
    labels = {c.effect_label for c in waist.choices}
    assert labels == {
        "Overdrive Punch",
        "Treaded Boon of Potential",
        "Crippling Slicer",
    }
    assert waist.recommended_id in {c.item_id for c in waist.choices}
    non_default = next(c for c in waist.choices if c.item_id != waist.recommended_id)
    assert non_default.status == "upgrade"
    assert non_default.deltas
    assert format_stat_deltas(non_default.deltas, class_abbr="WIZ")

    from inventory_parser.raid_bis.build import RaidBisExport
    from inventory_parser.raid_bis.html import serialize_raid_bis_section
    from inventory_parser.raid_bis.models import RaidBisCatalog

    payload = serialize_raid_bis_section(
        RaidBisExport(
            catalog=RaidBisCatalog(items=[acrobat, mystic, defender]),
            characters=[report],
        )
    )
    ser_waist = next(s for s in payload["characters"][0]["slots"] if s["gearSlot"] == "Waist")
    assert "choices" in ser_waist
    assert len(ser_waist["choices"]) == 3
    assert all("deltaText" in c for c in ser_waist["choices"])
    assert payload["characters"][0]["displayDeltaKeys"]
    assert payload["characters"][0]["statLabels"]


def test_parse_item_page_pet_focus():
    html = """
    <font size="+1"><b><center>Summoner's Earring of Resonant Fracture<br><br></center></b></font>
    Class: Beastlord, Magician, Necromancer
    Slot: Ear
    Focus: Enhanced Minion XXXVIII
    <img src="itemimages/1642.png">
    <td>AC:<br>HP:<br>Mana:<br>End:<br></td>
    <td>515<br>20871<br>22831<br>22831<br></td>
    Raid - Tier 2
    """
    item = parse_item_page(html, 175913)
    assert item is not None
    assert item.is_pet_focus_ear()
    assert "MAG" in item.classes
    assert not item.fits_class("ENC")
    assert item.fits_class("MAG")
    assert item.stats.get("ac") == 515
    assert item.tier == "T2"


def test_item_page_parses_ac_hp_when_purity_present():
    html = """
    <font size="+1"><b><center>Exarch Breastplate of Resonant Fracture<br><br></center></b></font>
    Class: Paladin
    Slot: Chest
    <td>AC:<br>HP:<br>Mana:<br>End:<br>Purity:<br></td>
    <td>1981<br>24275<br>22408<br>22408<br>75<br></td>
    Raid - Tier 2
    """
    item = parse_item_page(html, 175821)
    assert item is not None
    assert item.stats.get("ac") == 1981
    assert item.stats.get("hp") == 24275
    assert item.stats.get("mana") == 22408
    assert item.fits_class("PAL")
    assert not item.fits_class("WAR")


def test_item_page_parses_spell_damage_without_attack():
    html = """
    <font size="+1"><b><center>Frostfire Robe of Resonant Fracture<br><br></center></b></font>
    Class: Wizard
    Slot: Chest
    <td>AC:<br>HP:<br>Mana:<br>End:<br>Purity:<br></td>
    <td>530<br>22174<br>24290<br>24290<br>75<br></td>
    <td>HP Regen:<br>Mana Regen:<br>Heal Amount:<br>Spell Damage:<br>Clairvoyance:<br></td>
    <td>24<br>16<br>79<br>139<br>185<br></td>
    Raid - Tier 2
    """
    item = parse_item_page(html, 175884)
    assert item is not None
    assert item.stats.get("spell_damage") == 139
    assert item.stats.get("heal_amount") == 79
    assert item.stats.get("clairvoyance") == 185
    assert format_stat_deltas(
        {"hp": 1546, "mana": 1200, "hint": 2, "spell_damage": 14},
        class_abbr="WIZ",
    ) == "+1546 HP, +1200 Mana, +2 HInt, +14 Spell Damage"


def test_item_page_parses_spell_damage_with_luck_and_backstab():
    html = """
    <font size="+1"><b><center>Mystic's Cloak of Resonant Fracture<br><br></center></b></font>
    Class: All
    Slot: Back
    <td>Luck:<br>Attack:<br>HP Regen:<br>Mana Regen:<br>End Regen:<br>Heal Amount:<br>Spell Damage:<br>Clairvoyance:<br>Backstab:<br></td>
    <td>38-40<br>90<br>25<br>15<br>1<br>159<br>138<br>185<br>20<br></td>
    Raid - Tier 2
    """
    item = parse_item_page(html, 175927)
    assert item is not None
    assert item.stats.get("spell_damage") == 138
    assert item.stats.get("heal_amount") == 159
    assert item.stats.get("atk") == 90
    assert item.stats.get("clairvoyance") == 185


def test_all_class_jewelry_is_legal():
    cloak = _cand(
        item_id=175926,
        name="Guardian's Cloak of Resonant Fracture",
        stats={"ac": 896, "hp": 22784, "hdex": 41},
        classes=frozenset(),
        slots=frozenset({"Back"}),
        tier="T2",
    )
    loadout = build_ideal_loadout([cloak], class_abbr="PAL")
    assert loadout["Back"].item_id == 175926


def test_parse_raidvendor_currency_and_costs():
    from inventory_parser.raid_bis.vendor import is_ore_name, parse_raidvendor_html

    vendor = parse_raidvendor_html(
        VENDOR_HTML.read_text(encoding="utf-8"),
        url="https://sor.eqresource.com/raidvendorgood.php",
    )
    assert vendor.currency_name == "Forgotten Ruined Coin"
    assert vendor.currency_id == 174164
    assert vendor.currency_icon_id == "5755"
    by_name = {i.name: i for i in vendor.items}
    assert by_name["Ice Veined Fire Cloak"].cost == 408
    assert by_name["Fractured Chest Armor Lining"].cost == 786
    assert by_name["Fractured Chest Armor Lining"].is_ore
    assert by_name["Diminished Shattered Dominion Chest Armor"].cost == 480
    assert "Crate of Waning Order" not in by_name
    assert not is_ore_name("Fractured Tourmaline Earring")
    assert not by_name["Fractured Tourmaline Earring"].is_ore
    assert is_ore_name("Fractured Earring Clasp")


def test_t2_bis_maps_to_vendor_ore():
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html, vendor_offer_for_item

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    chest = _cand(
        item_id=175821,
        name="Exarch Breastplate of Resonant Fracture",
        stats={"ac": 1981, "hp": 24275},
        classes=frozenset({"PAL"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    offer = vendor_offer_for_item(chest, "Chest", vendor)
    assert offer is not None
    assert offer.name == "Fractured Chest Armor Lining"
    assert offer.cost == 786

    ear = _cand(
        item_id=175913,
        name="Summoner's Earring of Resonant Fracture",
        stats={"ac": 515},
        slots=frozenset({"Ear"}),
        tier="T2",
    )
    ear_offer = vendor_offer_for_item(ear, "Ear-1", vendor)
    assert ear_offer is not None
    assert ear_offer.name == "Fractured Earring Clasp"
    assert ear_offer.cost == 669


def test_t1_vendor_jewelry_uses_finished_item_cost():
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html, vendor_offer_for_item

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    cloak = _cand(
        item_id=175726,
        name="Ice Veined Fire Cloak",
        stats={"ac": 879},
        slots=frozenset({"Back"}),
        tier="T1",
    )
    offer = vendor_offer_for_item(cloak, "Back", vendor)
    assert offer is not None
    assert offer.name == "Ice Veined Fire Cloak"
    assert offer.cost == 408


def test_t1_armor_maps_to_diminished_container():
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html, vendor_offer_for_item

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    chest = _cand(
        item_id=99,
        name="Exarch Breastplate of the Shattered Dominion",
        stats={"ac": 1500},
        slots=frozenset({"Chest"}),
        tier="T1",
    )
    offer = vendor_offer_for_item(chest, "Chest", vendor)
    assert offer is not None
    assert offer.name == "Diminished Shattered Dominion Chest Armor"
    assert offer.cost == 480


def test_best_purchases_picks_highest_gain_then_multi_buy():
    from inventory_parser.raid_bis.vendor import PurchaseCandidate, best_purchases

    chest = PurchaseCandidate("Chest", 786, 100.0, name="T2 Chest")
    wrist = PurchaseCandidate("Wrist-1", 471, 40.0, name="T2 Wrist")
    ear = PurchaseCandidate("Ear-1", 408, 90.0, name="T1 Ear")
    items = [chest, wrist, ear]
    assert [p.gear_slot for p in best_purchases(items, 800)] == ["Chest"]
    # Ear 90/408, Chest 100/786, Wrist 40/471 — buy order is gain per coin.
    assert [p.gear_slot for p in best_purchases(items, 1200)] == ["Ear-1", "Chest"]
    assert [p.gear_slot for p in best_purchases(items, 880)] == ["Ear-1", "Wrist-1"]
    assert best_purchases(items, 400) == []
    assert best_purchases(items, 0) == []


def test_compare_character_attaches_vendor_cost_and_score_gain():
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    t2 = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Old Chest", item_id=1)
    report = compare_character(
        ch,
        [t2],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Chest",
                stats={"ac": 40, "hdex": 4, "hp": 500},
                slots=frozenset({"Chest"}),
            ),
        },
        vendor=vendor,
    )
    chest = next(s for s in report.slots if s.gear_slot == "Chest")
    assert chest.status == "upgrade"
    assert chest.vendor_cost == 786
    assert chest.vendor_item_name == "Fractured Chest Armor Lining"
    assert chest.score_gain > 0
    assert chest.current_is_evolver is False


def test_evolver_equipped_is_kept_instead_of_current_expansion_t2():
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    t2 = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Evolver Chest", item_id=1, is_evolver=True)
    report = compare_character(
        ch,
        [t2],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Evolver Chest",
                stats={"ac": 40, "hdex": 4, "hp": 500},
                slots=frozenset({"Chest"}),
            ),
        },
        vendor=vendor,
    )
    chest = next(s for s in report.slots if s.gear_slot == "Chest")
    assert chest.status == "bis"
    assert chest.recommended_name == "Evolver Chest"
    assert chest.recommended_id == 1
    assert chest.current_is_evolver is True
    assert chest.vendor_cost is None
    assert chest.score_gain == 0
    assert report.slots_changed == 0
    assert report.total_deltas == {}


def test_newer_same_slot_evolver_replaces_older_evolver():
    """NoS-style back evolver is replaced by the current expansion's FoF evolver."""
    older = _cand(
        item_id=10,
        name="NoS Back Evolver",
        stats={"ac": 400, "hdex": 20, "hp": 8000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Back"}),
    )
    t2 = _cand(
        item_id=11,
        name="BiS Cloak of Resonant Fracture",
        stats={"ac": 900, "hdex": 40, "hp": 20000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Back"}),
        tier="T2",
    )
    newer = _cand(
        item_id=12,
        name="Glinting Cloak of Fortune's Fool",
        stats={"ac": 700, "hdex": 30, "hp": 18000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Back"}),
        source="EQ Resource evolver",
        lore_group="Cloak of Fortune's Fool",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Back"] = EquippedItem(name="NoS Back Evolver", item_id=10, is_evolver=True)
    report = compare_character(
        ch,
        [t2, newer],
        equipped_stats={10: older},
    )
    back = next(s for s in report.slots if s.gear_slot == "Back")
    assert back.status == "upgrade"
    assert back.recommended_id == 12
    assert back.recommended_name == "Glinting Cloak of Fortune's Fool"
    assert back.current_is_evolver is True
    assert report.slots_changed == 1


def test_catalog_evolver_outranks_current_expansion_t2_on_non_evolver_slot():
    t2 = _cand(
        item_id=11,
        name="BiS Cloak of Resonant Fracture",
        stats={"ac": 900, "hdex": 40, "hp": 20000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Back"}),
        tier="T2",
    )
    newer = _cand(
        item_id=12,
        name="Glinting Cloak of Fortune's Fool",
        stats={"ac": 700, "hdex": 30, "hp": 18000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Back"}),
        source="EQ Resource evolver",
        lore_group="Cloak of Fortune's Fool",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Back"] = EquippedItem(name="BiS Cloak of Resonant Fracture", item_id=11)
    report = compare_character(
        ch,
        [t2, newer],
        equipped_stats={11: t2},
    )
    back = next(s for s in report.slots if s.gear_slot == "Back")
    assert back.status == "upgrade"
    assert back.recommended_id == 12
    assert back.current_is_evolver is False
    assert report.slots_changed == 1


def test_kept_evolver_does_not_block_other_slot_upgrades_from_totals():
    t2 = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    helm = _cand(
        item_id=3,
        name="BiS Head of Resonant Fracture",
        stats={"ac": 90, "hdex": 8, "hp": 1500},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Head"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Evolver Chest", item_id=1, is_evolver=True)
    ch.slots["Head"] = EquippedItem(name="Old Head", item_id=4)
    report = compare_character(
        ch,
        [t2, helm],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Evolver Chest",
                stats={"ac": 40, "hdex": 4, "hp": 500},
                slots=frozenset({"Chest"}),
                tier="T1",
            ),
            4: _cand(
                item_id=4,
                name="Old Head",
                stats={"ac": 20, "hdex": 2, "hp": 200},
                slots=frozenset({"Head"}),
                tier="T1",
            ),
        },
    )
    chest = next(s for s in report.slots if s.gear_slot == "Chest")
    head = next(s for s in report.slots if s.gear_slot == "Head")
    assert chest.status == "bis"
    assert chest.current_is_evolver is True
    assert chest.recommended_id == 1
    assert chest.deltas == {}
    assert head.status == "upgrade"
    assert head.current_tier == "T1"
    assert report.slots_changed == 1
    assert head.deltas["ac"] == 70
    assert report.total_deltas["ac"] == 70


def test_serialize_raid_bis_includes_current_tier_and_equipped_augs():
    from inventory_parser.raid_bis.build import RaidBisExport
    from inventory_parser.raid_bis.html import serialize_raid_bis_section
    from inventory_parser.raid_bis.models import RaidBisCatalog

    t2 = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Old Chest", item_id=1)
    report = compare_character(
        ch,
        [t2],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Chest",
                stats={"ac": 40, "hdex": 4, "hp": 500},
                slots=frozenset({"Chest"}),
                tier="T1",
            ),
        },
    )
    augs = [{"dumpSlot": 1, "itemId": 9, "name": "Chest Aug", "iconId": "12"}]
    payload = serialize_raid_bis_section(
        RaidBisExport(
            catalog=RaidBisCatalog(items=[t2]),
            characters=[report],
        ),
        equipped_augs_by_persona={ch.persona_key: {"Chest": augs}},
    )
    chest = next(
        s for s in payload["characters"][0]["slots"] if s["gearSlot"] == "Chest"
    )
    assert chest["currentTier"] == "T1"
    assert chest["recommendedTier"] == "T2"
    assert chest["equippedAugs"] == augs
    other = next(
        s for s in payload["characters"][0]["slots"] if s["gearSlot"] == "Head"
    )
    assert "equippedAugs" not in other


def test_fetch_catalog_uses_disk_cache_before_network(tmp_path, monkeypatch) -> None:
    import json

    from inventory_parser.raid_bis.catalog import cache_path, fetch_catalog

    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog.appdata_dir",
        lambda: tmp_path,
    )

    def boom(*_args, **_kwargs):
        raise AssertionError("warm Raid BiS catalog cache must not hit EQ Resource")

    monkeypatch.setattr("inventory_parser.raid_bis.catalog._http_get", boom)
    cache_path().write_text(
        json.dumps(
            {
                "catalog": {
                    "fetched_at": "2026-01-01T00:00:00+00:00",
                    "urls": [],
                    "items": [
                        {
                            "item_id": 175821,
                            "name": "Test Chest",
                            "stats": {"ac": 100, "hp": 1000},
                            "classes": ["WAR"],
                            "slots": ["Chest"],
                            "tier": "SOR-R2",
                            "icon_id": "5297",
                        }
                    ],
                }
            }
        ),
        encoding="utf-8",
    )
    catalog = fetch_catalog(allow_network=True, hydrate=False)
    assert catalog.from_cache is True
    assert catalog.items[0].item_id == 175821
    assert catalog.items[0].name == "Test Chest"
    catalog = fetch_catalog(allow_network=True, hydrate=True)
    assert catalog.from_cache is True
    assert catalog.items[0].classes == frozenset({"WAR"})


def test_cached_armor_stub_still_hydrates_name_and_icon(tmp_path, monkeypatch) -> None:
    import json

    from inventory_parser.raid_bis.catalog import cache_path, fetch_catalog

    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog.appdata_dir",
        lambda: tmp_path,
    )

    def boom(*_args, **_kwargs):
        raise AssertionError("item_html_by_id must satisfy armor stub hydration")

    monkeypatch.setattr("inventory_parser.raid_bis.catalog._http_get", boom)
    cache_path().write_text(
        json.dumps(
            {
                "catalog": {
                    "fetched_at": "2026-01-01T00:00:00+00:00",
                    "urls": [],
                    "items": [
                        {
                            "item_id": 175821,
                            "name": "PAL Chest",
                            "classes": ["PAL"],
                            "slots": ["Chest"],
                            "tier": "T2",
                        }
                    ],
                }
            }
        ),
        encoding="utf-8",
    )
    html = """
    <font size="+1"><b><center>Exarch Breastplate of Resonant Fracture<br><br></center></b></font>
    Class: Paladin
    Slot: Chest
    <img src="itemimages/5297.png">
    <td>AC:<br>HP:<br></td>
    <td>1981<br>24275<br></td>
    Raid - Tier 2
    """
    catalog = fetch_catalog(
        allow_network=True,
        hydrate=True,
        item_html_by_id={175821: html},
    )
    chest = catalog.items[0]
    assert chest.name == "Exarch Breastplate of Resonant Fracture"
    assert chest.icon_id == "5297"
    assert chest.fits_class("PAL")
    assert not chest.fits_class("ENC")


def test_item_cache_stores_usable_classes(tmp_path, monkeypatch) -> None:
    from inventory_parser.raid_bis.catalog import _hydrate_items, _load_item_cache

    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog.appdata_dir",
        lambda: tmp_path,
    )
    html = """
    <font size="+1"><b><center>Summoner's Earring of Resonant Fracture<br><br></center></b></font>
    Class: Beastlord, Magician, Necromancer
    Slot: Ear
    Focus: Enhanced Minion XXXVIII
    Raid - Tier 2
    """
    stub = _cand(item_id=175913, name="Summoner's Earring", slots=frozenset({"Ear"}))
    hydrated = _hydrate_items(
        [stub],
        item_html_by_id={175913: html},
        allow_network=True,
        polite_delay_s=0,
    )
    item = hydrated[175913]
    assert item.fits_class("MAG")
    assert not item.fits_class("ENC")
    cache = _load_item_cache()
    entry = cache["175913"]
    assert entry["ok"] is True
    assert entry["classes"] == ["BST", "MAG", "NEC"]
    assert entry["class_all"] is False
    assert entry["item"]["classes"] == ["BST", "MAG", "NEC"]

    all_html = """
    <font size="+1"><b><center>Defender's Waistguard of Resonant Fracture<br><br></center></b></font>
    Class: All
    Slot: Waist
    Raid - Tier 2
    """
    all_stub = _cand(item_id=175935, name="Defender's Waistguard", slots=frozenset({"Waist"}))
    all_hydrated = _hydrate_items(
        [all_stub],
        item_html_by_id={175935: all_html},
        allow_network=True,
        polite_delay_s=0,
    )
    assert all_hydrated[175935].fits_class("ENC")
    all_entry = _load_item_cache()["175935"]
    assert all_entry["class_all"] is True
    assert "ENC" in all_entry["classes"]
    assert "WAR" in all_entry["classes"]
    assert len(all_entry["classes"]) == 16


def _ore_needs_bundle(
    characters: list[CharacterRaidBis],
    vendor,
):
    from inventory_parser.raid_bis.build import RaidBisExport
    from inventory_parser.raid_bis.models import RaidBisCatalog

    return RaidBisExport(
        catalog=RaidBisCatalog(items=[], vendor=vendor),
        characters=characters,
    )


def test_ore_needs_t2_upgrade_counts_lining():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    t2 = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Old Chest", item_id=1)
    report = compare_character(
        ch,
        [t2],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Chest",
                stats={"ac": 40, "hdex": 4, "hp": 500},
                slots=frozenset({"Chest"}),
            ),
        },
        vendor=vendor,
    )
    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    by_name = {row.name: row for row in matrix.rows}
    assert "Fractured Chest Armor Lining" in by_name
    assert by_name["Fractured Chest Armor Lining"].counts == [1]
    assert by_name["Fractured Chest Armor Lining"].evolvers == [False]
    assert matrix.totals == [1]


def test_ore_needs_already_bis_is_zero():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    t2 = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="BiS Chest of Resonant Fracture", item_id=2)
    report = compare_character(ch, [t2], vendor=vendor)
    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    by_name = {row.name: row for row in matrix.rows}
    assert by_name["Fractured Chest Armor Lining"].counts == [0]
    assert matrix.totals == [0]


def test_ore_needs_evolver_marks_not_counts():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    t2 = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Evolver Chest", item_id=1, is_evolver=True)
    report = compare_character(
        ch,
        [t2],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Evolver Chest",
                stats={"ac": 40, "hdex": 4, "hp": 500},
                slots=frozenset({"Chest"}),
            ),
        },
        vendor=vendor,
    )
    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    chest = next(r for r in matrix.rows if r.name == "Fractured Chest Armor Lining")
    assert chest.counts == [0]
    assert chest.evolvers == [True]
    assert matrix.totals == [0]


def test_ore_needs_total_excludes_evolver_slots_with_other_upgrades():
    """Evolver slots must not add to Total even when other slots need ores."""
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    chest = _cand(
        item_id=2,
        name="BiS Chest of Resonant Fracture",
        stats={"ac": 100, "hdex": 10, "hp": 2000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    ear = _cand(
        item_id=3,
        name="BiS Earring of Resonant Fracture",
        stats={"ac": 50, "hdex": 5, "hp": 800},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Ear"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name="Old Chest", item_id=1)
    ch.slots["Ear-1"] = EquippedItem(name="Evolver Ear", item_id=4, is_evolver=True)
    report = compare_character(
        ch,
        [chest, ear],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Chest",
                stats={"ac": 40, "hdex": 4, "hp": 500},
                slots=frozenset({"Chest"}),
            ),
            4: _cand(
                item_id=4,
                name="Evolver Ear",
                stats={"ac": 20, "hdex": 2, "hp": 200},
                slots=frozenset({"Ear"}),
            ),
        },
        vendor=vendor,
    )
    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    by_name = {row.name: row for row in matrix.rows}
    by_slot = {row.gear_slot: row for row in report.slots}
    assert by_slot["Ear-1"].status == "bis"
    assert by_slot["Ear-1"].recommended_id == 4
    assert by_name["Fractured Chest Armor Lining"].counts == [1]
    assert by_name["Fractured Chest Armor Lining"].evolvers == [False]
    # Empty Ear-2 still needs the T2 ear; the evolver Ear-1 is kept and marked.
    assert by_name["Fractured Earring Clasp"].counts == [1]
    assert by_name["Fractured Earring Clasp"].evolvers == [True]
    assert matrix.totals == [2]


def test_ore_needs_paired_wrists_one_evolver_counts_one_in_total():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    wrist = _cand(
        item_id=10,
        name="BiS Bracer of Resonant Fracture",
        stats={"ac": 80, "hdex": 8, "hp": 1000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Wrist"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Wrist-1"] = EquippedItem(name="Old Wrist", item_id=1)
    ch.slots["Wrist-2"] = EquippedItem(name="Evolver Wrist", item_id=2, is_evolver=True)
    report = compare_character(
        ch,
        [wrist],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Wrist",
                stats={"ac": 20, "hdex": 2, "hp": 200},
                slots=frozenset({"Wrist"}),
            ),
            2: _cand(
                item_id=2,
                name="Evolver Wrist",
                stats={"ac": 20, "hdex": 2, "hp": 200},
                slots=frozenset({"Wrist"}),
            ),
        },
        vendor=vendor,
    )
    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    lining = next(r for r in matrix.rows if r.name == "Fractured Wrist Armor Lining")
    assert lining.counts == [1]
    assert lining.evolvers == [True]
    assert matrix.totals == [1]


def test_ore_needs_paired_wrists_count_two():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    wrist = _cand(
        item_id=10,
        name="BiS Bracer of Resonant Fracture",
        stats={"ac": 80, "hdex": 8, "hp": 1000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Wrist"}),
        tier="T2",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Wrist-1"] = EquippedItem(name="Old Wrist A", item_id=1)
    ch.slots["Wrist-2"] = EquippedItem(name="Old Wrist B", item_id=2)
    report = compare_character(
        ch,
        [wrist],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Wrist A",
                stats={"ac": 20, "hdex": 2, "hp": 200},
                slots=frozenset({"Wrist"}),
            ),
            2: _cand(
                item_id=2,
                name="Old Wrist B",
                stats={"ac": 20, "hdex": 2, "hp": 200},
                slots=frozenset({"Wrist"}),
            ),
        },
        vendor=vendor,
    )
    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    by_name = {row.name: row for row in matrix.rows}
    assert by_name["Fractured Wrist Armor Lining"].counts == [2]


def test_ore_needs_t1_cloak_not_an_ore_row_count():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    vendor = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    cloak = _cand(
        item_id=175726,
        name="Ice Veined Fire Cloak",
        stats={"ac": 879, "hp": 5000},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Back"}),
        tier="T1",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Back"] = EquippedItem(name="Old Cloak", item_id=1)
    report = compare_character(
        ch,
        [cloak],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Cloak",
                stats={"ac": 100, "hp": 500},
                slots=frozenset({"Back"}),
            ),
        },
        vendor=vendor,
    )
    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    names = {row.name for row in matrix.rows}
    assert "Ice Veined Fire Cloak" not in names
    assert all(sum(row.counts) == 0 for row in matrix.rows)
    assert matrix.totals == [0]


def _vendor_with_belt_buckle():
    from inventory_parser.raid_bis.models import RaidVendorCatalog, RaidVendorItem
    from inventory_parser.raid_bis.vendor import parse_raidvendor_html

    base = parse_raidvendor_html(VENDOR_HTML.read_text(encoding="utf-8"))
    return RaidVendorCatalog(
        currency_name=base.currency_name,
        currency_id=base.currency_id,
        currency_icon_id=base.currency_icon_id,
        items=list(base.items)
        + [
            RaidVendorItem(
                item_id=170810,
                name="Fractured Belt Buckle",
                cost=40,
                is_ore=True,
            )
        ],
        url=base.url,
    )


def _waist_effect_belts():
    acrobat = _cand(
        item_id=175937,
        name="Acrobat's Belt of Resonant Fracture",
        stats={"ac": 729, "hp": 21000, "hdex": 47, "hagi": 47},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        effect="Overdrive Punch",
    )
    mystic = _cand(
        item_id=175936,
        name="Mystic's Sash of Resonant Fracture",
        stats={"ac": 729, "hp": 21000, "hint": 47, "hwis": 47, "spell_damage": 148},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        focus="Treaded Boon of Potential",
    )
    defender = _cand(
        item_id=175935,
        name="Defender's Waistguard of Resonant Fracture",
        stats={"ac": 729, "hp": 21000, "hstr": 47, "hint": 47, "spell_damage": 166},
        classes=frozenset(),
        slots=frozenset({"Waist"}),
        tier="T2",
        effect="Crippling Slicer",
    )
    return acrobat, mystic, defender


def test_ore_needs_non_default_t2_belt_skips_buckle():
    """Wearing any T2 ore belt spends the buckle; other effect belts are personal choice."""
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix

    vendor = _vendor_with_belt_buckle()
    acrobat, mystic, defender = _waist_effect_belts()
    # WIZ default is Crippling Slicer (defender); equip Overdrive Punch instead.
    ch = CharacterGear(
        character="Testmage",
        server="test",
        filepath="x",
        class_abbr="WIZ",
    )
    ch.slots["Waist"] = EquippedItem(name=acrobat.name, item_id=acrobat.item_id)
    report = compare_character(
        ch, [acrobat, mystic, defender], vendor=vendor
    )
    waist = next(s for s in report.slots if s.gear_slot == "Waist")
    assert waist.status == "upgrade"
    assert waist.recommended_id == defender.item_id
    assert any(c.item_id == acrobat.item_id for c in waist.choices)

    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    by_name = {row.name: row for row in matrix.rows}
    assert "Fractured Belt Buckle" in by_name
    assert by_name["Fractured Belt Buckle"].counts == [0]
    assert matrix.totals == [0]


def test_ore_needs_empty_waist_counts_buckle():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix

    vendor = _vendor_with_belt_buckle()
    acrobat, mystic, defender = _waist_effect_belts()
    ch = CharacterGear(
        character="Testmage",
        server="test",
        filepath="x",
        class_abbr="WIZ",
    )
    report = compare_character(ch, [acrobat, mystic, defender], vendor=vendor)
    waist = next(s for s in report.slots if s.gear_slot == "Waist")
    assert waist.status == "empty"

    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    by_name = {row.name: row for row in matrix.rows}
    assert by_name["Fractured Belt Buckle"].counts == [1]
    assert matrix.totals == [1]


def test_ore_needs_t1_belt_still_counts_buckle():
    from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix

    vendor = _vendor_with_belt_buckle()
    acrobat, mystic, defender = _waist_effect_belts()
    ch = CharacterGear(
        character="Testmage",
        server="test",
        filepath="x",
        class_abbr="WIZ",
    )
    ch.slots["Waist"] = EquippedItem(name="Old Belt of Shattered Dominion", item_id=1)
    report = compare_character(
        ch,
        [acrobat, mystic, defender],
        equipped_stats={
            1: _cand(
                item_id=1,
                name="Old Belt of Shattered Dominion",
                stats={"ac": 500, "hp": 15000, "hint": 20},
                slots=frozenset({"Waist"}),
                tier="T1",
            ),
        },
        vendor=vendor,
    )
    waist = next(s for s in report.slots if s.gear_slot == "Waist")
    assert waist.status == "upgrade"

    matrix = build_ore_needs_matrix(_ore_needs_bundle([report], vendor))
    by_name = {row.name: row for row in matrix.rows}
    assert by_name["Fractured Belt Buckle"].counts == [1]
    assert matrix.totals == [1]


def test_missing_ores_html_section(tmp_path: Path):
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=True,
        raid_bis_html_overrides={
            "raidarmor": ARMOR_HTML.read_text(encoding="utf-8"),
            "raidgear:back": GEAR_HTML.read_text(encoding="utf-8"),
            "raidvendor": VENDOR_HTML.read_text(encoding="utf-8"),
        },
        raid_bis_allow_network=False,
        raid_bis_hydrate=False,
        raid_bis_embed_icons=False,
    )
    out = tmp_path / "ores.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    ids = [s["id"] for s in report["sections"]]
    assert "missing_ores" in ids
    assert ids.index("missing_ores") == ids.index("raid_bis") + 1
    section = next(s for s in report["sections"] if s["id"] == "missing_ores")
    assert section["title"] == "Missing Ores"
    assert section["type"] == "missing_ores"
    assert section["data"]["characters"]
    assert section["data"]["blocks"]
    ore_names = [r["tier"] for r in section["data"]["blocks"][0]["rows"] if not r.get("isTotal")]
    assert "Fractured Chest Armor Lining" in ore_names
    html = out.read_text(encoding="utf-8")
    assert "updateMissingOresContent" in html
    assert "missing_ores: \"icon-anvil\"" in html
    assert "Search ores" in html


def test_missing_ores_excel_sheet(tmp_path: Path):
    from openpyxl import load_workbook

    from inventory_parser.excel_export import write_team_workbook
    from inventory_parser.raid_bis.excel import MISSING_ORES_SHEET_NAME

    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=True,
        raid_bis_html_overrides={
            "raidarmor": ARMOR_HTML.read_text(encoding="utf-8"),
            "raidgear:back": GEAR_HTML.read_text(encoding="utf-8"),
            "raidvendor": VENDOR_HTML.read_text(encoding="utf-8"),
        },
        raid_bis_allow_network=False,
        raid_bis_hydrate=False,
        raid_bis_embed_icons=False,
    )
    out = tmp_path / "ores.xlsx"
    write_team_workbook(bundle.team, out, raid_bis=bundle.raid_bis)
    wb = load_workbook(out, data_only=True)
    assert "Raid BiS" in wb.sheetnames
    assert MISSING_ORES_SHEET_NAME in wb.sheetnames
    assert wb.sheetnames.index(MISSING_ORES_SHEET_NAME) == wb.sheetnames.index("Raid BiS") + 1
    ws = wb[MISSING_ORES_SHEET_NAME]
    assert ws["A1"].value == MISSING_ORES_SHEET_NAME
    names = [ws.cell(r, 1).value for r in range(1, ws.max_row + 1)]
    assert "Fractured Chest Armor Lining" in names


def test_raid_bis_follows_gear_up_to_expansion():
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    overrides = {
        "raidarmor": ARMOR_HTML.read_text(encoding="utf-8"),
        "raidgear:back": GEAR_HTML.read_text(encoding="utf-8"),
        "raidvendor": VENDOR_HTML.read_text(encoding="utf-8"),
    }
    common = dict(
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=True,
        raid_bis_html_overrides=overrides,
        raid_bis_allow_network=False,
        raid_bis_hydrate=False,
        raid_bis_embed_icons=False,
        skip_prebuilt_cache=True,
    )
    sor = build_export_bundle(
        [inv],
        target_expansion="Shattering of Ro",
        **common,
    )
    assert sor.raid_bis is not None
    assert sor.raid_bis.expansion == "Shattering of Ro"

    hot = build_export_bundle(
        [inv],
        target_expansion="House of Thule",
        **common,
    )
    assert hot.raid_bis is not None
    assert hot.raid_bis.expansion == "House of Thule"


def test_compare_marks_weaker_catalog_pick_as_lower():
    strong = _cand(
        item_id=100,
        name="Raid Chest",
        stats={"ac": 900, "hp": 20000, "hstr": 80},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T2",
    )
    weak = _cand(
        item_id=200,
        name="Group Chest",
        stats={"ac": 400, "hp": 10000, "hstr": 30},
        classes=frozenset({"WAR"}),
        slots=frozenset({"Chest"}),
        tier="T1",
    )
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    ch.slots["Chest"] = EquippedItem(name=strong.name, item_id=strong.item_id)
    report = compare_character(
        ch, [weak], equipped_stats={100: strong}, gear_mode="group"
    )
    chest = next(s for s in report.slots if s.gear_slot == "Chest")
    assert chest.status == "lower"
    assert chest.recommended_id == 200
    assert chest.score_gain == 0.0
    assert "Equipped scores higher" in chest.note
    assert report.slots_changed == 0
    assert report.total_deltas == {}


def test_compare_empty_slot_note_uses_section_title():
    ch = CharacterGear(
        character="Warlub",
        server="test",
        filepath="x",
        class_abbr="WAR",
    )
    report = compare_character(ch, [], gear_mode="f2p")
    chest = next(s for s in report.slots if s.gear_slot == "Chest")
    assert chest.status == "unknown"
    assert "F2P BiS" in chest.note
    assert "raid item" not in chest.note.casefold()


def test_should_skip_placeholder_group_names():
    from inventory_parser.raid_bis.catalog import should_skip_name

    assert should_skip_name("all charm")
    assert should_skip_name("all finger //GGMM AC")
    assert should_skip_name("all shield")
    assert not should_skip_name("Legionnaire Bracer of Sworn Devotion")


def test_fetch_catalog_refetches_empty_vendor_stub(tmp_path: Path, monkeypatch):
    import json

    from inventory_parser.raid_bis.catalog import fetch_catalog
    from inventory_parser.raid_bis.models import RaidVendorCatalog, RaidVendorItem

    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog.appdata_dir",
        lambda: tmp_path,
    )
    cache_payload = {
        "catalog": {
            "fetched_at": "2026-09-01T00:00:00+00:00",
            "urls": ["https://tds.eqresource.com/raidarmor.php"],
            "items": [
                {
                    "item_id": 1,
                    "name": "Test Chest",
                    "stats": {"ac": 10},
                    "classes": ["WAR"],
                    "slots": ["Chest"],
                    "tier": "T1",
                }
            ],
            "expansion": "tds",
        },
        "vendor": {
            "currencyName": "Raid coins",
            "currencyId": None,
            "currencyIconId": None,
            "url": "https://tds.eqresource.com/raidvendor.php",
            "warning": None,
            "items": [],
        },
    }
    (tmp_path / "raid_bis_catalog_tds.json").write_text(
        json.dumps(cache_payload),
        encoding="utf-8",
    )

    live = RaidVendorCatalog(
        currency_name="Sebilisian Coin",
        currency_id=1,
        items=[
            RaidVendorItem(item_id=99, name="Head Armor Lining", cost=5, is_ore=True)
        ],
        url="https://tds.eqresource.com/raidvendor.php",
    )
    calls: list[bool] = []

    def fake_load_vendor(**kwargs):
        calls.append(bool(kwargs.get("allow_network")))
        return live

    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog._load_vendor",
        fake_load_vendor,
    )
    catalog = fetch_catalog(
        expansion="The Darkened Sea",
        allow_network=True,
        hydrate=False,
    )
    assert catalog.from_cache is True
    assert calls == [True]
    assert catalog.vendor is not None
    assert len(catalog.vendor.items) == 1
    assert catalog.vendor.currency_name == "Sebilisian Coin"


def test_item_cache_memory_reuses_parsed_json(tmp_path, monkeypatch) -> None:
    import json

    from inventory_parser.raid_bis import catalog as catalog_mod

    monkeypatch.setattr(catalog_mod, "appdata_dir", lambda: tmp_path)
    catalog_mod._save_item_cache({"1": {"ok": True, "item": {"name": "A"}}})
    catalog_mod.invalidate_item_cache_memory()

    loads = {"n": 0}
    original = json.loads

    def counted(raw):
        loads["n"] += 1
        return original(raw)

    monkeypatch.setattr(catalog_mod.json, "loads", counted)
    first = catalog_mod._load_item_cache()
    second = catalog_mod._load_item_cache()
    assert first["1"]["ok"] is True
    assert second["1"]["item"]["name"] == "A"
    assert loads["n"] == 1


def test_hydrate_items_fetches_missing_pages_in_parallel(tmp_path, monkeypatch) -> None:
    import threading
    import time

    from inventory_parser.raid_bis.catalog import _hydrate_items

    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog.appdata_dir",
        lambda: tmp_path,
    )
    html_a = (FIXTURES / "eqresource_item_inspect_175821.html").read_text(encoding="utf-8")
    html_b = html_a.replace("Exarch Breastplate of Resonant Fracture", "Second Chest of Test")
    pages = {175821: html_a, 175822: html_b}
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
        "inventory_parser.raid_bis.catalog.get_eqresource_item_html",
        fake_get,
    )
    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog.cached_item_page_html",
        lambda _item_id: None,
    )
    stubs = [
        _cand(item_id=175821, name="Item 175821", slots=frozenset({"Chest"})),
        _cand(item_id=175822, name="Item 175822", slots=frozenset({"Chest"})),
    ]
    hydrated = _hydrate_items(
        stubs,
        item_html_by_id={},
        allow_network=True,
        polite_delay_s=0,
    )
    assert set(hydrated) == {175821, 175822}
    assert max_active >= 2


def test_collect_icon_data_uris_fetches_missing_in_parallel(tmp_path, monkeypatch) -> None:
    import threading
    import time

    from inventory_parser.raid_bis.icons import collect_icon_data_uris

    monkeypatch.setattr(
        "inventory_parser.raid_bis.icons.icon_cache_dir",
        lambda: tmp_path,
    )
    monkeypatch.setattr(
        "inventory_parser.raid_bis.icons.resolve_icon_png_path",
        lambda *_a, **_k: None,
    )
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    lock = threading.Lock()
    active = 0
    max_active = 0

    def fake_load(icon_id: str, *, allow_network: bool):
        nonlocal active, max_active
        if not allow_network:
            return None
        with lock:
            active += 1
            max_active = max(max_active, active)
        time.sleep(0.05)
        with lock:
            active -= 1
        return png

    monkeypatch.setattr(
        "inventory_parser.raid_bis.icons._load_icon_png",
        fake_load,
    )
    out = collect_icon_data_uris({"12", "34"}, allow_network=True)
    assert list(out) == ["12", "34"]
    assert out["12"].startswith("data:image/png;base64,")
    assert max_active >= 2

