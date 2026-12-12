"""Warm every EQGM AppData cache that Generate Report / EQGM-Web prebuilt seed use.

Dev-only helper used by ``scripts/scrape_all_raid_expansions.py``.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from collections.abc import Callable, Iterable
from datetime import datetime, timezone
from pathlib import Path

from inventory_parser.eqresource_expansions import EQRESOURCE_RAID_EXPANSIONS
from inventory_parser.prebuilt_cache import GITHUB_OWNER, GITHUB_REPO
from inventory_parser.raid_bis.catalog import (
    _load_json,
    cache_path,
    fetch_catalog,
    item_cache_path,
)
from inventory_parser.raid_bis.icons import collect_icon_data_uris, export_icons_sharded
from inventory_parser.slot2_augs.chest_class import fetch_item_classes
from inventory_parser.slot2_augs.eqresource_augs import (
    resolve_eqresource_augs,
    resolve_item_expansions,
)
from inventory_parser.slot2_augs.eqresource_gear_tier import resolve_item_gear_tiers
from inventory_parser.slot2_augs.eqresource_search import fetch_eqresource_catalog
from inventory_parser.slot2_augs.item_sockets import resolve_type5_slots, resolve_type78_slots
from inventory_parser.slot2_augs.paths import (
    CACHE_FILENAMES,
    ICON_CACHE_DIRNAME,
    appdata_dir,
    list_raid_bis_catalog_files,
)
from inventory_parser.slot2_augs.profiles import PROFILES
from inventory_parser.slot2_augs.raidloot import fetch_catalog as fetch_raidloot_catalog
from inventory_parser.type18_augs.catalog import fetch_type18_catalog
from inventory_parser.type5_augs.build import TYPE5_CATALOG_URL

StatusFn = Callable[[str], None]

EQGM_WEB_REMOTE = f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}.git"
EQGM_WEB_BRANCH = "main"

_ITEM_ID_RE = re.compile(r"items\.php\?id=(\d+)", re.IGNORECASE)


def _ascii_console(message: str) -> str:
    """Keep status printable on Windows cp1252 consoles."""
    return (
        message.replace("\u2192", "->")
        .replace("\u2026", "...")
        .replace("\u2014", "-")
        .replace("\u2013", "-")
    )


def _status(on_status: StatusFn | None, message: str) -> None:
    text = _ascii_console(message)
    if on_status is not None:
        on_status(text)
    print(text)


def _http_get_text(url: str) -> str:
    from inventory_parser.http_fetch import http_get_text
    from inventory_parser.slot2_augs.eqresource_augs import USER_AGENT

    return http_get_text(url, timeout=60.0, user_agent=USER_AGENT)


def collect_ids_from_html(html: str) -> set[int]:
    return {int(m) for m in _ITEM_ID_RE.findall(html or "")}


def collect_item_ids_from_raid_catalogs(root: Path | None = None) -> set[int]:
    base = root if root is not None else appdata_dir()
    ids: set[int] = set()
    for path in list_raid_bis_catalog_files(base):
        data = _load_json(path)
        catalog = data.get("catalog") if isinstance(data.get("catalog"), dict) else data
        items = catalog.get("items") if isinstance(catalog, dict) else None
        if not isinstance(items, list):
            continue
        for row in items:
            if isinstance(row, dict) and row.get("item_id"):
                ids.add(int(row["item_id"]))
        vendor = data.get("vendor") if isinstance(data.get("vendor"), dict) else None
        if vendor and isinstance(vendor.get("items"), list):
            for row in vendor["items"]:
                if isinstance(row, dict) and row.get("item_id"):
                    ids.add(int(row["item_id"]))
    return ids


def collect_item_ids_from_search_cache(root: Path | None = None) -> set[int]:
    base = root if root is not None else appdata_dir()
    path = base / "eqresource_search_cache.json"
    data = _load_json(path)
    ids: set[int] = set()
    for _profile, entry in data.items():
        if not isinstance(entry, dict):
            continue
        for row in entry.get("rows") or []:
            if isinstance(row, dict) and row.get("item_id"):
                ids.add(int(row["item_id"]))
    return ids


def collect_item_ids_from_type18_cache(root: Path | None = None) -> set[int]:
    base = root if root is not None else appdata_dir()
    path = base / "eqresource_type18_catalog_cache.json"
    data = _load_json(path)
    ids: set[int] = set()
    for row in data.get("rows") or []:
        if isinstance(row, dict) and row.get("item_id"):
            ids.add(int(row["item_id"]))
    return ids


def collect_icon_ids_from_raid_item_cache(root: Path | None = None) -> set[str]:
    base = root if root is not None else appdata_dir()
    data = _load_json(base / "raid_bis_item_cache.json")
    icons: set[str] = set()
    for key, entry in data.items():
        if key == "_version" or not isinstance(entry, dict):
            continue
        item = entry.get("item") if isinstance(entry.get("item"), dict) else entry
        icon = item.get("icon_id") if isinstance(item, dict) else None
        if icon and str(icon).isdigit():
            icons.add(str(icon))
        inspect = entry.get("inspect")
        if isinstance(inspect, dict):
            for field in ("iconId", "icon_id"):
                val = inspect.get(field)
                if val and str(val).isdigit():
                    icons.add(str(val))
    return icons


def scrape_type5_catalog_ids(*, allow_network: bool = True) -> set[int]:
    """Item ids from the AppData Type 5 catalog (live search only as fallback)."""
    from inventory_parser.type5_augs.recommend import load_cached_type5_catalog

    cached = {a.item_id for a in load_cached_type5_catalog()}
    if cached:
        return cached
    if not allow_network:
        return set()
    try:
        html = _http_get_text(TYPE5_CATALOG_URL)
    except Exception as exc:  # noqa: BLE001
        print(f"Type 5 catalog fetch failed: {exc}")
        return set()
    return collect_ids_from_html(html)


def scrape_fof_type7_catalog_ids() -> set[int]:
    """Item ids from the AppData FoF Type 7 catalog."""
    from inventory_parser.slot2_augs.fof_type7 import load_cached_fof_type7_rows

    return {r.item_id for r in load_cached_fof_type7_rows()}


def warm_raid_bis_expansions(
    expansions: Iterable | None = None,
    *,
    hydrate: bool = True,
    polite_delay_s: float = 0.05,
    on_status: StatusFn | None = None,
) -> dict[str, object]:
    """Force-refresh raid armor/jewelry/weapons catalogs for each expansion."""
    targets = list(expansions) if expansions is not None else list(EQRESOURCE_RAID_EXPANSIONS)
    summary: dict[str, object] = {"expansions": {}}
    for exp in targets:
        name = exp.name if hasattr(exp, "name") else str(exp)
        _status(on_status, f"Raid BiS: {name}")
        catalog = fetch_catalog(
            force_refresh=True,
            allow_network=True,
            hydrate=hydrate,
            polite_delay_s=polite_delay_s,
            expansion=name,
        )
        summary["expansions"][getattr(exp, "slug", name)] = {
            "items": len(catalog.items),
            "file": cache_path(name).name,
            "warning": catalog.warning,
        }
    return summary


def warm_type78_catalogs(
    *,
    force_refresh: bool = True,
    on_status: StatusFn | None = None,
) -> dict[str, int]:
    """Refresh EQ Resource type 7/8 search caches (and raidloot shield merge)."""
    counts: dict[str, int] = {}
    for profile in PROFILES:
        _status(on_status, f"Type 7/8 catalog: {profile}")
        # Primary EQ Resource search cache.
        eqr = fetch_eqresource_catalog(profile, force_refresh=force_refresh, allow_network=True)
        # Full path also refreshes raidloot_cache shield merge used as fallback.
        raidloot = fetch_raidloot_catalog(profile, force_refresh=force_refresh)
        counts[profile] = max(len(eqr.augs), len(raidloot.augs))
    return counts


def warm_type18_catalog(
    *,
    force_refresh: bool = True,
    on_status: StatusFn | None = None,
) -> int:
    _status(on_status, "Type 18/19 catalog…")
    result = fetch_type18_catalog(force_refresh=force_refresh, allow_network=True)
    return len(result.entries)


def warm_item_maps(
    item_ids: Iterable[int],
    *,
    aug_ids: Iterable[int] | None = None,
    force_refresh: bool = False,
    polite_delay_s: float = 0.05,
    on_status: StatusFn | None = None,
) -> dict[str, int]:
    """Warm sockets/class/expansion/gear-tier for gear+aug ids.

    Type 7/8 aug *page* cache is only warmed for ``aug_ids`` (search/catalog
    augs). Passing every raid armor id here previously looked hung: thousands
    of item fetches × 3 profiles with no progress output.
    """
    ids = sorted({int(i) for i in item_ids if int(i) > 0})
    aug_only = sorted({int(i) for i in (aug_ids or ()) if int(i) > 0})
    _status(
        on_status,
        f"Item maps for {len(ids)} item id(s); aug pages for {len(aug_only)}…",
    )

    def _prog(label: str) -> Callable[[int, int], None]:
        def cb(done: int, total: int) -> None:
            if total and (done == total or done % 25 == 0 or done == 1):
                _status(on_status, f"{label} ({done}/{total})")

        return cb

    resolve_type78_slots(
        ids,
        force_refresh=force_refresh,
        polite_delay_s=polite_delay_s,
        on_progress=_prog("Sockets (type 7/8)"),
    )
    resolve_type5_slots(
        ids,
        force_refresh=force_refresh,
        polite_delay_s=polite_delay_s,
        on_progress=_prog("Sockets (type 5)"),
    )
    # Class cache: fetch each id (no batch helper that writes for arbitrary ids).
    for index, item_id in enumerate(ids, start=1):
        fetch_item_classes(item_id, force_refresh=force_refresh)
        if index == 1 or index == len(ids) or index % 25 == 0:
            _status(on_status, f"Item classes ({index}/{len(ids)})")
    resolve_item_expansions(
        ids,
        force_refresh=force_refresh,
        polite_delay_s=polite_delay_s,
        on_progress=_prog("Expansions"),
    )
    resolve_item_gear_tiers(
        ids,
        force_refresh=force_refresh,
        polite_delay_s=polite_delay_s,
        on_progress=_prog("Gear T-levels"),
    )
    # Aug page hydrate is already done inside fetch_eqresource_catalog when
    # catalogs are force-refreshed. Only top up missing aug ids (e.g. Type 5).
    if aug_only:
        for profile in PROFILES:
            _status(
                on_status,
                f"Type 7/8 aug pages ({profile}) — {len(aug_only)} id(s)…",
            )
            # Chunk with progress so long runs do not look frozen.
            chunk = 50
            for start in range(0, len(aug_only), chunk):
                batch = aug_only[start : start + chunk]
                resolve_eqresource_augs(
                    batch,
                    profile,
                    force_refresh=force_refresh,
                    polite_delay_s=polite_delay_s,
                    allow_network=True,
                )
                done = min(start + chunk, len(aug_only))
                _status(
                    on_status,
                    f"Type 7/8 aug pages ({profile}) ({done}/{len(aug_only)})",
                )
    return {"item_ids": len(ids), "aug_ids": len(aug_only)}


def warm_icons(
    icon_ids: Iterable[str | int],
    *,
    on_status: StatusFn | None = None,
) -> int:
    ids = {str(i) for i in icon_ids if str(i).isdigit()}
    _status(on_status, f"Item icons ({len(ids)})…")

    def status(message: str, done: int, total: int) -> None:
        _status(on_status, message)

    uris = collect_icon_data_uris(ids, allow_network=True, on_status=status)
    return len(uris)


def export_eqgm_web_cache(
    export_dir: Path,
    *,
    appdata: Path | None = None,
    include_icons: bool = True,
) -> list[str]:
    """Copy AppData caches into an EQGM-Web ``cache/`` tree for upload.

    Icons are always rewritten into ``item_icons/{id // 1000}/{id}.png`` so the
    GitHub directory listing stays under ~1000 files per folder.
    """
    src_root = appdata if appdata is not None else appdata_dir()
    export_dir.mkdir(parents=True, exist_ok=True)
    written: list[str] = []

    for name in CACHE_FILENAMES:
        src = src_root / name
        if src.is_file():
            shutil.copy2(src, export_dir / name)
            written.append(name)

    for path in list_raid_bis_catalog_files(src_root):
        if path.name in written:
            continue
        shutil.copy2(path, export_dir / path.name)
        written.append(path.name)

    if include_icons:
        icons_src = src_root / ICON_CACHE_DIRNAME
        icons_dest = export_dir / ICON_CACHE_DIRNAME
        if icons_src.is_dir():
            count = export_icons_sharded(icons_src, icons_dest)
            written.append(f"{ICON_CACHE_DIRNAME}/ ({count} files)")

    return written


def default_eqgm_web_dirs(repo_root: Path | None = None) -> list[Path]:
    """Candidate local clones: sibling ``EQGM_Web`` / ``EQGM-Web``, then ``.eqgm_web_clone``."""
    root = repo_root if repo_root is not None else Path.cwd()
    parent = root.parent
    return [
        parent / "EQGM_Web",
        parent / "EQGM-Web",
        root / ".eqgm_web_clone",
    ]


def resolve_eqgm_web_dir(
    explicit: Path | None = None,
    *,
    repo_root: Path | None = None,
) -> Path:
    """Return an existing EQGM-Web clone, or the preferred clone target path."""
    if explicit is not None:
        return explicit.resolve()
    for candidate in default_eqgm_web_dirs(repo_root):
        if (candidate / ".git").exists() and (candidate / "cache").is_dir():
            return candidate.resolve()
    # Prefer sibling EQGM_Web name (matches this machine's local clone).
    return default_eqgm_web_dirs(repo_root)[0].resolve()


def _git(
    repo: Path,
    *args: str,
    check: bool = True,
    capture: bool = True,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    # Allow callers to set author without touching git config (same as wiki push).
    if "GIT_AUTHOR_NAME" not in env and env.get("USERNAME"):
        env.setdefault("GIT_AUTHOR_NAME", env["USERNAME"])
        env.setdefault("GIT_COMMITTER_NAME", env["USERNAME"])
    if "GIT_AUTHOR_EMAIL" not in env:
        env.setdefault("GIT_AUTHOR_EMAIL", "eqgm-cache-bot@users.noreply.github.com")
        env.setdefault("GIT_COMMITTER_EMAIL", env["GIT_AUTHOR_EMAIL"])
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=check,
        capture_output=capture,
        text=True,
        env=env,
    )


def ensure_eqgm_web_clone(
    repo_dir: Path,
    *,
    remote: str = EQGM_WEB_REMOTE,
    branch: str = EQGM_WEB_BRANCH,
    pull: bool = True,
    on_status: StatusFn | None = None,
) -> Path:
    """Clone EQGM-Web if needed; fast-forward ``branch`` when already a clone."""
    repo_dir = repo_dir.resolve()
    if not (repo_dir / ".git").exists():
        _status(on_status, f"Cloning {remote} → {repo_dir}")
        repo_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--branch", branch, remote, str(repo_dir)],
            check=True,
            capture_output=True,
            text=True,
        )
        return repo_dir
    if not pull:
        return repo_dir
    remotes = _git(repo_dir, "remote", check=False)
    if "origin" not in (remotes.stdout or "").split():
        _status(on_status, f"EQGM-Web clone has no origin remote; skip pull ({repo_dir})")
        return repo_dir
    _status(on_status, f"Updating EQGM-Web clone ({repo_dir})")
    _git(repo_dir, "fetch", "origin", branch)
    _git(repo_dir, "merge", "--ff-only", f"origin/{branch}")
    return repo_dir


def sync_export_into_eqgm_web_cache(
    export_dir: Path,
    repo_dir: Path,
    *,
    include_icons: bool = True,
) -> list[str]:
    """Copy exported cache files into ``repo_dir/cache/`` (merge icons; keep extras)."""
    cache_dir = repo_dir / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    updated: list[str] = []

    for path in sorted(export_dir.iterdir()):
        if path.name == ICON_CACHE_DIRNAME:
            continue
        if not path.is_file():
            continue
        dest = cache_dir / path.name
        shutil.copy2(path, dest)
        updated.append(path.name)

    if include_icons:
        icons_src = export_dir / ICON_CACHE_DIRNAME
        icons_dest = cache_dir / ICON_CACHE_DIRNAME
        if icons_src.is_dir():
            icons_dest.mkdir(parents=True, exist_ok=True)
            # Merge: write/overwrite exported shards; leave other remote icons alone.
            for path in icons_src.rglob("*"):
                if not path.is_file():
                    continue
                rel = path.relative_to(icons_src)
                dest = icons_dest / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, dest)
            updated.append(f"{ICON_CACHE_DIRNAME}/")

    return updated


def publish_eqgm_web_cache(
    export_dir: Path,
    *,
    repo_dir: Path | None = None,
    repo_root: Path | None = None,
    remote: str = EQGM_WEB_REMOTE,
    branch: str = EQGM_WEB_BRANCH,
    commit_message: str | None = None,
    include_icons: bool = True,
    push: bool = True,
    pull: bool = True,
    on_status: StatusFn | None = None,
) -> dict[str, object]:
    """Sync ``export_dir`` into the EQGM-Web ``cache/`` tree and push to GitHub."""
    if not export_dir.is_dir():
        raise FileNotFoundError(f"Export dir missing: {export_dir}")

    target = resolve_eqgm_web_dir(repo_dir, repo_root=repo_root)
    ensure_eqgm_web_clone(
        target, remote=remote, branch=branch, pull=pull, on_status=on_status
    )
    updated = sync_export_into_eqgm_web_cache(
        export_dir, target, include_icons=include_icons
    )
    _status(on_status, f"Synced {len(updated)} cache entr(y/ies) into {target / 'cache'}")

    _git(target, "add", "--", "cache")
    status = _git(target, "status", "--porcelain", "--", "cache")
    if not status.stdout.strip():
        _status(on_status, "EQGM-Web cache already up to date (nothing to commit)")
        return {"repo": str(target), "updated": updated, "committed": False, "pushed": False}

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    message = commit_message or f"Update prebuilt cache from EQGM scrape ({stamp})"
    _git(target, "commit", "-m", message)
    pushed = False
    if push:
        _status(on_status, f"Pushing EQGM-Web {branch}…")
        _git(target, "push", "origin", branch)
        pushed = True
        _status(
            on_status,
            f"Pushed https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/tree/{branch}/cache",
        )
    return {
        "repo": str(target),
        "updated": updated,
        "committed": True,
        "pushed": pushed,
        "message": message,
    }


def warm_all_eqgm_caches(
    *,
    expansions: Iterable | None = None,
    do_raid: bool = True,
    do_augs: bool = True,
    do_item_maps: bool = True,
    do_icons: bool = True,
    hydrate_raid: bool = True,
    force_refresh_maps: bool = False,
    polite_delay_s: float = 0.05,
    on_status: StatusFn | None = None,
) -> dict[str, object]:
    """Run the full AppData cache warm used by EQGM + EQGM-Web prebuilt seed."""
    summary: dict[str, object] = {}
    if do_raid:
        summary["raid_bis"] = warm_raid_bis_expansions(
            expansions,
            hydrate=hydrate_raid,
            polite_delay_s=polite_delay_s,
            on_status=on_status,
        )
    if do_augs:
        summary["type78"] = warm_type78_catalogs(force_refresh=True, on_status=on_status)
        summary["type18"] = warm_type18_catalog(force_refresh=True, on_status=on_status)
        type5_ids = scrape_type5_catalog_ids(allow_network=True)
        fof_type7_ids = scrape_fof_type7_catalog_ids()
        summary["type5_catalog_ids"] = len(type5_ids)
        summary["fof_type7_catalog_ids"] = len(fof_type7_ids)
    else:
        type5_ids = set()
        fof_type7_ids = set()

    if do_item_maps:
        ids: set[int] = set()
        ids |= collect_item_ids_from_raid_catalogs()
        search_ids = collect_item_ids_from_search_cache()
        type18_ids = collect_item_ids_from_type18_cache()
        ids |= search_ids
        ids |= type18_ids
        ids |= type5_ids
        ids |= fof_type7_ids
        # Also ids already in raid item cache keys.
        item_cache = _load_json(item_cache_path())
        for key in item_cache:
            if key != "_version" and str(key).isdigit():
                ids.add(int(key))
        # Aug page fetches: search/type5/type18 augs only — not raid armor/weapons.
        aug_ids = set(search_ids) | set(type5_ids) | set(fof_type7_ids) | set(type18_ids)
        summary["item_maps"] = warm_item_maps(
            ids,
            aug_ids=aug_ids,
            force_refresh=force_refresh_maps,
            polite_delay_s=polite_delay_s,
            on_status=on_status,
        )

    if do_icons:
        icons = collect_icon_ids_from_raid_item_cache()
        # Pull icon ids from raid catalog rows too.
        for path in list_raid_bis_catalog_files():
            data = _load_json(path)
            catalog = data.get("catalog") if isinstance(data.get("catalog"), dict) else {}
            for row in catalog.get("items") or []:
                if isinstance(row, dict) and row.get("icon_id"):
                    icons.add(str(row["icon_id"]))
        summary["icons"] = warm_icons(icons, on_status=on_status)

    return summary
