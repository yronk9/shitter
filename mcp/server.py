import argparse
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def hours_status(opening_hours, tz_name):
    if not opening_hours or "-" not in opening_hours or ":" not in opening_hours:
        return "unverified"
    try:
        span = opening_hours.split()[-1]
        s, e = span.split("-")
        now = datetime.now(ZoneInfo(tz_name))
        cur = now.hour * 60 + now.minute
        sh, sm = map(int, s.split(":"))
        eh, em = map(int, e.split(":"))
        smn, emn = sh * 60 + sm, eh * 60 + em
        if smn <= cur <= emn:
            return "closing_soon" if (emn - cur) <= 30 else "open"
        return "closed"
    except Exception:
        return "unverified"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pack", required=True, type=Path)
    p.add_argument("--lat", required=True, type=float)
    p.add_argument("--lon", required=True, type=float)
    p.add_argument("--dest-lat", type=float)
    p.add_argument("--dest-lon", type=float)
    p.add_argument("--max-detour", type=float, default=15.0)
    a = p.parse_args()
    t0 = time.perf_counter()
    manifest = json.loads((a.pack / "manifest.json").read_text(encoding="utf-8"))
    tz = manifest.get("timezone", "America/Edmonton")
    feats = json.loads((a.pack / "pins.geojson").read_text(encoding="utf-8")).get("features", [])
    base = ((haversine_km(a.lat, a.lon, a.dest_lat, a.dest_lon) / 42.0) * 60.0) if (a.dest_lat is not None and a.dest_lon is not None) else 0.0
    rows = []
    for f in feats:
        pr = f.get("properties") or {}
        if pr.get("access") != "public":
            continue
        st = hours_status(pr.get("opening_hours"), tz)
        if st == "closed":
            continue
        lon, lat = f["geometry"]["coordinates"][:2]
        l1 = (haversine_km(a.lat, a.lon, lat, lon) / 42.0) * 60.0
        if a.dest_lat is not None and a.dest_lon is not None:
            l2 = (haversine_km(lat, lon, a.dest_lat, a.dest_lon) / 42.0) * 60.0
            det = max(0.0, (l1 + l2) - base)
        else:
            det = l1 * 2.0
        if det <= a.max_detour:
            rows.append({"stop_id":pr.get("stop_id"),"name":pr.get("name"),"tier":pr.get("tier",3),"hours_status":st,"added_detour_minutes":round(det,1),"google_maps_url":f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}","apple_maps_url":f"https://maps.apple.com/?daddr={lat},{lon}"})
    rows.sort(key=lambda x: (x["added_detour_minutes"], x["tier"]))
    out = {"pack_id": manifest.get("pack_id"), "as_of_iso": datetime.now(timezone.utc).isoformat(), "stops": rows[:3]}
    Path("logs").mkdir(exist_ok=True)
    with Path("logs/detour_calls.jsonl").open("a", encoding="utf-8") as lf:
        lf.write(json.dumps({"ts": out["as_of_iso"], "selected": rows[0]["stop_id"] if rows else None, "latency_ms": round((time.perf_counter()-t0)*1000,2)}) + "\n")
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
