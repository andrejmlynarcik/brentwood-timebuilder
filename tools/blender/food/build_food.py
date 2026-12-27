"""Drive-thru restaurants of both cities, and the bakery at Budatínska 36 in Petržalka.

    pip install bpy shapely
    python tools/blender/food/build_food.py OUT [plot id ...] [--render]
Then, for each file: gltf-transform optimize IN public/models/<name>.glb --compress meshopt
Run it from the root of the repository. sites.json says what stands on which plot; Brentwood's files
are called ft_<id>.glb and Bratislava's ba_<id>.glb, as the rest of that city's are.
A restaurant is drawn from its outline on the map in the usual style of its chain. The map also has
the lane round it: the pay and collect windows go on a wall beside the lane, and the menu board,
the height bar and the tall sign stand where they are clear of it. No photos of these buildings were
seen, so the looks are typical of the chain and not copies. Brands are shown by colours and name,
never by a logo. The origin is the middle of the plot (its `c`), x east and y north.
"""
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "petrol"))
import build_petrol as petrol  # noqa: E402
from build_petrol import HALF_ROAD, Station, axes, corners, largest, rgb  # noqa: E402

KY = 110540
CITIES = {  # tiles, metres per degree of longitude, file prefix
    "brentwood": ("public/data/tiles", 69200, "ft"),
    "bratislava": ("public/data/bratislava/tiles", 74280, "ba"),
}
# Walls, cladding, band round the top, stripe, letters, awnings, and the name shown.
BRANDS = {
    "mcdonalds": ("4b4f4a", "8a6a48", "2f3331", "f2b632", "ffffff", "f2b632", "McDonald's"),
    "kfc": ("e9e4da", "a3182a", "a3182a", "f4f1ea", "ffffff", "a3182a", "KFC"),
    "burgerking": ("5a3a2a", "b98a5a", "3a2419", "e8742a", "f6e6cd", "d23a26", "BURGER KING"),
    "relaxx": ("d9dcde", "9aa2a8", "a3182a", "f4f1ea", "ffffff", "a3182a", "KFC"),
    "bakery": ("ead9b4", "c98f4a", "8a4b22", "e2b04a", "fff3d6", "8a4b22", "PETRŽALSKÁ PEKÁREŇ"),
    "hall": ("d8d3c6", "b9b3a4", "8a4b22", "e2b04a", "8a4b22", "8a4b22", "PEKÁREŇ PETRŽALKA"),
}
FLAT = {
    "Apron": "a7a69f", "Kerb": "c9c7be", "Roof": "b8b8b2", "Steel": "b9bec2", "Dark": "24282c", "Glass": "55707f",
    "Board": "1d2124", "Menu": "fff0c8", "Plant": "5d8a4a", "Wood": "9a7448", "Door": "8d9599", "White": "f1f0ea",
}
GLOW = {"Letters": 0.45, "Menu": 0.7, "Glass": 0.16, "Stripe": 0.25}


class Food(Station):
    def __init__(self, brand):
        wall, clad, edge, stripe, letters, awning, self.word = BRANDS[brand]
        mats = {**FLAT, "Wall": wall, "Clad": clad, "Edge": edge, "Stripe": stripe, "Letters": letters, "Awning": awning}
        petrol.Model.__init__(self, {k: rgb(v, 0.3 if k == "Glass" else 0.8) for k, v in mats.items()})

    def glazing(self, w, s0, s1, z0, z1, step=1.9):
        n = max(1, round((s1 - s0) / step))
        each = (s1 - s0) / n
        w.rect("Dark", s0, s1, z0, z1, 0, 0.05)
        for i in range(n):
            w.rect("Glass", s0 + i * each + 0.06, s0 + (i + 1) * each - 0.06, z0 + 0.08, z1 - 0.08, 0.05, 0.08)

    def flat_top(self, ring, z):
        for t in constrained_delaunay_triangles(Polygon(ring)).geoms:
            self.prism("Roof", list(t.exterior.coords)[:3], z - 0.4, z - 0.3)
        poly = Polygon(ring).buffer(-1.4, join_style="mitre")
        c, u, long, _ = axes(Polygon(ring))
        for k, (a, b, h) in enumerate(((2.6, 1.7, 1.2), (1.5, 1.5, 0.9), (3.2, 1.2, 0.8))):
            p = c + u * long * (-0.26 + k * 0.24)
            if poly.contains(Point(p).buffer(1.2)):
                self.block("Steel", p, u, a, b, z - 0.3, z - 0.3 + h)
                self.block("Dark", p, u, a * 0.6, b * 0.6, z - 0.3 + h, z - 0.2 + h)

    def hatch(self, w, s):
        """A window that food is handed out of, under an awning."""
        w.rect("Clad", s - 1.3, s + 1.3, 0, 3.0, 0, 0.35)
        w.rect("Dark", s - 0.95, s + 0.95, 1.0, 2.35, 0.35, 0.4)
        w.rect("Glass", s - 0.85, s + 0.85, 1.1, 2.25, 0.4, 0.43)
        w.rect("Steel", s - 1.0, s + 1.0, 0.88, 1.0, 0.35, 0.6)
        w.rect("Awning", s - 1.45, s + 1.45, 2.6, 2.85, 0, 1.0)

    def restaurant(self, poly, high, lanes, park):
        ring = corners(poly)
        z = max(4.4, min(high, 7.2))
        two = z > 5.8
        self.prism("Wall", ring, 0, z - 0.4)
        self.ring("Edge", ring, -0.12, 0.25, z - 1.3, z)
        self.ring("Stripe", ring, -0.16, 0, z - 1.42, z - 1.3)
        self.flat_top(ring, z)
        walls = self.sides(ring, 2.5)
        # The wall that the lane runs along, not the way in, has the windows of the drive-thru.
        far = lambda w: lanes.distance(Point(w.p(w.len / 2, 0, 0)[:2])) if not lanes.is_empty else 9
        long = [w for w in walls if w.len > 8] or walls[:2]
        lane_wall = min(long, key=lambda w: far(w) - min(w.len, 20) / 6)
        front = max((w for w in long if w is not lane_wall), default=lane_wall, key=lambda w: park.distance(Point(w.p(w.len / 2, 0, 1)[:2])) * -1 + w.len / 5 if park else w.len)
        for w in walls:
            if w is lane_wall:
                w.rect("Clad", 0.2, w.len - 0.2, 0.1, z - 1.45, 0, 0.05)
                self.hatch(w, w.len * 0.3)
                if w.len > 9:
                    self.hatch(w, w.len * 0.66)
                self.text(w, w.len * 0.48, z - 1.12, 0.62, "DRIVE-THRU" if self.city == "brentwood" else "DRIVE", d=0.14, most=w.len * 0.6)
                continue
            if w.len > 4:
                self.glazing(w, 0.6, w.len - 0.6 if w.len < 9 else w.len * 0.72, 0.35, 2.95)
                if w.len >= 9:
                    w.rect("Clad", w.len * 0.74, w.len - 0.15, 0.1, z - 1.45, 0, 0.1)
                if two:
                    self.glazing(w, 0.6, w.len - 0.6, 3.6, z - 1.7)
            if w is front:
                s = w.len * 0.36
                w.rect("Clad", s - 2.0, s + 2.0, 2.75, 3.1, 0, 1.6)
                w.rect("Dark", s - 1.1, s + 1.1, 0.05, 2.6, 0, 0.12)
                for k in (-0.52, 0.52):
                    w.rect("Glass", s + k - 0.46, s + k + 0.46, 0.15, 2.5, 0.12, 0.15)
            if w.len > 5:
                self.text(w, w.len / 2, z - 1.12, 0.78, self.word, d=0.14, most=w.len * 0.75)

    def lane_things(self, spots, high_bar):
        """The lit menu board with its speaker, and the bar that stops tall vans."""
        for p, u in spots[:2]:
            v = Vector((-u.y, u.x))
            self.block("Kerb", p, u, 3.2, 0.9, 0, 0.15)
            self.block("Board", p, u, 2.9, 0.25, 0.75, 2.5)
            for k in (-1.0, 1.0):
                self.block("Steel", p + u * k, u, 0.14, 0.14, 0.15, 0.8)
            for side in (1, -1):
                for k in (-0.92, 0, 0.92):
                    self.block("Menu", p + v * side * 0.14 + u * k, u, 0.8, 0.04, 0.95, 2.3)
        if high_bar:
            p, u = high_bar
            self.block("Stripe", p, u, 0.2, 0.2, 0, 3.0)
            self.block("Stripe", p + u * 1.6, u, 3.2, 0.14, 2.75, 3.0)

    def tall_sign(self, p, u, high=8.5):
        v = Vector((-u.y, u.x))
        self.block("Kerb", p, u, 1.6, 1.0, 0, 0.2)
        self.block("Steel", p, u, 0.45, 0.35, 0.2, high)
        self.block("Edge", p, u, 3.0, 0.5, high - 2.4, high)
        self.block("Stripe", p, u, 3.0, 0.52, high - 2.65, high - 2.4)
        self.block("Board", p, u, 2.4, 0.42, high - 3.9, high - 2.85)
        for side in (1, -1):
            o = p + v * side * 0.26
            w = self.wall(tuple(o + u * side * 1.5), tuple(o - u * side * 1.5))
            self.text(w, 1.5, high - 1.6, 0.8, self.word, d=0.03, most=2.7)
            self.text(w, 1.5, high - 3.55, 0.42, "DRIVE-THRU" if self.city == "brentwood" else "DRIVE", d=0.0, most=2.1)

    def tables(self, places):
        for p in places:
            u = Vector((1, 0))
            self.block("Wood", p, u, 1.5, 0.8, 0.68, 0.76)
            for k in (-0.75, 0.75):
                self.block("Wood", p + Vector((0, k)), u, 1.5, 0.3, 0.4, 0.47)
            self.block("Steel", p, u, 0.08, 0.08, 0, 2.4)
            self.cone("Awning", [(*q, 2.2) for q in self.ngon(8, 1.35, p.x, p.y)], (p.x, p.y, 2.75))

    # ------------------------------------------------------------ the bigger ones
    def leisure(self, poly, high):
        """Relaxx: a long glass and metal sports centre, with the restaurant under its east end."""
        ring = corners(poly)
        self.prism("Wall", ring, 0, high - 0.3)
        self.ring("Clad", ring, -0.1, 0.3, high - 0.9, high + 0.5)
        self.prism("Roof", self.inset(ring, 0.3), high - 0.3, high - 0.1)
        c, u, long, _ = axes(poly)
        for k in (-0.35, -0.12, 0.1, 0.33):
            self.block("Steel", c + u * long * k, u, 4.5, 2.4, high - 0.1, high + 1.6)
        east = max(p[0] for p in ring) - 24
        for w in self.sides(ring, 3):
            at = lambda s: w.p(s, 0, 0)[0]
            for k, z in enumerate((4.7, 8.0, 11.3, 14.4)):
                if z + 2.2 < high:
                    self.glazing(w, 0.5, w.len - 0.5, z, z + 2.1, 2.6)
            # Where along the wall the restaurant begins and ends.
            inside = [s for s in (i * w.len / 60 for i in range(61)) if at(s) > east]
            if inside and inside[-1] - inside[0] > 4:
                a, b = max(0.1, inside[0]), min(w.len - 0.1, inside[-1])
                w.rect("Edge", a, b, 3.35, 4.5, 0, 0.3)
                w.rect("Stripe", a, b, 3.2, 3.35, 0, 0.34)
                self.text(w, (a + b) / 2, 3.55, 0.75, "KFC   DRIVE", d=0.32, most=(b - a) * 0.8)
                if w.n.x > 0.7:
                    w.rect("Edge", a, b, 0, 3.2, 0, 0.06)
                    self.hatch(w, w.len / 2)
                else:
                    self.glazing(w, a + 0.4, b - 0.4, 0.3, 3.1)
            if inside and inside[0] < 0.2 and inside[-1] > w.len - 0.2:
                continue
            free = [s for s in (i * w.len / 60 for i in range(61)) if at(s) <= east]
            if len(free) > 8:
                self.glazing(w, free[0] + 0.5, free[-1] - 0.5, 0.3, 3.6, 2.6)
                if w.len > 40:
                    w.rect("Edge", (free[0] + free[-1]) / 2 - 7, (free[0] + free[-1]) / 2 + 7, high - 3.6, high - 0.9, 0, 0.25)
                    self.text(w, (free[0] + free[-1]) / 2, high - 3.0, 1.5, "RELAXX", d=0.27, most=12)

    def bakery(self, poly, high):
        """The two-storey front of the bakery, with its shop at the near end."""
        ring = corners(poly)
        self.prism("Wall", ring, 0, high - 0.3)
        self.ring("Edge", ring, -0.15, 0.3, high - 0.75, high + 0.25)
        self.flat_top(ring, high + 0.1)
        walls = self.sides(ring, 2.5)
        south = max((w for w in walls if w.len > 4), key=lambda w: w.len * max(0.05, -w.n.y))
        for w in walls:
            w.rect("Clad", 0, w.len, 0, 0.5, 0, 0.06)
            n = max(1, round((w.len - 0.8) / 3.0))
            step = (w.len - 0.8) / n
            for i in range(n):
                s = 0.4 + (i + 0.5) * step
                w.window(s, min(2.0, step - 0.5), 4.5, 6.0, glass="Glass", frame="White", trim="Clad", cols=2, rows=1)
                if w is not south:
                    w.window(s, min(2.0, step - 0.5), 1.2, 2.8, glass="Glass", frame="White", trim="Clad", cols=2, rows=1)
        w = south
        # The shop: wide windows with loaves on the shelves, under a brown awning and the name.
        self.glazing(w, 0.6, w.len - 0.6, 0.5, 2.9)
        for i in range(max(2, int((w.len - 3) / 1.4))):
            s = 1.4 + i * 1.4
            if s < w.len - 1.2:
                w.rect("Clad", s - 0.4, s + 0.4, 1.0, 1.25, 0.08, 0.14)
                w.rect("Stripe", s - 0.4, s + 0.4, 1.7, 1.95, 0.08, 0.14)
        stripes = max(4, round(w.len / 1.1))
        for i in range(stripes):
            a, b = i * w.len / stripes, (i + 1) * w.len / stripes
            pts = [(a, 3.35), (b, 3.35), (b, 3.5), (a, 3.5)]
            w.poly("Awning" if i % 2 else "White", pts, 0, 1.5)
        w.rect("Edge", 0.3, w.len - 0.3, 3.55, 4.4, 0, 0.2)
        s = w.len / 2
        w.rect("Dark", s - 1.0, s + 1.0, 0.05, 2.7, 0.08, 0.16)
        w.rect("Glass", s - 0.85, s + 0.85, 0.15, 2.55, 0.16, 0.18)
        self.text(w, w.len / 2, 3.68, 0.6, self.word, d=0.22, most=w.len - 1.2)
        # The name again in tall letters on the roof, to be read from the main road.
        c, u, long, _ = axes(poly)
        if u.dot(w.a) < 0:
            u = -u
        n = Vector((w.n.x, w.n.y))
        o = c + n * 2
        span = min(long * 0.62, 26)
        sign = self.wall(tuple(o - u * span / 2), tuple(o + u * span / 2))
        for k in range(8):
            self.block("Steel", o + u * span * (k / 7 - 0.5), u, 0.12, 0.12, high - 0.3, high + 1.9)
        sign.rect("Edge", 0, span, high + 0.45, high + 2.3, -0.12, 0.05)
        self.text(sign, span / 2, high + 0.85, 1.1, self.word, d=0.08, most=span - 1)

    def hall(self, poly, high, front):
        """The bakehouse: a big plain hall with loading doors, rooflights, flour silos and flues."""
        ring = corners(poly)
        self.prism("Wall", ring, 0, high - 0.3)
        self.ring("Edge", ring, -0.1, 0.3, high - 0.6, high + 0.3)
        self.prism("Roof", self.inset(ring, 0.3), high - 0.3, high - 0.15)
        inner = poly.buffer(-4, join_style="mitre")
        c, u, long, wide = axes(poly)
        v = Vector((-u.y, u.x))
        for i in range(int(long / 9)):
            for j in range(int(wide / 11)):
                p = c + u * ((i + 0.5) * 9 - long / 2) + v * ((j + 0.5) * 11 - wide / 2)
                if inner.contains(Point(p).buffer(3)):
                    if (i * 3 + j) % 7 == 3:
                        self.block("Steel", p, u, 2.4, 2.0, high - 0.15, high + 1.3)
                    else:
                        self.block("White", p, u, 4.2, 2.0, high - 0.15, high + 0.25)
                        self.block("Glass", p, u, 3.9, 1.7, high + 0.25, high + 0.32)
        silo = c + v * wide * 0.12
        for i in range(4):  # flour silos, standing through the roof
            p = silo + u * (i - 1.5) * 3.4
            if inner.contains(Point(p).buffer(1.4)):
                self.prism("White", self.ngon(14, 1.5, p.x, p.y), high - 0.3, high + 6.5)
                self.cone("Steel", [(*q, high + 6.5) for q in self.ngon(14, 1.55, p.x, p.y)], (p.x, p.y, high + 7.5))
                self.prism("Stripe", self.ngon(14, 1.53, p.x, p.y), high + 4.8, high + 5.3)
        for k in (-0.2, -0.12, -0.04):  # flues of the ovens
            p = c + u * long * k - v * wide * 0.2
            self.prism("Steel", self.ngon(10, 0.45, p.x, p.y), high - 0.3, high + 4)
        for w in self.sides(ring, 6):
            if Point(w.p(w.len / 2, 0, 3)[:2]).within(front.buffer(2)):
                continue
            w.rect("Clad", 0, w.len, 0, 0.6, 0, 0.05)
            n = int((w.len - 3) / 6)
            for i in range(n):
                s = w.len / 2 + (i - (n - 1) / 2) * 6
                if Point(w.p(s, 0, 2)[:2]).within(front.buffer(1)):
                    continue
                w.rect("Door", s - 1.6, s + 1.6, 0.9, 4.2, 0, 0.12)
                for z in (1.7, 2.5, 3.3):
                    w.rect("Dark", s - 1.6, s + 1.6, z, z + 0.05, 0.12, 0.14)
                w.rect("Awning", s - 1.9, s + 1.9, 4.4, 4.6, 0, 1.2)
            if w.len > 30:
                self.text(w, w.len / 2, 5.0, 1.1, self.word, d=0.06, most=w.len * 0.5)


def beside(building, lane, taken, reach, clear):
    """Places next to the lane, out of its way, with the direction of the lane there."""
    out = []
    lines = getattr(lane, "geoms", [lane])
    for l in lines:
        for i in range(int(l.length / 1.5)):
            p, q = l.interpolate(i * 1.5), l.interpolate(i * 1.5 + 0.5)
            u = Vector((q.x - p.x, q.y - p.y))
            if u.length < 0.1 or building.distance(p) > reach:
                continue
            u.normalize()
            for side in (1, -1):
                at = Vector((p.x, p.y)) + Vector((-u.y, u.x)) * side * clear
                pad = LineString([tuple(at - u * 1.6), tuple(at + u * 1.6)]).buffer(0.45)
                if not pad.intersects(taken):
                    out.append((at, u))
    return out


def main(argv):
    out = argv[0]
    sites = json.load(open(f"{HERE}/sites.json"))
    picked = [a for a in argv[1:] if not a.startswith("--")] or list(sites)
    data = {}
    for city, (folder, kx, prefix) in CITIES.items():
        plots, roads = {}, []
        for f in glob.glob(f"{folder}/*_*.json"):
            d = json.load(open(f))
            plots.update({p["id"]: p for p in d["plots"] if p["k"] != "park"})
            roads += [(r[0], r[1]) for r in d["roads"]]
        data[city] = plots, roads
    for key in picked:
        s = sites[key]
        folder, kx, prefix = CITIES[s["city"]]
        plots, roads = data[s["city"]]
        plot = plots[int(key)]
        lon, lat = plot["c"]
        near = lambda q: abs(q[0] - lon) < 0.0016 and abs(q[1] - lat) < 0.001
        m = lambda q: ((q[0] - lon) * kx, (q[1] - lat) * KY)
        shape = lambda p: Polygon([m(q) for q in p["g"]]).buffer(0)
        poly = largest(shape(plot)).simplify(0.2)
        others = [shape(p) for p in plots.values() if near(p["c"]) and p["id"] != plot["id"]]
        here = box(-75, -75, 75, 75)
        lines = [(c, LineString([m(q) for q in l]).intersection(here)) for c, l in roads if any(near(q) for q in l)]
        lines = [(c, l) for c, l in lines if not l.is_empty]
        lanes = unary_union([l for c, l in lines if c == 2 and l.distance(poly) < 8])
        through = unary_union([l for c, l in lines if c < 2])
        wide = unary_union([l.buffer(HALF_ROAD.get(c, 1.2)) for c, l in lines])

        bpy.ops.wm.read_factory_settings(use_empty=True)
        h = Food(s["brand"])
        h.city = s["city"]
        kind = s.get("kind", "restaurant")
        spots, sign = [], None
        if kind == "restaurant":
            taken = unary_union([poly.buffer(1.0), wide, *[o.buffer(0.3) for o in others]])
            h.restaurant(poly, plot["h"], lanes, through)
            board = beside(poly, lanes, taken, 9, 3.4) if not lanes.is_empty else []
            if board:
                spots = [board[0]]
                spots += [b for b in board if (b[0] - board[0][0]).length > 7][:1]
            used = unary_union([taken, *[Point(tuple(p)).buffer(2.2) for p, _ in spots]])
            bars = [b for b in beside(poly, lanes, used, 12, 3.2) if all((b[0] - p).length > 9 for p, _ in spots)] if spots else []
            bar = None
            if bars:
                p, u = bars[-1]
                q = min((g.interpolate(g.project(Point(tuple(p)))) for g in getattr(lanes, "geoms", [lanes])), key=lambda g: g.distance(Point(tuple(p))))
                bar = p, (Vector((q.x, q.y)) - p).normalized()
                used = used.union(LineString([tuple(p), (q.x, q.y)]).buffer(1))
            h.lane_things(spots, bar)
            walls = [*others, used]
            sign = petrol.sign_spot(poly, poly, [w for w in others], used, through if not through.is_empty else None)
            if sign:
                h.tall_sign(*sign)
                used = used.union(Point(tuple(sign[0])).buffer(2.5))
            free = []
            for i in range(60):
                q = poly.buffer(3.0).exterior.interpolate(i / 60, normalized=True)
                if not q.buffer(1.4).intersects(used) and all((Vector((q.x, q.y)) - t).length > 3.4 for t in free):
                    free.append(Vector((q.x, q.y)))
            h.tables(free[:4])
        elif kind == "leisure":
            h.leisure(poly, plot["h"])
        elif kind == "bakery":
            h.bakery(poly, plot["h"])
        else:
            h.hall(poly, plot["h"], shape(plots[s["front"]]))
        for f in [f for f in h.bm.faces if f.calc_area() < 1e-6]:
            h.bm.faces.remove(f)
        name = f"{prefix}_{key}"
        ob = h.finish(name, "FD_", (lat, lon))
        for mat in ob.data.materials:
            glow = GLOW.get(mat.name[3:])
            if glow:
                b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
                b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
                b.inputs["Emission Strength"].default_value = glow
        ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{out}/{name}.glb", export_format="GLB", use_selection=True)
        print("FOOD", key, s["brand"], kind, len(spots), "boards", "sign" if sign else "no sign")
        if "--render" in argv:
            petrol.render(ob, f"{out}/{key}.png", max(ob.dimensions.x, ob.dimensions.y) * 0.85)


if __name__ == "__main__":
    main(sys.argv[1:])
