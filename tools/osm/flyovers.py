"""Works out how high the roads are where they cross without a junction, and writes
public/data/flyovers.json (public/data/bratislava/flyovers.json with CITY=bratislava).
Usage: pip install pyarrow shapely scipy && python3 tools/osm/flyovers.py <folder of overture_download.py>
Then:  bun tools/osm/lamps.ts, hidden.ts, forecourts.ts and carparks.ts, which keep clear of them.

The map says which road is above the other, never how high. So this looks for the heights that move
as little road as possible off the ground, while the upper road clears the lower one, no road is too
steep, and roads that meet still meet. Railways stay on the ground. The answer is a flyover in one
place and an underpass in the next, whichever takes less. src/game/flyovers.ts reads the file.
"""
import collections, json, math, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pyarrow.parquet as pq
import shapely
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely import STRtree, wkb
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, substring, unary_union
from cities import DX, DY, KX, KY, S, W, city

src = sys.argv[1]
CLASS = {
    "motorway": 0, "trunk": 0, "primary": 0, "secondary": 0, "tertiary": 0,
    "residential": 1, "unclassified": 1, "living_street": 1, "service": 2, "pedestrian": 2, "unknown": 2,
}  # as in tiles.py
TRAM, PATH, RAIL = 3, 4, 5
HALF = {0: 3.5, 1: 2.45, 2: 1.4, TRAM: 1.6, PATH: 1.2, RAIL: 2.2}  # half of the width that is drawn
CLEAR_M = 5.4  # from one road to the other, enough for a double-decker and the deck
DECK_M = 1.1  # from the road down to what stands under it
STEEP = {0: 0.07, 1: 0.09, 2: 0.13, TRAM: 0.06}
CREST_M = 400  # radius of the curve over the top and at the foot
STEP_M = 6
REACH_M = 260  # how far from a crossing a road may leave the ground
VERGE_M = 0.7  # from the edge of a sunken road to the wall
MASK_M = 45  # ground kept opaque round a cutting, so that nobody sees into it from the side
FLAT_M = 0.05
RIM_M = 1.2  # a cutting this deep has a parapet round it
PIER_GAP_M = 18
GAP_M2 = 250
HIDE_M = 16  # ground kept opaque beside a covered stretch, enough for the flattest view

metres = lambda g: shapely.transform(g, lambda a: (a - [W, S]) * [KX, KY])
rows = lambda name: pq.read_table(f"{src}/{name}.parquet").to_pylist()
tile_ids = {tuple(map(int, i["id"].split("_"))) for i in json.load(open(f"{city.data}/tiles/index.json"))["tiles"]}
TW, TH = DX * KX, DY * KY
on_map = lambda p: (math.floor(p.x / TW), math.floor(p.y / TH)) in tile_ids
parts = lambda g: list(getattr(g, "geoms", [g]))


# --- Lines, with their level at each place ----------------------------------------------------
class Line:
    def __init__(self, s, cls, g):
        self.s, self.cls, self.g = s, cls, g
        self.knots = {c["connector_id"]: c["at"] for c in s["connectors"] or []}

    def level(self, t):
        for r in self.s["level_rules"] or []:
            a, b = r["between"] or (0, 1)
            if a <= t <= b:
                return r["value"]
        return 0

    def flagged(self, t, what):
        for r in (self.s["road_flags"] or []) + (self.s["rail_flags"] or []):
            a, b = r["between"] or (0, 1)
            if a <= t <= b and what in r["values"]:
                return True
        return False


lines = []
for s in rows("segment"):
    if s["subtype"] == "rail":
        cls = TRAM if s["class"] == "tram" else RAIL
    elif s["class"] in CLASS:
        cls = CLASS[s["class"]]
        if s["subclass"] == "driveway":
            continue
    elif s["subtype"] == "road" and s["subclass"] not in ("sidewalk", "crosswalk", "cycle_crossing"):
        cls = PATH
    else:
        continue
    g = metres(wkb.loads(s["geometry"]))
    if s["subclass"] == "parking_aisle" and s["level_rules"]:
        continue  # floors of a multi-storey car park
    lines.append(Line(s, cls, g))
tree = STRtree([l.g for l in lines])
moves = lambda l: l.cls <= TRAM

# --- Where one passes over the other ----------------------------------------------------------
crossings, level_with = [], []  # (upper line, place along it, lower line, place along it, point)
for i, a in enumerate(lines):
    if a.cls == PATH:
        continue
    for j in tree.query(a.g, predicate="intersects"):
        b = lines[j]
        if j <= i or b.cls == PATH or (not moves(a) and not moves(b)):
            continue
        for p in parts(a.g.intersection(b.g)):
            p = p.centroid
            if not on_map(p):
                continue
            ta, tb = a.g.project(p, normalized=True), b.g.project(p, normalized=True)
            if any(abs(a.knots[k] - ta) * a.g.length < 1 for k in a.knots.keys() & b.knots.keys()):
                continue
            la, lb = a.level(ta), b.level(tb)
            if la == lb:
                if moves(a) and moves(b):
                    level_with.append((a, ta, b, tb))
                continue
            up, low = ((a, ta), (b, tb)) if la > lb else ((b, tb), (a, ta))
            if low[0].cls == RAIL and low[0].flagged(low[1], "is_tunnel"):
                continue  # deep under everything already
            if {up[0].cls, low[0].cls} == {TRAM} or TRAM == low[0].cls and low[0].flagged(low[1], "is_tunnel"):
                continue
            crossings.append((*up, *low, p))
print(len(crossings), "crossings,", len(level_with), "at one level without a junction")

# --- The roads round them, cut into short steps -----------------------------------------------
tunnels = [
    substring(l.g, *(r["between"] or (0, 1)), normalized=True)
    for l in lines if l.cls == TRAM for r in l.s["rail_flags"] or [] if "is_tunnel" in r["values"]
]  # below the ground all the way, also where nothing crosses them
zone = unary_union([c[4].buffer(REACH_M) for c in crossings] + [t.buffer(REACH_M) for t in tunnels])
shapely.prepare(zone)
nodes, index = [], {}  # x, y of each step's end
chains = []  # (line, nodes, places along the line)
at_line = collections.defaultdict(list)


def node(key, p):
    if key not in index:
        index[key] = len(nodes)
        nodes.append((p.x, p.y))
    return index[key]


for n, l in enumerate(lines):
    if not moves(l) or not zone.intersects(l.g):
        continue
    size = l.g.length
    marks = {0.0: ("end", n, 0), 1.0: ("end", n, 1)}
    marks.update({at: ("joint", k) for k, at in l.knots.items()})
    bends = [l.g.project(Point(c), normalized=True) for c in l.g.simplify(0.2).coords[1:-1]]
    ats = sorted(marks)
    for t in bends:
        if min(abs(t - m) for m in ats) * size > 1.5:
            marks[t] = ("bend", n, t)
            ats.append(t)
    ats = sorted(marks)
    ids, places = [], []
    for a, b in zip(ats, ats[1:]):
        k = max(1, math.ceil((b - a) * size / STEP_M))
        for i in range(k):
            t = a + (b - a) * i / k
            ids.append(node(marks[a] if i == 0 else ("step", n, t), l.g.interpolate(t, normalized=True)))
            places.append(t)
    ids.append(node(marks[ats[-1]], l.g.interpolate(1, normalized=True)))
    places.append(1.0)
    chains.append((l, ids, places))
    at_line[id(l)] = (ids, places)
N = len(nodes)
xy = np.array(nodes)
print(N, "steps")


def spot(l, t):
    """The two nodes round a place on a line, and how much each counts."""
    ids, places = at_line[id(l)]
    i = min(max(int(np.searchsorted(places, t)), 1), len(places) - 1)
    f = (t - places[i - 1]) / ((places[i] - places[i - 1]) or 1)
    return [(ids[i - 1], 1 - f), (ids[i], f)]


# --- What is fixed: rails, the far ends, and what the bridges over the Danube carry ------------
fixed = {}
near_edge = ~shapely.contains_xy(zone, xy[:, 0], xy[:, 1])
for i in np.flatnonzero(near_edge):
    fixed[i] = 0.0
asked = [
    (ids[k], W + xy[ids[k]][0] / KX, S + xy[ids[k]][1] / KY, *(xy[ids[k + 1]] - xy[ids[k]]).tolist(), l.cls)
    for l, ids, _ in chains for k in range(len(ids) - 1)
]
if city.data.endswith("bratislava"):
    with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
        json.dump(asked, f)
        f.flush()
        told = subprocess.run(["bun", "tools/osm/bratislava/heights.ts", f.name], capture_output=True, text=True, check=True).stdout
    for i, z in json.loads(told):
        fixed[i] = max(z, fixed.get(i, 0))
danube = {i for i, z in fixed.items() if z > FLAT_M}

# --- What it costs to lift or sink each step ---------------------------------------------------
length = np.zeros(N)
half = np.zeros(N)
for l, ids, _ in chains:
    for a, b in zip(ids, ids[1:]):
        d = math.dist(nodes[a], nodes[b])
        length[a] += d / 2
        length[b] += d / 2
        half[a], half[b] = max(half[a], HALF[l.cls]), max(half[b], HALF[l.cls])
points = shapely.points(xy)
buildings = [g for b in rows("building") if not b["is_underground"] for g in [metres(wkb.loads(b["geometry"]))] if g.intersects(zone)]
house_tree = STRtree(buildings)
water = [g if "Polygon" in g.geom_type else g.buffer(2) for w in rows("water") for g in [metres(wkb.loads(w["geometry"]))] if g.intersects(zone)]
water_tree = STRtree(water)
near = lambda t, r: np.isin(np.arange(N), t.query(points, predicate="dwithin", distance=r)[0])
lift = length * (1 + 1.0 * near(house_tree, 9))
sink = length * (1 + 1.0 * near(house_tree, 4) + 4.0 * near(water_tree, 4))

# --- The smallest change that works -------------------------------------------------------------
cost, rows_, cols_, vals, limit = list(lift) + list(sink), [], [], [], []
extra = 2 * N


def need(terms, most, slack=None):
    """The sum of these heights is at most this much, or else it costs `slack` for each metre more."""
    global extra
    r = len(limit)
    for i, k in terms:
        rows_.extend((r, r)); cols_.extend((i, N + i)); vals.extend((k, -k))
    if slack is not None:
        rows_.append(r); cols_.append(extra); vals.append(-1)
        cost.append(slack)
        extra += 1
    limit.append(most)


def both(terms, most, slack):
    need(terms, most, slack)
    need([(i, -k) for i, k in terms], most, slack)


arms = collections.defaultdict(list)
for l, ids, _ in chains:
    for a, b in zip(ids, ids[1:]):
        if a == b:
            continue
        d = math.dist(nodes[a], nodes[b]) or 0.1
        if not (a in fixed and b in fixed):
            both([(a, 1), (b, -1)], STEEP[l.cls] * d, 400)
        arms[a].append((b, d))
        arms[b].append((a, d))
for i, ends in arms.items():
    # Every way straight through a place is smooth.
    for x in range(len(ends)):
        for y in range(x):
            (a, da), (b, db) = ends[x], ends[y]
            va, vb = xy[a] - xy[i], xy[b] - xy[i]
            if a != b and va @ vb < -0.8 * da * db:
                both([(a, 1 / da), (b, 1 / db), (i, -1 / da - 1 / db)], (da + db) / 2 / CREST_M, 3000)
gaps = []
for up, tu, low, tl, p in crossings:
    terms = ([(i, -k) for i, k in spot(up, tu)] if moves(up) else []) + (spot(low, tl) if moves(low) else [])
    gaps.append(terms)
    need(terms, -CLEAR_M, 1000)
# Crossings the Overture lines do not meet at, added by hand in cities.py: the highest and the
# lowest chain near the place must clear each other where they come closest.
for lon, lat in getattr(city, "flyover_extra", ()):
    p = Point((lon - W) * KX, (lat - S) * KY)
    cands = []
    for l, ids, places in chains:
        d = l.g.distance(p)
        if d < 30:
            q = l.g.project(p, normalized=True)
            cands.append((l.level(q), d, l, q))
    if len(cands) >= 2:
        hi = max(cands, key=lambda c: (c[0], -c[1]))
        lo = min(cands, key=lambda c: (c[0], c[1]))
        if hi[2] is not lo[2] and hi[0] > lo[0]:
            a_pt, b_pt = nearest_points(hi[2].g, lo[2].g)
            if a_pt.distance(b_pt) < 12:
                terms = spot(hi[2], hi[2].g.project(a_pt, normalized=True)) + [(i, -k) for i, k in spot(lo[2], lo[2].g.project(b_pt, normalized=True))]
                gaps.append(terms)
                need(terms, -CLEAR_M - 2.6)  # the drawn crossing can sit a few metres from where the lines come closest
for a, ta, b, tb in level_with:
    if id(a) in at_line and id(b) in at_line:
        both(spot(a, ta) + [(i, -k) for i, k in spot(b, tb)], 0, 100)
# A raised road passes over the houses that stand under it.
plots = {tuple(p["c"]): p for i in tile_ids for p in json.load(open(f"{city.data}/tiles/{i[0]}_{i[1]}.json"))["plots"]} if city.below else {}
for at, roof in city.below:
    house = metres(Polygon(plots[at]["g"]))
    for l, ids, places in chains:
        for i, t in zip(ids, places):
            if l.level(t) > 0 and i not in fixed and house.distance(Point(nodes[i])) < HALF[l.cls] + 0.5:
                need([(i, -1)], -roof - DECK_M, 1000)
# Tunnels on the map are below the ground all the way.
for l, ids, places in chains:
    for i, t in zip(ids, places):
        if l.level(t) < 0 and l.flagged(t, "is_tunnel") and i not in fixed and 0 < t < 1:
            need([(i, 1)], -CLEAR_M, 3 * length[i])
# Roads side by side that share ground share their height too.
stretches = [(c, k) for c in range(len(chains)) for k in range(len(chains[c][1]) - 1)]
segs = shapely.linestrings([[nodes[chains[c][1][k]], nodes[chains[c][1][k + 1]]] for c, k in stretches])
seg_tree = STRtree(segs)
cross_pairs = {frozenset((id(c[0]), id(c[2]))) for c in crossings}
own = [set() for _ in range(N)]
for c, (l, ids, _) in enumerate(chains):
    for i in ids:
        own[i].add(c)
beside = 0
for i, s in zip(*seg_tree.query(points, predicate="dwithin", distance=4.5)):
    c, k = stretches[s]
    l, ids, _ = chains[c]
    if c in own[i] or any(frozenset((id(l), id(chains[o][0]))) in cross_pairs for o in own[i]):
        continue
    if segs[s].distance(points[i]) > half[i] + HALF[l.cls] - 0.5:
        continue
    t = next(iter(own[i]))
    if chains[t][0].level(0.5) != l.level(0.5) and not (own[i] & own[ids[k]] or own[i] & own[ids[k + 1]]):
        continue
    f = segs[s].project(points[i], normalized=True)
    both([(i, 1), (ids[k], f - 1), (ids[k + 1], -f)], 0.1, 8 * length[i])
    beside += 1
print(beside, "places where roads run side by side")

bounds = [(max(0, fixed[i]), max(0, fixed[i])) if i in fixed else (0, 14) for i in range(N)]
bounds += [(0, 0) if i in fixed else (0, 9) for i in range(N)] + [(0, None)] * (extra - 2 * N)
rows_, cols_, vals, limit, cost = map(np.array, (rows_, cols_, vals, limit, cost))
level_ = np.array([b[0] for b in bounds], float)  # what is fixed keeps this, and so does what no rule touches
free = np.array([b[0] != b[1] for b in bounds])
moving = free[cols_]
limit = limit - np.bincount(rows_[~moving], vals[~moving] * level_[cols_[~moving]], len(limit))
rows_, cols_, vals = rows_[moving], cols_[moving], vals[moving]
# Crossings that share no road have nothing to do with each other: each group is solved by itself,
# which takes seconds where all of them at once take many minutes.
R = len(limit)
_, group = connected_components(coo_matrix((np.ones(len(rows_)), (rows_, R + cols_)), shape=(R + extra, R + extra)), directed=False)
order = np.argsort(group[rows_], kind="stable")
groups = np.split(order, np.flatnonzero(np.diff(group[rows_][order])) + 1)
# Most groups are a road that nothing crosses. It stays as it is, because moving it only costs.
groups = [at for at in groups if (limit[rows_[at]] < 0).any()]


def solve(at):
    rs, r = np.unique(rows_[at], return_inverse=True)
    cs, c = np.unique(cols_[at], return_inverse=True)
    A = coo_matrix((vals[at], (r, c)), shape=(len(rs), len(cs))).tocsr()
    found = linprog(cost[cs], A_ub=A, b_ub=limit[rs], bounds=[bounds[i] for i in cs], method="highs-ipm")
    assert found.status == 0, found.message
    return cs, found.x


print("solving", (R, extra), "in", len(groups), "groups, the largest with", max(map(len, groups)), "terms")
with ThreadPoolExecutor(4) as pool:
    for cs, x in pool.map(solve, sorted(groups, key=len, reverse=True)):
        level_[cs] = x
z = level_[:N] - level_[N:2 * N]
short = []
for (up, tu, low, tl, p), terms in zip(crossings, gaps):
    gap = -sum(z[i] * k for i, k in terms)
    if gap < CLEAR_M - 0.4:
        short.append((round(gap, 1), round(p.x / KX + W, 5), round(p.y / KY + S, 5), up.cls, low.cls, (up.s["names"] or {}).get("primary"), (low.s["names"] or {}).get("primary")))
print(len(short), "with too little room:", *sorted(short, key=lambda x: x[0]), sep="\n  ")
steepest = sorted(((abs(z[a] - z[b]) / max(1, math.dist(nodes[a], nodes[b])), l.cls, *np.round(xy[a] / [KX, KY] + [W, S], 5)) for l, ids, _ in chains for a, b in zip(ids, ids[1:]) if math.dist(nodes[a], nodes[b]) > 2), reverse=True)
print("steepest", steepest[:12])
print("up", sum(length[z > FLAT_M]) / 1000, "km, down", sum(length[z < -FLAT_M]) / 1000, "km, highest", z.max(), "deepest", z.min())

# --- What to draw -------------------------------------------------------------------------------
heights = [z[ids] for _, ids, _ in chains]
wide = lambda l, h: HALF[l.cls] + (VERGE_M if h < 0 else 0)
seg_z = np.array([(heights[c][k] + heights[c][k + 1]) / 2 for c, k in stretches])


def under(c, k, mid):
    """Whether something passes below this stretch, so that it has to be a bridge."""
    l, ids, places = chains[c]
    h = seg_z[at_stretch[c, k]]
    if h > 2.5 and l.flagged((places[k] + places[k + 1]) / 2, "is_bridge"):
        return True
    reach = HALF[l.cls] + 3
    if any(seg_z[s] < h - 3 and segs[s].distance(mid) < reach + HALF[chains[stretches[s][0]][0].cls] for s in seg_tree.query(mid.buffer(reach + 4))):
        return True
    if h < 2.5:
        return False
    for j in tree.query(mid.buffer(reach + 2)):
        o = lines[j]
        if not moves(o) and o.g.distance(mid) < reach + HALF[o.cls] and not o.flagged(0.5, "is_tunnel"):
            return True
    return bool(len(water_tree.query(mid, predicate="dwithin", distance=reach)))


at_stretch = {ck: s for s, ck in enumerate(stretches)}
cross_at = STRtree([c[4] for c in crossings])
moved = STRtree([segs[s] for s in np.flatnonzero(abs(seg_z) > 0.5)])
runs, sunk, low_ground, deep, piers = [], [], [], [], []
for c, (l, ids, places) in enumerate(chains):
    h = heights[c]
    keep = []
    for k in range(len(ids) - 1):
        a, b = ids[k], ids[k + 1]
        if a in danube and b in danube or a == b or not on_map(Point((xy[a] + xy[b]) / 2)):
            keep.append(False)
            continue
        off = max(abs(h[k]), abs(h[k + 1])) > 0.015  # less than what the game takes for flat
        # Flat roads near by are listed too, so that whatever drives on them is not taken for being on the other.
        line = segs[at_stretch[c, k]]
        keep.append(off or bool(len(cross_at.query(line, predicate="dwithin", distance=20)) or len(moved.query(line, predicate="dwithin", distance=5))))
    k = 0
    while k < len(keep):
        if not keep[k]:
            k += 1
            continue
        start = k
        while k < len(keep) and keep[k]:
            k += 1
        points_, signs = [ids[start]], []
        for m in range(start, k):
            a, b = xy[ids[m]], xy[ids[m + 1]]
            mid, way = (a + b) / 2, (b - a) / (math.dist(a, b) or 1)
            hm = seg_z[at_stretch[c, m]]
            sign = 0
            if abs(hm) > FLAT_M / 2:
                for bit, side in ((1, 1), (2, -1)):
                    p = Point(mid + np.array([-way[1], way[0]]) * side * (wide(l, hm) - 0.1))
                    for s in seg_tree.query(p, predicate="dwithin", distance=5):
                        o, n = stretches[s]
                        if o == c and abs(n - m) < 3:
                            continue
                        if segs[s].distance(p) < wide(chains[o][0], hm) and abs(seg_z[s] - hm) < 1:
                            sign |= bit
                            break
                if abs(hm) > 1 and under(c, m, Point(mid)):
                    sign |= 4
            points_.append(ids[m + 1])
            signs.append(sign)
            if sign & 4 and hm > 3 and l.cls <= TRAM and all(math.dist(mid, q[:2]) > PIER_GAP_M for q in piers):
                foot = Point(mid).buffer(HALF[l.cls] + 0.5)
                free = not len(house_tree.query(foot, predicate="intersects")) and not len(water_tree.query(foot, predicate="intersects"))
                for j in tree.query(foot.buffer(4)) if free else ():
                    o = lines[j]
                    if o is not l and o.g.distance(foot) < HALF[o.cls] + 0.4 and not (moves(o) and o.level(0.5) == l.level((places[m] + places[m + 1]) / 2) and o.cls != TRAM and o.g.distance(Point(mid)) > HALF[l.cls]):
                        free = False
                        break
                if free:
                    piers.append((*mid, *way, hm, HALF[l.cls]))
            if hm < -FLAT_M / 2:
                piece = segs[at_stretch[c, m]].buffer(wide(l, hm), quad_segs=3)
                # Where the road comes up to the ground the cutting ends straight across it.
                for end, other, h_end in ((m, m + 1, h[m]), (m + 1, m, h[m + 1])):
                    if h_end > -0.3:
                        p, back = xy[ids[end]], xy[ids[end]] - xy[ids[other]]
                        back = back / (np.hypot(*back) or 1) * 9
                        piece = piece.difference(LineString([p, p + back]).buffer(6, cap_style="flat"))
                sunk.append(piece)
                if hm < -RIM_M:
                    low_ground.append(piece)
                t = (places[m] + places[m + 1]) / 2
                if hm < -3.6 and l.level(t) < 0 and l.flagged(t, "is_tunnel"):
                    deep.append(piece)
        # Points on a straight and even stretch say nothing.
        out = [0]
        for m in range(1, len(points_) - 1):
            a, b = out[-1], m + 1
            pa, pb, pm = xy[points_[a]], xy[points_[b]], xy[points_[m]]
            same = signs[m - 1] == signs[m] and all(signs[x] == signs[m] for x in range(a, m))
            straight = LineString([pa, pb]) if math.dist(pa, pb) > 0.01 else None
            if same and straight is not None and all(
                straight.distance(Point(xy[points_[x]])) < 0.12
                and abs(z[points_[a]] + (z[points_[b]] - z[points_[a]]) * straight.project(Point(xy[points_[x]]), normalized=True) - z[points_[x]]) < 0.03
                for x in range(a + 1, m + 1)
            ):
                continue
            out.append(m)
        out.append(len(points_) - 1)
        runs.append((l.cls, [(*xy[points_[m]], z[points_[m]]) for m in out], [signs[m] for m in out[:-1]]))

# Cuttings are open to the sky, except under what crosses them on the ground.
trench = unary_union(sunk)
shapely.prepare(trench)
covers = list(deep) + [g.buffer(0.3) for g in buildings if trench.intersects(g)]
for up, tu, low, tl, p in crossings:
    if moves(low) and id(low) in at_line and sum(z[i] * k for i, k in spot(low, tl)) < -1.5:
        g = up.g.intersection(p.buffer(40))
        if moves(up):
            ids, places = at_line[id(up)]
            flat = [LineString([nodes[a], nodes[b]]) for a, b in zip(ids, ids[1:]) if abs(z[a]) <= FLAT_M and abs(z[b]) <= FLAT_M and a != b]
            g = unary_union(flat).intersection(p.buffer(40))
        covers.append(g.buffer(HALF[up.cls] + 0.9, cap_style="flat"))
low_tree = [(c, k) for (c, k), s in at_stretch.items() if seg_z[s] < -2.6]
low_segs = STRtree([segs[at_stretch[ck]] for ck in low_tree])
for l in lines:
    if l.cls != PATH or not trench.intersects(l.g):
        continue
    for m in low_segs.query(l.g, predicate="intersects"):
        c, k = low_tree[m]
        o = chains[c][0]
        for p in parts(l.g.intersection(segs[at_stretch[c, k]])):
            t, u = l.g.project(p, normalized=True), o.g.project(p, normalized=True)
            joined = any(abs(l.knots[x] - t) * l.g.length < 1 for x in l.knots.keys() & o.knots.keys())
            if not joined and l.level(t) >= o.level(u):
                covers.append(l.g.intersection(p.buffer(25)).buffer(HALF[PATH], cap_style="flat"))
opening = trench.difference(unary_union(covers)).buffer(-0.2, join_style="mitre").buffer(0.2, join_style="mitre")
# A gap in the middle of a tunnel, such as between two carriageways above it, is no way in: cover it.
way_out = STRtree([segs[s] for s in np.flatnonzero((seg_z < -0.3) & (seg_z > -1.5))])
opening = unary_union([
    p.simplify(0.05) for p in parts(opening)
    if p.geom_type == "Polygon" and p.area > 8 and (p.area > GAP_M2 or len(way_out.query(p, predicate="intersects")))
])
print(len(parts(opening)), "cuttings,", round(opening.area), "m2;", len(runs), "roads")

lonlat = lambda x, y: (round((x / KX + W) * 1e6), round((y / KY + S) * 1e6))


def steps(pts):
    """The first point, then the steps from one to the next."""
    out = list(pts[0])
    for a, b in zip(pts, pts[1:]):
        out += [q - p for p, q in zip(a, b)]
    return out


ground = opening.buffer(MASK_M, quad_segs=2).union(trench.buffer(HIDE_M, quad_segs=2)).simplify(1).difference(opening)
masks = []
x0, y0, x1, y1 = ground.bounds if not ground.is_empty else (0, 0, 0, 0)
for col in range(math.floor(x0 / TW), math.floor(x1 / TW) + 1):
    for row in range(math.floor(y0 / TH), math.floor(y1 / TH) + 1):
        for g in parts(ground.intersection(box(col * TW, row * TH, (col + 1) * TW, (row + 1) * TH))):
            if g.geom_type == "Polygon" and g.area > 0.01:
                masks.append([steps([lonlat(*p) for p in ring.coords[:-1]]) for ring in (g.exterior, *g.interiors)])
inner = trench.buffer(-0.15)
mouths = [
    steps([lonlat(*p) for p in g.coords])
    for o in parts(opening) for ring in ((o.exterior, *o.interiors) if not o.is_empty else ())
    for g in parts(ring.intersection(inner)) if g.geom_type == "LineString" and g.length > 0.5
]
rims = [
    steps([lonlat(*p) for p in g.coords])
    for o in parts(opening) for ring in ((o.exterior, *o.interiors) if not o.is_empty else ())
    for g in parts(shapely.line_merge(ring.difference(inner).intersection(unary_union(low_ground).buffer(0.3))))
    if g.geom_type == "LineString" and g.length > 1
]
data = {
    # class, then for each stretch its signs: 1 no edge on the left, 2 none on the right, 4 a bridge
    "roads": [[cls, "".join(map(str, signs)), *steps([(*lonlat(x, y), round(h * 100)) for x, y, h in pts])] for cls, pts, signs in runs],
    "masks": masks,
    "mouths": mouths,
    "rims": rims,
    # where, which way the road goes, its height in centimetres and half its width in decimetres
    "piers": [[*lonlat(x, y), round(math.degrees(math.atan2(uy, ux))), round(h * 100), round(w * 10)] for x, y, ux, uy, h, w in piers],
}
with open(f"{city.data}/flyovers.json", "w") as f:
    json.dump(data, f, separators=(",", ":"))
    print(f.tell() // 1000, "kB:", *(f"{k} {len(json.dumps(v, separators=(',', ':'))) // 1000}" for k, v in data.items()))
