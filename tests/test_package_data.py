"""Tests for bundled package data loading."""

from inventory_parser.package_data import (
    REPORT_JS_FILES,
    asset_path,
    data_dir,
    gui_asset_path,
    read_data_text,
    read_gui_text,
    read_report_text,
    render_team_report_template,
    report_dir,
)


def test_data_dir_exists() -> None:
    assert data_dir().is_dir()


def test_gui_assets_exist() -> None:
    assert gui_asset_path("setup.html").is_file()
    assert gui_asset_path("setup.js").is_file()
    assert gui_asset_path("setup_core.js").is_file()
    assert gui_asset_path("setup_roster.js").is_file()
    assert gui_asset_path("setup_options.js").is_file()
    assert gui_asset_path("setup_generate.js").is_file()
    assert gui_asset_path("shared.css").is_file()
    assert gui_asset_path("class_visuals.js").is_file()
    setup = read_gui_text("setup.html")
    assert "EQ Gear Management" in setup
    assert 'src="setup_core.js"' in setup
    assert 'src="setup.js"' in setup
    assert "ClassVisuals" in read_gui_text("class_visuals.js")
    assert "function initApp" in read_gui_text("setup.js")
    assert "function api" in read_gui_text("setup_core.js")


def test_report_partials_assemble() -> None:
    assert report_dir().is_dir()
    for name in ("shell.html", "base.css", "themes.css", *REPORT_JS_FILES):
        assert (report_dir() / name).is_file()
        assert read_report_text(name)
    html = render_team_report_template()
    assert "/*__REPORT_CSS__*/" not in html
    assert "/*__REPORT_THEMES_CSS__*/" not in html
    assert "/*__REPORT_JS__*/" not in html
    assert "/*__REPORT_JSON__*/" in html
    assert "function init()" in html
    assert "function updateGearMatrixContent" in html
    assert "function bindReportTheme" in html
    assert '[data-theme="classic"]' in html


def test_app_icon_assets_exist() -> None:
    assert asset_path("eq-icon.png").is_file()
    assert asset_path("eq-icon.ico").is_file()
    assert asset_path("eqgm.manifest").is_file()
    assert "asInvoker" in asset_path("eqgm.manifest").read_text(encoding="utf-8")


def test_read_spell_rune_config() -> None:
    text = read_data_text("spell_rune_bands.json")
    assert "blocks" in text


def test_read_vendor_json() -> None:
    text = read_data_text("sor_r1_vendor_items.json")
    assert "tier_code" in text


def test_read_heroic_aas_catalog() -> None:
    text = read_data_text("heroic_aas.json")
    assert "Hero's Fortitude" in text
    assert '"fortitude": 122' in text


def test_fof_aug_catalogs_live_in_appdata_cache() -> None:
    """FoF Type 5/7 catalogs are AppData / EQGM-Web cache files, not package data."""
    from pathlib import Path

    from inventory_parser.slot2_augs.paths import CACHE_FILENAMES

    assert "fof_type5_catalog.json" in CACHE_FILENAMES
    assert "fof_type7_catalog.json" in CACHE_FILENAMES
    fixtures = Path(__file__).resolve().parent / "fixtures"
    assert "searchid=519280" in (fixtures / "fof_type5_catalog.json").read_text(encoding="utf-8")
    assert "Adornment of Love" in (fixtures / "fof_type7_catalog.json").read_text(encoding="utf-8")
