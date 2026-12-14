from __future__ import annotations

import argparse
import sys
import time
import traceback
from pathlib import Path

from inventory_parser import APP_NAME_SHORT, __version__
from inventory_parser.generate_log import fetch_recording, write_last_report_log
from inventory_parser.team_report import (
    discover_input_files,
)
from inventory_parser.excel_export import write_team_workbook
from inventory_parser.export_bundle import build_export_bundle, release_export_memory
from inventory_parser.html_export import write_team_html
from inventory_parser.output_paths import html_path_for_workbook
from inventory_parser.slots import SlotFilter
from inventory_parser.gear_mode import normalize_gear_mode, saved_gear_mode
from inventory_parser.target_expansion import (
    default_target_expansion,
    normalize_target_expansion,
)


def generate_workbook(
    input_paths: list[Path],
    output_path: Path,
    *,
    slot_filter: SlotFilter = "all",
    include_spells: bool = True,
    include_achievements: bool = True,
    include_slot2: bool = True,
    include_type5: bool = True,
    include_type18: bool = True,
    include_raid_bis: bool = True,
    include_anniversary: bool = False,
    target_expansion: str | None = None,
    gear_mode: str | None = None,
    also_html: bool = False,
    character_column_order: list[str] | None = None,
    **bundle_kwargs,
) -> tuple[Path, list[str], Path | None]:
    """Parse inventories and write the team inventory Excel file."""
    started = time.perf_counter()
    target = normalize_target_expansion(target_expansion)
    mode = normalize_gear_mode(gear_mode)
    from inventory_parser.target_expansion import shows_aug_options

    if not shows_aug_options(target):
        include_anniversary = False
    config = {
        "paths": [str(path) for path in input_paths],
        "outputPath": str(output_path),
        "slotFilter": slot_filter,
        "includeSpells": include_spells,
        "includeAchievements": include_achievements,
        "includeSlot2": include_slot2,
        "includeType5": include_type5,
        "includeType18": include_type18,
        "includeRaidBis": include_raid_bis,
        "includeAnniversary": include_anniversary,
        "targetExpansion": target,
        "gearMode": mode,
        "outputFormat": "both" if also_html else "excel",
        "characterColumnOrder": list(character_column_order or []),
    }
    result: dict | None = None
    traceback_text: str | None = None
    with fetch_recording() as recorder:
        try:
            bundle = build_export_bundle(
                input_paths,
                slot_filter=slot_filter,
                include_spells=include_spells,
                include_achievements=include_achievements,
                include_slot2=include_slot2,
                include_type5=include_type5,
                include_type18=include_type18,
                include_raid_bis=include_raid_bis,
                include_anniversary=include_anniversary,
                target_expansion=target,
                gear_mode=mode,
                character_column_order=character_column_order,
                include_item_cards=also_html,
                **bundle_kwargs,
            )
            warnings = list(bundle.warnings)
            try:
                saved = write_team_workbook(
                    bundle.team,
                    output_path,
                    slot_filter=bundle.slot_filter,
                    spell_report=bundle.spell_report,
                    missing_useful_report=bundle.missing_useful_report,
                    rune_inventory_report=bundle.rune_inventory_report,
                    achievement_report=bundle.achievement_report,
                    unmade_entries=bundle.unmade_entries,
                    slot2=bundle.slot2,
                    type5=bundle.type5,
                    type18=bundle.type18,
                    raid_bis=bundle.raid_bis,
                    target_expansion=bundle.target_expansion,
                    gear_mode=bundle.gear_mode,
                )
                html_saved = None
                if also_html:
                    html_saved = write_team_html(bundle, html_path_for_workbook(saved))
                result = {
                    "ok": True,
                    "xlsx": str(saved),
                    "html": str(html_saved) if html_saved is not None else None,
                    "warnings": warnings,
                    "characterCount": len(bundle.team.characters),
                }
                return saved, warnings, html_saved
            finally:
                del bundle
                release_export_memory()
        except Exception:
            traceback_text = traceback.format_exc()
            raise
        finally:
            elapsed = round(time.perf_counter() - started, 1)
            if result is not None:
                result = {**result, "elapsedSeconds": elapsed}
            write_last_report_log(
                source="cli",
                config=config,
                result=result,
                traceback_text=traceback_text,
                elapsed_seconds=elapsed,
                fetch_snapshot=recorder.snapshot(),
            )


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="EQ Gear Management (EQGM) — team inventory Excel from EverQuest *-Inventory.txt files.",
        prog=APP_NAME_SHORT.lower(),
    )
    p.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    p.add_argument(
        "inventories",
        nargs="*",
        type=Path,
        help="Inventory file(s). If omitted, use --folder.",
    )
    p.add_argument(
        "--folder",
        type=Path,
        help="Folder containing *-Inventory.txt files (used when no files are listed)",
    )
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        required=True,
        help="Output .xlsx path",
    )
    p.add_argument(
        "--slots",
        choices=("all", "visible", "non_visible"),
        default="all",
        help="Which slots to include (default: all, sorted visible then non-visible)",
    )
    p.add_argument(
        "--no-spells",
        action="store_true",
        help="Skip Missing Runes and Missing Spells tabs even if *-MissingSpells.txt files are found",
    )
    p.add_argument(
        "--no-achievements",
        action="store_true",
        help="Skip Missing Collections and Achievement Summary tabs even if *-Achievements.txt files are found",
    )
    slot2 = p.add_mutually_exclusive_group()
    slot2.add_argument(
        "--slot2",
        dest="include_slot2",
        action="store_true",
        default=True,
        help="Include Type 7/8 aug sheets (default)",
    )
    slot2.add_argument(
        "--no-slot2",
        dest="include_slot2",
        action="store_false",
        help="Skip Type 7/8 aug sheets and network catalog fetch",
    )
    type5 = p.add_mutually_exclusive_group()
    type5.add_argument(
        "--type5",
        dest="include_type5",
        action="store_true",
        default=True,
        help="Include Type 5 aug sheet (default)",
    )
    type5.add_argument(
        "--no-type5",
        dest="include_type5",
        action="store_false",
        help="Skip Type 5 aug sheet and socket/stat lookups",
    )
    type18 = p.add_mutually_exclusive_group()
    type18.add_argument(
        "--type18",
        dest="include_type18",
        action="store_true",
        default=True,
        help="Include Type 18/19 aug catalog sheet (default)",
    )
    type18.add_argument(
        "--no-type18",
        dest="include_type18",
        action="store_false",
        help="Skip Type 18/19 aug catalog and network fetch",
    )
    raid_bis = p.add_mutually_exclusive_group()
    raid_bis.add_argument(
        "--raid-bis",
        dest="include_raid_bis",
        action="store_true",
        default=True,
        help="Include Raid BiS sheet (default)",
    )
    raid_bis.add_argument(
        "--no-raid-bis",
        dest="include_raid_bis",
        action="store_false",
        help="Skip Raid BiS sheet and network catalog fetch",
    )
    p.add_argument(
        "--include-anniversary",
        action="store_true",
        help="Include Gem of Distant Echoes anniversary augs in Type 7/8 recommendations",
    )
    p.add_argument(
        "--expansion",
        "--target-expansion",
        dest="target_expansion",
        default=None,
        help=(
            "Cap report content to this expansion and older "
            f"(default: {default_target_expansion()})"
        ),
    )
    p.add_argument(
        "--gear-mode",
        dest="gear_mode",
        choices=("raid", "group", "f2p"),
        default=None,
        help=(
            "BiS catalog: raid, group, or f2p (group without Prestige); "
            "default is the last saved Gear option (raid if unset)"
        ),
    )
    p.add_argument(
        "--also-html",
        action="store_true",
        help="Also write an interactive HTML report next to the Excel file (same name, .html)",
    )
    args = p.parse_args(argv)

    paths: list[Path] = list(args.inventories)
    if args.folder:
        paths.extend(discover_input_files(args.folder))
    paths = [p.resolve() for p in paths]
    if not paths:
        print("Provide inventory file(s) or --folder.", file=sys.stderr)
        return 2

    try:
        saved, warnings, html_saved = generate_workbook(
            paths,
            args.output,
            slot_filter=args.slots,
            include_spells=not args.no_spells,
            include_achievements=not args.no_achievements,
            include_slot2=args.include_slot2,
            include_type5=args.include_type5,
            include_type18=args.include_type18,
            include_raid_bis=args.include_raid_bis,
            include_anniversary=args.include_anniversary,
            target_expansion=args.target_expansion,
            gear_mode=args.gear_mode if args.gear_mode is not None else saved_gear_mode(),
            also_html=args.also_html,
        )
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1

    for w in warnings:
        print(w, file=sys.stderr)
    print(f"{APP_NAME_SHORT.lower()} {__version__} — saved: {saved}", file=sys.stderr)
    if html_saved is not None:
        print(f"{APP_NAME_SHORT.lower()} {__version__} — saved: {html_saved}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
