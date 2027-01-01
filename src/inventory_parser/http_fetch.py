"""HTTPS fetches limited to EQ Resource and raidloot hosts."""

from __future__ import annotations

import http.client
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
from urllib.parse import urljoin, urlparse

# Explicit allowlist kept for callers that pass allowed_hosts=; host checks also
# accept any *.eqresource.com subdomain via _host_allowed().
ALLOWED_HOSTS = frozenset(
    {
        "eqresource.com",
        "www.eqresource.com",
        "items.eqresource.com",
        "spells.eqresource.com",
        "achievements.eqresource.com",
        "sor.eqresource.com",
        "tob.eqresource.com",
        "ls.eqresource.com",
        "nos.eqresource.com",
        "raidloot.com",
        "www.raidloot.com",
    }
)

_RAIDLOOT_HOSTS = frozenset({"raidloot.com", "www.raidloot.com"})

_MAX_HTML_BYTES = 5_000_000
MAX_ICON_BYTES = 256_000
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"

_RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
_REDIRECT_STATUSES = frozenset({301, 302, 303, 307, 308})
_MAX_REDIRECTS = 5
_DEFAULT_MAX_ATTEMPTS = 3
_DEFAULT_BACKOFF_S = 0.5

_tls = threading.local()


def _host_allowed(host: str, allowed_hosts: frozenset[str]) -> bool:
    """True for raidloot hosts or any eqresource.com / *.eqresource.com host."""
    if not host:
        return False
    if host in allowed_hosts or host in _RAIDLOOT_HOSTS:
        return True
    if host == "eqresource.com" or host.endswith(".eqresource.com"):
        return True
    return False


def _require_allowed_url(url: str, *, allowed_hosts: frozenset[str] = ALLOWED_HOSTS) -> None:
    parsed = urlparse(url)
    host = (parsed.hostname or "").casefold()
    if parsed.scheme != "https":
        raise urllib.error.URLError("Refusing non-HTTPS request.")
    if parsed.username or parsed.password:
        raise urllib.error.URLError("Refusing URL with userinfo.")
    if parsed.port not in (None, 443):
        raise urllib.error.URLError("Refusing unexpected HTTPS port.")
    if not _host_allowed(host, allowed_hosts):
        raise urllib.error.URLError(f"Refusing request to {host or parsed.netloc}.")


def http_get_bytes(
    url: str,
    *,
    timeout: float,
    user_agent: str,
    max_bytes: int = _MAX_HTML_BYTES,
    allowed_hosts: frozenset[str] = ALLOWED_HOSTS,
    max_attempts: int = _DEFAULT_MAX_ATTEMPTS,
    backoff_s: float = _DEFAULT_BACKOFF_S,
) -> bytes:
    """GET ``url`` and return the body, capped at ``max_bytes``."""
    return _http_bytes(
        url,
        timeout=timeout,
        user_agent=user_agent,
        max_bytes=max_bytes,
        allowed_hosts=allowed_hosts,
        data=None,
        content_type=None,
        max_attempts=max_attempts,
        backoff_s=backoff_s,
    )


def http_get_text(
    url: str,
    *,
    timeout: float,
    user_agent: str,
    max_bytes: int = _MAX_HTML_BYTES,
    max_attempts: int = _DEFAULT_MAX_ATTEMPTS,
    backoff_s: float = _DEFAULT_BACKOFF_S,
) -> str:
    return http_get_bytes(
        url,
        timeout=timeout,
        user_agent=user_agent,
        max_bytes=max_bytes,
        max_attempts=max_attempts,
        backoff_s=backoff_s,
    ).decode("utf-8", errors="replace")


def http_post_text(
    url: str,
    payload: dict[str, str],
    *,
    timeout: float,
    user_agent: str,
    max_bytes: int = _MAX_HTML_BYTES,
    max_attempts: int = _DEFAULT_MAX_ATTEMPTS,
    backoff_s: float = _DEFAULT_BACKOFF_S,
) -> str:
    body = urllib.parse.urlencode(payload).encode("utf-8")
    raw = _http_bytes(
        url,
        timeout=timeout,
        user_agent=user_agent,
        max_bytes=max_bytes,
        allowed_hosts=ALLOWED_HOSTS,
        data=body,
        content_type="application/x-www-form-urlencoded",
        max_attempts=max_attempts,
        backoff_s=backoff_s,
    )
    return raw.decode("utf-8", errors="replace")


def is_png(data: bytes, *, max_bytes: int = MAX_ICON_BYTES) -> bool:
    return bool(data) and data.startswith(PNG_MAGIC) and len(data) <= max_bytes


def is_jpeg(data: bytes, *, max_bytes: int = MAX_ICON_BYTES) -> bool:
    return bool(data) and data.startswith(JPEG_MAGIC) and len(data) <= max_bytes


def close_pooled_connections() -> None:
    """Close this thread's keep-alive sockets (tests and process shutdown)."""
    pool = getattr(_tls, "conns", None)
    if not pool:
        return
    for conn in list(pool.values()):
        try:
            conn.close()
        except OSError:
            pass
    pool.clear()


def _connection_pool() -> dict[str, http.client.HTTPSConnection]:
    pool = getattr(_tls, "conns", None)
    if pool is None:
        pool = {}
        _tls.conns = pool
    return pool


def _drop_connection(host: str) -> None:
    conn = _connection_pool().pop(host, None)
    if conn is None:
        return
    try:
        conn.close()
    except OSError:
        pass


def _get_connection(host: str, timeout: float) -> http.client.HTTPSConnection:
    pool = _connection_pool()
    conn = pool.get(host)
    if conn is not None:
        conn.timeout = timeout
        return conn
    context = ssl.create_default_context()
    conn = http.client.HTTPSConnection(host, 443, timeout=timeout, context=context)
    pool[host] = conn
    return conn


def _request_path(parsed) -> str:
    path = parsed.path or "/"
    if parsed.query:
        return f"{path}?{parsed.query}"
    return path


def _read_limited(resp: http.client.HTTPResponse, max_bytes: int) -> bytes:
    chunks: list[bytes] = []
    remaining = max_bytes + 1
    while remaining > 0:
        piece = resp.read(min(65536, remaining))
        if not piece:
            break
        chunks.append(piece)
        remaining -= len(piece)
    raw = b"".join(chunks)
    if len(raw) > max_bytes:
        raise urllib.error.URLError("Response too large.")
    return raw


def _is_transient(exc: BaseException) -> bool:
    if isinstance(exc, TimeoutError):
        return True
    if isinstance(exc, (ConnectionResetError, ConnectionAbortedError, BrokenPipeError)):
        return True
    if isinstance(exc, http.client.RemoteDisconnected):
        return True
    if isinstance(exc, urllib.error.HTTPError) and exc.code in _RETRY_STATUSES:
        return True
    if isinstance(exc, urllib.error.URLError):
        reason = str(getattr(exc, "reason", "") or exc).casefold()
        if "refusing" in reason or "too large" in reason:
            return False
        transient_tokens = (
            "timed out",
            "timeout",
            "temporarily",
            "reset",
            "broken pipe",
            "connection aborted",
            "remote end closed",
            "unexpected_eof",
        )
        return any(token in reason for token in transient_tokens)
    if isinstance(exc, OSError):
        return True
    return False


def _http_bytes_once(
    url: str,
    *,
    timeout: float,
    user_agent: str,
    max_bytes: int,
    allowed_hosts: frozenset[str],
    data: bytes | None,
    content_type: str | None,
) -> bytes:
    current = url
    method = "POST" if data is not None else "GET"
    body = data
    headers_base = {"User-Agent": user_agent, "Connection": "keep-alive"}
    if content_type:
        headers_base["Content-Type"] = content_type

    for _hop in range(_MAX_REDIRECTS + 1):
        _require_allowed_url(current, allowed_hosts=allowed_hosts)
        parsed = urlparse(current)
        host = (parsed.hostname or "").casefold()
        conn = _get_connection(host, timeout)
        try:
            conn.request(method, _request_path(parsed), body=body, headers=headers_base)
            resp = conn.getresponse()
        except Exception:
            _drop_connection(host)
            raise

        status = int(resp.status)
        if status in _REDIRECT_STATUSES:
            location = resp.getheader("Location")
            _read_limited(resp, max_bytes)
            if not location:
                raise urllib.error.URLError("Redirect missing Location header.")
            current = urljoin(current, location)
            # 303 always becomes GET; 301/302 historically do too for POST.
            if status == 303 or (status in (301, 302) and method == "POST"):
                method = "GET"
                body = None
                headers_base.pop("Content-Type", None)
            continue

        raw = _read_limited(resp, max_bytes)
        if resp.getheader("Connection", "").casefold() == "close":
            _drop_connection(host)
        if status >= 400:
            raise urllib.error.HTTPError(
                current, status, resp.reason or f"HTTP {status}", resp.headers, None
            )
        return raw

    raise urllib.error.URLError("Too many redirects.")


def _http_bytes(
    url: str,
    *,
    timeout: float,
    user_agent: str,
    max_bytes: int,
    allowed_hosts: frozenset[str],
    data: bytes | None,
    content_type: str | None,
    max_attempts: int = _DEFAULT_MAX_ATTEMPTS,
    backoff_s: float = _DEFAULT_BACKOFF_S,
) -> bytes:
    from inventory_parser.generate_log import record_problem, record_website

    _require_allowed_url(url, allowed_hosts=allowed_hosts)
    attempts = max(1, int(max_attempts))
    last_exc: BaseException | None = None
    for attempt in range(attempts):
        try:
            raw = _http_bytes_once(
                url,
                timeout=timeout,
                user_agent=user_agent,
                max_bytes=max_bytes,
                allowed_hosts=allowed_hosts,
                data=data,
                content_type=content_type,
            )
            record_website(url)
            return raw
        except Exception as exc:
            last_exc = exc
            parsed = urlparse(url)
            host = (parsed.hostname or "").casefold()
            if host:
                _drop_connection(host)
            if attempt + 1 >= attempts or not _is_transient(exc):
                reason = getattr(exc, "reason", None) or getattr(exc, "msg", None) or str(exc)
                record_problem(f"{url}: {reason}")
                raise
            delay = float(backoff_s) * (3**attempt)
            if delay > 0:
                time.sleep(delay)
    assert last_exc is not None
    raise last_exc
