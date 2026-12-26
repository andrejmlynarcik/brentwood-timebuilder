"""Lists places that may be car dealerships, each with the buildings nearest to it, to pick from by
hand for src/game/dealers.ts. Those already in that file are left out.
Usage: pip install pyarrow shapely && python3 tools/osm/dealers.py <folder>
The folder is the one overture_download.py filled.

Each line: postcode | name | certainty | address | website | sources | position | plots as id:kind:m²@metres=name
A garage at a plot is marked with [garage]: a workshop that also sells a few cars stays a garage.
A place whose only source is BrightQuery is a company registration, often at somebody's home.
"""
import glob, json, re, sys
import pyarrow.parquet as pq
from shapely import STRtree, wkb
from shapely.geometry import Point, Polygon

W, S, KX, KY = 0.2016, 51.5775, 69200, 110540  # as in tiles.py
NEAR_M = 45  # a forecourt can keep the pin well away from the building
SELLS = {"vehicle_dealer", "auto_dealer", "used_auto_dealer", "motorsport_vehicle_dealer"}
SOUNDS_LIKE = re.compile(
    r"car (sales|centre|supermarket)|cars\b|motor (company|group|co\b)|dealer|vauxhall|\bford\b|\bbmw\b|mini\b|"
    r"mercedes|audi\b|volkswagen|toyota|lexus|nissan|renault|dacia|peugeot|citro|hyundai|\bkia\b|\bseat\b|cupra|"
    r"skoda|škoda|volvo|mazda|honda|suzuki|land rover|jaguar|porsche|ferrari|bentley|tesla|\bbyd\b|\bmg\b|"
    r"omoda|jaecoo|cazoo|cargiant|carshop|evans halshaw|lookers|stellantis",
    re.I,
)
NOT_A_DEALER = re.compile(
    r"\btaxi|cabs?\b|mini ?cabs?|hire|rental|wash|valet|repair|mobile|parts|scrap|recycl|driving|insurance|locksmith|"
    r"parking|car park|airport|chauffeur|wedding|breakers|salvage|cards",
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


def ids(path):
    try:
        return {int(i) for i in re.findall(r"^  (\d+): ", open(path).read(), re.M)}
    except FileNotFoundError:
        return set()


listed, garages = ids("src/game/dealers.ts"), ids("src/game/garages.ts")

lines = []
for p in pq.read_table(f"{sys.argv[1]}/place.parquet").to_pylist():
    kinds = (p["taxonomy"] or {}).get("hierarchy") or [""]
    name = ((p["names"] or {}).get("primary") or "").strip()
    if not (kinds[-1] in SELLS or SOUNDS_LIKE.search(name)) or NOT_A_DEALER.search(name):
        continue
    if p["operating_status"] == "permanently_closed":
        continue
    g = wkb.loads(p["geometry"])
    at = Point(metres(g.x, g.y))
    near = sorted((plots[i][2].distance(at), plots[i][0], i) for i in tree.query(at.buffer(NEAR_M), predicate="intersects"))
    if not near or any(plot in listed for _, plot, _ in near[:3]):
        continue
    where = (p["addresses"] or [{}])[0]
    sources = sorted({s["dataset"] for s in p["sources"]} - {"Overture"})
    beside = [
        f"{plot}:{plots[i][1]['k']}:{plots[i][1]['a']}@{d:.0f}={plots[i][1].get('n', '')}{'[garage]' if plot in garages else ''}"
        for d, plot, i in near[:4]
    ]
    postcode = where.get("postcode") or ""
    site = re.sub(r"^https?://(www\.)?|/$", "", (p["websites"] or [""])[0])[:50]
    lines.append(" | ".join([postcode, name, f"{p['confidence']:.2f}", where.get("freeform") or "", site, ",".join(sources), f"{g.y:.5f},{g.x:.5f}", " ".join(beside)]))
for line in sorted(lines):
    print(line.replace("\n", " "))
print(len(lines), "places to look at", file=sys.stderr)
