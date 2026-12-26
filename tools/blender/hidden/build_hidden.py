"""The twelve hidden houses: original designs that each nod to a kind of film or show.

None of them copies a real set, drawing or model, and none carries a logo or a name from one.
Run with Blender's Python, giving a folder for the raw GLB files:
    python build_hidden.py OUT [house ...] [--render]
Then compress each with `gltf-transform optimize IN OUT --compress meshopt`.
Metres, front towards -Y, everything within 10 m of the origin (HOUSE_RADIUS_M in the game).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lowpoly import Model  # noqa: E402

PI = math.pi


def rgb(h, rough=0.85, metal=0.0):
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c), rough, metal


BASE = {
    "Lawn": rgb("7fa05a"), "Path": rgb("cdbf9f"), "White": rgb("f4efe2"), "Dark": rgb("2c2a30"),
    "Glass": rgb("51687a", 0.3), "GlowWarm": rgb("ffd27a"), "Timber": rgb("6b4a30"),
    "Leaf": rgb("4e7a3f"), "Stone": rgb("a9a394"), "Metal": rgb("9aa3a8", 0.45),
}


class House(Model):
    def __init__(self, **mats):
        super().__init__({**BASE, **{k: rgb(v) for k, v in mats.items()}})

    def since(self, n, fn):
        """Moves every point added after the first n."""
        self.bm.verts.ensure_lookup_table()
        for v in self.bm.verts[n:]:
            v.co = fn(v.co.copy())

    @property
    def n(self):
        return len(self.bm.verts)

    def turn(self, n, axis, deg, at=(0, 0, 0)):
        r = Matrix.Rotation(math.radians(deg), 4, axis)
        o = Vector(at)
        self.since(n, lambda c: r @ (c - o) + o)

    def lawn(self, r=9.0, mat="Lawn", sides=14):
        self.prism(mat, self.ngon(sides, r), -0.4, 0.12)

    def path(self, w=1.6, y0=-8.4, y1=-3.0, x=0.0, mat="Path"):
        self.box(mat, x - w / 2, x + w / 2, y0, y1, 0.1, 0.2)

    def gable(self, wall, roof, x0, x1, y0, y1, z0, eave, ridge, along="x", over=0.45, t=0.24):
        """A block with a pitched roof whose ridge runs along x or y."""
        sw = (lambda a, b, z: (a, b, z)) if along == "x" else (lambda a, b, z: (b, a, z))
        a0, a1, b0, b1 = (x0, x1, y0, y1) if along == "x" else (y0, y1, x0, x1)
        mid = (b0 + b1) / 2
        ring = [(b0, z0), (b1, z0), (b1, eave), (mid, ridge), (b0, eave)]
        self.loft(wall, [sw(a0, b, z) for b, z in ring], [sw(a1, b, z) for b, z in ring])
        k = (ridge - eave) / (mid - b0)
        for s, b in ((-1, b0), (1, b1)):
            e, ez = b + s * over, eave - k * over
            sec = [(e, ez), (mid, ridge), (mid, ridge + t * 1.3), (e, ez + t)]
            self.loft(roof, [sw(a0 - over, *p) for p in sec], [sw(a1 + over, *p) for p in sec])

    def win(self, wl, s, w, z0, z1, glass="Glass", frame="White", cols=2, rows=2):
        wl.window(s, w, z0, z1, glass=glass, frame=frame, trim=frame, cols=cols, rows=rows, t=0.1)

    def door(self, wl, s, mat, w=1.1, h=2.2, frame="White", z=0.12):
        wl.rect(frame, s - w / 2 - 0.15, s + w / 2 + 0.15, z, z + h + 0.15, 0, 0.09)
        wl.rect(mat, s - w / 2, s + w / 2, z, z + h, 0, 0.14)
        wl.rect("GlowWarm", s + w / 2 - 0.25, s + w / 2 - 0.13, z + 1.0, z + 1.12, 0.13, 0.2)

    def ball(self, mat, x, y, z, r, sides=8, rings=5, sz=1.0):
        prev = None
        for i in range(1, rings):
            a = PI * i / rings
            q = [(px, py, z - r * sz * math.cos(a)) for px, py in self.ngon(sides, r * math.sin(a), x, y)]
            if prev:
                self.loft(mat, prev, q)
            else:
                self.cone(mat, q, (x, y, z - r * sz))
            prev = q
        self.cone(mat, prev, (x, y, z + r * sz))

    def stack(self, mat, x, y, levels, sides=12, phase=0.0):
        """A round body from (radius, height) levels."""
        rings = [[(*p, z) for p in self.ngon(sides, r, x, y, phase)] for r, z in levels]
        for a, b in zip(rings, rings[1:]):
            self.loft(mat, a, b)

    def tube(self, mat, pts, r, sides=6):
        """A pipe through points; r may be one radius or one for each point."""
        rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        ps = [Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(ps):
            d = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
            u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
            w = d.cross(u)
            rings.append([tuple(p + (u * math.cos(2 * PI * k / sides) + w * math.sin(2 * PI * k / sides)) * rs[i]) for k in range(sides)])
        for a, b in zip(rings, rings[1:]):
            self.loft(mat, a, b)

    def fir(self, x, y, h, mat="Leaf"):
        self.tube("Timber", [(x, y, 0), (x, y, h * 0.3)], 0.15)
        for i in range(3):
            z = h * (0.2 + 0.25 * i)
            self.cone(mat, [(*p, z) for p in self.ngon(8, h * (0.28 - 0.07 * i), x, y)], (x, y, z + h * 0.38))

    def bush(self, x, y, r, mat="Leaf"):
        self.ball(mat, x, y, r * 0.7, r, 7, 4, 0.9)


def tinsel():
    """The family Christmas film: a snowed-in semi with far too many lights."""
    m = House(Brick="a4503c", Snow="f7fafc", Green="2f6b46", GlowRed="ff4a3d", GlowGreen="58e07a",
              GlowBlue="57b4ff", GlowGold="ffc93c", Red="c0302b")
    m.lawn(mat="Snow")
    m.path(mat="Stone")
    m.gable("Brick", "Snow", -5.2, 5.2, -3, 4, 0, 5.4, 8.4)
    m.gable("White", "Snow", -4.6, -0.6, -4.2, 0, 0, 5.2, 7.6, along="y")
    m.box("Brick", 3.4, 4.6, 0.6, 1.6, 6, 10)
    m.box("Snow", 3.25, 4.75, 0.45, 1.75, 10, 10.25)
    f, b = m.wall((-5.2, -3), (5.2, -3)), m.wall((-4.6, -4.2), (-0.6, -4.2))
    for z in (0.9, 3.4):
        m.win(b, 2, 2.4, z, z + 1.5, glass="GlowWarm", cols=3)
        m.win(f, 8.6, 1.8, z, z + 1.4, glass="GlowWarm")
    m.door(f, 5.9, "Green")
    m.ball("Red", 0.7, -3.25, 1.75, 0.28)
    lights = ["GlowRed", "GlowGold", "GlowGreen", "GlowBlue"]
    k = 0

    def string(a, c, n, sag=0.0):
        nonlocal k
        for i in range(n + 1):
            t = i / n
            p = Vector(a).lerp(Vector(c), t)
            m.ball(lights[k % 4], p.x, p.y, p.z - sag * math.sin(PI * t), 0.15, 5, 3)
            k += 1

    string((-0.4, -3.55, 5.0), (5.6, -3.55, 5.0), 12)
    string((-5.1, -4.75, 4.7), (-2.6, -4.75, 7.7), 7)
    string((-2.6, -4.75, 7.7), (-0.1, -4.75, 4.7), 7)
    string((-5.6, 0.5, 8.75), (5.6, 0.5, 8.75), 20)
    string((-4.6, -4.4, 2.85), (-0.6, -4.4, 2.85), 8, 0.25)
    string((0, -3.2, 3.1), (5.2, -3.2, 3.1), 9, 0.3)
    m.fir(5.6, -5.4, 4.6, "Green")
    m.ball("GlowGold", 5.6, -5.4, 4.9, 0.32, 5, 4)
    for i in range(14):
        a = i * 2.4
        z = 1.3 + i * 0.2
        r = 1.25 * (1 - i / 17)
        m.ball(lights[i % 4], 5.6 + r * math.cos(a), -5.4 + r * math.sin(a), z, 0.13, 5, 3)
    for z, r in ((0.7, 0.75), (1.75, 0.52), (2.5, 0.36)):  # snowman with a bucket on
        m.ball("Snow", -5.2, -6.2, z, r)
    m.stack("Red", -5.2, -6.2, [(0.3, 2.75), (0.4, 3.2)], 8)
    m.cone("GlowGold", [(-5.28, -6.5, 2.45), (-5.12, -6.5, 2.45), (-5.2, -6.5, 2.6)], (-5.2, -7.05, 2.48))
    for i, c in enumerate(("Red", "Green", "GlowGold")):
        m.box(c, 2.0 + i * 0.9, 2.7 + i * 0.9, -4.6, -3.9, 0.1, 0.75 + 0.2 * (i % 2))
    return m


def wobbly():
    """The cartoon: not one straight line in it."""
    m = House(Aqua="35b8ad", Plum="7a3f9c", Coral="ff7f5c", Lemon="ffe45e", Mint="8fe08a", Ink="35264a")
    m.lawn(mat="Mint")
    for i in range(6):
        m.prism("Lemon", m.ngon(7, 0.6, 0.7 * math.sin(i * 1.3), -7.9 + i * 0.95, i), 0.1, 0.22)
    n = m.n
    m.gable("Aqua", "Plum", -4, 4, -3, 3.4, 0, 3.4, 3.4001, over=0.1, t=0.1)
    m.gable("Coral", "Plum", -4.7, 4.7, -3.6, 4, 3.4, 6.6, 11.0, over=0.35, t=0.4)
    f, u = m.wall((-4, -3), (4, -3)), m.wall((-4.7, -3.6), (4.7, -3.6))
    for s, r in ((2.1, 0.95), (4.7, 0.7), (7.4, 0.95)):
        pts = [(s + r * math.cos(2 * PI * i / 12), 5.1 + r * math.sin(2 * PI * i / 12)) for i in range(12)]
        m_pts = [(s + (p - s) * 0.76, 5.1 + (z - 5.1) * 0.76) for p, z in pts]
        u.poly("Lemon", pts, 0, 0.14)
        u.poly("Glass", m_pts, 0, 0.2)
        u.rect("Lemon", s - 0.06, s + 0.06, 5.1 - r * 0.8, 5.1 + r * 0.8, 0.1, 0.25)
    m.win(f, 1.7, 1.9, 1.0, 2.5, frame="Lemon")
    f.poly("Ink", [(4.4, 0.1), (6.2, 0.1), (6.4, 1.8), (5.3, 2.9), (4.2, 1.8)], 0, 0.1)
    f.poly("Lemon", [(4.6, 0.1), (6.0, 0.1), (6.15, 1.75), (5.3, 2.6), (4.45, 1.75)], 0, 0.18)
    m.ball("Ink", 1.75, -3.25, 1.3, 0.12)
    m.box("Lemon", 1.8, 3.2, 0.6, 2, 8, 12.6)
    m.box("Plum", 1.5, 3.5, 0.3, 2.3, 12.6, 13.1)
    m.since(n, lambda c: Vector((c.x * (1 + 0.035 * c.z) + 0.95 * math.sin(c.z * 0.42), c.y * (1 + 0.012 * c.z), c.z + 0.05 * c.x * math.sin(c.z))))
    for x, y, h in ((-6.2, -3.6, 2.6), (6.3, -4.2, 2.1), (6.8, 2.5, 3.0)):
        m.tube("Ink", [(x, y, 0), (x + 0.2, y, h * 0.5), (x - 0.1, y, h)], 0.16)
        m.ball("Coral", x - 0.1, y, h + 0.7, 1.1, 8, 5)
    m.tube("Ink", [(-2.6, -7, 0), (-2.4, -7, 0.7), (-2.75, -7, 1.3)], 0.1)
    m.box("Coral", -3.2, -2.2, -7.35, -6.65, 1.3, 1.95)
    return m


def crookwood():
    """The haunted house: a leaning villa with a round tower and a light nobody left on."""
    m = House(Board="5d5670", BoardDark="443f57", Slate="2b2933", GlowGreen="a8f26a", Dead="4b4038",
              Grass="6a7050", Bone="cfc7b2")
    m.lawn(mat="Grass")
    m.path(mat="Stone")
    n = m.n
    m.gable("Board", "Slate", -3.4, 5, -2, 4.4, 0, 6.4, 10.4)
    m.gable("BoardDark", "Slate", 0.8, 4.4, -3.6, 1, 0, 6.6, 10.6, along="y", over=0.35)
    f, b = m.wall((-3.4, -2), (5, -2)), m.wall((0.8, -3.6), (4.4, -3.6))
    for z in (0.9, 4.0):
        m.win(b, 1.8, 1.3, z, z + 2, glass="GlowGreen" if z > 2 else "Dark", frame="Bone", rows=3)
    b.poly("Bone", [(1.2, 7.4), (2.4, 7.4), (2.4, 8.2), (1.8, 9), (1.2, 8.2)], 0, 0.1)
    b.poly("Dark", [(1.35, 7.5), (2.25, 7.5), (2.25, 8.15), (1.8, 8.75), (1.35, 8.15)], 0, 0.15)
    m.door(f, 2.9, "Dead", 1.3, 2.4, "Bone")
    m.box("Slate", -2.1, 0.8, -3.4, -2, 3.0, 3.2)
    m.tube("Bone", [(-1.9, -3.2, 0.1), (-1.9, -3.2, 3)], 0.12)
    m.tube("Bone", [(0.4, -3.2, 0.1), (0.4, -3.2, 3)], 0.12)
    m.box("BoardDark", 3.2, 4.2, 2.4, 3.4, 8, 12)
    m.since(n, lambda c: Vector((c.x + 0.045 * c.z, c.y, c.z)))
    n = m.n
    m.stack("Board", -3.9, -1.8, [(2.1, 0), (1.9, 9.4)])
    m.stack("BoardDark", -3.9, -1.8, [(1.95, 8.9), (2.4, 9.5), (2.4, 11.1)])
    m.cone("Slate", [(*p, 11.1) for p in m.ngon(12, 2.9, -3.9, -1.8)], (-3.9, -1.8, 16.4))
    for i in range(12):
        a = 2 * PI * i / 12 + PI / 12
        c, s = math.cos(a), math.sin(a)
        p = Vector((-3.9 + 2.33 * c, -1.8 + 2.33 * s))
        t = Vector((-s, c)) * 0.36
        w = m.wall(tuple(p - t), tuple(p + t))
        w.rect("GlowGreen", 0, w.len, 9.75, 10.8, 0, 0.06)
    for z in (1.4, 4.4):
        w = m.wall((-4.5, -3.72 + z * 0.02), (-3.3, -3.72 + z * 0.02))
        m.win(w, 0.6, 0.9, z, z + 1.8, glass="Dark", frame="Bone", cols=1, rows=2)
    m.since(n, lambda c: Vector((c.x - 0.03 * c.z, c.y, c.z)))
    # a dead tree and a few stones
    m.tube("Dead", [(6.2, -4.6, 0), (6.4, -4.6, 2), (6.0, -4.5, 4), (6.5, -4.4, 6)], [0.4, 0.3, 0.2, 0.05])
    for a, z in ((0.4, 2.3), (2.6, 3.2), (4.4, 3.9), (5.6, 2.9)):
        m.tube("Dead", [(6.25, -4.55, z), (6.25 + 1.1 * math.cos(a), -4.55 + 1.1 * math.sin(a), z + 1), (6.25 + 1.5 * math.cos(a), -4.55 + 1.5 * math.sin(a), z + 2)], [0.15, 0.1, 0.03])
    for x, y, t in ((-6.2, -5, 6), (-4.6, -6.1, -7), (-2.8, -6.6, 4)):
        n = m.n
        m.wall((x - 0.4, y), (x + 0.4, y)).poly("Stone", [(0, 0), (0.8, 0), (0.8, 0.9), (0.4, 1.25), (0, 0.9)], -0.1, 0.12)
        m.turn(n, "Y", t, (x, y, 0))
    return m


def studio():
    """The sitcom: a front room with no front wall, lights overhead and seats for the audience."""
    m = House(Peach="f0b48a", Olive="8a8f4a", Rug="b8473f", Sofa="3f7f86", Floor="b98652", Rig="33363d",
              Seat="a33b46", GlowLamp="fff2c4", Tan="d9a15c", Concrete="8b8d92")
    m.lawn(mat="Concrete", r=9.6)
    m.box("Floor", -6.5, 6.5, -1, 5.6, 0.1, 0.5)
    m.box("Peach", -6.5, 6.5, 5.3, 5.6, 0.5, 5)
    n = m.n
    m.box("Olive", -6.5, -6.2, 0, 5.3, 0.5, 5)
    m.box("Olive", 6.2, 6.5, 0, 5.3, 0.5, 5)
    b = m.wall((-6.5, 5.3), (6.5, 5.3))
    m.win(b, 3.0, 2.6, 1.7, 3.6, glass="GlowWarm", cols=3)
    m.door(b, 10.6, "Rug", 1.2, 2.5, z=0.5)
    b.rect("Timber", 5.6, 8.0, 2.6, 3.9, 0, 0.1)
    b.rect("Sofa", 5.75, 7.85, 2.75, 3.75, 0, 0.14)
    m.prism("Rug", m.ngon(16, 2.3, 0, 2.2), 0.5, 0.56)
    m.box("Sofa", -2, 2, 3, 4.3, 0.6, 1.2)
    m.box("Sofa", -2, 2, 4.0, 4.5, 1.2, 2)
    for x in (-2.3, 1.9):
        m.box("Sofa", x, x + 0.4, 3, 4.5, 0.6, 1.6)
    m.box("Tan", -1.8, -0.9, 3.8, 4.0, 1.2, 1.7)
    m.box("Timber", -0.9, 0.9, 1.4, 2.2, 0.95, 1.08)
    for x in (-0.8, 0.7):
        m.box("Timber", x, x + 0.1, 1.5, 2.1, 0.5, 0.95)
    m.box("Tan", 3.9, 5.1, 2.6, 3.8, 0.6, 1.2)
    m.box("Tan", 4.7, 5.1, 2.6, 3.8, 1.2, 2)
    m.tube("Timber", [(-4.4, 4.2, 0.5), (-4.4, 4.2, 2.6)], 0.07)
    m.stack("GlowLamp", -4.4, 4.2, [(0.55, 2.5), (0.3, 3.2)], 8)
    m.box("Timber", -5.9, -5.2, 1.2, 3, 0.5, 2.6)  # bookcase
    for i in range(3):
        m.box(("Rug", "Sofa", "White")[i], -5.25, -5.15, 1.35, 2.85, 0.75 + i * 0.6, 1.15 + i * 0.6)
    # lighting rig
    for x in (-7.2, 7.2):
        for y in (-1.4, 5.9):
            m.tube("Rig", [(x, y, 0), (x, y, 7)], 0.12)
    for y in (-1.4, 5.9):
        m.tube("Rig", [(-7.2, y, 7), (7.2, y, 7)], 0.14)
    for x in (-7.2, 7.2):
        m.tube("Rig", [(x, -1.4, 7), (x, 5.9, 7)], 0.14)
    for x in (-5, -2.5, 0, 2.5, 5):
        m.tube("Rig", [(x, -1.6, 6.9), (x, -1.0, 6.2)], [0.32, 0.45], 8)
        m.tube("GlowLamp", [(x, -1.0, 6.2), (x, -0.96, 6.15)], 0.38, 8)
    # camera
    for a in (0.5, 2.6, 4.7):
        m.tube("Rig", [(-3.2, -3, 1.4), (-3.2 + 0.8 * math.cos(a), -3 + 0.8 * math.sin(a), 0.1)], 0.06)
    m.box("Rig", -3.55, -2.85, -3.7, -2.5, 1.4, 2.2)
    m.tube("Metal", [(-3.2, -2.5, 1.8), (-3.2, -2.0, 1.8)], [0.2, 0.28], 8)
    # audience
    for r in range(3):
        y = -4.9 - r * 1.3
        w = 5.6 - r * 1.1
        m.box("Rig", -w, w, y - 1.3, y, 0.1, 0.4 + r * 0.55)
        k = int(w * 2 / 0.95)
        for i in range(k):
            x = -w + (i + 0.5) * 2 * w / k
            z = 0.4 + r * 0.55
            m.box("Seat", x - 0.33, x + 0.33, y - 0.85, y - 0.2, z, z + 0.45)
            m.box("Seat", x - 0.33, x + 0.33, y - 1.0, y - 0.82, z, z + 1.05)
    return m


def workshop():
    """The mad inventor: a barn with cogs, a coil and a telescope that has gone through the roof."""
    m = House(Barn="8c5a3c", Copper="c77b43", Verdigris="5fa08c", Brass="d8a83a", Tin="8d99a3", GlowViolet="b48cff",
              Grass="8ba060")
    m.lawn(mat="Grass")
    m.path(mat="Stone", w=2.6)
    m.gable("Barn", "Tin", -5, 3.4, -3.2, 4, 0, 4.4, 7.4)
    f = m.wall((-5, -3.2), (3.4, -3.2))
    f.rect("Brass", 3.2, 6.2, 0.1, 3.5, 0, 0.1)
    for s in (3.3, 4.75):
        f.rect("Timber", s, s + 1.35, 0.1, 3.4, 0, 0.18)
    m.win(f, 1.6, 1.6, 1.3, 2.9, glass="GlowViolet", frame="Brass")
    m.stack("Barn", 4.6, 0.6, [(3, 0), (3, 5.6)], 14)
    m.stack("Copper", 4.6, 0.6, [(3.2, 5.6), (3.2, 6)], 14)
    m.stack("Verdigris", 4.6, 0.6, [(3.05, 6), (2.8, 7.2), (2.1, 8.3), (1.1, 8.95), (0.3, 9.1)], 14)
    m.tube("Brass", [(4.4, 0.2, 7), (2.9, -2.4, 9.6)], 0.75, 10)
    m.tube("Copper", [(2.9, -2.4, 9.6), (2.4, -3.3, 10.5)], 0.95, 10)
    m.tube("Glass", [(2.4, -3.3, 10.5), (2.39, -3.32, 10.52)], 0.8, 10)
    m.win(m.wall((4.0, -2.36), (5.2, -2.36)), 0.6, 1.1, 1.2, 2.8, glass="GlowViolet", frame="Brass", cols=1)

    def cog(x, y, z, r, mat):
        n = m.n
        k = 10
        pts = []
        for i in range(k):
            for d, q in ((-0.3, 0.8), (-0.17, 1), (0.17, 1), (0.3, 0.8)):
                a = 2 * PI * (i + d) / k
                pts.append((r * q * math.cos(a), r * q * math.sin(a)))
        m.loft(mat, [(px, 0, pz) for px, pz in pts], [(px, -0.25, pz) for px, pz in pts])
        m.tube("Dark", [(0, 0.1, 0), (0, -0.35, 0)], r * 0.25, 8)
        m.since(n, lambda c: c + Vector((x, y, z)))

    cog(-3.4, -3.25, 5.0, 1.5, "Brass")
    cog(-1.35, -3.3, 5.9, 0.95, "Copper")
    cog(0.0, -3.25, 4.9, 1.05, "Tin")
    # coil
    m.stack("Copper", -3.6, 1, [(0.7, 6), (0.45, 9.6)], 10)
    for i in range(5):
        m.stack("Verdigris", -3.6, 1, [(1.0 - i * 0.08, 7.2 + i * 0.45), (1.0 - i * 0.08, 7.4 + i * 0.45)], 10)
    m.ball("GlowViolet", -3.6, 1, 10.3, 0.85, 10, 6)
    m.tube("Copper", [(-5, 2, 2), (-6.4, 2, 2), (-6.4, 2, 0.6), (-6.4, 0.2, 0.6)], 0.22)
    m.stack("Tin", -6.6, -1, [(0.9, 0.1), (0.9, 2.4), (0.5, 2.9)], 10)
    m.ball("GlowViolet", -6.6, -1.95, 1.6, 0.25)
    m.stack("Copper", 6.6, -4.6, [(0.55, 0.1), (0.55, 1.2)], 10)
    m.box("Timber", 3.6, 4.8, -6, -4.9, 0.1, 1.1)
    return m


def teapot():
    """The fairy tale: a cottage in a teapot, with a cup for a shed."""
    m = House(China="f2ead8", Blue="3d6fb0", Rose="d9697f", Toad="c4433a", Honey="e0a94a")
    m.lawn()
    m.path()
    m.stack("Blue", 0, 0.6, [(3.1, 0), (3.3, 0.6)], 18)
    m.stack("China", 0, 0.6, [(3.3, 0.6), (4.3, 1.8), (4.7, 3.3), (4.4, 4.8), (3.5, 6), (2.6, 6.5)], 18)
    m.stack("Blue", 0, 0.6, [(4.76, 3.1), (4.76, 3.6)], 18)
    m.stack("Blue", 0, 0.6, [(2.9, 6.4), (2.9, 6.75)], 18)
    m.stack("China", 0, 0.6, [(2.7, 6.75), (2.2, 7.5), (1.1, 8.1), (0.4, 8.25)], 18)
    m.ball("Rose", 0, 0.6, 8.7, 0.62, 10, 6)
    m.tube("China", [(3.9, 0.6, 2.2), (5.6, 0.6, 2.9), (6.4, 0.6, 4.4), (7.3, 0.6, 5.6)], [1.1, 0.8, 0.55, 0.6], 10)
    m.tube("Blue", [(7.3, 0.6, 5.6), (7.42, 0.6, 5.75)], 0.7, 10)
    for i, (x, z, r) in enumerate(((7.6, 6.5, 0.4), (8.0, 7.4, 0.6), (7.6, 8.6, 0.85))):  # steam
        m.ball("White", x, 0.6 + 0.2 * i, z, r, 7, 5)
    m.tube("Blue", [(-4.0, 0.6, 5.2), (-6.0, 0.6, 5.5), (-6.9, 0.6, 4.2), (-6.2, 0.6, 2.7), (-4.3, 0.6, 2.2)], 0.42, 8)
    d = m.wall((-0.9, -3.75), (0.9, -3.75))
    d.arch(0.9, 0.62, 1.5, 0.62, mat="Rose", trim_mat="Blue", trim=0.22, d=0.35)
    d.slab("Rose", [(0.28, 0.1), (1.52, 0.1), (1.52, 1.5), (0.9, 2.12), (0.28, 1.5)], -0.4, 0.1)
    for x in (-2.35, 2.35):
        n = m.n
        w = m.wall((-0.6, 0), (0.6, 0))
        m.win(w, 0.6, 1.2, 0, 1.2, glass="GlowWarm", frame="Blue")
        w.rect("Honey", -0.15, 1.35, -0.5, -0.12, 0, 0.45)
        for i in range(4):
            m.ball("Rose", -0.5 + i * 0.33, -0.25, 0.0, 0.2, 5, 4)
        m.turn(n, "X", 14)
        m.turn(n, "Z", math.degrees(math.atan2(x, 4.1)))
        m.since(n, lambda c, x=x: c + Vector((x, -2.95 - 0.28, 1.95)))
    m.stack("Blue", -5, -4.8, [(1.7, 0.1), (1.9, 0.35)], 14)  # saucer and cup
    m.stack("China", -5, -4.8, [(0.8, 0.3), (1.25, 1.1), (1.35, 1.9)], 14)
    m.stack("Honey", -5, -4.8, [(1.2, 1.85), (1.2, 1.93)], 14)
    m.tube("China", [(-6.2, -4.8, 1.6), (-6.95, -4.8, 1.4), (-6.8, -4.8, 0.8), (-6.1, -4.8, 0.75)], 0.13)
    for x, y, h in ((4.8, -4.6, 1.5), (5.9, -3.8, 1.0), (4.0, -5.8, 0.8)):
        m.stack("White", x, y, [(h * 0.22, 0), (h * 0.17, h)], 8)
        m.stack("Toad", x, y, [(h * 0.75, h * 0.9), (h * 0.6, h * 1.25), (h * 0.2, h * 1.5)], 10)
    return m


def bungalow():
    """The spy film: a very ordinary bungalow, apart from what the back garden is doing."""
    m = House(Render="e3d9c2", Tile="9a5a45", Grey="70767d", GlowRed="ff5146", Hazard="f0c02c", Hull="dfe4e6",
              Navy="28405e")
    m.lawn(r=9.6)
    m.path(x=-1.2, y1=-4)
    m.gable("Render", "Tile", -6.6, 3.0, -4.4, 0.4, 0, 2.9, 5.2)
    f = m.wall((-6.6, -4.4), (3, -4.4))
    m.win(f, 2.2, 2.6, 0.9, 2.3, cols=3)
    m.win(f, 7.8, 1.9, 0.9, 2.3)
    m.door(f, 5.3, "Navy")
    m.box("Render", 3, 6.8, -3.8, 0.2, 0, 2.7)
    m.box("Grey", 2.8, 7, -4, 0.4, 2.7, 2.95)
    m.box("Path", 3.4, 6.4, -7.6, -3.8, 0.1, 0.2)
    g = m.wall((3, -3.8), (6.8, -3.8))
    g.rect("White", 0.4, 3.4, 0.1, 2.3, 0, 0.08)
    for i in range(4):
        g.rect("Metal", 0.4, 3.4, 0.5 + i * 0.5, 0.56 + i * 0.5, 0.07, 0.12)
    # dish that is definitely for television
    m.tube("Grey", [(-4.6, -2, 4.9), (-4.6, -2, 6.4)], 0.12)
    n = m.n
    m.stack("White", 0, 0, [(0.2, 0), (0.95, 0.25), (1.4, 0.7)], 12)
    m.tube("Grey", [(0, 0, 0.1), (0, 0, 1.3)], 0.06)
    m.ball("GlowRed", 0, 0, 1.35, 0.15, 6, 4)
    m.turn(n, "X", 50)
    m.since(n, lambda c: c + Vector((-4.6, -2, 6.5)))
    # silo with its lid open
    m.stack("Grey", 0, 5, [(3.1, 0), (3.1, 0.55)], 16)
    m.stack("Dark", 0, 5, [(2.5, 0.5), (2.5, 0.58)], 16)
    for i in range(16):
        if i % 2:
            a, b = 2 * PI * i / 16, 2 * PI * (i + 1) / 16
            q = [(r * math.cos(t), 5 + r * math.sin(t)) for r, t in ((2.55, a), (3.1, a), (3.1, b), (2.55, b))]
            m.prism("Hazard", q, 0.55, 0.62)
    for s in (-1, 1):
        n = m.n
        half = [(3.0 * math.cos(PI * i / 10), 3.0 * math.sin(PI * i / 10)) for i in range(11)]
        m.prism("Lawn", half, 0, 0.3)
        m.turn(n, "Z", -90 * s)
        m.turn(n, "Y", 62 * s)
        m.since(n, lambda c, s=s: c + Vector((s * 3.0, 5, 0.6)))
    m.stack("Hull", 0, 5, [(0.8, 0.6), (1.15, 2.4), (1.15, 5.6), (0.75, 7.2)], 12)
    m.cone("GlowRed", [(*p, 7.2) for p in m.ngon(12, 0.75, 0, 5)], (0, 5, 8.9))
    m.stack("Navy", 0, 5, [(1.18, 4.0), (1.18, 4.5)], 12)
    for i in range(3):
        a = 2 * PI * i / 3 + PI / 6
        c, s = math.cos(a), math.sin(a)
        t = (-s * 0.1, c * 0.1)
        prof = [(0.8, 0.7), (2.0, 0.7), (2.0, 1.6), (1.1, 3.2)]
        m.loft("Navy", [(c * r + t[0], 5 + s * r + t[1], z) for r, z in prof], [(c * r - t[0], 5 + s * r - t[1], z) for r, z in prof])
    for x in (-6.4, -5.2, -4, -2.8):
        m.bush(x, -5.6, 0.55)
    m.box("Timber", 7.2, 7.35, -5, 2, 0.1, 1.3)
    return m


def saucer():
    """The alien visit: a neat little house and a parking mistake."""
    m = House(Butter="efd98f", Shingle="6d7f8c", Hull="b9c3cc", HullDark="66717d", GlowLime="b9ff5a",
              GlowCyan="7cf3ff", Alien="6fce6a", Scorch="5b5240")
    m.lawn()
    m.path()
    m.gable("Butter", "Shingle", -5, 5, -3, 3.6, 0, 4.6, 7.6)
    f = m.wall((-5, -3), (5, -3))
    m.win(f, 1.9, 2, 1, 2.6)
    m.win(f, 8.1, 2, 1, 2.6)
    m.door(f, 5, "Shingle")
    m.box("White", -1.3, 1.3, -4.2, -3, 2.8, 3)
    for x in (-1.1, 1.1):
        m.tube("White", [(x, -4, 0.1), (x, -4, 2.8)], 0.1)
    n = m.n
    m.stack("HullDark", 0, 0, [(1.6, -1.1), (3.4, -0.55), (4.7, 0)], 20)
    m.stack("Hull", 0, 0, [(4.7, 0), (4.7, 0.25), (3.2, 0.95), (1.9, 1.3)], 20)
    m.stack("GlowCyan", 0, 0, [(1.85, 1.25), (1.65, 2.1), (1.05, 2.7), (0.3, 2.95)], 14)
    for i in range(12):
        a = 2 * PI * i / 12
        m.ball("GlowLime", 4.05 * math.cos(a), 4.05 * math.sin(a), 0.62, 0.3, 6, 4)
    m.turn(n, "Y", -20)
    m.turn(n, "X", 14)
    m.since(n, lambda c: c + Vector((2.0, 0.2, 7.6)))
    for i in range(9):  # tiles knocked off the roof
        a = i * 2.1
        q = m.n
        m.box("Shingle", -0.35, 0.35, -0.25, 0.25, 0, 0.1)
        m.turn(q, "Z", i * 50)
        m.turn(q, "X", 12 * (i % 3))
        m.since(q, lambda c, a=a, i=i: c + Vector((4.4 + 1.6 * math.cos(a), -5 + 1.3 * math.sin(a), 0.16)))
    m.prism("Scorch", m.ngon(10, 1.6, -5.2, -5.4), 0.1, 0.16)
    x, y = -5.2, -5.4  # the visitor, waving
    m.tube("Alien", [(x, y, 0.1), (x, y, 0.8), (x, y, 1.2)], [0.35, 0.28, 0.16], 8)
    m.ball("Alien", x, y, 1.7, 0.5, 9, 6, 0.85)
    m.ball("White", x, y - 0.4, 1.78, 0.24, 7, 5)
    m.ball("Dark", x, y - 0.6, 1.78, 0.1, 6, 4)
    m.tube("Alien", [(x + 0.2, y, 0.95), (x + 0.7, y, 1.1), (x + 0.85, y, 1.7)], 0.07)
    m.tube("Alien", [(x - 0.2, y, 0.95), (x - 0.6, y, 0.6)], 0.07)
    m.tube("Alien", [(x, y, 2.1), (x + 0.15, y, 2.5)], 0.04)
    m.ball("GlowLime", x + 0.15, y, 2.55, 0.1, 5, 4)
    return m


def topsy():
    """Children's television: the whole house is standing on its roof."""
    m = House(Pink="f39ab5", Sky="6fb9e8", Sun="ffd24a", Lime="a6d65a", Grape="8a63c7")
    m.lawn()
    n = m.n
    m.gable("Pink", "Sky", -4.4, 4.4, -3, 3.4, 3.2, 7.8, 11, over=0.5, t=0.3)
    f = m.wall((-4.4, -3), (4.4, -3))
    m.win(f, 1.7, 1.7, 4.2, 5.9, frame="Sun")
    m.win(f, 7.1, 1.7, 4.2, 5.9, frame="Sun")
    m.door(f, 4.4, "Grape", 1.3, 2.5, "Sun", z=3.2)
    m.prism("Lime", m.ngon(12, 5.9, 0, 0.2), 2.6, 3.2)  # its own bit of garden came along
    m.prism("Timber", m.ngon(12, 5.2, 0, 0.2), 1.9, 2.6)
    m.box("Sun", 2.2, 3.3, 0.8, 1.9, 9, 11.5)
    for x, y in ((-4.7, -2.7), (4.8, -2.6)):
        m.ball("Grape", x, y, 3.8, 0.75, 8, 5)
    m.tube("White", [(-2.2, -4.6, 3.2), (-2.2, -4.6, 4.2)], 0.08)
    m.box("Sun", -2.55, -1.85, -4.8, -4.4, 4.2, 4.65)
    m.since(n, lambda c: Vector((-c.x, c.y, 11.35 - c.z)))
    # props and a very long ladder to the front door
    for s in (-1, 1):
        for y in (-2.6, 3):
            m.tube("Timber", [(s * 5.6, y, 0), (s * 3.2, y, 3.0)], 0.16)
    m.tube("Timber", [(-0.45, -6.4, 0.1), (-0.45, -3.3, 6.0)], 0.09)
    m.tube("Timber", [(0.45, -6.4, 0.1), (0.45, -3.3, 6.0)], 0.09)
    for i in range(1, 10):
        t = i / 10
        m.tube("Timber", [(-0.45, -6.4 + 3.1 * t, 0.1 + 5.9 * t), (0.45, -6.4 + 3.1 * t, 0.1 + 5.9 * t)], 0.06)
    m.path(y1=-6.4, mat="Sun")
    for i, c in enumerate(("Grape", "Pink", "Sky", "Sun", "Grape", "Sky")):
        a = -2.6 + i * 0.42
        x, y = 7.3 * math.cos(a), 7.3 * math.sin(a)
        if abs(x) > 1.4:
            m.tube("Leaf", [(x, y, 0.1), (x, y, 1)], 0.05)
            m.ball(c, x, y, 1.15, 0.34, 7, 4)
    return m


def foxglove():
    """The village mystery: thatch, roses, and a constable's tape across the gate."""
    m = House(Cream="f1e6c8", Thatch="b08d4f", ThatchDark="8c6c38", Rose="d4506a", Foxglove="a468c4",
              GlowTape="f7d63e", Police="2f4d8f", Hedge="3f6b3c")
    m.lawn()
    m.path()
    m.gable("Cream", "Thatch", -5.4, 5.4, -2.6, 3.4, 0, 3.1, 7.3, over=0.75, t=0.6)
    m.box("ThatchDark", -5.9, 5.9, 0.05, 0.75, 7.55, 8.2)
    m.box("Stone", 4.3, 5.6, -0.2, 1.2, 0, 9)
    m.tube("Timber", [(4.95, 0.5, 9), (4.95, 0.5, 9.7)], 0.3, 8)
    for x in (-2.9, 2.4):
        m.gable("Cream", "Thatch", x - 0.95, x + 0.95, -2.5, 0, 3.2, 4.6, 5.6, along="y", over=0.4, t=0.4)
        m.win(m.wall((x - 0.95, -2.5), (x + 0.95, -2.5)), 0.95, 1.2, 3.5, 4.5, frame="Timber")
    f = m.wall((-5.4, -2.6), (5.4, -2.6))
    for s in (0.15, 3.7, 6.9, 10.5):
        f.rect("Timber", s, s + 0.2, 0.1, 2.7, 0, 0.08)
    m.win(f, 2.0, 1.7, 1, 2.2, glass="GlowWarm", frame="Timber", cols=3)
    m.win(f, 8.7, 1.7, 1, 2.2, frame="Timber", cols=3)
    m.door(f, 5.4, "Police", 1.1, 2, "Timber")
    for i in range(16):
        t = i / 15
        x = -1.1 + 2.2 * t
        m.ball("Rose" if i % 2 else "Leaf", x, -2.95, 1.5 + 1.15 * math.sin(PI * t), 0.26, 6, 4)
    # hedge, gate and tape
    for x0, x1 in ((-6.6, -1.1), (1.1, 6.6)):
        m.box("Hedge", x0, x1, -6.6, -5.9, 0.1, 1.3)
    for x in (-1.1, 1.1):
        m.box("White", x - 0.12, x + 0.12, -6.4, -6.15, 0.1, 1.7)
    for a, b in ((0.55, 1.5), (1.5, 0.6)):
        m.loft("GlowTape", [(-1.1, -6.42, a), (-1.1, -6.38, a), (-1.1, -6.38, a + 0.22), (-1.1, -6.42, a + 0.22)],
               [(1.1, -6.42, b), (1.1, -6.38, b), (1.1, -6.38, b + 0.22), (1.1, -6.42, b + 0.22)])
    for i in range(12):
        x = -5.2 + i * 0.95
        if abs(x) > 1.2:
            h = 1.2 + 0.3 * (i % 3)
            m.cone("Foxglove", [(*p, 0.5) for p in m.ngon(6, 0.24, x, -3.7)], (x, -3.7, h + 0.6))
            m.tube("Leaf", [(x, -3.7, 0.1), (x, -3.7, 0.6)], 0.14)
    # an abandoned bicycle
    for x in (3.0, 4.3):
        ring = [(x + 0.42 * math.cos(2 * PI * i / 12), -5.6, 0.55 + 0.42 * math.sin(2 * PI * i / 12)) for i in range(13)]
        m.tube("Dark", ring, 0.05, 4)
    m.tube("Police", [(3.0, -5.6, 0.55), (3.35, -5.6, 1.15), (4.1, -5.6, 1.15), (4.3, -5.6, 0.55), (3.65, -5.6, 0.5), (3.35, -5.6, 1.15)], 0.05, 4)
    m.box("Timber", 3.2, 3.5, -5.7, -5.5, 1.15, 1.25)
    return m


def saloon():
    """The western: all front, with a water tower and a cactus that should not grow in Essex."""
    m = House(Plank="b5794a", PlankDark="8a5733", Sand="d9b978", Red="a83f32", Tin="9c958a", Cactus="4f8a4c",
              Cream="efe0bd")
    m.lawn(mat="Sand")
    m.gable("Plank", "Tin", -4.6, 4.6, -2, 5, 0, 5.2, 6.8, along="y", over=0.3)
    f = m.wall((-5, -2), (5, -2))
    f.poly("PlankDark", [(0, 0), (10, 0), (10, 6.8), (8, 6.8), (8, 7.8), (6.6, 7.8), (6.6, 8.7), (3.4, 8.7), (3.4, 7.8), (2, 7.8), (2, 6.8), (0, 6.8)], -0.1, 0.25)
    f.rect("Cream", 1.6, 8.4, 6.0, 7.2, 0.2, 0.36)
    f.rect("Red", 1.8, 8.2, 6.15, 7.05, 0.3, 0.42)
    # a boot on the sign instead of a name
    f.poly("Cream", [(4.3, 6.3), (5.9, 6.3), (5.9, 6.55), (5.1, 6.65), (5.1, 6.98), (4.5, 6.98), (4.5, 6.5)], 0.4, 0.5)
    for s in (2, 5, 8):
        m.win(f, s, 1.3, 3.8, 5.3, glass="GlowWarm", frame="Cream")
    # balcony and boardwalk
    m.box("Plank", -5, 5, -4.4, -2, 0.1, 0.4)
    m.box("Plank", -5, 5, -4.4, -2, 3.0, 3.25)
    for x in (-4.8, -1.7, 1.7, 4.8):
        m.box("Cream", x - 0.1, x + 0.1, -4.3, -4.1, 0.4, 4.2)
    m.box("Cream", -5, 5, -4.27, -4.13, 4.1, 4.25)
    for i in range(24):
        x = -4.8 + i * 0.417
        m.box("Cream", x - 0.04, x + 0.04, -4.24, -4.16, 3.25, 4.1)
    f.rect("Dark", 4.1, 5.9, 0.4, 2.7, 0.2, 0.3)
    for s in (4.15, 5.05):
        f.rect("Red", s, s + 0.8, 0.95, 2.0, 0.3, 0.4)
    for s in (2, 8):
        m.win(f, s, 1.5, 1.1, 2.5, glass="GlowWarm", frame="Cream")
    m.tube("PlankDark", [(-4.4, -5.6, 1.1), (-1.6, -5.6, 1.1)], 0.09)  # hitching rail and trough
    for x in (-4.1, -1.9):
        m.tube("PlankDark", [(x, -5.6, 0), (x, -5.6, 1.1)], 0.1)
    m.box("Tin", 1.6, 3.8, -6, -5.2, 0.1, 0.7)
    m.box("Glass", 1.7, 3.7, -5.9, -5.3, 0.7, 0.72)
    for a in range(4):
        c, s = math.cos(PI / 4 + a * PI / 2), math.sin(PI / 4 + a * PI / 2)
        m.tube("PlankDark", [(6.4 + 1.3 * c, 2.6 + 1.3 * s, 0), (6.4 + c, 2.6 + s, 5)], 0.14)
    m.stack("Plank", 6.4, 2.6, [(1.7, 5), (1.7, 7.6)], 12)
    for z in (5.4, 7.1):
        m.stack("Tin", 6.4, 2.6, [(1.75, z), (1.75, z + 0.15)], 12)
    m.cone("Tin", [(*p, 7.6) for p in m.ngon(12, 1.95, 6.4, 2.6)], (6.4, 2.6, 8.9))
    m.tube("Cactus", [(-6.9, -3.6, 0), (-6.9, -3.6, 3), (-6.9, -3.6, 3.4)], [0.42, 0.4, 0.15], 8)
    m.tube("Cactus", [(-6.9, -3.6, 1.3), (-7.8, -3.6, 1.4), (-7.8, -3.6, 2.5)], 0.25, 7)
    m.tube("Cactus", [(-6.9, -3.6, 1.7), (-6.1, -3.6, 1.8), (-6.1, -3.6, 2.8)], 0.24, 7)
    return m


def keep():
    """The fantasy epic: a small castle whose tenant has not quite fitted indoors."""
    m = House(Wall="b3aa9a", WallDark="8d8577", Scale="2f8f7f", Belly="e8c66a", GlowFire="ff8a2b", Flag="7b2f6b",
              Water="6ea7bf", Moss="6d8f4e")
    m.lawn(mat="Moss", r=9.6)
    m.prism("Water", m.ngon(14, 8.0, 0, 0.6), 0.1, 0.16)
    m.prism("Moss", m.ngon(14, 6.6, 0, 0.6), 0.1, 0.3)
    m.box("Timber", -1.2, 1.2, -8.2, -3.8, 0.2, 0.38)
    m.box("Wall", -3.8, 3.8, -3, 4.2, 0, 5)

    def teeth(pts, z, w=0.55):
        for x, y in pts:
            m.box("WallDark", x - w / 2, x + w / 2, y - w / 2, y + w / 2, z, z + 0.7)

    teeth([(-2.4 + i * 1.2, y) for i in range(5) for y in (-2.75, 3.95)], 5)
    teeth([(x, -1.4 + i * 1.2) for i in range(5) for x in (-3.55, 3.55)], 5)
    for x, y, h in ((-3.9, -3, 7.2), (3.9, -3, 7.2), (-3.9, 4.2, 6.4), (3.9, 4.2, 9.4)):
        m.stack("Wall", x, y, [(1.5, 0), (1.35, h)], 12)
        m.stack("WallDark", x, y, [(1.35, h - 0.3), (1.7, h + 0.1), (1.7, h + 0.6)], 12)
        if h == 6.4:
            teeth([(x + 1.4 * math.cos(i * PI / 3), y + 1.4 * math.sin(i * PI / 3)) for i in range(6)], h + 0.6, 0.45)
        else:
            m.cone("Flag", [(*p, h + 0.6) for p in m.ngon(12, 1.9, x, y)], (x, y, h + 3.6))
            m.tube("Timber", [(x, y, h + 3.4), (x, y, h + 4.8)], 0.05)
            m.loft("Belly", [(x, y - 0.03, h + 4.75), (x, y - 0.03, h + 4.15), (x + 1, y - 0.03, h + 4.45)],
                   [(x, y + 0.03, h + 4.75), (x, y + 0.03, h + 4.15), (x + 1, y + 0.03, h + 4.45)])
    for x in (-3.9, 3.9):
        w = m.wall((x - 0.2, -4.46), (x + 0.2, -4.46))
        w.rect("GlowFire", 0, 0.4, 3.6, 5, -0.2, 0.08)
    g = m.wall((-3.8, -3), (3.8, -3))
    g.arch(3.8, 1.05, 1.7, 1.05, mat="Dark", trim_mat="WallDark", trim=0.3, d=0.2)
    # head and neck over the battlements, tail out of the side
    m.tube("Scale", [(0.3, 1.8, 4.6), (0.2, 1.2, 6.8), (-0.3, 0, 8.4), (-0.4, -1.6, 8.7), (-0.3, -2.9, 8.1)], [1.3, 1.0, 0.75, 0.65, 0.7], 9)
    m.tube("Scale", [(-0.3, -2.7, 8.2), (-0.2, -3.7, 7.85), (-0.15, -4.8, 7.6)], [0.95, 0.75, 0.42], 8)
    m.tube("Belly", [(-0.25, -3.0, 7.6), (-0.15, -4.6, 7.25)], [0.6, 0.32], 7)
    for s in (-1, 1):
        m.ball("GlowFire", -0.25 + s * 0.6, -3.35, 8.45, 0.2, 6, 4)
        m.ball("GlowFire", -0.15 + s * 0.2, -4.85, 7.75, 0.1, 5, 4)
        m.tube("Belly", [(-0.3 + s * 0.5, -2.6, 8.8), (-0.3 + s * 0.8, -1.8, 9.6)], [0.2, 0.03], 6)
        wing = [(s * 1.0, 1.6, 6.0), (s * 3.2, 2.2, 9.6), (s * 5.6, 2.6, 8.2), (s * 4.6, 2.4, 7.2), (s * 3.6, 2.3, 7.0), (s * 2.6, 2.0, 6.0)]
        m.loft("Scale", [(x, y - 0.06, z) for x, y, z in wing], [(x, y + 0.06, z) for x, y, z in wing])
    for i, (y, z) in enumerate(((1.7, 7.0), (0.9, 8.4), (-0.3, 9.3), (-1.6, 9.5))):
        m.cone("Belly", [(-0.1, y - 0.35, z - 0.2), (-0.1, y + 0.35, z - 0.2), (0.1, y + 0.35, z - 0.2), (0.1, y - 0.35, z - 0.2)], (0, y + 0.3, z + 0.6))
    m.tube("Scale", [(3.4, 1.0, 1.6), (5, 0.6, 1.3), (6.4, -0.8, 0.7), (6.6, -2.8, 0.55), (5.6, -4.8, 0.45), (4.3, -5.6, 0.7)], [0.95, 0.8, 0.6, 0.42, 0.27, 0.1], 8)
    m.cone("Belly", [(4.5, -5.2, 0.6), (4.3, -5.9, 0.6), (4.4, -5.6, 1.0)], (3.4, -5.9, 0.9))
    return m


HOUSES = {f.__name__: f for f in (tinsel, wobbly, crookwood, studio, workshop, teapot, bungalow, saucer, topsy, foxglove, saloon, keep)}


def render(ob, out):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 12
    sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = 520, 460
    sc.view_settings.view_transform = "Standard"
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.85, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sun.data.energy = 2.6
    sun.rotation_euler = (0.8, 0.2, -0.5)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.lens = 42
    cam.location = (13, -23, 17)
    cam.rotation_euler = (Vector((0, 0, 4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for o in (sun, cam):
        sc.collection.objects.link(o)
    sc.camera = cam
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def main(argv):
    out = argv[0]
    picked = [a for a in argv[1:] if not a.startswith("--")] or list(HOUSES)
    for name in picked:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        m = HOUSES[name]()
        far = max(math.hypot(v.co.x, v.co.y) for v in m.bm.verts)
        assert far <= 10, f"{name} reaches {far:.1f} m"
        for f in list(m.bm.faces):
            if f.calc_area() < 1e-6:
                m.bm.faces.remove(f)
        used = {f.material_index for f in m.bm.faces}
        ob = m.finish(name, "HID_", (0, 0))
        for i, mat in enumerate(ob.data.materials):
            if mat.name.startswith("HID_Glow"):
                s = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
                s.inputs["Emission Color"].default_value = s.inputs["Base Color"].default_value
                s.inputs["Emission Strength"].default_value = 0.6
        assert used
        ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{out}/{name}.glb", export_format="GLB", use_selection=True)
        if "--render" in argv:
            render(ob, f"{out}/{name}.png")


main(sys.argv[1:])
