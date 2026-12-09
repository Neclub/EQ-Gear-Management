"""Scrape FoF Type 5 / Type 7 saved searches into EQGM AppData cache JSON.

Outputs (also exported to EQGM-Web ``cache/``):
  %LOCALAPPDATA%\\EQGM\\fof_type5_catalog.json
  %LOCALAPPDATA%\\EQGM\\fof_type7_catalog.json

Runtime report generation reads these AppData files (seeded from EQGM-Web) and
does not hit the catalog searches. Type 7 entries include lore, slots, and aug
types so Type 7/8 suggestions can pin a FoF aug without fetching the saved-search
page again.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from dataclasses import replace

from inventory_parser.eqresource_item_page import get_eqresource_item_html
from inventory_parser.http_fetch import http_get_text
from inventory_parser.slot2_augs.aug_stats import clean_stats, legacy_from_stats
from inventory_parser.slot2_augs.eqresource_augs import (
    USER_AGENT,
    _SLOT_RE,
    _allowed_from_eqr_slot_text,
    parse_eqresource_aug_html,
    parse_eqresource_lore_flag,
    parse_eqresource_lore_group,
)
from inventory_parser.slot2_augs.fof_type7 import (
    FOF_TYPE7_CATALOG_FILENAME,
    FOF_TYPE7_URL,
    load_cached_fof_type7_augs,
    load_cached_fof_type7_rows,
)
from inventory_parser.slot2_augs.paths import appdata_dir
from inventory_parser.slot2_augs.raidloot import (
    AugCandidate,
    TYPE78_AUG_TYPES,
    _candidate_to_dict,
    is_type78_aug,
    parse_aug_slot_types,
)
from inventory_parser.type5_augs.recommend import (
    TYPE5_CATALOG_FILENAME,
    TYPE5_CATALOG_URL,
    load_cached_type5_catalog,
)
from inventory_parser.type18_augs.catalog import fetch_paginated_search_rows

REQUEST_DELAY_SEC = 0.75


def _fetch_page(base_url: str, page: int) -> str:
    url = base_url if page == 1 else f"{base_url}&page={page}"
    return http_get_text(url, timeout=45.0, user_agent=USER_AGENT)


def scrape_type7(*, delay_sec: float) -> dict:
    print(f"Fetching Type 7 search: {FOF_TYPE7_URL}")
    pages_fetched = 0

    def fetch_page(page: int) -> str:
        nonlocal pages_fetched
        if pages_fetched > 0:
            time.sleep(delay_sec)
        pages_fetched += 1
        return _fetch_page(FOF_TYPE7_URL, page)

    rows = fetch_paginated_search_rows(fetch_page=fetch_page)
    rows = sorted(rows, key=lambda r: (r.name.casefold(), r.item_id))
    print(f"  {len(rows)} Type 7 search rows; resolving item pages…")

    augs: list[dict] = []
    skipped: list[str] = []
    for index, row in enumerate(rows, start=1):
        if index > 1:
            time.sleep(delay_sec)
        html = get_eqresource_item_html(row.item_id, allow_network=True) or ""
        # Profile only affects focus_heroic; store full stats and retag at load.
        aug = parse_eqresource_aug_html(
            html, "dex", item_id=row.item_id, name_hint=row.name
        )
        types = parse_aug_slot_types(html)
        if aug is None and (types & TYPE78_AUG_TYPES) and row.stats:
            # Weapon-only pages often omit AC/HP; keep search-table stats.
            stats = clean_stats(row.stats)
            focus, ac, hp, atk = legacy_from_stats(stats, "dex")
            slot_m = _SLOT_RE.search(html)
            slot_text = slot_m.group(1).strip() if slot_m else ""
            slot_text = " ".join(slot_text.split())
            allowed = _allowed_from_eqr_slot_text(slot_text)
            aug = AugCandidate(
                item_id=row.item_id,
                name=row.name,
                profile="dex",
                focus_heroic=focus,
                ac=ac,
                hp=hp,
                atk=atk,
                slot_text=slot_text,
                allowed_bases=allowed,
                ear_only=allowed == frozenset({"Ear"}),
                lore=parse_eqresource_lore_flag(html),
                lore_group=parse_eqresource_lore_group(html),
                source="EQ Resource",
                stats=stats,
                aug_types=types,
            )
        if aug is None or not is_type78_aug(aug, require_known=True):
            skipped.append(f"{row.item_id} {row.name}")
            print(f"  [{index}/{len(rows)}] SKIP {row.item_id} {row.name}")
            continue
        if row.stats:
            stats = clean_stats({**aug.stats, **row.stats})
            focus, ac, hp, atk = legacy_from_stats(stats, "dex")
            aug = replace(
                aug,
                name=row.name or aug.name,
                stats=stats,
                focus_heroic=focus,
                ac=ac,
                hp=hp,
                atk=atk,
            )
        payload = _candidate_to_dict(aug)
        augs.append(payload)
        group = aug.lore_group or "-"
        print(
            f"  [{index}/{len(rows)}] {aug.item_id} {aug.name} "
            f"lore={aug.lore} group={group} types={sorted(aug.aug_types)}"
        )
    if skipped:
        print(f"  Skipped {len(skipped)} non-type-7/8 rows")
    if not augs:
        raise SystemExit("No FoF Type 7 augs scraped")

    return {
        "version": 2,
        "source": FOF_TYPE7_URL,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "augs": augs,
    }


def scrape_type5(*, delay_sec: float) -> dict:
    print(f"Fetching Type 5 search: {TYPE5_CATALOG_URL}")
    pages_fetched = 0

    def fetch_page(page: int) -> str:
        nonlocal pages_fetched
        if pages_fetched > 0:
            time.sleep(delay_sec)
        pages_fetched += 1
        return _fetch_page(TYPE5_CATALOG_URL, page)

    rows = fetch_paginated_search_rows(fetch_page=fetch_page)
    rows = sorted(rows, key=lambda r: (r.name.casefold(), r.item_id))
    print(f"  {len(rows)} Type 5 search rows; resolving Lore flags…")

    augs: list[dict] = []
    for index, row in enumerate(rows, start=1):
        if index > 1:
            time.sleep(delay_sec)
        html = get_eqresource_item_html(row.item_id, allow_network=True)
        lore = parse_eqresource_lore_flag(html or "")
        group = parse_eqresource_lore_group(html or "") if html else None
        augs.append(
            {
                "item_id": int(row.item_id),
                "name": str(row.name),
                "stats": dict(row.stats or {}),
                "lore": bool(lore),
                "lore_group": group,
            }
        )
        print(f"  [{index}/{len(rows)}] {row.item_id} {row.name} lore={lore}")

    return {
        "version": 1,
        "source": TYPE5_CATALOG_URL,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "augs": augs,
    }


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--delay",
        type=float,
        default=REQUEST_DELAY_SEC,
        help="Seconds between HTTP requests",
    )
    parser.add_argument(
        "--type5-only",
        action="store_true",
        help="Only refresh the Type 5 catalog",
    )
    parser.add_argument(
        "--type7-only",
        action="store_true",
        help="Only refresh the Type 7 catalog",
    )
    args = parser.parse_args()

    out_dir = appdata_dir()
    do_type5 = not args.type7_only
    do_type7 = not args.type5_only
    if do_type7:
        _write(out_dir / FOF_TYPE7_CATALOG_FILENAME, scrape_type7(delay_sec=args.delay))
        load_cached_fof_type7_rows.cache_clear()
        load_cached_fof_type7_augs.cache_clear()
    if do_type5:
        _write(out_dir / TYPE5_CATALOG_FILENAME, scrape_type5(delay_sec=args.delay))
        load_cached_type5_catalog.cache_clear()


if __name__ == "__main__":
    main()
