"""Incheba, Aupark, Tesco Petržalka and OC Danubia. Outlines, the heights of the parts, the places of
the doors and car parks and the shops are from the map data and the centres' own lists; colours and
cladding are drawn in the manner of such buildings. Brands are names in their colours, without logos.
Usage: python centres.py <out folder> [names…] [--render]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from kit import House, axes, export, lonlat, render, tidy, tidy_ring  # noqa: E402
from landmarks import SHAPES, curtain, spots  # noqa: E402
from landmarks_list import CENTRES  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402

BRANDS = {  # board, letters
    "TESCO": ("White", "Red"), "Kaufland": ("Red", "White"), "Lidl": ("Blue", "Yellow"), "NAY": ("Red", "White"), "Action": ("Blue", "White"),
    "JYSK": ("Navy", "White"), "CCC": ("White", "Orange"), "dm": ("White", "Navy"), "Dráčik": ("Yellow", "Red"), "Sportisimo": ("Navy", "White"),
    "Dr. Max": ("White", "Green"), "BENU": ("White", "Green"), "KIK": ("White", "Red"), "Super Zoo": ("Green", "White"), "Tescoma": ("White", "Dark"),
    "Pizza Carla": ("Dark", "White"), "H&M": ("White", "Red"), "Müller": ("Orange", "White"), "Pepco": ("Blue", "White"), "Deichmann": ("Green", "White"),
    "INTERSPORT": ("Blue", "White"), "sinsay": ("Dark", "White"), "Takko Fashion": ("Red", "White"), "Zara": ("White", "Dark"), "KFC": ("Red", "White"),
    "Peek & Cloppenburg": ("Dark", "White"), "Lindex": ("White", "Red"), "HUMANIC": ("White", "Red"), "Cinema City": ("Orange", "Dark"), "New Yorker": ("Dark", "White"),
}
COLOURS = dict(
    Wall="d9dcdc", Trim="f1f2f0", Seam="c2c7c8", Dark="33383c", Plinth="8b9092", Flat="b4b3ab", Vent="9aa1a4", Panel="2d4566", White="fafaf7", Red="d2202e",
    Blue="1d55a5", Navy="17305c", Green="2f8a4a", Yellow="f4cc2a", Orange="ef7d22", Accent="b3392f", Accent2="8f979b", Glass="4a6f82", Shop="6f97a6",
)
GLOW = {"Glass": 0.05, "Shop": 0.3, "White": 0.08, "Red": 0.15, "Yellow": 0.15, "Orange": 0.12}


def plan(s, g=None, least=0.3):
    return tidy(lonlat(g or s["g"], s["c"]), least)


def outer(h, poly):
    return h.walls(Polygon(poly.exterior))


def looks(w, x, y, least=0.75):
    return w.n.dot(Vector((x, y)).normalized()) > least


def clad(h, w, z0, z1, step=3.0, seam="Seam", base=0.8):
    """Metal panels: thin upright seams, a dark foot and a pale edge at the roof."""
    n = max(1, round(w.len / step))
    for i in range(1, n):
        s = w.len * i / n
        h.pane(seam, w, s - 0.05, s + 0.05, z0 + base, z1 - 0.5, 0.04)
    for z in (z0 + (z1 - z0) * 0.36, z0 + (z1 - z0) * 0.68):
        h.pane(seam, w, 0, w.len, z - 0.04, z + 0.04, 0.045)
    if base:
        h.pane("Plinth", w, 0, w.len, z0, z0 + base, 0.08)


def roof(h, poly, z, rim=0.9):
    h.lid("Flat", poly, z)
    for r in [poly.exterior, *poly.interiors]:
        q = tidy_ring(r.coords, 0.05)
        ring = Polygon(q)
        if ring.area > 9:
            h.ring("Trim", q if ring.exterior.is_ccw else q[::-1], 0, 0.45, z - 0.35, z + rim)


def plant(h, poly, z, seed, vents=20, solar=0, lights=0, clear=()):
    """What stands on a big flat roof: air units, ducts, roof lights and rows of solar panels."""
    r = random.Random(seed)
    c, u, long, wide = axes(poly)
    v = Vector((-u.y, u.x))
    inner = poly.buffer(-5)
    keep = [Polygon(q) if not hasattr(q, "area") else q for q in clear]
    at = lambda i, j: c + u * i + v * j
    ok = lambda p, size: inner.contains(Point(p).buffer(size)) and not any(k.intersects(Point(p).buffer(size)) for k in keep)

    def put(p, size):
        keep.append(Point(p).buffer(size + 0.6))

    for k in range(lights):  # long roof lights in rows
        for j in (-wide * 0.22, wide * 0.05, wide * 0.3):
            p = at(-long / 2 + long * (k + 0.5) / lights, j)
            if ok(p, 3.2):
                h.block("Trim", p, u, 5.4, 2.4, z, z + 0.45)
                h.block("Shop", p, u, 5.0, 2.0, z + 0.45, z + 0.7)
                put(p, 3.2)
    for k in range(solar):
        p = at(-long * 0.36 + (k % 12) * long * 0.065, wide * (0.17 - 0.075 * (k // 12)))
        if ok(p, 3.4):
            a, b = p - u * 3.0, p + u * 3.0
            h.face("Panel", [(*(a - v * 1.0), z + 0.25), (*(b - v * 1.0), z + 0.25), (*(b + v * 1.0), z + 1.15), (*(a + v * 1.0), z + 1.15)], (0, 0, 1))
            put(p, 2.6)
    for _ in range(vents * 8):
        if vents <= 0:
            break
        p = at(r.uniform(-long / 2, long / 2), r.uniform(-wide / 2, wide / 2))
        size = r.choice((1.4, 2.2, 3.0))
        if ok(p, size):
            h.block("Vent", p, u, size * 1.5, size, z, z + size * 0.6 + 0.3)
            h.block("Dark", p, u, size * 1.1, size * 0.6, z + size * 0.6 + 0.3, z + size * 0.6 + 0.4)
            put(p, size)
            vents -= 1


def sign(h, w, s, z, high, name, wide=None, d=0.14, says=None):
    """A brand's board with its name."""
    board, letters = BRANDS.get(name, ("White", "Dark"))
    wide = wide or min(w.len - 1, len(says or name) * high * 0.62 + 1.2)
    w.rect(board, s - wide / 2, s + wide / 2, z, z + high, 0, d)
    h.text(w, s, z + high * 0.24, high * 0.52, says or name, letters, d + 0.03, wide - 0.5)


def tesco_sign(h, w, s, z, high, says="TESCO", d=0.2):
    """Red letters over broken blue stripes."""
    wide = high * 3.4
    w.rect("White", s - wide / 2, s + wide / 2, z, z + high, 0, d)
    h.text(w, s, z + high * 0.38, high * 0.46, says, "Red", d + 0.04, wide - 0.8)
    for i in range(5):
        a = s - wide * 0.4 + i * wide * 0.165
        h.shape("Blue", w, [(a, z + high * 0.14), (a + wide * 0.12, z + high * 0.14), (a + wide * 0.14, z + high * 0.25), (a + wide * 0.02, z + high * 0.25)], d + 0.04)


def portal(h, w, s, wide, high, deep=3.0, frame="Trim", name=None):
    """A glazed entrance under a deep frame, with sliding doors."""
    w.rect(frame, s - wide / 2 - 0.8, s - wide / 2, 0, high + 0.8, 0, deep)
    w.rect(frame, s + wide / 2, s + wide / 2 + 0.8, 0, high + 0.8, 0, deep)
    w.rect(frame, s - wide / 2, s + wide / 2, high, high + 0.8, 0, deep)
    glazing(h, w, s - wide / 2, s + wide / 2, 0, high, 0.12)
    for k in (-1, 1):
        a, b = sorted((s + k * 0.4, s + k * 3.0))
        w.rect("Dark", a, b, 0, 2.7, 0, 0.3)
        h.pane("Shop", w, a + 0.12, (a + b) / 2 - 0.04, 0.1, 2.55, 0.32)
        h.pane("Shop", w, (a + b) / 2 + 0.04, b - 0.12, 0.1, 2.55, 0.32)
    if name:
        h.text(w, s, high + 0.95, 1.5, name, "Red", deep * 0.5, wide)


def glazing(h, w, a, b, z0, z1, d=0.08, mull=1.9, storey=3.2, glass="Shop"):
    h.pane(glass, w, a, b, z0, z1, d)
    for i in range(max(1, round((b - a) / mull)) + 1):
        s = a + (b - a) * i / max(1, round((b - a) / mull))
        h.pane("Trim", w, max(a, s - 0.05), min(b, s + 0.05), z0, z1, d + 0.03)
    for i in range(1, max(1, round((z1 - z0) / storey))):
        z = z0 + (z1 - z0) * i / max(1, round((z1 - z0) / storey))
        h.pane("Trim", w, a, b, z - 0.06, z + 0.06, d + 0.035)


def docks(h, w, s0, s1, step=9.0):
    """Loading bays for lorries."""
    for i in range(max(1, round((s1 - s0) / step))):
        s = s0 + step * (i + 0.5)
        if s + 2.2 > s1:
            break
        w.rect("Dark", s - 2.0, s + 2.0, 0.9, 4.8, 0, 0.5)
        h.pane("Vent", w, s - 1.5, s + 1.5, 1.1, 4.3, 0.52)
        for k in (-1.7, 1.7):
            w.rect("Yellow", s + k - 0.12, s + k + 0.12, 0.3, 1.1, 0, 0.7)


def pylon(h, x, y, high, names, u=Vector((1, 0))):
    """A tall sign by the road with the shops of the centre on it, both sides."""
    h.block("Accent2", (x, y), u, 4.2, 0.9, 0, high)
    a, b = Vector((x, y)) - u * 2.1, Vector((x, y)) + u * 2.1
    n = Vector((u.y, -u.x)) * 0.45
    for p, q in ((a + n, b + n), (b - n, a - n)):
        w = h.wall(tuple(p), tuple(q))
        step = (high - 2.4) / len(names)
        for i, name in enumerate(names):
            sign(h, w, w.len / 2, high - 0.3 - step * (i + 1), step - 0.25, name, 3.8, 0.08)


# ------------------------------------------------------------------------------ Incheba
def incheba(h, s):
    parts = {p.get("h", p.get("roof", "low")): plan(s, p["g"]) for p in s["parts"]}
    tower, hall, low = parts[85.6], parts["round"], parts["low"]
    # the long hall, with its rounded stair towers toward the car park
    h.shell("Wall", hall, 0, 13.5)
    for w in outer(h, hall):
        if w.len < 6:
            if w.n.y < 0.2:
                glazing(h, w, 0.1, w.len - 0.1, 1.0, 12.4, 0.05, 1.4, 3.6)
            continue
        clad(h, w, 0, 13.5, 6.0)
        if w.len > 14:
            glazing(h, w, 1.0, w.len - 1.0, 1.0, 4.6, 0.1, 2.0)
            glazing(h, w, 1.0, w.len - 1.0, 7.0, 10.4, 0.1, 2.0)
            for q in spots(w.len, 12.0):
                w.rect("Trim", q - 0.35, q + 0.35, 0, 13.2, 0, 0.8)
    roof(h, hall, 13.5, 0.7)
    c, u, long, wide = axes(hall)
    v = Vector((-u.y, u.x))
    if u.x < 0:
        u, v = -u, -v
    n = 9  # shallow curved roof shells side by side
    mid = Polygon(hall.exterior).buffer(-9).buffer(4)
    top_c = c + v * 2.5
    bay = (long - 12) / n
    half = 19.0
    for i in range(n):
        x0 = -long / 2 + 6 + bay * i
        P = [(x0 + bay * k / 8, 14.0 + 4.6 * math.sin(math.pi * k / 8)) for k in range(9)]
        for (a, za), (b, zb) in zip(P, P[1:]):
            q = [top_c + u * a - v * half, top_c + u * b - v * half, top_c + u * b + v * half, top_c + u * a + v * half]
            h.face("Vent" if i % 2 else "Trim", [(*q[0], za), (*q[1], zb), (*q[2], zb), (*q[3], za)], (0, 0, 1))
        for k in (-1, 1):
            e = [top_c + u * a + v * (k * half) for a, _ in P]
            h.face("Shop", [(*p, z) for p, (_, z) in zip(e, P)], (*(v * k), 0))
    h.shell("Wall", low, 0, 7.5)
    for w in outer(h, low):
        if w.len > 6:
            clad(h, w, 0, 7.5, 5.0)
            if w.n.y > 0.5:
                glazing(h, w, 1.0, w.len - 1.0, 1.0, 5.6, 0.1, 2.2)
    roof(h, low, 7.5)
    south = max((w for w in outer(h, hall) if looks(w, 0, -1)), key=lambda w: w.len)
    south.rect("White", south.len / 2 - 17, south.len / 2 + 17, 10.7, 13.4, 0.4, 0.95)
    h.text(south, south.len / 2, 11.2, 1.7, "INCHEBA EXPO BRATISLAVA", "Blue", 1.0, 32)
    porch = min((w for w in outer(h, hall) if looks(w, 0, -1) and 12 < w.len < 30), key=lambda w: w.p(w.len / 2, 0, 0)[1])
    portal(h, porch, porch.len / 2, porch.len - 5, 6.4, 3.0, "Trim")
    h.text(porch, porch.len / 2, 8.2, 2.4, "INCHEBA EXPO", "Blue", 0.9, porch.len - 2)
    # the tower: two slabs set side by side, ribbon windows between pale bands, blind ends
    H = 82.0
    h.shell("Trim", tower, 0, H)
    for w in outer(h, tower):
        if w.len > 12:
            for i in range(19):
                z = 3.6 + i * 4.05
                h.pane("Glass", w, 0.7, w.len - 0.7, z, z + 2.3, 0.05)
                for q in spots(w.len - 1.4, 1.8):
                    h.pane("Seam", w, q + 0.7 - 0.06, q + 0.7 + 0.06, z, z + 2.3, 0.08)
                w.rect("White", 0.3, w.len - 0.3, z - 0.18, z, 0, 0.25)
        elif w.len > 4:
            h.pane("Seam", w, w.len / 2 - 0.7, w.len / 2 + 0.7, 5, H - 4, 0.04)
            for i in range(19):
                z = 3.6 + i * 4.05
                h.pane("Glass", w, w.len / 2 - 0.55, w.len / 2 + 0.55, z, z + 2.3, 0.07)
    roof(h, tower, H, 1.4)
    c, u, long, wide = axes(tower)
    core = c + u * 2
    h.block("Accent2", core, u, long * 0.5, wide * 0.55, H, H + 3.6)
    h.block("Iron", core, u, 0.3, 0.3, H + 3.6, H + 13)
    for k in (-1.2, 1.2):
        h.block("Iron", core + u * (k * 4), u, 0.15, 0.15, H + 3.6, H + 8)
    for w in outer(h, tower):
        if w.len > 20:
            w.rect("Navy", w.len / 2 - 13, w.len / 2 + 13, H - 0.2, H + 4.4, 0, 0.4)
            h.text(w, w.len / 2, H + 0.8, 2.5, "INCHEBA", "White", 0.46, 24)
    plant(h, low, 7.5, 3, 14)


def expoarena(h, s):
    p = plan(s)
    z = 13.0
    h.shell("Wall", p, 0, z)
    for w in outer(h, p):
        clad(h, w, 0, z, 4.0)
        w.rect("Accent", 0, w.len, z - 2.2, z - 1.6, 0, 0.12)
        if w.len > 50:
            glazing(h, w, 4, w.len - 4, 0.8, 4.6, 0.1, 2.4)
            h.text(w, w.len / 2, 7.0, 3.0, "EXPO ARENA", "Navy", 0.16, w.len - 8)
    roof(h, p, z)
    front = max((w for w in outer(h, p) if looks(w, 0, -1)), key=lambda w: w.len)
    portal(h, front, front.len * 0.78, 14, 5.4, 3.4)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for i in range(6):  # the trusses that carry the roof stand above it
        q = c + u * (-long * 0.36 + i * long * 0.145)
        rail = LineString([tuple(q - v * 60), tuple(q + v * 60)]).intersection(p.buffer(-2))
        rail = max(getattr(rail, "geoms", [rail]), key=lambda g: g.length)
        a, b = (Vector(x) for x in (rail.coords[0], rail.coords[-1]))
        m, d = (a + b) / 2, (b - a).normalized()
        L = (b - a).length
        for zz in (0.9, 3.4):
            h.block("Trim", m, d, L, 0.5, z + zz, z + zz + 0.45)
        w = h.wall(tuple(a), tuple(b))
        k = round(L / 4)
        for j in range(k):
            s0, s1 = L * j / k, L * (j + 1) / k
            z0, z1 = (1.2, 3.5) if j % 2 else (3.5, 1.2)
            w.slab("Trim", [(s0, z + z0), (s1, z + z1), (s1, z + z1 + 0.3), (s0, z + z0 + 0.3)], -0.12, 0.12)
    plant(h, p, z, 5, 10)


def expohall(h, s):
    """A long pavilion under one curved roof."""
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    h.shell("Wall", p, 0, 6.0)
    for w in outer(h, p):
        clad(h, w, 0, 6.0, 4.5)
        if w.len > 40:
            glazing(h, w, 2, w.len - 2, 3.4, 5.4, 0.1, 3.0)
            for q in spots(w.len, 24):
                w.rect("Dark", q - 2.2, q + 2.2, 0, 3.1, 0, 0.15)
                h.pane("Shop", w, q - 1.9, q + 1.9, 0.1, 2.9, 0.17)
    P = [(-wide / 2 - 0.6 + (wide + 1.2) * k / 12, 5.9 + 4.6 * math.sin(math.pi * k / 12)) for k in range(13)]
    e = long / 2 + 0.5
    for (a, za), (b, zb) in zip(P, P[1:]):
        q = [c - u * e + v * a, c + u * e + v * a, c + u * e + v * b, c - u * e + v * b]
        h.face("Vent", [(*q[0], za), (*q[1], za), (*q[2], zb), (*q[3], zb)], (0, 0, 1))
    for k in (-1, 1):
        h.face("Shop", [(*(c + u * (k * long / 2) + v * a), z) for a, z in P], (*(u * k), 0))
    for i in range(1, 12):
        q = -long / 2 + long * i / 12
        for (a, za), (b, zb) in zip(P, P[1:]):
            m = [c + u * (q - 0.2) + v * a, c + u * (q + 0.2) + v * a, c + u * (q + 0.2) + v * b, c + u * (q - 0.2) + v * b]
            h.face("Trim", [(*m[0], za + 0.06), (*m[1], za + 0.06), (*m[2], zb + 0.06), (*m[3], zb + 0.06)], (0, 0, 1))


def simple(z, floors, name=None, letters="Navy"):
    def draw(h, s):
        p = plan(s)
        h.shell("Wall", p, 0, z)
        for w in outer(h, p):
            clad(h, w, 0, z, 4.0)
            if w.len > 5:
                for i in range(floors):
                    a = 1.0 + i * z / floors
                    glazing(h, w, 0.8, w.len - 0.8, a, a + z / floors - 1.6, 0.1, 2.0, 9)
        roof(h, p, z)
        if name:
            for w in sorted(outer(h, p), key=lambda w: -w.len)[:2]:
                w.rect("White", w.len / 2 - len(name) * 0.8 - 0.6, w.len / 2 + len(name) * 0.8 + 0.6, z - 0.4, z + 2.0, 0, 0.3)
                h.text(w, w.len / 2, z + 0.1, 1.4, name, letters, 0.34, len(name) * 1.6)
        plant(h, p, z, len(name or "x"), 6)

    return draw


# ------------------------------------------------------------------------------ Aupark
def auparkmall(h, s):
    whole = plan(s)
    parts = sorted(((plan(s, p["g"], 0.1), p["h"], p.get("floors", 2)) for p in s["parts"] if p.get("h")), key=lambda q: -q[0].area)
    middle = [q for q in parts if q[1] > 25]
    for g, high, floors in parts:
        if high in (30.0, 40.0) and g.area < 700:
            continue
        top = {22.0: 17.5, 18.0: 16.0, 21.0: 21.0}.get(high, 25.0)
        edge = whole.exterior.buffer(1.2)
        h.shell("Wall", g, 0, top)
        for w in outer(h, g):
            if w.len < 1.0:
                continue
            a, b = (Point(w.p(q, 0, 0)[:2]) for q in (w.len * 0.2, w.len * 0.8))
            street = edge.contains(a) and edge.contains(b)
            if not street:
                clad(h, w, 0, top, 5, base=0)
                continue
            park = w.n.y > 0.25  # toward Sad Janka Kráľa; the other side is Einsteinova
            if w.len < 7:
                glazing(h, w, 0.1, w.len - 0.1, 0.6, 5.0, 0.06, 1.8)
                h.pane("Accent2", w, 0, w.len, 5.4, 6.0, 0.06)
                h.pane("Accent2", w, 0, w.len, 11.0, 11.5, 0.06)
                if park:
                    glazing(h, w, 0.1, w.len - 0.1, 6.4, 10.6, 0.06, 1.8)
                continue
            glazing(h, w, 0.5, w.len - 0.5, 0.6, 5.0, 0.1, 2.2)
            w.rect("Accent2", 0, w.len, 5.3, 6.0, 0, 0.5)
            n = max(1, round(w.len / 11))
            for i in range(n):  # stone-coloured panels and glass by turns
                q0, q1 = w.len * i / n + 0.5, w.len * (i + 1) / n - 0.5
                if i % 2 == (0 if park else 1):
                    glazing(h, w, q0, q1, 6.6, top - 2.0, 0.1, 1.9)
                else:
                    w.rect("Stone", q0, q1, 6.5, top - 1.8, 0, 0.25)
            w.rect("Trim", 0, w.len, top - 1.2, top, 0, 0.6)
        roof(h, g, top, 1.0)
    # the glass vault over the mall, following its bend
    line = LineString([(-118, 128), (-82, 78), (-42, 25), (0, -14), (55, -38), (125, -50), (190, -58)])
    for a, b in zip(line.coords, line.coords[1:]):
        A, B = Vector(a), Vector(b)
        d = (B - A).normalized()
        m = Vector((-d.y, d.x))
        z = 17.4
        if (A + B).x / 2 > 20:
            z = 15.9
        if -45 < (A + B).x / 2 < 30:
            z = 25.0
        P = [(-5.5 + 11 * k / 8, z + 0.3 + 3.8 * math.sin(math.pi * k / 8)) for k in range(9)]
        k = max(2, round((B - A).length / 4))
        for (o0, z0), (o1, z1) in zip(P, P[1:]):
            q = [A + m * o0, B + m * o0, B + m * o1, A + m * o1]
            h.face("Shop", [(*q[0], z0), (*q[1], z0), (*q[2], z1), (*q[3], z1)], (0, 0, 1))
            for i in range(k + 1):
                c = A + (B - A) * (i / k)
                e = [c - d * 0.12 + m * o0, c + d * 0.12 + m * o0, c + d * 0.12 + m * o1, c - d * 0.12 + m * o1]
                h.face("Trim", [(*e[0], z0 + 0.08), (*e[1], z0 + 0.08), (*e[2], z1 + 0.08), (*e[3], z1 + 0.08)], (0, 0, 1))
        for end, side in ((A, -1), (B, 1)):
            h.face("Shop", [(*(end + m * o), zz) for o, zz in P], (*(d * side), 0))
    strip = line.buffer(9)
    for g, high, floors in parts:
        if g.area > 2000:
            plant(h, g, {22.0: 17.5, 18.0: 16.0, 21.0: 21.0}.get(high, 25.0), int(g.area), 16, clear=[strip])
    # the round glass hall in the middle and the big names
    walls = [w for w in outer(h, whole) if w.len > 9]
    south = max((w for w in walls if looks(w, 0.1, -1) and w.p(w.len / 2, 0, 0)[0] > 20), key=lambda w: w.len)
    portal(h, south, south.len * 0.2, 13, 8.6, 5.0, "Accent")
    h.text(south, south.len * 0.2, 10.2, 3.0, "AUPARK", "Accent", 3.2, 15)
    for i, name in enumerate(("Zara", "Lindex", "Cinema City", "New Yorker")):
        sign(h, south, south.len * (0.4 + i * 0.155), 11.4, 2.2, name, d=0.5)
    west = max((w for w in walls if looks(w, -1, -0.7) and w.p(w.len / 2, 0, 0)[0] < -60), key=lambda w: w.len)
    portal(h, west, west.len * 0.5, 11, 8.6, 4.0, "Accent")
    h.text(west, west.len * 0.5, 10.6, 2.6, "AUPARK", "Accent", 2.4, 13)
    if west.len > 45:
        sign(h, west, west.len * 0.2, 11.6, 2.0, "Peek & Cloppenburg", d=0.5)
        sign(h, west, west.len * 0.82, 11.6, 2.0, "H&M", d=0.5)
    north = max((w for w in walls if looks(w, 0.75, 0.65, 0.7) and w.p(w.len / 2, 0, 0)[0] < -60), key=lambda w: w.len)
    portal(h, north, north.len * 0.5, 10, 8.0, 3.4, "Accent")
    h.text(north, north.len * 0.5, 9.8, 2.4, "AUPARK", "Accent", 2.0, 12)
    for g, high, floors in middle:
        if g.area > 700:
            c, u, long, wide = axes(g)
            w = max((w for w in outer(h, g) if looks(w, 0, -1, 0.5)), key=lambda w: w.len)
            q = w.p(w.len / 2, 0, -2.5)
            board = h.wall(tuple(Vector(q[:2]) - w.a * 13), tuple(Vector(q[:2]) + w.a * 13))
            board.rect("Accent", 0, 26, 25.6, 31.4, -0.6, 0)
            h.text(board, 13, 26.8, 3.4, "AUPARK", "White", 0.06, 23)
            back = h.wall(tuple(Vector(q[:2]) + w.a * 13 - w.n * 0.6), tuple(Vector(q[:2]) - w.a * 13 - w.n * 0.6))
            h.text(back, 13, 26.8, 3.4, "AUPARK", "White", 0.06, 23)


# ------------------------------------------------------------------------------ Tesco Petržalka
def tescopetrzalka(h, s):
    west, east = sorted((plan(s, p["g"]) for p in s["parts"]), key=lambda g: g.centroid.x)
    whole = plan(s)
    for g, z in ((west, 9.6), (east, 8.2)):
        h.shell("Wall", g, 0, z)
        roof(h, g, z)
        for w in outer(h, g):
            if w.len > 3:
                clad(h, w, 0, z, 4.0)
    walls = outer(h, whole)
    west_side = max((w for w in walls if looks(w, -1, 0)), key=lambda w: w.len)
    north = max((w for w in walls if looks(w, 0, 1)), key=lambda w: w.len)
    slant = max((w for w in walls if looks(w, 0.5, 0.86, 0.95)), key=lambda w: w.len)
    easts = sorted((w for w in walls if looks(w, 1, 0, 0.9)), key=lambda w: -w.len)
    # Panónska cesta: a big Tesco sign over the loading side
    tesco_sign(h, west_side, west_side.len * 0.24, 4.6, 5.4)
    tesco_sign(h, west_side, west_side.len * 0.78, 4.6, 5.4)
    docks(h, west_side, west_side.len * 0.4, west_side.len * 0.66)
    for w in (north, slant, *easts[:1]):
        w.rect("Accent2", 0, w.len, 5.6, 6.0, 0, 1.6)  # a canopy along the shops
    glazing(h, north, north.len * 0.35, north.len - 2, 0.6, 5.2, 0.12, 2.2)
    tesco_sign(h, north, north.len * 0.2, 4.4, 6.4)
    h.text(north, north.len * 0.2, 2.2, 1.3, "EXTRA hypermarket", "Blue", 0.12, 22)
    portal(h, north, north.len * 0.62, 11, 7.4, 4.4, "White")
    north.rect("White", north.len * 0.62 - 6.3, north.len * 0.62 + 6.3, 8.2, 10.4, 2.0, 2.4)
    h.text(north, north.len * 0.62, 8.8, 1.1, "GALÉRIA PETRŽALKA", "Accent", 2.45, 12)
    for i, name in enumerate(("INTERSPORT", "H&M")):
        sign(h, north, north.len * (0.42 if i else 0.86), 6.4, 1.9, name)
    n = 5
    for i, name in enumerate(("Müller", "Pepco", "sinsay", "Deichmann", "dm")):
        q = slant.len * (i + 0.5) / n
        glazing(h, slant, q - slant.len / n / 2 + 0.5, q + slant.len / n / 2 - 0.5, 0.6, 4.8, 0.12, 2.0)
        sign(h, slant, q, 6.3, 1.4, name, slant.len / n - 1.6)
    e = easts[0]
    portal(h, e, e.len * 0.55, 11, 7.0, 4.0, "White")
    e.rect("White", e.len * 0.55 - 6.3, e.len * 0.55 + 6.3, 7.8, 10.0, 1.8, 2.2)
    h.text(e, e.len * 0.55, 8.4, 1.1, "GALÉRIA PETRŽALKA", "Accent", 2.25, 12)
    glazing(h, e, 2, e.len * 0.55 - 8, 0.6, 4.8, 0.12, 2.2)
    glazing(h, e, e.len * 0.55 + 8, e.len - 2, 0.6, 4.8, 0.12, 2.2)
    for q, name in ((0.12, "Dr. Max"), (0.3, "Takko Fashion"), (0.76, "Dráčik"), (0.9, "KIK")):
        sign(h, e, e.len * q, 6.3, 1.4, name)
    # roof lights over the passage, solar panels over the hypermarket
    plant(h, west, 9.6, 8, 18, 40, 8)
    plant(h, east, 8.2, 9, 10, 0, 9)
    x, y, _ = north.p(north.len + 6, 0, 16)
    pylon(h, x, y, 14, ("TESCO", "H&M", "INTERSPORT", "Pepco", "dm"), Vector((0.96, -0.28)))


# ------------------------------------------------------------------------------ OC Danubia
def danubia(h, s):
    p = plan(s)
    z = 8.4
    h.shell("Wall", p, 0, z)
    roof(h, p, z)
    walls = outer(h, p)
    for w in walls:
        if w.len > 2:
            clad(h, w, 0, z, 4.0)
            w.rect("Blue", 0, w.len, z - 1.1, z - 0.5, 0, 0.14)  # "the harbour of good shopping": a wave-blue band
    norths = sorted((w for w in walls if looks(w, 0, 1, 0.9) and w.len > 8), key=lambda w: w.p(w.len / 2, 0, 0)[0])
    main = max(norths, key=lambda w: w.len)
    main.rect("Accent2", 0, main.len, 4.6, 5.0, 0, 2.2)
    k = round(main.len / 8)
    for i in range(k + 1):
        x, y, _ = main.p(main.len * i / k, 0, 2.0)
        h.prism("Trim", h.ngon(6, 0.14, x, y), 0, 4.6)
    names = ("dm", "NAY", "Sportisimo", "JYSK", "Kaufland", "Lidl", "Action", "CCC")  # east to west, as the wall runs
    n = len(names)
    for i, name in enumerate(names):
        q = main.len * (i + 0.5) / n
        half = main.len / n / 2
        glazing(h, main, q - half + 0.5, q + half - 0.5, 0.6, 4.2, 0.12, 2.0)
        sign(h, main, q, 5.2, 1.9, name, min(half * 2 - 1.5, 13))
    # the two entrances stand out of the front as glass towers with a sail on top
    for w in [w for w in walls if looks(w, 0, 1, 0.9) and 3 < w.len < 8]:
        a, b = Vector(w.p(-1.5, 0, 0)[:2]), Vector(w.p(w.len + 1.5, 0, 0)[:2])
        q = [a + w.n * 2.4, b + w.n * 2.4, b - w.n * 6, a - w.n * 6]
        g = tidy(Polygon([tuple(v) for v in q]))
        curtain(h, g, 0, 12.5, 4.1, "Shop", "Trim", 1.8, 0.3)
        h.lid("Flat", g, 12.5)
        h.ring("Blue", tidy_ring(g.exterior.coords, 0.05), -0.4, 0.4, 12.5, 13.5)
        f = h.wall(tuple(a + w.n * 2.4), tuple(b + w.n * 2.4))
        f.rect("Navy", 0.2, f.len - 0.2, 8.6, 11.6, 0, 0.3)
        h.text(f, f.len / 2, 9.4, 1.5, "DANUBIA", "White", 0.34, f.len - 1)
        f.rect("Dark", f.len / 2 - 2.2, f.len / 2 + 2.2, 0, 2.9, 0, 0.3)
        for j in (-1, 1):
            h.pane("Shop", f, f.len / 2 + min(j * 0.1, j * 2.0), f.len / 2 + max(j * 0.1, j * 2.0), 0.1, 2.7, 0.33)
        m = (a + b) / 2 - w.n * 1.5
        h.block("Iron", m, w.a, 0.25, 0.25, 12.5, 21)
        for sail, col in (((0.2, 4.2), "White"), ((-0.2, -2.8), "Blue")):
            tri = [(*(m + w.a * sail[0]), 13.8), (*(m + w.a * sail[1]), 13.8), (*(m + w.a * sail[0]), 20.6)]
            h.face(col, tri, (w.n.x, w.n.y, 0))
            h.face(col, tri[::-1], (-w.n.x, -w.n.y, 0))
    east = max((w for w in walls if looks(w, 1, 0)), key=lambda w: w.len)
    west = max((w for w in walls if looks(w, -1, 0)), key=lambda w: w.len)
    for q, name in ((0.13, "Kaufland"), (0.36, "BENU"), (0.6, "dm"), (0.85, "Lidl")):
        sign(h, east, east.len * q, 3.4, 3.4, name, 14 if name in ("Kaufland", "Lidl") else 9)
    h.text(east, east.len * 0.485, 5.6, 1.6, "OC DANUBIA", "Navy", 0.18, 18)
    for q, name in ((0.2, "Pizza Carla"), (0.45, "Dr. Max"), (0.72, "Action")):
        sign(h, west, west.len * q, 4.6, 1.8, name)
        glazing(h, west, west.len * q - 6, west.len * q + 6, 0.6, 4.2, 0.12, 2.0)
    souths = [w for w in walls if looks(w, 0, -1, 0.9) and w.len > 25]
    for w in souths:
        docks(h, w, 4, w.len - 3, 11)
    c, u, long, wide = axes(p)
    plant(h, p, z, 21, 30, 48, 9)
    x, y, _ = norths[-1].p(-9, 0, 9)
    pylon(h, x, y, 15, ("Kaufland", "Lidl", "NAY", "JYSK", "dm"), Vector((0.05, 1)).normalized())


DRAW = {
    "incheba": incheba, "expoarena": expoarena, "expohall": expohall, "expoentry": simple(8.5, 2, "INCHEBA"), "sportmall": simple(7.0, 1, "SPORT MALL", "Red"),
    "expohotel": simple(5.4, 1, "HOTEL EXPO"), "auparkmall": auparkmall, "tescopetrzalka": tescopetrzalka, "danubia": danubia,
}
PAINT = {
    "incheba": dict(Wall="d5d8d6", Trim="eceeeb", Glass="3a5668"), "expoarena": dict(Wall="c9ced0"), "auparkmall": dict(Wall="ddd6c8", Stone="cdbb9c", Trim="efece4", Accent="a8242f"),
    "tescopetrzalka": dict(Wall="cfd3d4", Accent="b3392f"), "danubia": dict(Wall="e3e4e0"),
}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in args[1:] or DRAW:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", name)
        s = SHAPES[str(CENTRES[name])]
        h = House(**{**COLOURS, **PAINT.get(name, {})})
        DRAW[name](h, s)
        ob = export(h, f"ba_{CENTRES[name]}", s["c"], args[0], GLOW)
        if "--render" in sys.argv:
            render(ob, f"{args[0]}/{name}.png", max(ob.dimensions.x, ob.dimensions.y) * 0.62, ob.dimensions.z * 0.5, 180 if "--north" in sys.argv else 0)


if __name__ == "__main__":
    main()
