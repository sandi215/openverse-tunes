"""Thin client for the Openverse public API (https://api.openverse.org/v1).

No account, no API key. Anonymous use is limited to roughly 20 requests
per minute; this client does not retry on 429 — it tells you to wait.
"""

from __future__ import annotations

import requests

API_BASE = "https://api.openverse.org/v1"
USER_AGENT = "openverse-tunes/0.1.0 (contact: sandixhunter@gmail.com)"

# License filters accepted by the API.
LICENSE_TYPES = ("commercial", "non-commercial", "all")

# Audio categories accepted by the API.
AUDIO_CATEGORIES = ("music", "sound_effect", "podcast")


class OpenverseError(Exception):
    """Raised when the Openverse API (or the network) fails."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class OpenverseClient:
    """Minimal read-only client for the Openverse audio endpoints."""

    def __init__(self, session: requests.Session | None = None):
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})

    def _get(self, path: str, params: dict | None = None) -> dict:
        url = API_BASE + path
        try:
            resp = self.session.get(url, params=params, timeout=30)
        except requests.RequestException as exc:
            raise OpenverseError(f"network error talking to Openverse: {exc}") from exc
        if resp.status_code == 429:
            raise OpenverseError(
                "Openverse rate limit hit (anonymous: ~20 requests/minute). "
                "Wait a minute and try again.",
                status=429,
            )
        if resp.status_code == 404:
            raise OpenverseError("not found on Openverse", status=404)
        if not resp.ok:
            raise OpenverseError(
                f"Openverse returned HTTP {resp.status_code}", status=resp.status_code
            )
        return resp.json()

    def search_audio(
        self,
        query: str,
        *,
        page_size: int = 5,
        license_type: str = "commercial",
        category: str | None = None,
    ) -> tuple[list[dict], int]:
        """Search CC-licensed audio. Returns (results, total_match_count)."""
        if license_type not in LICENSE_TYPES:
            raise ValueError(f"unknown license filter: {license_type!r}")
        if category is not None and category not in AUDIO_CATEGORIES:
            raise ValueError(f"unknown audio category: {category!r}")
        params: dict = {"q": query, "page_size": max(1, min(page_size, 50))}
        if license_type != "all":
            params["license_type"] = license_type
        if category:
            params["category"] = category
        data = self._get("/audio/", params)
        return data.get("results", []), data.get("result_count", 0)

    def get_audio(self, audio_id: str) -> dict:
        """Fetch one audio record by its Openverse id."""
        return self._get(f"/audio/{audio_id}/")

    def download_file(self, url: str, dest_path: str) -> int:
        """Stream a file from *url* to *dest_path*. Returns bytes written."""
        try:
            with self.session.get(url, stream=True, timeout=120) as resp:
                if not resp.ok:
                    raise OpenverseError(
                        f"download failed: HTTP {resp.status_code}",
                        status=resp.status_code,
                    )
                written = 0
                with open(dest_path, "wb") as fh:
                    for chunk in resp.iter_content(chunk_size=65536):
                        if chunk:
                            fh.write(chunk)
                            written += len(chunk)
        except requests.RequestException as exc:
            raise OpenverseError(f"network error while downloading: {exc}") from exc
        return written


def describe_license(record: dict) -> str:
    """Human-readable license string, e.g. 'CC BY 4.0' or 'CC0 1.0'."""
    name = (record.get("license") or "").strip()
    version = (record.get("license_version") or "").strip()
    return f"{name} {version}".strip() if version else name


def format_duration(milliseconds: int | None) -> str:
    """Milliseconds -> 'M:SS' (audio duration). Returns '?' when unknown."""
    if not milliseconds:
        return "?"
    total_seconds = int(milliseconds) // 1000
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes}:{seconds:02d}"


def attribution_text(record: dict) -> str:
    """Full attribution block for a record, ready to paste or save."""
    lines = [record.get("attribution") or "Attribution: (none provided by Openverse)"]
    source = record.get("foreign_landing_url")
    if source:
        lines.append(f"Source: {source}")
    license_url = record.get("license_url")
    if license_url:
        lines.append(f"License: {describe_license(record)} — {license_url}")
    return "\n".join(lines)
