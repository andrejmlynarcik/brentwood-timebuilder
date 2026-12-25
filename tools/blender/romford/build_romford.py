"""Romford town centre plots. Run: blender --background --python build_romford.py [-- id id ...]"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from rf_core import *

F1, F2 = (4.4, 6.1), (7.2, 8.7)
PLAIN = dict(v=0, sill=None)


def b64002(b):
    fr, rest = band(b, [11, 12, 13, 0, 1, 2, 3, 4], 11)
    b.mass("Brown", rest, 0, 4.5)
    signs = ["RedSign", "Green", "BlueSign", "BlueSign", "Grey", "Black", "Navy", "Maroon"]
    i = 0
    for f, n in zip(fr[:3], (1, 3, 4)):
        for j in range(n):
            s0, s1 = f.len * j / n, f.len * (j + 1) / n; c = (s0 + s1) / 2; bay = i % 5 in (0, 3)
            f.unit(s0, s1, "Red", 8.6, 12, 2, 1.25, ((6.7, 8.1),) if bay else ((4.3, 6.1), (6.7, 8.1)), signs[i], None, sn=2, head="White", sill=None)
            if bay:
                f.gable(s0 + .2, s1 - .2, -.02, 6, 8.6, 11.3)
                f.win(c, .9, 9, 10.1, sill=None)
                f.rect("White", c - 1.4, c + 1.4, 4, 6.3, 0, .7); f.out(.7).win(c, 2.4, 4.5, 6.1, v=2, sill=None)
            i += 1
        f.ridge(0, f.len, 0, 11, 8.6, 10.8, "Slate")
        for j in range(1, n + 1, 2): f.stack(f.len * j / n - .5, 5.5, 9.5, 12.2)
    signs = ["RedSign", "Black", "BlueSign", "White", "Green", "Grey", "Dark", "Black", "Dark"]
    i = 0
    for f in fr[3:]:
        last = f is fr[-1]
        f.mass("Crimson" if last else "Brown", None, None, None, None, 9.5)
        f.rect("Concrete", 0, f.len, 3.6, 3.8, 0, 1.3)
        f.cope(0, f.len, 9.5, "Concrete", .35)
        n = 2 if f.len < 15 else 3
        for j in range(n):
            s0, s1 = f.len * j / n, f.len * (j + 1) / n
            f.shop(s0 + .15, s1 - .15, "Dark" if last else signs[i % 8], n=2, z=2.8, top=3.5); i += 1
            if last: f.rect("Dark", s0 + .5, s1 - .5, .3, 2.7, 0, .13)
            stair = j == 1
            if stair:
                f.rect("Turquoise", s0 + .3, s0 + 2.3, 3.9, 9.1, 0, .1); f.rect("Glass", s0 + .8, s0 + 1.8, 5, 8.6, 0, .13)
            for z in (4.5, 7.2):
                f.row(s0 + (2.4 if stair else .2), s1 - .2, 2, 1.9, z, z + 1.4, sill=None)
        f.balcony(f.len * .8 - 1.6, f.len * .8 + 1.6, 6.75, 1.1, "White", "White")


def b64232(b):
    b.mass("Red", b.o, 0, 9.2)
    a, c = b.front(4, 5), b.front(5, 0)
    for f, n in ((a, 4), (c, 6)):
        f.rect("Cream", 0, f.len, 0, 3.8, 0, .1)
        f.rect("Stone", 0, f.len, 3.8, 4.1, 0, .3)
        for i in range(n):
            s = f.len * (i + .5) / n
            f.rect("Dark", s - .95, s + .95, .5 if i % 3 else 0, 3.1, 0, .14)
            e = f.len * i / n
            f.rect("Cream", e, e + .35, 0, 3.8, 0, .24)
        f.rect("Stone", 0, f.len, 6.55, 6.75, 0, .08)
        f.row(0, f.len, n, 1.15, 4.6, 6.2, h=1); f.row(0, f.len, n, 1.15, 7.1, 8.7, h=1)
        f.cope(0, f.len, 9.2, "Stone", .3, .2)
    a.rect("Crimson", a.len / 2 - .75, a.len / 2 + .75, 4.5, 6.3, 0, .06)
    w = a.len / 2
    for g0 in (0, w):                                    # two half-timbered gables on the High Street
        m = g0 + w / 2
        a.gable(g0, g0 + w, -.02, 6.5, 9.2, 12.4, "Tile", "Cream", .12)
        o = a.out(.03)
        for s, t in ((m - 1.8, 10), (m - .9, 11), (m + .9, 11), (m + 1.8, 10)): o.rect("Dark", s - .08, s + .08, 9.2, t, 0, .06)
        o.win(m, 1.3, 9.6, 10.9, sill=None, frame="Dark"); o.rect("Dark", g0 + .3, g0 + w - .3, 9.2, 9.4, 0, .08)
        for d in (-1, 1): o.poly("Dark", [(m, 12.1), (m, 12.42), (m + d * (w / 2 + .1), 9.2), (m + d * (w / 2 - .2), 9.2)][::d], 0, .1)
    c.hip(.2, c.len - 6.6, .2, 11, 9.2, 11.2, "Tile", 0, 2.4)
    c.stack(6, 6, 10.5, 13.2)


def b64255(b):
    poly = b.o[2:19]
    f = b.front(18, 2)
    f.src = poly
    f.mass("Stock", None, None, 12, None, 7)
    L, e1, e2 = f.len, 15, 36
    f.mass("Stock", None, e1, None, 12, 8)
    f.mass("Stock", e1, e2, None, 12, 9.5)
    f.mass("Stock", e2, None, None, 12, 7.6)
    for i in range(2):
        s0 = 7.5 * i; c = s0 + 3.75
        f.gable(s0, s0 + 7.5, -.05, 12, 8, 10.6, "Slate", "Stock", .12)
        for d in (-2.3, 0, 2.3):
            f.round(c + d, 1.4, .9 if i or d else 0, 2.7, head="Stone")
            f.win(c + d, 1.2, 4.6, 6.7, h=1, head="Red")
        f.round(c, .8, 8.5, 9.1)
    f.rect("Stone", 0, e1, 3.9, 4.1, 0, .1)
    for i in range(3):
        s0 = e1 + 7 * i; c = s0 + 3.5
        f.gable(s0, s0 + 7, -.05, 12, 9.5, 12.2, "Slate", "Stock", .12)
        for d in (-2, 2):
            f.round(c + d, 1.6, .9, 2.8, head="Red")
            f.win(c + d, 1.2, 4.9, 6.9, h=1, head="Red")
        f.poly("Frame", Model.ngon(10, .62, c, 8.1), 0, .06)
        f.poly("Glass", Model.ngon(10, .5, c, 8.1), 0, .08)
        f.round(c, .7, 10, 10.6)
    f.rect("Red", e1, e2, 4.1, 4.35, 0, .1)
    f.rect("Red", e1, e2, 7.2, 7.4, 0, .1)
    f.arch(e2 + 4, 2, 2.9, 1.6, "Dark", "Red", .35, 8)
    f.ridge(e2, L, 0, 12, 7.6, 10, "Slate", "Stock", .25)
    f.row(e2 + 7, L - .3, 3, 1.2, 1, 3, h=1, head="Red")
    f.row(e2 + .5, L - .3, 5, 1.2, 4.8, 6.6, h=1, head="Red")
    e = b.front(17, 18)
    e.row(1, e.len - 1, 6, 1.3, 1, 3, sill=None)
    e.row(1, 20, 4, 1.3, 4.3, 6, sill=None)


def b67882(b):
    (s, c, n), rest = band(b, [5, 6, 0, 1], 9)
    b.mass("Brown", rest, 0, 8)
    s.unit(0, 22, "Stone", 12, None, 0, cope=None)
    s.shop(.2, 11, "Purple", n=4); s.shop(11.2, 21.8, "Purple", n=4)
    for z in (4.3, 6.9, 9.4):
        for i in range(4): s.strip(.6 + 5.3 * i, 5.4 + 5.3 * i, z, z + 1.8, 4, "DarkFrame")
    s.cope(0, 22, 12, "Stone", .5, .25)

    def georg(f, s0, s1, nb, signs):
        f.mass("Red", None if s0 < .1 else s0, None, None, None, 10.5)
        w = (s1 - s0) / nb
        for i in range(nb):
            x = s0 + w * (i + .5)
            if i == nb // 2:
                f.rect("Stone", x - w * .45, x + w * .45, 3.6, 10.5, 0, .12)
                g = f.out(.12)
            else: g = f
            g.round(x, 1.3, 4.4, 6.2, head="Stone")
            g.win(x, 1.2, 7.8, 9.5, h=1, head="Stone")
            f.block("White", x - .7, x + .7, .8, 2.2, 10.7, 12.4)
            Front(b, f.q(x - .7, .8), f.q(x + .7, .8)).win(.7, 1, 11, 12.1, sill=None)
        for i, sg in enumerate(signs): f.shop(s0 + (s1 - s0) * i / len(signs) + .1, s0 + (s1 - s0) * (i + 1) / len(signs) - .1, sg, n=3, pil="Stone")
        f.cope(s0, s1, 10.6, "Stone", .4, .35)
        f.hip(s0, s1, .1, 8.8, 10.6, 13.3, "Slate", 0, 1.6)
    georg(s, 22, s.len, 5, ("Black", "Crimson"))
    georg(c, 0, c.len, 3, ("Crimson",))
    n.unit(0, 8, "Red", 10.5, None, 3, 1.1, ((4.4, 6.4), (7.8, 9.5)), "Dark", head="Stone")
    n.rect("Stone", .3, 2.3, 0, 3.6, 0, .3); n.out(.3).rect("Dark", .7, 1.9, 0, 2.6, 0, .05)
    n.unit(8, 17, "Dark", 10, None, 0, sign="BlueSign", cope=None)
    for z in (4.3, 7.1): n.strip(8.4, 16.6, z, z + 1.7, 5, "Grey"); n.rect("Cream", 8.4, 16.6, z + 1.7, z + 2.5, 0, .06)
    n.unit(17, n.len, "White", 10, None, 0, sign="Black")
    for z in (4.2, 7.1): n.strip(17.3, n.len - .3, z, z + 2.3, 5, "DarkFrame")


def b64247(b):
    b.lite = .06
    (f,), rest = band(b, [6, 7], 13)
    g = b.front(7, 8); g.src = rest
    P, L = 135.8, f.len
    # brick shops with slate roofs (west)
    for a, c, sg in ((0, 28, ("Navy", "Grey", "Green")), (28, 57, ("White", "Maroon", "Black"))):
        f.mass("Brown", a or None, c, None, None, 8.8); f.ridge(a + .05, c - .05, 0, 12.6, 8.8, 11.8, "Slate", "Brown", .2)
        f.rect("Stone", a, c, 3.7, 3.9, 0, .1)
        for z in (4.6, 7): f.row(a + .4, c - .4, 7, 1.4, z, z + 1.5, sill=None)
        for i, s in enumerate(sg): f.shop(a + (c - a) * i / 3 + .3, a + (c - a) * (i + 1) / 3 - .3, s, n=3)
    # concrete block over an arcade
    f.mass("Concrete", 57, 95, None, None, 7.9); f.mass("Concrete", 57, 95, 2.4, None, 10.9, 7.9)
    f.rect("Dark", 57, 95, 0, 3.4, 0, .05); f.rect("ShopGlass", 57.4, 94.6, .4, 2.9, 0, .1); f.rect("Concrete", 57, 95, 3.4, 4.3, 0, 1.3)
    for i in range(6): f.rect("Concrete", 57 + 7.48 * i, 57.6 + 7.48 * i, 0, 3.4, 0, 1.3)
    t = Front(b, f.q(57, 2.4), f.q(95, 2.4))
    f.rect("Dark", 57, 95, 4.35, 5.2, 0, .06); f.rect("White", 57, 95, 7.7, 8, 0, .4); f.rect("Skylight", 57.1, 94.9, 8, 8.9, .3, .36)
    for i in range(5):
        f.strip(57.3 + 7.6 * i, 64.3 + 7.6 * i, 5.2, 6.9, 4); t.strip(.6 + 7.6 * i, 6.8 + 7.6 * i, 8.4, 10.4, 2, "White")
    # brick blocks with stepped parapets, then the cream house
    for i, (h, s) in enumerate(((10.4, "RedSign"), (11.2, "Navy"), (10.4, "Maroon"))):
        a = 95 + 10.9 * i
        f.unit(a, a + 10.9, "Red", h, None, 4, 1.2, ((4.5, 6.4), (7.6, 9.2)), s, sill=None, head="Stone", sn=3)
    f.unit(127.7, P, "Cream", 9.8, None, 3, 1.2, ((4.5, 6.3), (7.3, 8.8)), "Dark", awn="RedSign", sill=None)
    # Golden Lion
    f.mass("White", P, None, None, None, 9.2)
    f.hip(P + .4, L - .4, .5, 12.5, 9.2, 11, "Tile", 0, 3); f.cope(P, L, 9.2, "White", .6, .25)
    for q, a, c, n in ((f, P, L, 4), (g, 0, 12.6, 3)):
        for z in (4.4, 7): q.row(a + .2, c - .2, n, 1.2, z, z + 1.6, h=1, sill=None, frame="Black", head="Black")
        q.rect("Dark", a, c, 0, .7, 0, .1); q.row(a + (2.8 if q is f else .3), c - .3, 3, 1.7, 1, 2.8, v=2, sill=None, frame="Black")
        q.rect("Dark", a + .4, c - .4, 3, 3.6, 0, .15)
    f.rect("Dark", P + .5, P + 2.8, 0, 2.9, 0, .06)
    # long low range in North Street
    g.mass("White", None, 29, None, 9, 5.8); g.mass("White", 29, 38, None, 9, 5.2); g.mass("White", 38, None, None, 9, 4.5); g.mass("Brown", None, None, 9, None, 6.5)
    g.hip(13.2, 28.9, .1, 8.8, 5.8, 8.8, "Tile", .3); g.hip(29.1, 37.9, .1, 8.8, 5.2, 7.8, "Tile", .25); g.hip(38.1, g.len - .1, .1, 8.8, 4.5, 6.8, "Tile", .2)
    g.rect("Black", 13, g.len, 0, .7, 0, .06)
    g.rect("Black", 13, 29, 3, 3.3, 0, .35)
    for i in range(12): g.rect("Black", 13.6 + 1.33 * i, 13.8 + 1.33 * i, 2.8, 3, 0, .3)
    g.row(13.5, 28.5, 5, 1.6, 3.8, 5.1, v=2, sill=None, frame="Black"); g.row(13.5, 28.5, 5, 1.6, 1, 2.5, v=2, sill=None, frame="Black")
    for i in range(6): g.rect("Clad", 29, g.len, 3 + .28 * i, 3.04 + .28 * i, 0, .04)
    g.row(29.4, 37.6, 3, 1.2, 3.4, 4.7, sill=None, frame="Black"); g.row(29.4, 44.8, 5, 1.4, .9, 2.4, sill=None, frame="Black")
    f.stack(P + 1.2, 6.5, 9.5, 12); g.stack(28, 4.5, 7.2, 10.4)


def b67884(b):
    f = b.front(1, 2)
    f.mass("Brown", None, 20, None, 12, 10.2)
    f.mass("Brown", 20, 28.1, None, 12, 12); f.mass("Brown", 28.1, None, None, None, 12)
    # Lloyds Bank hall: brick base, green fascia and canopy, tall glazing above
    f.rect("Stone", 0, 20, 0, .6, 0, .12); f.rect("Dark", 8.6, 11.4, 0, 2.9, 0, .1)
    f.row(.6, 8, 3, 1.5, 1.1, 2.7, sill=None, frame="DarkFrame"); f.row(12, 19.4, 3, 1.5, 1.1, 2.7, sill=None, frame="DarkFrame")
    f.rect("DeepGreen", 0, 20, 3.1, 4, 0, .3); f.rect("White", 0, 20, 4, 4.15, 0, 1.2)
    for i in range(6): f.strip(3.33 * i + .3, 3.33 * i + 3.05, 4.5, 9, 3, "DarkFrame")
    for i in range(7): f.rect("Stone", max(3.33 * i - .3, 0), min(3.33 * i + .3, 20), 4.15, 9.4, 0, .3)
    f.rect("Stone", 0, 20, 9.4, 10.2, 0, .4)
    # corner building
    m = b.front(3, 4)
    for q, a, n in ((f, 20, 6), (m, 0, 3)):
        L = q.len
        q.rect("Stone", a, L, 0, 3.9, 0, .12); q.rect("Stone", a, L, 3.9, 4.2, 0, .3)
        o = q.out(.12)
        o.row(a, L, n, 1.5, .9, 3.2, sill=None, frame="DarkFrame")
        for i in range(n + 1):
            x = min(max(a + (L - a) * i / n, a + .22), L - .22); o.rect("Stone", x - .22, x + .22, 0, 3.8, 0, .16)
        q.row(a, L, n, 1.25, 4.9, 7.1, h=1, sill=None, head="Stone")
        q.row(a, L, n, 1.25, 8.3, 10.2, h=1, sill=None, head="Stone")
        q.cope(a, L, 12, "Stone", .6, .4)
    f.hip(20.2, f.len - .3, .3, 11.8, 12, 14, "Slate", 0, 3.5)
    e = b.front(4, 5); e.row(.5, e.len - .5, 3, 1.2, 4.9, 7, sill=None); e.row(.5, e.len - .5, 3, 1.2, 8.3, 10.2, sill=None)
    # Market Place row: The Lamb, then two brick buildings
    g = b.front(5, 6)
    g.src = f.cut(None, 28.1, 12, None)
    g.mass("Brown", None, None, 9, None, 7)
    g.mass("White", None, 14, None, 9, 6.2); g.ridge(0, 14, .1, 9, 6.2, 8.6, "Slate", "White", .1)
    for s0 in (0, 9.4):
        g.rect("White", s0, s0 + 4.6, 0, 6.2, 0, .3)
        g.gable(s0, s0 + 4.6, -.3, 4, 6.2, 7.9, "Slate", "White", .15)
        g.out(.3).poly("Black", [(s0 - .1, 5.95), (s0 + 2.3, 7.65), (s0 + 4.7, 5.95), (s0 + 4.7, 6.3), (s0 + 2.3, 8), (s0 - .1, 6.3)], 0, .12)
        for z0, z1 in ((.9, 2.6), (4, 5.7)): g.out(.3).win(s0 + 2.3, 1.6, z0, z1, v=1, sill=None, frame="Black")
    g.rect("Black", 0, 14, 3, 3.6, 0, .45); g.rect("Black", 4.8, 9.2, 5.9, 6.5, 0, .2)
    g.win(7, 1.6, 4, 5.7, sill=None, frame="Black"); g.win(7, 2.6, 0, 2.7, v=2, sill=None, frame="Black")
    g.unit(14, 22, "Red", 9.6, 9, 4, 1.2, ((7.2, 8.7),), "Purple", None, sill="Stone", frame="Dark")
    for s in (16, 20):
        g.rect("Dark", s - 1.2, s + 1.2, 4.2, 6.4, 0, .6); g.out(.6).win(s, 2.2, 4.5, 6.2, v=2, sill=None, frame="Dark")
        g.gable(s - 2, s + 2, -.02, 9, 9.6, 11, "Slate", "Red")
    g.unit(22, g.len, "Orange", 9.8, 9, 3, 1.3, (F1, F2), "White", cope=None, head="Buff", sill="Buff")
    g.gable(22, g.len, -.05, 9, 9.8, 12.6, "Tile", "Orange", .15); g.rect("Buff", 22, g.len, 9.6, 9.9, 0, .2); g.out(.05).round((22 + g.len) / 2, .9, 10.4, 11, "Buff")
    e = b.front(6, 7); e.row(9, e.len, 1, 1.2, 4.4, 6, sill=None)


def b64261(b):
    b.mass("Red", b.o, 0, 3); b.mass("White", b.o, 3, 5.9)
    f = b.front(0, 1); L = f.len
    f.hip(.1, L - .1, .1, 10, 5.9, 8.8, "Tile", .4, 2.6)
    for i in range(8): f.rect("Clad", 0, L, 3.2 + .34 * i, 3.24 + .34 * i, 0, .04)
    for x in (L * .3, L * .7):
        f.block("White", x - .8, x + .8, .6, 3, 6.1, 7.6, "Tile")
        Front(b, f.q(x - .8, .6), f.q(x + .8, .6)).win(.8, 1.2, 6.4, 7.4, sill=None)
    f.rect("White", .8, 3.2, 3.3, 5.6, 0, .7)
    f.out(.7).win(2, 2, 3.8, 5.3, v=2, sill=None); f.rect("Tile", .7, 3.3, 5.6, 5.8, 0, .85)
    f.row(3.8, L - .3, 2, 1.5, 3.8, 5.3, sill=None)
    f.shop(.4, L - .4, "White", n=4, z=2.4, top=2.95, awn="RedSign", pil="Red")
    for i, j in ((3, 0), (1, 2)):
        g = b.front(i, j); g.row(1, g.len - 1, 3, 1.1, 3.8, 5.2, sill=None); g.row(1, g.len - 1, 2, 1.1, 1, 2.3, sill=None)


def b64248(b):
    b.mass("Dark", b.o, 0, 4); b.mass("Concrete", b.o, 4, 21)
    top = Model.inset([b.o[i] for i in (0, 1, 2, 5, 6)], 2)
    b.mass("Grey", top, 21, 24)
    fs = [b.front(5, 6), b.front(6, 0), b.front(0, 1), b.front(1, 2)]
    for f, n in zip(fs, (3, 4, 4, 4)):
        L = f.len
        f.rect("Concrete", 0, L, 3.7, 4.2, 0, .3)
        for i in range(n): f.rect("ShopGlass" if i % 2 else "Clad", L * i / n + .25, L * (i + 1) / n - .25, .3, 3.4, 0, .08)
        for k in range(6):
            z = 4.9 + 2.8 * k
            f.row(.8, L - .3, n, 1.7, z, z + 1.8, v=0 if f in fs[2:] else 1, sill=None, frame="DarkFrame")
    f = fs[1]
    f.rect("Concrete", 0, .5, 0, 25, 0, 1.3)
    f.balcony(L * 0 + 5, 9, 7.4, 1.2, "Grey")
    for k in range(1, 6): f.balcony(5, 9, 7.4 + 2.8 * k, 1.2, "Grey")
    for k in range(6):                                   # curved balconies on the south corner
        z = 7.2 + 2.8 * k
        arc = Model.ngon(12, 5.6, 5.6, -10.2)
        b.prism("White", arc, z - .2, z)
        b.ring("Skylight", arc, 0, .08, z, z + 1)


def b64264(b):
    f = b.front(0, 1); r = b.front(2, 3); L = f.len
    for s0, s1, mat, h, nf, n in ((0, 20, "Tan", 19, 5, 4), (20, 42, "GreyBrick", 19.4, 5, 4), (42, 64, "Red", 13, 3, 4)):
        f.mass(mat, s0 or None, s1, None, None, h)
        f.rect("Concrete", s0, s1, 3.75, 4, 0, .2)
        f.cope(s0, s1, h, "Dark", .2, .12)
        w = (s1 - s0) / n
        for k in range(nf):
            z = 4.6 + 3 * k
            for i in range(n):
                x = s0 + w * (i + .5)
                if i % 3 == 2:                           # recessed balcony
                    f.rect("Dark", x - 1.7, x + 1.7, z - .5, z + 1.95, 0, .04); f.rect("Clad", x - 1.7, x + 1.7, z - .5, z + .5, 0, .1)
                else: f.win(x, 2.0, z, z + 1.7, v=1, sill=None, frame="DarkFrame")
            r.row(L - s1 + .5, L - s0 - .5, 3, 2.6, z, z + 1.5, frame="DarkFrame", **PLAIN)
        f.strip(s0 + .4, s1 - .4, 0, 3.4, 6, "DarkFrame", "ShopGlass", .15); f.rect("Dark", s0 + .4, s1 - .4, 3.1, 3.75, 0, .18)
    w = (L - 64) / 4                                     # 1930s row: brown brick between two white ends
    for i, sg in enumerate(("Purple", "Black", "RedSign", "Crimson")):
        a = 64 + w * i
        f.unit(a, a + w, "White" if i in (0, 3) else "Brown", 10, None, 2, 1.7, (F1, F2), sg, sill=None, cope="Concrete", sn=2)
    e = b.front(1, 2); e.row(1, e.len - 1, 4, 1.5, 4.4, 6, **PLAIN); e.row(1, e.len - 1, 4, 1.5, 7.2, 8.7, **PLAIN)
    e = b.front(3, 0)
    for k in range(5): e.row(1, e.len - 1, 3, 1.6, 4.7 + 3 * k, 6.4 + 3 * k, frame="DarkFrame", **PLAIN)


def b64243(b):
    o = b.o
    tower, low = [o[i] for i in (2, 3, 4, 5, 6, 7)], [o[0], o[1], o[2], o[7]]
    H, T = 15.4, 49
    b.mass("Clad", low, 0, 3.8); b.mass("Orange", low, 3.8, H); b.mass("Dark", Model.inset(low, 2), H, 18.5)
    for f, front in ((b.front(1, 2), 1), (b.front(7, 0), 1), (b.front(0, 1), 0)):
        L, n = f.len, 8 if front else 3
        for k in range(4):
            z = 4.6 + 2.85 * k
            f.row(.8, L - .8, n, 1.9, z - .4, z + 1.7, v=1 if front else 0, sill=None, frame="DarkFrame")
            if front and k:
                for a in (.12, .56): f.balcony(L * a, L * (a + .3), z - .5, 1.3, "Dark", "Dark")
        f.rect("Concrete", 0, L, 3.6, 3.9, 0, .15)
        for i in range(n): f.rect("Dark" if i % 3 else "ShopGlass", L * i / n + .8, L * (i + 1) / n - .8, .2, 3, 0, .06)
        g = Front(b, f.q(2, 2), f.q(L - 2, 2)); g.strip(1, g.len - 1, H + .5, H + 2.4, 8 if front else 3, "Clad")
    b.mass("Grey", tower, 0, 4.6); b.mass("OrangeClad", tower, 4.6, T); b.mass("Clad", Model.inset(tower, 4), T, T + 2)
    for i, j in ((3, 4), (4, 5), (5, 6), (2, 3)):
        f = b.front(i, j); L = f.len
        f.rect("Concrete", 0, L, 4.3, 4.9, 0, .25); f.rect("Clad", 0, L, T - .6, T + .1, 0, .15)
        if L < 6: continue
        for k in range(6): f.rect("Dark" if k % 2 else "BlueGlass", L * (k + .12) / 6, L * (k + .5) / 6, 5.4, T - 1.2, 0, .08)
        for k in range(1, 15): f.rect("OrangeClad", 0, L, 4.6 + 2.95 * k, 4.95 + 2.95 * k, 0, .14)
        f.row(0, L, 4, 3.4, .3, 3.8, sill=None, frame="Dark", v=1)
    f = b.front(3, 4); L = f.len
    f.rect("BlueGlass", L - 3.6, L - .1, 5, T - 1, 0, .2)
    g = b.front(4, 5)
    for k in range(1, 14): g.balcony(.1, 3.6, 4.9 + 2.95 * k, 1.3, "Clad", "Skylight")


def b64259(b):
    f = b.front(7, 0); L = f.len
    b.mass("Brown", b.o, 0, 5.5)
    for i, j in ((7, 0), (0, 1), (1, 2), (3, 4), (4, 5)):
        g = b.front(i, j)
        g.rect("White", 0, g.len, 3.7, 5.6, 0, .35)
    sg = ["RedSign", "Black", "Pink", "BlueSign", "Yellow", "Green", "Navy", "Purple"]
    for i in range(8):
        a, c = (0, 29) if i < 3 else (39, L)
        n, j = (3, i) if i < 3 else (5, i - 3)
        f.shop(a + (c - a) * j / n + .2, a + (c - a) * (j + 1) / n - .2, sg[i], n=3)
    g = b.front(0, 1)
    for i in range(4): g.shop(g.len * i / 4 + .2, g.len * (i + 1) / 4 - .2, sg[7 - i], n=2)
    s0, s1, k0, k1, H = 18, 68, 8, 22, 37
    f.block("Maroon", s0, s1, k0, k1, 5.5, H)
    ff, bk = Front(b, f.q(s0, k0), f.q(s1, k0)), f.back(s0, s1, k1)
    for q in (ff, bk):
        for k in range(10):
            z = 6.6 + 3.1 * k
            q.rect("Glass", 0, 50, z, z + 1.6, 0, .05); q.rect("White", 0, 50, z - .18, z, 0, .14)
        for i in range(17): q.rect("White", max(50 * i / 16 - .12, 0), 50 * i / 16 + .12, 5.6, H - .5, 0, .10)
        q.rect("White", 0, 50, H - .5, H + .3, 0, .2)
    for q in (Front(b, f.q(s0, k1), f.q(s0, k0)), Front(b, f.q(s1, k0), f.q(s1, k1))):
        q.rect("Brown", 0, 14, 5.5, H, 0, .06); q.rect("Glass", 6, 8, 7, H - 1.5, 0, .1)
    f.block("Cream", 30, 38, .02, 8, 0, 41); f.block("Cream", 30, 38, 8, 15, H, 41)
    t = f
    for k in range(11): t.rect("Glass", 33, 35, 6.4 + 3.1 * k, 7.9 + 3.1 * k, 0, .06)
    f.rect("Dark", 31.5, 36.5, 0, 3, 0, .08); f.rect("White", 29.5, 38.5, 3.3, 3.7, 0, 2)
    f.block("Grey", 45, 60, 11, 19, H, H + 2.5)


def b64233(b):
    f = b.front(0, 1); g = b.front(1, 2)
    f.unit(0, 12, "White", 10, 15, 4, 1.8, ((4.6, 6.2), (7.4, 9)), "BlueSign", sill=None, frame="DarkFrame", awn="BlueSign", sn=4)
    f.mass("Dark", .8, 11.5, 2.2, 15, 12.8, 10)
    Front(b, f.q(.8, 2.2), f.q(11.5, 2.2)).strip(.5, 10.2, 10.6, 12.3, 5, "Grey")
    f.mass("White", 12, None, None, 11, 6.9)
    f.mass("Brown", None, 12, 15, None, 6.5); f.mass("Brown", 12, None, 11, None, 6.5)
    f.hip(12.05, f.len, .05, 11, 6.9, 10.2, "Tile", .25, 1.7)
    for q, a, c, n in ((f, 12, f.len, 3), (g, 0, 11, 4)):
        q.row(a + .2, c - .2, n, 1.3, 4.3, 5.9, sill=None)
        q.shop(a + .2, c - .2, "Black" if q is f else "Grey", n=3)
        q.rect("White", a, c, 6.6, 6.95, 0, .3)
        for i in range(n):
            x = a + (c - a) * (i + .5) / n
            q.block("White", x - .7, x + .7, .35, 1.9, 7.3, 9.2)
            Front(b, q.q(x - .7, .35), q.q(x + .7, .35)).win(.7, 1.1, 7.6, 8.9, sill=None)
    g.row(12, g.len - .5, 5, 1.3, 4, 5.4, sill=None); g.row(12, g.len - .5, 4, 1.4, .9, 2.6, sill=None)
    h = b.front(3, 0); h.row(1, h.len - 1, 6, 1.3, 4, 5.4, **PLAIN)


def b64218(b):
    (f,), rest = band(b, [0, 1], 11)
    b.mass("Stock", rest, 0, 6)
    f.unit(0, 7, "Cream", 4.3, None, 0, sign="Green", awn="Green")
    f.unit(7, 13, "Stock", 9.4, None, 2, 1.3, (F1, F2), "Dark", head="Red")
    f.rect("RedSign", 8.4, 11.6, 3.1, 3.45, 0, .24)
    f.unit(13, 19, "Stock", 9.4, None, 2, 1.3, (F1, F2), "Yellow", head="Red")
    f.unit(19, 23, "Cream", 8.6, None, 2, 1.1, (F1,), "RedSign", frame2="RedSign", sn=2)
    f.unit(23, 27, "Cream", 8.6, None, 1, 2, (F1,), "BlueSign", frame2="BlueSign", sn=2, frame="DarkFrame")
    f.hip(19.05, 26.95, .1, 10.9, 8.6, 10.8, "Slate", 0, 1.3)
    for s in (21, 25):
        f.block("White", s - .8, s + .8, .5, 2.4, 8.7, 10.4); Front(b, f.q(s - .8, .5), f.q(s + .8, .5)).win(.8, 1.2, 9, 10.2, sill=None, frame="DarkFrame")
    f.unit(27, f.len, "Cream", 8.5, None, 3, 1.4, ((4.5, 6.3),), "BlueSign", frame2="BlueSign", sn=4)
    f.rect("Cream", 27, f.len, 7.6, 9, 0, .2); f.rect("Stone", 27, f.len, 7.2, 7.4, 0, .3)
    f.ridge(7, 19, 0, 11, 9.4, 11.4, "Slate", "Stock")
    for s in (7.6, 13, 18.4): f.stack(s, 5.5, 10, 12.6)
    e = b.front(1, 2)
    for s in (2.5, 9.5): e.rect("DarkFrame", s, s + 6.2, 2.4, 5.6, 0, .15); e.rect("White", s + .15, s + 6.05, 2.55, 5.45, 0, .2)
    e.row(17, e.len - 1, 4, 1.4, 3.6, 5, **PLAIN)


def b64226(b):
    f = b.front(7, 8); L = f.len
    f.mass("Brown", None, L, 8, None, 5.5); f.mass("Brown", L, None, None, None, 4.5)
    f.unit(0, 10, "Clad", 7.3, 8, 4, 1.3, ((4.3, 6),), "Yellow", None, sn=4)
    f.poly("Clad", [(0, 7.2), (10, 7.2), (10, 7.6), (7.5, 8.3), (5, 8.6), (2.5, 8.3), (0, 7.6)], -.3, .1)
    f.unit(10, 17, "Red", 7.6, 8, 3, 1.2, ((4.3, 6),), "RedSign", head="Stone")
    f.mass("White", 17, L, None, 8, 4.8)
    f.ridge(17, L, 0, 8, 4.8, 9, "Tile", "Red", .35)
    f.shop(17.3, 25, "Black", n=4, z=2.3, top=2.9); f.shop(25.4, L - .3, "Navy", n=4, z=2.3, top=2.9)
    f.row(17.5, L - .4, 6, 1.2, 3.3, 4.5, sill=None)
    f.side(L, 0, 8).rect("Red", 0, 8, 0, 4.8, 0, .06)
    f.stack(17.6, 4, 8, 10.6, "Red"); f.stack(L - .7, 4, 8, 10.6, "Red")
    g = b.front(0, 1); g.rect("Grey", 1, g.len - 1, 0, 3, 0, .1)
    e = b.front(6, 7); e.row(9, e.len - .5, 4, 1.2, 3.6, 5, **PLAIN)


def b64214(b):
    f = b.front(1, 2); L = f.len; m = 6.4
    f.mass("White", None, m, None, 9.5, 6.1); f.mass("White", m, None, None, 9.5, 3.4); f.mass("Brown", None, None, 9.5, None, 4)
    f.rect("White", 0, m, 6, 7, -.3, .06); f.cope(0, m, 7, "Stone", .15, .15)
    f.hip(.2, m - .1, .5, 9.4, 6.1, 8.3, "Slate", .15)
    f.row(.3, m - .3, 2, 1.2, 4, 5.6, h=1)
    f.win(4.5, 1.4, .9, 2.7, h=1); f.round(1.7, 1.2, 0, 2.2, "White", "DeepGreen", "Stone")
    f.stack(m - .5, 5, 6.6, 9.4)
    f.shop(m + .1, L - .1, "Green", n=2, z=2.5, top=3.1, frame="DeepGreen")
    f.tri("White", m, L, 3.4, 4.3, .12)
    g = b.front(0, 1); g.row(1.5, g.len - .5, 3, 1.1, 4, 5.5, h=1)
    g.row(1.5, g.len - .5, 2, 1.1, 1, 2.6, h=1)


def b64223(b):
    f = b.front(5, 0); L = f.len
    b.mass("Brown", b.o, 0, 5.8)
    f.hip(.1, L - .1, .1, 8, 5.8, 8.8, "Tile", .45)
    f.row(.4, L - .4, 6, 1.3, 3.6, 5.1, head="Red")
    for i in range(2):
        s = 1 + 5.6 * i
        f.win(s + 2.2, 1.9, .8, 2.5, v=2, head="Red"); f.rect("DeepGreen" if i else "White", s, s + .95, 0, 2.2, 0, .08)
    f.shop(L - 4.8, L - .1, "BlueSign", "Clad", z=2.5, top=3.1, n=3)
    g = b.front(0, 1); g.shop(.1, 5.2, "BlueSign", "Clad", z=2.5, top=3.1, n=3)
    g.row(.4, 8, 3, 1.2, 3.6, 5.1); g.win(7.5, 1.3, .9, 2.4)
    e = b.front(4, 5); e.row(.5, e.len - .5, 2, 1.2, 3.6, 5.1); e.row(.5, e.len - .5, 2, 1.3, .9, 2.4)
    f.stack(5.8, 4, 7.6, 10); f.stack(12, 4, 7.6, 10)


def b64351(b):
    f = b.front(0, 1); L = f.len
    f.mass("Buff", 0, None, None, 42, 7.2)
    f.mass("Buff", 0, None, 42, None, 7.8); f.mass("Buff", None, 0, None, None, 6.4)
    prof = [(2, 7.2), (41.5, 7.2), (41.5, 9), (34, 10.6), (22, 11.6), (10, 10.6), (2, 9)]
    b.loft("Clad", *[[(*f.q(s, k), z) for k, z in prof] for s in (1.5, L - 1.5)])
    for i in range(7): f.rect("Skylight", 6 + 11.5 * i, 14 + 11.5 * i, 5.4, 6.7, 0, .06)
    d = b.front(15, 0); D = d.len
    d.rect("Concrete", 2, D - 2, 0, 5.6, 0, .25); d.rect("Dark", 2.5, D - 2.5, 0, 5.1, 0, .3)
    for i in range(5): d.rect("Turquoise", 2.5 + (D - 5) * i / 4 - .08, 2.6 + (D - 5) * i / 4, 0, 5.1, 0, .36)
    d.rect("Turquoise", 2.5, D - 2.5, 3.6, 3.75, 0, .36)
    for i in list(range(2, 13)):
        g = b.front(i, i + 1)
        h = 7.8 if i < 12 else 6.4
        if g.len < 3: continue
        n = max(1, int(g.len / 4.2))
        g.rect("Concrete", 0, g.len, h - .25, h + .05, 0, .12)
        if g.n.x > .2: continue
        for z in (1, 4.5): g.row(.3, g.len - .3, n, 1.3, z, z + 1.9, sill=None)
    g = b.front(2, 3)
    g.rect("Concrete", 26, 46, .4, 7.1, 0, .12); o = g.out(.12)
    for i in range(8): o.rect("Glass", 26.4 + 2.45 * i, 28.1 + 2.45 * i, .9, 6.7, 0, .05); o.rect("GreenPanel", 26.4 + 2.45 * i, 28.1 + 2.45 * i, 3.4, 4.3, 0, .08)
    for i, j in ((13, 14), (14, 15)):
        g = b.front(i, j); g.row(.5, g.len - .5, max(1, int(g.len / 4)), 1.4, 2.2, 4, sill=None); g.cope(0, g.len, 6.45, "Concrete")
    f.block("Buff", -7, -2, 33, 38, 6.4, 11.6); f.block("Concrete", -7.15, -1.85, 32.85, 38.15, 11.6, 11.85)
    e = b.front(1, 2); e.row(2, e.len - 2, 7, 3, 4.6, 6, **PLAIN)


def b67904(b):
    b.mass("White", b.o, 0, 3.6)
    f = b.front(1, 2); f.shop(.2, f.len - .2, "Purple", n=4, z=2.6, top=3.3)
    for i, j in ((2, 3), (0, 1)):
        g = b.front(i, j); g.shop(.2, g.len - .2, "Purple", n=2, z=2.6, top=3.3)
    for i in range(4): b.front(i, (i + 1) % 4).cope(0, b.front(i, (i + 1) % 4).len, 3.6, "Stone", .2, .1)


def wing(b, f, a, c, n, signs):
    """Station Parade style: shops, one brick floor, white-panelled top floor under wide dark eaves."""
    f.mass("Brown", a if a > .1 else None, c if c < f.len - .1 else None, None, 12, 8.7)
    w = (c - a) / len(signs)
    for j, s in enumerate(signs): f.shop(a + w * j + .15, a + w * (j + 1) - .15, s, n=3)
    f.row(a, c, n, 1.6, 4.4, 5.9, sill=None, frame="DarkFrame")
    f.rect("White", a, c, 6.7, 8.5, 0, .12); f.out(.12).row(a, c, n, 1.7, 6.9, 8.3, sill=None, frame="DarkFrame")
    f.rect("DarkTile", a, c, 8.5, 8.75, 0, .9)


def b67668(b):
    f, g = b.front(6, 7), b.front(2, 3)
    b.mass("Brown", b.o, 0, 8.6)
    wing(b, f, .5, f.len, 9, ("Yellow", "RedSign", "Purple", "BlueSign")); wing(b, g, 0, g.len, 8, ("White", "Purple", "Dark", "White"))
    for q, s0, s1 in ((f, 8, 14.5), (f, 22, 28), (g, 14, 21)):     # projecting bays
        q.rect("Brown", s0, s1, 3.8, 6.7, 0, .8); q.rect("White", s0, s1, 6.7, 8.6, 0, .8); q.rect("DarkTile", s0 - .3, s1 + .3, 8.6, 8.85, 0, 1.5)
        o = q.out(.8); o.row(s0 + .2, s1 - .2, 2, 1.6, 4.4, 5.9, sill=None, frame="DarkFrame"); o.row(s0 + .2, s1 - .2, 2, 1.6, 6.9, 8.3, sill=None, frame="DarkFrame")
    for q in (f, g): q.hip(1, q.len - 1, .2, 11, 8.75, 10.3, "DarkTile", .4, 4)
    tw = [b.o[3], b.o[4], b.o[5], b.o[6], (6.6, .6), (4.4, -12.6)]
    b.mass("Brown", tw, 8.6, 13)
    b.loft("DarkTile", [(*p, 13) for p in Model.inset(tw, -.9)], [(*p, 15) for p in Model.inset(tw, 3)])
    b.mass("White", Model.inset(tw, 4.4), 14, 16.6)
    for i in (3, 4, 5):
        t = b.front(i, i + 1); L = t.len
        for z in (4.4, 6.9, 9.4): t.win(L / 2, min(2.2, L - .8), z, z + 1.5, v=1, sill=None, frame="DarkFrame")
        t.rect("White", 0, L, 11.2, 12.8, 0, .1); t.out(.1).win(L / 2, min(2.6, L - .8), 11.4, 12.6, v=2, sill=None, frame="DarkFrame")
        t.rect("ShopGlass", .3, L - .3, 0, 2.9, 0, .06); t.rect("Navy", 0, L, 2.9, 3.6, 0, .2)
    for i, j in ((8, 0), (1, 2)):
        q = b.front(i, j)
        for z in (4.4, 6.8): q.row(1, q.len - 1, 5, 1.5, z, z + 1.4, **PLAIN)


def b67671(b):
    b.mass("Brown", b.o, 0, 8.6)
    f = b.front(0, 1); L = f.len
    wing(b, f, 0, L, 3, ("RedSign", "RedSign"))
    f.hip(.2, L - .2, .2, 12.4, 8.75, 10.3, "DarkTile", 0, 4)


def b67670(b):
    f = b.front(0, 1); L = f.len; w = b.front(3, 0)
    f.mass("Red", 27.5, None, None, 13, 11.6)
    f.mass("Brown", None, 27.5, None, None, 6.2); f.mass("Brown", 27.5, None, 13, None, 6.2)
    # 1930s entrance block
    c = (27.5 + L) / 2
    f.rect("Stone", c - 3.2, c + 3.2, 3.9, 10, 0, .25); o = f.out(.25)
    for d in (-1.9, 0, 1.9): o.win(c + d, 1.5, 4.6, 9.2, v=1, h=4, sill=None, frame="DarkFrame")
    for d in (-4.8, 4.8): f.win(c + d, 1.1, 5, 7, h=2)
    f.rect("Stone", 27.5, L, 10.4, 10.8, 0, .4); f.cope(27.5, L, 11.6, "Stone", .25, .2)
    f.shop(27.8, L - .2, "BlueSign", n=5, z=3, top=3.7)
    r = f.side(L, 0, 13); r.poly("Stone", Model.ngon(12, 1.1, 6, 7.5), 0, .1); r.poly("Glass", Model.ngon(12, .8, 6, 7.5), 0, .14)
    r.row(8, 12.5, 2, 1.1, 6.6, 8.6, h=2); r.cope(0, 13, 11.6, "Stone", .25, .2)
    # bridge
    f.rect("PaleBlue", 0, 27.5, 4.6, 7.4, 0, .5)
    for i in range(12): f.rect("White", 1 + 2.4 * i, 1.2 + 2.4 * i, 4.6, 7.4, 0, .62)
    f.rect("Navy", 0, 27.5, 7.3, 7.55, 0, .7); f.rect("Navy", 0, 27.5, 4.5, 4.75, 0, .7)
    for s in (6, 17):
        f.rect("Cream", s, s + 7, 3.1, 4.2, 0, .3); f.rect("BlueSign", s + .2, s + 6.8, 0, 3.1, 0, .12)
        for i in range(3): f.rect("Dark", s + .5 + 2.1 * i, s + 2.3 + 2.1 * i, 0, 2.6, 0, .16)
    for s in (4.5, 15.5):                                 # platform canopies
        f.block("Concrete", s - 2.6, s + 2.6, 1.5, 27.5, 6.2, 7.2, "Concrete")
        f.block("White", s - 3, s + 3, 3, 27, 10.2, 10.8, "Roof")
        for k in range(5): f.block("Navy", s - .12, s + .12, 5 + 5 * k, 5.24 + 5 * k, 7.2, 10.2)
        f.block("Red", s - 1.3, s + 1.3, 11, 20, 7.2, 10.2)
    for s in (10, 21): 
        for d in (-1.5, 1.5):
            for e in (-.72, .72): f.block("Dark", s + d + e - .06, s + d + e + .06, .6, 28.5, 6.2, 6.4, "Clad")
    w.rect("Stone", 0, w.len, 5.9, 6.3, 0, .15)
    for i in range(5): w.arch(3 + 5.7 * i, 1.8, 2.4, 1.5, "Dark" if i % 2 else "Red", "Red", .3, 6)


def b67669(b):
    p, q = b.front(30, 0), b.front(0, 1)
    north, south = q.cut(None, 0), q.cut(0, None)
    p.src, q.src = north, south
    p.mass("Brown", None, None, 10, None, 6.5)
    e = b.front(3, 4); back = q.cut(None, None, 12, None); e.src = back
    e.mass("Red", None, None, None, 12, 7.4); e.mass("Brown", None, None, 12, None, 6.5)
    k = 10
    p.unit(0, 11.5, "Red", 6.6, k, 4, 1.4, ((4.2, 5.7),), "Navy", None, v=1, sill=None, frame2="Navy", head="Stone")
    p.hip(.2, 11.4, .1, 10, 6.6, 9.6, "Tile", .5); p.stack(10.6, 5, 7.5, 11)
    p.unit(11.5, 18.5, "White", 8, k, 3, 1.2, (F1,), "Green", sill=None)
    p.unit(18.5, 25, "Cream", 7.6, k, 0, sign="Grey", sn=2)
    p.rect("Stone", 18.9, 24.6, 4.4, 6.8, 0, .08)
    p.unit(25, 31.5, "White", 8, k, 0, sign="White", awn="Black", cope=None, sn=2)
    for c, s0, s1 in (("Turquoise", 25, 27.6), ("Pink", 28.9, 31.5)): p.rect(c, s0, s1, 3.9, 8, 0, .06)
    p.out(.06).row(25.2, 31.3, 2, 1.2, 4.8, 6.4, sill=None)
    p.unit(31.5, 39.5, "Brown", 9, k, 0, sill=None)       # bookmaker
    p.rect("White", 34.5, 36.5, 4.2, 8, 0, .1); p.out(.1).win(35.5, 1.2, 4.6, 7.6, h=2, sill=None, frame="DarkFrame"); p.row(31.8, 34.4, 1, 1.2, 4.6, 6.2, sill=None); p.row(36.6, 39.2, 1, 1.2, 4.6, 6.2, sill=None)
    p.shop(31.6, 35.4, "RedSign", n=2); p.shop(35.6, 39.4, "Navy", n=2)
    p.unit(39.5, p.len, "Red", 10.4, k, 6, 1.4, (F1, F2), "Navy", sill=None, frame2="Navy", sn=6)
    for x in (45.3, 48.2, 51): p.rect("Stone", x - .25, x + .25, 3.6, 10.4, 0, .15)
    q.unit(0, 18, "Cream", 11, 12, 8, 1.2, ((4.6, 6.6), (7.8, 9.6)), "Black", bars=1, sill=None, sn=6)
    q.unit(18, 36, "Red", 10.8, 12, 5, 2, ((4.6, 6.4), (7.6, 9.2)), "Green", sill=None, sn=5)
    for i in range(6): q.rect("White", 18.05 + 17.5 * i / 5, 18.45 + 17.5 * i / 5, 3.7, 10.3, 0, .2)
    q.unit(36, 50, "Brown", 7.8, 12, 0, sign="OrangeSign", sn=4, door=.9)
    q.rect("BlueSign", 47.9, 49.8, 2.9, 3.7, 0, .25)
    for s in (38.5, 43, 47.5): q.rect("White", s - 1.4, s + 1.4, 4.3, 6.3, 0, .5); q.out(.5).win(s, 2.4, 4.5, 6.1, h=1, sill=None, frame="DarkFrame")
    # McDonald's
    q.unit(50, 58.9, "White", 7.8, 12, 0, sign="Dark", frame2="DarkFrame", sn=4, cope="Dark")
    for s in (52.3, 56.7): q.win(s, 2.8, 4.4, 6.4, h=1, frame="DarkFrame", sill="Stone")
    o = q.out(.2)
    for d in (-.33, .33): o.arch_band(54.5 + d, .19, 3.0, .3, .13, "Yellow", 0, .08, 4)
    # corner building
    q.mass("Red", 59, None, None, 12, 8.4)
    c1 = b.front(1, 2); d = b.front(2, 3)
    c1.rect("Stone", 0, c1.len, 0, 3.8, 0, .1)
    c1.row(.2, c1.len - .2, 3, 1.2, 4.6, 6.6, h=1, sill=None); c1.out(.1).shop(.4, c1.len - .4, "Navy", "Navy", n=3)
    c1.balcony(c1.len / 2 - 1, c1.len / 2 + 1, 4.5, .7, "Stone", "Dark")
    d.rect("Stone", 0, d.len, 0, 7.6, 0, .15); d.out(.15).round(d.len / 2, 1.9, 0, 2.6, "DarkFrame", "Dark"); d.out(.15).win(d.len / 2, 1.3, 4.8, 6.6, h=1, sill=None)
    c1.cope(0, c1.len, 8.4, "Stone", .5, .3); d.cope(0, d.len, 8.4, "Stone", .5, .3)
    q.hip(59.3, 66.5, .3, 11.6, 8.4, 11.2, "Slate", .2)
    e.row(.5, 12, 4, 1.2, 4.6, 6.4, h=1, sill=None); e.row(.5, 12, 4, 1.4, .9, 2.9, sill=None)
    e.row(13, e.len - 1, 6, 1.3, 4.3, 6, sill=None); e.row(13, e.len - 1, 6, 1.4, .9, 2.6, sill=None)
    e.ridge(14, e.len - .5, .1, 11.5, 7.4, 10.2, "Slate")


def b67655(b):
    f = b.front(6, 0); L = f.len
    f.mass("Stone", None, None, None, 12, 10.6); f.mass("Concrete", None, None, 12, None, 8.5)
    f.rect("Stone", 3.4, L - 3.4, 4.2, 10.4, 0, .5); f.cope(0, L, 10.6, "Stone", .3, .2)
    for i, s in enumerate((1.7, 5.4, 7.5, 9.6, 11.85, 14.1, 16.2, 18.3, L - 1.7)):
        (f if i in (0, 8) else f.out(.5)).win(s, .9, 6, 8.6, h=2, v=0, sill=None, frame="DarkFrame")
    f.rect("ShopGlass", .5, L - .5, 0, 3.4, 0, .05)
    for i in range(6): f.rect("White", max(0, L * i / 5 - .4), min(L, L * i / 5 + .4), 0, 3.4, 0, .3)
    for i in (0, 4): f.rect("RedSign", L * i / 5 + .8, L * (i + 1) / 5 - .8, .3, 2.9, 0, .1)
    f.rect("White", 0, L, 3.4, 4.2, 0, .3); f.rect("Skylight", 0, L, 4.3, 4.45, 0, 1.55); f.out(.3).rect("DeepGreen", L / 2 - 2, L / 2 + 2, 3.5, 4.1, 0, .06)
    f.mass("Grey", 6, L - 6, 30, 42, 11, 8.5); f.mass("Clad", 5, 14, 18, 26, 10.2, 8.5)
    for i, j in ((3, 4), (2, 3), (1, 2)):
        g = b.front(i, j); g.rect("Grey", 0, g.len, 7.9, 8.6, 0, .12)
        for m in range(int(g.len / 9)): g.rect("Brown", 2 + 9 * m, 8 + 9 * m, 1, 7, 0, .06)


def b67893(b):
    f = b.front(0, 1); L = f.len
    f.mass("Tan", None, 20, None, 10, 10.6); f.mass("Red", 20, None, None, 10, 11); f.mass("Brown", None, None, 10, None, 8)
    f.rect("Stone", 6, 19.6, 4.2, 9.9, 0, .06)            # Halifax: seven bays between stone piers
    for i in range(8): f.rect("Stone", 6 + 1.9 * i, 6.35 + 1.9 * i, 4.2, 9.9, 0, .3)
    for i in range(7):
        for z in (4.3, 7.7): f.win(7.13 + 1.9 * i, 1.5, z, z + 2, sill=None)
        f.rect("Grey", 6.4 + 1.9 * i, 7.85 + 1.9 * i, 6.5, 7.6, 0, .1)
    f.cope(0, 20, 10.6, "Concrete", .3, .15)
    f.rect("White", 0, 20, 3.7, 4.1, 0, .5); f.shop(.2, 13.8, "BlueSign", n=4, door=.6); f.shop(14, 19.8, "BlueSign", "BlueSign", n=3)
    for s in (0, 4.6, 13.8, 19.4): f.rect("White", s, s + .6, 0, 3.7, 0, .4)
    w = (L - 20) / 6; m = 20 + 3 * w - w * .35              # red brick: two windows, stone bay, two windows
    f.rect("Stone", m - 1.6, m + 1.6, 3.7, 11.4, 0, .2)
    xs = (21.9, 25.2, None, L - 7.1, L - 2.6)
    for z in (4.6, 7.9):
        for x in xs:
            if x: f.win(x, 1.4, z, z + 2, h=2, sill=None, head="Stone")
            else: f.out(.2).win(m, 2.3, z, z + 2.1, v=2, h=1, sill=None)
    f.cope(20, L, 11, "Stone", .5, .35)
    f.shop(20.2, 33.4, "BlueSign", n=5, pil="Stone"); f.shop(33.6, L - .2, "Clad", n=3, pil="Stone")
    f.hip(20.2, L, .4, 9.8, 11, 12.6, "Slate", 0, 1.8)
    for i, j in ((1, 2), (8, 0)):
        g = b.front(i, j)
        for z in (4.2, 6.2): g.row(11, g.len - 1, 4, 1.2, z, z + 1.3, **PLAIN)
        g.row(12, g.len - 1, 3, 2.2, .3, 2.8, **PLAIN)


def b67928(b):
    b.lite = .21
    BASE = 8.5
    m = B(67655); (la, lo), (ma, mo) = b.anchor, m.anchor
    dx, dy = (mo - lo) * KX, (ma - la) * KY
    ms = [(x + dx, y + dy) for x, y in m.o]; m.bm.free()
    poly = b.o[:3] + [ms[i] for i in (6, 5, 4, 3, 2, 1, 0)] + b.o[3:]
    g = b.front(2, 3); g.src = poly
    g.mass("Concrete", None, 107, None, None, BASE); g.mass("Concrete", 107, None, 12, None, BASE); g.mass("White", 107, None, None, 12, 6.2)
    # the frontage bends slightly at Marks & Spencer, so each side of it has its own line
    row = Vector(b.o[3]) - Vector(ms[0]); w = Vector(ms[0]) - row.normalized() * 51
    line, g = b.front((w.x, w.y), 3), b.front(2, tuple(ms[6])); g.src = line.src = poly; f = g.out()
    # Primark and the mall entrance beside it
    g.over("White", 0, 23, 11.5, BASE, 14); f.rect("Stone", 0, 23, 0, 3.8, 0, .1); f.rect("Grey", 0, 23, 3.8, 4.6, 0, .4)
    for i in range(12): f.rect("Clad", 1 + 1.95 * i, 1.12 + 1.95 * i, 4.6, 11.4, 0, .12)
    for s in (5, 15): f.rect("Grey", s - 2.4, s + 2.4, 4.6, 8, 0, .3); f.out(.3).rect("Glass", s - 1.8, s + 1.8, 4.8, 7.4, 0, .04)
    for s0, s1 in ((1, 5.5), (6.5, 11.5), (12.5, 22)): f.rect("ShopGlass", s0, s1, .3, 3.3, 0, .16)
    g.rect("Concrete", 23, 28, 0, BASE, 0, .1); f.rect("Dark", 23.3, 27.7, 0, 3, 0, .1); f.rect("Black", 23, 28, 3, 4, 0, .3); f.rect("MuralGreen", 23, 28, 4, 7.4, 0, .3)
    g = line; f = g.out()
    # row south of Marks & Spencer: s0, s1, wall, height, windows, sign, frames
    for s0, s1, mat, h, n, s, fr in ((52, 61, "Red", 9.4, 3, "Black", "Frame"), (61, 77, "White", 8.7, 3, "Dark", "DarkFrame"), (77, 83, "Red", 8.6, 2, "BlueSign", "DarkFrame"),
                                     (83, 89, "White", 8.6, 1, "White", "Frame"), (89, 97, "White", 11.4, 4, "Green", "Frame")):
        g.over(mat, s0, s1, h, BASE, 11)
        f.dress(s0, s1, h, n, 1.5 if n > 1 else 3, ((4.5, 6.3), (7.3, 8.9)) if h > 9 else ((4.6, 6.6),), s, sill=None, bars=1, frame=fr, sn=3)
    f.rect("White", 65, 73, 8.7, 9.4, -.3, .1); f.awning(61.3, 76.7, "Cream", 2.95); f.rect("Cream", 77.5, 82.5, 7.3, 8, 0, .08)
    g.over("Grey", 97, 107, 12, BASE, 5)                  # Liberty entrance tower
    f.rect("Dark", 98, 106, 0, 4, 0, .1); f.rect("Grey", 97, 107, 4, 5.4, 0, 1.4); f.rect("White", 99.5, 104.5, 4.4, 5, 0, 1.45)
    for i in range(5): f.rect(("Green", "MuralGreen", "Turquoise", "Green", "MuralGreen")[i], 97.6 + 1.76 * i, 99.2 + 1.76 * i, 5.8, 10.6, 0, .1)
    L = g.len                                              # low shops with a balustrade
    for s0, s1, s in ((107, 117, "Black"), (117, 128, "RedSign"), (128, 139, "RedSign"), (139, L, "Maroon")): g.shop(s0 + .15, s1 - .15, s, n=3)
    g.rect("Stone", 107, L, 6.2, 6.35, -.3, .1); g.rect("Stone", 107, L, 7, 7.15, -.3, .1)
    for i in range(23): g.rect("Stone", 107 + (L - 107.4) * i / 22, 107.4 + (L - 107.4) * i / 22, 6.35, 7, -.25, .05)
    # Quadrant Arcade and the north part of South Street
    q = b.front(1, 2); q.src = poly; o = q.out(); L = q.len
    for s0, s1, s in ((0, 12, "Dark"), (18, L, "RedSign")):
        q.over("Red", s0, s1, 11.2, BASE, 9); o.dress(s0, s1, 11.2, 3, 2, ((4.9, 6.9), (8, 9.8)), s, sill=None, v=2, bars=1); o.rect("Stone", s0, s1, 3.7, 4.5, 0, .2)
    q.over("Stone", 12, 18, 13, BASE, 9); o.rect("Dark", 12.8, 17.2, 0, 3.2, 0, .1); o.rect("White", 12.3, 17.7, 3.6, 4.4, 0, .5); o.strip(13.6, 16.4, 6, 10.8, 3, "DarkFrame"); o.rect("Stone", 13.6, 16.4, 8.1, 8.7, 0, .12); q.rect("Stone", 13.4, 16.6, 13, 13.7, -.4, .1)
    for i, j, mat, s in ((42, 0, "White", "Pink"), (0, 1, "Dark", "Turquoise")):
        q = b.front(i, j); q.src = poly; q.over(mat, 0, q.len, 8.8, BASE, 9); q.out().dress(0, q.len, 8.8, 2, 2, ((4.6, 6.4),), s, sill=None, sn=3)
    q = b.front(41, 42); q.src = poly; o = q.out(); L = q.len
    for s0, s1, mat, h, n, s in ((0, 9, "Brown", 11.6, 2, None), (9, 19, "Cream", 11, 2, "Black"), (19, 27, "White", 11.4, 2, "Dark"), (27, 35, "Clad", 8.7, 1, "Dark"), (35, L, "White", 9, 3, "Navy")):
        q.over(mat, s0, s1, h, BASE, 9)
        o.dress(s0, s1, h, n, 2.8 if n == 1 or mat == "White" and h > 11 else 1.8, ((4.6, 6.4), (7.8, 9.6)) if h > 10 else ((4.6, 6.6),), s, sill=None, v=2, bars=1 if mat != "White" else 0)
    r = b.front(40, 41); r.src = poly; R = r.len; z = r.out()
    for w, a, c in ((o, 0, 9), (z, 36, R)):                  # bank on the corner: stone arches below, brick above
        w.rect("Stone", a, c, 0, 4, 0, .15); w.rect("Stone", a, c, 10.4, 10.7, 0, .3)
        for i in range(3): w.out(.15).round(a + (c - a) * (i + .5) / 3, (c - a) / 3 - .8, 0, 1.9, "BlueSign", "ShopGlass", seg=5)
    r.over("Brown", 36, R, 11.6, BASE, 11); z.dress(36, R, 11.6, 3, 1.3, ((4.7, 6.7), (8, 9.7)), None, sill=None, bars=1)
    r.over("Red", 0, 36, 11, BASE, 11); z.cope(0, 36, 11, "Concrete")
    for z0 in (4.8, 7.9): z.strip(.5, 35.5, z0, z0 + 1.6, 14); z.rect("White", .3, 35.7, z0 - .2, z0, 0, .2); z.rect("White", .3, 35.7, z0 + 1.6, z0 + 1.8, 0, .2)
    for i, c in enumerate(("Green", "White", "BlueSign")): z.shop(12 * i + .2, 12 * i + 11.8, c, n=3, awn="RedSign" if i == 0 else None)
    r.rect("White", 8.4, 9.8, 4, 13, .3, .6); r.mass("Concrete", 6, 32, 13, 42, 14.5, BASE)
    # Market Place south-east side
    q = b.front(30, 31); q.src = poly; L = q.len; o = q.out()
    q.over("Concrete", 0, 23, 10.4, BASE, 12); o.dress(0, 23, 10.4, 5, 2.6, ((4.6, 6), (7.4, 8.8)), "Yellow", sill=None, sn=5)
    q.over("Red", 23, 50, 9, BASE, 12); o.rect("DeepGreen", 25, 48, 0, 7, 0, .02); o.rect("White", 25, 48, 7, 9.2, 0, .9)
    o.strip(25.3, 47.7, 4.6, 6.9, 6, "DeepGreen", "Glass", .16); o.strip(25.3, 47.7, 0, 2.9, 6, "DeepGreen", "ShopGlass", .16); o.rect("White", 25, 31, 3.2, 4.3, 0, .2); o.rect("White", 42, 48, 3.2, 4.3, 0, .2)
    q.over("Dark", 50, 66, 8.8, BASE, 12); o.rect("Black", 50, 66, 3.3, 4.1, 0, .4); o.strip(50.3, 65.7, .3, 3.2, 5, "DarkFrame", "ShopGlass")
    for i in range(6): o.rect("Black", 50.4 + 2.62 * i, 52.6 + 2.62 * i, 4.8, 7, 0, .08); o.rect("Grey", 50 + 2.62 * i, 50.3 + 2.62 * i, 4.1, 8.6, 0, .2)
    q.rect("White", 66, 70, 0, BASE, 0, .15); q.gable(66, 70, -.15, 6, BASE, 11, "Tile", "White", .1); o.shop(66.2, 69.8, "Black", n=2); q.out(.15).win(68, 2.6, 4.6, 6.6, v=3, sill=None, frame="Dark")
    for s in (66.3, 68, 69.7): q.out(.15).rect("Dark", s - .08, s + .08, 6.8, 8.5, 0, .05)
    q.over("White", 70, L, 8.6, BASE, 8); o.shop(70.2, L - .2, "Navy", n=2); o.row(70.2, L - .2, 1, 2.6, 4.6, 6.2, sill=None)
    q.mass("Brown", 45, 68, 13, 55, 10.2, BASE, "Tile")
    q = b.front(24, 25); q.src = poly; L = q.len; o = q.out()
    q.over("Brown", 0, 33, 11, BASE, 12)
    for z0 in (4.6, 7.9): o.strip(.6, 28.6, z0, z0 + 1.6, 12); o.rect("GreenPanel", .6, 28.6, z0 + 1.6, z0 + 2.3, 0, .06)
    o.strip(29.4, 32.6, 4, 10.6, 3); o.rect("White", 0, 33, 3.6, 3.9, 0, 1)
    q.over("Dark", 33, 43, 8.8, BASE, 9); o.strip(33.5, 42.5, 5, 6.8, 4, "DarkFrame"); o.rect("DeepGreen", 36.5, 42.6, .1, 2.9, 0, .1); o.rect("White", 33, 43, 3.8, 4, 0, 1.2)
    q.over("Red", 43, 55, 8.7, BASE, 9); o.dress(43, 55, 8.7, 4, 1.3, ((4.6, 6.2),), "Black", sill=None)
    q.over("Brown", 55, L, 8.6, BASE, 9); o.dress(55, L, 8.6, 5, 1.4, ((4.6, 6.2),), "Maroon", cope=None, sill=None); q.ridge(55, L, 0, 9, 8.6, 10.8, "Tile", "Brown", .2)
    for i, c in enumerate(("RedSign", "Navy", "White")): o.shop(11 * i + .2, 11 * i + 10.8, c, n=3)
    # Mercury Gardens: shop front, department store and office tower
    e = b.front(18, 19); e.src = poly; L = e.len; o = e.out()
    e.mass("Clad", .3, 33, None, 36, 11, BASE); e.rect("Stone", 0, 33, 0, BASE + .02, 0, .08); e.out().rect("ShopGlass", .5, L - .5, .3, 4.2, 0, .04); o.strip(1, 32, 5.6, 7, 8, "Grey"); o.rect("White", 0, L, 4.4, 4.8, 0, 1.2)
    for i in range(6): o.rect("Stone", 6.4 * i, 6.4 * i + .8, 0, 4.4, 0, .5)
    for s0, s1, k0, k1 in ((34, 62, 3, 14), (64, L - .3, .3, 13)):
        T, w = 46, s1 - s0
        e.block("Red", s0, s1, k0, k1, BASE, T); e.block("Grey", s0 + 8, s1 - 8, k0 + 2, k1 - 2, T, T + 3)
        for t in (Front(b, e.q(s0, k0), e.q(s1, k0)), e.back(s0, s1, k1)):
            for i in range(12): t.rect("Glass", 0, w, 10 + 3 * i, 11.5 + 3 * i, 0, .05); t.rect("White", 0, w, 9.85 + 3 * i, 10 + 3 * i, 0, .1)
            for i in range(5): t.rect("White", (w - .7) * i / 4, (w - .7) * i / 4 + .7, BASE, T + .4, 0, .45)
    # service side towards the car park
    q = b.front(17, 18); L = q.len
    q.rect("Brown", 0, 78, 0, 3.6, 0, .05); q.rect("Dark", 0, 78, 3.6, 4, 0, .6)
    for i in range(8): q.rect("BlueSign", 4 + 9 * i, 7 + 9 * i, 0, 2.6, 0, .1); q.rect("Dark", 1 + 9.6 * i, 9.4 + 9.6 * i, 5.4, 6.4, 0, .04)
    q.rect("Stone", 78, L, 0, 6.6, 0, .06); q.rect("Clad", 78, L, 6.6, BASE, 0, .1)
    # glazed mall roofs, placed from the aerial view
    for p in ([(25, 24), (33, 16), (114, 77), (107, 86)], [(12, 28), (26, 28), (2, -20), (12, -52), (0, -54), (-14, -14)], [(23, -64), (30, -60), (58, -99), (50, -104)]):
        if sum(s[0] * t[1] - t[0] * s[1] for s, t in zip(p, p[1:] + p[:1])) < 0: p = p[::-1]
        for c in clip(poly, [(p[i], (p[i][1] - p[(i + 1) % len(p)][1], p[(i + 1) % len(p)][0] - p[i][0])) for i in range(len(p))]) if len(p) == 4 else [p]: b.mass("Clad", c, BASE, BASE + 1.4, "Skylight")


FUN = {int(k[1:]): v for k, v in list(globals().items()) if k[0] == "b" and k[1:].isdigit()}
if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [p for p in PLOTS]
    info, bad = {}, []
    lon0, lat0 = PLOTS[64247]["c"]
    for pid in ids:
        try:
            b = B(pid); FUN[pid](b); b.prune()
            print(pid, end=" ")
            ob = b.finish("rf_%d" % pid, "RF_", b.anchor, cleanup=())
            me = ob.data; me.calc_loop_triangles()
            z = [v.co.z for v in me.vertices]
            info[pid] = {"triangles": len(me.loop_triangles), "height": round(max(z), 1), "min_z": round(min(z), 3)}
            bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, ob.name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                                      export_apply=True, export_cameras=False, export_lights=False, export_animations=False)
            lo, la = PLOTS[pid]["c"]
            ob.location = ((lo - lon0) * KX, (la - lat0) * KY, 0)
        except Exception as e:
            import traceback; traceback.print_exc(); bad.append(pid)
    if len(ids) == len(PLOTS):
        json.dump(info, open(os.path.join(HERE, "build_info.json"), "w"), indent=1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "romford.blend"), compress=True)
    print("BAD", bad)
