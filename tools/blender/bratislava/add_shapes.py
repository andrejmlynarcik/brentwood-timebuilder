"""Adds missing entries to shapes.json from the Overture extract, leaving every existing entry
untouched (never rebuild shapes.json from scratch: lake.py and schools.py pick parts by number).
Usage: python tools/blender/bratislava/add_shapes.py <overture folder> [--castle] [plot ids...]
The castle/parliament batch (-castle) takes the plot list from nearby_lists.CASTLE.
"""
import glob
import json
import os
import sys

import pyarrow.parquet as pq
from shapely import STRtree, wkb
from shapely.geometry import Point, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nearby_lists import CASTLE  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SHAPES_FILE = os.path.join(HERE, "shapes.json")
SHOPS = {
    "restaurant": "food", "casual_eatery": "food", "fast_food_restaurant": "food", "bar": "bar", "lounge": "bar",
    "brewery": "bar", "pub": "bar", "winery": "bar", "cafe": "cafe", "coffee_shop": "cafe", "bakery": "cafe",
    "dessert_shop": "cafe", "hotel": "hotel", "smoothie_juice_bar": "cafe", "food_and_beverage_store": "shop",
    "fashion_and_apparel_store": "shop", "shopping": "shop", "books_music_and_video_store": "shop",
    "flowers_and_gifts_store": "shop", "pharmacy_and_drug_store": "chemist", "personal_care_and_beauty_store": "shop",
    "specialty_store": "shop", "second_hand_store": "shop", "electronics_store": "shop",
    "hardware_home_and_garden_store": "shop", "sporting_goods_store": "shop", "toys_and_games_store": "shop",
    "department_store": "shop", "convenience_store": "shop", "discount_store": "shop",
    "bank_or_credit_union": "bank", "art_gallery": "shop", "arts_crafts_and_hobby_store": "shop",
    "musical_instrument_and_pro_audio_store": "shop", "dance_club": "bar", "personal_or_beauty_service": "shop",
}


def main():
    args = sys.argv[1:]
    src = args[0]
    wanted = bool(args[1:] and args[1] == "--castle")
    ids = [int(x) for x in args[2:]] if wanted else [int(x) for x in args[1:]]
    if wanted:
        ids = list(CASTLE)
    plots = {}
    for f in glob.glob(os.path.join(REPO, "public", "data", "bratislava", "tiles", "*_*.json")):
        for p in json.load(open(f, encoding="utf8"))["plots"]:
            if p["k"] != "park":
                plots[p["id"]] = p
    shapes = json.load(open(SHAPES_FILE, encoding="utf8"))
    todo = [i for i in ids if str(i) not in shapes]
    print(len(todo), "new shapes of", len(ids), "wanted")
    if not todo:
        return
    rows = pq.read_table(os.path.join(src, "building.parquet")).to_pylist()
    geoms = [wkb.loads(b["geometry"]) for b in rows]
    tree = STRtree(geoms)
    parts = pq.read_table(os.path.join(src, "building_part.parquet")).to_pylist()
    pgeoms = [wkb.loads(b["geometry"]) for b in parts]
    ptree = STRtree(pgeoms)
    places = pq.read_table(os.path.join(src, "place.parquet")).to_pylist()
    place_geoms = [wkb.loads(p["geometry"]) for p in places]

    def round_(g):
        return [[[round(x, 7), round(y, 7)] for x, y, *_ in r.coords] for r in (g.exterior, *g.interiors)]

    def big(g):
        return max(getattr(g, "geoms", [g]), key=lambda q: q.area)

    def shape(p):
        mine = Polygon(p["g"]).buffer(0)
        hits = tree.query(mine)
        if len(hits) == 0:
            return {"c": p["c"], "h": p["h"], "k": p["k"], "g": [p["g"]]}
        i = max(hits, key=lambda j: geoms[j].intersection(mine).area / geoms[j].union(mine).area)
        if geoms[i].intersection(mine).area < 0.3 * mine.area:
            return {"c": p["c"], "h": p["h"], "k": p["k"], "g": [p["g"]]}
        out = {"c": p["c"], "h": p["h"], "k": p["k"], "y": p.get("y"), "g": round_(big(geoms[i]))}
        if p.get("n"):
            out["n"] = p["n"]
        if rows[i]["num_floors"]:
            out["floors"] = rows[i]["num_floors"]
        for key in ("facade_color", "roof_color", "roof_shape"):
            if rows[i][key]:
                out[key] = rows[i][key]
        inside = []
        for j in ptree.query(geoms[i], predicate="intersects"):
            g = pgeoms[j]
            if g.intersection(geoms[i]).area < 0.5 * g.area:
                continue
            b = parts[j]
            inside.append({
                "g": round_(big(g)),
                **{k: v for k, v in (("h", b["height"]), ("from", b["min_height"]), ("floors", b["num_floors"]),
                                     ("floor", b["min_floor"]), ("roof", b["roof_shape"]), ("rise", b["roof_height"]))
                   if v is not None},
            })
        if inside:
            out["parts"] = inside
        return out

    added = 0
    new_ids = []
    for i in todo:
        if i not in plots:
            print("MISSING PLOT", i)
            continue
        s = shape(plots[i])
        shapes[str(i)] = s
        new_ids.append(str(i))
        added += 1
    # Shops: the same rule as shapes.py, only for the new entries.
    outlines = [Polygon(shapes[i]["g"][0], shapes[i]["g"][1:]).buffer(0) for i in new_ids]
    if outlines:
        near = STRtree(outlines)
        seen = set()
        for p in sorted(places, key=lambda p: -(p["confidence"] or 0)):
            kind = SHOPS.get(p["basic_category"])
            name = " ".join(((p["names"] or {}).get("primary") or "").split())
            if not kind or (p["confidence"] or 0) < 0.55 or p["operating_status"] in (
                "permanently_closed", "temporarily_closed"
            ):
                continue
            for tail in (" Bratislava", " - Bratislava", ", Bratislava", " s.r.o.", " | Bratislava"):
                name = name.removesuffix(tail).strip(" -|,")
            name = name.split(" | ")[0].split(" – ")[0].split(" - ")[0].strip()
            if not 2 <= len(name) <= 26:
                continue
            c = wkb.loads(p["geometry"])
            for j in near.query(c.buffer(0.00008), predicate="intersects"):
                if outlines[j].distance(c) > 0.00008:
                    continue
                key = (name.lower(), j)
                if key in seen:
                    continue
                seen.add(key)
                shapes[new_ids[j]].setdefault("shops", []).append([name, kind, round(c.x, 6), round(c.y, 6)])
    json.dump(shapes, open(SHAPES_FILE, "w", encoding="utf8"), separators=(",", ":"), ensure_ascii=False)
    print("added", added, "buildings; shapes total", len(shapes))


if __name__ == "__main__":
    main()
