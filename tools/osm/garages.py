"""Lists places that may be car repair garages, each with the buildings nearest to it, to pick from
by hand for src/game/garages.ts. Those already in that file are left out.
Usage: pip install pyarrow shapely && python3 tools/osm/garages.py <folder>
The folder is the one overture_download.py filled.

Each line: name | certainty | address | postcode | sources | plots as id:kind:m²@metres=name
A place whose only source is BrightQuery is a company registration, often at somebody's home.
"""
import glob, json, re, sys
import pyarrow.parquet as pq
from shapely import STRtree, wkb
from shapely.geometry import Point, Polygon

W, S, KX, KY = 0.2016, 51.5775, 69200, 110540  # as in tiles.py
NEAR_M = 35
REPAIRS = {
    "automotive_repair", "automotive_service", "tire_shop", "tire_dealer_and_repair", "auto_body_shop",
    "auto_electrical_repair", "engine_repair_service", "brake_service_and_repair", "transmission_repair",
    "emissions_inspection", "car_inspection", "hybrid_car_repair", "auto_restoration_service",
}
SOUNDS_LIKE = re.compile(
    r"garage|motors?\b|\bmot\b|tyre|autos?\b|auto ?centre|body ?shop|exhaust|kwik ?fit|service cent", re.I
)
NOT_A_GARAGE = re.compile(
    r"mobile (tyre|tire|mech|auto|car)|garage door|insurance|driving|locksmith|parking|wash|valet|salvage|"
    r"scrap|bus garage|cycle|breakers|recruit",
    re.I,
)


def metres(lon, lat):
    return (lon - W) * KX, (lat - S) * KY


plots = []
for f in ["public/data/brentwood.json", *glob.glob("public/data/tiles/*_*.json")]:
    for i, p in enumerate(json.load(open(f))["plots"]):
        if p["k"] != "park":
            plots.append((p.get("id", i), p, Polygon([metres(*c) for c in p["g"]]).buffer(0)))
tree = STRtree([g for *_, g in plots])
listed = {int(i) for i in re.findall(r"^  (\d+): ", open("src/game/garages.ts").read(), re.M)}

lines = []
for p in pq.read_table(f"{sys.argv[1]}/place.parquet").to_pylist():
    kinds = (p["taxonomy"] or {}).get("hierarchy") or [""]
    name = ((p["names"] or {}).get("primary") or "").strip()
    if not (kinds[-1] in REPAIRS or SOUNDS_LIKE.search(name)) or NOT_A_GARAGE.search(name):
        continue
    if p["operating_status"] == "permanently_closed":
        continue
    g = wkb.loads(p["geometry"])
    at = Point(metres(g.x, g.y))
    near = sorted((plots[i][2].distance(at), plots[i][0], i) for i in tree.query(at.buffer(NEAR_M), predicate="intersects"))
    if not near or any(plot in listed for _, plot, _ in near):
        continue
    where = (p["addresses"] or [{}])[0]
    sources = sorted({s["dataset"] for s in p["sources"]} - {"Overture"})
    beside = [f"{plots[i][0]}:{plots[i][1]['k']}:{plots[i][1]['a']}@{d:.0f}={plots[i][1].get('n', '')}" for d, _, i in near[:3]]
    postcode = where.get("postcode") or ""
    lines.append((postcode, " | ".join([name, f"{p['confidence']:.2f}", where.get("freeform") or "", postcode, ",".join(sources), " ".join(beside)])))
for _, line in sorted(lines):
    print(line.replace("\n", " "))
print(len(lines), "places to look at", file=sys.stderr)
