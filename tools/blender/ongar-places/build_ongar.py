"""Ongar outlying places: Londis Four Wantz, Perfect Choice, Love Lane Park, Great Stony Park,
Ongar Wood, the allotments, a playground and the long meadow.

Run: blender --background --factory-startup --python build_ongar.py [-- id id ...]
Raw GLBs go to OPL_RAW (default ./raw) as ogp_<id>.glb, with prefix OGP_.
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

TAG, PREFIX = "ogp", "OGP_"


def roof_unit(b, x, y, z, w=1.2, d=0.9, h=0.6, deg=0.0, mat="ZincLight"):
    b.obox(mat, x, y, w, d, deg, z, z + h, mat)
    b.obox("Frame", x, y, w + 0.1, d + 0.1, deg, z + h, z + h + 0.07, "Frame")


def poly_tree_ring(b, rg, poly, every=10.0, kinds=("round", "tall", "birch"), h=(7.5, 11.0), r=(2.5, 3.5),
                   seed=0, jitter=0.9):
    for i in range(len(poly)):
        a, c_ = poly[i], poly[(i + 1) % len(poly)]
        L = math.hypot(c_[0] - a[0], c_[1] - a[1])
        d = every * 0.5
        while d < L:
            f = d / L
            px, py = a[0] + (c_[0] - a[0]) * f + rg.u(-jitter, jitter), a[1] + (c_[1] - a[1]) * f + rg.u(-jitter, jitter)
            kd = rg.pick(kinds)
            b.tree(px, py, rg.u(*h), rg.u(*r), kd, tree_colour(rg, kd), seed + i * 17 + int(d))
            d += every


# --------------------------------------------------------------------------- 143116 Londis Four Wantz
def s_143116(b):
    D = 1.0
    rg = Rng(143116)
    b.plane("Tarmac", b.o, 0.036, 0.02)
    # forecourt and rear service apron
    b.plane("TarmacLight", rect_pts(*lpt(0.0, 0.0, D, 0.15, -6.3), 10.6, 4.5, D), 0.046, 0.02)
    b.plane("TarmacLight", rect_pts(*lpt(0.0, 0.0, D, 0.15, 7.25), 10.0, 1.5, D), 0.044, 0.02)
    cx, cy = lpt(0.0, 0.0, D, 0.15, 1.2)
    convenience_store(b, cx, cy, 10.8, 10.5, D, h=3.5, wall="WallCream", roof="flat", roofmat="Felt",
                      fascia="LondisGreen", z=2.42, top=3.02, door_frac=0.5,
                      signs=[("LONDIS", "White", 0.24, 0.42, 3.2), ("FOUR WANTZ", "PcYellow", 0.79, 0.36, 4.2)],
                      posters=3, seed=143116, side_wins=True, rear_wins=True)
    # roof units
    for lx, ly, w, d in ((-2.5, 2.6, 1.3, 0.95), (2.7, 3.8, 1.1, 0.85)):
        px, py = lpt(0.0, 0.0, D, lx, ly)
        roof_unit(b, px, py, 3.5, w, d, 0.5, D)
    # two parking bays on the west side of the forecourt
    pcx, pcy = lpt(0.0, 0.0, D, -2.4, -6.35)
    car_park(b, pcx, pcy, 5.4, 4.2, D, rows=1, cols=2, deep=4.2, mat=None, cars=(1,), seed=143116)
    # bollards, trolley bay and a bin
    for lx in (-4.9, -2.4, 0.1, 2.6, 5.1):
        px, py = lpt(0.0, 0.0, D, lx, -4.38)
        b.obox("DarkFrame", px, py, 0.12, 0.12, D, 0.04, 0.96, "DarkFrame")
    tx, ty = lpt(0.0, 0.0, D, 3.4, -4.6)
    b.plane("Tarmac", rect_pts(tx, ty, 2.4, 0.9, D), 0.05, 0.02)
    for ox in (-1.1, 1.1):
        px, py = lpt(0.0, 0.0, D, 3.4 + ox, -4.6)
        b.obox("Frame", px, py, 0.07, 0.9, D, 0.05, 1.5, "Frame")
    bin_(b, *lpt(0.0, 0.0, D, 5.4, -4.7))
    rg


# --------------------------------------------------------------------------- 142835 Perfect Choice
def s_142835(b):
    D = 28.5
    rg = Rng(142835)
    b.plane("Tarmac", b.o, 0.036, 0.02)
    b.plane("TarmacLight", rect_pts(*lpt(0.0, 0.0, D, 0.0, -3.55), 22.2, 0.62, D), 0.045, 0.018)
    cx, cy = lpt(0.0, 0.0, D, 0.0, 0.3)
    convenience_store(b, cx, cy, 22.4, 7.0, D, h=3.4, wall="WallCream", roof="flat", roofmat="Felt",
                      fascia="PcGreen", z=2.4, top=3.0, door_frac=0.5,
                      signs=[("PERFECT CHOICE", "PcYellow", 0.5, 0.40, 11.5)], posters=3, seed=142835,
                      side_wins=True, rear_wins=True)
    for lx, ly, w, d in ((-8.0, 0.9, 1.5, 1.0), (-0.4, 1.5, 1.3, 0.9), (7.2, 0.9, 1.6, 1.0)):
        px, py = lpt(0.0, 0.0, D, lx, ly)
        roof_unit(b, px, py, 3.4, w, d, 0.5, D)
    for lx in (-10.6, 10.6):
        px, py = lpt(0.0, 0.0, D, lx, -3.2)
        b.obox("DarkFrame", px, py, 0.12, 0.12, D, 0.04, 0.96, "DarkFrame")
    rg


# --------------------------------------------------------------------------- 103098 Love Lane Park
def s_103098(b):
    D = 11.6
    rg = Rng(103098)
    b.plane("GrassLight", b.o, 0.035, 0.025)
    # three pitches: two senior and a training pitch
    pitch_pair(b, *lpt(0.0, 0.0, D, -86.0, 0.0), 100.0, 64.0, D, mat="Pitch", surround="GrassLight")
    pitch_pair(b, *lpt(0.0, 0.0, D, 17.0, 0.0), 100.0, 64.0, D, mat="Pitch", surround="GrassLight")
    pitch_pair(b, *lpt(0.0, 0.0, D, 112.0, -8.0), 46.0, 62.0, D, mat="Pitch3G", surround="GrassLight",
               line="PitchLine")
    # playground south of the west pitch
    playground_kit(b, *lpt(0.0, 0.0, D, -95.0, -49.0), 20.0, 12.0, D, towers=1, swings=1, springers=2, sandpit=True,
                   seed=103098)
    # main path along the south side of the pitches, branches north and east
    main_l = [(-132, -28), (-124, -38), (-92, -38), (-35, -38), (17, -38), (67, -38), (100, -40), (138, -34)]
    br1_l = [(-36, -38), (-36, -8), (-36, 34), (-60, 46)]
    br2_l = [(67, -38), (72, -43), (118, -44), (150, -36)]
    spur_l = [(-95, -38), (-95, -42.2)]
    paths_w = [[lpt(0.0, 0.0, D, x, y) for x, y in p] for p in (main_l, br1_l, br2_l, spur_l)]
    for p in paths_w:
        b.path(p, 2.4, "Path", 0.064, 0.025)
    # wildflower patches in the open corners
    patches = [(-72.0, 50.0, 24.0, 14.0, D + 10.0), (-16.0, 52.0, 22.0, 12.0, D - 8.0),
               (30.0, -54.0, 18.0, 8.0, D), (-112.0, 60.0, 16.0, 12.0, D + 6.0)]
    for (px, py, pw, pd, pdg) in patches:
        wx, wy = lpt(0.0, 0.0, D, px, py)
        wild_patch(b, rg, wx, wy, pw, pd, pdg, n=28)
    # tree belt round the edge, then scattered park trees
    ins = safe_inset(b.o, 4.5)
    poly_tree_ring(b, rg, ins, every=17.0, kinds=("round", "tall", "birch", "round"), h=(7.5, 11.5), r=(2.5, 3.6),
                   seed=103098)
    ex = [
        rect_pts(*lpt(0.0, 0.0, D, -86.0, 0.0), 106.0, 70.0, D),
        rect_pts(*lpt(0.0, 0.0, D, 17.0, 0.0), 106.0, 70.0, D),
        rect_pts(*lpt(0.0, 0.0, D, 112.0, -8.0), 52.0, 68.0, D),
        rect_pts(*lpt(0.0, 0.0, D, -95.0, -49.0), 22.5, 14.5, D),
    ]
    for p in paths_w:
        ex += path_boxes(p, 2.6)
    for (px, py, pw, pd, pdg) in patches:
        ex.append(rect_pts(*lpt(0.0, 0.0, D, px, py), pw + 1.0, pd + 1.0, pdg))
    b.scatter_safe(30, rg, kinds=("round", "tall", "birch", "round"), h=(7.5, 11.5), r=(2.5, 3.6), margin=3.2,
                   exclude=ex, seed=103099, attempt=70)
    b.scatter_safe(12, rg, kinds=("shrub",), h=(1.5, 2.6), r=(1.4, 2.2), margin=2.2, exclude=ex, seed=103097,
                   attempt=30)
    # benches, bins and lamps along the main path
    for (lx, ly, dg) in ((-118, -41.2, D + 180), (-70, -41.2, D + 180), (-20, -41.2, D + 180),
                         (45, -41.2, D + 180), (100, -44.8, D + 180), (-95, -40.2, D)):
        bench(b, *lpt(0.0, 0.0, D, lx, ly), dg)
    for (lx, ly) in ((-55, -40.8), (35, -40.8), (136, -31.5)):
        bin_(b, *lpt(0.0, 0.0, D, lx, ly))
    for (lx, ly) in ((-126, -34.5), (-48, -35.5), (40, -35.5), (104, -38.0)):
        lamp(b, *lpt(0.0, 0.0, D, lx, ly), 4.6)


# --------------------------------------------------------------------------- 103192 Great Stony Park
def s_103192(b):
    rg = Rng(103192)
    b.plane("GrassLight", b.o, 0.035, 0.025)
    paths = [
        [(-68, 0), (-40, -4), (-12, 5), (14, -2), (40, 4), (62, 0)],
        [(-4, 43), (-2, 20), (0, 2), (2, -20), (0, -40)],
        [(-40, -34), (-20, -18), (-8, -2)],
        [(30, 32), (18, 16), (8, 4)],
    ]
    for p in paths:
        b.path(p, 2.4, "Path", 0.064, 0.025)
    playground_kit(b, -28.0, -22.0, 16.0, 11.0, -8.0, towers=1, swings=1, springers=2, sandpit=True, seed=103192)
    patches = [(-42.0, 18.0, 16.0, 10.0, 20.0), (28.0, -22.0, 18.0, 10.0, -15.0),
               (34.0, 18.0, 12.0, 8.0, 10.0)]
    for (px, py, pw, pd, pdg) in patches:
        wild_patch(b, rg, px, py, pw, pd, pdg, n=30)
    # tree ring round the perimeter
    ins = safe_inset(b.o, 4.5)
    poly_tree_ring(b, rg, ins, every=10.5, kinds=("round", "tall", "birch", "round"), h=(7.5, 11.0),
                   r=(2.5, 3.5), seed=103192)
    # interior scatter
    ex = [rect_pts(-28.0, -22.0, 18.0, 13.0, -8.0)]
    for p in paths:
        ex += path_boxes(p, 2.6)
    for (px, py, pw, pd, pdg) in patches:
        ex.append(rect_pts(px, py, pw + 1.0, pd + 1.0, pdg))
    # keep the centre clear of the perimeter belt
    b.scatter_safe(22, rg, kinds=("round", "tall", "birch"), h=(7.5, 11.0), r=(2.5, 3.5), margin=7.5,
                   exclude=ex, seed=103193, attempt=80)
    b.scatter_safe(14, rg, kinds=("shrub",), h=(1.5, 2.6), r=(1.4, 2.2), margin=2.4, exclude=ex, seed=103194,
                   attempt=30)
    for (x, y, dg) in ((-52, 2.4, 0), (-24, -5.8, 180), (12, 7.2, 180), (36, 6.2, 180),
                       (-1.5, 24.5, 90), (-1.5, -30.0, 90)):
        bench(b, x, y, dg)
    for (x, y) in ((-30.0, -6.6), (18.0, 2.6), (41.0, -1.5)):
        bin_(b, x, y)
    for (x, y) in ((-60.0, -2.0), (0.0, 18.0), (20.0, -10.0), (0.0, -36.0)):
        lamp(b, x, y, 4.6)


# --------------------------------------------------------------------------- 100786 Ongar Wood
def s_100786(b):
    rides = [
        [(-72.0, 50.0), (-46.0, 42.0), (-20.0, 31.0), (4.0, 13.0), (18.0, -6.0), (30.0, -22.0)],
        [(-46.0, 42.0), (-58.0, 20.0), (-62.0, -4.0), (-52.0, -26.0)],
        [(4.0, 13.0), (-8.0, 0.0), (-20.0, -14.0), (-28.0, -26.0)],
        [(18.0, -6.0), (36.0, -8.0), (48.0, -18.0)],
    ]
    glades = [
        (-32.0, 42.0, 11.0, 7.0, 25.0, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
        (-52.0, -6.0, 10.0, 7.0, -10.0, ("FlowerYellow", "FlowerWhite", "FlowerPurple")),
        (18.0, -12.0, 12.0, 7.0, 10.0, ("FlowerBlue", "FlowerPurple", "FlowerPink")),
    ]
    woodland(b, seed=100786, n=108, rides=rides, glades=glades, benches=4, lamps=2, margin=2.2, ride_w=2.2)


# --------------------------------------------------------------------------- 102964 Allotments
def s_102964(b):
    b.plane("GrassLight", b.o, 0.032, 0.02)
    allotments(b, deg=0.0, cell=(12.4, 6.0), path_w=2.2, seed=102964, hedge_border=True, sheds=0.24,
               greens=0.07, butts=0.14, compost=0.10, trees=10, strip=4.2)


# --------------------------------------------------------------------------- 103107 Playground
def s_103107(b):
    rg = Rng(103107)
    b.plane("GrassLight", b.o, 0.035, 0.025)
    playground_kit(b, 0.0, 0.0, 22.0, 16.0, 2.0, towers=2, swings=1, roundabout_=True, seesaw_=True,
                   springers=3, sandpit=True, seed=103107)
    fence(b, rect_pts(0.0, 0.0, 24.2, 18.2, 2.0) + [rect_pts(0.0, 0.0, 24.2, 18.2, 2.0)[0]], h=1.1,
          mat="DarkFrame", post_every=2.4, rails=(0.35, 0.9), z0=0.04)
    paths = [
        [(0.0, -15.9), (0.4, -10.2)],
        [(0.6, 10.2), (0.8, 15.9)],
        [(-13.3, 0.4), (-11.4, 0.2)],
        [(11.4, 0.4), (12.9, 0.5)],
    ]
    for p in paths:
        b.path(p, 2.0, "Path", 0.064, 0.025)
    for (x, y, h, r, kind) in ((-10.8, 14.2, 7.5, 2.1, "round"), (10.8, 14.4, 7.0, 2.0, "birch"),
                               (-10.5, -14.4, 7.8, 2.1, "round"), (10.9, -14.2, 7.4, 2.1, "tall")):
        b.tree(x, y, h, r, kind, tree_colour(rg, kind), int(abs(x * 5 + y * 3)))
    ex = [rect_pts(0.0, 0.0, 25.0, 19.0, 2.0)]
    for p in paths:
        ex += path_boxes(p, 2.2)
    b.scatter_safe(8, rg, kinds=("round", "tall", "birch"), h=(6.5, 9.5), r=(2.0, 2.7), margin=2.2,
                   exclude=ex, seed=103107, attempt=70)
    b.scatter_safe(4, rg, kinds=("shrub",), h=(1.3, 2.0), r=(1.2, 1.8), margin=1.8, exclude=ex, seed=103108,
                   attempt=30)
    for (x, y, dg) in ((-7.5, -11.2, 180), (7.5, -11.2, 180), (-8.3, 11.2, 0), (8.3, 11.2, 0)):
        bench(b, x, y, dg)
    for (x, y) in ((-12.4, -4.5), (12.4, -4.5)):
        bin_(b, x, y)
    for (x, y) in ((-11.9, 6.0), (11.9, 6.2), (-11.8, -6.8), (11.8, -6.6)):
        lamp(b, x, y, 4.4)


# --------------------------------------------------------------------------- 100707 Meadow
def s_100707(b):
    rg = Rng(100707)
    spine = [(30, -240), (31, -200), (41, -120), (30, -88), (18, -70), (4, -60), (0, -48), (0, -34),
             (-2, -24), (0, -12), (12, 0), (-10, 40), (-13, 100), (-34, 150), (-49, 200), (-61, 232)]
    b.path(spine, 2.2, "Path", 0.064, 0.025)
    mown = [
        (26, -206, 34, 48, 6, "GrassLight"),
        (30, -142, 36, 50, 4, "GrassLight"),
        (20, -86, 30, 34, 8, "GrassLight"),
        (8, 2, 34, 38, 12, "GrassLight"),
        (-14, 28, 32, 44, 10, "GrassLight"),
        (-22, 92, 26, 46, 4, "GrassLight"),
        (-42, 152, 32, 46, 8, "GrassLight"),
        (-60, 202, 28, 42, 10, "GrassLight"),
    ]
    patches = [
        (20, -222, 12, 8, -6, ("FlowerYellow", "FlowerRed", "FlowerWhite")),
        (16, -175, 12, 8, 8, ("FlowerPurple", "FlowerPink", "FlowerWhite")),
        (34, -108, 11, 8, 4, ("FlowerYellow", "FlowerBlue", "FlowerWhite")),
        (-10, -20, 11, 8, 10, ("FlowerRed", "FlowerPink", "FlowerWhite")),
        (-25, 70, 12, 8, -10, ("FlowerYellow", "FlowerRed", "FlowerPurple")),
        (-37, 130, 11, 8, 8, ("FlowerPurple", "FlowerWhite", "FlowerBlue")),
    ]
    meadow(b, seed=100707, base="Meadow", n_trees=20, kinds=("round", "tall", "birch"), h=(7.0, 11.0),
           r=(2.4, 3.5), paths=[], mown=mown, patches=patches, tree_margin=4.0, edge_trees=20, shrubs=10)
    # a few extra trees along the spine, clear of the path
    for (x, y, h, r, kind) in ((36, -222, 8.5, 2.8, "tall"), (22, -160, 8.0, 2.6, "round"),
                               (46, -138, 8.5, 2.8, "birch"), (34, -60, 9.0, 2.9, "tall"),
                               (-8, -28, 8.0, 2.7, "round"), (-22, 62, 9.0, 2.9, "tall"),
                               (-42, 128, 8.5, 2.8, "birch"), (-62, 188, 9.0, 2.9, "round"),
                               (-72, 234, 8.0, 2.7, "tall")):
        if inpoly(x, y, safe_inset(b.o, 3.0)):
            b.tree(x, y, h, r, kind, tree_colour(rg, kind), int(abs(x * 5 + y * 3)))


FUN = {
    143116: s_143116, 142835: s_142835, 103098: s_103098, 103192: s_103192,
    100786: s_100786, 102964: s_102964, 103107: s_103107, 100707: s_100707,
}

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)), FUN, TAG, PREFIX)
