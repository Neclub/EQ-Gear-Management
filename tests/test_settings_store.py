"""Atomic settings store, cache invalidation, and concurrent updates."""

from __future__ import annotations

import json
import threading
from pathlib import Path

from inventory_parser import character_column_order as settings_mod
from inventory_parser.settings_store import (
    invalidate_settings_cache,
    load_settings,
    save_settings,
    update_settings,
)


def test_atomic_write_round_trip(tmp_path: Path, monkeypatch) -> None:
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_mod, "settings_path", lambda: settings_file)
    invalidate_settings_cache()

    save_settings({"gui_theme": "leather", "gear_mode": "raid"})
    loaded = load_settings()
    assert loaded["gui_theme"] == "leather"
    assert loaded["gear_mode"] == "raid"
    assert not (tmp_path / "settings.json.tmp").exists()
    raw = json.loads(settings_file.read_text(encoding="utf-8"))
    assert raw["gui_theme"] == "leather"


def test_cache_invalidates_on_external_edit(tmp_path: Path, monkeypatch) -> None:
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_mod, "settings_path", lambda: settings_file)
    invalidate_settings_cache()

    save_settings({"output_format": "html"})
    assert load_settings()["output_format"] == "html"

    settings_file.write_text(
        json.dumps({"output_format": "excel"}, indent=2) + "\n", encoding="utf-8"
    )
    assert load_settings()["output_format"] == "excel"


def test_cache_follows_monkeypatched_path(tmp_path: Path, monkeypatch) -> None:
    first = tmp_path / "one" / "settings.json"
    second = tmp_path / "two" / "settings.json"
    first.parent.mkdir()
    second.parent.mkdir()
    monkeypatch.setattr(settings_mod, "settings_path", lambda: first)
    invalidate_settings_cache()
    save_settings({"gear_mode": "group"})

    monkeypatch.setattr(settings_mod, "settings_path", lambda: second)
    save_settings({"gear_mode": "f2p"})
    assert load_settings()["gear_mode"] == "f2p"

    monkeypatch.setattr(settings_mod, "settings_path", lambda: first)
    assert load_settings()["gear_mode"] == "group"


def test_corrupt_file_returns_empty_dict(tmp_path: Path, monkeypatch) -> None:
    settings_file = tmp_path / "settings.json"
    settings_file.write_text("{not-json", encoding="utf-8")
    monkeypatch.setattr(settings_mod, "settings_path", lambda: settings_file)
    invalidate_settings_cache()
    assert load_settings() == {}


def test_concurrent_updates_do_not_drop_keys(tmp_path: Path, monkeypatch) -> None:
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_mod, "settings_path", lambda: settings_file)
    invalidate_settings_cache()
    save_settings({})

    def _write(key: str, value: str) -> None:
        def _mutate(settings: dict) -> None:
            settings[key] = value

        update_settings(_mutate)

    threads = [
        threading.Thread(target=_write, args=("gui_theme", "brass")),
        threading.Thread(target=_write, args=("gear_mode", "group")),
        threading.Thread(target=_write, args=("output_format", "html")),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    loaded = load_settings()
    assert loaded["gui_theme"] == "brass"
    assert loaded["gear_mode"] == "group"
    assert loaded["output_format"] == "html"
