"""Tests for the Favors of Fortune Type 7 list and its Lore / Lore Equipped Group rules."""

from __future__ import annotations

from pathlib import Path

from inventory_parser.parser import InventoryData, InventoryItem, Slot2Aug
from inventory_parser.slot2_augs.compare import (
    assign_slot_recommendations,
    compare_character,
    pick_best_fof_aug,
)
from inventory_parser.slot2_augs.eqresource_augs import (
    parse_eqresource_aug_html,
    parse_eqresource_lore_group,
)
from inventory_parser.slot2_augs.fof_type7 import (
    FOF_TYPE7_URL,
    drop_fof_rows,
    fetch_fof_type7_augs,
    is_fof_target,
)
from inventory_parser.slot2_augs.raidloot import (
    AugCandidate,
    CatalogResult,
    enrich_aug_from_donor,
    with_slot_restrictions,
)
from inventory_parser.slot2_augs.weights import rank_key, score_aug, resolve_weights

FIXTURES = Path(__file__).resolve().parent / "fixtures"
_GENERAL_EXCL = frozenset({"Charm", "Range", "Primary", "Secondary", "Ammo"})
_FOF_GROUP = "Intellect or Might of the Unraveling Mind"


def _read(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def _aug(item_id: int, name: str, hint: int, *, group: str | None = None) -> AugCandidate:
    return AugCandidate(
        item_id=item_id,
        name=name,
        profile="int",
        focus_heroic=hint,
        ac=0,
        hp=1000,
        stats={"hp": 1000, "hint": hint},
        excluded_bases=_GENERAL_EXCL,
        aug_types=frozenset({7, 8}),
        lore=True,
        lore_group=group,
    )


def test_fof_type7_url_and_target() -> None:
    assert FOF_TYPE7_URL == "https://items.eqresource.com/itemsearch.php?searchid=519279"
    assert is_fof_target("Favors of Fortune")
    assert not is_fof_target("Shattering of Ro")
    assert not is_fof_target(None)


def test_lore_equipped_group_label_is_read() -> None:
    html = _read("eqresource_fof_type7_lore_equipped_178370.html")
    assert parse_eqresource_lore_group(html) == _FOF_GROUP
    aug = parse_eqresource_aug_html(html, "int", item_id=178370)
    assert aug is not None
    assert aug.lore is True
    assert aug.lore_group == _FOF_GROUP


def test_plain_lore_aug_has_no_group() -> None:
    html = _read("eqresource_fof_type7_lore_178369.html")
    assert parse_eqresource_lore_group(html) is None
    aug = parse_eqresource_aug_html(html, "dex", item_id=178369)
    assert aug is not None
    assert aug.lore is True
    assert aug.lore_group is None


def test_fetch_fof_type7_augs_from_saved_search() -> None:
    augs = fetch_fof_type7_augs(
        "int",
        html_by_page={1: _read("eqresource_type7_fof_search.html")},
        item_html_by_id={
            178370: _read("eqresource_fof_type7_lore_equipped_178370.html"),
            178369: _read("eqresource_fof_type7_lore_178369.html"),
        },
        allow_network=False,
        prefer_bundled=False,
    )
    by_id = {a.item_id: a for a in augs}
    assert by_id[178370].lore_group == _FOF_GROUP
    assert by_id[178369].lore_group is None


def test_cached_fof_type7_rows_cover_saved_search() -> None:
    from inventory_parser.slot2_augs.fof_type7 import (
        fetch_fof_type7_rows,
        load_cached_fof_type7_augs,
        load_cached_fof_type7_rows,
    )

    load_cached_fof_type7_rows.cache_clear()
    load_cached_fof_type7_augs.cache_clear()
    rows = fetch_fof_type7_rows(allow_network=False, prefer_bundled=True)
    by_id = {r.item_id: r for r in rows}
    assert len(by_id) >= 16
    assert by_id[178370].name == "Adornment of Love"
    assert by_id[178369].name == "Visage of Dishonor"
    augs = fetch_fof_type7_augs("int", allow_network=False, prefer_bundled=True)
    assert len(augs) >= 16
    assert {a.item_id for a in augs} == {r.item_id for r in rows}
    adornment = next(a for a in augs if a.item_id == 178370)
    assert adornment.lore is True
    assert adornment.lore_group == _FOF_GROUP
    assert 7 in adornment.aug_types or 8 in adornment.aug_types


def test_cached_fof_augs_are_suggested_in_type78_section() -> None:
    """Empty holes + weak older catalog should recommend lore-safe FoF Type 7 augs."""
    from inventory_parser.slot2_augs.fof_type7 import load_cached_fof_type7_augs

    load_cached_fof_type7_augs.cache_clear()
    fof = list(fetch_fof_type7_augs("int", allow_network=False, prefer_bundled=True))
    assert fof, "cached FoF Type 7 catalog is empty"

    older = _aug(11, "Older Weak Aug", 20)
    data = InventoryData(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WIZ",
        items=[
            InventoryItem("Head", "Helm", 175860, 1, 3),
            InventoryItem("Head-Slot1", "Empty", 0, 0, 0),
            InventoryItem("Arms", "Sleeves", 175914, 1, 4),
            InventoryItem("Arms-Slot1", "Empty", 0, 0, 0),
            InventoryItem("Legs", "Pants", 175900, 1, 5),
            InventoryItem("Legs-Slot1", "Empty", 0, 0, 0),
        ],
    )
    catalog = CatalogResult(
        profile="int",
        augs=[older],
        fetched_at="t",
        from_cache=False,
        url="http://test",
    )
    report = compare_character(
        data,
        catalog,
        profile="int",
        class_abbr="WIZ",
        type78_slot_by_parent_id={175860: 1, 175914: 1, 175900: 1},
        fetch_eqr_augs=False,
        fof_augs=fof,
    )
    rec_ids = {c.recommended_id for c in report.comparisons if c.recommended_id}
    fof_ids = {a.item_id for a in fof}
    fof_hits = rec_ids & fof_ids
    assert fof_hits, f"expected FoF augs in recommendations, got {rec_ids}"
    # Three empty general holes should take multiple FoF picks when lore allows.
    assert len(fof_hits) >= 2
    pin = pick_best_fof_aug(fof, ["Head", "Arms", "Legs"], class_abbr="WIZ")
    assert pin is not None
    assert pin.item_id in rec_ids
    # No two recommended FoF augs may share a Lore Equipped Group.
    by_id = {a.item_id: a for a in fof}
    groups = [
        by_id[iid].lore_group_key()
        for iid in fof_hits
        if by_id[iid].lore_group_key()
    ]
    assert len(groups) == len(set(groups))


def test_fof_augs_fill_without_overlapping_lore_groups() -> None:
    best = _aug(1, "Best FoF", 120, group=_FOF_GROUP)
    sibling = _aug(2, "Same Group FoF", 110, group=_FOF_GROUP)
    other_fof = _aug(3, "Other FoF", 100)
    older_same_group = _aug(10, "Older Same Group", 90, group=_FOF_GROUP)
    older_a = _aug(11, "Older A", 60)
    older_b = _aug(12, "Older B", 55)
    fof = [best, sibling, other_fof]
    older = [older_same_group, older_a, older_b]

    catalog = drop_fof_rows(older, fof) + fof
    assigned = assign_slot_recommendations(
        ["Head", "Arms", "Legs"],
        catalog,
        artisans_prize_owned=False,
        class_abbr="WIZ",
        current_by_slot={
            s: Slot2Aug(gear_slot=s, name=None, item_id=None) for s in ("Head", "Arms", "Legs")
        },
    )
    ids = [a.item_id for a in assigned.values() if a is not None]
    assert ids.count(1) == 1
    assert 2 not in ids  # same Lore Equipped Group as best
    assert 3 in ids  # plain-Lore FoF still fills another hole
    assert 10 not in ids  # blocked by the shared Lore Equipped Group
    assert set(ids) == {1, 3, 11}


def test_fof_slot_restrictions_still_apply() -> None:
    ear_only = AugCandidate(
        item_id=5,
        name="Ear Only FoF",
        profile="int",
        focus_heroic=200,
        hp=1000,
        stats={"hp": 1000, "hint": 200},
        allowed_bases=frozenset({"Ear"}),
        aug_types=frozenset({7, 8}),
        lore=True,
    )
    filler = _aug(11, "Older A", 60)
    assigned = assign_slot_recommendations(
        ["Head", "Ear-1", "Ear-2"],
        [filler, ear_only],
        artisans_prize_owned=False,
        class_abbr="WIZ",
        current_by_slot={
            s: Slot2Aug(gear_slot=s, name=None, item_id=None)
            for s in ("Head", "Ear-1", "Ear-2")
        },
    )
    assert assigned["Head"] is not None and assigned["Head"].item_id == 11
    ear_ids = [a.item_id for s, a in assigned.items() if a is not None and s.startswith("Ear")]
    assert ear_ids == [5]


def test_incomplete_fof_row_does_not_fit_ammo() -> None:
    """Thin catalog rows with no wear slots must not recommend into Ammo."""
    thin = AugCandidate(
        item_id=171572,
        name="Brilliant Gem of Perpetual Reverie",
        profile="int",
        focus_heroic=49,
        ac=65,
        hp=1135,
        stats={"hp": 1135, "hint": 49, "ac": 65},
        aug_types=frozenset({7, 8}),
        lore=True,
    )
    # fits_gear_slot itself refuses Charm/Range/weapons/Ammo when slots unknown.
    assert not thin.fits_gear_slot("Ammo")
    assert not thin.fits_gear_slot("Range")
    assert thin.fits_gear_slot("Head")

    fixed = with_slot_restrictions(thin)
    assert fixed.excluded_bases == _GENERAL_EXCL
    assert not fixed.fits_gear_slot("Ammo")
    assert not fixed.fits_gear_slot("Primary")
    assert fixed.fits_gear_slot("Head")

    donor = AugCandidate(
        item_id=171572,
        name="Brilliant Gem of Perpetual Reverie",
        profile="int",
        focus_heroic=49,
        allowed_bases=frozenset(
            {
                "Arms",
                "Back",
                "Chest",
                "Ear",
                "Face",
                "Feet",
                "Fingers",
                "Hands",
                "Head",
                "Legs",
                "Neck",
                "Shoulders",
                "Waist",
                "Wrist",
            }
        ),
        aug_types=frozenset({7, 8}),
    )
    from_donor = with_slot_restrictions(thin, donor=donor)
    assert from_donor.allowed_bases == donor.allowed_bases
    assert not from_donor.fits_gear_slot("Ammo")
    assert from_donor.fits_gear_slot("Head")


def test_enrich_fof_row_applies_spell_damage_weights() -> None:
    """Thin FoF rows without Spell Damage must pick up donor stats for WIZ scoring."""
    thin = AugCandidate(
        item_id=171572,
        name="Brilliant Gem of Perpetual Reverie",
        profile="int",
        focus_heroic=49,
        ac=65,
        hp=1135,
        stats={"hp": 1135, "hint": 49, "ac": 65},
        aug_types=frozenset({7, 8}),
        lore=True,
    )
    donor = AugCandidate(
        item_id=171572,
        name="Brilliant Gem of Perpetual Reverie",
        profile="int",
        focus_heroic=49,
        ac=65,
        hp=1135,
        stats={
            "ac": 65,
            "hp": 1135,
            "hint": 49,
            "spell_damage": 86,
            "heal_amount": 106,
            "clairvoyance": 121,
        },
        allowed_bases=frozenset({"Head", "Arms", "Chest"}),
        aug_types=frozenset({7, 8}),
    )
    weights = resolve_weights("WIZ", "Head", profile="int")
    thin_score = score_aug(thin, weights)
    enriched = enrich_aug_from_donor(thin, donor, "int")
    rich_score = score_aug(enriched, weights)
    assert enriched.effective_stats().get("spell_damage") == 86
    assert rich_score > thin_score + 500
    assert not enriched.fits_gear_slot("Ammo")

    # High-SD gem must beat high-HInt / no-SD gem for WIZ.
    high_hint = AugCandidate(
        item_id=2,
        name="Hint Only",
        profile="int",
        focus_heroic=90,
        hp=2000,
        stats={"hp": 2000, "hint": 90, "ac": 100},
        allowed_bases=frozenset({"Head"}),
        aug_types=frozenset({7, 8}),
    )
    assert rank_key(enriched, "WIZ", "Head", profile="int") < rank_key(
        high_hint, "WIZ", "Head", profile="int"
    )


def test_incomplete_fof_aug_not_assigned_to_ammo() -> None:
    thin = with_slot_restrictions(
        AugCandidate(
            item_id=171572,
            name="Brilliant Gem of Perpetual Reverie",
            profile="int",
            focus_heroic=49,
            hp=1135,
            stats={"hp": 1135, "hint": 49},
            aug_types=frozenset({7, 8}),
            lore=True,
        )
    )
    assigned = assign_slot_recommendations(
        ["Ammo", "Head"],
        [thin],
        artisans_prize_owned=False,
        class_abbr="WIZ",
        current_by_slot={
            s: Slot2Aug(gear_slot=s, name=None, item_id=None) for s in ("Ammo", "Head")
        },
    )
    assert assigned.get("Ammo") is None
    assert assigned.get("Head") is not None
    assert assigned["Head"].item_id == 171572


def test_ammo_never_gets_type78_recommendation() -> None:
    """Even an allow-listed Ammo stick is not suggested (Primary/Ammo ignored)."""
    ammo_ok = AugCandidate(
        item_id=99,
        name="Hypothetical Ammo Aug",
        profile="int",
        focus_heroic=90,
        hp=2000,
        stats={"hp": 2000, "hint": 90},
        allowed_bases=frozenset({"Ammo", "Range"}),
        aug_types=frozenset({7, 8}),
        lore=True,
    )
    assert ammo_ok.fits_gear_slot("Ammo")
    assigned = assign_slot_recommendations(
        ["Ammo", "Range"],
        [ammo_ok],
        artisans_prize_owned=False,
        class_abbr="WIZ",
        current_by_slot={
            s: Slot2Aug(gear_slot=s, name=None, item_id=None) for s in ("Ammo", "Range")
        },
    )
    assert assigned.get("Ammo") is None
    assert assigned.get("Range") is not None
    assert assigned["Range"].item_id == 99


def test_compare_character_uses_fof_list_when_given() -> None:
    best = _aug(1, "Best FoF", 120, group=_FOF_GROUP)
    sibling = _aug(2, "Same Group FoF", 110, group=_FOF_GROUP)
    other_fof = _aug(3, "Other FoF", 100)
    older_a = _aug(11, "Older A", 60)
    older_fof_dup = _aug(2, "Same Group FoF", 110, group=_FOF_GROUP)
    data = InventoryData(
        character="Tester",
        server="bristle",
        filepath="x",
        class_abbr="WIZ",
        items=[
            InventoryItem("Head", "Helm", 175860, 1, 3),
            InventoryItem("Head-Slot1", "Empty", 0, 0, 0),
            InventoryItem("Arms", "Sleeves", 175914, 1, 4),
            InventoryItem("Arms-Slot1", "Empty", 0, 0, 0),
        ],
    )
    catalog = CatalogResult(
        profile="int",
        augs=[older_a, older_fof_dup],
        fetched_at="t",
        from_cache=False,
        url="http://test",
    )
    report = compare_character(
        data,
        catalog,
        profile="int",
        class_abbr="WIZ",
        type78_slot_by_parent_id={175860: 1, 175914: 1},
        fetch_eqr_augs=False,
        fof_augs=[best, sibling, other_fof],
    )
    recs = {c.gear_slot: c.recommended_id for c in report.comparisons}
    # Best FoF + other plain-Lore FoF; sibling blocked by shared group; older unused.
    assert sorted(v for v in recs.values() if v) == [1, 3]
