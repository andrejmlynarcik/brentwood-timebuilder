"""Billericay High Street, right side, north end: Harry's Bar to The Crown."""
from bhs_reg import *
from bhs_right import home


# ------------------------------------------------------------------ 48815 Harry's Bar
H(48815, edge=1, mat="White", h=7.1, k=9.0, roof="gable", rise=2.3, rmat="Slate", fl=((4.4, 5.85),), n=2, w=1.15, fr="DarkFrame", v=1,
  hb=1, sign="Black", words=words1("HARRY'S BAR", "White", .36, .5), th=.36, tw=6.6, sfr="Black", sn=3, door=.5, pil="Black",
  awn="DeepGreen", d=.22, z=2.85, top=3.6, bands=((3.66, 3.8, "Frame"),))


# ------------------------------------------------------------------ 48822 Hackers: modern red brick with a stepped gable, green fascia, teal panels and a weatherboarded bar
@custom(48822)
def b_hackers(b):
    f = F(b, 0); W = f.len; K = 10.0; a = 11.0
    f.mass("Red", None, a, None, K, 7.0)
    f.block("Red", .95, 3.65, 0, 1.0, 7.0, 8.0)
    f.block("Red", 1.8, 2.8, 0, 1.0, 8.0, 9.0)
    for p in f.cut(None, a, None, K):
        f.m.ring("Stone", p, -.05, .27, 7.0, 7.3)
    f.mass("White", a, None, None, K, 6.8)
    for p in f.cut(a, None, None, K):
        f.m.ring("Stone", p, -.05, .26, 6.8, 7.05)
    weatherboard(f, 3.78, 6.65, s0=a + .1, s1=W - .1, mat="Clad", step=.3, d=.028, t=.032)
    f.rect("Teal", a + .05, a + 1.25, 0, 6.78, 0, .12)
    f.rect("Teal", W - 1.3, W - .05, 0, 6.78, 0, .12)
    f.row(.7, a - .7, 4, 1.25, 4.5, 6.0, frame="DarkFrame", glass="BlueGlass", v=1, h=0, sill="Stone")
    f.row(a + 1.8, W - 1.8, 2, 1.2, 4.4, 5.9, frame="DarkFrame", glass="Glass", v=1, hb=1, sill="Frame")
    f.rect("DeepGreen", .25, W - .25, 2.95, 3.86, 0, .28)
    text(f, W / 2, 3.05, .58, "HACKERS", "White", .32)
    f.rect("DarkFrame", .55, a - .5, 0, .32, 0, .12)
    f.rect("ShopGlass", .55, a - .5, .32, 2.92, 0, .05)
    for i in range(7):
        x = min(max(.55 + (a - 1.05) * i / 6 - .055, .55), a - .61)
        f.rect("DarkFrame", x, x + .11, .32, 2.92, 0, .12)
    f.rect("DarkFrame", a + 1.35, a + 1.95, .05, 2.7, 0, .1); f.rect("ShopGlass", a + 1.45, a + 1.85, .5, 2.55, .1, .12)
    f.rect("Black", a + 3.2, W - 1.5, 0, 2.75, 0, .12)
    f.rect("ShopGlass", a + 3.45, W - 1.75, .45, 2.6, .12, .14)
    f.rect("Timber", a + 4.6, a + 5.5, .06, 2.5, .14, .17); f.rect("Glass", a + 4.75, a + 5.35, 1.3, 2.3, .17, .19)
    for s in (2.2, 6.0, 9.4):
        table(f, s, 0, 2.5); umbrella(f, s, 0, 1.8, "Cream", 2.2, 2.4)
    for s in (1.0, a + 2.6, W - 1.0): hanging_basket(f, s, 3.45, 1.05)
    lantern(f, a + 2.55, 2.72, .5); lantern(f, a + 5.75, 2.72, .5)
    sign_hang(f, a + 2.2, 3.5, .7, .5, "DeepGreen", "White", d=1.1)
    f.stack(1.5, K * .5, 8.3, 10.4, "Red", .75, 1.2)
    f.mass("Red", None, a, K, None, 3.4, 0, "Roof"); f.mass("White", a, None, K, None, 3.2, 0, "Roof")


# ------------------------------------------------------------------ 48828 Aaron Domestics
H(48828, edge=0, mat="Red", h=7.2, k=9.5, roof="flat", par=.45, fl=((4.45, 5.9),), n=3, w=1.15, fr="Frame", v=1, hb=1, sign="Black",
  words=words1("AARON DOMESTICS", "White", .36, .5), th=.36, tw=9.0, sfr="DarkFrame", sn=4, door=.5, pil="Black", d=.24, z=2.9,
  top=3.7, bands=((3.74, 3.9, "Stone"),))


# ------------------------------------------------------------------ 48830 Go Vape, barbers, gift room
def _b48830_after(b, fs, xs):
    f = F(b, 0)
    sign_hang(f, xs[0] - .85, 3.55, .62, .5, "Teal", "White", d=1.05)
    hanging_basket(f, xs[1] - .8, 3.5, 1.0); planter(f, xs[2] - .9, 1.0, 0, .5)


add(48830, [
    (6.8, dict(mat="White", h=6.9, k=9.0, roof="gable", rise=2.2, rmat="Slate", fl=((4.35, 5.8),), n=2, w=1.05, fr="DarkFrame", v=1,
               hb=1, sign="Teal", words=words1("GO VAPE", "White", .42, .5), th=.42, tw=4.6, sfr="Teal", sn=3, door=.5, pil="Teal",
               d=.22, z=2.85, top=3.55, bands=((3.6, 3.74, "Frame"),))),
    (6.8, dict(mat="Red", h=7.1, k=9.0, roof="flat", par=.42, fl=((4.4, 5.85),), n=2, w=1.05, fr="Frame", v=1, hb=1, sign="Black",
               words=words1("THE BARBER SHOP", "White", .26, .5), th=.26, tw=6.0, sfr="Black", sn=3, door=.5, pil="Black", d=.22,
               z=2.85, top=3.55, bands=((3.6, 3.74, "Frame"),))),
    (6.8, dict(mat="CreamRender", h=6.9, k=9.0, roof="gable", rise=2.1, rmat="Slate", fl=((4.35, 5.8),), n=2, w=1.05, fr="Frame", v=1,
               hb=1, sign="DeepGreen", words=words1("THE GIFT ROOM", "White", .32, .5), th=.32, tw=6.0, sfr="DeepGreen", sn=3,
               door=.5, pil="DeepGreen", d=.22, z=2.85, top=3.55, bands=((3.6, 3.74, "Frame"),))),
], edge=0, after=_b48830_after)


# ------------------------------------------------------------------ 49232 Natures Table, Bellfontaines, Bellac Nails, dental practice, mock-Tudor pantry
def _b49232_after(b, fs, xs):
    f = F(b, 3)
    for x in (xs[3] + .16, xs[4] - .6): f.rect("White", x, x + .44, 0, 8.8, 0, .16)
    f.rect("White", xs[3] + .6, xs[4] - .6, 6.08, 6.95, 0, .1)
    clock(f, (xs[2] + xs[3]) / 2, 6.28, .38, "Black", "Cream", .3)
    hanging_basket(f, xs[0] + 1.0, 3.55, 1.0); hanging_basket(f, xs[1] - .9, 3.55, 1.0)
    planter(f, xs[1] + 1.0, 1.0, 0, .55); planter(f, xs[2] - 1.0, 1.0, 0, .55)
    ge = Front(f.m, f.q(xs[4], 0), f.q(xs[5], 0)); L = xs[5] - xs[4]
    timber_face(ge, 2.62, "Timber", n=3, mid=.5, d=.04, t=.14, z0=3.84)
    g = cross(f, xs[4] + .05, xs[5] - .05, 0, 3.6, 6.6, 8.9, "Slate", "White", .18, "Timber")
    gable_timber(g, 6.6, 8.9, "Timber", n=3, d=.06, t=.14)
    g.win(L / 2, .85, 6.95, 7.75, frame="Frame", glass="Glass", v=1, hb=1, sill=None)


add(49232, [
    (6.8, dict(mat="CreamRender", h=7.0, k=10.0, roof="flat", par=.35, fl=((4.4, 5.85),), n=2, w=1.1, fr="DarkFrame", v=1, hb=1,
               sign="DeepGreen", words=words1("NATURES TABLE", "White", .3, .5), th=.3, tw=6.0, sfr="DeepGreen", sn=3, door=.5,
               pil="DeepGreen", d=.22, z=2.85, top=3.58, bands=((3.62, 3.76, "Frame"),))),
    (6.8, dict(mat="White", h=6.8, k=10.0, roof="gable", rise=2.2, rmat="Slate", fl=((4.3, 5.75),), n=2, w=1.05, fr="Frame", v=1,
               hb=1, sign="BlueSign", words=words1("BELLFONTAINES", "White", .3, .5), th=.3, tw=6.1, sfr="BlueSign", sn=3, door=.5,
               pil="BlueSign", awn="BlueSign", d=.22, z=2.84, top=3.55, bands=((3.6, 3.74, "BlueSign"),))),
    (6.8, dict(mat="White", h=6.8, k=10.0, roof="gable", rise=2.0, rmat="Slate", fl=((4.35, 5.75),), n=2, w=1.0, fr="Frame", v=1,
               hb=1, sign="Pink", words=words1("BELLAC NAILS", "White", .34, .5), th=.34, tw=5.9, sfr="White", sn=3, door=.5,
               pil="Pink", d=.22, z=2.84, top=3.54, bands=((3.58, 3.72, "Frame"),))),
    (6.8, dict(mat="Concrete", h=8.8, k=10.0, roof="flat", par=.3, fl=((4.4, 5.9), (7.1, 8.3)), n=3, w=1.25, fr="White", glass="BlueGlass",
               v=1, hb=0, sign="BlueSign", words=words1("BILLERICAY DENTAL", "White", .26, .5), th=.26, tw=6.0, sfr="White", sn=3,
               door=.5, pil="Concrete", d=.22, z=2.9, top=3.68, bands=((3.72, 3.86, "White"),), sill="White")),
    (6.8, dict(mat="White", h=6.6, k=10.0, roof="flat", par=.25, ring=False, fl=((4.3, 5.8),), n=2, w=1.05, fr="Timber", v=1,
               hb=1, sign="Black", words=words1("THE OLDE PANTRY", "White", .28, .5), th=.28, tw=6.2, sfr="Timber", sn=3, door=.5,
               pil="Timber", d=.22, z=2.85, top=3.55, bands=((3.6, 3.76, "Timber"),))),
], edge=3, after=_b49232_after)


# ------------------------------------------------------------------ 49243 small green-fronted shop; houses set back to the north; small newsagent; The Crown
H(49243, edge=0, mat="Red", h=6.9, k=8.5, roof="gable", rise=2.2, rmat="Slate", fl=((4.35, 5.8),), n=3, w=.95, fr="Frame", v=1, hb=1,
  sign="DeepGreen", words=words1("OLIVE & CO", "White", .34, .5), th=.34, tw=5.8, sfr="DeepGreen", sn=3, door=.5, pil="DeepGreen",
  d=.22, z=2.85, top=3.5, bands=((3.56, 3.7, "Frame"),))
home(49253, 2, mat="CreamRender", L="hip", R="hip", rmat="RedTile", rise=2.6, up_w=(.28, .72), ww=1.1, style=dict(v=0, h=1),
     gw=(.24, .76), gww=1.2, gz=(.9, 2.3), dr=.5, po="gable", pm="RedTile", dm="DeepGreen", stacks=((.98, .5),), main=8.6)
home(49238, 0, mat="Red", L="gable", R="hip", rmat="Slate", rise=2.7, up_w=(.3, .74), ww=1.0, style=dict(v=1, h=1),
     bays=((.3, 2.4, "hip", dict(fl=((.8, 2.35), (3.65, 4.95)), z=5.25, rise=1.1)),), dr=.76, po="arch", dm="Navy",
     stacks=((.55, .5),), main=8.4)
home(49251, 9, mat="Stock", L="gable", R="hip", rmat="RedTile", rise=2.5, up_w=(.28, .72), ww=1.05, style=dict(v=1, h=1),
     gw=(.24, .74), gww=1.3, gz=(.9, 2.3), dr=.5, po="gable", pm="RedTile", dm="DeepGreen", stacks=((.02, .5),), main=8.6)
H(49235, edge=2, mat="White", h=6.5, k=7.5, roof="gable", rise=2.0, rmat="Slate", fl=((4.25, 5.6),), n=2, w=.95, fr="DarkFrame", v=1, hb=1,
  sign="Navy", words=words1("BILLERICAY NEWS", "White", .22, .5), th=.22, tw=6.0, sfr="Navy", sn=2, door=.5, pil="Navy", d=.2,
  z=2.78, top=3.36, bands=((3.42, 3.56, "Frame"),))


@custom(49242)
def b_crown(b):
    f = F(b, 4); W = f.len; K = 10.5
    f.mass("Stock", None, None, None, K, 6.8)
    roof(f, 0, W, 0, K, 6.8, 9.6, "Slate", "Stock", hl=1, hr=1)
    f.rect("Stone", 0, W, 3.3, 3.46, 0, .08)
    f.row(.8, W - .8, 4, 1.0, 4.3, 5.8, frame="Frame", v=1, hb=1, head="Stone")
    f.shop(.3, W - .3, "DeepGreen", "DeepGreen", z=2.9, top=3.68, n=4, door=.45, pil="DeepGreen", d=.24)
    text(f, W * .52, 3.02, .44, "THE CROWN", "Gold", .3, 6.6)
    sign_hang(f, 1.0, 3.5, .8, .6, "DeepGreen", "Gold", d=1.15)
    text(f, 1.0, 3.62, .2, "THE CROWN", "Gold", 1.25, .72)
    for s in (.9, W - .9): hanging_basket(f, s, 3.5, 1.05)
    for s in (3.2, W - 3.2): table(f, s, 0, 2.0)
    for s in (W * .45 - 1.0, W * .45 + 1.0): lantern(f, s, 2.78, .5)
    f.stack(W * .5, K * .45, 8.3, 10.8, "Red", .75, 1.3)
    f.mass("Stock", None, None, K, None, 3.0, 0, "Roof")
