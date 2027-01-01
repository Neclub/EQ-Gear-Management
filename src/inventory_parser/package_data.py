"""Load bundled JSON data in development, PyInstaller, and Nuitka builds."""

from __future__ import annotations

import sys
from pathlib import Path


def data_dir() -> Path:
    """Directory containing package JSON files.

    PyInstaller one-file sets sys._MEIPASS. Nuitka standalone keeps package
    data next to the module, so Path(__file__) is enough when
    --include-package-data=inventory_parser is used.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "inventory_parser" / "data"
    return Path(__file__).resolve().parent / "data"


def assets_dir() -> Path:
    """Directory containing bundled images and other static assets."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "inventory_parser" / "assets"
    return Path(__file__).resolve().parent / "assets"


def gui_dir() -> Path:
    """Directory containing bundled HTML GUI assets."""
    return data_dir() / "gui"


def asset_path(filename: str) -> Path:
    return assets_dir() / filename


def gui_asset_path(filename: str) -> Path:
    return gui_dir() / filename


def read_data_text(filename: str) -> str:
    path = data_dir() / filename
    if not path.is_file():
        raise FileNotFoundError(f"Package data file not found: {filename} ({path})")
    return path.read_text(encoding="utf-8")


def read_gui_text(filename: str) -> str:
    path = gui_asset_path(filename)
    if not path.is_file():
        raise FileNotFoundError(f"GUI asset not found: {filename} ({path})")
    return path.read_text(encoding="utf-8")


REPORT_JS_FILES = (
    "js/core.js",
    "js/inspect_cards.js",
    "js/gear.js",
    "js/spells.js",
    "js/augs.js",
    "js/achievements.js",
    "js/init.js",
)

_REPORT_CSS_MARKER = "/*__REPORT_CSS__*/"
_REPORT_THEMES_CSS_MARKER = "/*__REPORT_THEMES_CSS__*/"
_REPORT_JS_MARKER = "/*__REPORT_JS__*/"
_REPORT_JSON_MARKER = "/*__REPORT_JSON__*/"


def report_dir() -> Path:
    """Directory containing HTML report source partials."""
    return data_dir() / "report"


def read_report_text(filename: str) -> str:
    path = report_dir() / filename
    if not path.is_file():
        raise FileNotFoundError(f"Report asset not found: {filename} ({path})")
    return path.read_text(encoding="utf-8")


def render_team_report_template() -> str:
    """Assemble the self-contained HTML report template from data/report/."""
    shell = read_report_text("shell.html")
    css = read_report_text("base.css")
    themes = read_report_text("themes.css")
    js = "\n".join(read_report_text(name).rstrip() + "\n" for name in REPORT_JS_FILES)
    for marker, value in (
        (_REPORT_CSS_MARKER, css),
        (_REPORT_THEMES_CSS_MARKER, themes),
        (_REPORT_JS_MARKER, js),
    ):
        if marker not in shell:
            raise ValueError(f"HTML report shell is missing marker: {marker}")
        shell = shell.replace(marker, value, 1)
    if _REPORT_JSON_MARKER not in shell:
        raise ValueError("HTML report shell is missing the report JSON marker.")
    return shell
