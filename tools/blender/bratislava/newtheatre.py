"""The new building of the Slovak National Theatre (Slovenské národné divadlo) on Pribinova
street by the Danube, Bratislava (landmark "newtheatre", plot 1014374): the light-stone and
glass opera house with its deep overhanging entrance canopy (warm timber/red-brown soffit), the
tall glazed foyer, the stone auditorium cube and roof lights on top, flagpoles, and an enterable
*Interior cutaway node: the opera auditorium with light oak walls, dark red seats on two
balconies, stage with painted curtain and modern light rings, and the red-carpeted marble foyer
with the glowing Exit doorway. Compressed with gltf-transform meshopt only.

Design follows the latest street-level pictures (Mapillary street view coverage of Bratislava,
viewed December 2026, reference only), open photographs of the building and its foyer, and the
OpenStreetMap outline/heights; sources and guesses: docs/build/theatres.md.

Usage: blender --background --python tools/blender/bratislava/newtheatre.py -- <raw folder>
Then compress raw ba_newtheatre.glb with gltf-transform meshopt into public/models.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "interiors")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from centres import plan  # noqa: E402
from int_core import M  # noqa: E402
from kit import BASE, House, axes, rgb  # noqa: E402
from sustekova import plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MODEL = "ba_newtheatre"
PLOT = 1014374

COLS = {**BASE, "Wall": "e6e2d8", "Wall2": "cfcabd", "Trim": "f5f2e9", "Stone": "d9d4c8", "StoneDk": "b0aa9c",
        "Plinth": "8a857a", "Frame": "3a3e42", "Glass": "2b5064", "GlassDk": "1f3a48", "GlassBlue": "78a4bb",
        "Slate": "4e575c", "Lead": "687277", "Copper": "6fa08a", "StoneDk": "b0aa9c", "Roof": "767d80",
        "Metal": "9aa1a3", "Vent": "a7aaa8", "Wood": "b08a5e", "WoodDk": "7a5c3c", "Accent": "b4543a",
        "Marquee": "26343d", "Board": "26343d", "Letters": "f4ecd6", "Warm": "ffe2a8", "Gold": "d5aa42",
        "White": "f5f3ee", "Blue": "2f5f8a", "Dark": "24282c", "Green": "4d7d4f", "Leaf": "4f7c49", "LeafLt": "679a58",
        "Trunk": "5a4333", "Red": "b33a32", "FlagW": "f4f1e8", "FlagB": "2a4d8f", "FlagR": "c0392b",
        "EnterGlass": "4ab0ff", "EnterGlow": "ffd070", "ExitGlass": "4ab0ff", "ExitGlow": "ffd070"}
WALK_GLOW = {"Glass": 0.05, "GlassBlue": 0.06, "GlassDk": 0.04, "EnterGlass": 0.85, "EnterGlow": 1.0, "ExitGlass": 0.85,
             "ExitGlow": 1.0, "Warm": 0.9, "Letters": 0.22, "Marquee": 0.16, "Gold": 0.05}
INT_COLS = dict(
    Floor=("d9d2c2", 0.3, 0.05), Marble=("e8e4db", 0.2, 0.08), MarbleDk=("5f5b54", 0.25, 0.1), Carpet=("8f2027", 0.9, 0.0),
    Stage=("b58d5c", 0.55, 0.05), StageDk=("7a5c3b", 0.6, 0.0), Wood=("c8a273", 0.55, 0.0), WoodDk=("8f6b45", 0.6, 0.0),
    Wall=("efe9dc", 0.7, 0.0), Wall2=("d9d2c2", 0.65, 0.0), Ceil=("c9a87a", 0.65, 0.0), White=("f6f4ee", 0.5, 0.0),
    Gold=("d7ad4e", 0.3, 0.8), GoldLt=("f1d284", 0.3, 0.7, 0.3), Seat=("8e2831", 0.9, 0.0), SeatDk=("5f151c", 0.9, 0.0),
    Balcony=("f0ece2", 0.6, 0.0), BalconyDk=("bdb5a4", 0.7, 0.0), Curtain=("a5212c", 0.9, 0.0), CurtainDk=("6d131a", 0.9, 0.0),
    Sky=("6f97c4", 0.6, 0.0, 0.12), Sky2=("e8d7a8", 0.6, 0.0), Crystal=("fff2cf", 0.2, 0.0, 1.1),
    Lamp=("ffe4b0", 0.4, 0.0, 1.05), Trim=("d8d1c1", 0.5, 0.0), Dark=("292521", 0.7, 0.0), Art=("b5573c", 0.7, 0.0),
    Art2=("2f5d78", 0.7, 0.0), Art3=("d9b24a", 0.7, 0.0), Skin=("d8ad8a", 0.8, 0.0), Dress=("3d4d66", 0.8, 0.0),
    Dress2=("7a3f36", 0.8, 0.0), Hair=("3a2a20", 0.9, 0.0), Leaf=("3f7c4c", 0.8, 0.0), Pot=("5d5f62", 0.5, 0.2),
    Glass=("9dc3d3", 0.15, 0.05, 0.25), GlassBlue=("a8cbdb", 0.15, 0.05, 0.25), Frame=("3a3e42", 0.5, 0.2, 0.0),
    Metal=("9aa1a3", 0.35, 0.7, 0.0), Blue=("3a6a8e", 0.7, 0.0), Green=("4d7d54", 0.8, 0.0))


# --------------------------------------------------------------------------------------------- interior helpers
def sbox(b, mat, x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    b.solid(mat, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], True)


def disc(b, mat, cx, cy, z, r, n=20, down=False):
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    vs = [(cx, cy, z)] + [(x, y, z) for x, y in pts]
    fs = [(0, 1 + (k + 1) % n, 1 + k) if down else (0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    b.solid(mat, vs, fs, False)


def ring_face(b, mat, cx, cy, z, r0, r1, n=24):
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = [(cx + r0 * math.cos(t0), cy + r0 * math.sin(t0), z), (cx + r1 * math.cos(t0), cy + r1 * math.sin(t0), z),
             (cx + r1 * math.cos(t1), cy + r1 * math.sin(t1), z), (cx + r0 * math.cos(t1), cy + r0 * math.sin(t1), z)]
        b.quad(mat, p)


def bench_x(b, x0, x1, y, z=0.0, face=1, mat="Seat", back="SeatDk", depth=0.52, arms=4):
    sbox(b, mat, x0, x1, y, y + depth, z + 0.36, z + 0.50)
    yb0, yb1 = (y + depth - 0.11, y + depth) if face > 0 else (y, y + 0.11)
    sbox(b, back, x0, x1, yb0, yb1, z + 0.50, z + 1.0)
    for i in range(arms + 1):
        xx = x0 + (x1 - x0) * i / max(1, arms)
        sbox(b, back, xx - 0.04, xx + 0.04, y, y + depth, z + 0.38, z + 0.70)


def bench_y(b, y0, y1, x, z=0.0, face=1, mat="Seat", back="SeatDk", depth=0.52, arms=4):
    sbox(b, mat, x, x + depth, y0, y1, z + 0.36, z + 0.50)
    xb0, xb1 = (x, x + 0.11) if face > 0 else (x + depth - 0.11, x + depth)
    sbox(b, back, xb0, xb1, y0, y1, z + 0.50, z + 1.0)
    for i in range(arms + 1):
        yy = y0 + (y1 - y0) * i / max(1, arms)
        sbox(b, back, x, x + depth, yy - 0.04, yy + 0.04, z + 0.38, z + 0.70)


def person(b, x, y, z=0.0, high=1.72, skin="Skin", shirt="Dress", trousers="Dark", hair="Hair", coat=None):
    k = high / 1.72
    sbox(b, trousers, x - 0.19 * k, x - 0.02 * k, y - 0.11 * k, y + 0.11 * k, z, z + 0.84 * k)
    sbox(b, trousers, x + 0.02 * k, x + 0.19 * k, y - 0.11 * k, y + 0.11 * k, z, z + 0.84 * k)
    sbox(b, coat or shirt, x - 0.25 * k, x + 0.25 * k, y - 0.14 * k, y + 0.14 * k, z + 0.84 * k, z + 1.42 * k)
    sbox(b, coat or shirt, x - 0.34 * k, x - 0.25 * k, y - 0.12 * k, y + 0.12 * k, z + 0.86 * k, z + 1.36 * k)
    sbox(b, coat or shirt, x + 0.25 * k, x + 0.34 * k, y - 0.12 * k, y + 0.12 * k, z + 0.86 * k, z + 1.36 * k)
    sbox(b, skin, x - 0.11 * k, x + 0.11 * k, y - 0.11 * k, y + 0.11 * k, z + 1.42 * k, z + 1.50 * k)
    sbox(b, skin, x - 0.12 * k, x + 0.12 * k, y - 0.12 * k, y + 0.12 * k, z + 1.50 * k, z + 1.70 * k)
    sbox(b, hair, x - 0.13 * k, x + 0.13 * k, y - 0.13 * k, y + 0.13 * k, z + 1.66 * k, z + 1.74 * k)
    sbox(b, hair, x - 0.13 * k, x + 0.13 * k, y + 0.08 * k, y + 0.13 * k, z + 1.5 * k, z + 1.68 * k)


def exit_sign(b, x, y, z, w=0.95):
    sbox(b, "ExitGlow", x - w / 2, x + w / 2, y - 0.04, y + 0.04, z, z + 0.28)
    sbox(b, "Dark", x - w / 2 - 0.05, x + w / 2 + 0.05, y - 0.02, y + 0.02, z - 0.05, z)


def light_ring(b, cx, cy, z, r, mat="Lamp"):
    """A modern glowing ceiling ring with a slim gold rim."""
    ring_face(b, mat, cx, cy, z, r - 0.22, r, n=22)
    ring_face(b, "GoldLt", cx, cy, z - 0.05, r - 0.34, r - 0.22, n=22)
    ring_face(b, "Gold", cx, cy, z + 0.14, r - 0.22, r, n=22)
    for k in range(6):
        t = 2 * math.pi * k / 6
        sbox(b, "Gold", cx + r * 0.0 + (r - 0.11) * math.cos(t) - 0.03, cx + (r - 0.11) * math.cos(t) + 0.03,
             cy + (r - 0.11) * math.sin(t) - 0.03, cy + (r - 0.11) * math.sin(t) + 0.03, z + 0.14, z + 0.5)


def proscenium(b, W, y_wall, half_open, spring, rise, z_ceil, th=0.6, stage_z=1.2):
    def zb(x):
        return spring + rise * math.sqrt(max(0.0, 1 - (x / half_open) ** 2))
    for sgn in (-1, 1):
        x0, x1 = (half_open, W) if sgn > 0 else (-W, -half_open)
        sbox(b, "Wood", x0, x1, y_wall, y_wall + th, stage_z - 0.3, z_ceil)
        sbox(b, "WoodDk", x0 + 0.45, x1 - 0.45, y_wall - 0.07, y_wall, 2.8, spring - 1.0)
        sbox(b, "Gold", x0 + 0.9, x1 - 0.9, y_wall - 0.1, y_wall, 3.3, spring - 1.45)
        cx = sgn * (half_open + 0.62)
        sbox(b, "Gold", cx - 0.42, cx + 0.42, y_wall - 0.56, y_wall, stage_z - 0.2, stage_z + 0.5)
        column = b.cyl
        column("Gold", cx, y_wall - 0.28, 0.25, stage_z + 0.5, spring - 0.25, 0.25, 12)
        sbox(b, "Gold", cx - 0.4, cx + 0.4, y_wall - 0.58, y_wall, spring - 0.25, spring + 0.05)
    n = 16
    for i in range(n):
        xa = -half_open + 2 * half_open * i / n
        xb = -half_open + 2 * half_open * (i + 1) / n
        za, zbv = zb(xa), zb(xb)
        b.quad("Wood", [(xa, y_wall, za), (xb, y_wall, zbv), (xb, y_wall, z_ceil), (xa, y_wall, z_ceil)])
        b.quad("Wood", [(xb, y_wall + th, zbv), (xa, y_wall + th, za), (xa, y_wall + th, z_ceil), (xb, y_wall + th, z_ceil)])
        b.quad("WoodDk", [(xa, y_wall, za), (xb, y_wall, zbv), (xb, y_wall + th, zbv), (xa, y_wall + th, za)])
        b.quad("Gold", [(xa, y_wall - 0.06, za), (xb, y_wall - 0.06, zbv), (xb, y_wall - 0.06, zbv + 0.42), (xa, y_wall - 0.06, za + 0.42)])
        b.quad("Gold", [(xb, y_wall + th + 0.04, zbv), (xa, y_wall + th + 0.04, za), (xa, y_wall + th + 0.04, za + 0.42), (xb, y_wall + th + 0.04, zbv + 0.42)])
    sbox(b, "Gold", -0.3, 0.3, y_wall - 0.12, y_wall + th + 0.06, spring + rise - 0.3, spring + rise + 0.55)
    # red velvet curtain gathered at each side, pale sheet curtain in the middle, gold valance
    for sgn in (-1, 1):
        for j in range(6):
            x_in = sgn * (half_open - 0.1 - j * 0.36)
            x0, x1 = sorted((x_in - 0.17, x_in + 0.17))
            sbox(b, "Curtain" if j % 2 == 0 else "CurtainDk", x0, x1, y_wall + 0.2, y_wall + 0.44, stage_z + 0.02, spring + rise * 0.85 - j * 0.12)
    sbox(b, "White", -half_open + 2.1, half_open - 2.1, y_wall + 0.3, y_wall + 0.4, stage_z + 0.03, spring + rise * 0.62)
    for k in range(1, 8):
        xx = -half_open + 2.1 + (2 * half_open - 4.2) * k / 8
        sbox(b, "Trim", xx - 0.03, xx + 0.03, y_wall + 0.28, y_wall + 0.42, stage_z + 0.03, spring + rise * 0.62)
    sbox(b, "Curtain", -half_open + 0.1, half_open - 0.1, y_wall + 0.17, y_wall + 0.4, spring + rise - 0.85, spring + rise - 0.05)
    sbox(b, "Gold", -half_open + 0.1, half_open - 0.1, y_wall + 0.13, y_wall + 0.17, spring + rise - 0.96, spring + rise - 0.82)
    for i in range(9):
        x = -half_open + 0.7 + (2 * half_open - 1.4) * i / 8
        sbox(b, "Lamp", x - 0.16, x + 0.16, y_wall - 0.12, y_wall + 0.1, stage_z, stage_z + 0.1)


# --------------------------------------------------------------------------------------------- exterior
def new_exterior(h, p):
    """The new SND: light stone and glass opera house with the deep overhanging canopy over a
    tall glazed foyer, the stone auditorium cube and glazed roof lights above, the glass stair
    tower, flagpoles and pavement trees."""
    z = 15.3
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.85, 0.1)
        h.pane("StoneDk", w, 0, w.len, 0.85, 1.0, 0.07)
        # ashlar joint lines up the stone walls
        for zz in (4.2, 7.4, 10.6, 13.6):
            if w.len > 2.5:
                h.pane("StoneDk", w, 0, w.len, zz, zz + 0.055, 0.045)
        sc = w.len / 2
        # ground floor: tall stone piers with square windows
        n = max(1, int((w.len - 1.0) / 3.2))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 1.1 or s > w.len - 1.1:
                continue
            if w is main and abs(s - sc) < w.len * 0.24:
                continue
            h.pane("StoneDk", w, s - 1.0, s + 1.0, 1.15, 4.5, 0.07)
            h.pane("Frame", w, s - 0.86, s + 0.86, 1.3, 4.35, 0.1)
            h.pane("GlassDk" if (i + int(w.len)) % 3 == 0 else "Glass", w, s - 0.76, s + 0.76, 1.4, 4.24, 0.13)
            h.pane("Frame", w, s - 0.045, s + 0.045, 1.4, 4.24, 0.16)
            h.pane("Trim", w, s - 1.12, s + 1.12, 0.98, 1.15, 0.18)
        # upper storeys: ribbon windows between stone spandrels, with slim piers
        rows = (5.4, 8.6, 11.8)
        for ri, zf in enumerate(rows):
            if w is main:
                # the main front has the tall glazed foyer in the centre of its lower floors
                pass
            nw = max(1, int((w.len - 1.2) / 3.0))
            for i in range(nw):
                s = (i + 0.5) * w.len / nw
                if s < 1.0 or s > w.len - 1.0:
                    continue
                if w is main and abs(s - sc) < w.len * 0.24 and zf < 11.5:
                    continue
                h.pane("Frame", w, s - 1.15, s + 1.15, zf, zf + 2.05, 0.08)
                h.pane("GlassBlue" if (i + ri) % 4 == 0 else "Glass", w, s - 1.03, s + 1.03, zf + 0.1, zf + 1.92, 0.12)
                h.pane("Frame", w, s - 0.05, s + 0.05, zf + 0.1, zf + 1.92, 0.15)
            if w.len > 3.5:
                h.pane("StoneDk", w, 0, w.len, zf - 0.28, zf - 0.06, 0.14)
        for i in range(max(2, round(w.len / 5.0)) + 1):
            s = min(max(0.4, w.len * i / max(2, round(w.len / 5.0))), w.len - 0.4)
            h.pane("StoneDk", w, s - 0.3, s + 0.3, 1.0, z - 0.55, 0.15)
        h.pane("Trim", w, 0, w.len, z - 0.55, z, 0.26)
    # ---- main front: tall glazed foyer under the big overhanging canopy, two stone pylons, name
    w, sc = main, main.len / 2
    fw = min(w.len * 0.27, 11.0)
    fa, fb = sc - fw, sc + fw
    # recessed dark frame and glazing of the foyer
    h.pane("Frame", w, fa, fb, 0.0, 11.4, 0.2)
    h.pane("Glass", w, fa + 0.2, fb - 0.2, 0.25, 11.2, 0.26)
    nbay = max(4, int((fb - fa) / 1.9))
    for i in range(1, nbay):
        xs = fa + (fb - fa) * i / nbay
        h.pane("Frame", w, xs - 0.045, xs + 0.045, 0.25, 11.2, 0.32)
    for zz in (3.8, 7.2, 10.2):
        h.pane("Frame", w, fa + 0.2, fb - 0.2, zz - 0.05, zz + 0.05, 0.32)
    # warm lit interior glow behind the glass in the lower bays
    for i in range(nbay):
        a, b = fa + (fb - fa) * i / nbay + 0.14, fa + (fb - fa) * (i + 1) / nbay - 0.14
        if i % 3 == 0:
            h.pane("Warm", w, a, b, 4.2, 7.0, 0.29)
    # glowing doors at the centre
    hw = min(2.2, fw * 0.32)
    h.pane("Dark", w, sc - hw - 0.3, sc + hw + 0.3, 0.05, 4.0, 0.34)
    h.pane("EnterGlow", w, sc - hw, sc + hw, 0.14, 3.75, 0.38)
    h.pane("EnterGlass", w, sc - hw + 0.2, sc + hw - 0.2, 0.32, 3.55, 0.42)
    for dx in (-hw * 0.55, -hw * 0.18, hw * 0.18, hw * 0.55):
        if abs(dx) < hw - 0.3:
            h.pane("Frame", w, sc + dx - 0.055, sc + dx + 0.055, 0.32, 3.55, 0.46)
    h.pane("Warm", w, sc - hw + 0.2, sc + hw - 0.2, 3.64, 3.76, 0.4)
    # two massive stone pylons framing the foyer
    for sgn in (-1, 1):
        xa, xb = sorted((fa - 1.55, fa)) if sgn < 0 else sorted((fb, fb + 1.55))
        w.slab("Wall", [(xa, 0.0), (xb, 0.0), (xb, 11.9), (xa, 11.9)], 0.1, 0.95)
        w.slab("Trim", [(xa - 0.1, 11.7), (xb + 0.1, 11.7), (xb + 0.1, 11.95), (xa - 0.1, 11.95)], 0.1, 1.05)
        w.slab("StoneDk", [(xa, 0.0), (xb, 0.0), (xb, 0.5), (xa, 0.5)], 0.1, 1.0)
    # deep overhanging canopy with warm red-brown soffit and the theatre's name on its fascia
    ca, cb = max(0.5, fa - 4.6), min(w.len - 0.5, fb + 4.6)
    w.slab("Accent", [(ca, 11.95), (cb, 11.95), (cb, 12.35), (ca, 12.35)], 0.1, 5.0)
    w.slab("Trim", [(ca - 0.2, 12.35), (cb + 0.2, 12.35), (cb + 0.2, 13.2), (ca - 0.2, 13.2)], 0.1, 5.15)
    h.pane("Board", w, sc - min(fw + 1.0, 8.0), sc + min(fw + 1.0, 8.0), 12.5, 13.08, 5.22)
    h.text(w, sc, 12.62, 0.42, "SLOVENSKÉ NÁRODNÉ DIVADLO", "Letters", 5.26, most=min(2 * fw + 1.2, 15.4))
    # slim canopy tie rods and two glazed lanterns on the top of the front
    for sgn in (-1, 1):
        h.pane("Metal", w, sc + sgn * (fw + 1.4) - 0.045, sc + sgn * (fw + 1.4) + 0.045, 13.2, 15.0, 4.9)
        h.pane("Frame", w, sc + sgn * (fw - 2.0) - 1.0, sc + sgn * (fw - 2.0) + 1.0, 13.8, 14.8, 0.22)
        h.pane("GlassBlue", w, sc + sgn * (fw - 2.0) - 0.86, sc + sgn * (fw - 2.0) + 0.86, 13.9, 14.7, 0.26)
    # steps in front of the doors
    for k in range(3):
        w.slab("Stone", [(sc - fw - 0.8 + k * 0.25, 0.0), (sc + fw + 0.8 - k * 0.25, 0.0), (sc + fw + 0.8 - k * 0.25, 0.22), (sc - fw - 0.8 + k * 0.25, 0.22)], 0.2, 2.8 - k * 0.55)
    # ---- roof: deck, auditorium cube, glazed barrel roof light, plant and stair tower
    h.lid("Roof", p, z)
    h.ring("Trim", list(p.exterior.coords)[:-1], 0, 0.32, z - 0.02, z + 0.55)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # stone auditorium cube rising over the middle of the building with narrow vertical slit windows
    qc = c + u * (long * 0.05)
    Lc, Wc = min(26.0, long * 0.42), min(17.0, wide * 0.42)
    h.block("Wall", (qc.x, qc.y), u, Lc, Wc, z - 0.3, z + 5.4)
    h.block("Trim", (qc.x, qc.y), u, Lc + 0.6, Wc + 0.6, z + 5.4, z + 5.85)
    h.block("Roof", (qc.x, qc.y), u, Lc - 0.4, Wc - 0.4, z + 5.85, z + 6.0)
    for k in range(6):
        off = -Lc * 0.36 + Lc * 0.72 * k / 5
        for sgn in (-1, 1):
            px, py = qc.x + u.x * off + v.x * sgn * (Wc / 2 + 0.05), qc.y + u.y * off + v.y * sgn * (Wc / 2 + 0.05)
            h.block("Dark", (px, py), u, 0.55, 0.12, z + 0.8, z + 4.5)
            h.block("Trim", (px, py), u, 0.75, 0.18, z + 4.5, z + 4.7)
    # glazed barrel roof light over the foyer, with white ribs
    ql = c + u * (long * 0.02) + v * (wide * 0.22)
    Lr, Rr = min(18.0, long * 0.3), 2.6
    NG = 10
    def arc_pts(dx, zz):
        return [(ql.x + u.x * dx + v.x * (-Rr * math.cos(math.pi * k / NG)), ql.y + u.y * dx + v.y * (-Rr * math.cos(math.pi * k / NG)), zz) for k in range(NG + 1)]
    for k in range(NG):
        a0 = math.pi * k / NG
        a1 = math.pi * (k + 1) / NG
        p0 = (ql.x + u.x * (-Lr / 2) - v.x * Rr * math.cos(a0), ql.y + u.y * (-Lr / 2) - v.y * Rr * math.cos(a0), z + 0.55 + 2.4 * math.sin(a0))
        p1 = (ql.x + u.x * (-Lr / 2) - v.x * Rr * math.cos(a1), ql.y + u.y * (-Lr / 2) - v.y * Rr * math.cos(a1), z + 0.55 + 2.4 * math.sin(a1))
        q0 = (ql.x + u.x * (Lr / 2) - v.x * Rr * math.cos(a0), ql.y + u.y * (Lr / 2) - v.y * Rr * math.cos(a0), z + 0.55 + 2.4 * math.sin(a0))
        q1 = (ql.x + u.x * (Lr / 2) - v.x * Rr * math.cos(a1), ql.y + u.y * (Lr / 2) - v.y * Rr * math.cos(a1), z + 0.55 + 2.4 * math.sin(a1))
        h.face("GlassBlue" if k % 2 else "Glass", [p0, q0, q1, p1], (-v.x * math.sin((a0 + a1) / 2), -v.y * math.sin((a0 + a1) / 2), 1.0))
    for k in range(7):
        dx = -Lr / 2 + Lr * k / 6
        pts = [(ql.x + u.x * dx - v.x * Rr * math.cos(math.pi * j / NG) * 1.01, ql.y + u.y * dx - v.y * Rr * math.cos(math.pi * j / NG) * 1.01,
                z + 0.55 + 2.4 * math.sin(math.pi * j / NG) * 1.01) for j in range(NG + 1)]
        for j in range(NG):
            a, b_ = pts[j], pts[j + 1]
            h.face("White", [(a[0] - u.x * 0.08, a[1] - u.y * 0.08, a[2]), (a[0] + u.x * 0.08, a[1] + u.y * 0.08, a[2]),
                             (b_[0] + u.x * 0.08, b_[1] + u.y * 0.08, b_[2]), (b_[0] - u.x * 0.08, b_[1] - u.y * 0.08, b_[2])], (0, 0, 1))
    # glass stair tower on the right of the front, with white stair flights behind the glass
    qt = c + u * (long * 0.06) + v * (wide * 0.38)
    if wide > 16:
        Ls, Ws = 6.0, 4.6
        h.block("GlassBlue", (qt.x, qt.y), u, Ls, Ws, 0.2, z + 0.4)
        h.block("Glass", (qt.x + v.x * 0.01, qt.y + v.y * 0.01), u, Ls - 0.3, Ws, 0.4, z + 0.3)
        for k in range(5):
            dx = -Ls / 2 + Ls * k / 4
            for sgn in (-1, 1):
                px, py = qt.x + u.x * dx + v.x * sgn * (Ws / 2 + 0.06), qt.y + u.y * dx + v.y * sgn * (Ws / 2 + 0.06)
                h.block("Frame", (px, py), u, 0.16, 0.16, 0.2, z + 0.4)
        for zz in (4.0, 7.6, 11.2, z + 0.4):
            h.block("Frame", (qt.x, qt.y), u, Ls + 0.1, Ws + 0.12, zz, zz + 0.18)
        for k in range(4):
            zz = 0.6 + k * 3.6
            h.block("White", (qt.x + u.x * (-1.4 + k * 0.2), qt.y + u.y * (-1.4 + k * 0.2)), u, 4.0, 1.4, zz, zz + 0.22)
    # roof plant
    for k, (iu, iv, l, wd, hh) in enumerate(((-0.26, -0.2, 4.2, 2.6, 1.15), (0.3, -0.18, 3.4, 2.2, 0.9))):
        q = c + u * (long * iu) + v * (wide * iv)
        h.block("Vent", (q.x, q.y), u, l, wd, z, z + hh)
        h.block("Metal", (q.x, q.y), u, l * 0.7, wd * 0.6, z + hh, z + hh + 0.12)
    # flagpoles with the Slovak flag and a row of pavement trees in front of the canopy
    qf = c + u * (long * 0.24) + v * (wide * 0.42)
    for k in range(3):
        px, py = qf.x + u.x * k * 2.0, qf.y + u.y * k * 2.0
        h.box("Metal", px - 0.06, px + 0.06, py - 0.06, py + 0.06, 0.0, 12.0)
        for stripe, (z0, z1, mat) in enumerate(((9.6, 10.1, "FlagW"), (10.1, 10.6, "FlagB"), (10.6, 11.1, "FlagR"))):
            h.face(mat, [(px, py, z0), (px + 1.6, py + 0.25, z0 - 0.12), (px + 1.6, py + 0.25, z1 - 0.12), (px, py, z1)], (0.2, -1, 0))
    for k in range(3):
        qx = c - u * (long * (0.24 - k * 0.06)) - v * (wide * 0.39)
        h.box("Trunk", qx.x - 0.18, qx.x + 0.18, qx.y - 0.18, qx.y + 0.18, 0.0, 4.2)
        h.box("Leaf", qx.x - 2.0, qx.x + 2.0, qx.y - 2.0, qx.y + 2.0, 4.2, 7.2)
        h.box("LeafLt", qx.x - 1.6, qx.x + 1.8, qx.y - 1.4, qx.y + 1.8, 7.2, 8.8)
        h.box("LeafLt", qx.x - 1.2, qx.x + 1.2, qx.y - 1.1, qx.y + 1.0, 8.8, 9.6)


# --------------------------------------------------------------------------------------------- interior
def new_interior(b):
    """Opera auditorium and foyer cutaway: light oak walls and stage frame, dark red seats on
    two white balconies, stalls, orchestra pit, stage with red drapes and pale sheet curtain,
    timber ceiling with modern glowing light rings, and the red-carpeted marble foyer with
    white columns, stairs and the glowing Exit doorway."""
    W = 12.2
    yb, yf = -13.0, 21.0
    y_wall = 11.4
    z_ceil = 17.6
    half_open, spring, rise = 6.5, 8.9, 2.5
    floor_z, stage_z = 0.0, 1.2
    sbox(b, "Floor", -W, W, yb - 0.2, y_wall, -0.3, floor_z)
    sbox(b, "Carpet", -7.0, 7.0, -8.6, 8.3, floor_z, floor_z + 0.03)
    sbox(b, "MarbleDk", -0.55, 0.55, -8.6, 8.3, floor_z + 0.03, floor_z + 0.045)
    # orchestra pit
    sbox(b, "Dark", -7.8, 7.8, 8.4, y_wall + 0.2, -1.6, -1.45)
    sbox(b, "StageDk", -7.8, -7.65, 8.4, y_wall, -1.6, floor_z + 0.06)
    sbox(b, "StageDk", 7.65, 7.8, 8.4, y_wall, -1.6, floor_z + 0.06)
    sbox(b, "Wood", -7.85, 7.85, 8.32, 8.5, floor_z, floor_z + 0.72)
    sbox(b, "Gold", -7.9, 7.9, 8.3, 8.52, floor_z + 0.72, floor_z + 0.8)
    for k in range(10):
        x = -6.9 + 13.8 * k / 9
        sbox(b, "WoodDk", x - 0.05, x + 0.05, 8.34, 8.48, floor_z, floor_z + 0.72)
    # stage and back wall
    sbox(b, "Stage", -W, W, y_wall, yf, stage_z - 0.25, stage_z)
    sbox(b, "StageDk", -W, W, y_wall - 0.02, y_wall + 0.22, stage_z - 0.25, stage_z)
    sbox(b, "Wall2", -W - 0.3, W + 0.3, yf, yf + 0.3, 0, z_ceil + 0.4)
    sbox(b, "Sky", -7.0, 7.0, yf - 0.12, yf, stage_z, stage_z + 8.6)
    sbox(b, "Sky2", -7.0, 7.0, yf - 0.14, yf, stage_z, stage_z + 3.4)
    # minimalist set: warm timber wall panels and a bench/scaffold of the production
    for k, (x, hh, mat) in enumerate(((-5.1, 7.4, "Wood"), (5.1, 7.6, "Wood"), (-3.5, 5.6, "WoodDk"))):
        sbox(b, mat, x - 0.75, x + 0.75, 14.4 - k * 0.5, 14.6 - k * 0.5, stage_z, stage_z + hh)
    sbox(b, "WoodDk", -2.2, 2.4, 15.6, 18.0, stage_z, stage_z + 0.8)
    sbox(b, "Art", -2.1, 2.3, 15.8, 17.8, stage_z + 0.8, stage_z + 0.96)
    sbox(b, "Art2", 3.6, 4.8, 9.4, 9.5, stage_z, stage_z + 3.4)
    proscenium(b, W, y_wall, half_open, spring, rise, z_ceil, stage_z=stage_z)
    # side walls in warm light oak, with slim gold pilasters and white plaster upper strips
    for sgn in (-1, 1):
        x0, x1 = (W, W + 0.3) if sgn > 0 else (-W - 0.3, -W)
        sbox(b, "Wood", x0, x1, yb, yf + 0.3, 0, z_ceil + 0.4)
        sbox(b, "Wall", min(sgn * W, sgn * (W - 0.06)), max(sgn * W, sgn * (W - 0.06)), yb, yf, 0, 0.9) if False else None
        for k in range(6):
            yy = yb + 2.0 + (yf - yb - 4.0) * k / 5
            xp = sgn * (W - 0.08)
            xa, xb = sorted((xp, xp + sgn * 0.2))
            sbox(b, "WoodDk", xa, xb, yy - 0.3, yy + 0.3, 0.2, z_ceil - 0.9)
            xa, xb = sorted((xp, xp + sgn * 0.28))
            sbox(b, "Gold", xa, xb, yy - 0.42, yy + 0.42, z_ceil - 1.25, z_ceil - 0.9)
            sbox(b, "Gold", xa, xb, yy - 0.42, yy + 0.42, 0.2, 0.55)
    # stalls
    for k in range(9):
        yy = -7.8 + k * 1.7
        for sgn in (-1, 1):
            xa, xb = (0.95, 7.4) if sgn > 0 else (-7.4, -0.95)
            bench_x(b, xa, xb, yy, floor_z, face=1, mat="Seat", back="SeatDk", arms=6)
    # two balconies (white fronts with oak rail and slim gold trim) + a small upper gallery
    tiers_z = (5.7, 10.0, 13.4)
    depth = 2.9
    for ti, z in enumerate(tiers_z):
        for sgn in (-1, 1):
            xo = sgn * W
            xi = sgn * (W - depth)
            xa, xb = sorted((xi, xo))
            y0 = -8.9 + ti * 0.3
            y1 = 10.3 - ti * 0.4
            sbox(b, "BalconyDk", xa, xb, y0, y1, z - 0.34, z)
            sbox(b, "Carpet", xa + 0.25, xb - 0.16, y0 + 0.1, y1 - 0.1, z, z + 0.035)
            fx0, fx1 = sorted((xi, xi + sgn * 0.2))
            sbox(b, "Balcony", fx0, fx1, y0, y1, z, z + 0.98)
            sbox(b, "Gold", fx0 - 0.03, fx1 + 0.03, y0 - 0.04, y1 + 0.04, z + 0.98, z + 1.1)
            sbox(b, "WoodDk", fx0 - 0.05, fx1 + 0.05, y0, y1, z + 0.08, z + 0.2)
            # warm timber panel insets along the white front
            npan = max(3, int((y1 - y0) / 2.6))
            for k in range(npan):
                yy = y0 + (y1 - y0) * (k + 0.5) / npan
                sbox(b, "Wood", fx0 - 0.055, fx1 + 0.055, yy - 0.75, yy + 0.75, z + 0.3, z + 0.78)
            for k in range(8):
                yy = y0 + (y1 - y0) * k / 7
                sbox(b, "Gold", fx0 - 0.04, fx1 + 0.04, yy - 0.045, yy + 0.045, z, z + 0.98)
            for row in range(2):
                if sgn < 0:
                    bench_y(b, y0 + 0.5, y1 - 0.4, xi + 0.32 + row * 1.08, z, face=1, depth=0.55, arms=7)
                else:
                    bench_y(b, y0 + 0.5, y1 - 0.4, xi - 0.32 - row * 1.08 - 0.55, z, face=-1, depth=0.55, arms=7)
    # ceiling in timber panels with white acoustic clouds and glowing modern light rings
    sbox(b, "Ceil", -W, W, -3.0, yf, z_ceil, z_ceil + 0.35)
    for k in range(5):
        xx = -W + 1.0 + (2 * W - 2.0) * k / 4
        sbox(b, "WoodDk", xx - 0.08, xx + 0.08, -3.0, yf, z_ceil - 0.16, z_ceil + 0.02)
    for k in range(5):
        yy = 0.0 + 4.2 * k - 2.0
        if yy < yf - 2:
            sbox(b, "WoodDk", -W, W, yy - 0.08, yy + 0.08, z_ceil - 0.16, z_ceil + 0.02)
    for k, (lx, ly, r) in enumerate(((0.0, 1.0, 2.9), (-5.2, 5.8, 1.5), (5.2, 5.8, 1.5), (-5.2, -2.4, 1.5), (5.2, -2.4, 1.5))):
        light_ring(b, lx, ly, z_ceil - 0.28, r, mat="Lamp")
        sbox(b, "Gold", lx - 0.05, lx + 0.05, ly - 0.05, ly + 0.05, z_ceil - 0.3, z_ceil)
    for k in range(3):
        sbox(b, "White", -5.6 + k * 5.6 - 1.5, -5.6 + k * 5.6 + 1.5, 8.6, 11.8, z_ceil - 0.42, z_ceil - 0.2)
    # foyer strip at the lowest level left of centre: red carpet, marble border, white columns, steps, Exit
    sbox(b, "Marble", -W, -7.6, yb - 0.2, -8.9, floor_z, floor_z + 0.045)
    sbox(b, "Carpet", -W + 0.5, -8.0, yb, -9.6, floor_z + 0.045, floor_z + 0.075)
    for k in range(3):
        sbox(b, "Marble", -W + 0.3 + k * 0.25, -W + 1.5 - k * 0.25, -12.6 + k * 0.5, -11.9 + k * 0.5, floor_z, floor_z + 0.22 + k * 0.2)
    for k in range(2):
        xx = -9.7 + k * 1.9
        column = b.cyl
        column("White", xx, -11.4, 0.3, floor_z + 0.045, z_ceil - 0.2, 0.26, 12)
        sbox(b, "Gold", xx - 0.36, xx + 0.36, -11.76, -11.04, floor_z + 0.045, floor_z + 0.16)
        sbox(b, "Gold", xx - 0.36, xx + 0.36, -11.76, -11.04, z_ceil - 0.6, z_ceil - 0.2)
    # curved white foyer wall feature and tall glazed screen behind the exit
    sbox(b, "White", -W, -W + 0.25, yb, -8.9, floor_z, z_ceil)
    sbox(b, "GlassBlue", -W + 0.26, -W + 0.34, -12.4, -9.5, floor_z + 1.6, z_ceil - 0.7)
    for k in range(4):
        yy = -12.4 + 2.9 * k / 3
        sbox(b, "Frame", -W + 0.3, -W + 0.4, yy - 0.05, yy + 0.05, floor_z + 1.6, z_ceil - 0.7)
    b.doorway(-8.9, -11.9, "v", 0.9, 2.5, z=floor_z + 0.045)
    exit_sign(b, -8.9, -12.25, 2.95, w=1.0)
    # visitors in the stalls and a group in the foyer
    person(b, -3.0, -2.4, floor_z, shirt="Dress", trousers="Dark")
    person(b, 2.2, 0.2, floor_z, shirt="Dress2", trousers="Dark")
    person(b, -8.4, -9.2, floor_z + 0.045, shirt="Dress", trousers="Dark", hair="Hair")
    person(b, -9.9, -9.0, floor_z + 0.045, shirt="Dress2", trousers="Dark", coat="Blue", high=1.64)
    for x, y in ((-11.6, -9.2), (-11.6, -10.4)):
        column = b.cyl
        column("Pot", x, y, 0.36, floor_z, floor_z + 0.8, 0.42, 8)
        sbox(b, "Leaf", x - 0.5, x + 0.5, y - 0.5, y + 0.5, floor_z + 0.8, floor_z + 2.2)


# --------------------------------------------------------------------------------------------- build
def finish_exterior(h, at, glow=WALK_GLOW):
    for f in [f for f in h.bm.faces if f.calc_area() < 1e-6]:
        h.bm.faces.remove(f)
    used = {f.material_index for f in h.bm.faces}
    ob = h.finish(MODEL, "BA_", (at[1], at[0]))
    for i, mat in enumerate(ob.data.materials):
        k = glow.get(mat.name[3:].split(".")[0])
        if k and i in used:
            p = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
            p.inputs["Emission Strength"].default_value = k
    return ob


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PLOT)
    s["id"] = PLOT
    p = plan(s, least=0.25)
    h = House(**COLS)
    new_exterior(h, p)
    ext = finish_exterior(h, s["c"])
    cols = {}
    for k, v in INT_COLS.items():
        if isinstance(v, str):
            col, r, me = rgb(v, 0.82, 0.0)
            cols[k] = (col, r, me, 0)
        else:
            c, r, me, *e = v
            col = rgb(c)[0] if isinstance(c, str) else tuple(c)
            cols[k] = (col, r, me, (e[0] if e else 0))
    cols.update({"EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "EnterGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0),
                 "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "ExitGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0)})
    b = M(cols)
    new_interior(b)
    inn = b.make("BAI_", "NewTheatreInterior", 0.0, 0.0)
    for ob in (ext, inn):
        ob.data.calc_loop_triangles()
        print(ob.name, len(ob.data.loop_triangles), "triangles")
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, MODEL + ".glb"), export_format="GLB", use_selection=True)
    return ext, inn


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(REPO, "public", "models")
    os.makedirs(out, exist_ok=True)
    build(out)
    print("OK", MODEL)


if __name__ == "__main__":
    main()
