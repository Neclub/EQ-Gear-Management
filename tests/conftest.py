"""Shared pytest fixtures."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from inventory_parser import character_column_order as _settings_mod
from inventory_parser.slot2_augs import chest_class, eqresource_gear_tier, paths as _paths_mod

_FOF_CATALOG_FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture(autouse=True)
def _isolated_settings(
    request: pytest.FixtureRequest,
    tmp_path_factory: pytest.TempPathFactory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Keep tests off the developer's AppData settings (tier colors, prefs, etc.)."""
    if request.node.name == "test_settings_path_uses_eqgm_appdata":
        return
    settings_dir = tmp_path_factory.mktemp("eqgm-settings")
    settings_file = settings_dir / "settings.json"
    monkeypatch.setattr(_settings_mod, "settings_path", lambda: settings_file)
    # paths.py imported settings_path by name; patch the bound copy too.
    monkeypatch.setattr(_paths_mod, "settings_path", lambda: settings_file)
    try:
        from inventory_parser.settings_store import invalidate_settings_cache

        invalidate_settings_cache()
    except Exception:
        pass
    try:
        from inventory_parser.raid_bis.catalog import invalidate_item_cache_memory

        invalidate_item_cache_memory()
    except Exception:
        pass
    try:
        from inventory_parser.slot2_augs.item_sockets import (
            invalidate_item_sockets_cache_memory,
        )

        invalidate_item_sockets_cache_memory()
    except Exception:
        pass
    try:
        from inventory_parser.http_fetch import close_pooled_connections

        close_pooled_connections()
    except Exception:
        pass
    monkeypatch.setattr(_paths_mod, "appdata_dir", lambda: settings_dir)
    # FoF Type 5/7 catalogs live in AppData (same folder as settings). Seed the
    # isolated folder from test fixtures so offline catalog tests still work.
    for name in ("fof_type5_catalog.json", "fof_type7_catalog.json"):
        src = _FOF_CATALOG_FIXTURES / name
        if src.is_file():
            shutil.copy2(src, settings_dir / name)
    # Drop LRU catalogs that may have been built against real AppData.
    try:
        from inventory_parser.slot2_augs.fof_type7 import (
            load_cached_fof_type7_augs,
            load_cached_fof_type7_rows,
        )
        from inventory_parser.type5_augs.recommend import load_cached_type5_catalog

        load_cached_fof_type7_rows.cache_clear()
        load_cached_fof_type7_augs.cache_clear()
        load_cached_type5_catalog.cache_clear()
    except Exception:
        pass


@pytest.fixture(autouse=True)
def _reset_active_gear_mode():
    """Tier colors default to Raid unless a test (or export) sets another mode."""
    from inventory_parser.excel_theme import (
        set_active_gear_mode,
        set_active_target_expansion,
    )

    set_active_gear_mode(None)
    set_active_target_expansion(None)
    yield
    set_active_gear_mode(None)
    set_active_target_expansion(None)


@pytest.fixture(autouse=True)
def _no_live_chest_lookup(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep unit tests offline: only parse chest class from explicit HTML overrides.

    Also ignore the developer's AppData item_class_cache.json. resolve_classes_for_inventories
    reads that cache whenever allow_network is True, which would otherwise flip example
    characters (for example Deflub) based on local scrape history.
    """
    original = chest_class.fetch_item_classes

    def _fetch(
        item_id: int,
        *,
        force_refresh: bool = False,
        raidloot_html: str | None = None,
        eqr_html: str | None = None,
        skip_cache_write: bool = False,
    ) -> list[str]:
        if raidloot_html is not None or eqr_html is not None:
            return original(
                item_id,
                force_refresh=force_refresh,
                raidloot_html=raidloot_html,
                eqr_html=eqr_html,
                skip_cache_write=skip_cache_write,
            )
        return []

    monkeypatch.setattr(chest_class, "fetch_item_classes", _fetch)
    monkeypatch.setattr(chest_class, "_load_cache", lambda: {})
    monkeypatch.setattr(chest_class, "_save_cache", lambda _data: None)


@pytest.fixture(autouse=True)
def _no_live_eqr_gear_tier(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep unit tests offline: only parse T-codes from explicit HTML overrides."""
    original = eqresource_gear_tier.fetch_item_gear_tier

    def _fetch(
        item_id: int,
        *,
        force_refresh: bool = False,
        html_override: str | None = None,
        skip_cache_write: bool = False,
        allow_network: bool = True,
    ) -> str | None:
        if html_override is not None:
            return original(
                item_id,
                force_refresh=force_refresh,
                html_override=html_override,
                skip_cache_write=skip_cache_write,
                allow_network=False,
            )
        return None

    monkeypatch.setattr(eqresource_gear_tier, "fetch_item_gear_tier", _fetch)


@pytest.fixture(autouse=True)
def _no_live_prebuilt_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep unit tests offline: never hit GitHub for the EQGM-Web cache zip."""
    from inventory_parser.prebuilt_cache import SeedResult
    import inventory_parser.prebuilt_cache as prebuilt_cache

    def _seed(*_args, **_kwargs):
        return SeedResult(ok=True, skipped=True, reason="tests")

    monkeypatch.setattr(prebuilt_cache, "seed_prebuilt_cache", _seed)
