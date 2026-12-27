"""Ingrave outlying places: A&S Supermarket, St Stephen's church, the school,
Three Arch Bridge hall, Birches Wood and Ingrave Common.

Run: blender --background --factory-startup --python build_ingrave.py [-- id id ...]
Raw GLBs go to OPL_RAW (default ./raw) as inp_<id>.glb, with prefix INP_.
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

TAG, PREFIX = "inp", "INP_"


def tree_if(b, rg, x, y, h, r, kind="round", margin=1.4):
    if inpoly(x, y, safe_inset(b.o, margin)):
        b.tree(x, y, h, r, kind, tree_colour(rg, kind), int(abs(x * 5 + y * 3)))


# --------------------------------------------------------------------------- 33111 A&S Supermarket
def s_33111(b):
    D = 222.0
    rg = Rng(33111)
    cx, cy = lpt(0.0, 0.0, D, 0.0, 0.15)
    convenience_store(b, cx, cy, 20.2, 7.0, D, h=3.4, wall="WallCream", roof="gable", rise=2.0, roofmat="RoofRed",
                      fascia="BoarsRed", z=2.42, top=3.02, door_frac=0.62,
                      signs=[("A&S SUPERMARKET", "White", 0.48, 0.38, 13.6)], posters=3, seed=33111,
                      side_wins=True, chimney=False, end_band="BoarsRed")
    # tarmac forecourt strip and bollards along the shopfront
    fx, fy = lpt(0.0, 0.0, D, 0.0, -3.72)
    b.plane("Tarmac", rect_pts(fx, fy, 20.6, 0.58, D), 0.052, 0.022)
    for lx in (-9.4, -5.2, 0.2, 5.0, 9.4):
        bx, by = lpt(0.0, 0.0, D, lx, -3.82)
        b.obox("DarkFrame", bx, by, 0.11, 0.11, D, 0.05, 0.96, "DarkFrame")
    bin_(b, *lpt(0.0, 0.0, D, -6.6, -3.6))
    # one small tree tucked in at the rear corner
    tree_if(b, rg, *lpt(0.0, 0.0, D, -9.6, 3.6), 7.5, 2.5, "round", 1.0)


# --------------------------------------------------------------------------- 32998 St Stephen's Church
def s_32998(b):
    rg = Rng(32998)
    fs = church(b, 0.3, 0.0, 0.0, w=8.4, d=19.0, h=6.4, rise=4.2, wall="PaleRender", roofmat="RoofRed",
                tower={"size": 3.6, "h": 8.2, "side": -1, "spire": 2.8, "clock": True},
                chancel=True, windows=4, porch=True, seed=32998, clock=True, path=False, cross=True)
    # path from the tower door to the lychgate / road at the south tip
    b.path([(-1.55, -12.9), (-1.55, -16.35)], 1.9, "Path", 0.065, 0.03)
    # graveyard round the church, avoiding the building and path
    ex = [rect_pts(0.3, 0.0, 8.9, 19.6, 0.0), rect_pts(0.3, 12.3, 5.7, 6.3, 0.0),
          rect_pts(-1.55, -11.1, 4.1, 4.1, 0.0), rect_pts(-1.55, -14.6, 2.5, 4.5, 0.0)]
    graveyard(b, rg, -7.0, 6.6, -16.5, 15.6, n=26, exclude=ex, seed=32998)
    bench(b, 3.6, -15.2, 10.0)
    bin_(b, -3.0, -14.6)
    for (x, y, h, r, kind) in ((5.7, -8.2, 8.5, 2.8, "round"), (-4.9, 13.2, 9.5, 3.1, "tall"),
                               (5.4, 11.6, 8.0, 2.6, "birch"), (-4.6, -11.8, 7.0, 2.4, "round")):
        tree_if(b, rg, x, y, h, r, kind, 1.0)


# --------------------------------------------------------------------------- 36864 Ingrave Johnstone School
def s_36864(b):
    D = 22.2
    rg = Rng(36864)
    bcx, bcy = lpt(0.0, 0.0, D, -0.1, 1.25)
    fs = school_block(b, bcx, bcy, 55.6, 15.6, D, h=3.75, wall="BrownBrick", roof="gable", rise=2.4,
                      roofmat="Slate", bays=14, win_kind="tall", trim="Stone",
                      entrance=("S", 0.5, "", "Navy"))
    F = fs["S"]
    F.rect("Navy", 2.6, 53.0, 2.86, 3.2, 0, 0.14)
    sign_fit(F, 27.8, 3.03, 0.29, "INGRAVE JOHNSTONE C of E SCHOOL", "White", 0.14, w=33.5)
    # hard playground in the south-west wing
    wing = [lpt(0.0, 0.0, D, lx, ly) for lx, ly in ((-27.8, -13.55), (-7.9, -13.55), (-7.9, -6.75), (-27.8, -6.75))]
    b.plane("Tarmac", wing, 0.048, 0.026)
    # netball court
    ccx, ccy = -17.8, -10.2
    court = [lpt(0.0, 0.0, D, ccx + ox, ccy + oy) for ox, oy in ((-5.6, -2.6), (5.6, -2.6), (5.6, 2.6), (-5.6, 2.6))]
    for i in range(4):
        a, c_ = court[i], court[(i + 1) % 4]
        b.line(a[0], a[1], c_[0], c_[1], 0.11, 0.09, "Line")
    a, c_ = lpt(0.0, 0.0, D, ccx, ccy - 2.6), lpt(0.0, 0.0, D, ccx, ccy + 2.6)
    b.line(a[0], a[1], c_[0], c_[1], 0.10, 0.09, "Line")
    for sgn in (-1, 1):
        gx, gy = lpt(0.0, 0.0, D, ccx + sgn * 4.6, ccy)
        b.obox("Line", gx, gy, 0.08, 1.7, D, 0.09, 2.05, "Line")
    bench(b, *lpt(0.0, 0.0, D, -24.6, -13.0), D)
    bin_(b, *lpt(0.0, 0.0, D, -13.4, -13.1))
    # staff bays on the east extension
    pcx, pcy = lpt(0.0, 0.0, D, 31.9, 4.2)
    car_park(b, pcx, pcy, 9.0, 5.0, D + 90.0, rows=1, cols=3, cars=(0, 2), seed=36864)
    for (lx, ly, h, r, kind) in ((-26.0, 8.2, 9.5, 3.0, "round"), (28.6, 8.6, 8.5, 2.7, "tall"),
                                 (-26.5, -12.8, 8.0, 2.6, "birch"), (-10.2, 8.6, 7.5, 2.5, "round")):
        tree_if(b, rg, *lpt(0.0, 0.0, D, lx, ly), h, r, kind, 1.2)


# --------------------------------------------------------------------------- 31808 Three Arch Bridge Hall
def s_31808(b):
    D = 197.3
    rg = Rng(31808)
    cx, cy = lpt(0.0, 0.0, D, 0.0, 0.1)
    fs = school_block(b, cx, cy, 19.0, 6.2, D, h=3.3, wall="PaleRender", roof="gable", rise=1.8,
                      roofmat="ZincLight", bays=5, win_kind="tall", trim="Stone",
                      entrance=("S", 0.5, "", "PubGreen"))
    F = fs["S"]
    F.rect("PubGreen", 2.4, 16.6, 2.78, 3.08, 0, 0.14)
    sign_fit(F, 9.5, 2.93, 0.25, "THREE ARCH BRIDGE HALL", "White", 0.14, w=11.2)
    # front apron and planters either side of the doors
    ax, ay = lpt(0.0, 0.0, D, 0.0, -3.32)
    b.plane("Tarmac", rect_pts(ax, ay, 19.4, 0.9, D), 0.05, 0.022)
    for lx in (-4.6, 4.6):
        px, py = lpt(0.0, 0.0, D, lx, -3.46)
        flowerbed(b, px, py, 2.4, 0.52, D, cols=("FlowerRed", "FlowerWhite", "FlowerPink"), z=0.085, rng=rg,
                  edge="Soil", n=10)
    bench(b, *lpt(0.0, 0.0, D, 7.9, -3.3), D)
    bin_(b, *lpt(0.0, 0.0, D, 6.6, -3.3))


# --------------------------------------------------------------------------- 34793 Birches Wood
def s_34793(b):
    rides = [
        [(-68.0, -10.0), (-50.0, -15.0), (-20.0, -12.0), (15.0, -5.0), (50.0, -18.0), (85.0, -22.0), (108.0, -14.0)],
        [(-15.0, -12.0), (-8.0, 5.0), (-2.0, 25.0), (0.0, 39.0)],
        [(15.0, -5.0), (26.0, -16.0), (36.0, -30.0)],
        [(-50.0, -15.0), (-45.0, 2.0), (-40.0, 25.0), (-35.0, 42.0)],
    ]
    glades = [
        (-2.0, 29.0, 13.0, 8.0, 20.0, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
        (28.0, -19.0, 11.0, 7.0, 10.0, ("FlowerYellow", "FlowerWhite", "FlowerPurple")),
        (78.0, -19.0, 10.0, 6.5, 0.0, ("FlowerBlue", "FlowerPurple", "FlowerPink")),
    ]
    woodland(b, seed=34793, n=118, rides=rides, glades=glades, benches=4, lamps=2, margin=2.2, ride_w=2.2)


# --------------------------------------------------------------------------- 38687 Ingrave Common
def s_38687(b):
    paths = [
        [(-48.0, 32.0), (-20.0, 20.0), (5.0, 12.0), (28.0, -4.0), (48.0, -30.0)],
        [(5.0, 12.0), (-5.0, -10.0), (-15.0, -28.0), (-24.0, -42.0)],
        [(-20.0, 20.0), (-40.0, 34.0), (-50.0, 22.0)],
    ]
    mown = [
        (0.0, 18.0, 38.0, 17.0, 20.0, "GrassLight"),
        (-14.0, -18.0, 27.0, 19.0, -15.0, "GrassLight"),
        (22.0, -25.0, 21.0, 13.0, -42.0, "GrassLight"),
    ]
    patches = [
        (-20.0, 4.0, 11.0, 8.0, 20.0, ("FlowerYellow", "FlowerPurple", "FlowerWhite")),
        (15.0, 29.0, 10.0, 6.5, 10.0, ("FlowerYellow", "FlowerRed", "FlowerWhite")),
        (7.0, -28.0, 11.0, 7.0, -25.0, ("FlowerPurple", "FlowerBlue", "FlowerPink")),
        (-38.0, 28.0, 8.5, 6.0, 30.0, ("FlowerYellow", "FlowerWhite", "FlowerPink")),
    ]
    meadow(b, seed=38687, base="Meadow", n_trees=8, paths=paths, mown=mown, patches=patches,
           edge_trees=16, shrubs=10, tree_margin=3.2)


FUN = {
    33111: s_33111, 32998: s_32998, 36864: s_36864,
    31808: s_31808, 34793: s_34793, 38687: s_38687,
}

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)), FUN, TAG, PREFIX)
