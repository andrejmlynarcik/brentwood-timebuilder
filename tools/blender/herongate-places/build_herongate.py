"""Herongate outlying places: two shops, the Methodist church, two sports grounds,
Herongate Wood and The Green.

Run: blender --background --factory-startup --python build_herongate.py [-- id id ...]
Raw GLBs go to OPL_RAW (default ./raw) as hrp_<id>.glb, with prefix HRP_.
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

TAG, PREFIX = "hrp", "HRP_"


def tree_if(b, rg, x, y, h, r, kind="round", margin=1.2):
    if inpoly(x, y, safe_inset(b.o, margin)):
        b.tree(x, y, h, r, kind, tree_colour(rg, kind), int(abs(x * 5 + y * 3)))


# --------------------------------------------------------------------------- 38837 Herongate Cycles
def s_38837(b):
    D = -52.1
    rg = Rng(38837)
    cx, cy = lpt(0.0, 0.0, D, 0.0, 0.1)
    convenience_store(b, cx, cy, 21.4, 7.2, D, h=3.45, wall="PaleRender", roof="gable", rise=1.9, roofmat="RoofRed",
                      fascia="CycleBlue", z=2.45, top=3.05, door_frac=0.56,
                      signs=[("HERONGATE CYCLES", "White", 0.48, 0.40, 14.0)], posters=2, seed=38837,
                      side_wins=True, chimney=False)
    fx, fy = lpt(0.0, 0.0, D, 0.0, -3.86)
    b.plane("Tarmac", rect_pts(fx, fy, 21.8, 0.66, D), 0.052, 0.022)
    # three cycle hoops outside the shop
    for hx in (6.0, 7.2, 8.4):
        for ox in (-0.33, 0.33):
            px, py = lpt(0.0, 0.0, D, hx + ox, -3.86)
            b.obox("DarkFrame", px, py, 0.07, 0.07, D, 0.05, 0.94, "DarkFrame")
        px, py = lpt(0.0, 0.0, D, hx, -3.86)
        b.obox("DarkFrame", px, py, 0.78, 0.07, D, 0.88, 0.95, "DarkFrame")
    for bx in (-9.9, 9.9):
        b.obox("DarkFrame", *lpt(0.0, 0.0, D, bx, -3.92), 0.12, 0.12, D, 0.05, 0.96, "DarkFrame")
    bin_(b, *lpt(0.0, 0.0, D, -7.0, -3.86))
    rg  # deterministic rng kept for future edits


# --------------------------------------------------------------------------- 38775 Herongate Store
def s_38775(b):
    D = 27.1
    rg = Rng(38775)
    cx, cy = lpt(0.0, 0.0, D, 0.0, 0.05)
    convenience_store(b, cx, cy, 12.4, 7.8, D, h=3.55, wall="InnCream", roof="gable", rise=1.9, roofmat="RoofRed",
                      fascia="BottleGreen", z=2.5, top=3.1, door_frac=0.58,
                      signs=[("HERONGATE STORE", "White", 0.5, 0.38, 9.0)], posters=2, seed=38775,
                      side_wins=True, chimney=True)
    fx, fy = lpt(0.0, 0.0, D, 0.0, -4.38)
    b.plane("Tarmac", rect_pts(fx, fy, 13.4, 1.05, D), 0.052, 0.022)
    flowerbed(b, *lpt(0.0, 0.0, D, -4.1, -4.52), 2.6, 0.52, D, cols=("FlowerRed", "FlowerPink", "FlowerWhite"),
              z=0.09, rng=rg, edge="Soil", n=12)
    bench(b, *lpt(0.0, 0.0, D, 5.2, -4.42), D)
    bin_(b, *lpt(0.0, 0.0, D, -5.4, -4.42))
    for (lx, ly, h, r, kind) in ((-5.5, 3.9, 7.2, 2.3, "round"), (5.6, 3.8, 7.0, 2.2, "birch")):
        tree_if(b, rg, *lpt(0.0, 0.0, D, lx, ly), h, r, kind, 0.9)


# --------------------------------------------------------------------------- 38680 St Andrew's Methodist Church
def s_38680(b):
    D = -41.5
    rg = Rng(38680)
    # lower worship hall (south-west band) with the main frontage and sign
    lx, ly = lpt(0.0, 0.0, D, -2.45, -2.8)
    fs = school_block(b, lx, ly, 15.0, 4.6, D, h=3.65, wall="WallCream", roof="gable", rise=1.9, roofmat="Slate",
                      bays=4, win_kind="tall", trim="Stone", entrance=None)
    F = fs["S"]
    F.rect("PubBlue", 1.3, 13.7, 2.9, 3.24, 0, 0.14)
    sign_fit(F, 7.5, 3.07, 0.29, "ST ANDREW'S METHODIST CHURCH", "White", 0.14, w=11.4)
    # double door and shallow canopy in the middle of the front
    F.rect("Frame", 6.68, 8.32, 0.2, 2.48, 0, 0.11)
    F.rect("PubBlue", 6.8, 7.46, 0.2, 2.38, 0, 0.15)
    F.rect("PubBlue", 7.54, 8.2, 0.2, 2.38, 0, 0.15)
    F.rect("Glass", 6.95, 7.32, 1.2, 2.18, 0, 0.17)
    F.rect("Glass", 7.68, 8.05, 1.2, 2.18, 0, 0.17)
    F.rect("Stone", 6.05, 8.95, 2.48, 2.64, 0, 0.42)
    # upper church hall, set back and staggered behind
    ux, uy = lpt(0.0, 0.0, D, 2.85, 2.05)
    school_block(b, ux, uy, 14.5, 5.0, D, h=3.35, wall="WallCream", roof="gable", rise=1.9, roofmat="Slate",
                 bays=4, win_kind="tall", trim="Stone", entrance=None)
    for (vx, vy, z0) in ((-7.0, -2.8, 5.45), (7.4, 2.05, 5.15)):
        px, py = lpt(0.0, 0.0, D, vx, vy)
        b.obox("ZincLight", px, py, 0.9, 0.66, D, z0, z0 + 0.45, "ZincLight")
    # forecourt strip along the road frontage
    fx, fy = lpt(0.0, 0.0, D, -2.45, -5.37)
    b.plane("Tarmac", rect_pts(fx, fy, 14.8, 0.46, D), 0.05, 0.022)
    for bx in (-4.8, 0.0):
        b.obox("DarkFrame", *lpt(0.0, 0.0, D, bx, -5.37), 0.11, 0.11, D, 0.05, 0.95, "DarkFrame")
    rg


# --------------------------------------------------------------------------- 41510 Herongate Athletic FC
def s_41510(b):
    rg = Rng(41510)
    b.plane("Grass", b.o, 0.035, 0.025)
    pitch_pair(b, -1.5, -50.0, 46.0, 80.0, 0.0, mat="Pitch", surround="GrassLight")
    pitch_pair(b, -10.0, 104.0, 24.0, 50.0, 0.0, mat="Pitch3G", surround="GrassLight", line="PitchLine")
    # clubhouse
    convenience_store(b, -6.0, 30.0, 12.5, 7.0, 0.0, h=3.2, wall="PaleRender", roof="flat", roofmat="Felt",
                      fascia="PubBlue", z=2.2, top=2.8, door_frac=0.5,
                      signs=[("HERONGATE ATHLETIC FC", "White", 0.5, 0.30, 10.2)], posters=1, seed=41510,
                      side_wins=True, cornice="Stone")
    b.obox("ZincLight", -4.4, 31.2, 1.7, 1.2, 0.0, 3.2, 3.75, "ZincLight")
    # car park and connecting tarmac
    car_park(b, -6.0, 16.0, 18.0, 4.8, 0.0, rows=1, cols=6, deep=4.8, cars=(0, 2, 5), seed=41510)
    drv = [[(-6.0, 18.5), (-6.0, 26.3)], [(-6.0, 13.6), (-6.0, 7.0), (-8.0, 0.0), (-10.0, -7.4)]]
    for p in drv:
        b.path(p, 3.0, "Tarmac", 0.056, 0.022)
    paths = [
        [(-2.0, 18.5), (0.0, 40.0), (2.0, 60.0), (-2.0, 76.5)],
        [(16.0, 16.0), (12.0, 8.0), (24.0, -4.0)],
    ]
    for p in paths:
        b.path(p, 2.2, "Path", 0.06, 0.025)
    # seating round the main pitch and by the clubhouse
    for (x, y, dg) in ((26.2, -30.0, -90.0), (25.4, -70.0, -90.0), (-1.0, 3.2, 0.0)):
        bench(b, x, y, dg)
    for (x, y) in ((-3.4, 26.0), (26.0, -22.0)):
        bin_(b, x, y)
    for (x, y) in ((-3.5, 22.0), (-3.5, 4.5), (14.5, 9.0)):
        lamp(b, x, y, 4.2)
    # trees away from the pitches, buildings and drives
    ex = [rect_pts(-1.5, -50.0, 52.0, 86.0, 0.0), rect_pts(-10.0, 104.0, 30.0, 56.0, 0.0),
          rect_pts(-6.0, 30.0, 13.5, 8.0, 0.0), rect_pts(-6.0, 16.0, 19.0, 6.0, 0.0)]
    for p in drv + paths:
        ex += path_boxes(p, 2.0)
    b.tree_line(safe_inset(b.o, 4.0) + [safe_inset(b.o, 4.0)[0]], every=16.0, kind=("round", "tall", "birch"),
                seed=41510, jitter=1.3) if False else None
    b.scatter_safe(34, rg, kinds=("round", "tall", "round", "birch"), h=(7.5, 11.5), r=(2.6, 3.8), margin=4.0,
                   exclude=ex, seed=41510, attempt=80)


# --------------------------------------------------------------------------- 40382 Herongate Athletic FC (playing fields)
def s_40382(b):
    rg = Rng(40382)
    b.plane("Grass", b.o, 0.035, 0.025)
    pitch_pair(b, -20.0, -25.0, 76.0, 46.0, 0.0, mat="Pitch", surround="GrassLight")
    paths = [
        [(-20.0, 2.6), (-20.0, 20.0), (-12.0, 38.0), (-6.0, 56.0)],
        [(-62.5, -25.0), (-76.0, -25.0), (-86.0, -32.0)],
        [(22.5, -25.0), (40.0, -25.0), (55.0, -34.0)],
        [(-20.0, -52.5), (-20.0, -62.0), (-32.0, -66.0)],
    ]
    for p in paths:
        b.path(p, 2.4, "Path", 0.062, 0.025)
    patches = [
        (35.0, 20.0, 34.0, 42.0, -15.0, ("FlowerYellow", "FlowerWhite", "FlowerPurple", "FlowerPink"), 46),
        (-66.0, 5.0, 25.0, 48.0, 5.0, ("FlowerYellow", "FlowerRed", "FlowerWhite"), 38),
        (20.0, -70.0, 30.0, 26.0, 0.0, ("FlowerPurple", "FlowerBlue", "FlowerPink", "FlowerWhite"), 26),
    ]
    ex = [rect_pts(-20.0, -25.0, 86.0, 56.0, 0.0)]
    for (px, py, pw, pd, pdeg, cols, n) in patches:
        wild_patch(b, rg, px, py, pw, pd, pdeg, n=n, cols=cols)
        ex.append(rect_pts(px, py, pw + 1.0, pd + 1.0, pdeg))
    for p in paths:
        ex += path_boxes(p, 1.8)
    ins = safe_inset(b.o, 4.2)
    tree_line(b, ins + [ins[0]], every=14.0, kind=("round", "tall", "birch"), seed=40382, jitter=1.3)
    b.scatter_safe(10, rg, kinds=("round", "tall", "birch"), h=(8.0, 12.0), r=(2.8, 3.8), margin=5.0,
                   exclude=ex, seed=40382, attempt=60)
    for (x, y, dg) in ((-40.0, 4.5, 0.0), (-10.0, 4.5, 0.0), (-30.0, -55.0, 180.0), (-8.0, -55.0, 180.0),
                       (25.0, -34.0, -90.0), (25.0, -16.0, -90.0), (-65.5, -34.0, 90.0)):
        bench(b, x, y, dg)
    for (x, y) in ((-20.0, 3.6), (24.2, -25.0)):
        bin_(b, x, y)
    for (x, y) in ((-20.0, 10.0), (-20.0, -60.0), (38.0, -25.0)):
        lamp(b, x, y, 4.2)


# --------------------------------------------------------------------------- 122638 Herongate Wood
def s_122638(b):
    rides = [
        [(-86.0, 45.0), (-60.0, 32.0), (-35.0, 18.0), (0.0, 6.0), (35.0, -4.0), (68.0, -22.0), (86.0, -45.0)],
        [(0.0, 6.0), (5.0, 28.0), (12.0, 48.0), (14.0, 60.0)],
        [(35.0, -4.0), (22.0, -30.0), (10.0, -50.0)],
        [(-60.0, 32.0), (-55.0, 10.0), (-48.0, -12.0), (-35.0, -38.0), (-20.0, -50.0)],
        [(68.0, -22.0), (35.0, -35.0), (0.0, -38.0), (-30.0, -35.0)],
    ]
    glades = [
        (-20.0, 40.0, 14.0, 9.0, 20.0, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
        (28.0, -18.0, 12.0, 8.0, 0.0, ("FlowerYellow", "FlowerWhite", "FlowerPurple")),
        (-45.0, -20.0, 11.0, 8.0, -15.0, ("FlowerPink", "FlowerBlue", "FlowerWhite")),
        (55.0, -45.0, 10.0, 7.0, -30.0, ("FlowerBlue", "FlowerPurple", "FlowerPink")),
    ]
    woodland(b, seed=122638, n=114, rides=rides, glades=glades, benches=4, lamps=2, margin=2.2, ride_w=2.2)


# --------------------------------------------------------------------------- 40384 The Green
def s_40384(b):
    rg = Rng(40384)
    b.plane("Grass", b.o, 0.035, 0.025)
    spine = [(-68.0, 108.0), (-35.0, 72.0), (-5.0, 35.0), (10.0, -5.0), (20.0, -48.0), (36.0, -95.0), (44.0, -128.0)]
    b.path(spine, 2.4, "Path", 0.062, 0.025)
    patches = [
        (-45.0, 85.0, 14.0, 12.0, 30.0, ("FlowerYellow", "FlowerWhite", "FlowerPurple"), 24),
        (0.0, -25.0, 12.0, 9.0, -20.0, ("FlowerYellow", "FlowerRed", "FlowerWhite"), 26),
        (26.0, -72.0, 10.0, 14.0, 15.0, ("FlowerPurple", "FlowerBlue", "FlowerWhite"), 26),
    ]
    ex = path_boxes(spine, 2.3)
    for (px, py, pw, pd, pdeg, cols, n) in patches:
        wild_patch(b, rg, px, py, pw, pd, pdeg, n=n, cols=cols)
        ex.append(rect_pts(px, py, pw + 1.0, pd + 1.0, pdeg))
    b.scatter_safe(18, rg, kinds=("round", "tall", "round", "birch"), h=(7.5, 11.5), r=(2.6, 3.6), margin=3.2,
                   exclude=ex, seed=40384, attempt=70)
    # benches beside the path, facing it
    pts = scatter_furniture(b, rg, b.o, 6, margin=2.8, seed=40384, exclude=ex, clear=16.0)
    for (x, y) in pts:
        best = None
        for a, c in zip(spine, spine[1:]):
            vx, vy = c[0] - a[0], c[1] - a[1]
            l2 = vx * vx + vy * vy
            t = max(0.0, min(1.0, ((x - a[0]) * vx + (y - a[1]) * vy) / l2))
            qx, qy = a[0] + vx * t, a[1] + vy * t
            d2 = (x - qx) ** 2 + (y - qy) ** 2
            if best is None or d2 < best[0]:
                best = (d2, x - qx, y - qy)
        _, dx, dy = best
        deg = math.degrees(math.atan2(-dx, dy)) if dx * dx + dy * dy > 0.04 else 0.0
        bench(b, x, y, deg)
    for (x, y) in scatter_furniture(b, rg, b.o, 3, margin=2.4, seed=40385, exclude=ex, clear=30.0):
        bin_(b, x, y)
    for (x, y) in scatter_furniture(b, rg, b.o, 4, margin=2.4, seed=40386, exclude=ex, clear=24.0):
        lamp(b, x, y, 4.2)


FUN = {
    38837: s_38837, 38775: s_38775, 38680: s_38680, 41510: s_41510, 40382: s_40382,
    122638: s_122638, 40384: s_40384,
}

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)), FUN, TAG, PREFIX)
