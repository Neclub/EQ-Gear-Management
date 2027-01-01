import urllib.error

import pytest

from inventory_parser.http_fetch import http_get_text, http_post_text, is_jpeg, is_png


def test_http_get_rejects_non_https() -> None:
    with pytest.raises(urllib.error.URLError):
        http_get_text(
            "http://items.eqresource.com/items.php?id=1",
            timeout=1,
            user_agent="EQGM-test",
        )


def test_http_get_rejects_foreign_host() -> None:
    with pytest.raises(urllib.error.URLError):
        http_get_text("https://example.com/", timeout=1, user_agent="EQGM-test")


def test_host_allowed_accepts_eqresource_subdomains() -> None:
    from inventory_parser.http_fetch import ALLOWED_HOSTS, _host_allowed

    assert _host_allowed("nos.eqresource.com", ALLOWED_HOSTS)
    assert _host_allowed("spells.eqresource.com", ALLOWED_HOSTS)
    assert _host_allowed("eqresource.com", ALLOWED_HOSTS)
    assert _host_allowed("www.raidloot.com", ALLOWED_HOSTS)
    assert not _host_allowed("example.com", ALLOWED_HOSTS)
    assert not _host_allowed("evil-eqresource.com", ALLOWED_HOSTS)


def test_http_get_allows_expansion_host_url_check() -> None:
    from inventory_parser.http_fetch import _require_allowed_url

    _require_allowed_url("https://nos.eqresource.com/raidarmor.php")
    _require_allowed_url("https://spells.eqresource.com/spellsearch.php")
    with pytest.raises(urllib.error.URLError):
        _require_allowed_url("https://example.com/")


def test_http_post_rejects_userinfo() -> None:
    with pytest.raises(urllib.error.URLError):
        http_post_text(
            "https://evil@items.eqresource.com/items.php",
            {"q": "1"},
            timeout=1,
            user_agent="EQGM-test",
        )


def test_is_png_accepts_small_png_header() -> None:
    assert is_png(b"\x89PNG\r\n\x1a\n" + b"\x00" * 32)
    assert not is_png(b"<html>not a png</html>")
    assert not is_png(b"\x89PNG\r\n\x1a\n" + b"\x00" * 300_000)
    assert not is_png(b"")


def test_is_jpeg_accepts_small_jpeg_header() -> None:
    assert is_jpeg(b"\xff\xd8\xff" + b"\x00" * 32)
    assert not is_jpeg(b"\x89PNG\r\n\x1a\n" + b"\x00" * 32)
    assert not is_jpeg(b"")


def test_load_icon_png_rejects_non_png_cache(tmp_path, monkeypatch) -> None:
    from inventory_parser.raid_bis import icons as icon_mod

    monkeypatch.setattr(icon_mod, "icon_cache_dir", lambda: tmp_path)
    junk = tmp_path / "5297.png"
    junk.write_bytes(b"<html>not an icon</html>")
    assert icon_mod._load_icon_png("5297", allow_network=False) is None
    assert icon_mod._load_icon_png("not-digits", allow_network=False) is None


class _FakeResp:
    def __init__(self, status=200, body=b"ok", headers=None, reason="OK"):
        self.status = status
        self.reason = reason
        self._body = body
        self._sent = False
        self.headers = headers or {}

    def getheader(self, name, default=None):
        for key, value in self.headers.items():
            if key.casefold() == str(name).casefold():
                return value
        return default

    def read(self, _n):
        if self._sent:
            return b""
        self._sent = True
        return self._body


def _install_fake_https(monkeypatch, responses, *, fail_first=None):
    from inventory_parser import http_fetch

    created = {"n": 0}
    queue = list(responses)

    class FakeConn:
        def __init__(self, host, port, timeout=0, context=None):
            created["n"] += 1
            self.host = host
            self.timeout = timeout
            self._failed = False

        def request(self, *_a, **_k):
            if fail_first is not None and not self._failed and created["n"] == 1:
                self._failed = True
                raise fail_first

        def getresponse(self):
            if not queue:
                raise AssertionError("unexpected extra HTTP request")
            return queue.pop(0)

        def close(self):
            return None

    monkeypatch.setattr(http_fetch.http.client, "HTTPSConnection", FakeConn)
    http_fetch.close_pooled_connections()
    return created


def test_http_keep_alive_reuses_connection(monkeypatch) -> None:
    from inventory_parser.http_fetch import http_get_bytes

    created = _install_fake_https(
        monkeypatch, [_FakeResp(body=b"one"), _FakeResp(body=b"two")]
    )
    first = http_get_bytes(
        "https://items.eqresource.com/items.php?id=1",
        timeout=1,
        user_agent="EQGM-test",
        backoff_s=0,
    )
    second = http_get_bytes(
        "https://items.eqresource.com/items.php?id=2",
        timeout=1,
        user_agent="EQGM-test",
        backoff_s=0,
    )
    assert first == b"one"
    assert second == b"two"
    assert created["n"] == 1


def test_http_reconnects_after_stale_socket(monkeypatch) -> None:
    import http.client

    from inventory_parser.http_fetch import http_get_bytes

    created = _install_fake_https(
        monkeypatch,
        [_FakeResp(body=b"ok")],
        fail_first=http.client.RemoteDisconnected("closed"),
    )
    data = http_get_bytes(
        "https://items.eqresource.com/items.php?id=1",
        timeout=1,
        user_agent="EQGM-test",
        backoff_s=0,
    )
    assert data == b"ok"
    assert created["n"] == 2


def test_http_retries_transient_503(monkeypatch) -> None:
    from inventory_parser.http_fetch import http_get_bytes

    created = _install_fake_https(
        monkeypatch,
        [_FakeResp(status=503, body=b"busy", reason="Unavailable"), _FakeResp(body=b"ok")],
    )
    data = http_get_bytes(
        "https://items.eqresource.com/items.php?id=1",
        timeout=1,
        user_agent="EQGM-test",
        backoff_s=0,
    )
    assert data == b"ok"
    assert created["n"] == 2


def test_http_does_not_retry_404(monkeypatch) -> None:
    from inventory_parser.http_fetch import http_get_bytes

    created = _install_fake_https(
        monkeypatch, [_FakeResp(status=404, body=b"missing", reason="Not Found")]
    )
    with pytest.raises(urllib.error.HTTPError) as exc:
        http_get_bytes(
            "https://items.eqresource.com/items.php?id=1",
            timeout=1,
            user_agent="EQGM-test",
            backoff_s=0,
        )
    assert exc.value.code == 404
    assert created["n"] == 1


def test_http_rejects_disallowed_redirect(monkeypatch) -> None:
    from inventory_parser.http_fetch import http_get_bytes

    _install_fake_https(
        monkeypatch,
        [
            _FakeResp(
                status=302,
                body=b"",
                headers={"Location": "https://example.com/steal"},
                reason="Found",
            )
        ],
    )
    with pytest.raises(urllib.error.URLError):
        http_get_bytes(
            "https://items.eqresource.com/items.php?id=1",
            timeout=1,
            user_agent="EQGM-test",
            backoff_s=0,
        )
