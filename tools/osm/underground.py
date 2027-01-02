"""Lays out the London Underground where it runs in the open air, from the Overture layers of
overture_download.py: underground.json beside the city's tiles, read by src/game/trains.ts.
Usage: pip install pyarrow shapely && CITY=london python3 tools/osm/underground.py <folder>
(and the same with CITY=brentwood, for the District line to Upminster)

Each line has one track each way. `down` and `up` run side by side in the same order; trains drive
`up` from its end to its start. Where a line goes below ground for a while, `tunnels` says from
where to where.
"""
import collections, heapq, itertools, json, math, re, sys
import pyarrow.parquet as pq
import shapely
from shapely import wkb
from shapely.geometry import LineString, Point, box
from shapely.ops import substring, unary_union
from cities import DX, DY, KX, KY, NAME, S, W, city

src = sys.argv[1]
m = lambda lon, lat: ((lon - W) * KX, (lat - S) * KY)
lonlat = lambda x, y: [round(x / KX + W, 6), round(y / KY + S, 6)]

# Name, the tracks it uses, where it starts and ends (driven down), and its stations. A line that
# turns at its last station comes back from the same platform; the others run off the map or into
# a tunnel at both ends. Left out: gaps between tunnels
# too short for a train, and the branch to Olympia.
ROUTES = {
    "london": [
        ("Hammersmith & City and Circle", "Hammersmith|Circle", (-0.1760, 51.5177), (-0.2250, 51.4936), True,
         ["Royal Oak", "Westbourne Park", "Ladbroke Grove", "Latimer Road", "Wood Lane",
          "Shepherd's Bush Market", "Goldhawk Road", "Hammersmith (Circle and Hammersmith & City lines)"]),
        ("District, Wimbledon branch", "District", (-0.1954, 51.4873), (-0.2112, 51.4600), False,
         ["West Brompton", "Fulham Broadway", "Parsons Green", "Putney Bridge"]),
        ("District", "District", (-0.1925, 51.4926), (-0.2365, 51.4942), False,
         ["Earl's Court", "West Kensington", "Barons Court", "Hammersmith (District and Piccadilly lines)", "Ravenscourt Park"]),
        ("Piccadilly", "Piccadilly", (-0.2080, 51.4902), (-0.2365, 51.4942), False,
         ["Barons Court", "Hammersmith (District and Piccadilly lines)"]),
        ("District and Hammersmith & City", "District", (-0.0265, 51.5268), (-0.0035, 51.5264), False, ["Bow Road", "Bromley-by-Bow"]),
        ("Metropolitan", "Metropolitan", (-0.1810, 51.5473), (-0.2365, 51.5516), False, ["Finchley Road"]),
        ("Jubilee", "Jubilee", (-0.1810, 51.5473), (-0.2365, 51.5516), False,
         ["Finchley Road", "West Hampstead", "Kilburn", "Willesden Green"]),
        ("Central, White City", "Central", (-0.2243, 51.5105), (-0.2365, 51.5156), False, ["White City"]),
        ("Central, Leyton", "Central", (-0.0020, 51.5490), (-0.0001, 51.5600), False, ["Leyton"]),
        ("Bakerloo", "Bakerloo|Watford|DC Electric", (-0.2020, 51.5346), (-0.2365, 51.5304), False, ["Queen's Park", "Kensal Green"]),
    ],
    "brentwood": [
        ("District", "District", (0.1800, 51.5467), (0.2525, 51.5590), True,
         ["Elm Park", "Hornchurch", "Upminster Bridge", "Upminster"]),
    ],
}[NAME]


def layer(name, **kw):
    return pq.read_table(f"{src}/{name}.parquet", **kw).to_pylist()


def geom(row):
    return shapely.transform(wkb.loads(row["geometry"]), lambda a: (a - [W, S]) * [KX, KY])


tiles = [tuple(map(int, i["id"].split("_"))) for i in json.load(open(f"{city.data}/tiles/index.json"))["tiles"]]
area = unary_union([box(c * DX * KX, r * DY * KY, (c + 1) * DX * KX, (r + 1) * DY * KY) for c, r in tiles])
if NAME == "brentwood":
    # The old town is not among the tiles, but no Underground line comes near it.
    area = area.buffer(1)
rails = [s for s in layer("segment", filters=[("subtype", "=", "rail")]) if "is_abandoned" not in str(s["rail_flags"])]
platforms, where = [], {}
for i in layer("infrastructure"):
    tags = dict(i["source_tags"] or [])
    if i["class"] == "platform" and tags.get("railway") == "platform":
        g = geom(i)
        platforms.append(LineString(getattr(g, "exterior", g).coords) if g.geom_type in ("Polygon", "LineString") else LineString(g.geoms[0].exterior.coords))
    elif i["class"] in ("subway_station", "railway_station") and "Underground" in tags.get("network", "") + tags.get("line", "") + "Underground" * (i["class"] == "subway_station"):
        where[(i["names"] or {}).get("primary")] = geom(i).centroid


def graph(names, ends):
    """Each stretch of track between two junctions: where it leads, its points, its tunnels. Tracks run
    for miles without a junction, so they are also cut beside both ends of the line."""
    links, at = collections.defaultdict(list), {}
    for s in rails:
        name = (s["names"] or {}).get("primary") or ""
        # Crossovers and the tracks of a shared terminus have no name, and nor has one of the two
        # main line tracks that the Bakerloo line shares.
        if name and not re.search(names, name) or not name and s["class"] != "subway" and "Watford" not in names:
            continue
        g = geom(s)
        shut = [(r["between"] or (0, 1)) for r in s["rail_flags"] or [] if "is_tunnel" in r["values"]]
        cs = [(c["at"], c["connector_id"]) for c in s["connectors"]]
        for end, p in ends.items():
            p = Point(m(*p))
            if g.distance(p) < 60:
                cs.append((g.project(p, normalized=True), (end, s["id"])))
        cs.sort(key=lambda c: c[0])
        for (a, p), (b, q) in zip(cs, cs[1:]):
            piece = substring(g, a, b, normalized=True)
            if piece.geom_type != "LineString":
                continue
            dark = [((max(a, x or 0) - a) / (b - a), (min(b, 1 if y is None else y) - a) / (b - a)) for x, y in shut if (x or 0) < b and (1 if y is None else y) > a]
            pts, n = list(piece.coords), piece.length
            pts = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 0.01]
            if len(pts) < 2:
                continue
            # The map draws tracks the way trains drive them, so going against one is a last resort.
            cost = n if name else 1.5 * n
            links[p].append((q, pts, [(x * n, y * n) for x, y in dark], cost))
            links[q].append((p, pts[::-1], [((1 - y) * n, (1 - x) * n) for x, y in dark], 4 * cost + 50))
            at[p], at[q] = pts[0], pts[-1]
    return links, at


def route(links, starts, goals):
    tick = itertools.count()
    heap = [(0, next(tick), c, None, [], []) for c in starts]
    done = set()
    while heap:
        d, _, here, came, pts, dark = heapq.heappop(heap)
        if here in goals:
            return pts, dark
        if (here, came) in done:
            continue
        done.add((here, came))
        for to, piece, shut, cost in links[here]:
            if pts:
                a, b, c = pts[-2], pts[-1], piece[1]
                if (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) <= 0:
                    continue
            n = LineString(pts).length if pts else 0
            heapq.heappush(heap, (d + cost, next(tick), to, here, pts + piece[1 if pts else 0:], dark + [(n + x, n + y) for x, y in shut]))
    raise SystemExit(f"no way from {starts} to {goals}")


SHORT = 45  # a bridge over the line is not a tunnel


def in_the_open(pts, dark):
    """The line without the tunnels at its ends and what lies off the map, and its other tunnels."""
    line = LineString(pts)
    joined = []
    for a, b in sorted(dark):
        if joined and a - joined[-1][1] < 25:
            joined[-1][1] = max(b, joined[-1][1])
        else:
            joined.append([a, b])
    joined = [t for t in joined if t[1] - t[0] > SHORT]
    on = line.intersection(area)
    on = max(getattr(on, "geoms", [on]), key=lambda g: g.length)
    a, b = sorted((line.project(Point(on.coords[0])), line.project(Point(on.coords[-1]))))
    for x, y in joined:
        if x - a < 60:
            a = max(a, y)
    for x, y in reversed(joined):
        if b - y < 60:
            b = min(b, x)
    inner = [(x, y) for x, y in joined if x > a and y < b]
    return substring(line, a, b), [[line.interpolate(x), line.interpolate(y)] for x, y in inner]


def platform(line, station):
    """The platform beside this track, or the place on the track if the map has none."""
    at = where[station]
    spot = line.interpolate(line.project(at))
    near = [p for p in platforms if p.distance(at) < 160 and p.distance(line) < 6 and p.length > 60]
    # The one that lies along most of the track.
    best = max(near, key=lambda p: (line.intersection(p.buffer(5)).length, -p.distance(line)), default=None)
    return [lonlat(*c) for c in best.coords] if best is not None else [lonlat(spot.x, spot.y)], best


out = []
for name, tracks, start, goal, turns, stations in ROUTES:
    links, at = graph(tracks, {"start": start, "goal": goal})
    starts, goals = ([c for c in at if c[0] == end] for end in ("start", "goal"))
    if turns:  # into one platform, and out of the same one
        goals = [min(goals, key=lambda c: math.dist(at[c], m(*goal)))]
    ways = {"down": in_the_open(*route(links, starts, goals)), "up": in_the_open(*route(links, goals, starts))}
    down, up = ways["down"][0], ways["up"][0]
    gaps = [up.distance(down.interpolate(x)) for x in range(0, int(down.length), 10)]
    print(f"{name}: {down.length:.0f} m down, {up.length:.0f} m up, {len(ways['down'][1])}+{len(ways['up'][1])} tunnels",
          [round(math.dist(a.coords[0], b.coords[0])) for a, b in ways["down"][1] + ways["up"][1]],
          f"tracks apart {min(gaps):.1f} to {max(gaps):.1f} m; from {lonlat(*down.coords[0])} to {lonlat(*down.coords[-1])}; back from {lonlat(*up.coords[0])} to {lonlat(*up.coords[-1])}")
    stops = []
    for s in stations:
        d, dp = platform(down, s)
        u, up_ = platform(up, s)
        print("   ", s, *(("platform %.1f m off" % p.distance(l)) if p is not None else "no platform" for p, l in ((dp, down), (up_, up))))
        stops.append({"name": re.sub(r" \(.*", "", s), "down": d, "up": u})
    packed = lambda l: [lonlat(*p) for p in l.simplify(0.05).coords]
    out.append({
        "name": name, "turns": turns, "down": packed(down), "up": packed(up)[::-1], "stations": stops,
        "tunnels": {w: [[lonlat(p.x, p.y) for p in t] for t in ways[w][1]] for w in ways},
    })
with open(f"{city.data}/underground.json", "w") as f:
    json.dump(out, f, separators=(",", ":"), ensure_ascii=False)
    print(f.tell() // 1000, "kB")
