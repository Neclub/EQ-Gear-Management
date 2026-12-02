"""Tests for full EQGM AppData / EQGM-Web cache warming helpers."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from inventory_parser.cache_warm import (
    collect_item_ids_from_raid_catalogs,
    export_eqgm_web_cache,
    publish_eqgm_web_cache,
    sync_export_into_eqgm_web_cache,
)
from inventory_parser.slot2_augs.paths import CACHE_FILENAMES


PNG_MIN = b"\x89PNG\r\n\x1a\n" + b"\x00" * 8


def test_export_eqgm_web_cache_copies_all_known_files(tmp_path: Path) -> None:
    appdata = tmp_path / "appdata"
    appdata.mkdir()
    (appdata / "raid_bis_catalog.json").write_text("{}", encoding="utf-8")
    (appdata / "raid_bis_catalog_nos.json").write_text("{}", encoding="utf-8")
    (appdata / "eqresource_aug_cache.json").write_text("{}", encoding="utf-8")
    (appdata / "raid_bis_item_cache.json").write_text(
        json.dumps({"_version": 8}), encoding="utf-8"
    )
    icons = appdata / "item_icons" / "1"
    icons.mkdir(parents=True)
    (icons / "1500.png").write_bytes(PNG_MIN)

    export_dir = tmp_path / "cache"
    written = export_eqgm_web_cache(export_dir, appdata=appdata, include_icons=True)
    assert "raid_bis_catalog.json" in written
    assert "raid_bis_catalog_nos.json" in written
    assert "eqresource_aug_cache.json" in written
    assert "raid_bis_item_cache.json" in written
    assert any(entry.startswith("item_icons/") for entry in written)
    assert (export_dir / "item_icons" / "1" / "1500.png").is_file()
    # Only files that existed are copied; missing CACHE_FILENAMES are skipped.
    assert all(
        name in written or name.startswith("item_icons/") or not (appdata / name).exists()
        for name in CACHE_FILENAMES
        if (appdata / name).exists()
    )


def test_export_shards_flat_appdata_icons_for_github(tmp_path: Path) -> None:
    """Flat AppData icons must become item_icons/{id//1000}/{id}.png for GitHub."""
    appdata = tmp_path / "appdata"
    icons = appdata / "item_icons"
    icons.mkdir(parents=True)
    (icons / "42.png").write_bytes(PNG_MIN)  # shard 0
    (icons / "1500.png").write_bytes(PNG_MIN)  # shard 1
    (icons / "expac-sor.jpg").write_bytes(b"\xff\xd8\xff" + b"\x00" * 8)
    # Already-sharded + flat duplicate: one file in export.
    (icons / "2").mkdir()
    (icons / "2" / "2500.png").write_bytes(PNG_MIN)
    (icons / "2500.png").write_bytes(PNG_MIN)

    export_dir = tmp_path / "cache"
    written = export_eqgm_web_cache(export_dir, appdata=appdata, include_icons=True)
    assert any(entry.startswith("item_icons/") for entry in written)
    assert (export_dir / "item_icons" / "0" / "42.png").is_file()
    assert (export_dir / "item_icons" / "1" / "1500.png").is_file()
    assert (export_dir / "item_icons" / "2" / "2500.png").is_file()
    assert (export_dir / "item_icons" / "expac-sor.jpg").is_file()
    # No flat icon left at the GitHub icon root.
    assert not (export_dir / "item_icons" / "42.png").exists()
    assert not (export_dir / "item_icons" / "1500.png").exists()


def test_sync_and_publish_eqgm_web_cache_commit_only(tmp_path: Path) -> None:
    import os

    export_dir = tmp_path / "export"
    export_dir.mkdir()
    (export_dir / "raid_bis_catalog.json").write_text('{"ok":true}', encoding="utf-8")
    icons = export_dir / "item_icons" / "1"
    icons.mkdir(parents=True)
    (icons / "1500.png").write_bytes(PNG_MIN)

    repo = tmp_path / "EQGM_Web"
    repo.mkdir()
    git_env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "--allow-empty", "-m", "init"],
        cwd=repo,
        check=True,
        capture_output=True,
        env=git_env,
    )
    (repo / "cache").mkdir()
    (repo / "cache" / "keep_me.json").write_text("{}", encoding="utf-8")
    (repo / "cache" / "item_icons" / "9").mkdir(parents=True)
    (repo / "cache" / "item_icons" / "9" / "9001.png").write_bytes(PNG_MIN)

    updated = sync_export_into_eqgm_web_cache(export_dir, repo, include_icons=True)
    assert "raid_bis_catalog.json" in updated
    assert (repo / "cache" / "raid_bis_catalog.json").read_text(encoding="utf-8") == '{"ok":true}'
    assert (repo / "cache" / "item_icons" / "1" / "1500.png").is_file()
    # Existing remote icons not in the export are kept.
    assert (repo / "cache" / "item_icons" / "9" / "9001.png").is_file()
    assert (repo / "cache" / "keep_me.json").is_file()

    result = publish_eqgm_web_cache(
        export_dir,
        repo_dir=repo,
        include_icons=True,
        push=False,
        pull=False,
        commit_message="test cache update",
    )
    assert result["committed"] is True
    assert result["pushed"] is False
    # Second publish with same files is a no-op.
    again = publish_eqgm_web_cache(
        export_dir, repo_dir=repo, include_icons=True, push=False, pull=False
    )
    assert again["committed"] is False


def test_collect_item_ids_from_raid_catalogs(tmp_path: Path) -> None:
    (tmp_path / "raid_bis_catalog.json").write_text(
        json.dumps(
            {
                "catalog": {"items": [{"item_id": 10}, {"item_id": 11}]},
                "vendor": {"items": [{"item_id": 12}]},
            }
        ),
        encoding="utf-8",
    )
    assert collect_item_ids_from_raid_catalogs(tmp_path) == {10, 11, 12}
