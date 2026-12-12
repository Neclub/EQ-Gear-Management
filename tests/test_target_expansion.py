"""Tests for target expansion selection and report capping."""

from __future__ import annotations

from inventory_parser.expansion_cap import (
    cap_achievement_report,
    cap_spell_report,
    cap_type5_export,
    cap_type18_export,
    cap_unmade_entries,
    cap_useful_spells_report,
    keep_expansion,
)
from inventory_parser.achievement_report import AchievementReport, QuestRow
from inventory_parser.excel_theme import (
    TIER_COLOR_GREEN,
    TIER_COLOR_ORANGE,
    set_active_target_expansion,
    tier_code_fill_color,
)
from inventory_parser.raid_bis.catalog import cache_path, raid_urls_for_expansion, raidgear_url
from inventory_parser.spell_report import MissingRankIII, SpellRuneReport
from inventory_parser.spell_runes import MissingRuneExpansionGroup
from inventory_parser.target_expansion import (
    default_target_expansion,
    dropdown_payload,
    format_target_expansion_label,
    is_newer_than,
    is_wip_expansion,
    normalize_target_expansion,
    raid_bis_abbrev,
    raid_bis_config,
    raid_bis_expansions_for_target,
    save_target_expansion,
    saved_target_expansion,
    shows_aug_options,
)
from inventory_parser.useful_spells import MissingUsefulSpell, MissingUsefulSpellsReport


def test_default_is_favors_of_fortune_not_wip() -> None:
    assert default_target_expansion() == "Favors of Fortune"
    payload = dropdown_payload()
    assert payload[0]["name"] == "Favors of Fortune"
    assert payload[0]["wip"] is False
    assert payload[0]["label"] == "Favors of Fortune (2026)"
    assert any(e["name"] == "Shattering of Ro" and not e["wip"] for e in payload)
    names = {e["name"] for e in payload}
    # Finished dropdown rows are Raid BiS hosts minus VoA / HoT / TSS.
    assert "Rain of Fear" in names
    assert "Veil of Alaris" not in names
    assert "House of Thule" not in names
    assert "The Serpent's Spine" not in names
    assert "Underfoot" not in names
    assert "Ruins of Kunark" not in names
    finished = [e for e in payload if not e["wip"]]
    assert all(raid_bis_config(e["name"]) is not None for e in finished)


def test_raid_bis_expansions_for_target_filters_by_gear_up_to() -> None:
    from inventory_parser.target_expansion import previous_raid_bis_expansion

    sor = raid_bis_expansions_for_target("Shattering of Ro")
    assert sor[0] == "Shattering of Ro"
    assert "The Outer Brood" in sor
    assert "House of Thule" in sor
    assert "Favors of Fortune" not in sor

    fof = raid_bis_expansions_for_target("Favors of Fortune")
    assert fof[0] == "Favors of Fortune"
    assert "Shattering of Ro" in fof

    hot = raid_bis_expansions_for_target("House of Thule")
    assert "House of Thule" in hot
    assert "The Serpent's Spine" in hot
    assert "Shattering of Ro" not in hot
    assert "The Outer Brood" not in hot
    assert raid_bis_abbrev("Shattering of Ro") == "SoR"
    assert raid_bis_abbrev("The Outer Brood") == "ToB"
    assert raid_bis_abbrev("Favors of Fortune") == "FoF"
    fof_cfg = raid_bis_config("Favors of Fortune")
    assert fof_cfg is not None
    assert fof_cfg["slug"] == "fof"
    assert raid_bis_config("Underfoot") is None
    assert previous_raid_bis_expansion("Favors of Fortune") == "Shattering of Ro"
    assert previous_raid_bis_expansion("Shattering of Ro") == "The Outer Brood"


def test_normalize_and_labels() -> None:
    assert normalize_target_expansion("Favors of Fortune (WIP)") == "Favors of Fortune"
    assert normalize_target_expansion("The Outer Brood (2024)") == "The Outer Brood"
    assert format_target_expansion_label("Favors of Fortune") == "Favors of Fortune (2026)"
    assert format_target_expansion_label("Shattering of Ro") == "Shattering of Ro (2025)"
    assert not is_wip_expansion("Favors of Fortune")


def test_is_newer_than_ordering() -> None:
    assert is_newer_than("Favors of Fortune", "Shattering of Ro")
    assert is_newer_than("Shattering of Ro", "The Outer Brood")
    assert is_newer_than("Shattering of Ro (2025)", "The Outer Brood (2024)")
    assert not is_newer_than("The Outer Brood", "Shattering of Ro")
    assert not is_newer_than("Laurion's Song", "Laurion's Song")


def test_save_target_expansion(tmp_path, monkeypatch) -> None:
    from inventory_parser import character_column_order as module

    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(module, "settings_path", lambda: settings_file)
    assert saved_target_expansion() == "Favors of Fortune"
    assert save_target_expansion("The Outer Brood") == "The Outer Brood"
    assert saved_target_expansion() == "The Outer Brood"
    assert save_target_expansion("Favors of Fortune (WIP)") == "Favors of Fortune"


def test_cap_spell_and_useful_drop_newer_expansions() -> None:
    spell = SpellRuneReport(
        persona_keys=["a"],
        entries=[
            MissingRankIII(
                persona_key="a",
                display_name="A",
                character="A",
                level=126,
                spell_name="SoR Spell",
                block_label="",
                rune_tier="Glowing",
                turn_in_theme="",
                expansion="Shattering of Ro (2025)",
            ),
            MissingRankIII(
                persona_key="a",
                display_name="A",
                character="A",
                level=121,
                spell_name="ToB Spell",
                block_label="",
                rune_tier="Glowing",
                turn_in_theme="",
                expansion="The Outer Brood (2024)",
            ),
        ],
        expansion_groups=(
            MissingRuneExpansionGroup("sor", "Shattering of Ro (2025)", "{Tier} X"),
            MissingRuneExpansionGroup("tob", "The Outer Brood (2024)", "{Tier} Y"),
        ),
        counts_by_persona={
            "a": {
                "Shattering of Ro (2025)": {"Glowing": 1},
                "The Outer Brood (2024)": {"Glowing": 1},
            }
        },
    )
    capped = cap_spell_report(spell, "The Outer Brood")
    assert capped is not None
    assert len(capped.entries) == 1
    assert capped.entries[0].spell_name == "ToB Spell"
    assert len(capped.expansion_groups) == 1
    assert "Shattering of Ro (2025)" not in capped.counts_by_persona["a"]

    useful = MissingUsefulSpellsReport(
        persona_keys=["a"],
        entries=[
            MissingUsefulSpell(
                persona_key="a",
                display_name="A",
                character="A",
                level=126,
                expansion="Shattering of Ro (2025)",
                spell_name="SoR",
                current_rank="Missing",
                comments="",
            ),
            MissingUsefulSpell(
                persona_key="a",
                display_name="A",
                character="A",
                level=120,
                expansion="Laurion's Song (2023)",
                spell_name="LS",
                current_rank="Missing",
                comments="",
            ),
        ],
    )
    capped_u = cap_useful_spells_report(useful, "Laurion's Song")
    assert capped_u is not None
    assert [e.spell_name for e in capped_u.entries] == ["LS"]


def test_cap_achievements_drops_newer_sections() -> None:
    report = AchievementReport(
        quests=[
            QuestRow("A", "Shattering of Ro", "Zone", "Partisan", "Q1", "I"),
            QuestRow("A", "The Outer Brood", "Zone", "Partisan", "Q2", "I"),
        ]
    )
    capped = cap_achievement_report(report, "The Outer Brood")
    assert capped is not None
    assert len(capped.quests) == 1
    assert capped.quests[0].expansion == "The Outer Brood"


def test_tier_colors_follow_target_expansion() -> None:
    from inventory_parser.excel_theme import (
        TIER_COLOR_RED,
        TIER_COLOR_YELLOW,
        build_tier_code_colors,
        tier_bucket_key,
        tier_legend_entries,
    )

    set_active_target_expansion("Shattering of Ro")
    assert tier_bucket_key("SOR-R2") == "green"
    assert tier_bucket_key("SOR-R1") == "yellow"
    assert tier_bucket_key("ANI27") == "yellow"
    assert tier_bucket_key("TOB-R2") == "orange"
    assert tier_bucket_key("TOB-G1") == "orange"
    assert tier_bucket_key("LS-R2") == "red"
    assert tier_bucket_key("SOR-G2") == "red"
    assert tier_code_fill_color("SOR-R2") == TIER_COLOR_GREEN
    assert tier_code_fill_color("TOB-R2") == TIER_COLOR_ORANGE

    # Older expansion selected → same theme, remapped as if it were current.
    set_active_target_expansion("The Outer Brood")
    assert tier_bucket_key("TOB-R2") == "green"
    assert tier_bucket_key("TOB-R1") == "yellow"
    assert tier_bucket_key("LS-R2") == "orange"
    assert tier_bucket_key("LS-G1") == "orange"
    assert tier_bucket_key("SOR-R2") == "red"  # newer than target
    assert tier_bucket_key("TOB-G3") == "red"
    assert tier_bucket_key("ANI27") == "red"
    assert tier_code_fill_color("TOB-R2") == TIER_COLOR_GREEN
    assert tier_code_fill_color("LS-R2") == TIER_COLOR_ORANGE
    assert tier_code_fill_color("SOR-R2") == TIER_COLOR_RED

    colors = build_tier_code_colors(target_expansion="Laurion's Song")
    assert colors["LS-R2"] == TIER_COLOR_GREEN
    assert colors["LS-R1"] == TIER_COLOR_YELLOW
    assert colors["NoS-R2"] == TIER_COLOR_ORANGE
    assert colors["TOB-R2"] == TIER_COLOR_RED

    labels = {row["key"]: row["label"] for row in tier_legend_entries(target_expansion="The Outer Brood")}
    assert "TOB-R2" in labels["green"]
    assert "TOB-R1" in labels["yellow"]
    assert "LS" in labels["orange"]

    nos_labels = {
        row["key"]: row["label"]
        for row in tier_legend_entries(target_expansion="Night of Shadows")
    }
    assert "NoS-R2" in nos_labels["green"]
    assert "NoS-R1" in nos_labels["yellow"]
    assert "ToL" in nos_labels["orange"]

    tol_labels = {
        row["key"]: row["label"]
        for row in tier_legend_entries(target_expansion="Terror of Luclin")
    }
    assert "ToL-R2" in tol_labels["green"]
    assert "ToL-R1" in tol_labels["yellow"]
    assert "CoV" in tol_labels["orange"]

    set_active_target_expansion("Shattering of Ro")


def test_html_meta_current_expansion_follows_target() -> None:
    from inventory_parser.export_bundle import ExportBundle
    from inventory_parser.html_export import serialize_report
    from inventory_parser.team_report import TeamGearReport

    bundle = ExportBundle(
        team=TeamGearReport(characters=[], warnings=[]),
        target_expansion="The Outer Brood",
    )
    report = serialize_report(bundle)
    assert report["meta"]["currentExpansion"] == "The Outer Brood (2024)"
    assert report["expansionOrder"][0] == "The Outer Brood (2024)"
    assert "Shattering of Ro (2025)" not in report["expansionOrder"]


def test_raid_bis_urls_and_cache_keyed_by_expansion() -> None:
    sor = raid_urls_for_expansion("Shattering of Ro")
    tob = raid_urls_for_expansion("The Outer Brood")
    assert "sor.eqresource.com" in sor["raidarmor"]
    assert "tob.eqresource.com" in tob["raidarmor"]
    assert tob["raidvendor"].endswith("raidvendor.php")
    assert "tob.eqresource.com" in raidgear_url("earring", expansion="The Outer Brood")
    assert cache_path("Shattering of Ro").name == "raid_bis_catalog.json"
    assert cache_path("The Outer Brood").name == "raid_bis_catalog_tob.json"
    fof = raid_bis_config("Favors of Fortune")
    assert fof is not None
    assert "fof.eqresource.com" in fof["raidarmor"]
    assert "fof.eqresource.com" in raidgear_url("earring", expansion="Favors of Fortune")
    assert cache_path("Favors of Fortune").name == "raid_bis_catalog_fof.json"
    nos = raid_bis_config("Night of Shadows")
    assert nos is not None
    assert nos["slug"] == "nos"
    assert "nos.eqresource.com" in nos["raidarmor"]


def test_shows_aug_options_from_laurions_song() -> None:
    assert shows_aug_options("Laurion's Song")
    assert shows_aug_options("The Outer Brood")
    assert shows_aug_options("Shattering of Ro")
    assert shows_aug_options("Favors of Fortune")
    assert not shows_aug_options("Night of Shadows")
    assert not shows_aug_options("Terror of Luclin")
    payload = dropdown_payload()
    by_name = {e["name"]: e["augOptions"] for e in payload}
    assert by_name["Laurion's Song"] is True
    assert by_name["Night of Shadows"] is False
    assert by_name["Shattering of Ro"] is True


def test_abbreviation_ranks_for_unmade_codes() -> None:
    assert is_newer_than("SoR", "The Outer Brood")
    assert is_newer_than("SOR", "ToB")
    assert not is_newer_than("ToB", "Shattering of Ro")
    assert keep_expansion("ToB", "The Outer Brood")
    assert not keep_expansion("SoR", "The Outer Brood")
    assert keep_expansion(None, "Night of Shadows")


def test_filter_catalog_augs_for_target() -> None:
    from inventory_parser.slot2_augs.build import filter_catalog_augs_for_target
    from inventory_parser.slot2_augs.raidloot import AugCandidate

    augs = [
        AugCandidate(item_id=1, name="SoR Aug", profile="dex", focus_heroic=10),
        AugCandidate(item_id=2, name="ToB Aug", profile="dex", focus_heroic=9),
        AugCandidate(item_id=3, name="Unknown", profile="dex", focus_heroic=1),
    ]
    expansions = {1: "Shattering of Ro", 2: "The Outer Brood"}
    kept = filter_catalog_augs_for_target(augs, expansions, "The Outer Brood")
    assert [a.item_id for a in kept] == [2, 3]


def test_cap_type5_blanks_newer_expansion_keeps_row() -> None:
    from inventory_parser.type5_augs.build import (
        CharacterType5Report,
        Type5Export,
        Type5SlotRow,
    )

    export = Type5Export(
        characters=[
            CharacterType5Report(
                character="A",
                server="Test",
                class_abbr="WAR",
                slots=[
                    Type5SlotRow(
                        gear_slot="Chest",
                        name="Future Aug",
                        item_id=99,
                        dump_slot=2,
                        expansion="Shattering of Ro",
                        expansion_url="https://example",
                        expansion_title="SoR Vanq",
                    ),
                    Type5SlotRow(
                        gear_slot="Legs",
                        name="Old Aug",
                        item_id=88,
                        dump_slot=2,
                        expansion="The Outer Brood",
                    ),
                ],
            )
        ]
    )
    capped = cap_type5_export(export, "The Outer Brood")
    assert capped is not None
    assert len(capped.characters[0].slots) == 2
    future, old = capped.characters[0].slots
    assert future.name == "Future Aug"
    assert future.expansion is None
    assert future.expansion_url is None
    assert old.expansion == "The Outer Brood"


def test_cap_unmade_drops_newer_mats() -> None:
    from inventory_parser.unmade_gear import UnmadeGearEntry

    rows = [
        UnmadeGearEntry(
            character="A",
            display_name="A",
            item_name="Fractured Foo",
            item_id=1,
            count=1,
            bag_location="General1",
            expansion="SoR",
            material="T2",
            target_slot="Chest",
            equipped_tier="TOB-R2",
        ),
        UnmadeGearEntry(
            character="A",
            display_name="A",
            item_name="Rebellion Bar",
            item_id=2,
            count=1,
            bag_location="General1",
            expansion="ToB",
            material="T2",
            target_slot="Chest",
            equipped_tier="LS-R2",
        ),
    ]
    capped = cap_unmade_entries(rows, "The Outer Brood")
    assert [r.item_id for r in capped] == [2]


def test_cap_type18_with_expansion_map() -> None:
    from inventory_parser.type18_augs.build import Type18Export
    from inventory_parser.type18_augs.catalog import Type18CatalogEntry

    entries = [
        Type18CatalogEntry(
            item_id=10,
            name="New Aug",
            aug_type=19,
            type_label="19",
            category="Attacker",
            lore_group=None,
            item_lore=None,
            anniversary=False,
        ),
        Type18CatalogEntry(
            item_id=11,
            name="Old Aug",
            aug_type=19,
            type_label="19",
            category="Attacker",
            lore_group=None,
            item_lore=None,
            anniversary=False,
        ),
    ]
    export = Type18Export(entries=entries, team_class_abbrs=["WAR"])
    capped = cap_type18_export(
        export,
        "The Outer Brood",
        expansions={10: "Shattering of Ro", 11: "The Outer Brood"},
    )
    assert capped is not None
    assert [e.item_id for e in capped.entries] == [11]
