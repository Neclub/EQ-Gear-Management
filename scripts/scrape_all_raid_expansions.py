"""Scrape everything EQGM needs into AppData + EQGM-Web cache/ export.

Warms (EQGM-Web ``cache/`` compatible):
  - raid_bis_catalog.json / raid_bis_catalog_{slug}.json + raid_bis_item_cache.json
    (Favors of Fortune first: raidvendor / raidarmor / raidgear + Cloak of Fortune's Fool)
  - Type 7/8 (eqresource_search_cache, raidloot_cache, eqresource_aug_cache)
  - FoF Type 5 / Type 7 saved-search catalogs (fof_type5_catalog.json, fof_type7_catalog.json)
  - Type 18/19 catalogs + item meta
  - Type 5 catalog item ids → sockets / expansion / aug page caches
  - item_sockets, item_class, eqresource_expansion, eqresource_gear_tier
  - item_icons/{id//1000}/{id}.png  (GitHub-safe shards; ~1000 files per folder)

Also:
  - src/inventory_parser/data/spell_catalogs/ + spell_expansions_121_130.json
  - known *_r1_vendor_items.json for Gear T-Level (including fof_r1_vendor_items.json)
  - optional ``--push-eqgm-web`` commits/pushes cache/ to Neclub/EQGM-Web

Dev-only; not used by Generate Report.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from inventory_parser.cache_warm import (  # noqa: E402
    export_eqgm_web_cache,
    publish_eqgm_web_cache,
    warm_all_eqgm_caches,
)
from inventory_parser.eqresource_expansions import (  # noqa: E402
    EQRESOURCE_BY_SLUG,
    EQRESOURCE_RAID_EXPANSIONS,
    EqResourceExpansion,
)
from inventory_parser.gear_tiers import VENDOR_JSON_FILES  # noqa: E402
from inventory_parser.package_data import data_dir  # noqa: E402
from inventory_parser.raid_bis.catalog import (  # noqa: E402
    cache_path,
    fetch_catalog,
)
from inventory_parser.spell_scrape import (  # noqa: E402
    CLASS_ABBRS,
    EXPANSION_BY_IMAGE,
    LEVEL_MAX,
    LEVEL_MIN,
    catalog_key,
    parse_spell_search_html,
    spell_search_url,
)

USER_AGENT = "EQGM/1.0 (raid expansion scraper; local dev tool)"
SPELL_DELAY_SEC = 1.0
GEAR_DELAY_SEC = 0.05

# Same pattern as scripts/build_vendor_json.py (attrs may appear before href).
LINK_RE = re.compile(
    r'<a\s+(?:[^>]*?\s)?href=(?:"|\')?(?:https?://items\.eqresource\.com/)?'
    r'items\.php\?id=(?P<id>\d+)(?:"|\')?[^>]*>(?P<name>[^<]+)</a>',
    re.I,
)

_VENDOR_SKIP_MOD = None


def _vendor_should_skip(name: str, expansion_slug: str) -> bool:
    """Reuse skip rules from build_vendor_json.py (FoF mats/runes/containers, etc.)."""
    global _VENDOR_SKIP_MOD
    if _VENDOR_SKIP_MOD is None:
        path = ROOT / "scripts" / "build_vendor_json.py"
        spec = importlib.util.spec_from_file_location("build_vendor_json", path)
        if spec is None or spec.loader is None:
            return False
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _VENDOR_SKIP_MOD = mod
    return bool(_VENDOR_SKIP_MOD.should_skip(name, expansion_slug))


def _load_fof_aug_scrape_mod():
    path = ROOT / "scripts" / "scrape_fof_aug_catalogs.py"
    spec = importlib.util.spec_from_file_location("scrape_fof_aug_catalogs", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    # Package is already on sys.path; script imports inventory_parser.*.
    spec.loader.exec_module(mod)
    return mod

_ARMOR_SLOTS = {"Head", "Chest", "Arms", "Legs", "Feet", "Hands", "Wrist"}
_JEWELRY_SLOTS = {
    "Back",
    "Charm",
    "Ear",
    "Face",
    "Fingers",
    "Neck",
    "Shoulders",
    "Waist",
}
# Range can be jewelry (rangex) or bow; Secondary can be shield.
_WEAPON_SLOTS = {"Primary", "Secondary", "Ammo"}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _http_get(url: str, timeout: float = 60.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _item_kind(item: object) -> str:
    source = str(getattr(item, "source", "") or "").casefold()
    name = str(getattr(item, "name", "") or "").casefold()
    slots = {str(s) for s in (getattr(item, "slots", None) or [])}
    if "weapon" in source:
        return "weapon"
    if "raidarmor" in source:
        return "armor"
    if slots & _ARMOR_SLOTS:
        return "armor"
    if slots & _WEAPON_SLOTS:
        return "weapon"
    # Bows share Range with rangex jewelry; weapon source or name decides.
    if slots == {"Range"} and (
        "weapon" in source or "bow" in name or "recurve" in name
    ):
        return "weapon"
    if "raidgear" in source or slots & _JEWELRY_SLOTS or slots == {"Range"}:
        return "jewelry"
    return "other"



def scrape_vendor_items(expansion: EqResourceExpansion) -> list[dict]:
    if not expansion.raidvendor:
        return []
    html = _http_get(expansion.raidvendor)
    items: list[dict] = []
    seen: set[str] = set()
    for match in LINK_RE.finditer(html):
        name = match.group("name").strip()
        item_id = int(match.group("id"))
        if not name or name in seen:
            continue
        seen.add(name)
        items.append({"name": name, "item_id": item_id})
    items.sort(key=lambda row: row["name"].casefold())
    return items


def sync_legacy_vendor_json(
    expansion: EqResourceExpansion, items: list[dict]
) -> Path | None:
    """Refresh packaged R1 vendor name lists used by gear_tiers (not EQGM-Web cache)."""
    legacy = f"{expansion.slug}_r1_vendor_items.json"
    if legacy not in VENDOR_JSON_FILES or not items:
        return None
    tier_code = {
        "fof": "FOF-R1",
        "sor": "SOR-R1",
        "tob": "TOB-R1",
        "ls": "LS-R1",
        "nos": "NoS-R1",
    }.get(expansion.slug)
    if not tier_code:
        return None
    legacy_path = data_dir() / legacy
    legacy_items = [
        {"name": row["name"], "tier_code": tier_code, "item_id": row["item_id"]}
        for row in items
        if not _vendor_should_skip(str(row["name"]), expansion.slug)
    ]
    if not legacy_items:
        return None
    legacy_path.write_text(
        json.dumps({"tier_code": tier_code, "items": legacy_items}, indent=2) + "\n",
        encoding="utf-8",
    )
    return legacy_path


def refresh_fof_aug_catalogs(*, delay_sec: float) -> dict[str, int]:
    """Scrape FoF Type 5 / Type 7 saved searches into AppData (exported with cache/)."""
    from inventory_parser.slot2_augs.fof_type7 import (
        FOF_TYPE7_CATALOG_FILENAME,
        load_cached_fof_type7_augs,
        load_cached_fof_type7_rows,
    )
    from inventory_parser.slot2_augs.paths import appdata_dir
    from inventory_parser.type5_augs.recommend import (
        TYPE5_CATALOG_FILENAME,
        load_cached_type5_catalog,
    )

    mod = _load_fof_aug_scrape_mod()
    out_dir = appdata_dir()
    type7 = mod.scrape_type7(delay_sec=delay_sec)
    type5 = mod.scrape_type5(delay_sec=delay_sec)
    mod._write(out_dir / FOF_TYPE7_CATALOG_FILENAME, type7)
    mod._write(out_dir / TYPE5_CATALOG_FILENAME, type5)
    load_cached_fof_type7_rows.cache_clear()
    load_cached_fof_type7_augs.cache_clear()
    load_cached_type5_catalog.cache_clear()
    return {
        "fof_type7": len(type7.get("augs") or []),
        "fof_type5": len(type5.get("augs") or []),
    }


def scrape_spells_for_expansion(
    expansion: EqResourceExpansion,
    *,
    delay_sec: float,
    html_by_class: dict[str, str] | None = None,
) -> dict[str, object]:
    """Return per-class Rk. III spell map for one expansion (all levels)."""
    by_class: dict[str, dict[str, dict[str, object]]] = {}
    for index, class_abbr in enumerate(CLASS_ABBRS):
        if html_by_class is not None and class_abbr in html_by_class:
            html = html_by_class[class_abbr]
        else:
            if index and delay_sec > 0:
                time.sleep(delay_sec)
            url = spell_search_url(class_abbr=class_abbr, expac=expansion.spell_expac)
            html = _http_get(url, timeout=90)
        parsed = parse_spell_search_html(
            html,
            level_min=None,
            level_max=None,
            expansion_hint=expansion.name,
        )
        class_spells: dict[str, dict[str, object]] = {}
        for spell in parsed:
            # Keep rows that match this expansion (icon map or hint).
            if str(spell.get("expansion")) != expansion.name:
                continue
            key = catalog_key(int(spell["level"]), str(spell["name"]))
            class_spells[key] = {
                "level": spell["level"],
                "name": spell["name"],
                "expansion": spell["expansion"],
                "spell_id": spell["spell_id"],
            }
        by_class[class_abbr] = class_spells
    return {
        "version": 1,
        "slug": expansion.slug,
        "expansion": expansion.name,
        "source": "https://spells.eqresource.com/spellsearch.php",
        "fetched_at": _utc_now(),
        "spells": by_class,
    }


def write_spell_catalog(data: dict[str, object], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = str(data["slug"])
    path = out_dir / f"{slug}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def rebuild_high_level_spell_catalog(spell_dir: Path, output: Path) -> int:
    """Merge 121–130 rows from per-expansion spell catalogs into the shipping file."""
    catalog: dict[str, dict[str, dict[str, object]]] = {c: {} for c in CLASS_ABBRS}
    for path in sorted(spell_dir.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        spells = payload.get("spells")
        if not isinstance(spells, dict):
            continue
        for class_abbr, class_spells in spells.items():
            if class_abbr not in catalog or not isinstance(class_spells, dict):
                continue
            for key, entry in class_spells.items():
                if not isinstance(entry, dict):
                    continue
                level = int(entry.get("level") or 0)
                if level < LEVEL_MIN or level > LEVEL_MAX:
                    continue
                expansion = str(entry.get("expansion") or "")
                if expansion not in EXPANSION_BY_IMAGE.values():
                    continue
                catalog[class_abbr][key] = {
                    "level": level,
                    "name": entry["name"],
                    "expansion": expansion,
                    "spell_id": entry["spell_id"],
                }
    payload = {
        "version": 1,
        "source": "https://spells.eqresource.com/spellsearch.php",
        "level_min": LEVEL_MIN,
        "level_max": LEVEL_MAX,
        "spells": catalog,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return sum(len(v) for v in catalog.values())


def _count_kinds(items: list) -> dict[str, int]:
    counts = {"armor": 0, "jewelry": 0, "weapon": 0, "other": 0}
    for item in items:
        kind = _item_kind(item)
        counts[kind] = counts.get(kind, 0) + 1
    return counts


def select_expansions(only: list[str] | None) -> list[EqResourceExpansion]:
    if not only:
        return list(EQRESOURCE_RAID_EXPANSIONS)
    out: list[EqResourceExpansion] = []
    for token in only:
        key = token.strip().casefold()
        match = EQRESOURCE_BY_SLUG.get(key)
        if match is None:
            for exp in EQRESOURCE_RAID_EXPANSIONS:
                if exp.name.casefold() == key:
                    match = exp
                    break
        if match is None:
            raise SystemExit(f"Unknown expansion slug/name: {token!r}")
        out.append(match)
    return out


def scrape_one(
    expansion: EqResourceExpansion,
    *,
    do_gear: bool,
    do_spells: bool,
    hydrate: bool,
    dry_run: bool,
    spell_delay: float,
    data_root: Path,
    spell_html_by_class: dict[str, str] | None = None,
) -> dict[str, object]:
    summary: dict[str, object] = {
        "slug": expansion.slug,
        "expansion": expansion.name,
        "ok": True,
        "error": None,
    }
    spell_dir = data_root / "spell_catalogs"

    try:
        if do_gear:
            if dry_run:
                summary["gear"] = "dry-run"
            else:
                catalog = fetch_catalog(
                    force_refresh=True,
                    allow_network=True,
                    hydrate=hydrate,
                    polite_delay_s=GEAR_DELAY_SEC,
                    expansion=expansion.name,
                )
                kinds = _count_kinds(catalog.items)
                catalog_file = cache_path(expansion.name)
                summary.update(
                    {
                        "armor": kinds["armor"],
                        "jewelry": kinds["jewelry"],
                        "weapon": kinds["weapon"],
                        "other": kinds["other"],
                        "total_items": len(catalog.items),
                        "warning": catalog.warning,
                        "appdata_catalog": catalog_file.name,
                        "vendor_in_catalog": bool(catalog.vendor and catalog.vendor.items),
                    }
                )
                try:
                    vendor_items = scrape_vendor_items(expansion)
                except (urllib.error.URLError, TimeoutError, OSError) as exc:
                    vendor_items = []
                    summary["vendor_error"] = str(exc)
                summary["vendor"] = len(vendor_items)
                sync_legacy_vendor_json(expansion, vendor_items)

        if do_spells:
            if dry_run:
                summary["spells"] = "dry-run"
            else:
                spell_data = scrape_spells_for_expansion(
                    expansion,
                    delay_sec=spell_delay,
                    html_by_class=spell_html_by_class,
                )
                write_spell_catalog(spell_data, spell_dir)
                spell_count = sum(
                    len(v) for v in spell_data["spells"].values()  # type: ignore[union-attr]
                )
                summary["spells"] = spell_count
    except Exception as exc:  # noqa: BLE001 - continue batch on per-host failure
        summary["ok"] = False
        summary["error"] = str(exc)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Comma-separated expansion slugs/names for raid+spell (default: all)",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gear-only", action="store_true", help="Raid catalogs only")
    mode.add_argument("--spells-only", action="store_true", help="Spell catalogs only")
    mode.add_argument(
        "--augs-only",
        action="store_true",
        help="Type 5/7/8/18 catalogs + item maps/icons only",
    )
    parser.add_argument(
        "--skip-hydrate",
        action="store_true",
        help="Skip raid item-page hydrate (faster; thinner item cache)",
    )
    parser.add_argument(
        "--skip-item-maps",
        action="store_true",
        help="Skip sockets/class/expansion/gear-tier/aug page warming",
    )
    parser.add_argument(
        "--skip-icons",
        action="store_true",
        help="Skip item_icons downloads",
    )
    parser.add_argument(
        "--force-item-maps",
        action="store_true",
        help="Re-fetch item map pages even when cached",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Resolve expansion list only; do not fetch or write",
    )
    parser.add_argument(
        "--spell-delay",
        type=float,
        default=SPELL_DELAY_SEC,
        help="Seconds between spellsearch requests",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Override package data dir for spell catalogs (tests)",
    )
    parser.add_argument(
        "--export-cache",
        type=Path,
        default=None,
        help="EQGM-Web cache/ export dir (default: <repo>/cache_export)",
    )
    parser.add_argument(
        "--no-export-cache",
        action="store_true",
        help="Skip writing the EQGM-Web cache/ export directory",
    )
    parser.add_argument(
        "--push-eqgm-web",
        action="store_true",
        help="Commit + push exported cache/ to Neclub/EQGM-Web (icons sharded for GitHub)",
    )
    parser.add_argument(
        "--no-push-eqgm-web",
        action="store_true",
        help="Do not push to EQGM-Web (default unless --push-eqgm-web)",
    )
    parser.add_argument(
        "--eqgm-web-dir",
        type=Path,
        default=None,
        help="Local EQGM-Web clone (default: sibling EQGM_Web / EQGM-Web, else clone)",
    )
    args = parser.parse_args(argv)

    do_gear = not args.spells_only and not args.augs_only
    do_spells = not args.gear_only and not args.augs_only
    do_augs = not args.gear_only and not args.spells_only
    do_maps = do_augs or do_gear
    if args.skip_item_maps:
        do_maps = False
    do_icons = do_maps and not args.skip_icons

    only = [p for p in args.only.split(",") if p.strip()] if args.only else None
    expansions = select_expansions(only)
    data_root = args.data_dir or data_dir()
    export_dir = None if args.no_export_cache else (args.export_cache or (ROOT / "cache_export"))

    print(
        f"Targets: expansions={len(expansions)} gear={do_gear} augs={do_augs} "
        f"spells={do_spells} item_maps={do_maps} icons={do_icons}"
    )
    if args.dry_run:
        for expansion in expansions:
            print(f"  would scrape {expansion.name} ({expansion.slug})")
        return 0

    results: list[dict[str, object]] = []
    if do_gear or do_spells:
        for expansion in expansions:
            print(f"\n=== {expansion.name} ({expansion.slug}) ===")
            summary = scrape_one(
                expansion,
                do_gear=do_gear,
                do_spells=do_spells,
                hydrate=not args.skip_hydrate,
                dry_run=False,
                spell_delay=args.spell_delay,
                data_root=data_root,
            )
            results.append(summary)
            if summary.get("ok"):
                bits = []
                for key in (
                    "armor",
                    "jewelry",
                    "weapon",
                    "vendor",
                    "spells",
                    "total_items",
                    "appdata_catalog",
                ):
                    if key in summary:
                        bits.append(f"{key}={summary[key]}")
                print("  " + (", ".join(bits) if bits else "ok"))
                if summary.get("warning"):
                    print(f"  warning: {summary['warning']}")
            else:
                print(f"  FAILED: {summary.get('error')}")

    if do_augs or do_maps or do_icons:
        print("\n=== Shared EQGM caches (augs / maps / icons) ===")
        if do_augs and not args.dry_run:
            print("  Refreshing FoF Type 5 / Type 7 catalogs...")
            try:
                fof_counts = refresh_fof_aug_catalogs(delay_sec=args.spell_delay)
                print(
                    f"  FoF catalogs: type7={fof_counts['fof_type7']} "
                    f"type5={fof_counts['fof_type5']}"
                )
            except Exception as exc:  # noqa: BLE001 — continue warm with prior AppData
                print(f"  FoF aug catalog refresh FAILED: {exc}")
        # Raid catalogs already refreshed above when do_gear; do not fetch twice.
        warm_all_eqgm_caches(
            do_raid=False,
            do_augs=do_augs,
            do_item_maps=do_maps,
            do_icons=do_icons,
            force_refresh_maps=args.force_item_maps,
            polite_delay_s=GEAR_DELAY_SEC,
        )

    if do_spells:
        high_level = data_root / "spell_expansions_121_130.json"
        total = rebuild_high_level_spell_catalog(data_root / "spell_catalogs", high_level)
        print(f"\nRebuilt {high_level.name}: {total} Rk. III spells (levels {LEVEL_MIN}-{LEVEL_MAX})")

    if export_dir is not None and (do_gear or do_augs or do_maps or do_icons):
        written = export_eqgm_web_cache(export_dir, include_icons=do_icons)
        print(f"\nEQGM-Web cache export -> {export_dir}")
        print(f"  copied {len(written)} entr(y/ies): {', '.join(written) or '(none)'}")
        # Icons are rewritten as item_icons/{id//1000}/{id}.png for GitHub's ~1000/dir limit.
        do_push = args.push_eqgm_web and not args.no_push_eqgm_web
        if do_push:
            try:
                publish_eqgm_web_cache(
                    export_dir,
                    repo_dir=args.eqgm_web_dir,
                    repo_root=ROOT,
                    include_icons=do_icons,
                    push=True,
                )
            except Exception as exc:  # noqa: BLE001 — surface git/network failures clearly
                print(f"\nEQGM-Web push FAILED: {exc}")
                return 1

    failed = [r for r in results if not r.get("ok")]
    print(f"\nDone. expansion steps {len(results) - len(failed)}/{len(results)} ok.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
