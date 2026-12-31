"""20 Fenchurch Street: the Sky Garden's flaring glass exterior (plot 2165028, 160 m) and its
enterable Sky Garden cutaway (*Interior node): three-storey glazed conservatory, planting, bar,
restaurant terrace and lookout edge. One GLB carries both; compress with `gltf-transform meshopt`
ONLY (not optimize) so the Interior node and Enter/Exit materials survive.
Usage: blender --background --python tools/blender/london/skygarden.py -- <out folder>
Sources and guesses: docs/build/london.md."""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
BRAT = os.path.abspath(os.path.join(HERE, "..", "bratislava"))
INT = os.path.abspath(os.path.join(HERE, "..", "interiors"))
for p in (HERE, BRAT, INT, os.path.abspath(os.path.join(HERE, ".."))):
    if p not in sys.path:
        sys.path.insert(0, p)
from int_core import M  # noqa: E402
from london_kit import GLOW, axes, base, export, outer, plan, plot_shape, poly_of, rgb, sign  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PLOT = 2165028
WALK_GLOW = {**GLOW, "EnterGlass": 0.8, "EnterGlow": 1.0, "ExitGlass": 0.8, "ExitGlow": 1.0}
EXTRA = dict(EnterGlass="4ab0ff", EnterGlow="ffd070", ExitGlass="4ab0ff", ExitGlow="ffd070")
VIEW = dict(plot=PLOT, eye=(0.0, 24.5, 8.6), target=(0.0, -1.5, 3.6))


# ============================================================================== exterior
def scaled(poly, c, k):
    return affinity.scale(poly, xfact=k, yfact=k, origin=(c.x, c.y))


def ring(poly, z, k=1.0, c=(0.0, 0.0)):
    return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k, z) for x, y in poly.exterior.coords[:-1]]


def sky_exterior(spec):
    s = plot_shape(PLOT)
    p = plan(s)
    c, u, long, wide = axes(p)
    h = base(**EXTRA)
    # silhouette profile: the tower flares outward from the base to the Sky Garden floors
    prof = [(0.0, 0.79), (7.5, 0.80), (36.0, 0.845), (72.0, 0.90), (108.0, 0.955), (138.0, 0.99), (150.0, 1.0)]
    for i in range(len(prof) - 1):
        z0, k0 = prof[i]
        z1, k1 = prof[i + 1]
        pb, pt = scaled(p, c, k0), scaled(p, c, k1)
        h.loft("GlassBlue" if i % 2 else "Glass", ring(pb, z0, 1.0, (c.x, c.y)), ring(pt, z1, 1.0, (c.x, c.y)))
        # mullions on this storey band (vertical fins following the lean)
        walls = h.walls(pt)
        for w in walls:
            if w.len < 1.5:
                continue
            n = max(1, int(w.len / 3.6))
            for j in range(1, n):
                ss = w.len * j / n
                h.pane("Frame", w, ss - 0.13, ss + 0.13, z0, z1, 0.10)
        # floor slab band protruding slightly from the glass
        kb = k1 + 0.012
        h.prism("Frame", [(x, y) for x, y in scaled(p, c, kb).exterior.coords[:-1]], z1 - 0.30, z1 + 0.12)
    # vertical dark-glass strips and pale gold fins near the Sky Garden floors
    topw = h.walls(scaled(p, c, 0.90))
    for w in topw:
        if w.len >= 4.0:
            n = max(2, int(w.len / 7.2))
            for j in range(n):
                ss = (j + 0.5) * w.len / n
                h.pane("GlassDk", w, ss - 1.25, ss + 1.25, 12.0, 150.0, 0.05)
    # ground floor: plinth, shopfronts, canopies and the glowing Sky Garden entrance
    gpoly = scaled(p, c, 0.79)
    g0 = scaled(p, c, 0.80)
    h.prism("Plinth", [(x, y) for x, y in gpoly.exterior.coords[:-1]], 0.0, 0.9)
    gw = h.walls(g0)
    for w in gw:
        if w.len < 2.0:
            continue
        n = max(1, int(w.len / 6.0))
        for j in range(n):
            ss = (j + 0.5) * w.len / n
            h.pane("Frame", w, ss - 2.2, ss + 2.2, 0.9, 5.6, 0.08)
            h.pane("ShopCool", w, ss - 2.0, ss + 2.0, 1.05, 5.4, 0.11)
            h.pane("Frame", w, ss - 0.07, ss + 0.07, 1.05, 5.4, 0.14)
        h.pane("Dark", w, 0, w.len, 5.6, 6.1, 0.16)
        h.pane("Frame", w, -0.5, w.len + 0.5, 6.1, 6.35, 0.9)  # canopy over the pavement
        h.pane("Trim", w, -0.5, w.len + 0.5, 6.35, 6.55, 0.95)
    # entrance on the longest ground-floor front: gold surround, blue glowing glass
    wf = max(gw, key=lambda q: q.len)
    sc = wf.len / 2
    h.pane("Gold", wf, sc - 2.5, sc + 2.5, 0.2, 4.0, 0.16)
    h.pane("EnterGlow", wf, sc - 2.25, sc + 2.25, 0.3, 3.85, 0.19)
    h.pane("EnterGlass", wf, sc - 2.05, sc + 2.05, 0.42, 3.7, 0.22)
    h.pane("Frame", wf, sc - 0.06, sc + 0.06, 0.3, 3.85, 0.26)
    h.pane("Frame", wf, sc - 2.25, sc + 2.25, 3.16, 3.28, 0.26)
    h.pane("Frame", wf, sc - 2.25, sc + 2.25, 0.3, 0.46, 0.26)
    h.pane("Gold", wf, sc - 3.2, sc + 3.2, 4.15, 4.9, 0.2)
    sign(h, wf, sc, 4.28, 0.5, "SKY GARDEN", mat="DarkBlue", letters="Gold", wide=6.0, d=0.25)

    # Sky Garden crown: glazing ribs, curved lantern roof, open-air roof terrace and plant
    zt = 150.0
    h.prism("Gold", [(x, y) for x, y in scaled(p, c, 1.008).exterior.coords[:-1]], zt - 0.6, zt + 0.3)
    h.prism("Frame", [(x, y) for x, y in scaled(p, c, 1.012).exterior.coords[:-1]], zt + 0.3, zt + 0.65)
    crown = [(1.0, zt + 0.65), (0.93, zt + 3.0), (0.78, zt + 5.6), (0.55, zt + 7.6), (0.30, zt + 8.9)]
    for i in range(len(crown) - 1):
        k0, z0 = crown[i]
        k1, z1 = crown[i + 1]
        h.loft("GlassBlue" if i % 2 else "Glass", ring(p, z0, k0, (c.x, c.y)), ring(p, z1, k1, (c.x, c.y)))
        kk = k1 + 0.018
        h.prism("Frame", [(x, y) for x, y in scaled(p, c, kk).exterior.coords[:-1]], z1 - 0.2, z1 + 0.14)
    # crown vertical ribs
    cw = h.walls(scaled(p, c, 0.93))
    for w in cw:
        if w.len < 2.0:
            continue
        for j in range(max(1, int(w.len / 4.2))):
            ss = (j + 0.5) * w.len / max(1, int(w.len / 4.2))
            h.pane("Frame", w, ss - 1.7, ss + 1.7, zt + 0.65, zt + 3.0, 0.12)
    # open-air terrace on the roof of the lantern: paving, balustrade posts, small trees' planters
    h.lid("Path", scaled(p, c, 0.28), zt + 9.0)
    tp = scaled(p, c, 0.29)
    for w in h.walls(tp):
        if w.len < 1.0:
            continue
        h.pane("Metal", w, 0, w.len, zt + 9.0, zt + 10.2, 0.7)
        h.pane("Gold", w, 0, w.len, zt + 10.2, zt + 10.34, 0.78)
        for j in range(int(w.len / 2.6) + 1):
            ss = min(w.len, j * 2.6)
            h.pane("Metal", w, ss - 0.06, ss + 0.06, zt + 9.0, zt + 10.3, 0.76)
    # roof plant and the slender mast
    h.prism("Vent", h.ngon(8, 3.2, c.x - 2.0, c.y + 1.0), zt + 9.0, zt + 11.0)
    h.prism("Metal", h.ngon(6, 1.2, c.x + 2.4, c.y - 1.4), zt + 9.0, zt + 12.4)
    h.box("Metal", c.x - 0.12, c.x + 0.12, c.y - 0.12, c.y + 0.12, zt + 9.0, zt + 15.5)
    wtop = max(h.walls(scaled(p, c, 1.0)), key=lambda q: q.len)
    sign(h, wtop, wtop.len / 2, zt - 2.5, 1.25, "SKY GARDEN", mat="DarkBlue", letters="Gold", wide=min(wtop.len - 4, 15), d=0.2)
    return h, s, c, u, wide, math.degrees(math.atan2(u.y, u.x))


# ============================================================================== interior
def mats(cols):
    out = {}
    for k, v in cols.items():
        if isinstance(v, str):
            out[k] = (*rgb(v, 0.82, 0.0), 0)
        elif len(v) == 4:
            out[k] = (*rgb(v[0], v[1], v[2]), v[3])
        else:
            out[k] = (*rgb(v[0], v[1], v[2]), 0)
    out.update({"EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "EnterGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0),
                "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "ExitGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0)})
    return out


SKY_COLS = dict(
    Iron="2f3c40", Frame="e9e4d8", Glass=("9fc2d0", 0.18, 0.05), GlassRoof=("c4dde2", 0.22, 0.05),
    Stone="d8d0c0", StoneDk="b1a892", PathDk="70777a", FloorA="cdbfa7", FloorB="c1b197", FloorWood="9b7550",
    FloorDeck="82603f", Soil="4a3a2c", Pot="5d5f62", Trunk="6b523b", Leaf="3f7c4c", LeafLt="5c9c5f",
    PalmLeaf="4e8a52", FlowerRed="c8474b", FlowerYellow="e3b63e", FlowerPurple="8a63ad", FlowerWhite="f1eee4",
    FlowerPink="d98aa0", Wood="a17a52", WoodLt="c39f74", WoodDk="5f4630", Bar="34505c", BarTop="2d3236",
    Steel="a7afb1", Copper="b77a4a", Fabric="b8433d", Fabric2="325b78", Fabric3="dccdab", Skin="e0b08f",
    Trousers="2c3440", Shirt="d8d2c4", Shirt2="5e7896", Bottle="3d6a4b", Bottle2="7a3f2c", GlassBottle="a8c4c2",
    Coffee="3b2a20", Pastry="d9a55b", Menu="2a3236", Sign="1f3a50", Lamp="f6e3a0", Telescope="3a4042",
    Trim="e9e4d8", Pave="b9b3a6",
)


def visitor(b, x, y, z=0.0, shirt="Shirt", trousers="Trousers", high=1.7, child=False, face=0):
    if child:
        high *= 0.68
    b.cyl(trousers, x, y, high * 0.09, z, z + high * 0.45, high * 0.075, 7)
    b.cyl(shirt, x, y, high * 0.12, z + high * 0.44, z + high * 0.84, high * 0.14, 7)
    b.cyl("Skin", x, y, high * 0.06, z + high * 0.84, z + high * 0.92, high * 0.075, 7)
    b.cyl("Skin", x, y, high * 0.03, z + high * 0.92, z + high, 0.015, 6)
    dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[face % 4]
    b.cyl(shirt, x + dx * high * 0.1, y + dy * high * 0.1, high * 0.035, z + high * 0.58, z + high * 0.82, high * 0.03, 5)


def bench(b, x0, x1, y, z=0.0, face=0):
    b.box("WoodLt", x0, x1, y - 0.28, y + 0.28, z + 0.43, z + 0.50)
    b.box("Iron", x0 + 0.1, x0 + 0.18, y - 0.26, y + 0.26, z, z + 0.43) if False else None
    for xx in (x0 + 0.18, x1 - 0.18):
        b.box("Iron", xx - 0.05, xx + 0.05, y - 0.24, y + 0.24, z, z + 0.43)
    by = y - 0.27 * (1 if face else -1)
    b.box("WoodLt", x0, x1, by - 0.04, by + 0.04, z + 0.52, z + 0.94)


def planter(b, x0, x1, y0, y1, z=0.0, kerb="Stone", seed=1, flower=True, tall=0.38):
    b.box(kerb, x0, x1, y0, y1, z, z + tall)
    b.box("Soil", x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, z + tall - 0.02, z + tall + 0.06)
    zz = z + tall + 0.04
    n = max(1, int((x1 - x0) * (y1 - y0) * 0.55))
    cols = ("FlowerRed", "FlowerYellow", "FlowerPurple", "FlowerWhite", "FlowerPink")
    for i in range(n):
        fx = ((i * 37 + seed * 11) % 100) / 100
        fy = ((i * 61 + seed * 17) % 100) / 100
        px, py = x0 + 0.35 + (x1 - x0 - 0.7) * fx, y0 + 0.35 + (y1 - y0 - 0.7) * fy
        hh = 0.34 + ((i * 13) % 10) / 24.0
        b.cyl("Leaf" if i % 4 else "LeafLt", px, py, 0.17, zz, zz + hh, 0.025, 5)
        if flower and i % 2 == 0:
            b.cyl(cols[i % 5], px, py, 0.11, zz + hh * 0.78, zz + hh * 0.78 + 0.11, 0.035, 6)


def palm(b, x, y, h=5.8, lean=0.5, z=0.0, n=8, sc=1.0):
    b.cyl("Pot", x, y, 0.48 * sc, z, z + 0.52 * sc, 0.38 * sc, 10)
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
        b.solid("PalmLeaf", [(p0.x, p0.y, p0.z), (p1.x + tx * w, p1.y + ty * w, p1.z), (p2.x, p2.y, p2.z), (p1.x - tx * w, p1.y - ty * w, p1.z)], [(0, 1, 2, 3)], False)


def tree(b, x, y, z=0.0, h=6.0, sc=1.0):
    """A tall indoor tree: trunk and two tiers of broad leaves."""
    b.cyl("Trunk", x, y, 0.22 * sc, z, z + h * 0.72, 0.12 * sc, 8)
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.1
        r0, r1 = 0.4 * sc, (2.3 if i % 2 else 1.75) * sc
        z0 = z + h * (0.60 + 0.04 * (i % 4))
        p0 = (x + math.cos(a) * r0, y + math.sin(a) * r0, z0)
        p1 = (x + math.cos(a) * r1, y + math.sin(a) * r1, z0 + 0.55 * sc)
        tx, ty = -math.sin(a) * 0.6 * sc, math.cos(a) * 0.6 * sc
        b.quad("Leaf" if i % 3 else "LeafLt", [p0, (p1[0] + tx, p1[1] + ty, p1[2]), (p1[0] - tx * 0.3, p1[1] - ty * 0.3, p1[2] - 0.5 * sc), (p1[0] - tx, p1[1] - ty, p1[2])])
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.5
        r = (0.75 + 0.25 * (i % 3)) * sc
        cx, cy = x + math.cos(a) * r, y + math.sin(a) * r
        z0 = z + h * (0.82 + 0.05 * (i % 3))
        b.quad("Leaf" if i % 2 else "LeafLt", [(x, y, z + h * 0.72), (cx - 0.28 * sc, cy, z0), (cx, cy, z0 + 0.4 * sc), (cx + 0.28 * sc, cy, z0)])


def fern(b, x, y, z, sc=1.0):
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.2
        dx, dy = math.cos(a), math.sin(a)
        tx, ty = -dy * 0.18, dx * 0.18
        b.quad("LeafLt" if i % 2 else "Leaf", [(x, y, z), (x + dx * 0.6 * sc + tx, y + dy * 0.6 * sc + ty, z + 0.5 * sc), (x + dx * 1.1 * sc, y + dy * 1.1 * sc, z + 0.25 * sc), (x + dx * 0.6 * sc - tx, y + dy * 0.6 * sc - ty, z + 0.5 * sc)])


def stool(b, x, y, z=0.0, seat="Copper"):
    b.cyl("Steel", x, y, 0.26, z, z + 0.05, 0.26, 10)
    b.cyl("Steel", x, y, 0.05, z + 0.05, z + 0.72, 0.05, 8)
    b.cyl(seat, x, y, 0.22, z + 0.72, z + 0.80, 0.22, 10)


def table_set(b, x, y, z=0.0, chairs=2, seed=0, people=0):
    b.cyl("BarTop", x, y, 0.58, z + 0.72, z + 0.78, 0.58, 14)
    b.cyl("Steel", x, y, 0.07, z, z + 0.72, 0.07, 8)
    b.cyl("Steel", x, y, 0.34, z, z + 0.04, 0.34, 12)
    # cup and small menu on top
    b.cyl("Shirt", x + 0.16, y - 0.1, 0.06, z + 0.78, z + 0.88, 0.05, 8)
    b.box("Menu", x - 0.26, x - 0.06, y - 0.12, y + 0.12, z + 0.78, z + 0.80) if (seed % 3 == 0) else None
    spots = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    for i in range(chairs):
        dx, dy = spots[i]
        cxx, cyy = x + dx * 0.98, y + dy * 0.98
        b.cyl("WoodLt", cxx, cyy, 0.23, z + 0.42, z + 0.47, 0.23, 10)
        if dx:
            b.box("WoodLt", cxx - 0.03, cxx + 0.03, cyy - 0.22, cyy + 0.22, z + 0.47, z + 0.94)
        else:
            b.box("WoodLt", cxx - 0.22, cxx + 0.22, cyy - 0.03, cyy + 0.03, z + 0.47, z + 0.94)
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box("Iron", cxx + sx * 0.18 - 0.025, cxx + sx * 0.18 + 0.025, cyy + sy * 0.18 - 0.025, cyy + sy * 0.18 + 0.025, z, z + 0.42)
        if i < people:
            if dx > 0:
                pxx, pyy = cxx + 0.07, cyy
            elif dx < 0:
                pxx, pyy = cxx - 0.07, cyy
            else:
                pxx, pyy = cxx, cyy + (0.07 if dy > 0 else -0.07)
            b.cyl("Trousers", pxx, pyy, 0.16, z + 0.47, z + 0.82, 0.15, 8)
            b.cyl(("Shirt", "Shirt2", "Fabric", "Fabric2")[seed % 4], pxx, pyy, 0.19, z + 0.82, z + 1.26, 0.21, 8)
            b.cyl("Skin", pxx, pyy, 0.10, z + 1.26, z + 1.40, 0.11, 8)


def telescope(b, x, y, z=0.0, side=1):
    b.cyl("Telescope", x, y, 0.12, z, z + 1.05, 0.09, 8)
    b.cyl("Steel", x, y, 0.26, z, z + 0.05, 0.26, 10)
    # angled binocular head pointing toward the open lookout side (+v)
    for off in (-0.11, 0.11):
        b.cyl("Telescope", x + off, y - 0.16, 0.13, z + 1.05, z + 1.32, 0.11, 10)
        b.cyl("Steel", x + off, y + 0.18, 0.11, z + 1.32, z + 1.47, 0.14, 10)
        b.cyl("Lamp", x + off, y + 0.20, 0.085, z + 1.47, z + 1.50, 0.11, 10)
    b.box("Telescope", x - 0.24, x + 0.24, y - 0.2, y + 0.1, z + 1.0, z + 1.3)


def sky_in(b):
    X0, X1, Y0, Y1, H = -22.0, 22.0, -10.0, 10.0, 10.4
    # ---- floor: stone concourse round the edge, timber deck in the middle
    b.box("PathDk", X0 - 0.3, X1 + 0.3, Y0 - 0.3, Y1 + 0.3, -0.14, 0.0)
    for i in range(16):
        x = X0 + (X1 - X0) * i / 16
        w = (X1 - X0) / 16
        b.quad("FloorA" if i % 2 == 0 else "FloorB", [(x, -3.2, 0.03), (x + w, -3.2, 0.03), (x + w, 3.4, 0.03), (x, 3.4, 0.03)])
    b.box("FloorWood", X0, X1, Y0, -3.2, 0.0, 0.035)
    b.box("FloorWood", X0, X1, 3.4, Y1, 0.0, 0.035)
    b.box("PathDk", X0, X1, -3.32, -3.2, 0.0, 0.09)
    b.box("PathDk", X0, X1, 3.4, 3.52, 0.0, 0.09)
    # curved timber deck edge in the centre
    b.box("FloorDeck", -8.0, 8.0, -2.6, 2.8, 0.035, 0.07)

    # ---- back wall (y = Y0): two-storey glass curtain wall with mezzanine slab and iron mullions
    b.box("Stone", X0, X1, Y0 - 0.3, Y0, 0.0, 0.75)
    b.quad("Glass", [(X0, Y0 + 0.02, 0.75), (X1, Y0 + 0.02, 0.75), (X1, Y0 + 0.02, 4.1), (X0, Y0 + 0.02, 4.1)])
    b.quad("Glass", [(X0, Y0 + 0.02, 4.55), (X1, Y0 + 0.02, 4.55), (X1, Y0 + 0.02, H - 0.55), (X0, Y0 + 0.02, H - 0.55)])
    for zz in (0.72, 2.4, 4.05, 4.55, 7.4, H - 0.62):
        b.box("Iron", X0, X1, Y0 - 0.12, Y0 + 0.05, zz, zz + 0.12)
    for k in range(19):
        xx = X0 + (X1 - X0) * k / 18
        b.box("Iron", xx - 0.07, xx + 0.07, Y0 - 0.12, Y0 + 0.05, 0.72, H - 0.5)
    # mezzanine floor and its glass balustrade
    b.box("FloorDeck", X0, X1, Y0, Y0 + 5.6, 4.12, 4.42)
    b.box("Iron", X0, X1, Y0 + 5.5, Y0 + 5.6, 4.42, 4.96)
    b.box("Glass", X0, X1, Y0 + 5.52, Y0 + 5.58, 4.96, 5.92)
    b.box("Iron", X0, X1, Y0 + 5.48, Y0 + 5.6, 5.92, 6.04)
    for k in range(15):
        xx = X0 + (X1 - X0) * k / 14
        b.box("Iron", xx - 0.05, xx + 0.05, Y0 + 5.48, Y0 + 5.6, 4.42, 6.0)
    # recessed bar and bookshelves along the back of the mezzanine
    b.box("Bar", -9.0, 9.0, Y0 + 0.08, Y0 + 0.6, 4.42, 8.6)
    b.box("WoodLt", -9.1, 9.1, Y0 + 0.5, Y0 + 0.75, 4.42, 5.6)
    b.box("Copper", -9.15, 9.15, Y0 + 0.48, Y0 + 0.8, 5.56, 5.64)
    for zz in (6.3, 7.2, 8.1):
        b.box("WoodDk", -8.9, 8.9, Y0 + 0.66, Y0 + 0.76, zz - 0.06, zz)
    for i in range(28):
        xx = -8.5 + i * 0.62
        col = ("Bottle", "Bottle2", "Fabric", "Lamp", "Shirt2")[i % 5]
        hh = 0.42 + (i % 3) * 0.06
        b.cyl(col, xx, Y0 + 0.9, 0.06, 6.3, 6.3 + hh, 0.045, 6)
        b.cyl("GlassBottle", xx, Y0 + 0.9, 0.035, 6.3 + hh, 6.3 + hh + 0.12, 0.025, 6) if i % 2 == 0 else None

    # ---- end walls (glass with iron frames and stone piers)
    for xe, out in ((X0, 1), (X1, -1)):
        b.box("Stone", xe - 0.3 if out > 0 else xe, xe if out > 0 else xe + 0.3, Y0, Y1 + 0.2, 0.0, 0.8)
        b.quad("Glass", [(xe + 0.02 * out, Y0, 0.8), (xe + 0.02 * out, Y1, 0.8), (xe + 0.02 * out, Y1, H - 0.4), (xe + 0.02 * out, Y0, H - 0.4)])
        for zz in (0.76, 2.6, 4.5, 7.2, H - 0.52):
            b.box("Iron", xe - 0.1, xe + 0.1, Y0, Y1 + 0.1, zz, zz + 0.12)
        for yy in (Y0 + 0.05, -5.5, -0.5, 4.5, Y1 - 0.05):
            b.box("Iron", xe - 0.1, xe + 0.1, yy - 0.07, yy + 0.07, 0.76, H - 0.4)
    # ---- glazed roof behind the cutaway: curves from the back wall up to a ridge at y = -2.2
    RY, RZ = -2.4, H + 2.6
    b.quad("GlassRoof", [(X0, Y0, H - 0.46), (X1, Y0, H - 0.46), (X1, RY, RZ), (X0, RY, RZ)])
    b.quad("GlassRoof", [(X0, RY, RZ), (X1, RY, RZ), (X1, 2.8, H + 1.0), (X0, 2.8, H + 1.0)])  # short front slope
    for xx in (X0, -17.6, -13.2, -8.8, -4.4, 0.0, 4.4, 8.8, 13.2, 17.6, X1):
        # curved truss as three straight members on each side of the ridge
        for (ya, za), (yb, zb) in (((Y0, H - 0.5), (RY, RZ)), ((RY, RZ), (2.8, H + 1.0))):
            b.solid("Iron", [(xx - 0.08, ya, za - 0.08), (xx + 0.08, ya, za - 0.08), (xx + 0.08, ya, za + 0.08), (xx - 0.08, ya, za + 0.08),
                             (xx - 0.08, yb, zb - 0.08), (xx + 0.08, yb, zb - 0.08), (xx + 0.08, yb, zb + 0.08), (xx - 0.08, yb, zb + 0.08)],
                    [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
    for t in (0.3, 0.62):
        yy, zz = Y0 + (RY - Y0) * t, (H - 0.46) + (RZ - H + 0.46) * t
        b.box("Iron", X0, X1, yy - 0.04, yy + 0.04, zz - 0.05, zz + 0.05)
    # slatted timber roof fins near the cutaway edge
    for k in range(13):
        xx = -19.6 + k * 3.25
        b.box("WoodDk", xx - 0.12, xx + 0.12, 2.6, 7.2, H - 0.3, H - 0.12)

    # ---- front cut edge: stone kerb, glass balustrade panels, planters and telescopes
    b.box("Stone", X0, X1, Y1 - 0.18, Y1 + 0.12, 0.0, 0.16)
    for xa, xb in ((-21.0, -12.5), (-9.0, -4.2), (-1.2, 3.8), (7.0, 11.5), (14.2, 21.0)):
        b.box("Steel", xa, xb, Y1 - 0.36, Y1 - 0.28, 1.05, 1.11)
        b.box("Glass", xa, xb, Y1 - 0.335, Y1 - 0.31, 0.2, 1.05)
        for xx in (xa, (xa + xb) / 2, xb):
            b.box("Steel", xx - 0.04, xx + 0.04, Y1 - 0.37, Y1 - 0.27, 0.16, 1.11)
    telescope(b, -2.4, Y1 - 0.75, 0.0, 1)
    telescope(b, 2.0, Y1 - 0.75, 0.0, -1)

    # ---- left: the planted garden, in a big raised bed with mature trees and palms
    planter(b, -21.2, -7.0, -8.9, -0.6, 0.0, seed=3, tall=0.42)
    planter(b, -21.2, -16.0, -0.6, 2.6, 0.0, seed=5, tall=0.36)
    planter(b, -12.6, -7.0, 0.2, 2.8, 0.0, seed=7, tall=0.36)
    planter(b, -15.6, -12.8, 3.8, 8.6, 0.0, seed=9, tall=0.34)
    for tx, ty, th, ts in ((-18.4, -5.8, 8.2, 1.18), (-12.6, -6.4, 7.4, 1.0), (-9.6, -2.2, 6.2, 0.86), (-15.0, 1.0, 6.8, 0.96)):
        tree(b, tx, ty, 0.46, th, ts)
    for px, py, ph, pl, ps in ((-19.6, -1.8, 5.2, 0.55, 1.0), (-10.4, -7.6, 4.6, -0.4, 0.9), (-8.2, 1.4, 4.0, 0.5, 0.82),
                               (-13.6, 6.4, 4.8, 0.6, 0.95), (-20.0, -8.0, 4.2, 0.4, 0.85)):
        palm(b, px, py, ph, pl, 0.44, 8, ps)
    for fx, fy in ((-20.2, 2.0), (-17.2, 3.2), (-18.2, 7.4), (-14.0, 3.0), (-8.2, -0.2), (-12.4, -1.4), (-19.0, -0.2)):
        fern(b, fx, fy, 0.44, 1.0)
    # garden boulders and a small water rill with a stone edge
    b.box("StoneDk", -11.2, -7.8, -3.4, -2.8, 0.0, 0.3)
    b.quad("GlassRoof", [(-11.0, -3.3, 0.305), (-8.0, -3.3, 0.305), (-8.0, -2.9, 0.305), (-11.0, -2.9, 0.305)])
    # central island: low planter with an olive-like tree and curved bench
    planter(b, -5.2, -0.8, -2.2, 0.9, 0.0, kerb="FloorA", seed=11, tall=0.4)
    tree(b, -3.0, -0.7, 0.42, 4.6, 0.76)
    fern(b, -4.4, -1.4, 0.42, 0.85)
    fern(b, -1.4, 0.2, 0.42, 0.8)
    bench(b, 0.6, 4.4, -2.5, 0.0, face=0)
    bench(b, 0.6, 4.4, 2.9, 0.0, face=1)
    planter(b, 0.9, 3.8, 1.1, 2.0, 0.0, kerb="FloorA", seed=13, tall=0.34)

    # ---- right: the Sky Garden bar and café
    b.box("Bar", 6.6, 19.4, -6.6, -5.9, 0.0, 1.12)
    b.box("Copper", 6.45, 19.55, -6.75, -5.8, 1.10, 1.18)
    b.box("BarTop", 6.45, 19.55, -6.78, -5.76, 1.18, 1.24)
    b.box("Bar", 6.6, 7.4, -5.9, -2.6, 0.0, 1.12)
    b.box("Copper", 6.5, 7.5, -5.9, -2.5, 1.10, 1.18)
    b.box("BarTop", 6.46, 7.54, -5.9, -2.46, 1.18, 1.24)
    # back bar shelves, bottles, glassware and menu boards
    b.box("FloorWood", 6.3, 20.0, -9.1, -8.4, 0.0, 1.05)
    b.box("WoodDk", 6.3, 20.0, -9.1, -8.5, 1.05, 1.13)
    for zz in (1.9, 2.65, 3.4):
        b.box("WoodDk", 6.5, 19.8, -9.12, -8.95, zz - 0.08, zz)
        for i in range(34):
            xx = 6.8 + i * 0.38
            col = ("Bottle", "Bottle2", "GlassBottle", "Pastry", "Fabric2")[(i + int(zz * 10)) % 5]
            hh = 0.3 + ((i * 7) % 3) * 0.06
            b.cyl(col, xx, -9.03, 0.055, zz, zz + hh, 0.04, 6)
    for i in range(7):
        xx = 7.2 + i * 1.7
        b.box("Frame", xx - 0.7, xx + 0.7, -9.16, -9.1, 3.95, 4.55)
        b.box("Menu", xx - 0.6, xx + 0.6, -9.18, -9.1, 4.02, 4.48)
    b.box("Steel", 7.6, 19.2, -9.0, -8.9, 4.55, 4.66)  # shelf lights
    # bar equipment on the front counter: espresso machine, till, pastry dome, cups
    b.box("Steel", 8.4, 10.0, -7.4, -6.4, 1.24, 1.86)
    b.box("BarTop", 8.5, 9.9, -6.46, -6.38, 1.30, 1.80)
    b.cyl("Copper", 8.75, -6.9, 0.11, 1.24, 1.42, 0.1, 8)
    b.cyl("Copper", 9.65, -6.9, 0.11, 1.24, 1.42, 0.1, 8)
    b.box("Steel", 11.0, 11.7, -7.3, -6.5, 1.24, 1.52)
    b.box("BarTop", 11.08, 11.62, -6.9, -6.5, 1.52, 1.7)
    b.cyl("Steel", 13.4, -7.1, 0.42, 1.24, 1.36, 0.46, 12)
    b.cyl("GlassRoof", 13.4, -7.1, 0.42, 1.36, 1.86, 0.26, 12) if False else None
    for i in range(5):
        b.cyl("Pastry", 13.1 + i * 0.15, -7.15 + (i % 2) * 0.1, 0.075, 1.34, 1.5, 0.06, 7)
    for i in range(9):
        xx = 14.8 + i * 0.45
        b.cyl("Shirt", xx, -6.9, 0.055, 1.24, 1.36, 0.045, 7)
    for i in range(7):
        xx = 9.0 + i * 1.5
        b.cyl("Lamp", xx, -7.6, 0.07, 2.7, 2.84, 0.055, 6)
    for xx in (8.6, 12.4, 16.2, 19.2):
        b.box("Steel", xx - 0.025, xx + 0.025, -6.8, -6.75, 2.84, H - 0.4)
    # stools along the bar
    for i in range(7):
        stool(b, 8.2 + i * 1.55, -5.2)
    # two barmen behind the bar
    visitor(b, 10.4, -7.9, 0.1, "Shirt", "Trousers", 1.76)
    visitor(b, 15.2, -7.7, 0.1, "Shirt2", "Trousers", 1.72)

    # café tables on the right and in the centre; some with guests
    tables = [(9.2, 1.1, 2, 0), (12.4, 2.2, 3, 1), (15.6, 0.6, 2, 2), (18.4, 3.3, 2, 3),
              (10.0, 5.2, 3, 4), (13.6, 6.0, 2, 5), (17.0, 6.4, 3, 6), (6.0, 6.6, 2, 0)]
    for i, (tx, ty, ch, ppl) in enumerate(tables):
        table_set(b, tx, ty, 0.04, chairs=ch, seed=i, people=min(ch, ppl))
    # standing visitors chatting by the garden edge and the bar
    for vx, vy, vh, vc, vf in ((-5.4, 4.0, 1.74, "Shirt", 1), (-4.3, 4.4, 1.66, "Fabric2", 2), (0.1, 5.8, 1.7, "Shirt2", 0),
                               (2.6, 4.7, 1.62, "Fabric", 3), (5.0, -3.2, 1.78, "Shirt", 2), (6.2, 3.4, 1.68, "Fabric3", 1),
                               (-6.2, 6.1, 1.12, "Shirt2", 0, )):
        visitor(b, vx, vy, 0.04, vc, "Trousers", vh)
    # a child near the telescopes
    visitor(b, -1.0, 7.6, 0.04, "Fabric", "Trousers", 1.7, child=True)

    # ---- staircase up to the mezzanine on the left of centre, with a glass balustrade
    sx0, sx1 = -5.6, -4.2
    steps = 15
    for i in range(steps):
        yy = 1.4 + i * 0.28
        zz = i * (4.12 / steps)
        b.box("FloorDeck", sx0, sx1, yy, yy + 0.3, zz, zz + 0.1)
    for i in range(steps):
        yy = 1.4 + i * 0.28 + 0.15
        zz = i * (4.12 / steps)
        b.box("Iron", sx1 - 0.03, sx1 + 0.03, yy - 0.03, yy + 0.03, zz, zz + 1.0)
    b.solid("Steel", [(sx1, 1.4, 1.05), (sx1 + 0.05, 1.4, 1.05), (sx1 + 0.05, 1.4, 1.11), (sx1, 1.4, 1.11),
                      (sx1, 1.4 + steps * 0.28, 4.12 + 1.05), (sx1 + 0.05, 1.4 + steps * 0.28, 4.12 + 1.05),
                      (sx1 + 0.05, 1.4 + steps * 0.28, 4.12 + 1.11), (sx1, 1.4 + steps * 0.28, 4.12 + 1.11)],
            [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
    b.solid("Glass", [(sx1, 1.4, 0.1), (sx1 + 0.03, 1.4, 0.1), (sx1 + 0.03, 1.4 + steps * 0.28, 4.22), (sx1, 1.4 + steps * 0.28, 4.22)], [(0, 1, 2, 3)], False)

    # ---- mezzanine: tables on the upper terrace, drinkers at the rail, a host stand
    tables_up = [(-16.0, -2.6, 2, 1), (-10.4, -3.0, 2, 2), (3.2, -2.6, 2, 1), (9.0, -3.0, 3, 2), (15.6, -2.6, 2, 1)]
    for i, (tx, ty, ch, ppl) in enumerate(tables_up):
        table_set(b, tx, ty, 4.42, chairs=ch, seed=20 + i, people=min(ch, ppl))
    for vx, vy, vh, vc in ((-13.4, -4.55, 1.68, "Shirt"), (-7.2, -4.5, 1.74, "Shirt2"), (6.2, -4.6, 1.7, "Fabric"),
                           (12.4, -4.55, 1.66, "Fabric3")):
        visitor(b, vx, vy, 4.42, vc, "Trousers", vh, face=1)
    # pendant lamps over the bar and tables
    for xx in (-12.0, -6.0, 0.0, 6.0, 12.0):
        b.box("Steel", xx - 0.02, xx + 0.02, -3.6, -3.56, 8.2, H + 0.6)
        b.cyl("Lamp", xx, -3.6, 0.26, 7.9, 8.2, 0.12, 10)
        b.cyl("Copper", xx, -3.6, 0.3, 8.2, 8.3, 0.3, 10)

    # ---- exit doorway on the right wall, back to the lifts and the map
    b.doorway(X1 - 0.14, 2.4, "v", 1.05, 2.45, glow="ExitGlow", glass="ExitGlass", t=0.24, d=0.15)
    b.box("Sign", X1 - 0.36, X1 - 0.1, 0.6, 4.2, 2.9, 3.45)
    b.box("Lamp", X1 - 0.38, X1 - 0.36, 1.0, 3.8, 3.05, 3.3)
    # low kerb along the open cut
    b.box("Trim", X0, X1, Y1 - 0.05, Y1 + 0.16, 0.0, 0.13)


# ============================================================================== build
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(REPO, "public", "models")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = plot_shape(PLOT)
    h, s, c, u, wide, yaw = sky_exterior(spec)
    ext = h.finish("lo_skygarden", "LO_", (s["c"][1], s["c"][0]))
    # glow for the exterior's Enter materials and glass
    for mat in ext.data.materials:
        k = WALK_GLOW.get(mat.name[3:].split(".")[0])
        if k:
            p = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
            p.inputs["Emission Strength"].default_value = k
    b = M(mats(SKY_COLS))
    sky_in(b)
    inn = b.make("LOI_", "SkyGardenInterior", 0.0, yaw)
    for ob in (ext, inn):
        ob.data.calc_loop_triangles()
        print(ob.name, len(ob.data.loop_triangles), "triangles")
        ob.select_set(True)
    print("skygarden yaw", round(yaw, 3), "view", VIEW)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, "lo_skygarden.glb"), export_format="GLB", use_selection=True)


if __name__ == "__main__":
    main()
