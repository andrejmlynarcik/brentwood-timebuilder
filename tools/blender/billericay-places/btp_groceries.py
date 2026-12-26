"""Billericay outlying shops / groceries: ALDI, Sainsbury's Local, Tesco Express, Co-op Food,
Premier Queens Park, Premier Greens Farm Lane, One Stop and Cafe in the Park."""
import math
from btp_core import *
from btp_core import rf, rw2


def shopfront(f, s0, s1, fascia, text_words=(), z=2.55, top=3.42, door_frac=0.5, frame="DarkFrame",
              glass="ShopGlass", riser="Red", d=.16, mull=2.2, posters=None, seed=1):
    """Ground-floor shopfront on a Front between s0 and s1 with fascia and optional lettering."""
    rg = Rng(int(seed) * 97 + int(abs(s0 * 13 + s1 * 7)) + 5)
    W = s1 - s0
    c = s0 + W * door_frac
    f.rect(glass, s0 + .15, s1 - .15, .28, z, 0, .05)
    # stall riser and plinth
    f.rect(riser, s0, s1, 0, .32, 0, .10)
    if posters is None:
        posters = 2
    for i in range(posters):
        pw = rg.u(.45, .8)
        px = rg.u(s0 + .5, s1 - .5)
        if abs(px - c) < 1.1:
            continue
        pc = rg.pick(("White", "PlayYellow", "RedSign", "FlowerBlue", "PlayRed", "White"))
        f.rect(pc, px - pw / 2, px + pw / 2, rg.u(.55, .8), rg.u(1.6, 2.1), 0, .065)
    for xx in (s0, s1 - .16):
        f.rect(frame, xx, xx + .16, 0, z, 0, d + .02)
    # mullions
    n = max(2, int(W / mull))
    for i in range(1, n):
        x = s0 + W * i / n
        if abs(x - c) < .85:
            continue
        f.rect(frame, x - .05, x + .05, .28, z, 0, .10)
    # door
    f.rect(frame, c - .68, c + .68, 0, z, 0, d)
    f.rect(glass, c - .55, c + .55, .08, z - .14, 0, d + .045)
    f.rect(frame, c - .035, c + .035, .08, z - .14, 0, d + .07)
    f.rect("Frame", c - .45, c + .45, 1.02, 1.1, 0, d + .08)
    # fascia
    f.rect(fascia, s0, s1, z, top, 0, d)
    for wd, col, hh, cx, mt in text_words:
        sign_fit(f, s0 + cx * W, (z + top) / 2, hh * (top - z), wd, mt or col, d + .04)
    # thin cornice above the fascia
    f.rect("Stone", s0 - .04, s1 + .04, top, top + .09, 0, d + .06)


# --------------------------------------------------------------------------- 48077 ALDI
def aldi(b):
    rg = b.rng(1)
    deg, w, d = 44.8, 43.5, 27.0
    cx, cy = 0.2, -0.3
    # forecourt tarmac inside the plot
    b.plane("Tarmac", b.o, .025, .025)
    q = rect_pts(cx, cy, w, d, deg)
    b.mass("Orange", q, 0, 5.6)
    fs = b.faces(cx, cy, w, d, deg)
    F = fs["S"]
    # hipped roof with a short flat top
    F.hip(0, w, 0, d, 5.6, 8.85, "AldiRoof", over=.65, inset=11.75)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def LP(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    # roof lantern pyramids and plant
    for lx in (-9.2, -4.6, 0.0, 4.6, 9.2):
        px, py = LP(lx, 13.4)
        pyramid(b, "SlateBlue", px, py, 3.1, 1.05, deg, 8.85)
    for lx, ly in ((-6.0, 12.0), (5.5, 12.6), (8.5, 15.2), (-4.0, 15.0)):
        px, py = LP(lx, ly)
        b.obox("Grey", px, py, 1.5, 1.1, deg, 8.55, 9.45, "Grey")
    # brick banding
    for z0, z1 in ((.0, .5), (3.5, 3.75), (5.25, 5.5)):
        F.rect("CreamBrick", 0, w, z0, z1, 0, .055)
    for key in ("E", "W"):
        g = fs[key]
        for z0, z1 in ((0, .5), (3.5, 3.75), (5.25, 5.5)):
            g.rect("CreamBrick", 0, g.len, z0, z1, 0, .055)
    g = fs["N"]
    for z0, z1 in ((0, .5), (3.5, 3.75), (5.25, 5.5)):
        g.rect("CreamBrick", 0, g.len, z0, z1, 0, .055)
    # front: glazing either side of the entrance and the big sign
    mid = w / 2
    for a, bb in ((2.4, mid - 6.6), (mid + 6.6, w - 2.4)):
        F.rect("ShopGlass", a, bb, .95, 3.25, 0, .06)
        F.rect("DarkFrame", a, bb, .95, 1.02, 0, .10); F.rect("DarkFrame", a, bb, 3.18, 3.25, 0, .10)
        F.rect("DarkFrame", a, a + .07, .95, 3.25, 0, .10); F.rect("DarkFrame", bb - .07, bb, .95, 3.25, 0, .10)
        n = 4
        for i in range(1, n):
            x = a + (bb - a) * i / n
            F.rect("DarkFrame", x - .045, x + .045, .95, 3.25, 0, .10)
        F.rect("Frame", a, bb, 2.10, 2.16, 0, .10)
    # entrance glazing
    F.rect("ShopGlass", mid - 6.1, mid + 6.1, .15, 3.45, 0, .06)
    for xx in (mid - 6.1, mid - 2.1, mid + 2.1, mid + 6.1):
        F.rect("DarkFrame", xx - .07, xx + .07, 0, 3.5, 0, .12)
    F.rect("DarkFrame", mid - 6.1, mid + 6.1, 3.4, 3.5, 0, .12)
    F.rect("DarkFrame", mid - .05, mid + .05, .1, 3.45, 0, .12)
    F.rect("Frame", mid - 1.9, mid - 1.25, 1.0, 1.07, 0, .13); F.rect("Frame", mid + 1.25, mid + 1.9, 1.0, 1.07, 0, .13)
    # sign band: navy with orange stripes and white ALDI lettering
    for z0, z1, mat in ((3.82, 4.10, "AldiOrange"), (4.10, 5.02, "AldiNavy"), (5.02, 5.30, "AldiOrange")):
        F.rect(mat, mid - 7.6, mid + 7.6, z0, z1, 0, .16)
    sign_fit(F, mid, 4.56, 1.02, "ALDI", "White", .24, w=4.6)
    # small graffiti-stripe motif left of the word (ALDI stripes)
    for i, mat in enumerate(("AldiBlue", "AldiOrange", "AldiBlue", "AldiOrange")):
        F.rect(mat, mid - 6.9 + i * .28, mid - 6.9 + i * .28 + .17, 4.28, 4.84, 0, .19)
    # building name on the west side
    g = fs["W"]
    sign_fit(g, g.len * .5, 4.4, .62, "ALDI", "White", .1, w=3.4)
    # car park to the NW (outside the plot)
    px, py = LP(0.0, 33.0)
    fr = b.faces(px, py, 48.0, 26.0, deg)["S"]
    park_bays(fr, 1.5, 46.5, 1.0, rows=2, deep=5.0, aisle=8.0, bay=2.6)
    for s_, k_ in ((6.0, 3.4), (12.0, 3.4), (21.0, 3.4), (30.0, 3.4), (40.0, 3.4), (9.0, 16.0), (26.0, 16.0), (35.0, 16.0)):
        x, y = fr.q(s_, k_)
        car(b, x, y, deg + (180 if k_ > 10 else 0), seed=int(s_ + k_))
    # trolley shelter
    tx, ty = fr.q(42.0, 21.0)
    b.obox("Cladding", tx, ty, 3.6, 1.8, deg, 2.2, 2.3, "Cladding")
    for ox in (-1.6, 1.6):
        px2, py2 = tx + ox * c, ty + ox * s
        b.obox("DarkFrame", px2, py2, .1, .1, deg, .04, 2.25)
    # a few trees round the car park and the SE road edge
    for lx, ly, hh in ((-25.5, 31.0, 8.5), (25.0, 33.0, 9.0), (-6.0, 47.0, 8.0), (15.0, 47.5, 9.0)):
        tx, ty = LP(lx, ly)
        tree(b, tx, ty, hh, rg.u(2.6, 3.3), "round", seed=int(lx * 3 + 100))
    # grass verge west of plot and a shrub near the entrance
    b.plane("Grass", rect_pts(*LP(-36.0, 10.0), 13.0, 38.0, deg), .03, .02)
    for lx, ly in ((-31.0, -2.0), (-31.5, 9.0), (-32.0, 20.0), (-31.0, 30.0)):
        tx, ty = LP(lx, ly)
        tree(b, tx, ty, rg.u(6.5, 8.5), rg.u(2.2, 2.8), "round", seed=int(lx * 7 + ly * 3 + 5))


# --------------------------------------------------------------------------- 45351 Sainsbury's Local
def sainsburys_local(b):
    rg = b.rng(2)
    deg, w, d = 46.5, 16.0, 13.4
    cx, cy = -0.2, -0.2
    b.plane("Tarmac", b.o, .025, .025)
    q = rect_pts(cx, cy, w, d, deg)
    b.mass("Orange", q, 0, 3.45)
    fs = b.faces(cx, cy, w, d, deg)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def LP(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    # pale standing-seam barrel roof
    n = 6
    x0, x1 = -w / 2 - .45, w / 2 + .45
    prof = []
    for i in range(n + 1):
        t = i / n
        ly = -d / 2 - .45 + (d + .9) * t
        lz = 3.45 + 1.55 * math.sin(math.pi * t) ** .9
        prof.append((ly, lz))
    A = [(*LP(x0, ly), lz) for ly, lz in prof]
    Bq = [(*LP(x1, ly), lz) for ly, lz in prof]
    b.loft("SainsRoof", A, Bq)
    # roof ribs across the barrel
    for lx in [(-w / 2 + .8) + i * (w - 1.6) / 11 for i in range(12)]:
        for i in range(n):
            (ya, za), (yb, zb) = prof[i], prof[i + 1]
            ymid, zmid = (ya + yb) / 2, (za + zb) / 2
            px, py = LP(lx, ymid)
            b.obox("Frame", px, py, .07, math.hypot(yb - ya, zb - za), deg, zmid + .015, zmid + .06)
    # ridge cap
    rx, ry = LP(0, 0)
    b.obox("Frame", rx, ry, w + .7, .26, deg, 4.93, 5.02)
    # roof light
    sx, sy = LP(-1.0, 4.2)
    b.obox("Skylight", sx, sy, 2.4, 1.1, deg, 4.48, 4.56)
    # NE facing shop front (local +X)
    F = fs["E"]
    W = d
    F.rect("ShopGlass", .5, W - .5, .32, 2.58, 0, .05)
    for xx in (0.0, .42, W - .42, W):
        F.rect("DarkFrame", max(0, xx - .08) if xx < 1 else xx - .08, (xx + .08) if xx < 1 else min(W, xx + .08), 0, 2.62, 0, .11)
    for i in range(1, 8):
        xx = .5 + (W - 1.0) * i / 8
        F.rect("DarkFrame", xx - .04, xx + .04, .32, 2.58, 0, .09)
    F.rect("DarkFrame", 2.1, 3.1, 0, 2.62, 0, .10)
    F.rect("ShopGlass", 2.17, 3.03, .06, 2.5, 0, .14)
    F.rect("Frame", 2.42, 2.5, .9, 1.5, 0, .16)
    for a, bb, col in ((5.4, 6.0, "White"), (7.6, 8.1, "PlayYellow"), (10.2, 10.75, "RedSign")):
        F.rect(col, a, bb, .75, 1.45, 0, .065)
    # orange fascia wrapping the store
    F.rect("SainsOrange", 0, W, 2.62, 3.45, 0, .14)
    sign_fit(F, W * .52, 3.03, .42, "Sainsbury's Local", "White", .21, w=11.0)
    for key in ("S", "N"):
        fs[key].rect("SainsOrange", 0, fs[key].len, 2.62, 3.45, 0, .10)
    for key in ("S", "N"):
        g = fs[key]
        for xx in (2.8, 9.0, 13.0):
            frame_win(g, xx, 1.7, 1.05, 2.35, "DarkFrame", "ShopGlass", v=2)
    # car park NE of the plot (outside) and a brick neighbour with a blue pyramid roof NW (outside)
    px, py = LP(21.5, 2.0)
    fr = b.faces(px, py, 22.0, 17.0, deg)["S"]
    park_bays(fr, .8, 21.2, .8, rows=2, deep=4.7, aisle=5.4, bay=2.5)
    for s_, k_ in ((4.0, 3.2), (9.0, 3.2), (14.0, 3.2), (19.0, 3.2), (6.5, 13.0), (16.5, 13.0)):
        x, y = fr.q(s_, k_)
        car(b, x, y, deg + (180 if k_ > 9 else 0), seed=int(s_ * 3 + k_))
    # blue pyramid -- adjacent building to NW
    nx, ny = LP(-1.0, 13.5)
    b.obox("BrownBrick", nx, ny, 11.0, 9.0, deg, 0, 5.2, "Slate")
    b.roof_x(nx, ny, 11.0, 9.0, deg, 5.2, 2.4, "Slate", "BrownBrick", 1, 1, .3)
    pyramid(b, "SkyBlue", nx, ny, 3.6, 2.1, deg, 7.0)
    # planters and a tree near the entrance
    tx, ty = LP(14.5, 10.5)
    tree(b, tx, ty, 7.0, 2.3, "round", seed=44)
    for lx, ly in ((8.8, 1.2), (-8.8, 1.2), (-7.5, 13.5)):
        tx, ty = fr.q(lx + 10, ly + 6)
        tree(b, tx, ty, rg.u(5.5, 7.0), rg.u(1.8, 2.3), "shrub", seed=int(lx * 13 + 7))


def frame_win(f, s, w, z0, z1, frame="Frame", glass="Glass", v=1, hb=0):
    f.win(s, w, z0, z1, frame=frame, glass=glass, v=v, h=hb, sill="Stone")


# --------------------------------------------------------------------------- 51549 Tesco Express
def tesco_express(b):
    rg = b.rng(3)
    deg, w, d = 27.7, 11.2, 13.6
    cx, cy = -0.05, 0.15
    b.plane("Tarmac", b.o, .025, .025)
    q = rect_pts(cx, cy, w, d, deg)
    b.mass("Red", q, 0, 3.3)
    fs = b.faces(cx, cy, w, d, deg)
    F = fs["S"]
    # dark grey gabled roof, ridge running front to back
    b.gable("Slate", "Red", cx, cy, w + .3, d + .3, deg, 3.3, 2.05, ov=.22)
    # gable face brick triangle is the roof loft end faces already 'Red' (wall)
    # front shopfront
    shopfront(F, .25, w - .25, "TescoBlue", z=2.5, top=3.24, door_frac=.72, riser="Red", seed=5)
    # Tesco lettering on the blue fascia
    sign_fit(F, w * .40, 2.87, .50, "TESCO", "White", .20, w=3.7)
    sign_fit(F, w * .75, 2.80, .36, "express", "White", .20, w=2.9)
    for i, xx in enumerate((1.35, 2.2, 5.9)):
        F.rect("TescoRed" if i == 0 else "White", xx, xx + .34, 2.6, 2.72, 0, .21)
    # white/blue banding on the side walls
    for key in ("E", "W"):
        g = fs[key]
        g.rect("TescoBlue", 0, g.len, 2.5, 3.24, 0, .08)
        g.win(g.len * .5, 2.2, 1.15, 2.25, frame="DarkFrame", glass="ShopGlass", v=2, sill="Stone")
    # car park in front (S/SE, outside plot)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    px, py = cx + 1.0 * c - (-13.5) * s, cy + 1.0 * s + (-13.5) * c
    fr = b.faces(px, py, 14.0, 9.0, deg)["S"]
    park_bays(fr, .6, 13.4, .8, rows=1, deep=4.6, aisle=2.0, bay=2.4)
    for s_ in (2.6, 5.4, 8.2):
        x, y = fr.q(s_, 3.0)
        car(b, x, y, deg, seed=int(s_ * 7))
    # a tree and bin beside the parking
    tx, ty = fr.q(-2.2, 5.5)
    tree(b, tx, ty, 6.5, 2.1, "round", seed=31)
    bin_(b, fr.q(13.0, 2.0)[0], fr.q(13.0, 2.0)[1], "DarkFrame")


# --------------------------------------------------------------------------- 134239 Co-op Food
def coop_food(b):
    rg = b.rng(4)
    b.plane("Tarmac", b.o, .025, .025)
    F = b.front(9, 0)  # long SE edge, facing the road
    W, K = F.len, 12.6
    F.mass("Red", None, None, None, K, 4.05, 0, "Slate")
    rw2.roof(F, 0, W, 0, K, 4.05, 6.35, "Slate", "Red", 1, 1, ov=.4)
    # front shopfront as three glazed bays + central entrance
    mid = W / 2
    F.rect("ShopGlass", .8, W - .8, .32, 2.9, 0, .05)
    for xx in (.65, W - .8):
        F.rect("DarkFrame", xx, xx + .15, 0, 2.95, 0, .17)
    for i in range(1, 10):
        xx = .8 + (W - 1.6) * i / 10
        F.rect("DarkFrame", xx - .05, xx + .05, .32, 2.9, 0, .11)
    for xx in (mid - 1.9, mid + 1.9):
        F.rect("DarkFrame", xx - .08, xx + .08, 0, 2.95, 0, .17)
    F.rect("ShopGlass", mid - 1.8, mid + 1.8, .06, 2.8, 0, .14)
    F.rect("DarkFrame", mid - .045, mid + .045, .06, 2.8, 0, .16)
    F.rect("Frame", mid - 1.3, mid - .65, .95, 1.03, 0, .19); F.rect("Frame", mid + .65, mid + 1.3, .95, 1.03, 0, .19)
    F.rect("Red", 0, W, 0, .34, 0, .10)
    for a, bb, col in ((3.4, 4.0, "White"), (5.1, 5.7, "PlayYellow"), (19.0, 19.65, "White"), (21.0, 21.6, "FlowerBlue")):
        F.rect(col, a, bb, .75, 1.5, 0, .065)
    # Co-op teal fascia
    F.rect("CoopTeal", .1, W - .1, 3.0, 3.98, 0, .15)
    F.rect("CoopBlue", .1, W - .1, 2.92, 3.0, 0, .13)
    # clover-ish emblem: white disc with teal centre
    ex, ez = 6.6, 3.49
    F.poly("White", [(ex + .38 * math.cos(a), ez + .38 * math.sin(a)) for a in (i * math.pi / 6 for i in range(12))], .15, .20)
    F.poly("CoopTeal", [(ex + .23 * math.cos(a), ez + .23 * math.sin(a)) for a in (i * math.pi / 6 for i in range(12))], .20, .225)
    sign_fit(F, 10.4, 3.5, .62, "Co-op", "White", .225, w=4.8)
    sign_fit(F, 15.6, 3.46, .50, "Food", "White", .225, w=2.7)
    # side windows
    for key, s0, s1 in (("W", 3.0, 9.6),):
        g = F.side(0, 0, K, False)
        g.win(g.len * .5, 1.7, 1.35, 2.45, frame="DarkFrame", glass="ShopGlass", v=2, sill="Stone")
    # parking in front / NW of the store inside the outline
    n = park_bays(F, 5.0, W - 5.0, 13.6, rows=1, deep=4.8, aisle=3.5, bay=2.6)
    for s_ in (7.5, 10.2, 15.6, 20.5):
        x, y = F.q(s_, 16.2)
        car(b, x, y, -math.degrees(math.atan2(-F.n.y, -F.n.x)) + 90 + 180, seed=int(s_ * 5))
    # hedges / trees around the outside
    for tx, ty, hh in ((-15.0, -13.0, 8.0), (-17.5, -9.0, 7.0), (9.0, -13.5, 8.5), (15.0, -11.0, 7.5), (19.5, 12.0, 9.0)):
        tree(b, tx, ty, hh, rg.u(2.3, 3.1), "round", seed=int(tx * 3 + ty * 5 + 9))
    hedge(b, [(-18.0, -20.0), (-6.0, -21.0), (6.0, -19.0)], 1.1, 1.5, seed=4)
    bin_(b, F.q(W - 2.0, 13.0)[0], F.q(W - 2.0, 13.0)[1], "DarkFrame")


# --------------------------------------------------------------------------- 48071 Premier Queens Park Store
def premier_queens_park(b):
    rg = b.rng(5)
    deg, w, d = -7.5, 16.6, 13.2
    cx, cy = 0.0, 0.0
    q = rect_pts(cx, cy, w, d, deg)
    b.plane("Tarmac", b.o, .025, .025)
    b.mass("Red", q, 0, 3.9, roof="Roof")
    b.ring("Stone", q, -.10, .24, 3.9, 4.18)
    b.ring("Stone", q, -.15, .29, 4.18, 4.28)
    fs = b.faces(cx, cy, w, d, deg)
    F = fs["S"]
    # shopfront
    shopfront(F, .3, w - .3, "PremYellow", z=2.68, top=3.62, door_frac=.78, riser="Red", seed=6, posters=4)
    F.rect("Red", .3, w - .3, 0, .40, 0, .13)
    # Premier purple block at the left
    F.rect("PremPurple", .32, 3.55, 2.70, 3.60, 0, .205)
    sign_fit(F, 1.94, 3.15, .54, "Premier", "PremYellow", .24, w=2.75)
    # store name in purple on the yellow fascia
    sign_fit(F, 10.15, 3.15, .37, "Queens Park Store", "PremPurple", .205, w=10.6)
    # side brickwork banding and a side window
    for key in ("E", "W"):
        g = fs[key]
        g.rect("CreamBrick", 0, g.len, 3.62, 3.80, 0, .06)
    g = fs["E"]
    g.win(g.len * .5, 2.4, 1.45, 2.6, frame="DarkFrame", glass="ShopGlass", v=2, sill="Stone")
    # pavement strip out front
    b.plane("TarmacLight", rect_pts(0.0, -9.4, 25.0, 5.0, deg), .03, .025)
    # red brick planters
    for s_, ww in ((3.2, 2.8), (8.4, 2.6), (12.4, 2.2)):
        px, py = F.q(s_, -1.55)
        b.obox("Red", px, py, ww, .72, deg, .03, .58, "Red")
        b.obox("Soil", px, py, ww - .16, .56, deg, .58, .64, "Soil")
        for j in range(5):
            ox = rg.u(-ww / 2 + .3, ww / 2 - .3)
            qx, qy = F.q(s_ + ox, -1.55)
            col = rg.pick(("FlowerRed", "FlowerPink", "FlowerYellow", "FlowerWhite", "FlowerPurple"))
            b.obox(col, qx, qy, .34, .34, deg, .64, .64 + rg.u(.25, .45), col)
        tree(b, px, py, 1.25, .48, "shrub", seed=int(s_ * 9))
    # low brick wall planter at the far right of the frontage
    px, py = F.q(w + 1.2, -1.7)
    b.obox("Red", px, py, 1.2, 2.0, deg, .03, .9, "Stone")
    # neighbour two-storey shop block to the west (outside plot)
    nx, ny = -18.2, 0.8
    nq = rect_pts(nx, ny, 15.5, 12.0, deg)
    b.mass("Buff", nq, 0, 6.2, roof="Roof")
    b.ring("Stone", nq, -.08, .2, 6.2, 6.42)
    nf = b.faces(nx, ny, 15.5, 12.0, deg)["S"]
    shopfront(nf, .4, nf.len - .4, "BrownSign", z=2.72, top=3.6, door_frac=.3, riser="Brown", seed=11, posters=2)
    for xx in (2.6, 7.6, 12.6):
        nf.win(xx, 1.2, 4.25, 5.5, frame="Frame", glass="Glass", v=1, h=1, sill="Stone")
    # trees and greenery behind / beside the parade
    for tx, ty, hh in ((-12.0, 12.0, 8.0), (-2.0, 14.8, 8.5), (7.0, 13.5, 7.5), (16.0, 9.0, 8.0), (18.0, -2.0, 6.5)):
        tree(b, tx, ty, hh, rg.u(2.3, 3.0), "round", seed=int(tx * 3 + ty * 5 + 1))
    hedge(b, [(-13.0, 11.0), (-4.5, 15.5)], .9, 1.3, seed=8)
    bin_(b, F.q(w + .4, -1.5)[0], F.q(w + .4, -1.5)[1], "DarkFrame")


# --------------------------------------------------------------------------- 51691 Premier Greens Farm Lane
def premier_greens_farm(b):
    rg = b.rng(6)
    deg = 71.2  # ridge along WNW-ESE
    cx, cy, w, d = -1.6, 0.1, 12.4, 21.0
    # ground
    b.plane("Tarmac", b.o, .025, .025)
    # walls: clipped to the actual plot outline
    for p in b.clip(rect_pts(cx, cy, w - .5, d - .6, deg)):
        b.mass("Red", p, 0, 3.05)
        b.mass("CreamWall", p, 3.05, 5.55)
    # pitched clay-tile roof, ridge along local Y
    b.gable("Tile", "CreamWall", cx, cy, w + .55, d + .55, deg, 5.55, 2.75, ov=.28)
    # roof shading strips and chimney
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def LP(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    for lx in (-4.5, -1.5, 1.5, 4.5):
        b.obox("Ridge", *LP(lx, 0), .10, d - .2, deg, 6.6 + (2.75 - abs(lx) * .4), 6.75 + (2.75 - abs(lx) * .4), "Ridge") if False else None
    px, py = LP(-2.6, 5.5)
    b.obox("Red", px, py, .8, .9, deg, 6.6, 8.8, "Red")
    b.obox("Stone", px, py, .95, 1.05, deg, 8.8, 8.96, "Stone")
    for ox in (-.22, .22):
        b.obox("Pot", px + ox * c, py + ox * s, .22, .22, deg, 8.96, 9.3, "Pot")
    # street-facing long side: W face of the oriented building
    fs = b.faces(cx, cy, w - .5, d - .6, deg)
    F = fs["W"]
    W = F.len
    # lower shopfront (left 2/3) and a second dark green shopfront
    shopfront(F, .5, 11.6, "PremYellow", z=2.55, top=3.25, door_frac=.43, riser="Red", seed=7, posters=3)
    F.rect("PremPurple", .55, 3.55, 2.57, 3.23, 0, .21)
    sign_fit(F, 2.05, 2.9, .46, "Premier", "PremYellow", .25, w=2.6)
    sign_fit(F, 7.9, 2.92, .30, "Greens Farm Lane", "PremPurple", .21, w=6.6)
    shopfront(F, 12.0, W - .5, "BottleGreen", z=2.55, top=3.25, door_frac=.3, riser="Red", seed=8, posters=2)
    sign_fit(F, 16.6, 2.92, .34, "STORE", "White", .21, w=3.2)
    # upper windows (white sashes) and string course
    F.rect("CreamBrick", 0, W, 3.25, 3.45, 0, .06)
    for xx in (2.6, 7.2, 12.0, 16.6):
        F.win(xx, 1.15, 3.95, 5.05, frame="Frame", glass="Glass", v=1, h=1, sill="Stone")
    # small forecourt out front with a car and bin
    F2 = F
    px, py = F2.q(6.0, -3.8)
    b.plane("Tarmac", rect_pts(px, py, 17.0, 5.5, math.degrees(math.atan2(F.a.y, F.a.x))), .03, .025)
    car(b, F2.q(3.0, -3.2)[0], F2.q(3.0, -3.2)[1], math.degrees(math.atan2(F.a.y, F.a.x)) + 90, seed=7)
    bin_(b, F2.q(10.2, -1.6)[0], F2.q(10.2, -1.6)[1], "DarkFrame")
    # neighbour funeral home north of the plot (outside)
    px, py = LP(-2.0, 16.0)
    b.obox("Cream", px, py, 15.0, 9.0, deg, 0, 5.6, "Slate")
    b.roof_x(px, py, 15.0, 9.0, deg, 5.6, 2.3, "Slate", "Cream", 0, 0, .3)
    # trees opposite/around
    for tx, ty, hh in ((-16.0, -10.0, 8.5), (-19.0, -3.0, 7.0), (13.5, -10.0, 8.0), (16.5, 7.5, 9.0), (10.0, 16.5, 8.0)):
        tree(b, tx, ty, hh, rg.u(2.4, 3.2), "round", seed=int(tx * 5 + ty * 3 + 2))


# --------------------------------------------------------------------------- 50758 One Stop
def one_stop(b):
    rg = b.rng(7)
    b.plane("Tarmac", b.o, .025, .025)
    F = b.front(0, 1)  # NE facing frontage along the green
    W, K = F.len, 10.6
    F.mass("Red", None, None, None, K, 5.75, 0, "Roof")
    rw2.roof(F, 0, W, 0, K, 5.75, 7.95, "Slate", "Red", 0, 0, ov=.32)
    # units along the parade
    bounds = [(.25, 5.0), (5.2, 15.9), (16.1, 21.4), (21.6, 26.6), (26.8, W - .25)]
    mats = ("BottleGreen", "OneStopBlue", "BrownSign", "DarkGreen", "Maroon")
    for i, ((a, bb), fm) in enumerate(zip(bounds, mats)):
        if i == 1:
            shopfront(F, a, bb, fm, z=2.62, top=3.5, door_frac=.70, riser="Red", seed=20, posters=4)
            sign_fit(F, a + (bb - a) * .40, 3.07, .56, "One Stop", "White", .21, w=5.6)
            # small yellow/red accent
            F.rect("PlayYellow", a + (bb - a) * .76, a + (bb - a) * .90, 2.78, 2.94, 0, .205)
        else:
            shopfront(F, a, bb, fm, z=2.62, top=3.5, door_frac=.36 if i % 2 else .68, riser="Red", seed=30 + i, posters=2)
    # first-floor sashes above the shops
    for i in range(5):
        a, bb = bounds[i]
        for t in (.3, .7):
            F.win(a + (bb - a) * t, 1.15, 3.88, 5.12, frame="Frame", glass="Glass", v=1, h=1, sill="Stone")
    F.rect("Stone", 0, W, 3.5, 3.66, 0, .08)
    F.rect("Stone", 0, W, 5.64, 5.76, 0, .07)
    # white flat-roofed wing at the SW end (inside the outline)
    for p in b.clip(rect_pts(-11.5, 1.2, 16.5, 8.0, -42)):
        b.mass("PaleRender", p, 0, 6.25, roof="ZincLight")
    for p in b.clip(rect_pts(-11.5, 1.2, 17.0, 8.5, -42)):
        b.ring("Frame", p, -.02, .16, 6.25, 6.42)
    # forecourt parking in the remaining SE part of the plot
    fr = b.faces(2.5, -7.2, 19.0, 9.0, 35.6)["S"]
    park_bays(fr, 1.0, 18.0, 1.0, rows=1, deep=4.7, aisle=2.0, bay=2.5)
    for s_ in (3.3, 6.0, 8.7, 14.0):
        x, y = fr.q(s_, 3.3)
        car(b, x, y, 35.6, seed=int(s_ * 9))
    b.ring("Stone", rect_pts(2.5, -7.2, 19.4, 9.4, 35.6), -.25, .1, .0, .12) if False else None
    # green outside to the NE: grass, path, trees, benches, lamps
    b.plane("GrassLight", rect_pts(30.0, 19.0, 46.0, 34.0, 125.6), .03, .025)
    pe = 0.813 * 0.9 + 0.583 * 0.9
    ex, ey = F.q(W / 2, -1.0)
    # path running parallel to the frontage
    nx, ny = F.n.x, F.n.y
    a = (F.q(4.0, 0)[0] - nx * 3.0, F.q(4.0, 0)[1] - ny * 3.0)
    bb = (F.q(W - 3.0, 0)[0] - nx * 3.0, F.q(W - 3.0, 0)[1] - ny * 3.0)
    b.path([a, bb], 2.0, "Path", .06)
    S_pts = []
    for i in range(5):
        g = Rng(77 + i)
        px = 22.0 + g.u(-6, 14) + i * 2.0
        py = 15.0 + g.u(-2, 16) + i * 2.0
        S_pts.append((px, py))
    for i, (tx, ty) in enumerate(S_pts):
        tree(b, tx, ty, rg.u(8.0, 12.0), rg.u(3.0, 4.2), rg.pick(("round", "tall", "birch")), seed=int(tx * 3 + ty + 11))
    for s_ in (7.0, 21.0):
        px, py = F.q(s_, -2.4)
        bench(b, px, py, math.degrees(math.atan2(F.a.y, F.a.x)) + 180)
    lamp(b, F.q(15.5, -2.2)[0], F.q(15.5, -2.2)[1], 4.4)
    bin_(b, F.q(18.0, -2.0)[0], F.q(18.0, -2.0)[1], "DarkFrame")


# --------------------------------------------------------------------------- 47829 Cafe in the Park
def cafe_in_park(b):
    rg = b.rng(8)
    deg = 45.0
    cx, cy = 0.0, 0.0
    w, d = 11.4, 9.2
    b.plane("Path", b.o, .025, .025)
    # building: timber/cream walls, dark shallow hipped roof with wide eaves
    q = rect_pts(cx, cy, w, d, deg)
    b.mass("Timber", q, 0, 3.35)
    b.mass("CreamWall", q, .0, .9)
    fs = b.faces(cx, cy, w, d, deg)
    F = fs["S"]
    F.hip(0, w, 0, d, 3.35, 5.35, "CafeRoof", over=1.0, inset=(9.2 + 2.0) / 2 - .55)
    # glazed front facing SW/SE
    for key in ("S", "W"):
        g = fs[key]
        W = g.len
        g.rect("ShopGlass", .7, W - .7, .95, 2.75, 0, .05)
        for xx in (.65, W - .72):
            g.rect("DarkFrame", xx, xx + .1, .9, 2.8, 0, .11)
        for i in range(1, 6):
            xx = .7 + (W - 1.4) * i / 6
            g.rect("DarkFrame", xx - .04, xx + .04, .95, 2.75, 0, .09)
        g.rect("Timber", 0, W, 0, .92, 0, .08)
        g.rect("Timber", 0, W, 2.75, 3.36, 0, .07)
    # entrance door on the S face
    ds = w * .5
    F.rect("DarkFrame", ds - .75, ds + .75, 0, 2.45, 0, .10)
    F.rect("ShopGlass", ds - .62, ds + .62, .08, 2.32, 0, .13)
    F.rect("Timber", ds - .04, ds + .04, .08, 2.32, 0, .15)
    sign_fit(F, w * .5, 3.06, .34, "CAFE IN THE PARK", "White", .115, w=8.2)
    # hanging sign bracket on the corner
    # terrace with picnic tables, benches, lights and planters under the eave
    for i in range(4):
        px, py = F.q(w * (.18 + .21 * i), -2.3)
        picnic(b, px, py, math.degrees(math.atan2(F.a.y, F.a.x)))
    for i in range(2):
        px, py = fs["W"].q(d * (.3 + .4 * i), -2.2)
        picnic(b, px, py, math.degrees(math.atan2(fs["W"].a.y, fs["W"].a.x)))
    for i in range(4):
        px, py = F.q(w * (.12 + .25 * i), -1.05)
        obox_planter = b.obox("Timber", px, py, 1.5, .42, deg, .03, .52, "Timber")
        b.obox("Soil", px, py, 1.3, .3, deg, .52, .57, "Soil")
        for j in range(3):
            ox = rg.u(-.5, .5)
            qx, qy = F.q(w * (.12 + .25 * i) + ox, -1.05)
            col = rg.pick(("FlowerRed", "FlowerPink", "FlowerYellow", "FlowerWhite", "FlowerPurple"))
            b.obox(col, qx, qy, .26, .26, .0, .57, .57 + rg.u(.22, .4), col)
    lamp(b, F.q(w * .5, -1.0)[0], F.q(w * .5, -1.0)[1], 3.0)
    # trees and shrubs around the cafe (outside the tiny plot)
    for tx, ty, hh in ((-12.0, 4.0, 9.0), (-11.0, -5.0, 8.0), (-2.0, -13.0, 9.5), (8.0, -11.0, 8.0), (12.0, 2.0, 9.0), (3.0, 12.0, 10.0), (-5.0, 11.0, 8.5)):
        tree(b, tx, ty, hh, rg.u(2.8, 3.8), "round", seed=int(tx * 3 + ty * 5 + 13))
    for tx, ty in ((9.5, -7.5), (-8.5, 7.5), (-8.0, -8.5)):
        tree(b, tx, ty, rg.u(1.6, 2.2), rg.u(.7, 1.0), "shrub", seed=int(tx * 7 + ty))


BUILDERS = {
    48077: aldi, 45351: sainsburys_local, 51549: tesco_express, 134239: coop_food,
    48071: premier_queens_park, 51691: premier_greens_farm, 50758: one_stop, 47829: cafe_in_park,
}
