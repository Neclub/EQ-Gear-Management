"""Atomic, lock-guarded settings.json I/O with an mtime-keyed cache."""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from pathlib import Path

_lock = threading.Lock()
_cache_key: tuple[str, int, int] | None = None
_cache_data: dict | None = None


def _settings_file() -> Path:
    # Resolve through character_column_order so tests that monkeypatch
    # settings_path keep working without extra patches.
    from inventory_parser.character_column_order import settings_path

    return settings_path()


def _stat_key(path: Path) -> tuple[str, int, int] | None:
    try:
        resolved = str(path.resolve())
        st = path.stat()
    except OSError:
        return None
    return resolved, int(st.st_mtime_ns), int(st.st_size)


def invalidate_settings_cache() -> None:
    """Drop the in-memory settings snapshot (used by tests and cache clears)."""
    global _cache_key, _cache_data
    with _lock:
        _cache_key = None
        _cache_data = None


def _read_unlocked(path: Path) -> dict:
    global _cache_key, _cache_data
    key = _stat_key(path)
    if key is not None and _cache_key == key and _cache_data is not None:
        return dict(_cache_data)
    if not path.is_file():
        _cache_key = None
        _cache_data = None
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        _cache_key = None
        _cache_data = None
        return {}
    payload = data if isinstance(data, dict) else {}
    _cache_data = dict(payload)
    _cache_key = _stat_key(path)
    return dict(payload)


def load_settings() -> dict:
    """Return a shallow copy of the current settings dict."""
    path = _settings_file()
    with _lock:
        return _read_unlocked(path)


def _write_unlocked(path: Path, payload: dict) -> None:
    global _cache_key, _cache_data
    text = json.dumps(payload, indent=2) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    _cache_data = dict(payload)
    _cache_key = _stat_key(path)


def save_settings(data: dict) -> dict:
    """Write ``data`` atomically and refresh the in-memory cache."""
    if not isinstance(data, dict):
        raise TypeError("settings must be a dict")
    path = _settings_file()
    payload = dict(data)
    with _lock:
        _write_unlocked(path, payload)
    return dict(payload)


def update_settings(mutator: Callable[[dict], None]) -> dict:
    """Load, mutate, and save settings under the process lock."""
    path = _settings_file()
    with _lock:
        current = _read_unlocked(path)
        mutator(current)
        payload = dict(current)
        _write_unlocked(path, payload)
        return dict(payload)
