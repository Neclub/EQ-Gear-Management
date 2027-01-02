"""Parse EQ Resource item pages into inspect-card payloads for HTML reports."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path

from inventory_parser.generate_log import record_cache, record_problem
from inventory_parser.raid_bis.icons import collect_icon_data_uris
from inventory_parser.slot2_augs.eqresource_augs import (
    USER_AGENT,
    _ATTR_BLOCK_RE,
    _ATTR_LABEL_RE,
    _ATTR_NAMES,
    _ATK_BLOCK_RE,
    _EXPAC_IMG_RE,
    _HEROIC_VAL_RE,
    _NAME_RE,
    _SLOT_RE,
)
from inventory_parser.slot2_augs.build import report_progress
from inventory_parser.team_report import TeamGearReport

ProgressFn = Callable[[dict], None]
StatusFn = Callable[[str, int, int], None]

_ICON_RE = re.compile(r"itemimages/(\d+)\.(?:png|gif|jpg|webp)", re.IGNORECASE)
_FOCUS_RE = re.compile(
    r"Focus:\s*(?:<[^>]+>\s*)*([^<\n]+)",
    re.IGNORECASE,
)

_FLAG_TOKEN = (
    r"Magic|Lore Equipped|Lore|No Trade|No Drop|Prestige|Artifact|Quest|"
    r"Temporary|Attuneable|Heirloom|Evolving|Placeable|Tradeskills|Augmentation"
)
_FLAG_LINE_RE = re.compile(
    rf"(({_FLAG_TOKEN})(?:\s*,\s*(?:{_FLAG_TOKEN}))*)"
    r"\s*<br>\s*Class:",
    re.IGNORECASE,
)
_CLASS_RE = re.compile(r"Class:\s*([^<\n]+)", re.IGNORECASE)
_RACE_RE = re.compile(r"Race:\s*([^<\n]+)", re.IGNORECASE)
_TIER_CAPTION_RE = re.compile(
    r"<center>\s*((?:Raid|Group)\s*[-–]\s*Tier\s*\d+)\s*</center>",
    re.IGNORECASE,
)
_AUG_TYPE_RE = re.compile(r"Type\s+(\d+)\s*\(([^)]+)\)", re.IGNORECASE)
_AUG_TYPE_NUM_RE = re.compile(r"Type\s+(\d+)", re.IGNORECASE)
_AUG_FIT_LINE_RE = re.compile(
    r"fits in slot types:\s*(.+?)(?:<br\s*/?>|$)",
    re.IGNORECASE | re.DOTALL,
)
_AUG_FIT_TYPE_RE = re.compile(
    r"(?:<b>\s*)?(\d+)(?:\s*</b>)?\s*\(([^)]+)\)",
    re.IGNORECASE,
)
_ITEM_LORE_RE = re.compile(
    r"<b>\s*Item Lore\s*</b>\s*:\s*([^<]+)",
    re.IGNORECASE,
)
_RECAST_DELAY_RE = re.compile(r"Recast Delay:\s*([^<\n]+)", re.IGNORECASE)
_RECAST_TYPE_RE = re.compile(r"Recast Type:\s*([^<\n]+)", re.IGNORECASE)
_META_LABELS = frozenset({"size", "weight", "tribute", "req lvl", "rec lvl", "recommended"})
_VITAL_LABELS = frozenset({"ac", "hp", "mana", "end", "purity"})
_ATTR_LABELS = frozenset(n.casefold() for n in _ATTR_NAMES)
_RESIST_LABELS = frozenset(
    {"magic", "fire", "cold", "disease", "poison", "corruption"}
)
_ORNAMENT_TYPES = frozenset({"18", "19", "20", "21"})

EXPAC_IMAGE_URL = "https://items.eqresource.com/expacimages/{code}.jpg"


@dataclass
class StatBlock:
    labels: list[str] = field(default_factory=list)
    values: list[str] = field(default_factory=list)


@dataclass
class ItemInspect:
    item_id: int
    name: str
    icon_id: str | None = None
    flags: list[str] = field(default_factory=list)
    classes: str = ""
    races: str = ""
    slot: str = ""
    size: str = ""
    weight: str = ""
    tribute: str = ""
    req_level: str = ""
    rec_level: str = ""
    tier: str = ""
    expansion_code: str | None = None
    aug_slots_top: list[str] = field(default_factory=list)
    aug_slots_bottom: list[str] = field(default_factory=list)
    stat_blocks: list[StatBlock] = field(default_factory=list)
    effect: str = ""
    focus: str = ""
    lore: str = ""


@dataclass
class ItemInspectExport:
    cards: dict[str, dict] = field(default_factory=dict)
    icon_data_uris: dict[str, str] = field(default_factory=dict)
    expansion_data_uris: dict[str, str] = field(default_factory=dict)


def _stat_block_to_pairs(block: StatBlock) -> list[list[str]]:
    pairs: list[list[str]] = []
    for i, label in enumerate(block.labels):
        lab = str(label).strip()
        if not lab:
            continue
        value = block.values[i] if i < len(block.values) else ""
        pairs.append([lab, str(value)])
    return pairs


def _stat_block_from_raw(block: object) -> StatBlock | None:
    """Accept pair-list blocks or legacy ``{labels, values}`` objects."""
    if isinstance(block, list):
        labels: list[str] = []
        values: list[str] = []
        for pair in block:
            if not isinstance(pair, (list, tuple)) or not pair:
                continue
            lab = str(pair[0]).strip()
            if not lab:
                continue
            labels.append(lab)
            values.append(str(pair[1]) if len(pair) > 1 else "")
        if labels:
            return StatBlock(labels=labels, values=values)
        return None
    if isinstance(block, dict):
        labels = [str(x) for x in (block.get("labels") or []) if str(x).strip()]
        values = [str(x) for x in (block.get("values") or [])]
        if labels:
            return StatBlock(labels=labels, values=values[: len(labels)])
    return None


def inspect_to_dict(item: ItemInspect) -> dict:
    payload = {
        "name": item.name,
        "iconId": item.icon_id or "",
        "flags": list(item.flags),
        "classes": item.classes,
        "races": item.races,
        "slot": item.slot,
        "size": item.size,
        "weight": item.weight,
        "tribute": item.tribute,
        "reqLevel": item.req_level,
        "recLevel": item.rec_level,
        "tier": item.tier,
        "expansionCode": item.expansion_code or "",
        "augSlotsTop": _aug_slots_without_power_source(item.aug_slots_top),
        "augSlotsBottom": _aug_slots_without_power_source(item.aug_slots_bottom),
        "statBlocks": [
            pairs
            for block in item.stat_blocks
            if (pairs := _stat_block_to_pairs(block))
        ],
        "effect": item.effect,
        "focus": item.focus,
        "lore": item.lore,
    }
    return payload


def inspect_from_dict(raw: dict, *, item_id: int = 0) -> ItemInspect | None:
    if not isinstance(raw, dict):
        return None
    name = str(raw.get("name") or "").strip()
    iid = int(raw.get("itemId") or raw.get("item_id") or item_id or 0)
    if iid <= 0 or not name:
        return None
    blocks: list[StatBlock] = []
    for block in raw.get("statBlocks") or []:
        parsed = _stat_block_from_raw(block)
        if parsed is not None:
            blocks.append(parsed)
    return ItemInspect(
        item_id=iid,
        name=name,
        icon_id=str(raw.get("iconId") or raw.get("icon_id") or "") or None,
        flags=[str(x) for x in (raw.get("flags") or []) if str(x).strip()],
        classes=str(raw.get("classes") or ""),
        races=str(raw.get("races") or ""),
        slot=str(raw.get("slot") or ""),
        size=str(raw.get("size") or ""),
        weight=str(raw.get("weight") or ""),
        tribute=str(raw.get("tribute") or ""),
        req_level=str(raw.get("reqLevel") or raw.get("req_level") or ""),
        rec_level=str(raw.get("recLevel") or raw.get("rec_level") or ""),
        tier=str(raw.get("tier") or ""),
        expansion_code=str(raw.get("expansionCode") or raw.get("expansion_code") or "")
        or None,
        aug_slots_top=_aug_slots_without_power_source(
            [str(x) for x in (raw.get("augSlotsTop") or []) if str(x).strip()]
        ),
        aug_slots_bottom=_aug_slots_without_power_source(
            [str(x) for x in (raw.get("augSlotsBottom") or []) if str(x).strip()]
        ),
        stat_blocks=blocks,
        effect=str(raw.get("effect") or ""),
        focus=str(raw.get("focus") or ""),
        lore=str(raw.get("lore") or ""),
    )


def collect_equipped_item_ids(team: TeamGearReport) -> list[int]:
    seen: set[int] = set()
    out: list[int] = []
    for character in team.characters:
        for item in character.slots.values():
            iid = int(getattr(item, "item_id", 0) or 0)
            if iid <= 0 or iid in seen:
                continue
            seen.add(iid)
            out.append(iid)
    return out


def collect_equipped_aug_item_ids(team: TeamGearReport) -> list[int]:
    """Unique filled equipped-aug item ids across the team."""
    from inventory_parser.parser import collect_equipped_aug_item_ids as _ids_for_dump

    seen: set[int] = set()
    out: list[int] = []
    for character in team.characters:
        data = character.inventory_data
        if data is None:
            continue
        for iid in _ids_for_dump(data):
            _add_positive_id(iid, seen, out)
    return out


def collect_team_parent_dump_slots(team: TeamGearReport) -> dict[int, set[int]]:
    """Dump SlotN numbers seen on each equipped parent item id."""
    from inventory_parser.parser import collect_equipped_parent_dump_slots

    out: dict[int, set[int]] = {}
    for character in team.characters:
        data = character.inventory_data
        if data is None:
            continue
        for iid, slots in collect_equipped_parent_dump_slots(data).items():
            out.setdefault(iid, set()).update(slots)
    return out


def _add_positive_id(raw: object, seen: set[int], out: list[int]) -> None:
    try:
        iid = int(raw or 0)
    except (TypeError, ValueError):
        return
    if iid <= 0 or iid in seen:
        return
    seen.add(iid)
    out.append(iid)


def collect_raid_bis_item_ids(raid_bis: object | None) -> list[int]:
    """Unique current / recommended / waist-choice item ids from a Raid BiS export."""
    if raid_bis is None:
        return []
    seen: set[int] = set()
    out: list[int] = []

    for character in getattr(raid_bis, "characters", ()) or ():
        for slot in getattr(character, "slots", ()) or ():
            _add_positive_id(getattr(slot, "current_id", None), seen, out)
            _add_positive_id(getattr(slot, "recommended_id", None), seen, out)
            for choice in getattr(slot, "choices", ()) or ():
                _add_positive_id(getattr(choice, "item_id", None), seen, out)
    return out


def collect_slot2_item_ids(slot2: object | None) -> list[int]:
    """Unique Type 7/8 current / recommended / farm / ranked item ids."""
    if slot2 is None:
        return []
    seen: set[int] = set()
    out: list[int] = []
    for character in getattr(slot2, "characters", ()) or ():
        for cmp_ in getattr(character, "comparisons", ()) or ():
            _add_positive_id(getattr(cmp_, "current_id", None), seen, out)
            _add_positive_id(getattr(cmp_, "recommended_id", None), seen, out)
    for entry in getattr(slot2, "farm_list", ()) or ():
        _add_positive_id(getattr(entry, "item_id", None), seen, out)
    for aug in getattr(slot2, "ranked_augs", ()) or ():
        _add_positive_id(getattr(aug, "item_id", None), seen, out)
    return out


def collect_type5_item_ids(type5: object | None) -> list[int]:
    """Unique Type 5 equipped / recommended item ids."""
    if type5 is None:
        return []
    seen: set[int] = set()
    out: list[int] = []
    for character in getattr(type5, "characters", ()) or ():
        for slot in getattr(character, "slots", ()) or ():
            _add_positive_id(getattr(slot, "item_id", None), seen, out)
            _add_positive_id(getattr(slot, "recommended_id", None), seen, out)
    return out


def parse_item_inspect(
    html: str, item_id: int, *, name_hint: str = ""
) -> ItemInspect | None:
    """Parse an EQ Resource item page into inspect-card fields."""
    if not html or item_id <= 0:
        return None
    name_m = _NAME_RE.search(html)
    name = (name_m.group(1).strip() if name_m else "") or (name_hint or "")
    if not name:
        name = f"Item {item_id}"
    icon_m = _ICON_RE.search(html)
    expac_m = _EXPAC_IMG_RE.search(html)
    tier_m = _TIER_CAPTION_RE.search(html)
    slot_m = _SLOT_RE.search(html)
    class_m = _CLASS_RE.search(html)
    race_m = _RACE_RE.search(html)
    flags_m = _FLAG_LINE_RE.search(html)
    flags = []
    if flags_m:
        flags = [
            part.strip()
            for part in flags_m.group(1).split(",")
            if part.strip()
        ]
    meta, vitals, attributes, resists, combat = _parse_stat_tables(html)
    top_augs, bottom_augs = _parse_aug_slots(html)
    fit_top, fit_bottom = _parse_aug_fit_slots(html)
    if fit_top or fit_bottom:
        top_augs = fit_top
        bottom_augs = fit_bottom
    effect, focus = _parse_effect_focus(html)
    lore_m = _ITEM_LORE_RE.search(html)
    return ItemInspect(
        item_id=item_id,
        name=name,
        icon_id=icon_m.group(1) if icon_m else None,
        flags=flags,
        classes=_clean_line(class_m.group(1) if class_m else ""),
        races=_clean_line(race_m.group(1) if race_m else ""),
        slot=_clean_line(slot_m.group(1) if slot_m else ""),
        size=meta.get("size", ""),
        weight=meta.get("weight", ""),
        tribute=meta.get("tribute", ""),
        req_level=meta.get("req lvl", "") or meta.get("rec lvl", ""),
        rec_level=meta.get("recommended", "")
        or (meta.get("rec lvl", "") if "req lvl" in meta else ""),
        tier=_clean_line(tier_m.group(1) if tier_m else ""),
        expansion_code=(expac_m.group(1).strip().lower() if expac_m else None) or None,
        aug_slots_top=_aug_slots_without_power_source(top_augs),
        aug_slots_bottom=_aug_slots_without_power_source(bottom_augs),
        stat_blocks=_ordered_blocks(vitals, attributes, resists, combat),
        effect=effect,
        focus=focus,
        lore=_clean_line(lore_m.group(1) if lore_m else ""),
    )


def _clean_line(raw: str) -> str:
    text = unescape(re.sub(r"\s+", " ", raw or "")).strip()
    return text.strip(" -")


def _value_display(part: str) -> str:
    part = (part or "").strip()
    if not part:
        return ""
    hm = _HEROIC_VAL_RE.search(part)
    if hm:
        return f"{hm.group(1)} + {hm.group(2)}"
    text = re.sub(r"<[^>]+>", "", part)
    return unescape(re.sub(r"\s+", " ", text)).strip()


def _split_br_parts(html: str) -> list[str]:
    return [
        p.strip()
        for p in re.split(r"<br\s*/?>", html or "", flags=re.IGNORECASE)
        if p.strip()
    ]


def _parse_label_value_pair(label_html: str, value_html: str) -> tuple[list[str], list[str]]:
    labels = [
        lab.strip().rstrip(":")
        for lab in re.findall(r"([A-Za-z][A-Za-z ]*):", label_html or "")
        if lab.strip()
    ]
    values = [_value_display(part) for part in _split_br_parts(value_html)]
    if len(values) > len(labels):
        values = values[: len(labels)]
    while len(values) < len(labels):
        values.append("")
    return labels, values


def _parse_stat_tables(
    html: str,
) -> tuple[dict[str, str], StatBlock | None, StatBlock | None, StatBlock | None, list[StatBlock]]:
    meta: dict[str, str] = {}
    vitals: StatBlock | None = None
    attributes: StatBlock | None = None
    resists: StatBlock | None = None
    combat: list[StatBlock] = []

    for match in _ATTR_BLOCK_RE.finditer(html):
        labels: list[str] = []
        for raw in _ATTR_LABEL_RE.findall(match.group(1)):
            canon = next((n for n in _ATTR_NAMES if n.lower() == raw.lower()), raw)
            labels.append(canon)
        values = [_value_display(part) for part in _split_br_parts(match.group(2))]
        values = values[: len(labels)]
        while len(values) < len(labels):
            values.append("")
        if labels:
            attributes = StatBlock(labels=labels, values=values)

    for match in _ATK_BLOCK_RE.finditer(html):
        labels, values = _parse_label_value_pair(match.group(1), match.group(2))
        if not labels:
            continue
        first = labels[0].casefold()
        if first in _META_LABELS or all(lab.casefold() in _META_LABELS for lab in labels):
            for lab, val in zip(labels, values):
                meta[lab.casefold()] = val
            continue
        if first in _ATTR_LABELS:
            continue
        if first in _VITAL_LABELS or all(lab.casefold() in _VITAL_LABELS for lab in labels):
            vitals = StatBlock(labels=labels, values=values)
            continue
        if first in _RESIST_LABELS:
            resists = StatBlock(labels=labels, values=values)
            continue
        combat.append(StatBlock(labels=labels, values=values))
    return meta, vitals, attributes, resists, combat


def _ordered_blocks(
    vitals: StatBlock | None,
    attributes: StatBlock | None,
    resists: StatBlock | None,
    combat: list[StatBlock],
) -> list[StatBlock]:
    out: list[StatBlock] = []
    for block in (vitals, attributes, resists, *combat):
        if block and block.labels:
            out.append(block)
    return out


def _aug_slots_without_power_source(slots: list[str]) -> list[str]:
    return [slot for slot in slots if "power source" not in slot.casefold()]


def _aug_type_number(label: str) -> int:
    match = _AUG_TYPE_NUM_RE.search(label or "")
    if not match:
        return 0
    try:
        return int(match.group(1))
    except ValueError:
        return 0


def _is_ornament_label(label: str) -> bool:
    number = str(_aug_type_number(label) or "")
    return number in _ORNAMENT_TYPES or "ornament" in (label or "").casefold()


def _is_augmentation_card(card: dict) -> bool:
    return any(str(flag).casefold() == "augmentation" for flag in (card.get("flags") or []))


def _cached_parent_sockets(item_id: int, sockets_cache: dict | None = None) -> list:
    from inventory_parser.slot2_augs.item_sockets import (
        _get_cache_readonly,
        _map_from_cache_entry,
    )

    cache = sockets_cache if sockets_cache is not None else _get_cache_readonly()
    entry = cache.get(str(item_id))
    if not isinstance(entry, dict) or entry.get("sockets") is None:
        return []
    return list(_map_from_cache_entry(item_id, entry).sockets)


def _socket_well(label: str, *, dump_slot: int = 0, aug_type: int = 0) -> dict:
    well = {"label": label, "dumpSlot": int(dump_slot or 0), "augType": int(aug_type or 0)}
    return well


def overlay_gear_socket_wells(
    card: dict,
    *,
    item_id: int,
    item_html: str = "",
    dump_slots: set[int] | None = None,
    sockets_cache: dict | None = None,
) -> dict:
    """Attach dump SlotN to gear inspect wells.

    EQ Resource ``getAugs`` and the item-socket cache cover most holes.
    Armor/weapon ornament sockets and Evolver last slots are often omitted
    there, so leftover dump slots from inventory files fill those wells.
    """
    if not isinstance(card, dict) or _is_augmentation_card(card):
        return card

    from inventory_parser.evolver import evolver_augment_slot_number
    from inventory_parser.slot2_augs.item_sockets import parse_eqresource_item_html

    labels_top = [str(x) for x in (card.get("augSlotsTop") or []) if str(x).strip()]
    labels_bottom = [str(x) for x in (card.get("augSlotsBottom") or []) if str(x).strip()]
    labels = _aug_slots_without_power_source(labels_top + labels_bottom)
    label_by_type: dict[int, str] = {}
    for label in labels:
        number = _aug_type_number(label)
        if number > 0 and number not in label_by_type:
            label_by_type[number] = label

    sockets = parse_eqresource_item_html(item_html) if item_html else []
    if not sockets:
        sockets = _cached_parent_sockets(item_id, sockets_cache)
    if not sockets and not item_html:
        from inventory_parser.eqresource_item_page import cached_item_page_html

        page_html = cached_item_page_html(item_id) or ""
        if page_html:
            sockets = parse_eqresource_item_html(page_html)

    wells: list[dict] = []
    used_dump: set[int] = set()
    used_types: set[int] = set()
    if sockets:
        for sock in sockets:
            label = label_by_type.get(sock.aug_type) or f"Type {sock.aug_type}"
            wells.append(
                _socket_well(label, dump_slot=sock.slot, aug_type=sock.aug_type)
            )
            used_dump.add(int(sock.slot))
            used_types.add(int(sock.aug_type))
        for label in labels:
            number = _aug_type_number(label)
            if number > 0 and number in used_types:
                continue
            if _is_ornament_label(label):
                continue
            wells.append(_socket_well(label, aug_type=number))
            if number > 0:
                used_types.add(number)
    else:
        for label in labels:
            wells.append(_socket_well(label, aug_type=_aug_type_number(label)))

    leftover = sorted(int(s) for s in (dump_slots or set()) if int(s) not in used_dump)
    unmatched_ornaments = [
        label
        for label in labels
        if _is_ornament_label(label) and _aug_type_number(label) not in used_types
    ]
    if sockets:
        for label in unmatched_ornaments:
            dump = leftover.pop(0) if leftover else 0
            number = _aug_type_number(label)
            wells.append(_socket_well(label, dump_slot=dump, aug_type=number))
            if dump:
                used_dump.add(dump)
            if number > 0:
                used_types.add(number)

        slot_name = str(card.get("slot") or "").strip()
        base = slot_name.split()[0] if slot_name else ""
        evolver_n = evolver_augment_slot_number(base) if base else 6
        for dump in leftover:
            well_label = "Evolver" if dump == evolver_n else f"Slot {dump}"
            wells.append(_socket_well(well_label, dump_slot=dump))
    else:
        for label in unmatched_ornaments:
            wells.append(
                _socket_well(label, aug_type=_aug_type_number(label))
            )

    def _sort_key(well: dict) -> tuple[int, int]:
        dump = int(well.get("dumpSlot") or 0)
        return (0 if dump > 0 else 1, dump)

    top = sorted(
        [well for well in wells if _is_ornament_label(str(well.get("label") or ""))],
        key=_sort_key,
    )
    bottom = sorted(
        [well for well in wells if not _is_ornament_label(str(well.get("label") or ""))],
        key=_sort_key,
    )
    card["augSocketsTop"] = top
    card["augSocketsBottom"] = bottom
    card["augSlotsTop"] = [str(well.get("label") or "") for well in top]
    card["augSlotsBottom"] = [str(well.get("label") or "") for well in bottom]
    return card


def _parse_aug_slots(html: str) -> tuple[list[str], list[str]]:
    top: list[str] = []
    bottom: list[str] = []
    seen: set[str] = set()
    for match in _AUG_TYPE_RE.finditer(html or ""):
        number = match.group(1)
        kind = re.sub(r"\s+", " ", match.group(2)).strip()
        label = f"Type {number} ({kind})"
        key = label.casefold()
        if key in seen:
            continue
        seen.add(key)
        if number in _ORNAMENT_TYPES or "ornament" in kind.casefold():
            top.append(label)
        else:
            bottom.append(label)
    return top, bottom


def _parse_aug_fit_slots(html: str) -> tuple[list[str], list[str]]:
    """Aug pages list fit types as ``7 (General: Group)`` instead of ``Type 7``."""
    match = _AUG_FIT_LINE_RE.search(html or "")
    if not match:
        return [], []
    top: list[str] = []
    bottom: list[str] = []
    seen: set[str] = set()
    for fit in _AUG_FIT_TYPE_RE.finditer(match.group(1)):
        number = fit.group(1)
        kind = re.sub(r"\s+", " ", fit.group(2)).strip()
        label = f"Type {number} ({kind})"
        key = label.casefold()
        if key in seen:
            continue
        seen.add(key)
        if number in _ORNAMENT_TYPES or "ornament" in kind.casefold():
            top.append(label)
        else:
            bottom.append(label)
    return top, bottom


def _parse_effect_focus(html: str) -> tuple[str, str]:
    effects: list[str] = []
    focuses: list[str] = []
    seen_e: set[str] = set()
    seen_f: set[str] = set()
    for match in re.finditer(
        r"Effect:\s*(?:<[^>]+>\s*)*([^<\n]+)", html or "", flags=re.IGNORECASE
    ):
        line = _clean_line(match.group(1))
        if not line:
            continue
        key = line.casefold()
        if key in seen_e:
            continue
        seen_e.add(key)
        effects.append(line)
    for match in _FOCUS_RE.finditer(html or ""):
        line = _clean_line(match.group(1))
        if not line:
            continue
        key = line.casefold()
        if key in seen_f:
            continue
        seen_f.add(key)
        focuses.append(line)
    extra: list[str] = []
    delay = _RECAST_DELAY_RE.search(html or "")
    if delay:
        extra.append(f"Recast Delay: {_clean_line(delay.group(1))}")
    recast = _RECAST_TYPE_RE.search(html or "")
    if recast:
        extra.append(f"Recast Type: {_clean_line(recast.group(1))}")
    effect = "; ".join(effects)
    if extra and effect:
        effect = f"{effect} {' '.join(extra)}"
    return effect, "; ".join(focuses)


def _inspect_from_cache_entry(key: str, entry: object) -> ItemInspect | None:
    if not str(key).isdigit():
        return None
    if not isinstance(entry, dict) or not entry.get("ok"):
        return None
    return inspect_from_dict(entry.get("inspect") or {}, item_id=int(key))


def cached_inspect_map(item_ids: Iterable[int] | None = None) -> dict[int, ItemInspect]:
    from inventory_parser.raid_bis import catalog as raid_catalog

    out: dict[int, ItemInspect] = {}
    cache = raid_catalog._get_item_cache_readonly()
    if item_ids is None:
        for key, entry in cache.items():
            inspect = _inspect_from_cache_entry(str(key), entry)
            if inspect is None:
                continue
            out[inspect.item_id] = inspect
        return out
    seen: set[int] = set()
    for raw in item_ids:
        try:
            iid = int(raw or 0)
        except (TypeError, ValueError):
            continue
        if iid <= 0 or iid in seen:
            continue
        seen.add(iid)
        inspect = _inspect_from_cache_entry(str(iid), cache.get(str(iid)))
        if inspect is None:
            continue
        out[inspect.item_id] = inspect
    return out


def build_item_inspect_export(
    team: TeamGearReport,
    *,
    raid_bis_icons: dict[str, str] | None = None,
    item_html_by_id: dict[int, str] | None = None,
    extra_item_ids: list[int] | None = None,
    allow_network: bool = True,
    on_progress: ProgressFn | None = None,
    embed_icons: bool = True,
) -> ItemInspectExport:
    """Hydrate unique equipped (and optional extra) items for inspect cards."""
    item_html_by_id = item_html_by_id or {}
    ids = collect_equipped_item_ids(team)
    seen = set(ids)
    extra_ids = list(extra_item_ids or [])
    extra_ids.extend(collect_equipped_aug_item_ids(team))
    dump_slots_by_parent = collect_team_parent_dump_slots(team)
    for raw in extra_ids:
        try:
            iid = int(raw or 0)
        except (TypeError, ValueError):
            continue
        if iid <= 0 or iid in seen:
            continue
        seen.add(iid)
        ids.append(iid)
    if not ids:
        return ItemInspectExport()

    def _status(message: str, done: int = 0, total: int = 1) -> None:
        report_progress(on_progress, message, 0.88, 0.95, done, max(total, 1))

    cached = cached_inspect_map(ids)
    overrides: dict[int, ItemInspect] = {}
    for iid, html in item_html_by_id.items():
        parsed = parse_item_inspect(html, iid)
        if parsed is not None:
            overrides[iid] = parsed
            cached[iid] = parsed
    for iid in ids:
        if iid in cached and iid not in overrides:
            record_cache("Item details")
    still_missing = [iid for iid in ids if iid not in cached]
    if still_missing:
        from inventory_parser.raid_bis.catalog import hydrate_item_ids

        hydrate_item_ids(
            still_missing,
            item_html_by_id=item_html_by_id,
            allow_network=allow_network,
            on_status=_status if on_progress else None,
        )
        cached.update(cached_inspect_map(still_missing))
        cached.update(overrides)

    cards: dict[str, dict] = {}
    icon_ids: set[str] = set()
    expansion_codes: set[str] = set()
    from inventory_parser.slot2_augs.item_sockets import _get_cache_readonly

    sockets_cache = _get_cache_readonly()
    for iid in ids:
        inspect = cached.get(iid)
        if inspect is None:
            html = item_html_by_id.get(iid)
            if html:
                inspect = parse_item_inspect(html, iid)
        if inspect is None:
            continue
        payload = inspect_to_dict(inspect)
        if not _is_augmentation_card(payload):
            overlay_gear_socket_wells(
                payload,
                item_id=iid,
                item_html=item_html_by_id.get(iid) or "",
                dump_slots=dump_slots_by_parent.get(iid),
                sockets_cache=sockets_cache,
            )
        cards[str(iid)] = payload
        if inspect.icon_id:
            icon_ids.add(str(inspect.icon_id))
        if inspect.expansion_code:
            expansion_codes.add(inspect.expansion_code)

    raid_icons = raid_bis_icons or {}
    extra_icons = {i for i in icon_ids if i not in raid_icons}
    icon_uris: dict[str, str] = {}
    if embed_icons and extra_icons:
        icon_uris = collect_icon_data_uris(
            extra_icons,
            allow_network=allow_network,
            on_status=_status if on_progress else None,
        )
    expansion_uris: dict[str, str] = {}
    if embed_icons and expansion_codes:
        expansion_uris = collect_expansion_data_uris(
            expansion_codes,
            allow_network=allow_network,
            on_status=_status if on_progress else None,
        )
    if ids:
        _status("Using cached item details…", 1, 1)
    return ItemInspectExport(
        cards=cards,
        icon_data_uris=icon_uris,
        expansion_data_uris=expansion_uris,
    )


def collect_expansion_data_uris(
    codes: Iterable[str],
    *,
    allow_network: bool = True,
    on_status: StatusFn | None = None,
) -> dict[str, str]:
    """Return expansion-code → data URI for EQ Resource expac thumbs."""
    import base64
    from inventory_parser.raid_bis.icons import icon_cache_dir

    wanted = sorted(
        {
            str(code).strip().lower()
            for code in codes
            if str(code).strip() and re.fullmatch(r"[a-z0-9_-]+", str(code).strip().lower())
        }
    )
    if not wanted:
        return {}
    cache_dir = icon_cache_dir()
    out: dict[str, str] = {}
    missing = [
        code
        for code in wanted
        if not (cache_dir / f"expac-{code}.jpg").is_file()
        and not (cache_dir / f"expac-{code}.png").is_file()
    ]
    if missing and allow_network and on_status is not None:
        on_status("Fetching item icons from EQ Resource…", 0, len(missing))
    loaded: dict[str, tuple[bytes, str]] = {}
    cached_codes = [code for code in wanted if code not in missing]
    for code in cached_codes:
        data, mime = _load_expansion_image(
            code, allow_network=False, cache_dir=cache_dir
        )
        if data:
            loaded[code] = (data, mime)

    if missing and allow_network:
        from concurrent.futures import ThreadPoolExecutor, as_completed

        from inventory_parser.generate_log import submit_with_context

        fetched = 0
        workers = min(6, len(missing))
        if workers <= 1:
            for code in missing:
                data, mime = _load_expansion_image(
                    code, allow_network=True, cache_dir=cache_dir
                )
                if data:
                    loaded[code] = (data, mime)
                fetched += 1
                if on_status is not None:
                    on_status(
                        f"Fetching item icons from EQ Resource… ({fetched}/{len(missing)})",
                        fetched,
                        len(missing),
                    )
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {
                    submit_with_context(
                        pool,
                        _load_expansion_image,
                        code,
                        allow_network=True,
                        cache_dir=cache_dir,
                    ): code
                    for code in missing
                }
                for fut in as_completed(futures):
                    code = futures[fut]
                    data, mime = fut.result()
                    if data:
                        loaded[code] = (data, mime)
                    fetched += 1
                    if on_status is not None:
                        on_status(
                            f"Fetching item icons from EQ Resource… ({fetched}/{len(missing)})",
                            fetched,
                            len(missing),
                        )

    for code in wanted:
        pair = loaded.get(code)
        if not pair:
            continue
        data, mime = pair
        b64 = base64.b64encode(data).decode("ascii")
        out[code] = f"data:{mime};base64,{b64}"
    return out


def _load_expansion_image(
    code: str, *, allow_network: bool, cache_dir: Path | None = None
) -> tuple[bytes | None, str]:
    from inventory_parser.http_fetch import MAX_ICON_BYTES, http_get_bytes, is_jpeg, is_png
    from inventory_parser.raid_bis.icons import icon_cache_dir
    import urllib.error

    if cache_dir is None:
        cache_dir = icon_cache_dir()
    for name, mime in (("jpg", "image/jpeg"), ("png", "image/png")):
        path = cache_dir / f"expac-{code}.{name}"
        if not path.is_file():
            continue
        try:
            data = path.read_bytes()
        except OSError:
            data = b""
        if name == "jpg" and is_jpeg(data):
            record_cache("Expansion images")
            return data, mime
        if name == "png" and is_png(data):
            record_cache("Expansion images")
            return data, mime
    if not allow_network:
        return None, ""
    url = EXPAC_IMAGE_URL.format(code=code)
    try:
        data = http_get_bytes(
            url,
            timeout=20,
            user_agent=USER_AGENT,
            max_bytes=MAX_ICON_BYTES,
        )
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None, ""
    if is_jpeg(data):
        mime = "image/jpeg"
        ext = "jpg"
    elif is_png(data):
        mime = "image/png"
        ext = "png"
    else:
        record_problem(f"Expansion image {url}: response was not jpeg/png")
        return None, ""
    try:
        (cache_dir / f"expac-{code}.{ext}").write_bytes(data)
    except OSError:
        pass
    return data, mime
