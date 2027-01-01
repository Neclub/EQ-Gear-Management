"""Assemble all export data shared by Excel and HTML writers."""

from __future__ import annotations

import gc
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path

from inventory_parser.achievement_report import AchievementReport, build_achievement_report
from inventory_parser.character_column_order import (
    apply_character_column_order,
    reorder_unmade_entries,
)
from inventory_parser.team_report import TeamGearReport, build_team_report
from inventory_parser.missing_spells import split_input_paths
from inventory_parser.slots import SlotFilter
from inventory_parser.spell_report import SpellRuneReport, build_spell_rune_report
from inventory_parser.rune_inventory import RuneInventoryReport, build_rune_inventory_report
from inventory_parser.unmade_gear import (
    UnmadeGearEntry,
    attach_unmade_containers,
    build_unmade_gear_report,
)
from inventory_parser.useful_spells import (
    MissingUsefulSpellsReport,
    build_missing_useful_spells_report,
)
from inventory_parser.expansion_cap import (
    cap_achievement_report,
    cap_rune_inventory_report,
    cap_slot2_export,
    cap_spell_report,
    cap_type5_export,
    cap_type18_export,
    cap_unmade_entries,
    cap_useful_spells_report,
)
from inventory_parser.raid_bis.build import RaidBisExport, build_raid_bis_export
from inventory_parser.item_inspect import (
    ItemInspectExport,
    build_item_inspect_export,
    collect_equipped_aug_item_ids,
    collect_raid_bis_item_ids,
    collect_slot2_item_ids,
    collect_type5_item_ids,
)
from inventory_parser.slot2_augs.build import Slot2Export, build_slot2_export, report_progress
from inventory_parser.slot2_augs.chest_class import apply_resolved_classes_to_team
from inventory_parser.slot2_augs.eqresource_gear_tier import apply_resolved_gear_tiers_to_team
from inventory_parser.gear_mode import (
    DEFAULT_GEAR_MODE,
    bis_section_title,
    normalize_gear_mode,
)
from inventory_parser.target_expansion import (
    default_target_expansion,
    format_target_expansion_label,
    is_wip_expansion,
    normalize_target_expansion,
    raid_bis_config,
)
from inventory_parser.type5_augs.build import Type5Export, build_type5_export
from inventory_parser.type18_augs.build import Type18Export, build_type18_export


class ExportCancelled(Exception):
    """Raised when the user cancels an in-progress report generate."""


_cancel_event_var: ContextVar[threading.Event | None] = ContextVar(
    "eqgm_export_cancel", default=None
)


def check_export_cancelled() -> None:
    """Raise ExportCancelled when the active generate cancel event is set."""
    event = _cancel_event_var.get()
    if event is not None and event.is_set():
        raise ExportCancelled("Report generation cancelled.")


@dataclass
class ExportBundle:
    team: TeamGearReport
    spell_report: SpellRuneReport | None = None
    missing_useful_report: MissingUsefulSpellsReport | None = None
    achievement_report: AchievementReport | None = None
    unmade_entries: list[UnmadeGearEntry] = field(default_factory=list)
    rune_inventory_report: RuneInventoryReport | None = None
    warnings: list[str] = field(default_factory=list)
    slot_filter: SlotFilter = "all"
    slot2: Slot2Export | None = None
    type5: Type5Export | None = None
    type18: Type18Export | None = None
    raid_bis: RaidBisExport | None = None
    item_inspect: ItemInspectExport | None = None
    target_expansion: str = field(default_factory=default_target_expansion)
    gear_mode: str = DEFAULT_GEAR_MODE
    report_diff: object | None = None


def release_export_memory() -> None:
    """Drop large export allocations and encourage the GC to reclaim memory."""
    gc.collect()


def build_export_bundle(
    input_paths: list[Path],
    *,
    slot_filter: SlotFilter = "all",
    include_spells: bool = True,
    include_achievements: bool = True,
    include_slot2: bool = True,
    include_type5: bool = False,
    include_type18: bool = False,
    include_raid_bis: bool = False,
    include_item_cards: bool = False,
    include_anniversary: bool = False,
    target_expansion: str | None = None,
    gear_mode: str | None = None,
    session_weights: dict[str, float] | None = None,
    on_progress: Callable[[dict], None] | None = None,
    character_column_order: list[str] | None = None,
    cancel_event: threading.Event | None = None,
    **slot2_kwargs,
) -> ExportBundle:
    """Parse inputs and build reports for Excel/HTML export."""
    target = normalize_target_expansion(target_expansion)
    mode = normalize_gear_mode(gear_mode)
    from inventory_parser.excel_theme import excel_theme_context

    token = _cancel_event_var.set(cancel_event)
    try:
        check_export_cancelled()
        with excel_theme_context(target, mode):
            return _build_export_bundle_with_theme(
                input_paths,
                slot_filter=slot_filter,
                include_spells=include_spells,
                include_achievements=include_achievements,
                include_slot2=include_slot2,
                include_type5=include_type5,
                include_type18=include_type18,
                include_raid_bis=include_raid_bis,
                include_item_cards=include_item_cards,
                include_anniversary=include_anniversary,
                target=target,
                mode=mode,
                session_weights=session_weights,
                on_progress=on_progress,
                character_column_order=character_column_order,
                slot2_kwargs=slot2_kwargs,
            )
    finally:
        _cancel_event_var.reset(token)


def _build_export_bundle_with_theme(
    input_paths: list[Path],
    *,
    slot_filter: SlotFilter,
    include_spells: bool,
    include_achievements: bool,
    include_slot2: bool,
    include_type5: bool,
    include_type18: bool,
    include_raid_bis: bool,
    include_item_cards: bool,
    include_anniversary: bool,
    target: str,
    mode: str,
    session_weights: dict[str, float] | None,
    on_progress: Callable[[dict], None] | None,
    character_column_order: list[str] | None,
    slot2_kwargs: dict,
) -> ExportBundle:
    inventory_paths, spell_file_paths, achievement_file_paths = split_input_paths(input_paths)
    if not inventory_paths:
        raise ValueError(
            "No inventory files were provided. Add *-Inventory.txt files."
        )

    from inventory_parser.generate_log import submit_with_context, timed_stage

    check_export_cancelled()
    skip_prebuilt = bool(slot2_kwargs.pop("skip_prebuilt_cache", False))
    if not skip_prebuilt:
        from inventory_parser.prebuilt_cache import seed_prebuilt_cache

        def _seed_status(message: str) -> None:
            report_progress(on_progress, message, 0.0, 0.02, 1, 1)

        with timed_stage("prebuilt_cache"):
            seed_prebuilt_cache(on_status=_seed_status if on_progress else None)
        check_export_cancelled()

    fetch_chest_class = slot2_kwargs.get("fetch_chest_class", True)
    chest_class_overrides = slot2_kwargs.get("chest_class_overrides")

    def _item_progress(message: str, start: float, end: float):
        if on_progress is None:
            return None

        def _cb(done: int, total: int) -> None:
            label = message if total <= 0 else f"{message} ({done}/{total})"
            report_progress(on_progress, label, start, end, done, total or 1)

        return _cb

    with timed_stage("parse_team"):
        report = build_team_report(inventory_paths, spell_paths=spell_file_paths)
        if not report.characters:
            raise ValueError("No inventory files were parsed successfully.")
        apply_resolved_classes_to_team(
            report,
            overrides=chest_class_overrides,
            allow_network=bool(fetch_chest_class),
            on_progress=_item_progress("Resolving character classes…", 0.0, 0.04),
        )
        check_export_cancelled()

    fetch_eqr_gear_tiers = slot2_kwargs.pop("fetch_eqr_gear_tiers", True)
    eqr_gear_tier_html = slot2_kwargs.pop("eqr_gear_tier_html", None)
    with timed_stage("gear_tiers"):
        apply_resolved_gear_tiers_to_team(
            report,
            html_overrides=eqr_gear_tier_html,
            allow_network=bool(fetch_eqr_gear_tiers),
            on_progress=_item_progress("Fetching gear T-levels from EQ Resource…", 0.04, 0.16),
        )
        check_export_cancelled()

    apply_character_column_order(report, character_column_order)

    warnings = list(report.warnings)

    def _build_spells():
        with timed_stage("spells"):
            spell_report = None
            missing_useful_report = None
            spell_warnings: list[str] = []
            if include_spells:
                spell_report = cap_spell_report(
                    build_spell_rune_report(
                        report,
                        inventory_paths=inventory_paths,
                        extra_spell_paths=spell_file_paths,
                        gear_mode=mode,
                    ),
                    target,
                )
                if spell_report is not None:
                    spell_warnings.extend(spell_report.warnings)
                missing_useful_report = cap_useful_spells_report(
                    build_missing_useful_spells_report(
                        report,
                        inventory_paths=inventory_paths,
                        extra_spell_paths=spell_file_paths,
                        gear_mode=mode,
                    ),
                    target,
                )
                if missing_useful_report is not None:
                    spell_warnings.extend(missing_useful_report.warnings)
            return spell_report, missing_useful_report, spell_warnings

    def _build_achievements():
        with timed_stage("achievements"):
            achievement_report = None
            ach_warnings: list[str] = []
            if include_achievements:
                achievement_report = cap_achievement_report(
                    build_achievement_report(
                        report,
                        inventory_paths=inventory_paths,
                        extra_achievement_paths=achievement_file_paths,
                    ),
                    target,
                )
                if achievement_report is not None:
                    ach_warnings.extend(achievement_report.warnings)
            return achievement_report, ach_warnings

    def _build_unmade_and_runes():
        unmade_entries = reorder_unmade_entries(
            cap_unmade_entries(build_unmade_gear_report(report), target),
            report,
            character_column_order,
        )
        rune_inventory_report = cap_rune_inventory_report(
            build_rune_inventory_report(report),
            target,
        )
        return unmade_entries, rune_inventory_report

    with ThreadPoolExecutor(max_workers=3) as local_pool:
        spells_fut = submit_with_context(local_pool, _build_spells)
        ach_fut = submit_with_context(local_pool, _build_achievements)
        unmade_fut = submit_with_context(local_pool, _build_unmade_and_runes)
        spell_report, missing_useful_report, spell_warnings = spells_fut.result()
        achievement_report, ach_warnings = ach_fut.result()
        unmade_entries, rune_inventory_report = unmade_fut.result()
    warnings.extend(spell_warnings)
    warnings.extend(ach_warnings)
    check_export_cancelled()

    raid_bis_overrides = slot2_kwargs.pop("raid_bis_html_overrides", None)
    raid_bis_item_html = slot2_kwargs.pop("raid_bis_item_html", None)
    raid_bis_allow_network = slot2_kwargs.pop("raid_bis_allow_network", True)
    raid_bis_hydrate = slot2_kwargs.pop("raid_bis_hydrate", True)
    raid_bis_embed_icons = slot2_kwargs.pop("raid_bis_embed_icons", True)
    item_inspect_html = slot2_kwargs.pop("item_inspect_html_by_id", None)
    item_inspect_allow_network = slot2_kwargs.pop("item_inspect_allow_network", None)
    item_inspect_embed_icons = slot2_kwargs.pop("item_inspect_embed_icons", True)

    type5_socket_overrides = slot2_kwargs.pop("type5_socket_overrides", None)
    type5_slot_by_parent_id = slot2_kwargs.pop("type5_slot_by_parent_id", None)
    type5_eqr_aug_html_by_id = slot2_kwargs.pop("type5_eqr_aug_html_by_id", None)
    type5_fetch_eqr_augs = slot2_kwargs.pop("type5_fetch_eqr_augs", True)
    type5_catalog = slot2_kwargs.pop("type5_catalog", None)
    type5_catalog_html_by_page = slot2_kwargs.pop("type5_catalog_html_by_page", None)
    type5_catalog_item_html_by_id = slot2_kwargs.pop("type5_catalog_item_html_by_id", None)

    type18_html_by_page = slot2_kwargs.pop("type18_html_by_page", None)
    type19_html_overrides = slot2_kwargs.pop("type19_html_overrides", None)
    type18_item_html_by_id = slot2_kwargs.pop("type18_item_html_by_id", None)
    type18_allow_network = slot2_kwargs.pop("type18_allow_network", True)
    type18_catalog = slot2_kwargs.pop("type18_catalog", None)

    slot2 = None
    if include_slot2:
        with timed_stage("slot2"):
            slot2 = cap_slot2_export(
                build_slot2_export(
                    report,
                    include_anniversary=include_anniversary,
                    session_weights=session_weights,
                    target_expansion=target,
                    gear_mode=mode,
                    on_progress=on_progress,
                    **slot2_kwargs,
                ),
                target,
            )
        if slot2 is not None:
            warnings.extend(slot2.warnings)
        check_export_cancelled()

    type5 = None
    if include_type5:
        with timed_stage("type5"):
            type5 = cap_type5_export(
                build_type5_export(
                    report,
                    socket_overrides=type5_socket_overrides
                    or slot2_kwargs.get("socket_overrides"),
                    type5_slot_by_parent_id=type5_slot_by_parent_id,
                    eqr_aug_html_by_id=type5_eqr_aug_html_by_id
                    or slot2_kwargs.get("eqr_aug_html_by_id"),
                    fetch_eqr_augs=bool(type5_fetch_eqr_augs),
                    catalog=type5_catalog,
                    catalog_html_by_page=type5_catalog_html_by_page,
                    catalog_item_html_by_id=type5_catalog_item_html_by_id,
                    gear_mode=mode,
                    on_progress=on_progress,
                ),
                target,
            )
        if type5 is not None:
            warnings.extend(type5.warnings)
        check_export_cancelled()

    type18 = None
    if include_type18:
        from inventory_parser.parser import (
            collect_equipped_aug_locations,
            collect_owned_item_ids,
            collect_owned_item_names,
        )
        from inventory_parser.type18_augs.build import Type18Character

        type18_characters: list[Type18Character] = []
        type18_class_abbrs: list[str] = []
        for ch in report.characters:
            abbr = (ch.class_abbr or "").strip().upper()
            if not abbr:
                continue
            type18_class_abbrs.append(abbr)
            owned_ids: set[int] = set()
            owned_names: set[str] = set()
            equipped_by_id: dict[int, str] = {}
            equipped_by_name: dict[str, str] = {}
            if ch.inventory_data is not None:
                owned_ids = collect_owned_item_ids(ch.inventory_data)
                owned_names = collect_owned_item_names(ch.inventory_data)
                equipped_by_id, equipped_by_name = collect_equipped_aug_locations(
                    ch.inventory_data
                )
            type18_characters.append(
                Type18Character(
                    key=ch.persona_key,
                    name=ch.character,
                    display_name=ch.display_name,
                    class_abbr=abbr,
                    owned_ids=owned_ids,
                    owned_names=owned_names,
                    equipped_locations_by_id=equipped_by_id,
                    equipped_locations_by_name=equipped_by_name,
                )
            )
        with timed_stage("type18"):
            type18 = cap_type18_export(
                build_type18_export(
                    allow_network=bool(type18_allow_network),
                    type18_html_by_page=type18_html_by_page,
                    type19_html_overrides=type19_html_overrides,
                    item_html_by_id=type18_item_html_by_id,
                    catalog=type18_catalog,
                    class_abbrs=type18_class_abbrs,
                    characters=type18_characters,
                    target_expansion=target,
                    gear_mode=mode,
                    on_progress=on_progress,
                ),
                target,
            )
        warnings.extend(type18.warnings)
        check_export_cancelled()

    raid_bis = None
    if include_raid_bis:
        bis_cfg = raid_bis_config(target)
        section = bis_section_title(mode)
        if bis_cfg is None:
            label = format_target_expansion_label(target)
            if is_wip_expansion(target):
                warnings.append(f"{label} {section} not available yet.")
            else:
                warnings.append(f"{section} is not available for {label}.")
        else:
            with timed_stage("raid_bis"):
                raid_bis = build_raid_bis_export(
                    report,
                    on_progress=on_progress,
                    allow_network=bool(raid_bis_allow_network),
                    html_overrides=raid_bis_overrides,
                    item_html_by_id=raid_bis_item_html,
                    hydrate=bool(raid_bis_hydrate),
                    embed_icons=bool(raid_bis_embed_icons),
                    expansion=target,
                    gear_mode=mode,
                )
            warnings.extend(raid_bis.warnings)
        check_export_cancelled()

    unmade_entries = attach_unmade_containers(unmade_entries, raid_bis)

    item_inspect = None
    if include_item_cards:
        merged_item_html: dict[int, str] = {}
        if isinstance(raid_bis_item_html, dict):
            merged_item_html.update(raid_bis_item_html)
        if isinstance(item_inspect_html, dict):
            merged_item_html.update(item_inspect_html)
        allow_cards_network = raid_bis_allow_network if item_inspect_allow_network is None else bool(item_inspect_allow_network)
        extra_item_ids = collect_raid_bis_item_ids(raid_bis)
        seen_extra = set(extra_item_ids)
        for iid in (
            *collect_slot2_item_ids(slot2),
            *collect_type5_item_ids(type5),
            *collect_equipped_aug_item_ids(report),
        ):
            if iid not in seen_extra:
                seen_extra.add(iid)
                extra_item_ids.append(iid)
        with timed_stage("item_inspect"):
            item_inspect = build_item_inspect_export(
                report,
                raid_bis_icons=raid_bis.icon_data_uris if raid_bis is not None else None,
                item_html_by_id=merged_item_html or None,
                extra_item_ids=extra_item_ids,
                allow_network=allow_cards_network,
                on_progress=on_progress,
                embed_icons=bool(item_inspect_embed_icons),
            )
        check_export_cancelled()

    return ExportBundle(
        team=report,
        spell_report=spell_report,
        missing_useful_report=missing_useful_report,
        achievement_report=achievement_report,
        unmade_entries=unmade_entries,
        rune_inventory_report=rune_inventory_report,
        warnings=warnings,
        slot_filter=slot_filter,
        slot2=slot2,
        type5=type5,
        type18=type18,
        raid_bis=raid_bis,
        item_inspect=item_inspect,
        target_expansion=target,
        gear_mode=mode,
    )


def write_bundle_reports(
    bundle: ExportBundle,
    output_path: Path,
    *,
    write_excel: bool,
    write_html: bool,
    html_target: Path | None = None,
    skip_snapshot: bool = False,
) -> tuple[Path | None, Path | None]:
    """Write Excel and/or HTML for a completed bundle.

    When both formats are requested, the writers run concurrently. HTML is
    paired to the Excel path computed up front; if Excel falls back to an
    alternate filename, HTML is moved to keep the pair together.
    """
    from inventory_parser.excel_export import write_team_workbook
    from inventory_parser.generate_log import submit_with_context, timed_stage
    from inventory_parser.html_export import write_team_html
    from inventory_parser.output_paths import html_path_for_workbook

    from inventory_parser.report_diff import finalize_report_snapshot, prepare_report_diff

    output_path = Path(output_path)
    saved: Path | None = None
    html_saved: Path | None = None
    prepare_report_diff(bundle, skip_snapshot=skip_snapshot)

    def _write_excel() -> Path:
        with timed_stage("excel_write"):
            return write_team_workbook(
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

    def _write_html(target: Path) -> Path:
        with timed_stage("html_write"):
            return write_team_html(bundle, target)

    if write_excel and write_html:
        planned_html = html_path_for_workbook(output_path)
        with ThreadPoolExecutor(max_workers=2) as pool:
            excel_fut = submit_with_context(pool, _write_excel)
            html_fut = submit_with_context(pool, _write_html, planned_html)
            saved = excel_fut.result()
            html_saved = html_fut.result()
        paired_html = html_path_for_workbook(saved)
        if html_saved is not None and html_saved.resolve() != paired_html.resolve():
            paired_html.parent.mkdir(parents=True, exist_ok=True)
            if paired_html.exists():
                paired_html.unlink()
            html_saved.replace(paired_html)
            html_saved = paired_html
        finalize_report_snapshot(bundle, skip_snapshot=skip_snapshot)
        return saved, html_saved

    if write_excel:
        saved = _write_excel()
        finalize_report_snapshot(bundle, skip_snapshot=skip_snapshot)
        return saved, None

    if write_html:
        target = Path(html_target) if html_target is not None else html_path_for_workbook(output_path)
        html_saved = _write_html(target)
        finalize_report_snapshot(bundle, skip_snapshot=skip_snapshot)
        return None, html_saved

    return None, None
