"""The landmarks of Bratislava's Old Town and the river, one function each. Outlines and the heights of
towers and floors are from the map data in shapes.json; the rest follows how the buildings look.
Usage: python landmarks.py <out folder> [names…] [--render]
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import HERE, House, axes, export, lonlat, render, tidy, tidy_ring  # noqa: E402
from landmarks_list import LANDMARKS  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
import bpy  # noqa: E402

SHAPES = json.load(open(f"{HERE}/shapes.json"))


class Site:
    def __init__(self, name):
        self.b = SHAPES[str(LANDMARKS[name])]
        self.c = self.b["c"]
        self.poly = tidy(lonlat(self.b["g"], self.c), 0.15)
        self.parts = [(tidy(g, 0.05), p) for p in self.b.get("parts", []) if (g := lonlat(p["g"], self.c)).area > 1]


def spots(length, step, edge=1.0):
    n = max(1, round((length - edge) / step))
    return [length * (j + 0.5) / n for j in range(n)] if length > 2 else []


def dress(h, poly, floors, step=3.0, eaves=None, trim="Trim", corner=True, only=None, least=2.4, skip=(), band=()):
    """Windows on every wall of an outline. floors: (sill, width, height, kind, head)."""
    for w in h.walls(poly):
        if w.len < 0.8 or (only and not only(w)):
            continue
        if eaves:
            h.cornice(w, eaves, 0.7, 0.55, trim)
        w.rect("Plinth" if "Plinth" in h.names else trim, 0, w.len, 0, 0.7, 0, 0.12)
        for z in band:
            w.rect(trim, 0, w.len, z, z + 0.28, 0, 0.16)
        if corner and w.len > 4 and eaves:
            for s in (0.3, w.len - 0.3):
                h.pane(trim, w, s - 0.3, s + 0.3, 0.7, eaves - 0.6, 0.07)
        if w.len < least:
            continue
        for s in spots(w.len, step):
            x, y, _ = w.p(s, 0, 0)
            if any(math.dist((x, y), q[:2]) < q[2] for q in skip):
                continue
            for z, wide, high, kind, head in floors:
                h.opening(w, s, z, wide, high, trim, kind, head)


def nearest_wall(h, poly, x, y):
    return min(h.walls(poly), key=lambda w: LineString([w.p(0, 0, 0)[:2], w.p(w.len, 0, 0)[:2]]).distance(Point(x, y)))


def facing(h, poly, dx, dy, least=5):
    """The longest wall looking in a direction."""
    n = Vector((dx, dy)).normalized()
    return max((w for w in h.walls(Polygon(poly.exterior)) if w.n.dot(n) > 0.8 and w.len > least), key=lambda w: w.len)


def frame(w):
    """East, north and the direction of a wall, for blocks placed along it."""
    return w.a


def clock(h, x, y, z, r, half, u=Vector((1, 0))):
    """A clock on all four sides of a square tower."""
    v = Vector((-u.y, u.x))
    for d in (u, -u, v, -v):
        w = h.wall(tuple(Vector((x, y)) + d * half + Vector((-d.y, d.x)) * -r), tuple(Vector((x, y)) + d * half + Vector((-d.y, d.x)) * r))
        h.shape("Gold", w, h.ngon(16, r * 1.12, r, z), 0.08)
        h.shape("White", w, h.ngon(16, r, r, z), 0.1)
        h.pane("Dark", w, r - 0.06, r + 0.06, z, z + r * 0.8, 0.12)
        h.pane("Dark", w, r, r + r * 0.6, z - 0.06, z + 0.06, 0.12)


def square(x, y, half, u):
    v = Vector((-u.y, u.x))
    c = Vector((x, y))
    return [tuple(c + u * i * half + v * j * half) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def helmet(h, x, y, z, r, mat="Copper", n=8, lantern=True, scale=1.0, phase=math.pi / 8):
    """A baroque onion roof with a lantern, a ball and a cross. Returns its top."""
    k = r * scale
    h.turned(mat, x, y, [(r * 1.12, z), (r * 1.1, z + 0.25 * k), (r * 0.98, z + 0.8 * k), (r * 0.7, z + 1.25 * k), (r * 0.42, z + 1.5 * k)], n, phase)
    z += 1.5 * k
    if lantern:
        h.turned("Trim", x, y, [(r * 0.34, z), (r * 0.34, z + 0.9 * k)], n, phase)
        for i in range(n):
            a = phase + math.pi * 2 * (i + 0.5) / n
            d = Vector((math.cos(a), math.sin(a)))
            m = Vector((x, y)) + d * r * 0.33
            w = h.wall(tuple(m - Vector((-d.y, d.x)) * r * 0.08), tuple(m + Vector((-d.y, d.x)) * r * 0.08))
            h.pane("Dark", w, 0, w.len, z + 0.15 * k, z + 0.75 * k, 0.03)
        z += 0.9 * k
        h.turned(mat, x, y, [(r * 0.5, z), (r * 0.52, z + 0.2 * k), (r * 0.3, z + 0.55 * k), (r * 0.08, z + 0.95 * k), (0, z + 1.7 * k)], n, phase)
        z += 1.6 * k
    else:
        h.turned(mat, x, y, [(r * 0.42, z), (r * 0.1, z + 0.6 * k), (0, z + 1.6 * k)], n, phase)
        z += 1.5 * k
    h.turned("Gold", x, y, [(0, z), (0.3, z + 0.3), (0, z + 0.6)], 8)
    h.cross(x, y, z + 0.5, 1.5)
    return z + 2


def statue(h, x, y, z, high, mat="Stone"):
    """A standing figure, small enough to be read only as one."""
    k = high / 1.8
    h.turned(mat, x, y, [(0.32 * k, z), (0.26 * k, z + 0.9 * k), (0.3 * k, z + 1.3 * k), (0.1 * k, z + 1.5 * k)], 7)
    h.turned(mat, x, y, [(0.08 * k, z + 1.46 * k), (0.15 * k, z + 1.62 * k), (0, z + 1.8 * k)], 7)


def portico(h, w, s, n, gap, z0, z1, deep=2.2, r=0.38, gable=0.0, mat="Trim"):
    """Columns before a wall, a beam, and a gable over them if it has a height."""
    half = gap * (n - 1) / 2 + r * 2
    for i in range(n):
        x, y, _ = w.p(s + (i - (n - 1) / 2) * gap, 0, deep)
        h.column(x, y, r, z0, z1)
    w.rect(mat, s - half, s + half, z1, z1 + 0.9, 0, deep + r * 1.6)
    if gable:
        w.poly(mat, [(s - half - 0.3, z1 + 0.9), (s + half + 0.3, z1 + 0.9), (s, z1 + 0.9 + gable)], -2, deep + r * 1.8)
        h.shape("Wall", w, [(s - half + 0.9, z1 + 1.15), (s + half - 0.9, z1 + 1.15), (s, z1 + 0.5 + gable)], deep + r * 1.8 + 0.03)


def curtain(h, poly, z0, z1, storey=3.6, glass="Glass", band="Trim", mull=1.8, thick=0.5, d=0.1):
    """A glass wall with a band at each floor."""
    h.shell(glass, poly, z0, z1)
    n = max(1, round((z1 - z0) / storey))
    for w in h.walls(poly):
        for i in range(n + 1):
            z = z0 + (z1 - z0) * i / n
            h.pane(band, w, 0, w.len, max(z0, z - thick / 2), min(z1, z + thick / 2), d)
        if mull and w.len > mull:
            k = round(w.len / mull)
            for j in range(k + 1):
                s = w.len * j / k
                h.pane(band, w, max(0, s - 0.06), min(w.len, s + 0.06), z0, z1, d * 0.7)


# ------------------------------------------------------------------------------ the castle
def castle(h, s):
    lift = 5.5
    ground = tidy(s.poly.buffer(9, join_style="mitre", mitre_limit=1.5).simplify(1.5), 0.5)
    foot = tidy(s.poly.buffer(13, join_style="mitre", mitre_limit=1.5).simplify(1.5), 0.5)
    whole = Polygon(ground.exterior)
    outer, inner = tidy_ring(foot.exterior.coords), tidy_ring(ground.exterior.coords)
    if len(outer) == len(inner):
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            k = min(range(len(inner)), key=lambda m: math.dist(inner[m], outer[i]))
            l = (k + 1) % len(inner)
            h.face("Rock", [(*outer[i], 0), (*outer[j], 0), (*inner[l], lift), (*inner[k], lift)], (outer[j][1] - outer[i][1], outer[i][0] - outer[j][0], 0))
    else:
        h.shell("Rock", whole, 0, lift)
    h.lid("Pave", whole, lift)
    wings = tidy(s.poly)
    top = lift + 20.5
    h.shell("Wall", wings, lift, top)
    floors = [(lift + z, 1.35, hi, k, d) for z, hi, k, d in ((2.0, 1.9, "flat", None), (6.4, 2.5, "flat", "ledge"), (11.2, 2.6, "flat", "ledge"), (16.0, 1.7, "flat", None))]
    dress_at(h, wings, floors, 4.4, top, lift)
    h.roof("Tile", wings, top, 0.75, 0.6, most=7.5)
    for g, p in s.parts:
        if p.get("roof") != "pyramidal":
            continue
        c0, u, long, wide = axes(g)
        big = long > 9
        half = (long + wide) / 4 + 0.5
        high = lift + (34 if big else 28)
        q = Polygon(square(c0.x, c0.y, half, u))
        h.shell("Wall", q, lift, high)
        dress_at(h, q, [(top + 1.2, 1.2, 2.2, "round", None)] + ([(top + 6.6, 1.2, 2.2, "round", None)] if big else []), 3.4, high, None)
        tip = high + (9 if big else 8)
        over = square(c0.x, c0.y, half + 0.5, u)
        h.cone("Tile", [(*p, high) for p in over], (c0.x, c0.y, tip))
        h.turned("Gold", c0.x, c0.y, [(0, tip - 0.3), (0.45, tip + 0.3), (0, tip + 0.9)], 8)
        h.block("Gold", c0, u, 0.12, 0.12, tip + 0.6, tip + 2.6)
    w = facing(h, wings, -0.3, -1, 20)
    m = w.len / 2
    w.rect("Stone", m - 2.6, m + 2.6, lift, lift + 6.6, 0, 0.5)
    h.shape("Dark", w, [(m - 1.6, lift), (m + 1.6, lift), *h.arc(m, 1.6, lift + 3.4, 1.6)], 0.54)


def dress_at(h, poly, floors, step, eaves, foot):
    for w in h.walls(poly):
        if w.len < 1:
            continue
        h.cornice(w, eaves, 0.8, 0.6)
        if foot is not None:
            w.rect("Stone", 0, w.len, foot, foot + 1, 0, 0.2)
        for x in spots(w.len, step) if w.len > 3 else []:
            for z, wide, high, kind, head in floors:
                h.opening(w, x, z, wide, high, "Stone", kind, head)


# ------------------------------------------------------------------------------ churches
def buttress(h, w, s, high, mat="Stone", deep=1.3):
    w.rect(mat, s - 0.45, s + 0.45, 0, high * 0.6, 0, deep)
    h.solid(mat, [w.p(s - 0.45, high * 0.6, 0), w.p(s + 0.45, high * 0.6, 0), w.p(s + 0.45, high * 0.6, deep), w.p(s - 0.45, high * 0.6, deep), w.p(s - 0.45, high, 0), w.p(s + 0.45, high, 0)],
            [(0, 1, 2, 3), (4, 5, 2, 3), (0, 4, 3), (1, 5, 2), (0, 1, 5, 4)])


def gothic(h, poly, eaves, step=5.6, wide=1.7, sill=4.0, least=4.5, skip=()):
    for w in h.walls(poly):
        if w.len > 0.6:
            h.cornice(w, eaves, 0.7, 0.45, "Stone")
            w.rect("Stone", 0, w.len, 0, 1.0, 0, 0.18)
        if w.len < least:
            continue
        ss = spots(w.len, step)
        for s in ss:
            x, y, _ = w.p(s, 0, 0)
            if not any(math.dist((x, y), q[:2]) < q[2] for q in skip):
                h.opening(w, s, sill, wide, eaves - sill - 2.2, "Stone", "pointed")
        if len(ss) > 1:
            gap = w.len / len(ss)
            for j in range(1, len(ss)):
                x, y, _ = w.p(j * gap, 0, 1.3)
                if not any(math.dist((x, y), q[:2]) < q[2] for q in skip):
                    buttress(h, w, j * gap, eaves - 1.5)


def martin(h, s):
    nave = next(g for g, p in s.parts if p.get("rise") == 18)
    choir = next(g for g, p in s.parts if p.get("rise") == 10)
    tower = next(g for g, p in s.parts if p.get("h") == 85)
    c0, u, long, wide = axes(tower)
    half = (long + wide) / 4
    skip = [(c0.x, c0.y, half + 3)]
    clean = lambda g: tidy(g.buffer(-1.2, join_style="mitre").buffer(1.2, join_style="mitre", mitre_limit=2), 0.6)
    n, c = clean(nave), clean(choir)
    h.shell("Wall", n, 0, 16.5)
    gothic(h, n, 16.5, skip=skip)
    _, nu, nl, nw = axes(n)
    ends = [w for w in h.walls(n) if abs(w.n.dot(nu)) > 0.9 and w.len > 7]
    h.roof("Slate", n, 16.5, 18 / (nw / 2 + 0.4), 0.4, [(w.p(0, 0, 0)[:2], w.p(w.len, 0, 0)[:2]) for w in ends], most=18)
    h.shell("Wall", c, 0, 15.5)
    gothic(h, c, 15.5, 5.2, skip=skip)
    h.roof("Slate", c, 15.5, 1.9, 0.4, most=11)
    for g, p in s.parts:
        if g is nave or g is choir or g is tower or g.area < 12:
            continue
        e = 7.5
        h.shell("Wall", g, 0, e)
        gothic(h, g, e, 4.2, 1.2, 2.2, 3.5)
        h.roof("Slate", tidy(g, 0.3), e, 0.9, 0.3, most=4)
    # The tower: stone below, a gallery, and the green spire with the crown of Hungary on a cushion.
    q = Polygon(square(c0.x, c0.y, half, u))
    h.shell("Tower", q, 0, 52)
    for w in h.walls(q):
        for x in (0.7, w.len - 0.7):
            w.rect("Stone", x - 0.7, x + 0.7, 0, 47, 0, 0.55)
        for z in (14, 27, 38, 51):
            w.rect("Stone", -0.5, w.len + 0.5, z, z + 0.7, 0, 0.75)
        m = w.len / 2
        h.opening(w, m, 5, 2.0, 7, "Stone", "pointed")
        h.opening(w, m, 18, 1.4, 5, "Stone", "pointed", glass="Dark")
        for d in (-1.7, 1.7):
            h.opening(w, m + d, 40.5, 1.7, 8.5, "Stone", "pointed", glass="Dark")
    clock(h, c0.x, c0.y, 32.5, 2.0, half, u)
    for i, p in enumerate(square(c0.x, c0.y, half - 0.3, u)):
        h.turned("Stone", *p, [(0.9, 51), (0.9, 56), (0.6, 56.2), (0, 61)], 6)
    h.ring("Stone", square(c0.x, c0.y, half + 0.3, u), 0, 0.35, 51.6, 53)
    h.turned("Copper", c0.x, c0.y, [(half * 0.98, 52), (half * 0.9, 57), (half * 0.55, 66), (half * 0.22, 77), (0.75, 80)], 8, math.pi / 8)
    h.turned("Gold", c0.x, c0.y, [(0, 80), (1.5, 80.2), (1.5, 80.8), (0, 81)], 10)
    h.turned("Gold", c0.x, c0.y, [(1.05, 81), (1.25, 82.2), (0.95, 82.9), (0, 83.4)], 10)
    h.cross(c0.x, c0.y, 83.3, 1.7)


def michael(h, s):
    c0 = Vector((-0.1, 0.1))
    u = (Vector((2.7, 5.5)) - Vector((5.5, -2.9))).normalized()
    half = 4.6
    q = Polygon(square(c0.x, c0.y, half, u))
    h.shell("Wall", q, 0, 24)
    v = Vector((-u.y, u.x))
    for w in h.walls(q):
        along = abs(w.n.dot(u)) > 0.9
        for z in (6.2, 12.2, 18.2):
            w.rect("Trim", 0, w.len, z, z + 0.35, 0, 0.22)
        h.cornice(w, 24.2, 0.9, 0.6)
        for x in (0.4, w.len - 0.4):
            h.pane("Trim", w, x - 0.4, x + 0.4, 0, 23.4, 0.09)
        for z in (7.6, 13.6, 19.4):
            for x in ((w.len / 2,) if z < 15 else (w.len / 2 - 1.6, w.len / 2 + 1.6)):
                h.opening(w, x, z, 1.2, 2.6, "Trim", "round", "ledge")
        if not along:
            m = w.len / 2  # the gate through the town wall
            w.poly("Stone", [(m - 2.2, 0), (m + 2.2, 0), *h.arc(m, 2.2, 3.4, 2.0, "pointed")], 0, 0.2)
            h.shape("Dark", w, [(m - 1.7, 0), (m + 1.7, 0), *h.arc(m, 1.7, 3.3, 1.7, "pointed")], 0.24)
    h.lid("Pave", Polygon(square(c0.x, c0.y, half + 0.5, u)), 24.2)
    h.ring("Trim", square(c0.x, c0.y, half + 0.4, u), 0, 0.2, 24.2, 25.3)
    phase = math.atan2(u.y, u.x) + math.pi / 8
    r = 4.1
    h.turned("Wall", c0.x, c0.y, [(r, 24.2), (r, 36.5)], 8, phase)
    for i in range(8):
        a0, a1 = phase + math.pi * i / 4, phase + math.pi * (i + 1) / 4
        w = h.wall((c0.x + r * math.cos(a0), c0.y + r * math.sin(a0)), (c0.x + r * math.cos(a1), c0.y + r * math.sin(a1)))
        h.cornice(w, 36.7, 0.8, 0.5)
        w.rect("Trim", 0, w.len, 30.6, 30.9, 0, 0.15)
        for x in (0.2, w.len - 0.2):
            h.pane("Trim", w, x - 0.2, x + 0.2, 24.2, 36, 0.08)
        h.opening(w, w.len / 2, 25.4, 1.1, 3.4, "Trim", "round")
        if i % 2 == 0:
            m = w.len / 2
            h.shape("Gold", w, h.ngon(16, 1.35, m, 33.4), 0.1)
            h.shape("White", w, h.ngon(16, 1.18, m, 33.4), 0.12)
            h.pane("Dark", w, m - 0.05, m + 0.05, 33.4, 34.4, 0.14)
            h.pane("Dark", w, m, m + 0.7, 33.35, 33.45, 0.14)
        else:
            h.opening(w, w.len / 2, 32, 1.1, 2.4, "Trim", "round")
    z = 36.7
    h.turned("Copper", c0.x, c0.y, [(r * 1.13, z), (r * 1.08, z + 0.8), (r * 0.95, z + 2.3), (r * 0.62, z + 3.8), (r * 0.42, z + 4.4)], 8, phase)
    h.turned("Trim", c0.x, c0.y, [(r * 0.36, z + 4.4), (r * 0.36, z + 6.6)], 8, phase)
    h.turned("Copper", c0.x, c0.y, [(r * 0.5, z + 6.6), (r * 0.52, z + 7.2), (r * 0.3, z + 8.4), (r * 0.12, z + 9.6), (0.12, z + 11.6)], 8, phase)
    h.turned("Gold", c0.x, c0.y, [(0, z + 11.3), (0.4, z + 11.7), (0, z + 12.1)], 8)
    statue(h, c0.x, c0.y, z + 12, 2.3, "Gold")  # St Michael and the dragon


def bluechurch(h, s):
    main = next(g for g, p in s.parts if p.get("roof") is None)
    tower = next(g for g, p in s.parts if p.get("h") == 36.8)
    sides = [g for g, p in s.parts if g is not main and g is not tower]
    body = tidy(main.buffer(-0.8, join_style="mitre").buffer(0.8, join_style="mitre", mitre_limit=2), 0.5)
    e = 9.0

    def blue(poly, eaves, sill, wide, high, step):
        h.shell("Wall", poly, 0, eaves)
        for w in h.walls(poly):
            if w.len < 0.5:
                continue
            w.rect("Trim", 0, w.len, 0, 0.8, 0, 0.12)
            w.rect("Tile", 0, w.len, eaves - 1.1, eaves - 0.75, 0, 0.09)
            h.cornice(w, eaves, 0.55, 0.45)
            for k in range(int(w.len / 0.9)):  # the scalloped frieze
                x = (k + 0.5) * w.len / int(w.len / 0.9)
                h.shape("Trim", w, h.arc(x, 0.36, eaves - 1.75, 0.5, n=5), 0.06)
            for x in spots(w.len, step) if w.len > 2.2 else []:
                h.opening(w, x, sill, wide, high, "Trim", "round")
                h.pane("Tile", w, x - wide / 2 - 0.35, x - wide / 2 - 0.2, sill, sill + high * 0.7, 0.07)
                h.pane("Tile", w, x + wide / 2 + 0.2, x + wide / 2 + 0.35, sill, sill + high * 0.7, 0.07)

    blue(body, e, 2.6, 1.3, 4.2, 3.2)
    h.roof("Tile", body, e, 0.85, 0.5, most=6)
    for g in sides:
        g = tidy(g, 0.4)
        blue(g, 5.6, 1.6, 1.0, 2.4, 2.8)
        h.roof("Tile", g, 5.6, 0.7, 0.4, most=4)
    c = tower.centroid
    r = 2.9
    h.turned("Wall", c.x, c.y, [(r, 0), (r, 21.5)], 16)
    for z, mat, k in ((0, "Trim", 1.05), (6.8, "Tile", 1.03), (13.2, "Tile", 1.03), (20.7, "Trim", 1.08)):
        h.turned(mat, c.x, c.y, [(r * k, z), (r * k, z + 0.7), (r, z + 0.75)], 16)
    for a in range(8):
        t = math.pi * 2 * a / 8 + 0.2
        d = Vector((math.cos(t), math.sin(t)))
        o = Vector((c.x, c.y)) + d * r * 0.985
        v = Vector((-d.y, d.x))
        w = h.wall(tuple(o - v * 0.8), tuple(o + v * 0.8))
        h.opening(w, 0.8, 14.8, 0.9, 4.6, "Trim", "round", glass="Dark", sill=False)
        if a % 2:
            h.opening(w, 0.8, 8.4, 0.7, 2.6, "Trim", "round", sill=False)
    h.turned("Trim", c.x, c.y, [(r * 1.15, 21.5), (r * 1.15, 22.0), (r * 0.9, 22.05)], 16)
    h.turned("Wall", c.x, c.y, [(r * 0.86, 22), (r * 0.86, 25.5)], 12)
    for a in range(6):
        t = math.pi * 2 * a / 6
        d = Vector((math.cos(t), math.sin(t)))
        o = Vector((c.x, c.y)) + d * r * 0.845
        v = Vector((-d.y, d.x))
        h.opening(h.wall(tuple(o - v * 0.5), tuple(o + v * 0.5)), 0.5, 22.6, 0.7, 2.2, "Trim", "round", glass="Dark", sill=False)
    h.turned("Tile", c.x, c.y, [(r * 1.02, 25.5), (r * 0.98, 27), (r * 0.72, 29.2), (r * 0.35, 31.6), (r * 0.12, 34), (0, 35)], 12)
    h.turned("Gold", c.x, c.y, [(0, 34.6), (0.35, 35), (0, 35.4)], 8)
    h.cross(c.x, c.y, 35.2, 1.8)
    w = facing(h, body, 0, 1, 3)
    h.door(w, w.len / 2, 2.0, 3.6, "Trim", mat="Tile")


def trinity(h, s):
    body = tidy(s.poly.buffer(-1.5, join_style="mitre").buffer(1.5, join_style="mitre", mitre_limit=2), 0.8)
    e = 15.0
    h.shell("Wall", body, 0, e)
    dress(h, body, [(6.5, 1.8, 4.6, "round", "bow")], 5.4, e, least=4.5)
    top = h.roof("Tile", body, e, 0.75, 0.5, most=5.5)
    c0, u, long, wide = axes(body)
    # The front looks south over Župné námestie, with two short towers and an oval dome behind.
    d = u if u.y < 0 else -u
    v = Vector((-d.y, d.x))
    front = c0 + d * (long / 2 - 2.6)
    for k in (-1, 1):
        t = front + v * k * (wide / 2 - 2.9)
        q = Polygon(square(t.x, t.y, 2.7, d))
        h.shell("Wall", q, 0, 22)
        for w in h.walls(q):
            h.cornice(w, 22, 0.7, 0.5)
            w.rect("Trim", 0, w.len, e, e + 0.5, 0, 0.35)
            for x in (0.35, w.len - 0.35):
                h.pane("Trim", w, x - 0.35, x + 0.35, 0.6, 21.3, 0.12)
            h.opening(w, w.len / 2, 16.8, 1.3, 3.4, "Trim", "round", glass="Dark")
            h.opening(w, w.len / 2, 7.5, 1.2, 3.2, "Trim", "round", "ledge")
        over = square(t.x, t.y, 3.1, d)
        h.cone("Copper", [(*p, 22) for p in over], (t.x, t.y, 25.4))
        h.cross(t.x, t.y, 25.2, 1.4)
    o = c0 - d * 3
    h.turned("Wall", o.x, o.y, [(5.6, e), (5.6, top + 2.2)], 12)
    h.turned("Copper", o.x, o.y, [(6.0, top + 2.2), (5.4, top + 3.8), (3.6, top + 5.6), (1.2, top + 6.6), (0, top + 6.8)], 12)
    h.turned("Trim", o.x, o.y, [(0.8, top + 6.4), (0.8, top + 8), (0, top + 9.2)], 8)
    h.cross(o.x, o.y, top + 9, 1.5)
    m = c0 + d * (long / 2)
    w = h.wall(tuple(m - v * 4), tuple(m + v * 4))
    if w.n.dot(d) < 0:
        w = h.wall(tuple(m + v * 4), tuple(m - v * 4))
    w.rect("Wall", 0, 8, 0, e + 0.5, -3, 0.3)
    h.door(w, 4, 2.4, 4.8)
    w.poly("Trim", [(-0.3, e + 0.5), (8.3, e + 0.5), (6, e + 3), (4, e + 4.4), (2, e + 3)], -0.6, 0.6)
    h.opening(w, 4, 8, 2.0, 4.6, "Trim", "round", "bow")
    for x in (0.7, 2.0, 6.0, 7.3):
        h.pilaster(w, x, 0.6, e, 0.6, d=0.5)


def jesuit(h, s):
    e = 13.5
    h.shell("Wall", s.poly, 0, e)
    dress(h, s.poly, [(5, 1.7, 5.4, "round", None)], 5.6, e, corner=False, least=6)
    c0, u, long, wide = axes(s.poly)
    ends = [w for w in h.walls(s.poly) if abs(w.n.dot(u)) > 0.9 and w.len > 8]
    ridge = h.roof("Tile", s.poly, e, 0.95, 0.5, [(w.p(0, 0, 0)[:2], w.p(w.len, 0, 0)[:2]) for w in ends], most=12)
    w = max(ends, key=lambda w: -w.n.x)  # the west front on Františkánske námestie
    m = w.len / 2
    h.door(w, m, 2.4, 4.6, "Stone")
    w.poly("Trim", [(m - 5, e), (m + 5, e), (m + 3.4, e + 5), (m, ridge + 1.6), (m - 3.4, e + 5)], 0, 0.4)
    h.opening(w, m, e + 1.5, 1.4, 2.8, "Stone", "round", sill=False)
    x, y, _ = w.p(m, 0, 0.2)
    h.cross(x, y, ridge + 1.5, 1.8, u=w.a)


def franciscan(h, s):
    body = tidy(s.poly.buffer(-1.4, join_style="mitre").buffer(1.4, join_style="mitre", mitre_limit=2), 0.8)
    e = 13.0
    h.shell("Wall", body, 0, e)
    dress(h, body, [(4.6, 1.5, 5.4, "round", None)], 5.4, e, least=4.5)
    c0, u, long, wide = axes(body)
    ridge = h.roof("Tile", body, e, 1.0, 0.5, most=9)
    d = u if u.x < 0 else -u  # the west front on Františkánske námestie
    w = facing(h, body, d.x, d.y, 4)
    m = w.len / 2
    w.poly("Trim", [(m - 5, e), (m + 5, e), (m + 3.2, e + 3.4), (m, ridge + 1), (m - 3.2, e + 3.4)], -0.4, 0.3)
    h.door(w, m, 2.2, 4.4, "Stone")
    h.opening(w, m, 7, 2.0, 4.4, "Trim", "round", "bow")
    x, y = tuple(c0 - d * long * 0.1)
    h.turned("Trim", x, y, [(1.5, ridge - 1.5), (1.5, ridge + 3)], 8, math.pi / 8)
    h.turned("Copper", x, y, [(1.8, ridge + 3), (1.6, ridge + 4), (0.7, ridge + 5), (0.5, ridge + 6), (0.8, ridge + 6.6), (0.1, ridge + 8.4), (0, ridge + 9.2)], 8, math.pi / 8)
    h.cross(x, y, ridge + 9, 1.3)


def clarissine(h, s):
    body = tidy(s.poly.buffer(-1.4, join_style="mitre").buffer(1.4, join_style="mitre", mitre_limit=2), 0.8)
    e = 14.5
    h.shell("Wall", body, 0, e)
    c0, u, long, wide = axes(body)
    # The five-sided stone tower grows out of the side wall.
    side = max((w for w in h.walls(body) if abs(w.n.dot(u)) < 0.4), key=lambda w: w.len)
    x, y, _ = side.p(side.len * 0.62, 0, -1.2)
    gothic(h, body, e, 5.2, 1.6, 4.5, skip=[(x, y, 3.6)])
    h.roof("Tile", body, e, 1.25, 0.4, most=10)
    ph = math.atan2(side.n.y, side.n.x)
    h.turned("Stone", x, y, [(2.3, 0), (2.3, e + 1), (2.1, e + 1.2), (2.1, e + 16)], 5, ph)
    for z in (e + 1, e + 8, e + 15.4):
        h.turned("Trim", x, y, [(2.5, z), (2.5, z + 0.5), (2.1, z + 0.6)], 5, ph)
    for i in range(5):
        a0, a1 = ph + math.pi * 2 * i / 5, ph + math.pi * 2 * (i + 1) / 5
        w = h.wall((x + 2.1 * math.cos(a0), y + 2.1 * math.sin(a0)), (x + 2.1 * math.cos(a1), y + 2.1 * math.sin(a1)))
        for z in (e + 2.2, e + 9.2):
            h.opening(w, w.len / 2, z, 1.2, 5, "Trim", "pointed", glass="Dark", sill=False)
        h.turned("Stone", x + 2.1 * math.cos(a0), y + 2.1 * math.sin(a0), [(0.35, e + 15), (0.35, e + 18), (0, e + 20)], 5)
    h.turned("Stone", x, y, [(2.0, e + 16), (1.0, e + 22), (0.15, e + 28)], 5, ph)
    h.turned("Trim", x, y, [(0, e + 27.6), (0.5, e + 28.2), (0, e + 29)], 6)


def synagogue(h, s):
    e = 13
    h.shell("Wall", s.poly, 0, e)
    dress(h, s.poly, [(6.2, 1.3, 4.2, "round", None), (1.6, 1.2, 2.2, "flat", None)], 3.0, e)
    h.lid("Flat", s.poly, e)
    h.ring("Trim", tidy_ring(s.poly.exterior.coords), 0, 0.35, e, e + 1.1)
    w = facing(h, s.poly, -0.7, 0.7, 4)
    w.rect("Trim", 0, w.len, 5.2, 5.8, 0, 1.4)
    n = max(3, int(w.len / 1.7))
    for i in range(n):
        a, b, _ = w.p(0.5 + (w.len - 1) * i / (n - 1), 0, 1.1)
        h.column(a, b, 0.32, 0, 5.2)


# ------------------------------------------------------------------------------ palaces and halls
def townhall(h, s):
    e = 10.6
    h.shell("Wall", s.poly, 0, e)
    dress(h, s.poly, [(1.5, 1.3, 2.2, "round", None), (6.1, 1.25, 2.4, "flat", "ledge")], 3.4, e, band=(5.0,))
    ridge = h.roof("Tile", s.poly, e, 1.05, 0.5, most=8.5)
    # The tower at the corner of the main square, with the yellow baroque top and green helmet.
    w = facing(h, s.poly, -0.85, -0.55, 8)
    x, y, _ = w.p(w.len * 0.62, 0, -3.1)
    u = w.a
    q = Polygon(square(x, y, 3.7, u))
    h.shell("Yellow", q, 0, 29)
    for t in h.walls(q):
        h.cornice(t, 29.2, 0.9, 0.6)
        for z in (11.5, 19.0):
            t.rect("Trim", 0, t.len, z, z + 0.5, 0, 0.3)
        for a in (0.4, t.len - 0.4):
            h.pane("Trim", t, a - 0.4, a + 0.4, 0, 28.4, 0.1)
        h.opening(t, t.len / 2, 13.2, 1.3, 3.2, "Trim", "round", "ledge")
        h.opening(t, t.len / 2, 6.0, 1.3, 2.8, "Trim", "flat", "ledge")
        h.opening(t, t.len / 2, 20.2, 1.5, 3.4, "Trim", "round", "ledge", glass="Dark")
    clock(h, x, y, 26.6, 1.25, 3.7, u)
    helmet(h, x, y, 29.2, 3.6, scale=1.15, phase=math.atan2(u.y, u.x) + math.pi / 8)
    for p in square(x, y, 3.5, u):
        h.turned("Trim", *p, [(0.35, 29.2), (0.35, 30.2), (0, 31.6)], 6)
    m = w.len * 0.28
    w.rect("Stone", m - 1.6, m + 1.6, 5.2, 9.4, 0, 1.1)  # the oriel window
    h.pane("Glass", w, m - 1.2, m + 1.2, 6.2, 8.4, 1.14)
    w.poly("Copper", [(m - 1.8, 9.4), (m + 1.8, 9.4), (m, 11)], 0, 1.2)
    h.door(w, w.len * 0.45, 2.2, 4, "Stone")


def primate(h, s):
    e = 15.2
    h.shell("Wall", s.poly, 0, e)
    dress(h, s.poly, [(1.4, 1.3, 2.2, "round", None), (6.3, 1.35, 3.0, "flat", "gable"), (11.4, 1.2, 1.9, "flat", None)], 3.5, e, band=(5.1,))
    ridge = h.roof("Tile", s.poly, e, 0.75, 0.5, most=6)
    w = facing(h, s.poly, -0.42, 0.9, 6)  # Primaciálne námestie
    m, half = w.len / 2, min(9.5, w.len * 0.3)
    w.rect("Wall", m - half, m + half, 0, e, 0, 0.8)
    for i in range(6):
        h.pane("Trim", w, 0, 0.01, 0, 0.01, 0)
        x = m - half + 0.6 + i * (2 * half - 1.2) / 5
        w.rect("Trim", x - 0.42, x + 0.42, 5.2, e - 0.7, 0.8, 1.05)
        w.rect("Trim", x - 0.6, x + 0.6, e - 1.2, e - 0.6, 0.8, 1.2)
    for i in range(5):
        x = m - half + 0.6 + (i + 0.5) * (2 * half - 1.2) / 5
        for z, wide, hi in ((6.3, 1.35, 3.0), (11.4, 1.2, 1.9)):
            w.rect("Trim", x - wide / 2 - 0.2, x + wide / 2 + 0.2, z - 0.15, z + hi + 0.2, 0.8, 0.88)
            h.panes("Glass", w, x - wide / 2, x + wide / 2, z, z + hi, 0.92, True)
        a = 1.35
        w.poly("Trim", [(x - a, 0), (x + a, 0), *h.arc(x, a, 3.0, 1.3)], 0.8, 0.95)
        h.shape("Dark" if i != 2 else "Wood", w, [(x - a + 0.25, 0), (x + a - 0.25, 0), *h.arc(x, a - 0.25, 2.9, 1.1)], 0.99)
    w.rect("Trim", m - half - 0.3, m + half + 0.3, e - 0.6, e + 0.3, 0, 1.4)
    w.poly("Trim", [(m - half - 0.3, e + 0.3), (m + half + 0.3, e + 0.3), (m, e + 4.6)], -1.6, 1.4)
    h.shape("Gold", w, [(m - half * 0.55, e + 0.9), (m + half * 0.55, e + 0.9), (m, e + 3.2)], 1.43)
    x, y, _ = w.p(m, 0, 0.2)
    h.turned("Dark", x, y, [(1.5, e + 4.8), (1.5, e + 5.0), (0.75, e + 5.05), (0.7, e + 5.9), (0, e + 6.2)], 12)  # the cardinal's hat
    for i in range(9):
        t = (i + 0.5) / 9
        if abs(t - 0.5) < 0.3:
            continue
        a, b, _ = w.p(w.len * t, 0, -0.3)
        h.turned("Trim", a, b, [(0.3, e), (0.3, e + 0.8)], 6)
        statue(h, a, b, e + 0.8, 1.6, "Trim")


def theatre(h, s):
    e = 15.0
    h.shell("Wall", s.poly, 0, e)
    dress(h, s.poly, [(1.4, 1.5, 2.6, "round", None), (6.6, 1.6, 4.4, "round", "ledge"), (12.4, 1.2, 1.2, "flat", None)], 3.7, e, band=(5.3, 11.7))
    top = h.roof("Slate", tidy(s.poly.buffer(-1.5, join_style="mitre").buffer(1.5, join_style="mitre", mitre_limit=2), 0.8), e, 0.8, 0.5, most=4)
    c0, u, long, wide = axes(s.poly)
    d = u if u.x < 0 else -u  # the front, on Hviezdoslavovo námestie
    v = Vector((-d.y, d.x))
    # The tall stage house and the dome-like roof over the auditorium.
    o = c0 - d * long * 0.17
    h.block("Wall", o, d, long * 0.34, wide * 0.5, e, 24)
    h.block("Trim", o, d, long * 0.34 + 0.8, wide * 0.5 + 0.8, 24, 24.6)
    q = [tuple(o + d * i * (long * 0.17 + 0.5) + v * j * (wide * 0.25 + 0.5)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    r = [tuple(o + d * i * (long * 0.13) + v * j * (wide * 0.12)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    h.loft("Copper", [(*p, 24.6) for p in q], [(*p, 28) for p in r])
    a = c0 + d * long * 0.17
    h.turned("Copper", a.x, a.y, [(wide * 0.27, top - 0.6), (wide * 0.25, top + 2), (wide * 0.15, top + 4), (0, top + 5)], 14)
    w = facing(h, s.poly, d.x, d.y, 5)
    m = w.len / 2
    portico(h, w, m, 6 if w.len > 13 else 4, 2.5, 5.6, 11.6, 1.2, 0.36, 0)
    n = 5 if w.len > 13 else 3
    for i in range(n):
        x = m + (i - (n - 1) / 2) * 2.5
        h.shape("Glass", w, [(x - 0.9, 6), (x + 0.9, 6), *h.arc(x, 0.9, 9.8, 0.9)], 0.3)
        w.poly("Stone", [(x - 1.1, 0), (x + 1.1, 0), *h.arc(x, 1.1, 3.6, 1.1)], 0, 1.3)
        h.shape("Wood", w, [(x - 0.85, 0), (x + 0.85, 0), *h.arc(x, 0.85, 3.5, 0.85)], 1.34)
    half = 2.5 * n / 2 + 1
    w.rect("Trim", m - half, m + half, 5.2, 5.7, 0, 1.9)
    w.rect("Trim", m - half, m + half, e, e + 1.6, -0.6, 1.4)
    w.poly("Trim", [(m - half, e + 1.6), (m + half, e + 1.6), (m, e + 4.2)], -0.6, 1.2)
    x, y, _ = w.p(m, 0, 0.3)
    for k in (-1.1, 0, 1.1):  # Thalia's group on the gable
        a, b, _ = w.p(m + k, 0, 0.3)
        statue(h, a, b, e + 4.0 - abs(k) * 0.5, 2.6 if not k else 1.9, "Stone")


def president(h, s):
    e = 13.6
    h.shell("Wall", s.poly, 0, e)
    floors = [(1.5, 1.4, 2.5, "round", None), (6.6, 1.45, 3.2, "flat", "bow"), (11.2, 1.1, 1.0, "flat", None)]
    dress(h, s.poly, floors, 3.6, e, band=(5.4,), least=3)
    top = h.roof("Roof", tidy(s.poly, 0.8), e, 0.85, 0.5, most=5.5)
    # The middle of the front, on Hodžovo námestie, stands forward with columns and a balcony.
    w = h.wall((-10.0, -17.0), (5.6, -18.2))
    m = w.len / 2
    w.rect("Wall", 0, w.len, 0, e + 1.5, -6, 0.2)
    h.cornice(w, e + 1.7, 0.8, 0.7)
    for i in range(5):
        x = 1.6 + i * (w.len - 3.2) / 4
        a = 1.15
        w.poly("Trim", [(x - a, 0), (x + a, 0), *h.arc(x, a, 3.3, 1.1)], 0.2, 0.4)
        h.shape("Dark", w, [(x - 0.9, 0), (x + 0.9, 0), *h.arc(x, 0.9, 3.2, 0.9)], 0.44)
        w.rect("Trim", x - 1.0, x + 1.0, 6.2, 11.0, 0.2, 0.32)
        h.shape("Glass", w, [(x - 0.8, 6.4), (x + 0.8, 6.4), *h.arc(x, 0.8, 9.6, 0.8)], 0.36)
    for i in range(6):
        x = 0.3 + i * (w.len - 0.6) / 5
        h.pane("Trim", w, x - 0.32, x + 0.32, 5.6, e + 0.8, 0.45)
    w.rect("Trim", 0, w.len, 5.2, 5.6, 0.2, 1.7)
    for i in range(24):
        x = 0.2 + i * (w.len - 0.4) / 23
        h.pane("Trim", w, x - 0.08, x + 0.08, 5.6, 6.5, 1.6)
    w.rect("Trim", 0, w.len, 6.5, 6.7, 1.45, 1.75)
    a, b = [w.p(x, 0, d) for x in (-0.3, w.len + 0.3) for d in (0.6, -9)][:2], [w.p(x, 0, d) for x in (-0.3, w.len + 0.3) for d in (0.6, -9)][2:]
    foot = [a[0][:2], b[0][:2], b[1][:2], a[1][:2]]
    c = (Vector(foot[0]) + Vector(foot[2])) / 2
    h.loft("Roof", [(*p, e + 1.7) for p in foot], [(*(c + (Vector(p) - c) * 0.55), e + 7) for p in foot])
    h.turned("Gold", c.x, c.y, [(0, e + 7), (0.4, e + 7.5), (0, e + 8)], 8)
    h.block("Trim", c, Vector((1, 0)), 0.12, 0.12, e + 7.5, e + 13)
    f = h.wall((c.x, c.y), (c.x + 2.6, c.y))
    for z, col in ((12.4, "Flagw"), (11.8, "Flagb"), (11.2, "Flagr")):
        h.pane(col, f, 0.1, 2.6, e + z - 0.6 + 0.6 * 0, e + z, 0.02)
        g = h.wall((c.x + 2.6, c.y), (c.x, c.y))
        h.pane(col, g, 0, 2.5, e + z - 0.6, e + z, 0.02)


def reduta(h, s):
    e = 16.5
    p = tidy(s.poly, 0.5)
    h.shell("Wall", p, 0, e)
    dress(h, p, [(1.4, 1.7, 3.0, "round", None), (7.0, 1.7, 4.8, "round", "bow"), (13.4, 1.3, 1.6, "flat", None)], 3.9, e, band=(5.6, 12.6), least=3)
    h.roof("Slate", tidy(s.poly.buffer(-2, join_style="mitre").buffer(2, join_style="mitre", mitre_limit=2), 1.0), e, 1.5, 0.5, most=6.5)
    w = facing(h, p, -1, -0.2, 8)  # Námestie Eugena Suchoňa
    m = w.len / 2
    portico(h, w, m, 4, 3.4, 6, 12.8, 0.9, 0.42, 3.4)
    h.door(w, m, 2.4, 4.6)


def museum(h, s):
    e = 17.0
    p = tidy(s.poly, 0.4)
    h.shell("Wall", p, 0, e)
    dress(h, p, [(1.4, 1.5, 2.2, "flat", None), (5.6, 1.6, 2.8, "flat", "ledge"), (10.2, 1.6, 2.6, "flat", None), (14.0, 1.4, 1.5, "flat", None)], 3.6, e, band=(4.6,), least=3)
    h.roof("Tile", tidy(s.poly.buffer(-1.5, join_style="mitre").buffer(1.5, join_style="mitre", mitre_limit=2), 1.0), e, 0.6, 0.5, most=5)
    w = facing(h, p, 0, -1, 8)
    m = w.len / 2
    w.rect("Stone", m - 7, m + 7, 0, e + 2.4, -4, 1.0)
    for i in range(5):
        x = m - 5.4 + i * 2.7
        w.rect("Trim", x - 0.85, x + 0.85, 5.4, 14.4, 1.0, 1.1)
        h.pane("Glass", w, x - 0.7, x + 0.7, 5.6, 14.2, 1.14)
        h.pane("Dark" if i in (1, 2, 3) else "Glass", w, x - 0.8, x + 0.8, 0.8, 4.2, 1.06)
    x, y, _ = w.p(m, 0, -2)
    h.block("Stone", (x, y), w.a, 7, 6, e + 2.4, e + 8)
    h.cone("Copper", [(*q, e + 8) for q in square(x, y, 3.9, w.a)], (x, y, e + 12.5))
    for k in (0, 1, 2):
        w.rect("Pave", m - 7 - k, m + 7 + k, 0, 0.8 - 0.25 * k, 1.0, 2.2 + k)
    a, b, _ = w.p(m - 10, 0, 9)
    h.block("Stone", (a, b), w.a, 1.6, 2.6, 0, 2.2)


def market(h, s):
    e = 9.5
    p = tidy(s.poly, 0.5)
    h.shell("Wall", p, 0, e)
    dress(h, p, [(1.0, 2.3, 4.4, "round", None), (6.4, 2.0, 2.0, "flat", None)], 4.2, e, band=(5.7,), least=3.4)
    c0, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    h.roof("Tin", p, e, 0.45, 0.5, most=2.2)
    # The high nave with its glass sides, and the clock tower over the door on Námestie SNP.
    o = c0
    L, W = long * 0.78, wide * 0.36
    h.block("Wall", o, u, L, W, e + 1, e + 3)
    h.block("Glass", o, u, L - 0.4, W - 0.4, e + 3, e + 6)
    n = 14
    for i in range(n + 1):
        t = o + u * (L * (i / n - 0.5))
        for k in (-1, 1):
            q = t + v * k * W / 2
            h.block("Trim", q, u, 0.35, 0.35, e + 3, e + 6)
    ridge = [o - u * (L / 2 + 0.5), o + u * (L / 2 + 0.5)]
    for k in (-1, 1):
        a, b = ridge[0] + v * k * (W / 2 + 0.6), ridge[1] + v * k * (W / 2 + 0.6)
        h.face("Tin", [(*a, e + 6), (*b, e + 6), (*ridge[1], e + 10), (*ridge[0], e + 10)], (0, 0, 1))
    for r, k in ((ridge[0], -1), (ridge[1], 1)):
        r = r - u * k * 0.6
        h.face("Wall", [(*(r + v * W / 2), e + 6), (*(r - v * W / 2), e + 6), (*r, e + 9.9)], (*(u * k), 0))
    end = c0 + u * long / 2 if (c0 + u).y > c0.y else c0 - u * long / 2
    d = (end - c0).normalized()
    w = facing(h, p, d.x, d.y, 6)
    x, y, _ = w.p(w.len / 2, 0, -2.6)
    t = Polygon(square(x, y, 2.9, w.a))
    h.shell("Wall", t, 0, 19)
    for k in h.walls(t):
        h.cornice(k, 19, 0.8, 0.5)
        k.rect("Trim", 0, k.len, 11.5, 12, 0, 0.3)
        h.opening(k, k.len / 2, 12.8, 1.6, 2.4, "Trim", "round", glass="Dark")
    clock(h, x, y, 17, 1.1, 2.9, w.a)
    h.cone("Copper", [(*q, 19) for q in square(x, y, 3.3, w.a)], (x, y, 25))
    h.door(w, w.len / 2, 2.8, 4.6)
    h.text(w, w.len / 2, 6.6, 0.8, "STARÁ TRŽNICA", "Dark", 0.35, 9)


def carlton(h, s):
    e = 20.5
    p = tidy(s.poly, 0.4)
    h.shell("Wall", p, 0, e)
    dress(h, p, [(0.8, 2.0, 3.0, "round", None), (5.8, 1.35, 2.4, "flat", "gable"), (9.6, 1.3, 2.2, "flat", "ledge"), (13.2, 1.3, 2.1, "flat", None), (16.8, 1.3, 1.8, "flat", None)], 3.2, e, band=(4.7, 16.0), least=3)
    h.roof("Slate", p, e, 1.7, 0.5, most=5)
    w = facing(h, p, -0.45, 0.9, 10)
    for x in (w.len * 0.2, w.len * 0.8):
        a, b, _ = w.p(x, 0, -3)
        h.turned("Slate", a, b, [(4, e + 3.5), (3.8, e + 6), (2.4, e + 8.5), (0.6, e + 9.8), (0, e + 11.5)], 10)
    h.text(w, w.len / 2, 4.95, 0.75, "CARLTON", "Gold", 0.2, 12)


def station(h, s):
    order = {"hipped": (11.5, 0.5), "gabled": (12.5, 0.4)}
    for g, p in s.parts:
        g = tidy(g, 0.6)
        r = p.get("roof")
        if r == "pyramidal":
            c0, u, long, wide = axes(g)
            half = (long + wide) / 4
            q = Polygon(square(c0.x, c0.y, half, u))
            h.shell("Wall", q, 0, 15.5)
            dress(h, q, [(12, 1.2, 2, "round", None)], 2.6, 15.5, corner=False)
            h.cone("Tile", [(*x, 15.5) for x in square(c0.x, c0.y, half + 0.5, u)], (c0.x, c0.y, 19.5))
            continue
        e, slope = order.get(r, (7.5, 0))
        h.shell("Wall", g, 0, e)
        dress(h, g, [(1.0, 1.7, 3.0, "round", None)] + ([(6.6, 1.5, 2.6, "flat", "ledge")] if e > 9 else []), 3.8, e, corner=False, band=(5.4,) if e > 9 else (), least=3)
        if slope:
            h.roof("Tile", g, e, slope, 0.5, most=4.5)
        else:
            h.lid("Flat", g, e)
    # The glass hall of 1988 before the old front.
    g = Polygon([(-19, -14), (6, -27.5), (12.5, -15.5), (-12.5, -2)])
    curtain(h, g, 0.0, 7.2, 2.4, "Shop", "Iron", 1.6, 0.3)
    h.solid_block("Iron", Polygon(g.buffer(1.0, join_style="mitre").exterior), 7.2, 8.0, "Flat")
    w = facing(h, g, -0.47, -0.88, 8)
    w.rect("Board", 4, w.len - 4, 8.0, 10.0, -0.3, 0.9)
    h.text(w, w.len / 2, 8.35, 1.15, "BRATISLAVA HLAVNÁ STANICA", "Letters", 0.95, w.len - 9)


# ------------------------------------------------------------------------------ the twentieth century and after
def ufo(h, s):
    """The saucer, the lift and stair legs down to the ground, and the stays of the bridge. The bridge runs
    north over the river."""
    along = Vector((-0.06, 1.0)).normalized()
    side = Vector((along.y, -along.x))
    z = 84.0
    h.turned("White", 0, 0, [(3.5, z - 2.2), (6.5, z - 1.6), (12.2, z + 1.5), (13.0, z + 2.1)], 32)
    h.turned("Glass", 0, 0, [(13.0, z + 2.1), (12.3, z + 5.0)], 32)
    h.turned("White", 0, 0, [(12.9, z + 5.0), (13.1, z + 5.5), (11.4, z + 6.4), (4, z + 7.0), (0, z + 7.0)], 32)
    h.turned("Iron", 0, 0, [(9.6, z + 6.5), (9.6, z + 7.8)], 24)
    for i in range(32):
        a = math.pi * 2 * i / 32
        p = (12.66 * math.cos(a), 12.66 * math.sin(a))
        h.block("White", p, Vector((math.cos(a), math.sin(a))), 0.25, 0.25, z + 2.1, z + 5.1)
    h.turned("Iron", 0, 0, [(0.5, z + 7), (0.2, z + 14)], 6)
    for k, foot in ((-1, (-13.7, -1.0)), (1, (14.9, 0.0))):
        lo = square(*foot, 2.0, along)
        hi = square(side.x * k * 4.6, side.y * k * 4.6, 1.5, along)
        h.loft("Leg", [(*p, 0) for p in lo], [(*p, z - 1.6) for p in hi])
    h.block("Leg", (0, 0), side, 14, 2.6, z - 10, z - 7.4)
    ties = [(along * d + side * e, 1.6) for d in (62, 135, 215) for e in (-1.2, 1.2)] + [(-along * 78 + side * e, 0.8) for e in (-1.6, -0.5, 0.5, 1.6)]
    for to, tz in ties:
        a, b = Vector((to.x * 0.012, to.y * 0.012, z - 3)), Vector((to.x, to.y, tz))
        d = (b - a).normalized()
        x = d.cross(Vector((0, 0, 1))).normalized() * 0.22
        y = d.cross(x).normalized() * 0.22
        h.loft("Iron", [tuple(a + q) for q in (x, y, -x, -y)], [tuple(b + q) for q in (x, y, -x, -y)])


def newtheatre(h, s):
    body = tidy(s.poly, 0.8)
    curtain(h, body, 0, 7.5, 7.5, "Glass", "Wall", 5.0, 1.2, 0.25)
    h.lid("Flat", body, 7.5)
    for w in h.walls(body):
        h.pane("Wall", w, 0, w.len, 5.4, 8.3, 0.3)
        h.pane("Wall", w, 0, w.len, 5.4, 8.3, -0.3)
    for g, p in s.parts:
        if g.area < 90:
            continue
        inner = tidy(g, 0.6)
        high = 27 if 700 < g.area < 1300 else 16.5 if g.area < 700 else 13.5
        h.solid_block("Wall", inner, 7, high, "Flat")
        for w in h.walls(inner):
            h.pane("Trim", w, 0, w.len, high - 0.8, high + 0.02, 0.15)
            for x in spots(w.len, 3.2) if w.len > 8 else []:
                h.pane("Glass", w, x - 0.4, x + 0.4, 9, high - 2, 0.06)


def slavin(h, s):
    for i, k in enumerate((14, 12.6, 11.2)):
        h.solid_block("Pave", box(-k, -k, k, k), i * 0.6, i * 0.6 + 0.6, "Pave")
    z = 1.8
    h.solid_block("Wall", box(-5.6, -5.6, 5.6, 5.6), z, 12, "Stone")
    for i in range(6):
        side = ((-7.6, -7.6 + i * 3.04), (7.6, -7.6 + i * 3.04)) if 0 < i < 5 else ()
        for x, y in ((-7.6 + i * 3.04, -7.6), (-7.6 + i * 3.04, 7.6), *side):
            h.block("Trim", (x, y), Vector((1, 0)), 0.95, 0.95, z, 10)
    h.solid_block("Trim", box(-9.1, -9.1, 9.1, 9.1), 10, 11.2, "Stone")
    h.solid_block("Stone", box(-6.2, -6.2, 6.2, 6.2), 11.2, 13, "Stone")
    w = h.wall((-5.6, -5.6), (5.6, -5.6))
    h.pane("Gold", w, 4.2, 7.0, z, 8.6, 0.05)
    h.loft("Wall", [(-1.7, -1.7, 13), (1.7, -1.7, 13), (1.7, 1.7, 13), (-1.7, 1.7, 13)], [(-1, -1, 38), (1, -1, 38), (1, 1, 38), (-1, 1, 38)])
    h.solid_block("Stone", box(-1.4, -1.4, 1.4, 1.4), 38, 39, "Stone")
    statue(h, 0, 0, 39, 7.5, "Copper")  # the soldier lifting the banner
    h.block("Copper", (0.9, 0), Vector((1, 0)), 0.16, 0.16, 42, 49.5)
    h.block("Copper", (1.9, 0), Vector((1, 0)), 1.9, 0.1, 47, 49.3)


def radio(h, s):
    for g, p in sorted(s.parts, key=lambda q: q[1].get("h", 0)):
        top, low = p.get("h", 4.2), p.get("from", 0)
        n = len(p["g"][0])
        g = tidy(g, 0.3)
        pyramid = n == 5 and g.area > 100 and p.get("roof") is None and (low or top == 16.8) and g.length / math.sqrt(g.area) < 4.2
        if pyramid:
            low = low or 4.2
            c0, u, long, wide = axes(g)
            half = (long + wide) / 4
            h.solid_block("Steel", Polygon(square(c0.x, c0.y, half, u)), low, top, "Steel")
            if low:
                h.face("Rust", [(*q, low) for q in square(c0.x, c0.y, half, u)], (0, 0, -1))
            for w in h.walls(Polygon(square(c0.x, c0.y, half, u))):
                h.pane("Glass", w, 0.5, w.len - 0.5, low + 1.0, top - 0.8, 0.05)
                k = max(2, round(w.len / 3.4))
                for j in range(k + 1):
                    x = 0.4 + (w.len - 0.8) * j / k
                    h.pane("Rust", w, x - 0.2, x + 0.2, low, top, 0.12)
        elif g.area > 60:
            curtain(h, g, low, top, 4.2, "Glass", "Wall", 3.4, 1.5)
            h.lid("Flat", g, top)
    h.block("Iron", (-2, -8), Vector((1, 0)), 0.5, 0.5, 60, 84)


def bank(h, s):
    tower = max((g for g, p in s.parts if p.get("h", 0) > 100), key=lambda g: g.area)
    low = tidy(s.poly, 0.5)
    curtain(h, low, 0, 15, 3.75, "Glass", "Wall", 2.4, 1.2, 0.14)
    h.lid("Flat", low, 15)
    t = tidy(tower, 0.3)
    curtain(h, t, 14, 106, 3.68, "Glass", "Wall", 0, 1.4, 0.16)
    h.lid("Flat", t, 106)
    c = t.centroid
    crown = tidy(t.buffer(-2.5, join_style="mitre"), 0.3)
    h.solid_block("Wall", crown, 106, 111.6, "Flat")
    h.block("Iron", (c.x, c.y), Vector((1, 0)), 0.4, 0.4, 111, 122)
    w = facing(h, t, 0.8, -0.6, 4)
    h.text(w, w.len / 2, 107.2, 2.6, "NBS", "Gold", -2.2, w.len - 6)


def euroveatower(h, s):
    ring = tidy_ring(s.poly.exterior.coords, 0.05)
    p = Polygon(ring)
    c = p.centroid
    from shapely import affinity

    steps = [(0, 1.0), (30, 1.0), (62, 0.99), (95, 0.97), (128, 0.95), (168, 0.93)]
    for (z0, k0), (z1, k1) in zip(steps, steps[1:]):
        g = affinity.scale(p, (k0 + k1) / 2, (k0 + k1) / 2, origin=c)
        curtain(h, g, z0, z1, 3.36, "Glass", "Trim", 0, 0.95, 0.3)
        h.lid("Trim", g, z1)
    top = affinity.scale(p, 0.8, 0.8, origin=c)
    h.solid_block("Wall", top, 168, 172, "Flat")


def eurovea(h, s):
    body = tidy(s.poly, 1.0)
    curtain(h, body, 0, 18, 4.5, "Glass", "Wall", 6, 1.5, 0.2)
    h.lid("Flat", body, 18)
    for w in h.walls(body):
        h.pane("Trim", w, 0, w.len, 17.4, 18.9, 0.25)
    for g, p in s.parts:
        if g.area > 350:
            inner = tidy(g.buffer(-3, join_style="mitre"), 1.0)
            curtain(h, inner, 18, 25, 3.5, "Glass", "Trim", 4, 1.2)
            h.lid("Flat", inner, 25)
    for w in sorted((w for w in h.walls(body)), key=lambda w: -w.len)[:5]:
        h.text(w, w.len / 2, 13.2, 2.6, "eurovea", "Letters", 0.4, w.len - 4)


def aupark(h, s):
    for g, p in s.parts:
        g = tidy(g, 0.2)
        curtain(h, g, 0, p["h"], 3.6, "Glass", "Trim", 2.8, 0.7, 0.12)
        h.lid("Flat", g, p["h"])
        h.ring("Trim", tidy_ring(g.exterior.coords, 0.05), 0, 0.4, p["h"], p["h"] + 1.2)
    top = max(s.parts, key=lambda q: q[1]["h"])
    for w in sorted(h.walls(top[0]), key=lambda w: -w.len)[:2]:
        h.text(w, w.len / 2, 90.5, 3.0, "AUPARK TOWER", "Letters", 0.4, w.len - 3)


def parliament(h, s):
    body = tidy(s.poly, 0.6)
    curtain(h, body, 0, 7, 3.5, "Glass", "Wall", 3, 1.4, 0.2)
    h.lid("Pave", body, 7)
    for g, p in s.parts:
        inner = tidy(g.buffer(-0.8, join_style="mitre"), 0.6)
        high = 22 if 200 < g.area < 800 and abs(g.centroid.x) < 30 else 15
        if g.area < 130:
            continue
        h.solid_block("Wall", inner, 7, high, "Flat")
        for w in h.walls(inner):
            for x in spots(w.len, 2.6) if w.len > 4 else []:
                for z in (8.2, 11.8) + ((15.6, 18.8) if high > 16 else ()):
                    h.pane("Glass", w, x - 0.75, x + 0.75, z, z + 2.0, 0.06)
    c = max((g for g, p in s.parts if 200 < g.area < 800), key=lambda g: g.area).centroid
    h.block("Iron", (c.x, c.y), Vector((1, 0)), 0.25, 0.25, 22, 34)
    f = [h.wall((c.x, c.y), (c.x + 5, c.y)), h.wall((c.x + 5, c.y), (c.x, c.y))]
    for z, col in ((33, "Flagw"), (32, "Flagb"), (31, "Flagr")):
        for w in f:
            h.pane(col, w, 0.1, 4.9, z - 1, z, 0.03)


# ------------------------------------------------------------------------------ in the squares and over the river
def ganymede(h, s):
    """Ganymede's fountain of 1888: the eagle carries the boy off, over four children on fish."""
    h.turned("Pave", 0, 0, [(4.6, 0), (4.6, 0.3), (4.3, 0.31)], 20)
    h.turned("Stone", 0, 0, [(4.2, 0.2), (4.2, 0.95), (3.8, 1.0), (3.8, 0.6)], 20)
    h.turned("Shop", 0, 0, [(3.8, 0.75), (0, 0.751)], 20)
    h.turned("Stone", 0, 0, [(1.1, 0.6), (0.8, 1.6), (0.6, 2.8), (1.0, 3.2), (1.0, 3.4), (0, 3.41)], 10)
    for i in range(4):
        a = math.pi / 4 + math.pi * i / 2
        statue(h, 1.5 * math.cos(a), 1.5 * math.sin(a), 1.0, 1.0, "Copper")
    statue(h, 0, 0, 3.4, 1.9, "Copper")
    for k in (-1, 1):  # the wings
        h.solid("Copper", [(0, 0.2, 4.3), (0, 0.35, 4.9), (k * 1.7, 0.5, 6.2), (k * 1.9, 0.45, 5.2)], [(0, 1, 2, 3)])
        h.solid("Copper", [(0, 0.24, 4.3), (0, 0.39, 4.9), (k * 1.7, 0.54, 6.2), (k * 1.9, 0.49, 5.2)], [(3, 2, 1, 0)])


def gothictower(h, s):
    """The old top of the Franciscan tower, open below, in the park."""
    r = 2.4
    h.turned("Pave", 0, 0, [(3.4, 0), (3.4, 0.3), (0, 0.31)], 8, math.pi / 8)
    ring = h.ngon(6, r, 0, 0)
    for x, y in ring:
        h.turned("Stone", x, y, [(0.42, 0.3), (0.38, 5.4), (0.42, 5.5), (0.3, 6.6), (0, 8.2)], 6)
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        for w in (h.wall((ax, ay), (bx, by)), h.wall((bx, by), (ax, ay))):
            m = w.len / 2
            for side in (-1, 1):  # the wall over a pointed arch
                arch = [q for q in h.arc(m, m - 0.35, 3.0, 1.7, "pointed") if (q[0] - m) * side >= -0.01]
                arch.sort(key=lambda q: q[1])
                h.shape("Stone", w, [(m + side * m, 3.0), (m + side * m, 5.4), (m, 5.4), *reversed(arch)], 0.06)
            h.pane("Trim", w, 0, w.len, 5.3, 5.7, 0.1)
    h.turned("Stone", 0, 0, [(r, 5.6), (1.5, 7.6), (0.75, 10.2), (0.12, 12.6)], 6)
    h.turned("Trim", 0, 0, [(0, 12.4), (0.4, 12.8), (0, 13.3)], 6)


def fountain(h, s):
    """Maximilian's fountain of 1572 on the main square, with the knight on his column."""
    h.turned("Pave", 0, 0, [(6.4, 0), (6.4, 0.25), (5.6, 0.26)], 16)
    h.turned("Stone", 0, 0, [(5.0, 0.2), (5.0, 1.15), (4.6, 1.2), (4.6, 0.7)], 16)
    h.turned("Shop", 0, 0, [(4.6, 0.9), (0, 0.901)], 16)
    h.turned("Stone", 0, 0, [(0.9, 0.7), (0.8, 2.2), (1.5, 2.6), (1.55, 2.8), (0.5, 2.85)], 12)
    h.turned("Stone", 0, 0, [(0.42, 2.8), (0.36, 6.2), (0.62, 6.5), (0.62, 6.8), (0, 6.81)], 10)
    for i in range(4):
        a = math.pi / 4 + math.pi * i / 2
        statue(h, 1.15 * math.cos(a), 1.15 * math.sin(a), 1.3, 1.1)
    statue(h, 0, 0, 6.8, 2.2)
    h.block("Stone", (0.5, 0), Vector((1, 0)), 0.08, 0.08, 6.9, 9.4)


def cumil(h, s):
    """Čumil, the bronze man looking out of a manhole."""
    h.turned("Iron", 0, 0, [(0.62, 0), (0.62, 0.05), (0.4, 0.06)], 16)
    h.turned("Dark", 0, 0, [(0.45, 0.065), (0, 0.066)], 16)
    h.block("Bronze", (0, 0), Vector((1, 0)), 0.62, 0.3, 0.02, 0.3)
    for k in (-1, 1):
        h.block("Bronze", (0.24 * k, -0.33), Vector((0.5 * -k, 1)).normalized(), 0.5, 0.14, 0.06, 0.2)
    h.turned("Bronze", 0, -0.22, [(0, 0.22), (0.15, 0.3), (0.16, 0.42), (0.09, 0.52)], 9)
    h.turned("Bronze", 0, -0.22, [(0.24, 0.45), (0.23, 0.48), (0.15, 0.5), (0.13, 0.58), (0, 0.6)], 10)


def column(h, s):
    """The Holy Trinity column of 1713 in Rybné námestie, put up after the plague."""
    for i, k in enumerate((3.4, 2.9, 2.4)):
        h.solid_block("Pave", box(-k, -k, k, k), i * 0.3, i * 0.3 + 0.3, "Pave")
    h.solid_block("Stone", box(-1.5, -1.5, 1.5, 1.5), 0.9, 3.6, "Stone")
    h.solid_block("Stone", box(-1.8, -1.8, 1.8, 1.8), 3.6, 4.0, "Stone")
    for x in (-1.4, 1.4):
        for y in (-1.4, 1.4):
            statue(h, x, y, 4.0, 1.9)
    h.turned("Stone", 0, 0, [(0.7, 4), (0.6, 4.6), (0.5, 11), (0.95, 11.5), (0.95, 11.9), (0, 11.91)], 10)
    h.turned("Cloud", 0, 0, [(0.4, 11.9), (1.2, 12.6), (1.1, 13.3), (0, 13.9)], 8)
    statue(h, -0.4, 0, 13.4, 1.6, "Gold")
    statue(h, 0.4, 0, 13.4, 1.6, "Gold")
    h.turned("Gold", 0, 0, [(0, 14.9), (0.55, 15.4), (0, 15.9)], 8)


COLOURS = {
    "castle": dict(Wall="f2efe6", Trim="e2ddcf", Stone="c9b99a", Tile="b0563a", Rock="7f8566", Gold="d8a93a"),
    "martin": dict(Wall="e4dbc8", Trim="cfc4ad", Stone="b9ab92", Tower="cbbd9f", Slate="6f5a4e", Copper="76a893"),
    "michael": dict(Wall="f1ead9", Trim="fbf8ef", Stone="b9ab92", Copper="7fb09c"),
    "townhall": dict(Wall="ddd0ae", Trim="f5eedd", Yellow="e4b758", Stone="b9ab92", Tile="a35236", Plinth="a79d8e", Copper="7fb09c"),
    "primate": dict(Wall="e8b9a4", Trim="f8f1e4", Plinth="cbbfae", Tile="96503c"),
    "bluechurch": dict(Wall="b9d7ea", Trim="f4f8fa", Tile="4f8fc0", Plinth="d5e4ee"),
    "theatre": dict(Wall="e9e0cb", Trim="f8f3e6", Slate="6f7f7a", Copper="7aa896", Plinth="b8afa0"),
    "president": dict(Wall="f4efe2", Trim="fffdf6", Roof="8f5a46", Plinth="cfc6b4", Flagw="f4f4f4", Flagb="2d4f9e", Flagr="c4262e"),
    "ufo": dict(Leg="d9dbdc", White="eceeee", Iron="8b9196", Glass="33505c"),
    "newtheatre": dict(Wall="ddd2bd", Trim="c3b69e", Glass="46606c"),
    "slavin": dict(Wall="e6dfcf", Trim="f2ede0", Stone="d2c8b4", Copper="55524a"),
    "reduta": dict(Wall="e6d3ac", Trim="f8f1df", Slate="5f6b66", Plinth="a79d8e"),
    "museum": dict(Wall="e2cfa3", Trim="f4ead2", Stone="d6c6a2", Tile="99523c", Plinth="b0a48c"),
    "radio": dict(Wall="a7a196", Steel="7b4a35", Rust="5d3526", Glass="55483f"),
    "station": dict(Wall="ecdcb4", Trim="fbf6e8", Tile="9c4f3a", Plinth="b8afa0", Board="1f3f7a"),
    "bank": dict(Wall="d9d3c6", Trim="e8e3d8", Glass="3f6675"),
    "market": dict(Wall="e8d3a0", Trim="f8f2e2", Tin="8f9a96", Plinth="a79d8e"),
    "euroveatower": dict(Wall="d8dadb", Trim="f2f2f0", Glass="46687a"),
    "trinity": dict(Wall="ecd6ae", Trim="fbf5e6", Copper="7fb09c", Tile="9c4f3a", Plinth="b8afa0"),
    "jesuit": dict(Wall="f0e6cb", Trim="fbf7ec", Stone="c9bfa9", Tile="9c4f3a", Plinth="b8afa0"),
    "franciscan": dict(Wall="efe2c2", Trim="fbf7ec", Tile="9c4f3a", Plinth="b8afa0", Stone="c9bfa9", Copper="7fb09c"),
    "clarissine": dict(Wall="ddd2bd", Trim="cabfa8", Stone="b9ab92", Tile="8f4a38"),
    "carlton": dict(Wall="efe3c6", Trim="fbf7ec", Slate="59605f", Plinth="b8afa0"),
    "parliament": dict(Wall="ece7dc", Trim="d8d2c5", Glass="3f5560", Flagw="f4f4f4", Flagb="2d4f9e", Flagr="c4262e"),
    "aupark": dict(Wall="d8dadb", Trim="b9c3c9", Glass="41677c"),
    "eurovea": dict(Wall="e8e4da", Trim="f2f0ea", Glass="4b6a78", Letters="ffffff"),
    "synagogue": dict(Wall="e3cfa4", Trim="f6eeda", Plinth="b8afa0"),
    "fountain": dict(Stone="bdb29c", Shop="5f93a6"),
    "ganymede": dict(Stone="d5ccb8", Shop="5f93a6", Copper="5f7f70"),
    "gothictower": dict(Stone="b3a588", Trim="cabd9f"),
    "cumil": dict(Bronze="6b4f2e"),
    "column": dict(Stone="d9d0bd", Cloud="e9e4d8"),
}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in args[1:] or COLOURS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", name)
        s = Site(name)
        h = House(**COLOURS[name])
        try:
            globals()[name](h, s)
        except Exception:
            import traceback

            traceback.print_exc()
            continue
        ob = export(h, f"ba_{name}", s.c, args[0])
        if "--render" in sys.argv:
            render(ob, f"{args[0]}/{name}.png", max(ob.dimensions.x, ob.dimensions.y) * (0.5 if name == "ufo" else 1), ob.dimensions.z)


if __name__ == "__main__":
    main()
