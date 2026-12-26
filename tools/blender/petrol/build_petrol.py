"""Petrol stations: one model per forecourt, from its outline in the map and its brand's colours.

    pip install bpy shapely
    python tools/blender/petrol/build_petrol.py OUT [plot id ...] [--render]
Then, for each file: gltf-transform optimize IN public/models/pt_<id>.glb --compress meshopt
Run it from the root of the repository. stations.json says which plots are stations:
  shop   the outline also holds the shop, on this side (compass bearing) from this share of the way
  roof   a pitched canopy, in slate or tile; solar puts panels on a flat one
The forecourt's price sign stands beside the canopy, where it is clear of roads and buildings and
nearest to a road for through traffic. Brands are shown by colours and name, never by a logo.
The origin is the middle of the plot (its `c`), x east and y north.
"""
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely import STRtree
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from lowpoly import Model  # noqa: E402

KX, KY = 69200, 110540  # metres per degree, as in src/game/traffic.ts
CLEAR = 4.7  # height under the canopy
DEEP = 1.35  # of the coloured edge
HALF_ROAD = {0: 5.5, 1: 3.8, 2: 2.6, 3: 1.2}

# Edge, stripe along its foot, letters, and the name shown.
BRANDS = {
    "esso": ("f4f4f2", "1b4fa0", "d4202c", "Esso"),
    "bp": ("1c8a3c", "f5d21a", "ffffff", "bp"),
    "shell": ("fbce07", "d8232a", "d8232a", "Shell"),
    "texaco": ("26282b", "d9222a", "ffffff", "TEXACO"),
    "tesco": ("1a4e9b", "e0242c", "ffffff", "TESCO"),
    "sainsburys": ("ee7a10", "8a2f12", "ffffff", "Sainsbury's"),
    "gulf": ("f26a1b", "1d3f8f", "1d3f8f", "Gulf"),
    "toomey": ("2c5f8a", "e6e8ea", "ffffff", "Toomey"),
    "eg": ("22313f", "7bbf3a", "ffffff", "EG On the Move"),
}
FLAT = {
    "Apron": "a7a69f", "Kerb": "c9c7be", "Roof": "dcdcd8", "Rib": "c3c4c0", "Under": "fbfaf2", "Steel": "b9bec2",
    "Pump": "eceeee", "Dark": "24282c", "Digits": "ffe9a8", "Glass": "6b8798", "Wall": "e4e0d6", "Brick": "a9664b",
    "Slate": "5f666f", "Tile": "8a5540", "Solar": "26344d", "Bin": "3f6b4a", "Red": "c8323a",
}
GLOW = {"Under": 0.45, "Edge": 0.25, "Letters": 0.35, "Digits": 0.7, "Glass": 0.12, "Stripe": 0.25}


def rgb(h, rough=0.8, metal=0.0):
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c), rough, metal


def corners(poly):
    """The outline anticlockwise, without the closing point and points along a straight side."""
    p = orient(poly.simplify(0.25)).exterior.coords[:-1]
    keep = []
    for i, b in enumerate(p):
        a, c = p[i - 1], p[(i + 1) % len(p)]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 0.15:
            keep.append(b)
    return keep


def largest(g):
    return max(getattr(g, "geoms", [g]), key=lambda p: p.area)


def axes(poly):
    """The tightest rectangle round a shape: its middle, the long direction, length and width."""
    r = corners(poly.minimum_rotated_rectangle)
    a, b = Vector(r[1]) - Vector(r[0]), Vector(r[2]) - Vector(r[1])
    long, wide = (a, b) if a.length >= b.length else (b, a)
    c = poly.minimum_rotated_rectangle.centroid
    return Vector((c.x, c.y)), long.normalized(), long.length, wide.length


def split(poly, shop):
    """Canopy and shop, cut across the rectangle's direction nearest to the given bearing."""
    _, u, _, _ = axes(poly)
    want = Vector((math.sin(math.radians(shop["bearing"])), math.cos(math.radians(shop["bearing"]))))
    d = max((u, -u, Vector((-u.y, u.x)), Vector((u.y, -u.x))), key=lambda v: v.dot(want))
    along = [Vector(p).dot(d) for p in poly.exterior.coords]
    at = min(along) + (max(along) - min(along)) * shop["from"]
    n = Vector((-d.y, d.x))
    far = [d * at + n * 200, d * at - n * 200, d * (at + 200) - n * 200, d * (at + 200) + n * 200]
    half = Polygon([tuple(p) for p in far])
    return largest(poly.difference(half)), largest(poly.intersection(half))


class Station(Model):
    def __init__(self, brand):
        edge, stripe, letters, self.word = BRANDS[brand]
        mats = {**FLAT, "Edge": edge, "Stripe": stripe, "Letters": letters}
        super().__init__({k: rgb(v, 0.3 if k in ("Glass", "Solar") else 0.8) for k, v in mats.items()})

    def text(self, wall, s, z, h, word, mat="Letters", d=0.1, most=None):
        """Flat lettering on a wall, centred on s, with its foot at z."""
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.resolution_u, cu.align_x = word, h * 1.4, 1, "CENTER"
        cu.offset = h * 0.045  # bolder, to be read from the game's height
        ob = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(ob)
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        xs = [v.co.x for v in me.vertices]
        k = min(1, most / (max(xs) - min(xs))) if most else 1
        vs = [self.bm.verts.new(wall.p(s + v.co.x * k, z + v.co.y * k, d)) for v in me.vertices]
        n = Vector((wall.n.x, wall.n.y, 0))
        for p in me.polygons:
            f = self.bm.faces.new([vs[i] for i in p.vertices])
            f.normal_update()
            if f.normal.dot(n) < 0:
                f.normal_flip()
            f.material_index = self.names.index(mat)
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.curves.remove(cu)

    def block(self, mat, at, u, long, wide, z0, z1):
        """A box standing at a point, turned to u."""
        v = Vector((-u.y, u.x))
        c = Vector(at)
        q = [c + u * (i * long / 2) + v * (j * wide / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.prism(mat, [tuple(p) for p in q], z0, z1)

    def sides(self, ring, least):
        """The walls of an outline, longest first."""
        w = [self.wall(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
        return sorted((x for x in w if x.len >= least), key=lambda x: -x.len)

    def pump(self, at, u):
        v = Vector((-u.y, u.x))
        self.block("Kerb", at, u, 4.4, 1.3, 0.05, 0.22)
        for s in (-1.1, 1.1):
            p = Vector(at) + u * s
            self.block("Pump", p, u, 1.0, 0.62, 0.22, 1.75)
            self.block("Edge", p, u, 1.06, 0.68, 1.75, 2.1)
            for side in (1, -1):
                self.block("Dark", p + v * side * 0.32, u, 0.7, 0.06, 1.1, 1.6)
            self.block("Stripe", p, u, 1.03, 0.65, 0.22, 0.5)
        self.block("Bin", Vector(at) + u * 1.95, u, 0.4, 0.4, 0.22, 1.1)

    def canopy(self, poly, spots, u, roof, solar):
        ring = corners(poly)
        top = CLEAR + DEEP
        self.prism("Under", self.inset(ring, 0.12), CLEAR, CLEAR + 0.1)
        self.prism("Edge", ring, CLEAR + 0.3, top)
        self.ring("Stripe", ring, -0.05, 0.3, CLEAR, CLEAR + 0.3)
        c, a, long, wide = axes(poly)
        if roof:
            self.gables(poly, c, a, long, wide, top, "Slate" if roof == "slate" else "Tile")
        else:
            self.ring("Edge", ring, 0, 0.25, top, top + 0.18)
            self.prism("Roof", self.inset(ring, 0.25), top, top + 0.06)
            b = Vector((-a.y, a.x))
            inner = poly.buffer(-0.6, join_style="mitre")
            for i in range(1, max(2, round(long / 5))):
                line = c + a * (i * long / max(2, round(long / 5)) - long / 2)
                cut = LineString([tuple(line - b * 60), tuple(line + b * 60)]).buffer(0.09, cap_style="flat").intersection(inner)
                for g in getattr(cut, "geoms", [cut]):
                    if g.area > 0.3:
                        self.prism("Rib", corners(g), top + 0.06, top + 0.14)
            if solar:
                n, m = max(1, int((long - 2) / 2.2)), max(1, int((wide - 2) / 3.6))
                for i in range(n):
                    for j in range(m):
                        p = c + a * ((i - (n - 1) / 2) * 2.2) + b * ((j - (m - 1) / 2) * 3.6)
                        if inner.contains(Point(p).buffer(1.6)):
                            self.block("Solar", p, a, 1.9, 3.3, top + 0.16, top + 0.24)
        for p in spots:
            self.block("Steel", p, u, 0.34, 0.34, 0.05, CLEAR)
            self.pump(p, u)
        for w in self.sides(ring, 7)[:4]:
            self.text(w, w.len / 2, CLEAR + 0.48, 0.72, self.word, most=w.len * 0.7, d=0.06)

    def gables(self, poly, c, a, long, wide, z, mat, rise=2.2):
        """Pitched roofs side by side, their ridges across the long way, or one along it."""
        n = max(1, round(long / 9)) if mat == "Tile" else 1
        b = Vector((-a.y, a.x))
        if n == 1 and mat == "Slate":
            a, b, long, wide = b, -a, wide, long
        half = long / n / 2
        for i in range(n):
            mid = (i + 0.5) * long / n - long / 2
            for side in (-1, 1):  # each slope, cut to the outline
                strip = [c + a * (mid + s * half) + b * e * (wide + 5) for s, e in ((0, -1), (side, -1), (side, 1), (0, 1))]
                slope = poly.intersection(Polygon([tuple(q) for q in strip]))
                for g in getattr(slope, "geoms", [slope]):
                    if g.area < 0.5:
                        continue
                    ring = corners(g)
                    up = [z + 0.05 + rise * (1 - abs((Vector(q) - c).dot(a) - mid) / half) for q in ring]
                    self.loft(mat, [(*q, z) for q in ring], [(*q, h) for q, h in zip(ring, up)])

    def shop(self, poly, sign, canopy, house):
        ring = corners(poly)
        high = 4.4
        self.prism("Brick" if house else "Wall", ring, 0, high)
        c, a, long, wide = axes(poly)
        if house:
            self.gables(poly, c, a, long, wide, high, "Slate" if house == "slate" else "Tile")
        else:
            self.ring("Edge", ring, -0.08, 0.3, high - 1.1, high + 0.3)
            self.prism("Roof", self.inset(ring, 0.3), high, high + 0.08)
            for k in (-0.25, 0.2):
                self.block("Steel", c + a * long * k, a, 1.6, 1.1, high + 0.08, high + 0.9)
        # The front faces the pumps.
        way = canopy.centroid
        to = (Vector((way.x, way.y)) - c).normalized()
        front = max(self.sides(ring, 3), key=lambda w: w.n.dot(to) + min(w.len, 12) / 40)
        n = max(2, round((front.len - 1) / 2))
        step = (front.len - 1) / n
        for i in range(n):
            s = 0.5 + i * step
            front.rect("Glass", s + 0.06, s + step - 0.06, 0.35 if i != n // 2 else 0.08, 2.9, 0, 0.06)
        front.rect("Edge", 0.3, front.len - 0.3, high - 1.1, high + 0.1, 0, 0.16)
        self.text(front, front.len / 2, high - 0.75, 0.6, sign, d=0.2, most=front.len * 0.8)

    def totem(self, at, u):
        """The tall price sign: the brand's name over four prices."""
        v = Vector((-u.y, u.x))
        self.block("Kerb", at, u, 2.6, 1.0, 0, 0.18)
        self.block("Dark", at, u, 2.0, 0.34, 0.18, 6.2)
        self.block("Edge", at, u, 2.1, 0.44, 4.5, 6.4)
        self.block("Stripe", at, u, 2.12, 0.46, 4.3, 4.5)
        for side in (1, -1):
            o = Vector(at) + v * side * 0.18
            left, right = o + u * side * 1.0, o - u * side * 1.0
            w = self.wall(tuple(left), tuple(right))
            self.text(w, 1.0, 5.2, 0.62, self.word, d=0.07, most=1.8)
            for i, price in enumerate(("147.9", "157.9", "175.9", "189.9")):
                self.text(w, 1.35, 3.6 - i * 0.85, 0.42, price, mat="Digits", d=0.02, most=1.0)
                w.rect(("Bin", "Bin", "Steel", "Steel")[i], 0.15, 0.6, 3.55 - i * 0.85, 4.05 - i * 0.85, 0, 0.03)


def pumps(poly, c, u, long, wide, lanes):
    """Where the pump islands stand: rows a car's length and a lane apart, off the drives."""
    v = Vector((-u.y, u.x))
    n, m = max(1, int((long - 1.5) / 7.5)), max(1, int((wide - 1) / 7.2))
    safe = poly.buffer(-1.7, join_style="mitre")
    grid = [
        c + u * ((i + 0.5) / n - 0.5) * (long - 1) + v * ((j + 0.5) / m - 0.5) * wide
        for i in range(n) for j in range(m)
    ]
    inside = [p for p in grid if safe.contains(Point(p))]
    clear = [p for p in inside if not lanes.intersects(Point(p).buffer(1.6))]
    if len(clear) >= 2:
        return clear
    return inside or [Vector((poly.representative_point().x, poly.representative_point().y))]


def sign_spot(whole, canopy, walls, roads, main):
    """Beside the canopy, clear of everything, as near as can be to a main road."""
    best = None
    c = canopy.centroid
    for r in (2.2, 3, 4, 5, 6.5, 8):
        line = canopy.buffer(r).exterior
        for i in range(80):
            p = line.interpolate(i / 80, normalized=True)
            pad = p.buffer(1.4)
            if pad.intersects(roads) or any(pad.intersects(w) for w in walls) or pad.intersects(whole.buffer(0.3)):
                continue
            score = main.distance(p) + r * 0.6 if main else r
            if best is None or score < best[0]:
                best = (score, p)
    if best is None:
        return None
    p = best[1]
    if main:
        q = main.interpolate(main.project(p)) if main.geom_type == "LineString" else min(
            (g.interpolate(g.project(p)) for g in main.geoms), key=p.distance)
        u = Vector((q.x - p.x, q.y - p.y))
    else:
        u = Vector((p.x - c.x, p.y - c.y))
    # Edge-on to the nearest point of the road, so that drivers both ways read it.
    return Vector((p.x, p.y)), (u.normalized() if u.length > 0.1 else Vector((1, 0)))


def main(argv):
    out = argv[0]
    stations = json.load(open(f"{HERE}/stations.json"))
    picked = [a for a in argv[1:] if not a.startswith("--")] or list(stations)
    plots, roads = [], []
    for f in ["public/data/brentwood.json", *glob.glob("public/data/tiles/*_*.json")]:
        d = json.load(open(f))
        plots += [{**p, "id": p.get("id", i)} for i, p in enumerate(d["plots"]) if p["k"] != "park"]
        roads += [(r[0], r[1]) for r in d["roads"] if r[0] < 3]
    by_id = {str(p["id"]): p for p in plots}
    for key in picked:
        s, plot = stations[key], by_id[key]
        lon, lat = plot["c"]
        near = lambda q: abs(q[0] - lon) < 0.0012 and abs(q[1] - lat) < 0.0008
        m = lambda q: ((q[0] - lon) * KX, (q[1] - lat) * KY)
        whole = Polygon([m(q) for q in plot["g"]]).buffer(0)
        canopy, shop = split(whole, s["shop"]) if "shop" in s else (whole, None)
        walls = [Polygon([m(q) for q in p["g"]]).buffer(0) for p in plots if near(p["c"]) and p["id"] != plot["id"]]
        lines = [(c, LineString([m(q) for q in l])) for c, l in roads if any(near(q) for q in l)]
        round_here = box(-60, -60, 60, 60)
        lines = [(c, l.intersection(round_here)) for c, l in lines if l.intersects(round_here)]
        lanes = unary_union([l.buffer(HALF_ROAD[c]) for c, l in lines])
        through = unary_union([l for c, l in lines if c < 2])

        bpy.ops.wm.read_factory_settings(use_empty=True)
        st = Station(s["brand"])
        # Without jogs too small for the parapet to follow.
        canopy = largest(canopy.buffer(-0.7, join_style="mitre").buffer(0.7, join_style="mitre")).simplify(0.4)
        c, u, long, wide = axes(canopy)
        spots = pumps(canopy, c, u, long, wide, unary_union([l.buffer(1.4) for _, l in lines]))
        apron = largest(canopy.buffer(1.2, join_style="mitre").difference(unary_union(walls)) if walls else canopy.buffer(1.2, join_style="mitre"))
        st.prism("Apron", corners(apron), -0.3, 0.05)
        st.canopy(canopy, spots, u, s.get("roof"), s.get("solar"))
        if shop:
            sign = s["shop"].get("sign") or st.word
            st.shop(shop, sign, canopy, s["shop"].get("house") and s.get("roof"))
        spot = sign_spot(whole, canopy, walls, lanes, through if not through.is_empty else None)
        if spot:
            st.totem(*spot)
        for f in [f for f in st.bm.faces if f.calc_area() < 1e-6]:
            st.bm.faces.remove(f)
        ob = st.finish(f"pt_{key}", "PT_", (lat, lon))
        for mat in ob.data.materials:
            glow = GLOW.get(mat.name[3:])
            if glow:
                b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
                b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
                b.inputs["Emission Strength"].default_value = glow
        ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{out}/pt_{key}.glb", export_format="GLB", use_selection=True)
        print("STATION", key, s["name"], f"{len(spots)} islands", "sign" if spot else "NO SIGN", round(canopy.area), round(shop.area) if shop else "")
        if "--render" in argv:
            render(ob, f"{out}/pt_{key}.png", max(long, wide))


def render(ob, path, size):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 12
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sun.data.energy, sun.rotation_euler = 3, (0.7, 0.2, 0.5)
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("w")
    sc.world.color = (0.5, 0.55, 0.6)
    sc.render.resolution_x, sc.render.resolution_y = 480, 360
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.lens = 42
    k = size + 14
    cam.location = (k * 0.75, -k * 1.1, k * 0.75)
    cam.rotation_euler = (Vector((0, 0, 2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(sys.argv[1:])
