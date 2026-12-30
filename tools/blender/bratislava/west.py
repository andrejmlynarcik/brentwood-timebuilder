"""The landmarks of Bratislava's three western districts: Devín Castle, the Botanical Garden of
Comenius University and Bratislava Zoo in Karlova Ves, and the churches of Sts Cosmas and Damian
and of the Holy Spirit in Dúbravka.

Each model is built in the frame of its real plot (centroid c, long axis u, left axis v):
local (a, b, z) is c + u*a + v*b at height z. Sources and guesses are in docs/build/west.md.

Usage: blender --background --python tools/blender/bratislava/west.py -- <out folder> [names...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    HERE
except NameError:
    pass
sys.path.insert(0, HERE)
from centres import outer, plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from mlynske import plot_shape  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
try:
    OUT
except NameError:
    OUT = os.path.join(REPO, "public", "models")
try:
    ONLY
except NameError:
    ONLY = None
os.makedirs(OUT, exist_ok=True)

AREA = {"devincastle": 1042534, "botanicka": 1053833, "zoo": 1000620, "kozma": 1045479, "duchsvaty": 1048442}

COLOURS = {
    "Wall": "ece9e2", "WallWarm": "e9d8b4", "Cream": "eadfc6", "Stone": "b6ad9a", "StoneLt": "cfc6b2", "StoneDk": "8f8879",
    "Rock": "9c9484", "RockDk": "837b6c", "RockLt": "b8b09c", "Trim": "f5f1e6", "White": "f3f1ea", "Plinth": "9a9588",
    "Tile": "b3573c", "TileDk": "8d4634", "RoofBrown": "6d4a3b", "RoofGrey": "8c999f", "RoofMetal": "9ba7ad", "RoofLt": "c2cbd0",
    "RoofDark": "5c666b", "Copper": "6f9a86", "Glass": "3f5b68", "GlassDk": "263b45", "GlassBlue": "7b9eb0", "GlassPale": "a3c0c8",
    "GlassRoof": "b7d1d0", "GlassGold": "e8b64a", "Frame": "f1eee4", "Wood": "6a4028", "WoodDk": "3f2a1c", "WoodLt": "b08a60",
    "Dark": "2b2d2f", "Iron": "3b3f42", "Steel": "7c858a", "SteelSign": "59646a", "SteelDk": "3f474b", "Brass": "c29a42",
    "Gold": "d8aa3a", "Red": "b0242b", "RedDark": "7d1d24", "BannerGreen": "4a8c4f", "BannerRed": "b8322c",
    "Yellow": "e2b25c", "YellowLt": "edc87b", "Grass": "6f9552", "GrassDk": "567a42", "Leaf": "4e7b44", "LeafLt": "6b9854",
    "Pine": "3d6a48", "Trunk": "5b4633", "FlowerRed": "c23a3a", "FlowerYellow": "e3bd45", "FlowerWhite": "f2eedf", "FlowerPurple": "8a5aa8",
    "Pave": "c9c1ae", "PaveDk": "a9a290", "PaveLight": "d8d2c2", "Water": "5f8296", "Letters": "fbf6e6", "Board": "f3efe4",
    "SignDk": "25292c", "Navy": "1f3550", "WindowWarm": "fff0c8", "Sill": "d6c8ab", "WoodFence": "c9a978",
}
WEST_GLOW = {
    "Glass": 0.05, "Shop": 0.22, "Letters": 0.32, "White": 0.04, "GlassPale": 0.06, "GlassRoof": 0.1,
    "GlassGold": 0.55, "Gold": 0.15, "WindowWarm": 0.7, "GlassBlue": 0.08,
}


def frame(s):
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    return p, c, u, v, long, wide


def P(c, u, v, a, b, z=0.0):
    q = c + u * a + v * b
    return (q.x, q.y, z)


def abox(h, mat, c, u, v, a0, a1, b0, b1, z0, z1):
    at = c + u * ((a0 + a1) / 2) + v * ((b0 + b1) / 2)
    h.block(mat, (at.x, at.y), u, abs(a1 - a0), abs(b1 - b0), z0, z1)


def face_ab(h, mat, c, u, v, pts, out_ab=(0, 0, 1)):
    """One flat face from (a, b, z) points, turned to face out_ab in the plot frame."""
    out = u * out_ab[0] + v * out_ab[1]
    h.face(mat, [P(c, u, v, *p) for p in pts], (out.x, out.y, out_ab[2] if len(out_ab) > 2 else 0))


def wall_ab(h, c, u, v, a0, b0, a1, b1, z):
    q0, q1 = P(c, u, v, a0, b0, z), P(c, u, v, a1, b1, z)
    return h.wall((q0[0], q0[1]), (q1[0], q1[1]))


def gable_roof(h, mat, c, u, v, a0, a1, b0, b1, ze, zr, ridge_along="a", over=0.45, ribs=0, rib_mat="Trim"):
    """Gable roof over a rectangle in the plot frame, with optional ribs on both slopes."""
    A0, A1, B0, B1 = a0 - over, a1 + over, b0 - over, b1 + over
    if ridge_along == "a":
        bm = (b0 + b1) / 2
        face_ab(h, mat, c, u, v, [(A0, B0, ze), (A1, B0, ze), (A1, bm, zr), (A0, bm, zr)], (0, -0.3, 1))
        face_ab(h, mat, c, u, v, [(A0, B1, ze), (A1, B1, ze), (A1, bm, zr), (A0, bm, zr)], (0, 0.3, 1))
        face_ab(h, mat, c, u, v, [(A0, B0, ze), (A0, B1, ze), (A0, bm, zr)], (-1, 0, 0.2))
        face_ab(h, mat, c, u, v, [(A1, B0, ze), (A1, B1, ze), (A1, bm, zr)], (1, 0, 0.2))
        abox(h, rib_mat, c, u, v, A0, A1, bm - 0.11, bm + 0.11, zr - 0.05, zr + 0.16)
        for k in range(ribs):
            a = a0 + (a1 - a0) * (k + 0.5) / ribs
            for s, bb, bb2 in ((-1, B0, bm), (1, B1, bm)):
                face_ab(h, rib_mat, c, u, v, [(a - 0.12, bb, ze + 0.06), (a + 0.12, bb, ze + 0.06), (a + 0.12, bb2, zr + 0.06), (a - 0.12, bb2, zr + 0.06)], (0, s * 0.3, 1))
    else:
        am = (a0 + a1) / 2
        face_ab(h, mat, c, u, v, [(A0, B0, ze), (am, B0, zr), (am, B1, zr), (A0, B1, ze)], (-0.3, 0, 1))
        face_ab(h, mat, c, u, v, [(A1, B0, ze), (am, B0, zr), (am, B1, zr), (A1, B1, ze)], (0.3, 0, 1))
        face_ab(h, mat, c, u, v, [(A0, B0, ze), (A1, B0, ze), (am, B0, zr)], (0, -1, 0.2))
        face_ab(h, mat, c, u, v, [(A0, B1, ze), (A1, B1, ze), (am, B1, zr)], (0, 1, 0.2))
        abox(h, rib_mat, c, u, v, am - 0.11, am + 0.11, B0, B1, zr - 0.05, zr + 0.16)
        for k in range(ribs):
            b = b0 + (b1 - b0) * (k + 0.5) / ribs
            for s, aa, aa2 in ((-1, A0, am), (1, A1, am)):
                face_ab(h, rib_mat, c, u, v, [(aa, b - 0.12, ze + 0.06), (aa, b + 0.12, ze + 0.06), (aa2, b + 0.12, zr + 0.06), (aa2, b - 0.12, zr + 0.06)], (s * 0.3, 0, 1))


def tree(h, c, u, v, a, b, z=0.3, r=1.8, high=6.5, kind=0, leaf="Leaf"):
    q = c + u * a + v * b
    h.block("Trunk", (q.x, q.y), u, 0.28, 0.28, z, z + high * 0.45)
    mat = "Pine" if kind == 0 else leaf
    if kind == 0:
        h.prism(mat, h.ngon(7, r, q.x, q.y), z + high * 0.28, z + high * 0.72)
        h.cone(mat, [(q.x + r * 0.72 * math.cos(2 * math.pi * i / 7), q.y + r * 0.72 * math.sin(2 * math.pi * i / 7), z + high * 0.65) for i in range(7)], (q.x, q.y, z + high))
    else:
        h.prism(mat, h.ngon(7, r, q.x, q.y), z + high * 0.42, z + high * 0.8)
        h.cone("LeafLt", [(q.x + r * 0.72 * math.cos(2 * math.pi * i / 7), q.y + r * 0.72 * math.sin(2 * math.pi * i / 7), z + high * 0.75) for i in range(7)], (q.x, q.y, z + high))


def ellipse(a0, b0, ra, rb, n=18, phase=0.0):
    return [(a0 + ra * math.cos(phase + 2 * math.pi * i / n), b0 + rb * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


def flat_ngon(h, mat, c, u, v, a0, b0, r, z, n=10, ry=None):
    ry = r if ry is None else ry
    q = c + u * a0 + v * b0
    h.prism(mat, [(q.x + u.x * r * math.cos(2 * math.pi * i / n) + v.x * ry * math.sin(2 * math.pi * i / n),
                   q.y + u.y * r * math.cos(2 * math.pi * i / n) + v.y * ry * math.sin(2 * math.pi * i / n)) for i in range(n)], z, z + 0.04)


# ------------------------------------------------------------------------------ Devín Castle
def devincastle(h, s):
    """Devín Castle (plot 1042534): a green castle park on the real plot, its rock crag with the
    upper castle walls and palace ruin, a round corner tower, the Maiden Tower on its rock needle,
    the long lower curtain wall with towers, a visitor house, paths and trees."""
    p, c, u, v, long, wide = frame(s)
    h.shell("GrassDk", p, 0.0, 0.4)
    h.lid("Grass", p, 0.4)

    def ground(a0, b0, ra, rb, n, phase):
        pts = []
        for i in range(n):
            t = phase + 2 * math.pi * i / n
            k = 0.86 + 0.14 * math.sin(3.1 * t + 0.7)
            pts.append((a0 + ra * k * math.cos(t), b0 + rb * k * math.sin(t)))
        return pts

    def crag(a0, b0, ra, rb, n, phase, mat, z0, z1):
        q = c + u * a0 + v * b0
        poly = [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ground(0, 0, ra, rb, n, phase)]
        h.prism(mat, poly, z0, z1)

    # the rock, in three strata
    crag(-25, 50, 46, 33, 16, 0.3, "RockDk", 0.4, 4.6)
    crag(-25, 50, 34, 23, 16, 0.8, "Rock", 4.6, 7.2)
    crag(-25, 50, 26, 17, 14, 0.1, "RockLt", 7.2, 8.1)

    def box(mat, a0, a1, b0, b1, z0, z1):
        abox(h, mat, c, u, v, a0, a1, b0, b1, z0, z1)

    def merlons(a0, a1, b0, b1, z, along="a", n=5):
        for k in range(n):
            if along == "a":
                aa = a0 + (a1 - a0) * (k + 0.5) / n
                box("Stone", aa - 0.45, aa + 0.45, b0, b1, z, z + 0.75)
            else:
                bb = b0 + (b1 - b0) * (k + 0.5) / n
                box("Stone", a0, a1, bb - 0.45, bb + 0.45, z, z + 0.75)

    # upper castle: curtain walls with gaps, crenellations, palace ruin, towers
    Z = 8.1
    for b0, b1, top in ((40.0, 46.0, 13.6), (51.0, 60.0, 14.2)):
        box("Stone", -42.2, -40.9, b0, b1, Z, top)
        merlons(-42.2, -40.9, b0, b1, top, "b", max(2, round((b1 - b0) / 1.8)))
    for a0, a1, top in ((-42.0, -34.0, 14.6), (-30.0, -20.0, 13.2), (-16.0, -10.0, 12.0)):
        box("Stone", a0, a1, 58.9, 60.2, Z, top)
        merlons(a0, a1, 58.9, 60.2, top, "a", max(2, round((a1 - a0) / 1.8)))
    for a0, a1, top in ((-42.0, -30.0, 12.6), (-24.0, -10.0, 11.6)):
        box("Stone", a0, a1, 39.8, 41.1, Z, top)
        merlons(a0, a1, 39.8, 41.1, top, "a", max(2, round((a1 - a0) / 1.8)))
    for b0, b1, top in ((41.0, 48.0, 11.0), (52.0, 59.0, 12.2)):
        box("Stone", -11.3, -10.0, b0, b1, Z, top)

    # palace ruin: four broken walls
    PZ0, PZ1 = Z, 15.2
    for a0, a1, b0, b1, top in ((-34.5, -33.3, 46.0, 56.0, 14.2), (-22.7, -21.5, 46.0, 56.0, 15.4),
                                (-33.3, -22.7, 54.8, 56.0, 15.0), (-33.3, -22.7, 46.0, 47.2, 13.4)):
        box("StoneLt", a0, a1, b0, b1, PZ0, top)
    merlons(-33.3, -22.7, 54.8, 56.0, 15.0, "a", 6)
    merlons(-22.7, -21.5, 46.0, 56.0, 15.4, "b", 5)
    # tall dark windows of the palace on the east face
    for b in (48.2, 51.0, 53.8):
        for zz in (10.0, 12.1):
            face_ab(h, "Dark", c, u, v, [(-21.48, b - 0.35, zz), (-21.48, b + 0.35, zz), (-21.48, b + 0.35, zz + 1.2), (-21.48, b - 0.35, zz + 1.2)], (1, 0, 0))
    # inner cross wall and well
    box("Stone", -33.3, -28.0, 50.5, 51.5, Z, 12.3)
    flat_ngon(h, "StoneDk", c, u, v, -28.0, 44.0, 1.1, Z, 8)
    flat_ngon(h, "Water", c, u, v, -28.0, 44.0, 0.8, Z + 0.05, 8)

    # round corner tower and square west tower
    q = c + u * -40.0 + v * 58.2
    h.prism("Stone", h.ngon(10, 3.2, q.x, q.y), Z, 17.6)
    h.prism("StoneDk", h.ngon(10, 3.35, q.x, q.y), 17.6, 18.0)
    for k in range(6):
        t = 2 * math.pi * k / 6
        box("Stone", -40.0 + 2.9 * math.cos(t) - 0.35, -40.0 + 2.9 * math.cos(t) + 0.35, 58.2 + 2.9 * math.sin(t) - 0.35, 58.2 + 2.9 * math.sin(t) + 0.35, 18.0, 18.7)
    for zz in (10.2, 13.3):
        face_ab(h, "Dark", c, u, v, [(-43.2, 57.1, zz), (-43.2, 57.8, zz), (-43.2, 57.8, zz + 1.0), (-43.2, 57.1, zz + 1.0)], (-1, 0, 0))
    box("Stone", -15.0, -11.0, 39.0, 43.0, Z, 15.6)
    merlons(-15.0, -11.0, 39.0, 43.0, 15.6, "b", 2)

    # Maiden Tower on its rock needle, with a low connecting wall from the crag
    crag(10, 41, 6.4, 5.4, 10, 0.4, "RockDk", 0.4, 4.2)
    crag(10, 41, 4.4, 3.8, 10, 1.0, "Rock", 4.2, 6.4)
    box("Stone", 7.9, 12.1, 38.9, 43.1, 6.4, 15.2)
    merlons(7.9, 12.1, 38.9, 43.1, 15.2, "a", 3)
    for zz in (8.4, 11.4):
        face_ab(h, "Dark", c, u, v, [(7.88, 40.4, zz), (7.88, 41.0, zz), (7.88, 41.0, zz + 0.9), (7.88, 40.4, zz + 0.9)], (-1, 0, 0))
    box("Stone", -9.5, 2.0, 38.0, 39.2, 4.0, 8.3)
    box("Stone", 2.0, 8.2, 39.0, 40.2, 4.0, 7.6)

    # long lower curtain wall running north down the slope, with two square towers
    for a0, a1, b0, b1, z0, z1 in ((-76.0, -62.0, 46.7, 47.9, 2.6, 6.4), (-57.0, -44.0, 47.7, 48.9, 3.6, 7.8)):
        box("Stone", a0, a1, b0, b1, z0, z1)
    for a0, a1, b0, b1, z0, z1 in ((-78.0, -72.5, 44.2, 50.4, 2.0, 8.6), (-60.0, -55.0, 45.0, 51.6, 3.0, 9.2)):
        box("StoneLt", a0, a1, b0, b1, z0, z1)
        merlons(a0, a1, b0, b1, z1, "a", 2)
    box("Stone", -46.0, -42.0, 49.0, 58.0, 4.5, 8.2)

    # visitor house at the foot of the hill: cream walls, timber gallery, hipped terracotta roof
    HZ = 0.45
    box("WallWarm", 43.0, 57.0, 42.0, 50.0, HZ, 4.2)
    box("Plinth", 42.9, 57.1, 41.9, 50.1, HZ, 1.0)
    gable_roof(h, "Tile", c, u, v, 43.0, 57.0, 42.0, 50.0, 4.2, 6.9, "a", 0.6, ribs=4, rib_mat="TileDk")
    aw = wall_ab(h, c, u, v, 43.0, 41.88, 57.0, 41.88, 0)
    h.pane("WoodLt", aw, 0, aw.len, 2.4, 4.0, 0.08)
    h.pane("Trim", aw, 0, aw.len, 2.32, 2.44, 0.12)
    for k in range(7):
        ss = aw.len * (k + 0.5) / 7
        h.pane("WoodDk", aw, ss - 0.07, ss + 0.07, 2.4, 4.0, 0.12)
        h.pane("GlassDk", aw, ss - 0.75, ss + 0.75, 1.0, 2.25, 0.07)
        h.pane("Trim", aw, ss - 0.86, ss + 0.86, 0.9, 1.0, 0.12)
        h.pane("WoodDk", aw, ss - 0.05, ss + 0.05, 1.0, 2.25, 0.1)
    h.pane("SignDk", aw, aw.len / 2 - 5.0, aw.len / 2 + 5.0, 2.7, 3.6, 0.16)
    h.text(aw, aw.len / 2, 2.84, 0.52, "HRAD DEVÍN", "Letters", 0.19, most=8.8)
    # two small wings behind the house
    box("WallWarm", 46.0, 54.0, 50.0, 53.5, HZ, 3.4)
    gable_roof(h, "Tile", c, u, v, 46.0, 54.0, 50.0, 53.5, 3.4, 5.0, "a", 0.35, ribs=2, rib_mat="TileDk")

    # paths
    def path(pts, w=2.0, z=0.52):
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            da, db = a1 - a0, b1 - b0
            ln = math.hypot(da, db) or 1
            pa, pb = -db / ln * w / 2, da / ln * w / 2
            face_ab(h, "PaveLight", c, u, v, [(a0 - pa, b0 - pb, z), (a1 - pa, b1 - pb, z), (a1 + pa, b1 + pb, z), (a0 + pa, b0 + pb, z)])

    path([(42, 40), (30, 33), (14, 30), (-6, 32), (-20, 35)])
    path([(14, 30), (10, 33)])
    path([(42, 40), (58, 28), (70, 6)])
    path([(-30, 34), (-32, 40)], 2.4)

    # trees on the slopes
    for a, b, r, hh, k in (
        (-84, 20, 2.2, 7.5, 0), (-76, -18, 2.4, 8.0, 1), (-58, 12, 2.0, 7.0, 1), (-46, -30, 2.6, 9.0, 0), (-28, 5, 2.4, 8.0, 1),
        (-8, 10, 2.8, 9.5, 0), (12, 2, 2.4, 8.4, 1), (30, 8, 2.8, 9.0, 0), (48, 10, 2.2, 7.6, 1), (64, 20, 2.4, 8.2, 1),
        (70, 42, 2.2, 7.4, 0), (78, 62, 2.6, 8.6, 1), (56, 72, 2.8, 9.0, 0), (28, 76, 2.4, 8.2, 1), (2, 74, 2.4, 8.0, 0),
        (-24, 82, 2.6, 8.8, 1), (-52, 78, 2.2, 7.6, 0), (-74, 66, 2.4, 8.0, 1), (-94, 44, 2.2, 7.4, 0), (-92, -6, 2.4, 8.0, 1),
        (-64, -28, 2.2, 7.8, 1), (-40, 28, 2.0, 7.0, 1), (28, 54, 2.2, 7.8, 0), (38, 68, 2.0, 7.2, 1),
    ):
        tree(h, c, u, v, a, b, 0.45, r, hh, k)


# ------------------------------------------------------------------------------ Botanical Garden
def glasshouse(h, c, u, v, a0, a1, b0, b1, eave, ridge, ridge_along="a", ribs=4, mat_wall="GlassPale"):
    """A glazed conservatory wing on a pale stone plinth, with white frame, glass gable roof and ribs."""
    abox(h, "Plinth", c, u, v, a0 - 0.12, a1 + 0.12, b0 - 0.12, b1 + 0.12, 0.3, 0.95)
    abox(h, mat_wall, c, u, v, a0, a1, b0, b1, 0.95, eave)
    # white frame: eaves band, base band and mullions
    abox(h, "Frame", c, u, v, a0 - 0.08, a1 + 0.08, b0 - 0.08, b1 + 0.08, 0.86, 1.04)
    abox(h, "Frame", c, u, v, a0 - 0.08, a1 + 0.08, b0 - 0.08, b1 + 0.08, eave - 0.16, eave + 0.04)
    if ridge_along == "a":
        n = max(2, round((a1 - a0) / 2.6))
        for k in range(n + 1):
            aa = a0 + (a1 - a0) * k / n
            for bb in (b0 - 0.07, b1 + 0.07 - 0.14):
                abox(h, "Frame", c, u, v, aa - 0.08, aa + 0.08, bb, bb + 0.14, 0.95, eave)
                abox(h, "Frame", c, u, v, aa - 0.08, aa + 0.08, bb, bb + 0.14, 0.95, eave)
        for bb in (b0 - 0.07, b1 - 0.07):
            abox(h, "Frame", c, u, v, a0 - 0.07, a1 + 0.07, bb, bb + 0.14, 0.95, eave)
    else:
        n = max(2, round((b1 - b0) / 2.6))
        for k in range(n + 1):
            bb = b0 + (b1 - b0) * k / n
            for aa in (a0 - 0.07, a1 - 0.07):
                abox(h, "Frame", c, u, v, aa, aa + 0.14, bb - 0.08, bb + 0.08, 0.95, eave)
        for aa in (a0 - 0.07, a1 - 0.07):
            abox(h, "Frame", c, u, v, aa, aa + 0.14, b0 - 0.07, b1 + 0.07, 0.95, eave)
    gable_roof(h, "GlassRoof", c, u, v, a0, a1, b0, b1, eave + 0.02, ridge, ridge_along, over=0.22, ribs=ribs, rib_mat="Frame")


def botanicka(h, s):
    """Botanical Garden of Comenius University (plot 1053833): the comb-shaped conservatory complex
    of glasshouses on the real plot, with pale glass walls, white frames and glass gable roofs, plus
    the red garden gate and green 'BOTANICKÁ ZÁHRADA UK' banner on the entrance front."""
    p, c, u, v, long, wide = frame(s)
    h.shell("PaveDk", p, 0.0, 0.3)
    h.lid("Pave", p, 0.3)
    # long spine range east-west and its five northern wings, central wide wing, southern pavilion
    glasshouse(h, c, u, v, -24.2, 24.2, -3.2, 1.2, 3.2, 4.3, "a", ribs=9)
    for a0, a1, b1, eave, ridge in ((-23.5, -14.2, 16.0, 2.9, 4.9), (-12.5, -9.0, 16.0, 2.7, 4.4), (-5.1, 2.3, 18.4, 3.1, 5.4), (6.2, 13.2, 16.1, 2.9, 4.9), (14.9, 21.5, 16.2, 2.9, 4.9)):
        glasshouse(h, c, u, v, a0, a1, 1.3, b1, eave, ridge, "b", ribs=5)
    glasshouse(h, c, u, v, -9.2, 10.2, -18.6, -3.3, 3.2, 5.8, "b", ribs=5)
    # central wide wing gets a small glazed lantern
    abox(h, "Frame", c, u, v, -3.3, 0.5, 7.4, 11.1, 5.0, 6.25)
    abox(h, "GlassPale", c, u, v, -3.05, 0.25, 7.65, 10.85, 5.05, 6.05)
    gable_roof(h, "GlassRoof", c, u, v, -3.3, 0.5, 7.4, 11.1, 6.25, 6.9, "b", over=0.18, ribs=2, rib_mat="Frame")

    # red entrance posts and green banner on the southern pavilion front
    bf = -18.6
    for a in (-6.3, 6.7):
        abox(h, "BannerRed", c, u, v, a - 0.16, a + 0.16, bf - 0.55, bf - 0.25, 0.3, 6.3)
        abox(h, "SteelDk", c, u, v, a - 0.34, a + 0.34, bf - 0.64, bf - 0.16, 0.3, 0.52)
    abox(h, "SteelDk", c, u, v, -6.5, 6.9, bf - 0.48, bf - 0.32, 6.14, 6.3)
    wg = wall_ab(h, c, u, v, -5.9, bf - 0.46, 6.3, bf - 0.46, 0)
    h.pane("BannerGreen", wg, 0, wg.len, 0.55, 1.42, 0.06)
    h.text(wg, wg.len / 2, 0.68, 0.52, "BOTANICKÁ ZÁHRADA UK", "Letters", 0.1, most=wg.len - 0.8)
    # red iron fence and gate leaves either side of the entrance
    for a0, a1 in ((-12.4, -6.3), (6.7, 13.0)):
        aw = wall_ab(h, c, u, v, a0, bf - 0.35, a1, bf - 0.35, 0)
        h.pane("BannerRed", aw, 0, aw.len, 0.35, 2.25, 0.06)
        for k in range(max(2, round(aw.len / 0.5))):
            ss = aw.len * (k + 0.5) / max(2, round(aw.len / 0.5))
            h.pane("SteelDk", aw, ss - 0.14, ss + 0.14, 0.28, 2.42, 0.09)
        for aa in (a0, a1):
            abox(h, "Plinth", c, u, v, aa - 0.22, aa + 0.22, bf - 0.55, bf - 0.15, 0.3, 2.65)
    # a row of clipped box bushes and flowers in front of the fence and on the roof terrace
    for a, mat, r in ((-15.0, "Leaf", 0.7), (-13.2, "FlowerYellow", 0.5), (-11.0, "Leaf", 0.7), (-8.8, "FlowerRed", 0.55),
                      (8.6, "Leaf", 0.7), (10.8, "FlowerYellow", 0.5), (12.8, "Leaf", 0.7), (14.8, "FlowerPurple", 0.5)):
        flat_ngon(h, mat, c, u, v, a, bf - 1.05, r, 0.3, 8)
    # small name board at the gate
    abox(h, "WoodDk", c, u, v, -8.0, -7.5, bf - 1.0, bf - 0.86, 0.3, 1.55)
    abox(h, "Board", c, u, v, -8.15, -7.35, bf - 1.04, bf - 0.94, 1.15, 1.85)


# ------------------------------------------------------------------------------ ZOO Bratislava
def profile_piece(h, mat, c, u, v, a0, thick, pts):
    """A flat silhouette piece (b, z) extruded through a thin thickness along a at a0."""
    n = len(pts)
    front = [P(c, u, v, a0 - thick / 2, b, z) for b, z in pts]
    back = [P(c, u, v, a0 + thick / 2, b, z) for b, z in pts]
    verts = front + back
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    h.solid(mat, verts, faces)


def zoo_animal(h, c, u, v, a0, kind, mat="SteelSign", th=0.3):
    """Steel silhouette animals on the zoo entrance beam, in the (b, z) plane at a0."""
    def pc(b0, b1, z0, z1, lean=0.0):
        profile_piece(h, mat, c, u, v, a0, th, [(b0, z0), (b1, z0), (b1 + lean, z1), (b0 + lean, z1)])

    if kind == "giraffe":
        for b0 in (0.5, 2.9):
            pc(b0, b0 + 0.45, 9.1, 10.2, 0.1)
        pc(0.2, 3.9, 10.0, 11.55)
        pc(0.2, 0.7, 11.2, 11.75)
        pc(1.3, 2.45, 11.4, 15.2, -2.1)
        pc(-1.35, -0.05, 15.05, 15.8, 0.2)
        pc(-1.45, -1.05, 16.0, 16.6, 0.05)
        pc(-0.95, -0.6, 16.0, 16.6, 0.05)
        pc(3.8, 4.1, 9.35, 10.9, 0.5)
    elif kind == "antelope":
        for b0 in (-7.6, -6.7, -5.0, -4.1):
            pc(b0, b0 + 0.38, 9.1, 10.0, 0.05)
        pc(-7.9, -4.0, 9.8, 11.15)
        pc(-7.9, -7.1, 11.0, 12.3, -0.8)
        pc(-8.1, -7.0, 12.0, 12.65, -0.2)
        pc(-8.0, -7.75, 12.55, 13.7, 0.35)
        pc(-7.35, -7.1, 12.55, 13.7, 0.35)
        pc(-4.6, -4.5, 10.5, 11.6, 0.4)
    elif kind == "elephant":
        for b0 in (5.2, 6.0, 8.0, 8.8):
            pc(b0, b0 + 0.5, 9.1, 10.0)
        pc(5.0, 9.4, 9.8, 11.65)
        pc(5.6, 6.7, 10.9, 11.8)
        pc(9.0, 10.5, 10.1, 11.75, -0.15)
        pc(10.1, 10.7, 9.45, 11.3, 0.25)
        pc(10.3, 10.85, 9.1, 9.55, 0.25)
        pc(9.5, 9.9, 10.7, 11.65, 0.1)
    elif kind == "bigcat":
        for b0, z0, z1 in ((-12.6, 9.1, 10.0), (-11.7, 9.1, 10.05), (-10.3, 9.1, 10.0), (-9.4, 9.1, 9.9)):
            pc(b0, b0 + 0.42, z0, z1, 0.1)
        pc(-13.0, -9.1, 9.75, 10.95)
        pc(-13.8, -12.5, 10.3, 11.35, -0.25)
        pc(-14.1, -12.5, 11.2, 11.7, -0.15)
        pc(-9.6, -8.9, 10.3, 11.15, 0.25)
        pc(-13.7, -13.5, 10.15, 10.75, 0.1)


def zoo(h, s):
    """ZOO Bratislava (plot 1000620): the entrance strip with four steel posts carrying the beam and
    the cut-out animal silhouettes (big cat, antelope, giraffe, elephant), the ticket house with
    cream walls, brown hipped roof and ZOO sign, timber fence panels, paved path and trees."""
    p, c, u, v, long, wide = frame(s)
    h.shell("PaveDk", p, 0.0, 0.3)
    h.lid("Pave", p, 0.3)
    # central path
    face_ab(h, "PaveLight", c, u, v, [(-66, -3.2, 0.34), (66, -3.2, 0.34), (66, 3.2, 0.34), (-66, 3.2, 0.34)])
    # gate at a = 10, across the strip
    GA = 10.0
    for b in (-10.8, -3.7, 3.7, 10.8):
        abox(h, "Steel", c, u, v, GA - 0.32, GA + 0.32, b - 0.32, b + 0.32, 0.3, 9.15)
        abox(h, "SteelDk", c, u, v, GA - 0.45, GA + 0.45, b - 0.45, b + 0.45, 0.3, 0.55)
        # diagonal braces
        profile_piece(h, "SteelDk", c, u, v, GA, 0.16, [(b - 2.4, 0.5), (b - 2.15, 0.5), (b - 0.2, 5.9), (b - 0.45, 5.9)])
        profile_piece(h, "SteelDk", c, u, v, GA, 0.16, [(b + 2.4, 0.5), (b + 2.15, 0.5), (b + 0.2, 5.9), (b + 0.45, 5.9)])
    abox(h, "SteelDk", c, u, v, GA - 0.35, GA + 0.35, -13.2, 13.2, 8.35, 9.15)
    abox(h, "Steel", c, u, v, GA - 0.3, GA + 0.3, -13.2, 13.2, 9.15, 9.32)
    for kind in ("bigcat", "antelope", "giraffe", "elephant"):
        zoo_animal(h, c, u, v, GA, kind)
    # low turnstiles and gates under the beam
    for b in (-7.2, 0.0, 7.2):
        abox(h, "SteelDk", c, u, v, GA - 0.08, GA + 0.08, b - 0.9, b + 0.9, 0.3, 1.35)
        abox(h, "Steel", c, u, v, GA - 0.12, GA + 0.12, b - 1.0, b + 1.0, 1.35, 1.45)
    # ticket house on the south-east side of the gate: a = 20..36, b = -17..-5
    H0, H1, B0, B1 = 19.0, 35.0, -17.0, -5.6
    abox(h, "Cream", c, u, v, H0, H1, B0, B1, 0.3, 4.3)
    abox(h, "Plinth", c, u, v, H0 - 0.1, H1 + 0.1, B0 - 0.1, B1 + 0.1, 0.3, 1.1)
    abox(h, "Trim", c, u, v, H0 - 0.12, H1 + 0.12, B0 - 0.12, B1 + 0.12, 4.05, 4.32)
    gable_roof(h, "RoofBrown", c, u, v, H0, H1, B0, B1, 4.32, 7.2, "a", 0.65, ribs=5, rib_mat="RoofBrown")
    # roof dormer on the front slope
    abox(h, "Cream", c, u, v, 25.4, 28.6, B0 - 0.45, B0 + 1.2, 5.35, 6.75)
    gable_roof(h, "RoofBrown", c, u, v, 25.4, 28.6, B0 - 0.45, B0 + 1.2, 6.75, 7.35, "a", 0.15, ribs=0)
    # front facade (facing -b) with windows, door and the ZOO sign
    wf = wall_ab(h, c, u, v, H0, B0 - 0.14, H1, B0 - 0.14, 0)
    for ss, ww, z0, z1, mat in ((2.6, 1.05, 1.35, 3.05, "GlassDk"), (5.2, 1.05, 1.35, 3.05, "GlassDk"), (7.9, 1.05, 1.35, 3.05, "GlassDk"),
                                 (11.8, 1.25, 1.05, 3.1, "WoodLt"), (13.1, 0.75, 1.65, 2.7, "GlassDk"), (14.8, 1.05, 1.35, 3.05, "GlassDk")):
        h.pane("Trim", wf, ss - ww / 2 - 0.14, ss + ww / 2 + 0.14, z0 - 0.14, z1 + 0.14, 0.06)
        h.pane(mat, wf, ss - ww / 2, ss + ww / 2, z0, z1, 0.09)
        h.pane("WoodDk", wf, ss - 0.035, ss + 0.035, z0, z1, 0.11)
        h.pane("WoodDk", wf, ss - ww / 2, ss + ww / 2, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, 0.11)
        h.pane("Sill", wf, ss - ww / 2 - 0.22, ss + ww / 2 + 0.22, z0 - 0.24, z0 - 0.1, 0.17)
    h.pane("WoodLt", wf, 11.65, 12.95, 3.14, 3.85, 0.1)
    h.text(wf, 12.3, 3.24, 0.4, "ZOO BRATISLAVA", "Dark", 0.14, most=1.25)
    # ticket window blind and opening hours board
    h.pane("GlassDk", wf, 0.5, 2.7, 1.3, 2.55, 0.1)
    h.pane("Trim", wf, 0.38, 2.82, 2.55, 2.7, 0.15)
    # side facade with tall windows
    wa = wall_ab(h, c, u, v, H0 - 0.14, B1, H0 - 0.14, B0, 0)
    for ss in (2.6, 6.0, 9.4):
        h.pane("Trim", wa, ss - 0.64, ss + 0.64, 1.35, 3.3, 0.07)
        h.pane("GlassDk", wa, ss - 0.5, ss + 0.5, 1.5, 3.15, 0.1)
        h.pane("WoodDk", wa, ss - 0.035, ss + 0.035, 1.5, 3.15, 0.12)
        h.pane("WoodDk", wa, ss - 0.5, ss + 0.5, 2.3, 2.37, 0.12)

    # timber fence panels along the path either side of the gate
    for a0, a1, bf in ((-52, -1, -15.2), (-52, -1, 15.2), (38, 64, -15.2), (38, 64, 15.2), (14, 18, -13.4), (14, 18, 13.4)):
        abox(h, "WoodFence", c, u, v, a0, a1, bf - 0.12, bf + 0.12, 0.3, 2.35)
        n = max(2, round(abs(a1 - a0) / 4.2))
        for k in range(n + 1):
            aa = a0 + (a1 - a0) * k / n
            abox(h, "WoodDk", c, u, v, aa - 0.16, aa + 0.16, bf - 0.2, bf + 0.2, 0.3, 2.65)
    # benches, planters, signboard and trees
    for a, b in ((22.5, 6.5), (31.0, 7.0), (-10.0, -8.0), (-20.0, 8.4)):
        abox(h, "WoodLt", c, u, v, a - 1.1, a + 1.1, b - 0.3, b + 0.3, 0.75, 0.85)
        abox(h, "Iron", c, u, v, a - 0.9, a - 0.75, b - 0.25, b + 0.25, 0.3, 0.75)
        abox(h, "Iron", c, u, v, a + 0.75, a + 0.9, b - 0.25, b + 0.25, 0.3, 0.75)
    # information board
    abox(h, "WoodDk", c, u, v, 16.2, 17.1, -11.4, -11.25, 0.3, 2.3)
    abox(h, "Board", c, u, v, 15.6, 17.8, -11.55, -11.38, 1.25, 2.75)
    for k in range(4):
        abox(h, "Dark", c, u, v, 15.85, 17.55 - k * 0.25, -11.6, -11.56, 2.45 - k * 0.25, 2.52 - k * 0.25)
    for a, b, r, hh, k in ((-58, -9, 2.0, 7.5, 0), (-56, 9, 2.2, 8.0, 1), (-40, 10, 2.4, 8.4, 1), (-34, -10, 2.2, 7.6, 0),
                           (-22, 11, 2.0, 7.4, 1), (-14, -11, 2.2, 7.8, 0), (-2, 11, 2.4, 8.4, 1), (4, -11, 2.0, 7.2, 1),
                           (38, 10, 2.2, 8.0, 0), (48, -10, 2.4, 8.4, 1), (54, 9, 2.2, 7.8, 0), (60, -8, 2.0, 7.5, 1),
                           (44, 12, 1.5, 5.6, 1), (-48, 12, 1.5, 5.8, 1), (24, 11, 1.4, 5.2, 0)):
        tree(h, c, u, v, a, b, 0.3, r, hh, k)
    for a, b, mat, r in ((14.5, 8.8, "Leaf", 0.8), (18.0, -3.4, "FlowerYellow", 0.55), (28.0, 7.8, "FlowerRed", 0.55), (-6.5, 9.0, "Leaf", 0.7),
                         (-18.0, -7.5, "FlowerYellow", 0.55), (40.0, 9.2, "Leaf", 0.8), (8.5, -9.0, "FlowerPurple", 0.55)):
        flat_ngon(h, mat, c, u, v, a, b, r, 0.3, 8)


# ------------------------------------------------------------------------------ Church of Sts Cosmas and Damian
def kozma(h, s):
    """Church of Sts Cosmas and Damian, Dúbravka (plot 1045479): a yellow Baroque church with an
    elliptical nave and grey-green oval roof, a wide tower with white pilasters, arched portal,
    oval window, cornice, dark helmet roof with lantern and cross, and a low sacristy."""
    p, c, u, v, long, wide = frame(s)
    # elliptical nave
    nave = [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ellipse(1.6, 0.0, 10.8, 6.9, 24)]
    h.prism("Yellow", nave, 0.0, 7.5)
    h.prism("Trim", [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ellipse(1.6, 0.0, 11.05, 7.15, 24)], 7.35, 7.72)
    h.prism("Stone", [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ellipse(1.6, 0.0, 11.0, 7.1, 24)], 0.0, 0.75)
    # oval roof in three stages
    r1 = [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b, z) for a, b, z in [(a, b, 7.72) for a, b in ellipse(1.6, 0.0, 11.2, 7.3, 24)]]
    r2 = [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b, 9.25) for a, b in ellipse(1.6, 0.0, 7.2, 3.9, 24)]
    r3 = [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b, 10.35) for a, b in ellipse(1.6, 0.0, 2.6, 1.2, 24)]
    h.loft("RoofDark", r1, r2)
    h.loft("RoofDark", r2, r3)
    h.lid("RoofDark", Polygon([(x, y) for x, y, _ in r3]), 10.35)
    # white pilasters round the oval nave
    for t in (0.0, 0.55, -0.55, 1.05, -1.05, 1.55, -1.55, 2.05, -2.05, 2.6, -2.6, 3.14):
        a, b = 1.6 + 10.95 * math.cos(t), 7.05 * math.sin(t)
        if a < -8.6:
            continue
        q = c + u * a + v * b
        h.block("Trim", (q.x, q.y), v, 0.55, 0.32, 0.75, 7.35)
    # tower at the front (-a)
    TA, TB, TW, TH = -10.6, 0.0, 2.75, 15.4
    q = c + u * TA + v * TB
    h.block("Yellow", (q.x, q.y), u, 2 * TW, 2 * TW, 0.0, TH)
    h.block("Stone", (q.x, q.y), u, 2 * TW + 0.16, 2 * TW + 0.16, 0.0, 1.25)
    for sa in (-1, 1):
        for sb in (-1, 1):
            qq = c + u * (TA + sa * (TW - 0.18)) + v * (TB + sb * (TW - 0.18))
            h.block("Trim", (qq.x, qq.y), u, 0.62, 0.62, 1.25, 13.85)
    for z0, z1, out in ((12.9, 13.45, 0.16), (TH - 0.35, TH + 0.1, 0.34)):
        abox(h, "Trim", c, u, v, TA - TW - out, TA + TW + out, TB - TW - out, TB + TW + out, z0, z1)
    abox(h, "Trim", c, u, v, TA - TW - 0.1, TA + TW + 0.1, TB - TW - 0.1, TB + TW + 0.1, 7.35, 7.65)
    # front facade facing -u: pilasters, portal, oval window, belfry, clock
    wf = wall_ab(h, c, u, v, TA - TW - 0.02, TB + TW, TA - TW - 0.02, TB - TW, 0)
    for ss in (0.35, 2 * TW - 0.35):
        h.pane("Trim", wf, ss - 0.3, ss + 0.3, 1.2, 12.9, 0.14)
    h.pane("Trim", wf, 0.0, 2 * TW, 6.55, 7.0, 0.12)
    h.pane("Trim", wf, 0.0, 2 * TW, 10.55, 10.85, 0.12)
    # portal: white arch surround, dark wood door, stone steps
    mw = wf.len / 2
    ring0 = [(mw - 1.15, 0.0), (mw + 1.15, 0.0)] + h.arc(mw, 1.15, 2.55, 1.15, "round", 10)[1:]
    h.shape("Trim", wf, [(mw - 1.55, 0.0), (mw + 1.55, 0.0), *h.arc(mw, 1.55, 2.55, 1.55, "round", 10)][::1], 0.16)
    h.pane("Stone", wf, mw - 1.15, mw + 1.15, 0.0, 2.55, 0.1)
    shape = [(mw - 0.95, 0.0), (mw + 0.95, 0.0)] + h.arc(mw, 0.95, 2.55, 0.95, "round", 10)[1:]
    h.shape("WoodDk", wf, shape, 0.19)
    h.pane("Wood", wf, mw - 0.03, mw + 0.03, 0.0, 3.3, 0.22)
    # oval window above the portal
    oval = [(mw + 0.95 * math.cos(2 * math.pi * i / 14), 8.35 + 1.25 * math.sin(2 * math.pi * i / 14)) for i in range(14)]
    h.shape("Trim", wf, [(mw + 1.2 * math.cos(2 * math.pi * i / 14), 8.35 + 1.55 * math.sin(2 * math.pi * i / 14)) for i in range(14)], 0.1)
    h.shape("GlassDk", wf, oval, 0.14)
    # belfry openings and clock
    for cx in (mw - 0.7, mw + 0.7):
        b0 = [(cx - 0.36, 11.1), (cx + 0.36, 11.1), (cx + 0.36, 12.35)] + h.arc(cx, 0.36, 12.35, 0.36, "round", 8)[1:]
        h.shape("WoodDk", wf, b0, 0.12)
        h.pane("Dark", wf, cx - 0.05, cx + 0.05, 11.1, 12.6, 0.15)
    h.shape("Trim", wf, [(mw + 0.62 * math.cos(2 * math.pi * i / 16), 13.95 + 0.62 * math.sin(2 * math.pi * i / 16)) for i in range(16)], 0.12)
    h.shape("Board", wf, [(mw + 0.48 * math.cos(2 * math.pi * i / 16), 13.95 + 0.48 * math.sin(2 * math.pi * i / 16)) for i in range(16)], 0.15)
    h.pane("Dark", wf, mw - 0.025, mw + 0.025, 13.95, 14.38, 0.18)
    h.pane("Dark", wf, mw, mw + 0.3, 13.92, 13.97, 0.18)
    # steps in front of the portal
    for k in range(3):
        q = c + u * (TA - TW - 1.0 - k * 0.55) + v * TB
        h.block("Stone", (q.x, q.y), u, 0.6, 4.2 - k * 0.3, 0.0, 0.42 - k * 0.14)
    # dark helmet roof: eave, bell-shaped onion, lantern, small onion and cross
    def octagon(r, z, ca=TA, cb=TB, n=8, phase=math.pi / 8):
        return [(c.x + u.x * (ca + r * math.cos(phase + 2 * math.pi * i / n)) + v.x * (cb + r * math.sin(phase + 2 * math.pi * i / n)),
                 c.y + u.y * (ca + r * math.cos(phase + 2 * math.pi * i / n)) + v.y * (cb + r * math.sin(phase + 2 * math.pi * i / n)), z) for i in range(n)]

    base_z = TH + 0.1
    rings = [octagon(4.35, base_z), octagon(3.9, base_z + 0.7), octagon(3.2, base_z + 1.55), octagon(1.9, base_z + 2.55), octagon(0.75, base_z + 3.45)]
    for r0, r1 in zip(rings, rings[1:]):
        h.loft("RoofDark", r0, r1)
    h.lid("RoofDark", Polygon([(x, y) for x, y, _ in rings[-1]]), base_z + 3.45)
    # lantern
    q = c + u * TA + v * TB
    h.prism("Trim", h.ngon(8, 0.72, q.x, q.y, math.pi / 8), base_z + 3.35, base_z + 4.55)
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        qq = c + u * (TA + 0.73 * math.cos(t)) + v * (TB + 0.73 * math.sin(t))
        h.block("GlassGold", (qq.x, qq.y), v, 0.42, 0.05, base_z + 3.65, base_z + 4.3)
    lr = [octagon(0.95, base_z + 4.55, n=8), octagon(0.7, base_z + 4.95, n=8), octagon(0.25, base_z + 5.55, n=8)]
    for r0, r1 in zip(lr, lr[1:]):
        h.loft("RoofDark", r0, r1)
    h.lid("RoofDark", Polygon([(x, y) for x, y, _ in lr[-1]]), base_z + 5.55)
    top = base_z + 5.55
    abox(h, "Gold", c, u, v, TA - 0.05, TA + 0.05, TB - 0.05, TB + 0.05, top, top + 1.35)
    abox(h, "Gold", c, u, v, TA - 0.05, TA + 0.05, TB - 0.42, TB + 0.42, top + 0.82, top + 0.94)
    # low sacristy on the south side, with a small tiled roof
    abox(h, "Yellow", c, u, v, 10.0, 14.0, -3.2, 2.0, 0.0, 5.2)
    gable_roof(h, "Tile", c, u, v, 10.0, 14.0, -3.2, 2.0, 5.2, 6.7, "a", 0.35, ribs=2, rib_mat="TileDk")
    ws = wall_ab(h, c, u, v, 14.15, 2.0, 14.15, -3.2, 0)
    h.pane("WoodDk", ws, ws.len / 2 - 0.55, ws.len / 2 + 0.55, 0.0, 2.4, 0.08)
    h.pane("Trim", ws, ws.len / 2 - 0.72, ws.len / 2 + 0.72, 2.4, 2.6, 0.1)
    # low stone plinth wall with iron bars on the north side? keep the churchyard simple


# ------------------------------------------------------------------------------ Church of the Holy Spirit
def duchsvaty(h, s):
    """Church of the Holy Spirit, Dúbravka (plot 1048442): white round church under a big grey
    metal domed roof with lantern and golden windows, the sweeping 30 m sail roof with a cross, a
    low pastoral wing and a paved forecourt."""
    p, c, u, v, long, wide = frame(s)
    h.shell("PaveDk", p, 0.0, 0.22)
    h.lid("Pave", p, 0.22)
    # red and grey paving bands on the forecourt
    for k in range(5):
        a0 = -15.0 + k * 1.4
        face_ab(h, "TileDk" if k % 2 == 0 else "PaveLight", c, u, v, [(a0, -17.0, 0.25), (a0 + 0.55, -17.0, 0.25), (a0 + 0.55, -8.8, 0.25), (a0, -8.8, 0.25)])

    N = 28
    R = 10.6
    q = c + u * 0.0 + v * 0.0
    # white round nave
    h.prism("Wall", h.ngon(N, R, q.x, q.y), 0.22, 5.6)
    h.prism("Plinth", h.ngon(N, R + 0.12, q.x, q.y), 0.22, 1.0)
    h.prism("Trim", h.ngon(N, R + 0.18, q.x, q.y), 5.4, 5.85)
    # golden slit windows all round
    for k in range(14):
        t = 2 * math.pi * (k + 0.5) / 14
        da, db = math.cos(t), math.sin(t)
        ta, tb = -db, da
        ca, cb = 0.0 + (R + 0.04) * da, 0.0 + (R + 0.04) * db
        if abs(t - (-math.pi / 2)) < 0.4:
            continue  # entrance bay
        face_ab(h, "GlassGold", c, u, v, [(ca - ta * 0.32 - da * 0.03, cb - tb * 0.32 - db * 0.03, 2.3), (ca + ta * 0.32 - da * 0.03, cb + tb * 0.32 - db * 0.03, 2.3),
                                         (ca + ta * 0.32 - da * 0.03, cb + tb * 0.32 - db * 0.03, 4.5), (ca - ta * 0.32 - da * 0.03, cb - tb * 0.32 - db * 0.03, 4.5)], (da, db, 0))
    # great domed metal roof, swept up at the top into a lantern drum
    rings = [
        (R + 0.5, 0.0, 5.85), (R + 0.45, 0.0, 6.4), (R - 1.2, 0.0, 7.9), (R - 3.6, 0.0, 9.35),
        (5.6, 0.0, 10.55), (3.4, 0.0, 11.35), (2.25, 0.0, 11.75),
    ]
    prev = None
    for rr, _, zz in rings:
        ring = [(c.x + u.x * (0.0 + rr * math.cos(2 * math.pi * i / N)) + v.x * (0.0 + rr * math.sin(2 * math.pi * i / N)),
                 c.y + u.y * (0.0 + rr * math.cos(2 * math.pi * i / N)) + v.y * (0.0 + rr * math.sin(2 * math.pi * i / N)), zz) for i in range(N)]
        if prev:
            h.loft("RoofMetal", prev, ring)
        prev = ring
    h.lid("RoofMetal", Polygon([(x, y) for x, y, _ in prev]), 11.75)
    # lantern drum with golden slits, its bell roof and spire
    h.prism("Wall", h.ngon(12, 2.3, q.x, q.y), 11.65, 14.4)
    h.prism("Trim", h.ngon(12, 2.55, q.x, q.y), 14.25, 14.55)
    for k in range(6):
        t = 2 * math.pi * k / 6
        da, db = math.cos(t), math.sin(t)
        ca, cb = 2.33 * da, 2.33 * db
        face_ab(h, "GlassGold", c, u, v, [(ca - 0.28 * db, cb + 0.28 * da, 12.2), (ca + 0.28 * db, cb - 0.28 * da, 12.2),
                                         (ca + 0.28 * db, cb - 0.28 * da, 13.6), (ca - 0.28 * db, cb + 0.28 * da, 13.6)], (da, db, 0))
    lr = [h.ngon(12, 2.8, q.x, q.y), h.ngon(12, 1.05, q.x, q.y)]
    h.loft("RoofMetal", [(x, y, 14.5) for x, y in lr[0]], [(x, y, 16.05) for x, y in lr[1]])
    h.prism("RoofMetal", h.ngon(12, 1.05, q.x, q.y), 16.05, 16.3)
    h.lid("RoofMetal", Polygon(h.ngon(12, 1.05, q.x, q.y)), 16.3)
    abox(h, "Gold", c, u, v, -0.05, 0.05, -0.05, 0.05, 16.3, 17.55)
    abox(h, "Gold", c, u, v, -0.05, 0.05, -0.36, 0.36, 17.15, 17.26)

    # the great sweeping sail roof in the a-z plane near b = 0, with a cross at its peak
    SA = [(a, z) for a, z in ((-15.2, 6.15), (-11.2, 7.6), (-7.2, 10.7), (-4.1, 15.8), (-1.8, 22.2), (-0.3, 27.3), (0.6, 30.2),
                               (1.8, 27.4), (3.2, 22.0), (5.0, 16.6), (7.6, 12.8), (11.0, 10.2), (15.4, 8.2))]
    # lift the profile a little off the dome centre line in b: two faces at b=-0.55 and +0.55
    front = [P(c, u, v, a, 0.55, z) for a, z in SA]
    back = [P(c, u, v, a, -0.55, z) for a, z in SA]
    verts = front + back
    n = len(SA)
    faces = []
    for i in range(n - 1):
        faces.append((i, i + 1, n + i + 1, n + i))
    faces += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    h.solid("RoofMetal", verts, faces)
    # thin silver ridge strip along the top curve and white edge trim
    # cross at the peak
    pk = P(c, u, v, 0.6, 0.0, 30.2)
    h.block("Gold", (pk[0], pk[1]), v, 0.16, 0.16, 30.0, 32.4)
    h.block("Gold", (pk[0], pk[1]), v, 1.15, 0.16, 31.65, 31.82)
    # gold dove plaque on the south front (facing -b) above the entrance
    face_ab(h, "Gold", c, u, v, [(-0.85, -R - 0.1, 4.72), (0.0, -R - 0.1, 5.25), (0.85, -R - 0.1, 4.72), (0.0, -R - 0.1, 4.45)], (0, -1, 0))

    # entrance porch at the south (-b) side: flat canopy, white piers, glass doors and steps
    abox(h, "Trim", c, u, v, -3.1, 3.1, -R - 3.4, -R + 0.1, 3.35, 3.85)
    for a in (-2.8, 2.8):
        abox(h, "Wall", c, u, v, a - 0.22, a + 0.22, -R - 3.25, -R - 2.8, 0.22, 3.4)
    we = wall_ab(h, c, u, v, -2.6, -R - 0.08, 2.6, -R - 0.08, 0)
    h.pane("Trim", we, 0.0, we.len, 0.35, 3.1, 0.1)
    h.pane("GlassBlue", we, 0.25, we.len - 0.25, 0.5, 2.95, 0.14)
    h.pane("Trim", we, we.len / 2 - 0.07, we.len / 2 + 0.07, 0.5, 2.95, 0.18)
    h.pane("Trim", we, 0.25, we.len - 0.25, 2.1, 2.22, 0.18)
    for k in range(3):
        abox(h, "Stone", c, u, v, -3.4 + k * 0.25, 3.4 - k * 0.25, -R - 3.7 - (2 - k) * 0.36, -R - 3.35 - (2 - k) * 0.36, 0.22, 0.42 - k * 0.06)

    # low pastoral wing to the east (+a), white walls, sloped grey metal roof and rows of windows
    WA0, WA1, WB0, WB1 = 9.2, 18.6, -10.2, -2.0
    abox(h, "Wall", c, u, v, WA0, WA1, WB0, WB1, 0.22, 4.15)
    abox(h, "Plinth", c, u, v, WA0 - 0.08, WA1 + 0.08, WB0 - 0.08, WB1 + 0.08, 0.22, 0.85)
    abox(h, "Trim", c, u, v, WA0 - 0.12, WA1 + 0.12, WB0 - 0.12, WB1 + 0.12, 3.95, 4.2)
    # single-pitch metal roof, higher at the outer edge
    face_ab(h, "RoofMetal", c, u, v, [(WA0 - 0.35, WB0 - 0.35, 4.25), (WA1 + 0.35, WB0 - 0.35, 4.55), (WA1 + 0.35, WB1 + 0.25, 5.25), (WA0 - 0.35, WB1 + 0.25, 4.65)], (0, 0, 1))
    face_ab(h, "RoofMetal", c, u, v, [(WA0 - 0.35, WB0 - 0.35, 4.25), (WA1 + 0.35, WB0 - 0.35, 4.55), (WA1 + 0.35, WB0 - 0.35, 4.4), (WA0 - 0.35, WB0 - 0.35, 4.1)], (0, -1, 0))
    wf = wall_ab(h, c, u, v, WA0, WB0 - 0.12, WA1, WB0 - 0.12, 0)
    for ss in (1.6, 3.8, 6.0, 8.1):
        h.pane("Trim", wf, ss - 0.72, ss + 0.72, 1.15, 3.35, 0.08)
        h.pane("GlassDk", wf, ss - 0.58, ss + 0.58, 1.3, 3.2, 0.11)
        h.pane("Trim", wf, ss - 0.035, ss + 0.035, 1.3, 3.2, 0.14)
        h.pane("Trim", wf, ss - 0.58, ss + 0.58, 2.35, 2.43, 0.14)
    # link between the round church and the wing
    abox(h, "Wall", c, u, v, 8.2, 10.2, -6.4, -1.4, 0.22, 3.7)
    abox(h, "Trim", c, u, v, 8.1, 10.3, -6.5, -1.3, 3.55, 3.8)
    # a few trees and clipped hedges around the forecourt edge
    for a, b, r, hh, k in ((-15.2, -10.0, 1.5, 5.6, 1), (-13.6, 9.6, 1.6, 6.0, 0), (11.4, 12.8, 1.7, 6.2, 1), (16.2, 6.4, 1.5, 5.6, 0), (-11.8, 13.4, 1.4, 5.2, 1)):
        tree(h, c, u, v, a, b, 0.22, r, hh, k)
    for a0, a1, b in ((-16.0, -6.2, -15.8), (7.0, 18.0, -16.2)):
        abox(h, "Leaf", c, u, v, a0, a1, b - 0.5, b + 0.5, 0.22, 0.95)


BUILD = {"devincastle": devincastle, "botanicka": botanicka, "zoo": zoo, "kozma": kozma, "duchsvaty": duchsvaty}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for key, pid in AREA.items():
        if ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        print("#", key, pid)
        h = House(**COLOURS)
        BUILD[key](h, s)
        export(h, f"ba_{pid}", s["c"], OUT, WEST_GLOW)


if __name__ == "__main__":
    main()
