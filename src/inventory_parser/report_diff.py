"""Cross-run team snapshot and progress diff for HTML reports."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from inventory_parser import character_column_order as _settings
from inventory_parser.export_bundle import ExportBundle

SNAPSHOT_DIRNAME = "report_snapshots"
SNAPSHOT_CAP = 20


@dataclass
class ReportDiff:
    previous_run_at: str
    gear_changes: list[dict] = field(default_factory=list)
    count_deltas: list[dict] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return bool(self.gear_changes or self.count_deltas)

    def to_dict(self) -> dict:
        return {
            "previousRunAt": self.previous_run_at,
            "hasChanges": self.has_changes,
            "gearChanges": list(self.gear_changes),
            "countDeltas": list(self.count_deltas),
        }


def snapshots_dir() -> Path:
    path = _settings.settings_path().parent / SNAPSHOT_DIRNAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def team_snapshot_key(bundle: ExportBundle) -> str:
    payload = {
        "personas": sorted(ch.persona_key for ch in bundle.team.characters),
        "targetExpansion": bundle.target_expansion,
        "gearMode": bundle.gear_mode,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def snapshot_path(bundle: ExportBundle) -> Path:
    return snapshots_dir() / f"{team_snapshot_key(bundle)}.json"


def build_team_snapshot(bundle: ExportBundle) -> dict:
    personas: dict[str, dict] = {}
    spell_counts = _counts_by_persona(
        getattr(bundle.spell_report, "entries", None),
        "persona_key",
    )
    useful_counts = _counts_by_persona(
        getattr(bundle.missing_useful_report, "entries", None),
        "persona_key",
    )
    rune_totals = _rune_missing_totals(bundle)
    collection_counts = _achievement_counts(bundle, "missing_collections")
    achievement_totals = _missing_achievement_totals(bundle)
    ore_totals = _ore_totals(bundle)

    for character in bundle.team.characters:
        equipped = {}
        for slot, item in (character.slots or {}).items():
            equipped[slot] = {
                "itemId": int(getattr(item, "item_id", 0) or 0),
                "name": str(getattr(item, "name", "") or ""),
                "tierCode": str(getattr(item, "resolved_tier", "") or ""),
            }
        key = character.persona_key
        personas[key] = {
            "displayName": character.display_name,
            "equipped": equipped,
            "missingSpellCount": int(spell_counts.get(key, 0)),
            "missingUsefulSpellCount": int(useful_counts.get(key, 0)),
            "missingRuneTotal": int(rune_totals.get(key, 0)),
            "missingCollectionCount": int(collection_counts.get(character.character, 0)),
            "missingAchievementTotal": int(
                achievement_totals.get(character.character, 0)
            ),
            "missingOreTotal": int(ore_totals.get(character.display_name, 0)),
        }
    return {
        "savedAt": datetime.now(timezone.utc).isoformat(),
        "targetExpansion": bundle.target_expansion,
        "gearMode": bundle.gear_mode,
        "personas": personas,
    }


def load_snapshot(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def save_team_snapshot(bundle: ExportBundle) -> Path:
    path = snapshot_path(bundle)
    payload = build_team_snapshot(bundle)
    tmp = path.with_name(f"{path.name}.tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    tmp.replace(path)
    _prune_snapshots()
    return path


def diff_against_previous(bundle: ExportBundle) -> ReportDiff | None:
    previous = load_snapshot(snapshot_path(bundle))
    if previous is None:
        return None
    current = build_team_snapshot(bundle)
    return compare_snapshots(previous, current)


def compare_snapshots(previous: dict, current: dict) -> ReportDiff | None:
    prev_personas = previous.get("personas") if isinstance(previous.get("personas"), dict) else {}
    curr_personas = current.get("personas") if isinstance(current.get("personas"), dict) else {}
    gear_changes: list[dict] = []
    count_deltas: list[dict] = []
    keys = sorted(set(prev_personas) | set(curr_personas))
    count_fields = (
        ("missingSpellCount", "Missing spells"),
        ("missingUsefulSpellCount", "Useful spells"),
        ("missingRuneTotal", "Missing runes"),
        ("missingCollectionCount", "Missing collections"),
        ("missingAchievementTotal", "Missing achievements"),
        ("missingOreTotal", "Missing ores"),
    )
    for key in keys:
        prev = prev_personas.get(key) if isinstance(prev_personas.get(key), dict) else {}
        curr = curr_personas.get(key) if isinstance(curr_personas.get(key), dict) else {}
        display = str(curr.get("displayName") or prev.get("displayName") or key)
        prev_eq = prev.get("equipped") if isinstance(prev.get("equipped"), dict) else {}
        curr_eq = curr.get("equipped") if isinstance(curr.get("equipped"), dict) else {}
        for slot in sorted(set(prev_eq) | set(curr_eq)):
            old = prev_eq.get(slot) if isinstance(prev_eq.get(slot), dict) else {}
            new = curr_eq.get(slot) if isinstance(curr_eq.get(slot), dict) else {}
            old_name = str(old.get("name") or "")
            new_name = str(new.get("name") or "")
            old_id = int(old.get("itemId") or 0)
            new_id = int(new.get("itemId") or 0)
            if old_name == new_name and old_id == new_id:
                continue
            gear_changes.append(
                {
                    "character": display,
                    "slot": slot,
                    "oldName": old_name,
                    "newName": new_name,
                    "oldTier": str(old.get("tierCode") or ""),
                    "newTier": str(new.get("tierCode") or ""),
                    "tierUpgrade": _tier_upgrade(
                        str(old.get("tierCode") or ""),
                        str(new.get("tierCode") or ""),
                    ),
                }
            )
        for field_name, label in count_fields:
            old_n = int(prev.get(field_name) or 0)
            new_n = int(curr.get(field_name) or 0)
            if old_n == new_n:
                continue
            count_deltas.append(
                {
                    "character": display,
                    "label": label,
                    "old": old_n,
                    "new": new_n,
                    "delta": new_n - old_n,
                }
            )
    if not gear_changes and not count_deltas:
        return None
    previous_at = str(previous.get("savedAt") or "")
    return ReportDiff(
        previous_run_at=previous_at,
        gear_changes=gear_changes,
        count_deltas=count_deltas,
    )


def prepare_report_diff(bundle: ExportBundle, *, skip_snapshot: bool = False) -> None:
    if skip_snapshot:
        bundle.report_diff = None
        return
    bundle.report_diff = diff_against_previous(bundle)


def finalize_report_snapshot(bundle: ExportBundle, *, skip_snapshot: bool = False) -> None:
    if skip_snapshot:
        return
    save_team_snapshot(bundle)


def _prune_snapshots() -> None:
    folder = snapshots_dir()
    files = sorted(
        (p for p in folder.glob("*.json") if p.is_file()),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for stale in files[SNAPSHOT_CAP:]:
        try:
            stale.unlink()
        except OSError:
            pass


def _counts_by_persona(entries: object, attr: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    if not entries:
        return counts
    for entry in entries:
        key = str(getattr(entry, attr, "") or "")
        if not key:
            continue
        counts[key] = counts.get(key, 0) + 1
    return counts


def _rune_missing_totals(bundle: ExportBundle) -> dict[str, int]:
    report = bundle.spell_report
    totals: dict[str, int] = {}
    if report is None:
        return totals
    for entry in report.entries:
        if not str(getattr(entry, "rune_tier", "") or "").strip():
            continue
        key = entry.persona_key
        totals[key] = totals.get(key, 0) + 1
    return totals


def _achievement_counts(bundle: ExportBundle, attr: str) -> dict[str, int]:
    report = bundle.achievement_report
    counts: dict[str, int] = {}
    if report is None:
        return counts
    for row in getattr(report, attr, []) or []:
        name = str(getattr(row, "character", "") or "")
        if not name:
            continue
        counts[name] = counts.get(name, 0) + 1
    return counts


def _missing_achievement_totals(bundle: ExportBundle) -> dict[str, int]:
    report = bundle.achievement_report
    totals: dict[str, int] = {}
    if report is None:
        return totals
    for attr in (
        "raid_achievements",
        "quests",
        "hunters",
        "slayer",
        "heroic_aas",
    ):
        for row in getattr(report, attr, []) or []:
            name = str(getattr(row, "character", "") or "")
            if not name:
                continue
            totals[name] = totals.get(name, 0) + 1
    return totals


def _ore_totals(bundle: ExportBundle) -> dict[str, int]:
    raid_bis = bundle.raid_bis
    if raid_bis is None or getattr(raid_bis, "gear_mode", "raid") != "raid":
        return {}
    try:
        from inventory_parser.raid_bis.ore_needs import build_ore_needs_matrix

        matrix = build_ore_needs_matrix(raid_bis)
    except Exception:
        return {}
    return {
        name: int(total)
        for name, total in zip(matrix.characters, matrix.totals)
    }


def _tier_upgrade(old: str, new: str) -> bool:
    from inventory_parser.gear_tiers import UNKNOWN_TIER_LABEL, tier_rank

    if not new or old == new:
        return False
    new_rank = tier_rank(new)
    if new_rank is None:
        return False
    if not old or old == UNKNOWN_TIER_LABEL:
        return True
    old_rank = tier_rank(old)
    if old_rank is None:
        return False
    return new_rank > old_rank
