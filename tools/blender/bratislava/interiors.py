"""The insides of Bratislava Castle and St Martin's Cathedral, as cutaways seen from the south. Each file
holds the outside from landmarks.py, now with a glowing door, and a second node "…Interior".
Compress these two with `gltf-transform meshopt` only: `optimize` merges the nodes and drops the
material names that the game looks for. Sources are in INTERIORS.md.
Usage: python interiors.py <out folder> [castle|martin] [--render]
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
from landmarks import COLOURS, Site, castle as castle_out, martin as martin_out  # noqa: E402
from mathutils import Vector  # noqa: E402

GLOWS = {
    "EnterGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
    "ExitGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
}
# Camera of each inside: must match INTERIOR_VIEWS in src/components/game/glbLayer.ts.
VIEWS = {
    "castle": dict(eye=(0, -38, 16.5), target=(0, 6, 6.6), yaw=-4),
    "martin": dict(eye=(-20, -50, 34), target=(7.5, -3, 1), yaw=16),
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


# ------------------------------------------------------------------------------ both together
def outside(name):
    s = Site(name)
    h = House(**COLOURS[name], EnterGlow="ffd070", EnterGlass="4ab0ff")
    {"castle": castle_out, "martin": martin_out}[name](h, s)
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
    else:
        from shapely.geometry import Polygon

        ws = [w for w in h.walls(Polygon(s.poly.exterior)) if w.len > 4]
        near = lambda x, y: min(ws, key=lambda w: math.dist(w.p(w.len / 2, 0, 0)[:2], (x, y)))
        spots = [(w, w.len / 2, 0, 1.1, 2.6, 0.75, "pointed") for w in (near(-6, -16.8), near(-22, 7.7))]
    for w, s0, z, r, spring, d, kind in spots:
        ring = lambda r: [(s0 - r, z), (s0 + r, z), *h.arc(s0, r, z + spring, r, kind)]
        h.shape("EnterGlow", w, ring(r + 0.35), d)
        h.shape("EnterGlass", w, ring(r), d + 0.05)


def main():
    out = sys.argv[1]
    for name in [a for a in sys.argv[2:] if not a.startswith("--")] or VIEWS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ext = outside(name)
        view = VIEWS[name]
        b = M(CASTLE if name == "castle" else MARTIN)
        (castle_in if name == "castle" else martin_in)(b)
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
