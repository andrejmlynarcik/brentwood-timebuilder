"""Ingatestone outlying places: two schools, a hall, a cafe, Fair Field, bowls, BMX and allotments.

Run: blender --background --factory-startup --python build_ingatestone.py [-- id id ...]
Raw GLBs go to OPL_RAW (default ./raw) as igp_<id>.glb, with prefix IGP_.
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

TAG, PREFIX = "igp", "IGP_"


def roof_unit(b, x, y, z, w=1.2, d=0.9, h=0.6, deg=0.0, mat="ZincLight"):
    b.obox(mat, x, y, w, d, deg, z, z + h, mat)
    b.obox("Frame", x, y, w + 0.1, d + 0.1, deg, z + h, z + h + 0.07, "Frame")


# --------------------------------------------------------------------------- 122975 Junior School
def s_122975(b):
    # two-storey main teaching block with flat roof; tarmac playground to the south
    main = school_block(b, -5.0, 7.6, 26.0, 11.0, 0.0, h=3.8, h2=6.9, wall="BrownBrick", wall2="CreamBrick",
                        roof="flat", roofmat="Felt", bays=8, win_kind="tall", trim="Stone",
                        entrance=("S", 0.5, "", "Navy"))
    F = main["S"]
    F.rect("Navy", 5.0, 21.0, 3.02, 3.42, 0, 0.14)
    sign_fit(F, 13.0, 3.22, 0.34, "INGATESTONE JUNIOR SCHOOL", "White", 0.14, w=14.5)
    # single-storey hall / dining block to the east
    hall = school_block(b, 12.6, 3.4, 8.0, 9.6, 0.0, h=3.7, wall="CreamBrick", roof="flat", roofmat="Felt",
                        bays=3, win_kind="tall", trim="Stone")
    hs = hall["S"]
    hs.rect("Navy", 1.2, 6.8, 3.02, 3.36, 0, 0.12)
    sign_fit(hs, 4.0, 3.19, 0.26, "HALL", "White", 0.12, w=3.6)
    # rooftop plant and skylights
    for (x, y, w, d) in ((-14.0, 9.0, 1.6, 1.1), (-3.0, 11.0, 1.2, 0.9), (3.0, 5.0, 1.4, 1.0), (8.6, 2.2, 1.3, 1.0), (-9.0, 6.0, 1.0, 0.8)):
        roof_unit(b, x, y, 6.9, w, d, 0.55)
    for (x, y) in ((-17.0, 8.0), (-8.0, 10.5), (0.5, 8.5)):
        b.plane("Skylight", rect_pts(x, y, 2.2, 1.1, 0.0), 6.74, 0.06)
    # tarmac playground
    b.plane("Tarmac", [(-21.2, -9.5), (15.4, -23.4), (21.0, -10.6), (16.6, -7.6), (12.8, -2.6), (-19.0, 2.2)], 0.045, 0.03)
    # netball / games court markings in the middle of the yard
    c = (-3.0, -10.6)
    b.line(-11.5, -6.9, 5.5, -14.9, 0.12, 0.085)
    b.line(5.5, -14.9, 8.8, -8.2, 0.12, 0.085)
    b.line(8.8, -8.2, -8.2, -0.2, 0.12, 0.085)
    b.line(-8.2, -0.2, -11.5, -6.9, 0.12, 0.085)
    b.line(-1.5, -3.5, -1.5, -3.6, 0.1, 0.085)
    b.line(-9.8, -3.6, 6.8, -11.5, 0.10, 0.085)
    b.line(-3.2, -0.7, -3.2, 0.0, 0.1, 0.085)
    b.line(-3.2, -7.1, 7.2, -11.6, 0.10, 0.085)
    # staff parking bays along the north-east edge of the yard with a few cars
    car_park(b, 2.0, -12.4, 15.0, 4.8, -20.0, rows=1, cols=6, mat=None, cars=(1, 3, 4), seed=122975)
    # bike shelter and bins by the main entrance
    b.plane("TarmacLight", rect_pts(-1.0, -0.8, 6.0, 2.2, -20.0), 0.05, 0.02)
    for i in range(5):
        x0, y0 = lpt(-1.0, -0.8, -20.0, -2.2 + i * 1.1, 0.0)
        b.obox("Frame", x0, y0, 0.06, 1.4, -20.0, 0.05, 0.9, "Frame")
    b.obox("ZincLight", -1.0, -0.8, 6.4, 1.9, -20.0, 1.15, 1.24, "ZincLight")
    for i, (x, y) in enumerate(((-8.4, -1.8), (9.6, -2.4))):
        bin_(b, x, y)
    bench(b, 1.2, -3.4, 0.0)
    # a mature tree at the western corner
    rg = Rng(122975)
    tree = lambda x, y, h, r, kind="round": b.tree(x, y, h, r, kind, tree_colour(rg, kind), int(abs(x * 7 + y)))
    tree(-21.2, 8.6, 10.5, 3.2, "tall")
    tree(-20.3, 1.2, 7.5, 2.4, "round")


# --------------------------------------------------------------------------- 123287 Infants School
def s_123287(b):
    D = -39.5
    rg = Rng(123287)
    # main classroom block (front faces SW onto the yard)
    cx, cy = lpt(0.5, -1.6, D, 1.5, 10.3)
    fs = school_block(b, cx, cy, 25.0, 9.0, D, h=3.6, wall="BrownBrick", roof="gable", rise=2.0, roofmat="Slate",
                      bays=7, win_kind="tall", trim="Stone", entrance=("S", 0.32, "", "Navy"))
    F = fs["S"]
    F.rect("Navy", 1.0, 14.0, 2.94, 3.32, 0, 0.14)
    sign_fit(F, 7.5, 3.13, 0.30, "INGATESTONE INFANTS SCHOOL", "White", 0.14, w=11.5)
    # cross wing / hall to the west
    cx2, cy2 = lpt(0.5, -1.6, D, -5.2, 1.8)
    school_block(b, cx2, cy2, 11.5, 8.0, D + 90.0, h=3.5, wall="CreamBrick", roof="gable", rise=1.9, roofmat="Slate",
                 bays=3, win_kind="tall", trim="Stone")
    # roof vents
    px, py = lpt(0.5, -1.6, D, 6.0, 10.3)
    b.obox("ZincLight", px, py, 1.2, 0.9, D, 5.2, 5.75, "ZincLight")
    px, py = lpt(0.5, -1.6, D, -5.2, 1.8)
    b.obox("ZincLight", px, py, 1.1, 0.9, D, 4.95, 5.5, "ZincLight")
    # tarmac playground in the south-west half of the plot
    yx, yy = lpt(0.5, -1.6, D, -3.0, -7.8)
    b.plane("Tarmac", rect_pts(yx, yy, 26.0, 14.0, D), 0.045, 0.03)
    # games court lines and a small football goal
    def P(lx, ly):
        return lpt(yx, yy, D, lx, ly)
    for a, c in (((-11, -5.5), (4.5, -5.5)), ((4.5, -5.5), (4.5, 5.5)), ((4.5, 5.5), (-11, 5.5)), ((-11, 5.5), (-11, -5.5)),
                 ((-11, 0), (4.5, 0))):
        a, c = P(*a), P(*c)
        b.line(a[0], a[1], c[0], c[1], 0.11, 0.085)
    for (lx, ly) in ((2.4, -1.6), (2.4, 1.6)):
        gx, gy = P(lx + 0.8, ly)
        b.obox("Line", gx, gy, 0.08, 2.0, D, 0.06, 1.25, "Line")
    gx, gy = P(2.8, 0.0)
    b.obox("Line", gx, gy, 0.08, 3.5, D, 1.22, 1.29, "Line")
    # bays and cars in the yard corner
    px, py = P(6.5, -9.6)
    car_park(b, px, py, 12.0, 4.6, D, rows=1, cols=5, mat=None, cars=(0, 2), seed=123287)
    # trees round the plot edges
    for (lx, ly, h, r, kind) in ((15.8, 6.5, 10.5, 3.1, "tall"), (-15.6, 8.2, 9.5, 2.9, "round"),
                                 (16.2, -6.5, 8.5, 2.6, "round"), (-15.8, -13.4, 9.0, 2.8, "tall")):
        x, y = lpt(0.5, -1.6, D, lx, ly)
        b.tree(x, y, h, r, kind, tree_colour(rg, kind), int(abs(x * 5 + y)))
    for (lx, ly) in ((11.5, 2.4), (-10.5, -2.6)):
        x, y = P(lx, ly)
        bench(b, x, y, D)
    bin_(b, *P(-12.2, 3.4))


# --------------------------------------------------------------------------- 123060 Christie Hall
def s_123060(b):
    D = 57.8
    fs = school_block(b, 0.0, 0.0, 25.4, 7.8, D, h=4.0, wall="PaleRender", roof="gable", rise=1.35, roofmat="ZincLight",
                      bays=5, win_kind="tall", trim="Stone", frame="Frame", entrance=("S", 0.5, "", "PubGreen"),
                      ov=0.35)
    F = fs["S"]
    F.rect("PubGreen", 4.0, 21.4, 2.98, 3.42, 0, 0.15)
    sign_fit(F, 12.7, 3.2, 0.36, "CHRISTIE HALL", "White", 0.15, w=10.0)
    # ridge ventilator and roof lights on the zinc roof
    for (lx, ly) in ((-8.0, 0.0), (0.0, 0.0), (8.0, 0.0)):
        cx, cy = lpt(0.0, 0.0, D, lx, ly)
        b.plane("Skylight", rect_pts(cx, cy, 1.9, 0.75, D), 5.36, 0.05)
    # narrow apron along the front
    cx, cy = lpt(0.0, 0.0, D, 0.0, -5.9)
    b.plane("Tarmac", rect_pts(cx, cy, 24.0, 3.2, D), 0.042, 0.025)
    for lx in (-9.5, -1.0, 8.0):
        cx, cy = lpt(0.0, -5.9, D, lx, 0.0)
        b.plane("Line", rect_pts(cx, cy, 0.1, 4.6, D), 0.07, 0.01) if False else None
    for lx in (-8.0, 8.0):
        cx, cy = lpt(0.0, 0.0, D, lx, -5.7)
        bin_(b, cx, cy)
    cx, cy = lpt(0.0, 0.0, D, 0.0, 5.6)
    bench(b, cx, cy, D)


# --------------------------------------------------------------------------- 124229 The Lounge cafe
def s_124229(b):
    D = 39.4
    rg = Rng(124229)
    cx, cy = lpt(0.0, 0.0, D, 5.0, 1.0)
    fs = convenience_store(b, cx, cy, 12.4, 7.8, D, h=3.35, wall="WallCream", roof="gable", rise=2.2, roofmat="RoofRed",
                           fascia="BottleGreen", z=2.45, top=3.05, door_frac=0.56,
                           signs=[("THE LOUNGE", "White", 0.5, 0.36, 7.6), ("COFFEE & KITCHEN", "CreamWall", 0.5, 0.16, 5.0)],
                           posters=2, seed=124229, side_wins=True, chimney=True, upper_bands=(), sign_h=0.36)
    F = fs["S"]
    # awning over the frontage and pavement terrace
    F.rect("RoofGreen", 1.0, 9.2, 2.24, 2.36, 0.1, 0.95)
    for (lx, ly, deg, kind) in ((2.0, -5.4, D, "picnic"), (7.2, -5.4, D, "picnic")):
        px, py = lpt(0.0, 0.0, D, lx, ly)
        if kind == "picnic":
            picnic(b, px, py, deg)
    tx, ty = lpt(0.0, 0.0, D, 9.9, -5.3)
    b.plane("Path", rect_pts(tx, ty, 4.2, 4.6, D), 0.048, 0.025)
    bx, by = lpt(0.0, 0.0, D, 9.6, -3.4)
    flowerbed(b, bx, by, 0.9, 2.6, D, cols=("FlowerRed", "FlowerWhite", "FlowerPink"), z=0.075, rng=rg, edge="Soil", n=12)
    bi = lpt(0.0, 0.0, D, -3.8, -5.2)
    bin_(b, bi[0], bi[1])
    bench(b, *lpt(0.0, 0.0, D, -1.0, -1.8), D)
    for (lx, ly, h, r, kind) in ((-12.0, 3.0, 8.0, 2.6, "round"), (-11.5, -4.6, 8.8, 2.9, "birch"), (12.2, 6.0, 7.5, 2.3, "tall")):
        px, py = lpt(0.0, 0.0, D, lx, ly)
        b.tree(px, py, h, r, kind, tree_colour(rg, kind), int(abs(px * 3 + py)))


# --------------------------------------------------------------------------- 123769 Fair Field
def s_123769(b):
    rg = Rng(123769)
    b.plane("Grass", b.o, 0.035, 0.025)
    # two mown football pitches in the big southern/eastern field
    pitch_pair(b, -30.0, -100.0, 104.0, 68.0, 35.0, mat="Pitch", surround=None, line="Line")
    pitch_pair(b, 62.0, 10.0, 78.0, 52.0, 35.0, mat="Pitch3G", surround="GrassLight", line="PitchLine")
    # mown margins around the pitches
    for (cx, cy, w, d, deg) in ((-30.0, -100.0, 120.0, 84.0, 35.0), (62.0, 10.0, 94.0, 68.0, 35.0)):
        b.plane("GrassLight", rect_pts(cx, cy, w, d, deg), 0.042, 0.015)
    # wildflower meadow in the western triangle
    wild_patch(b, rg, -84.0, -30.0, 34.0, 46.0, -20.0, n=42)
    wild_patch(b, rg, -60.0, 76.0, 30.0, 38.0, 10.0, n=36)
    # treed perimeter along the inset outline, thicker along the southern edge
    ins = safe_inset(b.o, 3.2)
    tree_line(b, ins + [ins[0]], every=13.0, kind=("round", "tall", "birch"), seed=123769, jitter=1.4)
    # scattered field trees
    b.scatter_safe(9, rg, kinds=("round", "tall"), h=(8.0, 12.0), r=(2.8, 3.8), margin=4.0, seed=7691)
    # paths from the entrances to the pitches
    b.path([(139.0, 34.0), (100.0, 14.0), (62.0, 10.0)], 2.4, "Path", 0.062, 0.025)
    b.path([(10.0, 10.0), (-8.0, -52.0), (-30.0, -58.0)], 2.4, "Path", 0.062, 0.025)
    b.path([(62.0, -18.0), (24.0, -52.0), (-4.0, -58.0), (-30.0, -100.0)], 2.2, "Path", 0.062, 0.025)
    b.path([(-90.0, -60.0), (-78.0, -84.0), (-52.0, -128.0)], 2.0, "Path", 0.062, 0.025)
    # play area by the north-west corner
    playground_kit(b, -22.0, 96.0, 17.0, 12.0, 18.0, towers=1, swings=1, roundabout_=False, seesaw_=True, springers=2,
                   sandpit=False, seed=769, pad=True)
    for (x, y, deg) in ((74.0, -12.0, 20.0), (-14.0, 86.0, 200.0), (20.0, -40.0, 120.0)):
        bench(b, x, y, deg)
    for (x, y) in ((67.0, -8.0), (-17.0, 90.0), (95.0, 20.0)):
        bin_(b, x, y)
    for (x, y) in ((62.0, 24.0), (-88.0, 8.0), (10.0, -58.0)):
        lamp(b, x, y, 4.6)


# --------------------------------------------------------------------------- 124840 Ingatestone Bowling Club
def s_124840(b):
    D = -20.0
    rg = Rng(124840)
    bowling_club(b, 0.0, 0.0, D, size=28.4, club=None, seed=124840, rinks=6)
    # small green-keeper's store and a flagpole-side seat
    sx, sy = lpt(0.0, 0.0, D, -15.6, -14.8)
    b.obox("WallCream", sx, sy, 3.0, 2.2, D, 0.05, 2.25, "Felt")
    b.plane("Felt", rect_pts(sx, sy, 3.2, 2.4, D), 2.28, 0.05)
    f = b.faces(sx, sy, 3.0, 2.2, D)["S"]
    f.rect("Timber", f.len * 0.5 - 0.4, f.len * 0.5 + 0.4, 0.06, 1.85, 0, 0.06)
    for (lx, ly, h, r, kind) in ((-16.0, 15.0, 9.0, 2.9, "round"), (15.8, 15.6, 8.5, 2.7, "tall"),
                                 (15.0, -16.0, 8.0, 2.5, "round"), (-15.5, -16.2, 7.5, 2.4, "birch")):
        px, py = lpt(0.0, 0.0, D, lx, ly)
        b.tree(px, py, h, r, kind, tree_colour(rg, kind), int(abs(px * 5 + py)))


# --------------------------------------------------------------------------- 124940 BMX Track
def s_124940(b):
    rg = Rng(124940)
    # contour loop set well inside the plot edge for the dirt track; grassy infield
    loop = safe_inset(b.o, 6.0)
    if len(loop) < 4:
        loop = [lpt(1.8, -1.8, 45.3, x, y) for x, y in ((-15, -8), (-12, 8), (2, 12), (15, 5), (14, -9), (0, -12))]
    loop = loop if len(loop) <= 12 else loop[::max(1, len(loop) // 10)]
    bumps = ((0.08, 0.62, 3.0), (0.2, 0.7, 3.2), (0.36, 0.6, 2.8), (0.52, 0.72, 3.2), (0.66, 0.62, 3.0), (0.82, 0.68, 3.0))
    bmx_track(b, loop, w=3.3, seed=124940, bumps=bumps, gate=True, fence_plot=True, gate_idx=0)
    # grass base and a mown infield
    b.plane("GrassLight", b.o, 0.04, 0.025)
    inner = safe_inset(b.o, 8.2)
    if abs(area(inner)) > 150 and abs(area(inner)) < b.area * 0.9:
        b.plane("Grass", inner, 0.05, 0.015)
    cx, cy = lpt(1.8, -1.8, 45.3, 1.0, 0.0)
    bench(b, cx, cy, 45.0)
    bin_(b, cx + 1.6, cy - 1.2)
    for (lx, ly, h, r, kind) in ((-22.0, 4.0, 8.0, 2.6, "round"), (18.0, 14.0, 9.0, 2.9, "tall"),
                                 (24.0, -6.0, 8.5, 2.7, "birch"), (2.0, -17.5, 7.5, 2.4, "round")):
        px, py = lpt(1.8, -1.8, 45.3, lx, ly)
        if inpoly(px, py, safe_inset(b.o, 1.5)):
            b.tree(px, py, h, r, kind, tree_colour(rg, kind), int(abs(px * 3 + py)))


# --------------------------------------------------------------------------- 124839 Stock Lane Allotments
def s_124839(b):
    rg = Rng(124839)
    b.plane("Grass", b.o, 0.035, 0.025)
    cells = allotments(b, deg=72.0, cell=(12.4, 6.0), path_w=2.2, seed=124839, hedge_border=True, sheds=0.24,
                       greens=0.07, butts=0.14, compost=0.10, trees=10, strip=4.2)
    # communal water trough and notice board near the middle of the site
    cx, cy = lpt(0.0, 0.0, 72.0, 0.0, 0.0)
    bx, by = lpt(0.0, 0.0, 72.0, 2.2, -0.6)
    b.obox("Timber", bx, by, 0.12, 0.1, 72.0, 0.05, 1.5, "Timber")
    b.obox("Timber", bx + 0.7 * math.cos(math.radians(72.0)), by + 0.7 * math.sin(math.radians(72.0)), 0.12, 0.1, 72.0, 0.05, 1.5, "Timber")
    f = b.front(lpt(0.0, 0.0, 72.0, 2.2, -0.6), lpt(0.0, 0.0, 72.0, 2.2 + 0.7, -0.6 + 0.0))
    # a bench at the entrance corner
    ex, ey = lpt(0.0, 0.0, 72.0, -3.0, 57.0)
    if inpoly(ex, ey, b.o):
        bench(b, ex, ey, 72.0)


FUN = {
    122975: s_122975, 123287: s_123287, 123060: s_123060, 124229: s_124229,
    123769: s_123769, 124840: s_124840, 124940: s_124940, 124839: s_124839,
}

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)), FUN, TAG, PREFIX)
