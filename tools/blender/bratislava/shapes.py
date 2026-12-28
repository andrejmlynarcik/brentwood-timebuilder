"""Takes the outlines of the buildings to model, with their courtyards and the heights of their parts,
from the Overture layers into shapes.json.
Usage: python tools/blender/bratislava/shapes.py <folder of overture_download.py>
"""
import glob
import json
import re
import sys

import pyarrow.parquet as pq
from shapely import STRtree, wkb
from shapely.geometry import Point, Polygon, box

src = sys.argv[1]
from landmarks_list import BOATS, CENTRES, CORE, LAKE, LANDMARKS, SCHOOLS  # noqa: E402

plots = {}
for f in glob.glob("public/data/bratislava/tiles/*_*.json"):
    for p in json.load(open(f))["plots"]:
        if p["k"] != "park":
            plots[p["id"]] = p
rows = pq.read_table(f"{src}/building.parquet").to_pylist()
shapes = [wkb.loads(b["geometry"]) for b in rows]
tree = STRtree(shapes)
parts = pq.read_table(f"{src}/building_part.parquet").to_pylist()
part_shapes = [wkb.loads(b["geometry"]) for b in parts]
part_tree = STRtree(part_shapes)
old_town = next(
    wkb.loads(d["geometry"]) for d in pq.read_table(f"{src}/division_area.parquet").to_pylist()
    if (d["names"] or {}).get("primary") == "Vnútorné mesto"
)
round_ = lambda g: [[[round(x, 7), round(y, 7)] for x, y, *_ in r.coords] for r in (g.exterior, *g.interiors)]
big = lambda g: max(getattr(g, "geoms", [g]), key=lambda p: p.area)


def shape(p):
    mine = Polygon(p["g"]).buffer(0)
    if p["id"] > 1015782:  # from extra_plots.json, so not in Overture
        return {"c": p["c"], "h": p["h"], "k": p["k"], "g": [p["g"]], "n": p["n"]}
    i = max(tree.query(mine), key=lambda i: shapes[i].intersection(mine).area / shapes[i].union(mine).area)
    if shapes[i].intersection(mine).area < 0.3 * mine.area:  # not in this layer: the game's own outline
        return {"c": p["c"], "h": p["h"], "k": p["k"], "g": [p["g"]]}
    out = {"c": p["c"], "h": p["h"], "k": p["k"], "y": p.get("y"), "g": round_(big(shapes[i]))}
    if p.get("n"):
        out["n"] = p["n"]
    if rows[i]["num_floors"]:
        out["floors"] = rows[i]["num_floors"]
    for key in ("facade_color", "roof_color", "roof_shape"):
        if rows[i][key]:
            out[key] = rows[i][key]
    inside = []
    for j in part_tree.query(shapes[i], predicate="intersects"):
        g = part_shapes[j]
        if g.intersection(shapes[i]).area < 0.5 * g.area:
            continue
        b = parts[j]
        inside.append({
            "g": round_(big(g)),
            **{k: v for k, v in (("h", b["height"]), ("from", b["min_height"]), ("floors", b["num_floors"]), ("floor", b["min_floor"]),
                                 ("roof", b["roof_shape"]), ("rise", b["roof_height"])) if v is not None},
        })
    if inside:
        out["parts"] = inside
    return out


def table(name):
    """A table of plots and names from src/game/bratislava/places.ts."""
    text = open("src/game/bratislava/places.ts").read().split(f"export const {name}:")[1].split("};")[0]
    return {int(i): n for i, n in re.findall(r'(\d+): "([^"]*)"', text)}


out = {str(i): shape(plots[i]) for i in LANDMARKS.values()}
inner = old_town.buffer(0.00012)
taken = set(LANDMARKS.values())
for i, p in plots.items():
    c = Point(p["c"])
    if i in taken or p["a"] < 45 or p["k"] == "small":
        continue
    if inner.contains(c) or any(box(*b).contains(c) for b in CORE):
        out[str(i)] = shape(p)
pubs = {**table("BRATISLAVA_PUBS"), **table("BLOCK_PUBS")}
trades = {"garage": table("BRATISLAVA_GARAGES"), "dealer": table("BRATISLAVA_DEALERS"), "fuel": table("BRATISLAVA_FUEL")}
for i in pubs:
    out.setdefault(str(i), shape(plots[i]))
for i in (*CENTRES.values(), *BOATS, *LAKE.values(), *SCHOOLS):
    out[str(i)] = shape(plots[i])
for trade, found in trades.items():
    for i, name in found.items():
        out[str(i)] = {**shape(plots[i]), "trade": trade, "n": name}

# The shops, bars and cafés at street level, for the names over their windows.
SHOPS = {
    "restaurant": "food", "casual_eatery": "food", "fast_food_restaurant": "food", "bar": "bar", "lounge": "bar", "brewery": "bar",
    "pub": "bar", "winery": "bar", "cafe": "cafe", "coffee_shop": "cafe", "bakery": "cafe", "dessert_shop": "cafe", "hotel": "hotel",
    "smoothie_juice_bar": "cafe", "food_and_beverage_store": "shop", "fashion_and_apparel_store": "shop", "shopping": "shop",
    "books_music_and_video_store": "shop", "flowers_and_gifts_store": "shop", "pharmacy_and_drug_store": "chemist",
    "personal_care_and_beauty_store": "shop", "specialty_store": "shop", "second_hand_store": "shop", "electronics_store": "shop",
    "hardware_home_and_garden_store": "shop", "sporting_goods_store": "shop", "toys_and_games_store": "shop", "department_store": "shop",
    "convenience_store": "shop", "discount_store": "shop", "bank_or_credit_union": "bank", "art_gallery": "shop", "arts_crafts_and_hobby_store": "shop",
    "musical_instrument_and_pro_audio_store": "shop", "dance_club": "bar", "personal_or_beauty_service": "shop",
}
ids = list(out)
outlines = [Polygon(out[i]["g"][0], out[i]["g"][1:]).buffer(0) for i in ids]
near = STRtree(outlines)
seen = set()
rows = pq.read_table(f"{src}/place.parquet").to_pylist()
for p in sorted(rows, key=lambda p: -p["confidence"]):
    kind = SHOPS.get(p["basic_category"])
    name = " ".join(((p["names"] or {}).get("primary") or "").split())
    if not kind or p["confidence"] < 0.55 or p["operating_status"] in ("permanently_closed", "temporarily_closed"):
        continue
    for tail in (" Bratislava", " - Bratislava", ", Bratislava", " s.r.o.", " | Bratislava"):
        name = name.removesuffix(tail).strip(" -|,")
    name = name.split(" | ")[0].split(" – ")[0].split(" - ")[0].strip()
    if not 2 <= len(name) <= 26:
        continue
    c = wkb.loads(p["geometry"])
    i = near.nearest(c)
    if outlines[i].distance(c) > 0.00008 or (name.lower(), i) in seen:
        continue
    seen.add((name.lower(), i))
    out[ids[i]].setdefault("shops", []).append([name, kind, round(c.x, 6), round(c.y, 6)])
for i, name in pubs.items():
    shops = [q for q in out[str(i)].get("shops", []) if name.lower()[:8] not in q[0].lower()]
    at = next((q[2:] for q in out[str(i)].get("shops", []) if q not in shops), out[str(i)]["c"])
    out[str(i)]["shops"] = [[name, "pub", *at], *shops]
print(sum(len(b.get("shops", [])) for b in out.values()), "shops")
json.dump(out, open("tools/blender/bratislava/shapes.json", "w"), separators=(",", ":"), ensure_ascii=False)
print(len(out), "buildings")
