"""Cache and embed EQ Resource item icons at generate time."""

from __future__ import annotations

import base64
import shutil
import urllib.error
from collections.abc import Callable
from pathlib import Path

from inventory_parser.generate_log import record_cache, record_problem
from inventory_parser.http_fetch import MAX_ICON_BYTES, http_get_bytes, is_png
from inventory_parser.slot2_augs.eqresource_augs import USER_AGENT
from inventory_parser.slot2_augs.paths import appdata_dir

ICON_URL = "https://items.eqresource.com/itemimages/{icon_id}.png"
# Shard so each folder stays under GitHub's ~1000-file directory listing limit.
ICON_SHARD_SIZE = 1000

StatusFn = Callable[[str, int, int], None]


def icon_cache_dir() -> Path:
    path = appdata_dir() / "item_icons"
    path.mkdir(parents=True, exist_ok=True)
    return path


def icon_shard_name(icon_id: str | int) -> str:
    """Return shard folder name for an icon id (``id // 1000``)."""
    return str(int(icon_id) // ICON_SHARD_SIZE)


def icon_png_path(icon_id: str | int, *, cache_dir: Path | None = None) -> Path:
    """Canonical on-disk path for newly written icons: flat ``{id}.png``."""
    root = cache_dir if cache_dir is not None else icon_cache_dir()
    return root / f"{icon_id}.png"


def icon_png_path_sharded(icon_id: str | int, *, cache_dir: Path | None = None) -> Path:
    """GitHub-safe path: ``item_icons/{id // 1000}/{id}.png``."""
    root = cache_dir if cache_dir is not None else icon_cache_dir()
    text = str(icon_id)
    return root / icon_shard_name(text) / f"{text}.png"


def resolve_icon_png_path(icon_id: str | int, *, cache_dir: Path | None = None) -> Path | None:
    """Return an existing icon path (sharded preferred, flat legacy fallback)."""
    root = cache_dir if cache_dir is not None else icon_cache_dir()
    text = str(icon_id)
    if not text.isdigit():
        return None
    sharded = root / icon_shard_name(text) / f"{text}.png"
    if sharded.is_file():
        return sharded
    legacy = root / f"{text}.png"
    if legacy.is_file():
        return legacy
    return None


def collect_icon_png_sources(icons_src: Path) -> dict[str, Path]:
    """Map icon id → source PNG (sharded preferred over flat)."""
    found: dict[str, Path] = {}
    if not icons_src.is_dir():
        return found
    for path in icons_src.glob("*.png"):
        if path.stem.isdigit():
            found[path.stem] = path
    for shard_dir in icons_src.iterdir():
        if not shard_dir.is_dir() or not shard_dir.name.isdigit():
            continue
        for path in shard_dir.glob("*.png"):
            if path.stem.isdigit():
                found[path.stem] = path
    return found


def export_icons_sharded(icons_src: Path, icons_dest: Path) -> int:
    """Write icons into GitHub-safe shards under ``icons_dest``.

    Flat AppData ``{id}.png`` files and already-sharded trees are both accepted.
    Expansion art (``expac-*.jpg`` / ``.png``) stays at the icon root.
    Returns the number of files written.
    """
    if icons_dest.exists():
        shutil.rmtree(icons_dest)
    icons_dest.mkdir(parents=True, exist_ok=True)
    written = 0
    for icon_id, src in collect_icon_png_sources(icons_src).items():
        dest = icon_png_path_sharded(icon_id, cache_dir=icons_dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        written += 1
    if icons_src.is_dir():
        for path in icons_src.iterdir():
            if not path.is_file():
                continue
            name = path.name.lower()
            if name.startswith("expac-") and name.endswith((".jpg", ".jpeg", ".png")):
                shutil.copy2(path, icons_dest / path.name)
                written += 1
    return written


def _read_cached_icon_png(path: Path | None) -> bytes | None:
    if path is None:
        return None
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if not is_png(data):
        return None
    record_cache("Item icons")
    return data


def collect_icon_data_uris(
    icon_ids: set[str],
    *,
    allow_network: bool = True,
    on_status: StatusFn | None = None,
) -> dict[str, str]:
    """Return icon_id → data URI. Missing icons are omitted (name links still work)."""
    ids = [str(icon_id) for icon_id in sorted(icon_ids) if icon_id and str(icon_id).isdigit()]
    cache_dir = icon_cache_dir()
    resolved = {
        icon_id: resolve_icon_png_path(icon_id, cache_dir=cache_dir) for icon_id in ids
    }
    missing = [icon_id for icon_id in ids if resolved.get(icon_id) is None]
    if missing and allow_network and on_status is not None:
        on_status("Fetching item icons from EQ Resource...", 0, len(missing))
    elif ids and on_status is not None:
        on_status("Using cached item icons...", 1, 1)

    loaded: dict[str, bytes] = {}
    cached_ids = [icon_id for icon_id in ids if icon_id not in missing]
    for icon_id in cached_ids:
        png = _read_cached_icon_png(resolved.get(icon_id))
        if png:
            loaded[icon_id] = png

    if missing and allow_network:
        from concurrent.futures import ThreadPoolExecutor, as_completed

        from inventory_parser.generate_log import submit_with_context

        fetched = 0
        workers = min(6, len(missing))
        if workers <= 1:
            for icon_id in missing:
                png = _load_icon_png(icon_id, allow_network=True)
                if png:
                    loaded[icon_id] = png
                fetched += 1
                if on_status is not None:
                    on_status(
                        f"Fetching item icons from EQ Resource... ({fetched}/{len(missing)})",
                        fetched,
                        len(missing),
                    )
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {
                    submit_with_context(pool, _load_icon_png, icon_id, allow_network=True): icon_id
                    for icon_id in missing
                }
                for fut in as_completed(futures):
                    icon_id = futures[fut]
                    png = fut.result()
                    if png:
                        loaded[icon_id] = png
                    fetched += 1
                    if on_status is not None:
                        on_status(
                            f"Fetching item icons from EQ Resource... ({fetched}/{len(missing)})",
                            fetched,
                            len(missing),
                        )
    elif missing:
        for icon_id in missing:
            png = _read_cached_icon_png(resolved.get(icon_id))
            if png:
                loaded[icon_id] = png

    out: dict[str, str] = {}
    for icon_id in ids:
        png = loaded.get(icon_id)
        if not png:
            continue
        b64 = base64.b64encode(png).decode("ascii")
        out[icon_id] = f"data:image/png;base64,{b64}"
    return out


def _load_icon_png(icon_id: str, *, allow_network: bool) -> bytes | None:
    if not icon_id.isdigit():
        return None
    existing = resolve_icon_png_path(icon_id)
    png = _read_cached_icon_png(existing)
    if png:
        return png
    if not allow_network:
        return None
    url = ICON_URL.format(icon_id=icon_id)
    try:
        data = http_get_bytes(
            url,
            timeout=20,
            user_agent=USER_AGENT,
            max_bytes=MAX_ICON_BYTES,
        )
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None
    if not is_png(data):
        record_problem(f"Item icon {url}: response was not a PNG")
        return None
    path = icon_png_path(icon_id)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    except OSError:
        # Cache write failed; still return the fetched icon bytes for this run.
        pass
    return data
