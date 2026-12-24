# User Stories & Action Items

## User Stories

### Epic 1: Data Foundation, Retail Anchors & Access Policy
* **Story 1.1 — Base Catalog & Gap-Fill Anchors:** As a driver, I want the 168 cleaned Edmonton pins combined with missing Tier 1 retail chains so reliable stops actually appear in results (starting from 132 OSM + 36 `supplemental_gap_fill` with non-Edmonton strays removed, tagging `source: "supplemental_gap_fill"`, `coord_type`, and `confidence`).
* **Story 1.2 — Reliability Tiers & Access Metadata:** As a driver, I want every pin tagged with reliability and access rules so I'm not sent to locked doors, bouncers, or key-code counters (Tier 1 retail/public anchors, Tier 2 malls/libraries/rec centres/24h casinos, Tier 3 park/transit fallbacks, and bars/restricted pins excluded from Tiers 1–3).
* **Story 1.3 — Private Home Config & Proximity Override:** As a driver close to home, I want my home coordinates kept out of `pins.geojson` and logs while still surfacing when within a proximity threshold or via a dedicated trigger.

### Epic 2: Detour Engine, Cooldowns & Handoff
* **Story 2.1 — Local-Time Hours & Detour Ranking:** As a driver, I want `find_detour_stops` to evaluate opening hours in `America/Edmonton` and rank open/viable stops by detour impact rather than raw distance.
* **Story 2.2 — Closure Cooldown & Map Handoff:** As a driver, I want a short voice summary, Apple/Google Maps coordinate handoff, and a "closed, next one" TTL cooldown loop so a locked door doesn't immediately repeat.

## Solo Action Items (`Todo` / `Doing` / `Done`)

* [ ] **TICKET-01 — Lock repo & DLC pack layout:** Move raw OSM dumps into `raw/` (gitignored), keep `manifest.json` + `pins.geojson` under `data/packs/edmonton/`, and commit the scaffold.
* [ ] **TICKET-02 — Normalize, dedupe & tag access:** Run `scripts/build_edmonton_pack.py` to enforce the Edmonton bbox, drop stray IDs, dedupe stacked building centers, and flag `customers_only` / restricted pins.
* [ ] **TICKET-03 — Fill Tier 1 anchors & QGIS sanity check:** Add missing Edmonton retail anchors (e.g., Staples, Real Canadian Superstore, Canadian Tire), nudge approximate `building_center` pins onto drivable entrances if needed, and save a reference screenshot.
* [ ] **TICKET-04 — Wire `find_detour_stops` MCP tool:** Load `data/packs/edmonton/pins.geojson` at startup, accept `current_lat`/`current_lon` (plus optional destination, category, and max detour), and evaluate `open`, `closing_soon`, `closed`, and `unverified` in `America/Edmonton`.
* [ ] **TICKET-05 — Routing, handoff links & JSONL telemetry:** Return Apple/Google Maps links, add the TTL closure cooldown store, and append call telemetry to `logs/detour_calls.jsonl` (without logging home coords/PII).
* [ ] **TICKET-06 — Benchmark & clone DLC pattern:** Validate on 5–10 Edmonton test routes (v1 vs. traffic-aware routing), then clone the pack layout for City #2 without changing core engine code.
