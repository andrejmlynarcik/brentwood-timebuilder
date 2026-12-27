"""Finds the open-air car parks in the Overture layers of overture_download.py and writes their
outlines to carparks.json, beside the tiles.
Usage: pip install pyarrow shapely && python3 tools/osm/carparks.py <folder>
Then:  bun tools/osm/carparks.ts   (marks out the bays, in the same file)
"""
import collections, json, sys
import pyarrow.parquet as pq
import shapely
from shapely import wkb
from cities import DX, DY, KX, KY, S, W, city

# Car parks with a roof over them, or one storey on another.
INDOORS = {"multi-storey", "underground", "rooftop", "garage_boxes", "carports", "sheds"}
LEAST_M2 = 20

tile_ids = {t["id"] for t in json.load(open(f"{city.data}/tiles/index.json"))["tiles"]}
out = collections.defaultdict(lambda: {"areas": [], "rows": []})
seen = set()
for row in pq.read_table(f"{sys.argv[1]}/infrastructure.parquet").to_pylist():
    if row["class"] != "parking":
        continue
    tags = dict(row["source_tags"] or [])
    if tags.get("parking") in INDOORS or tags.get("covered") == "yes" or (row["level"] or 0) < 0:
        continue
    shape = shapely.transform(wkb.loads(row["geometry"]), lambda a: (a - [W, S]) * [KX, KY])
    for g in getattr(shape, "geoms", [shape]):
        if g.geom_type != "Polygon" or g.area < LEAST_M2:
            continue
        c = g.representative_point()
        tile = f"{int(c.x // (DX * KX))}_{int(c.y // (DY * KY))}"
        if tile not in tile_ids:
            continue
        ring = shapely.Polygon(g.exterior).simplify(0.3).exterior.coords[:-1]
        # Millionths of a degree from the tile's corner, as in lamps.json.
        col, r = map(int, tile.split("_"))
        flat = [n for x, y in ring for n in (round((x / KX - col * DX) * 1e6), round((y / KY - r * DY) * 1e6))]
        if tuple(flat) not in seen:
            seen.add(tuple(flat))
            out[tile]["areas"].append(flat)

json.dump(dict(sorted(out.items())), open(f"{city.data}/carparks.json", "w"), separators=(",", ":"))
print(sum(len(t["areas"]) for t in out.values()), "car parks on", len(out), "tiles")
