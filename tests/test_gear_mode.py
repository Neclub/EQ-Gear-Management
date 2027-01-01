"""Tests for Raid / Group / F2P gear mode selection and catalog filtering."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from inventory_parser.gear_mode import (
    DEFAULT_GEAR_MODE,
    bis_section_title,
    filters_non_prestige,
    normalize_gear_mode,
    save_gear_mode,
    saved_gear_mode,
    uses_group_catalog,
    uses_rank1_spells_only,
)
from inventory_parser.prebuilt_cache import apply_zip_to_appdata
from inventory_parser.raid_bis.catalog import _candidate_from_dict, fetch_catalog
from inventory_parser.slot2_augs.paths import (
    is_cache_json_filename,
    is_group_bis_catalog_filename,
)


def test_normalize_gear_mode() -> None:
    assert normalize_gear_mode("RAID") == "raid"
    assert normalize_gear_mode("Group") == "group"
    assert normalize_gear_mode("f2p") == "f2p"
    assert normalize_gear_mode("") == DEFAULT_GEAR_MODE
    assert normalize_gear_mode("nope") == DEFAULT_GEAR_MODE


def test_gear_mode_helpers() -> None:
    assert uses_group_catalog("group") is True
    assert uses_group_catalog("f2p") is True
    assert uses_group_catalog("raid") is False
    assert filters_non_prestige("f2p") is True
    assert filters_non_prestige("group") is False
    assert uses_rank1_spells_only("f2p") is True
    assert uses_rank1_spells_only("group") is False
    assert uses_rank1_spells_only("raid") is False
    assert bis_section_title("f2p") == "F2P BiS"
    assert bis_section_title("group") == "Group BiS"
    assert bis_section_title("raid") == "Raid BiS"


def test_without_prestige_filters_augs() -> None:
    from types import SimpleNamespace

    from inventory_parser.gear_mode import without_prestige

    items = [
        SimpleNamespace(item_id=1, prestige=False),
        SimpleNamespace(item_id=2, prestige=True),
        SimpleNamespace(item_id=3, prestige=False),
    ]
    assert [i.item_id for i in without_prestige(items, mode="raid")] == [1, 2, 3]
    assert [i.item_id for i in without_prestige(items, mode="group")] == [1, 2, 3]
    assert [i.item_id for i in without_prestige(items, mode="f2p")] == [1, 3]


def test_type5_catalog_loads_prestige(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from inventory_parser.type5_augs import recommend as type5_recommend

    monkeypatch.setattr(type5_recommend, "type5_catalog_path", lambda: tmp_path / "fof_type5_catalog.json")
    type5_recommend.load_cached_type5_catalog.cache_clear()
    (tmp_path / "fof_type5_catalog.json").write_text(
        json.dumps(
            {
                "augs": [
                    {
                        "item_id": 1,
                        "name": "Free Aug",
                        "stats": {"hdex": 10},
                        "lore": False,
                        "prestige": False,
                    },
                    {
                        "item_id": 2,
                        "name": "Sub Aug",
                        "stats": {"hdex": 20},
                        "lore": False,
                        "prestige": True,
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    catalog = list(type5_recommend.load_cached_type5_catalog())
    assert {a.item_id: a.prestige for a in catalog} == {1: False, 2: True}
    from inventory_parser.gear_mode import without_prestige

    kept = without_prestige(catalog, mode="f2p")
    assert [a.item_id for a in kept] == [1]
    type5_recommend.load_cached_type5_catalog.cache_clear()


def test_save_and_load_gear_mode(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = tmp_path / "settings.json"
    monkeypatch.setattr(
        "inventory_parser.character_column_order.settings_path",
        lambda: settings,
    )
    assert saved_gear_mode() == DEFAULT_GEAR_MODE
    assert save_gear_mode("f2p") == "f2p"
    assert saved_gear_mode() == "f2p"
    data = json.loads(settings.read_text(encoding="utf-8"))
    assert data["gear_mode"] == "f2p"


def test_group_bis_allowlist() -> None:
    assert is_group_bis_catalog_filename("group_bis_catalog.json")
    assert is_group_bis_catalog_filename("group_bis_catalog_fof.json")
    assert not is_group_bis_catalog_filename("raid_bis_catalog_fof.json")
    assert is_cache_json_filename("group_bis_catalog_fof.json")


def test_apply_zip_merges_group_bis_catalog(tmp_path: Path) -> None:
    import io
    import zipfile

    buf = io.BytesIO()
    payload = {
        "catalog": {
            "fetched_at": "2026-09-01T00:00:00+00:00",
            "items": [
                {
                    "item_id": 1,
                    "name": "Group Piece",
                    "stats": {"ac": 1},
                    "classes": ["WAR"],
                    "slots": ["Chest"],
                    "tier": "T1",
                    "prestige": False,
                }
            ],
            "content": "group",
            "expansion": "fof",
        }
    }
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "cache/group_bis_catalog_fof.json",
            json.dumps(payload).encode("utf-8"),
        )
    result = apply_zip_to_appdata(buf.getvalue(), dest_root=tmp_path)
    assert result.ok is True
    assert "group_bis_catalog_fof.json" in result.files_written
    assert (tmp_path / "group_bis_catalog_fof.json").is_file()


def test_candidate_prestige_roundtrip() -> None:
    item = _candidate_from_dict(
        {
            "item_id": 10,
            "name": "Prestige Bracer",
            "stats": {},
            "classes": ["WAR"],
            "slots": ["Wrist"],
            "prestige": True,
        }
    )
    assert item.prestige is True
    plain = _candidate_from_dict(
        {"item_id": 11, "name": "Plain", "stats": {}, "classes": ["WAR"], "slots": ["Wrist"]}
    )
    assert plain.prestige is False


def test_fetch_group_and_f2p_catalog(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        "inventory_parser.raid_bis.catalog.appdata_dir",
        lambda: tmp_path,
    )
    items = [
        {
            "item_id": 1,
            "name": "Free Bracer",
            "stats": {"ac": 10},
            "classes": ["WAR"],
            "slots": ["Wrist"],
            "tier": "T1",
            "prestige": False,
        },
        {
            "item_id": 2,
            "name": "Sub Bracer",
            "stats": {"ac": 20},
            "classes": ["WAR"],
            "slots": ["Wrist"],
            "tier": "T2",
            "prestige": True,
        },
    ]
    (tmp_path / "group_bis_catalog_fof.json").write_text(
        json.dumps(
            {
                "catalog": {
                    "fetched_at": "2026-09-01T00:00:00+00:00",
                    "urls": [],
                    "items": items,
                    "content": "group",
                    "expansion": "fof",
                }
            }
        ),
        encoding="utf-8",
    )
    group = fetch_catalog(
        expansion="Favors of Fortune",
        gear_mode="group",
        allow_network=False,
        hydrate=False,
    )
    assert group.from_cache is True
    assert {i.item_id for i in group.items} == {1, 2}
    assert group.vendor is None

    f2p = fetch_catalog(
        expansion="Favors of Fortune",
        gear_mode="f2p",
        allow_network=False,
        hydrate=False,
    )
    assert {i.item_id for i in f2p.items} == {1}
    assert all(not i.prestige for i in f2p.items)


def test_cli_defaults_to_saved_gear_mode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from inventory_parser.cli import main

    settings = tmp_path / "settings.json"
    monkeypatch.setattr(
        "inventory_parser.character_column_order.settings_path",
        lambda: settings,
    )
    assert save_gear_mode("f2p") == "f2p"

    captured: dict[str, object] = {}

    def fake_generate_workbook(*_args, **kwargs):
        captured.update(kwargs)
        out = tmp_path / "out.xlsx"
        out.write_bytes(b"")
        return out, [], None

    monkeypatch.setattr("inventory_parser.cli.generate_workbook", fake_generate_workbook)
    inv = tmp_path / "Hero_test-Inventory.txt"
    inv.write_text("empty\n", encoding="utf-8")
    out = tmp_path / "team.xlsx"
    assert main([str(inv), "-o", str(out)]) == 0
    assert captured.get("gear_mode") == "f2p"

    assert main([str(inv), "-o", str(out), "--gear-mode", "group"]) == 0
    assert captured.get("gear_mode") == "group"


_EXPANSION_SLUGS = {
    "Favors of Fortune": "fof",
    "Shattering of Ro": "sor",
    "The Outer Brood": "tob",
}


def _seed_mode_catalogs(expansion: str) -> None:
    from inventory_parser.slot2_augs.paths import appdata_dir

    slug = _EXPANSION_SLUGS[expansion]
    raid_name = "raid_bis_catalog.json" if slug == "sor" else f"raid_bis_catalog_{slug}.json"
    group_name = "group_bis_catalog.json" if slug == "sor" else f"group_bis_catalog_{slug}.json"
    items = [
        {
            "item_id": 9001,
            "name": f"{expansion} Group Chest",
            "stats": {"ac": 40, "hp": 100},
            "classes": ["PAL"],
            "slots": ["Chest"],
            "tier": "T2",
            "prestige": False,
        },
        {
            "item_id": 9002,
            "name": f"{expansion} Prestige Chest",
            "stats": {"ac": 80, "hp": 200},
            "classes": ["PAL"],
            "slots": ["Chest"],
            "tier": "T2",
            "prestige": True,
        },
    ]
    raid_payload = {
        "catalog": {
            "fetched_at": "2026-12-01T00:00:00+00:00",
            "urls": [],
            "items": items[:1],
        },
        "vendor": {
            "currencyName": "Test Coin",
            "currencyId": 1,
            "items": [
                {
                    "itemId": 9100,
                    "name": "Test Chest Armor Lining",
                    "cost": 5,
                    "isOre": True,
                }
            ],
        },
    }
    group_payload = {
        "catalog": {
            "fetched_at": "2026-12-01T00:00:00+00:00",
            "urls": [],
            "items": items,
            "content": "group",
            "expansion": slug,
        }
    }
    folder = appdata_dir()
    (folder / raid_name).write_text(json.dumps(raid_payload), encoding="utf-8")
    (folder / group_name).write_text(json.dumps(group_payload), encoding="utf-8")


@pytest.mark.parametrize("gear_mode", ["raid", "group", "f2p"])
@pytest.mark.parametrize(
    "expansion",
    ["Favors of Fortune", "Shattering of Ro", "The Outer Brood"],
)
def test_gear_modes_export_across_expansions(
    tmp_path: Path, gear_mode: str, expansion: str
) -> None:
    from openpyxl import load_workbook

    from inventory_parser.excel_export import write_team_workbook
    from inventory_parser.export_bundle import build_export_bundle
    from inventory_parser.gear_mode import bis_section_title
    from inventory_parser.html_export import extract_report_json, write_team_html

    _seed_mode_catalogs(expansion)
    inv = Path(__file__).resolve().parents[1] / "Examples" / "Deflub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv],
        include_spells=True,
        include_achievements=False,
        include_slot2=False,
        include_type5=False,
        include_type18=False,
        include_raid_bis=True,
        include_item_cards=False,
        target_expansion=expansion,
        gear_mode=gear_mode,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
        raid_bis_allow_network=False,
        raid_bis_hydrate=False,
        raid_bis_embed_icons=False,
        skip_prebuilt_cache=True,
    )
    xlsx = tmp_path / f"{gear_mode}_{expansion.replace(' ', '_')}.xlsx"
    html = tmp_path / f"{gear_mode}_{expansion.replace(' ', '_')}.html"
    write_team_workbook(
        bundle.team,
        xlsx,
        spell_report=bundle.spell_report,
        missing_useful_report=bundle.missing_useful_report,
        rune_inventory_report=bundle.rune_inventory_report,
        unmade_entries=bundle.unmade_entries,
        raid_bis=bundle.raid_bis,
        target_expansion=bundle.target_expansion,
        gear_mode=bundle.gear_mode,
    )
    write_team_html(bundle, html)
    wb = load_workbook(xlsx)
    title = bis_section_title(gear_mode)
    if bundle.raid_bis is not None:
        assert title[:31] in wb.sheetnames
        if gear_mode != "raid":
            assert "Missing Ores" not in wb.sheetnames
    assert bundle.raid_bis is not None
    assert bundle.raid_bis.catalog.items
    report = extract_report_json(html.read_text(encoding="utf-8"))
    bis = next((s for s in report["sections"] if s["id"] == "raid_bis"), None)
    ores = next((s for s in report["sections"] if s["id"] == "missing_ores"), None)
    assert bis is not None
    assert bis["data"]["gearMode"] == gear_mode
    if gear_mode == "raid":
        assert bis["data"].get("currencyName")
        assert ores is not None
        assert "Missing Ores" in wb.sheetnames
    else:
        assert ores is None
        assert "Missing Ores" not in wb.sheetnames
        assert not bis["data"].get("currencyName")
        assert bis["data"].get("modeGuidance")
        for character in bis["data"]["characters"]:
            for slot in character["slots"]:
                assert "vendorCost" not in slot
    if gear_mode == "f2p":
        assert "Missing Runes" not in wb.sheetnames
        assert all(s["id"] != "missing_runes" for s in report["sections"])
        assert all(not item.prestige for item in bundle.raid_bis.catalog.items)

