"""Billericay High Street, east / right side, south half (up to the Cater Museum)."""
from bhs_reg import *


def home(pid, edge, **kw):
    FUN[pid] = lambda b: house(b, edge, **kw)


def archway(f, s0, s1, h=6.5, rise=2.4, K=9.0, mat="White", rmat="Slate", zs=3.0, za=.9, frame="Timber"):
    """White gabled carriage arch: piers, a segmental-arched dark opening and a timbered gable over it."""
    W = s1 - s0; m = (s0 + s1) / 2; hw = W / 2 - .5
    f.block(mat, s0, s0 + .5, 0, K, 0, h); f.block(mat, s1 - .5, s1, 0, K, 0, h)
    f.block(mat, s0 + .5, s1 - .5, 0, K, zs + za, h)
    f.poly("Dark", [(m - hw, 0), (m + hw, 0), (m + hw, zs + za), (m - hw, zs + za)], 0, .06)
    f.poly("Dark", [(m, 0)] + [(m + hw * math.cos(math.pi * i / 10), zs + za * math.sin(math.pi * i / 10)) for i in range(11)], 0, .065)
    for sgn in (-1, 1):                       # wall-coloured spandrels over the arch haunches
        for i in range(8):
            a0, a1 = math.pi * .5 * i / 8, math.pi * .5 * (i + 1) / 8
            x0, x1 = m + sgn * hw * math.cos(a0), m + sgn * hw * math.cos(a1)
            f.poly(mat, [(x0, zs + za * math.sin(a0)), (x1, zs + za * math.sin(a1)), (x1, zs + za), (x0, zs + za)], 0, .1)
    f.arch_band(m, hw, zs, za, .24, frame, .1, .16, 10)
    for x in (m - hw, m + hw):
        f.rect(frame, x - .07, x + .07, 0, zs, .06, .16)
    f.rect("DarkFrame", m - .05, m + .05, 0, zs + za, .06, .1)
    g = cross(f, s0, s1, 0, 4.2, h, h + rise, rmat, mat, .22, frame)
    gable_timber(g, h, h + rise, frame, n=4, d=.07, t=.15)
    f.mass(mat, None if s0 <= .01 else s0, None if s1 >= f.len - .01 else s1, 4.2, K, 3.2, 0, "Roof")
    return g


# ------------------------------------------------------------------ 46725 antiques, 46724 Creatures Great And Small, 47167 A&T Nail Lounge
H(46725, edge=3, mat="Red", h=7.2, k=9.5, roof="gable", rise=2.3, rmat="Slate", fl=((4.45, 5.9),), n=3, w=1.0, fr="Frame", v=1, hb=1,
  sign="DeepGreen", words=words1("BILLERICAY ANTIQUES", "White", .26, .5), th=.26, tw=8.0, sfr="DeepGreen", sn=3, door=.5, pil="DeepGreen",
  d=.22, z=2.85, top=3.5, bands=((3.56, 3.7, "Frame"),))
H(46724, edge=1, mat="CreamRender", h=7.0, k=9.5, roof="gable", rise=2.2, rmat="Slate", fl=((4.4, 5.85),), n=3, w=1.05, fr="Frame", v=1, hb=1,
  sign="DeepGreen", words=words1("CREATURES GREAT & SMALL", "White", .22, .5), th=.22, tw=9.4, sfr="DeepGreen", sn=3, door=.62, pil="DeepGreen",
  d=.22, z=2.85, top=3.56, bands=((3.6, 3.74, "Frame"),))
H(47167, edge=9, mat="White", h=6.8, k=8.5, roof="gable", rise=2.0, rmat="Slate", fl=((4.35, 5.75),), n=2, w=1.0, fr="Frame", v=1, hb=1,
  sign="Lilac", words=words1("A&T NAIL LOUNGE", "White", .24, .5), th=.24, tw=4.7, sfr="White", sn=2, door=.5, pil="Lilac", d=.2, z=2.8,
  top=3.45, bands=((3.5, 3.64, "Frame"),))


# ------------------------------------------------------------------ 47174 Fantasy Weddings: tall Georgian brick house, three dormers
@custom(47174)
def b_fantasy(b):
    f = F(b, 0); W = f.len; K = 13.0
    f.mass("Red", None, None, None, K, 9.6)
    roof(f, 0, W, 0, K, 9.6, 12.3, "Slate", "Red")
    for z in (3.32, 6.55): f.rect("Stone", 0, W, z, z + .15, 0, .08)
    f.rect("Stone", 0, W, 9.48, 9.66, 0, .12)
    for z0, z1 in ((4.35, 5.85), (7.45, 8.95)):
        f.row(.55, W - .55, 5, 1.05, z0, z1, frame="Frame", v=1, hb=1, sill="Stone", head="Stone")
    for cx in (.18, .5, .82):
        f.block("Cream", cx * W - .75, cx * W + .75, K * .2, K * .2 + 1.0, 9.9, 10.3)
        dormer(f, cx * W, 1.5, K * .2, 10.2, 1.2, "Cream", "Slate", "Frame", "Glass", .95, 1.0)
    # white pedimented doorcase with fanlight in the middle
    f.rect("White", W / 2 - .95, W / 2 + .95, 0, 3.25, 0, .32)
    f.rect("Frame", W / 2 - .78, W / 2 + .78, 0, 2.75, .32, .38)
    f.rect("Glass", W / 2 - .52, W / 2 + .52, 1.55, 2.65, .38, .4)
    f.rect("Maroon", W / 2 - .58, W / 2 - .06, .08, 1.48, .38, .4)
    f.rect("Maroon", W / 2 + .06, W / 2 + .58, .08, 1.48, .38, .4)
    f.rect("White", W / 2 - 1.15, W / 2 + 1.15, 3.05, 3.24, 0, .46)
    f.poly("White", [(W / 2 - 1.15, 3.24), (W / 2 + 1.15, 3.24), (W / 2, 3.8)], 0, .42)
    # shop windows either side of the door
    for a, c in ((.55, W / 2 - 1.1), (W / 2 + 1.1, W - .55)):
        f.rect("White", a, c, 0, 2.98, 0, .16)
        f.rect("ShopGlass", a + .12, c - .12, .42, 2.62, .16, .18)
        for i in range(1, 3):
            x = a + .12 + (c - a - .24) * i / 3
            f.rect("White", x - .045, x + .045, .42, 2.62, .18, .21)
        f.rect("White", a, c, 2.62, 2.98, .16, .26)
    f.rect("DeepGreen", .35, W - .35, 3.0, 3.7, .12, .3)
    text(f, 3.25, 3.12, .42, "FANTASY", "Gold", .3, 5.0)
    text(f, W - 3.25, 3.12, .42, "WEDDINGS", "Gold", .3, 5.4)
    hanging_basket(f, 1.0, 3.6, 1.05); hanging_basket(f, W - 1.0, 3.6, 1.05)
    f.mass("Red", None, None, K, None, 3.2)


# ------------------------------------------------------------------ 47186 Billericay Delivery Office: modern red brick, dark fascia
H(47186, edge=7, mat="Red", h=7.4, k=10.0, roof="flat", par=.4, fl=((4.6, 6.1),), n=4, w=1.3, fr="DarkFrame", glass="BlueGlass", v=1, hb=0,
  sign="Dark", words=words1("BILLERICAY DELIVERY OFFICE", "White", .26, .5), th=.26, tw=10.2, sfr="DarkFrame", sn=4, door=.5, pil="Dark",
  d=.24, z=3.0, top=3.72, bands=((3.76, 3.9, "Stone"),))


# ------------------------------------------------------------------ 47182 The Billericay, clothes shop and KFC
add(47182, [
    (9.4, dict(mat="Brown", h=10.2, k=11.5, roof="flat", par=.5, fl=THREE, n=3, w=1.1, fr="Frame", v=1, hb=1, sign="Navy",
               words=words1("THE BILLERICAY", "Gold", .36, .5), th=.36, tw=8.2, sfr="DarkFrame", sn=4, door=.5, pil="Navy",
               d=.24, z=2.92, top=3.74, bands=((3.8, 3.96, "Stone"), (9.9, 10.12, "Stone")))),
    (9.4, dict(mat="Buff", h=10.4, k=11.5, roof="flat", par=.35, fl=((4.4, 6.0), (7.2, 8.8)), n=3, w=1.7, fr="DarkFrame", glass="BlueGlass",
               v=1, hb=0, sign="Black", words=words1("SELECT", "White", .48, .5), th=.48, tw=5.6, sfr="Black", sn=4, door=.5, pil="Black",
               d=.24, z=3.0, top=3.8, bands=((3.86, 4.02, "Frame"), (10.15, 10.38, "Frame")), sill="Frame")),
    (9.4, dict(mat="Red", h=7.6, k=11.5, roof="flat", par=.45, fl=((4.6, 6.1),), n=3, w=1.15, fr="Frame", v=1, hb=1, sign="White",
               words=words1("KFC", "RedSign", .62, .5), th=.62, tw=3.8, sfr="White", sn=4, door=.5, pil="White",
               d=.24, z=2.9, top=3.86, bands=((7.3, 7.5, "Frame"),))),
], edge=2)


# ------------------------------------------------------------------ 47196 Waitrose: brick blocks either side of a glazed tower
@custom(47196)
def b_waitrose(b):
    f = F(b, 1); W = f.len; K = 15.0
    a, c = 11.0, 21.0
    # left red-brick block
    f.mass("Red", None, a, None, K, 7.8)
    for p in f.cut(None, a, None, K):
        f.m.ring("Stone", p, -.05, .28, 7.8, 8.14)
    f.rect("Stone", 0, a, 4.05, 4.22, 0, .09); f.rect("Stone", 0, a, 7.62, 7.8, 0, .1)
    f.row(.7, a - .7, 4, 1.15, 4.9, 6.35, frame="Frame", v=1, hb=1)
    f.rect("DeepGreen", .2, a - .2, 0, .5, 0, .1)
    f.rect("ShopGlass", .25, a - .25, .5, 2.95, 0, .06)
    for x in (.25, 2.4, 4.4, 6.4, 8.4, a - .25):
        f.rect("Frame", x - .07, x + .07, .5, 2.95, 0, .14)
    f.rect("DeepGreen", 0, a, 2.95, 3.86, 0, .26)
    text(f, a / 2, 3.08, .5, "Waitrose", "White", .32, 6.4)
    # glazed tower
    f.mass("BlueGlass", a, c, None, 9.5, 13.8, 0, "Frame")
    for i in range(9):
        x = a + (c - a) * i / 8
        f.rect("Frame", min(max(x - .08, a), c - .16), min(max(x - .08, a), c - .16) + .16, 0, 13.6, 0, .18)
    for z in (4.4, 8.9, 13.55):
        f.rect("Frame", a, c, z, z + .2, 0, .2)
    f.block("Stone", a - .25, c + .25, 0, 9.75, 13.9, 14.2)
    f.rect("ShopGlass", a + .2, c - .2, .25, 3.5, 0, .06)
    for x in (a + .2, a + 2.9, a + 5.0, a + 7.1, c - .2):
        f.rect("Frame", x - .08, x + .08, .25, 3.6, 0, .16)
    f.rect("Frame", a + 4.3, a + 7.8, .1, 3.1, 0, .12)
    f.rect("Glass", a + 4.6, a + 7.5, .35, 3.0, .12, .14)
    f.rect("DeepGreen", a, c, 3.6, 4.35, 0, .3)
    text(f, (a + c) / 2, 3.7, .46, "Waitrose", "White", .32, 6.6)
    # right red-brick block with stone bay
    f.mass("Red", c, None, None, K, 10.6)
    for p in f.cut(c, None, None, K):
        f.m.ring("Stone", p, -.05, .28, 10.6, 10.95)
    for z in (3.55, 6.75, 10.42): f.rect("Stone", c, W, z, z + .18, 0, .1)
    g = Front(f.m, f.q(c, 0), f.q(W, 0)); L = W - c
    g.row(.5, L - .5, 5, 1.05, 4.45, 5.9, frame="Frame", v=1, hb=1)
    g.row(.5, 2.9, 2, 1.05, 7.4, 8.85, frame="Frame", v=1, hb=1)
    g.row(L - 2.9, L - .5, 2, 1.05, 7.4, 8.85, frame="Frame", v=1, hb=1)
    bay(f, c + L * .5, 3.8, "flat", ((4.25, 5.95), (7.15, 9.0)), mat="Red", z=10.2, d=.5, c=.55, frame="Frame", trim="Stone", zb=3.62)
    g.rect("DeepGreen", 0, L, 0, .5, 0, .1)
    g.rect("ShopGlass", .2, L - .2, .5, 2.95, 0, .06)
    for i in range(6):
        x = .2 + (L - .4) * i / 5
        g.rect("Frame", max(.2, x - .07), min(L - .2, x + .07), .5, 2.95, 0, .14)
    g.rect("DeepGreen", 0, L, 2.95, 3.86, 0, .26)
    text(g, L * .5, 3.08, .5, "Waitrose", "White", .32, 7.4)
    f.mass("Red", None, None, K, None, 3.6, 0, "Roof")


# ------------------------------------------------------------------ 47171 O'Connells house, 47169 Bairstow Eves
H(47171, edge=0, mat="CreamRender", h=9.4, k=9.0, roof="gable", rise=2.5, rmat="Slate", fl=((4.4, 5.85), (7.3, 8.75)), n=2, w=1.1, fr="Frame",
  v=1, hb=1, sign="DeepGreen", words=words1("O'CONNELLS", "White", .34, .5), th=.34, tw=6.2, sfr="DeepGreen", sn=3, door=.5, pil="DeepGreen",
  d=.22, z=2.88, top=3.6, bands=((3.66, 3.8, "Frame"), (6.55, 6.68, "Stone")),
  dormers=((.3, 1.25, .12, .9, "CreamRender", .9), (.7, 1.25, .12, .9, "CreamRender", .9)))
H(47169, edge=2, mat="White", h=6.8, k=8.0, roof="flat", par=.3, fl=((4.4, 5.8),), n=2, w=.95, fr="Frame", v=1, hb=1, sign="BlueSign",
  words=words1("BAIRSTOW EVES", "White", .24, .5), th=.24, tw=4.5, sfr="BlueSign", sn=2, door=.5, pil="BlueSign", d=.2, z=2.85, top=3.5,
  bands=((3.56, 3.68, "Frame"),))


# ------------------------------------------------------------------ 47180 Gimme Shooz in a grey former bank (arched windows, round window, pediment)
@custom(47180)
def b_bank(b):
    f = F(b, 11); W = f.len; K = 11.5
    f.mass("SlateGrey", None, None, None, K, 7.2)
    for p in f.cut(None, None, None, K):
        f.m.ring("White", p, -.05, .3, 7.2, 7.5)
    z = .55
    while z < 3.0:
        f.rect("Stone", .45, W - .45, z, z + .08, 0, .05); z += .42
    for s in (3.0, W / 2, W - 3.0):
        f.round(s, 2.7, .42, 2.15, frame="White", glass="ShopGlass", head=None, seg=8)
        f.arch_band(s, 1.35, 2.15, 1.35, .3, "Stone", 0, .11, 8)
        f.rect("White", s - 1.65, s - 1.37, 0, 2.15, 0, .13)
        f.rect("White", s + 1.37, s + 1.65, 0, 2.15, 0, .13)
    f.rect("Navy", .55, W - .55, 3.62, 4.4, .06, .24)
    text(f, W / 2, 3.72, .54, "Gimme Shooz", "White", .27)
    f.row(1.3, W - 1.3, 5, 1.2, 4.95, 6.35, frame="White", glass="Glass", v=1, hb=1, sill="Stone", head="Stone", t=.11)
    for s in (.16, W / 2 - 3.85, W / 2 + 3.4, W - .66):
        f.rect("White", s, s + .5, 0, 7.2, 0, .18)
    f.rect("White", 0, W, 4.42, 4.58, 0, .12); f.rect("White", 0, W, 6.62, 6.8, 0, .14)
    f.poly("SlateGrey", [(W / 2 - 3.7, 7.5), (W / 2 + 3.7, 7.5), (W / 2, 8.9)], 0, .22)
    f.poly("White", [(W / 2 - 4.0, 7.42), (W / 2 + 4.0, 7.42), (W / 2, 9.1)], 0, .12)
    disc(f, W / 2, 8.05, .56, "White", .28); disc(f, W / 2, 8.05, .4, "BlueGlass", .32)
    f.rect("White", W / 2 - .035, W / 2 + .035, 8.05, 8.35, .32, .36); f.rect("White", W / 2, W / 2 + .26, 8.03, 8.1, .32, .36)
    f.mass("SlateGrey", None, None, K, None, 3.2)


# ------------------------------------------------------------------ 47192 O'Connells white-over-brick shop
H(47192, edge=18, mat="Red", up="White", zup=3.1, h=6.6, k=8.5, roof="gable", rise=2.0, rmat="Slate", fl=((4.3, 5.7),), n=2, w=1.0, fr="Frame",
  v=1, hb=1, sign="Navy", words=words1("O'CONNELLS", "White", .3, .5), th=.3, tw=5.6, sfr="White", sn=2, door=.5, pil="Navy", d=.22,
  z=2.85, top=3.5, bands=((3.56, 3.72, "White"),))


# ------------------------------------------------------------------ 47197 Hattons, carriage arch, Quirks mock-Tudor, The Beauty Room
@custom(47197)
def b_beauty(b):
    f = F(b, 3); W = f.len; K = 10.5
    xs = split_widths(W, [6.0, 5.0, 6.6, 6.6])
    std(b, _f=f, _part=(xs[0], xs[1]), mat="CreamRender", h=8.8, k=K, roof="flat", par=.5, fl=((4.5, 5.9), (7.05, 8.3)), n=2, w=1.05,
        fr="Frame", v=1, hb=1, sign="Black", words=words1("HATTONS", "White", .38, .5), th=.38, tw=4.6, sfr="Black", sn=3, door=.5,
        pil="Black", d=.24, z=2.9, top=3.68, bands=((3.72, 3.88, "Stone"), (8.62, 8.8, "Stone")))
    archway(f, xs[1], xs[2], h=6.6, rise=2.5, K=K, mat="White", rmat="Slate")
    std(b, _f=f, _part=(xs[2], xs[3]), mat="White", h=6.6, k=K, roof="gable", rise=2.5, rmat="Slate", fl=((4.3, 5.7),), n=2, w=1.1,
        fr="Timber", v=1, hb=1, sign="Black", words=words1("QUIRKS", "White", .4, .5), th=.4, tw=4.8, sfr="Black", sn=3, door=.5,
        pil="Timber", d=.22, z=2.82, top=3.5, bands=())
    std(b, _f=f, _part=(xs[3], xs[4]), mat="Red", h=7.3, k=K, roof="flat", par=.45, fl=((4.45, 5.9),), n=2, w=1.1, fr="Frame", v=1,
        hb=1, sign="ShopRed", words=words1("BEAUTY ROOM", "White", .34, .5), th=.34, tw=6.0, sfr="Black", sn=3, door=.5, pil="ShopRed",
        d=.24, z=2.9, top=3.68, bands=((3.74, 3.9, "Frame"),))
    gc = Front(f.m, f.q(xs[2], 0), f.q(xs[3], 0))
    timber_face(gc, 2.86, "Timber", n=3, mid=.5, d=.04, t=.14, z0=3.78)
    planter(f, xs[0] + .9, 1.0, 0, .55); planter(f, xs[4] - .9, 1.0, 0, .55)
    hanging_basket(f, xs[0] + 2.1, 3.55, 1.0)


# ------------------------------------------------------------------ 47204 Colchester Travel, Windows & Doors, Jenningsbet, mock-Tudor bay shop
def _b47204_after(b, fs, xs):
    f = F(b, 1)
    gd = Front(f.m, f.q(xs[3], 0), f.q(xs[4], 0))
    timber_face(gd, 2.86, "Timber", n=3, mid=.5, d=.04, t=.14, z0=3.78)
    oriel(f, (xs[3] + xs[4]) / 2, 2.9, 4.12, 5.9, "White", .5, "Timber", "Glass", 3, "Slate", v=2, hb=1)


add(47204, [
    (7.7, dict(mat="CreamRender", h=6.9, k=10.0, roof="gable", rise=2.2, rmat="Slate", fl=((4.35, 5.8),), n=3, w=1.0, fr="Frame", v=1,
               hb=1, sign="BlueSign", words=words1("COLCHESTER TRAVEL", "White", .25, .5), th=.25, tw=7.0, sfr="BlueSign", sn=3, door=.5,
               pil="BlueSign", d=.22, z=2.85, top=3.52, bands=((3.58, 3.72, "Frame"),))),
    (7.7, dict(mat="White", h=7.0, k=10.0, roof="flat", par=.35, fl=((4.4, 5.85),), n=3, w=1.0, fr="DarkFrame", v=1, hb=1, sign="Black",
               words=words1("WINDOWS & DOORS", "White", .27, .5), th=.27, tw=7.0, sfr="Black", sn=3, door=.5, pil="Black", d=.22,
               z=2.85, top=3.55, bands=((3.6, 3.74, "Frame"),))),
    (7.7, dict(mat="Red", h=7.2, k=10.0, roof="flat", par=.42, fl=((4.45, 5.9),), n=3, w=1.05, fr="Frame", v=1, hb=1, sign="Navy",
               words=words1("JENNINGSBET", "White", .32, .5), th=.32, tw=6.8, sfr="Navy", sn=3, door=.4, pil="Navy", d=.22,
               z=2.88, top=3.6, bands=((3.66, 3.8, "Frame"),))),
    (7.8, dict(mat="Red", up="White", zup=3.1, h=6.6, k=10.0, roof="gable", rise=2.7, rmat="Slate", fl=((4.1, 5.5),), n=2, w=1.0,
               fr="Timber", v=1, hb=1, sign="DeepGreen", words=words1("THE BAY TREE", "White", .3, .5), th=.3, tw=6.4, sfr="Timber",
               sn=3, door=.5, pil="Timber", d=.22, z=2.82, top=3.5, bands=((3.56, 3.74, "Timber"),))),
], edge=1, after=_b47204_after)


# ------------------------------------------------------------------ 47213 Superdrug, 47211 former pharmacy, 47214 Lewis Yates, 47215 Costa
H(47213, edge=0, mat="Red", h=7.4, k=9.5, roof="flat", par=.45, fl=((4.5, 6.0),), n=3, w=1.2, fr="Frame", v=1, hb=1, sign="BlueSign",
  words=words1("Superdrug", "White", .5, .5), th=.5, tw=6.8, sfr="BlueSign", sn=4, door=.35, pil="BlueSign", d=.24, z=2.9, top=3.72,
  bands=((3.76, 3.9, "Stone"),))
H(47211, edge=0, mat="Brown", h=8.6, k=9.5, roof="gable", rise=2.5, rmat="Slate", fl=((4.35, 5.75), (7.0, 8.2)), n=2, w=1.0, fr="Frame", v=1,
  hb=1, sign="Black", words=words1("THE FRAGRANCE SHOP", "White", .24, .5), th=.24, tw=7.0, sfr="Black", sn=3, door=.5, pil="Black",
  d=.22, z=2.85, top=3.5, bands=((3.56, 3.7, "Frame"),), dormers=((.28, 1.25, .15, .85, "Cream", .85), (.72, 1.25, .15, .85, "Cream", .85)))
H(47214, edge=0, mat="Cream", h=8.8, k=10.0, roof="flat", par=.5, fl=((4.45, 5.9), (7.15, 8.35)), n=3, w=1.05, fr="DarkFrame", v=1, hb=1,
  sign="Black", words=words1("LEWIS YATES", "White", .36, .5), th=.36, tw=8.0, sfr="Black", sn=4, door=.5, pil="Black", d=.24, z=2.9,
  top=3.66, bands=((3.7, 3.86, "Stone"),))
H(47215, edge=1, mat="Red", h=9.0, k=10.0, roof="flat", par=.5, fl=((4.5, 5.95), (7.2, 8.5)), n=3, w=1.1, fr="Frame", v=1, hb=1,
  sign="Maroon", words=words1("COSTA COFFEE", "White", .42, .5), th=.42, tw=8.6, sfr="Maroon", sn=5, door=.5, pil="Maroon",
  awn="Maroon", d=.24, z=2.9, top=3.72, bands=((3.78, 3.94, "Stone"), (8.75, 8.98, "Stone")))


# ------------------------------------------------------------------ 47217 The Cater Museum (landmark): cream Georgian shop, gold lettering
@custom(47217)
def b_cater(b):
    f = F(b, 3); W = f.len; K = 9.0
    f.mass("CreamRender", None, None, None, K, 6.6)
    roof(f, 0, W, 0, K, 6.6, 9.0, "Slate", "CreamRender")
    f.rect("Stone", 0, W, 3.32, 3.48, 0, .08)
    f.row(.7, W - .7, 3, 1.0, 4.35, 5.75, frame="Frame", v=1, hb=1, sill="Stone", head="Stone")
    f.shop(.35, W - .35, "Black", "Black", z=2.86, top=3.55, n=4, door=.3, pil="Black", d=.24)
    text(f, W * .54, 3.0, .34, "THE CATER MUSEUM", "Gold", .26, 6.6)
    sign_hang(f, .95, 3.42, .8, .56, "Maroon", "Gold", d=1.15)
    text(f, .95, 3.54, .17, "MUSEUM", "Gold", 1.22, .7)
    lantern(f, W - .55, 2.95, d=.5)
    bench(f, W * .5, 0, 1.15, 1.3)
    hanging_basket(f, 1.15, 3.55, 1.0); hanging_basket(f, W - 1.15, 3.55, 1.0)
    for s in (.2, W - .2):
        f.rect("Stone", s - .11, s + .11, 0, 6.6, 0, .13)
    f.stack(W * .5, K * .5, 8.2, 10.3, "Red")
    f.mass("CreamRender", None, None, K, None, 3.0)
