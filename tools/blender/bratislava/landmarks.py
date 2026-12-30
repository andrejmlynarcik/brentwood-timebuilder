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


def outer_wall(poly, w):
    """True for a wall on the outside of a ring building, false for a courtyard wall."""
    q = w.p(w.len / 2, 0, 0)
    return w.n.x * (poly.centroid.x - q[0]) + w.n.y * (poly.centroid.y - q[1]) < 0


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


def ball(h, mat, at, rx, ry, rz, u=Vector((1, 0)), n=10, m=5):
    """A round lump: a head, a helmet, a cloud. rx runs along u."""
    v = Vector((-u.y, u.x))
    c = Vector(at)
    ring = lambda k: [
        c + Vector((*(u * rx * math.cos(a) * math.sin(k) + v * ry * math.sin(a) * math.sin(k)), -rz * math.cos(k)))
        for a in (math.pi * 2 * i / n for i in range(n))
    ]
    rows = [ring(math.pi * j / m) for j in range(1, m)]
    foot, top = c - Vector((0, 0, rz)), c + Vector((0, 0, rz))
    for i in range(n):
        j = (i + 1) % n
        h.face(mat, [foot, rows[0][i], rows[0][j]], (0, 0, -1))
        h.face(mat, [top, rows[-1][i], rows[-1][j]], (0, 0, 1))
        for lo, hi in zip(rows, rows[1:]):
            h.face(mat, [lo[i], lo[j], hi[j], hi[i]], (lo[i] + hi[j]) / 2 - c)


def limb(h, mat, pts, n=7):
    """A bent tube through points of (x, y, z, radius): an arm, a banner's pole, a ray."""
    p = [Vector(q[:3]) for q in pts]
    rows = []
    for i, q in enumerate(pts):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        a = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = d.cross(a)
        rows.append([p[i] + (a * math.cos(t) + b * math.sin(t)) * q[3] for t in (math.pi * 2 * k / n for k in range(n))])
    for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            j = (k + 1) % n
            mid = (lo[k] + lo[j] + hi[k] + hi[j]) / 4
            h.face(mat, [lo[k], lo[j], hi[j], hi[k]], mid - (p[i] + p[i + 1]) / 2)
    for row, q, d in ((rows[0], p[0], p[0] - p[1]), (rows[-1], p[-1], p[-1] - p[-2])):
        if (row[0] - row[n // 2]).length > 0.02:
            h.face(mat, row, d)


def figure(h, x, y, z, high, mat="Stone", u=Vector((1, 0)), raised=0.0):
    """A robed figure with a head, shoulders and arms, facing square to u. raised lifts the right arm."""
    k = high / 1.8
    v = Vector((-u.y, u.x))
    at = lambda a, b, c: (x + (u.x * a + v.x * b) * k, y + (u.y * a + v.y * b) * k, z + c * k)
    h.turned(mat, x, y, [(0.3 * k, z), (0.34 * k, z + 0.1 * k), (0.23 * k, z + 0.85 * k), (0.2 * k, z + 1.0 * k)], 8)
    ball(h, mat, at(0, 0, 1.18), 0.27 * k, 0.17 * k, 0.28 * k, u, 8, 4)
    ball(h, mat, at(0, -0.02, 1.62), 0.12 * k, 0.13 * k, 0.17 * k, u, 8, 4)
    limb(h, mat, [(*at(-0.25, 0, 1.32), 0.08 * k), (*at(-0.33, -0.1, 1.02), 0.075 * k), (*at(-0.08, -0.26, 1.0), 0.06 * k)], 6)
    limb(h, mat, [(*at(0.25, 0, 1.32), 0.08 * k), (*at(0.36, -0.12, 1.05 + 0.4 * raised), 0.075 * k), (*at(0.24 + 0.2 * raised, -0.28, 1.1 + 0.85 * raised), 0.06 * k)], 6)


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
    """Built as a Protestant church, which had to do without a tower: a wide white front under a great roof."""
    e = 13.5
    h.shell("Wall", s.poly, 0, e)
    w = facing(h, s.poly, -0.86, -0.51)  # the front on Františkánske námestie
    dress(h, s.poly, [(5, 1.7, 5.4, "round", "ledge")], 5.6, e, corner=False, only=lambda q: q.n.dot(w.n) < 0.9, least=6)
    strip = Polygon([w.p(q, 0, d)[:2] for q, d in ((-2, 2), (w.len + 2, 2), (w.len + 2, -0.7), (-2, -0.7))])
    h.roof("Tile", s.poly.difference(strip), e, 0.95, 0.5, most=12)  # it starts behind the front
    m = w.len / 2
    w.poly("Wall", [(0, e - 0.6), (w.len, e - 0.6), (w.len, e), (w.len - 6, e + 3.6), (6, e + 3.6), (0, e)], -0.9, 0.12)
    for a, b, z0, z1 in ((0, 6, e, e + 3.6), (w.len, w.len - 6, e, e + 3.6), (6, w.len - 6, e + 3.6, e + 3.6)):
        w.poly("Trim", [(a, z0 - 0.45), (b, z1 - 0.45), (b, z1 + 0.1), (a, z0 + 0.1)], -1.0, 0.45)
    w.rect("Plinth", 0, w.len, 0, 0.8, 0, 0.15)
    for x in (m - 9.6, m - 3.4, m + 3.4, m + 9.6):
        h.opening(w, x, 5.7, 1.8, 4.2, "Stone", "round", "ledge")
    for x in (m - 9.6, m, m + 9.6):  # the round windows over them
        r, z = (1.05, 11.9) if x == m else (0.75, 11.6)
        h.shape("Stone", w, h.ngon(16, r + 0.22, x, z), 0.2)
        h.shape("Glass", w, h.ngon(16, r, x, z), 0.23)
    for x in (m - 4.6, m + 4.6):
        h.opening(w, x, 1.8, 1.7, 2.6, "Stone", "round")
    for x in (m - 9.6, m + 9.6):
        h.door(w, x, 1.8, 3.2, "Stone", arch=False)
    w.rect("Stone", m - 2.2, m - 1.5, 0, 4.9, 0, 0.35)
    w.rect("Stone", m + 1.5, m + 2.2, 0, 4.9, 0, 0.35)
    w.rect("Stone", m - 2.5, m + 2.5, 4.9, 5.4, 0, 0.6)
    h.door(w, m, 2.4, 4.4, "Stone")
    x, y, _ = w.p(m, 0, 0.3)
    for i in range(12):  # the gilded sunburst over the door
        a = math.pi * 2 * i / 12
        w.poly("Gold", [(m + math.cos(a + t) * r, 6.9 + math.sin(a + t) * r * 1.2) for r, t in ((0.5, -0.2), (1.15, 0), (0.5, 0.2))], 0.1, 0.3)
    h.shape("Gold", w, h.ngon(12, 0.55, m, 6.9), 0.32)
    x, y, _ = w.p(m, 0, -9.5)
    h.cross(x, y, e + 11.2, 2.6, "Iron", w.a)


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
    """The street front on Heydukova: seven tall square pillars before a red wall with lattice windows."""
    e = 13
    w = facing(h, s.poly, 0.76, -0.65, 8)
    h.shell("Wall", s.poly, 0, e)
    dress(h, s.poly, [(6.2, 1.3, 4.2, "round", None), (1.6, 1.2, 2.2, "flat", None)], 3.0, e, only=lambda q: q.n.dot(w.n) < 0.95)
    h.lid("Flat", s.poly, e)
    h.ring("Trim", tidy_ring(s.poly.exterior.coords), 0, 0.35, e, e + 1.1)
    deep, k, top = 2.6, 7, 12.2
    h.pane("Red", w, 0, w.len, 0, top, 0.04)
    for i in range(k):
        x = 0.5 + (w.len - 1) * i / (k - 1)
        w.rect("Pillar", x - 0.42, x + 0.42, 0, top - 0.5, deep - 0.84, deep)
        w.rect("Pillar", x - 0.54, x + 0.54, 0, 0.7, deep - 0.96, deep + 0.12)
        for j in range(1, 6):  # the joints of the blocks
            z = 0.7 + j * 1.8
            h.pane("Plinth", w, x - 0.42, x + 0.42, z, z + 0.07, deep + 0.01)
        w.poly("Pillar", [(x - 0.42, top - 1.3), (x + 0.42, top - 1.3), (x + 0.66, top - 0.5), (x - 0.66, top - 0.5)], deep - 0.96, deep + 0.14)
        if i < k - 1:
            m = x + (w.len - 1) / (k - 1) / 2
            for z, high, kind in ((1.5, 2.9, "flat"), (6.2, 3.8, "round")):
                h.opening(w, m, z, 0.95, high, "Plinth", kind, bars=False)
                for t in range(1, int(high / 0.5)):
                    h.pane("Plinth", w, m - 0.42, m + 0.42, z + t * 0.5 - 0.04, z + t * 0.5 + 0.04, 0.13)
                h.pane("Plinth", w, m - 0.04, m + 0.04, z + 0.1, z + high - 0.2, 0.135)
            for t in range(7):  # the railing between the pillars
                a = x + 0.5 + t * ((w.len - 1) / (k - 1) - 1.0) / 6
                h.pane("Iron", w, a - 0.03, a + 0.03, 0, 1.6, deep - 0.4)
            h.pane("Iron", w, x + 0.4, x + (w.len - 1) / (k - 1) - 0.4, 1.45, 1.55, deep - 0.39)
    w.rect("Pillar", -0.1, w.len + 0.1, top - 0.5, e + 0.5, 0, deep + 0.15)
    w.rect("Plinth", -0.25, w.len + 0.25, e + 0.5, e + 0.95, -0.2, deep + 0.45)
    w.rect("Plinth", 0, w.len, 0, 0.25, 0, deep + 0.2)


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


def slovak_flag(h, w, L, z0, sh, d=0.035, reverse=False):
    """Three stripes of the Slovak flag and the coat of arms near the hoist: red shield with white
    border, white double cross and blue three hills. reverse for the face seen from the other side."""
    for k, col in enumerate(("Flagr", "Flagb", "Flagw")):
        h.pane(col, w, 0.0, L, z0 + k * sh, z0 + (k + 1) * sh, d)
    cx = (L - 0.64 * sh) if reverse else 0.64 * sh
    cy = z0 + 1.5 * sh
    hh, ww = 1.70 * sh, 0.60 * sh

    def shield(k):
        a, b = ww * k, hh * k
        return [(cx - a, cy + b * 0.42), (cx - a, cy + b * 0.06), (cx - a * 0.64, cy - b * 0.32),
                (cx, cy - b * 0.5), (cx + a * 0.64, cy - b * 0.32), (cx + a, cy + b * 0.06), (cx + a, cy + b * 0.42)]

    w.poly("Flagw", shield(1.0), d + 0.004, d + 0.02)
    w.poly("Flagr", shield(0.82), d + 0.021, d + 0.028)
    for a0, a1, b0, b1 in ((-0.09, 0.09, -0.23, 0.34), (-0.31, 0.31, 0.17, 0.30), (-0.25, 0.25, -0.02, 0.09)):
        w.rect("Flagw", cx + a0 * sh, cx + a1 * sh, cy + b0 * hh * 0.5, cy + b1 * hh * 0.5, d + 0.029, d + 0.036)
    hills = [(cx - 0.48 * sh, cy - 0.30 * hh * 0.5), (cx - 0.34 * sh, cy - 0.17 * hh * 0.5), (cx - 0.18 * sh, cy - 0.29 * hh * 0.5),
             (cx, cy - 0.09 * hh * 0.5), (cx + 0.18 * sh, cy - 0.29 * hh * 0.5), (cx + 0.34 * sh, cy - 0.17 * hh * 0.5),
             (cx + 0.48 * sh, cy - 0.30 * hh * 0.5), (cx, cy - 0.43 * hh * 0.5)]
    w.poly("Flagb", hills, d + 0.037, d + 0.044)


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
    g = h.wall((c.x + 2.6, c.y), (c.x, c.y))
    slovak_flag(h, f, 2.5, e + 10.6, 0.6, 0.03)
    slovak_flag(h, g, 2.5, e + 10.6, 0.6, 0.03, reverse=True)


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
    # The front is the west end: a temple gable over tall pillars, with a stone group on either side.
    left, right = Vector((-44.9, 4.2)), Vector((-43.6, -12.6))
    w = h.wall(tuple(left), tuple(right))
    front = Polygon([left, right, right - w.n.to_2d() * 6, left - w.n.to_2d() * 6]).buffer(0.3)
    dress(h, p, [(1.4, 1.5, 2.2, "flat", None), (5.6, 1.6, 2.8, "flat", "ledge"), (10.2, 1.6, 2.6, "flat", None), (14.0, 1.4, 1.5, "flat", None)],
          3.6, e, band=(4.6,), least=3, only=lambda q: not front.contains(Point((q.p(0, 0, 0)[0] + q.p(q.len, 0, 0)[0]) / 2, (q.p(0, 0, 0)[1] + q.p(q.len, 0, 0)[1]) / 2)))
    h.roof("Tile", tidy(s.poly.buffer(-1.5, join_style="mitre").buffer(1.5, join_style="mitre", mitre_limit=2), 1.0), e, 0.6, 0.5, most=5)
    m, n = w.len / 2, w.len
    w.rect("Front", 0, n, 0, e + 0.6, -5, 0.9)
    w.rect("Stone", -0.15, n + 0.15, 0, 1.4, -5, 1.05)
    w.rect("Stone", -0.1, n + 0.1, 5.6, 6.1, -5, 1.15)
    for i in range(1, 9):  # the grooves of the ground floor
        h.pane("Stone", w, 0, n, 1.4 + i * 0.47, 1.45 + i * 0.47, 0.91)
    for x in (m - 5.0, m - 1.7, m + 1.7, m + 5.0):
        w.rect("Trim", x - 0.55, x + 0.55, 6.1, 14.6, 0.9, 1.35)
        w.rect("Trim", x - 0.7, x + 0.7, 14.1, 14.6, 0.9, 1.5)
    for x in (m - 3.35, m, m + 3.35):
        h.pane("Frame", w, x - 1.05, x + 1.05, 6.4, 13.8, 0.94)
        for z0, z1 in ((6.5, 8.6), (8.8, 11.2), (11.4, 13.7)):
            h.pane("Glass", w, x - 0.95, x - 0.05, z0, z1, 0.97)
            h.pane("Glass", w, x + 0.05, x + 0.95, z0, z1, 0.97)
    w.rect("Trim", -0.2, n + 0.2, 14.6, 15.1, -5, 1.3)
    h.text(w, m, 15.45, 0.95, "SLOVENSKÉ NÁRODNÉ MÚZEUM", "Dark", 0.95, n - 3)
    w.rect("Trim", -0.5, n + 0.5, e, e + 0.7, -5, 1.7)
    w.poly("Tile", [(-0.8, e + 0.7), (n + 0.8, e + 0.7), (m, e + 5.6)], -14, 1.7)
    h.shape("Front", w, [(0.9, e + 1.1), (n - 0.9, e + 1.1), (m, e + 4.8)], 1.75)
    for a, b in ((-0.9, m), (n + 0.9, m)):
        w.poly("Trim", [(a, e + 0.7), (a, e + 1.15), (b, e + 6.1), (b, e + 5.5)], 1.2, 2.0)
    w.rect("Stone", m - 2.9, m + 2.9, 0, 5.2, 0.9, 2.0)  # the porch
    w.poly("Stone", [(m - 3.1, 5.2), (m + 3.1, 5.2), (m + 1.6, 5.9), (m - 1.6, 5.9)], 0.9, 2.2)
    h.pane("Wood", w, m - 1.3, m + 1.3, 0.8, 4.4, 2.03)
    h.pane("Glass", w, m - 1.1, m - 0.1, 1.8, 4.2, 2.06)
    h.pane("Glass", w, m + 0.1, m + 1.1, 1.8, 4.2, 2.06)
    for x in (2.0, n - 2.0):
        w.rect("Stone", x - 1.2, x + 1.2, 6.1, 6.7, 0.9, 2.5)
        a, b, _ = w.p(x, 0, 1.8)
        figure(h, a, b, 6.7, 3.0, "Stone", Vector((-w.a.x, -w.a.y)))
        a, b, _ = w.p(x + 0.8, 0, 1.9)
        figure(h, a, b, 6.7, 1.7, "Stone", Vector((-w.a.x, -w.a.y)))
        h.opening(w, x + (0.6 if x < m else -0.6), 2.0, 1.3, 2.2, "Trim")
    for k in (0, 1, 2):
        w.rect("Pave", m - 4 - k, m + 4 + k, 0, 0.75 - 0.25 * k, 0.9, 3.0 + k)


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
    # The glass hall of 1988 before the old front, under two wide sloping roofs of ribbed metal.
    g = Polygon([(-19, -14), (6, -27.5), (12.5, -15.5), (-12.5, -2)])
    curtain(h, g, 0.0, 9.0, 4.5, "Shop", "Iron", 1.6, 0.3)
    q = [Vector(c) for c in g.exterior.coords[:-1]]
    mid, u, v = sum(q, Vector((0, 0))) / 4, (q[1] - q[0]).normalized(), (q[2] - q[1]).normalized()
    long, wide = (q[1] - q[0]).length / 2, (q[2] - q[1]).length / 2
    # Its back stands against the station, so the roofs reach out only to the front and sides.
    edge = lambda out: [mid + u * i * (long + out) + v * j for i, j in ((-1, -wide - out), (1, -wide - out), (1, wide), (-1, wide))]
    for (r0, z0), (r1, z1) in (((2.0, 3.7), (3.6, 4.6)), ((3.6, 4.6), (1.6, 5.7)), ((1.8, 7.7), (4.2, 8.4)), ((4.2, 8.4), (1.4, 10.6))):
        h.loft("Hall", [(*c, z0) for c in edge(r0)], [(*c, z1) for c in edge(r1)])
        lo, hi = edge(r0), edge(r1)
        if r1 < r0:  # the ribs
            for (a, b), (c, d) in (((lo[i], lo[(i + 1) % 4]), (hi[i], hi[(i + 1) % 4])) for i in (3, 0, 1)):
                k = int((b - a).length / 1.1)
                n = Vector(((b - a).y, -(b - a).x)).normalized() * 0.05
                for t in (i / k for i in range(1, k)):
                    e, f, g0 = a.lerp(b, t) + n, c.lerp(d, t) + n, (b - a).normalized() * 0.06
                    h.face("Rib", [(*(e - g0), z0 + 0.03), (*(e + g0), z0 + 0.03), (*(f + g0), z1 + 0.03), (*(f - g0), z1 + 0.03)], (n.x, n.y, 0.03))
    h.lid("Flat", Polygon(edge(1.35)), 10.62)
    f = edge(1.4)
    w = h.wall(tuple(f[0]), tuple(f[1]))
    h.text(w, w.len / 2, 10.8, 1.5, "BRATISLAVA HLAVNÁ STANICA", "Board", 0.1, w.len - 6)
    h.pane("Iron", w, 3, w.len - 3, 10.62, 10.8, 0.08)
    for x in (4 + i * (w.len - 8) / 5 for i in range(6)):
        h.block("Iron", w.p(x, 0, -0.1)[:2], w.a, 0.1, 0.1, 10.6, 12.2)


# ------------------------------------------------------------------------------ the twentieth century and after
def ufo(h, s):
    """The saucer on top of Most SNP. Its two legs and the stays belong to the bridge, which stands before
    anyone builds this: see pylon() in src/components/game/bridgeModel.ts."""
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
    """Eurovea Tower: a 168 m glass tower on a chamfered plan with floor-edge bands, slender white
    fins, a two-storey glazed shopping base and a finned crown."""
    from shapely import affinity

    p = tidy(Polygon(tidy_ring(s.poly.exterior.coords, 0.05)), 0.3)
    c = p.centroid
    H = 168.0
    pod = tidy(p.buffer(2.6, join_style="mitre", mitre_limit=2.0), 0.3)
    h.solid_block("Trim", pod, 0.0, 11.0, top="Roof")
    ribbons(h, pod, [(0.5, 4.3, "Panel"), (5.3, 9.7, "Panel")], glass="Glass", mull=2.8, ends=0.4, mat="Steel")
    for w in h.walls(pod):
        if w.len < 4:
            continue
        w.rect("Trim", 0, w.len, 4.3, 4.75, 0.0, 0.2)
        if w.len > 7:
            for x in spots(w.len, 8.0, 2.0):
                q = w.p(x, 0, 0.35)
                h.block("Trim", (q[0], q[1]), w.a, 0.8, 0.6, 0, 4.3)
    for w in sorted(h.walls(pod), key=lambda w: -w.len)[:3]:
        if w.len > 14:
            h.text(w, w.len / 2, 4.85, 0.62, "EUROVEA TOWER", "Letters", 0.16, w.len - 4.0)

    def g_at(z):
        k = 1.0 - 0.06 * (z / H)
        return affinity.scale(p, k, k, origin=c)

    # glass shaft, tapering in three lofted lengths
    for z0, z1 in ((0, 62), (62, 124), (124, H)):
        a = [(*q, z0) for q in g_at(z0).exterior.coords[:-1]]
        b = [(*q, z1) for q in g_at(z1).exterior.coords[:-1]]
        # loft the side walls between the matching rings
        n = len(a)
        h.solid("Glass", a + b, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    cap(h, "Trim", g_at(H), H, up=True)
    # floor-edge slabs every storey
    for i in range(1, 46):
        z = i * (H / 46.0)
        g = g_at(z)
        h.ring("Trim", list(g.exterior.coords[:-1]), 0.0, -0.17, z, z + 0.3)
    # slender white fins up the whole shaft
    wg = [tuple(q) for q in g_at(88).exterior.coords[:-1]]
    for i in range(len(wg)):
        w = h.wall(wg[i], wg[(i + 1) % len(wg)])
        if w.len < 2:
            continue
        for k, x in enumerate(spots(w.len, 3.1, 0.9)):
            w.rect("Trim", x - 0.12, x + 0.12, 11.0, 164.0 if k % 3 else H, 0.0, 0.36)
    # the open crown: fins rising above the roof, taller at the corners
    wt = [tuple(q) for q in g_at(164).exterior.coords[:-1]]
    for i in range(len(wt)):
        w = h.wall(wt[i], wt[(i + 1) % len(wt)])
        if w.len < 2:
            continue
        n = max(1, round(w.len / 2.6))
        for k in range(n + 1):
            x = w.len * k / n
            hi = H + 5.5 - 2.2 * abs(k / n - 0.5) * 2 if i % 2 == 0 else H + 4.2 - 1.8 * abs(k / n - 0.5) * 2
            w.rect("Trim", max(0.0, x - 0.16), min(w.len, x + 0.16), 160.0, hi, 0.0, 0.4)
    h.ring("Trim", list(g_at(H + 0.1).exterior.coords[:-1]), 0.0, 0.45, H, H + 0.6)
    inner = tidy(g_at(H + 0.6).buffer(-2.4, join_style="mitre"), 0.5)
    h.solid_block("Steel", inner, H + 0.6, H + 3.0, top="Trim")


def eurovea(h, s):
    """Eurovea: the long riverfront shopping mall with glazed shopfronts, stone fascia and sedum
    roofs, under white curved apartment and office blocks with ribbon windows, white balconies and
    roof terraces, and the sinuous glass atrium roof along the promenade."""
    lows, highs = [], []
    for g, p in s.parts:
        g = tidy(g, 0.14)
        if g.area < 45:
            continue
        fl = p.get("floors") or 3
        (highs if fl >= 4 else lows).append((g, fl))
    # --- the mall podium, part by part
    pod_roofs, fronts = [], []
    for g, fl in lows:
        z = {1: 7.7, 2: 10.4, 3: 13.2}.get(fl, 10.4)
        h.solid_block("Base", g, 0.0, z, top="Roof")
        lv = [(0.45, 4.0)]
        if z >= 10.4:
            lv.append((5.35, 8.15))
        if z >= 13.0:
            lv.append((9.1, 11.6))
        ribbons(h, g, lv, glass="Glass", mull=3.3, ends=0.55, mat="Steel")
        for w in h.walls(g):
            if w.len < 2.5:
                continue
            w.rect("Trim", 0, w.len, 4.0, 4.6, 0.0, 0.18)
            if z >= 10.4:
                w.rect("Trim", 0, w.len, z - 1.05, z - 0.6, 0.0, 0.24)
            mid = w.p(w.len / 2, 0, 0)
            if w.n.y < -0.55 and w.len > 13 and mid[1] < -14:
                fronts.append((w, z))
        parapet(h, "Trim", g, z, z + 0.8, 0.32)
        inner = eroded(g, 1.5, 0.35)
        if inner is not None and inner.area > 80:
            h.lid("Roof", inner, z + 0.1)
            pod_roofs.append((inner, z + 0.1))
    for w, z in sorted(fronts, key=lambda t: -t[0].len)[:5]:
        h.text(w, w.len / 2, 5.55, 1.15, "EUROVEA", "Letters", 0.22, min(w.len - 4.0, 13.0))

    # --- the white blocks above: glass cores between corrugated white panel bands
    for g, fl in highs:
        fh = 3.15
        n = min(fl, 15)
        top = n * fh
        bands = [(i * fh + 1.72, (i + 1) * fh, "Panel") for i in range(n)]
        trays(h, g, "Glass", bands, 0.0, top + 0.3, inset_d=0.45, lip="Trim", lip_h=0.2, top="Roof")
        for w in h.walls(g):
            if w.len < 6.5:
                continue
            for i in range(0, n, 3 if n > 5 else 2):
                zb = i * fh + 1.72 + (1.72 if i == 0 else 0.0)
                if zb + 1.1 > top:
                    continue
                for x in spots(w.len, 9.2, 2.8):
                    w.rect("Trim", x - 1.4, x + 1.4, zb - 0.16, zb + 0.04, 0.0, 1.0)
                    w.rect("Rail", x - 1.34, x + 1.34, zb + 0.04, zb + 1.06, 0.95, 1.02)
        # roof terrace: sedum, white parapet and a set-back glazed penthouse
        inner = eroded(g, 3.8, 0.5)
        if inner is not None and inner.area > 150:
            h.solid_block("Panel", inner, top + 0.3, top + 3.0, top="Roof")
            ribbons(h, inner, [(top + 1.0, top + 2.55)], glass="Glass", mull=2.4, ends=0.3, mat="Steel")
            parapet(h, "Trim", inner, top + 3.0, top + 3.45, 0.32)

    # --- the sinuous glass atrium along the promenade roof
    steps = 44
    x0, x1 = -224.0, -76.0
    half, rise, base = 3.2, 2.4, 10.5

    def y_at(x):
        return -2.2 + 5.2 * math.sin((x - x0) / 11.5)

    def arch(x, extra=0.0):
        yc = y_at(x)
        out = []
        for j in range(7):
            t = -1.0 + j / 3.0
            yy = yc + (half + extra) * t
            zz = base + (rise + extra) * max(0.0, 1.0 - t * t) ** 0.5
            out.append((x, yy, zz))
        return out

    prev = None
    for k in range(steps + 1):
        x = x0 + (x1 - x0) * k / steps
        sect = arch(x)
        if prev is not None:
            for j in range(6):
                h.face("Aqua", [prev[j], prev[j + 1], sect[j + 1], sect[j]], (0, 0, 1))
        else:
            h.face("Aqua", sect, (-1, 0, 0))
        if k == steps:
            h.face("Aqua", sect, (1, 0, 0))
        prev = sect
    # white steel ribs arching over the glass every few metres
    for k in range(0, steps + 1, 4):
        x = x0 + (x1 - x0) * k / steps
        r = arch(x, 0.14)
        for j in range(6):
            a, b = r[j], r[j + 1]
            h.face("Trim", [(a[0] - 0.11, a[1], a[2]), (b[0] - 0.11, b[1], b[2]), (b[0] + 0.11, b[1], b[2]), (a[0] + 0.11, a[1], a[2])],
                   (0, 0, 1))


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
    f = h.wall((c.x, c.y), (c.x + 5, c.y))
    g = h.wall((c.x + 5, c.y), (c.x, c.y))
    slovak_flag(h, f, 4.8, 30.0, 1.0, 0.04)
    slovak_flag(h, g, 4.8, 30.0, 1.0, 0.04, reverse=True)


# ------------------------------------------------------------------------------ in the squares and over the river
def ganymede(h, s):
    """Ganymede's fountain of 1888: the eagle carries the boy off, over a wide bowl and four children on fish."""
    h.turned("Pave", 0, 0, [(5.3, 0), (5.3, 0.25), (4.9, 0.26)], 28)
    h.turned("Stone", 0, 0, [(4.8, 0.2), (4.95, 0.45), (4.7, 0.6), (4.75, 0.95), (4.95, 1.05), (4.3, 1.1), (4.3, 0.6)], 28)
    h.turned("Shop", 0, 0, [(4.3, 0.85), (0, 0.851)], 28)
    h.turned("Stone", 0, 0, [(1.35, 0.6), (1.35, 1.5), (1.15, 1.6), (0.75, 1.75), (0.6, 2.9), (0.8, 3.2)], 12)
    h.turned("Stone", 0, 0, [(0.8, 3.2), (1.7, 3.45), (2.3, 3.8), (2.4, 4.0), (2.2, 4.02), (2.1, 3.9)], 28)
    h.turned("Shop", 0, 0, [(2.1, 3.93), (0, 3.931)], 24)
    h.turned("Stone", 0, 0, [(0.6, 3.9), (0.45, 4.2), (0.35, 4.9), (0.5, 5.2), (0.5, 5.4), (0.32, 5.65), (0.2, 5.95), (0, 5.96)], 12)
    for i in range(4):
        a = math.pi / 4 + math.pi * i / 2
        d = Vector((math.cos(a), math.sin(a)))
        t = Vector((d.y, -d.x))
        at = lambda r, side, z: (*(d * r + t * side), z)
        limb(h, "Copper", [(*at(1.5, -0.6, 1.25), 0.02), (*at(1.75, -0.25, 1.05), 0.2), (*at(1.85, 0.25, 1.05), 0.24), (*at(1.9, 0.65, 1.2), 0.14), (*at(1.85, 0.8, 1.5), 0.03)], 7)  # the fish
        ball(h, "Copper", at(1.7, 0, 1.55), 0.24, 0.2, 0.32, t, 8, 4)
        ball(h, "Copper", at(1.75, 0, 2.02), 0.16, 0.17, 0.19, t, 8, 4)
        for k in (-1, 1):
            limb(h, "Copper", [(*at(1.75, 0.2 * k, 1.7), 0.07), (*at(1.95, 0.36 * k, 1.45), 0.06), (*at(2.1, 0.22 * k, 1.25), 0.05)], 6)
            limb(h, "Copper", [(*at(1.75, 0.12 * k, 1.35), 0.11), (*at(2.1, 0.24 * k, 1.3), 0.09), (*at(2.12, 0.26 * k, 0.95), 0.06)], 6)
    # The eagle, wings spread, and the boy on its back with a raised cup.
    limb(h, "Copper", [(0, 0.55, 5.45, 0.05), (0, 0.3, 5.7, 0.2), (0, 0, 6.0, 0.3), (0, -0.3, 6.35, 0.2), (0, -0.45, 6.55, 0.13), (0, -0.68, 6.5, 0.02)], 8)
    for k in (-1, 1):
        for i in range(6):  # feathers, longest at the tip
            t = i / 5
            a, b = Vector((k * (0.2 + 1.3 * t), 0.02, 6.25 + 0.55 * t)), Vector((k * (0.45 + 1.55 * t), 0.3, 5.55 + 0.35 * t))
            limb(h, "Copper", [(*a, 0.12), (*(a + b) / 2, 0.15), (*b, 0.04)], 5)
        limb(h, "Copper", [(k * 0.15, -0.05, 6.2, 0.14), (k * 0.9, -0.05, 6.65, 0.12), (k * 1.65, 0.05, 6.8, 0.06)], 6)
    figure(h, 0.05, 0.05, 6.15, 1.7, "Copper", Vector((1, 0)), 1.0)
    h.turned("Copper", 0.47, -0.22, [(0.03, 7.9), (0.05, 8.0), (0.15, 8.08)], 8)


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
        figure(h, 1.15 * math.cos(a), 1.15 * math.sin(a), 1.3, 1.2, "Stone", Vector((-math.sin(a), math.cos(a))))
    figure(h, 0, 0, 6.8, 2.2, "Stone", Vector((1, 0)), 0.3)
    h.block("Stone", (0.5, 0), Vector((1, 0)), 0.08, 0.08, 6.9, 9.4)


def cumil(h, s):
    """Čumil, the bronze man in a helmet who looks out of a manhole with his chin on his folded arms."""
    h.turned("Iron", 0, 0, [(0.66, 0), (0.66, 0.05), (0.52, 0.06)], 28)
    h.turned("Dark", 0, 0, [(0.53, 0.062), (0, 0.063)], 28)
    for i in range(5):  # the lid, pushed off behind him
        h.turned("Iron" if i % 2 == 0 else "Dark", 0.25, 1.02, [(0.52 - i * 0.1, 0.05 + i * 0.003), (0, 0.051 + i * 0.003)], 24)
    h.turned("Iron", 0.25, 1.02, [(0.52, 0), (0.52, 0.05)], 24)
    ball(h, "Bronze", (0, 0.1, 0.1), 0.46, 0.3, 0.26, n=16, m=8)  # back and shoulders
    for k in (-1, 1):
        ball(h, "Bronze", (0.36 * k, -0.02, 0.17), 0.17, 0.18, 0.15, n=12, m=6)
        limb(h, "Bronze", [(0.36 * k, 0.0, 0.18, 0.13), (0.55 * k, -0.2, 0.13, 0.12), (0.56 * k, -0.33, 0.12, 0.115), (0.42 * k, -0.43, 0.12, 0.105), (0.2 * k, -0.47, 0.13, 0.09), (0.09 * k, -0.48, 0.13, 0.08)], 12)
        for z in (0.0, 0.12):  # the folds of the sleeves
            limb(h, "Fold", [((0.5 - z) * k, -0.33 - z * 0.5, 0.235, 0.02), ((0.56 - z) * k, -0.36 - z * 0.5, 0.215, 0.025), ((0.6 - z * 1.2) * k, -0.42 - z * 0.4, 0.13, 0.01)], 6)
    ball(h, "Bronze", (0.04, -0.54, 0.13), 0.13, 0.08, 0.055, n=12, m=6)  # one hand over the other
    for i in range(4):
        limb(h, "Bronze", [(-0.03 + i * 0.045, -0.56, 0.15, 0.024), (-0.05 + i * 0.045, -0.63, 0.11, 0.022), (-0.055 + i * 0.045, -0.65, 0.06, 0.016)], 6)
    ball(h, "Bronze", (0, -0.3, 0.36), 0.155, 0.17, 0.19, n=16, m=10)  # the head
    ball(h, "Bronze", (0, -0.475, 0.35), 0.03, 0.045, 0.045, n=8, m=6)  # nose
    for k in (-1, 1):
        ball(h, "Bronze", (0.08 * k, -0.43, 0.32), 0.05, 0.045, 0.045, n=8, m=6)  # cheeks
        ball(h, "Dark", (0.06 * k, -0.455, 0.395), 0.026, 0.02, 0.014, n=8, m=4)
        ball(h, "Bronze", (0.158 * k, -0.29, 0.36), 0.02, 0.035, 0.05, n=8, m=6)
    limb(h, "Dark", [(-0.055, -0.455, 0.285, 0.006), (0, -0.473, 0.272, 0.009), (0.055, -0.455, 0.285, 0.006)], 6)  # the smile
    h.turned("Fold", 0, -0.3, [(0.19, 0.42), (0.245, 0.425), (0.235, 0.45), (0.19, 0.465)], 20)  # the helmet
    h.turned("Bronze", 0, -0.3, [(0.195, 0.46), (0.185, 0.53), (0.145, 0.59), (0.08, 0.625), (0, 0.635)], 20)
    limb(h, "Fold", [(0, -0.49, 0.47, 0.018), (0, -0.44, 0.585, 0.018), (0, -0.3, 0.64, 0.018), (0, -0.16, 0.585, 0.018), (0, -0.11, 0.47, 0.018)], 6)


def column(h, s):
    """The Holy Trinity column of 1713 in Rybné námestie: a tall column with the Trinity in a golden sunburst,
    saints round its foot and a stone balustrade."""
    east = Vector((1, 0))
    for i, k in enumerate((5.0, 4.6)):
        h.solid_block("Pave", Polygon(h.ngon(8, k, 0, 0, math.pi / 8)), i * 0.25, i * 0.25 + 0.25, "Pave")
    ring = h.ngon(8, 4.2, 0, 0, math.pi / 8)
    for j, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        a, b = Vector(a), Vector(b)
        u, l = (b - a).normalized(), (b - a).length
        h.block("Stone", a, u, 0.5, 0.5, 0.5, 1.65)
        h.block("Stone", a, u, 0.62, 0.62, 1.65, 1.8)
        if j == 5:  # the iron gate
            for i in range(9):
                h.block("Iron", a + u * (0.4 + i * (l - 0.8) / 8), u, 0.05, 0.05, 0.5, 1.75)
            h.block("Iron", (a + b) / 2, u, l - 0.5, 0.06, 1.55, 1.62)
            continue
        h.block("Stone", (a + b) / 2, u, l - 0.4, 0.42, 0.5, 0.7)
        h.block("Stone", (a + b) / 2, u, l - 0.4, 0.42, 1.45, 1.65)
        for i in range(6):
            q = a + u * (0.5 + i * (l - 1.0) / 5)
            h.turned("Stone", q.x, q.y, [(0.09, 0.7), (0.15, 0.95), (0.07, 1.2), (0.11, 1.45)], 7)
    h.block("Stone", (0, 0), east, 2.4, 2.4, 0.5, 0.95)
    h.block("Stone", (0, 0), east, 2.0, 2.0, 0.95, 3.0)
    for w in h.walls(box(-1, -1, 1, 1)):  # the reliefs
        h.pane("Cloud", w, 0.3, 1.7, 1.2, 2.75, 0.04)
        for x, z, r in ((0.7, 1.7, 0.22), (1.1, 1.6, 0.26), (1.35, 1.95, 0.2), (0.9, 2.2, 0.24)):
            h.shape("Stone", w, h.ngon(9, r, x, z), 0.07)
    h.block("Stone", (0, 0), east, 2.5, 2.5, 3.0, 3.35)
    for x, y in ((-0.85, -0.85), (0.85, -0.85), (0.85, 0.85), (-0.85, 0.85)):
        figure(h, x, y, 3.35, 2.0, "Stone", Vector((-y, x)).normalized(), 0.4 if x > 0 else 0)
    for x, lift in ((-3.0, 0.8), (3.0, 0.2)):  # two more saints on pedestals of their own, with halos
        h.block("Stone", (x, 0), east, 1.0, 1.0, 0.5, 0.8)
        h.turned("Stone", x, 0, [(0.42, 0.8), (0.36, 2.0), (0.58, 2.25), (0.58, 2.4), (0, 2.41)], 8)
        ball(h, "Cloud", (x, 0, 2.5), 0.45, 0.4, 0.2, n=9)
        figure(h, x, 0, 2.55, 2.2, "Stone", east, lift)
        for i in range(12):
            a, b = math.pi * 2 * i / 12, math.pi * 2 * (i + 1) / 12
            limb(h, "Gold", [(x + 0.32 * math.cos(a), 0.05, 4.62 + 0.32 * math.sin(a), 0.025), (x + 0.32 * math.cos(b), 0.05, 4.62 + 0.32 * math.sin(b), 0.025)], 4)
    h.turned("Stone", 0, 0, [(0.62, 3.35), (0.62, 3.6), (0.5, 3.8), (0.46, 7.5), (0.4, 11.0), (0.48, 11.1), (0.42, 11.25), (0.6, 11.7), (0.72, 11.8), (0.72, 12.0), (0, 12.01)], 14)
    for i in range(8):  # the leaves of the capital
        a = math.pi * 2 * i / 8
        limb(h, "Stone", [(0.42 * math.cos(a), 0.42 * math.sin(a), 11.25, 0.09), (0.62 * math.cos(a), 0.62 * math.sin(a), 11.6, 0.08), (0.75 * math.cos(a), 0.75 * math.sin(a), 11.55, 0.02)], 5)
    for x, y, z, r in ((0, 0, 12.4, 0.6), (-0.45, 0.1, 12.6, 0.42), (0.45, -0.05, 12.7, 0.42), (0.05, -0.4, 12.8, 0.38), (0, 0.2, 13.1, 0.5)):
        ball(h, "Cloud", (x, y, z), r, r * 0.85, r * 0.75, n=9)
    figure(h, -0.38, -0.05, 12.8, 1.7, "Stone", east, 0.6)
    figure(h, 0.38, -0.05, 12.8, 1.7, "Stone", east, 0.2)
    for i in range(20):  # the sunburst, and the dove of the Holy Spirit in it
        a = math.pi * 2 * i / 20
        r = 1.35 if i % 2 else 1.0
        limb(h, "Gold", [(0.25 * math.cos(a), 0.12, 14.7 + 0.25 * math.sin(a), 0.06), (r * math.cos(a), 0.12, 14.7 + r * math.sin(a), 0.012)], 4)
    ball(h, "Gold", (0, 0.1, 14.7), 0.32, 0.12, 0.32, n=12)
    ball(h, "White", (0, -0.05, 14.7), 0.1, 0.1, 0.16, n=8)
    for k in (-1, 1):
        limb(h, "White", [(0, -0.05, 14.72, 0.07), (0.28 * k, -0.05, 14.88, 0.02)], 5)


def one(g):
    return max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def cap(h, mat, poly, z, up=True):
    """Flat face covering a polygon or multipolygon at height z, facing up or down."""
    from shapely import constrained_delaunay_triangles

    for part in getattr(poly, "geoms", [poly]):
        if part.geom_type != "Polygon" or part.area < 0.2:
            continue
        for t in constrained_delaunay_triangles(part).geoms:
            h.face(mat, [(*p[:2], z) for p in t.exterior.coords[:-1]], (0, 0, 1 if up else -1))


def eroded(poly, d, least=0.3, mitre=True):
    """poly shrunk by d, tidied, or None if nothing sizeable is left."""
    r = poly.buffer(-d, join_style="mitre", mitre_limit=2.0) if mitre else poly.buffer(-d)
    if r.is_empty or r.area < least or r.geom_type != "Polygon":
        return None
    try:
        return tidy(r, least)
    except ValueError:
        return None


def trays(h, poly, core, bands, z0=0.0, z1=None, inset_d=0.4, lip="Red", lip_h=0.26, top=None):
    """A glazed core standing inside stacked panel bands that project past it: the bands are
    (bottom, top, material). The last band's top is `top` or its own material."""
    inner = tidy(poly.buffer(-inset_d, join_style="mitre", mitre_limit=2.5), 0.2)
    z1 = max(b[1] for b in bands) if z1 is None else z1
    # The core stops just under the top band: its own lid level with the top band's cap would
    # z-fight with it across the whole roof.
    h.solid_block(core, inner, z0, z1 - 0.2, top=core)
    for i, (zb, zt, mat) in enumerate(bands):
        h.solid_block(mat, poly, zb, zt, top=(top or mat) if i == len(bands) - 1 else mat)
        cap(h, lip or mat, poly, zb, up=False)
        if lip:
            for w in h.walls(poly):
                w.rect(lip, 0, w.len, zb, zb + lip_h, 0.0, 0.12)


def ribbons(h, poly, levels, glass="Glass", mull=2.6, ends=0.5, mat="Panel", skip=(), bars=True):
    """Horizontal bands of glazing on every wall of an outline. levels: (bottom, top) or (bottom, top, material)."""
    for w in h.walls(poly):
        if w.len < 1.6:
            continue
        mid = w.p(w.len / 2, 0, 0)
        if any(math.dist((mid[0], mid[1]), q[:2]) < q[2] for q in skip):
            continue
        a, b = ends, w.len - ends
        if b - a < 1.0:
            a, b = 0.12, w.len - 0.12
        for lv in levels:
            z0, z1 = lv[0], lv[1]
            m = lv[2] if len(lv) > 2 else mat
            h.pane(glass, w, a, b, z0, z1, 0.035)
            h.pane("Dark", w, a, b, z1, z1 + 0.14, 0.055)
            if bars:
                n = max(1, round((b - a) / mull))
                for k in range(1, n):
                    x = a + (b - a) * k / n
                    h.pane(m, w, x - 0.06, x + 0.06, z0, z1, 0.075)


def parapet(h, mat, poly, z0, z1, thick=0.3):
    """A wall running round an outline (courtyards included) from z0 to z1, with its top face."""
    r = poly.difference(tidy(poly.buffer(-thick, join_style="mitre", mitre_limit=2.0), 0.05))
    for part in getattr(r, "geoms", [r]):
        if part.geom_type != "Polygon" or part.area < 0.04:
            continue
        h.shell(mat, part, z0, z1)
        cap(h, mat, part, z1, up=True)


def balustrade(h, w, s, z, half, high=0.66, mat="Trim", d=0.2, pillars=7):
    """A stone balustrade in front of a window."""
    w.rect(mat, s - half, s + half, z, z + 0.12, 0, d)
    w.rect(mat, s - half, s + half, z + high - 0.12, z + high, 0, d)
    for k in range(pillars):
        x = s - half + (k + 0.5) * 2 * half / pillars
        w.rect(mat, x - 0.055, x + 0.055, z + 0.12, z + high - 0.12, 0, d * 0.8)
    for x in (s - half, s + half):
        w.rect(mat, x - 0.12, x + 0.12, z, z + high, 0, d * 1.05)


def sng(h, s):
    """The Slovak National Gallery: the 1970s Dedeček extension rebuilt (2022): the tall white-panelled
    block of flats of floors over a glazed ground floor, the low white wings around the courtyard, and
    the grey bridge over the river with its red underside and white-framed blue artwork."""
    river = tidy(next(g for g, p in s.parts if p.get("floor") == 1), 0.12)
    north = tidy(next(g for g, p in s.parts if p.get("floors") == 7), 0.12)
    ring_ = tidy(next(g for g, p in s.parts if p.get("floors") == 3), 0.12)

    # ---- the 7-storey block: white ribbed panels on a dark glazed core, red soffits, rooftop pergola
    g0, fh, nb = 4.4, 3.45, 6
    bands = [(g0 + i * fh + 0.25, g0 + i * fh + 2.6, "Panel") for i in range(nb)]
    top = bands[-1][1]  # 24.25
    trays(h, north, "Glass", bands, 0.0, top, inset_d=0.55, lip="Red", top="Steel")
    parapet(h, "Panel", north, top, top + 0.8)
    for w in h.walls(north):
        if w.len > 3:
            for x in spots(w.len, 6.6, 1.4):
                q = w.p(x, 0, 0.28)
                h.block("Trim", (q[0], q[1]), w.a, 0.52, 0.52, 0, g0 - 0.1)
    # the open white crown of the roof terrace
    crown = tidy(north.buffer(-2.0, join_style="mitre", mitre_limit=2.0), 0.4)
    for w in h.walls(crown):
        if w.len < 3:
            continue
        w.rect("White", 0, w.len, top + 3.0, top + 3.7, 0, 0.42)
        for x in [0.25, w.len - 0.25] + spots(w.len, 5.2, 0.8):
            w.rect("White", x - 0.22, x + 0.22, top + 0.75, top + 3.05, 0, 0.42)
    # the red corner with its cantilevered white and red boxes, facing the courtyard
    corner = min(h.walls(north), key=lambda w: math.dist(w.p(w.len / 2, 0, 0)[:2], (17.7, 25.3)))
    for zb, zt, _ in bands:
        corner.rect("Red", 0, corner.len, zb, zt, 0.0, 0.1)
    for s0, z0, wd, ht, dp, m in ((2.2, 4.9, 3.4, 2.5, 1.35, "White"), (6.5, 4.9, 2.3, 2.5, 1.05, "Red"),
                                  (1.0, 8.7, 3.0, 2.5, 1.2, "Red"), (5.2, 8.7, 3.6, 2.5, 1.45, "White"),
                                  (2.6, 12.5, 3.5, 2.5, 1.4, "White"), (6.8, 12.5, 2.4, 2.5, 1.1, "Red"),
                                  (1.2, 16.2, 2.8, 2.5, 1.15, "Red"), (5.0, 16.2, 3.7, 2.6, 1.45, "White"),
                                  (2.5, 20.0, 3.3, 2.4, 1.3, "White")):
        corner.poly(m, [(s0, z0), (s0 + wd, z0), (s0 + wd, z0 + ht), (s0, z0 + ht)], 0.0, dp)

    # the tall red wall with white diagonal stripes over the north-east corner of the courtyard
    sw = h.wall((5.6, 19.55), (17.8, 20.95))
    sw.poly("Red", [(0, 4.2), (sw.len, 4.2), (sw.len, 23.6), (0, 13.2)], 0.0, 0.22)
    region = Polygon([(0, 4.2), (sw.len, 4.2), (sw.len, 23.6), (0, 13.2)])
    for k in range(-10, 22):
        q = Polygon([(k * 1.55, 0), (k * 1.55 + 0.42, 0), (k * 1.55 + 0.42 + 10.4, 14.8), (k * 1.55 + 10.4, 14.8)])
        piece = region.intersection(q)
        for part in getattr(piece, "geoms", [piece]):
            if part.geom_type == "Polygon" and part.area > 0.08:
                sw.poly("White", [tuple(c) for c in part.exterior.coords[:-1]], 0.22, 0.27)

    # ---- the low wings round the courtyard: white metal panels, ribbon windows, red soffits
    wb = [(4.2, 6.4, "Panel"), (7.6, 10.9, "Panel")]
    trays(h, ring_, "Glass", wb, 0.0, 10.9, inset_d=0.38, lip="Red", top="Steel")
    parapet(h, "Panel", ring_, 10.9, 11.5, 0.26)
    for w in h.walls(ring_):
        if w.len > 3:
            for x in spots(w.len, 6.2, 1.2):
                q = w.p(x, 0, 0.2)
                h.block("Trim", (q[0], q[1]), w.a, 0.44, 0.44, 0, 4.2)
    # the north wing's single-pitch white wall rising toward Esterházy palace
    wedge = Polygon([(17.8, 15.3), (52.5, 15.3), (52.5, 24.4), (49.7, 24.4), (17.8, 20.6)])
    wedge = wedge.buffer(0.02)

    def zt(x):
        return 11.2 + (x - 17.8) * (21.6 - 11.2) / 34.7

    wb_ = [(x, y, 10.7) for x, y in wedge.exterior.coords[:-1]]
    wt_ = [(x, y, zt(x)) for x, y, _ in wb_]
    h.loft("Panel", wb_, wt_)
    # roof face of the wedge as one sloped quad
    h.face("Steel", [(17.8, 15.3, zt(17.8) + 0.08), (52.5, 15.3, zt(52.5) + 0.08), (52.5, 24.4, zt(52.5) + 0.08),
                     (49.7, 24.4, zt(49.7) + 0.08), (17.8, 20.6, zt(17.8) + 0.08)], (0, 0, 1))
    for a, b in (((17.8, 20.6), (49.7, 24.4)), ((49.7, 24.4), (52.5, 24.4))):
        ww = h.wall(a, b)
        # a long ribbon window high on the sloping wall, and a red datum under it
        hi0, hi1 = max(13.2, zt(a[0]) - 2.6), max(13.2, zt(b[0]) - 2.6)
        ww.poly("Glass", [(0.4, hi0), (ww.len - 0.4, hi1), (ww.len - 0.4, hi1 + 1.55), (0.4, hi0 + 1.55)], 0.03, 0.1)
        ww.poly("Red", [(0.0, hi0 - 0.1), (ww.len, hi1 - 0.1), (ww.len, hi1 + 0.16), (0.0, hi0 + 0.16)], 0.0, 0.14)
        for k in range(1, 9):
            x = ww.len * k / 9
            zc = hi0 + (hi1 - hi0) * k / 9
            ww.poly("Panel", [(x - 0.07, zc), (x + 0.07, zc), (x + 0.07, zc + 1.55), (x - 0.07, zc + 1.55)], 0.0, 0.13)

    # ---- the river wing: glazed podium under the long grey bridge, red soffit, white columns
    ys = lambda x: -47.1 + (x + 14.0) * 0.05668

    lower = one(river.intersection(Polygon([(-100, ys(-100) + 5.9), (120, ys(120) + 5.9), (120, 45), (-100, 45)])))
    if lower.area > 15:
        lower = tidy(lower, 0.15)
        h.solid_block("Glass", lower, 0, 7.1, top="Steel")
        ribbons(h, lower, [(1.0, 3.0), (4.1, 6.1)], glass="Glass", mull=2.3, ends=0.3, mat="Iron", bars=True)
        for w in h.walls(lower):
            if w.len > 3:
                for x in spots(w.len, 5.6, 0.8):
                    q = w.p(x, 0, 0.34)
                    h.block("White", (q[0], q[1]), w.a, 0.46, 0.46, 0, 7.1)
    x0, x1 = -14.0, 60.1
    box = tidy(river, 0.12)
    h.solid_block("Box", box, 12.0, 16.6, top="Steel")
    # the box's inner (north) face gets a band of windows over the courtyard
    for w in h.walls(box):
        if w.n.y > 0.6 and w.len > 8:
            for x in spots(w.len, 3.6, 1.0):
                h.pane("Glass", w, x - 1.2, x + 1.2, 13.1, 15.6, 0.045)
                h.pane("Dark", w, x - 1.3, x + 1.3, 15.6, 15.78, 0.06)
    # red soffit: from the outer edge of the box down and inward to the canopy
    out = (0, -1, -0.5)
    h.face("RedDark", [(x0, ys(x0), 12.0), (x1, ys(x1), 12.0), (x1, ys(x1) + 4.3, 10.25), (x0, ys(x0) + 4.3, 10.25)], out)
    h.face("Red", [(x0, ys(x0) - 0.02, 12.12), (x1, ys(x1) - 0.02, 12.12), (x1, ys(x1) + 2.6, 11.0), (x0, ys(x0) + 2.6, 11.0)], out)
    # the grey sloping canopy under it, overhanging the podium
    h.face("Canopy", [(x0, ys(x0) - 0.9, 6.95), (x1, ys(x1) - 0.9, 6.95), (x1, ys(x1) + 4.4, 10.45), (x0, ys(x0) + 4.4, 10.45)], (0, -1, 0.45))
    h.face("Canopy", [(x1, ys(x1) - 0.9, 6.95), (x0, ys(x0) - 0.9, 6.95), (x0, ys(x0) - 0.9, 6.55), (x1, ys(x1) - 0.9, 6.55)], (0, -1, 0))
    h.face("Steel", [(x0, ys(x0) - 0.9, 6.95), (x1, ys(x1) - 0.9, 6.95), (x1, ys(x1) + 4.4, 10.45), (x0, ys(x0) + 4.4, 10.45)], (0, 0, 1))
    for x in (x0, x1):
        h.face("Canopy", [(x, ys(x) - 0.9, 6.55), (x, ys(x) - 0.9, 6.95), (x, ys(x) + 4.4, 10.45), (x, ys(x) + 2.5, 8.3)], (1 if x > 0 else -1, 0, 0))
    # the white frame and blue artwork at the west end
    wW = h.wall((-14.5, -40.3), (-14.0, -47.1))
    wW.rect("White", 0.55, wW.len - 0.55, 12.35, 16.25, 0.0, 0.09)
    wW.rect("Art", 1.15, wW.len - 1.15, 12.95, 15.75, 0.09, 0.13)
    wW.rect("Art2", 1.9, wW.len - 2.1, 13.5, 15.35, 0.13, 0.15)
    wW.rect("Art", 2.6, wW.len - 2.9, 13.9, 15.0, 0.15, 0.17)
    # saw-tooth cresting along the river edge
    for i in range(30):
        x = -12.6 + i * 2.45
        y0 = ys(x) + 0.05
        a, b = x - 0.07, x + 0.07
        h.solid("Box", [(a, y0, 16.6), (b, y0, 16.6), (a, y0, 17.6), (b, y0, 17.6), (a, y0 + 1.15, 16.6), (b, y0 + 1.15, 16.6)],
                [(0, 1, 2), (1, 3, 2), (0, 2, 4), (1, 5, 3), (2, 3, 5, 4)])

    # ---- courtyard: the terracotta screen wall and a low pavilion
    tw = h.wall((2.0, -21.4), (24.0, -20.2))
    tw.rect("Pave", -0.3, tw.len + 0.3, 0, 0.75, 0, 0.38)
    tw.rect("Tile", 0, tw.len, 0.75, 3.35, 0, 0.28)
    tw.rect("Pave", -0.15, tw.len + 0.15, 3.35, 3.52, 0, 0.36)
    for j in range(5):
        for i in range(20):
            x = 0.9 + i * 1.1
            h.pane("Dark", tw, x - 0.36, x + 0.36, 1.02 + j * 0.47, 1.34 + j * 0.47, 0.3)
    h.solid_block("Canopy", Polygon([(24.5, -21.2), (33.5, -20.7), (33.8, -16.5), (24.8, -17.0)]), 0, 3.2, top="Steel")
    h.solid_block("Glass", tidy(Polygon([(24.5, -21.2), (33.5, -20.7), (33.8, -16.5), (24.8, -17.0)]).buffer(-0.4)), 3.2, 4.3, top="Steel")


def esterhazy(h, s):
    """Esterházy palace: pale green classicist palace, rusticated arched ground floor, the gallery's
    name on the frieze, pedimented windows and a hipped red-brown roof."""
    p = tidy(s.poly, 0.2)
    e = 19.3
    h.shell("Wall", p, 0, e)

    def outer(w):
        q = w.p(w.len / 2, 0, 0.2)
        return p.exterior.buffer(0.6).contains(Point(q[0], q[1]))

    for w in h.walls(p):
        inn = not outer(w)
        if inn:
            for x in spots(w.len, 3.4, 0.8):
                h.opening(w, x, 4.2 + 3.6, 1.2, 1.9, "Trim", "flat")
                h.opening(w, x, 8.0 + 3.6, 1.2, 1.9, "Trim", "flat")
            continue
        nb = max(1, round(w.len / (4.0 if w.n.x > 0.5 or w.n.y < -0.5 else 4.2)))
        bay = w.len / nb
        # rusticated ground floor
        w.rect("Stone", 0, w.len, 0, 5.45, 0.0, 0.06)
        for i in range(9):
            w.rect("Groove", 0, w.len, 0.62 + i * 0.58, 0.69 + i * 0.58, 0.0, 0.085)
        for i in range(nb + 1):
            x = i * bay
            w.rect("Groove", x - 0.035, x + 0.035, 0.62, 5.45, 0.0, 0.085)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            if 1.7 < bay < 6:
                h.opening(w, s0, 0.95, 2.15, 3.85, "Trim", "round", glass="Glass", bars=True)
        # frieze with the gallery's name
        w.rect("Trim", 0, w.len, 5.45, 6.35, 0.0, 0.16)
        w.rect("Trim", 0, w.len, 6.35, 6.55, 0.0, 0.26)
        if w.n.y < -0.5 or w.n.x > 0.5:
            h.text(w, w.len / 2, 5.55, 0.5, "SLOVENSKÁ NÁRODNÁ GALÉRIA" if w.n.y < -0.5 and w.len < 27 else "SLOVENSKÁ NÁRODNÁ GALÉRIA", "Letters", 0.19, w.len - 1.6)
        # corner quoins and the pilaster strips between the bays
        for x in (0.0, w.len):
            for k in range(9):
                w.rect("Trim", x - (0.42 if x else -0.0), x + (0.0 if x else 0.42), 5.5 + 0.0, 6.55, 0, 0.12)
        for i in range(1, nb):
            w.rect("Quoin", i * bay - 0.28, i * bay + 0.28, 6.55, e - 1.5, 0.0, 0.09)
        # first floor: tall windows, balustrades and alternating pediments
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 7.45, 1.85, 3.15, "Trim", "flat", head="gable" if i % 2 else "bow")
            if w.len > 12:
                balustrade(h, w, s0, 6.72, 1.12)
        # second floor and third floor
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 12.0, 1.55, 2.45, "Trim", "flat", head="ledge")
            h.opening(w, s0, 15.45, 1.35, 1.85, "Trim", "flat")
        # dentilled cornice
        w.rect("Trim", 0, w.len, e - 1.5, e - 0.95, 0.0, 0.35)
        for x in spots(w.len, 0.86, 0.3):
            w.rect("Trim", x - 0.23, x + 0.23, e - 1.12, e - 0.6, 0.0, 0.62)
        h.cornice(w, e, 1.25, 0.85)
    h.roof("RoofTile", tidy(p.buffer(-1.1, join_style="mitre"), 0.3), e, 0.72, eaves=0.65, most=5.2, wall="Wall")
    for n in ((0, -1, 0), (1, 0, 0), (0, 1, 0)):
        w = facing(h, p, n[0], n[1], 10)
        for x in spots(w.len, 4.6, 1.5):
            h.dormer(w, x, e + 0.55, 1.25, 1.15, 0.85, 1.7, mat="RoofTile")
    # main door and its iron balcony on the east front
    w = facing(h, p, 1, 0, 10)
    m = w.len / 2
    h.door(w, m, 2.3, 4.5)
    w.rect("Trim", m - 1.9, m + 1.9, 6.35, 6.6, 0.0, 1.25)
    for k in range(1, 14):
        x = m - 1.85 + k * 3.7 / 14
        w.rect("Iron", x - 0.025, x + 0.025, 6.6, 7.35, 1.05, 1.11)
    w.rect("Iron", m - 1.9, m + 1.9, 7.32, 7.38, 1.02, 1.13)
    for at in ((3.0, 8.0), (-4.0, 2.0), (6.0, -6.0)):
        x, y = p.centroid.x + at[0], p.centroid.y + at[1]
        h.chimney(x, y, e + 1.0, e + 4.2, "Wall", 0.7, 1.2)


def dessewffy(h, s):
    """Dessewffy palace: grey ashlar classical palace of 1870, banded ground floor, a heavy columned
    and pedimented portal, pedimented windows and a deep modillion cornice."""
    p = tidy(s.poly, 0.2)
    e = 17.3
    h.shell("Wall", p, 0, e)
    for w in h.walls(p):
        nb = max(1, round(w.len / 3.8))
        bay = w.len / nb
        mid = round(nb / 2 - 0.5)
        # ground floor: banded grey stone
        w.rect("Base", 0, w.len, 0, 5.7, 0.0, 0.06)
        for i in range(7):
            w.rect("Groove", 0, w.len, 0.8 + i * 0.68, 0.88 + i * 0.68, 0.0, 0.09)
        for i in range(nb * 2 + 1):
            w.rect("Groove", i * bay / 2 - 0.03, i * bay / 2 + 0.03, 0.88, 5.7, 0.0, 0.09)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            if i != mid or not (w.n.x > 0.5):
                h.opening(w, s0, 1.55, 1.6, 2.55, "Trim", "flat", glass="Glass")
                w.rect("Trim", s0 - 1.05, s0 + 1.05, 4.35, 4.6, 0.0, 0.22)
                w.rect("Trim", s0 - 1.15, s0 + 1.15, 0.95, 1.15, 0.0, 0.22)
        # band with a row of small dentils above the ground floor
        w.rect("Trim", 0, w.len, 5.7, 6.35, 0.0, 0.2)
        w.rect("Trim", 0, w.len, 6.35, 6.62, 0.0, 0.32)
        for x in spots(w.len, 0.62, 0.2):
            w.rect("Trim", x - 0.16, x + 0.16, 5.95, 6.35, 0.0, 0.3)
        # first floor: tall pedimented windows on brackets
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 7.55, 1.7, 3.15, "Trim", "flat", head="gable" if i % 2 else "bow")
            w.rect("Trim", s0 - 1.2, s0 + 1.2, 6.75, 7.12, 0.0, 0.26)
            for x in (s0 - 1.0, s0 + 1.0):
                w.rect("Trim", x - 0.16, x + 0.16, 7.1, 7.55, 0.0, 0.18)
            # pilaster strips between the bays
            if i:
                x = i * bay
                w.rect("Quoin", x - 0.3, x + 0.3, 6.62, e - 1.7, 0.0, 0.1)
        # second floor: smaller framed windows
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 12.1, 1.55, 2.3, "Trim", "flat", head="ledge")
        # deep modillion cornice
        w.rect("Trim", 0, w.len, e - 1.7, e - 1.2, 0.0, 0.42)
        for x in spots(w.len, 0.82, 0.3):
            w.rect("Trim", x - 0.22, x + 0.22, e - 1.28, e - 0.62, 0.0, 0.78)
        h.cornice(w, e, 1.35, 1.0)
    # entrance: a columned porch with a pediment on the east front
    w = facing(h, p, 1, 0, 10)
    m = w.len / 2
    w.poly("Trim", [(m - 2.7, 0), (m - 1.45, 0), (m - 1.45, 4.75), (m - 2.7, 4.75)], 0.0, 0.55)
    w.poly("Trim", [(m + 1.45, 0), (m + 2.7, 0), (m + 2.7, 4.75), (m + 1.45, 4.75)], 0.0, 0.55)
    w.poly("Trim", [(m - 3.1, 4.75), (m + 3.1, 4.75), (m + 3.1, 5.65), (m - 3.1, 5.65)], 0.0, 0.8)
    w.poly("Trim", [(m - 3.35, 5.65), (m + 3.35, 5.65), (m, 7.5)], 0.0, 0.8)
    for x in (m - 2.08, m + 2.08):
        q = w.p(x, 0, 0.64)
        h.column(q[0], q[1], 0.4, 0, 4.75, "Trim")
    h.opening(w, m, 0.45, 2.3, 4.0, "Trim", "round", glass="Wood", bars=True)
    # low roof
    h.roof("Roof", tidy(p.buffer(-0.9, join_style="mitre"), 0.3), e, 0.5, eaves=0.55, most=4.2, wall="Wall")
    for at in ((5.0, 6.0), (-5.0, -2.0), (0.0, 8.0)):
        h.chimney(p.centroid.x + at[0], p.centroid.y + at[1], e + 0.8, e + 3.4, "Base", 0.65, 1.1)


def pitch(h, mat, pts, z0, inset, rise):
    """A hipped or pavilion roof over a ring: its sides lean in to a flat top plate."""
    from shapely import affinity

    p = Polygon(pts)
    c = p.centroid
    r = math.sqrt(max(p.area, 1.0) / math.pi)
    k = max(0.15, 1.0 - inset / r)
    q = affinity.scale(p, k, k, origin=c)
    a = list(p.exterior.coords[:-1])
    b = list(q.exterior.coords[:-1])
    n = len(a)
    va = [(x, y, z0) for x, y in a]
    vb = [(x, y, z0 + rise) for x, y in b]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces.append(tuple(range(n, 2 * n)))
    h.solid(mat, va + vb, faces)


def devin(h, s):
    """Hotel Devín: the cream 1950s hotel on the embankment, its upper floors in a grid of loggias
    with brown railings, a set-back top terrace under a deep flat roof and the roof sign."""
    p = tidy(s.poly, 0.15)
    e = 23.6
    h.shell("Wall", p, 0, e)
    for w in h.walls(p):
        if w.len < 5:
            continue
        nb = max(2, round(w.len / 3.9))
        bay = w.len / nb
        # ground floor: terrazzo plinth, tall glazed bays between stone piers, fascia over
        w.rect("Base", 0, w.len, 0.0, 0.85, 0.0, 0.1)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 0.95, bay * 0.7, 3.1, "Trim", "flat", glass="Glass", bars=True)
        for i in range(nb + 1):
            x = i * bay
            w.rect("Trim", max(0.0, x - 0.34), min(w.len, x + 0.34), 0.0, 4.45, 0.0, 0.18)
        w.rect("Trim", 0, w.len, 4.45, 4.98, 0.0, 0.3)
        w.rect("Dark", 0, w.len, 4.39, 4.45, 0.0, 0.22)
        river = w.n.y < -0.45 or w.n.x < -0.7
        # floors 1-5: windows and (on the river and west sides) recessed loggias
        for f in range(5):
            z0 = 5.35 + f * 3.05
            for i in range(nb):
                s0 = (i + 0.5) * bay
                h.opening(w, s0, z0, 1.55, 2.0, "Trim", "flat", glass="Glass")
                if river and i % 2 == 0:
                    w.rect("Dark", s0 - 1.15, s0 + 1.15, z0 - 0.28, z0 + 2.08, 0.0, 0.05)
                elif river or (i % 2 == 1 and w.len > 28):
                    w.rect("Rail", s0 - 1.12, s0 + 1.12, z0 - 0.12, z0 + 0.72, 0.0, 0.2)
                    w.rect("Trim", s0 - 1.24, s0 + 1.24, z0 - 0.3, z0 - 0.12, 0.0, 0.34)
            if w.len > 18:
                w.rect("Trim", 0, w.len, z0 - 0.5, z0 - 0.36, 0.0, 0.09)
        # sixth floor: set-back glazed terrace behind a parapet and posts
        zt = 5.35 + 5 * 3.05
        w.rect("Dark", 0.15, w.len - 0.15, zt + 0.05, e - 0.62, 0.0, 0.03)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            w.rect("Glass", s0 - 1.55, s0 + 1.55, zt + 0.1, e - 0.72, 0.03, 0.06)
        w.rect("Trim", 0, w.len, zt - 0.46, zt - 0.02, 0.0, 0.26)
        for i in range(nb * 2 + 1):
            x = w.len * i / (nb * 2)
            w.rect("Trim", max(0.0, x - 0.11), min(w.len, x + 0.11), e - 0.7, e - 0.34, 0.0, 0.2)
        # the deep flat roof slab with its shadow line
        w.rect("Dark", 0, w.len, e - 0.42, e - 0.32, 0.0, 0.72)
        w.rect("Trim", 0, w.len, e - 0.32, e + 0.22, 0.0, 0.95)
    h.lid("Roof", p, e + 0.22)
    top = eroded(p, 6.0, 0.6)
    if top is not None:
        h.solid_block("Wall", top, e + 0.22, e + 2.7, top="Roof")
    for w in sorted(h.walls(p), key=lambda w: -w.len)[:2]:
        if w.len < 24:
            continue
        s0 = w.len / 2
        for dx in (-8.2, -4.0, 4.0, 8.2):
            w.rect("Dark", s0 + dx - 0.07, s0 + dx + 0.07, e + 0.22, e + 1.7, 0.35, 0.43)
            w.rect("Dark", s0 + dx - 0.07, s0 + dx + 0.07, e + 1.0, e + 1.08, 0.2, 0.5)
        h.text(w, s0, e + 0.52, 1.35, "HOTEL DEVÍN", "Sign", 0.3, 14.2)


def parkinn(h, s):
    """Park Inn by Radisson Danube: the 1992 five-storey postmodern hotel on Rybné námestie, a
    cream block with white window surrounds and balconies under a dark steep metal pavilion roof
    with dormers and the green hotel sign."""
    p = tidy(s.poly, 0.15)
    e = 18.5
    h.shell("Wall", p, 0, e)
    outer = []
    for w in h.walls(p):
        if w.len < 4:
            continue
        nb = max(2, round(w.len / 3.8))
        bay = w.len / nb
        is_outer = outer_wall(p, w)
        if is_outer:
            outer.append(w)
        # stone base, glazed ground floor with a canopy band
        w.rect("Base", 0, w.len, 0.0, 1.0, 0.0, 0.1)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 1.0, bay * 0.66, 3.05, "Trim", "flat", glass="Glass", bars=True)
        w.rect("Trim", 0, w.len, 4.15, 4.75, 0.0, 0.3)
        w.rect("Dark", 0, w.len, 4.08, 4.15, 0.0, 0.24)
        # four upper floors: white-framed windows, string courses, balconies on the outer faces
        for f in range(4):
            z0 = 5.5 + f * 3.05
            for i in range(nb):
                s0 = (i + 0.5) * bay
                h.opening(w, s0, z0, 1.55, 2.05, "Trim", "flat", glass="Glass")
                if is_outer and i % 2 == 1:
                    w.rect("Trim", s0 - 1.0, s0 + 1.0, z0 - 0.32, z0 - 0.14, 0.0, 0.85)
                    w.rect("Rail", s0 - 0.95, s0 + 0.95, z0 - 0.14, z0 + 0.72, 0.78, 0.86)
            if f < 3:
                w.rect("Trim", 0, w.len, z0 + 2.75, z0 + 2.95, 0.0, 0.12)
        h.cornice(w, e, 0.55, 0.62)
    # steep dark pavilion roof over each ring, with a white band and dormers
    h.ring("Trim", tidy_ring(p.exterior.coords, 0.1), 0.0, -0.35, e, e + 0.55)
    for r in [tidy_ring(p.exterior.coords, 0.1)]:
        pitch(h, "Roof", list(r), e + 0.55, 4.6, 3.6)
    for poly in p.interiors:
        pitch(h, "Roof", list(poly.coords)[:-1], e + 0.55, 2.1, 2.9)
    for w in sorted(h.walls(p), key=lambda w: -w.len)[:4]:
        if w.len < 16:
            continue
        for x in spots(w.len, 4.2, 2.2)[:8]:
            h.dormer(w, x, e + 0.9, 1.15, 1.1, 1.15, 2.3, mat="Roof", wall="Trim")
    for w in sorted(outer, key=lambda q: -q.len)[:2]:
        if w.len < 22:
            continue
        s0 = w.len / 2
        for dx in (-3.4, 3.4):
            w.rect("Dark", s0 + dx - 0.06, s0 + dx + 0.06, e + 3.9, e + 5.5, 0.3, 0.38)
        h.text(w, s0, e + 4.25, 1.15, "PARK INN", "Sign", 0.26, 9.2)


def avance(h, s):
    """Hotel Avance: the small contemporary hotel near Medená, a pale block with stone bands,
    ribbon windows, glass balconies and a recessed top floor."""
    p = tidy(s.poly, 0.15)
    e = 13.4
    h.shell("Glass", p, 0, e)
    bands = [(3.55, 4.35, "Wall"), (6.85, 7.65, "Wall"), (10.15, 10.95, "Wall"), (e, e + 0.55, "Trim")]
    for zb, zt, mat in bands:
        h.solid_block(mat, p, zb, zt, top=mat)
        cap(h, mat, p, zb, up=False)
    cap(h, "Roof", p, e + 0.56, up=True)
    for w in h.walls(p):
        if w.len < 3:
            continue
        nb = max(2, round(w.len / 3.3))
        bay = w.len / nb
        # stone piers and a dark plinth
        w.rect("Base", 0, w.len, 0.0, 0.75, 0.0, 0.07)
        for i in range(nb + 1):
            x = i * bay
            w.rect("Stone", max(0.0, x - 0.3), min(w.len, x + 0.3), 0.75, 3.55, 0.0, 0.12)
        for f in range(4):
            z0 = 0.95 + f * 3.3
            for i in range(nb):
                s0 = (i + 0.5) * bay
                if f == 0 and (i == nb // 2 or w.n.y < -0.5):
                    h.opening(w, s0, 0.85, 1.55, 2.5, "Stone", "flat", glass="Glass", bars=True)
                elif f > 0:
                    # glass balcony with a white slab
                    w.rect("Rail", s0 - 1.15, s0 + 1.15, z0, z0 + 1.02, 0.42, 0.48)
                    w.rect("Trim", s0 - 1.2, s0 + 1.2, z0 - 0.14, z0 + 0.02, 0.0, 0.52)
        w.rect("Trim", 0, w.len, e + 0.0, e + 0.56, 0.0, 0.3)
    w = max(h.walls(Polygon(p.exterior)), key=lambda w: w.len)
    m = w.len / 2
    w.rect("Trim", m - 2.0, m + 2.0, 3.0, 3.35, 0.0, 1.5)
    h.text(w, m, 4.45, 0.62, "HOTEL AVANCE", "Letters", 0.14, w.len - 3.0)
    inner = eroded(p, 2.4, 0.4)
    if inner is not None and inner.area > 40:
        h.solid_block("Glass", inner, e + 0.55, e + 2.5, top="Roof")
        cap(h, "Trim", inner.buffer(0.3), e + 2.5, up=True)


def ministry(h, s):
    """Ministry of the Environment: the four-storey grey-cream neoclassical palace on Námestie
    Ľudovíta Štúra, arched ground floor, pilasters and pedimented windows under a green-grey
    hipped roof."""
    p = tidy(s.poly, 0.2)
    e = 14.6
    h.shell("Wall", p, 0, e)
    for w in h.walls(p):
        if w.len < 4:
            continue
        nb = max(2, round(w.len / 4.1))
        bay = w.len / nb
        w.rect("Base", 0, w.len, 0.0, 0.55, 0.0, 0.1)
        w.rect("Stone", 0, w.len, 0.55, 4.45, 0.0, 0.07)
        for k in range(6):
            w.rect("Groove", 0, w.len, 0.9 + k * 0.58, 0.97 + k * 0.58, 0.0, 0.1)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 1.15, 1.75, 2.95, "Trim", "round", glass="Glass", bars=True)
        w.rect("Trim", 0, w.len, 4.45, 5.3, 0.0, 0.2)
        w.rect("Trim", 0, w.len, 5.3, 5.5, 0.0, 0.3)
        for i in range(1, nb):
            w.rect("Quoin", i * bay - 0.28, i * bay + 0.28, 5.5, e - 1.35, 0.0, 0.12)
        for x in (0.0, w.len):
            w.rect("Quoin", max(0.0, x - 0.45), min(w.len, x + 0.45), 5.5, e - 1.35, 0.0, 0.16)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 6.45, 1.55, 2.6, "Trim", "flat", head="gable" if i % 2 else "bow", glass="Glass")
            w.rect("Trim", s0 - 1.05, s0 + 1.05, 6.0, 6.28, 0.0, 0.2)
            h.opening(w, s0, 10.45, 1.35, 1.95, "Trim", "flat", head="ledge", glass="Glass")
        w.rect("Trim", 0, w.len, e - 1.35, e - 0.9, 0.0, 0.3)
        for x in spots(w.len, 0.84, 0.3):
            w.rect("Trim", x - 0.2, x + 0.2, e - 1.0, e - 0.55, 0.0, 0.55)
        h.cornice(w, e, 0.75, 0.72)
    h.roof("Roof", p, e, 0.72, eaves=0.55, most=5.0, wall="Wall", top="Roof")
    for n in ((0, -1), (1, 0), (0, 1)):
        w = facing(h, p, n[0], n[1], 10)
        if w.len > 15:
            for x in spots(w.len, 4.8, 1.8):
                h.dormer(w, x, e + 0.65, 1.0, 1.05, 0.85, 1.7, mat="Roof", wall="Trim")
    w = facing(h, p, 0, -1, 10)
    m = w.len / 2
    h.door(w, m, 2.1, 3.9, "Trim", arch=True, mat="Wood")
    w.rect("Trim", m - 2.3, m + 2.3, 4.45, 4.75, 0.0, 0.5)
    for k in range(1, 8):
        x = m - 2.2 + k * 4.4 / 8
        w.rect("Quoin", x - 0.2, x + 0.2, 4.75, 5.3, 0.0, 0.3)
    for w2 in sorted((q for q in h.walls(p) if q.len > 18), key=lambda q: -q.len)[:2]:
        if w2.len > 22:
            h.text(w2, w2.len / 2, 4.72, 0.4, "MINISTERSTVO ŽIVOTNÉHO PROSTREDIA", "Letters", 0.14, w2.len - 3.0)


def municipal(h, s):
    """Miestny úrad Staré Mesto: the three-storey civic house east of the gallery, cream walls over
    a rusticated base, deep white cornice and a low red-brown hipped roof."""
    p = tidy(s.poly, 0.2)
    e = 11.4
    h.shell("Wall", p, 0, e)
    for w in h.walls(p):
        if w.len < 4:
            continue
        nb = max(2, round(w.len / 3.9))
        bay = w.len / nb
        w.rect("Stone", 0, w.len, 0.0, 4.5, 0.0, 0.07)
        for k in range(6):
            w.rect("Groove", 0, w.len, 0.7 + k * 0.63, 0.77 + k * 0.63, 0.0, 0.1)
        w.rect("Base", 0, w.len, 0.0, 0.7, 0.0, 0.11)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 1.05, 1.65, 2.75, "Trim", "round", glass="Glass", bars=True)
        w.rect("Trim", 0, w.len, 4.5, 5.05, 0.0, 0.18)
        w.rect("Trim", 0, w.len, 5.05, 5.22, 0.0, 0.28)
        for i in range(1, nb):
            w.rect("Quoin", i * bay - 0.26, i * bay + 0.26, 5.22, e - 1.1, 0.0, 0.1)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            h.opening(w, s0, 6.05, 1.55, 2.15, "Trim", "flat", head="gable" if i % 2 else "bow", glass="Glass")
            w.rect("Trim", s0 - 1.05, s0 + 1.05, 5.7, 5.95, 0.0, 0.2)
            h.opening(w, s0, 9.05, 1.35, 1.55, "Trim", "flat", head="ledge", glass="Glass")
        w.rect("Trim", 0, w.len, e - 0.8, e - 0.45, 0.0, 0.24)
        for x in spots(w.len, 0.82, 0.3):
            w.rect("Trim", x - 0.19, x + 0.19, e - 0.6, e - 0.25, 0.0, 0.48)
        h.cornice(w, e, 0.55, 0.62)
    h.roof("Tile", p, e, 0.72, eaves=0.5, most=4.2, wall="Wall", top="Tile")
    w = facing(h, p, 0, -1, 10)
    m = w.len / 2
    h.door(w, m, 2.2, 3.5, "Trim", arch=True, mat="Wood")
    w.rect("Trim", m - 2.6, m + 2.6, 4.5, 5.35, 0.0, 0.32)
    h.text(w, m, 4.72, 0.48, "MIESTNY ÚRAD", "Letters", 0.16, 4.6)
    for n in ((0, -1), (1, 0)):
        w = facing(h, p, n[0], n[1], 10)
        if w.len > 16:
            for x in spots(w.len, 4.6, 1.8):
                h.dormer(w, x, e + 0.6, 1.05, 1.05, 0.85, 1.7, mat="Tile", wall="Trim")


def _razus(h, s, e=16.4):
    """The apartment houses west of the gallery on Rázusovo nábrežie: five-storey interwar blocks
    with cream walls, string courses, loggias with brown railings and shops on the ground floor."""
    p = tidy(s.poly, 0.12)
    h.shell("Wall", p, 0, e)
    for w in h.walls(p):
        if w.len < 4:
            continue
        nb = max(2, round(w.len / 3.5))
        bay = w.len / nb
        w.rect("Base", 0, w.len, 0.0, 4.05, 0.0, 0.08)
        for i in range(nb):
            s0 = (i + 0.5) * bay
            if w.n.y < -0.5 or w.len < 12:
                # shopfront or caffe front with awning
                h.opening(w, s0, 0.55, bay * 0.68, 2.75, "Trim", "flat", glass="Glass", bars=True)
            else:
                h.opening(w, s0, 0.8, 1.35, 2.3, "Trim", "flat", glass="Glass", bars=True)
        w.rect("Trim", 0, w.len, 4.0, 4.5, 0.0, 0.2)
        w.rect("Dark", 0, w.len, 3.94, 4.0, 0.0, 0.14)
        for i in range(1, nb):
            w.rect("Trim", i * bay - 0.32, i * bay + 0.32, 4.5, e - 1.1, 0.0, 0.12)
        for f in range(4):
            z0 = 5.3 + f * 2.75
            for i in range(nb):
                s0 = (i + 0.5) * bay
                h.opening(w, s0, z0, 1.3, 1.95, "Trim", "flat", glass="Glass")
                w.rect("Trim", s0 - 0.9, s0 + 0.9, z0 - 0.22, z0 - 0.06, 0.0, 0.14)
                if (w.n.y < -0.5 or w.len > 16) and i % 2 == 0:
                    w.rect("Rail", s0 - 1.0, s0 + 1.0, z0 - 0.08, z0 + 0.62, 0.0, 0.4)
                    w.rect("Trim", s0 - 1.1, s0 + 1.1, z0 - 0.16, z0 - 0.02, 0.0, 0.46)
        # continuous small cornice under the attic and a plain parapet with coping
        w.rect("Trim", 0, w.len, e - 1.1, e - 0.82, 0.0, 0.16)
        w.rect("Trim", 0, w.len, e - 0.32, e - 0.1, 0.0, 0.2)
    parapet(h, "Trim", p, e - 0.32, e + 0.32, 0.26)
    cap(h, "Roof", p, e + 0.05, up=True)
    inner = eroded(p, 3.0, 0.4)
    if inner is not None and inner.area > 45:
        h.solid_block("Wall", inner, e + 0.32, e + 2.55, top="Roof")
        for w in h.walls(inner):
            if w.len > 4:
                for x in spots(w.len, 3.2, 1.0):
                    h.pane("Glass", w, x - 0.7, x + 0.7, e + 0.9, e + 2.0, 0.035)
    for w in sorted(h.walls(p), key=lambda w: -w.len)[:2]:
        if w.len < 12:
            continue
        h.text(w, w.len / 2, 4.12, 0.42, "CAFÉ MÚZEUM" if w.len > 18 else "GALÉRIA", "Sign", 0.12, min(w.len - 3.0, 9.0))


def razus1(h, s):
    _razus(h, s)


def razus2(h, s):
    _razus(h, s)


COLOURS = {
    "castle": dict(Wall="f2efe6", Trim="e2ddcf", Stone="c9b99a", Tile="b0563a", Rock="7f8566", Gold="d8a93a"),
    "martin": dict(Wall="efe8da", Trim="d8cfbb", Stone="c4b89f", Tower="ebe3d2", Slate="b0533a", Copper="76a893"),
    "michael": dict(Wall="f1ead9", Trim="fbf8ef", Stone="b9ab92", Copper="7fb09c"),
    "townhall": dict(Wall="ddd0ae", Trim="f5eedd", Yellow="e4b758", Stone="b9ab92", Tile="a35236", Plinth="a79d8e", Copper="7fb09c"),
    "primate": dict(Wall="e8b9a4", Trim="f8f1e4", Plinth="cbbfae", Tile="96503c"),
    "bluechurch": dict(Wall="b9d7ea", Trim="f4f8fa", Tile="4f8fc0", Plinth="d5e4ee"),
    "theatre": dict(Wall="e9e0cb", Trim="f8f3e6", Slate="6f7f7a", Copper="7aa896", Plinth="b8afa0"),
    "president": dict(Wall="f4efe2", Trim="fffdf6", Roof="8f5a46", Plinth="cfc6b4", Flagw="f4f4f4", Flagb="2d4f9e", Flagr="c4262e"),
    "ufo": dict(White="eceeee", Iron="8b9196", Glass="33505c"),
    "newtheatre": dict(Wall="ddd2bd", Trim="c3b69e", Glass="46606c"),
    "slavin": dict(Wall="e6dfcf", Trim="f2ede0", Stone="d2c8b4", Copper="55524a"),
    "reduta": dict(Wall="e6d3ac", Trim="f8f1df", Slate="5f6b66", Plinth="a79d8e"),
    "museum": dict(Wall="e2cfa3", Trim="f0dcbc", Stone="b9a184", Front="e6c39c", Tile="99523c", Plinth="b0a48c"),
    "radio": dict(Wall="a7a196", Steel="7b4a35", Rust="5d3526", Glass="55483f"),
    "station": dict(Wall="ecdcb4", Trim="fbf6e8", Tile="9c4f3a", Plinth="b8afa0", Board="2a5d9e", Hall="cfc9ae", Rib="a9a48b"),
    "bank": dict(Wall="d9d3c6", Trim="e8e3d8", Glass="3f6675"),
    "market": dict(Wall="e8d3a0", Trim="f8f2e2", Tin="8f9a96", Plinth="a79d8e"),
    "euroveatower": dict(Wall="d8dadb", Trim="f2f2f0", Glass="46687a", Panel="dfe1e0", Steel="8f989c", Roof="8a9691", Letters="ffffff"),
    "trinity": dict(Wall="ecd6ae", Trim="fbf5e6", Copper="7fb09c", Tile="9c4f3a", Plinth="b8afa0"),
    "jesuit": dict(Wall="f1eee6", Trim="d9d4c8", Stone="b5b0a4", Tile="93493a", Plinth="b8afa0", Wood="6d2a22"),
    "franciscan": dict(Wall="efe2c2", Trim="fbf7ec", Tile="9c4f3a", Plinth="b8afa0", Stone="c9bfa9", Copper="7fb09c"),
    "clarissine": dict(Wall="ddd2bd", Trim="cabfa8", Stone="b9ab92", Tile="8f4a38"),
    "carlton": dict(Wall="efe3c6", Trim="fbf7ec", Slate="59605f", Plinth="b8afa0"),
    "parliament": dict(Wall="ece7dc", Trim="d8d2c5", Glass="3f5560", Flagw="f4f4f4", Flagb="2d4f9e", Flagr="c4262e"),
    "aupark": dict(Wall="d8dadb", Trim="b9c3c9", Glass="41677c"),
    "eurovea": dict(Wall="e8e4da", Trim="f2f0ea", Glass="4b6a78", Letters="ffffff", Base="d6cdbb", Panel="ece8de", Steel="9aa2a4",
                  Roof="7f8b74", Rail="a9c6cf", Aqua="9fc4cf", RoofSteel="8a9691"),
    "synagogue": dict(Wall="d9c8a6", Trim="c9bda6", Plinth="6f675b", Pillar="a08e72", Red="a4472f"),
    "fountain": dict(Stone="bdb29c", Shop="5f93a6"),
    "ganymede": dict(Stone="d5ccb8", Shop="5f93a6", Copper="55685c"),
    "gothictower": dict(Stone="b3a588", Trim="cabd9f"),
    "cumil": dict(Bronze="7a5b38", Fold="96754a"),
    "column": dict(Stone="d9d0bd", Cloud="e9e4d8"),
    "sng": dict(Panel="dcd8cc", White="f3f0e8", Box="b4babd", Canopy="8b9296", Steel="a4a9ab", Frame="f1eee6", Trim="e6e2d8",
                Red="ad2f3b", RedDark="6f232b", Glass="22323b", Art="2c68ad", Art2="7fb0d8", Tile="b7593c", Pave="c5bfb2"),
    "esterhazy": dict(Wall="bdc8a3", Trim="eef0e2", Stone="a8b38f", Groove="8b987b", Quoin="c9d1b6",
                      RoofTile="8a5140", Letters="3d4438", Plinth="9aa18c"),
    "dessewffy": dict(Wall="d3d5d2", Trim="f0f1ee", Base="a9adb0", Groove="8a8f93", Quoin="c2c5c4",
                      Roof="5f6a6e", Glass="33454e"),
    "devin": dict(Wall="e7ddc6", Trim="f3efe3", Base="c5b99f", Stone="d8cfb8", Glass="33474f", Frame="f1ede2",
                  Rail="6b4b3b", Roof="8c9190", Sign="1c3a63", Dark="2f3a3f", Pave="c9c1ae"),
    "parkinn": dict(Wall="ece4d2", Trim="f6f2e7", Base="c3b9a6", Stone="d6cdb9", Glass="3a5463", Frame="f3efe4",
                    Rail="d9d4c6", Roof="67717a", Sign="3d8a3f", Dark="34414a"),
    "avance": dict(Wall="e4dcc9", Trim="f5f1e6", Base="b9ae98", Stone="cfc5ae", Glass="3b5666", Rail="a9c6cf",
                   Roof="8b9392", Letters="2c3a42"),
    "ministry": dict(Wall="d9d5c8", Trim="f2efe6", Base="b5b1a3", Stone="c3bfb1", Groove="a09c8e", Quoin="e6e3d9",
                     Glass="34464e", Roof="5d6d68", Wood="5b4330", Letters="3a3f3c"),
    "municipal": dict(Wall="e8d9b8", Trim="f4eee0", Base="b8ac93", Stone="d3c5a8", Groove="ac9f87", Quoin="f0e8d4",
                      Glass="34464e", Tile="9a5a3f", Wood="5b4330", Letters="3a3f3c"),
    "razus1": dict(Wall="e2d8bd", Trim="f3f0e7", Base="c0b59e", Glass="3a4d58", Rail="6c5746", Roof="8b908e",
                   Sign="27384a", Dark="333d42"),
    "razus2": dict(Wall="e9e1cc", Trim="f5f2ea", Base="c6bca6", Glass="3a4d58", Rail="6c5746", Roof="8b908e",
                   Sign="27384a", Dark="333d42"),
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
