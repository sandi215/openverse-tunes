"""Command-line interface for openverse-tunes.

Usage:
    tunes search "<query>" [--n 5] [--category music|sound_effect|podcast]
                          [--license commercial|non-commercial|all] [--json]
    tunes download <id> [--out DIR]
    tunes --version
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .client import (
    AUDIO_CATEGORIES,
    LICENSE_TYPES,
    OpenverseClient,
    OpenverseError,
    attribution_text,
    describe_license,
    format_duration,
)
from .download import download_audio


def _print_search_human(results: list[dict], total: int, query: str) -> None:
    print(f"Found {total} match(es) for {query!r} — showing {len(results)}:\n")
    for i, rec in enumerate(results, start=1):
        title = rec.get("title") or "(untitled)"
        creator = rec.get("creator") or "unknown creator"
        print(f"[{i}] {title}")
        print(f"    by {creator}")
        print(f"    duration: {format_duration(rec.get('duration'))}")
        print(f"    license:  {describe_license(rec)}")
        print(f"    id:       {rec.get('id')}")
        print(f"    source:   {rec.get('foreign_landing_url') or ''}")
        print(f"    file:     {rec.get('url') or ''}")
        attribution = rec.get("attribution")
        if attribution:
            print(f"    credit:   {attribution}")
        print()


def _print_search_json(results: list[dict], total: int) -> None:
    out = []
    for rec in results:
        out.append(
            {
                "id": rec.get("id"),
                "title": rec.get("title"),
                "creator": rec.get("creator"),
                "duration_seconds": (rec.get("duration") or 0) // 1000,
                "license": describe_license(rec),
                "license_url": rec.get("license_url"),
                "url": rec.get("url"),
                "foreign_landing_url": rec.get("foreign_landing_url"),
                "attribution": rec.get("attribution"),
            }
        )
    print(json.dumps({"total": total, "results": out}, indent=2, ensure_ascii=False))


def cmd_search(client: OpenverseClient, args: argparse.Namespace) -> int:
    try:
        results, total = client.search_audio(
            args.query,
            page_size=args.n,
            license_type=args.license,
            category=args.category,
        )
    except OpenverseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        _print_search_json(results, total)
    else:
        _print_search_human(results, total, args.query)
    return 0


def cmd_download(client: OpenverseClient, args: argparse.Namespace) -> int:
    try:
        result = download_audio(client, args.audio_id, args.out)
    except OpenverseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    rec = result["record"]
    print(f"Downloaded: {result['file']} ({result['bytes']:,} bytes)")
    print(f"Attribution saved to: {result['attribution_file']}")
    print()
    print(attribution_text(rec))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tunes",
        description=(
            "Find and download CC-licensed music & sound effects from "
            "Openverse (api.openverse.org). Free, no account, no API key."
        ),
    )
    parser.add_argument("--version", action="version", version=f"tunes {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser(
        "search", help="search CC-licensed audio (music & SFX)"
    )
    p_search.add_argument("query", help='search terms, e.g. "lofi chill"')
    p_search.add_argument(
        "--n", type=int, default=5, help="results to show (default 5, max 50)"
    )
    p_search.add_argument(
        "--category",
        choices=list(AUDIO_CATEGORIES),
        default=None,
        help="filter by audio category (default: all)",
    )
    p_search.add_argument(
        "--license",
        choices=list(LICENSE_TYPES),
        default="commercial",
        help="license filter: commercial-safe (default), non-commercial, or all",
    )
    p_search.add_argument(
        "--json", action="store_true", help="print machine-readable JSON instead"
    )
    p_search.set_defaults(func=cmd_search)

    p_dl = sub.add_parser(
        "download", help="download one track by id (+ attribution file)"
    )
    p_dl.add_argument("audio_id", help="Openverse audio id (from search output)")
    p_dl.add_argument(
        "--out",
        default="downloads",
        help="directory to save into (default: ./downloads)",
    )
    p_dl.set_defaults(func=cmd_download)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    client = OpenverseClient()
    return args.func(client, args)


if __name__ == "__main__":
    raise SystemExit(main())
