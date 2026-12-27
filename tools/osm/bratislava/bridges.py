"""Takes the bridges over the Danube from the Overture layers into src/game/bratislava/bridges.json:
the middle line of each bridge, the roads, slip roads and rails that it carries, and where its piers
stand, in metres along the middle line. How high they are is in src/game/bridges.ts.
Usage: python3 tools/osm/bratislava/bridges.py <folder of overture_download.py>
"""
import json
import sys

import pyarrow.parquet as pq
import shapely
from shapely import wkb
from shapely.geometry import LineString, Point
from shapely.ops import substring

src = sys.argv[1]
W, S, KX, KY = 17.0474, 48.078, 74280, 110540  # as in tools/osm/cities.py
metres = lambda g: shapely.transform(g, lambda a: (a - [W, S]) * [KX, KY])
lonlat = lambda line: [[round(x / KX + W, 6), round(y / KY + S, 6)] for x, y in line.coords]
rows = lambda name: pq.read_table(f"{src}/{name}.parquet").to_pylist()

# The middle of the deck, drawn between the carriageways from south to north. The numbers after it are
# where the deck leaves the ground and where it is back on it.
BRIDGES = {
    "lanfranconi": ("Most Lanfranconi", [
        (2004, 6079), (2002, 6319), (2007, 6457), (2018.5, 6590), (2027, 6691), (2032, 6783), (2092, 7262), (2105, 7382), (2117, 7499), (2125, 7588),
    ], 712, 1300),
    "snp": ("Most SNP", [
        (4252, 5950), (4256, 6100), (4258, 6213), (4255, 6328), (4249, 6500), (4249, 6519), (4239, 6810), (4238, 6856), (4235, 6950), (4231, 7040),
    ], 300, 1045),
    "stary": ("Starý most", [
        (5169.5, 6101), (5170, 6182), (5167.5, 6235), (5169, 6339), (5171, 6393), (5198, 6860), (5196.5, 6888), (5188, 6910), (5176, 6935),
    ], 312, 764),
    "apollo": ("Most Apollo", [
        (6058, 6078), (6044, 6108), (6018, 6156), (5991, 6220), (5980, 6283), (5974, 6334), (5973, 6346), (5974, 6391), (5980.5, 6451),
        (6006.5, 6663), (6015, 6734), (6022, 6770), (6036, 6817), (6050, 6864), (6072, 6922), (6098, 6982), (6116, 7037),
    ], 60, 830),
    "pristavny": ("Prístavný most", [
        (6492, 5925), (6545, 5955), (6588, 5984), (6635, 6021), (6672, 6050), (6700, 6081), (6728, 6110), (7142, 6572), (7292, 6737), (7345, 6797),
    ], 122, 1185),
}
SLIPS = {"snp": (900, 910)}  # slip roads that leave a raised deck between these two places
# Piers the map does not have are guesses, at even steps.
PIERS = {
    "lanfranconi": (780, 842, 929, 1016, 1187, 1240), "snp": (400, 450, 500, 857, 914, 970), "apollo": (150, 210, 270, 336, 402, 638, 700, 760),
    "pristavny": (240, 290, 392, 596, 660, 700, 770, 840, 910, 1000, 1080),
}

segments = [(s, metres(wkb.loads(s["geometry"]))) for s in rows("segment")]
supports = [metres(wkb.loads(i["geometry"])) for i in rows("infrastructure") if i["class"] == "bridge_support"]
tracks = [metres(LineString(t)) for t in json.load(open("tools/osm/bratislava/lines.json"))["tracks"]]
CARS = {"motorway", "primary", "secondary", "service"}


def stretch(g, axis, s0, s1):
    """The part of a line beside this stretch of the axis, or None if it isn't there."""
    inside = g.intersection(substring(axis, s0, s1).buffer(11, cap_style="flat"))
    parts = [p for p in getattr(inside, "geoms", [inside]) if p.geom_type == "LineString"]
    best = max(parts, key=lambda p: p.length, default=None)
    if best is None or best.length < 5:
        return None
    if axis.project(Point(best.coords[0])) > axis.project(Point(best.coords[-1])):
        best = best.reverse()
    return best


out = {}
for key, (name, points, s0, s1) in BRIDGES.items():
    axis = LineString(points)
    roads, slips, rails = [], [], []
    for s, g in segments:
        named = (s["names"] or {}).get("primary") == name
        if s["class"] in CARS and named:
            roads.append(stretch(g, axis, s0, s1))
        elif s["class"] in CARS and key in SLIPS:
            for line in (g, g.reverse()):
                p = Point(line.coords[0])
                if axis.distance(p) < 7 and SLIPS[key][0] <= axis.project(p) <= SLIPS[key][1]:
                    slips.append(line)
        elif s["subtype"] == "rail" and key == "pristavny" and s["class"] == "standard_gauge" and g.length > 5000:
            rails.append(stretch(g, axis, 200, 985))
    if key == "stary":
        rails = [stretch(g, axis, s0, s1) for g in tracks]
    keep = lambda lines: [lonlat(g.simplify(0.2)) for g in lines if g is not None]
    piers = sorted({round(axis.project(g.centroid)) for g in supports if g.distance(axis) < 9 and s0 < axis.project(g.centroid) < s1})
    out[key] = {
        "name": name, "axis": lonlat(axis), "span": [s0, s1],
        "roads": keep(roads), "slips": keep(slips), "rails": keep(rails), "piers": list(PIERS.get(key, piers)),
    }
    print(key, round(axis.length), "m,", *(f"{len(out[key][k])} {k}," for k in ("roads", "slips", "rails")), "piers", out[key]["piers"])
json.dump(out, open("src/game/bratislava/bridges.json", "w"), separators=(",", ":"), ensure_ascii=False)
