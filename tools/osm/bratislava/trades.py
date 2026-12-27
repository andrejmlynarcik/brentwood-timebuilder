"""Lists the pubs, garages, car dealers and petrol stations of the Bratislava map with the plot each one
is in, from the Overture places. Usage: python tools/osm/bratislava/trades.py <overture folder>
Prints candidates; the ones kept, after a look at each, are in src/game/bratislava/places.ts.
"""
import collections
import glob
import json
import sys

import pyarrow.parquet as pq
from shapely import STRtree, wkb
from shapely.geometry import Polygon

plots = [p for f in glob.glob("public/data/bratislava/tiles/*_*.json") for p in json.load(open(f))["plots"] if p["k"] != "park" and p["a"] > 25]
shapes = [Polygon(p["g"]).buffer(0) for p in plots]
tree = STRtree(shapes)
KINDS = {
    "pub": {"pub", "bar", "lounge", "brewery", "beer_garden", "irish_pub", "sports_bar"},
    "garage": {"automotive_service", "automotive_repair", "auto_repair", "tire_shop", "auto_body_shop", "automotive_service_and_repair", "car_wash"},
    "dealer": {"auto_dealer", "vehicle_dealer", "car_dealer", "motorcycle_dealer", "used_car_dealer"},
    "fuel": {"gas_station", "truck_gas_station", "fueling_station"},
}
rows = []
for p in pq.read_table(f"{sys.argv[1]}/place.parquet").to_pylist():
    kind = next((k for k, v in KINDS.items() if p["basic_category"] in v), None)
    name = (p["names"] or {}).get("primary")
    if not kind or not name or p["operating_status"] in ("permanently_closed", "temporarily_closed"):
        continue
    c = wkb.loads(p["geometry"])
    i = tree.nearest(c)
    d = shapes[i].distance(c) * 90000
    leaf = ((p["taxonomy"] or {}).get("primary")) or p["basic_category"]
    q = plots[i]
    rows.append([kind, q["id"], round(d), round(p["confidence"], 2), name, leaf, q["h"], q["a"], q.get("n", ""), round(c.x, 5), round(c.y, 5)])
rows.sort(key=lambda r: (r[0], r[1], -r[3]))
json.dump(rows, open(sys.argv[2], "w"), ensure_ascii=False)
print(collections.Counter(r[0] for r in rows))
