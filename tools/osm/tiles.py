"""Turns the Overture layers from overture_download.py into one file per map tile,
public/data/tiles/<col>_<row>.json. The grid is the one in src/game/city.ts.
Usage: pip install pyarrow shapely && python3 tools/osm/tiles.py <folder>
Then:  bun tools/osm/index.ts   (writes public/data/tiles/index.json)

brentwood.json is never changed: saved games use its plot ids and buses use its road indexes.
Tiles only hold what that file lacks. New plot ids start at 10000 and are kept when this runs
again, by matching each plot with the one that stood in the same place before.

Bratislava (CITY=bratislava) has no such file: its tiles hold everything, and its ids start at a
million. What else is different there is in slovak.py.
"""
import collections, glob, json, math, os, re, sys
import pyarrow.parquet as pq
import shapely
from shapely import STRtree, wkb
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union
import slovak
from cities import DX, DY, KX, KY, NAME, S, W, city

SLOVAK = NAME == "bratislava"
LONDON = NAME == "london"
COLS, ROWS = city.cols, city.rows
FIRST_ID = city.first_id
OUT = f"{city.data}/tiles"
# The perimeter: everything between these places, and this far around each of them.
PERIMETER = [
    (0.2202, 51.6049), (0.2310, 51.5936), (0.2872, 51.6401), (0.3019, 51.6202),
    (0.3255, 51.6295), (0.3558, 51.6303), (0.4168, 51.6245), (0.4304, 51.6150),
]
REACH_M = 1700
# And everything as far from the middle of Brentwood as the far side of Romford.
MIDDLE, RADIUS_M = (0.3020, 51.6202), 11300
# Inside this box brentwood.json already has every road, green space and pond.
COMPLETE = (W, S, W, S) if SLOVAK or LONDON else (0.2870, 51.6085, 0.3205, 51.6265)

src = sys.argv[1]
base = {"plots": [], "roads": [], "rail": [], "water": []}
street = {"stops": [], "signals": [], "lamps": []}
if not SLOVAK and not LONDON:
    base = json.load(open("public/data/brentwood.json"))
    street = json.load(open("public/data/brentwood-street.json"))


def layer(name):
    return pq.read_table(f"{src}/{name}.parquet").to_pylist()


def metres(g):
    return shapely.transform(g, lambda a: (a - [W, S]) * [KX, KY])


def lonlat(x, y):
    return [round(x / KX + W, 6), round(y / KY + S, 6)]


def geom(row):
    return metres(wkb.loads(row["geometry"]))


def name_of(row):
    return ((row["names"] or {}).get("primary") or "").strip()


def m_point(lon, lat):
    return Point((lon - W) * KX, (lat - S) * KY)


TW, TH = DX * KX, DY * KY
if SLOVAK:
    district = {name_of(d): geom(d) for d in layer("division_area") if name_of(d) in city.districts and d.get("subtype") == "localadmin"}
    assert len(district) == len(city.districts), f"not on the map: {set(city.districts) - set(district)}"
    hull = unary_union(list(district.values()))
elif LONDON:
    hull = None
else:
    hull = MultiPoint([m_point(*p) for p in PERIMETER]).convex_hull.buffer(REACH_M).union(m_point(*MIDDLE).buffer(RADIUS_M))
cells = {}
for col in COLS:
    for row in ROWS:
        cell = box(col * TW, row * TH, (col + 1) * TW, (row + 1) * TH)
        # Bratislava fills every cell of its grid, including the hills and neighbouring villages, so no gaps remain.
        if SLOVAK or LONDON or hull.intersects(cell.centroid) or (SLOVAK and (hull.intersection(cell).area > 0.3 * cell.area or (col, row) in city.also)):
            cells[(col, row)] = cell
tiles = {k: {"roads": [], "rail": [], "water": [], "plots": [], "street": collections.defaultdict(list)} for k in cells}
keys = list(cells)
cell_tree = STRtree([cells[k] for k in keys])


def tile_at(p):
    # Go through the rounded lon, lat so that this always agrees with tileIdAt in grid.ts.
    lon, lat = lonlat(p.x, p.y)
    k = ((round(lon * 1e6) - city.west) // city.step[0], (round(lat * 1e6) - city.south) // city.step[1])
    return k if k in cells else None


def cut(g):
    """The parts of a shape in each tile."""
    for i in cell_tree.query(g, predicate="intersects"):
        part = g.intersection(cells[keys[i]])
        for piece in getattr(part, "geoms", [part]):
            if not piece.is_empty:
                yield keys[i], piece


def ring(poly):
    return [lonlat(*p) for p in poly.exterior.coords]


def solid(poly, min_hole=400):
    """Splits a shape until no piece has a sizeable hole: plots are stored as a single ring."""
    holes = [Polygon(h) for h in poly.interiors]
    big = [h for h in holes if h.area > min_hole]
    if not big:
        yield Polygon(poly.exterior)
        return
    x = max(big, key=lambda h: h.area).centroid.x
    x0, y0, x1, y1 = poly.bounds
    for half in (box(x0 - 1, y0 - 1, x, y1 + 1), box(x, y0 - 1, x1 + 1, y1 + 1)):
        part = poly.intersection(half)
        for piece in getattr(part, "geoms", [part]):
            if piece.geom_type == "Polygon" and piece.area > 1:
                yield from solid(piece, min_hole)


def polygons(g):
    g = g if g.is_valid else g.buffer(0)
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]


complete = Polygon() if SLOVAK or LONDON else box(*m_point(*COMPLETE[:2]).coords[0], *m_point(*COMPLETE[2:]).coords[0])

# --- Roads and rail -----------------------------------------------------------------------
CLASS = {
    "motorway": 0, "trunk": 0, "primary": 0, "secondary": 0, "tertiary": 0,
    "residential": 1, "unclassified": 1, "living_street": 1,
    "service": 2, "pedestrian": 2, "unknown": 2,
    "footway": 3, "path": 3, "cycleway": 3, "bridleway": 3, "steps": 3, "track": 3,
}
SKIP_SUB = {"sidewalk", "crosswalk", "cycle_crossing", "driveway"}
segments = layer("segment")
old_roads = {
    paths: unary_union([metres(LineString(r[1])).buffer(2) for r in base["roads"] if (r[0] == 3) == paths])
    for paths in (False, True)
}
old_rail = unary_union([metres(LineString(l)).buffer(2) for l in base["rail"]])


def lines(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "LineString"]


def add_line(g, old, put):
    fresh = g.difference(complete).difference(old) if g.intersects(old) or g.intersects(complete) else g
    whole = fresh.equals(g)
    for part in lines(fresh):
        if not whole and part.length < 8:
            continue
        for k, piece in cut(part.simplify(0.25)):
            if piece.geom_type == "LineString" and piece.length > 0.5:
                pts = [lonlat(*p) for p in piece.coords]
                pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
                if len(pts) > 1:
                    put(tiles[k], pts)


for s in segments:
    if s["subtype"] == "rail":
        add_line(geom(s), old_rail, lambda t, pts: t["rail"].append(pts))
    elif s["subtype"] == "road" and s["class"] in CLASS and s["subclass"] not in SKIP_SUB:
        cls, name = CLASS[s["class"]], name_of(s)
        add_line(
            geom(s), old_roads[cls == 3],
            lambda t, pts: t["roads"].append([cls, pts, name] if name else [cls, pts]),
        )

if SLOVAK:
    drawn = unary_union([LineString([m_point(*p).coords[0] for p in pts]) for t in tiles.values() for pts in t["rail"]]).buffer(1)
    for pts in json.load(open("tools/osm/bratislava/lines.json"))["tracks"]:
        g = LineString([m_point(*p).coords[0] for p in pts])
        if g.difference(drawn).length > 0.5 * g.length:
            add_line(g, old_rail, lambda t, pts: t["rail"].append(pts))

# --- Water --------------------------------------------------------------------------------
STREAM_HALF_M = {"river": 2.5, "stream": 0.8}
old_water = unary_union([metres(Polygon(g)).buffer(1) for g in base["water"]])
for w in layer("water"):
    if w["class"] in ("swimming_pool", "sea"):
        continue
    g = geom(w)
    if "LineString" in g.geom_type:
        if w["class"] not in STREAM_HALF_M:
            continue
        g = g.simplify(0.8).buffer(STREAM_HALF_M[w["class"]], quad_segs=1, cap_style="flat")
    elif "Polygon" not in g.geom_type:
        continue
    g = g.difference(complete).difference(old_water)
    for p in polygons(g):
        for q in solid(p, 100):
            for k, piece in cut(q):
                if piece.geom_type == "Polygon" and piece.area > 15:
                    tiles[k]["water"].append(ring(piece.simplify(0.4)))

# --- Buildings ----------------------------------------------------------------------------
KIND = {
    "home": "house semidetached_house terrace residential apartments detached bungalow farm dormitory",
    "shop": "retail kiosk supermarket",
    "civic": "school church college library public hospital civic fire_station cathedral kindergarten university "
             "train_station sports_centre chapel government mosque temple",
    "small": "garage garages shed greenhouse shelter hut roof carport",
}
KIND = {c: k for k, cs in KIND.items() for c in cs.split()}
HEIGHT = {"home": 7, "shop": 8, "civic": 8, "small": 3, "generic": 6}

# Named businesses. Many entries are sole traders registered at their own home, so a name is
# only used for the kinds of place that the public walks into, and never on a house by itself.
STOREFRONT = {
    "food_and_drink": "shop", "shopping": "shop", "lodging": "generic",
    "education": "civic", "community_and_government": "civic",
}
STOREFRONT_2 = {
    "place_of_worship": "civic", "hospital": "civic", "fueling_station": "shop",
    "personal_or_beauty_service": "shop", "laundry_service": "shop", "movie_theater": "generic",
    "performing_arts_venue": "civic", "museum": "civic",
}
NOT_PUBLIC = {"educational_service", "civic_organization", "social_or_community_service", "public_utility", "private_lodging"}
STANDALONE = {"place_of_worship", "place_of_learning", "alcoholic_beverage_venue", "hospital", "fueling_station", "library"}

# What a name says about a building that the map data only calls a building.
SAYS = slovak.SAYS if SLOVAK else [
    ("civic", r"church|chapel|methodist|baptist|kingdom hall|parish|village hall|community|scouts?\b|surgery|clinic|"
              r"practi[cs]e|medical|dental|library|school|academy|nursery|pre-?school|college|visitor|pavilion|"
              r"^st\.? |^saint |tennis|football|cricket|swimming|\bhall$"),
    ("shop", r"\b(inn|head|horse|chequers|arms|tavern|cafe|café|store|shop|bar|car wash|food)\b|saxon king|dukes head"),
]


# Names the map data has not caught up with.
# McColl's shops became Morrisons Daily from 2022. The Towers Cinema in Hornchurch was
# demolished; the outline tagged with its name is Hornchurch Methodist Church (19 High St).
# Chipping Ongar, checked against 2016 Mapillary photos and Street View in Dec 2026: the
# "Ongar Bakery" outline is the Cock Tavern, "The Cheesemonger" holds Top Nails and a bed
# shop, the main shop at "Carly Kent" is a hospice charity shop, and "Ongar Jazz Club" and
# "Everyday" show no business at all (an empty name drops it).
# Upminster, St Mary's Lane, checked against Street View in Dec 2026: Hairs & Graces is now
# ColourHut, Elektra is Istanbul Barbers and Cafe Le Raj is A Latte of Fun.
RENAMED = {
    "McColl's": "Morrisons Daily",
    "Towers Cinema": "Hornchurch Methodist Church",
    "Ongar Bakery": "The Cock Tavern",
    "The Cheesemonger": "Top Nails",
    "Carly Kent": "Charity shop",
    "Ongar Jazz Club": "",
    "Everyday": "",
    "Hairs & Graces": "ColourHut",
    "Elektra": "Istanbul Barbers",
    "Cafe Le Raj": "A Latte of Fun",
}


def says(name):
    return next((k for k, r in SAYS if re.search(r, name, re.I)), None)


shops = []
for p in layer("place"):
    path = (p["taxonomy"] or {}).get("hierarchy") or []
    if not path or p["operating_status"] == "permanently_closed" or p["confidence"] < 0.7 or not name_of(p):
        continue
    if SLOVAK and slovak.NOT_NAMES.search(name_of(p)):
        continue
    if {s["dataset"] for s in p["sources"]} <= {"Overture", "BrightQuery"}:  # company registrations
        continue
    sub = path[1] if len(path) > 1 else ""
    kind = STOREFRONT_2.get(sub) or STOREFRONT.get(path[0])
    if not kind or sub in NOT_PUBLIC:
        continue
    # Tutors and societies are often listed under a person's name and home address.
    if kind == "civic" and says(name_of(p)) != "civic":
        continue
    shops.append((geom(p), kind, name_of(p), sub, bool(p["brand"]), p["confidence"]))
shop_tree = STRtree([s[0] for s in shops])

land_use = [(u["subtype"], u["class"], geom(u), name_of(u)) for u in layer("land_use")]
zones = [(c, g) for sub, c, g, _ in land_use
         if "Polygon" in g.geom_type and c in ("retail", "industrial", "commercial", "farmyard", "school", "college", "hospital")]
zone_tree = STRtree([g for _, g in zones])

old_buildings = [metres(Polygon(p["g"])).buffer(0) for p in base["plots"] if p["k"] != "park"]
old_tree = STRtree(old_buildings)


def business(g, area, zone, housing):
    """The best-known public business in a building, if it is clearly not somebody's home."""
    inside = [shops[i] for i in shop_tree.query(g, predicate="intersects")]
    best = None
    for s in inside:
        at, _, _, sub, brand, sure = s
        busy = len(shop_tree.query(at.buffer(60), predicate="intersects")) >= 5
        if housing and not (busy and brand):
            continue
        if not (brand or busy or zone in ("retail", "commercial") or (sub in STANDALONE and area > 120)):
            continue
        score = sure + brand
        if best is None or score > best[0]:
            best = (score, s)
    return best and best[1]


if SLOVAK:
    heights = slovak.Heights(layer("building"), layer("building_part"), geom)
    old_town = next(geom(d) for d in layer("division_area") if name_of(d) == "Vnútorné mesto")
new_plots = []  # (tile, plot without id, centre)
for b in layer("building"):
    if b["is_underground"]:
        continue
    for g in polygons(geom(b))[:1]:
        area = g.area
        if area < 8:
            continue
        c = g.centroid
        k = tile_at(c)
        if k is None:
            continue
        if any(g.intersection(old_buildings[i]).area > 0.05 * area for i in old_tree.query(g, predicate="intersects")):
            continue
        cls = b["class"]
        hit = zone_tree.query(c, predicate="intersects")
        zone = zones[hit[0]][0] if len(hit) else None
        housing = KIND.get(cls) == "home"
        name = "" if housing else name_of(b)
        if SLOVAK and slovak.NOT_NAMES.search(name):
            name = ""
        shop = business(g, area, zone, housing)
        if cls in KIND:
            kind = KIND[cls]
        elif cls is not None:
            kind = "generic"
        elif area < 30:
            kind = "small"
        elif zone in ("school", "college", "hospital"):
            kind = "civic"
        elif zone == "retail":
            kind = "shop"
        elif zone:
            kind = "generic"
        else:
            kind = "home" if area < 600 else "generic"
        if shop and kind != "small":
            kind = shop[1] if kind in ("home", "generic") else kind
            name = name or shop[2]
        name = RENAMED.get(name, name)
        if name and kind in ("home", "generic"):
            kind = says(name) or kind
        if SLOVAK:
            h = heights.of(b, g, kind)
        elif LONDON:
            hh = b["height"] or ((b["num_floors"] or 0) * 3.2)
            h = max(HEIGHT[kind], min(310, hh))
        else:
            h = max(HEIGHT[kind], min(40, b["height"] or 0))
        look = SLOVAK and slovak.style(
            b, lonlat(c.x, c.y), area, h, kind, old_town.contains(c), district[city.districts[1]].contains(c),
            any(district[d].contains(c) for d in city.districts[2:]),
        )
        g = g.simplify(0.3)
        plot = {"k": kind, "h": round(h, 1), "a": round(area), "c": lonlat(c.x, c.y), "g": ring(Polygon(g.exterior))}
        if name:
            plot["n"] = name
        if look:
            plot["y"] = look
        new_plots.append((k, plot))

# --- Buildings Overture misses, drawn by hand (extra_plots.json) -------------------
for extra in json.load(open(city.extra)):
    plot = {k: v for k, v in extra.items() if k != "why"}
    new_plots.append((tile_at(m_point(*plot["c"])), plot))

# --- Green spaces: a plot each, cut at the tile edges ---------------------------------------
GREEN = {  # class: (smallest worth having in m², wood, name to fall back on)
    "wood": (800, 1, ""), "forest": (800, 1, ""), "scrub": (2000, 1, ""), "park": (0, 0, ""),
    "recreation_ground": (0, 0, ""), "pitch": (0, 0, ""), "playground": (0, 0, "Playground"),
    "cemetery": (0, 0, ""), "grave_yard": (0, 0, "Churchyard"), "allotments": (0, 0, "Allotments"),
    "golf_course": (0, 0, "Golf course"), "nature_reserve": (0, 1, ""), "village_green": (0, 0, "Village green"),
    "farmland": (0, 0, "Farmland"), "meadow": (0, 0, "Meadow"), "grassland": (1000, 0, ""), "grass": (800, 0, ""),
}
greens = [(c, g, n) for _, c, g, n in land_use] + [(l["class"], geom(l), name_of(l)) for l in layer("land")]
old_green = unary_union([metres(Polygon(p["g"])).buffer(1) for p in base["plots"] if p["k"] == "park"])
green_plots = collections.defaultdict(list)
for cls, g, name in greens:
    if cls not in GREEN or "Polygon" not in g.geom_type:
        continue
    least, wood, fallback = GREEN[cls]
    if g.area < least:
        continue
    g = g.buffer(0).difference(complete).difference(old_green)
    for p in polygons(g):
        for q in solid(p):
            for k, piece in cut(q):
                if piece.geom_type != "Polygon" or piece.area < 150:
                    continue
                piece = piece.simplify(0.8)
                c = piece.centroid if piece.contains(piece.centroid) else piece.representative_point()
                plot = {"k": "park", "h": 0.4, "a": round(piece.area), "c": lonlat(c.x, c.y), "g": ring(piece), "w": wood}
                if name or fallback:
                    plot["n"] = name or fallback
                green_plots[k].append((piece.buffer(0), plot, bool(name)))

# The same ground is often mapped twice, say as a park and as the wood that fills it. Keep one,
# with its proper name if either has one, and as a wood if either is.
for k, found in green_plots.items():
    kept_here = []
    for g, plot, named in sorted(found, key=lambda t: not t[2]):
        twin = next(
            (q for h, q in kept_here if g.intersects(h) and g.intersection(h).area > 0.9 * g.union(h).area), None
        )
        if twin:
            twin["w"] = max(twin["w"], plot["w"])
        else:
            kept_here.append((g, plot))
    new_plots += [(k, plot) for _, plot in kept_here]

# --- Ids: keep the one used last time for a plot in the same place ---------------------------
before = {}
top = FIRST_ID - 1
for f in glob.glob(f"{OUT}/*_*.json"):
    for p in json.load(open(f))["plots"]:
        top = max(top, p["id"])
        before.setdefault((p["k"] == "park", round(p["c"][0] * 20000), round(p["c"][1] * 30000)), []).append(p)
index = json.load(open(f"{OUT}/index.json")) if os.path.exists(f"{OUT}/index.json") else {}
next_id = max(top + 1, index.get("nextId", 0))
# Left out: what a neighbour's model draws, and what lies under a raised road and would block it.
new_plots = [t for t in new_plots if tuple(t[1]["c"]) not in city.merged + city.under]
kept = 0
new_plots.sort(key=lambda t: (t[0], t[1]["k"] != "park", -t[1]["a"] if t[1]["k"] == "park" else 0, t[1]["c"]))
waiting = []
for k, p in new_plots:
    gx, gy = round(p["c"][0] * 20000), round(p["c"][1] * 30000)
    best = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for q in before.get((p["k"] == "park", gx + dx, gy + dy), []):
                d = math.hypot((p["c"][0] - q["c"][0]) * KX, (p["c"][1] - q["c"][1]) * KY)
                if d < 3 and abs(q["a"] - p["a"]) <= 0.3 * max(q["a"], p["a"]) and not q.get("taken") and (best is None or d < best[0]):
                    best = (d, q)
    if best:
        best[1]["taken"] = True
        p["id"] = best[1]["id"]
        kept += 1
    else:
        p["id"] = next_id
        next_id += 1
    tiles[k]["plots"].append(p)

# --- Bus stops, traffic lights, lamps, stations ----------------------------------------------
# Platforms mapped on top of a drivable street (mostly Underground platforms at surface in OSM) are skipped.
drivable_tree = STRtree([
    geom(s) for s in segments
    if s["subtype"] == "road" and s["class"] in CLASS and CLASS[s["class"]] <= 2 and s["subclass"] not in SKIP_SUB
])


def on_drivable_road(g):
    return len(drivable_tree.query(g.buffer(0.5), predicate="intersects")) > 0


POINTS = {"bus_stop": "stops", "traffic_signals": "signals", "street_lamp": "lamps"}
known = {k: [m_point(*s[:2]) for s in street[k]] for k in POINTS.values()}
known_trees = {k: STRtree(v) for k, v in known.items()}
for i in layer("infrastructure"):
    cls, g = i["class"], geom(i)
    if cls in POINTS and g.geom_type == "Point":
        group = POINTS[cls]
        k = tile_at(g)
        if k and not len(known_trees[group].query(g.buffer(6), predicate="intersects")):
            at = lonlat(g.x, g.y)
            tiles[k]["street"][group].append(at + [name_of(i)] if group == "stops" else at)
    elif cls == "platform" and "Polygon" in g.geom_type and dict(i["source_tags"] or []).get("railway") == "platform":
        tags = dict(i["source_tags"])
        k = tile_at(g.centroid)
        if k and not g.intersects(complete) and not on_drivable_road(g):
            tiles[k]["street"]["platforms"].append(
                {"ref": tags.get("ref", ""), "roof": 1 if tags.get("shelter") == "yes" else 0, "g": ring(polygons(g)[0])}
            )
    elif cls in ("railway_station", "subway_station"):
        k = tile_at(g.centroid)
        if k and not g.intersects(complete):
            tiles[k]["street"]["station"] = {
                "c": lonlat(g.centroid.x, g.centroid.y), "name": name_of(i), "line": " and ".join(l.removesuffix(" line") for l in dict(i["source_tags"] or []).get("line", "").split(";")),
            }

# --- Areas -----------------------------------------------------------------------------------
places = []
for name, lon, lat in slovak.AREAS if SLOVAK else []:
    places.append((m_point(lon, lat), name))
if LONDON:
    places.append((m_point(-0.128, 51.508), "Central London"))
for d in layer("division") if not SLOVAK else []:
    # Skip combined parishes and the housing estates inside a town.
    if d["subtype"] in ("locality", "macrohood") and " and " not in name_of(d):
        places.append((geom(d), name_of(d).replace("Pilgrims' Hatch", "Pilgrims Hatch")))

if not places:
    places.append((m_point(W + 0.5 * DX, S + 0.5 * DY), "London" if LONDON else "Town"))
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(f"{OUT}/*_*.json"):
    os.remove(f)
total = 0
for (col, row), t in tiles.items():
    mid = cells[(col, row)].centroid
    out = {"area": min(places, key=lambda p: p[0].distance(mid))[1], **{k: t[k] for k in ("roads", "rail", "water", "plots")}}
    if t["street"]:
        out["street"] = t["street"]
    with open(f"{OUT}/{col}_{row}.json", "w") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)
        total += f.tell()
json.dump({**index, "nextId": next_id}, open(f"{OUT}/index.json", "w"))  # index.ts keeps the names
print(len(tiles), "tiles,", round(total / 1e6, 1), "MB,", len(new_plots), "plots,", kept, "ids kept, next id", next_id)
print(collections.Counter(p["k"] for _, p in new_plots))
