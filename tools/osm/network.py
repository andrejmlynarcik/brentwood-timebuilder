"""Builds what moves in the wider map from the Overture layers of overture_download.py:
public/data/network.json  roads joined at their real junctions, traffic lights, Elizabeth line
src/game/busLines.json    the bus lines of bus_lines.txt with the name and place of each stop
Usage: pip install pyarrow shapely && python3 tools/osm/network.py <folder>
Then:  bun tools/osm/drives.ts   (adds the way every bus line drives to network.json)

For Bratislava (CITY=bratislava) the files are public/data/bratislava/network.json, with the tram
tracks, and src/game/bratislava/busLines.json, from tools/osm/bratislava/lines.json.
For London (CITY=london) the bus lines come from tools/osm/london/bus_lines.txt, using the NaPTAN
stop codes of the infrastructure layer in the Overture extract.

Unlike the map tiles, roads here run unbroken from one side of the map to the other. They follow
the same source as the drawn roads, so vehicles stay on them.
"""
import collections, heapq, json, math, sys
import pyarrow.parquet as pq
import shapely
from shapely import STRtree, wkb
from shapely.geometry import LineString, Point, box
from shapely.ops import substring, unary_union
from cities import DX, DY, KX, KY, NAME, S, W, city

src = sys.argv[1]
BRENTWOOD = NAME == "brentwood"
SLOVAK = NAME == "bratislava"
LONDON = NAME == "london"
street = json.load(open("public/data/brentwood-street.json")) if BRENTWOOD else {"signals": []}


def layer(name):
    return pq.read_table(f"{src}/{name}.parquet").to_pylist()


def geom(row):
    return shapely.transform(wkb.loads(row["geometry"]), lambda a: (a - [W, S]) * [KX, KY])


def lonlat(x, y):
    return round(x / KX + W, 6), round(y / KY + S, 6)


TW, TH = DX * KX, DY * KY
tile_ids = [tuple(map(int, i["id"].split("_"))) for i in json.load(open(f"{city.data}/tiles/index.json"))["tiles"]]
area = unary_union([box(c * TW, r * TH, (c + 1) * TW, (r + 1) * TH) for c, r in tile_ids])
shapely.prepare(area)
segments = layer("segment")
places = {c["id"]: geom(c) for c in layer("connector")}

# --- Roads --------------------------------------------------------------------------------
CLASS = {
    "motorway": 0, "trunk": 0, "primary": 0, "secondary": 0, "tertiary": 0,
    "residential": 1, "unclassified": 1, "living_street": 1, "service": 2, "unknown": 2,
}
SKIP_SUB = {"driveway", "parking_aisle"}
MOTOR = {"vehicle", "motor_vehicle", "car"}


def access(seg):
    """For each stretch: which ways may be driven, as (from, to, forward, backward, by buses only)."""
    marks = {0.0, 1.0}
    rules = []
    buses = any(
        r["access_type"] in ("allowed", "designated") and "bus" in ((r["when"] or {}).get("mode") or [])
        for r in seg["access_restrictions"] or []
    )
    for r in seg["access_restrictions"] or []:
        when = r["when"] or {}
        mode = set(when.get("mode") or [])
        if r["access_type"] != "denied" or (mode and not mode & MOTOR) or when.get("during") or when.get("vehicle"):
            continue
        if when.get("using") or when.get("recognized"):
            continue
        a, b = r["between"] or (0.0, 1.0)
        a, b = a or 0.0, b or 1.0
        marks |= {a, b}
        rules.append((a, b, when.get("heading")))
    marks = sorted(marks)
    for a, b in zip(marks, marks[1:]):
        on = [h for x, y, h in rules if x <= a and b <= y]
        shut = None in on
        open_ = buses or not shut
        yield a, b, open_ and "forward" not in on, open_ and "backward" not in on, shut


signals = [Point((p[0] - W) * KX, (p[1] - S) * KY) for p in street["signals"]]
for i in layer("infrastructure"):
    if i["class"] == "traffic_signals":
        g = geom(i)
        if g.geom_type == "Point" and area.contains(g) and all(g.distance(p) > 3 for p in signals):
            signals.append(g)
signal_tree = STRtree(signals)

ways = []  # class (3 more for buses only), one-way, points in metres; ends are junctions
for s in segments:
    if s["subtype"] != "road" or s["class"] not in CLASS or s["subclass"] in SKIP_SUB:
        continue
    line = geom(s)
    if not line.intersects(area):
        continue
    # Where this road has to keep a point: junctions, and traffic lights that stand on it.
    knots = {c["at"]: places[c["connector_id"]].coords[0] for c in s["connectors"] if c["connector_id"] in places}
    knots.setdefault(0.0, line.coords[0])
    knots.setdefault(1.0, line.coords[-1])
    for k in signal_tree.query(line.buffer(2), predicate="intersects"):
        at = line.project(signals[k], normalized=True)
        if all(abs(at - x) * line.length > 2 for x in knots):
            knots[at] = line.interpolate(at, normalized=True).coords[0]
    rules = list(access(s))
    for a, b, *_ in rules:
        for x in (a, b):
            if all(abs(x - y) * line.length > 0.5 for y in knots):
                knots[x] = line.interpolate(x, normalized=True).coords[0]
    ats = sorted(knots)
    for a, b in zip(ats, ats[1:]):
        mid = (a + b) / 2
        fwd, back, buses = next((f, r, o) for x, y, f, r, o in rules if x <= mid <= y)
        if not fwd and not back:
            continue
        piece = substring(line, a, b, normalized=True)
        if piece.geom_type != "LineString":
            continue
        pts = list(piece.simplify(0.3).coords)
        pts = [knots[a], *pts[1:-1], knots[b]]
        if not fwd:
            pts.reverse()
        ways.append([CLASS[s["class"]] + 3 * buses, fwd != back, pts])

# Cut at the edge of the map.
inside = []
for cls, one, pts in ways:
    run = []
    line = LineString(pts)
    if area.contains(line):
        inside.append([cls, one, [lonlat(*p) for p in pts]])
        continue
    part = line.intersection(area)
    for g in getattr(part, "geoms", [part]):
        if g.geom_type == "LineString" and g.length > 1:
            inside.append([cls, one, [lonlat(*p) for p in g.coords]])
ways = inside


def edge_of_map(p):
    return area.boundary.distance(Point((p[0] - W) * KX, (p[1] - S) * KY)) < 1


# Car parks and yards that lead nowhere are left out, unless they have traffic lights.
lit = {
    p for w in ways if w[0] == 2 for p in (w[2][0], w[2][-1])
    if len(signal_tree.query(Point((p[0] - W) * KX, (p[1] - S) * KY).buffer(30), predicate="intersects"))
}
while True:
    ends = collections.Counter(p for _, _, pts in ways for p in (pts[0], pts[-1]))
    keep = [
        w for w in ways
        if w[0] != 2 or w[2][0] in lit or w[2][-1] in lit or all(ends[p] > 1 or edge_of_map(p) for p in (w[2][0], w[2][-1]))
    ]
    if len(keep) == len(ways):
        break
    ways = keep

# Only the network that hangs together: a car must not be stuck on an island.
parent = {}


def root(p):
    while parent.setdefault(p, p) != p:
        parent[p] = p = parent[parent[p]]
    return p


for _, _, pts in ways:
    for a, b in zip(pts, pts[1:]):
        parent[root(a)] = root(b)
sizes = collections.Counter(root(p) for _, _, pts in ways for p in pts)
main = sizes.most_common(1)[0][0]
ways = [w for w in ways if root(w[2][0]) == main]


def packed(pts):
    """Whole millionths of a degree: the first point, then steps from one point to the next."""
    flat = [(round(x * 1e6), round(y * 1e6)) for x, y in pts]
    out = list(flat[0])
    for a, b in zip(flat, flat[1:]):
        out += [b[0] - a[0], b[1] - a[1]]
    return out


# Join pieces that only meet each other, so the file repeats fewer points.
meet = collections.defaultdict(list)
for w in ways:
    meet[w[2][0]].append(w)
    meet[w[2][-1]].append(w)
for p, pair in meet.items():
    if len(pair) != 2 or pair[0] is pair[1] or pair[0][:2] != pair[1][:2]:
        continue
    a, b = pair
    if a[2][-1] != p:
        a, b = b, a
    if a[2][-1] != p or (b[2][0] != p and a[1]):
        if a[1]:
            continue  # two one-way roads that face each other
        a[2].reverse()
    if b[2][0] != p:
        if b[1]:
            continue
        b[2].reverse()
    if a[2][-1] != p or b[2][0] != p or a[2][0] == b[2][-1]:
        continue
    a[2] += b[2][1:]
    far = meet[b[2][-1]]
    far[next(i for i, w in enumerate(far) if w is b)] = a
    b[2] = []
ways = [w for w in ways if w[2]]

# --- Tram tracks: roads of their own, that no car can turn onto ------------------------------
tracks = []
rails = []
if SLOVAK:
    # Pieces from one point where tracks meet to the next.
    told = json.load(open("tools/osm/bratislava/lines.json"))
    uses = collections.Counter(tuple(p) for t in told["tracks"] for p in t)
    for t in told["tracks"]:
        run = [t[0]]
        for i, p in enumerate(t[1:], 1):
            run.append(p)
            if uses[tuple(p)] > 1 or i == len(t) - 1:
                rails.append(LineString([((x - W) * KX, (y - S) * KY) for x, y in run]))
                run = [p]
# Which way trams go along each piece: whichever way the lines take between their stops, which stand
# on the right one of the two tracks.
ahead = collections.Counter()
if rails:
    joints = collections.defaultdict(list)
    knot = lambda p: (round(p[0], 1), round(p[1], 1))
    for i, g in enumerate(rails):
        a, b = knot(g.coords[0]), knot(g.coords[-1])
        joints[a].append((b, i, 1))
        joints[b].append((a, i, -1))
    rail_tree = STRtree(rails)

    def ride(start, goal):
        """The pieces of the shortest way from the middle of one piece to that of another."""
        heap = [(0, joint, turn, ((start, turn),)) for turn in (1, -1)
                for joint in [knot(rails[start].coords[-1 if turn > 0 else 0])]]
        done = set()
        while heap:
            d, here, turn, way = heapq.heappop(heap)
            last = way[-1]
            if last[0] == goal and len(way) > 1:
                return way
            if d > 6000 or last in done:
                continue
            done.add(last)
            u = rails[last[0]].coords if turn > 0 else rails[last[0]].coords[::-1]
            for to, i, t in joints[here]:
                v = rails[i].coords if t > 0 else rails[i].coords[::-1]
                bend = (u[-1][0] - u[-2][0]) * (v[1][0] - v[0][0]) + (u[-1][1] - u[-2][1]) * (v[1][1] - v[0][1])
                if i != last[0] and bend > 0:
                    heapq.heappush(heap, (d + rails[i].length, to, t, way + ((i, t),)))
        return ()

    for t in told["lines"]:
        for w in t["ways"] if t["kind"] == "tram" else []:
            at = [Point((lon - W) * KX, (lat - S) * KY) for _, lon, lat in (told["stops"][c] for c in w["stops"] if c in told["stops"])]
            for p, q in zip(at, at[1:]):
                for i, turn in ride(rail_tree.nearest(p), rail_tree.nearest(q)):
                    ahead[i] += turn
for i, g in enumerate(rails):
    if not g.intersects(area):
        continue
    one = ahead[i] != 0
    if ahead[i] < 0:
        g = g.reverse()
    part = g.intersection(area)
    for piece in getattr(part, "geoms", [part]):
        if piece.geom_type == "LineString" and piece.length > 0.05:
            tracks.append((one, [lonlat(*p) for p in piece.simplify(0.15).coords]))

# Cars and trams do not see each other in the game, so a street that a track runs along is left to
# buses, unless that would cut other streets off.
if tracks:
    beds = unary_union([LineString([((x - W) * KX, (y - S) * KY) for x, y in pts]) for _, pts in tracks]).buffer(2.6)
    shared = 0
    for w in sorted(ways, key=lambda w: w[2][0]):
        line = LineString([((x - W) * KX, (y - S) * KY) for x, y in w[2]])
        if w[0] < 3 and line.length > 25 and line.intersection(beds).length > 0.6 * line.length:
            w[0] += 3
            shared += line.length
    print(len(tracks), "pieces of tram track,", round(shared), "m of street shared with them")

roads = []
for one, pts in sorted(tracks, key=lambda t: t[1]):
    pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
    if len(pts) > 1:
        roads.append([12 + one, *packed(pts)])
for cls, one, pts in sorted(ways, key=lambda w: (w[2][0], w[2][-1], w[0])):
    pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
    if len(pts) > 1:
        roads.append([cls * 2 + one, *packed(pts)])

# Where traffic comes onto the map and leaves it.
exits = sorted({p for w in ways for p in (w[2][0], w[2][-1]) if w[0] < 2 and edge_of_map(p)}
               | {p for _, pts in tracks for p in (pts[0], pts[-1]) if edge_of_map(p)})

# --- The Elizabeth line -------------------------------------------------------------------
railway = None
if BRENTWOOD:
    rail = {s["id"]: s for s in segments if s["subtype"] == "rail"}
    links = collections.defaultdict(list)
    at = {}  # where each rail junction is
    for s in rail.values():
        if "is_abandoned" in str(s["rail_flags"]):
            continue
        g = geom(s)
        cs = [(c["at"], c["connector_id"]) for c in s["connectors"]]
        for (a, p), (b, q) in zip(cs, cs[1:]):
            piece = list(substring(g, a, b, normalized=True).coords)
            links[p].append((q, piece))
            links[q].append((p, piece[::-1]))
            at[p], at[q] = piece[0], piece[-1]


    def route(start, goal, first_step=None):
        """The shortest way along the rails that never doubles back."""
        import itertools
        tick = itertools.count()
        heap = [(0, next(tick), start, None, [])]
        done = set()
        while heap:
            d, _, here, came, pts = heapq.heappop(heap)
            if here == goal:
                return pts
            if (here, came) in done:
                continue
            done.add((here, came))
            for to, piece in links[here]:
                if pts:
                    a, b, c = pts[-2], pts[-1], piece[1]
                    if (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) <= 0:
                        continue
                heapq.heappush(heap, (d + LineString(piece).length, next(tick), to, here, pts + piece[1 if pts else 0:]))
        raise SystemExit(f"no way by rail from {start} to {goal}")


    def end_near(x, y):
        return min(links, key=lambda c: math.hypot(at[c][0] - x, at[c][1] - y))


    # Junctions, in metres from the corner of the map: where each line comes in from London, and
    # where the tracks through platform 5 at Shenfield end.
    shenfield = end_near(9027, 6087)
    down = route(end_near(1237, 1092), shenfield)
    # By the crossover at Shenfield onto the track to London, and along that one.
    via = [shenfield, end_near(8743, 5570), end_near(8648, 5162), end_near(545, 648)]
    up = [p for i, (a, b) in enumerate(zip(via, via[1:])) for p in route(a, b)[1 if i else 0:]]
    print("down", round(LineString(down).length), "up", round(LineString(up).length))


    def extend(node, pts, front):
        """Carries a line on, straight ahead, to the edge of the map."""
        while area.contains(Point(pts[0] if front else pts[-1])):
            a, b = (pts[1], pts[0]) if front else (pts[-2], pts[-1])
            best = max(
                ((to, p) for to, p in links[node] if len(p) > 1),
                key=lambda t: ((b[0] - a[0]) * (t[1][1][0] - b[0]) + (b[1] - a[1]) * (t[1][1][1] - b[1]))
                / (math.hypot(b[0] - a[0], b[1] - a[1]) * math.hypot(t[1][1][0] - b[0], t[1][1][1] - b[1])),
            )
            node = best[0]
            pts = [*best[1][::-1], *pts[1:]] if front else [*pts, *best[1][1:]]
        return pts


    down = extend(end_near(1237, 1092), down, True)
    up = extend(end_near(545, 648), up, False)


    def clipped(pts):
        g = LineString(pts).intersection(area)
        g = max(getattr(g, "geoms", [g]), key=lambda p: p.length)
        return [list(lonlat(*p)) for p in g.simplify(0.05).coords]


    tile = lambda name: json.load(open(f"public/data/tiles/{name}.json"))["street"]["platforms"]
    gidea = tile("0_0") + tile("0_1")
    platform = lambda all_, ref: next(p["g"] for p in all_ if p["ref"] == ref)
    stations = [
        {"name": "Romford", "down": platform(tile("-3_-1"), "5"), "up": platform(tile("-3_-1"), "4")},
        {"name": "Gidea Park", "down": platform(gidea, "4"), "up": platform(gidea, "3")},
        {"name": "Harold Wood", "down": platform(tile("4_3"), "4"), "up": platform(tile("4_3"), "3")},
        {"name": "Brentwood", "down": platform(street["platforms"], "4"), "up": platform(street["platforms"], "3")},
        {"name": "Shenfield", "down": platform(tile("17_11"), "5"), "up": platform(tile("17_11"), "5")},
    ]
    railway = {"down": clipped(down), "up": clipped(up)[::-1], "stations": stations}

    for s in stations:
        for way in ("down", "up"):
            to = [LineString([m for m in (((x - W) * KX, (y - S) * KY) for x, y in g)]) for g in (railway[way], s[way])]
            print(s["name"], way, "platform", round(to[0].distance(to[1]), 1), "m from the track")

with open(f"{city.data}/network.json", "w") as f:
    json.dump(
        {"roads": roads, "exits": exits, "signals": [lonlat(p.x, p.y) for p in signals],
         **({"railway": railway} if railway else {})},
        f, separators=(",", ":"),
    )
    print(len(roads), "roads,", sum(len(r) // 2 for r in roads), "points,", len(signals), "signals,", f.tell() // 1000, "kB")

# --- Bus lines ------------------------------------------------------------------------------
well_inside = area.buffer(-300 if BRENTWOOD else -40)  # nearer the edge, the roads a bus turns round on may be cut off
stops = {"1500IM1249": ("Eagle Way", 0.2999, 51.600666)} if BRENTWOOD else {}  # only on bustimes.org
for i in layer("infrastructure"):
    tags = dict(i["source_tags"] or [])
    if i["class"] not in ("bus_stop", "platform") or "naptan:AtcoCode" not in tags:
        continue
    g = geom(i).centroid
    if well_inside.contains(g):
        name = tags.get("naptan:CommonName") or (i["names"] or {}).get("primary") or "Bus stop"
        if name.startswith("The Drill"):
            name = "The Drill Roundabout"
        for code in tags["naptan:AtcoCode"].split(";"):
            stops[code.strip().upper()] = (name, *lonlat(g.x, g.y))

if SLOVAK:
    stops = {
        c: (name or "Zastávka", lon, lat) for c, (name, lon, lat) in told["stops"].items()
        if well_inside.contains(Point((lon - W) * KX, (lat - S) * KY))
    }

# A stop in a street that only joins the rest beyond the map cannot be served.
road_lines = [LineString([((x - W) * KX, (y - S) * KY) for x, y in pts]) for pts in [w[2] for w in ways] + [t[1] for t in tracks]]
road_tree = STRtree(road_lines)
stops = {
    c: s for c, s in stops.items()
    if road_tree.nearest(p := Point((s[1] - W) * KX, (s[2] - S) * KY)) is not None
    and road_lines[road_tree.nearest(p)].distance(p) < 25
}

OFF_MAP = 3  # this many unknown stops in a row, and the bus has left the map


def trips_of(codes):
    """The stretches of a trip on the map. "" marks an end where the bus drives on beyond it."""
    out, cur, gone = [], [], 0
    for c in codes:
        if c not in stops:
            gone += 99 if c == ">" and not cur else 1
            continue
        if not cur:
            cur = [""] if gone else []
        elif gone >= OFF_MAP:
            out.append(cur + [""])
            cur = [""]
        gone = 0
        if not cur or cur[-1] != c:
            cur.append(c)
    if cur:
        out.append(cur + [""] if gone else cur)
    return [t for t in out if sum(c != "" for c in t) > 1]


def close(a, b):
    if not a or not b:
        return False
    (_, x, y), (_, u, v) = stops[a], stops[b]
    return math.hypot((x - u) * KX, (y - v) * KY) < 500


lines, used = [], set()
BUS_FILE = "tools/osm/bus_lines.txt" if BRENTWOOD else ("tools/osm/london/bus_lines.txt" if LONDON else None)
for row in open(BUS_FILE) if BUS_FILE else []:
    row = row.strip()
    if not row or row.startswith("#"):
        continue
    if "|" in row:
        no, ends, operator, buses, double = row.split("|")
        lines.append({"no": no, "ends": ends, "operator": operator, "buses": int(buses), **({"doubleDecker": True} if double else {}), "trips": []})
    else:
        lines[-1]["trips"] += trips_of(row.split(","))
for t in [] if not SLOVAK else told["lines"]:
    # The longest stretch on the map each way, and enough vehicles for one every ten minutes or so.
    ways_ = [max(trips_of(w["stops"]), key=len, default=[]) for w in t["ways"]]
    trips, firsts, lasts = [], set(), set()
    for w in sorted(ways_, key=lambda x: -len(x)):
        there = [stops[c][0] for c in w if c]
        # A trip that starts or ends (on this map) where a longer one does is only a variant of it.
        if len(w) > 3 and len(trips) < 2 and there[0] not in firsts and there[-1] not in lasts:
            trips.append(w)
            firsts.add(there[0])
            lasts.add(there[-1])
    if not trips:
        # A short line with only two or three stops on the map still gets its one stretch.
        longest = max(ways_, key=len, default=[])
        if len(longest) >= 2:
            trips.append(longest)
    if not trips:
        continue
    far = max(t["ways"], key=lambda w: len(w["stops"]))
    lines.append({
        "no": t["no"], "ends": f"{far['from']} – {far['to']}", "operator": "DPB",
        "buses": max(2, min(6, round(sum(map(len, trips)) / 8))),
        **({"tram": True} if t["kind"] == "tram" else {}), "trips": trips,
    })
for l in lines:
    # A bus that ends its trip where the next one starts simply carries on.
    joined = True
    while joined:
        joined = False
        for a in l["trips"]:
            # A tram that changes ends at a terminus cannot be driven round, so it starts afresh.
            turns = a[-1] and ((l.get("tram") and stops[a[-1]][0] in ("Južné mesto", "Astronomická", "Pri kríži", "Kútiky")) or (l["no"] == "47" and stops[a[-1]][0] in ("Červený most", "Zimný štadión")))
            b = next((b for b in l["trips"] if b is not a and close(a[-1], b[0]) and not turns), None)
            if b:
                l["trips"].remove(b)
                a += b[1:] if a[-1] == b[0] else b
                joined = True
                break
    l["trips"] = [t + [t[0]] if close(t[0], t[-1]) and t[0] != t[-1] else t for t in l["trips"]]
    used |= {c for t in l["trips"] for c in t if c}
    print(l["no"], [f"{'>' if not t[0] else ''}{len(t)}{'>' if not t[-1] else ''}{' round' if t[0] and t[0] == t[-1] else ''}" for t in l["trips"]])
with open(city.lines, "w") as f:
    f.write('{\n  "stops": {\n')
    f.write(",\n".join(f"    {json.dumps(c)}: {json.dumps(stops[c], ensure_ascii=False)}" for c in sorted(used)))
    f.write('\n  },\n  "lines": [\n')
    f.write(",\n".join("    " + json.dumps(l, ensure_ascii=False) for l in lines))
    f.write("\n  ]\n}\n")
print(len(used), "stops on", len(lines), "lines")
