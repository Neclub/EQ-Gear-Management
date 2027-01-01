import json
from unittest.mock import patch

from inventory_parser.app_updates import (
    DOWNLOAD_URL_PREFIX,
    check_for_updates,
    exe_asset_url,
    installer_asset_url,
    is_allowed_download_url,
    is_newer,
    normalize_tag,
    parse_version,
)
from inventory_parser.web_api import WebApi


def _release_payload(tag: str, exe_name: str | None = None) -> dict:
    version = tag[1:] if tag.startswith("v") else tag
    name = exe_name if exe_name is not None else f"EQGM-install-{version}.exe"
    url = f"{DOWNLOAD_URL_PREFIX}releases/download/{tag}/{name}"
    return {
        "tag_name": tag,
        "assets": [{"name": name, "browser_download_url": url}],
    }


def test_parse_version_and_v_prefix() -> None:
    assert parse_version("1.21.0") == (1, 21, 0)
    assert parse_version("v1.22.0") == (1, 22, 0)
    assert parse_version("nope") is None
    assert normalize_tag("v1.21.0") == "1.21.0"
    assert normalize_tag("1.21.0") == "1.21.0"


def test_is_newer_compares_semver() -> None:
    assert is_newer("1.22.0", "1.21.0") is True
    assert is_newer("1.21.0", "1.21.0") is False
    assert is_newer("1.20.9", "1.21.0") is False
    assert is_newer("v1.22.0", "1.21.0") is True


def test_exe_asset_url_picks_eqgm_installer() -> None:
    payload = _release_payload("v1.22.0")
    url = exe_asset_url(payload)
    assert url.endswith("EQGM-install-1.22.0.exe")
    assert is_allowed_download_url(url)
    assert not is_allowed_download_url(
        "https://example.com/EQGM-install-1.22.0.exe"
    )


def test_installer_asset_url_prefers_msi_over_exe() -> None:
    exe_url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.exe"
    msi_url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.msi"
    # Even when .exe appears first in the GitHub assets list, .msi wins.
    payload = {
        "tag_name": "v1.22.0",
        "assets": [
            {"name": "EQGM-install-1.22.0.exe", "browser_download_url": exe_url},
            {"name": "EQGM-install-1.22.0.msi", "browser_download_url": msi_url},
        ],
    }
    assert installer_asset_url(payload) == msi_url
    assert exe_asset_url(payload) == msi_url


def test_installer_asset_url_falls_back_to_exe_when_msi_invalid_or_missing() -> None:
    exe_url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.exe"
    payload = {
        "tag_name": "v1.22.0",
        "assets": [
            {
                "name": "EQGM-install-1.22.0.msi",
                "browser_download_url": "https://example.com/EQGM-install-1.22.0.msi",
            },
            {"name": "EQGM-install-1.22.0.exe", "browser_download_url": exe_url},
        ],
    }
    assert installer_asset_url(payload) == exe_url


def test_allowed_download_url_rejects_lookalikes() -> None:
    good = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.exe"
    good_msi = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.msi"
    assert is_allowed_download_url(good)
    assert is_allowed_download_url(good_msi)
    assert is_allowed_download_url(
        f"{DOWNLOAD_URL_PREFIX}releases/download/1.22.0/EQGM-install-1.22.0.exe"
    )
    assert is_allowed_download_url(
        f"{DOWNLOAD_URL_PREFIX}releases/download/1.22.0/EQGM-install-1.22.0.msi"
    )
    rejected = [
        "https://example.com/EQGM-install-1.22.0.exe",
        "https://example.com/EQGM-install-1.22.0.msi",
        "http://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.exe",
        "http://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.msi",
        "https://github.com.evil.example/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.exe",
        "https://github.com/Neclub/EQ-Gear-Management.evil/releases/download/v1.22.0/EQGM-install-1.22.0.exe",
        "https://github.com/Neclub/EQ-Gear-Management/../../evil/releases/download/v1.22.0/EQGM-install-1.22.0.exe",
        "https://github.com/Neclub/EQ-Gear-Management/wiki/EQGM-install-1.22.0.exe",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/other.exe",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/other.msi",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-1.22.0.exe",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-1.22.0.msi",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-9.9.9.exe",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-9.9.9.msi",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.zip",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.exe?next=https://evil.example",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.msi?next=https://evil.example",
        "https://evil.example@github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.exe",
        "https://github.com/Neclub/EQ-Gear-Management/releases/download/v1.22.0/EQGM-install-1.22.0.exe\nhttps://evil.example",
        None,
        123,
        "",
    ]
    for url in rejected:
        assert is_allowed_download_url(url) is False, url


def test_exe_asset_url_ignores_non_release_asset() -> None:
    payload = {
        "tag_name": "v1.22.0",
        "assets": [
            {
                "name": "EQGM-install-1.22.0.exe",
                "browser_download_url": "https://example.com/EQGM-install-1.22.0.exe",
            }
        ],
    }
    assert exe_asset_url(payload) is None


def test_check_for_updates_latest(monkeypatch) -> None:
    payload = _release_payload("v1.21.0")

    def fake_fetch() -> dict:
        return payload

    monkeypatch.setattr("inventory_parser.app_updates._fetch_latest_payload", fake_fetch)
    result = check_for_updates("1.21.0")
    assert result["ok"] is True
    assert result["status"] == "latest"
    assert result["message"] == "You have the latest version."


def test_check_for_updates_newer_release(monkeypatch) -> None:
    payload = _release_payload("v1.22.0")

    def fake_fetch() -> dict:
        return payload

    monkeypatch.setattr("inventory_parser.app_updates._fetch_latest_payload", fake_fetch)
    result = check_for_updates("1.21.0")
    assert result["ok"] is True
    assert result["status"] == "update"
    assert result["current"] == "1.21.0"
    assert result["latest"] == "1.22.0"
    assert result["downloadUrl"].endswith("EQGM-install-1.22.0.exe")
    assert "Current version is 1.21.0" in result["message"]
    assert "Newest version 1.22.0" in result["message"]


def test_check_for_updates_fetch_error(monkeypatch) -> None:
    def boom() -> dict:
        raise TimeoutError("timed out")

    monkeypatch.setattr("inventory_parser.app_updates._fetch_latest_payload", boom)
    result = check_for_updates("1.21.0")
    assert result["ok"] is False
    assert result["status"] == "error"
    assert result["downloadUrl"] is None
    assert result["message"] == "Could not reach GitHub Releases."


def test_apply_update_rejects_foreign_url() -> None:
    api = WebApi()
    result = api.apply_update("https://example.com/EQGM-install-1.22.0.exe")
    assert result["ok"] is False
    traversal = (
        f"{DOWNLOAD_URL_PREFIX}../../evil/releases/download/v1.22.0/"
        "EQGM-install-1.22.0.exe"
    )
    with patch("inventory_parser.app_updates._launch_installer") as launch:
        blocked = api.apply_update(traversal)
    assert blocked["ok"] is False
    launch.assert_not_called()


def test_apply_update_downloads_launches_and_closes(tmp_path, monkeypatch) -> None:
    from io import BytesIO

    url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.exe"
    payload = b"MZ" + b"\0" * 64

    class FakeResp:
        def __init__(self) -> None:
            self.headers = {"Content-Length": str(len(payload))}
            self._buf = BytesIO(payload)

        def geturl(self) -> str:
            return url

        def read(self, n: int = -1) -> bytes:
            return self._buf.read() if n < 0 else self._buf.read(n)

        def __enter__(self):
            return self

        def __exit__(self, *args) -> None:
            return None

    class FakeOpener:
        def open(self, req, timeout=None):
            return FakeResp()

    monkeypatch.setattr(
        "inventory_parser.app_updates.updates_dir",
        lambda: tmp_path,
    )
    monkeypatch.setattr(
        "inventory_parser.app_updates.urllib.request.build_opener",
        lambda *args, **kwargs: FakeOpener(),
    )
    launched: list[str] = []

    def fake_launch(path) -> None:
        launched.append(str(path))

    monkeypatch.setattr("inventory_parser.app_updates._launch_installer", fake_launch)

    class FakeWindow:
        def __init__(self) -> None:
            self.destroyed = False

        def destroy(self) -> None:
            self.destroyed = True

    api = WebApi()
    window = FakeWindow()
    api.bind_window(window)
    result = api.apply_update(url)
    assert result["ok"] is True
    assert launched and launched[0].endswith("EQGM-install-1.22.0.exe")
    assert (tmp_path / "EQGM-install-1.22.0.exe").is_file()
    assert window.destroyed is True


def test_download_rejects_non_mz(tmp_path, monkeypatch) -> None:
    from io import BytesIO

    from inventory_parser.app_updates import download_and_launch_installer

    url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.exe"

    class FakeResp:
        headers = {"Content-Length": "4"}

        def geturl(self) -> str:
            return url

        def read(self, n: int = -1) -> bytes:
            return b"XXXX"[:n] if n >= 0 else b"XXXX"

        def __enter__(self):
            return self

        def __exit__(self, *args) -> None:
            return None

    class FakeOpener:
        def open(self, req, timeout=None):
            return FakeResp()

    monkeypatch.setattr("inventory_parser.app_updates.updates_dir", lambda: tmp_path)
    monkeypatch.setattr(
        "inventory_parser.app_updates.urllib.request.build_opener",
        lambda *args, **kwargs: FakeOpener(),
    )
    with patch("inventory_parser.app_updates._launch_installer") as launch:
        result = download_and_launch_installer(url)
    assert result["ok"] is False
    assert "not a Windows installer" in result["error"]
    launch.assert_not_called()


def test_apply_update_downloads_and_launches_msi(tmp_path, monkeypatch) -> None:
    from io import BytesIO

    url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.msi"
    payload = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64

    class FakeResp:
        def __init__(self) -> None:
            self.headers = {"Content-Length": str(len(payload))}
            self._buf = BytesIO(payload)

        def geturl(self) -> str:
            return url

        def read(self, n: int = -1) -> bytes:
            return self._buf.read() if n < 0 else self._buf.read(n)

        def __enter__(self):
            return self

        def __exit__(self, *args) -> None:
            return None

    class FakeOpener:
        def open(self, req, timeout=None):
            return FakeResp()

    monkeypatch.setattr("inventory_parser.app_updates.updates_dir", lambda: tmp_path)
    monkeypatch.setattr(
        "inventory_parser.app_updates.urllib.request.build_opener",
        lambda *args, **kwargs: FakeOpener(),
    )
    launched: list[str] = []
    monkeypatch.setattr(
        "inventory_parser.app_updates._launch_installer",
        lambda path: launched.append(str(path)),
    )

    class FakeWindow:
        destroyed = False

        def destroy(self) -> None:
            self.destroyed = True

    api = WebApi()
    window = FakeWindow()
    api.bind_window(window)
    result = api.apply_update(url)
    assert result["ok"] is True
    assert launched and launched[0].endswith("EQGM-install-1.22.0.msi")
    assert (tmp_path / "EQGM-install-1.22.0.msi").is_file()
    assert window.destroyed is True


def test_download_msi_rejects_exe_or_garbage_magic(tmp_path, monkeypatch) -> None:
    from io import BytesIO

    from inventory_parser.app_updates import download_and_launch_installer

    url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.msi"
    bad_payload = b"MZ" + b"\0" * 32

    class FakeResp:
        headers = {"Content-Length": str(len(bad_payload))}

        def __init__(self) -> None:
            self._buf = BytesIO(bad_payload)

        def geturl(self) -> str:
            return url

        def read(self, n: int = -1) -> bytes:
            return self._buf.read() if n < 0 else self._buf.read(n)

        def __enter__(self):
            return self

        def __exit__(self, *args) -> None:
            return None

    class FakeOpener:
        def open(self, req, timeout=None):
            return FakeResp()

    monkeypatch.setattr("inventory_parser.app_updates.updates_dir", lambda: tmp_path)
    monkeypatch.setattr(
        "inventory_parser.app_updates.urllib.request.build_opener",
        lambda *args, **kwargs: FakeOpener(),
    )
    with patch("inventory_parser.app_updates._launch_installer") as launch:
        result = download_and_launch_installer(url)
    assert result["ok"] is False
    assert "not a Windows installer" in result["error"]
    launch.assert_not_called()


def test_download_rejects_bad_redirect_host() -> None:
    from inventory_parser.app_updates import _InstallerDownloadRedirectHandler
    import urllib.error

    handler = _InstallerDownloadRedirectHandler()
    req = urllib.request.Request(
        f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.exe"
    )
    try:
        handler.redirect_request(
            req, None, 302, "Found", {}, "https://evil.example/EQGM-install-1.22.0.exe"
        )
        raised = False
    except urllib.error.URLError:
        raised = True
    assert raised is True


def test_download_rejects_oversized(tmp_path, monkeypatch) -> None:
    from inventory_parser.app_updates import (
        _MAX_INSTALLER_BYTES,
        download_and_launch_installer,
    )

    url = f"{DOWNLOAD_URL_PREFIX}releases/download/v1.22.0/EQGM-install-1.22.0.exe"

    class FakeResp:
        headers = {"Content-Length": str(_MAX_INSTALLER_BYTES + 1)}

        def geturl(self) -> str:
            return url

        def read(self, n: int = -1) -> bytes:
            return b""

        def __enter__(self):
            return self

        def __exit__(self, *args) -> None:
            return None

    class FakeOpener:
        def open(self, req, timeout=None):
            return FakeResp()

    monkeypatch.setattr("inventory_parser.app_updates.updates_dir", lambda: tmp_path)
    monkeypatch.setattr(
        "inventory_parser.app_updates.urllib.request.build_opener",
        lambda *args, **kwargs: FakeOpener(),
    )
    with patch("inventory_parser.app_updates._launch_installer") as launch:
        result = download_and_launch_installer(url)
    assert result["ok"] is False
    assert "too large" in result["error"]
    launch.assert_not_called()


def test_clear_cache_deletes_cache_files_keeps_settings(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        "inventory_parser.slot2_augs.paths.appdata_dir",
        lambda: tmp_path,
    )
    monkeypatch.setattr(
        "inventory_parser.prebuilt_cache.appdata_dir",
        lambda: tmp_path,
    )
    (tmp_path / "settings.json").write_text('{"output_format":"both"}\n', encoding="utf-8")
    (tmp_path / "weight_overrides.json").write_text("{}\n", encoding="utf-8")
    (tmp_path / "raid_bis_catalog.json").write_text("{}\n", encoding="utf-8")
    (tmp_path / "eqresource_aug_cache.json").write_text("{}\n", encoding="utf-8")
    (tmp_path / "prebuilt_cache_meta.json").write_text('{"sha":"x"}\n', encoding="utf-8")
    (tmp_path / "last_report.log").write_text("keep me\n", encoding="utf-8")
    icons = tmp_path / "item_icons"
    icons.mkdir()
    (icons / "1.png").write_bytes(b"\x89PNG\r\n\x1a\n")

    result = WebApi().clear_cache()
    assert result["ok"] is True
    assert "raid_bis_catalog.json" in result["deleted"]
    assert "eqresource_aug_cache.json" in result["deleted"]
    assert "item_icons" in result["deleted"]
    assert "prebuilt_cache_meta.json" in result["deleted"]
    assert result["errors"] == []
    assert (tmp_path / "settings.json").is_file()
    assert (tmp_path / "weight_overrides.json").is_file()
    assert (tmp_path / "last_report.log").read_text(encoding="utf-8") == "keep me\n"
    assert not (tmp_path / "raid_bis_catalog.json").exists()
    assert not (tmp_path / "eqresource_aug_cache.json").exists()
    assert not (tmp_path / "prebuilt_cache_meta.json").exists()
    assert not icons.exists()


def test_clear_cache_ok_when_empty(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        "inventory_parser.slot2_augs.paths.appdata_dir",
        lambda: tmp_path,
    )
    monkeypatch.setattr(
        "inventory_parser.prebuilt_cache.appdata_dir",
        lambda: tmp_path,
    )
    result = WebApi().clear_cache()
    assert result["ok"] is True
    assert result["deleted"] == []
    assert result["errors"] == []


def test_open_website_opens_product_page() -> None:
    from inventory_parser.web_api import PRODUCT_WEBSITE_URL

    api = WebApi()
    with patch("inventory_parser.web_api.webbrowser.open") as open_browser:
        result = api.open_website()
    assert result["ok"] is True
    assert result["url"] == PRODUCT_WEBSITE_URL
    open_browser.assert_called_once_with(PRODUCT_WEBSITE_URL)


def test_open_user_manual_opens_manual_page() -> None:
    from inventory_parser.web_api import PRODUCT_MANUAL_URL

    api = WebApi()
    with patch("inventory_parser.web_api.webbrowser.open") as open_browser:
        result = api.open_user_manual()
    assert result["ok"] is True
    assert result["url"] == PRODUCT_MANUAL_URL
    open_browser.assert_called_once_with(PRODUCT_MANUAL_URL)


def test_open_last_report_log_missing(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        "inventory_parser.web_api.last_report_log_path",
        lambda: tmp_path / "last_report.log",
    )
    result = WebApi().open_last_report_log()
    assert result["ok"] is False
    assert "No last_report.log yet" in result["error"]


def test_open_last_report_log_opens_existing(tmp_path, monkeypatch) -> None:
    log = tmp_path / "last_report.log"
    log.write_text("ok\n", encoding="utf-8")
    monkeypatch.setattr(
        "inventory_parser.web_api.last_report_log_path",
        lambda: log,
    )
    with patch("inventory_parser.web_api.os.startfile") as startfile:
        result = WebApi().open_last_report_log()
    assert result["ok"] is True
    assert result["path"] == str(log)
    startfile.assert_called_once_with(str(log))


def test_get_version_includes_website_url() -> None:
    from inventory_parser.web_api import PRODUCT_MANUAL_URL, PRODUCT_WEBSITE_URL

    info = WebApi().get_version()
    assert info["websiteUrl"] == PRODUCT_WEBSITE_URL
    assert info["manualUrl"] == PRODUCT_MANUAL_URL
    assert "version" in info


def test_check_for_updates_rejects_foreign_asset_url(monkeypatch) -> None:
    payload = {
        "tag_name": "v1.22.0",
        "assets": [
            {
                "name": "EQGM-install-1.22.0.exe",
                "browser_download_url": "https://example.com/EQGM-install-1.22.0.exe",
            }
        ],
    }
    monkeypatch.setattr("inventory_parser.app_updates._fetch_latest_payload", lambda: payload)
    result = check_for_updates("1.21.0")
    assert result["ok"] is False
    assert result["status"] == "error"
    assert result["downloadUrl"] is None


def test_check_for_updates_api_delegates(monkeypatch) -> None:
    monkeypatch.setattr(
        "inventory_parser.web_api.fetch_app_updates",
        lambda: {"ok": True, "status": "latest", "current": "1.21.0"},
    )
    api = WebApi()
    result = api.check_for_updates()
    assert result["status"] == "latest"


def test_sample_github_json_roundtrip() -> None:
    raw = json.dumps(_release_payload("v9.9.9"))
    payload = json.loads(raw)
    assert exe_asset_url(payload).endswith("EQGM-install-9.9.9.exe")


def test_gui_prompts_update_on_startup() -> None:
    from inventory_parser.package_data import read_gui_text

    text = "".join(
        read_gui_text(name)
        for name in (
            "setup_core.js",
            "setup_roster.js",
            "setup_options.js",
            "setup_generate.js",
            "setup.js",
        )
    )
    assert "checkForUpdatesOnStartup" in text
    assert "void checkForUpdatesOnStartup();" in text
    assert "Current version:" in text
    assert "Newest version:" in text
    assert "apply_update" in text
    assert "Downloading update" in text
    assert "Would you like to install it?" in text
    assert "open_update_download" not in text


def test_gui_generate_error_uses_persistent_dialog() -> None:
    from inventory_parser.package_data import read_gui_text

    text = "".join(
        read_gui_text(name)
        for name in (
            "setup_core.js",
            "setup_roster.js",
            "setup_options.js",
            "setup_generate.js",
            "setup.js",
        )
    )
    assert "function showErrorDialog" in text
    assert 'showErrorDialog(msg, "Export failed")' in text
    assert "showToast(msg.replace" in text
    assert "showToast(msg, true)" not in text
