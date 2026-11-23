"""Tiny stdlib HTTP helper shared by the Zotero scripts (replaces `requests`)."""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request


class ZoteroHTTPError(RuntimeError):
    """Connection refused, timeout, or non-2xx answer from the Zotero Local API."""


def get_text(url: str, headers: dict | None = None, params: dict | None = None, timeout: int = 20) -> str:
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raise ZoteroHTTPError(f"HTTP {e.code} from {url}") from e
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ZoteroHTTPError(f"cannot reach {url}: {getattr(e, 'reason', e)}") from e


def get_json(url: str, headers: dict | None = None, params: dict | None = None, timeout: int = 20):
    text = get_text(url, headers, params, timeout)
    try:
        return json.loads(text)
    except ValueError as e:
        raise ZoteroHTTPError(f"non-JSON answer from {url}") from e
