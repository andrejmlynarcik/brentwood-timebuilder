"""The insides of Bratislava Castle, St Martin's Cathedral, Reduta and the Slovak National Museum,
as cutaways seen from the south. Each file holds the outside from landmarks.py, now with a glowing
door, and a second node "…Interior".
Compress these with `gltf-transform meshopt` only: `optimize` merges the nodes and drops the
material names that the game looks for. Sources are in INTERIORS.md.
Usage: python interiors.py <out folder> [castle|martin|reduta|museum] [--render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "interiors"), os.path.join(HERE, "..")]
import bpy  # noqa: E402
from int_core import M, Wall, arc, arch_ring, disc, over_arch, pi, pipes, reveal, sheet, window  # noqa: E402
from kit import House, rgb  # noqa: E402
from landmarks import COLOURS, Site, castle as castle_out, martin as martin_out, reduta as reduta_out, museum as museum_out  # noqa: E402
from mathutils import Vector  # noqa: E402

GLOWS = {
    "EnterGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
    "ExitGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
}
# Camera of each inside: must match INTERIOR_VIEWS in src/components/game/glbLayer.ts.
VIEWS = {
    "castle": dict(eye=(0, -38, 16.5), target=(0, 6, 6.6), yaw=-4),
    "martin": dict(eye=(-20, -50, 34), target=(7.5, -3, 1), yaw=16),
    "reduta": dict(eye=(0, -27, 13.5), target=(0, 7.5, 5.2), yaw=-6),
    "museum": dict(eye=(0, -35, 15.5), target=(0, 6, 5.7), yaw=0),
}


def mats(**colours):
    """name="rrggbb" or ("rrggbb", glow) or ("rrggbb", glow, roughness, metal)"""
    out = {}
    for k, v in colours.items():
        c, glow, rough, metal = (*((v,) if isinstance(v, str) else v), 0, 0.85, 0)[:4] if isinstance(v, str) or len(v) < 3 else v
        out[k] = (*rgb(c, rough, metal), glow)
    return {**out, **GLOWS}


def lathe(b, mat, x, y, profile, n=10, phase=0.0):
    """A turned shape: (radius, height) from the foot up."""
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        if abs(z1 - z0) > 1e-6:
            b.cyl(mat, x, y, max(r0, 0.004), z0, z1, max(r1, 0.004), n, phase, True)
        elif r1 < r0:
            b.quad(mat, [(x - r1, y - r1, z0), (x + r1, y - r1, z0), (x + r1, y + r1, z0), (x - r1, y + r1, z0)])


def person(b, x, y, z, robe, skin="Skin", high=1.7, n=6):
    lathe(b, robe, x, y, [(high * 0.17, z), (high * 0.12, z + high * 0.55), (high * 0.15, z + high * 0.78), (high * 0.05, z + high * 0.85)], n)
    lathe(b, skin, x, y, [(high * 0.05, z + high * 0.84), (high * 0.075, z + high * 0.92), (high * 0.03, z + high)], n)


def candle(b, x, y, z, high=0.5, stick="Gold"):
    b.cyl(stick, x, y, 0.07, z, z + 0.04, n=6)
    b.cyl(stick, x, y, 0.025, z + 0.04, z + high * 0.5, n=5)
    b.cyl("White", x, y, 0.03, z + high * 0.5, z + high, n=5)
    b.cone("Flame", [(*p, z + high) for p in b.ngon(5, 0.035, x, y)], (x, y, z + high + 0.14))


def chandelier(b, x, y, z, r, drop, arms=8):
    b.cyl("Gold", x, y, 0.03, z, z + drop, n=5)
    lathe(b, "Gold", x, y, [(0.02, z - 0.35), (0.18, z - 0.2), (0.08, z), (0.14, z + 0.25), (0.04, z + 0.5)], 8)
    for ring, high in ((r, 0.0), (r * 0.6, 0.45)):
        for i in range(arms):
            a = 2 * pi * i / arms
            c, s = math.cos(a), math.sin(a)
            t = (-s * 0.025, c * 0.025)
            p, q = (x + c * 0.08, y + s * 0.08), (x + c * ring, y + s * ring)
            for zz in (-0.0, -0.05):
                b.solid("Gold", [(p[0] - t[0], p[1] - t[1], z + high + zz), (q[0] - t[0], q[1] - t[1], z + high + zz), (q[0] + t[0], q[1] + t[1], z + high + zz), (p[0] + t[0], p[1] + t[1], z + high + zz)], [(0, 1, 2, 3)], False)
            b.cyl("Crystal", *q, 0.05, z + high - 0.2, z + high, 0.09, 5)
            b.cyl("Flame", *q, 0.045, z + high + 0.02, z + high + 0.22, 0.01, 5)


def gilt(f, s0, s1, z0, z1, d=0.03, t=0.07, mat="Gold"):
    """A thin gold frame on a wall, as on the staircase of the castle."""
    for a, c, y0, y1 in ((s0, s1, z0, z0 + t), (s0, s1, z1 - t, z1), (s0, s0 + t, z0, z1), (s1 - t, s1, z0, z1)):
        sheet(f, mat, [(a, y0), (c, y0), (c, y1), (a, y1)], d)


def rocaille(f, s, z, r, d=0.05):
    """A gilded shell ornament with two leafy sprays."""
    disc(f, "Gold", s, z, r * 0.42, d, 8)
    disc(f, "Wall", s, z, r * 0.24, d + 0.015, 8)
    for k in (-1, 1):
        for a, c, w in ((0.5, 1.0, 0.13), (0.95, 1.5, 0.09)):
            f.slab("Gold", [(s + k * a * r, z - w * r), (s + k * c * r, z + 0.12 * r), (s + k * a * r, z + w * 1.6 * r)][:: k], 0, d)
        for q in (0.45, -0.45):
            f.slab("Gold", [(s + k * 0.12 * r, z + q * r * 0.8), (s + k * 0.42 * r, z + q * r * 1.5), (s, z + q * r * 1.25)][:: (k if q > 0 else -k)], 0, d)


def picture(f, s, z, w, h, colour, frame="Gold", d=0.1):
    f.rect(frame, s - w / 2 - 0.12, s + w / 2 + 0.12, z - 0.12, z + h + 0.12, 0, d)
    sheet(f, colour, [(s - w / 2, z), (s + w / 2, z), (s + w / 2, z + h), (s - w / 2, z + h)], d + 0.01)


def case(b, x, y, z, w=0.9, high=1.9, deep=0.9):
    """A glass museum case: plinth, thin posts and a lid, so that what stands in it stays visible."""
    b.box("Plinth", x - w / 2, x + w / 2, y - deep / 2, y + deep / 2, z, z + 0.95)
    for i in (-1, 1):
        for j in (-1, 1):
            px, py = x + i * (w / 2 - 0.02), y + j * (deep / 2 - 0.02)
            b.box("Iron", px - 0.02, px + 0.02, py - 0.02, py + 0.02, z + 0.95, z + high)
    b.box("Iron", x - w / 2, x + w / 2, y - deep / 2, y + deep / 2, z + high, z + high + 0.05)
    b.box("Lamp", x - w / 3, x + w / 3, y - deep / 3, y + deep / 3, z + high - 0.02, z + high)


def floor(b, x0, x1, y0, y1, z, one, two, step):
    n, m = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
    for i in range(n):
        for j in range(m):
            a, c, e, g = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
            b.quad(one if (i + j) % 2 else two, [(a, e, z), (c, e, z), (c, g, z), (a, g, z)])


# ------------------------------------------------------------------------------ the castle
def castle_in(b):
    """Five rooms round the great staircase. In the castle they lie round a courtyard, on three floors;
    here they stand side by side so that all are seen at once."""
    D, F1, F2, TOP = 13.0, 0.0, 7.6, 15.4  # depth, the two floors, top of the cut
    X = (-25.0, -9.2, 9.2, 25.0)
    b.box("Stone", X[0] - 0.6, X[3] + 0.6, -0.8, D + 0.6, -0.8, -0.02)
    back = Wall(b, (X[0], D), (X[3], D))
    u = lambda x: x - X[0]
    back.rect("Wall", 0, back.len, F1, TOP, -0.6, 0)
    back.rect("Wall", -0.6, back.len + 0.6, TOP, TOP + 0.25, -0.6, 0.3)
    for x, half in ((X[0] - 0.3, 0.3), (X[3] + 0.3, 0.3)):
        b.box("Wall", x - half, x + half, 0, D, F1, TOP)
    for x in X[1:3]:  # between the staircase and the rooms, open below and above
        for z0, z1 in ((F1, F2), (F2, TOP)):
            f = Wall(b, (x, 0), (x, D))
            L = arc(D / 2, 3.4, z0 + 3.3, 10)
            over_arch(f, "Wall", 0, D, L, z1, -0.4, 0.4)
            f.rect("Wall", 0, D / 2 - 1.7, z0, z0 + 3.3, -0.4, 0.4)
            f.rect("Wall", D / 2 + 1.7, D, z0, z0 + 3.3, -0.4, 0.4)
            for g, k in ((f, 0.4), (Wall(b, (x, D), (x, 0)), 0.4)):
                arch_ring(g, "Gold" if (x > 0) == (g.n.x < 0) else "White", arc(D / 2, 3.5, z0 + 3.3, 10), 0.12, k - 0.02, k + 0.06)
    for x0, x1 in ((X[0], X[1]), (X[2], X[3])):  # upper floors, their edges cut clean
        b.box("Wall", x0, x1, 0, D, F2 - 0.55, F2 - 0.01)
        b.box("Gold", x0, x1, -0.05, 0, F2 - 0.34, F2 - 0.24)

    # ---- the great staircase: white, with fine gold lines, shells and mirrors
    x0, x1 = X[1] + 0.4, X[2] - 0.4
    floor(b, x0, x1, 0, D, 0.0, "Marble", "White", 1.15)
    half, mid = 2.7, F2 / 2
    n = 12
    for i in range(n):  # up the middle, with a red carpet
        y = 2.4 + i * 0.5
        z = mid * (i + 1) / n
        b.box("White", -half, half, y, 8.45, z - mid / n, z)
        b.box("Carpet", -1.35, 1.35, y - 0.02, y + 0.5, z - mid / n, z + 0.03)
    b.box("White", x0, x1, 8.4, D, 0, mid)
    b.box("Carpet", x0 + 0.6, x1 - 0.6, 9.6, 11.4, mid, mid + 0.03)
    b.box("Carpet", -1.35, 1.35, 8.4, 9.6, mid, mid + 0.03)
    for k in (-1, 1):  # and back along both sides to the upper floor
        a, c = sorted((k * 5.4, k * (x1 - 0.05)))
        for i in range(n):
            y = 8.4 - i * 0.52
            z = mid + mid * (i + 1) / n
            b.box("White", a, c, y - 0.52, y, z - 0.5, z)
            b.box("Carpet", a + 0.5, c - 0.5, y - 0.52, y + 0.02, z - mid / n, z + 0.03)
        b.box("White", a, c, 0.0, 2.2, F2 - 0.5, F2)
        rail = Wall(b, (k * 5.4, 8.4), (k * 5.4, 2.16)) if k < 0 else Wall(b, (k * 5.4, 2.16), (k * 5.4, 8.4))
        up = lambda s: mid + (F2 - mid) * ((s if k < 0 else rail.len - s) / rail.len)
        N = 13
        for i in range(N):
            s = rail.len * (i + 0.5) / N
            px, py, _ = rail.p(s, 0, 0)
            lathe(b, "White", px, py, [(0.07, up(s)), (0.12, up(s) + 0.3), (0.05, up(s) + 0.62), (0.08, up(s) + 0.85)], 6)
        rail.slab("White", [(0, up(0) + 0.85), (rail.len, up(rail.len) + 0.85), (rail.len, up(rail.len) + 1.02), (0, up(0) + 1.02)], -0.14, 0.14)
        rail.slab("White", [(0, up(0) - 0.5), (rail.len, up(rail.len) - 0.5), (rail.len, up(rail.len) + 0.02), (0, up(0) + 0.02)], -0.12, 0.12)
        s0, s1 = 0.4, rail.len - 0.4
        rail.slab("Gold", [(s0, up(s0) - 0.28), (s1, up(s1) - 0.28), (s1, up(s1) - 0.2), (s0, up(s0) - 0.2)], 0.12, 0.15)
        # square pillars with gold panels carry the vaults
        for y in (2.2, 8.4):
            px = k * 5.0
            b.box("White", px - 0.42, px + 0.42, y - 0.42, y + 0.42, 0, 12.0)
            b.box("White", px - 0.6, px + 0.6, y - 0.6, y + 0.6, 12.0, 12.35)
            b.box("Gold", px - 0.63, px + 0.63, y - 0.63, y + 0.63, 12.35, 12.43)
            g = Wall(b, (px - 0.42, y - 0.42), (px + 0.42, y - 0.42))
            for z0, z1 in ((0.7, 3.2), (4.4, 7.2), (8.4, 11.6)):
                gilt(g, 0.14, 0.7, z0, z1, 0.02, 0.05)
        # the balustrade beside the first flight
        for i in range(n):
            y = 2.65 + i * 0.5
            z = mid * (i + 1) / n
            lathe(b, "White", k * (half - 0.12), y, [(0.07, z), (0.12, z + 0.3), (0.05, z + 0.62), (0.08, z + 0.85)], 6)
        g = Wall(b, (half * k, 2.4), (half * k, 8.4))
        g.slab("White", [(0, mid / n + 0.85), (6, mid + 0.85), (6, mid + 1.02), (0, mid / n + 1.02)], -0.14, 0.14)
        lathe(b, "Gold", k * half, 2.1, [(0.2, 0), (0.2, 0.15), (0.09, 0.3), (0.12, 1.4), (0.3, 1.7), (0.05, 1.8)], 8)
        lathe(b, "Lamp", k * half, 2.1, [(0.1, 1.8), (0.24, 2.05), (0.2, 2.3), (0.02, 2.45)], 8)
    m = u(0)  # the back wall over the landing: three arches, the middle one a tall mirror
    for k, w in ((-1, 3.4), (0, 4.2), (1, 3.4)):
        s = m + k * 5.2
        L = arc(s, w - 0.6, mid + 5.2, 12)
        sheet(back, "Mirror", [(s - w / 2 + 0.3, mid + 1.0), (s + w / 2 - 0.3, mid + 1.0), *L[::-1]], 0.05)
        arch_ring(back, "Gold", L, 0.2, 0, 0.16)
        for a in (s - w / 2 + 0.1, s + w / 2 - 0.3):
            back.rect("Gold", a, a + 0.2, mid + 1.0, mid + 5.2, 0, 0.16)
        back.rect("Gold", s - w / 2 + 0.1, s + w / 2 - 0.1, mid + 0.85, mid + 1.0, 0, 0.2)
        rocaille(back, s, mid + 5.2 + (w - 0.6) / 2 + 0.75, 1.0)
        back.rect("White", s - w / 2 + 0.3, s + w / 2 - 0.3, mid, mid + 0.8, 0, 0.1)
        gilt(back, s - w / 2 + 0.5, s + w / 2 - 0.5, mid + 0.18, mid + 0.64, 0.12, 0.05)
    for s in (m - 2.75, m + 2.75):
        back.rect("White", s - 0.32, s + 0.32, mid, 12.0, 0, 0.3)
        gilt(back, s - 0.2, s + 0.2, mid + 1.0, 11.6, 0.32, 0.05)
        back.rect("White", s - 0.5, s + 0.5, 12.0, 12.35, 0, 0.45)
    front = Wall(b, (x0, D - 0.62), (x1, D - 0.62))
    W = front.len
    for a, c in ((0, W / 2 - 5.0 + 0.0), (W / 2 - 5.0, W / 2 + 5.0), (W / 2 + 5.0, W)):  # the vault, a slice of it left standing
        w = c - a
        L = arc((a + c) / 2, w - 0.5, 12.4, 14, 0.3) if w > 6 else arc((a + c) / 2, w - 0.4, 12.4, 10)
        over_arch(front, "White", a, c, L, TOP, -0.6, 0.35)
        arch_ring(front, "Gold", L, 0.08, 0.3, 0.38)
        if w > 6:
            for s in ((a + c) / 2 - 3.2, (a + c) / 2 + 3.2):
                rocaille(front, s, 14.55, 0.62, 0.42)
    chandelier(b, 0, 6.2, 11.0, 1.5, 4.4, 10)
    for k in (-1, 1):  # side walls of the stairs: gold panels
        g = Wall(b, (k * 8.79, 0), (k * 8.79, D)) if k < 0 else Wall(b, (8.79, D), (8.79, 0))
        for s0, s1 in ((0.5, 4.4), (8.6, 12.4)):
            gilt(g, s0, s1, F2 + 1.0, F2 + 5.8, 0.03)
            rocaille(g, (s0 + s1) / 2, F2 + 3.6, 0.8)
    b.doorway(-7.0, -0.45, "u", 2.2, 2.9)
    b.box("Carpet", -1.35, 1.35, -0.2, 2.4, 0.0, 0.03)

    # ---- ground floor, west: the Knights' Hall, where the constitution was signed in 1992
    a, c = X[0], X[1] - 0.4
    floor(b, a, c, 0, D, 0.0, "Oak", "Oak2", 1.3)
    for i in range(6):
        x = a + (c - a) * (i + 0.5) / 6
        b.box("Beam", x - 0.18, x + 0.18, 2.5, D, F2 - 1.0, F2 - 0.55)
    s0 = u(a)
    for i in range(3):
        s = s0 + 2.7 + i * 5.0
        picture(back, s, 2.2, 1.7, 2.6, ("Portrait1", "Portrait2", "Portrait3")[i])
        disc(back, "Skin", s, 3.9, 0.3, 0.13, 8)
        back.slab(("Red", "Blue", "White")[i], [(s - 0.65, 2.2), (s + 0.65, 2.2), (s + 0.35, 3.6), (s - 0.35, 3.6)], 0, 0.125)
    back.rect("Beam", s0, s0 + (c - a), 0, 1.15, 0, 0.08)
    for i in range(2):
        s = s0 + 5.2 + i * 5.0
        back.rect("Iron", s - 0.05, s + 0.05, 1.6, 4.6, 0, 0.08)
        back.slab("Steel", [(s - 0.4, 3.3), (s + 0.4, 3.3), (s + 0.4, 4.0), (s, 4.4), (s - 0.4, 4.0)], 0.02, 0.14)
        back.slab("Red", [(s - 0.27, 3.45), (s + 0.27, 3.45), (s + 0.27, 3.95), (s, 4.2), (s - 0.27, 3.95)], 0.14, 0.17)
        back.rect("White", s - 0.04, s + 0.04, 3.5, 4.1, 0.17, 0.2)
        back.rect("White", s - 0.16, s + 0.16, 3.85, 3.93, 0.17, 0.2)
    cx = (a + c) / 2
    b.box("Oak3", cx - 2.6, cx + 2.6, 8.8, 10.0, 0.78, 0.9)  # the table with the document
    b.box("Green", cx - 2.4, cx + 2.4, 8.75, 10.05, 0.9, 0.92)
    for x in (cx - 2.3, cx + 2.3):
        b.box("Oak3", x - 0.12, x + 0.12, 9.0, 9.8, 0, 0.78)
    b.quad("White", [(cx - 0.4, 9.1, 0.95), (cx + 0.4, 9.1, 0.95), (cx + 0.4, 9.65, 0.95), (cx - 0.4, 9.65, 0.95)])
    for x in (cx - 1.6, cx, cx + 1.6):
        b.chair(x, 10.6, 3, "Oak3", "Red")
    for i, bands in enumerate((("White", "Blue", "Red"), ("Blue", "Blue", "Blue"))):
        x = cx - 3.6 + i * 7.2
        b.cyl("Gold", x, 10.4, 0.04, 0, 3.4, n=6)
        g = Wall(b, (x + 0.05, 10.35), (x + 1.25, 10.35))
        for j, col in enumerate(bands):
            g.rect(col, 0, 1.2, 3.05 - j * 0.4, 3.45 - j * 0.4, -0.02, 0.02)
    for r in range(4):
        for i in range(9):
            if i != 4:
                b.chair(a + 1.7 + i * 1.5, 1.6 + r * 1.35, 1, "Oak3", "Red")
    chandelier(b, cx, 6.0, 5.2, 1.0, 1.4, 8)
    # two suits of armour by the arch
    for y in (3.4, 9.6):
        x = c - 0.9
        b.box("Beam", x - 0.35, x + 0.35, y - 0.35, y + 0.35, 0, 0.25)
        for k in (-0.13, 0.13):
            b.cyl("Steel", x + k, y, 0.1, 0.25, 1.1, 0.12, 6)
        b.cyl("Steel", x, y, 0.2, 1.1, 1.75, 0.3, 8)
        lathe(b, "Steel", x, y, [(0.1, 1.75), (0.17, 1.85), (0.15, 2.05), (0.02, 2.2)], 8)
        b.cyl("Oak3", x - 0.45, y, 0.03, 0.25, 2.9, n=5)
        b.cone("Steel", [(*p, 2.9) for p in b.ngon(4, 0.08, x - 0.45, y)], (x - 0.45, y, 3.3))

    # ---- upper floor, west: the Music Hall, once the chapel
    z = F2
    floor(b, a, c, 0, D, z, "Marble", "Cream", 1.3)
    s = u(cx)
    L = arc(s, 5.0, z + 4.0, 14)
    sheet(back, "Cream", [(s - 2.5, z), (s + 2.5, z), *L[::-1]], 0.04)
    arch_ring(back, "White", L, 0.35, 0, 0.3)
    arch_ring(back, "Gold", arc(s, 5.7, z + 4.0, 14), 0.08, 0, 0.33)
    for k in (-1, 1):
        for d in (3.1, 4.9):
            q = s + k * d
            back.rect("White", q - 0.36, q + 0.36, z, z + 5.4, 0, 0.3)
            gilt(back, q - 0.22, q + 0.22, z + 0.9, z + 4.7, 0.32, 0.05)
            back.rect("Gold", q - 0.46, q + 0.46, z + 5.0, z + 5.4, 0, 0.4)
        window(back, s + k * 6.45, 1.3, z + 1.6, z + 4.3, "Gold", "Sky", 8, 0, 0.12, 0.1, "White")
    back.rect("White", s0, s0 + (c - a), z + 5.4, z + 5.8, 0, 0.5)
    back.rect("Gold", s0, s0 + (c - a), z + 5.8, z + 5.9, 0, 0.55)
    # the organ in the niche
    back.rect("White", s - 2.0, s + 2.0, z + 0.4, z + 2.2, 0, 1.2)
    gilt(back, s - 1.8, s + 1.8, z + 0.6, z + 2.0, 1.23)
    pipes(back, "Pipe", s - 1.8, s + 1.8, z + 2.2, 15, z + 5.6, z + 4.2, 0.9)
    for q in (s - 2.0, s + 1.8):
        back.rect("White", q, q + 0.2, z + 2.2, z + 4.6, 0, 1.0)
    back.rect("Gold", s - 2.05, s + 2.05, z + 2.15, z + 2.28, 0, 1.25)
    b.box("Oak3", cx - 3.4, cx + 3.4, 7.4, D - 1.2, z, z + 0.4)
    px, py, pz = cx - 0.4, 9.0, z + 0.4  # a grand piano
    shape = [(px - 0.9, py - 0.75), (px + 0.3, py - 0.75), (px + 1.2, py - 0.5), (px + 1.5, py), (px + 1.0, py + 0.35), (px + 0.4, py + 0.5), (px - 0.1, py + 0.75), (px - 0.9, py + 0.75)]
    b.prism("Black", shape, pz + 0.65, pz + 0.98)
    b.box("White", px - 1.1, px - 0.9, py - 0.7, py + 0.7, pz + 0.66, pz + 0.76)
    b.solid("Black", [(px - 0.9, py + 0.75, pz + 1.0), (px - 0.1, py + 0.75, pz + 1.0), (px + 1.2, py + 0.5, pz + 1.0), (px + 1.0, py - 0.1, pz + 1.9), (px - 0.9, py - 0.1, pz + 2.0)], [(0, 1, 2, 3, 4)], True)
    for q in ((px - 0.7, py - 0.55), (px - 0.7, py + 0.55), (px + 1.1, py)):
        b.cyl("Black", *q, 0.06, pz, pz + 0.65, n=6)
    b.box("Black", px - 1.75, px - 1.4, py - 0.35, py + 0.35, pz + 0.4, pz + 0.5)
    for r in range(5):
        for i in range(10):
            if i not in (4, 5):
                b.chair(a + 1.3 + i * 1.42, 1.0 + r * 1.2, 1, "Gold", "Red")
    b.box("Carpet", cx - 0.8, cx + 0.8, 0, 7.4, z, z + 0.03)
    chandelier(b, cx, 4.6, z + 5.0, 1.2, 2.6, 8)

    # ---- ground floor, east: the treasury at the foot of the Crown Tower
    a, c = X[2] + 0.4, X[3]
    floor(b, a, c, 0, D, 0.0, "Slab", "Slab2", 1.6)
    s0, w = u(a), c - a
    r = random.Random(4)
    for j in range(9):  # rough stone
        x = -0.6 * (j % 2)
        while x < w:
            q = r.uniform(1.0, 1.9)
            p0, p1 = max(0, x), min(w, x + q - 0.05)
            if p1 - p0 > 0.2:
                back.rect(r.choice(("Rock1", "Rock2", "Rock3")), s0 + p0, s0 + p1, j * 0.78, j * 0.78 + 0.73, 0, r.uniform(0.05, 0.14))
            x += q
    cx = (a + c) / 2
    for y in (4.0, 9.4):  # low vault ribs
        g = Wall(b, (a, y), (c, y))
        for q0, q1 in ((0, w / 2), (w / 2, w)):
            L = arc((q0 + q1) / 2, q1 - q0 - 0.7, 3.2, 10, 0.42)
            arch_ring(g, "Rock3", L, 0.35, -0.2, 0.2, True)
        b.cyl("Rock3", cx, y, 0.42, 0, 3.2, 0.42, 8)
        b.box("Rock3", cx - 0.55, cx + 0.55, y - 0.4, y + 0.4, 3.0, 3.3)
    x, y = cx - 3.9, 6.6  # the crown of Saint Stephen, a copy, on a cushion
    b.cyl("Carpet", x, y, 1.7, 0, 0.04, n=20)
    case(b, x, y, 0.04, 1.5, 2.7, 1.5)
    b.box("Red", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.99, 1.17)
    for r0, r1, z0, z1, col in ((0.36, 0.37, 1.17, 1.42, "Gold"), (0.375, 0.38, 1.27, 1.33, "Jewel")):
        b.cyl(col, x, y, r0, z0, z1, r1, 14, 0, False)
    for i in range(8):
        t = 2 * pi * i / 8
        q = (x + 0.38 * math.cos(t), y + 0.38 * math.sin(t))
        b.cyl(("Jewel", "Blue", "Pearl")[i % 3], *q, 0.045, 1.36, 1.5, 0.02, 5)
    lathe(b, "Gold", x, y, [(0.35, 1.42), (0.31, 1.6), (0.18, 1.73), (0.02, 1.78)], 10)
    b.box("Gold", x - 0.02, x + 0.02, y - 0.02, y + 0.02, 1.76, 1.98)
    b.box("Gold", x - 0.08, x + 0.08, y - 0.02, y + 0.02, 1.87, 1.91)
    for dx, kind in ((0.0, "orb"), (2.6, "cup"), (5.2, "sword"), (7.4, "cup")):
        x, y = cx - 0.1 + dx, 7.4 if kind != "sword" else 6.6
        if kind == "orb":
            x, y = cx - 6.2 + 0.0, 9.6
        case(b, x, y, 0, 1.0, 2.1, 1.0)
        b.box("Red", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.95, 1.03)
        if kind == "orb":
            lathe(b, "Gold", x, y, [(0.04, 1.03), (0.18, 1.12), (0.22, 1.25), (0.15, 1.4), (0.02, 1.46)], 10)
            b.box("Gold", x - 0.02, x + 0.02, y - 0.02, y + 0.02, 1.46, 1.72)
            b.box("Gold", x - 0.09, x + 0.09, y - 0.02, y + 0.02, 1.58, 1.62)
        elif kind == "cup":
            lathe(b, "Gold", x, y, [(0.17, 1.03), (0.05, 1.12), (0.05, 1.32), (0.17, 1.45), (0.2, 1.7)], 10)
        else:
            b.box("Steel", x - 0.03, x + 0.03, y - 0.015, y + 0.015, 1.05, 1.75)
            b.box("Gold", x - 0.16, x + 0.16, y - 0.03, y + 0.03, 1.72, 1.77)
            b.cyl("Oak3", x, y, 0.03, 1.77, 1.95, n=6)
    for s in (s0 + 2.2, s0 + w - 2.2):
        back.rect("Lamp", s - 0.1, s + 0.1, 2.9, 3.4, 0.14, 0.35)

    # ---- upper floor, east: the Museum of History
    z = F2
    floor(b, a, c, 0, D, z, "Oak2", "Oak", 0.9)
    picture(back, s0 + 4.4, z + 1.6, 5.6, 3.6, "Map", "Oak3")
    f = back
    for pts, col in (([(1.9, 2.3), (2.6, 3.6), (3.6, 4.1), (5.0, 3.9), (6.6, 4.3), (6.9, 3.4), (5.9, 2.7), (4.4, 2.6), (3.2, 2.0)], "MapLand"),):
        f.slab(col, [(s0 + p, z + q) for p, q in pts], 0.1, 0.14)
    for (p, q), (p1, q1) in zip([(1.6, 3.0), (2.4, 2.75), (3.0, 2.2), (4.2, 1.95), (5.2, 2.0)], [(2.4, 2.75), (3.0, 2.2), (4.2, 1.95), (5.2, 2.0), (6.8, 1.75)]):
        f.slab("Blue", [(s0 + p, z + q - 0.05), (s0 + p1, z + q1 - 0.05), (s0 + p1, z + q1 + 0.05), (s0 + p, z + q + 0.05)], 0.14, 0.17)
    disc(f, "Red", s0 + 2.75, z + 2.5, 0.11, 0.19, 8)
    for i, col in enumerate(("Portrait2", "Portrait1")):
        picture(back, s0 + 9.4 + i * 2.7, z + 1.8, 1.6, 2.2, col)
        disc(back, "Skin", s0 + 9.4 + i * 2.7, z + 3.3, 0.26, 0.13, 8)
    window(back, s0 + 14.2, 1.1, z + 1.5, z + 3.6, "White", "Sky", 8, 0, 0.14, 0.1, "White")
    x, y = cx - 4.9, 5.2  # the Venus of Moravany
    case(b, x, y, z)
    lathe(b, "Ivory", x, y, [(0.05, z + 0.95), (0.08, z + 1.1), (0.16, z + 1.25), (0.1, z + 1.36), (0.13, z + 1.46), (0.05, z + 1.55)], 8)
    x, y = cx - 1.6, 7.6  # Celtic silver coins
    case(b, x, y, z, 1.6, 1.5, 0.9)
    for i in range(12):
        q = (x - 0.6 + (i % 6) * 0.24, y - 0.2 + (i // 6) * 0.4)
        b.cyl("Pipe", *q, 0.08, z + 0.95, z + 0.99, n=8)
    x, y = cx + 1.9, 4.6  # a Bronze Age pot
    case(b, x, y, z)
    lathe(b, "Clay", x, y, [(0.1, z + 0.95), (0.27, z + 1.18), (0.2, z + 1.38), (0.13, z + 1.44), (0.19, z + 1.55)], 10)
    x, y = cx + 5.0, 6.6  # a Roman stone with letters
    b.box("Plinth", x - 0.8, x + 0.8, y - 0.5, y + 0.5, z, z + 0.3)
    b.box("Rock3", x - 0.55, x + 0.55, y - 0.25, y + 0.25, z + 0.3, z + 2.0)
    b.box("Rock3", x - 0.65, x + 0.65, y - 0.32, y + 0.32, z + 2.0, z + 2.2)
    g = Wall(b, (x - 0.55, y - 0.25), (x + 0.55, y - 0.25))
    for j in range(4):
        g.rect("Beam", 0.15, 0.95 - 0.12 * (j % 2), z + 1.6 - j * 0.28, z + 1.68 - j * 0.28, 0, 0.012)
    for x in (cx - 3.2, cx + 3.4):
        b.box("Oak3", x - 0.9, x + 0.9, 2.0, 2.5, z + 0.38, z + 0.48)
        for k in (-0.75, 0.75):
            b.box("Iron", x + k - 0.05, x + k + 0.05, 2.05, 2.45, z, z + 0.38)
    for x, y, robe in ((cx - 5.9, 3.7, "Blue"), (cx - 0.6, 5.6, "Red"), (cx + 0.6, 5.9, "Green")):
        person(b, x, y, z, robe)
    for x, y, robe in ((-15.8, 9.3, "Black"), (cx - 5.6, 4.4, "Green"), (cx - 2.4, 4.6, "Red")):
        person(b, x, y, 0, robe)


CASTLE = mats(
    Wall="e6e1d5", White="f7f4ec", Gold=("d9a63a", 0.12, 0.35, 0.4), Stone="b8ad98", Marble="d8cfc0", Cream="efe5cd", Carpet="8f1c24",
    Mirror=("b9ccd6", 0.22, 0.1, 0.3), Oak="9a6b42", Oak2="8a5d38", Oak3="5a3820", Beam="6e4a2c", Red="a92330", Blue="2d4f9e", Green="2f5d43",
    Black="1b1a1c", Iron="55595c", Steel=("a7aeb3", 0, 0.35, 0.7), Pipe=("c9ced1", 0.05, 0.3, 0.5), Skin="d8ad8a", Crystal=("e8f1f5", 0.35), Flame=("ffd27a", 1.0),
    Lamp=("fff0c8", 0.9), Plinth="d9d4c8", Slab="8d8676", Slab2="7d7768", Rock1="a39a86", Rock2="958c78", Rock3="b3a994", Jewel=("c4163a", 0.3), Pearl="f3efe6",
    Portrait1="3d2f2a", Portrait2="4a3a2a", Portrait3="2f3a44", Map="e6d6ae", MapLand="b8a36a", Ivory="e9dcc0", Clay="a4582f", Sky=("cfe3ef", 0.5),
)


# ------------------------------------------------------------------------------ the cathedral
def rib(b, mat, a, c, rise, r=0.13, n=8):
    """A stone rib from one capital to another, lifted in a pointed curve."""
    A, C = Vector(a), Vector(c)
    side = Vector((-(C - A).y, (C - A).x, 0)).normalized() * r
    at = lambda t: A.lerp(C, t) + Vector((0, 0, rise * math.sin(pi * t) ** 0.72))
    P = [at(i / n) for i in range(n + 1)]
    low = Vector((0, 0, 2.2 * r))
    for p, q in zip(P, P[1:]):
        b.solid(mat, [tuple(v) for v in (p - side, p + side, q + side, q - side, p - side + low, p + side + low, q + side + low, q - side + low)],
                [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2)], False)


def pillar(b, x, y, top, stub=False, r=0.72):
    h = 1.0 if stub else top
    b.cyl("Stone", x, y, r + 0.25, 0, 0.5, r + 0.1, 8, pi / 8)
    b.cyl("Pale", x, y, r, 0.5, h, r, 8, pi / 8)
    for k in range(4):
        t = pi / 4 + k * pi / 2
        b.cyl("Pale", x + r * math.cos(t), y + r * math.sin(t), 0.2, 0.5, h, n=6)
    if stub:
        b.cyl("Cut", x, y, r - 0.02, h, h + 0.02, n=8, ph=pi / 8)
    else:
        b.cyl("Stone", x, y, r + 0.05, h, h + 0.45, r + 0.35, 8, pi / 8)


def bench(b, x, y0, y1, z=0):
    b.box("Oak", x - 0.2, x + 0.25, y0, y1, z + 0.4, z + 0.48)
    b.box("Oak", x - 0.28, x - 0.2, y0, y1, z, z + 0.95)
    for y in (y0, y1 - 0.08):
        b.box("Oak2", x - 0.32, x + 0.3, y, y + 0.08, z, z + 1.0)


def saint(b, x, y, z, high, robe):
    person(b, x, y, z, robe, "Skin", high)
    b.cyl("Gold", x, y + high * 0.05, high * 0.13, z + high * 0.9, z + high * 0.91, n=8)


PANES = ("PaneBlue", "PaneRed", "PaneGold", "PaneGreen", "PaneBlue", "PaneWhite", "PaneRed")


def martin_in(b):
    """West is -x. Nave and aisles 22.9 m wide under one height, then the long, narrower choir."""
    W, E, HALF, ARC = -26.0, 13.5, 11.4, 4.3
    CH, CE, CW = 13.5, 34.5, 5.2  # the choir: start, start of its polygon, half its width
    SPRING, TOP, UP = 9.6, 15.2, 0.75
    b.box("Base", W - 0.8, E, -HALF - 0.8, HALF + 0.8, -0.7, -0.02)
    floor(b, W, E, -HALF, HALF, 0.0, "Slab", "Slab2", 1.9)
    b.box("Runner", W + 1, CH - 2.6, -0.9, 0.9, 0.0, 0.02)
    P = (E - W) / 5
    X = [W + P * i for i in range(6)]

    # ---- the north wall with its tall windows, and the arcade in front of it
    north = Wall(b, (W, HALF), (E, HALF))
    north.rect("Wall", 0, north.len, 0, TOP, -0.9, 0)
    north.rect("Stone", 0, north.len, 2.55, 2.75, 0, 0.14)
    for i in range(5):
        s = (i + 0.5) * P
        if i in (1, 2, 3):
            window(north, s, 2.3, 4.2, 10.0, "Stone", "PaneWhite", 8, 0.9, 0.24, 0.2, None, PANES, 15)
            north.rect("Stone", s - 0.07, s + 0.07, 4.2, 11.4, 0, 0.12)
        if i == 4:  # the altar of Calvary
            north.rect("Marble", s - 1.5, s + 1.5, 0, 1.1, 0, 1.1)
            north.slab("Oak2", [(s - 1.6, 1.1), (s + 1.6, 1.1), (s + 1.6, 5.2), (s, 7.6), (s - 1.6, 5.2)], 0, 0.35)
            north.slab("Gold", [(s - 1.3, 1.5), (s + 1.3, 1.5), (s + 1.3, 5.0), (s, 6.9), (s - 1.3, 5.0)], 0.35, 0.4)
            north.rect("Oak2", s - 0.08, s + 0.08, 1.7, 6.0, 0.4, 0.55)
            north.rect("Oak2", s - 0.8, s + 0.8, 4.6, 4.76, 0.4, 0.55)
            north.rect("Skin", s - 0.12, s + 0.12, 3.2, 4.9, 0.55, 0.68)
            north.rect("Skin", s - 0.65, s + 0.65, 4.62, 4.74, 0.55, 0.62)
            for q in (s - 0.95, s + 0.95):
                saint(b, *north.p(q, 0, 0.7)[:2], 1.5, 1.7, "PaneBlue" if q < s else "Red2")
        if i == 0:  # the door to the north porch
            L = arc(s, 2.4, 3.0, 10, 0.75)
            sheet(north, "Oak2", [(s - 1.2, 0), (s + 1.2, 0), *L[::-1]], 0.03)
            arch_ring(north, "Stone", L, 0.35, 0, 0.3)
            for q in (s - 1.55, s + 1.2):
                north.rect("Stone", q, q + 0.35, 0, 3.0, 0, 0.3)
    for i, x in enumerate(X):
        end = i in (0, 5)
        if not end:
            pillar(b, x, ARC, SPRING)
            pillar(b, x, -ARC, SPRING, True)
        north.rect("Pale", x - W - 0.25, x - W + 0.25, 2.75, SPRING, 0, 0.4)
        b.cone("Stone", [(*p, SPRING) for p in b.ngon(6, 0.42, x, HALF - 0.2)], (x, HALF - 0.05, SPRING - 0.9))
    arcade = Wall(b, (W, ARC), (E, ARC))
    for i in range(5):
        arch_ring(arcade, "Pale", arc((i + 0.5) * P, P - 1.5, SPRING + 0.4, 12, 0.62), 0.5, -0.4, 0.4, True)
    # The vault: only its ribs are left, over the north aisle and half the nave.
    for i in range(5):
        x0, x1, xm = X[i], X[i + 1], (X[i] + X[i + 1]) / 2
        z = SPRING + 0.45
        A, B, C, D = (x0, ARC, z), (x1, ARC, z), (x0, HALF - 0.3, z), (x1, HALF - 0.3, z)
        rib(b, "Pale", A, D, 5.0)
        rib(b, "Pale", B, C, 5.0)
        rib(b, "Pale", C, D, 4.4, 0.1)
        if i:
            rib(b, "Pale", A, C, 4.6, 0.18)
    # ---- west: the organ of 2010 on its gallery
    west = Wall(b, (W, -HALF), (W, HALF))
    west.rect("Wall", 0, west.len, 0, 1.0, -0.8, 0)
    west.rect("Wall", HALF, west.len, 1.0, TOP, -0.8, 0)
    b.box("Pale", W, W + 4.0, 0.2, HALF, 5.2, 5.6)
    b.box("Pale", W + 3.8, W + 4.0, 0.2, HALF, 5.6, 6.6)
    for y in (0.6, ARC, 8.0):
        b.cyl("Pale", W + 3.6, y, 0.25, 0, 5.2, n=8)
    org = Wall(b, (W + 1.4, 1.0), (W + 1.4, 10.4))
    org.rect("Oak", 0, 9.4, 5.6, 7.4, -1.2, 0)
    for k, (s0, s1, hi, lo) in enumerate(((0.2, 2.4, 13.4, 11.4), (2.7, 6.7, 12.2, 10.2), (7.0, 9.2, 13.4, 11.4))):
        pipes(org, "Pipe", s0, s1, 7.4, 9 if k != 1 else 13, hi, lo, 0.35)
        for q in (s0 - 0.15, s1):
            org.rect("Oak", q, q + 0.15, 7.4, hi + 0.3, -1.0, 0.45)
        org.rect("Oak", s0 - 0.15, s1 + 0.15, hi + 0.2, hi + 0.45, -1.0, 0.5)
    # ---- south: cut low, with the way out
    door = X[1] + P / 2
    for a, c in ((W - 0.8, door - 1.7), (door + 1.7, E + 0.8)):
        b.box("Wall", a, c, -HALF - 0.8, -HALF, -0.7, 0.9)
        b.box("Cut", a, c, -HALF - 0.8, -HALF, 0.9, 0.93)
    b.doorway(door, -HALF - 0.4, "u", 2.6, 4.3, pointed=True)
    # ---- the arch to the choir and the walls beside it
    f = Wall(b, (CH, HALF), (CH, -HALF))
    L = arc(HALF, CW * 2 - 1.2, 9.0, 16, 0.75)
    f.rect("Wall", 0, HALF - CW + 0.6, 0, TOP, -0.8, 0)
    f.rect("Wall", HALF + CW - 0.6, 2 * HALF, 0, 2.2, -0.8, 0)
    f.rect("Cut", HALF + CW - 0.6, 2 * HALF, 2.2, 2.23, -0.8, 0)
    b.box("Pale", CH, CH + 0.8, -CW + 0.0, -CW + 0.6, 0, 9.0)
    arch_ring(f, "Stone", L, 0.6, -0.7, 0.15, True)
    # ---- red marble steps and the altar for the people
    for i in range(4):
        b.box("RedMarble" if i % 2 == 0 else "RedMarble2", CH - 2.4 + i * 0.45, CH + 0.4, -CW - 1.0 + i * 0.1, CW + 1.0 - i * 0.1, i * UP / 4, (i + 1) * UP / 4)
    floor(b, CH, CE, -CW, CW, UP + 0.01, "Slab", "RedMarble", 1.3)
    b.box("Base", CH, CE + 5.2, -CW - 0.8, CW + 0.8, -0.7, UP - 0.01)
    b.box("White", CH + 1.6, CH + 2.7, -1.3, 1.3, UP, UP + 1.0)
    b.box("White", CH + 1.5, CH + 2.8, -1.45, 1.45, UP + 1.0, UP + 1.1)
    b.box("Gold", CH + 1.57, CH + 1.6, -0.35, 0.35, UP + 0.25, UP + 0.8)
    for y in (-1.2, 1.2):
        candle(b, CH + 2.1, y, UP + 1.1, 0.6)
    b.box("Oak2", CH - 0.2, CH + 0.3, -3.4, -2.8, UP, UP + 1.15)
    # ---- the choir: stalls, the choir organ, the list of the crowned, windows
    cn = Wall(b, (CH + 0.8, CW), (CE, CW))
    cn.rect("Wall", 0, cn.len, UP, 17.0, -0.9, 0)
    for i in range(4):
        s = 2.6 + i * 5.0
        if i != 1:
            window(cn, s, 1.9, 7.4, 12.2, "Stone", "PaneWhite", 8, 0.9, 0.22, 0.18, None, PANES, 13)
            cn.rect("Stone", s - 0.06, s + 0.06, 7.4, 13.6, 0, 0.12)
        cn.rect("Pale", s + 2.3, s + 2.7, 5.0, 11.2, 0, 0.35)
    s = 7.6
    cn.rect("Oak", s - 1.9, s + 1.9, 5.0, 7.0, 0, 0.9)
    pipes(cn, "Pipe", s - 1.7, s + 1.7, 7.0, 13, 11.2, 9.4, 0.7)
    for q in (s - 1.95, s + 1.75):
        cn.rect("Oak", q, q + 0.2, 7.0, 10.4, 0, 0.8)
        cn.slab("Gold", [(q - 0.1, 10.4), (q + 0.3, 10.4), (q + 0.1, 11.8)], 0, 0.7)
    cn.rect("Gold", 14.6, 17.4, 4.6, 6.9, 0, 0.12)
    sheet(cn, "Cream", [(14.75, 4.75), (17.25, 4.75), (17.25, 6.75), (14.75, 6.75)], 0.13)
    for j in range(6):
        for q0, q1 in ((14.9, 15.9), (16.1, 17.1)):
            sheet(cn, "Ink", [(q0, 4.95 + j * 0.28), (q1 - 0.1 * (j % 3), 4.95 + j * 0.28), (q1 - 0.1 * (j % 3), 5.04 + j * 0.28), (q0, 5.04 + j * 0.28)], 0.14)
    for k in (1, -1):
        y = k * (CW - 0.55)
        x0, x1 = CH + 3.6, CE - 3.5
        n = 12
        b.box("Oak2", x0, x1, *sorted((y, y - k * 0.6)), UP, UP + 0.5)
        if k > 0:
            b.box("Oak2", x0, x1, y + 0.2, y + 0.5, UP, UP + 3.2)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            b.box("Oak", x - 0.05, x + 0.05, *sorted((y + k * 0.3, y - k * 0.6)), UP, UP + (3.2 if k > 0 else 1.1))
            if k > 0 and i < n:
                q = x + (x1 - x0) / n / 2
                b.solid("Oak", [(q - 0.7, y + 0.1, UP + 3.2), (q + 0.7, y + 0.1, UP + 3.2), (q, y + 0.1, UP + 4.5)], [(0, 1, 2)], False)
                b.cone("Gold", [(*p, UP + 4.4) for p in b.ngon(4, 0.09, q, y + 0.1)], (q, y + 0.1, UP + 4.9))
        b.box("Oak", x0, x1, *sorted((y - k * 1.3, y - k * 1.4)), UP, UP + 1.0)
    # ---- the polygon behind the high altar
    R = CW / math.cos(pi / 8) * 1.0
    ring = [(CE + R * math.sin(t) * 0.92, R * math.cos(t)) for t in [pi / 8 + j * pi / 4 for j in range(4)]]
    ring = [(CE, CW), *ring, (CE, -CW)]
    b.solid("Slab", [(*p, UP + 0.005) for p in ring[::-1]], [tuple(range(len(ring)))], False)
    for j, (p, q) in enumerate(zip(ring, ring[1:])):
        g = Wall(b, p, q)
        if g.len < 0.4:
            continue
        low = j == len(ring) - 2
        g.rect("Wall", -0.1, g.len + 0.1, UP, 1.7 if low else 17.0, -0.8, 0)
        if g.len > 2.5 and not low and q[1] > -CW + 0.4:
            window(g, g.len / 2, 2.0, 6.0, 12.4, "Stone", "PaneWhite", 8, 0.9, 0.2, 0.18, None, PANES, 15)
            g.rect("Stone", g.len / 2 - 0.06, g.len / 2 + 0.06, 6.0, 13.8, 0, 0.12)
    top = (CE - 0.6, 0, 0)
    for p in ring[1:-1]:
        if p[1] > -1:
            b.cyl("Pale", p[0] - 0.15, p[1] * 0.97, 0.16, UP, 11.6, n=6)
    step = 5.0
    for i in range(4):  # the star-shaped net of the choir's ribs, its north half
        x0, x1 = CH + 0.8 + i * step, CH + 0.8 + (i + 1) * step
        z = 11.4
        for a, c, h in (((x0, CW - 0.2, z), ((x0 + x1) / 2, 0, z + 5.6), 1.2), ((x1, CW - 0.2, z), ((x0 + x1) / 2, 0, z + 5.6), 1.2),
                        ((x0, CW - 0.2, z), (x1, 0, z + 5.6), 1.0), ((x1, CW - 0.2, z), (x0, 0, z + 5.6), 1.0)):
            rib(b, "Pale", a, c, h, 0.09, 6)
        for q in (x0, (x0 + x1) / 2):
            b.cyl("Gold", q, 0, 0.32, z + 5.5, z + 5.62, n=8)
        rib(b, "Pale", (x0, 0, z + 5.6), (x1, 0, z + 5.6), 0.001, 0.1, 1)
    # ---- the neo-Gothic high altar of 1866-67, with its six saints
    ax, z = CE + 1.4, UP
    for i in range(3):
        b.box("RedMarble", ax - 2.6 + i * 0.5, ax + 1.0, -3.2 + i * 0.3, 3.2 - i * 0.3, z + i * 0.17, z + (i + 1) * 0.17)
    z += 0.51
    b.box("White", ax - 1.0, ax, -1.7, 1.7, z, z + 1.05)
    b.box("White", ax - 1.1, ax, -1.85, 1.85, z + 1.05, z + 1.15)
    g = Wall(b, (ax, 2.9), (ax, -2.9))
    m = g.len / 2
    g.rect("Oak", 0, g.len, z, z + 2.0, -0.5, 0)
    g.rect("GoldDark", 0.1, g.len - 0.1, z + 2.0, z + 5.6, -0.35, 0)
    for q, w, high in ((m, 1.5, 10.6), (m - 1.55, 1.2, 8.6), (m + 1.55, 1.2, 8.6), (m - 2.5, 0.6, 7.6), (m + 2.5, 0.6, 7.6)):
        L = arc(q, w - 0.24, z + 4.3, 8, 0.95)
        sheet(g, "PaneBlue2", [(q - w / 2 + 0.12, z + 2.2), (q + w / 2 - 0.12, z + 2.2), *L[::-1]], 0.02)
        arch_ring(g, "Gold", L, 0.12, 0, 0.3)
        g.slab("Gold", [(q - w / 2, z + 5.2), (q + w / 2, z + 5.2), (q, z + high - 2.4)], -0.1, 0.24)
        b.cone("Gold", [(*p, z + high - 2.6) for p in b.ngon(4, 0.18, *g.p(q, 0, 0.05)[:2])], (*g.p(q, 0, 0.05)[:2], z + high - 0.6))
        b.box("Gold", ax - 0.1, ax, m - q - 0.03, m - q + 0.03, z + high - 0.7, z + high - 0.1)
        b.box("Gold", ax - 0.1, ax, m - q - 0.16, m - q + 0.16, z + high - 0.4, z + high - 0.34)
    for q in (0.02, m - 2.18, m - 0.86, m + 0.86, m + 2.18, g.len - 0.02):
        g.rect("Gold", q - 0.08, q + 0.08, z + 2.0, z + 6.0, 0, 0.34)
        b.cone("Gold", [(*p, z + 6.0) for p in b.ngon(4, 0.15, *g.p(q, 0, 0.17)[:2])], (*g.p(q, 0, 0.17)[:2], z + 7.2))
    for q, robe in zip((m - 2.5, m - 1.8, m - 1.25, m + 1.25, m + 1.8, m + 2.5), ("Red2", "Gold", "PaneBlue", "Green", "White", "Red2")):
        saint(b, *g.p(q, 0, 0.25)[:2], z + 2.3, 1.55, robe)
    g.rect("Gold", m - 0.45, m + 0.45, z + 1.15, z + 2.9, 0, 0.5)
    for q in (-1.5, -1.0, 1.0, 1.5):
        candle(b, ax - 0.35, q, z + 1.15, 1.0)
    # ---- Donner's Saint Martin and the beggar, by the front wall of the south aisle
    x, y = CH - 3.3, -8.0
    b.box("Marble", x - 1.7, x + 1.7, y - 1.0, y + 1.0, 0, 0.35)
    b.box("Marble", x - 1.4, x + 1.4, y - 0.75, y + 0.75, 0.35, 1.7)
    b.box("Marble", x - 1.6, x + 1.6, y - 0.9, y + 0.9, 1.7, 1.9)
    horse(b, x + 0.1, y, 1.9)
    # ---- the font of 1409, the pulpit, benches, chandeliers, visitors
    x, y = CH - 6.8, -8.8
    b.cyl("Stone", x, y, 1.1, 0, 0.2, n=8)
    lathe(b, "Bronze", x, y, [(0.45, 0.2), (0.2, 0.5), (0.25, 0.75), (0.68, 1.15), (0.7, 1.4)], 10)
    lathe(b, "Bronze", x, y, [(0.72, 1.4), (0.5, 1.8), (0.14, 2.5), (0.02, 3.1)], 8)
    x, y = X[3], ARC - 1.35  # the pulpit on a north pillar, with its canopy
    lathe(b, "Pale", x, y, [(0.3, 0), (0.18, 0.4), (0.2, 1.5), (0.85, 2.1)], 8)
    b.cyl("Pale", x, y, 0.85, 2.1, 3.2, 0.85, 8, pi / 8)
    for k in range(8):
        t = k * pi / 4 - pi / 2
        b.box("Gold", x + 0.8 * math.cos(t) - 0.12, x + 0.8 * math.cos(t) + 0.12, y + 0.8 * math.sin(t) - 0.12, y + 0.8 * math.sin(t) + 0.12, 2.35, 2.95)
    lathe(b, "Oak", x, y, [(1.0, 5.0), (1.0, 5.25), (0.6, 5.9), (0.12, 7.6), (0.02, 8.3)], 8)
    for r in range(20):
        x = X[0] + 6.2 + r * 1.2
        if x > CH - 4.0:
            break
        for y0, y1 in ((1.15, ARC - 1.1), (-ARC + 1.1, -1.15)):
            if not (y0 > 0 and abs(x - X[3]) < 1.3):
                bench(b, x, y0, y1)
        if abs(x - door) > 2.2:
            bench(b, x, ARC + 1.4, HALF - 1.6)
            if x < CH - 9:
                bench(b, x, -HALF + 1.6, -ARC - 1.4)
    for x in (X[1] + P / 2, X[2] + P / 2, X[3] + P / 2):
        chandelier(b, x, 0, 6.6, 1.1, 0.4, 8)
        b.cyl("Iron", x, 0, 0.02, 7.0, 13.6, n=4)
    for x, y, robe in ((W + 3.2, -1.2, "Red2"), (W + 4.0, 0.5, "PaneBlue2"), (CH - 5.0, -7.0, "Green"), (CH - 5.4, -6.2, "Ink"), (door + 0.7, -9.0, "Oak")):
        person(b, x, y, 0, robe)
    person(b, CH + 3.3, 0, UP, "White")


def horse(b, x, y, z):
    """Martin turns on his rearing horse and cuts his cloak; the beggar sits below. Head to the west."""
    M_ = "Lead"
    leg = lambda x0, z0, x1, z1, yy, r=0.09: b.solid(M_, [(x0 - r, yy - r, z0), (x0 + r, yy - r, z0), (x0 + r, yy + r, z0), (x0 - r, yy + r, z0), (x1 - r, yy - r, z1), (x1 + r, yy - r, z1), (x1 + r, yy + r, z1), (x1 - r, yy + r, z1)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for yy in (-0.22, 0.22):
        leg(x + 0.75, z, x + 0.95, z + 0.55, y + yy)
        leg(x + 0.95, z + 0.55, x + 0.7, z + 1.1, y + yy, 0.13)
    leg(x - 0.85, z, x - 0.7, z + 1.4, y + 0.22)
    leg(x - 1.2, z + 1.0, x - 0.75, z + 1.45, y - 0.22)
    leg(x - 1.1, z + 0.65, x - 1.2, z + 1.0, y - 0.22, 0.07)
    rings = [(x + 1.0, z + 1.15, 0.28), (x + 0.7, z + 1.25, 0.42), (x + 0.1, z + 1.4, 0.4), (x - 0.5, z + 1.6, 0.43), (x - 0.85, z + 1.85, 0.32), (x - 1.15, z + 2.35, 0.2), (x - 1.3, z + 2.6, 0.17)]
    loops = [[(cx, y + r * 0.8 * math.cos(t), cz + r * math.sin(t)) for t in [2 * pi * k / 8 for k in range(8)]] for cx, cz, r in rings]
    b.solid(M_, [p for L in loops for p in L], [(i * 8 + k, i * 8 + (k + 1) % 8, i * 8 + 8 + (k + 1) % 8, i * 8 + 8 + k) for i in range(len(loops) - 1) for k in range(8)] + [tuple(range(8)), tuple(range(len(loops) * 8 - 8, len(loops) * 8))])
    leg(x - 1.75, z + 2.25, x - 1.3, z + 2.6, y, 0.13)
    leg(x + 1.05, z + 0.5, x + 1.2, z + 1.25, y, 0.08)
    b.cyl(M_, x - 0.05, y, 0.26, z + 1.7, z + 2.4, 0.3, 8)
    for yy in (-0.42, 0.42):
        leg(x - 0.25, z + 0.95, x - 0.05, z + 1.75, y + yy, 0.11)
    lathe(b, M_, x - 0.05, y, [(0.09, z + 2.4), (0.16, z + 2.6), (0.17, z + 2.72), (0.03, z + 2.95)], 8)
    cloak = [(x + 0.2, y - 0.3, z + 2.35), (x + 0.2, y + 0.3, z + 2.35), (x + 1.35, y + 0.4, z + 1.55), (x + 1.45, y - 0.5, z + 1.35)]
    b.quad(M_, cloak)
    b.quad(M_, cloak[::-1])
    leg(x + 0.1, z + 2.25, x + 0.75, z + 2.35, y - 0.35, 0.07)
    b.cyl(M_, x + 1.15, y - 0.55, 0.3, z, z + 0.45, 0.2, 8)
    b.cyl(M_, x + 1.15, y - 0.55, 0.2, z + 0.45, z + 0.8, 0.14, 8)
    lathe(b, M_, x + 1.15, y - 0.55, [(0.07, z + 0.8), (0.14, z + 0.95), (0.03, z + 1.12)], 8)


MARTIN = mats(
    Wall="e9e2d0", Pale="d6cab0", Stone="b8a98a", Cut="8d8574", Base="8d8574", Slab="c2b8a4", Slab2="aea38d", Runner="8f2a2a", RedMarble="9a4038", RedMarble2="86352f",
    White="f4f0e6", Cream="efe5cd", Oak="7a4d2b", Oak2="583519", Gold=("d9a63a", 0.15, 0.35, 0.4), GoldDark="8a6426", Marble="a9635a", Pipe=("c3cacd", 0.05, 0.3, 0.5),
    Skin="d8ad8a", Red2="9c2430", Green="3b6b48", Ink="3a302a", Iron="3a3d40", Bronze="8a6a35", Lead=("8d9599", 0, 0.45, 0.4), Crystal=("f2e6c4", 0.4), Flame=("ffd27a", 1.0),
    PaneBlue=("2f62c8", 0.55), PaneBlue2="27407c", PaneRed=("c4283a", 0.55), PaneGold=("eab03a", 0.55), PaneGreen=("2f9a5a", 0.5), PaneWhite=("e6ecd8", 0.5),
)


# ------------------------------------------------------------------------------ reduta and the museum
def arched_mirror(f, s, w, z0, spring, d=0.12, frame="Gold", t=0.15):
    """A tall arched mirror on a wall plane."""
    L = arc(s, w, spring, 12)
    sheet(f, "Mirror", [(s - w / 2, z0), (s + w / 2, z0), *L[::-1]], d)
    arch_ring(f, frame, L, t, max(0.0, d - 0.06), d + 0.06)
    f.rect(frame, s - w / 2 - t, s - w / 2, z0 - t, spring, 0, d + 0.06)
    f.rect(frame, s + w / 2, s + w / 2 + t, z0 - t, spring, 0, d + 0.06)
    f.rect(frame, s - w / 2 - t, s + w / 2 + t, z0 - t, z0, 0, d + 0.08)
    gilt(f, s - w / 2 + 0.12, s + w / 2 - 0.12, z0 + 0.12, spring - 0.04, d + 0.006, 0.045)


def grand_piano(b, px, py, pz):
    """A concert grand with its keyboard to the west (-x)."""
    shape = [(-0.9, -0.75), (0.3, -0.75), (1.2, -0.5), (1.5, 0), (1.0, 0.35), (0.4, 0.5), (-0.1, 0.75), (-0.9, 0.75)]
    b.prism("Black", [(px + x, py + y) for x, y in shape], pz + 0.65, pz + 0.98)
    b.box("White", px - 1.1, px - 0.9, py - 0.7, py + 0.7, pz + 0.66, pz + 0.76)
    b.solid("Black", [(px - 0.9, py + 0.75, pz + 1.0), (px - 0.1, py + 0.75, pz + 1.0), (px + 1.2, py + 0.5, pz + 1.0), (px + 1.0, py - 0.1, pz + 1.9), (px - 0.9, py - 0.1, pz + 2.0)], [(0, 1, 2, 3, 4)], True)
    for q in ((px - 0.7, py - 0.55), (px - 0.7, py + 0.55), (px + 1.1, py)):
        b.cyl("Black", *q, 0.06, pz, pz + 0.65, n=6)
    b.box("Black", px - 1.75, px - 1.4, py - 0.35, py + 0.35, pz + 0.4, pz + 0.5)
    for q in (py - 0.45, py - 0.15, py + 0.15, py + 0.45):
        b.box("Black", px - 0.34, px - 0.29, q - 0.02, q + 0.02, pz + 0.09, pz + 0.4)
    b.box("Gold", px - 0.62, px - 0.57, py - 0.55, py + 0.55, pz + 0.09, pz + 0.13)


def harp(b, x, y, z):
    """A gilded concert harp: pedestal, pillar, curved neck and strings."""
    b.box("Gold", x - 0.36, x + 0.66, y - 0.2, y + 0.2, z, z + 0.09)
    b.box("Oak3", x - 0.26, x + 0.56, y - 0.14, y + 0.14, z + 0.09, z + 0.2)
    lathe(b, "Gold", x - 0.3, y, [(0.08, z), (0.055, z + 0.5), (0.075, z + 1.3), (0.115, z + 1.72), (0.06, z + 1.96)], 6)
    b.solid("Gold", [(x - 0.34, y - 0.06, z + 1.78), (x - 0.28, y - 0.06, z + 1.9), (x + 0.55, y - 0.06, z + 1.66), (x + 0.62, y - 0.06, z + 1.56),
                     (x - 0.34, y + 0.06, z + 1.78), (x - 0.28, y + 0.06, z + 1.9), (x + 0.55, y + 0.06, z + 1.66), (x + 0.62, y + 0.06, z + 1.56)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], True)
    for k in range(8):
        q = x - 0.12 + k * 0.088
        b.box("Steel", q - 0.007, q + 0.007, y - 0.007, y + 0.007, z + 0.2, z + 1.76 - k * 0.021)


def music_stand(b, x, y, z):
    b.cyl("Iron", x, y, 0.025, z + 0.05, z + 1.06, n=5)
    b.box("Iron", x - 0.14, x + 0.14, y - 0.14, y + 0.14, z, z + 0.05)
    b.box("Iron", x - 0.28, x + 0.28, y - 0.025, y + 0.025, z + 1.02, z + 1.34)
    b.box("Paper", x - 0.24, x + 0.24, y - 0.045, y - 0.025, z + 1.06, z + 1.3)


def plant(b, x, y, z, h=1.5, pot="White"):
    """A bay tree in a pot."""
    lathe(b, pot, x, y, [(0.26, z), (0.3, z + 0.1), (0.3, z + 0.42), (0.36, z + 0.5)], 8)
    b.cyl("Oak3", x, y, 0.045, z + 0.5, z + h * 0.55, n=5)
    lathe(b, "Green2", x, y, [(0.12, z + h * 0.45), (0.42, z + h * 0.62), (0.2, z + h * 0.78), (0.36, z + h * 0.9), (0.14, z + h), (0.02, z + h * 1.04)], 7)


RED_PANES = ("PaneBlue", "PaneRed", "PaneGold", "PaneGreen", "PaneBlue", "PaneWhite", "PaneRed")
def reduta_in(b):
    """The Reduta concert hall: parquet, red velvet seats, the stage and the gilded Rieger-Kloss organ."""
    W, D, TOP, SIDE = 13.0, 22.0, 17.6, 10.8
    b.box("Base", -W - 0.6, W + 0.6, -0.8, D + 0.6, -0.8, -0.02)
    floor(b, -W, W, 0, D, 0.0, "Oak", "Oak2", 1.4)
    for x in (-W - 0.5, W):
        b.box("Wall", x, x + 0.5, 0, D, 0, SIDE)

    # ---- the back wall: the organ in its arched recess, between stained-glass windows and mirrors
    back = Wall(b, (-W, D), (W, D))
    back.rect("Wall", 0, back.len, 0, TOP, -0.6, 0)
    back.rect("White", 0, back.len, 0, 1.3, 0, 0.14)
    back.rect("Gold", 0, back.len, 1.3, 1.4, 0, 0.17)
    m = W
    ab = arc(m, 9.6, 12.6, 16)
    sheet(back, "Recess", [(m - 4.8, 1.4), (m + 4.8, 1.4), *ab[::-1]], 0.04)
    arch_ring(back, "Gold", ab, 0.34, 0, 0.22)
    for k in (-1, 1):
        s = m + k * 5.28
        back.rect("White", s - 0.36, s + 0.36, 0, 14.2, 0, 0.34)
        gilt(back, s - 0.2, s + 0.2, 1.6, 13.6, 0.35, 0.06)
        back.rect("Gold", s - 0.46, s + 0.46, 14.05, 14.38, 0, 0.44)
        rocaille(back, s, 15.0, 0.56, 0.42)
    for a, c in ((0.0, m - 5.7), (m + 5.7, back.len)):
        back.rect("White", a, c, 11.0, 11.55, 0, 0.3)
        back.rect("Gold", a, c, 11.55, 11.67, 0, 0.36)
    for k in (-1, 1):
        s = m + k * 9.45
        window(back, s, 2.2, 4.3, 9.4, "Gold", "PaneWhite", 10, 0, 0.26, 0.12, None, RED_PANES, 12)
        disc(back, "Gold", s, 10.72, 0.16, 0.14, 8)
        arched_mirror(back, m + k * 11.95, 1.3, 1.9, 5.6, 0.12)
        rocaille(back, m + k * 11.95, 6.72, 0.5, 0.34)
    # the organ: white and gold case, gilded pipes in three towers
    ob = 6.15
    back.rect("White", m - 4.98, m + 4.98, ob, ob + 1.15, 0, 1.0)
    back.rect("Gold", m - 4.98, m + 4.98, ob + 1.15, ob + 1.28, 0, 1.06)
    for sx in (-3.56, 0.0, 3.56):
        gilt(back, m + sx - 0.9, m + sx + 0.9, ob + 0.24, ob + 0.9, 1.06, 0.06)
    for a, c, hi, lo, n in ((-4.5, -2.5, 13.9, 10.8, 8), (-1.8, 1.8, 15.75, 12.9, 11), (2.5, 4.5, 13.9, 10.8, 8)):
        pipes(back, "PipeGilt", m + a, m + c, ob + 1.3, n, hi, lo, 0.82)
        back.rect("White", m + a - 0.16, m + c + 0.16, hi + 0.05, hi + 0.42, 0, 1.02)
        back.rect("Gold", m + a - 0.16, m + c + 0.16, hi + 0.42, hi + 0.53, 0, 1.1)
        back.rect("Gold", m + a - 0.02, m + c + 0.02, ob + 1.3, ob + 1.42, 0, 0.92)
        px, py, _ = back.p(m + (a + c) / 2, hi + 0.53, 0.5)
        b.cone("Gold", [(px + 0.13 * math.cos(2 * pi * j / 4), py, hi + 0.53) for j in range(4)], (px, py, hi + 1.08))
    for a, c in ((-4.98, -4.5), (-2.5, -1.8), (1.8, 2.5), (4.5, 4.98)):
        back.rect("White", m + a, m + c, ob + 1.28, 14.2, 0, 1.08)
        gilt(back, m + a + 0.09, m + c - 0.09, ob + 1.55, 13.85, 1.09, 0.05)
        back.rect("Gold", m + a - 0.05, m + c + 0.05, 14.2, 14.44, 0, 1.14)
    rocaille(back, m, 16.78, 0.5, 0.62)
    for k in (-1, 0, 1):
        arched_mirror(back, m + k * 3.05, 2.0, 1.9, 4.5, 0.1)
        disc(back, "Gold", m + k * 3.05, 5.86, 0.15, 0.2, 8)

    # ---- the side walls: white pilasters, mirrors, stained glass and wall lights
    left = Wall(b, (-W, 0), (-W, D))
    right = Wall(b, (W, D), (W, 0))
    for g in (left, right):
        g.rect("White", 0, D, 0, 1.3, 0, 0.12)
        g.rect("Gold", 0, D, 1.3, 1.4, 0, 0.15)
        g.rect("White", 0, D, 10.15, SIDE, 0, 0.24)
        g.rect("Gold", 0, D, 10.06, 10.16, 0, 0.29)
        for q in (1.3, 6.2, 11.1, 16.0, 20.7):
            g.rect("White", q - 0.34, q + 0.34, 1.4, 10.06, 0, 0.2)
            g.rect("Gold", q - 0.42, q + 0.42, 9.86, 10.06, 0, 0.29)
            g.rect("Gold", q - 0.4, q + 0.4, 1.4, 1.58, 0, 0.26)
            gilt(g, q - 0.2, q + 0.2, 2.0, 9.4, 0.21, 0.05)
        for q in (3.75, 13.55):
            arched_mirror(g, q, 2.1, 1.9, 5.8, 0.14)
            rocaille(g, q, 7.7, 0.55, 0.36)
            disc(g, "Lamp", q, 4.55, 0.13, 0.3, 8)
        for q in (8.65, 18.35):
            window(g, q, 2.1, 3.3, 7.9, "Gold", "PaneWhite", 10, 0, 0.24, 0.12, None, RED_PANES, 12)
    # ---- the stage, with its gilded front, the grand piano, harp and players
    sx0, sx1, sy0, sz = -9.9, 9.9, 14.3, 1.02
    b.box("Oak3", sx0, sx1, sy0, D - 0.05, 0, sz - 0.08)
    b.box("Stage", sx0 - 0.05, sx1 + 0.05, sy0 - 0.06, D - 0.02, sz - 0.08, sz)
    b.box("Gold", sx0 - 0.07, sx1 + 0.07, sy0 - 0.09, sy0 - 0.04, sz - 0.16, sz + 0.02)
    for cx in (-8.4, -5.6, 5.6, 8.4):
        b.box("White", cx - 1.15, cx + 1.15, sy0 - 0.05, sy0 - 0.01, 0.14, sz - 0.22)
        b.box("Gold", cx - 1.25, cx + 1.25, sy0 - 0.06, sy0 - 0.02, sz - 0.22, sz - 0.14)
        b.box("Gold", cx - 1.25, cx + 1.25, sy0 - 0.06, sy0 - 0.02, 0.06, 0.14)
    for i in range(3):
        b.box("Oak3", -2.35, 2.35, 14.1 + i * 0.34, sy0 + 0.05, 0, (i + 1) * 0.31)
        b.box("Carpet", -1.15, 1.15, 14.05 + i * 0.34, sy0 + 0.05, 0, (i + 1) * 0.31 + 0.012)
    b.box("Oak3", -0.5, 0.5, 15.6, 16.6, sz, sz + 0.2)
    person(b, 0, 16.1, sz + 0.2, "Black", high=1.78)
    grand_piano(b, -4.0, 18.4, sz)
    b.chair(-5.95, 18.4, 0, "Oak3", "Red")
    person(b, -5.8, 18.4, sz, "Ink", high=1.62)
    harp(b, 3.9, 18.25, sz)
    b.chair(4.75, 18.25, 2, "Oak3", "Red")
    person(b, 4.7, 18.25, sz, "Black", high=1.6)
    for x, y, robe in ((-1.7, 18.75, "Black"), (-0.35, 17.95, "Ink"), (0.95, 18.8, "Black"), (2.0, 17.75, "Red2")):
        b.chair(x, y, 3, "Oak3", "Red")
        person(b, x, y - 0.04, sz, robe, high=1.62)
        music_stand(b, x, y - 0.62, sz)
    for k in (-1, 1):
        x = k * 8.85
        lathe(b, "Gold", x, 15.65, [(0.24, sz), (0.19, sz + 0.1), (0.07, sz + 0.35), (0.09, sz + 1.0), (0.22, sz + 1.15), (0.26, sz + 1.25), (0.04, sz + 1.32)], 8)
        lathe(b, "Lamp", x, 15.65, [(0.14, sz + 1.32), (0.26, sz + 1.5), (0.22, sz + 1.72), (0.03, sz + 1.84)], 8)

    # ---- red velvet seating: 708 seats, two shallow side galleries and a raised rear balcony
    # Main stalls fan slightly toward the stage; the side aisles stay clear and the rear bank rises.
    xs = [k * (1.23 + 0.64 * i) for i in range(5) for k in (-1, 1)] + [k * (5.25 + 0.64 * i) for i in range(7) for k in (-1, 1)]
    for r in range(11):
        y = 2.75 + r * 1.08
        fan = 0.045 * (r - 5)
        for x in xs:
            b.chair(x + fan * (-1 if x < 0 else 1), y, 1, "Oak3", "Red")
    # curved side-gallery rows on each wall, with a lighter balustrade at the front.
    for k in (-1, 1):
        for r in range(4):
            y = 3.2 + r * 1.18
            for j in range(7):
                x = k * (9.8 - j * 0.62)
                b.chair(x, y + j * 0.06, 3 if k > 0 else 1, "Oak3", "Red")
        b.box("Gold", k * 11.4 - 0.12, k * 11.4 + 0.12, 2.8, 8.9, 4.1, 4.48)
    # rear balcony: stepped red seats beneath the organ gallery, with a gold rail and balustrade.
    for r in range(4):
        z = 5.15 + r * 0.62
        y = 20.25 - r * 0.62
        for j in range(9):
            x = -5.2 + j * 1.3
            b.chair(x, y, 1, "Oak3", "Red")
    b.box("Gold", -6.1, 6.1, 19.55, 19.72, 5.3, 5.62)
    b.quad("Carpet", [(-0.85, 0, 0.012), (0.85, 0, 0.012), (0.85, 14.1, 0.012), (-0.85, 14.1, 0.012)])
    for k in (-1, 1):
        for a, c in ((4.15, 4.94), (10.5, 11.75)):
            b.quad("Carpet", [(k * a, 0, 0.012), (k * c, 0, 0.012), (k * c, 14.1, 0.012), (k * a, 14.1, 0.012)])

    # ---- lights, entrance, poster and potted trees
    chandelier(b, 0, 6.4, 10.6, 1.5, 4.4, 10)
    chandelier(b, 0, 11.3, 10.2, 1.3, 4.6, 8)
    for k in (-1, 1):
        chandelier(b, k * 6.3, 17.3, 9.3, 0.72, 4.6, 6)
        plant(b, k * 8.6, 1.1, 0, 1.7)
        x = k * 1.95
        lathe(b, "Gold", x, 0.35, [(0.26, 0), (0.2, 0.08), (0.09, 0.3), (0.07, 1.0), (0.16, 1.25), (0.2, 1.34), (0.06, 1.42)], 8)
        lathe(b, "Lamp", x, 0.35, [(0.11, 1.42), (0.24, 1.6), (0.22, 1.82), (0.04, 1.95)], 8)
    b.doorway(0, -0.45, "u", 2.0, 3.6)
    ps = Wall(b, (-9.45, 1.55), (-7.15, 1.55))
    for s in (0.3, 2.0):
        ps.rect("Oak3", s - 0.06, s + 0.06, 0, 2.3, 0, 0.07)
    ps.rect("Gold", 0.1, 2.2, 0.75, 2.35, 0.02, 0.11)
    sheet(ps, "Poster", [(0.22, 0.87), (2.08, 0.87), (2.08, 2.23), (0.22, 2.23)], 0.12)
    for i, w in enumerate((1.3, 0.95, 1.1)):
        ps.rect("Red2", 0.42, 0.42 + w, 1.95 - i * 0.28, 2.07 - i * 0.28, 0.12, 0.135)
    ps.rect("Ink", 0.42, 1.2, 1.18, 1.25, 0.12, 0.135)
    ps.rect("Ink", 0.42, 1.0, 1.0, 1.06, 0.12, 0.135)
    b.box("Oak3", -9.32, -8.92, 1.45, 1.65, 0, 0.06)
    b.box("Oak3", -7.68, -7.28, 1.45, 1.65, 0, 0.06)

    # The proscenium arch and two shallow opera boxes give the hall a recognisable historic front.
    for k in (-1, 1):
        g = left if k < 0 else right
        g.rect("Gold", 9.55, 11.05, 5.4, 5.72, 0, 0.28)
        g.rect("White", 9.65, 10.95, 2.8, 5.35, 0, 0.24)
        for z in (3.0, 5.4):
            b.box("Gold", k * 10.0 - 0.18, k * 10.0 + 0.18, 10.6, 13.2, z, z + 0.22)


REDUTA = mats(
    Wall="e9d6ae", White="fbf6ea", Gold=("d9a63a", 0.15, 0.35, 0.55), Oak="b47c48", Oak2="9c6736", Oak3="5a3820", Stage=("bb8c56", 0, 0.55, 0),
    Carpet="8f1c24", Red="a92330", Red2="9c2430", Black="1b1a1c", Ink="3a302a", Iron="3a3d40", Steel=("b9c0c4", 0, 0.3, 0.75),
    PipeGilt=("e7b94e", 0, 0.28, 0.8), Mirror=("b9ccd6", 0.22, 0.1, 0.3), Recess="2a4450", PaneBlue=("2f62c8", 0.55), PaneRed=("c4283a", 0.55),
    PaneGold=("eab03a", 0.55), PaneGreen=("2f9a52", 0.5), PaneWhite=("e6ecd8", 0.5), Crystal=("f2e6c4", 0.4), Flame=("ffd27a", 1.0),
    Lamp=("fff0c8", 0.9), Skin="d8ad8a", Paper="f4ecd8", Poster="e9dcc0", Green2="2f5a3a", Base="6d6152",
)
def bone(b, mat, p0, p1, r0, r1, n=6):
    """A tapered round limb between two points."""
    A, C = Vector(p0), Vector(p1)
    d = C - A
    if d.length < 1e-6:
        return
    d.normalize()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u).normalized()
    ring = lambda c, r: [tuple(c + (u * math.cos(2 * pi * k / n) + v * math.sin(2 * pi * k / n)) * r) for k in range(n)]
    b.solid(mat, ring(A, r0) + ring(C, r1), [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))], True)


def loft_rings(b, mat, rings):
    """A closed body through a list of rings of equal point count."""
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces = [tuple(range(n)), tuple(range(len(verts) - n, len(verts)))]
    for j in range(len(rings) - 1):
        a = j * n
        for k in range(n):
            faces.append((a + k, a + (k + 1) % n, a + n + (k + 1) % n, a + n + k))
    b.solid(mat, verts, faces, True)


def fin(b, mat, pts, c, thick=0.05, plane="xz"):
    """A thin fin: polygon pts in the xz plane about y=c, or in xy about z=c."""
    if plane == "xz":
        a = [(p[0], c - thick / 2, p[1]) for p in pts]
        d = [(p[0], c + thick / 2, p[1]) for p in pts]
    else:
        a = [(p[0], p[1], c - thick / 2) for p in pts]
        d = [(p[0], p[1], c + thick / 2) for p in pts]
    n = len(pts)
    b.solid(mat, a + d, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], True)


def rail(b, mat, x, y0, z0, y1, z1, w=0.18, t=0.12):
    """A sloping handrail or stringer running along y in the plane x."""
    dy, dz = y1 - y0, z1 - z0
    L = math.hypot(dy, dz)
    ny, nz = -dz / L * t / 2, dy / L * t / 2
    sec = lambda y, z: [(x - w / 2, y - ny, z - nz), (x + w / 2, y - ny, z - nz), (x + w / 2, y + ny, z + nz), (x - w / 2, y + ny, z + nz)]
    b.solid(mat, sec(y0, z0) + sec(y1, z1), [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(0, 1, 2, 3), (4, 5, 6, 7)], True)


def crystal(b, mat, x, y, z, r, h, cx=0.0, cy=0.0):
    """A hexagonal crystal standing on z, its point leaning to (cx, cy)."""
    b.cyl(mat, x, y, r * 0.8, z, z + h * 0.68, r, 6)
    b.cone(mat, [(*p, z + h * 0.68) for p in b.ngon(6, r, x, y)], (x + cx, y + cy, z + h))


def cluster(b, x, y, z, r, h, mats, seed=1, count=9):
    """A cluster of crystals growing from a rock base."""
    rng = random.Random(seed)
    lathe(b, "Rock", x, y, [(r * 1.05, z), (r * 1.0, z + 0.06 * h), (r * 0.72, z + 0.14 * h)], 9)
    for i in range(count):
        a = 2 * pi * i / count + rng.uniform(-0.3, 0.3)
        d = 0.0 if i == 0 else r * 0.62 * rng.uniform(0.3, 0.9)
        cr = r * rng.uniform(0.24, 0.4) * (1.2 if i == 0 else 1.0)
        ch = h * rng.uniform(0.45, 0.85) * (1.3 if i == 0 else 1.0)
        crystal(b, mats[i % len(mats)], x + d * math.cos(a), y + d * math.sin(a), z + 0.06 * h, cr, ch, -0.3 * d * math.cos(a), -0.3 * d * math.sin(a))


def minerals_table(b, x, y, z, w=2.3, deep=1.0, high=1.55, seed=2):
    """A low glass case of small colourful minerals on two steps."""
    case(b, x, y, z, w, high, deep)
    cols = ("Amethyst", "Emerald", "Azurite", "Quartz", "Amber", "Sulphur", "Jewel", "Pearl")
    rng = random.Random(seed)
    for row, (yy, n) in enumerate(((y - 0.22, 5), (y + 0.14, 4))):
        b.box("White", x - w / 2 + 0.1, x + w / 2 - 0.1, yy - 0.12, yy + 0.14, z + 0.95 + row * 0.12, z + 0.99 + row * 0.12)
        for i in range(n):
            px = x - (n - 1) * 0.19 / 2 + i * 0.19 + rng.uniform(-0.02, 0.02)
            crystal(b, cols[(row * 4 + i + seed) % len(cols)], px, yy, z + 0.99 + row * 0.12, rng.uniform(0.045, 0.07), rng.uniform(0.13, 0.22), rng.uniform(-0.03, 0.03))
    b.box("Gold", x - w / 2 + 0.25, x + w / 2 - 0.25, y - deep / 2 - 0.015, y - deep / 2 + 0.005, z + 0.6, z + 0.74)


def column(b, x, y, top, r=0.62):
    """A tall marble column with base, gilded capital and abacus."""
    b.box("Stone", x - r - 0.32, x + r + 0.32, y - r - 0.32, y + r + 0.32, 0, 0.28)
    lathe(b, "White", x, y, [(r + 0.28, 0.28), (r + 0.24, 0.44), (r + 0.06, 0.56), (r, 0.68)], 12)
    b.cyl("Column", x, y, r, 0.68, top - 0.55, r * 0.86, 16)
    lathe(b, "White", x, y, [(r * 0.86, top - 0.55), (r * 0.95, top - 0.36), (r * 0.9, top - 0.25)], 12)
    lathe(b, "Gold", x, y, [(r * 0.9, top - 0.25), (r * 1.08, top - 0.12), (r * 1.14, top)], 12)
    b.box("White", x - r - 0.22, x + r + 0.22, y - r - 0.22, y + r + 0.22, top, top + 0.24)
def sturgeon(b, x, y, z, L, mat="Sturgeon", belly="Belly"):
    """A beluga sturgeon (vyza) of length L, head to the west, in a dry glass tank."""
    x0 = x - L / 2
    stations = ((0.0, 0.025), (0.06, 0.11), (0.14, 0.255), (0.28, 0.42), (0.45, 0.5), (0.62, 0.4), (0.78, 0.22), (0.9, 0.115), (1.0, 0.055))
    n = 8
    rings = []
    for t, r in stations:
        rings.append([(x0 + t * L, y + r * 0.86 * math.cos(2 * pi * k / n), z + r * 1.04 * math.sin(2 * pi * k / n)) for k in range(n)])
    loft_rings(b, mat, rings)
    xt = x0 + L
    # tail fin, longer above than below
    fin(b, mat, [(xt - 0.12, z + 0.0), (xt - 0.05, z + 0.09), (xt + 0.62, z + 0.72), (xt + 0.38, z + 0.30), (xt + 0.16, z + 0.04), (xt + 0.2, z - 0.02)], y, 0.055)
    fin(b, mat, [(xt - 0.12, z - 0.0), (xt - 0.05, z - 0.09), (xt + 0.46, z - 0.5), (xt + 0.3, z - 0.22), (xt + 0.16, z - 0.04)], y, 0.05)
    # dorsal, anal and paired pectoral fins
    xd = x0 + 0.68 * L
    fin(b, mat, [(xd - 0.42, z + 0.32), (xd + 0.16, z + 0.34), (xd + 0.26, z + 0.62), (xd - 0.2, z + 0.5)], y, 0.05)
    xa = x0 + 0.8 * L
    fin(b, mat, [(xa - 0.32, z - 0.2), (xa + 0.08, z - 0.16), (xa + 0.16, z - 0.46), (xa - 0.18, z - 0.36)], y, 0.045)
    xp = x0 + 0.22 * L
    for k in (-1, 1):
        fin(b, mat, [(xp - 0.22, y + k * 0.3), (xp - 0.82, y + k * 0.98), (xp - 0.42, y + k * 1.0), (xp + 0.14, y + k * 0.36)], z - 0.08, 0.05, "xy")
    # pale bony scutes along the back and flanks, eye, and four barbels
    for t, r in stations[2:8]:
        for k in (-1, 0, 1):
            qx = x0 + t * L
            if k == 0:
                b.box("Scute", qx - 0.06, qx + 0.06, y - 0.03, y + 0.03, z + r * 1.04 - 0.01, z + r * 1.04 + 0.05)
            else:
                yy = y + k * r * 0.86
                b.box("Scute", qx - 0.06, qx + 0.06, yy - 0.03 * k, yy + 0.03 * k, z - 0.02, z + 0.12)
    for k in (-1, 1):
        b.box("Ink", x0 + 0.085 * L - 0.03, x0 + 0.085 * L + 0.03, y + k * 0.12 - 0.015, y + k * 0.12 + 0.015, z + 0.02, z + 0.065)
        for dx, dy in ((0.5, 0.06), (0.42, 0.02)):
            b.box(mat, x0 + dx - 0.012, x0 + dx + 0.012, y + k * dy - 0.012, y + k * dy + 0.012, z - 0.36, z - 0.12)


def tank(b, x0, x1, y0, y1, z0, h, label=True):
    """A glass display tank: dark plinth, iron frame and a blue back panel."""
    b.box("Plinth", x0, x1, y0, y1, 0, z0 - 0.1)
    b.box("Stone", x0 - 0.09, x1 + 0.09, y0 - 0.09, y1 + 0.09, z0 - 0.1, z0)
    for xx in (x0 + 0.06, x1 - 0.06):
        for yy in (y0 + 0.06, y1 - 0.06):
            b.box("Iron", xx - 0.05, xx + 0.05, yy - 0.05, yy + 0.05, z0, z0 + h)
    for xx0, xx1, yy0, yy1 in ((x0, x1, y0, y0 + 0.05), (x0, x1, y1 - 0.05, y1), (x0, x0 + 0.05, y0, y1), (x1 - 0.05, x1, y0, y1)):
        b.box("Iron", xx0, xx1, yy0, yy1, z0 + h - 0.12, z0 + h)
    b.quad("Tank", [(x0 + 0.05, y1 - 0.07, z0), (x1 - 0.05, y1 - 0.07, z0), (x1 - 0.05, y1 - 0.07, z0 + h - 0.12), (x0 + 0.05, y1 - 0.07, z0 + h - 0.12)])
    if label:
        b.box("Gold", x0 + 0.55, x0 + 1.95, y0 - 0.035, y0 - 0.005, 0.32, 0.72)
        b.box("Ink", x0 + 0.75, x0 + 1.75, y0 - 0.045, y0 - 0.03, 0.54, 0.61)
        b.box("Ink", x0 + 0.75, x0 + 1.45, y0 - 0.045, y0 - 0.03, 0.42, 0.47)


def mammoth(b, x, y, z, s=0.95):
    """A mounted woolly mammoth skeleton facing west (-x); x, y is the middle of its back, z the feet."""
    B, I = "Bone", "Ivory"
    hx = x - 1.85 * s
    spine = [(x + 2.0 * s, z + 1.95 * s), (x + 1.1 * s, z + 2.3 * s), (x + 0.1 * s, z + 2.52 * s), (x - 0.9 * s, z + 2.55 * s), (hx + 0.55 * s, z + 2.4 * s)]
    for (xa, za), (xb, zb) in zip(spine, spine[1:]):
        bone(b, B, (xa, y, za), (xb, y, zb), 0.17 * s, 0.15 * s, 6)
    bone(b, B, (x + 1.75 * s, y, z + 1.95 * s), (x + 2.1 * s, y, z + 1.55 * s), 0.2 * s, 0.11 * s, 6)
    bone(b, B, (x + 2.1 * s, y, z + 1.75 * s), (x + 2.55 * s, y, z + 1.1 * s), 0.055 * s, 0.03 * s, 5)
    # skull with its high dome and the trunk base
    bone(b, B, (hx + 0.75 * s, y, z + 2.38 * s), (hx + 0.15 * s, y, z + 2.62 * s), 0.24 * s, 0.42 * s, 8)
    bone(b, B, (hx + 0.15 * s, y, z + 2.62 * s), (hx - 0.38 * s, y, z + 2.5 * s), 0.42 * s, 0.34 * s, 8)
    bone(b, B, (hx - 0.38 * s, y, z + 2.42 * s), (hx - 0.62 * s, y, z + 1.92 * s), 0.3 * s, 0.2 * s, 7)
    bone(b, B, (hx - 0.62 * s, y, z + 1.92 * s), (hx - 0.66 * s, y, z + 1.42 * s), 0.2 * s, 0.14 * s, 7)
    for k in (-1, 1):
        b.box("Ink", hx - 0.14 * s, hx - 0.04 * s, y + k * 0.36 * s - 0.03 * s, y + k * 0.36 * s + 0.03 * s, z + 2.32 * s, z + 2.46 * s)
        path = [(hx - 0.48 * s, y + k * 0.26 * s, z + 1.72 * s), (hx - 1.05 * s, y + k * 0.56 * s, z + 1.32 * s), (hx - 1.78 * s, y + k * 0.66 * s, z + 1.28 * s),
                (hx - 2.35 * s, y + k * 0.52 * s, z + 1.7 * s), (hx - 2.62 * s, y + k * 0.34 * s, z + 2.3 * s), (hx - 2.5 * s, y + k * 0.2 * s, z + 2.72 * s)]
        for i, (p, q) in enumerate(zip(path, path[1:])):
            bone(b, I, p, q, (0.16, 0.15, 0.13, 0.11, 0.08)[i] * s, (0.15, 0.13, 0.11, 0.08, 0.035)[i] * s, 7)
    for i in range(8):
        xr = x - 0.85 * s + i * 0.36 * s
        zt = z + (2.38 - 0.03 * abs(i - 2)) * s
        for k in (-1, 1):
            pts = [(xr, y + k * 0.12 * s, zt), (xr, y + k * 0.58 * s, zt - 0.3 * s), (xr, y + k * 0.72 * s, zt - 0.95 * s), (xr, y + k * 0.52 * s, zt - 1.45 * s), (xr, y + k * 0.2 * s, zt - 1.62 * s)]
            for j, (p, q) in enumerate(zip(pts, pts[1:])):
                bone(b, B, p, q, (0.085 - 0.008 * j) * s, (0.078 - 0.008 * j) * s, 5)
    for k in (-1, 1):
        bone(b, B, (x - 0.8 * s, y + k * 0.5 * s, z + 2.3 * s), (x - 0.55 * s, y + k * 0.66 * s, z + 1.65 * s), 0.16 * s, 0.11 * s, 5)
        for xl, top, knee, foot, bend in ((-0.72, 2.05, 1.3, 0.3, 0.08), (1.25, 1.95, 1.15, 0.3, -0.06)):
            px = x + xl * s
            yl = y + k * 0.46 * s
            bone(b, B, (px, yl, z + top * s), (px + bend * s, yl, z + knee * s), 0.2 * s, 0.13 * s, 6)
            bone(b, B, (px + bend * s, yl, z + knee * s), (px, yl, z + 0.16 * s), 0.13 * s, 0.105 * s, 6)
            b.box(B, px - 0.24 * s, px + 0.28 * s, yl - 0.2 * s, yl + 0.2 * s, z, z + 0.16 * s)
def bear(b, x, y, z, s=1.0, d=1):
    """A brown bear on all fours, head towards +x (d=1) or -x (d=-1)."""
    F, F2, N = "Fur", "Fur2", "Black"
    X = lambda u: x + d * u * s
    bone(b, F, (X(0.95), y, z + 0.92 * s), (X(0.3), y, z + 1.02 * s), 0.44 * s, 0.56 * s, 8)
    bone(b, F, (X(0.3), y, z + 1.02 * s), (X(-0.45), y, z + 1.05 * s), 0.56 * s, 0.5 * s, 8)
    bone(b, F, (X(-0.45), y, z + 1.05 * s), (X(-0.78), y, z + 1.22 * s), 0.42 * s, 0.3 * s, 8)
    bone(b, F, (X(-0.78), y, z + 1.24 * s), (X(-1.22), y, z + 1.22 * s), 0.3 * s, 0.2 * s, 8)
    bone(b, F2, (X(-1.2), y, z + 1.24 * s), (X(-1.42), y, z + 1.14 * s), 0.18 * s, 0.08 * s, 7)
    b.box(N, min(X(-1.48), X(-1.4)), max(X(-1.48), X(-1.4)), y - 0.07 * s, y + 0.07 * s, z + 1.12 * s, z + 1.2 * s)
    for k in (-1, 1):
        b.cyl(F2, X(-0.88), y + k * 0.25 * s, 0.1 * s, z + 1.44 * s, z + 1.6 * s, 0.05 * s, 6)
        for xl, r in ((X(-0.45), 0.2 * s), (X(0.7), 0.23 * s)):
            bone(b, F, (xl, y + k * 0.32 * s, z + 0.72 * s), (xl, y + k * 0.34 * s, z + 0.06 * s), r, r * 0.85, 7)
            b.box(F2, xl - 0.2 * s, xl + 0.18 * s, y + k * 0.34 * s - 0.15 * s, y + k * 0.34 * s + 0.15 * s, z, z + 0.11 * s)


def stag(b, x, y, z, s=1.0, d=1, antlers=True):
    """A red deer stag standing, antlers lifted, head towards +x (d=1) or -x (d=-1)."""
    F, F2, B = "Fur2", "Fur", "Bone"
    X = lambda u: x + d * u * s
    bone(b, F, (X(0.62), y, z + 0.92 * s), (X(-0.55), y, z + 0.98 * s), 0.3 * s, 0.27 * s, 8)
    bone(b, F, (X(-0.5), y, z + 0.98 * s), (X(-0.78), y, z + 1.42 * s), 0.2 * s, 0.14 * s, 7)
    bone(b, F, (X(-0.82), y, z + 1.5 * s), (X(-1.12), y, z + 1.34 * s), 0.17 * s, 0.09 * s, 7)
    b.box("Black", min(X(-1.14), X(-1.08)), max(X(-1.14), X(-1.08)), y - 0.06 * s, y + 0.06 * s, z + 1.36 * s, z + 1.42 * s)
    for k in (-1, 1):
        for xl in (X(-0.42), X(0.52)):
            bone(b, F2, (xl, y + k * 0.14 * s, z + 0.84 * s), (xl, y + k * 0.15 * s, z + 0.4 * s), 0.075 * s, 0.05 * s, 5)
            bone(b, F2, (xl, y + k * 0.15 * s, z + 0.4 * s), (xl, y + k * 0.15 * s, z), 0.05 * s, 0.04 * s, 5)
        if antlers:
            bone(b, B, (X(-0.86), y + k * 0.09 * s, z + 1.62 * s), (X(-0.82), y + k * 0.28 * s, z + 2.12 * s), 0.035 * s, 0.028 * s, 5)
            bone(b, B, (X(-0.82), y + k * 0.28 * s, z + 2.12 * s), (X(-1.12), y + k * 0.42 * s, z + 2.4 * s), 0.028 * s, 0.02 * s, 5)
            bone(b, B, (X(-0.84), y + k * 0.24 * s, z + 2.05 * s), (X(-1.18), y + k * 0.18 * s, z + 2.18 * s), 0.025 * s, 0.018 * s, 5)
            bone(b, B, (X(-0.82), y + k * 0.28 * s, z + 2.12 * s), (X(-0.5), y + k * 0.36 * s, z + 2.34 * s), 0.025 * s, 0.018 * s, 5)


def chamois(b, x, y, z, s=0.85, d=-1):
    """A small chamois standing on a rock, head towards +x (d=1) or -x (d=-1)."""
    F, F2, B, N = "Fur", "Fur2", "Bone", "Black"
    X = lambda u: x + d * u * s
    bone(b, F, (X(-0.35), y, z + 0.72 * s), (X(0.38), y, z + 0.76 * s), 0.2 * s, 0.18 * s, 7)
    bone(b, F, (X(0.36), y, z + 0.78 * s), (X(0.5), y, z + 1.12 * s), 0.13 * s, 0.09 * s, 6)
    bone(b, F, (X(0.5), y, z + 1.14 * s), (X(0.68), y, z + 1.06 * s), 0.1 * s, 0.055 * s, 6)
    bone(b, F, (X(-0.4), y, z + 0.74 * s), (X(-0.56), y, z + 0.92 * s), 0.07 * s, 0.04 * s, 5)
    for k in (-1, 1):
        for xl in (X(-0.24), X(0.3)):
            bone(b, F2, (xl, y + k * 0.1 * s, z + 0.66 * s), (xl, y + k * 0.1 * s, z), 0.05 * s, 0.035 * s, 5)
        bone(b, B, (X(0.54), y + k * 0.05 * s, z + 1.2 * s), (X(0.5), y + k * 0.1 * s, z + 1.45 * s), 0.02 * s, 0.012 * s, 4)
        bone(b, B, (X(0.5), y + k * 0.1 * s, z + 1.45 * s), (X(0.56), y + k * 0.14 * s, z + 1.56 * s), 0.012 * s, 0.008 * s, 4)
    b.box(N, X(0.66) - 0.025 * s, X(0.66) + 0.025 * s, y - 0.06 * s, y + 0.06 * s, z + 1.03 * s, z + 1.09 * s)


def fir(b, x, y, z, H, r=None):
    """A low-poly fir tree of total height H."""
    r = r or H * 0.26
    b.cyl("Trunk", x, y, 0.07 + 0.02 * H, z, z + H * 0.3, n=6)
    for i in range(3):
        zz = z + H * (0.18 + i * 0.19)
        rr = r * (1.0 - i * 0.24)
        b.cone("Fir" if i % 2 else "Fir2", [(*p, zz) for p in b.ngon(8, rr, x, y)], (x, y, z + H * (0.56 + 0.22 * i)))


def ammonite(f, s, z, r, mat="Ammonite", d=0.06, turns=1.7, steps=22):
    """A coiled ammonite fossil lying flat on a wall plane."""
    r0 = lambda t: r * (0.04 + 0.72 * t)
    wd = lambda t: r * (0.07 + 0.24 * t)
    for k in range(steps):
        t0, t1 = k / steps, (k + 1) / steps
        a0, a1 = 2 * pi * turns * t0, 2 * pi * turns * t1
        pts = [(r0(t0), a0), (r0(t0) + wd(t0), a0), (r0(t1) + wd(t1), a1), (r0(t1), a1)]
        f.slab(mat, [(s + rr * math.cos(a), z + rr * math.sin(a)) for rr, a in pts], d, d + 0.04)
MUSEUM_PANES = ("PaneBlue", "PaneWhite", "PaneGold", "PaneGreen", "PaneBlue", "PaneRed", "PaneWhite")


def museum_in(b):
    """The Natural History Museum hall: marble floor, columns, the grand staircase and gallery, minerals,
    a woolly mammoth skeleton, a giant beluga sturgeon in its tank, and two dioramas under the gallery."""
    W, D, TOP, SIDE = 17.0, 20.0, 16.2, 12.4
    b.box("Base", -W - 0.6, W + 0.6, -0.8, D + 0.6, -0.8, -0.02)
    floor(b, -W, W, 0, D, 0.0, "TileA", "TileB", 1.6)
    for x in (-W - 0.5, W):
        b.box("Wall", x, x + 0.5, 0, D, 0, SIDE)

    # ---- back wall: three windows and the gilded medallion above the entablature
    back = Wall(b, (-W, D), (W, D))
    back.rect("Wall", 0, back.len, 0, TOP, -0.6, 0)
    back.rect("Stone", 0, back.len, 0, 0.9, 0, 0.12)
    back.rect("White", 0, back.len, 15.82, TOP, 0, 0.32)
    back.rect("Gold", 0, back.len, 15.7, 15.82, 0, 0.38)
    m = W
    window(back, m, 5.0, 6.4, 9.4, "Gold", "PaneWhite", 14, 0, 0.34, 0.14, None, MUSEUM_PANES, 11)
    back.rect("Gold", m - 0.06, m + 0.06, 6.4, 11.9, 0.05, 0.16)
    back.rect("Gold", m - 2.5, m + 2.5, 9.34, 9.46, 0.05, 0.16)
    for k in (-1, 1):
        window(back, m + k * 8.4, 2.8, 6.3, 9.3, "Gold", "PaneWhite", 12, 0, 0.26, 0.13, None, MUSEUM_PANES, 10)
        back.rect("Gold", m + k * 8.4 - 0.05, m + k * 8.4 + 0.05, 6.3, 10.7, 0.05, 0.15)
        window(back, m + k * 13.6, 2.2, 6.6, 9.2, "Gold", "PaneWhite", 10, 0, 0.24, 0.12, None, MUSEUM_PANES, 9)
        for px in (k * 3.55,):
            back.rect("White", m + px - 0.32, m + px + 0.32, 4.04, 15.3, 0, 0.22)
            back.rect("Gold", m + px - 0.42, m + px + 0.42, 14.98, 15.14, 0, 0.3)
            back.rect("Gold", m + px - 0.38, m + px + 0.38, 4.14, 4.3, 0, 0.28)
    disc(back, "Gold", m, 15.1, 0.7, 0.08, 16)
    disc(back, "White", m, 15.1, 0.57, 0.11, 16)
    disc(back, "Gold", m, 15.1, 0.25, 0.14, 8)

    # ---- side walls: pilasters, tall windows, cornice
    left = Wall(b, (-W, 0), (-W, D))
    right = Wall(b, (W, D), (W, 0))
    for g, flip in ((left, True), (right, False)):
        sy = (lambda y: y) if flip else (lambda y: D - y)
        g.rect("Stone", 0, D, 0, 1.05, 0, 0.12)
        g.rect("White", 0, D, 1.05, 1.38, 0, 0.09)
        g.rect("Gold", 0, D, 1.38, 1.46, 0, 0.12)
        g.rect("White", 0, D, 11.78, SIDE, 0, 0.26)
        g.rect("Gold", 0, D, 11.66, 11.78, 0, 0.32)
        for y in (1.6, 9.1, 16.4):
            q = sy(y)
            g.rect("White", q - 0.36, q + 0.36, 1.46, 11.66, 0, 0.2)
            g.rect("Gold", q - 0.44, q + 0.44, 11.44, 11.66, 0, 0.29)
            g.rect("Gold", q - 0.42, q + 0.42, 1.46, 1.62, 0, 0.26)
            gilt(g, q - 0.2, q + 0.2, 2.1, 10.8, 0.21, 0.05)
        for y in (5.4, 12.2):
            window(g, sy(y), 2.6, 3.6, 7.6, "Gold", "PaneWhite", 12, 0, 0.28, 0.13, None, MUSEUM_PANES, 11)
            q = sy(y)
            g.rect("Gold", q - 0.05, q + 0.05, 3.6, 8.9, 0.05, 0.16)
        arched_mirror(g, sy(18.0), 1.5, 1.7, 2.8, 0.14)
        disc(g, "Gold", sy(18.0), 3.25, 0.2, 0.2, 8)

    # ---- four tall columns and their entablature
    for cx in (-10.7, -4.9, 4.9, 10.7):
        column(b, cx, 8.3, 13.1)
    b.box("Stone", -11.95, 11.95, 7.68, 8.92, 13.34, 14.4)
    ef = Wall(b, (-11.95, 7.68), (11.95, 7.68))
    ef.rect("Gold", 0, ef.len, 13.36, 13.47, 0, 0.08)
    ef.rect("White", 0, ef.len, 14.02, 14.3, 0, 0.12)
    for i in range(19):
        s = 0.55 + i * 1.28
        ef.rect("White", s - 0.14, s + 0.14, 13.56, 13.98, 0, 0.07)
    b.box("White", -12.25, 12.25, 7.58, 9.02, 14.4, 14.78)
    b.box("Gold", -12.3, 12.3, 7.52, 7.58, 14.4, 14.52)
    for i in range(28):
        dx = -11.8 + i * 0.875
        b.box("White", dx - 0.1, dx + 0.1, 7.42, 7.6, 14.52, 14.72)

    # ---- the gallery over the middle of the hall (the side bays stay open to the back wall) and the staircase
    GW = 11.6
    b.box("Stone", -GW, GW, 14.04, D, 3.6, 4.04)
    b.box("White", -GW, GW, 13.98, 14.04, 3.52, 4.12)
    b.box("Gold", -GW, GW, 13.93, 13.99, 4.0, 4.12)
    for k in (-1, 1):
        b.box("White", k * GW - 0.05, k * GW + 0.05, 13.98, D, 3.52, 4.12)
    b.quad("TileA", [(-GW, 14.04, 4.046), (GW, 14.04, 4.046), (GW, D - 0.01, 4.046), (-GW, D - 0.01, 4.046)])
    n = 16
    for i in range(n):
        y0 = 9.6 + i * 0.28
        z1 = (i + 1) * 0.2525
        b.box("TileA" if i % 2 else "TileB", -3.3, 3.3, y0, y0 + 0.3, 0, z1)
        b.box("Carpet", -1.15, 1.15, y0 - 0.01, y0 + 0.3, 0, z1 + 0.012)
    for k in (-1, 1):
        x = k * 3.28
        rail(b, "White", x, 9.45, 0.42, 14.12, 4.62, 0.44, 0.36)
        rail(b, "Gold", x, 9.45, 0.64, 14.12, 4.84, 0.5, 0.08)
        b.box("White", x - 0.34, x + 0.34, 9.0, 9.68, 0, 1.35)
        b.box("Stone", x - 0.42, x + 0.42, 8.92, 9.76, 0, 0.25)
        b.box("Gold", x - 0.4, x + 0.4, 8.94, 9.74, 1.35, 1.45)
        lathe(b, "Gold", x, 9.34, [(0.16, 1.45), (0.24, 1.52), (0.1, 1.62), (0.12, 1.7), (0.22, 1.76)], 8)
        lathe(b, "Lamp", x, 9.34, [(0.14, 1.76), (0.28, 1.96), (0.24, 2.2), (0.03, 2.34)], 8)
        px = k * 3.62
        b.box("White", px - 0.32, px + 0.32, 14.06, 14.7, 4.04, 5.3)
        b.box("Gold", px - 0.37, px + 0.37, 14.01, 14.75, 5.3, 5.4)
        lathe(b, "Gold", px, 14.38, [(0.15, 5.4), (0.23, 5.5), (0.09, 5.62), (0.12, 5.72), (0.22, 5.8)], 8)
        lathe(b, "Lamp", px, 14.38, [(0.14, 5.8), (0.29, 6.02), (0.25, 6.28), (0.03, 6.42)], 8)
        a, c = sorted((k * 3.92, k * (GW - 0.08)))
        b.box("White", a, c, 14.15, 14.33, 4.04, 4.17)
        b.box("White", a, c, 14.12, 14.36, 4.93, 5.05)
        b.box("Gold", a, c, 14.1, 14.14, 4.9, 4.94)
        cnt = int((c - a - 0.3) / 0.46)
        step = (c - a) / (cnt + 1)
        for i in range(cnt):
            lathe(b, "White", a + step * (i + 1), 14.24, [(0.075, 4.17), (0.13, 4.42), (0.055, 4.72), (0.085, 4.93)], 6)
    b.quad("Carpet", [(-1.15, 0, 0.012), (1.15, 0, 0.012), (1.15, 9.6, 0.012), (-1.15, 9.6, 0.012)])
    # ---- back-left open bay: a Carpathian forest diorama with a bear, a stag and a chamois
    wl = Wall(b, (-16.6, 19.55), (-11.85, 19.55))
    wl.rect("Sky", 0, wl.len, 0.7, 4.45, 0, 0.02)
    wl.poly("Mountain", [(0, 2.9), (0.7, 3.8), (1.35, 3.3), (2.3, 4.15), (3.2, 3.45), (4.0, 3.9), (4.75, 3.2), (4.75, 2.2), (0, 2.2)], 0.02, 0.04)
    for a, c, e in ((0.45, 3.58, 0.95), (2.02, 3.92, 2.58), (3.74, 3.78, 4.24)):
        wl.slab("Snow", [(a, c - 0.2), ((a + e) / 2, c + 0.14), (e, c - 0.24), ((a + e) / 2, c - 0.06)], 0.04, 0.06)
    wl.poly("Hill", [(0, 2.6), (0.9, 3.05), (1.8, 2.65), (2.7, 3.15), (3.6, 2.7), (4.75, 3.0), (4.75, 1.7), (0, 1.7)], 0.04, 0.06)
    wl.poly("Hill2", [(0, 2.1), (1.0, 2.45), (2.1, 2.0), (3.2, 2.4), (4.2, 2.05), (4.75, 2.25), (4.75, 1.2), (0, 1.2)], 0.06, 0.08)
    b.box("Oak3", -16.8, -11.65, 19.48, 19.72, 4.45, 4.74)
    for x in (-16.86, -11.86):
        b.box("Oak3", x - 0.12, x + 0.12, 19.46, 19.74, 0, 4.74)
    b.box("Rock", -16.6, -11.85, 15.1, 19.55, 0, 0.68)
    b.box("Hill2", -16.55, -11.9, 15.15, 19.5, 0.68, 0.78)
    b.box("Rock", -16.35, -15.05, 17.45, 18.95, 0.78, 1.55)
    b.box("Rock2", -16.2, -15.45, 17.75, 18.6, 1.55, 1.98)
    fir(b, -16.3, 19.0, 0.78, 3.45, 0.78)
    fir(b, -12.15, 19.05, 0.78, 3.1, 0.68)
    fir(b, -15.35, 19.2, 0.78, 2.5, 0.52)
    bear(b, -14.65, 17.35, 0.78, 0.8, 1)
    stag(b, -12.85, 16.45, 0.78, 0.84, -1)
    chamois(b, -15.88, 18.2, 1.98, 0.62, 1)
    b.box("Gold", -16.55, -16.2, 14.62, 14.66, 0.95, 1.3)
    b.box("Oak3", -16.42, -16.34, 14.64, 14.7, 0, 0.95)

    # ---- back-right open bay: the rock strata of the "Story of Life on Earth", with fossils in the layers
    wr = Wall(b, (11.85, 19.55), (16.6, 19.55))
    wr.rect("Stone", 0, wr.len, 0.7, 4.45, 0, 0.02)
    cols = ("Strata5", "Strata3", "Strata1", "Strata4", "Strata2", "Strata5")
    for j, col in enumerate(cols):
        zb = 0.8 + j * 0.6
        zt = zb + 0.6
        xs = [0.05 + 4.65 * i / 8 for i in range(9)]
        top = [(s, zt + 0.075 * math.sin(s * 1.9 + j * 1.4)) for s in xs]
        bot = [(s, zb + 0.075 * math.sin(s * 1.9 + (j - 1) * 1.4)) for s in xs[::-1]]
        wr.poly(col, top + bot, 0.02 + 0.004 * j, 0.045 + 0.004 * j)
    b.box("Oak3", 11.65, 16.8, 19.48, 19.72, 4.42, 4.72)
    for x in (11.72, 16.72):
        b.box("Oak3", x - 0.12, x + 0.12, 19.46, 19.74, 0, 4.72)
    ammonite(wr, 1.55, 3.15, 0.8, "Ammonite", 0.1, 1.65, 24)
    ammonite(wr, 3.0, 1.55, 0.42, "Ammonite", 0.1, 1.5, 16)
    sheet(wr, "Fossil", [(2.35, 3.38), (4.05, 3.44), (4.05, 3.49), (2.35, 3.43)], 0.12)
    for i in range(6):
        q = 2.52 + i * 0.22
        sheet(wr, "Fossil", [(q, 3.42), (q + 0.045, 3.42), (q - 0.02, 3.7), (q - 0.065, 3.7)], 0.125)
        sheet(wr, "Fossil", [(q, 3.41), (q + 0.045, 3.41), (q - 0.02, 3.16), (q - 0.065, 3.16)], 0.125)
    sheet(wr, "Fossil", [(4.02, 3.46), (4.42, 3.72), (4.28, 3.47), (4.42, 3.2)], 0.12)
    disc(wr, "Ink", 2.45, 3.45, 0.045, 0.13, 8)
    b.box("Plinth", 11.95, 16.5, 16.5, 19.4, 0, 0.5)
    case(b, 14.2, 17.5, 0.5, 1.3, 1.8, 1.0)
    cluster(b, 14.2, 17.5, 1.45, 0.32, 0.58, ("Amber", "Sulphur", "Quartz"), 11, 7)
    b.box("Gold", 12.2, 13.5, 16.45, 16.48, 0.14, 0.38)

    # ---- upper gallery: glass cases and visitors behind the balustrade
    for x, y, mats_, seed in ((-8.9, 17.0, ("Amethyst", "Amethyst2", "Quartz"), 21), (-5.9, 17.5, ("Emerald", "Azurite"), 23),
                              (8.8, 17.0, ("Quartz", "Crystal", "Amber"), 25), (5.9, 17.6, ("Azurite", "Amethyst"), 27)):
        case(b, x, y, 4.046, 1.5, 2.05, 1.0)
        cluster(b, x, y, 5.0, 0.34, 0.82, mats_, seed, 8)
    for x, y, robe in ((-7.2, 15.35, "Red2"), (7.0, 15.3, "Blue"), (9.8, 15.9, "Green")):
        person(b, x, y, 4.046, robe, high=1.72)
    # ---- ground floor, west side: the mineral cases of "The Miracle of Nature"
    for x, y, w, high, deep, mats_, seed, r, h in ((-12.5, 4.4, 1.9, 2.6, 1.15, ("Amethyst", "Amethyst2", "Quartz"), 3, 0.5, 1.1),
                                                   (-14.9, 7.3, 1.5, 2.3, 1.05, ("Sulphur", "Amber", "Quartz"), 5, 0.4, 0.9),
                                                   (-9.7, 6.6, 1.7, 2.4, 1.05, ("Emerald", "Azurite", "Quartz"), 7, 0.45, 0.95),
                                                   (-16.1, 10.2, 1.2, 2.5, 0.9, ("Azurite", "Emerald"), 9, 0.3, 1.0)):
        case(b, x, y, 0, w, high, deep)
        cluster(b, x, y, 0.95, r, h, mats_, seed)
        b.box("Gold", x - 0.5, x + 0.5, y - deep / 2 - 0.015, y - deep / 2 + 0.005, 0.62, 0.76)
    minerals_table(b, -8.1, 3.6, 0, 2.4, 1.0, 1.55, 2)

    # ---- ground floor, east side: the 6.7 m beluga sturgeon in its tank, and the woolly mammoth
    tank(b, 5.3, 13.5, 3.5, 6.1, 0.95, 2.3)
    sturgeon(b, 9.4, 4.8, 2.1, 6.7)
    for x in (7.35, 10.95):
        b.box("Iron", x - 0.07, x + 0.07, 4.73, 4.87, 0.95, 1.82)
    b.box("Plinth", 5.8, 13.0, 9.5, 13.0, 0, 0.6)
    b.box("Stone", 5.7, 13.1, 9.4, 13.1, 0.6, 0.74)
    mammoth(b, 10.2, 11.25, 0.74, 1.0)
    b.box("Gold", 6.25, 7.75, 9.47, 9.5, 0.24, 0.56)
    b.box("Ink", 6.45, 7.55, 9.455, 9.47, 0.38, 0.43)
    b.box("Ink", 6.45, 7.3, 9.455, 9.47, 0.29, 0.33)

    # ---- entrance, lights, plants and visitors
    b.doorway(0, -0.45, "u", 2.0, 3.8)
    for k in (-1, 1):
        x = k * 2.1
        lathe(b, "Gold", x, 0.45, [(0.3, 0), (0.23, 0.09), (0.1, 0.34), (0.08, 1.05), (0.18, 1.32), (0.23, 1.42), (0.06, 1.5)], 8)
        lathe(b, "Lamp", x, 0.45, [(0.12, 1.5), (0.27, 1.7), (0.24, 1.96), (0.04, 2.1)], 8)
        plant(b, k * 10.6, 1.2, 0, 2.0)
    for x, y, robe, high in ((-10.7, 5.25, "Blue", 1.72), (-10.1, 5.4, "Red2", 1.68),
                             (8.35, 2.8, "Green", 1.72), (9.15, 2.65, "Ink", 1.78), (9.95, 2.88, "Blue", 1.12),
                             (8.1, 8.85, "Red2", 1.7), (2.6, 7.4, "Blue", 1.72), (-2.3, 8.5, "Green", 1.68),
                             (-13.8, 14.05, "Ink", 1.74), (14.6, 15.65, "Blue", 1.7)):
        person(b, x, y, 0, robe, high=high)


MUSEUM = mats(
    Wall="e6d6b0", White="f8f3e6", Stone="c9b792", Column=("e9dfc8", 0, 0.55, 0), TileA="ddd0b8", TileB="b79d86", Base="6d6152", Carpet="8f1c24",
    Gold=("d9a63a", 0.15, 0.35, 0.55), Oak3="5a3820", Plinth="45423c", Iron="3a3d40", Tank=("6fa0b4", 0.22, 0.15, 0.2), Lamp=("fff0c8", 0.9),
    Mirror=("b9ccd6", 0.22, 0.1, 0.3),
    Amethyst=("9b59c8", 0.25, 0.2, 0), Amethyst2=("7a4bb0", 0.2, 0.25, 0), Emerald=("2fa36b", 0.2, 0.25, 0), Azurite=("2f5fc0", 0.2, 0.25, 0),
    Quartz=("f2ead4", 0.25, 0.15, 0), Crystal=("e8f1f5", 0.35), Amber=("d98a2b", 0.25, 0.2, 0), Sulphur=("e8c53a", 0.2, 0.3, 0),
    Jewel=("c4163a", 0.3), Pearl="f3efe6", Rock="8f8676", Rock2="77705f", Snow=("f4f6f8", 0.1, 0.7, 0),
    Fur="6b4a2f", Fur2="a4794a", Bone="e3d4ad", Ivory=("f2e6c2", 0.1, 0.42, 0), Trunk="5a3d28", Fir="2f5d43", Fir2="244a35",
    Sky=("b9d6e8", 0.45), Mountain="9fb2bc", Hill="6f9a6a", Hill2="4f7a55",
    Strata1="b98a5a", Strata2="a67a52", Strata3="d9c295", Strata4="8f6a4a", Strata5="c9a878", Ammonite=("c8b48a", 0, 0.6, 0), Fossil=("f4ead0", 0.05),
    Sturgeon=("5f6d68", 0, 0.4, 0.1), Scute=("d9d3b8", 0.05), Ink="3a302a", Black="1b1a1c",
    PaneBlue=("2f62c8", 0.55), PaneRed=("c4283a", 0.55), PaneGold=("eab03a", 0.55), PaneGreen=("2f9a52", 0.5), PaneWhite=("e6ecd8", 0.5),
    Skin="d8ad8a", Red2="9c2430", Green="3b6b48", Green2="2f5a3a", Blue="2d4f9e",
)
# ------------------------------------------------------------------------------ both together
def outside(name):
    s = Site(name)
    h = House(**COLOURS[name], EnterGlow="ffd070", EnterGlass="4ab0ff")
    {"castle": castle_out, "martin": martin_out, "reduta": reduta_out, "museum": museum_out}[name](h, s)
    doors(name, h, s)
    ob = h.finish(name, "BA_", (s.c[1], s.c[0]))
    for i, mat in enumerate(ob.data.materials):
        k = {"Glass": 0.05, "Gold": 0.1, "EnterGlow": 1.0, "EnterGlass": 0.8}.get(mat.name[3:].split(".")[0])
        if k:
            p = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
            p.inputs["Emission Strength"].default_value = k
    return ob


def doors(name, h, s):
    """The door to tap, glowing like the ones in Brentwood."""
    from landmarks import facing

    if name == "castle":
        w = facing(h, s.poly, -0.3, -1, 20)
        spots = [(w, w.len / 2, 5.5, 1.6, 3.4, 0.6, "round")]
    elif name == "reduta":
        from kit import tidy

        w = facing(h, tidy(s.poly, 0.5), -1, -0.2, 8)
        spots = [(w, w.len / 2, 0, 1.2, 3.4, 0.26, "round")]  # the portico door: 2.4 m wide, 4.6 m high, round-headed
    elif name == "museum":
        w = h.wall((-44.9, 4.2), (-43.6, -12.6))
        spots = [(w, w.len / 2, 0.8, 1.3, 3.6, 2.12, "rect")]  # the glass entrance in the porch: 2.6 m wide, 3.6 m high
    else:
        from shapely.geometry import Polygon

        ws = [w for w in h.walls(Polygon(s.poly.exterior)) if w.len > 4]
        near = lambda x, y: min(ws, key=lambda w: math.dist(w.p(w.len / 2, 0, 0)[:2], (x, y)))
        spots = [(w, w.len / 2, 0, 1.1, 2.6, 0.75, "pointed") for w in (near(-6, -16.8), near(-22, 7.7))]
    for w, s0, z, r, spring, d, kind in spots:
        if kind == "rect":
            box = lambda e: [(s0 - r - e, z), (s0 + r + e, z), (s0 + r + e, z + spring + e), (s0 - r - e, z + spring + e)]
            h.shape("EnterGlow", w, box(0.26), d)
            h.shape("EnterGlass", w, box(0.0), d + 0.05)
            continue
        ring = lambda r: [(s0 - r, z), (s0 + r, z), *h.arc(s0, r, z + spring, r, kind)]
        h.shape("EnterGlow", w, ring(r + 0.35), d)
        h.shape("EnterGlass", w, ring(r), d + 0.05)


def main():
    out = sys.argv[1]
    for name in [a for a in sys.argv[2:] if not a.startswith("--")] or VIEWS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ext = outside(name)
        view = VIEWS[name]
        b = M({"castle": CASTLE, "martin": MARTIN, "reduta": REDUTA, "museum": MUSEUM}[name])
        {"castle": castle_in, "martin": martin_in, "reduta": reduta_in, "museum": museum_in}[name](b)
        inn = b.make("BAI_", name.capitalize() + "Interior", 0.0, view["yaw"])
        for ob in (ext, inn):
            ob.data.calc_loop_triangles()
            print(ob.name, len(ob.data.loop_triangles), "triangles")
            ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{out}/ba_{name}.glb", export_format="GLB", use_selection=True)
        if "--render" in sys.argv:
            ext.hide_render = True
            look(view, f"{out}/{name}_in.png")


def look(view, path):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 12
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sun.data.energy, sun.rotation_euler = 2.2, (0.75, -0.35, 0.0)
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("w")
    sc.world.color = (0.55, 0.55, 0.55)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    y = math.radians(view["yaw"])
    at = lambda p: Vector((p[0] * math.cos(y) - p[1] * math.sin(y), p[0] * math.sin(y) + p[1] * math.cos(y), p[2]))
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.sensor_fit, cam.data.angle, cam.data.clip_end = "VERTICAL", math.radians(42), 900
    cam.location = at(view["eye"])
    cam.rotation_euler = (at(view["target"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
