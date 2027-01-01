from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from inventory_parser.export_bundle import build_export_bundle, write_bundle_reports
from inventory_parser.html_export import extract_report_json, write_team_html
from inventory_parser.report_diff import (
    SNAPSHOT_CAP,
    compare_snapshots,
    diff_against_previous,
    finalize_report_snapshot,
    prepare_report_diff,
    save_team_snapshot,
    snapshot_path,
    snapshots_dir,
    team_snapshot_key,
)

EXAMPLES = Path(__file__).resolve().parents[1] / "Examples"


def _bundle():
    inv = EXAMPLES / "Deflub_bristle-Inventory.txt"
    return build_export_bundle(
        [inv],
        include_spells=False,
        include_achievements=False,
        include_slot2=False,
        include_raid_bis=False,
        fetch_chest_class=False,
        fetch_eqr_gear_tiers=False,
    )


def test_first_run_has_no_diff() -> None:
    bundle = _bundle()
    assert diff_against_previous(bundle) is None
    prepare_report_diff(bundle)
    assert bundle.report_diff is None
    finalize_report_snapshot(bundle)
    assert snapshot_path(bundle).is_file()


def test_identical_rerun_has_no_changes() -> None:
    bundle = _bundle()
    save_team_snapshot(bundle)
    assert diff_against_previous(bundle) is None


def test_gear_and_count_diffs() -> None:
    previous = {
        "savedAt": "2026-12-01T00:00:00+00:00",
        "personas": {
            "deflub_bristle_pal": {
                "displayName": "Deflub ( PAL )",
                "equipped": {
                    "Chest": {"itemId": 1, "name": "Old Chest", "tierCode": "T2"}
                },
                "missingSpellCount": 4,
                "missingUsefulSpellCount": 1,
                "missingRuneTotal": 2,
                "missingCollectionCount": 3,
                "missingAchievementTotal": 5,
                "missingOreTotal": 6,
            }
        },
    }
    current = {
        "savedAt": "2026-12-02T00:00:00+00:00",
        "personas": {
            "deflub_bristle_pal": {
                "displayName": "Deflub ( PAL )",
                "equipped": {
                    "Chest": {"itemId": 2, "name": "New Chest", "tierCode": "T1"}
                },
                "missingSpellCount": 2,
                "missingUsefulSpellCount": 1,
                "missingRuneTotal": 1,
                "missingCollectionCount": 3,
                "missingAchievementTotal": 4,
                "missingOreTotal": 6,
            }
        },
    }
    diff = compare_snapshots(previous, current)
    assert diff is not None
    assert diff.has_changes
    assert diff.gear_changes[0]["oldName"] == "Old Chest"
    assert diff.gear_changes[0]["newName"] == "New Chest"
    labels = {row["label"] for row in diff.count_deltas}
    assert "Missing spells" in labels
    assert "Missing runes" in labels
    assert "Missing achievements" in labels
    assert "Missing ores" not in labels
    assert "Useful spells" not in labels
    assert "Missing collections" not in labels


def test_snapshot_cap_prunes_oldest() -> None:
    folder = snapshots_dir()
    for i in range(SNAPSHOT_CAP + 3):
        path = folder / f"snap{i:02d}.json"
        path.write_text("{}", encoding="utf-8")
    bundle = _bundle()
    save_team_snapshot(bundle)
    remaining = list(folder.glob("*.json"))
    assert len(remaining) <= SNAPSHOT_CAP


def test_html_embeds_report_diff_after_change(tmp_path: Path) -> None:
    bundle = _bundle()
    save_team_snapshot(bundle)
    persona = bundle.team.characters[0]
    chest = persona.slots.get("Chest")
    assert chest is not None
    persona.slots["Chest"] = replace(
        chest,
        name=chest.name + " Changed",
        item_id=int(chest.item_id or 0) + 1,
    )
    prepare_report_diff(bundle)
    assert bundle.report_diff is not None
    out = tmp_path / "diff.html"
    write_team_html(bundle, out)
    report = extract_report_json(out.read_text(encoding="utf-8"))
    assert report["reportDiff"]["hasChanges"] is True
    assert report["reportDiff"]["gearChanges"]
    assert "Changes since" in out.read_text(encoding="utf-8")


def test_skip_snapshot_does_not_write(tmp_path: Path) -> None:
    bundle = _bundle()
    write_bundle_reports(
        bundle,
        tmp_path / "solo.xlsx",
        write_excel=True,
        write_html=False,
        skip_snapshot=True,
    )
    assert not snapshot_path(bundle).is_file()
    assert team_snapshot_key(bundle)
    assert snapshots_dir().parent.name.startswith("eqgm-settings")
