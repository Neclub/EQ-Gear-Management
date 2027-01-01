"""Tests for Hero's Special AAs catalog matching."""

from pathlib import Path

from inventory_parser.achievement_parser import parse_achievements_file
from inventory_parser.achievement_report import (
    _heroic_aa_rows_from_parse,
    _heroic_aa_totals_from_rows,
    build_achievement_report,
)
from inventory_parser.heroic_aas import (
    heroic_aa_eqresource_url,
    load_heroic_aa_catalog,
    normalize_heroic_name,
)
from inventory_parser.team_report import build_team_report

EXAMPLES = Path(__file__).resolve().parents[1] / "Examples"
ACHIEVEMENTS = EXAMPLES / "Achievements"
SHAMLUB_ACH = ACHIEVEMENTS / "Shamlub_xegony-Achievements.txt"


def test_catalog_totals() -> None:
    catalog = load_heroic_aa_catalog()
    assert len(catalog.achievements) == 146
    assert catalog.max_fortitude == 122
    assert catalog.max_resolution == 61
    assert catalog.max_vitality == 122
    assert sum(item.fortitude for item in catalog.achievements) == 122
    assert sum(item.resolution for item in catalog.achievements) == 61
    assert sum(item.vitality for item in catalog.achievements) == 122
    assert catalog.credit_url.startswith("https://everquest.fanra.info/")
    assert any(ability.id == "fortitude" for ability in catalog.abilities)


def test_catalog_eqresource_ids() -> None:
    catalog = load_heroic_aa_catalog()
    adept = next(
        item
        for item in catalog.achievements
        if item.name == "Adept Hunter of The Ring of Scale"
    )
    assert adept.eqresource_id == 2500090
    assert adept.eqresource_url == (
        "https://achievements.eqresource.com/achievements.php?id=2500090"
    )
    assert all(item.eqresource_id for item in catalog.achievements)
    assert heroic_aa_eqresource_url("Adept Hunter of The Ring of Scale") == (
        "https://achievements.eqresource.com/achievements.php?id=2500090"
    )


def test_normalize_heroic_name_apostrophe_and_colon() -> None:
    dump = "Savior of The Hero's Forge: Heroes Are Forged"
    wiki = "Savior of The Hero's Forge:Heroes Are Forged"
    curly = "Savior of Stratos: Zephyr\u2019s Flight"
    straight = "Savior of Stratos: Zephyr's Flight"
    assert normalize_heroic_name(wiki) == normalize_heroic_name(dump)
    assert normalize_heroic_name(curly) == normalize_heroic_name(straight)
    assert normalize_heroic_name("Saviour of Gorowyn") == normalize_heroic_name(
        "Savior of Gorowyn"
    )


def test_fixture_dump_counts_completed_west_karana(tmp_path: Path) -> None:
    path = tmp_path / "Test_server-Achievements.txt"
    path.write_text(
        "Call of the Forsaken: General\n"
        "C\tSavior of West Karana\n"
        "I\tSavior of West Karana II\n",
        encoding="utf-8",
    )
    parsed = parse_achievements_file(path)
    assert any(
        item.name == "Savior of West Karana" and item.complete for item in parsed.top_level
    )
    rows = _heroic_aa_rows_from_parse("Tester", parsed.top_level, load_heroic_aa_catalog())
    west = next(row for row in rows if row.achievement == "Savior of West Karana (Ethernere)")
    west_ii = next(
        row for row in rows if row.achievement == "Savior of West Karana (Ethernere) II"
    )
    assert west.status == "Completed"
    assert west.fortitude == 1
    assert west.vitality == 1
    assert west_ii.status == "Incomplete"
    unmatched = next(
        row for row in rows if row.achievement == "Savior of The Hero's Forge: Heroes Are Forged"
    )
    assert unmatched.status == "Incomplete"
    totals = _heroic_aa_totals_from_rows(rows)
    assert len(totals) == 1
    assert totals[0].fortitude == 1
    assert totals[0].vitality == 1
    assert totals[0].completed == 1
    assert totals[0].total == 146


def test_live_dump_matches_known_heroic_names() -> None:
    parsed = parse_achievements_file(SHAMLUB_ACH)
    rows = _heroic_aa_rows_from_parse("Shamlub", parsed.top_level, load_heroic_aa_catalog())
    by_name = {row.achievement: row for row in rows}
    forged = by_name["Savior of The Hero's Forge: Heroes Are Forged"]
    assert forged.status == "Completed"
    assert forged.fortitude == 1
    assert forged.resolution == 1
    assert forged.vitality == 1
    west = by_name["Savior of West Karana (Ethernere)"]
    assert west.status == "Incomplete"
    zeal = by_name["Hero of Stratos: Zephyr's Flight"]
    assert zeal.status == "Completed"


def test_build_report_includes_heroic_rows() -> None:
    inv = EXAMPLES / "Shamlub_bristle-Inventory.txt"
    report = build_team_report([inv])
    ach_report = build_achievement_report(
        report,
        achievement_paths={"shamlub_bristle": SHAMLUB_ACH},
    )
    assert ach_report is not None
    assert ach_report.heroic_aas
    assert ach_report.heroic_aa_totals
    assert ach_report.heroic_aa_totals[0].total == 146
    assert {row.status for row in ach_report.heroic_aas} <= {"Completed", "Incomplete"}


def test_colossus_does_not_award_resolution() -> None:
    catalog = load_heroic_aa_catalog()
    colossus = next(
        item
        for item in catalog.achievements
        if item.name == "Hero of Arcstone, Shattered Isles: Colossus"
    )
    assert colossus.fortitude == 1
    assert colossus.resolution == 0
    assert colossus.vitality == 1
    rows = _heroic_aa_rows_from_parse("Tester", [], catalog)
    row = next(r for r in rows if r.achievement == colossus.name)
    assert row.resolution == 0
    assert row.status == "Incomplete"


def test_html_heroic_totals_follow_sidebar_character_filter() -> None:
    from inventory_parser.package_data import render_team_report_template

    html = render_team_report_template()
    start = html.index("function selectedHeroicTotals")
    end = html.index("function heroicStatCard")
    body = html[start:end]
    assert "rowMatchesCharacterFilter(row.character)" in body
    assert "selectedCharacterNames()" not in body


def test_html_skips_chips_for_unawarded_ranks() -> None:
    from inventory_parser.package_data import render_team_report_template

    html = render_team_report_template()
    assert "if (!awarded) return;" in html
    assert 'done ? "heroic-chip on" : "heroic-chip"' in html
    assert 'a.target = "_blank"' in html
    assert 'a.rel = "noopener noreferrer"' in html


def test_html_serialize_heroic_aa_links() -> None:
    from dataclasses import replace

    from inventory_parser.achievement_report import build_achievement_report
    from inventory_parser.export_bundle import build_export_bundle
    from inventory_parser.html_export import serialize_report

    inv = EXAMPLES / "Shamlub_bristle-Inventory.txt"
    bundle = build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
    )
    ach_report = build_achievement_report(
        bundle.team,
        achievement_paths={"shamlub_bristle": SHAMLUB_ACH},
    )
    assert ach_report is not None
    bundle = replace(bundle, achievement_report=ach_report)
    report = serialize_report(bundle)
    heroic = next(s for s in report["sections"] if s["id"] == "heroic_aas")
    linked = next(
        row[2]
        for row in heroic["data"]["rows"]
        if isinstance(row[2], dict)
        and row[2].get("text") == "Adept Hunter of The Ring of Scale"
    )
    assert linked["url"].endswith("achievements.php?id=2500090")
    forged = next(
        row
        for row in heroic["data"]["rows"]
        if isinstance(row[2], dict)
        and row[2].get("text") == "Savior of The Hero's Forge: Heroes Are Forged"
        and row[6] == "Completed"
    )
    assert forged[2]["url"].startswith(
        "https://achievements.eqresource.com/achievements.php?id="
    )

def test_fof_heroic_rows_match_dump_names_and_aliases(tmp_path: Path) -> None:
    path = tmp_path / "Test_server-Achievements.txt"
    path.write_text(
        "Favors of Fortune: Raids\n"
        "C\tHero of Plane of Love: Queen of Thorns\n"
        "I\tSavior of Plane of Love: Queen of Thorns\n"
        "C\tHero of Plane of Greed: Hostile Acquisition\n"
        "I\tSavior of Averness, Plane of Guile: Affirmation of Zek\n",
        encoding="utf-8",
    )
    parsed = parse_achievements_file(path)
    rows = _heroic_aa_rows_from_parse("Tester", parsed.top_level, load_heroic_aa_catalog())
    by_name = {row.achievement: row for row in rows}

    hero = by_name["Hero of Plane of Love: Queen of Thorns"]
    assert hero.status == "Completed"
    assert (hero.fortitude, hero.resolution, hero.vitality) == (1, 0, 1)
    savior = by_name["Savior of Plane of Love: Queen of Thorns"]
    assert savior.status == "Incomplete"
    assert (savior.fortitude, savior.resolution, savior.vitality) == (1, 1, 1)
    assert by_name["Hero of Plane of Greed: Hostile Acquisition"].status == "Completed"
    assert by_name["Savior of Averness, Plane of Guile: Affirmation of Zek"].status == "Incomplete"


def test_fof_heroic_catalog_rows_have_ids_and_aliases() -> None:
    catalog = load_heroic_aa_catalog()
    fof = [item for item in catalog.achievements if item.expansion == "Favors of Fortune"]
    assert len(fof) == 8
    assert all(item.eqresource_id for item in fof)
    assert sum(item.resolution for item in fof) == 4
    greed = next(i for i in fof if i.name == "Savior of Plane of Greed: Hostile Acquisition")
    assert "Savior of Plane of Greed: The Doorman" in greed.aliases
    assert greed.eqresource_id == 34050210
    luck = next(i for i in fof if i.name == "Hero of Plane of Luck: Test of Fate")
    assert "Hero of Plane of Luck: Xev Tests Fate" in luck.aliases
    assert heroic_aa_eqresource_url("Hero of Plane of Greed: The Doorman") == (
        "https://achievements.eqresource.com/achievements.php?id=34050200"
    )
