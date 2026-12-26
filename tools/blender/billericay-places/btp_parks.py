"""Billericay open spaces: Lake Meadows, Festival Gardens, Garden of Peace, QEII Field,
Norsey Meadow / Wood, Black Cat Meadow and the Mill Meadows reserves."""
import math
from btp_core import *
from btp_core import rf, rw2


# --------------------------------------------------------------------------- helpers
def rel_plot(b, pid):
    _, _, pl = plot_data(pid)
    return (pl["c"][0] - b.lon) * KX, (pl["c"][1] - b.lat) * KY


def water_rings(b, rg, minw=1.5, inside=True, pad=0.0, reeds=70, z=.065, shallow=True):
    rings = b.waters(minw=minw, pad=pad, inside=inside)
    for q in rings:
        b.plane("Water", q, z, .045, top="Water")
        # lighter shallows strip along some edges
        if shallow and len(q) >= 3:
            b.plane("WaterLight", q, z - .012, .03, top="WaterLight") if False else None
        if not reeds:
            continue
        P = perim(q)
        step = max(4.0, P / max(8, int(reeds * P / (P + 120.0))))
        cnt = 0
        for i in range(len(q)):
            ax, ay = q[i]
            bx, by = q[(i + 1) % len(q)]
            L = math.hypot(bx - ax, by - ay)
            if L < .2:
                continue
            n = max(1, int(L / step))
            for j in range(n):
                if cnt > reeds * 3:
                    break
                t = (j + rg.u(.15, .85)) / max(1, n)
                px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                ox, oy = rg.u(-.7, .7), rg.u(-.7, .7)
                px += ox
                py += oy
                hh = rg.u(.35, 1.0)
                col = rg.pick(("Reed", "Reed", "LeafOlive", "LeafLight"))
                b.obox(col, px, py, rg.u(.35, .8), rg.u(.35, .8), rg.u(0, 90), z - .01, z + hh)
                cnt += 1
    return rings


def scatter_trees(b, rg, n, kinds=("round", "tall", "birch"), h=(7, 12), r=(2.4, 3.8), margin=2.2,
                  shrubs=0, exclude=(), seed=0, attempt=35):
    got = b.scatter_safe(n, rg, kinds=kinds, h=h, r=r, margin=margin, exclude=exclude, seed=seed, attempt=attempt)
    if shrubs:
        b.scatter_safe(shrubs, rg, kinds=("shrub",), h=(1.6, 3.2), r=(1.5, 2.7), margin=1.6,
                       exclude=list(exclude) + [rect_pts(x, y, 1.0, 1.0, 0) for x, y, rr in got] if False else exclude,
                       seed=seed + 991, attempt=30)
    return got


def bench_path(b, pts, nbenches=3, w=2.2, mat="Path", z=.06, bin_n=1, lamp_n=1, rng=None, offset=2.0):
    b.path(pts, w, mat, z, .03)
    rg = rng or b.rng(17)
    # arc-length benches / bins / lamps along polyline
    segs = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        segs.append((ax, ay, bx, by, L))
    total = sum(s[4] for s in segs)

    def at(dist):
        d = dist % max(total, 0.1)
        for ax, ay, bx, by, L in segs:
            if d <= L:
                t = d / max(L, 1e-6)
                dx, dy = (bx - ax) / L, (by - ay) / L
                return ax + (bx - ax) * t, ay + (by - ay) * t, dx, dy
            d -= L
        ax, ay, bx, by, L = segs[-1]
        return bx, by, (bx - ax) / L, (by - ay) / L

    for i in range(nbenches):
        px, py, dx, dy = at(total * (i + .55) / (nbenches + .3))
        nx, ny = dy, -dx
        bench(b, px + nx * offset, py + ny * offset, math.degrees(math.atan2(dx, dy)) + 180)
        if i < bin_n:
            bin_(b, px - nx * offset, py - ny * offset)
    for i in range(lamp_n):
        px, py, dx, dy = at(total * (i + .25) / max(1, lamp_n))
        nx, ny = dy, -dx
        lamp(b, px + nx * (offset + .2), py + ny * (offset + .2), 4.4)


def gazebo(b, cx, cy, deg=0.0, rad=2.8, z0=.05, h=2.8, roof="Slate"):
    ring = [(cx + rad * math.cos(math.radians(deg) + i * math.pi / 4), cy + rad * math.sin(math.radians(deg) + i * math.pi / 4)) for i in range(8)]
    b.plane("Path", ring, z0 + .04, .03)
    # low plinth and posts
    b.loft("Stone", [(x, y, z0) for x, y in ring], [(x + (cx - x) * .08, y + (cy - y) * .08, z0 + .22) for x, y in ring])
    for i in range(8):
        x, y = ring[i]
        b.obox("Timber", x, y, .17, .17, deg + i * 45, z0 + .15, h)
    # eaves ring and pointed octagonal roof
    rr = [(cx + (x - cx) * 1.16, cy + (y - cy) * 1.16, h) for x, y in ring]
    b.loft("Frame", [(x, y, h - .2) for x, y, _ in rr], rr)
    b.cone(roof, rr, (cx, cy, h + 1.65))
    for i in range(8):
        a = ring[i]
        b.obox("Timber", a[0], a[1], .24, .24, deg + i * 45, z0 + .02, z0 + .52) if False else None


def stone_cross(b, x, y, deg=0.0, h=2.6, mat="Stone"):
    b.mass(mat, rect_pts(x, y, 1.1, 1.1, deg), .03, .42)
    b.mass(mat, rect_pts(x, y, .72, .72, deg), .42, .96)
    b.obox(mat, x, y, .32, .32, deg, .96, h)
    b.obox(mat, x, y, 1.15, .3, deg, h - .72, h - .38)


def wild_patch(b, rg, cx, cy, w, d, deg, n=24, cols=("FlowerYellow", "FlowerWhite", "FlowerPurple", "FlowerPink", "FlowerRed")):
    flowerbed(b, cx, cy, w, d, deg, cols=cols, z=.068, rng=rg, edge="Meadow", n=n)


# =========================================================================== 47509 Lake Meadows (29_12)
def lake_meadows_a(b):
    rg = b.rng(1)
    b.plane("GrassLight", b.o, .035, .025)
    rings = water_rings(b, rg, minw=1.5, inside=True, pad=0.0, reeds=90, z=.07)
    # lakeside walks
    cafe = rel_plot(b, 47829)
    cx, cy = cafe
    b.path([(-100, -75), (-55, -70), (cx - 12, cy - 5), (cx + 12, cy - 8), (28, -62), (68, -55), (86, -35),
            (92, -5), (90, 30), (86, 65), (76, 100), (56, 132), (30, 150)], 2.6, "Path", .07, .035)
    b.path([(18, -68), (-14, -58), (-28, -30), (-28, 5), (-22, 32)], 2.2, "Path", .07, .035)
    b.path([(cx - 4, cy + 8), (cx - 12, cy + 28), (-10, -58)], 2.0, "Path", .07, .035)
    # cafe terrace and car park (the cafe itself is its own GLB at 47829)
    b.plane("Path", rect_pts(cx, cy - 1.0, 19.0, 13.0, 35.0), .075, .035)
    for s_ in (-7.0, -2.5, 2.0, 6.5):
        px, py = cx + s_ * .82, cy - 8.5 - s_ * .57
        picnic(b, px, py, 35.0)
    ccx, ccy = cx + 13.0, cy - 10.0
    b.plane("Tarmac", rect_pts(ccx, ccy, 22.0, 12.0, 28.0), .04, .03)
    car_bays(b, ccx, ccy, 19.0, 10.0, 28.0, 7, rows=2, bay=3.0, deep=4.8, aisle=.8)
    c, s = math.cos(math.radians(28)), math.sin(math.radians(28))
    for lx, ly in ((-6.2, -2.4), (-3.1, -2.4), (2.8, -2.4), (5.8, -2.4), (-4.6, 2.4), (1.5, 2.4)):
        car(b, ccx + lx * c - ly * s, ccy + lx * s + ly * c, 28 + (180 if ly > 0 else 0), seed=int(lx * 3 + ly * 7 + 10))
    # play area south-east of the lake
    px, py = 18.0, -72.0
    b.plane("RubberGreen", rect_pts(px, py, 18.0, 12.0, 12.0), .07, .035)
    play_tower(b, px - 2.0, py + 1.0, 12.0)
    # swings and slide
    for off in (-2.0, 0.0, 2.0):
        b.obox("DarkFrame", px + 6.0 + off, py + 3.4, .08, .08, 12.0, 1.2, 2.7)
        b.obox("PlayYellow", px + 6.0 + off, py + 3.4, .8, .5, 12.0, 1.15, 1.25)
    b.obox("Frame", px + 6.0, py + 3.4, 5.2, .14, 12.0, 2.68, 2.84)
    b.plane("SandPit", rect_pts(px + 5.0, py - 3.2, 5.0, 3.4, 12.0), .072, .03)
    # benches, bins, lamps along paths
    for px, py, dg in ((78, -45, 70), (86, 0, 90), (84, 40, 90), (76, 78, 75), (52, -59, 15), (5, -61, 0),
                       (-22, -10, 170), (cx + 2, cy - 8, 35)):
        bench(b, px, py, dg)
    for px, py in ((80, -25), (86, 50), (40, -62), (cx + 13, cy - 7), (18, -68), (-25, 20)):
        bin_(b, px, py)
    for px, py in ((87, -15), (89, 20), (82, 55), (65, 112), (35, -64), (-25, -35), (-27, 22), (cx + 17, cy - 12)):
        lamp(b, px, py, 4.6)
    # flower meadow patches
    wild_patch(b, rg, -58, -30, 12, 6, 20, n=28)
    wild_patch(b, rg, 40, -50, 10, 5, -15, n=24)
    wild_patch(b, rg, -105, 20, 12, 7, 35, n=24)
    wild_patch(b, rg, 95, 60, 8, 14, 10, n=24)
    # tree scatter (dense fringe and clumps around the lake)
    scatter_trees(b, rg, 128, kinds=("round", "tall", "willow", "birch", "round"), h=(7, 13), r=(2.8, 4.3), margin=3.0, shrubs=52, seed=110, attempt=60)
    # a few extra waterside willows
    for px, py, hh in ((-28, -55, 10), (30, -52, 9.5), (78, 140, 11), (-12, 145, 10), (-90, 65, 10.5)):
        tree(b, px, py, hh, 3.8, "willow", seed=int(px + py))


# =========================================================================== 49493 Lake Meadows (30_12)
def lake_meadows_b(b):
    rg = b.rng(2)
    b.plane("GrassLight", b.o, .035, .025)
    water_rings(b, rg, minw=1.5, inside=True, pad=0.0, reeds=80, z=.07)
    # perimeter walk around the lake
    loop = [(-183, -18), (-155, -24), (-125, -20), (-90, -20), (-50, -20), (-34, 0), (-32, 25), (-45, 50),
            (-70, 68), (-105, 66), (-140, 68), (-175, 55), (-190, 20), (-183, -18)]
    b.path(loop, 2.4, "Path", .07, .035)
    b.path([(-150, -24), (-150, 62)], 1.6, "Path", .07, .035) if False else None
    # viewing deck on the north bank
    dx, dy = -112.0, 62.0
    b.plane("Timber", rect_pts(dx, dy, 12.0, 5.0, 4.0), .095, .04)
    fence(b, [(dx - 5.6, dy + 1.4), (dx - 3.0, dy + 2.6), (dx + 3.0, dy + 2.6), (dx + 5.6, dy + 1.4)], h=.9, mat="Timber", post_every=1.8, z0=.09)
    bench(b, dx - 2.2, dy - .6, 4.0)
    bench(b, dx + 2.4, dy - .6, 4.0)
    # children's play area south-east of the lake
    px, py = -36.0, -33.0
    b.plane("Rubber", rect_pts(px, py, 17.0, 11.0, 8.0), .065, .03)
    play_tower(b, px - 1.0, py, 8.0)
    b.plane("SandPit", rect_pts(px + 5.3, py + 2.6, 4.0, 3.0, 8.0), .07, .03)
    # benches, bins and lamps along the loop
    for dist in (0, .5, 1):
        pass
    for px, py, dg in ((-150, -27, 0), (-100, -24, 0), (-55, -24, 0), (-31, 15, 90), (-42, 48, 20),
                       (-82, 71, 0), (-130, 70, 0), (-181, 40, 30), (dx, dy - 3.0, 4)):
        bench(b, px, py, dg)
    for px, py in ((-170, -22), (-70, -22), (-34, 38), (-100, 70), (dx + 5.2, dy)):
        lamp(b, px, py, 4.4)
        if px in (-170, -70, -34):
            bin_(b, px + 1.2, py + .8)
    # wildflower meadow patches and scattered trees
    wild_patch(b, rg, -40, -48, 12, 6, -10, n=28)
    wild_patch(b, rg, -195, -5, 10, 8, 15, n=26)
    wild_patch(b, rg, -200, 85, 12, 6, -20, n=24)
    wild_patch(b, rg, 5, 15, 12, 8, 25, n=30)
    scatter_trees(b, rg, 140, kinds=("round", "tall", "willow", "birch"), h=(7, 13), r=(2.8, 4.3), margin=3.0, shrubs=60, seed=120, attempt=60)
    for px, py, hh in ((-140, -32, 10.5), (-70, 78, 11), (-20, 10, 9.5), (0, 45, 10), (-175, 75, 10)):
        tree(b, px, py, hh, 3.7, "willow", seed=int(px - py))


# =========================================================================== 49160 Festival Gardens
def festival_gardens(b):
    rg = b.rng(3)
    b.plane("GrassLight", b.o, .035, .025)
    # winding main path and cross path
    main = [(12.0, -22.0), (3.0, -13.0), (-4.0, -3.0), (-8.0, 7.0), (-5.0, 15.0), (2.0, 17.5)]
    cross = [(-12.0, 4.0), (-4.0, 2.0), (2.0, -3.0), (8.0, -8.0), (16.0, -10.0)]
    b.path(main, 2.2, "Path", .065, .03)
    b.path(cross, 1.8, "Path", .065, .03)
    # octagonal bandstand / gazebo at the heart of the gardens
    gazebo(b, -1.0, 4.0, deg=10.0, rad=2.7, z0=.065, h=2.85, roof="RoofGreen")
    # flower beds and rose beds
    flowerbed(b, -13.0, -2.0, 6.0, 4.0, 20.0, cols=("FlowerPink", "FlowerWhite", "FlowerYellow", "FlowerPurple"), z=.06, rng=rg, n=36)
    flowerbed(b, 8.0, 5.0, 5.5, 3.6, -25.0, cols=("FlowerRed", "FlowerPink", "FlowerYellow"), z=.06, rng=rg, n=32)
    flowerbed(b, -6.0, -10.0, 5.0, 3.0, 15.0, cols=("FlowerPurple", "FlowerBlue", "FlowerWhite"), z=.06, rng=rg, n=28)
    flowerbed(b, 15.0, -3.5, 4.5, 3.0, 35.0, cols=("FlowerYellow", "FlowerWhite", "FlowerRed"), z=.06, rng=rg, n=26)
    flowerbed(b, -18.0, 11.0, 4.5, 2.6, 45.0, cols=("FlowerBlue", "FlowerPurple", "FlowerWhite"), z=.06, rng=rg, n=24)
    # benches, bins, lamps
    for px, py, dg in ((4.5, -11.0, 60), (-6.5, -2.5, 200), (-9.5, 9.5, 110), (3.2, 12.0, 310), (11.0, -6.0, 110), (-15.0, 3.0, 70)):
        bench(b, px, py, dg)
    for px, py in ((10.5, -18.0), (-1.0, -7.0), (-9.0, 13.0)):
        bin_(b, px, py)
    for px, py in ((8.0, -14.0), (-6.5, 0.0), (-8.0, 12.5), (5.0, 3.0), (18.0, -8.0)):
        lamp(b, px, py, 4.0)
    # mature trees and understorey (avoid the building and beds)
    ex = [rect_pts(-1, 4, 6.5, 6.5, 0), rect_pts(-13, -2, 6.5, 4.5, 20), rect_pts(8, 5, 6, 4, -25),
          rect_pts(-6, -10, 5.5, 3.5, 15), rect_pts(15, -3.5, 5, 3.5, 35)]
    scatter_trees(b, rg, 17, kinds=("round", "tall", "birch", "willow", "round"), h=(7.5, 11), r=(2.1, 3.1),
                  margin=2.0, shrubs=14, exclude=ex, seed=130)
    # boundary shrubs/hedge hints along the railway side (north)
    hedge(b, [(-7.0, 20.5), (0.0, 18.6), (5.0, 16.0), (13.0, 12.0)], 1.0, 1.9, seed=7)


# =========================================================================== 48775 Garden of Peace
def garden_of_peace(b):
    rg = b.rng(4)
    b.plane("GrassLight", b.o, .035, .025)
    # cross paths
    b.path([(0, -11.4), (0, 11.4)], 2.0, "Path", .07, .035)
    b.path([(-11.4, 0), (11.4, 0)], 1.8, "Path", .07, .035)
    b.plane("Path", rect_pts(0, 0, 5.0, 5.0, 45), .072, .035)
    # perimeter low stone wall and iron railings
    z = .06
    wall_h = .72
    for (x0, y0, w, d) in ((0, 11.65, 23.3, .42), (0, -11.65, 9.2, .42), (-6.95, -11.65, 9.3, .42), (0, 0, 0, 0)):
        if w:
            b.obox("Stone", x0, y0, w, d, 0, .03, wall_h, "Stone")
            b.obox("Stone", x0, y0, w + .12, d + .12, 0, wall_h, wall_h + .12, "Stone")
    b.obox("Stone", 11.65, 0, .42, 23.3, 0, .03, wall_h, "Stone")
    b.obox("Stone", -11.65, 0, .42, 23.3, 0, .03, wall_h, "Stone")
    # iron railings on wall
    fence(b, [(-11.6, -11.5), (-11.6, 11.5), (11.6, 11.5), (11.6, -11.5), (2.0, -11.5)], h=.82, mat="DarkFrame",
          post_every=1.55, rails=(.25, .72), z0=wall_h + .1, thick=.045)
    fence(b, [(-11.6, -11.5), (-2.0, -11.5)], h=.82, mat="DarkFrame", post_every=1.55, rails=(.25, .72), z0=wall_h + .1, thick=.045)
    # gate piers and open iron gates
    for gx in (-2.1, 2.1):
        b.obox("Stone", gx, -11.65, .72, .72, 0, .03, 1.85, "Stone")
        b.obox("Stone", gx, -11.65, .86, .86, 0, 1.85, 1.99, "Stone")
        b.cone("Stone", [(gx + .34 * math.cos(a), -11.65 + .34 * math.sin(a), 1.99) for a in (i * math.pi / 3 for i in range(6))], (gx, -11.65, 2.4))
    for sgn, gx in ((-1, -1.9), (1, 1.9)):
        b.obox("DarkFrame", gx + sgn * .3, -11.15, 1.3, .08, 0, .18, 1.45) if False else None
        for o in (.25, .55):
            b.obox("DarkFrame", gx + sgn * (.15 + o * .8), -11.25, .06, o, 0, .18, 1.5)
        b.obox("DarkFrame", gx + sgn * .62, -11.25, .95, .06, 0, 1.44, 1.52)
        b.obox("DarkFrame", gx + sgn * .62, -11.25, .95, .06, 0, .2, .28)
    # gravestones: rows flanking the central path and along the east/west
    stones = []
    for row_y in (-8.2, -5.2, -1.8, 2.0, 5.2, 8.3):
        for side in (-1, 1):
            for k in range(2):
                gx = side * (3.2 + k * 2.25 + rg.u(-.25, .25))
                gy = row_y + rg.u(-.55, .55)
                if abs(gx) < 2.6 and abs(gy) < 2.6:
                    continue
                if any((gx - ax) ** 2 + (gy - ay) ** 2 < 1.8 ** 2 for ax, ay in stones):
                    continue
                stones.append((gx, gy))
                mat = rg.pick(("Stone", "Stone", "Grey", "SlateGrey"))
                ww = rg.u(.48, .72)
                hh = rg.u(.62, 1.05)
                dg = rg.u(-6, 6) + (0 if side > 0 else 0)
                b.obox(mat, gx, gy, ww, .16, dg, .03, .22 + hh)
                b.obox(mat, gx, gy - .05, ww + .08, .22, dg, .03, .20)
                if rg.ch(.35):  # rounded top cap
                    b.obox(mat, gx, gy, ww * .7, .18, dg, .22 + hh, .28 + hh)
    # a few chest tombs and a central memorial cross
    for gx, gy, dg in ((-7.8, 4.5, 8), (7.2, -6.0, -5), (8.2, 5.2, 4)):
        b.obox("Stone", gx, gy, 1.9, .9, dg, .04, .75, "Stone")
        b.obox("Stone", gx, gy, 2.08, 1.05, dg, .75, .86, "Stone")
    stone_cross(b, 0.0, 4.6, 0.0, h=3.3, mat="Stone")
    b.ring("Stone", rect_pts(0.0, 4.6, 2.2, 2.2, 0), 0, .42, .03, .3)
    # benches along the paths
    for px, py, dg in ((-1.6, -4.0, 270), (1.6, -4.0, 90), (-1.6, 6.5, 270), (1.6, 6.5, 90), (-5.0, 1.4, 0), (5.0, -1.4, 180)):
        bench(b, px, py, dg, mat="Timber", legs="DarkFrame")
    # flower beds and mature trees
    flowerbed(b, -8.9, -8.9, 3.0, 2.2, 45, cols=("FlowerWhite", "FlowerPurple", "FlowerYellow"), z=.06, rng=rg, n=20)
    flowerbed(b, 8.9, 8.9, 3.0, 2.2, 45, cols=("FlowerWhite", "FlowerPink", "FlowerPurple"), z=.06, rng=rg, n=20)
    flowerbed(b, 8.8, -8.8, 2.6, 1.8, -45, cols=("FlowerBlue", "FlowerWhite", "FlowerPurple"), z=.06, rng=rg, n=18)
    flowerbed(b, -8.8, 8.9, 2.6, 1.8, -45, cols=("FlowerYellow", "FlowerWhite", "FlowerPurple"), z=.06, rng=rg, n=18)
    for tx, ty, hh, kind in ((-8.6, -5.2, 10.5, "round"), (8.6, 4.2, 11, "tall"), (-8.7, 7.5, 9.5, "birch"),
                             (8.7, -7.8, 10, "round"), (-3.8, 9.3, 9, "tall"), (4.4, 9.6, 10, "round"), (-4.2, -9.4, 9, "birch"),
                             (4.6, -9.2, 9.5, "round")):
        tree(b, tx, ty, hh, rg.u(2.2, 3.0), kind, seed=int(tx * 3 + ty * 5 + 140))
    for tx, ty in ((-6.3, 2.8), (6.2, -3.0), (-1.4, 8.3), (2.6, -8.2)):
        tree(b, tx, ty, 1.5, .85, "shrub", seed=int(tx * 7 + ty))
    lamps_x = [(1.15, -8.5), (-1.15, 8.5), (-8.5, 1.15), (8.5, -1.15)]
    for px, py in lamps_x:
        lamp(b, px, py, 3.1, mat="DarkFrame", head="Lamp")
    for px, py in ((1.25, -10.0), (-1.25, 10.0)):
        bin_(b, px, py)


# =========================================================================== 46468 Queen Elizabeth II Field
def qeii_field(b):
    rg = b.rng(5)
    b.plane("GrassLight", b.o, .035, .025)
    # pitches and training areas
    p1 = (24.0, -8.0, 62.0, 96.0, 8.0)
    p2 = (106.0, -88.0, 48.0, 30.0, -12.0)
    p3 = (-78.0, 22.0, 44.0, 28.0, 14.0)
    for (cx, cy, w, d, dg) in (p1, p2, p3):
        b.plane("Pitch", rect_pts(cx, cy, w + 5.0, d + 5.0, dg), .05, .03)
    # worn goalmouths
    sports_pitch(b, *p1, mat="PitchDark", line="Line", z=.065, margin=2.0)
    sports_pitch(b, *p2, mat="Pitch3G", line="PitchLine", z=.065, margin=1.5)
    sports_pitch(b, *p3, mat="Pitch3G", line="PitchLine", z=.065, margin=1.5)
    # clubhouse / changing pavilion and car park
    px, py, pd = 100.0, 28.0, 6.0
    fs = b.faces(px, py, 15.0, 7.5, pd)
    b.mass("CreamBrick", rect_pts(px, py, 15.0, 7.5, pd), 0, 3.6, roof="Slate")
    b.ring("Stone", rect_pts(px, py, 15.0, 7.5, pd), -.06, .2, 3.6, 3.84)
    fs["S"].rect("TescoBlue", 2.0, 13.0, 2.72, 3.2, 0, .12)
    sign_fit(fs["S"], 7.5, 2.97, .34, "QEII FIELD PAVILION", "White", .16, w=10.0)
    for xx in (3.0, 7.5, 11.5):
        fs["S"].win(xx, 1.5, 1.15, 2.3, frame="Frame", glass="ShopGlass", v=2, h=0, sill="Stone")
    fs["S"].rect("Navy", 1.3, 2.4, 0, 2.15, 0, .09)
    fs["S"].rect("Navy", 12.6, 13.7, 0, 2.15, 0, .09)
    b.plane("Tarmac", rect_pts(px, py - 11.0, 26.0, 12.0, pd), .04, .03)
    car_bays(b, px, py - 11.0, 23.0, 10.0, pd, 8, rows=2, bay=3.0, deep=4.7, aisle=.6)
    c, s = math.cos(math.radians(pd)), math.sin(math.radians(pd))
    for lx, ly in ((-8.0, -2.3), (-5.0, -2.3), (1.0, -2.3), (7.0, -2.3), (-6.5, 2.3), (2.5, 2.3)):
        car(b, px + lx * c - ly * s, py - 11.0 + lx * s + ly * c, pd + (180 if ly > 0 else 0), seed=int(lx * 5 + ly * 7 + 150))
    # paths / mown walks linking pitches and pavilion
    b.path([(100, 20), (60, 28), (18, 42), (-24, 52), (-70, 44)], 2.4, "Path", .065, .03)
    b.path([(60, 28), (52, -35), (70, -74), (98, -76)], 2.2, "Path", .065, .03)
    b.path([(18, 42), (-20, -15), (-70, 22)], 2.0, "Path", .065, .03)
    b.path([(70, -74), (20, -78), (-30, -60), (-70, -20)], 2.0, "Path", .065, .03)
    b.path([(100, 20), (135, 18), (175, 28), (188, 5)], 2.0, "Path", .065, .03)
    # benches around pitches, pitches' team dugouts
    for px, py, dg in ((62, 18, 95), (62, -34, 95), (-14, 25, 0), (-14, -4, 0), (120, 48, 20), (30, 42, 0),
                       (-50, 42, 15), (-102, 8, 90), (80, -76, 0), (132, -86, 0), (110, -58, -12)):
        bench(b, px, py, dg)
    for px, py, dg in ((-16, 12, 90), (-16, -2, 90), (66, 12, -90), (66, -8, -90)):
        b.plane("RubberGreen", rect_pts(px, py, 3.8, 1.8, dg), .07, .03)
        b.obox("Frame", px, py, 3.6, .1, dg, 2.15, 2.3)
        for ox in (-1.7, 1.7):
            c, s = math.cos(math.radians(dg)), math.sin(math.radians(dg))
            b.obox("Frame", px + ox * c, py + ox * s, .08, .08, dg, .05, 2.25)
    # bins, lamps, floodlight poles
    for px, py in ((98, 22), (60, 30), (-12, 42), (20, -78), (132, -80)):
        bin_(b, px, py)
        lamp(b, px + 2.0, py + 1.8, 4.8)
    for px, py, dg in ((64, 48, 190), (-14, 48, 180), (78, -64, 0), (-10, -64, 0), (156, -80, 0), (4, 68, 180)):
        b.obox("Frame", px, py, .24, .24, 0, .03, 13.5)
        b.obox("Lamp", px, py, 2.6, 1.0, dg, 13.5, 14.3, "Lamp")
    # scattered parkland trees and boundary hedgerows
    scatter_trees(b, rg, 92, kinds=("round", "tall", "birch", "round", "copper"), h=(8, 14), r=(3.0, 4.6), margin=4.0, shrubs=36, seed=160, attempt=60)
    # perimeter hedges at a few edges inside the field
    hedge(b, [(132, 40), (160, 34), (188, 24)], 1.3, 2.2, seed=9)
    hedge(b, [(-136, -40), (-126, -82), (-118, -112)], 1.2, 2.0, seed=12)
    hedge(b, [(90, -72), (120, -68), (146, -64)], 1.2, 1.9, seed=15)
    wild_patch(b, rg, -40, -60, 12, 8, 15, n=26)
    wild_patch(b, rg, 148, 50, 12, 6, -25, n=22)


# =========================================================================== 51845 Norsey Meadow
def norsey_meadow(b):
    rg = b.rng(6)
    b.plane("Meadow", b.o, .035, .025)
    # a lighter mown strip through the centre
    b.plane("GrassLight", rect_pts(-40, 35, 240, 26, 28), .04, .025)
    water_rings(b, rg, minw=0.9, inside=False, pad=4.0, reeds=65, z=.065)
    # main path across the meadow
    main = [(-190, 95), (-130, 90), (-75, 75), (-20, 60), (35, 32), (90, 8), (150, -10), (215, -35), (245, -80)]
    b.path(main, 2.2, "Path", .065, .03)
    b.path([(-90, 60), (-70, 10), (-10, -40), (60, -70), (130, -92)], 1.8, "Path", .065, .03)
    b.path([(-100, 125), (-40, 100), (10, 78), (60, 60), (130, 42)], 1.8, "Path", .065, .03)
    for px, py, dg in ((-95, 77, 25), (-10, 58, 25), (62, 22, 25), (150, -12, 15), (-65, 8, 200), (22, -22, 200)):
        bench(b, px, py, dg)
    for px, py, dg in ((-125, 92, 0), (40, 30, 0), (140, -9, 0)):
        lamp(b, px, py, 3.6)
        bin_(b, px + 1.1, py + .8)
    # wildflower meadow patches
    for cx, cy, w, d, dg, n in ((-140, 50, 16, 9, 25, 30), (-50, 20, 16, 9, 20, 30), (20, 12, 18, 10, 28, 32),
                                 (85, -22, 16, 10, 25, 30), (160, 5, 16, 9, 18, 28), (-180, 118, 18, 10, 20, 28),
                                 (-35, -60, 18, 11, 22, 30), (90, -78, 18, 10, 15, 28)):
        wild_patch(b, rg, cx, cy, w, d, dg, n=n)
    # sparse meadow trees and scrub
    scatter_trees(b, rg, 46, kinds=("round", "birch", "willow", "tall"), h=(6, 11), r=(2.8, 4.2), margin=3.0, shrubs=58, seed=170, attempt=60)
    # water-side willows
    for px, py, hh in ((55, 168, 9.5), (120, 170, 10), (190, 165, 9.5), (-20, 120, 9)):
        tree(b, px, py, hh, 3.4, "willow", seed=int(px + py * 3))


# =========================================================================== 51853 Black Cat Meadow
def black_cat_meadow(b):
    rg = b.rng(7)
    b.plane("Meadow", b.o, .035, .025)
    b.path([(0.5, -17.0), (-1.2, -8.0), (-0.5, -2.0), (0.7, 4.0), (2.4, 9.0), (0.8, 14.3)], 1.5, "Path", .065, .03)
    # wildflower patches
    cols_sets = (
        ("FlowerYellow", "FlowerWhite", "FlowerPurple", "FlowerBlue"),
        ("FlowerRed", "FlowerPink", "FlowerWhite", "FlowerYellow"),
        ("FlowerPurple", "FlowerBlue", "FlowerPink", "FlowerWhite"),
        ("FlowerYellow", "FlowerRed", "FlowerWhite", "FlowerPurple"),
    )
    for cx, cy, w, d, dg, cs in ((-5.2, 2.5, 5.2, 7.5, 3, cols_sets[0]), (4.6, 6.0, 4.8, 5.6, -2, cols_sets[1]),
                                  (-4.8, -9.0, 5.4, 6.0, -4, cols_sets[2]), (4.6, -9.5, 5.0, 5.2, 4, cols_sets[3])):
        wild_patch(b, rg, cx, cy, w, d, dg, n=36, cols=cs)
    # a few mature trees and scrub around the edges
    for tx, ty, hh, rr, kind in ((-6.4, 10.2, 9.5, 2.9, "round"), (5.2, 11.0, 8.5, 2.6, "birch"),
                                  (-6.2, -4.0, 8.0, 2.4, "tall"), (5.4, -2.6, 9.0, 2.8, "round"),
                                  (-5.8, -13.8, 8.5, 2.6, "willow"), (4.2, -14.6, 7.5, 2.3, "birch"),
                                  (-8.0, 4.0, 1.8, 1.2, "shrub"), (6.6, 2.2, 2.0, 1.3, "shrub")):
        tree(b, tx, ty, hh, rr, kind, seed=int(tx * 5 + ty * 3 + 180))
    # bench, bin, noticeboard and carved marker
    bench(b, 2.4, -1.0, 90)
    bin_(b, 1.2, -4.0)
    lamp(b, -1.6, 0.5, 3.2)
    # small timber noticeboard by the entrance
    b.obox("Timber", 2.2, -14.8, .14, .14, 0, .03, 1.75)
    b.obox("Timber", 2.2, -14.8, .95, .1, 0, 1.05, 1.62)
    b.obox("CreamWall", 2.2, -14.86, .8, .04, 0, 1.12, 1.55)
    # carved black cat silhouette on a low plinth near the path
    b.obox("Stone", 2.6, 3.8, 1.0, 1.0, 20, .04, .32, "Stone")
    b.obox("Charcoal", 2.6, 3.8, .42, .34, 20, .32, .95)
    b.obox("Charcoal", 2.6, 3.8, .28, .26, 20, .95, 1.22)
    for ox in (-.14, .14):
        b.obox("Charcoal", 2.6 + ox, 3.8, .09, .08, 20, 1.2, 1.34)
    b.obox("Charcoal", 2.78, 3.86, .5, .09, 0, .42, .52)
    flowerbed(b, 2.6, 3.8, 1.7, 1.5, 20, cols=("FlowerPurple", "FlowerWhite", "FlowerYellow"), z=.06, rng=rg, n=12)


# --------------------------------------------------------------------------- Norsey Wood / Mill Meadows generic
def wood_site(b, rg, n_trees=190, shrubs=45, minw=0.85, rides=(), glades=(), base="GrassDark", seed=200, shade=True, tr=(3.6, 5.4)):
    b.plane(base, b.o, .032, .025)
    if shade:
        # subtle lighter clearings under the main rides
        pass
    water_rings(b, rg, minw=minw, inside=False, pad=2.5, reeds=55, z=.062)
    for pts, w in rides:
        b.path(pts, w, "Path", .06, .028)
    for (cx, cy, w, d, dg, cols) in glades:
        wild_patch(b, rg, cx, cy, w, d, dg, n=24, cols=cols)
    # main canopy
    scatter_trees(b, rg, n_trees, kinds=("round", "round", "tall", "birch", "conifer", "copper"), h=(8, 14), r=tr,
                  margin=3.5, shrubs=shrubs, seed=seed, attempt=60)
    # a few extra big old oaks / pines near rides for varied silhouette
    return


def norsey_wood_a(b):
    # 51843
    rg = b.rng(8)
    rides = (
        ([(-178, -150), (-120, -75), (-55, -10), (10, 45), (72, 105), (138, 158)], 2.3),
        ([(-224, 45), (-160, 44), (-90, 45), (-20, 48), (55, 60), (130, 82), (172, 108)], 2.1),
        ([(-150, -118), (-110, -40), (-80, 35), (-58, 112)], 1.8),
        ([(-22, -160), (8, -100), (28, -35), (42, 40), (55, 95), (86, 148)], 1.8),
    )
    glades = [(-75, -45, 16, 10, 15, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (45, 102, 18, 10, -15, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (-136, 92, 16, 9, 20, ("FlowerWhite", "FlowerPurple", "FlowerBlue")),
              (118, -35, 18, 10, 10, ("FlowerPink", "FlowerWhite", "FlowerYellow"))]
    wood_site(b, rg, n_trees=198, shrubs=36, minw=.8, rides=rides, glades=glades, base="GrassDark", seed=210, tr=(3.4, 5.2))
    for px, py, dg in ((-52, -12, 30), (50, 60, 35), (-86, 78, 200), (125, 135, -25)):
        bench(b, px, py, dg)
        lamp(b, px + 1.4, py + 1.2, 3.2)
    for px, py in ((-56, -6), (55, 66), (-90, 82)):
        bin_(b, px, py)


def norsey_wood_b(b):
    # 52082
    rg = b.rng(9)
    rides = (
        ([(-192, -84), (-138, -58), (-80, -30), (-25, 12), (22, 62), (72, 120), (118, 188)], 2.3),
        ([(-120, -105), (-72, -55), (-26, -5), (20, 42), (62, 92), (112, 172)], 1.8),
        ([(-200, -12), (-135, 4), (-65, 22), (0, 48), (58, 94), (128, 150)], 1.8),
    )
    glades = [(-70, 62, 15, 9, 20, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (22, -15, 15, 9, -10, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (48, 130, 16, 9, 30, ("FlowerBlue", "FlowerWhite", "FlowerPurple")),
              (-115, -50, 15, 8, 10, ("FlowerPink", "FlowerWhite"))]
    wood_site(b, rg, n_trees=140, shrubs=28, minw=.8, rides=rides, glades=glades, base="GrassDark", seed=220, tr=(3.0, 4.6))
    for px, py, dg in ((-26, 14, 25), (24, 64, 35), (-80, 25, 15), (88, 140, -25)):
        bench(b, px, py, dg)
    for px, py in ((-22, 18), (30, 70), (88, 134)):
        lamp(b, px, py, 3.2)
        bin_(b, px - 1.2, py)


def norsey_wood_c(b):
    # 53586
    rg = b.rng(10)
    rides = (
        ([(-190, -180), (-105, -150), (-25, -115), (45, -90), (115, -62), (190, -32), (260, -8)], 2.4),
        ([(-188, 20), (-120, 15), (-45, 10), (25, 12), (95, 20), (170, 32), (250, 45)], 2.1),
        ([(-60, -200), (-12, -125), (28, -45), (65, 35), (105, 96)], 1.8),
        ([(180, -100), (152, -35), (130, 25), (112, 85), (100, 140)], 1.8),
    )
    glades = [(-112, -72, 16, 9, 10, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (55, 72, 17, 10, 25, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (178, 74, 16, 10, -10, ("FlowerPink", "FlowerWhite", "FlowerYellow")),
              (-8, 108, 15, 9, 10, ("FlowerWhite", "FlowerPurple"))]
    wood_site(b, rg, n_trees=182, shrubs=30, minw=.8, rides=rides, glades=glades, base="GrassDark", seed=230, tr=(3.3, 5.1))
    for px, py, dg in ((-42, -108, 20), (38, 14, 0), (112, 24, -10), (133, 96, 30), (-150, 17, 0)):
        bench(b, px, py, dg)
    for px, py in ((-42, -102), (44, 18), (116, 30), (-150, 23)):
        lamp(b, px, py, 3.2)
        bin_(b, px + 1.2, py)


def norsey_wood_d(b):
    # 53768
    rg = b.rng(11)
    rides = (
        ([(-230, -178), (-155, -112), (-85, -48), (-20, 18), (45, 82), (105, 148), (172, 212)], 2.4),
        ([(-248, 110), (-180, 88), (-110, 72), (-35, 55), (40, 48), (115, 65), (190, 105)], 2.2),
        ([(-90, -196), (-42, -110), (0, -22), (36, 58), (78, 128), (120, 230)], 1.8),
        ([(110, -150), (96, -70), (86, 15), (88, 95), (104, 178)], 1.8),
    )
    glades = [(-152, 18, 17, 10, 15, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (42, 144, 18, 10, -20, ("FlowerBlue", "FlowerPurple", "FlowerWhite")),
              (-34, -102, 16, 9, 25, ("FlowerWhite", "FlowerBlue", "FlowerPurple")),
              (158, 20, 16, 10, 5, ("FlowerPink", "FlowerWhite", "FlowerYellow"))]
    wood_site(b, rg, n_trees=212, shrubs=30, minw=.8, rides=rides, glades=glades, base="GrassDark", seed=240, tr=(4.0, 6.0))
    for px, py, dg in ((-92, -56, 35), (-25, 25, 35), (40, 82, 35), (-115, 75, 10), (105, 155, -20)):
        bench(b, px, py, dg)
    for px, py in ((-88, -50), (45, 88), (-118, 70), (110, 148)):
        lamp(b, px, py, 3.2)
        bin_(b, px + 1.2, py)


# =========================================================================== Mill Meadows
def mill_meadows_big(b):
    # 48657
    rg = b.rng(12)
    b.plane("Meadow", b.o, .033, .025)
    water_rings(b, rg, minw=0.8, inside=False, pad=3.0, reeds=60, z=.062)
    # paths along the river corridor and across the meadows
    main = [(-215, 132), (-180, 80), (-135, 15), (-92, -55), (-50, -125), (-5, -195), (28, -245), (62, -292)]
    b.path(main, 2.3, "Path", .062, .028)
    b.path([(-190, -20), (-135, -15), (-90, -8), (-45, 8), (5, 22), (60, 35), (125, 40), (168, 38)], 2.0, "Path", .062, .028)
    b.path([(-190, 82), (-145, 20), (-100, -35), (-58, -95), (-20, -150)], 1.8, "Path", .062, .028)
    b.path([(0, -195), (35, -130), (75, -75), (115, -20), (150, 25)], 1.8, "Path", .062, .028)
    for cx, cy, w, d, dg, n in ((-150, 55, 20, 11, 18, 30), (-80, -20, 20, 11, 20, 30), (-10, 30, 22, 12, 10, 32),
                                 (70, 25, 20, 10, 5, 28), (140, 36, 18, 10, 0, 28), (-30, -170, 20, 11, 32, 28),
                                 (55, -235, 20, 10, 30, 28)):
        wild_patch(b, rg, cx, cy, w, d, dg, n=n)
    for px, py, dg in ((-170, 70, 35), (-100, -30, 35), (-42, 10, 15), (60, 34, 5), (-18, -155, 35), (30, -235, 30)):
        bench(b, px, py, dg)
        lamp(b, px + 1.3, py + 1.2, 3.4)
        bin_(b, px - 1.2, py)
    scatter_trees(b, rg, 140, kinds=("round", "birch", "willow", "tall", "conifer"), h=(7, 12), r=(3.2, 4.8), margin=3.0, shrubs=58, seed=250, attempt=60)


def mill_meadows_north(b):
    # 51232
    rg = b.rng(13)
    b.plane("Meadow", b.o, .033, .025)
    water_rings(b, rg, minw=0.75, inside=False, pad=3.0, reeds=55, z=.062)
    b.path([(-180, 235), (-120, 160), (-55, 90), (5, 25), (70, -45), (130, -110), (190, -170), (225, -195)], 2.3, "Path", .062, .028)
    b.path([(-160, 120), (-80, 140), (0, 145), (90, 130), (160, 100)], 1.9, "Path", .062, .028)
    b.path([(-40, -190), (20, -120), (70, -60), (120, -20), (170, 15)], 1.8, "Path", .062, .028)
    for cx, cy, w, d, dg, n in ((-130, 150, 20, 11, -30, 30), (-45, 85, 20, 11, -35, 30), (30, 130, 22, 11, 5, 30),
                                 (100, -15, 20, 11, 30, 30), (160, -120, 20, 11, 40, 28), (-120, 220, 20, 10, 35, 28),
                                 (10, -140, 20, 11, 35, 28)):
        wild_patch(b, rg, cx, cy, w, d, dg, n=n)
    for px, py, dg in ((-120, 160, -35), (-55, 90, -35), (5, 25, -35), (70, -45, -40), (-70, 140, 0), (80, -30, 20)):
        bench(b, px, py, dg)
        lamp(b, px + 1.2, py - 1.3, 3.4)
        bin_(b, px - 1.2, py + .1)
    scatter_trees(b, rg, 132, kinds=("round", "birch", "willow", "tall", "conifer"), h=(7, 12), r=(3.4, 5.0), margin=3.0, shrubs=52, seed=260, attempt=60)


def mill_meadows_strip(b):
    # 48771
    rg = b.rng(14)
    b.plane("Meadow", b.o, .033, .025)
    water_rings(b, rg, minw=0.85, inside=False, pad=2.0, reeds=45, z=.062)
    b.path([(-222, -16), (-175, -6), (-120, 10), (-65, 26), (-10, 32), (45, 22), (95, 27), (148, 26)], 2.2, "Path", .062, .028)
    b.path([(-150, -26), (-100, -8), (-50, 12), (0, 18), (50, 5), (105, 2)], 1.7, "Path", .062, .028)
    b.path([(-35, 62), (-20, 45), (0, 28), (20, 15)], 1.5, "Path", .062, .028)
    for cx, cy, w, d, dg, n in ((-150, 2, 18, 9, -10, 28), (-70, 22, 18, 9, 5, 28), (15, 20, 18, 9, -10, 28),
                                 (95, 25, 18, 9, 5, 28), (50, -12, 16, 8, 8, 24)):
        wild_patch(b, rg, cx, cy, w, d, dg, n=n)
    for px, py, dg in ((-170, -2, -10), (-90, 14, 5), (-10, 28, 5), (70, 22, -5), (135, 24, 0)):
        bench(b, px, py, dg)
        lamp(b, px + 1.2, py + 1.3, 3.2)
        bin_(b, px - 1.2, py)
    scatter_trees(b, rg, 72, kinds=("round", "birch", "willow", "tall", "conifer"), h=(7, 12), r=(2.8, 4.2), margin=2.8, shrubs=32, seed=270, attempt=60)


def mill_meadows_river(b):
    # 50863
    rg = b.rng(15)
    b.plane("Meadow", b.o, .033, .025)
    water_rings(b, rg, minw=0.9, inside=False, pad=2.5, reeds=70, z=.062)
    b.path([(-138, -50), (-100, -30), (-55, 5), (-20, 35), (35, 45), (85, 40), (125, 18), (155, -18)], 2.1, "Path", .062, .028)
    b.path([(-80, -52), (-30, -25), (20, 0), (75, 12), (120, -5)], 1.7, "Path", .062, .028)
    b.path([(20, 56), (45, 32), (65, 10), (85, -28)], 1.5, "Path", .062, .028)
    for cx, cy, w, d, dg, n in ((-105, -20, 17, 9, 25, 26), (-40, 24, 17, 9, 25, 26), (45, 50, 17, 9, 5, 26),
                                 (105, 22, 17, 9, -15, 24), (-35, -32, 16, 8, 25, 22)):
        wild_patch(b, rg, cx, cy, w, d, dg, n=n)
    for px, py, dg in ((-115, -36, 30), (-42, 24, 20), (30, 42, 0), (118, 8, -20)):
        bench(b, px, py, dg)
        lamp(b, px + 1.2, py + 1.2, 3.2)
        bin_(b, px - 1.2, py)
    scatter_trees(b, rg, 80, kinds=("round", "birch", "willow", "tall", "conifer"), h=(7, 12), r=(2.8, 4.2), margin=2.8, shrubs=38, seed=280, attempt=60)


def mill_meadows_south(b):
    # 51322
    rg = b.rng(16)
    b.plane("Meadow", b.o, .033, .025)
    water_rings(b, rg, minw=0.8, inside=False, pad=2.0, reeds=40, z=.062)
    b.path([(-63, 28), (-35, 30), (-5, 20), (25, 22), (55, 8), (80, -15), (84, -32)], 2.0, "Path", .062, .028)
    b.path([(-60, -5), (-25, 5), (10, -5), (40, -18), (70, -30)], 1.7, "Path", .062, .028)
    for cx, cy, w, d, dg, n in ((-46, 12, 16, 9, 15, 24), (-12, -18, 16, 9, 10, 24), (28, 32, 17, 9, -8, 24),
                                 (58, -8, 16, 9, -12, 22)):
        wild_patch(b, rg, cx, cy, w, d, dg, n=n)
    for px, py, dg in ((-35, 28, 5), (10, 16, -15), (50, 8, -25), (-20, -4, 10)):
        bench(b, px, py, dg)
        lamp(b, px + 1.2, py + 1.1, 3.2)
        bin_(b, px - 1.2, py)
    scatter_trees(b, rg, 38, kinds=("round", "birch", "willow", "tall"), h=(6.5, 11), r=(2.5, 3.8), margin=2.5, shrubs=16, seed=290, attempt=60)


BUILDERS = {
    47509: lake_meadows_a, 49493: lake_meadows_b, 49160: festival_gardens, 48775: garden_of_peace,
    46468: qeii_field, 51845: norsey_meadow, 51853: black_cat_meadow,
    51843: norsey_wood_a, 52082: norsey_wood_b, 53586: norsey_wood_c, 53768: norsey_wood_d,
    48657: mill_meadows_big, 51232: mill_meadows_north, 48771: mill_meadows_strip,
    50863: mill_meadows_river, 51322: mill_meadows_south,
}
