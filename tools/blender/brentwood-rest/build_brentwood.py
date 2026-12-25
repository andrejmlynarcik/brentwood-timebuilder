"""Redrawn Brentwood buildings. Run: blender --background --python build_brentwood.py [-- key key ...]
Metres, +X east, +Y north, origin at the original model's origin. Outlines come from the original models."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "romford"))
import bpy
import rf_core
from rf_core import G, Front, Model, MATS
from mathutils import Vector

MATS.update({"Timber": G(.17, .075, .045), "LightRoof": G(.55, .56, .56, .8), "Flint": G(.27, .245, .20), "RedTile": G(.27, .085, .05),
             "BrownTile": G(.13, .068, .045), "Solar": G(.012, .02, .055, .3), "Grass": G(.05, .12, .03), "Deck": G(.12, .12, .125),
             "BayBlue": G(.10, .22, .42)})
ROWS = {l.split("|")[0]: l.strip().split("|") for l in open(os.path.join(HERE, "list.txt"), encoding="utf8") if l.strip()}
P = dict(v=1, sill=None)

RING = {
 "terissbar": [(-5.7, 1.9), (-3.5, -5.6), (5.8, -2.9), (3.6, 4.5)],
 "hqbarbers": [(-4.9, 3.9), (-2.7, -3.5), (-2, -5.9), (4.9, -3.9), (2, 6)],
 "heyjoe": [(.7, 8.3), (-5.9, 6), (-.7, -8.3), (5.9, -5.9)],
 "willianhbrown": [(2.5, 7.7), (-6.1, 4.6), (-5.7, 3.9), (-.6, -10.3), (3.4, -8.8), (1.2, -3.1), (5.9, -1.3)],
 "hubhairdressing": [(-9.1, 3.2), (-4.5, -8.6), (9.3, -3.2), (4, 8.7)],
 "coral": [(-8.6, -7.2), (11.7, -.9), (9.3, 6.6), (3.7, 4.6), (3.2, 6), (-11.1, 1.3)],
 "imperialpeking": [(-9, 3.8), (-5.3, -8.3), (9, -4), (5.3, 8.2)],
 "gardenersarms": [(1, -14), (6.4, -12.5), (2.2, 1.2), (5.2, 2.1), (2.4, 11.3), (-7.7, 8.3), (-4.9, -.8), (-3.1, -.3)],
 "anytimefitness": [(15.1, -13.5), (9.3, 2.2), (6, .9), (1, 12.5), (5.3, 14.3), (1.5, 23.1), (.1, 24.1), (-14.4, 7.1), (-.3, -19.9)],
 "square": [(1.2, 20.1), (-7.3, 17.8), (-6.2, 13.8), (-11.7, 12.3), (-8, -.8), (-4.9, .1), (-3.3, -5.6), (-4.1, -5.9), (-.9, -17.4),
            (12.8, -13.7), (9.5, -1.7), (4.1, -3.1), (2.4, 3.2), (.4, 2.7), (-1.5, 9.3), (-3.7, 10.7), (3.2, 12.6)],
 "library": [(2.5, 10.7), (-1.9, 22), (-19, 15.4), (-14.8, 4.6), (-19.6, 2.8), (-22, -2.1), (-19.2, -11.4), (-13.4, -13.5), (-.2, -8.4),
             (4.3, -19.9), (22.1, -12.9), (19.4, -6), (25.6, -3.5), (23, 3.3), (16, .6), (10.8, 13.9)],
 "sawyerschurch": [(-19.7, -1), (-10, -16.8), (19.7, 1), (10.1, 16.8)],
 "baptistchurch": [(-10.9, 10.8), (-9.9, 4.6), (-6.8, 5.1), (-4.9, -7.1), (-3, -6.7), (-2, -13.3), (5.3, -12.2), (5.2, -11.4), (7.8, -10.9), (7.4, -8.2),
                   (13, -7.3), (12.4, -3.3), (7.5, -4.1), (6.3, 3.1), (2.5, 2.5), (.8, 12.9), (0, 12.8), (-.4, 15.3), (-5.2, 14.6), (-4.9, 12.6), (-5.4, 12.5), (-5.3, 11.7)],
 "prepschool": [(-20.1, 16.2), (-19, -10.4), (-4.4, -9.7), (-3.9, -21.6), (22.3, -20.3), (21.2, 3.1), (8.6, 2.4), (7.6, 21.8), (-21.6, 20.6), (-21.5, 16.1)],
 "coptfoldcarpark": [(-6, -32.2), (1.7, -29.3), (2.6, -31.6), (10, -29.6), (11.5, -33.5), (22.5, -29.5), (25.9, -28.3), (4.1, 35.8), (-25.8, 25.3)],
 "sthelensjuniorschool": [(-35.4, 11.5), (-21.9, -21), (-8.7, -15.6), (-3.6, -28.1), (12.9, -21.4), (7.1, -7.1), (14.1, -4.3), (17.5, -12.7), (36.7, -5),
                          (31.3, 8.2), (26.9, 6.4), (19.5, 24.4), (8.8, 20.1), (7.7, 22.9), (-24.3, 10), (-26.5, 15.4)],
 "school": [(-20.6, 5.8), (-1.2, -21.2), (18.1, -7.3), (-1.3, 19.6)],
 "hospital": [(62.4, -10.6), (-5.8, 45), (-15.3, 33.4), (52.9, -22.3)],
 "station": [(11, 4.3), (-.6, 5.9), (-2, -4.4), (9.6, -5.9)],
 "stthomas": [(-15.4, 4.1), (-12.5, -2.3), (14.8, 10.1), (12, 16.4)],
}


class R(rf_core.B):
    def __init__(self, key):
        Model.__init__(self, MATS)
        lon, lat = map(float, ROWS[key][3].split(","))
        self.anchor = (lat, lon); self.o = list(RING[key])
        assert sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(self.o, self.o[1:] + self.o[:1])) > 0, key

    def edges(self, lo=3):
        n = len(self.o)
        fs = [self.front(i, (i + 1) % n) for i in range(n)]
        return [f for f in fs if f.len > lo]


def terissbar(b):
    b.mass("Stock", b.o, 0, 5.5); f = b.front(3, 0); L = f.len
    f.ridge(0, L, 0, 7.8, 5.5, 8, "BrownTile", "Stock", .25)
    f.row(0, L, 3, 1.05, 3.65, 5.05, h=1, v=0, sill="Black")
    f.rect("Black", 0, L, 2.55, 3.05, 0, .16)
    for c, w in ((1.6, 2.2), (5.2, 2.3), (8.2, 2.2)): f.win(c, w, .75, 2.45, "Dark", "ShopGlass", v=2, h=1, sill="Dark")
    f.rect("Black", 2.95, 3.9, 0, 2.45, 0, .12); f.stack(.7, 3.9, 6.8, 9.2)
    r = b.front(1, 2); r.row(0, L, 3, 1, 3.6, 4.9, v=0, h=1); r.row(0, L, 3, 1, .9, 2.2, v=0, h=1)


def hqbarbers(b):
    b.mass("Stock", b.o, 0, 7); f = b.front(4, 0); L = f.len
    f.hip(0, L, 0, 7.6, 7, 9.4, "Slate", .25)
    for s in (2.1, 5.1): f.round(s, 1.3, 4.55, 5.75, head="Red"); f.rect("Stone", s - .9, s + .9, 4.35, 4.5, 0, .14)
    f.rect("Red", 0, .45, 4.2, 7, 0, .08); f.rect("Red", L - .45, L, 4.2, 7, 0, .08); f.cope(0, L, 7, "Red", .25, .14)
    f.rect("Cream", 0, L, 3.5, 4.2, 0, .2); f.shop(.7, L - .7, "DeepGreen", "DeepGreen", 2.9, 3.5, 5, .12, stall=.9)
    for s in (0, L - .7): f.rect("Cream", s, s + .7, 0, 3.5, 0, .26)
    q = b.front(3, 4); q.rect("DeepGreen", q.len - 4, q.len - .3, 0, 3.1, 0, .1); q.row(0, q.len, 2, 1.1, 4.5, 6.1); q.row(0, 5, 1, 1.1, 1, 2.6)
    f.stack(L - .6, 4, 7.4, 10.2, "Red"); b.front(2, 3).row(0, 7, 2, 1, 4.4, 5.9)




def heyjoe(b):
    b.mass("Tan", b.o, 0, 8.8); f = b.front(0, 1); L = f.len
    b.front(1, 2).ridge(0, 15.2, 0, L, 8.8, 10.6, "Slate", "Tan", .3)
    for z in (3.6, 6.3):
        f.win(1.7, 1.7, z, z + 2, v=1, sill=None); f.rect("Black", .7, 2.7, z - .1, z, 0, .35)
        for i in range(8): f.rect("Black", .7 + i * .28, .74 + i * .28, z, z + .95, .30, .34)
        f.rect("Black", .7, 2.7, z + .95, z + 1.02, .28, .36); f.win(5.2, .9, z + .7, z + 1.8, v=0, h=1)
    f.win(1.7, 2.3, .6, 2.8, "White", "ShopGlass", v=0, sill="White"); f.shop(3.6, L - .4, "White", "White", 2.6, 2.8, 3, .45, stall=.6, d=.1)
    q = b.front(1, 2)
    for z in (3.7, 6.4): q.row(0, q.len, 5, 1, z + .3, z + 1.7, v=1)
    q.row(0, q.len, 4, 1.4, .8, 2.5); b.front(2, 3).row(0, L, 2, 1.1, 4, 5.4); b.front(2, 3).row(0, L, 2, 1.1, 6.7, 8.1)


def willianhbrown(b):
    b.mass("Red", b.o, 0, 9); n, e = b.front(0, 1), b.front(6, 0)
    n.hip(0, n.len, 0, 9.4, 9, 12, "RedTile", .3)
    for f in (n, e):
        L = f.len; f.rect("White", 0, L, 3.2, 3.75, 0, .1); f.rect("White", 0, L, 6.1, 6.4, 0, .1); f.cope(0, L, 9, "Black", .18, .28)
        for z in (3.8, 6.45):
            f.win(L / 2, 1.6, z + .05, z + 2.05, sill=None); f.rect("Black", L / 2 - 1, L / 2 + 1, z - .02, z + .08, 0, .35); f.rect("Black", L / 2 - 1, L / 2 + 1, z + .98, z + 1.05, .28, .36)
            for i in range(8): f.rect("Black", L / 2 - 1 + i * .28, L / 2 - .96 + i * .28, z, z + 1, .30, .34)
            for s in (1.5, L - 1.5): f.win(s, .95, z + .65, z + 1.85, v=1)
        f.shop(1.1, L - 1.1, "White", "White", 2.6, 3.2, 4, .55, stall=.6)
        for i, c in enumerate(("OrangeSign", "Pink", "Purple", "BlueSign")): f.rect(c, L - 3.2 + .5 * i, L - 2.7 + .5 * i, 2.65, 3.15, 0, .23)


def hubhairdressing(b):
    b.mass("Cream", b.o, 0, 5.9); f = b.front(0, 1); L = f.len
    f.hip(0, L, 0, 8, 5.9, 8.3, "Slate", .3); f.ridge(1, L - 1, 8, 14.4, 5.9, 7.8, "Slate", "Cream", .1)
    for i in range(4): f.win(L * (i + .5) / 4, 1, 3.95, 5.35, "Black", h=1, sill="Black")
    f.shop(.1, 7.4, "Grey", "Black", 2.7, 3.5, 4, .1, pil="Black"); f.shop(7.6, L - .1, "Navy", "White", 2.7, 3.4, 3, .5, pil="White")
    f.stack(L - .5, 4, 6.8, 9.3); f.stack(7.5, 4, 7.4, 9.3)
    q = b.front(2, 3); q.row(0, q.len, 4, 1, 3.6, 4.9); q.row(0, q.len, 4, 1, .9, 2.3)


def coral(b):
    b.mass("Cream", b.o, 0, 9.3); s, e = b.front(0, 1), b.front(1, 2); n = b.front(5, 0)
    b.mass("Grey", [(-7.3, -5.6), (10.1, -.2), (8.4, 5), (-9.4, -.1)], 9.3, 11.7)
    for f, c, w in ((e, 2, 2.3), (s, 7, 2.1)):
        L = f.len; W = L - 1.8 if f is e else L
        for z in (4.5, 7.2): f.row(0, W, c, w, z, z + 1.5, v=2)
        f.cope(0, L, 9.3, "Stone", .35, .3); f.rect("Stone", 0, L, 3.6, 3.95, 0, .1)
    e.rect("Concrete", e.len - 1.8, e.len, 3.95, 9, 0, .06)
    e.shop(0, e.len, "BlueSign", "BlueSign", 2.8, 3.6, 4, .8, pil="BlueSign"); s.shop(s.len - 5, s.len, "BlueSign", "BlueSign", 2.8, 3.6, 3, .1)
    s.shop(9, s.len - 5.2, "Black", "Dark", 2.8, 3.5, 4); s.rect("Concrete", 0, 8.8, 0, 3.6, 0, .06); s.rect("Black", 2, 5.6, 0, 2.8, 0, .1); s.win(3.8, 3.4, 2.9, 3.4, v=2, sill=None)
    t = Front(b, (-7.3, -5.6), (10.1, -.2)); t.row(0, t.len, 7, 1.6, 9.9, 11.1, v=1, sill=None); u = Front(b, (10.1, -.2), (8.4, 5)); u.row(0, u.len, 2, 1.8, 9.9, 11.1, sill=None)
    m = b.front(4, 5); m.row(0, m.len, 4, 1.5, 4.5, 5.9); m.row(0, m.len, 4, 1.5, 7.2, 8.6); n.row(0, n.len, 2, 1.4, 7.2, 8.6)


def imperialpeking(b):
    b.mass("Stock", b.o, 0, 5.4); b.front(3, 0).hip(0, 15, 0, 12.7, 5.4, 10, "BrownTile", .5)
    for f in b.edges():
        L = f.len; c = 4 if L > 14 else 3
        for i in range(c): f.round(L * (i + .5) / c, 1.9, .5, 1.7, "Dark", "ShopGlass", "Red")
        f.rect("Red", 0, L, 3.05, 3.25, 0, .1); f.row(0, L, 3, 1.5, 3.7, 4.9, v=2, sill="Stone")
        f.rect("Dark", 0, L, 5.2, 5.4, 0, .4)
    f = b.front(3, 0); f.rect("Dark", 6.6, 8.4, 0, 2.6, 0, .2); f.rect("Maroon", 5.2, 9.8, 2.65, 3.2, 0, .2)


def gardenersarms(b):
    f = b.front(4, 5); L = f.len; f.mass("Red", None, None, None, 9.4, 5.3); f.mass("Red", None, None, 9.4, None, 4.2)
    f.hip(0, L, 0, 9.4, 5.3, 8.6, "RedTile", .25)
    f.rect("Black", 0, L, 0, .5, 0, .12); f.rect("Black", 0, L, 5.05, 5.3, 0, .2)
    f.win(2.4, 2, 3.5, 4.8, v=3, h=1); f.win(5.3, 1.1, 3.5, 4.8, v=1, h=1); f.win(8.3, 1.8, 3.5, 4.8, v=3, h=1)
    f.win(2.3, 2.1, .9, 2.5, v=3, h=3); f.win(8.3, 1.8, .9, 2.5, v=3, h=3)
    f.rect("White", 4.6, 6, 0, 2.5, 0, .12); f.rect("Dark", 4.8, 5.8, 0, 2.3, 0, .16)
    b.loft("White", *[[f.p(s, z, d) for d, z in ((0, 3.05), (0, 2.9), (1.2, 2.55), (1.2, 2.75))] for s in (0, L)])
    for s in (.5, 3.9, 6.6, L - .6): f.poly("White", [(s, 1.8), (s + .14, 1.8), (s + .14, 2.85), (s, 2.85)], 0, .12); f.poly("White", [(s, 2.55), (s + .14, 2.55), (s + .14, 2.7), (s, 2.7)], 0, 1)
    for s in (2.6, L - 2.6):
        f.block("White", s - .7, s + .7, .8, 3, 5.6, 7.1, "RedTile"); Front(b, f.q(s - .7, .8), f.q(s + .7, .8)).win(.7, 1.1, 5.8, 6.9, h=1, sill=None)
    f.stack(.6, 4.7, 5.6, 10, "Red"); f.stack(L - .6, 4.7, 5.6, 10, "Red")
    w = b.front(7, 0); w.ridge(0, w.len, 0, 5.6, 4.2, 6.4, "Slate", "Red", .1); w.row(0, w.len, 4, 1.1, 1, 2.5); b.front(1, 2).row(0, 14, 4, 1.1, 1, 2.5)
    for i in (3, 5): q = b.front(i, i + 1); q.row(0, q.len, 3, 1, 3.4, 4.7, h=1); q.row(0, q.len, 3, 1, 1, 2.4, h=1)


def anytimefitness(b):
    b.mass("Red", b.o, 0, 8.4); f = b.front(7, 8); L = f.len; o = f.out()
    f.ridge(0, L, 0, 9, 8.4, 11, "BrownTile", "Red", 0)
    def gab(s0, s1, n, w):
        f.mass("Red", s0, s1, None, 7, 9.6, 8.4); f.gable(s0, s1, -.1, 7, 9.6, 12.4, "BrownTile", "Red", .05); f.rect("Red", s0, s1, 3.6, 9.6, 0, .1)
        for z in (4.3, 6.9): o.row(s0 + .4, s1 - .4, n, w, z, z + 1.5, v=2)
        o.win((s0 + s1) / 2, min(1.5, w), 9.4, 10.7, v=1)
    gab(0, 6, 1, 2.2); gab(11.4, 17, 1, 2.3)
    for s0, s1 in ((6, 11.4), (17, 22)):
        f.rect("Cream", s0, s1, 3.6, 8.4, 0, .1); o.row(s0, s1, 2, 1.1, 4.2, 5.6); o.row(s0, s1, 2, 1.1, 6.6, 8)
        c = (s0 + s1) / 2; f.block("White", c - 1.2, c + 1.2, .6, 4, 8.5, 10.2, "Dark"); Front(b, f.q(c - 1.2, .6), f.q(c + 1.2, .6)).win(1.2, 2, 8.8, 9.9, v=2, sill=None)
    for i in range(3): s = 22 + (L - 22) * i / 3; gab(s, s + (L - 22) / 3, 1, 1.4)
    for i, (s0, s1) in enumerate(((0, 6), (6, 11.4), (11.4, 17), (17, 22), (22, L))): f.shop(s0 + .3, s1 - .3, ("Purple", "Purple", "Navy", "Navy", "Dark")[i], n=3)
    g = b.front(6, 7); W = g.len
    g.gable(1, 8, 0, 6, 8.4, 11.2, "BrownTile", "Red"); g.gable(W - 7, W - .2, 0, 6, 8.4, 11.2, "BrownTile", "Red")
    for z in (4.3, 6.8): g.row(0, W, 6, 1.4, z, z + 1.4)
    g.row(0, W, 5, 1.6, 1, 2.7)
    for i in (0, 2, 8):
        q = b.front(i, (i + 1) % 9)
        for z in (1, 4.3, 6.8): q.row(0, q.len, max(2, int(q.len / 4)), 1.2, z, z + 1.4)


def square(b):
    H = 8.4; g = b.front(0, 1)
    b.mass("White", b.o, 0, H)
    for f in b.edges(2.5): f.rect("Red", 0, f.len, 0, 2.9, 0, .06)
    def lights(f, s0, s1, n, zs, w=1.1): [f.row(s0, s1, n, w, z, z + 1.4, v=1) for z in zs]
    # tall gabled block on Hart Street
    g.block("Red", -.06, g.len + .06, -.06, 7.6, 0, 12); g.gable(-.06, g.len + .06, -.06, 7.6, 12, 16.2, "Slate", "Red", .15)
    o = g.out(.07); c = g.len / 2
    for z in (1.2, 3.9, 6.6, 9.3): o.win(1.4, 1, z, z + 1.4); o.win(g.len - 1.4, 1, z, z + 1.4); o.win(c, 1.5, z - (.4 if z > 3 else 0), z + 1.5)
    o.win(c, 1.3, 12.3, 13.8)
    for z in (3.4, 8.8): o.rect("Black", c - 1.1, c + 1.1, z - .1, z, 0, .4); o.rect("Black", c - 1.1, c + 1.1, z + .9, z + .97, .3, .4)
    e = b.front(16, 0); lights(e, 0, e.len, 3, (1.2, 3.9, 6.6, 9.3))
    # corner tower
    t = b.front(2, 3); T = t.len; t.block("Red", -.06, T, -.06, T, 0, 12.4); t = t.out(.07); T = t.len
    t.block("White", .1, T - .1, .1, T - .1, 12.4, 14, None); t.hip(0, T, 0, T, 14, 16.4, "Slate", .5)
    for q in (t, t.side(T, 0, T), t.back(0, T, T), t.side(0, 0, T, False)):
        lights(q, 0, q.len, 2, (1.2, 3.9, 6.6, 9.3)); q.strip(.3, q.len - .3, 12.7, 13.8, 4, d=.12)
    t.rect("White", 1.8, 3.9, 0, 2.9, 0, .8); t.rect("Dark", 2.1, 3.6, 0, 2.4, 0, .85)
    # Kings Road range
    w = b.front(3, 4); w.ridge(T, w.len, 0, 8.2, H, 11.3, "RedTile", "White", .15); lights(w, T, w.len, 3, (1.1, 3.8, 6.4))
    v = b.front(5, 6); v.ridge(0, v.len, 0, 7, H, 10.8, "RedTile", "White", .15); lights(v, 0, v.len, 2, (1.1, 3.8, 6.4))
    # slate-roofed block on Chatham Way
    s = b.front(8, 9); L = s.len; d = 12.2
    s.ridge(0, L, 0, d, H, 12.6, "Slate", "White", .2); s.gable(3.6, L - 3.6, -.2, d + .1, H, 12.6, "Slate", "White", .1)
    lights(s, 0, L, 5, (1.1, 3.8, 6.4)); s.win(L / 2, 1.5, 9, 10.6); r = b.front(7, 8); lights(r, 0, r.len, 4, (1.1, 3.8, 6.4)); r = b.front(9, 10); lights(r, 0, r.len, 4, (1.1, 3.8, 6.4))
    for i in (10, 11, 13, 15): r = b.front(i, i + 1); lights(r, 0, r.len, 2, (1.1, 3.8, 6.4))


def library(b):
    H = 9.4; b.mass("Tan", b.o, 0, H)
    ax = Vector((17.1, 6.6)).normalized(); nv = Vector((-ax.y, ax.x)); pt = lambda u, v: tuple(ax * u + nv * v)
    for u0, u1, v0, v1 in ((-12.2, 6.1, .2, 21.2), (-3.1, 15.6, -20, 9.1), (7, 22.7, -12.5, -5.2)):
        f = Front(b, pt(u0, v0), pt(u1, v0)); w = min(u1 - u0, v1 - v0) / 2
        f.hip(0, u1 - u0, 0, v1 - v0, H, H + .55 * w, "BrownTile", .4)
    b.loft("BrownTile", [(*pt(u, v), H) for u, v in ((8, -8.2), (8, 9.9), (-17.5, 10), (-21.8, 6.2), (-22.4, -3.9), (-17.6, -8.2))],
           [(*pt(u, v), H + 4.8) for u, v in ((8, .8), (8, .9), (-12.7, .9), (-12.8, .87), (-12.8, .83), (-12.7, .8))])
    for f in b.edges(5):
        L = f.len; n = max(1, round(L / 5.2)); f.rect("Dark", 0, L, 8.8, H, 0, .35); f.rect("Brown", 0, L, 0, .6, 0, .06)
        for z in (1.2, 4.1, 6.9):
            for i in range(n): c = L * (i + .5) / n; f.strip(c - 1.7, c + 1.7, z, z + 1.4, 4)
    e = b.front(7, 8); L = e.len
    e.rect("ShopGlass", 1, L - 1, .1, 2.9, .06, .2); b.loft("Slate", *[[e.p(s, z, d) for d, z in ((0, 4), (0, 2.9), (1.5, 2.7), (1.5, 2.9))] for s in (.3, L - .3)])
    for i in range(6): s = 1 + (L - 2.1) * i / 5; e.rect("Dark", s, s + .1, 0, 2.9, .06, .3)
    e.rect("RedSign", 5, 8, 3, 3.5, 1.1, 1.45); e.rect("Purple", 9, 11.5, 3, 3.7, 1.1, 1.45)


def sawyerschurch(b):
    f = b.front(2, 3); L, D, H = f.len, 34.7, 7; f.mass("Red", None, None, None, None, H, roof="Roof")
    z = lambda k: H + 1.5 * (1 - k / D)
    lo = [(-.0, 0), (L, 0), (L, D), (0, D)]; b.loft("Red", [(*f.q(s, k), H) for s, k in lo], [(*f.q(s, k), z(k)) for s, k in lo])
    up = [(-.6, -1.4), (L + .6, -1.4), (L + .6, D + .5), (-.6, D + .5)]; b.loft("Dark", [(*f.q(s, k), z(k)) for s, k in up], [(*f.q(s, k), z(k) + .3) for s, k in up])
    for a, c, k0, k1 in ((2, 9, 3, 30), (9.6, 16.5, 3, 24)):
        q = [(a, k0), (c, k0), (c, k1), (a, k1)]; b.loft("Solar", [(*f.q(s, k), z(k) + .3) for s, k in q], [(*f.q(s, k), z(k) + .42) for s, k in q])
    f.block("Red", -.2, 4.6, -.5, 1.5, 0, 8.9, "Stone"); f.rect("White", .8, 3.8, 5.4, 6.2, .5, .56)      # brick pylon with the name
    f.rect("BlueGlass", 4.6, L - 1.2, .1, 8.1, 0, .05)
    for i in range(8): s = 4.6 + (L - 5.9) * i / 7; f.rect("Dark", s, s + .1, 0, 8.3, 0, .16)
    for h in (2.8, 4.2, 6.3): f.rect("Dark", 4.6, L - 1.2, h, h + .1, 0, .15)
    f.rect("Dark", 8, 11, 0, 2.6, 0, .3); f.rect("ShopGlass", 8.2, 10.8, 0, 2.4, 0, .33)
    for q in (b.front(3, 0), b.front(1, 2)):
        for i in range(5): q.strip(3 + 6.4 * i, 6.6 + 6.4 * i, 4.6, 5.8, 4); q.win(4.8 + 6.4 * i, 1.4, 1, 2.3)
        q.rect("GreyBrick", 0, q.len, 3.2, 3.4, 0, .06)
    q = b.front(0, 1); q.row(0, q.len, 3, 1.5, 4.4, 5.6); q.rect("Dark", 8, 10, 0, 2.3, 0, .1)


def baptistchurch(b):
    b.mass("Red", b.o, 0, 5.5); w = b.front(2, 3); H = 5.5
    w.hip(-8, 6, 2.6, 8.7, H, 8.2, "Slate", .2); w.hip(6, 18.8, 2.1, 9.2, H, 8.5, "Slate", .2); w.hip(0, 11.2, 0, 8.7, H, 9, "Slate", .2); w.hip(4, 11.2, 3, 12.6, H, 8.8, "Slate", .2); w.hip(-6.4, -.2, -3.9, 5, H, 7.6, "Slate", .2)
    b.front(10, 11).hip(0, 4, 0, 8, H, 7.4, "Slate", .15)
    for f in b.edges(3.7):
        n = max(1, round(f.len / 2.9)); f.row(0, f.len, n, 1.05, 3.4, 4.8, h=1, v=1); f.row(0, f.len, n, 1.05, .9, 2.3, h=1, v=1); f.rect("Brown", 0, f.len, 0, .4, 0, .07)
    p = b.front(17, 18); p.rect("Dark", 1.4, 3.4, 0, 2.2, 0, .1); p.rect("BlueSign", .8, 4, 2.6, 3.2, 0, .12)
    for s, k in ((3, 8), (8, 11.5), (14, 5)): w.stack(s, k, 6.5, 10.2, "Red")


def prepschool(b):
    b.mass("Red", b.o, 0, 3.8, "LightRoof"); n = b.front(7, 8); L = 28.6
    n.block("Red", 0, L, 0, 9.8, 0, 5.4); n.ridge(0, L, 0, 9.8, 5.4, 9.3, "BrownTile", "Red", .25)
    n.gable(9.5, 14, -.05, 5, 5.4, 8.4, "BrownTile", "Red", .1)
    n.row(0, L, 9, 1.3, 1, 2.6, v=2, h=1); n.row(0, L, 9, 1.2, 3.6, 4.9, v=1)
    for i in range(3): n.block("White", 4 + 8 * i, 5.6 + 8 * i, 6.9, 7.5, 6.6, 7.4, "Skylight")
    n.ridge(.5, 27.4, 10, 19.4, 3.8, 7.3, "Slate", "Red", .1); n.ridge(.5, 27.4, 19.6, 26.6, 3.8, 6.4, "Slate", "Red", .1); n.hip(2, 10, 11, 19.2, 5, 8.1, "Slate", .1)
    e = b.front(5, 6); e.block("Red", 0, 12.6, 0, 23.4, 0, 5.4); e.hip(0, 12.6, 0, 23.4, 5.4, 9.6, "Slate", .35); e.rect("Stone", 0, 12.6, 3.1, 3.3, 0, .08)
    for q in (b.front(4, 5), e.side(12.6, 0, 23.4)): q.row(0, q.len, 6, 1.7, 1.1, 4.3, v=2, h=3)
    q = b.front(3, 4); q.row(13.4, 26, 3, 2, 1.1, 4.3, v=2, h=3); q.row(0, 13, 4, 1.5, 1, 2.5, v=2)
    e.hip(13.4, 25, 13, 23, 3.8, 6.8, "Slate", 0)
    for f in (b.front(0, 1), b.front(1, 2), b.front(2, 3), b.front(6, 7)): f.row(0, f.len, max(2, round(f.len / 3.2)), 1.5, 1, 2.6, v=2, h=1)
    e.row(0, 12.6, 3, 1.6, 1.1, 4.2, v=2, h=2); b.front(1, 2).rect("Dark", 5, 7, 0, 2.3, 0, .15)


def coptfoldcarpark(b):
    N, S, T = 5, 2.7, 14; b.mass("Black", b.o, 0, T - .9, "Deck")
    for f in b.edges(2):
        for i in range(N + 1):
            z = .2 + S * i; hi = z + 1.15 if i < N else T + .15
            f.rect("Red", 0, f.len, max(z, 0) if i else 0, hi, 0, .22); f.rect("Concrete", 0, f.len, hi, hi + .14, 0, .28)
        for i in range(int(f.len / 7) + 1): s = min(f.len - .5, 7 * i); f.rect("Concrete", s, s + .5, 0, T, -.1, .12)
    t = b.front(4, 5); t.block("Red", 0, 11.7, -.3, 6, 0, T + 2.4, "Concrete"); u = t.out(.3); u.strip(5.2, 6.5, 2.6, T + 1.6, 1); u.rect("Dark", 5, 6.7, 0, 2.3, 0, .1)
    for i in range(5): u.rect("White", 5.2, 6.5, 4 + 2.6 * i, 4.2 + 2.6 * i, 0, .12)
    c = b.front(7, 8); c.block("Red", 27.7, 31.9, -.2, 4, 0, T + 2.4, "Concrete"); c.block("Red", 0, 4, -.2, 4, 0, T + 2.4, "Concrete")
    e = b.front(6, 7); L = e.len; z = T - .88                                     # open top deck with parking bays
    for k in (1, 13.4, 24.4):
        for i in range(9):
            q = e.quad(8 + 5.9 * i, 12.9 + 5.9 * i, k, k + 4.7); b.solid("BayBlue", [(*p, z) for p in q], [(0, 1, 2, 3)], False)
    for i, m in enumerate(("White", "RedSign", "Black", "Grey", "Navy", "White", "Dark")): e.block(m, 9 + 6.6 * i, 10.8 + 6.6 * i, 1.3 + (i % 3) * 12, 5.5 + (i % 3) * 12, z + .3, z + 1.5, m)
    s = b.front(2, 3); s.rect("Black", .8, 6.8, 0, 2.6, .1, .3); s.rect("BlueSign", 1.4, 6.2, 2.7, 3.4, .2, .35)


def sthelensjuniorschool(b):
    H = 3.5; b.mass("Brown", b.o, 0, H); w = b.front(0, 1)
    w.ridge(0, 17.2, 0, 9.5, H, 6.6, "Slate", "Brown", .3); w.ridge(17.8, 35.1, 0, 9.5, H, 6.6, "Slate", "Brown", .3)
    def pyr(x, y, r, z, m="Slate"):
        a = Vector((.924, .383)); n = Vector((-.383, .924)); c = Vector((x, y)); f = Front(b, tuple(c - a * r - n * r), tuple(c + a * r - n * r)); f.hip(0, 2 * r, 0, 2 * r, H, z, m, 0)
    pyr(5, 13, 6.6, 8); pyr(10, 1, 3.6, 5.8, "Skylight"); pyr(-6, -5, 4, 6.2); pyr(23, 1.5, 5.4, 6.4); pyr(17.6, 17.4, 4.3, 6)
    for x, y in ((-12, 3), (-8, 7), (-15, -1), (-2, 3), (-3, -14), (3, -12), (5, -18), (-1, -21), (27, -4), (30, 1)): b.mass("White", [(x, y), (x + 1.4, y + .6), (x + .8, y + 2), (x - .6, y + 1.4)], H, H + .35, "Skylight")
    for f in b.edges(5):
        f.rect("White", 0, f.len, H - .4, H + .1, 0, .2); f.row(0, f.len, round(f.len / 2.9), 2, .9, 2.6, v=2)
    e = b.front(3, 4); e.rect("BlueSign", 7, 10, 0, 2.7, 0, .15); e.rect("ShopGlass", 7.2, 9.8, .1, 2.4, 0, .18)


def school(b):
    H = 7.8; f = b.front(0, 1); L = f.len; D = 23.7; b.mass("Red", b.o, 0, H)
    f.ridge(0, L, 0, 9, H, 12, "RedTile", "Red", .3); f.back(0, L, D).ridge(0, L, 0, 8, H, 11.4, "RedTile", "Red", .3)
    f.gable(0, 8, -.1, D + .1, H, 12, "RedTile", "Red", .2); f.gable(L - 8, L, -.1, D + .1, H, 12, "RedTile", "Red", .2)
    for q in b.edges():
        W = q.len; n = 10 if W > 30 else 7
        q.rect("Stone", 0, W, 3.75, 3.95, 0, .1); q.rect("Stone", 0, W, 0, .6, 0, .1); q.cope(0, W, H, "Stone", .2, .12)
        for i in range(n):
            s = W * (i + .5) / n
            if q is f and abs(s - L / 2) < 2.2: continue
            for z in (1.2, 4.5): q.win(s, 2, z, z + 2.1, "Stone", v=2, h=1)
    for q in (f.out(.12), b.front(2, 3).out(.12)):
        for s in (4, L - 4): q.win(s, 1.2, 8.6, 10, "Stone", v=1)
    f.stack(9, 4.5, 11, 14, "Red"); f.stack(L - 9, 4.5, 11, 14, "Red")
    # stone entrance tower
    t = Front(b, (-13.3, -6.7), (-10.9, -10)); T = t.len; t.block("Stone", 0, T, 0, T, 0, 12.6, "Stone")
    for q in (t, t.side(T, 0, T), t.side(0, 0, T, False), t.back(0, T, T)):
        q.win(T / 2, 1.9, 4.6, 7.2, "White", v=2, h=1, sill=None); q.rect("Stone", -.15, T + .15, 8, 8.3, 0, .2); q.rect("White", T / 2 - .75, T / 2 + .75, 9.6, 11.1, 0, .06); q.rect("Stone", -.2, T + .2, 12.3, 12.7, 0, .25)
    t.round(T / 2, 1.9, 0, 2, "Dark", "Dark", "White"); c = t.q(T / 2, T / 2)
    oc = lambda r, z: [(c[0] + r * math.cos(math.pi * (i + .5) / 4), c[1] + r * math.sin(math.pi * (i + .5) / 4), z) for i in range(8)]
    b.loft("White", oc(1.3, 12.6), oc(1.3, 14.6)); b.loft("Slate", oc(1.55, 14.6), oc(.1, 16.8))


def hospital(b):
    H = 7
    def wing(f, L, D, skip=()):
        f.block("Timber", 0, L, 0, D, 0, H, "LightRoof"); f.block("Clad", 3, L - 3, D / 2 - 1, D / 2 + 1, H, H + .8, "Grey")
        for q in (f, f.back(0, L, D)):
            q.rect("White", 0, L, H - .15, H + .25, 0, .15); q.rect("GreyBrick", 0, L, 0, .5, 0, .06)
            n = int(L / 4.4)
            for i in range(n):
                s = L * (i + .5) / n; w = 2.6 if i % 3 == 0 else 1.1
                for z in (1.2, 4.5): q.win(s, w, z, z + 1.3, "Dark", v=1 if w > 2 else 0, sill=None)
    ne = b.front(0, 1); wing(ne, 88, 15); w = Front(b, (-21.2, 42.6), (-53, -45.9)); wing(w, 94, 14)
    s = Front(b, (29.9, -22.2), (51.5, -32.5)); s.block("Clad", 0, 23.9, 0, 13, 0, H, "LightRoof"); s.row(0, 23.9, 6, 1.6, 1.2, 2.5, sill=None); s.row(0, 23.9, 6, 1.6, 4.5, 5.8, sill=None)
    c = Front(b, (1, 41.2), (-12.2, 52)); c.block("Clad", 0, 17, 0, 17, 0, H + .4, "LightRoof"); c.row(0, 17, 4, 1.6, 1.2, 2.6, sill=None); c.row(0, 17, 4, 1.6, 4.5, 5.8, sill=None)
    ne.block("Clad", 25, 31, -.4, 6, 0, 10, "LightRoof"); ne.out(.4).win(28, 1.2, 6.6, 8, "Dark", sill=None); ne.block("Clad", -.1, 5, -.3, 15.2, 0, 8.6, "LightRoof")
    w.block("Clad", 40, 45, -.3, 14.2, 0, 8.6, "LightRoof"); w.block("Clad", 89.2, 94.1, -.3, 14.2, 0, 8.6, "LightRoof"); b.mass("Timber", [(-34.2, -20.9), (-23.4, -23), (-21.8, -15.1), (-32.6, -13)], 0, 6, "LightRoof")
    ne.rect("Grey", 34, 48, 3.3, 3.6, 0, 1.5); ne.rect("ShopGlass", 36, 46, .1, 3.2, 0, .12)
    for i in range(4): ne.rect("White", 34.2 + 4.5 * i, 34.4 + 4.5 * i, 0, 3.3, 1.2, 1.4)


def station(b):
    f = b.front(0, 1); L = f.len; D = 10.4; H = 6.6; b.mass("Red", b.o, 0, H)
    for s0, s1 in ((0, L / 2), (L / 2, L)): f.gable(s0, s1, -.02, D, H, 10.2, "RedTile", "Red", .05)
    for q in (f, f.back(0, L, D)):
        q.rect("Stone", 0, L, 3.35, 3.5, 0, .1)
        for c in (L / 4, 3 * L / 4):
            for z in (1, 4.3):
                for d in (-.95, .95): q.win(c + d, 1, z, z + 1.8, v=0, h=1, head="Stone")
            for a in (-1, 1): q.poly("Stone", [(c + a * L / 4, H - .1), (c, 10.1), (c, 10.35), (c + a * L / 4, H + .15)][::a], 0, .15)
    for s in (0, L - .5): f.rect("Red", s, s + .5, 0, H, 0, .14)
    f.rect("Purple", 3 * L / 4 - .7, 3 * L / 4 + .7, 7.2, 7.6, 0, .16)
    f.stack(L / 2, 2, 7.5, 12, "Red", 1.1, 1.1); f.stack(L / 2, 8, 7.5, 11.4, "Red", 1.1, 1.1)
    e = b.front(3, 0)
    for z in (1, 4.3): e.row(0, D, 4, 1, z, z + 1.7, v=0, h=1)
    w = Front(b, (-.9, 1.1), (-10, 2.4)); W = w.len; k = 6.7; w.block("Red", 0, W, 0, k, 0, 5); w.ridge(0, W, 0, k, 5, 8, "RedTile", "Red", .2)
    r = w.side(W, 0, k); r.win(k / 2, 1.6, 1.2, 4, v=1, h=2, head="Stone")
    for a in (-1, 1): r.poly("White", [(k / 2 + a * (k / 2 + .2), 4.9), (k / 2, 8), (k / 2, 8.3), (k / 2 + a * (k / 2 + .2), 5.2)][::a], 0, .25)
    for i in (1.2, 5.5): r.win(i, .9, 1.4, 3.6, v=0, h=1)
    w.rect("ShopGlass", 1, W - 1, .1, 2.8, 0, .1); w.rect("Purple", .6, W - .6, 2.9, 3.6, 0, .3); w.rect("Turquoise", .6, W - .6, 2.75, 2.9, 0, 1.4)
    for i in range(5): s = 1 + (W - 2.1) * i / 4; w.rect("Purple", s, s + .1, 0, 2.8, 0, .16)
    z = w.back(0, W, k); z.row(0, W, 3, 1.1, 1.2, 3.2, h=1)


def stthomas(b):
    H = 10.2; s = b.front(1, 2); L = s.len; D = 7; b.mass("Flint", b.o, 0, H); s.ridge(0, L, 0, D, H, 15, "RedTile", "Flint", .2)
    n = b.front(3, 0)
    for q, x0 in ((s, 2), (n, 6)):
        q.block("Flint", x0, x0 + 22, -3, 0, 0, 4.2, None); b.loft("RedTile", *[[q.p(x, z, d) for d, z in ((0, 6.2), (0, 4.1), (3.25, 4.1))] for x in (x0 - .1, x0 + 22.1)])
        a = Front(b, q.q(x0, -3), q.q(x0 + 22, -3))
        for i in range(6):
            c = 22 * (i + .5) / 6; a.round(c, 1.3, 1.4, 2.6, "Stone", head="Stone", seg=4); a.rect("Stone", 22 * i / 6, 22 * i / 6 + .45, 0, 3.6, 0, .5)
            for d in (-.6, .6): q.win(x0 + c + d, .8, 7, 9, "Stone", v=0, sill=None)
        q.rect("Stone", 0, L, H - .3, H, 0, .15)
    for p0, p1, W, dep in (((9.4, 7.6), (18.1, -11.6), 5.9, 21.1), ((12, 16.4), (8.1, 25), 6.1, 9.4)):            # transepts
        f = Front(b, p0, p1); d = (f.p(0, 0, 0)); g = Front(b, p1, tuple(Vector(p1) + (Vector((5.4, 2.4)) if W == 5.9 else Vector((-5.5, -2.5)))))
        w = g.len; g.block("Flint", 0, w, 0, dep, 0, H); g.gable(0, w, -.02, dep + 2, H, 14, "RedTile", "Flint", .15)
        g.round(w / 2, 2.4, 3, 7, "Stone", head="Stone"); g.rect("Stone", w / 2 - .85, w / 2 - .75, 3, 7, 0, .12); g.rect("Stone", w / 2 + .75, w / 2 + .85, 3, 7, 0, .12)
        for x in (0, w - .7): g.rect("Stone", x, x + .7, 0, 7.5, 0, .7)
        for r in (g.side(w, 0, dep), g.side(0, 0, dep, False)): [r.round(r.len * (i + .5) / 3, 1, 3.4, 6.6, "Stone", head="Stone", seg=4) for i in range(3)]
    e = b.front(2, 3); e.round(D / 2, 2.6, 4, 8, "Stone", head="Stone")
    # west tower and stone spire
    t = Front(b, (-25, 10.6), (-21.7, 3.3)); T = t.len; Z = 20; t.block("Flint", 0, T, 0, T, 0, Z, "Stone")
    for q in (t, t.side(T, 0, T), t.back(0, T, T), t.side(0, 0, T, False)):
        for z in (6, 12, 19.6): q.rect("Stone", 0, T, z, z + .35, 0, .2)
        for x in (0, T - 1.1): q.rect("Stone", x, x + 1.1, 0, 12, 0, .9); q.rect("Stone", x, x + 1, 12, 18, 0, .45)
        for c in (T / 2 - 1.2, T / 2 + 1.2): q.round(c, 1.3, 13.5, 17, "Stone", "Dark", "Stone", 4)
        q.round(T / 2, 1.6, 7.5, 9.8, "Stone", head="Stone", seg=4)
    t.round(T / 2, 2.4, 0, 2.8, "Stone", "Dark", "Stone"); c = t.q(T / 2, T / 2); a0 = math.atan2(t.a.y, t.a.x)
    oc = lambda r, z, m=8: [(c[0] + r * math.cos(a0 + math.pi * (2 * i + 1) / m), c[1] + r * math.sin(a0 + math.pi * (2 * i + 1) / m), z) for i in range(m)]
    b.loft("Stone", oc(4, Z), oc(.12, 43)); b.loft("Stone", oc(3.35, 25.2), oc(3.35, 25.5))
    for x in (.6, T - .6):
        for k in (.6, T - .6): f = Front(b, t.q(x - .6, k - .6), t.q(x + .6, k - .6)); f.block("Stone", 0, 1.2, 0, 1.2, Z, Z + 2.2); f.hip(0, 1.2, 0, 1.2, Z + 2.2, Z + 5.2, "Stone", .05)


KEYS = list(RING)
if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else KEYS
    info, bad = {}, []
    for k in ids:
        try:
            b = R(k); b.lite = .1 if k in ("square", "library", "stthomas") else 0; globals()[k](b); b.prune(); ob = b.finish("br_" + k, "BR_", b.anchor, cleanup=())
            me = ob.data; me.calc_loop_triangles(); vs = [v.co for v in me.vertices]
            info[k] = {"triangles": len(me.loop_triangles), "height": round(max(v.z for v in vs), 1), "min_z": round(min(v.z for v in vs), 3),
                       "x": [round(min(v.x for v in vs), 1), round(max(v.x for v in vs), 1)], "y": [round(min(v.y for v in vs), 1), round(max(v.y for v in vs), 1)]}
            print("OK@", k, info[k])
            bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, ob.name + ".glb"), export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                                      export_cameras=False, export_lights=False, export_animations=False)
            lo, la = map(float, ROWS[k][3].split(",")); ob.location = ((lo - .3035) * 69200, (la - 51.6195) * 111250, 0)
        except Exception:
            import traceback; traceback.print_exc(); bad.append(k)
    if len(ids) == len(KEYS):
        json.dump(info, open(os.path.join(HERE, "build_info.json"), "w"), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "brentwood-rest.blend"), compress=True)
    print("BAD@", bad)
