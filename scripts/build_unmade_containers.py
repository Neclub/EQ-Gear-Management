"""Build src/inventory_parser/data/unmade_containers.json from EQ Traders.

From Night of Shadows on, raid armor, gear and weapons are made by putting a
slot-specific raid drop (for example a Gilded Belt Buckle) into a crafted
container (for example a Forlorn Belt of the Acrobat). EQ Traders lists these
No Skill combines on one Armor, Gear and Weapon page per expansion. This script
reads those pages and records, for every raid drop, the containers it goes in
and the finished items (with their Class: lists) each container makes.

Pages are cached in --cache so later runs work offline (AP Level Up's
data/eqtraders_cache folder uses the same file names and can be passed here).

Usage:
    py -3 scripts/build_unmade_containers.py [--refresh] [--cache DIR] [--out FILE]
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://www.eqtraders.com"
DEFAULT_CACHE = ROOT / "scripts" / "_eqtraders_cache"
DEFAULT_OUT = ROOT / "src" / "inventory_parser" / "data" / "unmade_containers.json"
REQUEST_DELAY_S = 1.0

# Expansion short code (as used by Unmade Gear) -> raid drop word.
RAID_WORDS = {
    "NoS": "Apparitional",
    "LS": "Valiant",
    "ToB": "Rebellion",
    "SoR": "Fractured",
    "FoF": "Gilded",
}

# (expansion, eqtraders article, eqtraders sub, kind) for the No Skill pages.
PAGES = [
    ("NoS", 1505, "NoSArmor", "armor"),
    ("NoS", 1507, "NoSGear", "gear"),
    ("NoS", 1510, "NoSWeapon", "weapon"),
    ("LS", 1705, "LSArmor", "armor"),
    ("LS", 1729, "LSGear", "gear"),
    ("LS", 1736, "LSWeapon", "weapon"),
    ("ToB", 1798, "TOBArmor", "armor"),
    ("ToB", 1799, "TobGear", "gear"),
    ("ToB", 1801, "TobWeapon", "weapon"),
    ("SoR", 1862, "SORArmor", "armor"),
    ("SoR", 1882, "SoRGear", "gear"),
    ("SoR", 1914, "SoRWeapon", "weapon"),
    ("FoF", 1925, "FOFArmor", "armor"),
    ("FoF", 1936, "FOFGear", "gear"),
    ("FoF", 1957, "FOFWeapon", "weapon"),
]

ROW_RE = re.compile(
    r'<td[^>]*class="intable2"[^>]*>(.*?)</td>\s*'
    r'<td[^>]*class="intable"[^>]*>(.*?)</td>\s*'
    r'<td[^>]*class="intable"[^>]*>(.*?)</td>',
    re.S,
)
LINK_RE = re.compile(r'<a [^>]*href="[^"]*show_item\.php\?item=(\d+)[^"]*"[^>]*>(.*?)</a>', re.S)
TAG_RE = re.compile(r"<[^>]+>")
BREAK_RE = re.compile(r"<br\s*/?>", re.I)
CLASS_RE = re.compile(r"Class:\s*([A-Z ]+?)\s*(?:<|$)")


def text_of(fragment: str) -> str:
    return html.unescape(TAG_RE.sub("", fragment)).replace("\xa0", " ").strip()


def parse_links(fragment: str) -> list[tuple[int, str]]:
    return [(int(m.group(1)), text_of(m.group(2))) for m in LINK_RE.finditer(fragment)]


def fetch_page(cache: Path, article: int, sub: str, refresh: bool) -> str:
    path = cache / f"noskill_{article}_{sub.lower()}.html"
    if path.is_file() and not refresh:
        return path.read_text(encoding="utf-8")
    url = f"{BASE_URL}/recipes/recipe_page.php?article={article}&rsa=No%20Skill&sb=item&sub={sub}"
    request = urllib.request.Request(url, headers={"User-Agent": "EQGM container map builder"})
    time.sleep(REQUEST_DELAY_S)
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8", errors="replace")
    cache.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return body


def parse_classes(output_cell: str) -> list[str]:
    """Class abbreviations from the output cell; [] means Class: ALL."""
    match = CLASS_RE.search(output_cell)
    if match is None:
        return []
    classes = match.group(1).split()
    return [] if "ALL" in classes else sorted(set(classes))


def read_page(body: str, raid_word: str) -> list[dict]:
    """One record per (raid drop, container, finished item) row."""
    rows = []
    for output_cell, recipe_cell, _trivial in ROW_RE.findall(body):
        outputs = parse_links(output_cell)
        if not outputs:
            continue
        output_name = outputs[0][1]
        components, containers = [], []
        for part in BREAK_RE.split(recipe_cell):
            plain = text_of(part)
            if plain.startswith("Components:"):
                components = parse_links(part)
            elif plain.startswith("In:"):
                containers = parse_links(part)
        drops = [name for _id, name in components if raid_word.lower() in name.lower().split()]
        for drop in drops:
            for eqtc_id, container in containers:
                rows.append(
                    {
                        "drop": drop,
                        "container": container,
                        "eqtc_id": eqtc_id,
                        "output": output_name,
                        "classes": parse_classes(output_cell),
                    }
                )
    return rows


def build(cache: Path, refresh: bool) -> dict:
    drops: dict[str, dict] = {}
    for expansion, article, sub, kind in PAGES:
        body = fetch_page(cache, article, sub, refresh)
        rows = read_page(body, RAID_WORDS[expansion])
        print(f"  {expansion:<4} {sub:<10} {len(rows):>4} rows")
        for row in rows:
            entry = drops.setdefault(
                row["drop"], {"expansion": expansion, "kind": kind, "containers": []}
            )
            container = next(
                (c for c in entry["containers"] if c["name"] == row["container"]), None
            )
            if container is None:
                container = {"name": row["container"], "eqtc_id": row["eqtc_id"], "outputs": []}
                entry["containers"].append(container)
            output = {"name": row["output"], "classes": row["classes"]}
            if output not in container["outputs"]:
                container["outputs"].append(output)
    for entry in drops.values():
        entry["containers"].sort(key=lambda c: c["name"])
        for container in entry["containers"]:
            container["outputs"].sort(key=lambda o: o["name"])
    return {"source": "eqtraders.com", "drops": dict(sorted(drops.items()))}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh", action="store_true", help="Download pages again instead of using the cache")
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE, help="Folder for cached EQ Traders pages")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="JSON file to write")
    args = parser.parse_args()

    print("Reading EQ Traders No Skill armor, gear and weapon pages...")
    data = build(args.cache, args.refresh)
    drops = data["drops"]
    containers = {c["name"] for d in drops.values() for c in d["containers"]}
    print(f"  {len(drops)} raid drops, {len(containers)} containers")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
