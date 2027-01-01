"""Tests for web API helpers (no pywebview window)."""

from pathlib import Path

from inventory_parser.web_api import WebApi, _choice_summary, _first_dialog_selection, _gui_error_payload, _public_error_message


def test_choice_summary_formats_counts() -> None:
    from inventory_parser.team_report import FolderCharacterChoice

    choice = FolderCharacterChoice(
        character="Deflub",
        server="bristle",
        inventory_paths=(Path("a.txt"),),
        spell_paths=(Path("b.txt"), Path("c.txt")),
    )
    summary = _choice_summary(choice)
    assert "1 inventory" in summary
    assert "2 MissingSpells" in summary


def test_build_roster_from_examples() -> None:
    root = Path(__file__).resolve().parents[1]
    examples = root / "Examples"
    inv = next(examples.glob("*-Inventory.txt"))
    api = WebApi()
    roster = api.build_roster([str(inv)])
    assert len(roster) >= 1
    assert roster[0]["displayName"]
    assert "ageLabel" in roster[0]
    assert "isStale" in roster[0]
    assert "oldestDays" in roster[0]


def test_split_paths_inventory_only() -> None:
    root = Path(__file__).resolve().parents[1]
    examples = root / "Examples"
    inv = next(examples.glob("*-Inventory.txt"))
    api = WebApi()
    split = api.split_paths([str(inv)])
    assert len(split["inventory"]) == 1
    assert split["spells"] == []


def test_tier_legend_has_rows() -> None:
    api = WebApi()
    data = api.tier_legend()
    assert data["rows"]
    assert data["isCustom"] is False
    assert {row["key"] for row in data["rows"]} == {
        "green",
        "yellow",
        "orange",
        "red",
        "evolver",
    }
    assert all("defaultColor" in row for row in data["rows"])
    assert data["visibleSlots"]
    assert data["nonVisibleSlots"]


def test_set_and_reset_tier_colors() -> None:
    api = WebApi()
    changed = api.set_tier_color("green", "#112233")
    assert changed["colors"]["green"] == "112233"
    assert changed["isCustom"] is True
    legend = api.tier_legend()
    assert legend["isCustom"] is True
    green = next(row for row in legend["rows"] if row["key"] == "green")
    assert green["color"] == "112233"
    reset = api.reset_tier_colors()
    assert reset["isCustom"] is False
    assert reset["colors"]["green"] == green["defaultColor"]
    assert api.tier_legend()["isCustom"] is False


def test_set_tier_color_rejects_invalid() -> None:
    api = WebApi()
    before = api.tier_legend()["rows"][0]["color"]
    result = api.set_tier_color("green", "not-a-color")
    assert result["colors"]["green"] == before
    assert result["isCustom"] is False
    result = api.set_tier_color("nope", "#112233")
    assert "nope" not in result["colors"]
    assert result["isCustom"] is False


def test_generate_report_writes_html(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    inv = root / "Examples" / "Deflub_bristle-Inventory.txt"
    out = tmp_path / "solo.xlsx"
    api = WebApi()
    result = api._generate_report_sync(
        {
            "paths": [str(inv)],
            "outputPath": str(out),
            "slotFilter": "all",
            "includeSpells": False,
            "includeAchievements": False,
            "includeSlot2": False,
            "outputFormat": "both",
        }
    )
    assert result["ok"] is True
    assert result["xlsx"]
    assert Path(result["xlsx"]).is_file()
    assert result["html"]
    assert Path(result["html"]).is_file()


def test_both_format_writes_excel_and_html_concurrently(tmp_path: Path, monkeypatch) -> None:
    import threading
    import time

    from inventory_parser import excel_export, html_export

    root = Path(__file__).resolve().parents[1]
    inv = root / "Examples" / "Deflub_bristle-Inventory.txt"
    out = tmp_path / "solo.xlsx"
    excel_entered = threading.Event()
    html_entered = threading.Event()
    original_excel = excel_export.write_team_workbook
    original_html = html_export.write_team_html

    def slow_excel(*args, **kwargs):
        excel_entered.set()
        assert html_entered.wait(2), "HTML writer did not start while Excel was running"
        time.sleep(0.01)
        return original_excel(*args, **kwargs)

    def slow_html(*args, **kwargs):
        html_entered.set()
        assert excel_entered.wait(2), "Excel writer did not start while HTML was running"
        time.sleep(0.01)
        return original_html(*args, **kwargs)

    monkeypatch.setattr(excel_export, "write_team_workbook", slow_excel)
    monkeypatch.setattr(html_export, "write_team_html", slow_html)

    api = WebApi()
    result = api._generate_report_sync(
        {
            "paths": [str(inv)],
            "outputPath": str(out),
            "slotFilter": "all",
            "includeSpells": False,
            "includeAchievements": False,
            "includeSlot2": False,
            "outputFormat": "both",
        }
    )
    assert result["ok"] is True
    assert Path(result["xlsx"]).is_file()
    assert Path(result["html"]).is_file()


def test_generate_report_folder_gets_default_filename(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    inv = root / "Examples" / "Deflub_bristle-Inventory.txt"
    folder = tmp_path / "exports"
    folder.mkdir()
    api = WebApi()
    result = api._generate_report_sync(
        {
            "paths": [str(inv)],
            "outputPath": str(folder),
            "slotFilter": "all",
            "includeSpells": False,
            "includeAchievements": False,
            "includeSlot2": False,
            "outputFormat": "excel",
        }
    )
    assert result["ok"] is True
    saved = Path(result["xlsx"])
    assert saved.parent == folder
    assert saved.name == "Deflub_Team Inventory.xlsx"
    assert saved.is_file()


def test_generate_report_excel_only(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    inv = root / "Examples" / "Deflub_bristle-Inventory.txt"
    out = tmp_path / "solo.xlsx"
    api = WebApi()
    result = api._generate_report_sync(
        {
            "paths": [str(inv)],
            "outputPath": str(out),
            "slotFilter": "all",
            "includeSpells": False,
            "includeAchievements": False,
            "includeSlot2": False,
            "outputFormat": "excel",
        }
    )
    assert result["ok"] is True
    assert result["xlsx"]
    assert Path(result["xlsx"]).is_file()
    assert result["html"] is None
    assert not (tmp_path / "solo.html").exists()


def test_generate_report_html_only(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    inv = root / "Examples" / "Deflub_bristle-Inventory.txt"
    out = tmp_path / "solo.xlsx"
    api = WebApi()
    result = api._generate_report_sync(
        {
            "paths": [str(inv)],
            "outputPath": str(out),
            "slotFilter": "all",
            "includeSpells": False,
            "includeAchievements": False,
            "includeSlot2": False,
            "outputFormat": "html",
        }
    )
    assert result["ok"] is True
    assert result["xlsx"] is None
    assert not out.exists()
    assert result["html"]
    assert Path(result["html"]).is_file()


def test_generate_report_multi_character_writes_html(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    examples = root / "Examples"
    paths = [
        str(examples / "Deflub_bristle-Inventory.txt"),
        str(examples / "Healub_bristle-Inventory.txt"),
    ]
    out = tmp_path / "team.xlsx"
    api = WebApi()
    result = api._generate_report_sync(
        {
            "paths": paths,
            "outputPath": str(out),
            "slotFilter": "all",
            "includeSpells": False,
            "includeAchievements": False,
            "includeSlot2": False,
            "outputFormat": "both",
        }
    )
    assert result["ok"] is True
    assert result["html"]
    assert Path(result["html"]).is_file()


def test_get_and_set_output_format(tmp_path, monkeypatch) -> None:
    from inventory_parser import character_column_order as module

    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(module, "settings_path", lambda: settings_file)
    api = WebApi()
    prefs = api.get_gui_prefs()
    assert prefs["outputFormat"] == "both"
    assert prefs["lastEqFolder"] is None
    assert prefs["guiTheme"] == "current"
    assert len(prefs["themes"]) == 10
    assert prefs["defaultTargetExpansion"] == "Favors of Fortune"
    assert prefs["targetExpansion"] == "Favors of Fortune"
    assert prefs["expansions"][0]["name"] == "Favors of Fortune"
    assert prefs["expansions"][0]["wip"] is False
    assert api.set_output_format("excel")["outputFormat"] == "excel"
    assert api.get_gui_prefs()["outputFormat"] == "excel"
    assert api.set_output_format("nope")["outputFormat"] == "both"
    assert api.set_gui_theme("stone")["guiTheme"] == "stone"
    assert api.set_gui_theme("nope")["guiTheme"] == "current"
    assert api.set_target_expansion("The Outer Brood")["targetExpansion"] == "The Outer Brood"
    assert api.get_gui_prefs()["targetExpansion"] == "The Outer Brood"


def test_pick_folder_remembers_last_directory(tmp_path, monkeypatch) -> None:
    from inventory_parser import character_column_order as module
    from inventory_parser.web_api import webview

    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(module, "settings_path", lambda: settings_file)
    first = tmp_path / "logs_a"
    second = tmp_path / "logs_b"
    first.mkdir()
    second.mkdir()

    class FakeWindow:
        def __init__(self) -> None:
            self.calls: list[dict] = []

        def create_file_dialog(self, dialog_type, **kwargs):
            self.calls.append({"type": dialog_type, **kwargs})
            if len(self.calls) == 1:
                return [str(first)]
            return [str(second)]

    window = FakeWindow()
    api = WebApi()
    api.bind_window(window)

    assert api.pick_folder() == str(first.resolve())
    assert window.calls[0]["type"] == webview.FileDialog.FOLDER
    assert "directory" not in window.calls[0]
    assert api.get_gui_prefs()["lastEqFolder"] == str(first.resolve())

    assert api.pick_folder() == str(second.resolve())
    assert window.calls[1]["directory"] == str(first.resolve())
    assert api.get_gui_prefs()["lastEqFolder"] == str(second.resolve())


def test_pick_output_folder_uses_dialog_tuple(tmp_path: Path) -> None:
    from inventory_parser.web_api import webview

    dest = tmp_path / "exports"
    dest.mkdir()

    class FakeWindow:
        def __init__(self) -> None:
            self.calls: list[dict] = []

        def create_file_dialog(self, dialog_type, **kwargs):
            self.calls.append({"type": dialog_type, **kwargs})
            return (str(dest),)

    window = FakeWindow()
    api = WebApi()
    api.bind_window(window)
    assert api.pick_output_folder() == str(dest.resolve())
    assert window.calls[0]["type"] == webview.FileDialog.FOLDER


def test_default_output_path_keeps_folder_and_sets_filename(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    inv = root / "Examples" / "Deflub_bristle-Inventory.txt"
    folder = tmp_path / "exports"
    folder.mkdir()
    api = WebApi()
    result = Path(api.default_output_path([str(inv)], str(folder)))
    assert result.parent == folder
    assert result.name == "Deflub_Team Inventory.xlsx"

    team = [
        str(root / "Examples" / "Deflub_bristle-Inventory.txt"),
        str(root / "Examples" / "Healub_bristle-Inventory.txt"),
    ]
    result = Path(api.default_output_path(team, str(folder)))
    assert result.parent == folder
    assert result.name == "Bristlebane_Team Inventory.xlsx"


def test_first_dialog_selection_unwraps_tuple() -> None:
    path = r"D:\raid\exports"
    assert _first_dialog_selection((path,)) == path
    assert _first_dialog_selection([path]) == path
    assert _first_dialog_selection(path) == path
    assert _first_dialog_selection(None) is None
    assert _first_dialog_selection(()) is None


def test_open_html_report_missing_file() -> None:
    api = WebApi()
    result = api.open_html_report("nonexistent_report.html")
    assert result["ok"] is False
    assert "not found" in result["error"]


def test_open_html_report_rejects_non_html(tmp_path) -> None:
    exe = tmp_path / "EQGM.exe"
    exe.write_bytes(b"MZ")
    result = WebApi().open_html_report(str(exe))
    assert result["ok"] is False
    assert "HTML" in result["error"]


def test_fit_window_without_window() -> None:
    api = WebApi()
    assert api.fit_window(900, 700) == {"ok": False}


def test_fit_window_skips_when_maximized() -> None:
    class FakeWindow:
        maximized = True
        fullscreen = False

        def resize(self, width: int, height: int) -> None:
            raise AssertionError("maximized window should not resize")

    api = WebApi()
    api.bind_window(FakeWindow())
    assert api.fit_window(1200, 900) == {"ok": True, "skipped": True}


def test_fit_window_moves_above_work_area_bottom(monkeypatch) -> None:
    from inventory_parser import web_api as module

    class FakeWindow:
        maximized = False
        fullscreen = False
        x = 100
        y = 800
        native = None
        moved = None
        sized = None

        def resize(self, width: int, height: int) -> None:
            self.sized = (width, height)

        def move(self, x: int, y: int) -> None:
            self.moved = (x, y)

    monkeypatch.setattr(module, "_work_area_for_hwnd", lambda hwnd: (0, 0, 1920, 1040))
    fake = FakeWindow()
    api = WebApi()
    api.bind_window(fake)
    result = api.fit_window(1000, 700)
    assert result["ok"] is True
    assert fake.sized == (1000, 700)
    assert fake.moved == (100, 340)
    assert result["y"] == 340


def test_start_window_drag_without_window() -> None:
    api = WebApi()
    assert api.start_window_drag() == {"ok": False}


def test_public_error_redacts_home_path() -> None:
    home = str(Path.home())
    message = _public_error_message(FileNotFoundError(f"{home}\\Downloads\\report.xlsx"))
    assert home not in message
    assert message.startswith("~")
    payload = _gui_error_payload(RuntimeError(f"failed in {home}"))
    assert payload == {"ok": False, "error": "failed in ~"}
    assert "traceback" not in payload


def test_folder_choice_and_roster_mark_stale_dumps(tmp_path: Path) -> None:
    import os
    import time

    src = Path(__file__).resolve().parents[1] / "Examples" / "Deflub_bristle-Inventory.txt"
    stale = tmp_path / "Deflub_bristle-Inventory.txt"
    stale.write_text(src.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
    old = time.time() - (10 * 86400)
    os.utime(stale, (old, old))

    api = WebApi()
    data = api.discover_folder_choices(str(tmp_path))
    assert data["choices"]
    choice = data["choices"][0]
    assert choice["isStale"] is True
    assert choice["oldestDays"] >= 10
    assert choice["ageLabel"].endswith("d")

    roster = api.build_roster([str(stale)])
    assert roster[0]["isStale"] is True
    assert roster[0]["oldestDays"] >= 10

    fresh = tmp_path / "fresh" / "Deflub_bristle-Inventory.txt"
    fresh.parent.mkdir()
    fresh.write_text(src.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
    fresh_data = api.discover_folder_choices(str(fresh.parent))
    assert fresh_data["choices"][0]["isStale"] is False


class _DummyWindow:
    def __init__(self) -> None:
        self.scripts: list[str] = []
        self.done = None

    def evaluate_js(self, script: str) -> None:
        self.scripts.append(script)
        if self.done is not None and "onGenerateComplete" in script:
            self.done.set()


def test_generate_report_rejects_second_start(tmp_path: Path, monkeypatch) -> None:
    import threading
    import time

    from inventory_parser import web_api as web_api_mod

    started = threading.Event()
    release = threading.Event()

    def slow_impl(self, config):
        started.set()
        release.wait(2)
        return {"ok": True, "xlsx": None, "html": None, "warnings": [], "characterCount": 1}

    monkeypatch.setattr(web_api_mod.WebApi, "_generate_report_impl", slow_impl)
    api = WebApi()
    window = _DummyWindow()
    window.done = threading.Event()
    api.bind_window(window)

    first = api.generate_report({"paths": ["x"], "outputPath": str(tmp_path / "a.xlsx")})
    assert first.get("started") is True
    assert started.wait(2)
    second = api.generate_report({"paths": ["x"], "outputPath": str(tmp_path / "b.xlsx")})
    assert second["ok"] is False
    assert "already running" in second["error"]
    release.set()
    assert window.done.wait(2)


def test_cancel_generate_before_completion(tmp_path: Path, monkeypatch) -> None:
    import json
    import threading

    from inventory_parser.export_bundle import ExportCancelled
    from inventory_parser.generate_log import last_report_log_path

    started = threading.Event()

    def wait_for_cancel(self, config):
        started.set()
        for _ in range(50):
            if self._cancel_event.is_set():
                raise ExportCancelled("Report generation cancelled.")
            threading.Event().wait(0.05)
        return {"ok": True}

    monkeypatch.setattr(
        "inventory_parser.web_api.WebApi._generate_report_impl",
        wait_for_cancel,
    )
    api = WebApi()
    window = _DummyWindow()
    window.done = threading.Event()
    api.bind_window(window)
    result = api.generate_report(
        {"paths": ["x"], "outputPath": str(tmp_path / "a.xlsx")}
    )
    assert result.get("started") is True
    assert started.wait(2)
    api.cancel_generate()
    assert window.done.wait(3)
    complete = next(s for s in window.scripts if "onGenerateComplete" in s)
    payload = json.loads(complete.split("(", 1)[1].rsplit(")", 1)[0])
    assert payload["cancelled"] is True
    log = last_report_log_path().read_text(encoding="utf-8")
    assert "Status: cancelled" in log
