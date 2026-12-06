# BUILD-NOTES — openverse-tunes

**Built:** 6 Dec 2026 (during MLH Global Hack Week: Open Source Week, 4–10 Dec 2026)
**Author:** Sandi Supriatna (sandixhunter / sandi215)
**Purpose:** submit as a new project to MLH GHW Open Source Week
(challenges "Hack with a public API" + "Create an Open Source Tool or
Library") to build the MLH account's track record. The tool itself is also
genuinely useful for Sandi's video work — CC-legal music/SFX for hackathon
demo videos.

## What was built

A Python CLI (`tunes`) that searches the Openverse public API for
CC-licensed audio and downloads tracks with an automatic license-attribution
file. New code written for this event — not copied from an old repo. The
Openverse skill (`~/workspace/custom-skills/openverse/`, helper
`scripts/openverse_search.py`) was used as **reference only** for the API
shape (endpoints, query params, license filters); every line of `tunes/` was
written fresh for this project.

### Files

| File | What it is |
|---|---|
| `tunes/__init__.py` | Package metadata (`__version__ = "0.1.0"`) |
| `tunes/__main__.py` | Allows `python -m tunes` |
| `tunes/cli.py` | argparse CLI: `search` + `download` subcommands, `--json`, `--version` |
| `tunes/client.py` | `OpenverseClient` (requests), license/duration/attribution helpers |
| `tunes/download.py` | Download + `.attribution.txt` writer |
| `pyproject.toml` | Packaging + `tunes` console script |
| `requirements.txt` | `requests>=2.28` (only dependency) |
| `README.md` | Install/usage + real example outputs |
| `LICENSE` | MIT (Copyright (c) 2026 Sandi Supriatna) |
| `.gitignore` | Standard Python + `downloads/` |
| `examples/search-lofi-chill.txt` | Full output: `search "lofi chill"` — 237 matches |
| `examples/search-rain-sounds.txt` | Full output: `search "rain sounds"` — 240 matches |
| `examples/search-epic-orchestral.txt` | Full output: `search "epic orchestral"` — 196 matches |
| `examples/download-example.txt` | Full output: `download 49d78ec0-…` — 790,335 bytes |
| `BUILD-NOTES.md` | This file |

No secrets, keys or credentials anywhere in the repo. The tool needs no API
key at all.

## Test results (live API, 6 Dec 2026, from this VM)

| Test | Result |
|---|---|
| `python -m tunes search "lofi chill" --n 5` | ✅ 237 matches, 5 shown |
| `python -m tunes search "rain sounds" --n 3` | ✅ 240 matches, 3 shown |
| `python -m tunes search "epic orchestral" --n 3` | ✅ 196 matches, 3 shown |
| `python -m tunes download 49d78ec0-2191-449e-84db-2bad01a1d050` | ✅ 790,335-byte valid MP3 (MPEG layer III, 128 kbps, 44.1 kHz) + `.attribution.txt` |
| `python -m tunes search "lofi" --n 1 --json` | ✅ valid JSON output |
| `python -m tunes --version` | ✅ `tunes 0.1.0` |
| `python -m tunes download 00000000-0000-0000-0000-000000000000` | ✅ clean error `not found on Openverse`, exit code 1 |
| `python -m compileall tunes` | ✅ no syntax errors |
| `pip install .` in a fresh venv, then `tunes search …` | ✅ console script works |

## Honest findings (for the MLH `ai_tools` field and for users)

1. **AI used to build this:** this project was built with **Muse** (Meta's
   AI agent, model Muse Spark) — the agent wrote the code, ran the live
   tests against the Openverse API, and wrote the docs. The human (Sandi)
   directed the project and will publish/submit it. To be disclosed in the
   MLH submission field `ai_tools` as: `Muse (Meta AI agent) — code,
   testing, documentation`.
2. **The `--category` audio filter is nearly useless.** The Openverse API
   rarely populates `category` on audio records, so `--category
   sound_effect` returned 0 results for "rain" while the same query without
   a category returned 240. The flag is kept (it maps to a real API
   parameter) and the quirk is documented in the README.
3. **Default license filter is commercial-safe** (`license_type=commercial`),
   so results are usable in public/commercial videos. `--license all` also
   returns non-commercial / no-derivatives tracks — only for non-commercial
   use.
4. **Audio quality is preview-grade** (typically 128 kbps MP3 from
   Freesound/Jamendo) — fine for demo videos, not for professional releases.
5. **Anonymous rate limit ~20 req/min.** The tool stops politely on HTTP
   429 instead of retrying.

## What is NOT done here (parent's job, via browser)

- No GitHub repo was created from this environment (no repo-create access).
  Next step: create public repo `sandi215/openverse-tunes`, push this folder,
  verify the repo is public + MIT-licensed.
- No MLH submission was made. Next step: submit the repo link to the GHW
  challenges "Hack with a public API" and "Create an Open Source Tool or
  Library" (event `-86`) — and, if the `-1e`/`-86` event check says the
  project must be tied to `-1e`, also to Grok Challenge 1 on `-1e`.
  Deadline: **Thu 10 Dec 2026, 13:00 ET = Fri 11 Dec 2026, 01:00 WIB**
  (safe target: Wed 10 Dec daytime WIB).
- After submitting: re-check the MLH profile "Projects" counter and the
  SpaceXAI promo-claim page — 1 project may or may not be enough to unlock
  the claim; MLH does not publish the threshold.
