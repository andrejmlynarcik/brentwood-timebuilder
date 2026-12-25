"""Billericay High Street, right side: gallery, WHSmith/Specsavers terrace, Maggio Lounge, St Mary Magdalen, Goodspeed, The Chequers."""
from bhs_reg import *


# ------------------------------------------------------------------ 48779 small gallery
H(48779, edge=0, mat="White", h=6.6, k=8.0, roof="gable", rise=2.1, rmat="Slate", fl=((4.3, 5.65),), n=2, w=.85, fr="DarkFrame", v=1, hb=1,
  sign="DeepGreen", words=words1("GALLERY", "White", .3, .5), th=.3, tw=3.9, sfr="White", sn=2, door=.5, pil="DeepGreen", d=.2, z=2.8,
  top=3.4, bands=((3.46, 3.6, "Frame"),))


# ------------------------------------------------------------------ 48784 WHSmith, Cafe Roma, Specsavers: white terrace with a slate mansard and dormers
@custom(48784)
def b_specsavers(b):
    f = F(b, 11); W = f.len; K = 10.0; h = 8.6; rise = 2.3
    xs = split_widths(W, [5.5, 5.0, 5.4])
    specs = [dict(sign="BlueSign", words=words1("WHSmith", "White", .42, .5), th=.42, tw=4.7, sfr="BlueSign", pil="White"),
             dict(sign="Maroon", words=words1("CAFE ROMA", "White", .34, .5), th=.34, tw=4.4, sfr="Maroon", pil="Maroon", awn="Maroon"),
             dict(sign="Green", words=words1("Specsavers", "White", .36, .5), th=.36, tw=4.8, sfr="Green", pil="Green")]
    for i, kw in enumerate(specs):
        kw = dict(kw)
        std(b, _f=f, _part=(xs[i], xs[i + 1]), mat="White", h=h, k=K, roof="flat", par=.3, ring=False, rear=False,
            fl=((4.5, 5.95), (7.0, 8.15)), n=2, w=1.0, fr="DarkFrame", v=1, hb=1, z=2.9, top=3.66, sn=3, door=.5, d=.22,
            bands=((3.7, 3.84, "Stone"),), **kw)
    f.hip(0, W, 0, K, h, h + rise, "Slate", over=.18, inset=K * .3)
    for i in range(5):
        s = W * (i + .5) / 5
        f.block("White", s - .62, s + .62, 1.5, 2.4, h + .6, h + 1.2)
        dormer(f, s, 1.24, 1.5, h + 1.15, 1.0, "Cream", "Slate", "Frame", "Glass", .9, .8)
    f.rect("Stone", 0, W, h - .14, h + .02, 0, .2)
    f.mass("White", None, None, K, None, 3.4, 0, "Roof")


# ------------------------------------------------------------------ 48790 Maggio Lounge, M&Co, Bellac Nails
def _b48790_after(b, fs, xs):
    f = F(b, 2)
    weatherboard(f, 3.95, 7.3, s0=xs[1] + .15, s1=xs[2] - .15, mat="Clad", step=.32, d=.03, t=.034)
    c = (xs[2] + xs[3]) / 2
    clock(f, c, 6.28, .38, "Black", "Cream", .3)
    hanging_basket(f, xs[0] + 1.0, 3.6, 1.05); hanging_basket(f, xs[1] - .9, 3.6, 1.05)
    planter(f, xs[0] + 2.2, 1.1, 0, .55); planter(f, xs[3] - .9, 1.1, 0, .55)
    lantern(f, xs[0] + 3.4, 2.75, .5)


add(48790, [
    (10.0, dict(mat="CreamRender", h=7.8, k=10.0, roof="flat", par=.5, fl=((4.5, 5.95),), n=3, w=1.15, fr="DarkFrame", v=1, hb=1,
                sign="Black", words=words1("MAGGIO LOUNGE", "Gold", .42, .5), th=.42, tw=8.4, sfr="Black", sn=4, door=.5, pil="Black",
                d=.24, z=2.9, top=3.72, bands=((3.76, 3.92, "Stone"), (7.45, 7.62, "Stone")))),
    (8.0, dict(mat="White", h=7.4, k=10.0, roof="flat", par=.4, fl=((4.5, 5.95),), n=2, w=1.2, fr="Frame", v=1, hb=1, sign="Navy",
               words=words1("M&Co", "White", .5, .5), th=.5, tw=3.8, sfr="Navy", sn=3, door=.5, pil="Navy", d=.24, z=2.9, top=3.72,
               bands=((3.76, 3.9, "Frame"),))),
    (8.3, dict(mat="White", h=6.9, k=10.0, roof="gable", rise=2.2, rmat="Slate", fl=((4.4, 5.8),), n=2, w=1.05, fr="Frame", v=1, hb=1,
               sign="Pink", words=words1("BELLAC NAILS", "White", .34, .5), th=.34, tw=6.6, sfr="White", sn=3, door=.5, pil="Pink",
               d=.24, z=2.86, top=3.56, bands=((3.6, 3.74, "Frame"),))),
], edge=2, after=_b48790_after)


# ------------------------------------------------------------------ 48797 St Mary Magdalen (landmark): west tower with spire, nave and chancel behind, hall on the left
@custom(48797)
def b_church(b):
    f = F(b, 3); cx, cy = f.q(2.05, 1.4)
    # modern parish hall to the left of the nave
    f.block("Buff", -5.0, -0.12, 3.05, 13.0, 0, 4.2)
    for p in f.cut(-5.0, -0.12, 3.05, 13.0):
        f.m.ring("Stone", p, -.04, .22, 4.2, 4.42)
    gh = Front(f.m, f.q(-5.0, 3.05), f.q(-.12, 3.05)); L = gh.len
    gh.rect("ShopGlass", .45, L - .45, .25, 2.65, 0, .05)
    for i in range(5):
        x = .45 + (L - .9) * i / 4
        gh.rect("DarkFrame", x - .055, x + .055, .25, 2.65, 0, .1)
    gh.row(.5, L - .5, 2, .7, 3.05, 3.7, frame="DarkFrame", glass="BlueGlass", sill=None)
    # nave and chancel
    f.mass("Red", -5.1, 8.9, 2.85, 16.4, 8.2, 0, "Roof")
    cross(f, -5.15, 8.95, 2.85, 16.6, 8.2, 12.6, "Slate", "Red", .25, None)
    f.mass("Red", -4.6, 8.2, 16.2, 22.4, 7.0, 0, "Roof")
    cross(f, -4.65, 8.25, 16.2, 22.7, 7.0, 11.0, "Slate", "Red", .22, None)
    for g, n, wz0, ws, wr in ((f.side(-5.1, 2.9, 16.3, False), 4, 1.7, 4.4, .42), (f.side(8.9, 2.9, 16.3, True), 4, 1.7, 4.4, .42),
                              (f.side(-4.6, 16.3, 22.3, False), 2, 1.5, 3.4, .05), (f.side(8.2, 16.3, 22.3, True), 2, 1.5, 3.4, .05)):
        for i in range(n):
            s = g.len * (i + .5) / n
            pointy(g, s, .95, wz0, ws, mat="Glass", frame="Stone", d=.09, seg=4, sill="Stone")
            if n == 4: g.rect("Stone", s - .06, s + .06, wz0, ws + .02, 0, .12)
    for s, k in ((-3.8, 9.2), (7.6, 9.2), (-3.2, 19.2), (6.8, 19.2), (0.5, 19.6)):
        f.stack(s, k, 9.8, 12.6 if k < 15 else 11.8, "Red", .7, 1.3)
    # west tower
    f.block("Red", 0.02, 4.08, 0.02, 2.8, 0, 18.0)
    for s in (0.0, 3.72):
        f.block("Red", s, s + .36, -.12, .22, 0, 8.2); f.block("Red", s + .06, s + .30, -.12, .16, 8.2, 13.4)
    for z in (8.0, 13.5): f.rect("Stone", 0.02, 4.08, z, z + .2, -.02, .14)
    f.rect("Stone", 0.02, 4.08, 17.62, 17.85, -.02, .16)
    # west door and great window
    pointy(f, 2.05, 1.7, .04, 1.9, mat="Dark", frame="Stone", d=.13, seg=5)
    f.rect("Timber", 1.36, 2.74, .06, 1.9, .13, .17)
    f.rect("Dark", 2.02, 2.08, .06, 1.9, .17, .19)
    for z in (.55, 1.05, 1.55): f.rect("DarkFrame", 1.36, 2.74, z, z + .06, .17, .2)
    pointy(f, 2.05, 1.8, 4.25, 7.05, mat="Glass", frame="Stone", d=.11, seg=5)
    f.rect("Stone", 1.98, 2.12, 4.35, 8.2, 0, .19)
    for z in (5.3, 6.35): f.rect("Stone", 1.2, 2.9, z, z + .08, 0, .18)
    # belfry lancets and louvres
    for s in (1.1, 3.0):
        pointy(f, s, .82, 9.35, 11.9, mat="Dark", frame="Stone", d=.1, seg=4)
        for z in (9.6, 10.15, 10.7, 11.25): f.rect("Frame", s - .3, s + .3, z, z + .1, 0, .15)
    disc(f, 2.05, 15.6, .62, "Stone", .12); disc(f, 2.05, 15.6, .47, "Cream", .15)
    f.rect("Black", 2.0, 2.1, 15.6, 15.95, .15, .18); f.rect("Black", 2.05, 2.32, 15.57, 15.65, .15, .18)
    for s in (1.05, 3.05):
        f.side(0.02 if s < 2 else 4.08, 0.02, 2.8, s > 2).rect("Dark", .35, 1.15, 9.6, 12.6, 0, .08)
    # battlemented parapet and corner pinnacles, then the spire
    for p in f.cut(0.02, 4.08, 0.02, 2.8):
        f.m.ring("Stone", p, -.06, .22, 18.0, 18.4)
    for i in range(6):
        s = .18 + i * (3.64 / 5)
        f.block("Stone", s - .16, s + .16, -.08, .24, 18.4, 18.75); f.block("Stone", s - .16, s + .16, 2.6, 2.92, 18.4, 18.75)
    f.m.cone("Slate", [(cx + 3.0 * math.cos(a), cy + 3.0 * math.sin(a), 18.42) for a in (math.pi * (i + .5) / 4 for i in range(8))], (cx, cy, 26.6))
    f.block("Gold", 2.02, 2.08, 1.37, 1.43, 26.0, 28.0); f.block("Gold", 1.85, 2.25, 1.37, 1.43, 27.2, 27.28)


# ------------------------------------------------------------------ 48806 Goodspeed: three white timbered cottages set back behind the green
@custom(48806)
def b_goodspeed(b):
    f = F(b, 0); W = f.len; K = 9.5
    xs = split_widths(W, [10.5, 10.6, 10.5])
    for i in range(3):
        s0, s1 = xs[i], xs[i + 1]; m = (s0 + s1) / 2; L = s1 - s0
        f.block("White", s0, s1, .55, K, 0, 5.3)
        roof(f, s0, s1, .55, K, 5.3, 7.9, "RedTile", "White", hl=1, hr=1)
        gm = Front(f.m, f.q(s0, .55), f.q(s1, .55))
        for x in (1.45, L - 1.45):
            gm.win(x, 1.05, 3.65, 4.95, frame="Frame", v=1, hb=1)
            if x < L / 2: gm.win(x, 1.15, .85, 2.35, frame="Frame", v=1, hb=1); gm.rect("Frame", x - .8, x + .8, 0, 2.45, 0, .3)
            else: door(gm, x, "DeepGreen", 1.0)
        f.block("White", m - 2.4, m + 2.4, 0, 4.0, 0, 5.4)
        bay(f, m, 2.9, "none", ((.8, 2.35), (3.6, 4.95)), "White", 5.3, d=.55, rmat="RedTile", frame="Frame")
        g = cross(f, m - 2.4, m + 2.4, 0, 4.1, 5.4, 8.5, "RedTile", "White", .22, "Timber")
        gable_timber(g, 5.4, 8.5, "Timber", n=4, d=.07, t=.15)
        g.win(2.4, 1.3, 5.75, 6.95, frame="Frame", glass="Glass", v=1, hb=1, sill=None)
        g.rect("Black", 1.4 if i != 1 else 1.7, 3.4 if i != 1 else 3.1, 3.02, 3.5, 0, .14)
        if i == 1: text(g, 2.4, 3.1, .26, "GOODSPEED", "Gold", .17, 1.8)
        f.stack(s0 + 1.2, 3.6, 7.1, 9.3, "Red", .7, 1.2); f.stack(s1 - 1.2, 3.6, 7.1, 9.3, "Red", .7, 1.2)
        for x in (m - 2.9, m + 2.9):
            hanging_basket(f, x, 3.35, 1.0); planter(f, x, 1.0, 0, .5)
    f.mass("Red", None, None, K, None, 3.0, 0, "Roof")


# ------------------------------------------------------------------ 48805 The Chequers: white and weatherboarded pub with two clay-tiled gables
@custom(48805)
def b_chequers(b):
    f = F(b, 1); W = f.len; K = 11.0
    f.mass("White", None, None, None, K, 6.2)
    roof(f, 0, W, 0, K, 6.2, 9.0, "RedTile", "White", hl=1, hr=1)
    g1 = cross(f, 1.0, 6.2, 0, 6.0, 6.2, 9.6, "RedTile", "White", .25, "Frame")
    g2 = cross(f, 8.4, 13.6, 0, 6.0, 6.2, 9.6, "RedTile", "White", .25, "Frame")
    for g in (g1, g2):
        l = g.len
        g.win(l / 2, 1.15, 4.35, 5.7, frame="Frame", glass="Glass", v=1, hb=1)
        g.win(l / 2, .85, 6.9, 7.8, frame="Frame", glass="Glass", v=1, hb=1, sill=None)
        g.rect("Frame", 0, l, 3.42, 3.58, 0, .09)
        g.win(l / 2, 2.0, .8, 2.5, frame="Frame", glass="ShopGlass", v=3, h=1, sill="Frame")
        g.rect("Frame", 0, l, 0, .45, 0, .09)
    weatherboard(g2, 3.6, 6.1, mat="Clad", step=.3, d=.03, t=.032)
    # middle bay: entrance and pub windows
    f.rect("Black", 6.4, 8.2, 0, 2.72, 0, .1)
    f.rect("DeepGreen", 6.95, 7.65, .05, 2.3, .1, .14); f.rect("Glass", 7.05, 7.55, 1.35, 2.1, .14, .16)
    f.rect("Glass", 6.52, 6.86, .8, 2.4, .1, .12); f.rect("Glass", 7.74, 8.08, .8, 2.4, .1, .12)
    f.rect("Black", .45, W - .45, 2.72, 3.44, 0, .24)
    text(f, W / 2, 2.83, .46, "THE CHEQUERS", "Gold", .3)
    for s in (1.3, 3.6, 5.7, 9.0, 11.2, 13.3): hanging_basket(f, s, 3.5, 1.05)
    sign_hang(f, 6.32, 3.55, .82, .62, "Black", "Gold", d=1.25)
    lantern(f, 6.85, 2.78, .5); lantern(f, 7.75, 2.78, .5)
    bench(f, 2.4, 0, 1.35, 1.5); bench(f, 12.2, 0, 1.35, 1.5)
    table(f, 5.0, 0, 2.0); table(f, 9.6, 0, 2.0)
    bin_(f, 8.6, 0, .9)
    f.stack(3.3, K * .5, 8.3, 10.6, "Red", .75, 1.3); f.stack(11.3, K * .5, 8.3, 10.6, "Red", .75, 1.3)
    f.mass("White", None, None, K, None, 3.0, 0, "Roof")
