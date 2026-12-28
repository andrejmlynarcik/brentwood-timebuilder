"""The buildings round the lake Veľký Draždiak: both hospitals, Draždiak Haus, the sports halls, the
Pan-European University, the flats on Antolská and the restaurants and snack bars on the shore.
Outlines and storeys are from the map data, looks from photos; LAKE.md says what is a guess.
Usage: python lake.py <out folder> [names…] [--render] [--turn=<degrees>]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from centres import glazing, looks, outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export, render, tidy  # noqa: E402
from landmarks import SHAPES, curtain, spots  # noqa: E402
from landmarks_list import LAKE  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402

COLOURS = dict(
    Wall="e9e4d6", Trim="f3f1ea", Band="b9a888", Tiles="a9814f", Tiles2="8f6a3e", Dark="33363a", Plinth="8d8a84", Flat="b3afa5", Vent="9aa1a4",
    Panel="2d4566", Glass="4d6976", Shop="6f97a6", Seam="c2c7c8", Orange="d9713a", Red="a8322b", Sign="3fb0c9", Timber="8a5a34", Post="b5793f",
    Navy="1f3f74", Accent="3c8f4a", Brown="9c6b52", Yellow="e2ae3e", Parasol="e8dcc0",
)
GLOW = {"Glass": 0.05, "Shop": 0.3, "Sign": 0.35, "White": 0.05}


def part(s, i):
    return plan(s, s["parts"][i]["g"])


def ribbon(h, w, z0, floors, storey, sill=1.0, high=1.6, step=2.6, edge=0.6, glass="Glass", frame="Frame"):
    """A row of windows running the length of a wall on every floor."""
    if w.len < 2 * edge + 1.2:
        return
    n = max(1, round((w.len - 2 * edge) / step))
    bay = (w.len - 2 * edge) / n
    for f in range(floors):
        z = z0 + f * storey + sill
        h.pane(frame, w, edge, w.len - edge, z - 0.08, z + high + 0.08, 0.05)
        for i in range(n):
            h.pane(glass, w, edge + i * bay + 0.07, edge + (i + 1) * bay - 0.07, z, z + high, 0.07)


def holes(h, w, z0, floors, storey, step=3.2, wide=1.5, high=1.5, sill=0.95, edge=1.0, skip=()):
    """Single windows, `step` apart."""
    for f in range(floors):
        for s in spots(w.len, step, edge):
            if any(a < s < b for a, b in skip):
                continue
            z = z0 + f * storey + sill
            h.pane("Frame", w, s - wide / 2 - 0.08, s + wide / 2 + 0.08, z - 0.08, z + high + 0.08, 0.05)
            h.pane("Glass", w, s - wide / 2, s + wide / 2, z, z + high, 0.07)


def strip(h, poly, z0, z1, mat, d=0.12, least=0.3):
    for w in outer(h, poly):
        if w.len > least:
            h.pane(mat, w, -d if w.len > 1 else 0, w.len + (d if w.len > 1 else 0), z0, z1, d)


def longest(h, poly, x, y, least=0.7):
    return max((w for w in outer(h, poly) if looks(w, x, y, least)), key=lambda w: w.len)


def across(h, poly, n, wide):
    """A wall `wide` long touching the outline where it reaches furthest toward n: for signs and
    boxes on a front that is broken or curved."""
    long = max(outer(h, poly), key=lambda w: w.len)
    n = max((long.n, -long.n, long.a, -long.a), key=lambda m: m.dot(n))
    u = Vector((-n.y, n.x))
    pts = [Vector(p) for p in poly.exterior.coords]
    far = max(p.dot(n) for p in pts)
    mid = sum(sorted(p.dot(u) for p in pts if p.dot(n) > far - 0.8)[i] for i in (0, -1)) / 2
    c = n * far + u * mid
    return h.wall(tuple(c - u * wide / 2), tuple(c + u * wide / 2))


def steps(h, w, a, b, high=0.9, deep=3.0):
    for i in range(4):
        w.rect("Plinth", a, b, 0, high * (4 - i) / 4, 0, deep * (i + 1) / 4)


# ------------------------------------------------------------------------------ the hospital on Antolská
def tiled(h, w, z0, z1, seed=0):
    """Brown ceramic cladding: darker tiles scattered over a blind wall."""
    k = seed * 7
    for j in range(max(1, int((z1 - z0) / 1.2))):
        for i in range(max(1, int(w.len / 1.6))):
            k = (k * 73 + 41) % 997
            if k % 5 == 0 and (i + 1) * 1.6 <= w.len:
                h.pane("Tiles2", w, i * 1.6 + 0.05, i * 1.6 + 1.5, z0 + j * 1.2 + 0.05, z0 + j * 1.2 + 1.15, 0.03)


def ward(h, p, z0, floors, storey=3.35, sun=(), top=1.0, step=2.8, clad="Tiles", band="Band"):
    """A wing of the hospital: rows of windows between pale bands, ends of brown ceramic tiles."""
    z = z0 + floors * storey
    h.shell(band, p, z0, z)
    for k, w in enumerate(outer(h, p)):
        if w.len < 14 or (w.len < 24 and abs(w.n.y) > 0.7 and not sun):
            h.pane(clad, w, 0, w.len, z0, z, 0.02)
            if w.len > 3 and clad == "Tiles":
                tiled(h, w, z0, z, k + 1)
            if w.len > 10:  # the landing windows of a stairway, one above the other
                for f in range(floors):
                    h.pane("Glass", w, w.len / 2 - 0.6, w.len / 2 + 0.6, z0 + f * storey + 0.6, z0 + f * storey + 2.8, 0.06)
            continue
        ribbon(h, w, z0, floors, storey, 1.0, 1.65, step)
        for s in (0, w.len):
            a, b = (s, s + 1.0) if s == 0 else (s - 1.0, s)
            w.rect(clad, a, b, z0, z, 0, 0.18)
        if any(looks(w, *d) for d in sun):  # balconies in front of the wards
            for f in range(1, floors):
                w.rect("Trim", 1.2, w.len - 1.2, z0 + f * storey - 0.15, z0 + f * storey + 0.95, 1.1, 1.25)
                w.rect("Trim", 1.2, w.len - 1.2, z0 + f * storey - 0.2, z0 + f * storey, 0, 1.25)
    strip(h, p, z - 0.5, z + 0.1, clad, 0.16)
    roof(h, p, z, top)
    return z


def hospital(floors, storey=3.35, sun=(), lift=0, **more):
    def draw(h, s):
        p = plan(s)
        z = ward(h, p, 0, floors, storey, sun, **more)
        c, u, long, wide = axes(p)
        if lift:
            h.block("Tiles", c, u, long * 0.32, wide * 0.4, z, z + lift)
            h.block("Flat", c, u, long * 0.33, wide * 0.43, z + lift, z + lift + 0.3)
        plant(h, p, z, floors + 3, 8)

    return draw


def hospitalmid(h, s):
    """The entrance block, whose top floors hang out over the door with the hospital's name, and the
    tower for the lifts behind it."""
    low = plan(s)
    h.shell("Band", low, 0, 4.4)
    for w in outer(h, low):
        ribbon(h, w, 0, 1, 4.2, 1.2, 2.2)
    roof(h, low, 4.4, 0.6)
    front, tower = part(s, 0), part(s, 4)
    z = ward(h, front, 0, 4, 3.6)
    w = across(h, front, Vector((0, -1)), 24)
    a, b, d = 0, w.len, 1.0
    # the tiled box leans out over the entrance
    w.slab("Tiles", [(a, 10.4), (b, 10.4), (b, z + 2.4), (a, z + 2.4)], 0, d + 0.6)
    tiled(h, h.wall(w.p(a, 0, d + 0.62)[:2], w.p(b, 0, d + 0.62)[:2]), 10.6, z + 2.0, 5)
    h.text(w, w.len / 2, 13.4, 1.9, "NEMOCNICA", "Sign", d + 0.72, w.len - 6)
    h.text(w, w.len / 2, 11.9, 0.8, "SV. CYRILA A METODA", "Sign", d + 0.72, w.len - 8)
    portal_z = 3.6
    w.rect("Dark", 3, w.len - 3, 0.2, portal_z, 0, 0.2)
    glazing(h, w, 3.4, w.len - 3.4, 0.2, portal_z - 0.2, 0.24, 1.6, 9)
    t = ward(h, tower, 0, 9, 3.35)
    c, u, long, wide = axes(tower)
    h.block("Tiles", c, u, long * 0.7, wide * 0.6, t, t + 3.4)
    h.block("Iron", c, u, 0.25, 0.25, t + 3.4, t + 11)
    plant(h, front, z, 4, 6)


def hospitalfront(h, s):
    """The low front along the street: a long passage and the raised pavilion with its two drums."""
    p = plan(s)
    h.shell("Band", p, 0, 4.6)
    for w in outer(h, p):
        if w.len > 5:
            ribbon(h, w, 0, 1, 4.4, 1.1, 2.2, 2.4)
    strip(h, p, 3.7, 4.6, "Trim", 0.2)
    roof(h, p, 4.6, 0.5)
    pavilion = part(s, 0)
    c, u, long, wide = axes(pavilion)
    if u.x < 0:
        u = -u
    h.solid_block("Yellow", pavilion, 4.6, 6.2)
    h.solid_block("Brown", tidy(pavilion.buffer(0.5)), 6.2, 7.0)
    h.block("Tiles", c, u, long * 0.42, wide * 0.5, 7.0, 10.2)
    for k in (-1, 1):
        q = c + u * (k * long * 0.36)
        h.prism("Yellow", h.ngon(20, wide * 0.27, q.x, q.y), 7.0, 9.6)
        for i in range(5):  # flagpoles round each drum
            t = math.radians(180 + 36 * i)
            h.block("Iron", (q.x + wide * 0.3 * math.cos(t), q.y + wide * 0.3 * math.sin(t)), u, 0.12, 0.12, 7.0, 14.5)
    front = longest(h, pavilion, 0, -1)
    h.pane("Dark", front, 1, front.len - 1, 0, 4.2, 0.1)
    for q in spots(front.len, 5.5):
        front.rect("Trim", q - 0.35, q + 0.35, 0, 4.6, 0, 0.7)


def hospitalcore(h, s):
    """Operating theatres and wards between the towers, in steps of one to three floors."""
    low = plan(s)
    h.shell("Band", low, 0, 4.2)
    for w in outer(h, low):
        ribbon(h, w, 0, 1, 4.0, 1.1, 1.9)
    roof(h, low, 4.2, 0.6)
    for i, f in ((6, 3), (8, 3), (9, 3), (11, 2), (7, 2)):
        ward(h, part(s, i), 0, f, 3.6 + (0.02 if i in (8, 9) else 0))
    plant(h, part(s, 6), 10.8, 9, 16)


def hospitalnorth(h, s):
    """The pavilion by the little lake, striped in red."""
    p = part(s, 2)
    q = part(s, 0)
    h.shell("Band", plan(s), 0, 4.0)
    h.lid("Flat", plan(s), 4.0)
    for poly, f in ((p, 3), (q, 2)):
        z = f * 3.5
        h.shell("Band", poly, 0, z)
        for w in outer(h, poly):
            for k in range(f):
                h.pane("Red", w, 0, w.len, k * 3.5 + 0.1, k * 3.5 + 1.0, 0.04)
            ribbon(h, w, 0, f, 3.5, 1.15, 1.75, 2.4)
        roof(h, poly, z, 0.8)
        plant(h, poly, z, f, 5)


def hospitalround(h, s):
    whole = plan(s)
    h.shell("Band", whole, 0, 4.0)
    for w in outer(h, whole):
        if w.len > 4:
            ribbon(h, w, 0, 1, 3.8, 1.1, 1.9)
    roof(h, whole, 4.0, 0.5)
    for i, f in ((4, 4), (3, 4), (0, 3), (6, 3)):
        ward(h, part(s, i), 0, f, 3.4 + (0.02 if i == 3 else 0))


def hospitalgas(h, s):
    p = plan(s)
    h.shell("Wall", p, 0, 4.0)
    for w in outer(h, p):
        if w.len > 8:
            holes(h, w, 0, 1, 4, 4.0, 1.6, 0.9, 2.2)
    roof(h, p, 4.0, 0.5)


def hospitalpark(h, s):
    """The car park deck beside the entrance."""
    p = plan(s)
    h.lid("Flat", p, 5.6)
    inner = tidy(p.buffer(-1.2, join_style="mitre"))
    h.shell("Dark", inner, 0, 5.4)
    for z in (0.0, 2.7, 5.4):
        strip(h, p, z, z + (0.5 if z == 0 else 1.1), "Plinth" if z == 0 else "Trim", 0.05)
        h.shell("Vent", tidy(p.buffer(-0.12, join_style="mitre")), z, z + (0.5 if z == 0 else 1.1))
    for w in outer(h, p):
        for q in spots(w.len, 6.5):
            w.rect("Trim", q - 0.25, q + 0.25, 0, 5.6, -0.5, 0.02)
    h.lid("Flat", p, 2.7)


# ------------------------------------------------------------------------------ Medissimo
def orange(h, poly, floors, storey=3.7):
    z = floors * storey + 0.6
    h.shell("Orange", poly, 0, z)
    for w in outer(h, poly):
        h.pane("Plinth", w, 0, w.len, 0, 0.6, 0.05)
        for f in range(floors):
            h.pane("Trim", w, 0, w.len, 0.6 + f * storey + 2.95, 0.6 + f * storey + 3.4, 0.05)
        if w.len > 4:
            ribbon(h, w, 0.6, floors, storey, 0.9, 2.0, 2.2, 0.9, "Teal", "Dark")
    roof(h, poly, z, 0.7)
    return z


def medissimo(h, s):
    for i, f in ((2, 2), (8, 2), (1, 1), (0, 1), (4, 1)):
        z = orange(h, part(s, i), f)
        if s["parts"][i]["floors"] == 2:
            plant(h, part(s, i), z, i, 7)
    slab, drum = part(s, 5), part(s, 3)
    # the pink wall beside the drum, with its round window
    h.solid_block("Pink", slab, 0, 16.4)
    c, u, long, wide = axes(slab)
    for w in outer(h, slab):
        if w.len > 10 and w.n.x < 0:
            for z, r in ((11.6, 2.7), (4.9, 2.2)):
                h.shape("Trim", w, h.ngon(24, r + 0.25, w.len / 2, z), 0.05)
                h.shape("Teal", w, h.ngon(24, r, w.len / 2, z), 0.08)
                h.pane("Dark", w, w.len / 2 - r, w.len / 2 + r, z - 0.15, z + 0.15, 0.1)
    m = drum.centroid
    r = math.sqrt(drum.area / math.pi)
    ring = Polygon(h.ngon(36, r, m.x, m.y))
    H = 15.2
    h.shell("Teal", ring, 0, H)
    for f in range(5):
        z = f * H / 4
        h.prism("Vent", h.ngon(36, r + 0.22, m.x, m.y), max(0, z - 0.75), z + 0.35)
    for w in outer(h, ring):
        h.pane("Dark", w, 0, 0.09, 0, H, 0.04)
    h.lid("Flat", ring, H + 0.36)
    # the disc over the roof terrace, on slanting legs, with masts round its rim
    R = r * 0.72
    h.prism("Shop", h.ngon(18, r * 0.36, m.x, m.y), H, H + 3.4)
    h.prism("Trim", h.ngon(36, R, m.x, m.y), H + 3.5, H + 4.2)
    for i in range(12):
        t = math.tau * i / 12
        p = Vector((m.x + R * 0.8 * math.cos(t), m.y + R * 0.8 * math.sin(t)))
        h.block("Vent", p, Vector((1, 0)), 0.22, 0.22, H + 0.3, H + 3.6)
        if i % 2:
            q = Vector((m.x + R * 0.95 * math.cos(t), m.y + R * 0.95 * math.sin(t)))
            h.block("Trim", q, Vector((1, 0)), 0.16, 0.16, H + 4.2, H + 7.2)
    # names on the side of the courtyard, and the canopy over the way in
    a = Vector((-0.86, -0.5)).normalized()
    side = Vector((-a.y, a.x))
    p, q = Vector((m.x, m.y)) + a * (r + 0.32) - side * 6, Vector((m.x, m.y)) + a * (r + 0.32) + side * 6
    w = h.wall(tuple(q), tuple(p)) if h.wall(tuple(p), tuple(q)).n.dot(a) < 0 else h.wall(tuple(p), tuple(q))
    w.rect("Vent", 0, w.len, 10.6, 12.0, -1.6, 0)
    h.text(w, w.len / 2, 10.9, 0.85, "NEMOCNICA MEDISSIMO", "White", 0.05, 11)
    w.rect("Vent", 0.5, w.len - 0.5, 4.2, 4.6, 0, 5)
    for k in (1.2, w.len - 1.2):
        w.rect("Vent", k - 0.15, k + 0.15, 0, 4.2, 4.2, 4.5)


def procare(h, s):
    storey, H = 3.7, 18.9
    bow, back = part(s, 0), part(s, 1)
    h.shell("Trim", back, 0, H)
    for w in outer(h, back):
        for f in range(5):
            h.pane("Orange", w, 0, w.len, f * storey + 2.75, f * storey + 3.75, 0.03)
        if w.len > 4:
            ribbon(h, w, 0.2, 5, storey, 0.75, 1.75, 2.6, 1.0, "Teal", "Dark")
    roof(h, back, H, 0.7)
    curtain(h, bow, 0, H - 0.4, storey, "Teal", "Vent", 2.0, 1.4)
    roof(h, bow, H - 0.4, 0.8)
    c, u, long, wide = axes(back)
    h.block("Orange", c + u * long * 0.12, u, 7.5, 5, H, H + 4.0)
    h.block("Vent", c - u * long * 0.22, u, 5, 3, H, H + 2.2)
    w = across(h, bow, Vector((0, -1)), 9)
    w.rect("Vent", 0, w.len, H - 0.5, H + 1.7, -0.6, 0.15)
    h.text(w, w.len / 2, H, 1.3, "ProCare", "White", 0.2, 8)


# ------------------------------------------------------------------------------ Draždiak Haus
def gablet(h, w, s, wide, z0, z1, out=0.7, back=6.0, slope=0.85, mat="Orange", balcony=True, floors=3):
    """A bay with a timbered gable that breaks through the eaves, its roof running back into the main one."""
    a, b = s - wide / 2, s + wide / 2
    top = z1 + wide / 2 * slope
    w.rect("Wall", a, b, 0, z0, 0, out)
    w.poly(mat, [(a, z0), (b, z0), (b, z1), (s, top), (a, z1)], -0.5, out)
    e, lift = 0.7, 0.12
    n = (0, 0, 1)
    for x, k in ((a - e, -1), (b + e, 1)):
        low = z1 - e * slope + lift
        h.face("Tile", [w.p(x, low, out + 0.9), w.p(s, top + lift, out + 0.9), w.p(s, top + lift, -back), w.p(x, low, -back)], n)
        h.face("Timber", [w.p(x, low, out + 0.9), w.p(s, top + lift, out + 0.9), w.p(s, top + lift - 0.4, out + 0.9), w.p(x, low - 0.4, out + 0.9)], (w.n.x, w.n.y, 0))
    for k in (-1, 1):
        w.poly("Timber", [(s + k * 0.09 - 0.09, z1), (s + k * 0.09 + 0.09, z1), (s + 0.09, top - 0.5), (s - 0.09, top - 0.5)], out, out + 0.08)
    w.rect("Timber", a, b, z1 - 0.1, z1 + 0.1, out, out + 0.08)
    storey = z0 / (floors - 1)
    for f in range(floors):
        z = f * storey
        for k in (-1, 1):
            q = s + k * wide * 0.21
            h.pane("Frame", w, q - 0.72, q + 0.72, z + 0.25, z + 2.35, out + 0.03)
            h.pane("Glass", w, q - 0.62, q + 0.62, z + 0.35, z + 2.25, out + 0.05)
        if balcony and f:
            w.rect("Timber", a + 0.4, b - 0.4, z - 0.12, z + 0.05, out, out + 1.3)
            w.rect("Timber", a + 0.4, b - 0.4, z + 0.85, z + 1.0, out + 1.2, out + 1.3)
            for q in spots(wide - 0.8, 0.55, 0):
                w.rect("Timber", a + 0.4 + q - 0.05, a + 0.4 + q + 0.05, z, z + 0.9, out + 1.22, out + 1.28)


def drazdiakhaus(h, s):
    main, eaves = part(s, 2), 9.0
    storey = 3.0
    h.shell("Wall", main, 0, eaves)
    smooth = tidy(main.simplify(1.6), 0.6)
    h.roof("Tile", smooth, eaves, 0.85, 0.7, most=7.5, top="Tile")
    for w in outer(h, main):
        h.pane("Orange", w, 0, w.len, 6.1, eaves, 0.03)
        holes(h, w, 0, 3, storey, 3.4, 1.1, 1.5, 0.8)
        h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.05)
    for w in outer(h, smooth):
        if w.len > 9:
            n = max(1, int(w.len / 10))
            for i in range(n):
                gablet(h, w, w.len * (i + 0.5) / n, 5.6, 6.0, 8.8)
    # the timber porch for cars, on the side of the street
    front = longest(h, smooth, 0, -1, 0.5)
    for k in (-2.6, 2.6):
        front.rect("Trim", front.len / 2 + k - 0.3, front.len / 2 + k + 0.3, 0, 3.4, 5.6, 6.2)
    e = front.len / 2
    n = (front.n.x, front.n.y, 0)
    for k in (-1, 1):
        h.face("Tile", [front.p(e + k * 4, 3.3, 0), front.p(e, 6.2, 0), front.p(e, 6.2, 7), front.p(e + k * 4, 3.3, 7)], (0, 0, 1))
    h.face("Post", [front.p(e - 3.7, 3.35, 6.6), front.p(e + 3.7, 3.35, 6.6), front.p(e, 6.05, 6.6)], n)
    # a little lantern tower on the ridge
    c = main.centroid
    p = main.representative_point() if not main.contains(c) else c
    u = axes(main)[1]
    h.block("Wall", (p.x, p.y), u, 3.4, 3.4, eaves + 3, eaves + 8.4)
    h.block("Glass", (p.x, p.y), u, 3.5, 3.5, eaves + 6.9, eaves + 7.9)
    h.roof("Tile", Polygon([(p.x + 2.2 * (a * u.x - b * u.y), p.y + 2.2 * (a * u.y + b * u.x)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), eaves + 8.4, 0.6, 0.3)
    for i, z in ((0, 3.6), (1, 3.7), (3, 4.2)):
        q = part(s, i)
        h.shell("Wall", q, 0, z)
        for w in outer(h, q):
            if w.len > 2.5:
                ribbon(h, w, 0, 1, z, 0.5, 2.4, 1.8, 0.4, "Shop", "Timber")
        if i == 3:
            h.roof("Slate", q, z, 0.35, 0.5, most=3.0, top="Slate")
        else:
            h.roof("Tile", q, z, 0.5, 0.4)


def hauswing(h, s):
    """The hall and baths of the former hotel: a red L with dormers, a grey roof with a rounded end."""
    p = plan(s)
    half = Polygon([(-60, -60), (0, -60), (0, 60), (-60, 60)])
    red, grey = tidy(p.intersection(half)), tidy(p.difference(half))
    z = 3.9
    h.shell("Wall", p, 0, z)
    for w in outer(h, p):
        if w.len > 3:
            holes(h, w, 0, 1, z, 3.0, 1.6, 1.9, 0.7)
        elif w.len > 1:
            h.pane("Shop", w, 0.1, w.len - 0.1, 0.4, 3.3, 0.05)
        h.pane("Plinth", w, 0, w.len, 0, 0.4, 0.04)
    h.roof("Tile", red, z, 0.75, 0.5, most=7)
    h.roof("Slate", grey, z, 0.5, 0.5, most=5.5, top="Slate")
    for w in outer(h, red):
        if w.len > 12:
            for q in spots(w.len, 6.5, 3):
                h.dormer(w, q, z + 0.75, 1.5, 1.1, 1.0, 1.6)


# ------------------------------------------------------------------------------ sport and the beach
def sporthall(h, s):
    office, hall, porch = part(s, 1), part(s, 2), part(s, 0)
    c, u, long, wide = axes(hall)
    if u.x < 0:
        u = -u
    v = Vector((-u.y, u.x))
    length, half = 51.0, 24.0
    eave, ridge, knee = 3.6, 10.6, 20.0
    # the roof comes down almost to the ground on both sides
    prof = [(-half, 0), (-half, eave), (-knee, 5.4), (0, ridge), (knee, 5.4), (half, eave), (half, 0)]
    A, B = c - u * (length / 2), c + u * (length / 2)
    for (a, za), (b, zb) in zip(prof, prof[1:]):
        up = (*(v * (a + b)), 40)
        h.face("Wall" if a == b else "Seam", [(*(A + v * a), za), (*(B + v * a), za), (*(B + v * b), zb), (*(A + v * b), zb)], up)
    for i in range(1, 16):
        q = A + u * (length * i / 16)
        for (a, za), (b, zb) in zip(prof[1:], prof[2:-1]):
            h.face("Trim", [(*(q - u * 0.08 + v * a), za + 0.05), (*(q + u * 0.08 + v * a), za + 0.05), (*(q + u * 0.08 + v * b), zb + 0.05), (*(q - u * 0.08 + v * b), zb + 0.05)], (0, 0, 1))
    for q, n in ((A, -u), (B, u)):
        h.face("Wall", [(*(q + v * a), z) for a, z in prof], (*n, 0))
    end = h.wall(tuple(B - v * 15), tuple(B + v * 15))
    if end.n.dot(u) < 0:
        end = h.wall(tuple(B + v * 15), tuple(B - v * 15))
    glazing(h, end, 0, 30, 2.4, 5.6, 0.08, 2.5, 1.6)
    z = 10.0
    h.shell("Wall", office, 0, z)
    for w in outer(h, office):
        if w.len < 20:
            h.pane("Brown", w, 0, w.len, 0, z, 0.03)
        else:
            h.pane("Yellow", w, 0, w.len, 0, 2.6, 0.03)
            holes(h, w, 0, 1, 3, 3.0, 1.5, 0.8, 1.4)
            holes(h, w, 3, 2, 3.2, 3.0, 1.6, 1.4, 0.9)
    roof(h, office, z, 0.6)
    front = longest(h, office, -1, 0)
    front.rect("Trim", 2, front.len - 2, z - 0.2, z + 1.5, 0, 0.3)
    h.text(front, front.len / 2, z + 0.2, 0.95, "ŠPORTOVÁ HALA DRAŽDIAK", "Navy", 0.34, front.len - 6)
    h.solid_block("Dark", porch, 0, 3.0, "Trim")
    for w in outer(h, porch):
        if w.len > 3:
            glazing(h, w, 0.3, w.len - 0.3, 0.4, 2.7, 0.06, 1.8, 9)


def airdome(h, s):
    """The white hall held up by air, over the courts beside the sports hall."""
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    m, n, high = 20, 14, 9.5

    def at(i, j):
        a, b = -1 + 2 * i / m, -1 + 2 * j / n
        # points crowd to the rim, where the skin turns down
        a, b = math.sin(a * math.pi / 2), math.sin(b * math.pi / 2)
        z = high * max(0, 1 - abs(a) ** 5) ** 0.5 * max(0, 1 - abs(b) ** 2.6) ** 0.6
        q = c + u * (a * long / 2) + v * (b * wide / 2)
        return (q.x, q.y, z)

    for i in range(m):
        for j in range(n):
            pts = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            pts = [q for k, q in enumerate(pts) if math.dist(q, pts[k - 1]) > 0.02]
            if len(pts) > 2:
                h.face("White" if i % 4 else "Seam", pts, (0, 0, 1))
    h.ring("Plinth", [tuple(q) for q in (c - u * long / 2 - v * wide / 2, c + u * long / 2 - v * wide / 2, c + u * long / 2 + v * wide / 2, c - u * long / 2 + v * wide / 2)], -0.3, 0.3, 0, 0.5)
    w = min(outer(h, p), key=lambda w: w.n.x)
    w.rect("Vent", w.len / 2 - 2, w.len / 2 + 2, 0, 3, -2.5, 1.5)
    h.pane("Dark", w, w.len / 2 - 1, w.len / 2 + 1, 0.05, 2.4, 1.53)


def tiled_house(z=3.6, slope=0.6, name=None, most=None, flat=False):
    """A white single-storey building of the beach centre under red tiles."""

    def draw(h, s):
        p = plan(s)
        h.shell("Wall", p, 0, z)
        for w in h.walls(p):
            h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.04)
            if w.len > 3:
                holes(h, w, 0, 1, z, 3.2, 1.7, 1.6, 0.9)
        if flat:
            roof(h, p, z, 0.4)
        else:
            h.roof("Tile", p, z, slope, 0.6, most=most)
        if name:
            w = longest(h, p, 1, 0, 0.5)
            w.rect("Timber", w.len / 2 - 4, w.len / 2 + 4, z - 0.75, z - 0.05, 0, 0.15)
            h.text(w, w.len / 2, z - 0.6, 0.42, name, "White", 0.18, 7.4)

    return draw


def shelter(z=3.0, slope=0.55, name=None, fence=True):
    """An open timber roof on posts, with tables and a low fence, like the terrace of the Oáza."""

    def draw(h, s):
        p = plan(s)
        c, u, long, wide = axes(p)
        v = Vector((-u.y, u.x))
        box_ = [c - u * long / 2 - v * wide / 2, c + u * long / 2 - v * wide / 2, c + u * long / 2 + v * wide / 2, c - u * long / 2 + v * wide / 2]
        rect = tidy(Polygon([tuple(q) for q in box_]))
        h.lid("Pave", rect, 0.12)
        top = z + (wide / 2) * slope
        for k in (-1, 1):
            low, e = z - 0.6 * slope, long / 2 + 0.7
            q = [c - u * e + v * (k * (wide / 2 + 0.6)), c + u * e + v * (k * (wide / 2 + 0.6)), c + u * e, c - u * e]
            pts = [(*q[0], low), (*q[1], low), (*q[2], top), (*q[3], top)]
            h.face("Tile", [(x, y, a + 0.14) for x, y, a in pts], (0, 0, 1))
            h.face("Post", pts, (0, 0, -1))
        for w in outer(h, rect):
            for q in [0.15, *[w.len * i / max(1, round(w.len / 4)) for i in range(1, max(1, round(w.len / 4)))]]:
                w.rect("Post", q - 0.12, q + 0.12, 0, z, -0.25, 0)
            if w.len > long - 1:
                w.rect("Post", 0, w.len, z - 0.3, z, -0.22, 0)
            else:  # the open gable with its king post
                w.rect("Post", 0, w.len, z - 0.25, z, -0.22, 0)
                w.rect("Post", w.len / 2 - 0.12, w.len / 2 + 0.12, z, top - 0.1, -0.22, 0)
                for k in (-1, 1):
                    m = w.len / 2
                    w.slab("Post", [(m, z + 0.1), (m, z + 0.35), (m + k * wide * 0.2, z + 0.9), (m + k * wide * 0.2, z + 0.65)], -0.2, -0.05)
            if fence and w.len > 3:
                for a, b in ((0, w.len / 2 - 1), (w.len / 2 + 1, w.len)):
                    w.rect("Timber", a, b, 0.12, 1.0, -0.12, 0)
        for i in range(max(1, int(long / 3.4))):
            for k in (-1, 1):
                q = c + u * (-long / 2 + 2 + i * 3.4) + v * (k * wide * 0.23)
                if rect.buffer(-1).contains(Point(q)):
                    h.block("Timber", q, v, 2.0, 0.8, 0.7, 0.82)
                    for j in (-0.75, 0.75):
                        h.block("Timber", q + u * j, v, 2.0, 0.3, 0.4, 0.48)
        if name:
            w = longest(h, rect, 1, 0)
            w.rect("Timber", w.len / 2 - 3.6, w.len / 2 + 3.6, z - 0.15, z + 0.6, 0.55, 0.65)
            h.text(w, w.len / 2, z, 0.42, name, "White", 0.68, 6.8)

    return draw


def gazebo(h, s):
    """A round open pavilion."""
    p = plan(s)
    c = p.centroid
    r = math.sqrt(p.area / math.pi)
    h.prism("Pave", h.ngon(12, r, c.x, c.y), 0, 0.15)
    for x, y in h.ngon(8, r * 0.88, c.x, c.y):
        h.block("Post", (x, y), Vector((1, 0)), 0.24, 0.24, 0.15, 2.9)
    h.turned("Tile", c.x, c.y, [(r * 1.12, 2.75), (0.0, 5.0)], 12)
    h.turned("Post", c.x, c.y, [(r * 1.12, 2.75), (r * 1.1, 2.6), (0.0, 2.6)], 12)


def kiosk(name, wall="Dark", board="Timber", deck=False, letters="White", z=2.9):
    """A snack bar: a hatch under an awning, a board with the name, parasols in front."""

    def draw(h, s):
        p = plan(s)
        h.solid_block(wall, p, 0, z, "Flat")
        strip(h, p, z - 0.15, z + 0.12, "Trim", 0.1)
        w = longest(h, p, 0, -1, 0.55)  # the side of the water
        w.rect(board, 0.2, w.len - 0.2, z - 0.85, z - 0.2, 0, 0.16)
        h.text(w, w.len / 2, z - 0.72, 0.42, name, letters, 0.19, w.len - 0.9)
        n = max(1, round(w.len / 3.4))
        for i in range(n):
            a, b = w.len * i / n + 0.4, w.len * (i + 1) / n - 0.4
            h.pane("Shop", w, a, b, 1.05, z - 0.95, 0.05)
            w.rect("Timber", a, b, 0.95, 1.05, 0, 0.45)
            h.face("Parasol", [w.p(a, z - 0.9, 0.16), w.p(b, z - 0.9, 0.16), w.p(b, z - 1.25, 1.3), w.p(a, z - 1.25, 1.3)], (0, 0, 1))
        for i in range(max(2, n)):  # tables under parasols
            x, y, _ = w.p(w.len * (i + 0.5) / max(2, n), 0, 3.4)
            h.block("Iron", (x, y), w.a, 0.07, 0.07, 0, 2.5)
            h.turned("Parasol", x, y, [(1.35, 2.1), (0.0, 2.7)], 8)
            h.prism("Timber", h.ngon(8, 0.55, x, y), 0.7, 0.78)
        if deck:  # the sun deck on the roof, with a stair at the end
            h.lid("Timber", p, z + 0.14)
            for r in outer(h, p):
                r.rect("Timber", 0, r.len, z + 1.05, z + 1.15, -0.1, 0)
                for q in [0.05, *spots(r.len, 1.4, 0)]:
                    r.rect("Timber", q - 0.04, q + 0.04, z + 0.1, z + 1.05, -0.09, -0.01)
            for i in range(2):
                x, y, _ = w.p(w.len * (0.28 + 0.44 * i), 0, -2.0)
                h.block("Iron", (x, y), w.a, 0.07, 0.07, z, z + 2.4)
                h.turned("Parasol", x, y, [(1.3, z + 2.0), (0.0, z + 2.6)], 8)

    return draw


# ------------------------------------------------------------------------------ the university
# The schools of Petržalka have the same look (schools.py), so its pieces are drawn one by one.
UNI = {"tower": 0, "link": 1, "low": 2, "middle": 3, "hall": 4, "link2": 5, "wing": 6, "gate": 7}  # its parts in shapes.json


def metal(h, poly, z0, z, windows=()):
    """White metal panels in a fine grid, with bands of windows on the sides given as directions."""
    h.shell("White", poly, z0, z)
    for w in outer(h, poly):
        for k in range(1, round((z - z0) / 1.5)):
            h.pane("Seam", w, 0, w.len, z0 + k * 1.5 - 0.03, z0 + k * 1.5 + 0.03, 0.03)
        for q in range(1, round(w.len / 3)):
            h.pane("Seam", w, q * w.len / round(w.len / 3) - 0.03, q * w.len / round(w.len / 3) + 0.03, z0, z, 0.03)
        if any(looks(w, *d) for d in windows):
            ribbon(h, w, z0, round((z - z0) / 3.6), 3.6, 1.0, 1.7, 2.6, 1.2, "Glass", "Dark")
    roof(h, poly, z, 0.4)


def louvres(h, poly, z):
    curtain(h, poly, 0, z, 3.6, "Glass", "Seam", 2.6, 0.4)
    for w in outer(h, poly):
        if w.len > 5:
            for k in range(1, int(z / 0.9)):
                h.pane("Seam", w, 0.2, w.len - 0.2, k * 0.9, k * 0.9 + 0.12, 0.22)
    roof(h, poly, z, 0.4)


def entrance(h, poly, side, front, name):
    """A white box standing on columns over the steps, the school's name high on it."""
    gate = tidy(poly.buffer(-2, join_style="mitre").buffer(2, join_style="mitre"))  # without a small jut in the middle
    metal(h, gate, 4.4, 13.2, (side,))
    h.shell("Shop", tidy(gate.buffer(-3, join_style="mitre")), 0, 4.4)
    w = longest(h, gate, *front)
    steps(h, w, 1.5, w.len - 1.5, 0.9, 2.6)
    for r in outer(h, gate):
        for q in spots(r.len, 5.5, 0.5):
            r.rect("Vent", q - 0.22, q + 0.22, 0, 4.4, -0.7, -0.25)
    if name:
        h.text(w, w.len / 2, 10.9, 0.95, name, "Dark", 0.12, w.len - 1.6)


def red_wing(h, wing, side, front):
    """The wing across the forecourt: dark glass behind slats, and a red wall that leans back."""
    curtain(h, wing, 0, 11.2, 3.7, "Glass", "Dark", 2.2, 0.35)
    roof(h, wing, 11.2, 0.5)
    for w in outer(h, wing):
        if w.len > 20:
            for k in range(1, 12):
                h.pane("Seam", w, 0.3, w.len - 0.3, k * 0.92, k * 0.92 + 0.12, 0.25)
        if looks(w, *front) and w.len > 6:
            w.slab("Red", [(0, 0), (w.len, 0), (w.len - 1.2, 12.6), (1.6, 11.4)], 0, 0.6)
    w = longest(h, wing, *side)
    w.slab("Red", [(w.len * 0.1, 0), (w.len * 0.36, 0), (w.len * 0.33, 12.4), (w.len * 0.13, 11.4)], 0.2, 1.5)


def university(h, s):
    P = {name: part(s, i) for name, i in UNI.items()}
    whole = plan(s)
    h.shell("Vent", whole, 0, 3.2)
    h.lid("Flat", whole, 3.2)
    louvres(h, P["low"], 8.4)
    louvres(h, P["hall"], 8.0)
    metal(h, P["tower"], 0, 14.4, SUN)
    metal(h, P["middle"], 0, 14.0, ((-1, 0),))
    entrance(h, P["gate"], (-1, 0), (0, 1), "PANEURÓPSKA VYSOKÁ ŠKOLA")
    red_wing(h, P["wing"], (-1, 0), (0, 1))
    plant(h, P["tower"], 14.4, 2, 8)
    plant(h, P["low"], 8.4, 8, 10, 0, 6)


# ------------------------------------------------------------------------------ the flats on Antolská
def balconies(h, w, z0, floors, storey, a, b, deep=1.5, mat="White"):
    for f in range(floors):
        z = z0 + f * storey
        w.rect(mat, a, b, z - 0.2, z + 0.95, deep - 0.14, deep)
        w.rect(mat, a, b, z - 0.2, z, 0, deep)


def rezidencia(h, s):
    block = part(s, 1)
    storey, n = 2.95, 11
    foot = 4.0
    z = foot + n * storey
    low = plan(s)
    h.shell("Brown", low, 0, foot)
    for w in outer(h, low):
        if w.len > 6:
            ribbon(h, w, 0, 1, foot, 0.5, 2.6, 3.2, 0.8, "Shop", "Dark")
    h.lid("Flat", low, foot)
    strip(h, low, foot - 0.45, foot, "Accent", 0.12)
    h.shell("White", block, foot, z)
    for w in outer(h, block):
        if w.len < 5:
            continue
        holes(h, w, foot, n, storey, 3.4, 1.7, 1.6, 0.85)
        if looks(w, -1, 0) and w.len > 30:  # the street: long white balconies and a strip of brown in the middle
            m = w.len * 0.3
            balconies(h, w, foot, n, storey, 0.6, m - 2.4)
            balconies(h, w, foot, n, storey, m + 2.4, w.len - 0.6)
            w.rect("Brown", m - 2.3, m - 1.2, foot, z, 0, 0.3)
            w.rect("Brown", m + 1.2, m + 2.3, foot, z, 0, 0.3)
            w.rect("Navy", m + 2.4, w.len - 0.6, z - 1.3, z + 0.9, 0, 1.55)
            h.text(w, (m + w.len) / 2 + 1, z - 0.8, 1.2, "REZIDENCIA DRAŽDIAK", "White", 1.6, w.len - m - 6)
        elif abs(w.n.y) < 0.7 or w.len > 12:
            for q in spots(w.len, 6.8, 2):
                balconies(h, w, foot, n, storey, q - 1.8, q + 1.8, 1.3)
                h.pane("Brown", w, q - 2.9, q - 2.1, foot, z, 0.03)
    roof(h, block, z, 0.9)
    plant(h, block, z, 12, 9)


def antolska4(h, s):
    """Flats that step down toward the hospital, white with long balconies."""
    low = plan(s)
    h.shell("Brown", low, 0, 4.0)
    for w in outer(h, low):
        if w.len > 6:
            ribbon(h, w, 0, 1, 4, 0.5, 2.6, 3.2, 0.8, "Shop", "Dark")
    h.lid("Flat", low, 4.0)
    storey = 2.95
    for i, f in ((2, 2), (0, 8), (3, 8)):
        p = part(s, i)
        z = 4.0 + f * storey + (0.05 if i == 3 else 0)
        h.shell("White", p, 4.0, z)
        for w in outer(h, p):
            if w.len < 5:
                continue
            holes(h, w, 4.0, f, storey, 3.4, 1.7, 1.6, 0.85)
            if w.len > 20:
                balconies(h, w, 4.0, f, storey, 0.8, w.len * 0.46, 1.4)
                balconies(h, w, 4.0, f, storey, w.len * 0.54, w.len - 0.8, 1.4)
                w.rect("Brown", w.len * 0.47, w.len * 0.53, 4.0, z, 0, 0.25)
        roof(h, p, z, 0.8)
        plant(h, p, z, i, 5)


def dormitory(h, s):
    """The hospital's hostel: a slab of twelve floors in bare panels."""
    p = plan(s)
    storey, n = 2.8, 12
    z = n * storey + 1
    h.shell("Panels", p, 0, z)
    for w in outer(h, p):
        if w.len > 30:
            ribbon(h, w, 1, n, storey, 0.95, 1.45, 1.8, 0.5)
            for q in range(1, round(w.len / 6)):
                w.rect("Trim", q * 6 - 0.12, q * 6 + 0.12, 1, z, 0, 0.3)
        else:
            h.pane("Panel2", w, w.len / 2 - 1.4, w.len / 2 + 1.4, 0, z, 0.03)
            for f in range(n):
                h.pane("Glass", w, w.len / 2 - 0.7, w.len / 2 + 0.7, 1 + f * storey + 0.8, 1 + f * storey + 2.2, 0.06)
    roof(h, p, z, 0.8)
    c, u, long, wide = axes(p)
    for k in (-0.25, 0.25):
        h.block("Panels", c + u * long * k, u, 7, 5, z, z + 3)
    mast = c + u * long * 0.38
    h.block("Red", mast, u, 0.5, 0.5, z, z + 9)
    h.block("White", mast, u, 0.55, 0.55, z + 3, z + 6)


def horaren(h, s):
    """The old forester's lodge: grey render under a hipped roof of slate, two chimneys."""
    main, shed = part(s, 0), part(s, 1)
    h.shell("Wall", main, 0, 3.3)
    top = h.roof("Slate", main, 3.3, 0.85, 0.6)
    for w in outer(h, main):
        if w.len > 4:
            holes(h, w, 0, 1, 3.3, 4.2, 1.3, 1.5, 0.95)
    c, u, long, wide = axes(main)
    for k in (-0.1, 0.16):
        q = c + u * long * k
        h.chimney(q.x, q.y, 4.5, top + 0.9, "Brown", 0.6, 0.9, u)
    h.shell("Wall", shed, 0, 2.9)
    roof(h, shed, 2.9, 0.3)
    for w in outer(h, shed):
        if w.len > 5:
            holes(h, w, 0, 1, 2.9, 3.6, 1.2, 1.2, 1.0)


SUN = ((1, 0), (-1, 0))
DRAW = {
    "drazdiakhaus": drazdiakhaus, "hauswing": hauswing, "medissimo": medissimo, "procare": procare, "sporthall": sporthall, "airdome": airdome,
    "centrum": tiled_house(3.6, 0.6, "OÁZA PRI DRAŽDIAKU", 4.5), "centrumeast": tiled_house(3.2, flat=True), "centrumnorth": tiled_house(3.21, flat=True),
    "centrumend": tiled_house(3.22, flat=True), "surfroof": shelter(2.9, 0.5, "SURF SPIRIT"), "oaza": shelter(3.0, 0.55, "OÁZA"),
    "beachroof": shelter(2.6, 0.45), "gazebo": gazebo, "university": university, "podskolou": kiosk("BUFET POD ŠKOLOU", "Timber", "Dark"),
    "sutrovka": kiosk("ŠUTROVKA", "Dark", "Timber", True), "bufet": kiosk("BUFET DRAŽDIAK", "Wall", "Navy"), "klimenta": kiosk("U KLIMENTA", "Post", "Dark", z=2.7),
    "hospitalpark": hospitalpark, "hospitalwest": hospital(5), "hospitalmid": hospitalmid, "hospitaladult": hospital(9, 3.1, SUN, 3.2),
    "hospitalfront": hospitalfront, "hospitaleast": hospital(5), "hospitalbirth": None, "hospitalwomen": hospital(8, 3.1, SUN, 3.2),
    "hospitalcore": hospitalcore, "hospitalpath": hospital(5, 3.7), "hospitalnorth": hospitalnorth, "hospitalround": hospitalround, "hospitalgas": hospitalgas,
    "dormitory": dormitory, "antolska4": antolska4, "rezidencia": rezidencia, "horaren": horaren,
}


def hospitalbirth(h, s):
    p = part(s, 2)
    z = ward(h, p, 0, 3, 3.6)
    ward(h, part(s, 1), 0, 3, 3.62)
    t = ward(h, part(s, 3), 0, 8, 3.1)
    c, u, long, wide = axes(part(s, 3))
    h.block("Tiles", c, u, long * 0.6, wide * 0.6, t, t + 3)
    plant(h, tidy(p.difference(part(s, 3).buffer(1))), z, 6, 8)


DRAW["hospitalbirth"] = hospitalbirth
PAINT = {
    "drazdiakhaus": dict(Wall="f2e8c9", Orange="d99a55", Tile="8e4332"), "hauswing": dict(Wall="f2e8c9", Tile="8e4332", Slate="6b7480"),
    "medissimo": dict(Orange="d2663f", Teal="2f6b68", Pink="d98d7c"), "procare": dict(Orange="cf5a3c", Teal="2f6b68"),
    "sporthall": dict(Wall="ece7da"), "airdome": dict(White="f4f5f4", Seam="e2e6e6"), "dormitory": dict(Panels="b9c4cc", Panel2="7f97ab"),
    "horaren": dict(Wall="b7b1a4"), "university": dict(White="eceeee", Red="b23a31", Glass="44545e"),
    "rezidencia": dict(White="f1efea", Brown="a87558"), "antolska4": dict(White="efeeea", Brown="8d8078"),
}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in args[1:] or DRAW:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", name)
        s = SHAPES[str(LAKE[name])]
        h = House(**{**COLOURS, **PAINT.get(name, {})})
        DRAW[name](h, s)
        ob = export(h, f"ba_{LAKE[name]}", s["c"], args[0], GLOW)
        if "--render" in sys.argv:
            turn = next((float(a[7:]) for a in sys.argv if a.startswith("--turn=")), 0)
            render(ob, f"{args[0]}/{name}.png", max(ob.dimensions.x, ob.dimensions.y) * 0.8 + ob.dimensions.z * 0.5, ob.dimensions.z * 0.5, turn)


if __name__ == "__main__":
    main()
