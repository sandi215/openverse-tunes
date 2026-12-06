# openverse-tunes

Find and download **Creative Commons-licensed music & sound effects** from
[Openverse](https://openverse.org) — the free, open search engine for
openly-licensed media (WordPress project). Built for video makers who need
background music and SFX that are legal to publish.

```text
$ tunes search "lofi chill"
Found 237 match(es) for 'lofi chill' — showing 5:
...
```

No account. No API key. No payment. The Openverse public API
(`api.openverse.org`) is free for anonymous use (~20 requests/minute).

## Install

Requires Python 3.9+.

```bash
git clone https://github.com/sandi215/openverse-tunes
cd openverse-tunes
pip install .
```

Or without installing, straight from the repo:

```bash
pip install -r requirements.txt   # only `requests`
python -m tunes search "lofi chill"
```

## Usage

### Search

```bash
tunes search "<query>" [--n 5] [--category music|sound_effect|podcast]
                      [--license commercial|non-commercial|all] [--json]
```

- `--n` — how many results to show (default 5, max 50).
- `--license` — `commercial` (default: safe for public/commercial videos),
  `non-commercial`, or `all`.
- `--json` — machine-readable output instead of the human table.

### Download

```bash
tunes download <id> [--out DIR]
```

Downloads the track and writes `<file>.attribution.txt` next to it with the
ready-to-paste attribution, source link and license URL. Default output
directory is `./downloads`.

**Attribution is mandatory for CC BY / BY-SA tracks.** Keep the
`.attribution.txt` file and credit the creator in your video description or
end card. (CC0 tracks need no attribution, but the file is still written —
good practice.)

## Real examples (tested 6 Dec 2026, live API)

### 1. `tunes search "lofi chill" --n 5` — 237 matches

```text
Found 237 match(es) for 'lofi chill' — showing 5:

[1] Lofi chill melody
    by nowherengl
    duration: 0:34
    license:  cc0 1.0
    id:       49d78ec0-2191-449e-84db-2bad01a1d050
    source:   https://freesound.org/people/nowherengl/sounds/691948
    file:     https://cdn.freesound.org/previews/691/691948_15066744-hq.mp3
    credit:   "Lofi chill melody" by nowherengl is marked with CC0 1.0. ...

[2] Lofi Chilling Dreamy Style
    by greenflac
    duration: 2:08
    license:  by-nd 3.0
    id:       8c41c9bb-a168-42d3-9f61-8f43168eece3
    ...
```

### 2. `tunes search "rain sounds" --n 3` — 240 matches

```text
Found 240 match(es) for 'rain sounds' — showing 3:

[1] Rain Sound and Rainforest.mp3
    by INNORECORDS
    duration: 4:00
    license:  cc0 1.0
    id:       9df463a7-c243-4e7d-9251-20ca3b8f8cce
    source:   https://freesound.org/people/INNORECORDS/sounds/457447
    ...

[2] Birds in Rain Sounds (Scotland).wav
    by BurghRecords
    duration: 3:14
    license:  cc0 1.0
    ...
```

### 3. `tunes search "epic orchestral" --n 3` — 196 matches

```text
Found 196 match(es) for 'epic orchestral' — showing 3:

[1] Epic Orchestral Strings
    by TheoJT
    duration: 0:58
    license:  by 4.0
    id:       6de166bd-96bf-4c8a-9fcc-48fbaa518970
    source:   https://freesound.org/people/TheoJT/sounds/511196
    ...

[2] Epic Orchestral Battle/Film Score
    by Leonard.B.Blaesing
    duration: 3:02
    license:  by 4.0
    ...
```

### 4. `tunes download 49d78ec0-2191-449e-84db-2bad01a1d050 --out /tmp/tunes-test`

```text
Downloaded: /tmp/tunes-test/49d78ec0-2191-449e-84db-2bad01a1d050.mp3 (790,335 bytes)
Attribution saved to: /tmp/tunes-test/49d78ec0-2191-449e-84db-2bad01a1d050.mp3.attribution.txt

"Lofi chill melody" by nowherengl is marked with CC0 1.0. To view the terms, visit https://creativecommons.org/publicdomain/zero/1.0/.
Source: https://freesound.org/people/nowherengl/sounds/691948
License: cc0 1.0 — https://creativecommons.org/publicdomain/zero/1.0/
```

The downloaded file was verified as valid MPEG layer III, 128 kbps,
44.1 kHz. Full terminal outputs are in [`examples/`](examples/).

## Known quirks (honest notes)

- **Audio `--category` often returns 0 results.** The Openverse API rarely
  populates the `category` field on audio records (Freesound items come back
  with `category: null`), so filtering by `music` / `sound_effect` /
  `podcast` can exclude almost everything. Search without `--category`
  unless you really need the filter. (Verified 6 Dec 2026: `rain` → 240
  matches without a category, 0 with `--category sound_effect`.)
- **Anonymous rate limit is ~20 requests/minute.** On HTTP 429 the tool
  stops and tells you to wait a minute — it never hammers retries.
- **Audio is usually MP3 preview quality (128 kbps)** from Freesound /
  Jamendo — fine for demo videos, not for audiophile releases.
- Search is keyword-based; result quality varies — check the duration
  before using a track.

## License

MIT — see [LICENSE](LICENSE). The music/SFX you find through this tool keep
**their own** Creative Commons licenses; always follow the attribution file
the tool writes for you.
