from pathlib import Path

from types import SimpleNamespace

from inventory_parser.item_inspect import (
    build_item_inspect_export,
    cached_inspect_map,
    collect_raid_bis_item_ids,
    collect_slot2_item_ids,
    collect_type5_item_ids,
    inspect_from_dict,
    inspect_to_dict,
    overlay_gear_socket_wells,
    parse_item_inspect,
)
from inventory_parser.raid_bis.catalog import parse_item_page

FIXTURES = Path(__file__).resolve().parent / "fixtures"
CHEST_HTML = (FIXTURES / "eqresource_item_inspect_175821.html").read_text(encoding="utf-8")
TYPE5_HTML = (FIXTURES / "eqresource_fof_type5_lore_178376.html").read_text(encoding="utf-8")
TYPE7_HTML = (FIXTURES / "eqresource_fof_type7_lore_178369.html").read_text(encoding="utf-8")
TYPE7_LORE_EQUIPPED_HTML = (
    FIXTURES / "eqresource_fof_type7_lore_equipped_178370.html"
).read_text(encoding="utf-8")


def test_parse_item_inspect_chest_fixture() -> None:
    card = parse_item_inspect(CHEST_HTML, 175821)
    assert card is not None
    assert card.name == "Exarch Breastplate of Resonant Fracture"
    assert card.icon_id == "5297"
    assert card.expansion_code == "sor"
    assert card.tier == "Raid - Tier 2"
    assert card.flags == ["Magic", "Lore", "No Trade", "Prestige"]
    assert card.classes == "Paladin"
    assert "Drakkin" in card.races
    assert card.slot == "Chest"
    assert card.size == "LARGE"
    assert card.weight == "13.2"
    assert card.tribute == "74876"
    assert card.req_level == "130"
    assert "Type 21 (Armor Ornamentation)" in card.aug_slots_top
    assert "Type 5 (General: Multiple Stat)" in card.aug_slots_bottom
    assert "Type 8 (General: Raid)" in card.aug_slots_bottom
    assert "Power Source" not in card.aug_slots_top
    assert "Power Source" not in card.aug_slots_bottom
    labels = [block.labels[0] for block in card.stat_blocks]
    assert "AC" in labels
    assert "Strength" in labels
    assert "Magic" in labels
    assert "Attack" in labels
    by_first = {block.labels[0]: block for block in card.stat_blocks}
    assert by_first["AC"].values[0] == "1981"
    assert "75" in by_first["AC"].values
    assert "88 + 41" in by_first["Strength"].values
    assert by_first["Magic"].values[0] == "102"
    assert by_first["Attack"].values[0] == "90"
    assert "HP Regen" in by_first["Attack"].labels
    assert "Rousing Zeal" in card.effect
    assert "Deflection Discipline Duration" in card.focus
    assert card.lore == "Exarch Breastplate of Resonant Fracture"


def test_overlay_gear_socket_wells_maps_dump_slots_and_ornament() -> None:
    parsed = parse_item_inspect(CHEST_HTML, 175821)
    assert parsed is not None
    card = overlay_gear_socket_wells(
        inspect_to_dict(parsed),
        item_id=175821,
        item_html=CHEST_HTML,
        dump_slots={1, 2, 3, 4},
    )
    top = card["augSocketsTop"]
    bottom = card["augSocketsBottom"]
    assert top[0]["label"] == "Type 21 (Armor Ornamentation)"
    assert top[0]["dumpSlot"] == 4
    by_dump = {well["dumpSlot"]: well for well in bottom}
    assert by_dump[1]["augType"] == 5
    assert by_dump[2]["augType"] == 8
    assert by_dump[3]["augType"] == 14
    assert "Power Source" not in card["augSlotsBottom"]


def test_overlay_skips_augmentation_cards() -> None:
    parsed = parse_item_inspect(TYPE5_HTML, 178376)
    assert parsed is not None
    raw = inspect_to_dict(parsed)
    overlaid = overlay_gear_socket_wells(
        dict(raw),
        item_id=178376,
        item_html=TYPE5_HTML,
        dump_slots={1},
    )
    assert "augSocketsTop" not in overlaid
    assert overlaid["augSlotsBottom"] == raw["augSlotsBottom"]


def test_inspect_dict_roundtrip_drops_power_source() -> None:
    parsed = parse_item_inspect(CHEST_HTML, 175821)
    assert parsed is not None
    raw = inspect_to_dict(parsed)
    assert isinstance(raw["statBlocks"][0], list)
    assert isinstance(raw["statBlocks"][0][0], list)
    assert raw["statBlocks"][0][0][0] == "AC"
    raw["augSlotsBottom"] = list(raw["augSlotsBottom"]) + ["Power Source"]
    card = inspect_from_dict(raw, item_id=175821)
    assert card is not None
    assert "Power Source" not in card.aug_slots_bottom
    assert "Power Source" not in inspect_to_dict(card)["augSlotsBottom"]


def test_inspect_from_dict_accepts_legacy_and_pair_list_stat_blocks() -> None:
    legacy = {
        "name": "Test Item",
        "statBlocks": [
            {"labels": ["AC", "HP"], "values": ["100", "200"]},
            {"labels": ["Strength"], "values": ["10 + 5"]},
        ],
    }
    pairs = {
        "name": "Test Item",
        "statBlocks": [
            [["AC", "100"], ["HP", "200"]],
            [["Strength", "10 + 5"]],
        ],
    }
    legacy_card = inspect_from_dict(legacy, item_id=1)
    pairs_card = inspect_from_dict(pairs, item_id=1)
    assert legacy_card is not None and pairs_card is not None
    assert legacy_card.stat_blocks[0].labels == ["AC", "HP"]
    assert legacy_card.stat_blocks[0].values == ["100", "200"]
    assert pairs_card.stat_blocks[0].labels == legacy_card.stat_blocks[0].labels
    assert pairs_card.stat_blocks[0].values == legacy_card.stat_blocks[0].values
    assert pairs_card.stat_blocks[1].values == ["10 + 5"]
    dumped = inspect_to_dict(pairs_card)
    assert dumped["statBlocks"] == pairs["statBlocks"]


def test_parse_item_page_still_uses_scoring_stats() -> None:
    item = parse_item_page(CHEST_HTML, 175821)
    assert item is not None
    assert item.stats.get("ac") == 1981
    assert item.stats.get("hp") == 24275
    assert item.stats.get("hstr") == 41
    assert "purity" not in item.stats
    assert item.fits_class("PAL")
    assert not item.fits_class("WAR")


def test_parse_item_inspect_type5_aug_fixture() -> None:
    card = parse_item_inspect(TYPE5_HTML, 178376)
    assert card is not None
    assert card.name == "Mark of Undying Cruelty"
    assert card.icon_id == "2100"
    assert card.expansion_code == "fof"
    assert card.flags == ["Magic", "Lore", "No Trade", "Augmentation", "Prestige"]
    assert card.classes == "All"
    assert "Type 5 (General: Multiple Stat)" in card.aug_slots_bottom
    by_first = {block.labels[0]: block for block in card.stat_blocks}
    assert "Strength" in by_first
    assert "75" in by_first["Strength"].values[0] or "0 + 75" in by_first["Strength"].values[0]
    assert card.lore == "Pulsing with a silent malevolence"


def test_parse_item_inspect_type7_aug_fixture() -> None:
    card = parse_item_inspect(TYPE7_HTML, 178369)
    assert card is not None
    assert card.name == "Visage of Dishonor"
    assert card.flags == ["Magic", "Lore", "No Trade", "Augmentation", "Prestige"]
    assert "Type 7 (General: Group)" in card.aug_slots_bottom
    assert "Type 8 (General: Raid)" in card.aug_slots_bottom
    labels = [block.labels[0] for block in card.stat_blocks]
    assert "AC" in labels
    assert "Agility" in labels


def test_parse_item_inspect_lore_equipped_flag() -> None:
    card = parse_item_inspect(TYPE7_LORE_EQUIPPED_HTML, 178370)
    assert card is not None
    assert "Lore Equipped" in card.flags
    assert "Augmentation" in card.flags
    assert "Lore" not in card.flags


def test_collect_slot2_item_ids_includes_current_recommended_farm_and_ranked() -> None:
    slot2 = SimpleNamespace(
        characters=[
            SimpleNamespace(
                comparisons=[
                    SimpleNamespace(current_id=100, recommended_id=200),
                    SimpleNamespace(current_id=100, recommended_id=None),
                ]
            )
        ],
        farm_list=[SimpleNamespace(item_id=200), SimpleNamespace(item_id=300)],
        ranked_augs=[SimpleNamespace(item_id=400), SimpleNamespace(item_id=100)],
    )
    assert collect_slot2_item_ids(slot2) == [100, 200, 300, 400]
    assert collect_slot2_item_ids(None) == []


def test_collect_type5_item_ids_includes_equipped_and_recommended() -> None:
    type5 = SimpleNamespace(
        characters=[
            SimpleNamespace(
                slots=[
                    SimpleNamespace(item_id=10, recommended_id=20),
                    SimpleNamespace(item_id=None, recommended_id=20),
                    SimpleNamespace(item_id=30, recommended_id=None),
                ]
            )
        ]
    )
    assert collect_type5_item_ids(type5) == [10, 20, 30]
    assert collect_type5_item_ids(None) == []


def test_collect_raid_bis_item_ids_includes_current_recommended_and_choices() -> None:
    raid_bis = SimpleNamespace(
        characters=[
            SimpleNamespace(
                slots=[
                    SimpleNamespace(
                        current_id=100,
                        recommended_id=200,
                        choices=[SimpleNamespace(item_id=200), SimpleNamespace(item_id=300)],
                    ),
                    SimpleNamespace(current_id=100, recommended_id=None, choices=[]),
                ]
            )
        ]
    )
    assert collect_raid_bis_item_ids(raid_bis) == [100, 200, 300]
    assert collect_raid_bis_item_ids(None) == []


def test_collect_expansion_data_uris_fetches_missing_in_parallel(
    tmp_path, monkeypatch
) -> None:
    import threading
    import time

    from inventory_parser.item_inspect import collect_expansion_data_uris

    monkeypatch.setattr(
        "inventory_parser.raid_bis.icons.icon_cache_dir",
        lambda: tmp_path,
    )
    jpeg = b"\xff\xd8\xff" + b"\x00" * 32
    lock = threading.Lock()
    active = 0
    max_active = 0

    def fake_load(code: str, *, allow_network: bool, cache_dir=None):
        nonlocal active, max_active
        del cache_dir
        if not allow_network:
            return None, ""
        with lock:
            active += 1
            max_active = max(max_active, active)
        time.sleep(0.05)
        with lock:
            active -= 1
        return jpeg, "image/jpeg"

    monkeypatch.setattr(
        "inventory_parser.item_inspect._load_expansion_image",
        fake_load,
    )
    out = collect_expansion_data_uris(["sor", "fof"], allow_network=True)
    assert list(out) == ["fof", "sor"]
    assert out["sor"].startswith("data:image/jpeg;base64,")
    assert max_active >= 2


def _write_item_cache(entries: dict) -> None:
    from inventory_parser.raid_bis import catalog as catalog_mod

    catalog_mod.invalidate_item_cache_memory()
    catalog_mod._save_item_cache(entries)


def _inspect_cache_entry(item_id: int, html: str) -> dict:
    parsed = parse_item_inspect(html, item_id)
    assert parsed is not None
    stored = inspect_to_dict(parsed)
    stored["itemId"] = item_id
    return {"ok": True, "inspect": stored}


def test_cached_inspect_map_deserializes_only_requested_ids(monkeypatch) -> None:
    from inventory_parser import item_inspect as inspect_mod

    _write_item_cache(
        {
            "175821": _inspect_cache_entry(175821, CHEST_HTML),
            "178376": _inspect_cache_entry(178376, TYPE5_HTML),
        }
    )
    parsed_ids: list[int] = []
    original = inspect_mod.inspect_from_dict

    def counted(raw, *, item_id: int = 0):
        parsed_ids.append(int(item_id or 0))
        return original(raw, item_id=item_id)

    monkeypatch.setattr(inspect_mod, "inspect_from_dict", counted)
    scoped = cached_inspect_map([175821])
    assert list(scoped) == [175821]
    assert parsed_ids == [175821]

    parsed_ids.clear()
    full = cached_inspect_map()
    assert set(full) == {175821, 178376}
    assert set(parsed_ids) == {175821, 178376}


def test_overlay_prefers_explicit_html_over_sockets_cache() -> None:
    from inventory_parser.slot2_augs import item_sockets as sockets_mod

    parsed = parse_item_inspect(CHEST_HTML, 175821)
    assert parsed is not None
    sockets_mod._save_cache(
        {
            "175821": {
                "sockets": [{"slot": 9, "type": 5}],
                "source": "cache",
                "fetched_at": "t",
            }
        }
    )
    card = overlay_gear_socket_wells(
        inspect_to_dict(parsed),
        item_id=175821,
        item_html=CHEST_HTML,
        dump_slots={1, 2, 3, 4},
        sockets_cache=sockets_mod._get_cache_readonly(),
    )
    by_dump = {well["dumpSlot"]: well for well in card["augSocketsBottom"]}
    assert by_dump[1]["augType"] == 5
    assert 9 not in by_dump


def test_overlay_uses_sockets_cache_before_item_pages(monkeypatch) -> None:
    from inventory_parser.slot2_augs import item_sockets as sockets_mod

    parsed = parse_item_inspect(CHEST_HTML, 175821)
    assert parsed is not None
    page_reads: list[int] = []

    def fake_page(item_id: int):
        page_reads.append(item_id)
        return CHEST_HTML

    monkeypatch.setattr(
        "inventory_parser.eqresource_item_page.cached_item_page_html",
        fake_page,
    )
    sockets_mod._save_cache(
        {
            "175821": {
                "sockets": [
                    {"slot": 1, "type": 5},
                    {"slot": 2, "type": 8},
                    {"slot": 3, "type": 14},
                ],
                "source": "cache",
                "fetched_at": "t",
            }
        }
    )
    card = overlay_gear_socket_wells(
        inspect_to_dict(parsed),
        item_id=175821,
        dump_slots={1, 2, 3, 4},
        sockets_cache=sockets_mod._get_cache_readonly(),
    )
    assert page_reads == []
    by_dump = {well["dumpSlot"]: well for well in card["augSocketsBottom"]}
    assert by_dump[1]["augType"] == 5
    assert by_dump[2]["augType"] == 8


def test_overlay_falls_back_to_item_page_on_socket_cache_miss(monkeypatch) -> None:
    parsed = parse_item_inspect(CHEST_HTML, 175821)
    assert parsed is not None
    monkeypatch.setattr(
        "inventory_parser.eqresource_item_page.cached_item_page_html",
        lambda item_id: CHEST_HTML if item_id == 175821 else None,
    )
    card = overlay_gear_socket_wells(
        inspect_to_dict(parsed),
        item_id=175821,
        dump_slots={1, 2, 3, 4},
        sockets_cache={},
    )
    by_dump = {well["dumpSlot"]: well for well in card["augSocketsBottom"]}
    assert by_dump[1]["augType"] == 5
    assert by_dump[2]["augType"] == 8
    assert by_dump[3]["augType"] == 14


def test_build_item_inspect_export_loads_sockets_cache_once(monkeypatch) -> None:
    from inventory_parser.items import EquippedItem
    from inventory_parser.slot2_augs import item_sockets as sockets_mod
    from inventory_parser.team_report import CharacterGear, TeamGearReport

    chest_b = CHEST_HTML.replace(
        "Exarch Breastplate of Resonant Fracture", "Second Chest of Test"
    )
    _write_item_cache(
        {
            "175821": _inspect_cache_entry(175821, CHEST_HTML),
            "175822": _inspect_cache_entry(175822, chest_b),
            "178376": _inspect_cache_entry(178376, TYPE5_HTML),
        }
    )
    sockets_mod._save_cache(
        {
            "175821": {
                "sockets": [
                    {"slot": 1, "type": 5},
                    {"slot": 2, "type": 8},
                    {"slot": 3, "type": 14},
                ],
                "source": "cache",
                "fetched_at": "t",
            },
            "175822": {
                "sockets": [
                    {"slot": 1, "type": 5},
                    {"slot": 2, "type": 8},
                    {"slot": 3, "type": 14},
                ],
                "source": "cache",
                "fetched_at": "t",
            },
        }
    )
    sockets_mod.invalidate_item_sockets_cache_memory()

    loads = {"n": 0}
    original = sockets_mod._parse_sockets_cache_file

    def counted(path):
        loads["n"] += 1
        return original(path)

    monkeypatch.setattr(sockets_mod, "_parse_sockets_cache_file", counted)
    page_reads: list[int] = []
    monkeypatch.setattr(
        "inventory_parser.eqresource_item_page.cached_item_page_html",
        lambda item_id: page_reads.append(item_id) or None,
    )

    team = TeamGearReport(
        characters=[
            CharacterGear(
                "Alpha",
                "s",
                "a.txt",
                slots={"Chest": EquippedItem("Chest A", 175821)},
            ),
            CharacterGear(
                "Beta",
                "s",
                "b.txt",
                slots={"Chest": EquippedItem("Chest B", 175822)},
            ),
        ]
    )
    export = build_item_inspect_export(
        team,
        extra_item_ids=[178376],
        allow_network=False,
        embed_icons=False,
    )
    assert set(export.cards) == {"175821", "175822", "178376"}
    assert "augSocketsBottom" in export.cards["175821"]
    assert "augSocketsBottom" not in export.cards["178376"]
    assert loads["n"] == 1
    assert page_reads == []
