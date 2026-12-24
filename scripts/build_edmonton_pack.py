import argparse
import json
import math
from pathlib import Path

STRAY_IDS = {"way/342690939", "way/1296771310", "way/1016420882"}
BBOX = (-113.72, 53.39, -113.30, 53.72)

SUPPLEMENTAL_GAP_FILL = [
    {"name": "Kingsway Mall", "category": "mall", "tier": 1, "lon": -113.5042, "lat": 53.5625, "caveat": "approximate building center"},
    {"name": "Stanley A. Milner Library (EPL)", "category": "library", "tier": 2, "lon": -113.4902, "lat": 53.5427, "caveat": "approximate building center"},
    {"name": "Southgate Transit Centre", "category": "transit", "tier": 2, "lon": -113.5164, "lat": 53.4856, "caveat": "approximate building center"},
]

def haversine_m(lon1, lat1, lon2, lat2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--dedupe-meters", type=float, default=35.0)
    a = p.parse_args()
    raw = json.loads(a.input.read_text(encoding="utf-8"))
    feats = []
    for f in raw.get("features", []):
        fid = str(f.get("id") or f.get("properties", {}).get("@id") or "")
        if fid in STRAY_IDS:
            continue
        g = f.get("geometry") or {}
        if g.get("type") != "Point":
            continue
        lon, lat = g["coordinates"][:2]
        if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
            continue
        props = f.get("properties") or {}
        name = props.get("name") or "Public washroom"
        feats.append({"type":"Feature","id":fid,"properties":{"stop_id":fid,"name":name,"tier":2 if "transit" in name.lower() else 3,"category":props.get("category","public"),"access":"public","opening_hours":props.get("opening_hours"),"caveat":None if props.get("opening_hours") else "hours unverified","labels":{"short":name,"voice":f"{name}."}},"geometry":{"type":"Point","coordinates":[lon,lat]}})
    for i, place in enumerate(SUPPLEMENTAL_GAP_FILL, 1):
        sid = f"added/{i}"
        feats.append({"type":"Feature","id":sid,"properties":{"stop_id":sid,"name":place["name"],"tier":place["tier"],"category":place["category"],"access":"public","opening_hours":None,"caveat":place["caveat"],"labels":{"short":place["name"],"voice":f"{place['name']}, approximate location."}},"geometry":{"type":"Point","coordinates":[place["lon"],place["lat"]]}})
    deduped = []
    for f in feats:
        lon, lat = f["geometry"]["coordinates"]
        if any(haversine_m(lon, lat, *x["geometry"]["coordinates"][:2]) <= a.dedupe_meters for x in deduped):
            continue
        deduped.append(f)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps({"type":"FeatureCollection","features":deduped}, indent=2), encoding="utf-8")
    print(f"Wrote {len(deduped)} features")

if __name__ == "__main__":
    main()
