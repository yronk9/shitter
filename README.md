<p align="center">
  <img src="assets/logo.png" alt="shitter logo" width="196">
</p>

<h1 align="center">Shitter</h1>

<p align="center">
  <em>Find a toilet on your route without fighting a map app.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/pack-edmonton%20v1-111111?style=flat-square" alt="Edmonton pack">
  <img src="https://img.shields.io/badge/timezone-America%2FEdmonton-111111?style=flat-square" alt="Timezone">
  <img src="https://img.shields.io/badge/handoff-coords--only-111111?style=flat-square" alt="Coords-only handoff">
  <img src="https://img.shields.io/badge/data-OSM%20%2B%20ODbL-111111?style=flat-square" alt="ODbL">
</p>

<p align="center">
  <strong>Local GeoJSON packs (<code>manifest.json</code> + <code>pins.geojson</code>) + simple distance/hours ranking.</strong><br>
  <strong>No LLM in the loop &middot; Home address stays out of packs/logs &middot; Temporary closed-door cooldowns</strong><br>
  <sub>Made for quick CarPlay/Siri detours, starting with Edmonton.</sub>
</p>

---

When you ask for a stop mid-drive, `shitter` screens out bad pins—like the middle of a mall or a locked bar—by checking public access and local hours first, then sends clean coordinates to Apple or Google Maps.

## What's in the box

- **Edmonton pack** (`data/packs/edmonton/manifest.json` + `pins.geojson`) with `America/Edmonton` hours and bounding-box checks.
- **No AI/LLM calls** on lookups (`mcp/server.py` checks hours and straight-line/detour estimates directly).
- **No home address** in `pins.geojson` or call logs (`logs/detour_calls.jsonl`).

Keep lookups predictable, show caveats (`coord_type`, `opening_hours`, access limits) up front, and leave the base GeoJSON alone when a door is locked today.

## Before / after

- **Map apps alone:** Generic search results, vague building pins, closed spots at night, and extra back-and-forth.
- **With `shitter`:** Grouped stops (`Tier 1` chains, `Tier 2` malls/libraries/rec centres, `Tier 3` parks/transit), local hour checks, and direct Maps links.

## Layout

```text
shitter/
├── data/
│   └── packs/
│       └── edmonton/
│           ├── manifest.json
│           └── pins.geojson
├── mcp/
│   └── server.py
├── scripts/
│   └── build_edmonton_pack.py
├── logs/
├── raw/
└── TICKETS.md

```

## Quickstart

Build or clean a pack:

```bash
python3 scripts/build_edmonton_pack.py \
  --input raw/edmonton.geojson \
  --output data/packs/edmonton/pins.geojson \
  --dedupe-meters 35.0

```

Run a detour check:

```bash
python3 mcp/server.py \
  --pack data/packs/edmonton \
  --lat 53.5444 \
  --lon -113.4909 \
  --dest-lat 53.5183 \
  --dest-lon -113.4947

```

## Commands & Shortcuts

| Piece | What it does |
| --- | --- |
| `scripts/build_edmonton_pack.py` | Drops out-of-bounds/stray IDs, adds gap-fill spots, and deduplicates nearby pins. |
| `mcp/server.py` | Filters public, non-closed stops using pack hours, estimates detour via haversine, prints Maps URLs, and appends JSONL logs. |
| Shortcut 1 (planned) | Grabs GPS, hits the MCP/HTTPS wrapper, reads the top pick, and opens Maps. |
| Shortcut 2 (planned) | *"Closed, next one"* button that logs a temporary cooldown instead of mutating the pack. |

## Roadmap

See `TICKETS.md` (`TICKET-01` to `TICKET-06`):

1. **Edmonton** — Starter pack, indoor-friendly gaps, big-box anchors.
2. **Vancouver** — City washroom data + retail deduplication.
3. **Toronto** — Busy corridors and better ETA routing.
4. **Montreal** — Bilingual names and access notes.

## FAQ

**Why static files instead of live scraping?**
Fast, offline-friendly, easy to diff, and you know where each pin came from.

**Where is my home address stored?**
Keep it in local config/env—never in `pins.geojson` or `logs/detour_calls.jsonl`.

**What if a door is locked?**
Skip that `stop_id` for a bit in a cooldown file and grab the next one.

## License

OSM data © OpenStreetMap contributors (ODbL).

```

```
