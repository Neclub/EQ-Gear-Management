"""Python API exposed to the HTML GUI via pywebview."""

from __future__ import annotations

import json
import os
import re
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

import webview

from inventory_parser import __version__
from inventory_parser.achievement_files import collect_achievement_paths
from inventory_parser.app_updates import check_for_updates as fetch_app_updates
from inventory_parser.app_updates import download_and_launch_installer
from inventory_parser.appearance import save_gui_theme, saved_gui_theme, theme_choices
from inventory_parser.character_column_order import (
    ColumnRosterEntry,
    build_column_roster,
    normalize_output_format,
    paths_for_roster_removal,
    reset_tier_colors,
    save_character_column_order,
    save_eq_folder,
    save_output_format,
    save_tier_color,
    saved_character_column_order,
    saved_eq_folder,
    saved_output_format,
    tier_colors_are_custom,
)
from inventory_parser.gear_mode import (
    default_gear_mode,
    normalize_gear_mode,
    save_gear_mode,
    saved_gear_mode,
)
from inventory_parser.target_expansion import (
    default_target_expansion,
    dropdown_payload,
    normalize_target_expansion,
    save_target_expansion,
    saved_target_expansion,
)
from inventory_parser.eq_servers import server_display_name
from inventory_parser.excel_theme import (
    set_active_gear_mode,
    set_active_target_expansion,
    tier_legend_entries,
)
from inventory_parser.export_bundle import (
    build_export_bundle,
    release_export_memory,
    write_bundle_reports,
)
from inventory_parser.generate_log import (
    fetch_recording,
    last_report_log_path,
    write_last_report_log,
)
from inventory_parser.slot2_augs.build import report_progress
from inventory_parser.slot2_augs.weights import default_class_weights, sanitize_weight_map
from inventory_parser.missing_spells import (
    bindings_include_personas,
    discover_persona_bindings,
    split_input_paths,
)
from inventory_parser.output_paths import (
    apply_default_export_filename,
    default_export_prefix_from_input_paths,
    html_path_for_workbook,
    output_directory_from_current,
    team_inventory_path,
)
from inventory_parser.slots import NON_VISIBLE_SLOTS, VISIBLE_SLOTS, SlotFilter
from inventory_parser.team_report import FolderCharacterChoice, discover_folder_character_choices
from inventory_parser.web_bridge import (
    DEFAULT_WINDOW_WIDTH,
    eq_logo_data_uri,
    file_url,
)

PRODUCT_WEBSITE_URL = "https://neclub.github.io/EQ-Gear-Management/"
PRODUCT_MANUAL_URL = "https://neclub.github.io/EQ-Gear-Management/manual.html"

_HOME_PATH = str(Path.home())
_HOME_PATH_RE = re.compile(re.escape(_HOME_PATH), re.IGNORECASE) if _HOME_PATH else None


def _downloads_dir() -> Path:
    return Path.home() / "Downloads"


def _first_dialog_selection(result: object) -> str | None:
    """pywebview dialogs return a tuple/list of paths, or None if cancelled."""
    if result is None or result is False:
        return None
    if isinstance(result, (list, tuple)):
        if not result:
            return None
        first = result[0]
    else:
        first = result
    if first is None or first is False:
        return None
    text = str(first).strip()
    return text or None


def _public_error_message(exc: BaseException) -> str:
    """User-facing error text without home-directory paths or tracebacks."""
    text = str(exc).strip() or type(exc).__name__
    if _HOME_PATH_RE is not None and _HOME_PATH:
        text = _HOME_PATH_RE.sub("~", text)
    return text


def _gui_error_payload(exc: BaseException) -> dict:
    return {"ok": False, "error": _public_error_message(exc)}


def _native_hwnd(window) -> int | None:
    native = getattr(window, "native", None)
    if native is None:
        return None
    handle = getattr(native, "Handle", None)
    if handle is None:
        return None
    try:
        return int(handle)
    except (TypeError, ValueError):
        return None


def _work_area_for_hwnd(hwnd: int | None) -> tuple[int, int, int, int]:
    """Monitor work area (left, top, right, bottom), excluding the taskbar."""
    try:
        import ctypes
        from ctypes import wintypes

        class RECT(ctypes.Structure):
            _fields_ = [
                ("left", wintypes.LONG),
                ("top", wintypes.LONG),
                ("right", wintypes.LONG),
                ("bottom", wintypes.LONG),
            ]

        class MONITORINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.DWORD),
                ("rcMonitor", RECT),
                ("rcWork", RECT),
                ("dwFlags", wintypes.DWORD),
            ]

        user32 = ctypes.windll.user32
        MONITOR_DEFAULTTONEAREST = 2
        if hwnd:
            monitor = user32.MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST)
        else:
            point = wintypes.POINT(0, 0)
            monitor = user32.MonitorFromPoint(point, MONITOR_DEFAULTTONEAREST)
        info = MONITORINFO()
        info.cbSize = ctypes.sizeof(MONITORINFO)
        if not user32.GetMonitorInfoW(monitor, ctypes.byref(info)):
            raise OSError("GetMonitorInfoW failed")
        work = info.rcWork
        return int(work.left), int(work.top), int(work.right), int(work.bottom)
    except Exception:
        screens = getattr(webview, "screens", None) or []
        if screens:
            screen = screens[0]
            return 0, 0, int(screen.width), max(640, int(screen.height) - 48)
        return 0, 0, 1920, 1040


def _freshness_fields(paths: list[Path]) -> dict:
    from inventory_parser.team_report import dump_freshness

    info = dump_freshness(paths)
    return {
        "oldestDays": info["oldestDays"],
        "newestIso": info["newestIso"],
        "isStale": info["isStale"],
        "ageLabel": info["ageLabel"],
        "modifiedLabel": info["modifiedLabel"],
    }


def _roster_entry_dict(entry: ColumnRosterEntry, freshness: dict | None = None) -> dict:
    payload = {
        "personaKey": entry.persona_key,
        "displayName": entry.display_name,
        "character": entry.character,
        "server": entry.server,
        "classAbbr": entry.class_abbr,
    }
    if freshness:
        payload.update(freshness)
    return payload


def _choice_summary(choice: FolderCharacterChoice) -> str:
    parts: list[str] = []
    if choice.inventory_paths:
        n = len(choice.inventory_paths)
        parts.append(f"{n} inventory" if n != 1 else "1 inventory")
    if choice.spell_paths:
        n = len(choice.spell_paths)
        parts.append(f"{n} MissingSpells" if n != 1 else "1 MissingSpells")
    if choice.achievement_paths:
        n = len(choice.achievement_paths)
        parts.append(f"{n} Achievements" if n != 1 else "1 Achievements")
    return ", ".join(parts) if parts else "No files"


def _class_abbr_from_choice(choice: FolderCharacterChoice) -> str | None:
    from inventory_parser.missing_spells import parse_missing_spells_filename

    for path in choice.spell_paths:
        parsed = parse_missing_spells_filename(path)
        if parsed is not None:
            return parsed[2]
    return None


def _choice_dict(choice: FolderCharacterChoice) -> dict:
    class_abbr = _class_abbr_from_choice(choice)
    return {
        "character": choice.character,
        "server": choice.server,
        "serverDisplay": server_display_name(choice.server),
        "classAbbr": class_abbr,
        "inventoryCount": len(choice.inventory_paths),
        "spellCount": len(choice.spell_paths),
        "achievementCount": len(choice.achievement_paths),
        "summary": _choice_summary(choice),
        "paths": [str(p) for p in choice.paths],
        **_freshness_fields(list(choice.inventory_paths) or list(choice.paths)),
    }


class WebApi:
    """JS-callable API for the HTML setup and report viewer."""

    # Cap webview progress round-trips (~10/s). Cache-hit loops can emit hundreds
    # of ticks; the CLI never uses this callback.
    _PROGRESS_MIN_INTERVAL_S = 0.1

    def __init__(self) -> None:
        self._window: webview.Window | None = None
        self._progress_lock = threading.Lock()
        self._progress_pending: dict | None = None
        self._progress_last_sent = 0.0
        self._generate_lock = threading.Lock()
        self._generating = False
        self._cancel_event = threading.Event()

    def bind_window(self, window: webview.Window) -> None:
        self._window = window

    def fit_window(self, min_width: int = 0, min_height: int = 0) -> dict:
        """Grow the GUI window so content stays visible within the work area."""
        window = self._window
        if window is None:
            return {"ok": False}
        if getattr(window, "maximized", False) or getattr(window, "fullscreen", False):
            return {"ok": True, "skipped": True}
        hwnd = _native_hwnd(window)
        left, top, right, bottom = _work_area_for_hwnd(hwnd)
        max_w = max(DEFAULT_WINDOW_WIDTH, right - left)
        max_h = max(640, bottom - top)
        width = min(max(DEFAULT_WINDOW_WIDTH, int(min_width or 0)), max_w)
        height = min(max(640, int(min_height or 0)), max_h)
        window.resize(width, height)
        x = int(getattr(window, "x", 0) or 0)
        y = int(getattr(window, "y", 0) or 0)
        if x + width > right:
            x = right - width
        if y + height > bottom:
            y = bottom - height
        if x < left:
            x = left
        if y < top:
            y = top
        try:
            window.move(x, y)
        except Exception:
            # pywebview may reject move while the window is closing or minimized.
            pass
        return {"ok": True, "width": width, "height": height, "x": x, "y": y}

    def start_window_drag(self) -> dict:
        """Begin a native title-bar drag from the custom header or modal."""
        window = self._window
        if window is None:
            return {"ok": False}
        if getattr(window, "maximized", False) or getattr(window, "fullscreen", False):
            return {"ok": True, "skipped": True}
        hwnd = _native_hwnd(window)
        if not hwnd:
            return {"ok": False}
        try:
            import ctypes

            user32 = ctypes.windll.user32
            WM_NCLBUTTONDOWN = 0x00A1
            HTCAPTION = 2
            user32.ReleaseCapture()
            user32.SendMessageW(hwnd, WM_NCLBUTTONDOWN, HTCAPTION, 0)
            return {"ok": True}
        except Exception:
            return {"ok": False}

    def get_version(self) -> dict:
        return {
            "version": __version__,
            "logoDataUri": eq_logo_data_uri(),
            "websiteUrl": PRODUCT_WEBSITE_URL,
            "manualUrl": PRODUCT_MANUAL_URL,
        }

    def check_for_updates(self) -> dict:
        return fetch_app_updates()

    def clear_cache(self) -> dict:
        from inventory_parser.slot2_augs.paths import clear_disk_caches

        return clear_disk_caches()

    def open_last_report_log(self) -> dict:
        """Open last_report.log in the system default text editor."""
        path = last_report_log_path()
        if not path.is_file():
            return {
                "ok": False,
                "error": (
                    "No last_report.log yet. Generate a report first; "
                    "the log is written under %LOCALAPPDATA%\\EQGM\\."
                ),
            }
        try:
            if sys.platform == "win32":
                os.startfile(str(path))  # noqa: S606 — open log in default viewer
            else:
                webbrowser.open(file_url(path.resolve()))
        except OSError as exc:
            return {"ok": False, "error": f"Could not open log: {exc}"}
        return {"ok": True, "path": str(path)}

    def open_website(self) -> dict:
        webbrowser.open(PRODUCT_WEBSITE_URL)
        return {"ok": True, "url": PRODUCT_WEBSITE_URL}

    def open_user_manual(self) -> dict:
        webbrowser.open(PRODUCT_MANUAL_URL)
        return {"ok": True, "url": PRODUCT_MANUAL_URL}

    def apply_update(self, url: str) -> dict:
        """Download the GitHub installer, launch it, then close EQGM on success."""
        result = download_and_launch_installer(url)
        if not result.get("ok"):
            return result
        window = self._window
        if window is not None:
            try:
                window.destroy()
            except Exception:
                pass
        return result

    def open_update_download(self, url: str) -> dict:
        """Deprecated alias kept for older GUI bundles; prefer apply_update."""
        return self.apply_update(url)

    def get_gui_prefs(self) -> dict:
        return {
            "outputFormat": saved_output_format(),
            "lastEqFolder": saved_eq_folder(),
            "guiTheme": saved_gui_theme(),
            "themes": theme_choices(),
            "expansions": dropdown_payload(),
            "defaultTargetExpansion": default_target_expansion(),
            "targetExpansion": saved_target_expansion(),
            "defaultGearMode": default_gear_mode(),
            "gearMode": saved_gear_mode(),
        }

    def set_output_format(self, value: str) -> dict:
        return {"outputFormat": save_output_format(value)}

    def set_gui_theme(self, value: str) -> dict:
        return {"guiTheme": save_gui_theme(value)}

    def set_target_expansion(self, value: str) -> dict:
        return {"targetExpansion": save_target_expansion(value)}

    def set_gear_mode(self, value: str) -> dict:
        return {"gearMode": save_gear_mode(value)}

    def get_class_weight_defaults(
        self, class_abbr: str | None = None, profile: str | None = None
    ) -> dict:
        """Return Head-slot default weights for Advanced Slot2 options."""
        return default_class_weights(class_abbr, profile=profile)

    def pick_folder(self) -> str | None:
        window = self._window
        if window is None:
            return None
        kwargs: dict = {}
        start = saved_eq_folder()
        if start:
            kwargs["directory"] = start
        result = window.create_file_dialog(webview.FileDialog.FOLDER, **kwargs)
        selected = _first_dialog_selection(result)
        if not selected:
            return None
        folder = str(Path(selected).resolve())
        save_eq_folder(folder)
        return folder

    def pick_output_folder(self, current: str = "") -> str | None:
        """Choose a destination folder; the export filename is applied separately."""
        window = self._window
        if window is None:
            return None
        kwargs: dict = {}
        start = output_directory_from_current(current, default=_downloads_dir())
        if start.is_dir():
            kwargs["directory"] = str(start)
        result = window.create_file_dialog(webview.FileDialog.FOLDER, **kwargs)
        selected = _first_dialog_selection(result)
        if not selected:
            return None
        return str(Path(selected).resolve())

    def discover_folder_choices(self, folder: str) -> dict:
        folder_path = Path(folder)
        choices = discover_folder_character_choices(folder_path)
        servers = sorted({c.server for c in choices}, key=str.casefold)
        return {
            "folder": str(folder_path),
            "choices": [_choice_dict(c) for c in choices],
            "servers": [
                {"slug": slug, "label": server_display_name(slug)} for slug in servers
            ],
        }

    def split_paths(self, paths: list[str]) -> dict:
        inv, spells, achievements = split_input_paths([Path(p) for p in paths])
        return {
            "inventory": [str(p) for p in inv],
            "spells": [str(p) for p in spells],
            "achievements": [str(p) for p in achievements],
        }

    def build_roster(self, paths: list[str]) -> list[dict]:
        from inventory_parser.parser import parse_character_from_filename

        entries = build_column_roster(paths, saved_character_column_order())
        inv_paths, _, _ = split_input_paths([Path(p) for p in paths])
        by_char: dict[tuple[str, str], list[Path]] = {}
        for inv in inv_paths:
            character, server = parse_character_from_filename(inv)
            by_char.setdefault((character.casefold(), server.casefold()), []).append(inv)
        out: list[dict] = []
        for entry in entries:
            key = (entry.character.casefold(), entry.server.casefold())
            out.append(_roster_entry_dict(entry, _freshness_fields(by_char.get(key) or [])))
        return out

    def save_roster_order(self, persona_keys: list[str]) -> None:
        save_character_column_order(persona_keys)

    def paths_for_removal(
        self,
        removing_keys: list[str],
        roster: list[dict],
        paths: list[str],
    ) -> list[str]:
        removing = [
            ColumnRosterEntry(
                persona_key=e["personaKey"],
                display_name=e["displayName"],
                character=e["character"],
                server=e["server"],
                class_abbr=e.get("classAbbr"),
            )
            for e in roster
            if e["personaKey"] in removing_keys
        ]
        full_roster = [
            ColumnRosterEntry(
                persona_key=e["personaKey"],
                display_name=e["displayName"],
                character=e["character"],
                server=e["server"],
                class_abbr=e.get("classAbbr"),
            )
            for e in roster
        ]
        drop = paths_for_roster_removal(removing, full_roster, paths)
        return sorted(drop)

    def spell_bindings(self, paths: list[str]) -> dict:
        inv, spells, _ = split_input_paths([Path(p) for p in paths])
        discovery = discover_persona_bindings(inv, spell_paths=spells or None)
        spell_count = sum(1 for b in discovery.bindings if b.spell_path)
        return {
            "hasSpells": bool(spell_count),
            "spellCount": spell_count,
            "usePersonaLabel": bindings_include_personas(discovery.bindings),
            "warnings": list(discovery.warnings),
        }

    def achievement_info(self, paths: list[str]) -> dict:
        inv, _, achievements = split_input_paths([Path(p) for p in paths])
        discovered = collect_achievement_paths(inv, achievements or None)
        count = len(achievements) if achievements else len(discovered)
        return {"hasAchievements": bool(count), "achievementCount": count}

    def default_output_path(self, paths: list[str], current: str) -> str:
        prefix = default_export_prefix_from_input_paths([Path(p) for p in paths])
        return str(
            apply_default_export_filename(current, prefix, default_dir=_downloads_dir())
        )

    def tier_legend(
        self, target_expansion: str | None = None, gear_mode: str | None = None
    ) -> dict:
        resolved = (
            normalize_target_expansion(target_expansion)
            if target_expansion
            else saved_target_expansion()
        )
        mode = normalize_gear_mode(gear_mode) if gear_mode else saved_gear_mode()
        set_active_target_expansion(resolved)
        set_active_gear_mode(mode)
        rows = tier_legend_entries(target_expansion=resolved, gear_mode=mode)
        return {
            "rows": rows,
            "gearMode": mode,
            "isCustom": tier_colors_are_custom(),
            "visibleSlots": list(VISIBLE_SLOTS),
            "nonVisibleSlots": list(NON_VISIBLE_SLOTS),
            "targetExpansion": resolved,
        }

    def set_tier_color(
        self,
        key: str,
        value: str,
        target_expansion: str | None = None,
        gear_mode: str | None = None,
    ) -> dict:
        resolved = (
            normalize_target_expansion(target_expansion)
            if target_expansion
            else saved_target_expansion()
        )
        mode = normalize_gear_mode(gear_mode) if gear_mode else saved_gear_mode()
        set_active_target_expansion(resolved)
        set_active_gear_mode(mode)
        colors = save_tier_color(key, value)
        return {
            "colors": colors,
            "isCustom": tier_colors_are_custom(colors),
            "gearMode": mode,
            "rows": tier_legend_entries(target_expansion=resolved, gear_mode=mode),
        }

    def reset_tier_colors(
        self, target_expansion: str | None = None, gear_mode: str | None = None
    ) -> dict:
        resolved = (
            normalize_target_expansion(target_expansion)
            if target_expansion
            else saved_target_expansion()
        )
        mode = normalize_gear_mode(gear_mode) if gear_mode else saved_gear_mode()
        set_active_target_expansion(resolved)
        set_active_gear_mode(mode)
        colors = reset_tier_colors()
        return {
            "colors": colors,
            "isCustom": False,
            "gearMode": mode,
            "rows": tier_legend_entries(target_expansion=resolved, gear_mode=mode),
        }

    def _send_progress(self, payload: dict) -> None:
        window = self._window
        if window is None:
            return
        try:
            window.evaluate_js(
                f"window.onGenerateProgress && window.onGenerateProgress({json.dumps(payload)})"
            )
        except Exception:
            # Window may already be closed while generation is still running.
            pass

    def _notify_progress(self, payload: dict) -> None:
        """Queue a progress update; send at most ~10 times per second."""
        now = time.perf_counter()
        with self._progress_lock:
            self._progress_pending = payload
            if now - self._progress_last_sent < self._PROGRESS_MIN_INTERVAL_S:
                return
            to_send = self._progress_pending
            self._progress_pending = None
            self._progress_last_sent = now
        self._send_progress(to_send)

    def _flush_progress(self) -> None:
        """Send any throttled progress payload so the status line reaches the end."""
        with self._progress_lock:
            to_send = self._progress_pending
            self._progress_pending = None
            if to_send is not None:
                self._progress_last_sent = time.perf_counter()
        if to_send is not None:
            self._send_progress(to_send)

    def generate_report(self, config: dict) -> dict:
        """Start report generation on a background thread."""
        window = self._window
        if window is None:
            return {"ok": False, "error": "Window not ready."}

        with self._generate_lock:
            if self._generating:
                return {
                    "ok": False,
                    "error": "Report generation is already running.",
                }
            self._generating = True
            self._cancel_event = threading.Event()

        def work() -> None:
            try:
                result = self._generate_report_sync(config)
                self._flush_progress()
                payload = json.dumps(result, ensure_ascii=False)
                window.evaluate_js(f"window.onGenerateComplete({payload})")
            except Exception as exc:
                self._flush_progress()
                err = json.dumps(_gui_error_payload(exc), ensure_ascii=False)
                window.evaluate_js(f"window.onGenerateComplete({err})")
            finally:
                with self._generate_lock:
                    self._generating = False
                release_export_memory()

        threading.Thread(target=work, daemon=True).start()
        return {"ok": True, "started": True}

    def cancel_generate(self) -> dict:
        """Ask the in-progress generate worker to stop at the next checkpoint."""
        self._cancel_event.set()
        return {"ok": True}

    def _generate_report_sync(self, config: dict) -> dict:
        started = time.perf_counter()
        result: dict | None = None
        traceback_text: str | None = None
        with fetch_recording() as recorder:
            try:
                result = self._generate_report_impl(config)
                return result
            except Exception as exc:
                from inventory_parser.export_bundle import ExportCancelled

                if isinstance(exc, ExportCancelled):
                    result = {
                        "ok": False,
                        "cancelled": True,
                        "message": "Report generation cancelled.",
                    }
                    return result
                traceback_text = traceback.format_exc()
                raise
            finally:
                write_last_report_log(
                    source="gui",
                    config=config if isinstance(config, dict) else {},
                    result=result,
                    traceback_text=traceback_text,
                    elapsed_seconds=round(time.perf_counter() - started, 1),
                    fetch_snapshot=recorder.snapshot(),
                )

    def _generate_report_impl(self, config: dict) -> dict:
        paths = [Path(p) for p in config.get("paths", [])]
        output = config.get("outputPath", "").strip()
        inv_paths, _, _ = split_input_paths(paths)
        if not inv_paths:
            return {
                "ok": False,
                "error": "Add at least one *-Inventory.txt file (MissingSpells alone is not enough).",
            }
        if not output:
            return {"ok": False, "error": "Choose where to save the report."}
        prefix = default_export_prefix_from_input_paths(paths)
        output_choice = Path(output)
        if output_choice.is_dir() or not output_choice.suffix:
            output = str(team_inventory_path(output_choice, prefix))

        raw_slots = (config.get("slotFilter") or "all").strip()
        slot_filter: SlotFilter = (
            raw_slots if raw_slots in ("all", "visible", "non_visible") else "all"
        )
        include_spells = bool(config.get("includeSpells"))
        include_achievements = bool(config.get("includeAchievements"))
        include_slot2 = bool(config.get("includeSlot2"))
        include_type5 = bool(config.get("includeType5"))
        include_type18 = bool(config.get("includeType18"))
        include_raid_bis = bool(config.get("includeRaidBis"))
        include_anniversary = bool(config.get("includeAnniversary"))
        target_expansion = normalize_target_expansion(config.get("targetExpansion"))
        gear_mode = normalize_gear_mode(config.get("gearMode"))
        from inventory_parser.target_expansion import shows_aug_options

        if not shows_aug_options(target_expansion):
            include_anniversary = False
        try:
            save_target_expansion(target_expansion)
        except OSError:
            pass
        try:
            save_gear_mode(gear_mode)
        except OSError:
            pass
        session_weights = None
        if (
            include_slot2
            and shows_aug_options(target_expansion)
            and config.get("advancedWeights")
            and config.get("sessionWeights")
        ):
            session_weights = sanitize_weight_map(config.get("sessionWeights") or {})
        if "outputFormat" in config:
            output_format = normalize_output_format(config.get("outputFormat"))
        elif "alsoHtml" in config:
            output_format = "both" if config.get("alsoHtml") else "excel"
        else:
            output_format = normalize_output_format(None)
        write_excel = output_format in ("excel", "both")
        write_html = output_format in ("html", "both")
        column_order = config.get("characterColumnOrder") or None
        started = time.perf_counter()

        def on_progress(payload: dict) -> None:
            from inventory_parser.export_bundle import check_export_cancelled

            check_export_cancelled()
            self._notify_progress(payload)

        try:
            bundle = build_export_bundle(
                paths,
                slot_filter=slot_filter,
                include_spells=include_spells,
                include_achievements=include_achievements,
                include_slot2=include_slot2,
                include_type5=include_type5,
                include_type18=include_type18,
                include_raid_bis=include_raid_bis,
                include_anniversary=include_anniversary,
                target_expansion=target_expansion,
                gear_mode=gear_mode,
                session_weights=session_weights,
                on_progress=on_progress,
                character_column_order=column_order,
                include_item_cards=write_html,
                cancel_event=self._cancel_event,
            )
        except ValueError as exc:
            return _gui_error_payload(exc)

        warnings = list(bundle.warnings)
        from inventory_parser.export_bundle import check_export_cancelled

        check_export_cancelled()

        output_path = Path(output)
        saved = None
        html_saved = None
        if include_slot2 or include_type5 or include_type18 or include_raid_bis:
            report_progress(on_progress, "Writing Excel/HTML…", 0.95, 1.0, 0, 1)
        html_target = None
        if write_html and not write_excel:
            if output_path.suffix.lower() == ".xlsx":
                html_target = html_path_for_workbook(output_path)
            elif output_path.suffix.lower() == ".html":
                html_target = output_path
            else:
                html_target = html_path_for_workbook(output_path.with_suffix(".xlsx"))
        saved, html_saved = write_bundle_reports(
            bundle,
            output_path,
            write_excel=write_excel,
            write_html=write_html,
            html_target=html_target,
            skip_snapshot=bool(config.get("skipSnapshot")),
        )
        if include_slot2 or include_type5 or include_type18 or include_raid_bis:
            report_progress(on_progress, "Done", 0.95, 1.0, 1, 1)

        elapsed = round(time.perf_counter() - started, 1)
        return {
            "ok": True,
            "xlsx": str(saved) if saved is not None else None,
            "html": str(html_saved) if html_saved is not None else None,
            "warnings": warnings,
            "elapsedSeconds": elapsed,
            "characterCount": len(bundle.team.characters),
        }

    def open_html_report(self, html_path: str) -> dict:
        """Open a saved HTML report in the system default browser."""
        path = Path(html_path)
        if path.suffix.lower() not in {".html", ".htm"}:
            return {"ok": False, "error": "Not an HTML report."}
        resolved = path.resolve()
        if not resolved.is_file():
            return {"ok": False, "error": f"HTML file not found: {html_path}"}
        webbrowser.open(file_url(resolved))
        return {"ok": True, "path": str(resolved)}
