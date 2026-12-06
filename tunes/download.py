"""Download an Openverse audio track plus its license-attribution file."""

from __future__ import annotations

import os
import re
import urllib.parse

from .client import OpenverseClient, attribution_text


def safe_filename(audio_id: str, url: str, default_ext: str = ".mp3") -> str:
    """Build a safe on-disk filename from the record id + source URL.

    The id is a UUID, so it is unique and filesystem-safe. The extension
    comes from the source URL when it has one, otherwise ``default_ext``.
    """
    path = urllib.parse.urlparse(url or "").path
    tail = path.rsplit("/", 1)[-1]
    ext = ""
    if "." in tail:
        ext = "." + re.sub(r"[^A-Za-z0-9]", "", tail.rsplit(".", 1)[-1])[:5]
    if not ext:
        ext = default_ext
    return f"{audio_id}{ext}"


def download_audio(
    client: OpenverseClient, audio_id: str, out_dir: str
) -> dict:
    """Download one track by Openverse id.

    Returns a dict with the record, the saved file path, bytes written and
    the attribution-file path. Raises OpenverseError on any failure.
    """
    record = client.get_audio(audio_id)
    url = record.get("url") or ""
    if not url:
        raise ValueError(f"record {audio_id!r} has no downloadable file URL")

    os.makedirs(out_dir, exist_ok=True)
    filename = safe_filename(audio_id, url)
    dest = os.path.join(out_dir, filename)
    written = client.download_file(url, dest)

    attribution_path = dest + ".attribution.txt"
    with open(attribution_path, "w", encoding="utf-8") as fh:
        fh.write(attribution_text(record) + "\n")

    return {
        "record": record,
        "file": dest,
        "bytes": written,
        "attribution_file": attribution_path,
    }
