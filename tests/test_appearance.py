"""Theme id persistence and bundled theme markup."""

from inventory_parser.appearance import (
    DEFAULT_THEME,
    THEME_BACKGROUNDS,
    THEME_IDS,
    THEME_LABELS,
    normalize_theme,
    save_gui_theme,
    save_html_theme,
    saved_gui_theme,
    saved_html_theme,
    theme_background,
)
from inventory_parser.package_data import read_data_text, read_gui_text


def test_normalize_theme_falls_back_to_current() -> None:
    assert normalize_theme(None) == DEFAULT_THEME
    assert normalize_theme("nope") == "current"
    assert normalize_theme("velious") == "velious"
    assert set(THEME_LABELS) == set(THEME_IDS)
    assert len(THEME_IDS) == 10
    assert theme_background("nope") == THEME_BACKGROUNDS["current"]


def test_save_and_load_themes(tmp_path, monkeypatch) -> None:
    from inventory_parser import character_column_order as settings

    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings, "settings_path", lambda: settings_file)
    assert saved_gui_theme() == "current"
    assert saved_html_theme() == "current"
    assert save_gui_theme("parchment") == "parchment"
    assert save_html_theme("classic") == "classic"
    assert saved_gui_theme() == "parchment"
    assert saved_html_theme() == "classic"
    assert save_gui_theme("nope") == "current"
    assert saved_html_theme() == "classic"
    assert saved_gui_theme() == "current"


def test_gui_theme_css_lists_each_background() -> None:
    shared = read_gui_text("shared.css")
    themes = read_gui_text("themes.css")
    setup = read_gui_text("setup.html")
    script = read_gui_text("setup.js")
    assert 'href="themes.css"' in setup
    assert 'id="guiTheme"' in setup
    assert 'id="htmlTheme"' in setup
    assert f"--bg: {THEME_BACKGROUNDS['current']}" in shared
    for theme_id, background in THEME_BACKGROUNDS.items():
        assert theme_id in script
        if theme_id == "current":
            continue
        block = themes.split(f'[data-theme="{theme_id}"]', 1)[1].split("}", 1)[0]
        assert f"--bg: {background}" in block


def test_report_template_embeds_theme_switcher() -> None:
    html = read_data_text("team_report.html")
    assert 'data-theme="__HTML_THEME__"' in html
    assert 'id="reportTheme"' in html
    assert "eqgm-report-theme" in html
    assert "function bindReportTheme" in html
    for theme_id in THEME_IDS:
        assert f'value="{theme_id}"' in html
        if theme_id != "current":
            assert f'[data-theme="{theme_id}"]' in html


def test_write_team_html_applies_saved_theme(tmp_path, monkeypatch) -> None:
    from inventory_parser.html_export import extract_report_json, write_team_html

    monkeypatch.setattr(
        "inventory_parser.html_export.saved_html_theme", lambda: "emerald"
    )
    monkeypatch.setattr(
        "inventory_parser.html_export.serialize_report",
        lambda _bundle: {"htmlTheme": "emerald"},
    )
    out = tmp_path / "report.html"
    write_team_html(object(), out)
    text = out.read_text(encoding="utf-8")
    assert 'data-theme="emerald"' in text
    assert "__HTML_THEME__" not in text
    assert extract_report_json(text)["htmlTheme"] == "emerald"
