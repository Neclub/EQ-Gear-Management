from pathlib import Path
from types import SimpleNamespace

from inventory_parser.team_report import build_team_report
from inventory_parser.unmade_containers import load_container_map, recommend_container
from inventory_parser.unmade_gear import attach_unmade_containers, build_unmade_gear_report


def test_map_covers_nos_through_fof() -> None:
    expansions = {entry.expansion for entry in load_container_map().values()}
    assert expansions == {"NoS", "LS", "ToB", "SoR", "FoF"}


def test_armor_lining_uses_its_slot_container() -> None:
    container = recommend_container("Gilded Arm Armor Lining", "WAR")
    assert container is not None
    assert container.name == "Forlorn Arms Armor"
    assert container.url.startswith("https://www.eqtraders.com/items/show_item.php?item=")


def test_gear_container_follows_raid_bis() -> None:
    entry = load_container_map()["gilded belt buckle"]
    acrobat = next(c for c in entry.containers if c.name == "Forlorn Belt of the Acrobat")
    bis_name = acrobat.outputs[0].name
    container = recommend_container("Gilded Belt Buckle", "ROG", [bis_name])
    assert container is not None
    assert container.name == "Forlorn Belt of the Acrobat"


def test_gear_without_bis_is_blank() -> None:
    # Gear outputs are Class: ALL, so class alone can't choose.
    assert recommend_container("Gilded Belt Buckle", "ROG") is None


def test_weapon_falls_back_to_only_class_fit() -> None:
    container = recommend_container("Gilded String Serving", "RNG")
    assert container is not None
    assert container.name == "Forlorn Longbow"


def test_unknown_and_t1_container_are_blank() -> None:
    assert recommend_container("Riven Arcana Ore", "WAR") is None
    assert recommend_container("Forlorn Wrist Armor of Veiled Whispers", "WAR") is None


def test_attach_fills_rows_from_raid_bis(tmp_path: Path) -> None:
    inv = tmp_path / "Test_bristle-Inventory.txt"
    inv.write_text(
        "Location\tName\tID\tCount\tSlots\n"
        "General 1-Slot1\tGilded Belt Buckle\t172737\t1\t6\n"
        "General 1-Slot2\tValiant Chest Armor Lining\t1\t1\t6\n",
        encoding="utf-8",
    )
    report = build_team_report([inv])
    entries = build_unmade_gear_report(report)
    entry = load_container_map()["gilded belt buckle"]
    mystic = next(c for c in entry.containers if c.name == "Forlorn Mystic's Sash")
    raid_bis = SimpleNamespace(
        characters=[
            SimpleNamespace(
                persona_key=report.characters[0].persona_key,
                slots=[
                    SimpleNamespace(
                        gear_slot="Waist",
                        recommended_name=mystic.outputs[0].name,
                        choices=[],
                    )
                ],
            )
        ]
    )
    filled = {row.item_name: row for row in attach_unmade_containers(entries, raid_bis)}
    assert filled["Gilded Belt Buckle"].container_name == "Forlorn Mystic's Sash"
    assert filled["Gilded Belt Buckle"].container_url == mystic.url
    assert filled["Valiant Chest Armor Lining"].container_name == "Fading Memory Chest Armor"
