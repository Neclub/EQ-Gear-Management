"""Tier color buckets and legend labels follow the BiS catalog mode."""

from __future__ import annotations

from inventory_parser.excel_theme import (
    TIER_COLOR_GREEN,
    TIER_COLOR_ORANGE,
    TIER_COLOR_RED,
    TIER_COLOR_YELLOW,
    build_gear_legend,
    build_tier_code_colors,
    set_active_gear_mode,
    set_active_target_expansion,
    tier_bucket_key,
    tier_code_fill_color,
    tier_legend_entries,
)
from inventory_parser.gear_tiers import UNKNOWN_TIER_LABEL


def _labels(mode: str, target: str = "Favors of Fortune") -> dict[str, str]:
    rows = tier_legend_entries(target_expansion=target, gear_mode=mode)
    return {row["key"]: row["label"] for row in rows}


def test_raid_mode_is_unchanged() -> None:
    set_active_target_expansion("Favors of Fortune")
    assert tier_bucket_key("FOF-R2") == "green"
    assert tier_bucket_key("FOF-R1") == "yellow"
    assert tier_bucket_key("SOR-R2") == "orange"
    assert tier_bucket_key("FOF-G3") == "red"
    assert tier_bucket_key(UNKNOWN_TIER_LABEL) == "red"


def test_group_mode_buckets() -> None:
    set_active_target_expansion("Favors of Fortune")
    set_active_gear_mode("group")
    assert tier_bucket_key("FOF-G3") == "green"
    assert tier_bucket_key("FOF-R2") == "green"
    assert tier_bucket_key("FOF-R1") == "green"
    assert tier_bucket_key("FOF-G2") == "yellow"
    assert tier_bucket_key("FOF-G1") == "orange"
    assert tier_bucket_key("SOR-G3") == "red"
    assert tier_bucket_key("SOR-R2") == "red"
    assert tier_bucket_key(UNKNOWN_TIER_LABEL) == "red"
    assert tier_code_fill_color("FOF-G2") == TIER_COLOR_YELLOW
    assert tier_code_fill_color("FOF-G1") == TIER_COLOR_ORANGE
    assert tier_code_fill_color("TOB-G1") == TIER_COLOR_RED
    assert tier_code_fill_color("FOF-G3") == TIER_COLOR_GREEN


def test_f2p_mode_buckets() -> None:
    set_active_target_expansion("Favors of Fortune")
    set_active_gear_mode("f2p")
    assert tier_bucket_key("FOF-G1") == "green"
    assert tier_bucket_key("FOF-G3") == "green"
    assert tier_bucket_key("SOR-G3") == "yellow"
    assert tier_bucket_key("SOR-R2") == "orange"
    assert tier_bucket_key("SOR-G1") == "orange"
    assert tier_bucket_key("TOB-G3") == "red"
    assert tier_bucket_key(UNKNOWN_TIER_LABEL) == "red"


def test_explicit_gear_mode_overrides_active() -> None:
    set_active_target_expansion("Favors of Fortune")
    set_active_gear_mode("raid")
    assert tier_bucket_key("FOF-G2", gear_mode="group") == "yellow"
    assert tier_bucket_key("FOF-G2") == "red"
    colors = build_tier_code_colors(gear_mode="group")
    assert colors["FOF-G2"] == TIER_COLOR_YELLOW


def test_evolver_bucket_is_the_same_in_every_mode() -> None:
    from inventory_parser.evolver import EVOLVER_GAP_LABEL

    for mode in ("raid", "group", "f2p"):
        assert tier_bucket_key(EVOLVER_GAP_LABEL, gear_mode=mode) == "evolver"


def test_labels_follow_mode() -> None:
    raid = _labels("raid")
    assert raid["green"].startswith("FOF-R2")
    assert raid["red"] == "Lower tier / unknown (???)"

    group = _labels("group")
    assert "FOF-G3" in group["green"]
    assert group["yellow"] == "FOF-G2"
    assert group["orange"] == "FOF-G1"
    assert group["red"] == "Older gear / unknown (???)"

    f2p = _labels("f2p")
    assert "FOF-G1" in f2p["green"]
    assert "F2P" in f2p["green"]
    assert f2p["yellow"] == "SOR-G3"
    assert "SOR" in f2p["orange"]
    assert f2p["red"] == "Older gear / unknown (???)"


def test_old_red_label_text_is_gone() -> None:
    for mode in ("raid", "group", "f2p"):
        assert "older/newer" not in _labels(mode)["red"]


def test_gear_legend_uses_active_mode() -> None:
    set_active_target_expansion("Favors of Fortune")
    set_active_gear_mode("group")
    legend = {row["key"]: row["label"] for row in build_gear_legend()}
    assert legend["yellow"] == "FOF-G2"


def test_theme_context_is_isolated_across_threads() -> None:
    import threading

    from inventory_parser.excel_theme import excel_theme_context, tier_bucket_key

    set_active_target_expansion("Favors of Fortune")
    set_active_gear_mode("raid")
    seen: dict[str, str] = {}

    def _worker() -> None:
        with excel_theme_context("Favors of Fortune", "group"):
            seen["group"] = tier_bucket_key("FOF-G2")

    thread = threading.Thread(target=_worker)
    thread.start()
    thread.join()

    from inventory_parser.excel_theme import active_gear_mode

    assert seen["group"] == "yellow"
    assert tier_bucket_key("FOF-G2") == "red"
    assert active_gear_mode() == "raid"
