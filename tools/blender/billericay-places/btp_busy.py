"""Billericay outlying busy places: pool, schools, sports clubs, nursery, service station,
Players Lounge (PureGym), Chantry Centre."""
import math
from btp_core import *
from btp_core import rf, rw2

HATCH = ("Frame", "DarkFrame")


def win_rows(f, n, w, z0, z1, m=1.3, glass="Glass", frame="Frame", v=2, h=1, sill="Stone", **kw):
    if f.len < 2 * m + w:
        n = 1
        w = min(w, f.len - 1.0)
    f.row(m, f.len - m, n, w, z0, z1, frame=frame, glass=glass, v=v, h=h, sill=sill, **kw)


def block_and_roof(b, wall, roofmat, cx, cy, w, d, deg, h, rise=0.0, ridge="y", wall_h=None, ov=.35,
                   hl=0, hr=0, windows=None, trim=None):
    q = rect_pts(cx, cy, w, d, deg)
    b.mass(wall, q, 0, h)
    if trim:
        b.ring(trim, q, -.08, .16, h - .22, h + .05)
    if rise > 0:
        if ridge == "y":
            r = b.roof_y(cx, cy, w + ov, d + ov, deg, h, rise, roofmat, wall, hl=hl, hr=hr, ov=ov)
        else:
            r = b.roof_x(cx, cy, w + ov, d + ov, deg, h, rise, roofmat, wall, hl=hl, hr=hr, ov=ov)
    else:
        # shallow flat roof with coping
        b.mass(roofmat, Model_inset(rect_pts(cx, cy, w - .1, d - .1, deg), .0), h, h + .18)
        b.ring(wall, q, -.05, .22, h, h + .22)
    return b.faces(cx, cy, w, d, deg)


def Model_inset(poly, d):
    return poly


def simple_block(b, wall, roofmat, cx, cy, w, d, deg, h, flat=True, rise=0.0, ridge="x", ov=.3,
                 cop="Stone", hl=0, hr=0):
    q = rect_pts(cx, cy, w, d, deg)
    b.mass(wall, q, 0, h, roof=(roofmat if flat else None))
    if rise > 0:
        if ridge == "y":
            b.roof_y(cx, cy, w + ov, d + ov, deg, h, rise, roofmat, wall, hl=hl, hr=hr, ov=ov)
        else:
            b.roof_x(cx, cy, w + ov, d + ov, deg, h, rise, roofmat, wall, hl=hl, hr=hr, ov=ov)
    else:
        b.ring(cop, q, -.06, .20, h - .04, h + .16)
    return b.faces(cx, cy, w, d, deg)


# =========================================================================== 47788 Swimming Pool
def swimming_pool(b):
    rg = b.rng(1)
    b.plane("Tarmac", b.o, .03, .03)
    # main pool hall, north wing and east wing
    hall = (-1.5, 4.5, 28.0, 13.5, 6.0)
    fs = simple_block(b, "CreamWall", "Charcoal", *hall, 5.9, flat=True, cop="Frame")
    wing_n = (-8.0, 13.0, 15.0, 8.5, 22.0)
    simple_block(b, "CreamWall", "Charcoal", *wing_n, 5.2, flat=True, cop="Frame")
    wing_e = (10.5, 8.5, 11.0, 13.0, -18.0)
    simple_block(b, "CreamBrick", "Charcoal", *wing_e, 5.4, flat=True, cop="Frame")
    # roof plant and skylights
    for lx in (-7.0, -2.5, 2.0, 6.5):
        px, py = hall[0] + lx * math.cos(math.radians(hall[4])), hall[1] + lx * math.sin(math.radians(hall[4]))
        b.obox("Skylight", px, py, 2.2, 1.3, hall[4], 5.95, 6.12)
    for lx, ly in ((-7.0, 10.0), (11.0, 5.0)):
        b.obox("Grey", lx, ly, 2.6, 1.8, 0, 5.9, 6.45)
    # main roof frame parapet already; vertical dark cladding panels on hall
    for key, f in fs.items():
        if key in ("E", "W", "N"):
            win_rows(f, 4, 2.0, 1.05, 2.55, m=2.2, v=3, h=0, sill="Stone")
        if key == "S":
            win_rows(f, 4, 1.8, 1.2, 2.6, m=2.4, v=2, h=0, sill="Stone")
    # SE entrance block, aligned to the SE boundary edge 9->10 (faces car park)
    F = b.front(9, 10)
    E = b.face(F.q(1.0, 0.55), F.q(F.len - 1.0, 0.55))
    W = E.len
    E.mass("CreamWall", 0, W, None, 5.8, 4.95, 0, "Charcoal")
    b.ring("Frame", E.quad(0, W, -.05, 5.85), -.05, .18, 4.95, 5.15)
    # glazing
    E.rect("ShopGlass", .55, W - .55, .32, 3.35, 0, .06)
    for xx in (0.45, W - .65, W * .43, W * .52):
        E.rect("DarkFrame", xx, xx + .16, 0, 3.45, 0, .17)
    for i in range(1, 8):
        xx = .55 + (W - 1.1) * i / 8
        E.rect("DarkFrame", xx - .05, xx + .05, .32, 3.35, 0, .11)
    E.rect("DarkFrame", W * .43, W * .52, 0, 3.4, 0, .18)
    E.rect("ShopGlass", W * .445, W * .505, .08, 3.2, 0, .21)
    E.rect("Frame", W * .46, W * .47, .95, 1.6, 0, .23)
    E.rect("Red", 0, W, 0, .35, 0, .13)
    # blue fascia and white lettering
    E.rect("TescoBlue", .2, W - .2, 3.45, 4.72, 0, .2)
    E.rect("TescoLight", .2, W - .2, 4.56, 4.72, 0, .23)
    sign_fit(E, W * .5, 4.08, .68, "BILLERICAY SWIMMING POOL", "White", .23, w=W - 1.2)
    # canopy over the entrance
    E.awning(W * .43, W * .52, "TescoBlue", z=3.42, out=1.35, drop=.25)
    # skylight strips on main hall roof and courtyard paving
    b.plane("TarmacLight", rect_pts(3.5, -8.5, 18.0, 8.0, -18.0), .04, .03)
    # car park south with marked bays
    cp_c = (1.0, -29.5)
    b.plane("Tarmac", rect_pts(cp_c[0], cp_c[1], 30.0, 11.5, 22.0), .035, .03)
    car_bays(b, cp_c[0], cp_c[1], 27.0, 10.5, 22.0, 8, rows=2, bay=3.0, deep=4.8, aisle=1.0)
    c, s = math.cos(math.radians(22.0)), math.sin(math.radians(22.0))
    for lx, ly in ((-9.8, -2.7), (-6.8, -2.7), (-0.8, -2.7), (8.2, -2.7), (-9.8, 2.7), (2.2, 2.7), (11.2, 2.7)):
        car(b, cp_c[0] + lx * c - ly * s, cp_c[1] + lx * s + ly * c, 22.0 + (180 if ly > 0 else 0), seed=int(lx * 7 + ly * 3 + 50))
    # lamp posts and bins
    for lx, ly in ((-13.0, -2.0), (13.0, -1.5), (-3.0, -11.0)):
        px, py = cp_c[0] + lx * c - ly * s, cp_c[1] + lx * s + ly * c
        lamp(b, px, py, 5.2)
    # playground outside north-west
    px, py = -17.0, 25.0
    b.plane("GrassLight", rect_pts(px, py, 22.0, 14.0, 10.0), .03, .025)
    play_tower(b, px, py, 10.0)
    b.plane("SandPit", rect_pts(px + 5.8, py - 2.8, 4.2, 3.2, 10.0), .065, .025)
    for tx, ty, hh, kind in ((-30.0, 16.0, 9.0, "round"), (-29.0, 27.0, 10.0, "tall"), (-7.0, 28.0, 8.0, "birch"),
                             (22.0, 14.0, 9.5, "round"), (27.0, -12.0, 8.5, "birch"), (-17.0, -15.0, 8.0, "round")):
        tree(b, tx, ty, hh, rg.u(2.5, 3.4), kind, seed=int(tx * 3 + ty + 5))


# =========================================================================== 48728 The Billericay School
def billericay_school(b):
    rg = b.rng(2)
    b.plane("Tarmac", b.o, .025, .025)
    built = []
    # upper long white-roofed 2-storey block along the NW/north edge
    q = (-12.0, 53.0, 40.0, 10.0, -3.0)
    fs = block_and_roof(b, "Buff", "RoofLight", *q, 6.9, rise=1.5, ridge="x", trim="Stone", ov=.4)
    built.append(q)
    win_rows(fs["S"], 10, 1.9, 1.15, 2.65, m=1.8, v=3, h=0, glass="ShopGlass")
    win_rows(fs["S"], 10, 1.9, 4.05, 5.55, m=1.8, v=3, h=0, glass="ShopGlass")
    # upper hipped dark building and its east wing
    q = (-12.0, 36.0, 27.0, 10.0, -4.0)
    fs = block_and_roof(b, "Buff", "Slate", *q, 5.6, rise=2.4, ridge="x", hl=1, hr=1, trim="Stone", ov=.4)
    built.append(q)
    win_rows(fs["S"], 7, 1.5, 1.1, 2.5, m=1.8, v=2, h=0)
    win_rows(fs["S"], 7, 1.5, 3.5, 4.6, m=1.8, v=2, h=0)
    q = (5.0, 34.0, 11.0, 15.0, -4.0)
    fs = block_and_roof(b, "Buff", "Slate", *q, 5.5, rise=2.0, ridge="y", hl=1, hr=1, trim="Stone")
    built.append(q)
    # upper courtyard / dining block
    q = (-16.0, 13.0, 23.0, 10.0, -4.0)
    fs = simple_block(b, "CreamBrick", "Charcoal", *q, 5.2, flat=True, cop="Frame")
    built.append(q)
    for lx in (-7.0, -2.5, 2.0, 6.5):
        b.obox("Skylight", q[0] + lx * math.cos(math.radians(-4)), q[1] + lx * math.sin(math.radians(-4)), 2.0, 1.2, -4.0, 5.25, 5.42)
    # east wing (long, roof mix: dark sections + white roof sections)
    q = (29.0, 7.0, 11.0, 24.0, -4.0)
    fs = simple_block(b, "Buff", "Charcoal", *q, 5.8, flat=True, cop="Frame")
    built.append(q)
    q = (38.0, -6.0, 10.0, 19.0, -4.0)
    fs = block_and_roof(b, "Buff", "RoofLight", *q, 5.8, rise=1.3, ridge="y", trim="Stone")
    built.append((38.0, -6.0, 10.0, 19.0, -4.0))
    for gg in fs.values():
        win_rows(gg, 5, 1.5, 1.1, 2.5, m=1.6, v=2, h=0)
    # central spine blocks
    for q, wall, roof, h, rise, ridge in (
        ((-25.0, -6.0, 14.0, 24.0, -2.0), "Buff", "Charcoal", 5.9, 0, "x"),
        ((-26.0, -25.0, 13.0, 27.0, 2.0), "Buff", "Slate", 6.3, 1.8, "y"),
        ((-8.0, -13.0, 17.0, 14.0, -5.0), "Buff", "Charcoal", 5.3, 0, "x"),
        ((4.0, -6.0, 13.0, 19.0, -3.0), "CreamBrick", "Charcoal", 5.8, 0, "x"),
        ((14.0, -15.0, 10.0, 13.0, -6.0), "Buff", "RoofLight", 5.0, 1.2, "y"),
        ((-8.0, -25.0, 15.0, 10.0, 6.0), "Buff", "RoofLight", 5.2, 1.5, "x"),
        ((20.0, -37.0, 26.0, 12.0, -5.0), "Buff", "RoofLight", 6.0, 1.5, "x"),
    ):
        fs2 = simple_block(b, wall, roof, *q, h, flat=(rise == 0), rise=rise, ridge=ridge, cop="Stone")
        built.append(q)
        for gg in fs2.values():
            win_rows(gg, 5, 1.6, 1.05, 2.5, m=1.8, v=2, h=0, glass="ShopGlass")
    # roof lights on the flat blocks
    for cx, cy, deg, n in ((-16.0, 13.0, -4.0, 4), (29.0, 7.0, -4.0, 3), (-25.0, -6.0, -2.0, 4), (4.0, -6.0, -3.0, 4)):
        for i in range(n):
            b.obox("Skylight", cx + (i - (n - 1) / 2) * 3.2, cy, 1.8, 1.0, deg, 5.95, 6.08)
    # covered walkway links and canopy
    for pts, w in (([(-2.0, -21.5), (-2.0, -8.0)], 1.6), ([(11.0, -12.0), (22.0, -4.0)], 1.6), ([(25.0, 18.0), (27.0, 6.0)], 1.6)):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            b.obox("ZincLight", (ax + bx) / 2, (ay + by) / 2, 1.6, L, math.degrees(math.atan2(by - ay, bx - ax)) + 90, 2.65, 2.82, "ZincLight")
            for t in (0, .5, 1):
                px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                b.obox("Frame", px, py, .12, .12, 0, .02, 2.65)
    # paths and courtyards
    b.path([(-30, 47), (-32, 20), (-30, 4), (-20, -12), (-8, -19), (10, -24), (24, -26)], 2.4, "TarmacLight", .055)
    b.path([(-24, 26), (8, 25), (25, 17), (31, 5), (34, -9), (25, -22), (22, -36)], 2.2, "Path", .06)
    b.path([(22, -29), (30, -45), (24, -68)], 2.0, "Path", .06)
    b.plane("TarmacLight", rect_pts(-3.0, -35.0, 14.0, 9.0, 12.0), .04, .03)
    # 3G pitches south outside the plot
    sports_pitch(b, 9.0, -94.0, 38.0, 24.0, 4.0, mat="Pitch3G", line="PitchLine", z=.065)
    sports_pitch(b, -34.0, -95.0, 38.0, 24.0, 6.0, mat="Pitch3G", line="PitchLine", z=.065)
    for cx, cy in ((9.0, -94.0), (-34.0, -95.0)):
        for dy in (-12.5, 12.5):
            for i in range(7):
                px = cx - 18 + i * 6
                b.obox("DarkFrame", px, cy + dy, .09, .09, 0, .05, 4.2)
    # trees, hedges and bins around the campus
    blocks = [rect_pts(*q) for q in built] + [rect_pts(9, -94, 39, 25, 4), rect_pts(-34, -95, 39, 25, 6)]
    for tx, ty, hh, kind in ((-46, 2, 10, "round"), (-45, -22, 9, "tall"), (-38, -47, 10, "round"), (-24, -47, 8, "birch"),
                             (12, 62, 11, "round"), (30, 46, 10, "tall"), (47, 30, 9, "round"), (50, -24, 10, "round"),
                             (38, -64, 9, "round"), (-3, 68, 10, "tall"), (60, -4, 9, "birch"), (44, 18, 8, "round")):
        tree(b, tx, ty, hh, rg.u(2.7, 3.7), kind, seed=int(tx * 3 + ty * 7 + 21))
    hedge(b, [(-44, 44), (-42, 62), (-25, 66)], 1.3, 2.2, seed=3)
    hedge(b, [(-40, -48), (-20, -53), (0, -52)], 1.2, 2.0, seed=7)
    hedge(b, [(47, 28), (52, 8), (48, -10)], 1.1, 1.8, seed=11)
    for px, py in ((14, -21), (-27, 5), (26, 25)):
        bin_(b, px, py)
        bench(b, px + 2.0, py, 20)


# =========================================================================== 134405 Mayflower High School
def mayflower_high(b):
    rg = b.rng(3)
    b.plane("Tarmac", b.o, .025, .025)
    built = []
    # white-roofed rectangular block at SE
    q = (26.0, -19.0, 27.0, 12.5, -18.0)
    fs = simple_block(b, "Buff", "RoofLight", *q, 5.5, flat=True, cop="Stone")
    b.ring("RoofLight", rect_pts(q[0], q[1], q[2] - 1.6, q[3] - 1.6, q[4]), 0, .9, 5.6, 6.25)
    built.append(q)
    # tan brick courtyard block
    q = (-1.0, 2.0, 17.0, 11.0, 18.0)
    fs = simple_block(b, "CreamBrick", "Charcoal", *q, 5.1, flat=True, cop="Frame")
    built.append(q)
    # large dark flat roofs, upper and central
    for q, wall, roof, h, ridge, rise in (
        ((20.0, 49.0, 28.0, 20.0, 8.0), "CreamBrick", "Charcoal", 6.3, "x", 0),
        ((15.0, 22.0, 22.0, 27.0, -6.0), "Buff", "RoofBlue", 6.0, "y", 1.1),
        ((-12.0, -21.0, 28.0, 12.0, -4.0), "Buff", "Charcoal", 5.9, "x", 0),
        ((-2.0, -40.0, 17.0, 13.0, -8.0), "Buff", "Charcoal", 5.6, "x", 0),
        ((-31.0, -35.0, 12.0, 10.0, -18.0), "Buff", "Slate", 5.2, "x", 1.1),
        ((-20.0, 21.0, 10.0, 20.0, 30.0), "CreamBrick", "Charcoal", 5.6, "y", 0),
        ((11.0, -3.0, 13.0, 11.0, 5.0), "CreamBrick", "RoofBlue", 6.2, "x", 0),
        ((-12.0, -9.0, 13.0, 8.0, 0.0), "Buff", "Charcoal", 4.9, "x", 0),
    ):
        fs2 = simple_block(b, wall, roof, *q, h, flat=(rise == 0), rise=rise, ridge=ridge, cop="Frame" if roof == "Charcoal" else "Stone")
        built.append(q)
        for gg in fs2.values():
            win_rows(gg, max(2, int(gg.len / 4.2)), 1.7, 1.05, 2.55, m=1.5, v=2, h=0, glass="ShopGlass")
            if h > 5.5:
                win_rows(gg, max(2, int(gg.len / 4.2)), 1.7, 3.6, 5.05, m=1.5, v=2, h=0, glass="ShopGlass")
    # roof lights / vents on flat blocks
    for cx, cy, deg, n in ((20, 49, 8, 6), (-12, -21, -4, 6), (-2, -40, -8, 3), (-31, -35, -18, 2), (-20, 21, 30, 2)):
        for i in range(n):
            b.obox("Skylight", cx + (i - (n - 1) / 2) * 3.4, cy, 1.8, 1.1, deg, 6.35, 6.48)
    # central plaza with canopy and steps
    b.plane("TarmacLight", rect_pts(3.0, 12.0, 14.0, 10.0, 6.0), .04, .03)
    for i in range(4):
        px, py = -3.0 + i * 1.35, 10.0
        b.obox("ZincLight", px, py, .14, 10.0, 6.0, 2.8, 2.95)
        b.obox("Frame", px, py, .1, .1, 0, .03, 2.8)
    # paths
    b.path([(-32, 30), (-17, 12), (-4, 9), (8, 13), (24, 20), (30, 36)], 2.4, "Path", .06)
    b.path([(-28, 0), (-14, -2), (-9, 8), (-4, -10), (-8, -27), (4, -39)], 2.0, "Path", .055)
    b.path([(8, -12), (15, -18), (27, -20), (39, -19), (48, -4)], 2.0, "Path", .055)
    # parking east and south-east
    b.plane("Tarmac", rect_pts(42.0, 20.0, 16.0, 25.0, 12.0), .035, .03)
    car_bays(b, 42.0, 20.0, 14.0, 23.0, 12.0, 4, rows=2, bay=3.4, deep=4.9, aisle=2.0)
    c, s = math.cos(math.radians(12)), math.sin(math.radians(12))
    for lx, ly in ((-4.8, -7.8), (-1.4, -7.8), (2.0, -7.8), (-4.8, 7.8), (2.0, 7.8)):
        car(b, 42 + lx * c - ly * s, 20 + lx * s + ly * c, 12 + (180 if ly > 0 else 0), seed=int(lx * 5 + ly * 3 + 30))
    b.plane("Tarmac", rect_pts(-14.0, -57.0, 30.0, 12.0, -7.0), .035, .03)
    car_bays(b, -14.0, -57.0, 26.0, 10.5, -7.0, 7, rows=2, bay=3.2, deep=4.7, aisle=1.2)
    for lx, ly in ((-9.0, -2.6), (-2.5, -2.6), (4.5, -2.6), (-5.8, 2.6), (6.2, 2.6)):
        car(b, -14 + lx * math.cos(math.radians(-7)) - ly * math.sin(math.radians(-7)),
            -57 + lx * math.sin(math.radians(-7)) + ly * math.cos(math.radians(-7)),
            -7 + (180 if ly > 0 else 0), seed=int(lx * 7 + ly * 5 + 40))
    # fields east and south (outside plot)
    b.plane("GrassLight", rect_pts(72.0, -8.0, 48.0, 62.0, 6.0), .028, .025)
    sports_pitch(b, 72.0, 10.0, 48.0, 28.0, 6.0, mat="Pitch", line="Line", z=.06)
    sports_pitch(b, 66.0, -32.0, 44.0, 28.0, 8.0, mat="Pitch3G", line="PitchLine", z=.06)
    b.plane("GrassLight", rect_pts(-6.0, -80.0, 40.0, 24.0, 0.0), .028, .025)
    sports_pitch(b, -6.0, -80.0, 36.0, 20.0, 0.0, mat="Pitch", line="Line", z=.06)
    # trees around the campus and fields
    for tx, ty, hh, kind in ((-44, 18, 10, "round"), (-48, -8, 9.5, "tall"), (-45, -46, 10, "round"), (-22, -52, 9, "birch"),
                             (3, 67, 10, "round"), (37, 57, 10, "tall"), (44, 2, 9, "round"), (52, -26, 10, "round"),
                             (46, -57, 9, "birch"), (6, 76, 9, "round"), (-19, 47, 9.5, "round"), (94, 22, 10, "round"),
                             (96, -6, 10, "tall"), (48, -68, 9, "round"), (18, 72, 9, "birch")):
        tree(b, tx, ty, hh, rg.u(2.7, 3.6), kind, seed=int(tx * 3 + ty * 5 + 31))
    hedge(b, [(-40, 30), (-27, 35), (-13, 31)], 1.2, 2.0, seed=5)
    hedge(b, [(36, 42), (46, 32), (47, 20)], 1.2, 1.9, seed=8)
    for px, py in ((5, 15), (-16, -3), (28, -25)):
        bin_(b, px, py)
        bench(b, px + 1.5, py, 30)


# =========================================================================== 44465 Billericay Town FC
def town_fc(b):
    rg = b.rng(4)
    b.plane("Tarmac", b.o, .03, .03)
    # clubhouse: L-shaped 1-2 storey with slate hipped roofs
    q = (1.5, 8.0, 12.0, 20.0, 12.0)
    fs = block_and_roof(b, "CreamBrick", "Slate", *q, 5.9, rise=2.5, ridge="y", hl=1, hr=1, trim="Stone")
    win_rows(fs["W"], 5, 1.5, 1.1, 2.5, m=1.7, v=2, h=0)
    win_rows(fs["W"], 5, 1.5, 3.5, 4.7, m=1.7, v=2, h=0)
    win_rows(fs["E"], 5, 1.5, 1.1, 2.5, m=1.7, v=2, h=0)
    # lower wing to the south-west
    q = (-2.5, -7.0, 14.0, 10.0, 8.0)
    fs = block_and_roof(b, "CreamBrick", "Slate", *q, 3.3, rise=1.8, ridge="x", hl=1, hr=1, trim="Stone")
    win_rows(fs["W"], 4, 1.6, 1.0, 2.3, m=1.5, v=2, h=0)
    win_rows(fs["S"], 4, 1.6, 1.0, 2.3, m=1.5, v=2, h=0)
    # clubhouse entrance and sign facing the car park (east side)
    E = b.face(fs["E"].q(2.2, 0.62), fs["E"].q(8.0, 0.62))
    # entrance door + canopy + sign on east face of wing
    # (simple placed panel on east wall)
    b.rect("Navy", -8.2, -6.6, 0.05, 2.3, 0.596, 0.64) if False else None
    # fascia sign on wing's south face
    Sf = fs["S"]
    Sf.rect("TescoBlue", 4.0, 13.4, 2.72, 3.24, 0, .12)
    sign_fit(Sf, 8.7, 2.98, .38, "BILLERICAY TOWN FC", "White", .16, w=8.6)
    Sf.awning(8.7 - 2.1, 8.7 + 2.1, "TescoBlue", z=2.68, out=1.25, drop=.2)
    Sf.rect("ShopGlass", 6.7, 9.2, 0.08, 2.45, 0, .07)
    Sf.rect("Glass", 10.2, 12.2, 0.7, 2.3, 0, .08)
    # extra club room extension
    q = (-6.5, 14.0, 7.5, 9.0, 24.0)
    fs = simple_block(b, "CreamBrick", "Charcoal", *q, 3.4, flat=True, cop="Stone")
    # car park south-east of clubhouse with bays and cars
    cc, cd, cdg = (6.0, -22.0, 18.0)
    b.plane("Tarmac", rect_pts(cc, cd, 20.0, 17.0, cdg), .035, .03)
    car_bays(b, cc, cd, 17.5, 15.0, cdg, 5, rows=2, bay=3.3, deep=4.8, aisle=2.2)
    c, s = math.cos(math.radians(cdg)), math.sin(math.radians(cdg))
    for lx, ly in ((-5.2, -5.5), (-1.8, -5.5), (1.5, -5.5), (-5.2, 5.5), (1.5, 5.5), (4.9, 5.5)):
        car(b, cc + lx * c - ly * s, cd + lx * s + ly * c, cdg + (180 if ly > 0 else 0), seed=int(lx * 5 + ly * 3 + 61))
    # covered stand outside SW along the pitch: rows step up eastward
    sx0, sy0, sy1 = -32.0, -30.0, 22.0
    for i in range(6):
        rx = sx0 + i * 1.28
        hh = .48 + i * .38
        b.obox("CreamBrick", rx, (sy0 + sy1) / 2, 1.28, sy1 - sy0, 0, 0, hh)
        b.obox("BlueSign", rx - .28, (sy0 + sy1) / 2, .55, sy1 - sy0 - .4, 0, hh, hh + .16, "BlueSign")
    # back wall and roof
    b.obox("Cladding", sx0 + 6 * 1.28 + .45, (sy0 + sy1) / 2, .35, sy1 - sy0 + 1.5, 0, 0, 6.8, "Cladding")
    b.slope_slab("RoofLight", 0, 0, 0, [(sx0 - 1.4, sy0 - .7, 5.0), (sx0 + 9.2, sy0 - .7, 6.55), (sx0 + 9.2, sy1 + .7, 6.55), (sx0 - 1.4, sy1 + .7, 5.0)], t=.14)
    # stand fascia sign and roof supports
    for yy in range(int(sy0), int(sy1) + 1, 8):
        b.obox("Frame", sx0 - 1.2, yy, .16, .16, 0, .03, 5.0)
        b.obox("Frame", sx0 + 7.8, yy, .14, .14, 0, .03, 6.45)
    Fs = b.face((sx0 - 1.35, sy0), (sx0 - 1.35, sy1))
    Fs.rect("TescoBlue", 12.0, sy1 - sy0 - 12.0, 4.03, 4.78, 0, .16)
    sign_fit(Fs, Fs.len / 2, 4.42, .5, "BILLERICAY TOWN", "White", .2, w=Fs.len - 28.0)
    # 3G / training pitch west of the stand
    b.plane("GrassLight", rect_pts(-64.0, -4.0, 52.0, 78.0, 2.0), .028, .025)
    sports_pitch(b, -63.0, -4.0, 44.0, 68.0, 2.0, mat="Pitch3G", line="PitchLine", z=.065)
    for dy in (-34.5, 34.5):
        for i in range(8):
            b.obox("DarkFrame", -63.0 - 22.0 + i * 6.3 + dy * .03, -4.0 + dy, .11, .11, 0, .04, 5.0, "DarkFrame")
    # training lights, trees north and west
    for lx, ly in ((-88, 32), (-88, -40), (-40, 32), (-40, -40)):
        b.obox("Frame", lx, ly, .22, .22, 0, .03, 11.0)
        b.obox("Lamp", lx, ly, 2.2, .4, 0, 11.0, 11.5, "Lamp")
    for tx, ty, hh, kind in ((-11, 24, 9, "round"), (9, 22, 8.5, "tall"), (-16, 6, 8.5, "birch"), (11, -4, 7.5, "round"),
                             (15, -16, 9, "round"), (-14, -16, 8, "birch"), (-18, -34, 9.5, "tall"), (18, 10, 9, "round")):
        tree(b, tx, ty, hh, rg.u(2.4, 3.3), kind, seed=int(tx * 3 + ty * 7 + 51))
    hedge(b, [(-8, 22), (4, 22), (13, 18)], 1.0, 1.5, seed=4)
    bin_(b, 12.0, -16.0)
    lamp(b, 14.5, -15.0, 4.8)


# =========================================================================== 43480 Billericay Cricket Club
def cricket_club(b):
    rg = b.rng(5)
    b.plane("Grass", b.o, .03, .025)
    deg = -15.0
    cx, cy = -0.5, 3.0
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def LP(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    # gravel car park / path in the east of the plot
    b.plane("Gravel", rect_pts(7.2, -1.0, 8.0, 17.0, deg), .045, .03)
    b.path([LP(3, 8), LP(7, 4), LP(8, -8), (11, -17), (3, -42)], 1.8, "Path", .06)
    # central two-storey pavilion with front gable (faces south)
    centre = LP(0.0, 0.0)
    q = rect_pts(centre[0], centre[1], 8.4, 10.0, deg)
    b.mass("Timber", q, 0, 5.5)
    b.gable("RedTile", "Timber", centre[0], centre[1], 8.4, 10.0, deg, 5.5, 3.1, ov=.42)
    # horizontal dark-stained weatherboarding strips
    fs = b.faces(centre[0], centre[1], 8.4, 10.0, deg)
    for key in ("S", "E", "W"):
        g = fs[key]
        for i in range(1, 13):
            z = i * .42
            if z < 5.3:
                g.rect("Frame", 0, g.len, z, z + .055, 0, .065)
    # ornate bargeboards, finial and clay ridge
    Sf = fs["S"]
    Sf.rect("White", -0.2, 8.6, 5.32, 5.52, 0, .12)
    b.obox("White", *LP(0, -5.1), .16, .16, deg, 8.45, 9.5)
    b.obox("RedTile", *LP(0, 0), .32, 10.3, deg, 8.5, 8.72)
    b.obox("White", *LP(0, -5.0), 1.4, .15, deg, 7.35, 7.55)
    # timber posts / veranda across the front and gable window
    vx, vy = LP(0, -7.0)
    b.slope_slab("RedTile", 0, 0, 0, [(*LP(-5.8, -4.9), 2.95), (*LP(5.8, -4.9), 2.95), (*LP(5.8, -7.7), 2.25), (*LP(-5.8, -7.7), 2.25)], t=.1)
    for lx in (-5.4, -2.7, 0.0, 2.7, 5.4):
        px, py = LP(lx, -7.4)
        b.obox("Timber", px, py, .15, .15, deg, 0.03, 2.3)
    # veranda deck
    px, py = LP(0, -5.9)
    b.obox("Timber", px, py, 11.6, 2.3, deg, .04, .16)
    for lx in (-2.7, 2.7):
        px, py = LP(lx, -6.9)
        bench(b, px, py, deg + 180)
    # doors: bright blue double doors, windows on ground & upper floors
    Sf.rect("ShopGlass", 2.4, 6.0, .85, 2.45, 0, .06)
    for xx in (2.35, 4.15, 5.95):
        Sf.rect("DarkFrame", xx, xx + .12, .8, 2.5, 0, .11)
    Sf.rect("BlueDoor", 3.0, 5.4, .15, 2.35, 0, .10)
    Sf.rect("DarkFrame", 4.14, 4.26, .05, 2.4, 0, .13)
    Sf.rect("Glass", 4.3, 4.75, 1.25, 2.1, 0, .12)
    # upper windows and a central gable sash
    for xx in (1.8, 4.2, 6.6):
        Sf.win(xx, 1.25, 3.3, 4.5, frame="White", glass="Glass", v=2, h=1, sill="White")
    Sf.win(4.2, 1.15, 6.05, 7.05, frame="White", glass="Glass", v=2, h=1, sill="White")
    # wings left and right, single storey with red clay roofs
    for sgn in (-1, 1):
        wc = LP(sgn * 6.3, 0.2)
        wq = rect_pts(wc[0], wc[1], 4.4, 7.8, deg)
        b.mass("Timber", wq, 0, 3.0)
        b.gable("RedTile", "Timber", wc[0], wc[1], 4.4, 7.8, deg, 3.0, 1.75, ov=.35)
        wf = b.faces(wc[0], wc[1], 4.4, 7.8, deg)
        for key in ("S", "E", "W"):
            g = wf[key]
            for i in range(1, 7):
                z = i * .4
                if z < 2.8:
                    g.rect("Frame", 0, g.len, z, z + .05, 0, .065)
        wf["S"].win(2.2, 1.3, .9, 2.2, frame="White", glass="Glass", v=2, h=0, sill="White")
        wf["S"].rect("BlueDoor", 3.0, 4.1, .06, 2.1, 0, .09) if False else None
    # side blue doors facing the car park (east wing)
    Rw = b.faces(*LP(6.3, 0.2), 4.4, 7.8, deg)["E"] if False else None
    # boundary hedge along the east and a few trees
    hedge(b, [(9.0, 8.0), (11.2, 2.0), (12.2, -5.0), (10.0, -11.0)], 1.2, 2.1, seed=7)
    for lx, ly, hh, kind in ((-7.8, 6.2, 9, "round"), (5.8, 8.6, 8, "tall"), (-7.5, -7.5, 8.5, "birch"), (9.6, -13.0, 9, "round")):
        px, py = LP(lx, ly)
        tree(b, px, py, hh, rg.u(2.3, 3.1), kind, seed=int(lx * 7 + ly * 3 + 9))
    # bench, bins and sightscreen on the field outside south/west
    bin_(b, *LP(4.2, -8.3))
    lamp(b, *LP(-4.0, -8.0), 4.1)
    # field strip and bright blue sightscreens (outside the small plot)
    b.plane("GrassLight", rect_pts(-6, -29, 54, 25, deg), .026, .022)
    b.plane("Pitch", rect_pts(-6, -29, 46, 19, deg), .045, .025)
    for lx in (-19, 8):
        px, py = LP(lx, -24.0)
        b.obox("DarkFrame", px, py, .14, .14, deg, 0.03, 4.1)
        b.obox("White", px, py, .1, 4.1, deg + 90, 1.2, 4.0)
        b.obox("TescoBlue", px, py, .18, 4.32, deg, 1.05, 4.2, "TescoBlue")
    for lx in (-20, 10):
        px, py = LP(lx, -24.0)
        b.obox("Frame", px + 2.9, py, .12, .12, 0, .03, 4.0)
    # boundary rope / low fence
    fence(b, [LP(-11.0, -8.0), LP(-6.0, -11.0), LP(1.0, -11.5)], h=.9, post_every=3.2)


# =========================================================================== 43563 Billericay Lawn Tennis Club
def tennis_club(b):
    rg = b.rng(6)
    # tarmac apron under the courts (outside the tiny clubhouse plot)
    b.plane("Tarmac", rect_pts(-2.0, -3.0, 86.0, 72.0, 4.0), .026, .022)
    # clubhouse inside the plot: small brick building, olive-brown pitched roof
    q = (0.2, 0.5, 8.8, 6.4, -24.0)
    fs = block_and_roof(b, "Red", "RoofGreen", *q, 2.9, rise=1.85, ridge="x", trim="Stone", ov=.35)
    win_rows(fs["E"], 3, 1.25, .85, 2.1, m=1.0, v=2, h=0, frame="White", glass="ShopGlass")
    win_rows(fs["S"], 2, 1.25, .85, 2.1, m=1.0, v=2, h=0, frame="White", glass="ShopGlass")
    Sf = fs["E"]
    Sf.rect("BrownSign", 1.2, Sf.len - 1.2, 2.24, 2.62, 0, .1)
    sign_fit(Sf, Sf.len / 2, 2.44, .24, "BILLERICAY LAWN TENNIS CLUB", "White", .14, w=Sf.len - 2.8)
    # green courts (3) SW
    green = [(-22.0, -8.0), (-35.0, -9.0), (-27.0, -22.0)]
    for i, (x, y) in enumerate(green):
        tennis_court(b, x, y, 10.5, 18.0, 8.0, mat="CourtGreen", line="Line", z=.055)
        # green fence posts
        for dx in (-5.4, 5.4):
            b.obox("DarkFrame", x + dx, y, .1, 18.2, 8.0, .04, 2.9, "DarkFrame")
    # red-orange / clay courts SE (3)
    for x, y, dg in ((15.0, -15.0, -10.0), (28.0, -13.0, -10.0), (21.0, -28.0, -10.0)):
        tennis_court(b, x, y, 10.5, 18.0, dg, mat="CourtRed", line="Line", z=.055)
    # dark blue-grey courts NW (2)
    for x, y, dg in ((-18.0, 14.0, 24.0), (-31.0, 21.0, 24.0)):
        tennis_court(b, x, y, 10.5, 18.0, dg, mat="CourtGrey", line="Line", z=.055)
    # green courts NE (2)
    for x, y, dg in ((19.0, 15.0, 22.0), (32.0, 19.0, 22.0)):
        tennis_court(b, x, y, 10.5, 18.0, dg, mat="CourtGreen", line="Line", z=.055)
    # low green fence around courts groups
    for pts in ([(-40, -2), (-40, -29), (-20, -30)], [(8, -44), (34, -39), (36, -27)], [(-38, 6), (-24, 31), (-10, 23)], [(10, 7), (25, 32), (40, 26)]):
        fence(b, pts, h=1.2, mat="DarkFrame", post_every=4.0)
    # car park SW (between green courts and the road)
    cc, cd, cdg = (-8.0, -34.0, 8.0)
    b.plane("Tarmac", rect_pts(cc, cd, 22.0, 11.0, cdg), .035, .03)
    car_bays(b, cc, cd, 19.0, 9.5, cdg, 7, rows=2, bay=3.0, deep=4.6, aisle=.4)
    c, s = math.cos(math.radians(cdg)), math.sin(math.radians(cdg))
    for lx, ly in ((-6.4, -2.35), (-3.2, -2.35), (3.2, -2.35), (6.4, -2.35), (-4.8, 2.35), (1.6, 2.35)):
        car(b, cc + lx * c - ly * s, cd + lx * s + ly * c, cdg + (180 if ly > 0 else 0), seed=int(lx * 3 + ly * 7 + 70))
    # club flags and benches
    for px, py, ang in ((5.4, 4.0, 20), (-5.6, -3.0, 200), (11.0, -7.0, -50), (-16.0, 3.0, 120)):
        bench(b, px, py, ang)
    for px, py in ((-4.0, 4.2), (6.2, -4.0), (10.0, 2.0)):
        lamp(b, px, py, 4.8)
    for px, py in ((4.5, 1.5), (-14.0, 4.5), (8.0, -9.0)):
        bin_(b, px, py)
    for tx, ty, hh, kind in ((-41, 12, 9, "round"), (-44, 27, 10, "tall"), (-11, 40, 10, "birch"), (13, 36, 9, "round"),
                             (41, 8, 9, "tall"), (42, -13, 8.5, "round"), (4, -44, 9, "round"), (-26, -42, 9.5, "tall")):
        tree(b, tx, ty, hh, rg.u(2.4, 3.3), kind, seed=int(tx * 5 + ty * 3 + 61))


# =========================================================================== 127538 Hannakins Farm Community Centre
def hannakins_farm(b):
    rg = b.rng(7)
    b.plane("Tarmac", b.o, .028, .028)
    # L-shaped grey flat-roofed community centre
    main = (2.0, 11.0, 15.0, 17.0, 10.0)
    fs = simple_block(b, "CreamWall", "Charcoal", *main, 5.35, flat=True, cop="Frame")
    south = (-2.0, -15.0, 10.5, 25.0, 8.0)
    fs2 = simple_block(b, "CreamWall", "Charcoal", *south, 5.25, flat=True, cop="Frame")
    # bright white pitched skylight at the centre of the main roof
    px, py = main[0], main[1]
    b.obox("SainsRoof", px, py, 9.4, 5.6, 10.0, 5.4, 5.75)
    b.gable("SainsRoof", "SainsRoof", px, py, 8.8, 5.0, 10.0, 5.72, 1.75, ov=.15)
    # roof units & vents
    for lx, ly in ((-4.5, 5.5), (4.5, 5.5), (-4.5, -5.5), (4.5, -5.5)):
        c, s = math.cos(math.radians(10)), math.sin(math.radians(10))
        b.obox("Grey", px + lx * c - ly * s, py + lx * s + ly * c, 2.2, 1.5, 10.0, 5.4, 5.9)
    b.obox("Skylight", px, py - 6.6 * math.cos(math.radians(10)) + 2.8 * math.sin(math.radians(10)), 4.6, 1.0, 10.0, 5.42, 5.6) if False else None
    # windows and doors
    win_rows(fs["E"], 4, 1.8, 1.15, 2.6, m=1.5, v=2, h=0, glass="ShopGlass")
    win_rows(fs["N"], 4, 1.7, 1.15, 2.6, m=1.8, v=2, h=0, glass="ShopGlass")
    win_rows(fs2["W"], 5, 1.5, 1.15, 2.6, m=1.6, v=2, h=0, glass="ShopGlass")
    # main entrance on south face of the main wing
    Sf = fs["S"]
    Sf.rect("ShopGlass", 2.6, 12.4, .1, 2.55, 0, .07)
    for xx in (2.5, 5.7, 6.9, 8.1, 9.3, 10.5, 12.35):
        Sf.rect("DarkFrame", xx, xx + .16, 0, 2.65, 0, .13)
    Sf.rect("DarkFrame", 6.65, 9.25, 0, 2.6, 0, .15)
    Sf.rect("ShopGlass", 6.8, 9.1, .1, 2.45, 0, .18)
    Sf.rect("Frame", 7.9, 8.0, .1, 2.4, 0, .2)
    Sf.rect("TescoBlue", 1.4, Sf.len - 1.4, 2.72, 3.55, 0, .17)
    sign_fit(Sf, Sf.len / 2, 3.14, .44, "HANNAKINS FARM COMMUNITY CENTRE", "White", .2, w=Sf.len - 3.4)
    Sf.awning(4.6, 11.2, "Charcoal", z=2.68, out=1.5, drop=.18)
    # south wing lower flat-roof extension / entrance
    ws = fs2["W"]
    ws.rect("TescoBlue", 4.0, ws.len - 4.0, 2.9, 3.45, 0, .13)
    sign_fit(ws, ws.len / 2, 3.17, .32, "COMMUNITY HALL", "White", .16, w=ws.len - 8.5)
    ws.rect("ShopGlass", 7.0, ws.len - 6.0, .35, 2.45, 0, .06)
    # paviours / path and parking N/E outside
    b.path([(-6, -27), (-7, -8), (-4, 1), (2, 6), (6, 18), (9, 28), (20, 29)], 2.2, "Path", .065)
    b.plane("Tarmac", rect_pts(26.0, 21.0, 19.0, 16.0, 12.0), .036, .03)
    car_bays(b, 26.0, 21.0, 16.0, 14.0, 12.0, 5, rows=2, bay=3.2, deep=4.8, aisle=1.6)
    c, s = math.cos(math.radians(12)), math.sin(math.radians(12))
    for lx, ly in ((-4.8, -5.2), (-1.6, -5.2), (1.6, -5.2), (-4.8, 5.2), (1.6, 5.2)):
        car(b, 26 + lx * c - ly * s, 21 + lx * s + ly * c, 12 + (180 if ly > 0 else 0), seed=int(lx * 5 + ly * 3 + 81))
    # water ring outside NE (from tile data) with reeds
    for q in b.waters(minw=2.0, pad=1.0, inside=False):
        b.plane("Water", q, .07, .035, top="Water")
        # reeds along edge
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        for i in range(18):
            x = rg.u(min(xs), max(xs)); y = rg.u(min(ys), max(ys))
            if inpoly(x, y, q):
                b.obox("Reed", x, y, rg.u(.4, .8), rg.u(.4, .8), rg.u(0, 90), .05, rg.u(.7, 1.3))
    # 3G pitch + courts + playground SW outside the outline
    b.plane("GrassLight", rect_pts(-39.0, -19.0, 48.0, 44.0, 14.0), .028, .025)
    sports_pitch(b, -41.0, -13.0, 38.0, 25.0, 14.0, mat="Pitch3G", line="PitchLine", z=.065)
    # two courts south-west
    for x, y in ((-30.0, -42.5), (-19.5, -45.0)):
        tennis_court(b, x, y, 10.0, 17.0, 12.0, mat="CourtBlue", line="Line", z=.056)
    # playground
    px, py = -21.0, -24.0
    b.plane("RubberGreen", rect_pts(px, py, 14.0, 10.0, 12.0), .06, .03)
    # custom play area: tower plus swings
    b.plane("Rubber", rect_pts(px - 3.4, py + 1.2, 5.2, 4.6, 12.0), .062, .03)
    for lx in (-1.5, 1.5):
        for ly in (-1.3, 1.3):
            c, s = math.cos(math.radians(12)), math.sin(math.radians(12))
            b.obox("Timber", px - 3.0 + lx * c - ly * s, py + 1.0 + lx * s + ly * c, .18, .18, 12.0, .05, 2.9)
    b.obox("PlayRed", px - 3.0, py + 1.0, 3.2, 2.7, 12.0, 2.7, 2.9)
    b.obox("PlayYellow", px - 3.0, py + 1.0, 2.6, 2.2, 12.0, 1.2, 1.5)
    # swing frame
    sx, sy = px + 3.4, py - 1.8
    c, s = math.cos(math.radians(12)), math.sin(math.radians(12))
    for lx in (-2.2, 2.2):
        for ly in (-.9, .9):
            b.obox("Frame", sx + lx * c - ly * s, sy + lx * s + ly * c, .12, .12, 12.0, .04, 2.6)
    b.obox("Frame", sx, sy, 4.8, .14, 12.0, 2.55, 2.7)
    for off in (-1.0, 1.0):
        px2, py2 = sx + off * c, sy + off * s
        b.obox("DarkFrame", px2, py2, .08, .08, 12.0, 1.1, 2.55)
        b.obox("PlayBlue", px2, py2, .8, .45, 12.0, 1.08, 1.18)
    b.plane("SandPit", rect_pts(px + 2.6, py + 2.8, 3.2, 2.4, 12.0), .065, .028)
    # trees, hedges and lamps
    for tx, ty, hh, kind in ((-15, 27, 9, "round"), (12, 27, 10, "tall"), (-13, -7, 8.5, "birch"), (10, -10, 9, "round"),
                             (20, -25, 10, "round"), (-29, 3, 9.5, "round"), (-55, -30, 10, "tall"), (-52, 2, 9, "round"),
                             (38, 5, 9, "birch"), (34, 35, 10, "round"), (-10, -35, 9, "round")):
        tree(b, tx, ty, hh, rg.u(2.4, 3.4), kind, seed=int(tx * 3 + ty * 5 + 71))
    hedge(b, [(-9, 22), (-6, 28), (2, 28)], 1.1, 1.7, seed=3)
    hedge(b, [(-52, 6), (-56, -5), (-52, -17)], 1.1, 1.8, seed=6)
    for px, py in ((7, 2), (-8, -2), (19, 20)):
        lamp(b, px, py, 4.8)
        bin_(b, px + 1.3, py)


# =========================================================================== 134358 Kindred Mayflower Nursery
def mayflower_nursery(b):
    rg = b.rng(8)
    b.plane("Tarmac", b.o, .028, .028)
    deg, cx, cy = -38.0, -1.0, -1.0
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def LP(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    w, d = 30.0, 10.2
    # long main range: cream walls, grey slate roof with cross-gables
    q = rect_pts(cx, cy, w, d, deg)
    b.mass("CreamWall", q, 0, 4.55)
    b.roof_x(cx, cy, w + .6, d + .6, deg, 4.55, 2.25, "Slate", "CreamWall", hl=0, hr=0, ov=.35)
    # ridge tiles
    b.obox("Frame", cx, cy, w + .2, .24, deg, 6.78, 6.9)
    # three projecting cross-gabled bays on the garden (SE) side: local -Y? use +Y for main visible SE side
    for lx in (-10.0, -1.0, 8.0):
        bx, by = LP(lx, 2.4)
        bw, bd = 5.4, 8.6
        b.mass("CreamWall", rect_pts(bx, by, bw, bd, deg), 0, 4.4)
        b.gable("Slate", "CreamWall", bx, by, bw, bd, deg, 4.4, 2.35, ov=.32)
        gf = b.faces(bx, by, bw, bd, deg)["N"]
        gf.rect("Frame", .45, gf.len - .45, 3.35, 3.52, 0, .07)
        gf.win(gf.len / 2, 1.15, .95, 2.45, frame="Frame", glass="ShopGlass", v=2, h=1, sill="Stone")
        # play-room doors: bright nursery colours
        gf.rect("PlayYellow", 1.15, 2.05, .1, 2.05, 0, .09)
        gf.win(3.95, 1.15, .95, 2.45, frame="Frame", glass="ShopGlass", v=2, h=1, sill="Stone")
    # main long roof dormers/skylights
    for lx in (-12.5, -5.5, 3.5, 12.5):
        px, py = LP(lx, 2.0)
        b.obox("Skylight", px, py, 2.0, 1.0, deg, 5.5, 5.68)
    # windows along the long garden facade and the other side
    Fmain = b.faces(cx, cy, w, d, deg)["N"]
    J = Fmain.offset(0.0) if hasattr(Fmain, "offset") else Fmain
    # use a front plane just proud of the wall
    F1 = b.face(Fmain.q(0, .03), Fmain.q(Fmain.len, .03))
    for lx in (-13.0, -6.0, 3.0, 11.5, 14.0):
        pass
    # direct facade rects in s coordinates: windows between cross-gables
    for ss in (1.8, 6.2, 12.8, 17.8, 22.0, 27.8):
        Fmain.win(ss, 1.3, 1.15, 2.75, frame="Frame", glass="ShopGlass", v=2, h=1, sill="Stone", head="Stone")
    # entrance canopy and sign at the SE end of the range
    ex, ey = LP(w / 2 - 1.2, 3.4)
    b.obox("Timber", ex, ey, 4.2, 2.4, deg, 2.9, 3.08, "Timber")
    for lx in (-1.7, 1.7):
        px, py = LP(w / 2 - 1.2 + lx, 4.2)
        b.obox("Timber", px, py, .16, .16, deg, .03, 2.95)
    Sg = b.faces(cx, cy, w, d, deg)["E"]
    Sg.rect("ShopGlass", 1.9, 6.3, .15, 2.55, 0, .07)
    Sg.rect("DarkFrame", 3.8, 4.4, 0, 2.6, 0, .12)
    Sg.rect("TescoBlue", 2.0, 6.2, 3.02, 3.54, 0, .14)
    sign_fit(Sg, 4.1, 3.28, .3, "KINDRED MAYFLOWER", "White", .18, w=3.9)
    # garden to the SE: rubber play surface, play tower, slide, playhouse, mud kitchen and sandpit
    gx, gy = LP(13.0, 12.0)
    b.plane("GrassLight", rect_pts(gx, gy, 25.0, 17.0, deg), .034, .03)
    px, py = LP(12.8, 11.8)
    b.plane("RubberGreen", rect_pts(px, py, 14.0, 9.0, deg), .06, .035)
    play_tower(b, *LP(11.4, 12.2), deg)
    # wooden playhouse / mud kitchen
    hx, hy = LP(17.4, 10.6)
    b.mass("Timber", rect_pts(hx, hy, 3.4, 3.0, deg), .06, 2.2)
    b.gable("PlayRed", "Timber", hx, hy, 3.6, 3.2, deg, 2.2, 1.15, ov=.28)
    hf = b.faces(hx, hy, 3.4, 3.0, deg)["N"]
    hf.rect("PlayYellow", .45, 1.2, .2, 1.75, 0, .08)
    hf.rect("DarkFrame", 1.55, 2.85, .95, 1.75, 0, .07)
    for i, (lx, ly) in enumerate(((9.2, 14.8), (13.8, 15.4))):
        bx, by = LP(lx, ly)
        b.plane("SandPit", rect_pts(bx, by, 3.0, 2.2, deg), .065, .03)
        b.obox("Timber", bx, by, 3.3, 2.5, deg, .04, .24, "Timber") if False else None
    # low picket fence, planting beds, benches
    fence(b, [LP(5.5, 9.0), LP(20.5, 9.0), LP(20.5, 15.0)], h=.8, mat="Timber", post_every=2.4)
    flowerbed(b, *LP(7.0, 15.2), 4.0, 1.2, deg, cols=("FlowerYellow", "FlowerPink", "FlowerPurple", "FlowerWhite"), z=.065, rng=rg, n=18)
    flowerbed(b, *LP(3.2, 10.4), 2.8, 1.0, deg, cols=("FlowerRed", "FlowerYellow", "FlowerPurple"), z=.065, rng=rg, n=14)
    for lx, ly in ((7.4, 10.0), (16.4, 15.4)):
        bx, by = LP(lx, ly)
        bench(b, bx, by, deg + 180)
    # trees around garden edge
    for lx, ly, hh, kind in ((-4.0, 11.0, 8, "round"), (3.0, 17.0, 9, "tall"), (21.0, 9.0, 9, "birch"),
                             (19.5, 18.5, 8, "round"), (11.0, 21.0, 9.5, "tall"), (-16.0, 7.0, 8, "round"),
                             (-16.0, -7.0, 9, "birch"), (5.0, -9.0, 8.5, "round")):
        px, py = LP(lx, ly)
        tree(b, px, py, hh, rg.u(2.3, 3.1), kind, seed=int(lx * 5 + ly * 3 + 81))
    # neighbouring white townhouses outside the plot
    for nx, ny, nw, nd, ndeg, nh in ((-30.0, -18.0, 25.0, 8.5, -38.0, 6.9), (26.0, 14.0, 23.0, 8.5, -38.0, 6.9), (18.0, -27.0, 22.0, 8.5, -38.0, 6.9)):
        nq = rect_pts(nx, ny, nw, nd, ndeg)
        b.mass("White", nq, 0, nh)
        b.roof_x(nx, ny, nw + .4, nd + .4, ndeg, nh, 1.9, "Slate", "White", hl=0, hr=0, ov=.3)
        nf = b.faces(nx, ny, nw, nd, ndeg)["N"]
        for i in range(max(3, int(nw / 3.3))):
            xx = 1.8 + (nw - 3.6) * i / max(1, int(nw / 3.3) - 1) if nw > 7 else nw / 2
            nf.win(xx, 1.1, 1.1, 2.5, frame="Frame", glass="Glass", v=2, h=0, sill="Stone")
            nf.win(xx, 1.1, 3.9, 5.3, frame="Frame", glass="Glass", v=2, h=0, sill="Stone")
        for i in range(3):
            dx = nx + (i - 1) * 3.0
            b.obox("Red", dx, ny, .6, .6, ndeg, nh + .8, nh + 2.4)


# =========================================================================== 47498 Mayflower Service Station warehouse
def mayflower_service_station(b):
    rg = b.rng(9)
    deg = 10.9
    cx, cy, w, d = 0.0, 0.0, 17.0, 68.2
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def LP(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    # apron and yard tarmac
    b.plane("Tarmac", b.o, .035, .03)
    # main warehouse walls and multi-ridge roof (three bays with ridges along the long axis)
    b.mass("Cladding", rect_pts(cx, cy, w, d, deg), 0, 5.8)
    # dark south end cladding band and livery band
    fs = b.faces(cx, cy, w, d, deg)
    for key in ("S", "N"):
        fs[key].rect("Charcoal", 0, fs[key].len, 0, 5.8, 0, .08)
    for key in ("E", "W"):
        g = fs[key]
        g.rect("RoofBlue", 0, g.len, 4.65, 5.25, 0, .07)
        # loading doors and high strip glazing
        for i in range(7):
            ss = 4.0 + i * 9.4
            g.rect("DarkFrame", ss, ss + 3.4, 0, 3.8, 0, .1)
            for k in range(1, 4):
                g.rect("Frame", ss + k * .85 - .04, ss + k * .85 + .04, .05, 3.75, 0, .14)
            g.rect("ShopGlass", ss + 4.4, ss + 6.6, 3.6, 4.25, 0, .07)
            g.rect("Frame", ss + 5.48, ss + 5.56, 3.6, 4.25, 0, .1)
    for i in range(3):
        lx = (i - 1) * 5.65
        bx, by = LP(lx, 0.0)
        q = rect_pts(bx, by, 5.65, d + .5, deg)
        b.gable("ZincLight", "Cladding", bx, by, 5.65, d + .5, deg, 5.78, 1.35, ov=.14)
        # strip roof-lights along both slopes of each bay
        for off in (-1.55, 1.55):
            for j in range(9):
                ly = -28.5 + j * 7.1
                px, py = LP(lx + off, ly)
                b.obox("Skylight", px, py, 1.05, 3.0, deg, 6.37, 6.47)
    # eaves gutter trims
    for lx in (-8.55, 8.55):
        px, py = LP(lx, 0.0)
        b.obox("Frame", px, py, .18, d + .8, deg, 5.7, 5.92)
    # south end office / entrance annex
    sx, sy = LP(-1.0, -35.0)
    b.obox("CreamWall", sx, sy, 8.0, 4.4, deg, 0, 4.1, "Charcoal")
    b.ring("Frame", rect_pts(sx, sy, 8.0, 4.4, deg), -.06, .18, 4.1, 4.32)
    ef = b.faces(sx, sy, 8.0, 4.4, deg)["S"]
    ef.rect("TescoBlue", .5, 7.5, 2.75, 3.4, 0, .14)
    sign_fit(ef, 4.0, 3.08, .34, "MAYFLOWER", "White", .18, w=6.2)
    ef.rect("ShopGlass", 1.1, 3.4, .2, 2.45, 0, .07)
    ef.rect("ShopGlass", 4.6, 6.9, .2, 2.45, 0, .07)
    ef.rect("DarkFrame", 3.7, 4.3, 0, 2.5, 0, .13)
    ef.awning(3.5, 4.5, "TescoBlue", z=2.65, out=1.2, drop=.2)
    # trailer / loading yard markings and parked cars at south and west
    b.plane("Tarmac", rect_pts(2.0, -43.0, 27.0, 12.0, 8.0), .04, .03)
    car_bays(b, 3.0, -43.5, 24.0, 10.0, 8.0, 8, rows=2, bay=3.0, deep=4.5, aisle=1.0)
    c2, s2 = math.cos(math.radians(8)), math.sin(math.radians(8))
    for lx, ly in ((-8.0, -2.5), (-4.6, -2.5), (2.0, -2.5), (8.0, -2.5), (-6.4, 2.6), (1.8, 2.6), (7.0, 2.6)):
        car(b, 3.0 + lx * c2 - ly * s2, -43.5 + lx * s2 + ly * c2, 8.0 + (180 if ly > 0 else 0), seed=int(lx * 3 + ly * 7 + 91))
    for lx, ly in ((-11.5, 15.0), (-11.8, 6.0), (-11.0, -8.0), (11.8, -16.0), (-11.4, 25.0)):
        px, py = LP(lx, ly)
        car(b, px, py, deg + 90, seed=int(lx * 5 + ly + 51))
    # trailer boxes by loading bays west side
    for ly in (-12.0, 6.0, 22.0):
        px, py = LP(-12.6, ly)
        b.obox("White", px, py, 2.5, 8.5, deg + 90, .65, 3.0)
        b.obox("Frame", px, py, 2.2, 8.0, deg + 90, .25, .68)
    # trees/hedge at west boundary and north end
    for lx, ly, hh, kind in ((-12.8, 31.0, 8, "round"), (-12.5, -27.0, 8.5, "birch"), (12.5, 15.0, 7.5, "round"),
                             (13.0, 30.0, 8.5, "tall"), (10.0, -38.0, 9, "round"), (-12.8, -3.0, 7.5, "tall")):
        px, py = LP(lx, ly)
        tree(b, px, py, hh, rg.u(2.0, 2.8), kind, seed=int(lx * 3 + ly * 5 + 95))
    hedge(b, [LP(-13.4, -18.0), LP(-13.8, 8.0), LP(-13.0, 34.0)], .9, 1.4, seed=7)
    for px, py in (-10.0, -41.0), (14.0, -40.0):
        lamp(b, px, py, 5.5)


# =========================================================================== 47460 Players Lounge / PureGym
def players_lounge(b):
    rg = b.rng(10)
    b.plane("Tarmac", b.o, .03, .03)
    # long grey ridged industrial shed, NNE-SSW
    deg = 17.0
    cx, cy = 3.0, 7.0
    w, d = 17.5, 35.0
    q = rect_pts(cx, cy, w, d, deg)
    b.mass("Cladding", q, 0, 6.2)
    b.gable("ZincLight", "Cladding", cx, cy, w + .4, d + .5, deg, 6.2, 2.7, ov=.32)
    fs = b.faces(cx, cy, w, d, deg)
    for key in ("E", "W", "N", "S"):
        g = fs[key]
        for i in range(1, int(6.2 / .5)):
            z = i * .52
            g.rect("Frame", 0, g.len, z, z + .045, 0, .055)
        g.rect("Charcoal", 0, g.len, 5.35, 6.2, 0, .07)
    # roof skylights and vents along the ridge
    for i in range(7):
        ly = -13.5 + i * 4.5
        px = cx - 2.5 * math.sin(math.radians(deg))
        py = cy + ly * math.cos(math.radians(deg)) - 2.5 * math.cos(math.radians(deg)) * 0  # adjusted below
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        px = cx + (-2.5) * c - ly * s
        py = cy + (-2.5) * s + ly * c
        b.obox("Skylight", px, py, 1.0, 2.1, deg, 7.45, 7.58)
    # lower flat-roof extension SW
    ex, ey = -7.0, -17.5
    b.obox("Cladding", ex, ey, 11.0, 11.0, deg, 0, 3.7, "Charcoal")
    b.ring("Frame", rect_pts(ex, ey, 11.0, 11.0, deg), -.06, .2, 3.7, 3.9)
    # loading shutter on shed south end
    Sg = fs["S"]
    Sg.rect("DarkFrame", 4.2, 8.4, 0, 4.1, 0, .12)
    for k in range(1, 8):
        Sg.rect("Grey", 4.25, 8.35, k * .5, k * .5 + .06, 0, .14)
    # PureGym frontage on Radford Way (SW edge of plot): build a two-storey facade block
    P0, P1 = (-21.4, -6.6), (-15.6, -19.2)
    F = b.face(P0, P1)
    W = F.len
    # gym volume behind the facade clipped to the plot
    F.mass("Cladding", 0, W, None, 7.2, 7.2, 0, "Charcoal")
    # flat roof trim
    b.ring("Frame", F.quad(0, W, -0.05, 7.25), -.05, .2, 7.2, 7.42)
    # cladding panel lines
    for i in range(1, int(W / 1.45)):
        xx = i * W / int(W / 1.45)
        F.rect("Frame", xx - .025, xx + .025, .05, 7.1, 0, .065)
    # ground floor gym glazing with dark frames
    F.rect("ShopGlass", .55, W - .55, .3, 2.95, 0, .07)
    for xx in (.45, W - .65, W * .38, W * .62):
        F.rect("PgymDark", xx, xx + .16, 0, 3.05, 0, .13)
    for i in range(1, 6):
        xx = .55 + (W - 1.1) * i / 6
        F.rect("PgymDark", xx - .045, xx + .045, .3, 2.95, 0, .11)
    # automatic doors
    F.rect("PgymDark", W * .44, W * .56, 0, 2.8, 0, .14)
    F.rect("ShopGlass", W * .447, W * .495, .05, 2.68, 0, .16)
    F.rect("ShopGlass", W * .505, W * .553, .05, 2.68, 0, .16)
    F.rect("Frame", W * .497, W * .503, .05, 2.7, 0, .18)
    # upper storey glazing band
    for i in range(3):
        a = 1.1 + i * (W - 2.2) / 3
        F.rect("ShopGlass", a + .15, a + (W - 2.2) / 3 - .15, 3.8, 5.2, 0, .07)
        F.rect("PgymDark", a, a + (W - 2.2) / 3, 3.65, 3.8, 0, .11)
        F.rect("PgymDark", a, a + (W - 2.2) / 3, 5.2, 5.34, 0, .11)
    # overhanging upper deck with yellow / black hazard beam on posts
    F.awning(0.1, W - 0.1, "PgymDark", z=3.42, out=1.55, drop=.1)
    F.rect("PgymYellow", 0.0, W, 3.05, 3.32, 0, 1.55)
    for i in range(int(W / 1.1)):
        a = i * 1.1
        F.rect("PgymDark", a, min(W, a + .55), 3.08, 3.30, 0, 1.58)
    for xx in (1.2, W - 1.4):
        # posts from the ground to the deck
        px0, py0 = F.q(xx, 1.35)
        b.obox("PgymDark", px0, py0, .22, .22, math.degrees(math.atan2(F.a.y, F.a.x)), 0.03, 3.08)
        b.obox("PgymYellow", px0, py0, .26, .26, math.degrees(math.atan2(F.a.y, F.a.x)), .06, .4)
    # vertical navy banners with white PUREGYM letters, and yellow graphic panel
    for bx in (2.25, W - 3.15):
        bw = 1.9
        F.rect("PgymDark", bx, bx + bw, 3.55, 6.8, 0, .18)
        # individual letters stacked vertically
        letters = "PUREGYM"
        for i, ch in enumerate(letters):
            zc = 6.4 - i * .43
            sign_fit(F, bx + bw / 2, zc, .36, ch, "White", .22, w=.62)
        # yellow graphic wedge under letters
        F.rect("PgymYellow", bx + .28, bx + bw - .28, 3.72, 4.02, 0, .21)
        F.rect("PgymDark", bx + .55, bx + .85, 3.72, 4.02, 0, .23)
    # small PUREGYM sign over the entrance
    F.rect("PgymYellow", W * .36, W * .64, 3.78, 4.42, 0, .2)
    sign_fit(F, W * .5, 4.1, .36, "PUREGYM", "PgymDark", .24, w=W * .25)
    # side fascia with logo along the deck edge near the door
    F.rect("PgymDark", W * .28, W * .40, 3.05, 3.32, 0, 1.57)
    F.rect("PgymYellow", W * .285, W * .31, 3.08, 3.30, 0, 1.6)
    # shared car park: extra bays east/south of the plot
    b.plane("Tarmac", rect_pts(10.0, -33.0, 30.0, 12.0, 14.0), .04, .03)
    car_bays(b, 10.0, -33.0, 27.0, 10.5, 14.0, 8, rows=2, bay=3.0, deep=4.7, aisle=1.2)
    c, s = math.cos(math.radians(14)), math.sin(math.radians(14))
    for lx, ly in ((-9.2, -2.5), (-5.8, -2.5), (-.8, -2.5), (5.2, -2.5), (8.8, -2.5), (-7.6, 2.5), (3.6, 2.5), (7.2, 2.5)):
        car(b, 10 + lx * c - ly * s, -33 + lx * s + ly * c, 14 + (180 if ly > 0 else 0), seed=int(lx * 7 + ly * 3 + 101))
    # side entrance / bins / lamps / trees
    b.plane("TarmacLight", rect_pts(-18.0, -27.0, 10.0, 14.0, 14.0), .04, .03)
    for tx, ty, hh, kind in ((-21.0, 8.0, 9, "round"), (-22.5, 19.0, 8.5, "tall"), (-15.0, 25.0, 9, "birch"),
                             (15.0, 26.0, 8.5, "round"), (20.0, 1.0, 8, "tall"), (18.0, -22.0, 9, "round"),
                             (-17.0, -36.0, 8.5, "birch"), (26.0, -28.0, 8.5, "round")):
        tree(b, tx, ty, hh, rg.u(2.4, 3.3), kind, seed=int(tx * 3 + ty * 5 + 111))
    hedge(b, [(-20.5, 10.5), (-22.0, 20.0), (-17.0, 27.0)], 1.0, 1.6, seed=4)
    for px, py in ((-10.0, -27.0), (4.0, -26.0), (19.0, -30.0)):
        lamp(b, px, py, 5.2)
    for px, py in ((-13.0, -22.0), (14.0, -24.0)):
        bin_(b, px, py)


# =========================================================================== 48855 The Chantry Centre
def chantry_centre(b):
    rg = b.rng(11)
    b.plane("Tarmac", b.o, .03, .03)
    # main hall: pale grey/silver ridged metal roof, brick walls, rotated with the diamond plot
    deg = -40.0
    cx, cy, w, d = 0.5, 0.5, 21.5, 14.5
    q = rect_pts(cx, cy, w, d, deg)
    # check fit: shrink footprint to stay inside the diamond
    w, d = 19.5, 13.0
    q = rect_pts(cx, cy, w, d, deg)
    b.mass("Red", q, 0, 5.1)
    b.gable("ZincLight", "Red", cx, cy, w + .45, d + .55, deg, 5.1, 2.55, ov=.32)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def LP(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    # roof ribs / standing seams
    for i in range(13):
        lx = -w / 2 + .5 + i * (w - 1.0) / 12
        for ly in (-d / 2 - .2, d / 2 + .2):
            px, py = LP(lx, ly)
            b.obox("Frame", px, py, .08, 8.2, deg, 6.32, 6.44) if False else None
    # ridge
    b.obox("Frame", cx, cy, w + .2, .24, deg, 7.62, 7.78)
    fs = b.faces(cx, cy, w, d, deg)
    # brick band, tall arched-like windows and entrance on the SW front (S face)
    F = fs["S"]
    F.rect("Stone", 0, F.len, .0, .55, 0, .06)
    F.rect("Stone", 0, F.len, 4.42, 4.64, 0, .08)
    for xx in (2.6, 4.7, 12.8, 14.9):
        F.win(xx, 1.45, 1.25, 3.65, frame="Stone", glass="ShopGlass", v=2, h=2, sill="Stone", head="Stone")
    # main glazed entrance
    F.rect("ShopGlass", 6.7, 10.45, .15, 2.8, 0, .07)
    for xx in (6.6, 8.05, 8.57, 9.1, 10.35):
        F.rect("Stone", xx, xx + .16, 0, 2.9, 0, .13)
    F.rect("DarkFrame", 8.02, 8.57, 0, 2.8, 0, .15)
    F.rect("DarkFrame", 9.1, 9.65, 0, 2.8, 0, .15)
    F.rect("ShopGlass", 8.1, 8.52, .08, 2.68, 0, .18)
    F.rect("ShopGlass", 9.18, 9.6, .08, 2.68, 0, .18)
    # entrance sign panel on a small gabled porch
    px, py = LP(0.0, -d / 2 - .55)
    b.gable("ZincLight", "Red", px, py, 5.2, 1.7, deg, 3.0, 1.05, ov=.22)
    b.rect("Red", 0, 1, 0, 1, 0, .0) if False else None
    F.rect("TescoBlue", 6.5, 10.7, 3.04, 3.62, 0, .16)
    sign_fit(F, 8.6, 3.33, .33, "THE CHANTRY CENTRE", "White", .19, w=3.95)
    # side windows
    for key in ("E", "W", "N"):
        g = fs[key]
        win_rows(g, 3, 1.5, 1.35, 3.2, m=1.7, v=2, h=1, frame="Stone", glass="ShopGlass", sill="Stone", head="Stone")
    # porch posts and paving in front (south-west)
    for lx in (-2.2, 2.2):
        px, py = LP(lx, -d / 2 - 1.45)
        b.obox("Timber", px, py, .16, .16, deg, .03, 2.85)
    # forecourt paving and a few benches / planters
    b.plane("Path", rect_pts(1.5, -10.5, 22.0, 9.0, deg), .045, .03)
    for lx in (-4.6, 4.6):
        px, py = LP(lx, -d / 2 - 2.0)
        bench(b, px, py, deg + 180)
        px2, py2 = LP(lx + 1.4, -d / 2 - 2.3)
        b.obox("Stone", px2, py2, 1.2, 1.2, deg, .04, .62, "Stone")
        b.obox("Soil", px2, py2, 1.0, 1.0, deg, .62, .68, "Soil")
        tree(b, px2, py2, 1.2, .5, "shrub", seed=int(lx * 7 + 5))
    # neighbour: pale-roofed church / centre building to the west (outside plot)
    nx, ny, nw, nd, ndeg = -24.0, 1.0, 20.0, 9.0, deg
    nq = rect_pts(nx, ny, nw, nd, ndeg)
    b.mass("White", nq, 0, 5.7)
    b.roof_x(nx, ny, nw + .5, nd + .5, ndeg, 5.7, 2.6, "ZincLight", "White", hl=0, hr=0, ov=.35)
    # modern white render with tall dark glazing strip on its SE face
    nf = b.faces(nx, ny, nw, nd, ndeg)["S"]
    nf.rect("ShopGlass", nf.len - 5.0, nf.len - 3.1, .3, 5.1, 0, .08)
    nf.rect("DarkFrame", nf.len - 5.08, nf.len - 3.02, 0, 5.3, 0, .11)
    for k in range(1, 4):
        xx = nf.len - 5.0 + k * 1.9 / 4
        nf.rect("Frame", xx - .04, xx + .04, .3, 5.1, 0, .13)
    for xx in (2.5, 6.0, 9.5, 13.0):
        nf.win(xx, 1.3, 1.3, 3.9, frame="Frame", glass="Glass", v=2, h=1, sill="Stone")
    # small stone cross / finial on the front gable of the neighbour
    px, py = nx + (-ndeg and 0), ny
    c2, s2 = math.cos(math.radians(ndeg)), math.sin(math.radians(ndeg))
    px = nx + 0.0
    py = ny
    b.obox("White", px, py, .16, .16, ndeg, 8.37, 9.7)
    b.obox("White", px, py, .7, .15, ndeg, 9.0, 9.15)
    # trees and planting around
    for tx, ty, hh, kind in ((-12.0, 11.0, 9, "round"), (9.0, 13.0, 8.5, "birch"), (14.5, 4.5, 8.5, "round"),
                             (9.0, -11.0, 8, "tall"), (-12.5, -9.5, 9, "birch"), (-24.0, 15.0, 10, "round"),
                             (-33.0, -10.0, 9, "tall"), (17.0, -11.0, 8, "round")):
        tree(b, tx, ty, hh, rg.u(2.4, 3.3), kind, seed=int(tx * 3 + ty * 5 + 121))
    flowerbed(b, *LP(-4.8, -d / 2 - 3.0), 2.4, 1.0, deg, cols=("FlowerPurple", "FlowerWhite", "FlowerYellow"), z=.05, rng=rg, n=12)
    flowerbed(b, *LP(4.6, -d / 2 - 3.0), 2.4, 1.0, deg, cols=("FlowerRed", "FlowerPink", "FlowerWhite"), z=.05, rng=rg, n=12)
    lamp(b, *LP(-7.2, -d / 2 - 2.8), 4.4)
    lamp(b, *LP(7.2, -d / 2 - 2.8), 4.4)
    bin_(b, *LP(6.3, -d / 2 - 1.65))


BUILDERS = {
    47788: swimming_pool, 48728: billericay_school, 134405: mayflower_high, 44465: town_fc,
    43480: cricket_club, 43563: tennis_club, 127538: hannakins_farm, 134358: mayflower_nursery,
    47498: mayflower_service_station, 47460: players_lounge, 48855: chantry_centre,
}
