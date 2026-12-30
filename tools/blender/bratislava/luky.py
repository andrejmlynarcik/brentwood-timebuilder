"""The round church of Our Lady of Sorrows in Lúky, Petržalka (plot 1010138), next to Lidl Lúky juh,
and a few buildings round it: the low pavilion north-east (1010204), the long shop block west of
Lidl (1010104), the three-storey block (1010087), the Dr. Max pharmacy kiosk (1010120) and the two
CityPark apartment buildings (1010125 A and 1010124 B).

Usage: blender --background --python tools/blender/bratislava/luky.py -- <out folder> [names...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses are in docs/build/luky.md.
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
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export  # noqa: E402
from mlynske import COLOURS as BASE, GLOW, homes, plot_shape  # noqa: E402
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

COLOURS = {
    **BASE,
    "Board": "f4f2ec", "SignRed": "c8102e", "Navy": "1d3557", "Mint": "b7dcd1", "MintDk": "93c4b8",
    "Buttress": "eef2ee", "RoofBrownDk": "56463d", "RoofBrownLt": "7a6a5e", "GlassGold": "e5b64a",
    "GlassRoof": "9fc6d4", "Cream": "e8dfc8", "WallGrey": "d9d9d5", "WhitePanel": "e4e3df",
    "WallWarm": "e9e5db", "ShopCool": "a9c8d6", "AccentRed": "b02a2e", "AccentBrown": "8a6a4f",
    "GlassPale": "93a9b4", "GlassBlue": "7b9eb0", "Gold": "d8aa3a", "Plinth": "8b8d8e",
    "Trunk": "5b4633", "Pave": "c9c1ae", "PaveDk": "a9a290", "Green": "4f7a4a",
}
LUKY_GLOW = {**GLOW, "GlassGold": 0.55, "Letters": 0.4, "GlassRoof": 0.18, "ShopCool": 0.25, "GlassBlue": 0.1, "Gold": 0.15}
KX, KY = 74280, 110540
LIDL = (17.110906, 48.099044)
LUKY = {"kostolluky": 1010138, "luky_pavilion": 1010204, "luky_shops": 1010104, "luky_block": 1010087,
        "luky_lekaren": 1010120, "citypark_a": 1010125, "citypark_b": 1010124}


def P(c, u, v, a, b, z=0.0):
    q = c + u * a + v * b
    return (q.x, q.y, z)


def abox(h, mat, c, u, v, a0, a1, b0, b1, z0, z1):
    at = c + u * ((a0 + a1) / 2) + v * ((b0 + b1) / 2)
    h.block(mat, (at.x, at.y), u, abs(a1 - a0), abs(b1 - b0), z0, z1)


def face_ab(h, mat, c, u, v, pts, out_ab=(0, 0, 1)):
    out = u * out_ab[0] + v * out_ab[1]
    h.face(mat, [P(c, u, v, *p) for p in pts], (out.x, out.y, out_ab[2] if len(out_ab) > 2 else 0))


def wall_ab(h, c, u, v, a0, b0, a1, b1):
    q0, q1 = P(c, u, v, a0, b0), P(c, u, v, a1, b1)
    return h.wall((q0[0], q0[1]), (q1[0], q1[1]))


def glass_shopfront(h, w, z0=0.45, z1=2.45, bay=3.3, frame="Dark", glass="ShopCool", edge=0.45):
    """A row of shop windows in frames along the bottom of a wall."""
    if w.len < 2 * edge + 1.2:
        return
    n = max(1, round((w.len - 2 * edge) / bay))
    bw = (w.len - 2 * edge) / n
    for i in range(n):
        a, b = edge + i * bw + 0.18, edge + (i + 1) * bw - 0.18
        h.pane(frame, w, a - 0.1, b + 0.1, z0 - 0.1, z1 + 0.12, 0.07)
        h.pane(glass, w, a, b, z0, z1, 0.1)
        h.pane(frame, w, (a + b) / 2 - 0.05, (a + b) / 2 + 0.05, z0, z1, 0.12)
        if z1 - z0 > 1.6:
            h.pane(frame, w, a, b, z0 + (z1 - z0) * 0.68, z0 + (z1 - z0) * 0.68 + 0.07, 0.12)


# ------------------------------------------------------------------------------ the church
def kostolluky(h, s):
    """Round modern church: mint walls with slanting white buttresses and amber slits, dark faceted
    roof with rib strips and roof glass, tall pale tower with stepped open crown and cross, entrance
    canopy towards Lidl, low cream pastoral wing and paved forecourt."""
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # forecourt on the real plot
    h.shell("Plinth", p, 0.0, 0.14)
    h.lid("Pave", p, 0.14)
    # direction of Lidl from the church centre (plot anchor -> local metres)
    anc = Vector(((LIDL[0] - s["c"][0]) * KX, (LIDL[1] - s["c"][1]) * KY))
    to = anc - c
    th = math.atan2(to.dot(v), to.dot(u))
    er = u * math.cos(th) + v * math.sin(th)
    et = -u * math.sin(th) + v * math.cos(th)
    q0 = c

    def RBOX(mat, r0, r1, t0, t1, z0, z1):
        at = c + er * ((r0 + r1) / 2) + et * ((t0 + t1) / 2)
        h.block(mat, (at.x, at.y), er, abs(r1 - r0), abs(t1 - t0), z0, z1)

    def RP(r, t, z):
        q = c + er * r + et * t
        return (q.x, q.y, z)

    def quadrant(mat, pts, out_rt):
        out = er * out_rt[0] + et * out_rt[1]
        h.face(mat, [P(c, er, et, *q) for q in pts], (out.x, out.y, 0))

    N = 24
    R = 10.2
    # round nave
    h.prism("Mint", h.ngon(N, R, q0.x, q0.y), 0.14, 4.62)
    h.prism("Plinth", h.ngon(N, R + 0.16, q0.x, q0.y), 0.14, 0.82)
    h.prism("Trim", h.ngon(N, R + 0.22, q0.x, q0.y), 4.42, 4.72)
    # 12 slanting white buttresses and 12 tall amber slits between them
    for k in range(12):
        t = th + math.pi / 12 + k * 2 * math.pi / 12  # slits
        # slit on the wall
        da, db = math.cos(t), math.sin(t)
        ta, tb = -db, da
        pts = []
        for dz, hw in ((0.95, 0.42), (4.25, 0.26)):
            for sgn in (-1, 1):
                pts.append((R * da + ta * hw * sgn + da * 0.05, R * db + tb * hw * sgn + db * 0.05, dz))
        h.face("GlassGold", [pts[0], pts[1], pts[3], pts[2]], (da, db, 0))
        # buttress at the angle between two slits
        bt = t + math.pi / 12
        ca, cb = math.cos(bt), math.sin(bt)
        pa, pb = -cb, ca
        def rp(rad, side, z):
            return P(c, u, v, rad * ca + pa * side, rad * cb + pb * side, z)
        vs = [rp(R + 2.3, -0.28, 0.14), rp(R + 2.3, 0.28, 0.14), rp(R + 0.22, 0.22, 4.5), rp(R + 0.22, -0.22, 4.5)]
        h.solid("Buttress", vs, [(0, 1, 2, 3)], False)
        vs2 = [rp(R + 2.5, -0.22, 0.14), rp(R + 2.5, 0.22, 0.14), rp(R + 0.35, 0.16, 4.45), rp(R + 0.35, -0.16, 4.45)]
        h.solid("Trim", vs2, [(0, 1, 2, 3)], False)
    # dark faceted cone roof
    rings = [h.ngon(N, 11.7, q0.x, q0.y), h.ngon(N, 10.2, q0.x, q0.y), h.ngon(N, 6.0, q0.x, q0.y), h.ngon(N, 3.6, q0.x, q0.y)]
    zs = [4.62, 5.35, 7.55, 8.25]
    prev = [(x, y, zs[0]) for x, y in rings[0]]
    for ring, z in zip(rings[1:], zs[1:]):
        cur = [(x, y, z) for x, y in ring]
        h.loft("RoofBrownDk", prev, cur)
        prev = cur
    h.lid("RoofBrownDk", Polygon([(x, y) for x, y, _ in prev]), zs[-1])
    # roof ribs and three strips of roof glass
    for k in range(12):
        t = th + k * 2 * math.pi / 12
        da, db = math.cos(t), math.sin(t)
        ta, tb = -db, da
        for j, (r0, r1, z0, z1, wd) in enumerate(((11.55, 10.3, 4.7, 5.38, 0.14), (10.15, 6.1, 5.42, 7.56, 0.11), (5.95, 3.7, 7.6, 8.22, 0.08))):
            h.face("RoofBrownLt", [P(c, u, v, r0 * da - ta * wd, r0 * db - tb * wd, z0), P(c, u, v, r0 * da + ta * wd, r0 * db + tb * wd, z0),
                                   P(c, u, v, r1 * da + ta * wd, r1 * db + tb * wd, z1), P(c, u, v, r1 * da - ta * wd, r1 * db - tb * wd, z1)], (da, db, 1))
    for k in (1, 4, 7, 10):
        t = th + k * 2 * math.pi / 12 + math.pi / 12
        da, db = math.cos(t), math.sin(t)
        ta, tb = -db, da
        for r0, r1, z0, z1, wd in ((10.6, 6.7, 5.2, 7.35, 1.35), (9.4, 7.7, 5.88, 6.93, 0.75)):
            pts = [P(c, u, v, r0 * da - ta * wd, r0 * db - tb * wd, z0 + 0.08), P(c, u, v, r0 * da + ta * wd, r0 * db + tb * wd, z0 + 0.08),
                   P(c, u, v, r1 * da + ta * wd * 0.8, r1 * db + tb * wd * 0.8, z1 + 0.08), P(c, u, v, r1 * da - ta * wd * 0.8, r1 * db - tb * wd * 0.8, z1 + 0.08)]
            h.face("GlassRoof", pts, (da, db, 1))

    # tower towards the rear, seen over the roof: shaft, slit windows, stepped open crown and cross
    RBOX("Cream", -4.6, -1.7, -1.55, 1.55, 6.6, 20.2)
    RBOX("Trim", -4.75, -1.55, -1.7, 1.7, 19.9, 20.35)
    RBOX("Plinth", -4.7, -1.6, -1.65, 1.65, 18.8, 19.0)
    # slit windows on the radial face towards Lidl and the two tangent faces
    for zz in (12.4, 15.0, 17.2):
        h.face("GlassGold", [RP(-1.68, -0.45, zz), RP(-1.68, 0.45, zz), RP(-1.68, 0.45, zz + 1.25), RP(-1.68, -0.45, zz + 1.25)], (er.x, er.y, 0))
    for sg in (-1, 1):
        for zz in (13.2, 16.1):
            h.face("GlassGold", [RP(-4.0, sg * 1.57, zz), RP(-2.3, sg * 1.57, zz), RP(-2.3, sg * 1.57, zz + 1.1), RP(-4.0, sg * 1.57, zz + 1.1)], (et.x * sg, et.y * sg, 0))
    # stepped open crown: four rising fins separated by narrow openings
    for t0, t1, top in ((-1.55, -0.95, 21.0), (-0.55, 0.0, 21.7), (0.4, 0.98, 22.3), (1.35, 1.55, 21.6)):
        RBOX("Cream", -4.6, -2.0, t0, t1, 20.2, top)
    RBOX("Trim", -4.7, -1.9, -1.6, -0.93, 21.0, 21.2)
    RBOX("Trim", -4.7, -1.9, 0.38, 1.0, 22.3, 22.5)
    # gold cross on the highest fin
    at = c + er * (-3.3) + et * (0.69)
    h.block("Gold", (at.x, at.y), et, 0.16, 0.16, 22.5, 25.0)
    h.block("Gold", (at.x, at.y), et, 1.05, 0.16, 24.3, 24.47)

    # entrance porch facing Lidl: canopy, posts, glass doors, steps
    RBOX("RoofBrownDk", R - 0.4, R + 3.0, -3.4, 3.4, 3.02, 3.28)
    RBOX("Trim", R - 0.4, R + 3.1, -3.55, 3.55, 3.28, 3.42)
    for t in (-3.15, 3.15):
        RBOX("Buttress", R + 2.55, R + 2.95, t - 0.2, t + 0.2, 0.14, 3.05)
    for s0, s1 in ((-2.0, -1.92), (-0.08, 0.0), (1.92, 2.0)):
        RBOX("Trim", R + 0.04, R + 0.22, s0, s1, 0.14, 3.05)
    for t0, t1 in ((-1.9, -0.08), (0.02, 1.9)):
        h.face("ShopCool", [RP(R + 0.16, t0, 0.3), RP(R + 0.16, t1, 0.3), RP(R + 0.16, t1, 2.65), RP(R + 0.16, t0, 2.65)], (er.x, er.y, 0))
    RBOX("Trim", R + 0.14, R + 0.28, -2.06, 2.06, 2.65, 2.82)
    for k in range(3):
        RBOX("Plinth", R + 3.1 + k * 0.35, R + 3.45 + k * 0.35, -3.0, 3.0, 0.14, 0.3 - k * 0.07)
    # low cream pastoral wing on one side
    RBOX("Cream", -2.8, 4.6, -14.2, -9.4, 0.14, 4.15)
    RBOX("Plinth", -2.9, 4.7, -14.3, -9.35, 0.14, 0.7)
    RBOX("RoofBrownDk", -3.2, 5.0, -14.8, -9.0, 4.15, 4.42)
    RBOX("Trim", -3.1, 4.9, -14.7, -9.05, 4.42, 4.55)
    # wing windows on the side facing Lidl (tangent -14.2? use radial face r=-2.8 and r=4.6)
    for sg, rr in ((1, 4.62), (-1, -2.82)):
        for t0 in (-13.65, -12.2, -10.75):
            h.face("GlassGold" if int(abs(t0) * 10) % 3 else "Glass", [RP(rr, t0, 1.2), RP(rr, t0 + 1.1, 1.2), RP(rr, t0 + 1.1, 3.0), RP(rr, t0, 3.0)], (er.x * sg, er.y * sg, 0))
    # a few young trees and planters on the forecourt
    for rr, tt in ((R + 4.3, 5.2), (R + 4.4, -5.0), (R + 3.0, 7.0)):
        q = c + u * (rr * math.cos(th) - math.sin(th) * tt) + v * (rr * math.sin(th) + math.cos(th) * tt)
        h.block("Trunk", (q.x, q.y), u, 0.2, 0.2, 0.14, 1.9)
        h.prism("Green", h.ngon(7, 1.15, q.x, q.y), 1.7, 3.6)
        h.cone("Green", [(q.x + 0.85 * math.cos(2 * math.pi * i / 7), q.y + 0.85 * math.sin(2 * math.pi * i / 7), 3.5) for i in range(7)], (q.x, q.y, 4.7))
        h.prism("Plinth", h.ngon(10, 0.75, q.x, q.y), 0.14, 0.4)


# ------------------------------------------------------------------------------ neighbours
def luky_pavilion(h, s):
    """Low public building north-east of the church (plot 1010204): 3.7 m walls of grey panels with
    white seams, a long ribbon of high windows on the main walls, glazed entrance lobby, flat roof
    with rim and roof units."""
    p = plan(s)
    top = max(3.5, min(s["h"] - 0.55, 4.4))
    h.shell("WallGrey", p, 0, top)
    for w in outer(h, p):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.65, 0.07)
        n = max(1, round(w.len / 2.7))
        for i in range(1, n):
            ss = w.len * i / n
            h.pane("Seam", w, ss - 0.035, ss + 0.035, 0.65, top - 0.4, 0.05)
        h.pane("Trim", w, 0, w.len, top - 0.38, top + 0.05, 0.13)
        if w.len > 8:
            k = max(1, round((w.len - 2.0) / 5.4))
            bw = (w.len - 2.0) / k
            for i in range(k):
                a, b = 1.0 + i * bw + 0.25, 1.0 + (i + 1) * bw - 0.25
                h.pane("Frame", w, a - 0.1, b + 0.1, 2.35, 3.15, 0.08)
                h.pane("ShopCool" if i % 2 == 0 else "Glass", w, a, b, 2.45, 3.05, 0.1)
                h.pane("Frame", w, (a + b) / 2 - 0.05, (a + b) / 2 + 0.05, 2.45, 3.05, 0.11)
    roof(h, p, top, rim=0.65)
    plant(h, p, top, 204, vents=5, lights=0, solar=0)
    # glazed entrance lobby on the longest wall
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 6:
        m = w.len / 2
        a, b = m - 2.6, m + 2.6
        h.pane("Trim", w, a - 0.2, b + 0.2, 0.0, 2.55, 0.14)
        h.pane("ShopCool", w, a, b, 0.1, 2.35, 0.18)
        for k in range(1, 4):
            ss = a + (b - a) * k / 4
            h.pane("Trim", w, ss - 0.06, ss + 0.06, 0.1, 2.35, 0.2)
        h.pane("Trim", w, a, b, 2.35, 2.55, 0.2)


def luky_shops(h, s):
    """Long two-storey shop and office block west of Lidl (plot 1010104): cream walls, glazed shops
    with coloured awnings along the longest side, a band of upper windows, flat roof with units."""
    p = plan(s)
    top = max(5.5, min(s["h"] - 0.7, 7.2))
    h.shell("WallWarm", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    awn = ["AccentRed", "Green", "Navy", "AccentBrown"]
    for w in outer(h, p):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.7, 0.07)
        h.pane("Trim", w, 0, w.len, 3.25, 3.5, 0.09)
        h.pane("Trim", w, 0, w.len, top - 0.36, top + 0.02, 0.14)
        glass_shopfront(h, w, 0.45, 2.85, 4.2, "Dark", "ShopCool" if w is main else "GlassDk", 0.55)
        n = max(1, round(w.len / 3.6))
        bw = w.len / n
        for i in range(n):
            c = (i + 0.5) * bw
            a, b = c - 0.75, c + 0.75
            if b - a < 0.7:
                continue
            z0, z1 = 4.25, min(top - 0.65, 5.65)
            if z1 - z0 < 0.8:
                continue
            h.pane("Trim", w, a - 0.16, b + 0.16, z0 - 0.14, z1 + 0.14, 0.06)
            h.pane("Frame", w, a, b, z0, z1, 0.09)
            h.pane("Glass", w, a + 0.07, (a + b) / 2 - 0.04, z0 + 0.08, z1 - 0.08, 0.11)
            h.pane("Glass", w, (a + b) / 2 + 0.04, b - 0.07, z0 + 0.08, z1 - 0.08, 0.11)
    # awnings along the main front, one colour per bay
    if main.len > 6:
        nb = max(2, round((main.len - 1.2) / 4.2))
        bw = (main.len - 1.2) / nb
        for i in range(nb):
            a, b = 0.6 + i * bw + 0.18, 0.6 + (i + 1) * bw - 0.18
            h.face(awn[i % len(awn)], [main.p(a, 2.95, 0.08), main.p(b, 2.95, 0.08), main.p(b, 2.62, 1.05), main.p(a, 2.62, 1.05)], (0, 0, 1))
            h.pane(awn[i % len(awn)], main, a, b, 2.4, 2.62, 1.05)
    roof(h, p, top, rim=0.6)
    plant(h, p, top, 104, vents=4, lights=0, solar=0)


def luky_block(h, s):
    """Three-storey pale block west of the shops (plot 1010087): horizontal ribbons of windows,
    white floor bands and piers, a glazed stair tower, flat roof with units."""
    p = plan(s)
    top = max(7.5, min(s["h"] - 0.85, 9.6))
    h.shell("WallGrey", p, 0, top)
    for w in outer(h, p):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.7, 0.07)
        h.pane("Trim", w, 0, w.len, 3.25, 3.5, 0.1)
        h.pane("Trim", w, 0, w.len, 6.2, 6.45, 0.1)
        h.pane("Trim", w, 0, w.len, top - 0.35, top + 0.02, 0.14)
        nb = max(2, round((w.len - 1.0) / 4.2))
        bw = (w.len - 1.0) / nb
        for f, z0 in enumerate((1.0, 3.8, 6.7)):
            z1 = min(top - 0.55, z0 + 1.75)
            if z1 - z0 < 0.7:
                continue
            for i in range(nb):
                a, b = 0.5 + i * bw + 0.25, 0.5 + (i + 1) * bw - 0.25
                h.pane("Frame", w, a - 0.08, b + 0.08, z0 - 0.1, z1 + 0.1, 0.06)
                h.pane("GlassBlue" if (i + f) % 4 == 0 else "Glass", w, a, b, z0, z1, 0.09)
                h.pane("Trim", w, (a + b) / 2 - 0.055, (a + b) / 2 + 0.055, z0, z1, 0.11)
                if f > 0 and i % 2 == 1 and w.len > 12:
                    h.pane("Trim", w, a - 0.06, b + 0.06, z0 + 0.35, z0 + 0.43, 0.13)
        for i in range(nb + 1):
            ss = min(w.len, max(0.0, 0.5 + i * bw))
            h.pane("Trim", w, max(0.0, ss - 0.14), min(w.len, ss + 0.14), 0.7, top - 0.35, 0.11)
    roof(h, p, top, rim=0.65)
    plant(h, p, top, 87, vents=4, lights=0, solar=2)
    # stair tower with a vertical strip of glass at one end of the main wall
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 10:
        a, b = 1.2, 4.0
        h.pane("Trim", w, a - 0.2, b + 0.2, 0.0, top + 0.35, 0.16)
        for f in range(3):
            z0 = 1.0 + f * 2.85
            h.pane("ShopCool", w, a + 0.2, b - 0.2, z0, min(top - 0.55, z0 + 1.95), 0.19)


def citypark(h, s, pid):
    """CityPark apartment building in Lúky (plots 1010125 A and 1010124 B): pale render, ground
    floor base, rows of windows, glass-railed balconies, flat roof with rim and roof units."""
    homes(h, s, wall="Cream", trim="Trim", glass="GlassBlue", rail="GlassPale", storey=3.05, ground=4.0, bay=3.2,
          seed=pid % 97, vents=3, every=2, slab=True)


def luky_lekaren(h, s):
    """Dr. Max pharmacy kiosk between Lidl and the church (plot 1010120): white pavilion with glass
    walls, red fascia and the red name."""
    p = plan(s)
    top = max(2.8, min(s["h"] - 0.35, 3.1))
    h.shell("WhitePanel", p, 0, top - 0.55)
    for w in outer(h, p):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.08)
        glass_shopfront(h, w, 0.65, top - 0.9, 2.7, "Dark", "ShopCool", 0.45)
        h.pane("SignRed", w, 0, w.len, top - 0.58, top, 0.14)
        h.pane("Trim", w, 0, w.len, top, top + 0.2, 0.32)
    h.lid("Flat", p, top + 0.2)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 4:
        h.pane("Board", w, 0.6, w.len - 0.6, top - 0.54, top - 0.03, 0.18)
        h.text(w, w.len / 2, top - 0.47, 0.36, "Dr. Max", "SignRed", 0.22, most=w.len - 1.6)


BUILD = {"kostolluky": kostolluky, "luky_pavilion": luky_pavilion, "luky_shops": luky_shops, "luky_block": luky_block,
         "luky_lekaren": luky_lekaren, "citypark_a": lambda h, s: citypark(h, s, 1010125), "citypark_b": lambda h, s: citypark(h, s, 1010124)}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for key, pid in LUKY.items():
        if ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        print("#", key, pid, s["h"], s["k"], s.get("n"))
        h = House(**COLOURS)
        BUILD[key](h, s)
        export(h, f"ba_{pid}", s["c"], OUT, LUKY_GLOW)


if __name__ == "__main__":
    main()
