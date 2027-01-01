"""Brentwood-area park models, drawn from the real OSM plot outlines and the features mapped inside
them (paths, pitches, playgrounds, car parks, ponds, woodland, fences, buildings) and from the
Street View pictures of the parks (reference only). Every park GLB is anchored at its plot centre.

Usage: blender --background --python tools/blender/brentwood/parks.py -- <raw folder> [plot ids...]
Then compress each raw park_<id>.glb with gltf-transform optimize --compress meshopt into public/models.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import LineString, Point, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
for _p in (HERE, BL, os.path.join(BL, "bratislava")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import kit  # noqa: E402
kit.KX, kit.KY = 69200, 110540  # Brentwood's metres per degree
from kit import BASE, House, axes, export, tidy  # noqa: E402
from lowpoly import Model  # noqa: E402
from parks_osm import OSM  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
KX, KY = 69200, 110540

COLS = {**BASE,
        "Leaf": "4f7a3a", "Leaf2": "6a8f45", "Leaf3": "829544", "LeafDk": "3a5e30", "Conifer": "2d5035", "Trunk": "5a4332",
        "Path": "ccb994", "PathDk": "ab9a78", "Tarmac": "585c5f", "BayLine": "eceade", "Pitch": "5f8e46",
        "PitchDk": "4e7b3a", "PitchLine": "f1efe4", "PlayBark": "9b7c55", "PlayRed": "ad5340", "PlayBlue": "3d6d95", "PlayYellow": "d5b13d",
        "Wood": "7d5b39", "WoodDk": "5c4329", "Water": "4b7c93", "WaterEdge": "86a1a6", "Fence": "3b4144",
        "Hedge": "3d6836", "Timber": "8d6943", "TimberDk": "60462c", "Brick": "9a5e48", "Roof": "575e64",
        "RoofDk": "3f454a", "Red": "b23b32", "Blue": "2c5d8a", "Cream": "e9e3d1", "Sign": "2f4f3a",
        "Sand": "cbb582", "Flower": "b0506a", "Barn": "6d3d2a", "BarnDk": "4b291c", "RoofBarn": "6e685c",
        "MuralA": "3f82aa", "MuralB": "d9b23d", "MuralC": "6cab52", "MuralD": "c8553d", "Board": "efe9d8"}
GLOW_ON = {**kit.GLOW, "Letters": 0.28, "Sign": 0.06, "Glass": 0.05}

# Woodland parcels whose mapped woods are separate polygons or absent: tree cover is scattered inside
# the plot (Warley Hall Wood; the wooded North Thorndon parcels around the visitor centre).
THORNDON_WOOD = {27932, 29749, 29759, 29768, 30718, 30721, 30735, 30737, 30739, 30749, 31303, 31307,
                 31324, 31336, 31355, 32819, 32841, 32857, 32858, 32872, 32874, 32891, 34732, 34746}
WOODED_PLOTS = {115472, 115487, 116654, 116656, 116632, 27800, 27822, 27827, 27846, 29698} | THORNDON_WOOD
# Building styles by OSM building id (only buildings that really stand in the park are drawn).
BUILDINGS = {
    37065703: {"style": "visitor", "sign": "THORNDON COUNTRY PARK"},
    141227286: {"style": "toilets", "sign": "WC"},
    1450782751: {"style": "cricket", "sign": "SOUTH WEALD CRICKET CLUB"},
}


# --------------------------------------------------------------------------- helpers
def parts(g):
    if g is None or g.is_empty:
        return []
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 0.4]


def flat(h, mat, g, z):
    for q in parts(g):
        if q.is_valid and q.area > 0.25:
            h.lid(mat, q, z)


def rnd(seed):
    x = (int(seed) * 2654435761 + 1013904223) & 0xFFFFFFFF

    def nxt():
        nonlocal x
        x = (x * 1664525 + 1013904223) & 0xFFFFFFFF
        return x / 0xFFFFFFFF

    return nxt


def ngon(n, r, cu, cv, phase=0.0):
    return [(cu + r * math.cos(phase + 2 * math.pi * i / n), cv + r * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


def bar(h, mat, a, b, w, d=None):
    """An oriented box from 3D point a to 3D point b, w wide and d thick."""
    d = w if d is None else d
    A, B = Vector(a), Vector(b)
    ax = B - A
    if ax.length < 1e-5:
        return
    ax.normalize()
    up = Vector((0, 0, 1)) if abs(ax.z) < 0.92 else Vector((1, 0, 0))
    s = ax.cross(up)
    s.normalize()
    t = s.cross(ax)
    t.normalize()
    vs = []
    for P in (A, B):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(tuple(P + s * (i * w / 2) + t * (j * d / 2)))
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    h.solid(mat, vs, faces)


# --------------------------------------------------------------------------- trees
def tree(h, x, y, hgt, r, mat="Leaf", conifer=False, seed=1):
    h.prism("Trunk", ngon(5, max(0.15, r * 0.085), x, y, seed * 0.7), 0, max(1.3, hgt * 0.4))
    segs = 6
    if conifer:
        ring = [(px, py, hgt * 0.16) for px, py in ngon(segs, r * 0.95, x, y, seed)]
        h.cone(mat, ring, (x, y, hgt * 0.66))
        ring = [(px, py, hgt * 0.44) for px, py in ngon(segs, r * 0.7, x, y, seed + 0.3)]
        h.cone(mat, ring, (x, y, hgt))
    else:
        a = [(px, py, hgt * 0.32) for px, py in ngon(segs, r * 0.55, x, y, seed)]
        b = [(px, py, hgt * 0.58) for px, py in ngon(segs, r, x, y, seed + 0.2)]
        h.loft(mat, a, b)
        c = [(px, py, hgt * 0.8) for px, py in ngon(segs, r * 0.62, x, y, seed + 0.4)]
        h.loft(mat, b, c)
        h.cone(mat, c, (x, y, hgt))


def scatter_trees(h, seed, area, count, spacing=0.0, hmin=6.5, hmax=12.0, rmin=2.0, rmax=3.6, conifer=0.12):
    """Trees inside a polygon, evenly spaced with a deterministic hash so builds repeat exactly."""
    if area.is_empty or area.area < 20 or count <= 0:
        return 0
    minx, miny, maxx, maxy = area.bounds
    rg = rnd(seed)
    placed = []
    tries = 0
    made = 0
    while made < count and tries < count * 30:
        tries += 1
        x = minx + (maxx - minx) * rg()
        y = miny + (maxy - miny) * rg()
        if not area.contains(Point(x, y)):
            continue
        if spacing > 0 and any((x - px) ** 2 + (y - py) ** 2 < spacing * spacing for px, py in placed):
            continue
        placed.append((x, y))
        hgt = hmin + (hmax - hmin) * rg()
        r = rmin + (rmax - rmin) * rg()
        u = rg()
        if u < conifer:
            mat = "Conifer"
            tree(h, x, y, hgt * 1.05, r * 0.62, mat, True, u * 60)
        else:
            mat = ("Leaf", "Leaf", "Leaf2", "Leaf2", "Leaf3", "LeafDk")[min(5, int(rg() * 6))]
            tree(h, x, y, hgt, r, mat, False, u * 60)
        made += 1
    return made


# --------------------------------------------------------------------------- fences / hedges
def fence(h, pts, height=1.1, mat="Fence", rail=True):
    if len(pts) < 2:
        return
    step = 2.4
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if d < 0.2:
            continue
        n = max(1, int(d / step))
        for i in range(n + 1):
            t = i / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            bar(h, mat, (x, y, 0), (x, y, height), 0.09, 0.09)
        if rail:
            bar(h, mat, (a[0], a[1], height - 0.08), (b[0], b[1], height - 0.08), 0.05, 0.05)
            bar(h, mat, (a[0], a[1], height * 0.45), (b[0], b[1], height * 0.45), 0.04, 0.04)


def hedge(h, g, height=1.5, mat="Hedge"):
    polys = parts(g)
    for q in polys:
        if q.area > 0.3:
            h.solid_block(mat, q, 0, height)
            h.lid(mat, q.buffer(-0.18), height + 0.12) if q.buffer(-0.18).area > 0.2 else None


# --------------------------------------------------------------------------- park furniture
def sign_post(h, x, y, ang, word, w=1.9, ht=1.1, z=0.95, post="WoodDk", board="Sign", letters="Letters"):
    """A timber notice board on two posts, readable from the side it faces."""
    ux, uy = -math.sin(ang), math.cos(ang)  # facing direction
    vx, vy = uy, -ux  # along the board
    for s in (-w / 2 + 0.12, w / 2 - 0.12):
        px, py = x + vx * s, y + vy * s
        bar(h, post, (px, py, 0), (px, py, z + ht + 0.1), 0.11, 0.11)
    wall = h.wall((x - vx * w / 2, y - vy * w / 2), (x + vx * w / 2, y + vy * w / 2))
    # h.wall(left,right) faces right-hand side of left->right; ensure it faces (ux,uy)
    h.pane(board, wall, 0, w, z, z + ht, 0.09)
    if (wall.n.x * ux + wall.n.y * uy) < 0:
        wall2 = h.wall((x + vx * w / 2, y + vy * w / 2), (x - vx * w / 2, y - vy * w / 2))
        h.pane(board, wall2, 0, w, z, z + ht, 0.12)
        h.text(wall2, w / 2, z + ht * 0.28, ht * 0.38, word, letters, 0.16, most=w - 0.3)
    else:
        h.text(wall, w / 2, z + ht * 0.28, ht * 0.38, word, letters, 0.14, most=w - 0.3)


def bench(h, x, y, ang, mat="Wood"):
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    for s in (-0.75, 0.75):
        px, py = x + ux * s, y + uy * s
        bar(h, "Fence", (px - vx * 0.22, py - vy * 0.22, 0), (px - vx * 0.22, py - vy * 0.22, 0.45), 0.07, 0.07)
        bar(h, "Fence", (px + vx * 0.2, py + vy * 0.2, 0), (px + vx * 0.2, py + vy * 0.2, 0.9), 0.07, 0.07)
    for k in range(3):
        o = -0.2 + k * 0.17
        bar(h, mat, (x - vx * 0.22 + ux * 0.9, y - vy * 0.22 + uy * 0.9, 0.46),
            (x - vx * 0.22 - ux * 0.9, y - vy * 0.22 - uy * 0.9, 0.46), 0.05, 0.14) if k == 0 else None
    bar(h, mat, (x + vx * 0.2 + ux * 0.9, y + vy * 0.2 + uy * 0.9, 0.5),
        (x + vx * 0.2 - ux * 0.9, y + vy * 0.2 - uy * 0.9, 0.5), 0.06, 0.42)
    bar(h, mat, (x + vx * 0.2 + ux * 0.9, y + vy * 0.2 + uy * 0.9, 0.88),
        (x + vx * 0.2 - ux * 0.9, y + vy * 0.2 - uy * 0.9, 0.88), 0.06, 0.3)


def litter_bin(h, x, y, mat="WoodDk"):
    h.prism(mat, ngon(6, 0.28, x, y), 0, 0.95)
    h.prism("Fence", ngon(6, 0.31, x, y), 0.95, 1.02)


# --------------------------------------------------------------------------- sports
def pitch(h, q, sport):
    sport = (sport or "").lower()
    if sport in ("bowls",):
        flat(h, "Pitch", q, 0.075)
        inner = q.buffer(-1.6, join_style=2)
        if inner.area > 8:
            flat(h, "Path", inner, 0.082)
            flat(h, "Pitch", inner.buffer(-0.35, join_style=2), 0.088)
        return
    flat(h, "Pitch", q, 0.075)
    c, u, long, wide = axes(q)
    v = type(u)((-u.y, u.x))

    def wline(a, b, w=0.14):
        flat(h, "PitchLine", LineString([tuple(a), tuple(b)]).buffer(w / 2, cap_style=2), 0.09)

    def pt(s, t):
        p = c + u * s + v * t
        return (p.x, p.y)

    if sport in ("basketball",):
        # tarmac apron with line markings
        flat(h, "Tarmac", q, 0.074)
        edge = q.exterior
        flat(h, "PitchLine", LineString(edge).buffer(0.08), 0.095)
        wline(pt(0, -wide / 2 - 0.4), pt(0, wide / 2 + 0.4))
        for sgn in (-1, 1):
            a = c + u * (sgn * (long / 2 - 3.2))
            box = [pt(sgn * long / 2, -1.6), pt(sgn * (long / 2 - 3.2), -1.6), pt(sgn * (long / 2 - 3.2), 1.6), pt(sgn * long / 2, 1.6)]
            flat(h, "PitchLine", LineString(box).buffer(0.06), 0.095)
        hoop = c + u * (long / 2 - 1.2)
        bar(h, "Fence", (hoop.x, hoop.y, 0), (hoop.x, hoop.y, 3.2), 0.14, 0.14)
        bar(h, "Fence", (hoop.x - u.x * 0.9, hoop.y - u.y * 0.9, 3.2), (hoop.x + u.x * 0.5, hoop.y + u.y * 0.5, 3.2), 0.1, 0.1)
        return
    if sport in ("skateboard",):
        flat(h, "Tarmac", q, 0.074)
        # concrete skate bowls and a low grind rail on the mapped pad
        for s, t, r, d in ((0.0, 0.0, min(long, wide) * 0.26, 0.35), (-long * 0.26, 0.0, 1.6, 0.25), (long * 0.27, wide * 0.1, 1.9, 0.22)):
            p = c + u * s + v * t
            ring = [(p.x + px, p.y + py, 0.076) for px, py in ngon(10, r + 0.5, 0, 0)]
            inner = [(p.x + px, p.y + py, 0.076 - d) for px, py in ngon(10, r, 0, 0)]
            h.loft("PathDk", ring, inner)
            h.lid("Path", Polygon(inner), 0.076 - d)
        bar(h, "Fence", (c.x - u.x * 3.2 + v.x * (wide * 0.32), c.y - u.y * 3.2 + v.y * (wide * 0.32), 0.45),
            (c.x + u.x * 3.2 + v.x * (wide * 0.32), c.y + u.y * 3.2 + v.y * (wide * 0.32), 0.45), 0.07, 0.07)
        return
    # football / soccer / generic grass pitch: mown stripes, boundary, halfway line, centre circle, boxes, goals
    n = max(3, int(long / 7))
    for i in range(0, n, 2):
        s0, s1 = -long / 2 + (i + 0.08) * long / n, -long / 2 + (i + 0.92) * long / n
        stripe = Polygon([pt(s0, -wide / 2), pt(s1, -wide / 2), pt(s1, wide / 2), pt(s0, wide / 2)])
        flat(h, "PitchDk" if "PitchDk" in h.names else "Pitch", stripe, 0.079)
    flat(h, "PitchLine", LineString(q.exterior).buffer(0.1), 0.093)
    wline(pt(0, -wide / 2), pt(0, wide / 2))
    flat(h, "PitchLine", Point(pt(0, 0)).buffer(min(3.5, wide * 0.22), resolution=14).difference(Point(pt(0, 0)).buffer(min(3.5, wide * 0.22) - 0.15, resolution=14)), 0.095)
    for sgn in (-1, 1):
        d = min(long * 0.16, 6.0)
        w2 = min(wide * 0.36, 6.0)
        box = [pt(sgn * long / 2, -w2), pt(sgn * (long / 2 - d), -w2), pt(sgn * (long / 2 - d), w2), pt(sgn * long / 2, w2)]
        flat(h, "PitchLine", LineString(box).buffer(0.1), 0.095)
        # goal frame
        gx, gy = pt(sgn * (long / 2), 0)
        for t in (-2.2, 2.2):
            bar(h, "White", (gx + v.x * t, gy + v.y * t, 0), (gx + v.x * t, gy + v.y * t, 2.4), 0.12, 0.12)
        bar(h, "White", (gx + v.x * 2.3, gy + v.y * 2.3, 2.4), (gx - v.x * 2.3, gy - v.y * 2.3, 2.4), 0.12, 0.12)


# --------------------------------------------------------------------------- playgrounds
def swings(h, x, y, ang, bays=2, frame="PlayBlue", seat="PlayRed"):
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    L = 1.55 * bays + 0.7
    zt = 2.35
    for s in (-L / 2, L / 2):
        px, py = x + ux * s, y + uy * s
        for f in (-0.85, 0.85):
            bar(h, frame, (px, py, zt), (px + vx * f, py + vy * f, 0), 0.09, 0.09)
        bar(h, frame, (px + vx * 0.8, py + vy * 0.8, 0.75), (px - vx * 0.8, py - vy * 0.8, 0.75), 0.05, 0.05)
    bar(h, frame, (x - ux * L / 2, y - uy * L / 2, zt), (x + ux * L / 2, y + uy * L / 2, zt), 0.1, 0.12)
    for i in range(bays):
        s = -L / 2 + 0.55 + 1.55 * i + 0.4
        px, py = x + ux * s, y + uy * s
        for f in (-0.2, 0.2):
            bar(h, "Fence", (px + ux * f, py + uy * f, zt), (px + ux * f, py + uy * f, 0.6), 0.03, 0.03)
            bar(h, "Fence", (px + vx * f, py + vy * f, zt), (px + vx * f, py + vy * f, 0.6), 0.03, 0.03)
        bar(h, seat, (px + vx * 0.27, py + vy * 0.27, 0.58), (px - vx * 0.27, py - vy * 0.27, 0.58), 0.05, 0.24)


def slide_unit(h, x, y, ang, body="PlayRed", roof="PlayBlue", chute="PlayYellow", s=1.0):
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    w = 0.7 * s
    zt = 1.55 * s
    for a in (-w, w):
        for b in (-w, w):
            bar(h, "Wood", (x + ux * a + vx * b, y + uy * a + vy * b, 0),
                (x + ux * a + vx * b, y + uy * a + vy * b, zt + 0.9 * s), 0.1, 0.1)
    bar(h, "PlayYellow", (x - ux * w + vx * w, y - uy * w + vy * w, zt), (x + ux * w + vx * w, y + uy * w + vy * w, zt), 0.1, 2 * w)
    bar(h, body, (x - ux * w, y - uy * w, zt + 0.35), (x - ux * w, y - uy * w, zt + 0.9 * s), 0.08, 2 * w)
    bar(h, body, (x + ux * w, y + uy * w, zt + 0.35), (x + ux * w, y + uy * w, zt + 0.9 * s), 0.08, 2 * w)
    # pyramid roof
    for a, b in ((-w, -w), (w, -w), (w, w), (-w, w)):
        bar(h, roof, (x + ux * a * 1.1 + vx * b * 1.1, y + uy * a * 1.1 + vy * b * 1.1, zt + 0.9 * s),
            (x, y, zt + 2.05 * s), 0.09, 0.09)
    # slide chute running out along u to the ground
    a = (x + ux * w * 0.9, y + uy * w * 0.9, zt + 0.05)
    b = (x + ux * (w + 2.6 * s), y + uy * (w + 2.6 * s), 0.22)
    bar(h, chute, a, b, 0.56, 0.08)
    for f in (-0.3, 0.3):
        bar(h, body, (a[0] + vx * f, a[1] + vy * f, a[2] + 0.12), (b[0] + vx * f, b[1] + vy * f, b[2] + 0.12), 0.06, 0.16)


def springer(h, x, y, ang, mat="PlayYellow", body="PlayRed"):
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    bar(h, "Fence", (x, y, 0), (x, y, 0.42), 0.1, 0.1)
    bar(h, mat, (x - ux * 0.36, y - uy * 0.36, 0.46), (x + ux * 0.36, y + uy * 0.36, 0.46), 0.26, 0.08)
    bar(h, body, (x + ux * 0.3, y + uy * 0.3, 0.5), (x + ux * 0.55, y + uy * 0.55, 1.02), 0.12, 0.12)
    bar(h, body, (x + ux * 0.55, y + uy * 0.55, 1.02), (x + ux * 0.82, y + uy * 0.82, 1.02), 0.22, 0.18)


def climber(h, x, y, ang, mat="PlayBlue", s=1.0):
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    for a, b in ((-1, -0.7), (1, -0.7), (1, 0.7), (-1, 0.7)):
        bar(h, mat, (x + ux * a * s + vx * b * s, y + uy * a * s + vy * b * s, 0),
            (x + ux * a * s + vx * b * s, y + uy * a * s + vy * b * s, 2.1 * s), 0.1, 0.1)
    for z in (1.0 * s, 1.6 * s):
        bar(h, mat, (x - ux * s + vx * 0.7 * s, y - uy * s + vy * 0.7 * s, z), (x + ux * s + vx * 0.7 * s, y + uy * s + vy * 0.7 * s, z), 0.08, 0.08)
        bar(h, mat, (x - ux * s - vx * 0.7 * s, y - uy * s - vy * 0.7 * s, z), (x + ux * s - vx * 0.7 * s, y + uy * s - vy * 0.7 * s, z), 0.08, 0.08)
    bar(h, "PlayYellow", (x + ux * s, y + uy * s, 2.1 * s), (x - ux * s, y - uy * s, 0.4), 0.5, 0.07)
    bar(h, "PlayRed", (x - ux * s, y - uy * s, 2.1 * s), (x + ux * s, y + uy * s, 0.4), 0.5, 0.07)


def roundabout(h, x, y, r, mat="PlayYellow", col="PlayBlue"):
    h.prism("Fence", ngon(10, 0.18, x, y), 0, 0.7)
    h.prism(col, ngon(12, r, x, y), 0.25, 0.42)
    for i in range(4):
        a = i * math.pi / 2
        bar(h, "Fence", (x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, 0.42),
            (x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, 0.95), 0.07, 0.07)


def play_area(h, q, seed=1):
    flat(h, "PlayBark", q, 0.08)
    c, u, long, wide = axes(q)
    v = type(u)((-u.y, u.x))
    rg = rnd(seed)
    ang = math.atan2(u.y, u.x)

    def pt(s, t):
        p = c + u * s + v * t
        return (p.x, p.y)

    if long >= 12:
        swings(h, *pt(-long * 0.27, 0), ang, bays=2 if long >= 16 else 1)
    if long >= 9 and wide >= 7:
        slide_unit(h, *pt(long * 0.22, 0), ang + (0 if wide <= long else math.pi / 2), s=min(1.1, wide / 9))
    if long >= 7 and wide >= 6:
        springer(h, *pt(long * 0.02, wide * 0.26), ang, mat="PlayYellow", body="PlayRed")
        springer(h, *pt(long * 0.03, -wide * 0.26), ang + 0.8, mat="PlayBlue", body="PlayYellow")
    if long >= 22 and wide >= 13:
        climber(h, *pt(-long * 0.02, wide * 0.3), ang + 0.3, s=0.9)
        if wide >= 16:
            roundabout(h, *pt(long * 0.33, -wide * 0.25), 1.3)
    # low timber edging round the safety surface
    edge = q.buffer(0.25, join_style=2).exterior
    if edge.length < 140:
        fence(h, [(x, y) for x, y in edge.coords], height=0.32, mat="Wood", rail=False)


# --------------------------------------------------------------------------- buildings
def pavilion(h, q, eave=3.2, wall="Timber", roof="Roof", glass="Glass", sign=None, ridge=None, front=None,
             windows=True, brick_bands=False):
    """A small park building on its real footprint: walls, glazing, veranda/doors, hipped roof, sign."""
    walls = h.walls(q)
    h.solid_block(wall, q, 0, eave)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Stone" if "Stone" in h.names else "Pave", w, 0, w.len, 0, 0.3, 0.05)
        if brick_bands:
            h.pane("TimberDk", w, 0, w.len, 1.0, 1.12, 0.07)
            h.pane("TimberDk", w, 0, w.len, 2.0, 2.12, 0.07)
        if windows:
            n = max(1, int((w.len - 0.8) / 2.5))
            for i in range(n):
                s = (i + 0.5) * w.len / n
                a, b = s - min(1.0, w.len / n * 0.34), s + min(1.0, w.len / n * 0.34)
                h.pane("Frame", w, a - 0.08, b + 0.08, 0.85, 2.45, 0.085)
                h.pane(glass, w, a, b, 0.95, 2.35, 0.105)
                h.pane("Frame", w, (a + b) / 2 - 0.035, (a + b) / 2 + 0.035, 0.95, 2.35, 0.12)
        # vertical timber battens
        if wall == "Timber":
            k = max(2, int(w.len / 0.8))
            for i in range(k + 1):
                s = min(w.len - 0.04, max(0.04, w.len * i / k))
                h.pane("TimberDk", w, s - 0.035, s + 0.035, 0.32, eave - 0.1, 0.07)
    try:
        h.roof(roof, q, eave + 0.35, slope=0.75, eaves=0.45, wall=wall, top=roof)
    except Exception:
        h.lid(roof, q.buffer(0.45, join_style=2), eave + 0.3)
        h.pane(roof, main, 0, main.len, eave, eave + 0.35, 0.0)
    if sign:
        s = main.len / 2
        h.pane("Sign", main, s - min(main.len * 0.38, len(sign) * 0.34 + 0.6), s + min(main.len * 0.38, len(sign) * 0.34 + 0.6), eave - 0.62, eave - 0.12, 0.14)
        h.text(main, s, eave - 0.54, 0.4, sign, "Letters", 0.17, most=main.len * 0.72)


def building(h, q, spec):
    style = spec["style"]
    if style == "visitor":
        # Thorndon Country Park visitor centre, from the Street View at the path junction (reference
        # only): a dark red-brown timber barn with a steep grey pitched roof, a gabled front with a
        # colourful mural band and gable window over glazed doors, and notice boards out front.
        eave, slope, eaves = 3.4, 1.05, 0.5
        walls = h.walls(q)
        h.solid_block("Barn", q, 0, eave)
        main = max(walls, key=lambda w: w.len)
        for w in walls:
            if w.len < 1.0:
                continue
            h.pane("Stone", w, 0, w.len, 0, 0.35, 0.06)
            k = max(2, int(w.len / 0.75))
            for i in range(k + 1):
                s = min(w.len - 0.04, max(0.04, w.len * i / k))
                h.pane("BarnDk", w, s - 0.035, s + 0.035, 0.35, eave - 0.1, 0.07)
            n = max(1, int((w.len - 0.8) / 2.6))
            for i in range(n):
                s = (i + 0.5) * w.len / n
                a, b = s - min(0.85, w.len / n * 0.32), s + min(0.85, w.len / n * 0.32)
                h.pane("Frame", w, a - 0.08, b + 0.08, 1.0, 2.5, 0.085)
                h.pane("Glass", w, a, b, 1.1, 2.4, 0.105)
                h.pane("Frame", w, (a + b) / 2 - 0.035, (a + b) / 2 + 0.035, 1.1, 2.4, 0.12)
        try:
            ridge = h.roof("RoofBarn", q, eave + 0.3, slope=slope, eaves=eaves, wall="Barn", top="RoofBarn")
            apex = eave + 0.3 - eaves * slope + ridge
        except Exception:
            h.lid("RoofBarn", q.buffer(0.5, join_style=2), eave + 0.35)
            apex = eave + 0.9
        # gabled entrance front on the long street wall: mural band, gable window, glazed doors
        sc = main.len / 2
        rise = max(1.2, apex - eave)
        gw = min(main.len * 0.46, 6.0)
        h.face("Barn", [main.p(sc - gw / 2, eave, 0.07), main.p(sc + gw / 2, eave, 0.07), main.p(sc, min(apex, eave + gw * 0.5), 0.07)], (main.n.x, main.n.y, 0))
        gz = eave + rise * 0.28
        topw = gw * 0.5 * (1 - (gz - eave) / max(0.2, rise))
        h.pane("BarnDk", main, sc - topw, sc + topw, gz - 0.08, gz + 0.08, 0.1)
        # colourful mural band across the gable
        band = 0.42
        bz = eave + 0.35
        for i, m in enumerate(("MuralA", "MuralB", "MuralC", "MuralD", "MuralA", "MuralC")):
            a = sc - gw * 0.42 + (gw * 0.84) * i / 6
            b = sc - gw * 0.42 + (gw * 0.84) * (i + 1) / 6
            h.pane(m, main, a, b, bz, bz + band, 0.11)
        h.pane("Glass", main, sc - gw * 0.14, sc + gw * 0.14, bz + band + 0.2, gz - 0.25, 0.12)
        h.pane("Frame", main, sc - gw * 0.14 - 0.06, sc - gw * 0.14, bz + band + 0.2, gz - 0.25, 0.14)
        h.pane("Frame", main, sc + gw * 0.14, sc + gw * 0.14 + 0.06, bz + band + 0.2, gz - 0.25, 0.14)
        # glazed entrance doors at ground level below the gable
        h.pane("Frame", main, sc - 1.25, sc + 1.25, 0.1, 2.55, 0.14)
        h.pane("Glass", main, sc - 1.15, sc - 0.04, 0.2, 2.45, 0.18)
        h.pane("Glass", main, sc + 0.04, sc + 1.15, 0.2, 2.45, 0.18)
        h.pane("BarnDk", main, sc - 0.04, sc + 0.04, 0.2, 2.45, 0.2)
        # sign board over the doors
        h.pane("Sign", main, sc - 1.5, sc + 1.5, 2.62, 2.98, 0.16)
        h.text(main, sc, 2.7, 0.26, spec.get("sign") or "", "Letters", 0.19, most=2.8)
        # freestanding timber notice boards with map panels in front of the centre
        for s in (-gw * 0.75, gw * 0.75):
            px_, py_, _ = main.p(sc + s, 0, 2.4)
            ang = math.atan2(main.n.y, main.n.x)
            ux, uy = math.cos(ang), math.sin(ang)
            vx, vy = -uy, ux
            for t in (-0.7, 0.7):
                bar(h, "Barn", (px_ + vx * t, py_ + vy * t, 0), (px_ + vx * t, py_ + vy * t, 2.0), 0.14, 0.14)
            w = h.wall((px_ - vx * 0.85, py_ - vy * 0.85), (px_ + vx * 0.85, py_ + vy * 0.85))
            h.pane("BarnDk", w, 0.03, 1.67, 1.0, 1.95, 0.05)
            for i, m in enumerate(("Board", "Cream", "MuralA", "Cream")):
                h.pane(m, w, 0.12 + i * 0.4, 0.47 + i * 0.4, 1.08, 1.87, 0.07)
    elif style == "toilets":
        pavilion(h, q, eave=2.7, wall="Timber", roof="Roof", glass="Glass", sign=spec.get("sign"), windows=False)
        main = max(h.walls(q), key=lambda w: w.len)
        h.pane("TimberDk", main, main.len * 0.4, main.len * 0.6, 0, 2.1, 0.07)
        h.pane("Sign", main, main.len * 0.3, main.len * 0.7, 2.15, 2.55, 0.1)
    elif style == "cricket":
        pavilion(h, q, eave=3.0, wall="Cream", roof="Roof", glass="Glass", sign=spec.get("sign"), windows=True)
        # green-painted timber veranda posts and fascia along the long side
        main = max(h.walls(q), key=lambda w: w.len)
        mn = main.n
        for f in (1.3, 1.9):
            for i in range(5):
                s = 0.3 + (main.len - 0.6) * i / 4
                px_, py_, _ = main.p(s, 0, f)
                bar(h, "Sign", (px_, py_, 0), (px_, py_, 2.5), 0.1, 0.1)
            h.pane("Sign", main, 0, main.len, 2.45, 2.62, f + 0.06 if f > 1.5 else f + 0.05)
        h.pane("Sign", main, 0, main.len, 2.45, 2.72, 1.95)
        h.lid("RoofDk", Polygon([main.p(s, 0, 1.9)[:2] for s in (0, main.len)] +
                               [main.p(s, 0, 0.05)[:2] for s in (main.len, 0)]), 2.72)
        h.pane("TimberDk", main, main.len * 0.42, main.len * 0.58, 0, 2.05, 0.09)
    else:
        pavilion(h, q, eave=2.9, wall="Timber", roof="Roof", glass="Glass", sign=spec.get("sign"))


# --------------------------------------------------------------------------- park assembly
def draw_park(pid, p):
    poly = tidy(kit.lonlat([p["g"]], p["c"]), 0.35)
    c = p["c"]
    h = House(**COLS)

    def local(pts):
        return [((x - c[0]) * KX, (y - c[1]) * KY) for x, y in pts]

    feats = OSM.get(pid, [])
    # paths first (ground level), then surfaces
    for f in feats:
        if f["k"] != "path":
            continue
        pts = local(f["p"])
        if len(pts) < 2:
            continue
        w = {"track": 2.8, "steps": 1.8, "cycleway": 2.4}.get(f.get("t") or "", 1.5)
        line = LineString(pts).buffer(w / 2, cap_style=2, join_style=2)
        flat(h, "Path" if f.get("t") != "tarmac" else "Tarmac", line.intersection(poly.buffer(1.5)), 0.065)
    for f in feats:
        k = f["k"]
        if k in ("parking", "water", "pitch", "playground", "wood"):
            try:
                q = Polygon(local(f["p"]))
                if not q.is_valid:
                    q = q.buffer(0)
            except Exception:
                continue
            qs = [x for x in parts(q.intersection(poly.buffer(1.5)))]
            if not qs:
                continue
            for q in qs:
                if k == "parking":
                    if q.area < 20:
                        continue
                    flat(h, "Tarmac", q, 0.055)
                    cc, uu, long, wide = axes(q)
                    vv = type(uu)((-uu.y, uu.x))
                    # white parking bays along both long sides
                    across = min(wide, 11.0)
                    step = 2.6
                    n = int((long - 1.2) / step)
                    if n > 0:
                        for side in (-1, 1):
                            for i in range(n + 1):
                                s = -long / 2 + 0.6 + i * step
                                a = cc + uu * s + vv * (side * (wide / 2 - 0.15))
                                b = cc + uu * s + vv * (side * (wide / 2 - min(across, 5.0)))
                                flat(h, "BayLine", LineString([(a.x, a.y), (b.x, b.y)]).buffer(0.06, cap_style=2), 0.072)
                    h.ring("Stone", list(q.exterior.coords)[:-1], 0, 0.22, 0.055, 0.16)
                elif k == "water":
                    if q.area < 15:
                        continue
                    flat(h, "Water", q, 0.045)
                    rim = q.buffer(0.5, join_style=2).difference(q.buffer(-0.4, join_style=2))
                    flat(h, "WaterEdge", rim, 0.05)
                elif k == "pitch":
                    pitch(h, q, f.get("s") or "")
                elif k == "playground":
                    play_area(h, q, seed=pid * 13 + f.get("id", 1))
                elif k == "wood":
                    dens = 150 if q.area > 8000 else 105
                    cnt = max(5, min(170, int(q.area / dens)))
                    scatter_trees(h, pid * 31 + f.get("id", 1), q, cnt, spacing=math.sqrt(q.area / cnt) * 0.5,
                                  hmin=7.0, hmax=13.0, rmin=2.4, rmax=4.2, conifer=0.15)
    # woodland parcels that carry no separate wood polygon inside the plot
    if pid in WOODED_PLOTS and not any(f["k"] == "wood" for f in feats):
        inner = poly.buffer(-2.5, join_style=2)
        if inner.area > 400:
            cnt = max(12, min(230, int(inner.area / 330)))
            scatter_trees(h, pid * 17, inner, cnt, spacing=math.sqrt(inner.area / cnt) * 0.46,
                          hmin=8.0, hmax=14.5, rmin=2.8, rmax=4.8, conifer=0.22)
    # standalone mapped trees
    for f in feats:
        if f["k"] == "tree":
            (x, y), = local(f["p"])
            if poly.contains(Point(x, y)):
                tree(h, x, y, 9.5, 3.2, "Leaf2", False, seed=pid)
    # hedges and fences
    for f in feats:
        if f["k"] != "barrier":
            continue
        pts = local(f["p"])
        t = f.get("t")
        if t == "hedge":
            line = LineString(pts).buffer(0.55, cap_style=2, join_style=2)
            for q in parts(line.intersection(poly.buffer(1.0))):
                if q.area > 1.0:
                    h.solid_block("Hedge", q, 0, 1.5)
                    cap = q.buffer(-0.2)
                    if not cap.is_empty and cap.area > 0.3:
                        h.lid("Hedge", cap, 1.62)
        elif t == "fence" and len(pts) >= 2 and LineString(pts).length < 220:
            fence(h, pts, height=1.05, mat="Fence")
    # mapped buildings that really belong to the park
    for f in feats:
        if f["k"] == "building" and f.get("id") in BUILDINGS:
            q = Polygon(local(f["p"]))
            if not q.is_valid:
                q = q.buffer(0)
            q = max(parts(q), key=lambda g: g.area)
            w = max(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1])
            if w > 60:
                continue
            building(h, q, BUILDINGS[f["id"]])
    # toilets (mapped as amenity polygon)
    for f in feats:
        if f["k"] == "amenity" and f.get("t") == "toilets":
            q = Polygon(local(f["p"]))
            if not q.is_valid:
                q = q.buffer(0)
            q = max(parts(q), key=lambda g: g.area)
            if q.area < 400:
                building(h, q, {"style": "toilets", "sign": "WC"})
    # Gruffalo Trail trailhead marker (the mapped trail area)
    for f in feats:
        if f["k"] == "attraction" and "gruffalo" in (f.get("n") or "").lower():
            q = Polygon(local(f["p"]))
            if not q.is_valid:
                q = q.buffer(0)
            cc = q.representative_point()
            # timber archway over the trail entrance plus carved trail sign
            for s in (-1.1, 1.1):
                bar(h, "WoodDk", (cc.x + 0.6 * s, cc.y, 0), (cc.x + 0.6 * s, cc.y, 2.6), 0.18, 0.18)
            bar(h, "Wood", (cc.x - 0.95, cc.y, 2.55), (cc.x + 0.95, cc.y, 2.55), 0.2, 0.22)
            wall = h.wall((cc.x - 0.95, cc.y + 0.12), (cc.x + 0.95, cc.y + 0.12))
            h.pane("Wood", wall, 0.02, 1.88, 2.18, 2.52, 0.0)
            h.text(wall, 0.95, 2.24, 0.2, "GRUFFALO TRAIL", "Letters", 0.03, most=1.78)
            # carved wooden character posts along the mapped trail edge
            ring = list(q.exterior.coords)
            k = 0
            for i in range(0, len(ring), max(1, len(ring) // 5)):
                px, py = ring[i]
                bar(h, "Wood", (px, py, 0), (px, py, 1.15), 0.3, 0.3)
                h.cone("WoodDk", [(px + 0.22 * math.cos(a), py + 0.22 * math.sin(a), 1.15) for a in (0, 1.57, 3.14, 4.71)], (px, py, 1.55))
                k += 1
    # entrance/site notice boards where the park has a named entrance: at the end of the longest path
    if pid in (31321, 60373, 27931):
        pts = [line for line in (local(f["p"]) for f in feats if f["k"] == "path") if len(line) >= 2 and poly.contains(Point(line[0]))]
        if pts:
            line = max(pts, key=lambda l: LineString(l).length)
            a, b = line[0], line[-1]
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            name = {31321: "THORNDON COUNTRY PARK", 60373: "KING GEORGE'S PLAYING FIELDS", 27931: "WARLEY PLAYING FIELDS"}[pid]
            sign_post(h, a[0], a[1], ang, name, w=2.4, ht=1.15, z=0.95)
    return h, poly


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(REPO, "public", "models")
    only = {int(a) for a in args[1:] if a.isdigit()}
    os.makedirs(out, exist_ok=True)

    plots = {}
    for f in os.listdir(os.path.join(REPO, "public", "data", "tiles")):
        if not f.endswith(".json") or f == "index.json":
            continue
        d = json.load(open(os.path.join(REPO, "public", "data", "tiles", f), encoding="utf8"))
        for p in d.get("plots", []):
            if p.get("k") == "park" and (p.get("id") in OSM or p.get("id") in WOODED_PLOTS):
                plots[p["id"]] = p
    built = 0
    for pid in sorted(plots):
        p = plots[pid]
        if only and pid not in only:
            continue
        if not (OSM.get(pid) or pid in WOODED_PLOTS):
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            h, poly = draw_park(pid, p)
            if len(h.bm.faces) == 0:
                print("SKIP empty", pid)
                continue
            export(h, f"park_{pid}", p["c"], out, GLOW_ON)
            print("OK park", pid, p.get("n"))
            built += 1
        except Exception as e:
            import traceback
            traceback.print_exc()
            print("FAIL park", pid, e)
    print("built", built)


if __name__ == "__main__":
    main()
