"""Walkthrough interiors for two western landmarks: the Botanical Garden conservatory (plot 1053833)
and Bratislava Zoo's entrance and visitor centre (plot 1000620). Each file keeps its exterior from
west.py, adds a glowing entrance door and a second node *Interior with a cutaway room.

Compress with `gltf-transform meshopt` ONLY (not optimize), so the interior node and Enter/Exit
material names survive. Then run register.py and rebuild lamps/hidden/forecourts/carparks.
Usage: blender --background --python tools/blender/bratislava/west_walkthroughs.py -- <out folder> [botanicka|zoo]
Sources and guesses: docs/build/west-walkthroughs.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "interiors"), os.path.join(HERE, "..")]
from int_core import M  # noqa: E402
from kit import House, rgb  # noqa: E402
from mlynske import plot_shape  # noqa: E402
import west  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
GLOWS = {
    "EnterGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
    "ExitGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
}
EXTRA = dict(EnterGlow="ffd070", EnterGlass="4ab0ff", ExitGlow="ffd070", ExitGlass="4ab0ff")
WALK_GLOW = {**west.WEST_GLOW, "EnterGlow": 1.0, "EnterGlass": 0.8, "ExitGlow": 1.0, "ExitGlass": 0.8}
VIEWS = {
    "botanicka": dict(plot=1053833, eye=(0.0, 27.0, 11.5), target=(0.0, -1.5, 3.1)),
    "zoo": dict(plot=1000620, eye=(0.0, 20.0, 9.6), target=(0.0, -1.2, 2.6)),
}


def mats(**colours):
    out = {}
    for k, v in colours.items():
        c, glow, rough, metal = (*((v,) if isinstance(v, str) else v), 0, 0.85, 0)[:4] if isinstance(v, str) or len(v) < 3 else v
        out[k] = (*rgb(c, rough, metal), glow)
    return {**out, **GLOWS}


def set_glow(ob, glow):
    for mat in ob.data.materials:
        k = glow.get(mat.name[3:].split(".")[0])
        if k:
            p = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
            p.inputs["Emission Strength"].default_value = k


def frame_of(pid):
    s = plot_shape(pid)
    p, c, u, v, long, wide = west.frame(s)
    return s, p, c, u, v, long, wide, math.degrees(math.atan2(u.y, u.x))


# ============================================================================== exterior doors
def botanicka_exterior(out):
    s, p, c, u, v, long, wide, yaw = frame_of(1053833)
    h = House(**west.COLOURS, **EXTRA)
    west.botanicka(h, s)
    # glowing entrance in the central gable of the glasshouse front (b = -18.6)
    wf = west.wall_ab(h, c, u, v, -1.45, -18.72, 1.45, -18.72, 0)
    h.pane("EnterGlow", wf, 0.0, wf.len, 0.42, 3.05, 0.06)
    h.pane("EnterGlass", wf, 0.22, wf.len - 0.22, 0.58, 2.90, 0.085)
    h.pane("Frame", wf, wf.len / 2 - 0.07, wf.len / 2 + 0.07, 0.42, 3.05, 0.11)
    h.pane("Frame", wf, 0.0, wf.len, 2.98, 3.12, 0.11)
    h.pane("Frame", wf, 0.0, wf.len, 0.36, 0.48, 0.11)
    # a small board over the door
    h.pane("WoodDk", wf, -0.2, wf.len + 0.2, 3.26, 3.72, 0.05)
    h.pane("Board", wf, 0.05, wf.len - 0.05, 3.31, 3.67, 0.075)
    ext = h.finish("ba_1053833", "BA_", (s["c"][1], s["c"][0]))
    set_glow(ext, WALK_GLOW)
    return s, ext, yaw


def zoo_exterior(out):
    s, p, c, u, v, long, wide, yaw = frame_of(1000620)
    h = House(**west.COLOURS, **EXTRA)
    west.zoo(h, s)
    # glowing entrance in the ticket house front (same frame as west.zoo): a = 19..35, b = -17.0
    H0, H1, B0 = 19.0, 35.0, -17.0
    wf = west.wall_ab(h, c, u, v, H0, B0 - 0.17, H1, B0 - 0.17, 0)
    s0 = 11.8
    h.pane("EnterGlow", wf, s0 - 0.82, s0 + 0.82, 0.34, 3.22, 0.07)
    h.pane("EnterGlass", wf, s0 - 0.62, s0 + 0.62, 0.48, 3.04, 0.095)
    h.pane("Frame", wf, s0 - 0.075, s0 + 0.075, 0.34, 3.22, 0.12)
    h.pane("Frame", wf, s0 - 0.82, s0 + 0.82, 3.10, 3.24, 0.12)
    h.pane("Frame", wf, s0 - 0.82, s0 + 0.82, 0.28, 0.42, 0.12)
    ext = h.finish("ba_1000620", "BA_", (s["c"][1], s["c"][0]))
    set_glow(ext, WALK_GLOW)
    return s, ext, yaw


# ============================================================================== shared interior helpers
def visitor(b, x, y, z=0.0, shirt="Red", trousers="Navy", skin="Skin", high=1.7, child=False):
    if child:
        high *= 0.68
    b.cyl(trousers, x, y, high * 0.09, z, z + high * 0.45, high * 0.075, 7)
    b.cyl(shirt, x, y, high * 0.12, z + high * 0.44, z + high * 0.84, high * 0.14, 7)
    b.cyl(skin, x, y, high * 0.06, z + high * 0.84, z + high * 0.92, high * 0.075, 7)
    b.cyl(skin, x, y, high * 0.03, z + high * 0.92, z + high, 0.015, 6)


def bench(b, x0, x1, y, z=0.0, wood="WoodLt", iron="Iron"):
    b.box(wood, x0, x1, y - 0.28, y + 0.28, z + 0.43, z + 0.50)
    b.box(wood, x0, x1, y - 0.32, y - 0.23, z + 0.52, z + 0.92)
    for x in (x0 + 0.18, x1 - 0.18):
        b.box(iron, x - 0.04, x + 0.04, y - 0.26, y + 0.24, z, z + 0.43)
        b.box(iron, x - 0.04, x + 0.04, y - 0.34, y - 0.23, z + 0.43, z + 0.96)


def palm(b, x, y, h=5.8, lean=0.5, z=0.0, n=8, sc=1.0, pot="Pot", leaf="PalmLeaf"):
    b.cyl(pot, x, y, 0.48 * sc, z, z + 0.52 * sc, 0.38 * sc, 10)
    b.cyl("Soil", x, y, 0.38 * sc, z + 0.50 * sc, z + 0.56 * sc, 0.36 * sc, 10)
    b.cyl("Trunk", x + lean * 0.15, y, 0.16 * sc, z + 0.56 * sc, z + h * 0.55, 0.12 * sc, 7)
    b.cyl("Trunk", x + lean * 0.55, y + 0.05, 0.12 * sc, z + h * 0.55, z + h, 0.08 * sc, 7)
    top = Vector((x + lean, y + 0.08, z + h))
    for i in range(n):
        a = 2 * math.pi * i / n + 0.15
        dx, dy = math.cos(a), math.sin(a)
        tx, ty = -dy, dx
        L = (2.4 if i % 2 == 0 else 1.9) * sc
        p0 = top + Vector((dx * 0.1, dy * 0.1, 0.05))
        p1 = top + Vector((dx * L * 0.55 + tx * 0.28, dy * L * 0.55 + ty * 0.28, 0.65 * sc))
        p2 = top + Vector((dx * L, dy * L, -0.55 * sc))
        w = 0.46 * sc
        b.solid(leaf, [(p0.x, p0.y, p0.z), (p1.x + tx * w, p1.y + ty * w, p1.z), (p2.x, p2.y, p2.z), (p1.x - tx * w, p1.y - ty * w, p1.z)], [(0, 1, 2, 3)], False)


def broadleaf(b, x, y, z=0.0, h=2.4, sc=1.0, leaf="Leaf"):
    b.cyl("Pot", x, y, 0.42 * sc, z, z + 0.46 * sc, 0.34 * sc, 10)
    b.cyl("Trunk", x, y, 0.07 * sc, z + 0.46 * sc, z + h * 0.45, 0.05 * sc, 6)
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.3
        r = (0.8 + 0.25 * (i % 3)) * sc
        cx, cy = x + math.cos(a) * r, y + math.sin(a) * r
        z0 = z + h * (0.48 + 0.12 * (i % 3))
        b.quad(leaf if i % 2 else "LeafLt", [(x, y, z + h * 0.45), (cx - 0.22 * sc, cy, z0), (cx, cy, z0 + 0.35 * sc), (cx + 0.22 * sc, cy, z0)])


def flowerbed(b, x0, x1, y0, y1, z=0.0, seed=1, low=False):
    b.box("StoneLt", x0, x1, y0, y1, z, z + (0.22 if not low else 0.12))
    b.box("Soil", x0 + 0.12, x1 - 0.12, y0 + 0.12, y1 - 0.12, z + 0.18, z + 0.24)
    n = max(2, int((x1 - x0) * (y1 - y0) * 0.75))
    for i in range(n):
        fx = ((i * 37 + seed * 11) % 100) / 100
        fy = ((i * 61 + seed * 17) % 100) / 100
        px, py = x0 + 0.3 + (x1 - x0 - 0.6) * fx, y0 + 0.3 + (y1 - y0 - 0.6) * fy
        hh = 0.35 + ((i * 13) % 10) / 22.0
        b.cyl("Leaf" if i % 4 else "LeafLt", px, py, 0.16, z + 0.22, z + 0.22 + hh, 0.025, 5)
        if i % 2 == 0:
            col = ("FlowerRed", "FlowerYellow", "FlowerPurple", "FlowerWhite", "FlowerPink")[i % 5]
            b.cyl(col, px, py, 0.11, z + 0.22 + hh * 0.8, z + 0.22 + hh * 0.8 + 0.11, 0.035, 6)


def large_leaf_tree(b, x, y, z=0.0, h=5.6, sc=1.0):
    b.cyl("Trunk", x, y, 0.24 * sc, z, z + h * 0.72, 0.14 * sc, 8)
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.1
        r0 = 0.4 * sc
        r1 = (2.1 if i % 2 else 1.6) * sc
        z0 = z + h * (0.58 + 0.05 * (i % 4))
        p0 = (x + math.cos(a) * r0, y + math.sin(a) * r0, z0)
        p1 = (x + math.cos(a) * r1, y + math.sin(a) * r1, z0 + 0.55 * sc)
        tx, ty = -math.sin(a) * 0.55 * sc, math.cos(a) * 0.55 * sc
        b.quad("Leaf" if i % 3 else "LeafLt", [p0, (p1[0] + tx, p1[1] + ty, p1[2]), (p1[0] - tx * 0.3, p1[1] - ty * 0.3, p1[2] - 0.45 * sc), (p1[0] - tx, p1[1] - ty, p1[2])])
    for i in range(4):
        a = i * math.pi / 2 + 0.5
        px, py, pz = x + math.cos(a) * 0.7 * sc, y + math.sin(a) * 0.7 * sc, z
        b.cyl("Pot" if False else "Soil", px, py, 0.4 * sc, pz, pz + 0.18 * sc, 0.34 * sc, 7)
        b.cyl("Leaf", px, py, 0.25 * sc, pz + 0.18 * sc, pz + 0.6 * sc, 0.04, 6)


def cactus(b, x, y, z=0.0, h=1.5, sc=1.0):
    b.cyl("Pot", x, y, 0.34 * sc, z, z + 0.36 * sc, 0.28 * sc, 8)
    b.cyl("Cactus", x, y, 0.2 * sc, z + 0.34 * sc, z + h, 0.16 * sc, 8)
    b.cyl("Cactus", x + 0.34 * sc, y, 0.11 * sc, z + 0.5 * sc, z + h * 0.78, 0.09 * sc, 7)
    b.cyl("Cactus", x - 0.32 * sc, y + 0.12 * sc, 0.1 * sc, z + 0.6 * sc, z + h * 0.86, 0.08 * sc, 7)


# ============================================================================== Botanical Garden interior
BOT_MATS = mats(
    FloorA="cfc6ae", FloorB="c1b69b", Path="d8cfb9", PathDk="b8ad93", Stone="bdb5a2", StoneLt="d3ccb8", Soil="5f4a38", Trim="efe9dc",
    Iron="2f4a44", IronDk="21332e", Frame="f3f0e6", Glass=("b7d5d2", 0.22), GlassRoof=("d7e8dc", 0.32), Window=("cfe4cf", 0.38),
    Water=("5f9eaa", 0.35), WaterLt=("8fc3c8", 0.55), Rim="b8b09d", Leaf="3f7a45", LeafLt="6b9d4f", PalmLeaf="3b7a46",
    LeafDk="2c5c37", Trunk="6d5238", Pot="b87952", Cactus="4f8a55", FlowerRed="c83a43", FlowerYellow="e6bd42",
    FlowerPurple="8956ad", FlowerWhite="f4f0e0", FlowerPink="e68aa3", WoodLt="b08a60", WoodDk="5a3c26", IronBench="30373a",
    Skin="d8ad8a", ShirtRed="b83a3a", Navy="273c5c", Teal="2e7c89", Cream="efe5cc", SignGreen="2f6d49", SignCream="f2efdf",
    Skin2="b98462", ShirtYellow="e2b23c", ShirtGreen="4b7a4a", Letter="2e5a3e",
)


def botanic_in(b):
    X0, X1, Y0, Y1, H = -18.0, 18.0, -9.0, 9.0, 7.2
    # ---- floor: central stone path with gravel beds either side
    b.box("PathDk", X0, X1, Y0, Y1, -0.08, 0.0)
    x = X0
    i = 0
    while x < X1 - 0.01:
        w = 1.25
        b.quad("FloorA" if i % 2 == 0 else "FloorB", [(x, -2.6, 0.04), (x + w, -2.6, 0.04), (x + w, 2.6, 0.04), (x, 2.6, 0.04)])
        i += 1
        x += w
    b.box("PathDk", X0, X1, -2.7, -2.6, 0.0, 0.14)
    b.box("PathDk", X0, X1, 2.6, 2.7, 0.0, 0.14)
    # ---- back wall (y = Y0): low stone plinth, glass above, iron mullions and transoms
    b.box("Stone", X0, X1, Y0 - 0.25, Y0, 0.0, 0.95)
    b.quad("Window", [(X0, Y0 + 0.02, 0.95), (X1, Y0 + 0.02, 0.95), (X1, Y0 + 0.02, H - 0.55), (X0, Y0 + 0.02, H - 0.55)])
    b.box("Iron", X0, X1, Y0 - 0.12, Y0 + 0.04, 0.92, 1.04)
    b.box("Iron", X0, X1, Y0 - 0.12, Y0 + 0.04, 3.55, 3.67)
    b.box("Iron", X0, X1, Y0 - 0.12, Y0 + 0.04, H - 0.62, H - 0.50)
    for k in range(15):
        xx = X0 + (X1 - X0) * k / 14
        b.box("Iron", xx - 0.07, xx + 0.07, Y0 - 0.12, Y0 + 0.045, 0.92, H - 0.5)
    # ---- end walls (glass and iron frames)
    for xe, out in ((X0, 1), (X1, -1)):
        b.box("Stone", xe - 0.25 if out > 0 else xe, xe if out > 0 else xe + 0.25, Y0, Y1, 0.0, 0.95)
        b.quad("Window", [(xe + 0.02 * out, Y0, 0.95), (xe + 0.02 * out, Y1, 0.95), (xe + 0.02 * out, Y1, H - 0.4), (xe + 0.02 * out, Y0, H - 0.4)])
        b.box("Iron", xe - 0.1, xe + 0.1, Y0, Y1, 0.92, 1.04)
        b.box("Iron", xe - 0.1, xe + 0.1, Y0, Y1, 3.55, 3.66)
        for yy in (Y0 + 0.05, -3.0, 3.0, Y1 - 0.05):
            b.box("Iron", xe - 0.1, xe + 0.1, yy - 0.07, yy + 0.07, 0.92, H - 0.4)
    # ---- glass roof behind the cutaway: slopes from the back wall to a ridge at y = -2.2, plus iron trusses
    RY, RZ = -2.0, H + 0.8
    b.quad("GlassRoof", [(X0, Y0, H - 0.42), (X1, Y0, H - 0.42), (X1, RY, RZ), (X0, RY, RZ)])
    for xx in (X0, -12, -6, 0, 6, 12, X1):
        b.box("Iron", xx - 0.07, xx + 0.07, Y0 + 0.05, RY, H - 0.5, H - 0.36)
        b.box("Iron", xx - 0.07, xx + 0.07, Y0 + 0.05, -5.5, H - 0.5, H - 0.36) if False else None
        # sloped truss member as three small boxes following the roof pitch
        for t in (0.0, 0.34, 0.68):
            yy = Y0 + (RY - Y0) * t
            zz = H - 0.42 + (RZ - (H - 0.42)) * t
            b.box("Iron", xx - 0.06, xx + 0.06, yy - 0.06, yy + 0.35, zz, zz + 0.12)
    b.box("Iron", X0, X1, RY - 0.08, RY + 0.08, RZ - 0.08, RZ + 0.08)
    b.box("Trim", X0, X1, -3.1, -2.85, 0.0, 0.12)

    # ---- central pond with stone rim, lilies and a small fountain
    b.cyl("Rim", 0.0, -0.4, 2.25, 0.0, 0.44, 2.12, 20)
    b.cyl("Path", 0.0, -0.4, 2.02, 0.0, 0.36, 1.95, 20)
    b.cyl("Water", 0.0, -0.4, 1.86, 0.0, 0.40, 1.86, 20)
    b.cyl("StoneLt", 0.0, -0.4, 0.3, 0.36, 0.72, 0.22, 10)
    b.cyl("WaterLt", 0.0, -0.4, 0.12, 0.72, 1.65, 0.03, 8)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.2
        px, py = math.cos(a) * (1.05 + 0.25 * (k % 2)), -0.4 + math.sin(a) * (1.05 + 0.25 * (k % 2))
        b.cyl("LeafLt", px, py, 0.25, 0.39, 0.43, 0.22, 8)
        if k % 2 == 0:
            b.cyl("FlowerPink", px, py, 0.12, 0.43, 0.56, 0.04, 6)
    # ---- planting beds along the back wall and the side aisles
    flowerbed(b, X0 + 1.2, -4.2, Y0 + 0.35, Y0 + 2.0, seed=3)
    flowerbed(b, 4.2, X1 - 1.2, Y0 + 0.35, Y0 + 2.0, seed=5)
    flowerbed(b, X0 + 1.0, X0 + 5.0, 3.6, 7.4, seed=7, low=True)
    flowerbed(b, X1 - 5.0, X1 - 1.0, 3.6, 7.4, seed=9, low=True)
    # ---- palms, broadleaf plants, cactus corner and a big central ficus
    palm(b, -13.2, -4.0, 5.9, 0.65, n=9)
    palm(b, -7.8, -4.4, 5.1, -0.5, n=8)
    palm(b, 8.0, -4.4, 5.4, 0.45, n=9)
    palm(b, 13.4, -3.8, 6.0, -0.55, n=8)
    broadleaf(b, -4.8, -5.8, h=2.7, sc=1.15)
    broadleaf(b, 4.9, -5.8, h=2.5, sc=1.05)
    broadleaf(b, -15.5, 1.2, h=2.2, sc=0.95)
    broadleaf(b, 15.4, 0.8, h=2.3, sc=1.0)
    large_leaf_tree(b, -1.6, -6.3, h=5.7, sc=1.05)
    # cactus display on the right
    for k, (cx, cy) in enumerate(((11.8, -1.2), (12.8, -0.4), (11.4, 0.2), (13.3, 1.0))):
        cactus(b, cx, cy, h=1.3 + 0.25 * (k % 2), sc=0.85)
    # ---- benches, visitors, signs and exit
    bench(b, -6.0, -3.8, 3.2)
    bench(b, 3.8, 6.0, 3.2)
    visitor(b, -2.9, 4.8, 0.04, shirt="ShirtRed", trousers="Navy")
    visitor(b, -2.35, 4.85, 0.04, shirt="ShirtYellow", trousers="Teal", child=True)
    visitor(b, 2.7, 5.0, 0.04, shirt="ShirtGreen", trousers="Navy", skin="Skin2")
    visitor(b, 7.8, 2.9, 0.04, shirt="ShirtYellow", trousers="Navy", skin="Skin2")
    visitor(b, -9.8, 2.5, 0.04, shirt="Teal", trousers="Navy")
    # sign board by the entrance path
    b.box("WoodDk", -3.3, -2.85, 2.8, 2.92, 0.0, 1.6)
    b.box("SignCream", -3.5, -2.65, 2.78, 2.94, 1.15, 2.05)
    b.box("SignGreen", -3.42, -2.73, 2.76, 2.95, 1.70, 1.92)
    # hanging baskets from the roof trusses
    for hx in (-10.5, -4.0, 4.2, 10.6):
        b.cyl("Iron", hx, -5.0, 0.025, 5.75, 6.6, 0.025, 5)
        b.cyl("Leaf", hx, -5.0, 0.34, 5.45, 5.65, 0.18, 8)
        for j in range(5):
            a = 2 * math.pi * j / 5
            b.cyl("FlowerYellow" if j % 2 else "FlowerPink", hx + 0.22 * math.cos(a), -5.0 + 0.22 * math.sin(a), 0.07, 5.5, 5.62, 0.03, 5)
    b.doorway(X0 + 0.12, 1.0, "v", 1.08, 2.40, glow="ExitGlow", glass="ExitGlass", t=0.22, d=0.14)
    # low cut-edge kerb at the front
    b.box("StoneLt", X0, X1, Y1 - 0.28, Y1, 0.0, 0.18)


# ============================================================================== Zoo interior
ZOO_MATS = mats(
    FloorA="cfc6b1", FloorB="c2b79f", Wall="e9dfc6", WallGreen="3f6b4e", WallDk="35513f", Trim="f3efe2", Frame="f0ede2",
    Glass=("a9c8c9", 0.22), Dark="2b3130", Iron="3d4645", Wood="9a7652", WoodDk="4b3324", WoodLt="b78f62", Counter="d8c8a8",
    CounterDk="7a5a3e", Board="2f5e4a", BoardLt="e8e1c9", MapBlue="6ea6b8", MapGreen="7fae6a", MapYellow="e1bf5a", MapRed="c75b49",
    Leaf="4c7a4a", LeafLt="73a05a", Pot="b87952", Soil="5a4334", Trunk="6d5238", Giraffe="d7a447", GiraffeDk="8a5e2b", Elephant="8e979b",
    ElephantDk="5e676b", BigCat="d39a43", BigCatDk="594334", PlushRed="b24a45", PlushBlue="4f7a9c", PlushGreen="5c8a5a",
    PlushYellow="e0b948", White="f5f2e8", Shelf="e6d7b9", Skin="d8ad8a", Skin2="b98462", ShirtRed="b83a3a", ShirtBlue="4b6c9b",
    Teal="2e7c89", ShirtYellow="e2b23c", Green="46784d", Navy="29354d", Ticket="f2e7c8", Turnstile="8e9698", Signs="e9e5d8",
    Globe=("fff0ce", 0.9, 0.4, 0),
)


def animal_sign(b, x, y, z, kind, colour, scale=1.0):
    """Flat cut-out silhouette on the back wall (in the y plane)."""
    def top(a, btm, w, h, dx=0):
        return [(x + a * w, y, z + btm), (x + (a + 1) * w, y, z + btm), (x + (a + 1) * w + dx, y, z + btm + h), (x + a * w + dx, y, z + btm + h)]
    if kind == "giraffe":
        for a0, a1 in ((-0.36, -0.22), (0.2, 0.34)):
            b.quad(colour, [(x + a0, y, z), (x + a1, y, z), (x + a1, y, z + z * 0 + 1.0), (x + a0, y, z + 1.0)])
        b.quad(colour, [(x - 0.42, y, z + 0.95), (x + 0.34, y, z + 0.95), (x + 0.38, y, z + 1.42), (x - 0.34, y, z + 1.42)])
        b.quad(colour, [(x + 0.24, y, z + 1.35), (x + 0.42, y, z + 1.35), (x + 0.18, y, z + 2.15), (x + 0.02, y, z + 2.15)])
        b.quad(colour, [(x - 0.04, y, z + 2.03), (x + 0.22, y, z + 2.12), (x + 0.16, y, z + 2.25), (x - 0.12, y, z + 2.17)])
        b.quad(colour, [(x + 0.06, y, z + 2.15), (x + 0.13, y, z + 2.15), (x + 0.11, y, z + 2.42), (x + 0.06, y, z + 2.42)])
    elif kind == "elephant":
        for a0 in (-0.45, -0.26, 0.14, 0.32):
            b.quad(colour, [(x + a0, y, z), (x + a0 + 0.14, y, z), (x + a0 + 0.14, y, z + 0.62), (x + a0, y, z + 0.62)])
        b.quad(colour, [(x - 0.5, y, z + 0.58), (x + 0.48, y, z + 0.58), (x + 0.55, y, z + 1.28), (x - 0.42, y, z + 1.28)])
        b.quad(colour, [(x - 0.48, y, z + 1.08), (x - 0.2, y, z + 1.08), (x - 0.34, y, z + 1.55), (x - 0.6, y, z + 1.55)])
        b.quad(colour, [(x + 0.35, y, z + 0.74), (x + 0.62, y, z + 0.90), (x + 0.62, y, z + 1.16), (x + 0.40, y, z + 1.26)])
        b.quad(colour, [(x + 0.40, y, z + 1.05), (x + 0.52, y, z + 1.05), (x + 0.55, y, z + 0.48), (x + 0.47, y, z + 0.48)])
    elif kind == "bigcat":
        for a0 in (-0.42, -0.23, 0.2, 0.38):
            b.quad(colour, [(x + a0, y, z), (x + a0 + 0.14, y, z), (x + a0 + 0.14, y, z + 0.62), (x + a0, y, z + 0.62)])
        b.quad(colour, [(x - 0.5, y, z + 0.56), (x + 0.44, y, z + 0.56), (x + 0.48, y, z + 1.1), (x - 0.48, y, z + 1.1)])
        b.quad(colour, [(x - 0.68, y, z + 0.92), (x - 0.42, y, z + 0.88), (x - 0.38, y, z + 1.28), (x - 0.6, y, z + 1.34)])
        b.quad(colour, [(x - 0.66, y, z + 1.3), (x - 0.56, y, z + 1.3), (x - 0.58, y, z + 1.49), (x - 0.64, y, z + 1.49)])
        b.quad(colour, [(x + 0.32, y, z + 0.82), (x + 0.68, y, z + 0.94), (x + 0.68, y, z + 1.02), (x + 0.34, y, z + 0.98)])
    else:
        b.quad(colour, [(x - 0.3, y, z), (x + 0.2, y, z), (x + 0.32, y, z + 1.3), (x - 0.22, y, z + 1.3)])


def zoo_in(b):
    X0, X1, Y0, Y1, H = -13.0, 13.0, -5.6, 5.6, 5.5
    # floor: warm stone tiles with a dark border at the cutaway edge
    nx, ny = 20, 8
    for i in range(nx):
        for j in range(ny):
            a, c = X0 + (X1 - X0) * i / nx, X0 + (X1 - X0) * (i + 1) / nx
            e, g = Y0 + (Y1 - Y0) * j / ny, Y0 + (Y1 - Y0) * (j + 1) / ny
            b.quad("FloorA" if (i + j) % 2 == 0 else "FloorB", [(a, e, 0), (c, e, 0), (c, g, 0), (a, g, 0)])
    b.box("WoodDk", X0, X1, Y1 - 0.16, Y1, 0.0, 0.10)
    # back wall: cream plaster with a deep green lower band and wood cap
    b.quad("Wall", [(X0, Y0, 0), (X1, Y0, 0), (X1, Y0, H), (X0, Y0, H)])
    b.box("WallGreen", X0, X1, Y0, Y0 + 0.11, 0.0, 2.55)
    b.box("Trim", X0, X1, Y0, Y0 + 0.15, 2.55, 2.68)
    b.box("WoodDk", X0, X1, Y0, Y0 + 0.14, H - 0.18, H)
    # end walls
    b.quad("Wall", [(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, H), (X0, Y0, H)])
    b.quad("Wall", [(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, H), (X1, Y0, H)])
    b.box("WallGreen", X0, X0 + 0.1, Y0, Y1, 0.0, 2.55)
    b.box("WallGreen", X1 - 0.1, X1, Y0, Y1, 0.0, 2.55)
    # soffit over the back part, timber beams and cream ceiling
    b.box("Trim", X0, X1, Y0, -0.6, H - 0.1, H + 0.08)
    for xx in (-10.5, -5.2, 0.0, 5.2, 10.5):
        b.box("WoodDk", xx - 0.11, xx + 0.11, Y0, -0.6, H - 0.34, H - 0.1)

    # ---- left: ticket desk with counter, glass screen, cash desk and queue posts
    tx0, tx1 = -11.6, -6.0
    b.box("Counter", tx0, tx1, -3.0, -1.35, 0.0, 1.05)
    b.box("CounterDk", tx0 - 0.08, tx1 + 0.08, -3.1, -1.25, 1.05, 1.15)
    for xx in (-10.7, -8.8, -6.9):
        b.box("CounterDk", xx - 0.05, xx + 0.05, -3.02, -1.34, 0.15, 1.02)
    # glass screens and ticket windows above the counter
    for xa, xb in ((tx0 + 0.15, -9.8), (-9.55, -8.05), (-7.8, tx1 - 0.15)):
        b.box("Frame", xa, xb, -2.25, -2.15, 1.15, 2.42)
        b.box("Glass", xa + 0.09, xb - 0.09, -2.30, -2.10, 1.25, 2.32)
    b.box("Frame", tx0 + 0.05, tx1 - 0.05, -2.34, -2.06, 2.42, 2.55)
    # till and card reader
    b.box("Dark", -9.15, -8.68, -2.72, -2.15, 1.15, 1.48)
    b.box("Glass", -9.08, -8.75, -2.68, -2.20, 1.36, 1.44)
    b.box("WoodDk", tx1 - 0.55, tx1 - 0.32, -2.20, -2.08, 1.15, 1.32)
    # sign over the desk
    b.box("WoodDk", -10.9, -6.7, Y0 + 0.14, Y0 + 0.22, 3.82, 4.65)
    b.box("BoardLt", -10.75, -6.85, Y0 + 0.21, Y0 + 0.25, 3.93, 4.54)
    for k, col in enumerate(("Board", "MapYellow", "MapRed")):
        b.box(col, -10.45 + k * 1.2, -9.85 + k * 0.95 if False else -10.45 + k * 1.2 + 0.48, Y0 + 0.24, Y0 + 0.27, 4.08, 4.40)
    # queue posts and rope
    for xx in (-10.9, -9.7, -8.5, -7.3):
        b.cyl("Turnstile", xx, -0.25, 0.055, 0.0, 1.02, 0.055, 8)
        b.cyl("Dark", xx, -0.25, 0.19, 0.0, 0.10, 0.19, 10)
    for xa, xb in ((-10.9, -9.7), (-9.7, -8.5), (-8.5, -7.3)):
        b.box("PlushRed", xa, xb, -0.32, -0.27, 0.88, 0.96)
    visitor(b, -8.2, -0.75, 0.04, shirt="ShirtBlue", trousers="Navy")
    visitor(b, -9.8, 0.2, 0.04, shirt="ShirtYellow", trousers="Teal", child=True)
    # ---- centre: three turnstiles leading to the zoo
    for xx in (-3.4, -1.2, 1.0):
        b.box("Dark", xx - 0.18, xx + 0.18, -2.75, -0.75, 0.0, 1.08)
        b.box("Turnstile", xx - 0.22, xx + 0.22, -2.80, -0.70, 1.08, 1.20)
        b.box("Turnstile", xx - 0.05, xx + 0.05, -2.35, -1.15, 0.42, 1.06)
        b.box("BoardLt", xx - 0.26, xx + 0.26, -2.86, -2.80, 1.22, 1.46)
    # green sign panel above the turnstiles
    b.box("Board", -4.4, 2.2, Y0 + 0.1, Y0 + 0.18, 3.15, 4.05)
    b.box("BoardLt", -4.2, 2.0, Y0 + 0.17, Y0 + 0.22, 3.28, 3.42)
    b.box("BoardLt", -4.2, 0.2, Y0 + 0.17, Y0 + 0.22, 3.55, 3.66)
    b.box("MapYellow", 1.1, 1.75, Y0 + 0.17, Y0 + 0.23, 3.52, 3.86)
    # ---- right: gift shop shelves on the back wall and a low display table
    sx0, sx1 = 4.8, 12.2
    for k, zz in enumerate((0.55, 1.35, 2.15, 2.95)):
        b.box("Shelf", sx0, sx1, Y0 + 0.1, Y0 + 0.72, zz, zz + 0.09)
        for j in range(9):
            xx = sx0 + 0.45 + j * 0.78
            if (j + k) % 3 == 0:
                # plush animal: body, head, ears
                col = ("PlushRed", "PlushBlue", "PlushGreen", "PlushYellow", "Giraffe")[j % 5]
                b.cyl(col, xx, Y0 + 0.42, 0.19, zz + 0.09, zz + 0.46, 0.16, 8)
                b.cyl(col, xx, Y0 + 0.42, 0.15, zz + 0.46, zz + 0.68, 0.13, 8)
                b.cyl(col, xx - 0.11, Y0 + 0.42, 0.055, zz + 0.66, zz + 0.76, 0.035, 5)
                b.cyl(col, xx + 0.11, Y0 + 0.42, 0.055, zz + 0.66, zz + 0.76, 0.035, 5)
            elif (j + k) % 3 == 1:
                b.cyl("White" if j % 2 else "PlushYellow", xx, Y0 + 0.42, 0.11, zz + 0.09, zz + 0.30, 0.12, 8)
                b.cyl("Dark", xx + 0.09, Y0 + 0.4, 0.04, zz + 0.16, zz + 0.27, 0.04, 6)
            else:
                b.box("PlushBlue" if j % 2 else "MapRed", xx - 0.22, xx + 0.22, Y0 + 0.25, Y0 + 0.62, zz + 0.09, zz + 0.38)
    # display table with folded shirts and books
    b.box("Wood", 5.3, 11.4, -4.1, -2.9, 0.0, 0.82)
    b.box("WoodLt", 5.2, 11.5, -4.18, -2.82, 0.82, 0.92)
    for k in range(4):
        b.box(("PlushGreen", "PlushBlue", "MapYellow", "PlushRed")[k], 5.6 + k * 1.35, 6.45 + k * 1.35, -3.85, -3.15, 0.92, 1.08)
    b.box("BoardLt", 10.8, 11.3, -3.45, -3.25, 0.92, 1.38)
    visitor(b, 8.2, -1.6, 0.04, shirt="ShirtRed", trousers="Navy")
    # ---- animal panels on the back wall under the green band / in the centre back
    animal_sign(b, -1.3, Y0 + 0.2, 1.15, "giraffe", "GiraffeDk", 1.0)
    animal_sign(b, 1.9, Y0 + 0.2, 1.15, "elephant", "ElephantDk", 1.0)
    animal_sign(b, 4.25, Y0 + 0.2, 1.15, "bigcat", "BigCatDk", 0.95)
    # potted trees and plants at the cutaway edges
    for px, py in ((-12.0, 4.3), (12.0, 4.3), (3.9, 4.6), (-4.7, 4.6)):
        b.cyl("Pot", px, py, 0.42, 0.0, 0.5, 0.34, 10)
        b.cyl("Soil", px, py, 0.33, 0.46, 0.52, 0.31, 10)
        b.cyl("Trunk", px, py, 0.1, 0.5, 1.75, 0.08, 7)
        for j in range(6):
            a = 2 * math.pi * j / 6 + 0.4
            cx, cy = px + math.cos(a) * 0.72, py + math.sin(a) * 0.72
            b.solid("Leaf", [(px, py, 1.7), (cx + 0.22, cy, 2.1), (cx, cy, 2.65), (cx - 0.22, cy, 2.1)], [(0, 1, 2, 3)], False)
    # hanging pendant lamps over the desk and shop
    for lx in (-8.8, -1.2, 8.4):
        b.cyl("Iron", lx, -2.4, 0.02, 4.35, H - 0.1, 0.02, 5)
        b.cyl("Globe", lx, -2.4, 0.16, 4.12, 4.36, 0.20, 8)
    # benches by the cutaway front
    bench(b, -3.2, -1.0, 4.2)
    bench(b, 6.4, 8.6, 4.2)
    # exit doorway on the right wall into the zoo
    b.doorway(X1 - 0.12, 1.0, "v", 1.10, 2.42, glow="ExitGlow", glass="ExitGlass", t=0.22, d=0.14)
    # low kerb along the open cut
    b.box("Trim", X0, X1, Y1 - 0.22, Y1, 0.0, 0.16)


def build(name, out):
    if name == "botanicka":
        s, ext, yaw = botanicka_exterior(out)
        view = VIEWS[name]
        b = M(BOT_MATS)
        botanic_in(b)
        inn = b.make("BAI_", "BotanickaInterior", 0.0, yaw)
        file = "ba_botanicka.glb"
    else:
        s, ext, yaw = zoo_exterior(out)
        view = VIEWS[name]
        b = M(ZOO_MATS)
        zoo_in(b)
        inn = b.make("BAI_", "ZooInterior", 0.0, yaw)
        file = "ba_zoo.glb"
    for ob in (ext, inn):
        ob.data.calc_loop_triangles()
        print(ob.name, len(ob.data.loop_triangles), "triangles")
        ob.select_set(True)
    print(name, "yaw", round(yaw, 3), "view", view)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, file), export_format="GLB", use_selection=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(REPO, "public", "models")
    os.makedirs(out, exist_ok=True)
    for name in [a for a in args[1:] if not a.startswith("--")] or ["botanicka", "zoo"]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        build(name, out)


if __name__ == "__main__":
    main()
