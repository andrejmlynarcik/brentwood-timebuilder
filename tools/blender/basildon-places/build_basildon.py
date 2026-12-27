"""Basildon outlying places (tile 33_-1): Gloucester Park, Jermayns Park, the playground,
the small green, Dhesi Supermarkets, Boots Pharmacy and St Paul's Methodist Church.

Run: blender --background --factory-startup --python build_basildon.py [-- id id ...]
Raw GLBs go to OPL_RAW (default ./raw) as bsp_<id>.glb, with prefix BSP_.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLD = os.path.dirname(HERE)
for _p in (os.path.join(BLD, "outlying-places"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from opl_runner import run  # noqa: E402
from opl_core import *  # noqa: E402,F401,F403

TAG, PREFIX = "bsp", "BSP_"


def roof_unit(b, x, y, z, w=1.2, d=0.9, h=0.6, deg=0.0, mat="ZincLight"):
    b.obox(mat, x, y, w, d, deg, z, z + h, mat)
    b.obox("Frame", x, y, w + 0.1, d + 0.1, deg, z + h, z + h + 0.07, "Frame")


def pond_pts(cx, cy, rx, ry, deg=0.0, n=22, seed=0, wob=0.07):
    rg = Rng(seed * 13 + 5)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = 1.0 + rg.u(-wob, wob)
        pts.append(lpt(cx, cy, deg, rx * rr * math.cos(a), ry * rr * math.sin(a)))
    return pts


def pond(b, rg, cx, cy, rx, ry, deg=0.0, seed=0, n=24, reeds=90, z=0.068):
    outer = pond_pts(cx, cy, rx * 1.08, ry * 1.06, deg, n, seed + 1, 0.04)
    pts = pond_pts(cx, cy, rx, ry, deg, n, seed, 0.07)
    b.plane("WaterLight", outer, z - 0.014, 0.02, top="WaterLight")
    b.plane("Water", pts, z, 0.05, top="Water")
    for i in range(reeds):
        k = rg.i(0, len(pts) - 1)
        t = rg.r()
        ax, ay = pts[k]
        bx, by = pts[(k + 1) % len(pts)]
        px, py = ax + (bx - ax) * t + rg.u(-0.8, 0.8), ay + (by - ay) * t + rg.u(-0.8, 0.8)
        hh = rg.u(0.45, 1.05)
        col = rg.pick(("Reed", "Reed", "LeafOlive", "LeafLight"))
        b.obox(col, px, py, rg.u(0.35, 0.75), rg.u(0.35, 0.75), rg.u(0, 90), z - 0.03, z + hh, col)
    return pts


def tree_if(b, rg, x, y, h, r, kind="round", margin=1.2):
    if inpoly(x, y, safe_inset(b.o, margin)):
        b.tree(x, y, h, r, kind, tree_colour(rg, kind), int(abs(x * 5 + y * 3)))


def poly_tree_line(b, rg, poly, every=10.0, kinds=("round", "tall", "birch"), h=(7.5, 11.0), r=(2.5, 3.5),
                   seed=0, jitter=0.6, mown=None, width=2.4, wm="Path"):
    if mown:
        b.path(poly + [poly[0]], width, wm, 0.064, 0.025)
    ins = safe_inset(b.o, 1.0)
    for i in range(len(poly)):
        a, c_ = poly[i], poly[(i + 1) % len(poly)]
        L = math.hypot(c_[0] - a[0], c_[1] - a[1])
        d = every * 0.5
        while d < L:
            f = d / L
            px, py = a[0] + (c_[0] - a[0]) * f + rg.u(-jitter, jitter), a[1] + (c_[1] - a[1]) * f + rg.u(-jitter, jitter)
            kd = rg.pick(kinds)
            b.tree(px, py, rg.u(*h), rg.u(*r), kd, tree_colour(rg, kd), seed + i * 31 + int(d))
            d += every


# --------------------------------------------------------------------------- 137350 Gloucester Park
def s_137350(b):
    rg = Rng(137350)
    b.plane("GrassLight", b.o, 0.035, 0.025)
    lake = pond(b, rg, 22.0, -82.0, 14.5, 28.0, 4.0, seed=137350, n=28, reeds=150)
    # lakeside loop and spine north through the park to the pitches
    loop = [(22, -46), (34, -50), (39, -62), (40, -80), (39, -96), (36, -106), (29, -113), (19, -113),
            (11, -105), (8, -92), (8, -78), (11, -64), (15, -52), (22, -46)]
    spine = [(22, -46), (26, -30), (20, -14), (24, 2), (18, 20), (10, 36), (4, 52), (0, 66)]
    branch1 = [(24, 2), (0, 18), (-24, 26), (-44, 30)]
    branch2 = [(10, 36), (-10, 54), (-30, 64)]
    for p in (loop, spine, branch1, branch2):
        b.path(p, 2.4, "Path", 0.064, 0.025)
    # pitches on the wide northern ground
    pitch_pair(b, -26.0, 48.0, 52.0, 34.0, 0.0, mat="Pitch", surround="GrassLight")
    pitch_pair(b, 20.0, 46.0, 40.0, 32.0, 0.0, mat="Pitch", surround="GrassLight")
    pitch_pair(b, -20.0, 75.0, 44.0, 16.0, 0.0, mat="Pitch3G", surround="GrassLight", line="PitchLine")
    # playground east of the spine
    playground_kit(b, 10.0, -2.0, 21.0, 14.0, 0.0, towers=2, swings=1, roundabout_=True, seesaw_=False,
                   springers=3, sandpit=True, seed=137350)
    # wildflower patches
    for (px, py, pw, pd, pdg) in ((-34, 6, 13, 8, 20), (30, 22, 12, 8, -15), (-58, 38, 11, 8, 10),
                                  (-50, 64, 12, 7, -10)):
        wild_patch(b, rg, px, py, pw, pd, pdg, n=26)
    # trees: scatter avoiding the lake, paths, pitches and play area
    ex = [rect_pts(22.0, -82.0, 36.0, 66.0, 4.0)]
    for p in (loop, spine, branch1, branch2):
        ex += path_boxes(p, 2.6)
    for r in ((-26.0, 48.0, 57.0, 39.0, 0.0), (20.0, 46.0, 45.0, 37.0, 0.0), (-20.0, 75.0, 49.0, 21.0, 0.0),
              (10.0, -2.0, 24.5, 17.0, 0.0)):
        ex.append(rect_pts(*r))
    b.scatter_safe(78, rg, kinds=("round", "tall", "birch", "round", "conifer"), h=(7.5, 12.0), r=(2.6, 3.9),
                   margin=3.0, exclude=ex, seed=137350, attempt=70)
    b.scatter_safe(28, rg, kinds=("shrub",), h=(1.6, 2.8), r=(1.5, 2.4), margin=2.0, exclude=ex, seed=137351,
                   attempt=30)
    # waterside willows
    for (x, y, h, r) in ((5.0, -64.0, 10.5, 3.6), (4.0, -86.0, 11.0, 3.7), (18.5, -120.5, 10.0, 3.4),
                         (34.5, -115.0, 10.5, 3.5), (40.5, -70.0, 9.5, 3.2)):
        tree_if(b, rg, x, y, h, r, "round", 1.0)
    # benches, bins and lamps
    for (x, y, dg) in ((26, -44, 0), (39.0, -110.0, -70), (4.5, -102.0, 90), (11.5, -54.0, 20),
                       (23.0, 8.0, 180), (12.0, 34.0, 180), (-18.0, 25.0, 110), (-44.0, 67.0, 0)):
        bench(b, x, y, dg)
    for (x, y) in ((25, -42.5), (2.5, -96.0), (22.0, 4.0), (-12.0, 36.5)):
        bin_(b, x, y)
    for (x, y) in ((24, -48.0), (38.0, -56.0), (10.0, -112.0), (22.0, 12.0), (12.0, 44.0), (-30.0, 27.0)):
        lamp(b, x, y, 4.6)


# --------------------------------------------------------------------------- 137352 Jermayns Park
def s_137352(b):
    rg = Rng(137352)
    b.plane("GrassLight", b.o, 0.035, 0.025)
    pond(b, rg, -5.0, 4.0, 8.0, 5.0, 0.0, seed=137352, n=20, reeds=55)
    main = [(-26, -16), (-19, -10), (-10, -6), (2, 0), (16, 5), (30, 8)]
    north = [(-10, -6), (-17, 5), (-10, 15), (4, 20), (20, 14), (16, 5)]
    spur = [(16, 5), (24, -4), (30, -10)]
    for p in (main, north, spur):
        b.path(p, 2.2, "Path", 0.064, 0.025)
    playground_kit(b, -15.0, -18.0, 15.0, 10.0, 8.0, towers=1, swings=1, roundabout_=False, seesaw_=False,
                   springers=2, sandpit=True, seed=137352)
    patches = [(2.0, -15.0, 10.0, 6.0, -8.0), (-25.0, 5.0, 9.0, 7.0, 15.0), (24.0, 13.0, 9.0, 6.0, 10.0)]
    for (px, py, pw, pd, pdg) in patches:
        wild_patch(b, rg, px, py, pw, pd, pdg, n=22)
    ex = [rect_pts(-5.0, 4.0, 19.0, 13.0, 0.0), rect_pts(-15.0, -18.0, 18.0, 13.0, 8.0)]
    for p in (main, north, spur):
        ex += path_boxes(p, 2.5)
    for (px, py, pw, pd, pdg) in patches:
        ex.append(rect_pts(px, py, pw + 1.0, pd + 1.0, pdg))
    b.scatter_safe(30, rg, kinds=("round", "tall", "birch", "round"), h=(7.0, 11.0), r=(2.4, 3.5), margin=2.8,
                   exclude=ex, seed=137352, attempt=60)
    b.scatter_safe(12, rg, kinds=("shrub",), h=(1.5, 2.6), r=(1.4, 2.2), margin=1.8, exclude=ex, seed=137353,
                   attempt=30)
    for (x, y, dg) in ((-24.0, -8.5, 55), (-6.0, -9.2, 190), (5.0, 4.0, 80), (16.0, 17.5, 10),
                       (-19.0, 8.0, 100), (25.0, 4.5, -80)):
        bench(b, x, y, dg)
    for (x, y) in ((-20.0, -12.5), (14.0, 2.5), (21.0, 13.5)):
        bin_(b, x, y)
    for (x, y) in ((-30.0, -18.0), (-13.0, -7.5), (18.0, 6.8), (28.0, 10.0)):
        lamp(b, x, y, 4.4)


# --------------------------------------------------------------------------- 137353 Playground
def s_137353(b):
    rg = Rng(137353)
    b.plane("GrassLight", b.o, 0.035, 0.025)
    playground_kit(b, -1.0, -2.0, 20.0, 14.0, 6.0, towers=2, swings=1, roundabout_=True, seesaw_=True,
                   springers=3, sandpit=True, seed=137353)
    # low fence around the play pad, leaving gaps for the paths
    fence(b, [(-11.2, -11.2), (-12.9, 4.9), (9.2, 7.2), (10.9, -8.9)],
          h=1.05, mat="DarkFrame", post_every=2.4, rails=(0.35, 0.85), z0=0.04)
    paths = [
        [(-17, -10.5), (-13, -8.5), (-10.65, -6.0)],
        [(9.4, -2.2), (15, -1.5), (20, -5.5)],
        [(-4, 5.5), (-6, 11), (-8, 17)],
        [(-3, -9.6), (-8, -13), (-13, -17)],
    ]
    for p in paths:
        b.path(p, 2.0, "Path", 0.064, 0.025)
    ex = [rect_pts(-1.0, -2.0, 23.0, 17.0, 6.0)]
    for p in paths:
        ex += path_boxes(p, 2.2)
    b.scatter_safe(16, rg, kinds=("round", "tall", "birch"), h=(7.0, 11.0), r=(2.4, 3.4), margin=2.4,
                   exclude=ex, seed=137353, attempt=60)
    b.scatter_safe(7, rg, kinds=("shrub",), h=(1.4, 2.4), r=(1.3, 2.1), margin=1.8, exclude=ex, seed=137354,
                   attempt=30)
    for (x, y, dg) in ((-9.2, -11.4, 200), (10.2, -8.2, -70), (-2.0, 7.4, 6), (-5.0, -11.8, 190)):
        bench(b, x, y, dg)
    for (x, y) in ((-15.0, -8.5), (12.6, -8.2)):
        bin_(b, x, y)
    for (x, y) in ((-16.5, -10.2), (14.0, -1.0), (-8.0, 16.5), (-12.0, -15.0)):
        lamp(b, x, y, 4.4)


# --------------------------------------------------------------------------- 137354 small green
def s_137354(b):
    rg = Rng(137354)
    b.plane("Grass", b.o, 0.035, 0.025)
    # mown central strip
    b.plane("GrassLight", rect_pts(-1.0, -3.0, 48.0, 8.0, 4.0), 0.048, 0.018)
    path = [(-24.5, -4.5), (-12, -5.5), (4, -5), (20, -3), (31, -2)]
    b.path(path, 2.2, "Path", 0.064, 0.025)
    # hedge along the northern edge
    hedge(b, [(-28.0, 9.4), (-12.0, 9.7), (6.0, 9.7), (24.0, 9.5), (29.5, 9.2)], 0.95, 1.45, "Hedge", seed=137354)
    flowerbed(b, -2.0, 0.6, 2.8, 0.62, 4.0, cols=("FlowerRed", "FlowerPink", "FlowerWhite"), z=0.09, rng=rg,
              edge="Soil", n=12)
    ex = path_boxes(path, 2.4) + [rect_pts(-1.0, -3.0, 48.0, 8.0, 4.0),
                                  rect_pts(-1.0, 0.6, 3.4, 1.2, 4.0),
                                  rect_pts(0.0, 9.5, 60.0, 1.8, 0.0)]
    b.scatter_safe(10, rg, kinds=("round", "tall", "birch"), h=(7.0, 10.5), r=(2.4, 3.3), margin=3.0,
                   exclude=ex, seed=137354, attempt=70)
    b.scatter_safe(5, rg, kinds=("shrub",), h=(1.4, 2.2), r=(1.3, 2.0), margin=2.0, exclude=ex, seed=137355,
                   attempt=30)
    bench(b, 6.0, -2.2, 0.0)
    bench(b, 17.0, -0.6, 0.0)
    bench(b, -16.0, -3.4, 0.0)
    bin_(b, 2.4, -1.8)
    bin_(b, 24.0, 0.8)
    lamp(b, -22.0, -0.6, 4.4)
    lamp(b, 12.0, -0.6, 4.4)
    lamp(b, 28.0, 0.6, 4.4)


# --------------------------------------------------------------------------- 137467 Dhesi Supermarkets
def s_137467(b):
    D = 6.1
    rg = Rng(137467)
    b.plane("Tarmac", b.o, 0.038, 0.02)
    cx, cy = lpt(0.0, 0.0, D, -1.6, 2.3)
    fs = convenience_store(b, cx, cy, 16.4, 9.6, D, h=3.6, wall="WallCream", roof="flat", roofmat="Felt",
                           fascia="PcGreen", z=2.5, top=3.08, door_frac=0.55,
                           signs=[("DHESI SUPERMARKETS", "PcYellow", 0.48, 0.40, 15.0)], posters=4,
                           seed=137467, side_wins=True, rear_wins=True)
    # roof plant
    for lx, ly, w, d in ((-6.0, 4.4, 1.6, 1.1), (-1.6, 1.6, 1.3, 1.0), (3.6, 4.5, 1.5, 1.0)):
        px, py = lpt(0.0, 0.0, D, lx, ly)
        roof_unit(b, px, py, 3.6, w, d, 0.55, D)
    # forecourt parking bays in front
    pcx, pcy = lpt(0.0, 0.0, D, -1.6, -5.6)
    car_park(b, pcx, pcy, 15.6, 4.8, D, rows=1, cols=5, mat=None, cars=(1, 3), seed=137467)
    # bollards along the shopfront and a trolley bay
    for lx in (-8.9, -5.0, -1.1, 2.8, 6.7):
        px, py = lpt(0.0, 0.0, D, lx + 1.6 - 1.6, -3.05)
        b.obox("DarkFrame", px, py, 0.12, 0.12, D, 0.04, 0.98, "DarkFrame")
    tx, ty = lpt(0.0, 0.0, D, 7.7, -3.5)
    b.plane("TarmacLight", rect_pts(tx, ty, 2.6, 1.1, D), 0.05, 0.02)
    for ox in (-1.2, 1.2):
        px, py = lpt(0.0, 0.0, D, 7.7 + ox, -3.5)
        b.obox("Frame", px, py, 0.07, 1.0, D, 0.05, 1.6, "Frame")
    bin_(b, *lpt(0.0, 0.0, D, -9.4, -3.4))
    rg


# --------------------------------------------------------------------------- 137469 Boots Pharmacy
def s_137469(b):
    D = -83.4
    rg = Rng(137469)
    b.plane("Tarmac", b.o, 0.038, 0.02)
    cx, cy = lpt(0.0, 0.0, D, 0.0, 0.6)
    fs = convenience_store(b, cx, cy, 44.0, 14.0, D, h=4.3, wall="WallCream", roof="flat", roofmat="Felt",
                           fascia="CycleBlue", z=2.7, top=3.3, door_frac=0.52,
                           signs=[("BOOTS PHARMACY", "White", 0.48, 0.46, 20.0)], posters=5,
                           seed=137469, side_wins=True, rear_wins=True, frame="Frame")
    # roof units
    for lx, ly, w, d in ((-17.5, 3.2, 1.9, 1.3), (-8.6, 1.2, 1.5, 1.1), (0.4, 4.2, 2.0, 1.3),
                         (9.2, 1.0, 1.4, 1.0), (17.6, 3.4, 1.8, 1.2)):
        px, py = lpt(0.0, 0.0, D, lx, ly)
        roof_unit(b, px, py, 4.3, w, d, 0.6, D)
    # projecting pharmacy sign over the pavement
    F = fs["S"]
    hanging_sign(b, F, F.len * 0.80, 3.86, "PHARMACY", mat="CycleBlue", col="White", size=1.0)
    # front bays
    pcx, pcy = lpt(0.0, 0.0, D, 0.0, -8.3)
    car_park(b, pcx, pcy, 32.0, 4.2, D, rows=1, cols=7, deep=4.2, mat=None, cars=(1, 4, 6), seed=137469)
    for lx in (-21.6, 21.6):
        px, py = lpt(0.0, 0.0, D, lx, -6.6)
        bench(b, px, py, D)
    bin_(b, *lpt(0.0, 0.0, D, 22.6, -6.9))
    for lx in (-23.4, 23.4):
        px, py = lpt(0.0, 0.0, D, lx, -7.0)
        lamp(b, px, py, 4.6)
    rg


# --------------------------------------------------------------------------- 137472 St Paul's Methodist Church
def s_137472(b):
    D = 7.1
    rg = Rng(137472)
    b.plane("Grass", b.o, 0.035, 0.025)
    # tarmac forecourt in the south-west strip and along the front of the west block
    fc = [lpt(0.0, 0.0, D, x, y) for x, y in ((-14.15, -14.9), (-10.45, -14.9), (-10.35, -4.4),
                                              (-2.4, -4.4), (-2.4, -3.35), (-14.15, -3.35))]
    b.plane("Tarmac", fc, 0.048, 0.022)
    # west worship block: flat-roofed brick block
    wx, wy = lpt(0.0, 0.0, D, -8.0, 3.2)
    fs = school_block(b, wx, wy, 11.5, 13.0, D, h=4.0, wall="WallRed", roof="flat", roofmat="Felt",
                      bays=4, win_kind="tall", trim="Stone", entrance=None)
    F = fs["S"]
    # shallow cornice band and name band across the front
    F.rect("Stone", 0.0, F.len, 2.86, 3.02, 0, 0.10)
    F.rect("PubBlue", 0.8, F.len - 0.8, 2.96, 3.26, 0, 0.14)
    sign_fit(F, F.len * 0.5, 3.11, 0.26, "ST PAUL'S METHODIST CHURCH", "White", 0.14, w=F.len - 1.8)
    # entrance door towards the forecourt (west end of the south face)
    s0 = 2.35
    F.rect("Frame", s0 - 0.95, s0 + 0.95, 0.1, 2.55, 0, 0.11)
    F.rect("PubBlue", s0 - 0.88, s0 - 0.03, 0.1, 2.5, 0, 0.145)
    F.rect("PubBlue", s0 + 0.03, s0 + 0.88, 0.1, 2.5, 0, 0.145)
    F.rect("Glass", s0 - 0.74, s0 - 0.14, 0.58, 1.86, 0, 0.17)
    F.rect("Glass", s0 + 0.14, s0 + 0.74, 0.58, 1.86, 0, 0.17)
    F.rect("Stone", s0 - 1.2, s0 + 1.2, 2.62, 2.78, 0, 0.46)
    # east hall with a square pyramid roof and a small cross at the apex
    hx, hy = lpt(0.0, 0.0, D, 10.4, -0.8)
    b.mass("WallCream", rect_pts(hx, hy, 10.4, 10.4, D), 0, 4.2, roof="Slate")
    b.plane("GrassLight", rect_pts(hx, hy, 11.0, 11.0, D), 0.05, 0.02) if False else None
    pyramid(b, "RoofGrey", hx, hy, base=11.4, h=3.3, deg=D, z=4.2, apex=None, col2=None)
    ax, ay = hx, hy
    b.obox("DarkFrame", ax, ay, 0.12, 0.12, D, 7.5, 8.6, "DarkFrame")
    b.obox("DarkFrame", ax, ay, 0.62, 0.12, D, 8.1, 8.24, "DarkFrame")
    # rooms round the hall: a south narthex with tall windows and a west link to the brick block
    b.mass("WallCream", rect_pts(*lpt(0.0, 0.0, D, 10.4, -6.55), 9.0, 2.2, D), 0, 3.5, roof="RoofGrey")
    lx, ly = lpt(0.0, 0.0, D, 1.6, 0.4)
    school_block(b, lx, ly, 8.2, 4.4, D, h=3.2, wall="WallCream", roof="flat", roofmat="Felt", bays=2,
                 win_kind="tall", trim="Stone", entrance=None)
    # hall windows on its south, east and north faces
    hfs = b.faces(hx, hy, 10.4, 10.4, D)
    for key in ("S", "E", "N", "W"):
        g = hfs[key]
        for i in range(3):
            g.win(g.len * (i + 0.5) / 3.0, 0.95, 1.25, 2.95, frame="Frame", glass="StainedGlass" if i == 1 else "Glass",
                  v=2, h=1, sill="Stone")
    # forecourt planting and a couple of trees
    flowerbed(b, *lpt(0.0, 0.0, D, -12.9, -14.0), 1.5, 0.9, D, cols=("FlowerRed", "FlowerWhite", "FlowerPink"),
              z=0.09, rng=rg, edge="Soil", n=8)
    bench(b, *lpt(0.0, 0.0, D, -10.6, -8.2), D + 90.0)
    lamp(b, *lpt(0.0, 0.0, D, -10.2, -13.6), 4.2)
    for (lx_, ly_, h, r, kind) in ((-12.6, -12.2, 6.0, 1.5, "round"), (-12.6, -8.2, 5.5, 1.4, "birch"),
                                   (17.1, -5.8, 7.0, 1.7, "round"), (16.9, 4.3, 7.5, 1.8, "tall"),
                                   (1.0, -6.0, 6.5, 1.3, "birch")):
        tx_, ty_ = lpt(0.0, 0.0, D, lx_, ly_)
        b.tree(tx_, ty_, h, r, kind, tree_colour(rg, kind), int(abs(lx_ * 7 + ly_ * 3)))


FUN = {
    137350: s_137350, 137352: s_137352, 137353: s_137353, 137354: s_137354,
    137467: s_137467, 137469: s_137469, 137472: s_137472,
}

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)), FUN, TAG, PREFIX)
