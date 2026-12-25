"""Billericay High Street, west / left side (northbound: south end to north end)."""
from bhs_reg import *


def doorcase(f, s, mat="Frame", w=1.5, z=2.9, ped=True, d=.3):
    f.rect("Stone", s - w / 2 - .25, s + w / 2 + .25, 0, .14, 0, d + .35)
    f.rect(mat, s - w / 2, s + w / 2, .14, z, 0, d)
    f.rect("Dark", s - w * .36, s + w * .36, .14, z - .25, 0, d + .03)
    f.rect(mat, s - w / 2 - .18, s + w / 2 + .18, z - .14, z, 0, d + .08)
    if ped:
        f.tri(mat, s - w / 2 - .2, s + w / 2 + .2, z, z + .5, d + .02)


def disc(f, s, z, r, mat, d=.15, seg=20):
    f.poly(mat, [(s + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)], 0, d)


# ------------------------------------------------------------------ 46714 Police Station (set back behind forecourt)
@custom(46714)
def b_police(b):
    f = F(b, 3); W = f.len; K = 12.0
    f.mass("Red", None, None, None, K, 7.4)
    f.hip(0, W, 0, K, 7.4, 10.4, "Slate", over=.35)
    f.mass("Red", None, None, K, None, 4.0)
    f.rect("Stone", 0, W, 3.15, 3.4, 0, .09)
    f.rect("Frame", 0, W, 7.28, 7.48, 0, .14)
    for t in (1, 3, 5, 7, 9):
        f.win(W * t / 10, 1.2, 4.5, 6.2, frame="Frame", glass="Glass", v=1, hb=1)
    doorcase(f, W * .5, "Frame", w=1.55, z=3.0)
    f.win(W * .3, 1.2, 1.1, 3.0, frame="Frame", v=1, hb=1)
    f.win(W * .7, 1.2, 1.1, 3.0, frame="Frame", v=1, hb=1)
    f.rect("Navy", W * .5 - 1.7, W * .5 + 1.7, 4.2, 4.72, 0, .14)
    text(f, W * .5, 4.3, .28, "POLICE STATION", "White", .17, 3.0)
    for s in (.35, W - .35):
        f.stack(s, K * .5, 8.0, 11.2, "Red", .7, 1.2)
    for s in (1.6, W - 1.6):
        f.win(s, 1.1, 4.5, 6.2, frame="Frame", v=1, hb=1)


# ------------------------------------------------------------------ 47144 modern red-brick schools ministry with grey canopy
@custom(47144)
def b_schools(b):
    f = F(b, 9); W = f.len; K = 13.0
    f.mass("Red", None, None, None, K, 6.8)
    f.mass("Red", None, None, K, None, 3.2)
    for p in f.cut(None, None, None, K):
        f.m.ring("Stone", p, -.05, .28, 6.8, 7.12)
    # grey zinc-clad left bay
    f.rect("Zinc", .15, 5.4, 0, 5.1, 0, .14)
    for z in (1.25, 2.5, 3.75, 5.0):
        f.rect("SlateGrey", .15, 5.4, z, z + .06, .12, .16)
    f.row(1.0, 4.6, 2, 1.25, 3.3, 4.75, frame="DarkFrame", glass="BlueGlass", sill="Zinc")
    # canopy and glazed entrance
    f.rect("Grey", .0, 13.2, 2.86, 3.12, 0, 1.45)
    for x in (9.8, 13.05):
        f.rect("Grey", x - .08, x + .08, 0, 2.9, 1.3, 1.42)
    f.rect("ShopGlass", 5.55, 12.7, .25, 2.86, 0, .06)
    for x in (5.55, 7.3, 9.05, 10.8, 12.7):
        f.rect("DarkFrame", x - .06, x + .06, .25, 2.86, 0, .12)
    f.rect("DarkFrame", 7.0, 8.7, .06, 2.55, 0, .1)
    f.rect("Frame", 7.25, 8.45, .5, 2.4, .1, .14)
    f.strip(6.2, W - 1.0, 4.35, 5.85, 8, frame="DarkFrame", glass="BlueGlass")
    f.rect("Black", 5.55, 13.1, 3.14, 3.68, 0, .18)
    text(f, 9.3, 3.24, .3, "SCHOOLS MINISTRY", "White", .22, 6.6)
    f.row(14.2, W - 1.0, 5, 1.35, 4.35, 5.85, frame="DarkFrame", glass="BlueGlass", v=1, h=0)
    f.row(14.2, W - 1.0, 4, 1.1, 1.15, 2.45, frame="DarkFrame", glass="Glass", v=1, h=0, sill="Stone")


# ------------------------------------------------------------------ 47137 Billericay Library (set back)
@custom(47137)
def b_library(b):
    f = F(b, 3); W = f.len; K = 13.0
    f.mass("Buff", None, None, None, K, 6.2)
    f.mass("Buff", None, None, K, None, 3.0)
    for p in f.cut(None, None, None, K):
        f.m.ring("Stone", p, -.05, .28, 6.2, 6.55)
    f.row(1.1, 8.6, 4, 1.0, 1.15, 4.9, frame="DarkFrame", glass="BlueGlass", sill="Stone", v=1, h=2)
    f.rect("ShopGlass", 9.8, 17.0, .22, 3.1, 0, .06)
    for x in (9.8, 12.2, 14.6, 17.0):
        f.rect("DarkFrame", x - .07, x + .07, .22, 3.1, 0, .12)
    f.rect("DarkFrame", 12.2, 14.6, .05, 2.7, 0, .1)
    f.rect("Frame", 12.6, 13.2, .4, 2.55, .1, .14)
    f.rect("Frame", 13.6, 14.2, .4, 2.55, .1, .14)
    f.rect("Zinc", 9.0, 17.8, 3.14, 3.72, 0, 1.05)
    f.rect("Black", 9.6, 17.2, 3.82, 4.44, 0, .18)
    text(f, 13.4, 3.94, .33, "BILLERICAY LIBRARY", "White", .22, 6.8)
    f.row(18.2, W - .9, 2, 1.1, 1.15, 4.9, frame="DarkFrame", glass="BlueGlass", sill="Stone", v=1, h=2)
    f.rect("Stone", 0, W, 5.35, 5.5, 0, .1)


# ------------------------------------------------------------------ 47151 Georgian red-brick house with canted bay and pedimented door
@custom(47151)
def b_georgian(b):
    f = F(b, 3); W = f.len; K = 11.0
    f.mass("Red", None, None, None, K, 6.8)
    roof(f, 0, W, 0, K, 6.8, 9.25, "Slate", "Red")
    bay(f, 2.1, 2.5, "hip", fl=((.9, 2.55), (4.1, 5.65)), mat="Red", z=6.15, d=.55, c=.5, rmat="Slate", frame="Frame", gab="Frame")
    f.rect("Frame", 0, W, 3.3, 3.48, 0, .08)
    f.win(5.45, 1.1, 1.0, 2.65, frame="Frame", v=1, h=1)
    f.win(5.45, 1.1, 4.2, 5.75, frame="Frame", v=1, h=1)
    f.win(8.1, 1.1, 4.2, 5.75, frame="Frame", v=1, h=1)
    doorcase(f, 8.1, "Frame", w=1.35, z=2.85)
    f.stack(W * .2, K * .45, 8.1, 10.6, "Red")
    f.mass("Red", None, None, K, None, 3.0)


# ------------------------------------------------------------------ 47152 MM Clinic (single-storey white shopfront)
H(47152, mat="White", h=3.85, k=6.5, roof="flat", par=.34, fl=(), sign="DeepGreen", words=words1("MM CLINIC", "White", .36, .5),
  th=.36, tw=3.6, z=2.55, top=3.18, sfr="DeepGreen", sn=3, door=.25, pil="DeepGreen", d=.2, s0m=.05, s1m=.05, rmat_rear="White",
  bands=((3.56, 3.86, "DeepGreen"),))


# ------------------------------------------------------------------ 47147 black weatherboarded Property Specialists with white oriel
@custom(47147)
def b_property(b):
    f = F(b, 7); W = f.len; K = 8.2
    f.mass("Dark", None, None, None, K, 7.2)
    roof(f, 0, W, 0, K, 7.2, 9.5, "Slate", "Dark")
    f.shop(.1, W - .1, "BlueSign", "White", z=2.85, top=3.6, n=4, door=.3, pil="BlueSign", d=.22)
    text(f, W * .5, 2.96, .3, "PROPERTY SPECIALISTS", "White", .26, 8.4)
    weatherboard(f, 3.8, 7.05, mat="SlateGrey", step=.33, d=.03, t=.035)
    oriel(f, W * .22, 2.45, 4.0, 6.15, "White", .5, "Frame", "Glass", 3, "Slate")
    f.win(W * .62, 1.05, 4.35, 5.9, frame="Frame", v=1, hb=1)
    f.win(W * .84, 1.05, 4.35, 5.9, frame="Frame", v=1, hb=1)
    f.rect("Frame", 0, W, 3.72, 3.84, 0, .08)
    f.mass("Dark", None, None, K, None, 3.2)


# ------------------------------------------------------------------ 47148 cream rendered cottage, Abbotts
@custom(47148)
def b_abbotts(b):
    f = F(b, 0); W = f.len
    std(b, edge=0, mat="CreamRender", h=6.6, roof="gable", rise=2.3, rmat="Slate", k=9.5, fl=((4.25, 5.7),), n=2, w=1.1,
        fr="Frame", v=1, hb=1, sill="Frame", sign="Navy", words=words1("ABBOTTS", "White", .34, .5), th=.34, tw=4.8,
        z=2.85, top=3.5, sfr="White", sn=2, door=.5, pil="Navy", d=.2, bands=((3.6, 3.72, "Frame"),))
    f = F(b, 0)
    railings(f, .15, W - .15, z=0, h=.8, k=-.65)
    f.stack(W * .5, 9.5 * .5, 8.4, 10.6, "CreamRender")


# ------------------------------------------------------------------ 47146 big red-brick three-storey block with grey upper storey and three shops
add(47146, [
    (8.5, dict(mat="Red", up="Grey", zup=6.95, h=10.0, k=11.5, roof="flat", par=.5, fl=((4.35, 5.95), (7.3, 8.8)), n=3, w=1.05,
               fr="Frame", v=1, hb=1, sign="Navy", words=words1("BAIRSTOW EVES", th=.33), th=.33, tw=7.6, sfr="DarkFrame", sn=4,
               door=.35, pil="Navy", d=.22, z=2.9, top=3.65, bands=((3.7, 3.85, "Stone"),))),
    (9.0, dict(mat="Red", up="Grey", zup=6.95, h=10.0, k=11.5, roof="flat", par=.5, fl=((4.35, 5.95), (7.3, 8.8)), n=3, w=1.05,
               fr="Frame", v=1, hb=1, sign="BlueSign", words=words1("LLOYDS PHARMACY", th=.3), th=.3, tw=8.1, sfr="DarkFrame", sn=4,
               door=.35, pil="BlueSign", d=.22, z=2.9, top=3.65, bands=((3.7, 3.85, "Stone"),))),
    (10.0, dict(mat="Red", up="Grey", zup=6.95, h=10.0, k=11.5, roof="flat", par=.5, fl=((4.35, 5.95), (7.3, 8.8)), n=4, w=1.05,
                fr="Frame", v=1, hb=1, sign="DeepGreen", words=words1("GREGGS", th=.4), th=.4, tw=6.6, sfr="DeepGreen", sn=4,
                door=.5, pil="DeepGreen", d=.22, z=2.9, top=3.65, bands=((3.7, 3.85, "Stone"),))),
], edge=5)


# ------------------------------------------------------------------ 47141 Poundland (modern brick, zinc upper storey)
H(47141, mat="Red", up="Zinc", zup=4.1, h=8.3, k=12.0, roof="flat", par=.35, fl=((5.0, 6.75),), n=4, w=1.9,
  fr="DarkFrame", glass="BlueGlass", v=1, hb=0, sign="Navy", words=words1("POUNDLAND", "White", .46, .5), th=.46, tw=8.2,
  z=3.05, top=3.95, sfr="DarkFrame", sn=5, door=.35, pil="Navy", d=.25, bands=((3.95, 4.1, "Frame"),), sill="Zinc")


# ------------------------------------------------------------------ 47164 The Red Lion
@custom(47164)
def b_redlion(b):
    f = F(b, 1); W = f.len; K = 10.4
    f.mass("White", None, None, None, K, 6.6)
    roof(f, 0, W, 0, K, 6.6, 9.25, "Tile", "White")
    for s in (W * .2, W * .5, W * .8):
        f.win(s, 1.05, 4.3, 5.85, frame="DarkFrame", v=1, hb=1, sill="Frame")
    f.rect("Frame", 0, W, 3.62, 3.78, 0, .1)
    f.rect("Black", .05, W - .05, 0, 2.86, 0, .1)
    for s in (W * .2, W * .8):
        f.rect("Frame", s - 1.05, s + 1.05, .45, 2.55, .1, .14)
        f.rect("ShopGlass", s - .95, s + .95, .55, 2.45, .14, .16)
        f.rect("DarkFrame", s - .04, s + .04, .55, 2.45, .16, .19)
    f.rect("DarkFrame", W * .5 - .62, W * .5 + .62, 0, 2.72, .1, .15)
    f.rect("Maroon", W * .5 - .48, W * .5 + .48, .06, 2.55, .15, .19)
    f.rect("Glass", W * .5 - .3, W * .5 + .3, 1.5, 2.4, .19, .21)
    f.rect("Black", .4, W - .4, 2.92, 3.62, .08, .26)
    text(f, W * .5, 3.04, .42, "THE RED LION", "Gold", .32, 7.4)
    # red lion bracket figure and hanging sign
    sign_hang(f, 1.25, 3.25, .8, .55, "Navy", "Gold", d=1.15)
    text(f, 1.25, 3.34, .22, "RED LION", "Gold", 1.24, .72)
    f.rect("RedSign", W * .5 - .35, W * .5 + .35, 3.7, 4.05, .02, .14)
    f.rect("Gold", W * .5 - .08, W * .5 + .08, 3.62, 3.72, .02, .18)
    for s in (W * .09, W * .91):
        hanging_basket(f, s, 3.5, 1.1)
    for s in (2.9, W - 2.7):
        table(f, s, 0, 2.1)
    f.stack(W * .2, K * .5, 8.0, 10.5, "Red", .75, 1.3)
    f.stack(W * .8, K * .5, 8.0, 10.5, "Red", .75, 1.3)
    f.mass("White", None, None, K, None, 3.0)


# ------------------------------------------------------------------ 47168 The Tooth Club and Sayers (white render + red brick with dormer)
add(47168, [
    (6.25, dict(mat="White", h=7.0, roof="gable", rise=2.3, rmat="Slate", k=9.5, fl=((4.4, 5.9),), n=2, w=1.15,
                fr="DarkFrame", v=1, hb=1, sign="Teal", words=words1("THE TOOTH CLUB", "White", .27, .5), th=.27, tw=5.4,
                sfr="White", sn=2, door=.5, pil="Teal", d=.22, z=2.85, top=3.5, bands=((3.58, 3.72, "Frame"),))),
    (6.25, dict(mat="Red", h=7.2, roof="gable", rise=2.4, rmat="Slate", k=9.5, fl=((4.45, 5.95),), n=2, w=1.1,
                fr="Frame", v=1, hb=1, sign="RedSign", words=words1("SAYERS", "White", .42, .5), th=.42, tw=4.8,
                sfr="DarkFrame", sn=2, door=.5, pil="RedSign", d=.22, z=2.85, top=3.55, bands=((3.6, 3.72, "Frame"),),
                dormers=dorm_std((.5,), 1.45, .2, .9, "Cream", .95))),
], edge=18)


# ------------------------------------------------------------------ 47173 Esquires (white weatherboard over black shopfront)
@custom(47173)
def b_esquires(b):
    f = F(b, 5); K = 9.5
    std(b, edge=5, mat="White", h=6.9, roof="gable", rise=2.35, rmat="Slate", k=K, fl=((4.4, 5.9),), n=2, w=1.15,
        fr="DarkFrame", v=1, hb=1, sign="Black", words=words1("ESQUIRES", "White", .4, .5), th=.4, tw=5.8,
        sfr="White", sn=3, door=.3, pil="Black", d=.22, z=2.85, top=3.55, bands=((3.58, 3.76, "Black"),))
    f = F(b, 5)
    weatherboard(f, 3.8, 6.85, mat="Clad", step=.3, d=.028, t=.03)


# ------------------------------------------------------------------ 47178 Iceland
H(47178, mat="Red", h=7.6, k=11.0, roof="flat", par=.55, fl=((4.55, 6.1),), n=4, w=1.15, fr="Frame", v=1, hb=1,
  sign="RedSign", words=words1("Iceland", "White", .5, .5), th=.5, tw=7.6, z=2.95, top=3.88, sfr="DarkFrame", sn=5,
  door=.35, pil="RedSign", d=.25, bands=((7.3, 7.52, "Frame"), (3.9, 4.02, "Frame")), edge=2)


# ------------------------------------------------------------------ 47195 New Look (white weatherboard, dark fascia)
@custom(47195)
def b_newlook(b):
    f = F(b, 1); K = 9.5
    std(b, edge=1, mat="White", h=6.8, roof="gable", rise=2.2, rmat="Slate", k=K, fl=((4.3, 5.8),), n=3, w=.95,
        fr="DarkFrame", v=1, hb=1, sign="Black", words=words1("NEW LOOK", "White", .4, .5), th=.4, tw=5.2,
        sfr="White", sn=3, door=.35, pil="Black", d=.22, z=2.85, top=3.5, bands=((3.55, 3.72, "Black"),))
    f = F(b, 1)
    weatherboard(f, 3.8, 6.75, mat="SlateGrey", step=.3, d=.028, t=.03)


# ------------------------------------------------------------------ 47198 One Stop
H(47198, mat="White", h=6.9, roof="gable", rise=2.2, rmat="Slate", k=9.0, fl=((4.4, 5.85),), n=2, w=1.15,
  fr="DarkFrame", v=1, hb=1, sign="DeepGreen", words=words1("ONE STOP", "White", .4, .5), th=.4, tw=4.8,
  sfr="DeepGreen", sn=2, door=.72, pil="DeepGreen", d=.22, z=2.85, top=3.5, edge=5, bands=((3.58, 3.72, "White"),))


# ------------------------------------------------------------------ 47201 ASK Italian (white gable front, green shopfront and emblem)
@custom(47201)
def b_ask(b):
    f = F(b, 1); W = f.len; K = 10.5
    f.mass("White", None, None, None, K, 6.3)
    g = cross(f, 0, W, 0, K, 6.3, 6.3 + 4.3, "Slate", "White", .25, "Timber")
    f.mass("White", None, None, K, None, 3.0)
    f.row(.9, W - .9, 3, 1.25, 4.35, 5.95, frame="DeepGreen", glass="Glass", sill="Frame", v=1, hb=1)
    # gable decorations
    for s, a, c in ((0, 6.3, 10.6), (W, 6.3, 10.6)):
        g.poly("Timber", [(s, 6.3), (s + (.18 if s == 0 else -.18), 6.3), (W / 2 + (.09 if s == 0 else -.09), 10.6), (W / 2, 10.6)], 0, .08)
    g.rect("Timber", 1.2, W - 1.2, 6.55, 6.72, 0, .08)
    g.rect("Timber", W / 2 - .08, W / 2 + .08, 6.72, 8.1, 0, .08)
    disc(g, W / 2, 7.55, .58, "DeepGreen", .12)
    text(g, W / 2, 7.38, .38, "ASK", "White", .17, 1.5)
    f.shop(.25, W - .25, "DeepGreen", "DeepGreen", z=2.9, top=3.6, n=5, door=.5, pil="DeepGreen", d=.22)
    text(f, W * .5, 3.0, .42, "ASK ITALIAN", "White", .27, 6.2)
    f.rect("Frame", 0, W, 3.78, 3.92, 0, .1)


# ------------------------------------------------------------------ 47207 Santander, Post Office and Caffe Nero (wide block)
def _b47207_after(b, fs, xs):
    f = F(b, 1)
    weatherboard(f, 3.9, 6.35, s0=.2, s1=xs[1] - .2, mat="Clad", step=.32, d=.028, t=.032)
    pillarbox(f, xs[1] + xs[2] - xs[1] - 1.3, k=-1.0)


add(47207, [
    (13.0, dict(mat="White", h=6.6, k=12.0, roof="hip", rmat="RedTile", rise=3.3, fl=((4.4, 5.85),), n=3, w=1.35,
                fr="Frame", v=1, hb=1, sign="RedSign", words=words1("Santander", "White", .5, .5), th=.5, tw=5.8,
                sfr="RedSign", sn=4, door=.5, pil="Frame", d=.25, z=2.85, top=3.65, bands=((3.7, 3.84, "Frame"),))),
    (9.5, dict(mat="White", up="Black", zup=3.55, h=4.3, k=9.5, roof="flat", par=.22, cope="Black", fl=(), sign="Black",
               words=words1("POST OFFICE", "White", .35, .5), th=.35, tw=7.2, sfr="Black", sn=4, door=.35, pil="Black",
               d=.2, z=2.95, top=3.5, ring=True)),
    (12.7, dict(mat="Red", h=7.1, k=11.0, roof="flat", par=.42, fl=((4.35, 5.85),), n=3, w=1.15, fr="DarkFrame",
                v=1, hb=1, sign="BlueSign", words=words1("CAFFE NERO", "White", .38, .5), th=.38, tw=6.4,
                sfr="DarkFrame", sn=4, door=.35, pil="Navy", d=.22, z=2.85, top=3.55, bands=((3.6, 3.72, "Frame"),))),
], edge=1, after=_b47207_after)


# ------------------------------------------------------------------ 47216 N Shelley, Kodak Express and Toni&Guy (rich terrace)
def _b47216_after(b, fs, xs):
    f = F(b, 2)
    # iron balconettes in front of the twin sashes of unit B
    for c in (xs[1] + .4 + (xs[2] - xs[1] - .8) * .25, xs[1] + .4 + (xs[2] - xs[1] - .8) * .75):
        f.balcony(c - 1.15, c + 1.15, 4.34, out=.36, mat="Black", rail="Black")
    # black-and-white timber framing over unit C
    gc = Front(f.m, f.q(xs[2], 0), f.q(xs[3], 0))
    timber_face(gc, 3.22, "Timber", n=4, mid=.5, d=.032, t=.13, z0=3.8)


add(47216, [
    (8.2, dict(mat="Red", h=7.0, k=10.5, roof="flat", par=.45, fl=((4.4, 5.85),), n=3, w=1.05, fr="Frame", v=1, hb=1,
               sign="DarkFrame", words=words1("N SHELLEY", "White", .35, .5), th=.35, tw=5.8, sfr="Frame", sn=3,
               door=.3, pil="DarkFrame", d=.22, z=2.85, top=3.55, bands=((3.6, 3.72, "RedSign"),))),
    (8.5, dict(mat="Red", h=7.2, k=10.5, roof="flat", par=.45, fl=((4.5, 5.95),), n=2, w=1.15, fr="Frame", v=1, hb=1,
               sign="ShopRed", words=words1("KODAK EXPRESS", "Yellow", .31, .5), th=.31, tw=6.4, sfr="DarkFrame", sn=3,
               door=.5, pil="ShopRed", d=.22, z=2.9, top=3.6, bands=((3.64, 3.78, "Frame"),))),
    (9.0, dict(mat="White", h=7.1, k=10.5, roof="flat", par=.25, fl=((4.4, 5.9),), n=3, w=1.05, fr="Timber", v=1, hb=1,
               sign="Black", words=words1("TONI&GUY", "White", .42, .5), th=.42, tw=5.2, sfr="Black", sn=3,
               door=.5, pil="Timber", d=.22, z=2.85, top=3.55, bands=((3.6, 3.75, "Timber"),))),
], edge=2, after=_b47216_after)


# ------------------------------------------------------------------ 48788 long terrace (NU ROSE, Anthony Formal Wear, bridal, Amico, Holly, boutique)
def _b48788_after(b, fs, xs):
    f = F(b, 10)
    f.balcony(.95, 7.05, 4.34, out=.33, mat="Black", rail="Black")
    # wedding dress silhouettes in the bridal shop glass (unit C windows)
    c0, c1 = xs[2], xs[3]
    for c in (c0 + .4 + (c1 - c0 - .8) * .25, c0 + .4 + (c1 - c0 - .8) * .75):
        f.poly("Dress", [(c - .42, .62), (c + .42, .62), (c + .28, 1.15), (c + .14, 2.12), (c + .24, 2.45), (c - .24, 2.45), (c - .14, 2.12), (c - .28, 1.15)], .085, .105)
        f.poly("Blush", [(c - .14, 1.2), (c + .14, 1.2), (c + .11, 2.12), (c - .11, 2.12)], .105, .12)
    # brick-quoined pilasters on the Amico unit
    for s in (xs[3] + .05, xs[4] - .38):
        f.rect("Red", s, s + .33, 0, 7.3, 0, .11)


add(48788, [
    (8.0, dict(mat="Red", h=7.1, k=10.5, roof="flat", par=.45, fl=((4.45, 5.9),), n=2, w=1.15, fr="Frame", v=1, hb=1,
               sign="Black", words=words1("NU ROSE", "White", .36, .5), th=.36, tw=4.6, sfr="DarkFrame", sn=3, door=.25,
               pil="Black", d=.22, z=2.9, top=3.6, bands=((3.64, 3.76, "Frame"),))),
    (8.2, dict(mat="CreamRender", h=7.2, k=10.5, roof="flat", par=.3, fl=((4.45, 5.95),), n=2, w=1.25, fr="Frame", v=1, hb=1,
               sign="Grey", words=words1("ANTHONY FORMAL WEAR", "White", .23, .5), th=.23, tw=7.4, sfr="Frame", sn=3,
               door=.5, pil="DarkFrame", d=.22, z=2.9, top=3.6, bands=((3.64, 3.76, "Frame"),))),
    (8.0, dict(mat="White", h=7.0, k=10.5, roof="flat", par=.4, fl=((4.4, 5.85),), n=2, w=1.1, fr="Frame", v=1, hb=1,
               sign="Black", words=words1("THE BRIDAL ROOM", "White", .25, .5), th=.25, tw=7.0, sfr="Black", sn=3,
               door=.25, pil="Black", d=.22, z=2.9, top=3.6, bands=((3.64, 3.76, "Frame"),))),
    (11.0, dict(mat="CreamRender", h=7.3, k=10.5, roof="flat", par=.45, fl=((4.55, 6.05),), n=3, w=1.1, fr="Frame", v=1, hb=1,
                sign="DeepGreen", words=words1("AMICO ITALIAN", "White", .37, .5), th=.37, tw=7.6, sfr="DeepGreen", sn=4,
                door=.5, pil="DeepGreen", awn="DeepGreen", d=.22, z=2.9, top=3.65, bands=((3.68, 3.82, "Frame"),))),
    (8.0, dict(mat="White", h=7.0, roof="gable", rise=2.2, rmat="Slate", k=10.5, fl=((4.4, 5.85),), n=2, w=1.15, fr="DarkFrame",
               v=1, hb=1, sign="Green", words=words1("HOLLY & CO", "White", .35, .5), th=.35, tw=5.6, sfr="White", sn=3,
               door=.5, pil="Green", d=.22, z=2.85, top=3.55, bands=((3.58, 3.72, "Frame"),))),
    (6.1, dict(mat="Red", h=6.9, k=10.5, roof="flat", par=.4, fl=((4.35, 5.8),), n=2, w=1.05, fr="Frame", v=1, hb=1,
               sign="SkyBlue", words=words1("THE BOUTIQUE", "White", .25, .5), th=.25, tw=5.3, sfr="DarkFrame", sn=2,
               door=.35, pil="SkyBlue", awn="SkyBlue", d=.22, z=2.85, top=3.5, bands=((3.54, 3.66, "Frame"),))),
], edge=10, after=_b48788_after)


# ------------------------------------------------------------------ 48803 The Blue Boar (Georgian brick house + black and white striped bar front)
@custom(48803)
def b_blueboar(b):
    f = F(b, 3); W = f.len; K = 12.0; a = 7.0
    # Georgian half
    f.mass("Red", None, a, None, K, 7.2)
    roof(f, 0, a, 0, K, 7.2, 9.4, "Slate", "Red")
    f.rect("Frame", 0, a, 3.42, 3.58, 0, .08)
    for t in (.18, .5, .82):
        f.win(a * t, 1.05, 4.45, 5.9, frame="Frame", v=1, hb=1)
    f.win(a * .2, 1.0, 1.0, 2.65, frame="Frame", v=1, hb=1)
    f.win(a * .8, 1.0, 1.0, 2.65, frame="Frame", v=1, hb=1)
    doorcase(f, a * .5, "Frame", w=1.35, z=2.82, ped=False)
    f.rect("Black", .75, a - .75, 3.08, 3.7, 0, .2)
    text(f, a * .5, 3.16, .34, "THE BLUE BOAR", "Gold", .25, 5.5)
    railings(f, .15, a - .15, z=0, h=.82, k=-.45)
    # modern bar front
    f.mass("White", a, None, None, K, 7.8)
    for p in f.cut(a, None, None, K):
        f.m.ring("White", p, -.05, .25, 7.8, 8.15)
    g = Front(f.m, f.q(a, 0), f.q(W, 0)); L = W - a
    g.rect("ShopGlass", .1, L - .1, .14, 2.95, 0, .05)
    for i in range(6):
        x = .1 + (L - .2) * i / 5
        g.rect("Black", x - .055, x + .055, .14, 2.95, 0, .1)
    g.rect("Black", .1, L - .1, 0, .14, 0, .12)
    g.rect("Black", 0, L, 2.95, 3.82, 0, .22)
    text(g, L / 2, 3.1, .46, "The Blue Boar", "Gold", .27)
    n = 14; u = (L - .1) / n
    for i in range(n):
        g.rect("Black" if i % 2 == 0 else "White", .05 + i * u, .05 + (i + 1) * u, 3.82, 5.62, 0, .1)
    g.rect("BlueGlass", .05, L - .05, 5.62, 7.55, 0, .07)
    for i in range(7):
        x = .05 + (L - .1) * i / 6
        g.rect("Black", x - .045, x + .045, 5.62, 7.55, 0, .12)
    f.mass("Red", None, a, K, None, 3.0)
    f.mass("White", a, None, K, None, 3.2)


# ------------------------------------------------------------------ 49205 Flamingo (white modern bar with blue-glass upper band)
@custom(49205)
def b_flamingo(b):
    f = F(b, 2); W = f.len; K = 10.5
    f.mass("White", None, None, None, K, 4.65)
    f.mass("BlueGlass", None, None, None, K, 7.2, 4.65)
    for p in f.cut(None, None, None, K):
        f.m.ring("White", p, -.06, .3, 7.2, 7.75)
    f.rect("Frame", 0, W, 4.55, 4.72, 0, .14)
    f.rect("Frame", 0, W, 7.02, 7.22, 0, .14)
    for i in range(6):
        x = .2 + (W - .4) * i / 5
        f.rect("DarkFrame", max(0, x - .05), min(W, x + .05), 4.72, 7.02, 0, .16)
    f.shop(.15, W - .15, "Black", "DarkFrame", z=2.9, top=3.62, n=6, door=.5, pil="Black", d=.24)
    text(f, W / 2, 3.04, .46, "FLAMINGO", "Pink", .3, 6.4)
    f.mass("White", None, None, K, None, 3.2)


# ------------------------------------------------------------------ 49216 Caffe Deli, F.E. Farrer and Cloud 9
def _b49216_after(b, fs, xs):
    f = F(b, 2)
    gb = Front(f.m, f.q(xs[1], 0), f.q(xs[2], 0))
    timber_face(gb, 2.98, "Timber", n=3, mid=.5, d=.032, t=.13, z0=3.76)
    f.balcony(xs[2] + .8, xs[3] - .8, 4.46, out=.36, mat="Black", rail="Black")
    for s in (xs[2] + 1.1, xs[3] - 1.1):
        planter(f, s, 1.1, 0, .55, "DarkFrame", "Leaf")


add(49216, [
    (8.0, dict(mat="CreamRender", h=6.9, roof="gable", rise=2.2, rmat="Slate", k=9.0, fl=((4.4, 5.85),), n=3, w=1.05,
               fr="DarkFrame", v=1, hb=1, sign="BrownSign", words=words1("CAFE DELI", "White", .38, .5), th=.38, tw=5.4,
               sfr="BrownSign", sn=3, door=.5, pil="BrownSign", d=.22, z=2.9, top=3.6, bands=((3.64, 3.76, "Cream"),))),
    (7.0, dict(mat="White", h=6.8, k=9.0, roof="flat", par=.25, fl=((4.4, 5.85),), n=2, w=1.15, fr="Timber", v=1, hb=1,
               sign="Black", words=words1("F.E. FARRER", "White", .35, .5), th=.35, tw=5.8, sfr="Black", sn=3,
               door=.3, pil="Timber", d=.22, z=2.85, top=3.52, bands=((3.54, 3.72, "Timber"),))),
    (8.6, dict(mat="Red", h=7.5, k=9.0, roof="flat", par=.42, fl=((4.55, 6.05),), n=3, w=1.1, fr="Frame", v=1, hb=1,
               sign="Black", words=words1("CLOUD9", "White", .46, .5), th=.46, tw=4.6, sfr="Black", sn=3, door=.4,
               pil="Black", awn="DeepGreen", d=.22, z=2.9, top=3.62, bands=((3.68, 3.82, "Frame"),))),
], edge=2, after=_b49216_after)


# ------------------------------------------------------------------ 49217 JEM Studios (three gabled cottages, set back)
@custom(49217)
def b_jem(b):
    f = F(b, 24); W = f.len; K = 9.5
    xs = split_widths(W, [7.21, 7.3, 7.59])
    mats = [("CreamRender", "Slate", "DeepGreen"), ("Red", "Tile", "Black"), ("CreamRender", "Slate", "DeepGreen")]
    for i in range(3):
        m, rm, sc = mats[i]
        gs, g = gable_shop(f, xs[i], xs[i + 1], 5.0, 2.7, mat=m, wall=m, rmat=rm, K=K, shop=True, sign=sc, sfr="DarkFrame",
                           words=words1(["JEM STUDIOS", "HAIR & BEAUTY", "JEM STUDIOS"][i], "White", .29), th=.29, tw=4.9,
                           z=2.55, top=3.2, door=.35 if i % 2 == 0 else .65, pil=sc, win=(3.35, 4.6), ww=1.1,
                           fr="Frame", glass="Glass", v=1, hb=1, nwin=2, d=.2)
        if i == 1:
            timber_face(gs, .62, "Timber", n=3, mid=.5, d=.03, t=.12, z0=3.24)
    f.mass("Red", None, None, K, None, 2.8)


# ------------------------------------------------------------------ 49228 The Railway
@custom(49228)
def b_railway(b):
    f = F(b, 0); W = f.len; K = 9.0
    f.mass("Red", None, None, None, K, 6.6)
    roof(f, 0, W, 0, K, 6.6, 9.3, "Slate", "Red")
    for t in (.15, .38, .62, .85):
        f.win(W * t, 1.05, 4.2, 5.75, frame="Frame", v=1, hb=1)
    f.rect("Stone", 0, W, 3.38, 3.56, 0, .08)
    f.shop(.1, W - .1, "DeepGreen", "DeepGreen", z=2.95, top=3.72, n=4, door=.5, pil="DeepGreen", d=.24)
    text(f, W / 2, 3.06, .42, "THE RAILWAY", "White", .3, 7.4)
    f.stack(W * .83, K * .45, 8.0, 10.7, "Red")
    f.stack(W * .12, K * .45, 8.0, 10.5, "Red")
    sign_hang(f, W - 1.05, 3.45, .8, .55, "DeepGreen", "White", d=1.15)
    for s in (.8, W - .8):
        hanging_basket(f, s, 3.45, 1.0)
    f.mass("Red", None, None, K, None, 3.0)
