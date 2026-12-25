"""Remodelled High Street plots, The Beeches (546) and Greggs east (760). blender -b --python build_highstreet2.py [-- ids]
Reuses rw2_core.py / rf_core.py. Local frame: +X east, +Y north, +Z up; exported Y-up with north = -Z."""
import bpy, sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rw2_core import *
MATS.update({
    "RedBrown": G(.20, .085, .055), "PaleConc": G(.56, .54, .49), "Lilac": G(.42, .30, .52, .5), "PaleBlue": G(.42, .60, .70, .5), "BlueGrey": G(.075, .095, .125, .85),
    "Copper": G(.45, .20, .09, .5), "Quoin": G(.55, .36, .14), "StoneRed": G(.30, .075, .035), "Iron": G(.05, .05, .055, .5), "Teal": G(.02, .22, .18, .7), "Coral": G(.62, .16, .10, .7), "Awning": G(.45, .02, .02, .7),
    "Timber": G(.24, .12, .05), "Plant": G(.46, .47, .48, .8),
})
UP, UP2, H2, H3 = (4.4, 6.0), (7.3, 8.6), 6.9, 9.6


def flat(f, mat, k0, k1, h, par=.45, cope="Stone", s0=None, s1=None, z0=0, poly=None, hv=0):
    """Flat-roofed block cut from the outline, with a parapet."""
    for p in f.cut(s0, s1, k0, k1, poly):
        f.m.mass(mat, p, z0, h, "Roof"); f.m.ring(mat, p, 0, .22, h, h + par)
        if cope: f.m.ring(cope, p, -.05, .27, h + par, h + par + .1)
    return h + par


def shop2(b, f, mat, K, h, rh=3.6, rmat=None, par=.45, cope="Stone", hv=2):
    """Main block of depth K on the street and a lower rear part."""
    D = depth(f, b)
    if D - K < 2: flat(f, mat, None, None, h, par, cope); K = D
    else: flat(f, mat, None, K, h, par, cope); flat(f, rmat or mat, K, None, rh, .3, None)
    for i in range(hv): f.block("Plant", f.len * (.3 + .35 * i), f.len * (.3 + .35 * i) + 1.3, K * .5 - .6, K * .5 + .6, h, h + .75, "Grey")
    if D - K >= 2 and rh > 2:
        f.block("Plant", f.len * .4, f.len * .4 + 1.6, K + 1.5, K + 3, rh, rh + .8, "Grey")
    return f


def pane(f, mat, s0, s1, z0, z1, d):
    """Single flat face standing just off the wall, for long repetitive facades."""
    fs = f.m.solid(mat, [f.p(s, z, d) for s, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))], [(0, 1, 2, 3)], False)[0]; fs.normal_update()
    if fs.normal.dot(Vector((f.n.x, f.n.y, 0))) < 0: fs.normal_flip()


def lite(f, c, w, z0, z1, d=0):
    pane(f, "Frame", c - w / 2, c + w / 2, z0, z1, d + .04); pane(f, "Glass", c - w / 2 + .1, c - .04, z0 + .1, z1 - .1, d + .06); pane(f, "Glass", c + .04, c + w / 2 - .1, z0 + .1, z1 - .1, d + .06)


def rear(f, K, n=2, z=(UP,), w=1.0, s0=0, s1=None):
    g = f.back(s0, f.len if s1 is None else s1, K)
    for a, c in z: g.row(.3, g.len - .3, n, w, a, c, **SASH)


def name(f, s, word, z=3.05, h=.36, mat="White", d=.23, w=None): text(f, s, z, h, word, mat, d, w)


# ------------------------------------------------------------------ west end, north side
def merchant(b):
    f = b.front(0, 2); W = f.len; g = E(b, 4); e = E(b, 2)
    flat(f, "Orange", None, None, H3, .7, "Orange"); f.block("Plant", 6, 9, 6, 9, H3, H3 + 1.6, "Grey")
    for q, n in ((f, 5), (g, 5)):
        L = q.len; u = L / n
        for i in range(n):
            c = u * (i + .5)
            for z0, z1 in ((4.4, 6.0), (7.2, 8.7)): q.win(c, 1.7, z0, z1, "Black", v=1, sill=None)
            q.rect("StoneRed", c - .85, c + .85, 6.15, 7.05, 0, .06)
            for j in range(3): q.rect("Orange", c - .7 + j * .5, c - .3 + j * .5, 6.3, 6.9, 0, .11)
        q.rect("ShopGlass", .5, L - .5, .4, 2.9, 0, .04); q.rect("White", 0, L, 2.95, 3.75, 0, .15)
        for i in range(n + 1): q.rect("Orange", max(0, u * i - .3), min(L, u * i + .3), 0, 2.95, 0, .1)
        for i in range(n):
            q.awning(u * i + .4, u * (i + 1) - .4, "Black", 2.95, 1.0); q.rect("DarkFrame", u * (i + .5) - .05, u * (i + .5) + .05, .4, 2.9, 0, .1)
    door(f, W / 2, "Black", 1.5, 2.3, "DarkFrame"); name(f, W / 2, "THE MERCHANT", 3.15, .4, "Black", .18)
    E(b, 3).row(.5, 16, 5, 1.4, *UP, frame="Black", sill=None); E(b, 3).row(.5, 16, 5, 1.4, *UP2, frame="Black", sill=None); e.row(9, 16, 2, 1.2, *UP, frame="Black", sill=None)


def nandos(b):
    f = E(b, 8); W = f.len; K = 10; D = depth(f, b)
    f.mass("Cream", None, None, None, K, 5.9); flat(f, "Brown", K, None, 5.4, .3, None)
    cols = ("Teal", "White", "Coral", "Cream", "DeepGreen", "OrangeSign", "White", "Teal", "Coral")
    for a, c in ((0, W / 2), (W / 2, W)):
        w = c - a; m = (a + c) / 2; f.gable(a, c, 0, K, 5.9, 8.6, "Slate", "Cream")
        top = lambda s: 5.9 + 2.7 * (1 - abs(s - m) / (w / 2))
        for i in range(12):
            x0, x1 = a + w * i / 12, a + w * (i + 1) / 12; zm = min(4.6 + (i * 5 % 7) * .32, top(x0) - .1, top(x1) - .35)
            for z0, tz, j in ((3.75, None, 0), (zm, 1, 4)):
                lo0 = z0; ma = cols[(i * 2 + j) % 9]
                if tz is None: f.poly(ma, [(x0, lo0), (x1, lo0), (x1, zm + .25), (x0, zm)], 0, .035)
                else: f.poly(ma, [(x0, zm), (x1, zm + .25), (x1, top(x1)), (x0, top(x0))], 0, .035)
        f.win(m, 1.15, 4.3, 6.1, "Black", v=0, h=1, sill=None, t=.12)
    for s in (0, W / 2, W): pass
    f.shop(.1, W - .1, "Black", "DarkFrame", n=5, door=.5, pil="Black", awn="Dark"); name(f, W / 2, "Nando's", 3.05, .42, "RedSign")
    for s in (1.2, 3, 4.8, 6.4): f.rect("White", s, s + .12, 2.42, 2.6, 1.22, 1.24)
    E(b, 1).row(.5, 8.8, 3, 1.1, 1.2, 2.4)


def mcstrip(q, s0, s1, z0, z1, n, **k): q.strip(s0, s1, z0, z1, n, **k)


def dyas(b):
    f = E(b, 7); W = f.len; shop2(b, f, "Buff", 11.5, H2)
    f.strip(.7, W - .7, 4.5, 6.0, 6, "Frame"); f.rect("Frame", .6, W - .6, 4.38, 4.5, 0, .14); f.rect("Frame", .6, W - .6, 6.0, 6.1, 0, .12)
    f.shop(.1, W - .1, "DeepGreen", n=5, door=.62, pil="Buff"); name(f, W / 2, "Robert Dyas", 3.05, .38)


def hsbc(b):
    f = E(b, 2); W = f.len; g = E(b, 1); K = 11.4
    f.mass("Red", None, None, None, K, 8.7); flat(f, "Red", K, None, 6.2, .35, "Stone")
    for q, L in ((f, W), (g, 11.75)):
        q.rect("Stone", 0, L, 0, 4.3, 0, .16); q.rect("Stone", 0, L, 4.3, 4.62, 0, .5); q.rect("Stone", 0, L, 4.62, 4.75, 0, .42); q.rect("Stone", 0, L, 5.35, 5.5, .18, .42)
        n = round(L / .42)
        for i in range(n): q.rect("Stone", L * (i + .5) / n - .07, L * (i + .5) / n + .07, 4.75, 5.35, .24, .36)
        q.rect("Stone", 0, L, 8.35, 8.8, 0, .4); q.rect("Red", 0, L, 8.8, 9.35, -.3, 0); q.rect("Stone", 0, L, 9.35, 9.47, -.35, .08)
        for s in (.0, .27, .5, .73, 1): q.rect("Stone", max(0, min(L - .5, L * s - .25)), max(.5, min(L, L * s + .25)), 4.62, 5.5, .15, .46)
    f.block("Plant", W * .25, W * .75, 2.5, 7, 8.7, 10.3, "Slate")
    for t in (.17, .41, .61, .83): f.win(W * t, 1.05, 5.75, 7.9, v=1, h=2, sill=None, head="Stone")
    for t in (.2, .5, .8): g.win(11.4 * t, 1.05, 5.75, 7.9, v=1, h=2, sill=None, head="Stone")
    f.rect("Timber", 1.25, 2.55, .1, 3.3, .16, .2)
    for c, w, z in ((4.6, 1.3, .7), (6.4, 1.2, 1.4), (8.35, 1.4, .7)): f.rect("ShopGlass", c - w / 2, c + w / 2, z, 3.55, .16, .2)
    for c in (3.55, 5.5, 7.35, 9.45): f.rect("Stone", c - .22, c + .22, 0, 3.75, .16, .34)
    for c in (0, W - .7):
        for z in range(7): f.rect("Stone", c, c + .7, .1 + z * .55, .55 + z * .55, .16, .26)
    f.rect("White", 2.9, W - .6, 3.78, 4.22, .16, .24); name(f, W * .6, "HSBC UK", 3.84, .28, "RedSign", .26)
    rear(f, K, 3, ((6.9, 8.1),))
    for t in (.25, .5, .75): g.rect("ShopGlass", 11.4 * t - .7, 11.4 * t + .7, 1, 3.4, .16, .2)


def eightea(b):
    f = E(b, 0); W = f.len; shop2(b, f, "White", 8.5, 6.5, 3.4, "Stock", hv=0)
    for t in (.27, .73): f.win(W * t, 1.0, 4.35, 5.8, "DarkFrame", **SASH)
    f.shop(.05, W - .05, "Navy", "DarkFrame", n=3, door=.8, pil="Navy"); f.awning(.4, W - .4, "Navy", 2.9, .8); name(f, W / 2, "EightTea9", 3.05, .34); rear(f, 8.5, 2, ((4.3, 5.6),))


def puregym(b):
    f = E(b, 11); W = f.len; shop2(b, f, "PaleConc", 11, 10.2, 5.2, "Stock", .5)
    n = 5; m = 1.2; u = (W - 2 * m) / n
    for i in range(n):
        c = m + u * (i + .5); w = 1.9 if i != 2 else 2.2
        f.rect("Iron", c - w / 2, c + w / 2, 4.6, 9.2, 0, .06)
        for z0, z1 in ((4.7, 6.6), (7.3, 9.1)): f.win(c, w - .1, z0, z1, "Iron", v=2, h=2, sill=None, t=.06)
        f.rect("Stone", c - w / 2 - .18, c - w / 2, 4.4, 9.4, 0, .16); f.rect("Stone", c + w / 2, c + w / 2 + .18, 4.4, 9.4, 0, .16)
    for s in (0, W - .9): f.rect("PaleConc", s, s + .9, 0, 11.1, 0, .18)
    for z in (9.75, 10.0, 10.25): f.rect("Stone", .9, W - .9, z, z + .1, 0, .12)
    f.rect("PaleConc", W * .36, W * .64, 10.2, 11.35, -.25, .12)
    f.shop(.9, W - .9, "Iron", n=7, door=.5); f.rect("Turquoise", .9, W - .9, 2.92, 3.0, .2, .24); name(f, W / 2, "PUREGYM", 3.1, .4, "White"); rear(f, 11, 5, ((7.3, 8.6),))


def beresfords(b):
    f = E(b, 6); W = f.len; g = E(b, 0); flat(f, "Stock", None, 10.5, H3, .55); flat(f, "Stock", 10.5, None, 5.6, .3, None)
    for z0, z1 in ((4.5, 6.2), (7.3, 8.8)):
        for t in (.25, .75):
            for d in (-.55, .55): f.win(W * t + d, .9, z0, z1, **SASH, head="Red")
    f.rect("Stone", 0, W, 6.75, 6.92, 0, .08); f.rect("Stone", 0, W, 9.2, 9.45, 0, .25)
    f.shop(.1, W - .1, "DeepGreen", "Frame", n=5, door=.5, pil="White"); name(f, W / 2, "BERESFORDS", 3.05, .36)
    g.row(1, 10, 3, .9, 4.5, 6.0, **SASH); g.row(1, 10, 3, .9, 7.3, 8.6, **SASH); f.stack(.5, 5, H3, 11.6, "Stock"); f.stack(W - .5, 5, H3, 11.6, "Stock"); rear(f, 10.5, 3, ((7.3, 8.6),))


def schmidt_gails(b):
    f = E(b, 8); W = f.len; S = 8.35; K = 11
    f.mass("Red", None, S, None, K, H3); f.mass("White", S, None, None, K, H3 - .3)
    for s0, s1, m, h in ((0, S, "Red", H3), (S, W, "White", H3 - .3)):
        f.rect(m, s0, s1, h, h + .5, -.25, 0); f.rect("Stone", s0, s1, h + .4, h + .55, -.3, .12)
    flat(f, "Red", K, None, 6.2, .3, None)
    for z0, z1 in ((4.5, 6.2), (7.3, 8.7)):
        for t in (.2, .5, .8): f.win(S * t, 1.0, z0, z1, **SASH, head="Quoin")
    for z in range(13):
        for s, w in ((0, .5 if z % 2 else .32), (S, .5 if z % 2 else .32)):
            a = s if s == 0 else S - w; f.rect("Quoin", a, a + w, 3.75 + z * .45, 4.13 + z * .45, 0, .05)
    f.shop(.1, S - .05, "DeepGreen", "DeepGreen", n=4, door=.5, pil="DeepGreen"); name(f, S / 2, "SCHMIDT", 3.05, .36)
    for t in (.2, .5, .8): c = S + (W - S) * t; f.round(c, 1.15, 4.4, 5.75, head="Cream"); f.win(c, 1.0, 7.1, 8.5, **SASH)
    f.rect("Cream", S, W, 6.65, 6.8, 0, .1)
    f.shop(S + .05, W - .1, "RedSign", "White", n=4, door=.75, pil="White", awn="Awning"); name(f, (S + W) / 2, "GAIL's", 3.05, .4)
    g = E(b, 9); g.row(1, 10.5, 3, .9, 4.5, 6, **SASH); g.row(1, 10.5, 3, .9, 7.2, 8.5, **SASH); rear(f, K, 5, ((7.3, 8.6),)); f.stack(S, 5.5, H3, 11.8, "Red"); f.block("Plant", 3, 5, 4, 6, H3, 10.3, "Grey")
    q = E(b, 7); q.row(1, 19, 5, 1.0, 1.0, 2.3); q.row(1, 19, 5, 1.0, 4.2, 5.4)


def tesco(b):
    f = E(b, 7); W = f.len; K = 9.5; e = 8.0; D = depth(f, b)
    f.mass("Red", None, None, None, K, e); roof(f, 0, W, 0, K, e, 11.8, "Slate", "Red", 1, 1, ov=.3); flat(f, "Red", K, None, 4.6, .3, None)
    f.rect("Stone", 0, W, 0, 1.95, 0, .12); f.rect("Stone", 0, W, 7.62, 7.98, 0, .2)
    for c, w, sp in ((2.1, 2.1, 1.95), (W / 2, 3.4, 2.0), (W - 2.1, 2.1, 1.95)):
        r = w / 2; pts = [(c - r, .35), (c + r, .35)] + [(c + r * math.cos(math.pi * i / 10), sp + r * math.sin(math.pi * i / 10)) for i in range(11)]
        f.arch_band(c, r, sp, r, .38, "Stone", 0, .16, 10); f.poly("ShopGlass", pts, 0, .15)
        f.rect("DarkFrame", c - .05, c + .05, .35, sp, .15, .2); f.rect("DarkFrame", c - r, c + r, sp - .05, sp + .05, .15, .2)
    for c in (2.1, W - 2.1):
        f.rect("Stone", c - 1.35, c + 1.35, 3.45, 7.65, 0, .1); f.rect("Glass", c - 1.05, c + 1.05, 5.1, 7.4, .1, .13)
        for i in range(4): x = c - 1.05 + .7 * i; f.rect("Stone", x - .06, x + .06, 5.1, 7.4, .1, .2)
        f.rect("Stone", c - 1.05, c + 1.05, 6.35, 6.5, .1, .2); f.rect("Stone", c - 1.3, c + 1.3, 4.9, 5.1, .1, .28)
        f.poly("DeepGreen", [(c - .22, 4.3), (c, 3.95), (c + .22, 4.3), (c, 4.65)], .1, .15)
    bay(f, W / 2, 2.4, "flat", ((5.4, 7.3),), "Stone", 7.7, .8, .6, frame="Stone", trim=None, zb=4.8); f.m.cone("Stone", [f.p(W / 2 - 1.2, 4.8, 0), f.p(W / 2 - .6, 4.8, .8), f.p(W / 2 + .6, 4.8, .8), f.p(W / 2 + 1.2, 4.8, 0)], f.p(W / 2, 4.1, 0))
    for c, w in ((2.6, 1.7), (W / 2, 1.3), (W - 2.6, 1.7)): f.block("Slate", c - w / 2, c + w / 2, .35, 3, e, 9.7, "Roof"); Front(f.m, f.q(0, .35), f.q(W, .35)).win(c, w - .15, 8.45, 9.6, "DarkFrame", v=1, sill=None)
    text(f, W / 2, 2.75, .42, "TESCO", "RedSign", .22); text(f, W / 2, 2.3, .34, "express", "BlueSign", .22)
    f.stack(W - .8, K / 2, 9, 12.4, "Red"); rear(f, K, 3, ((5.2, 6.8),))


# ------------------------------------------------------------------ middle, north side
def boots(b):
    f = b.front(0, 3); W = f.len; u = W / 3; flat(f, "Concrete", None, 13, 6.9, .1, None)
    flat(f, "Concrete", 13, None, 6.6, .35, "Concrete"); top = Front(b, f.q(0, 1.0), f.q(W, 1.0)); f.block("Concrete", .02, W - .02, 1.0, 12.5, 6.9, 9.7)
    f.rect("Concrete", 0, W, 9.35, 9.75, -1.05, 0); f.rect("Concrete", 0, W, 6.9, 7.3, -.2, 0)
    for i in range(3):
        top.strip(u * i + .3, u * (i + 1) - .3, 7.7, 9.2, 6, "DarkFrame")
        for j in range(3): f.win(u * i + u * (j + .5) / 3, 1.15, 4.55, 5.95, "Frame", v=0, h=0, sill=None, t=.1)
        f.shop(u * i + .15, u * (i + 1) - .15, "Navy", n=4, door=.5, stall=.2)
    for i in range(4): s = min(max(u * i, .15), W - .15); f.rect("Concrete", s - .15, s + .15, 6.9, 9.5, -1.0, 0); f.rect("Buff", s - .15, s + .15, 0, 3.6, 0, .24)
    f.rect("Navy", u + .3, 2 * u - .3, .3, 1.9, .1, .13); name(f, W / 2, "Boots", 3.0, .48); f.block("Plant", 5, 9, 20, 23, 6.6, 8, "Grey"); f.block("Plant", 9, 11, 30, 34, 6.6, 7.8, "Grey")
    E(b, 7).row(2, 47, 9, 1.4, *UP); E(b, 6).row(1, 17, 4, 1.4, *UP)


def superdrug(b):
    f, g = E(b, 7), E(b, 8); h = 9.7; K = 13
    fr = b.front(7, 0); flat(fr, "RedBrown", None, K, h, .5); flat(fr, "RedBrown", K, None, 6.6, .35)
    for q, n in ((f, 2), (g, 3)):
        L = q.len; q.rect("White", 0, L, 4.25, 6.15, 0, .03); q.strip(.35, L - .35, 4.5, 5.9, n * 2, "Frame", d=.16)
        q.row(.2, L - .2, n + 1, 1.0, 7.4, 8.5, v=0, sill="White"); q.shop(.05, L - .05, "Black", n=n + 1, door=.5)
    name(g, g.len / 2, "Superdrug", 3.05, .4); E(b, 6).row(14, 35, 5, 1.2, *UP); E(b, 0).row(1, 20, 5, 1.2, *UP); rear(fr, K, 5, ((7.4, 8.6),)); fr.block("Plant", 5, 8, 18, 21, 6.6, 8, "Grey")


def lloyds(b):
    f = b.front(1, 3); W = f.len; h = 9.7; K = 13; g = E(b, 3); w = E(b, 0)
    flat(f, "RedBrown", None, K, h, .5); flat(f, "RedBrown", K, None, 6.6, .35)
    f.row(.4, W - .4, 5, 1.05, *UP, **SASH, head="Stone"); f.row(.4, W - .4, 5, 1.05, *UP2, **SASH, head="Stone"); f.rect("Stone", 0, W, 6.6, 6.75, 0, .08)
    f.rect("Stone", 0, W, 0, 3.75, 0, .14); f.rect("DeepGreen", .1, W - .1, 2.95, 3.6, .14, .26); name(f, W / 2, "LLOYDS BANK", 3.05, .38, d=.28)
    for i in range(4): c = .9 + (W - 1.8) * (i + .5) / 4; f.rect("Timber" if i == 3 else "ShopGlass", c - .75, c + .75, .1 if i == 3 else .7, 2.75, .14, .18)
    g.row(.5, 13, 5, 1.05, *UP, **SASH, head="Stone"); g.row(.5, 13, 5, 1.05, *UP2, **SASH, head="Stone"); g.rect("Stone", 0, 13, 0, 3.75, 0, .03); g.row(.5, 13, 4, 1.4, .9, 2.8, v=1, sill=None, frame="DarkFrame")
    g.row(14, 34, 6, 1.1, *UP); E(b, 4).row(.5, 8.7, 3, 1.1, *UP); rear(f, K, 4, (UP2,)); f.block("Plant", 3, 6, 20, 23, 6.6, 8, "Grey"); f.block("Plant", 3, 5, 5, 7, h, h + 1.4, "Grey")


def mands(b):
    f = b.front(1, 3); W = f.len; h = 10.6; K = 15; g = E(b, 0); r = E(b, 5)
    flat(f, "PaleConc", None, K, h, .5, "PaleConc"); flat(f, "PaleConc", K, None, 7.6, .4, "PaleConc")
    a, c, n = 1.5, W - 1.1, 14; f.rect("Glass", a, c, 5.1, 9.6, 0, .04); f.rect("BlueGlass", a, c, 5.1, 6.6, .04, .06)
    for i in range(n + 1): s = a + (c - a) * i / n; f.rect("Tan" if i % 2 else "PaleConc", s - .17, s + .17, 4.9, 9.8, 0, .4)
    f.rect("PaleConc", a - .2, c + .2, 4.75, 5.0, 0, .45); f.rect("PaleConc", a - .2, c + .2, 9.7, 9.95, 0, .45)
    f.rect("ShopGlass", .8, W - .8, 0, 3.1, 0, .04); f.rect("White", 0, W, 3.1, 4.3, 0, .7)
    for i in range(6): s = .8 + (W - 1.6) * i / 5; f.rect("PaleConc", s - .25, s + .25, 0, 3.1, 0, .16)
    for i in range(1, 15): s = .8 + (W - 1.6) * i / 15; f.rect("DarkFrame", s - .04, s + .04, 0, 3.1, 0, .1)
    text(f, W / 2, 3.45, .5, "MARKS & SPENCER", "DeepGreen", .74); g.row(20, 44, 5, 1.6, 4.6, 6.0); g.rect("PaleConc", 0, 45, 3.6, 3.9, 0, .06)
    r.rect("Dark", 3, 8, 0, 3.6, 0, .05); r.row(9, 26, 5, 1.6, 4.6, 6.0); E(b, 4).row(2, 29, 6, 1.6, 4.6, 6.0)
    for s, k, w in ((5, 20, 5), (15, 24, 4), (8, 33, 6)): f.block("Plant", s, s + w, k, k + 3.5, 7.6, 9.2, "Grey")


# ------------------------------------------------------------------ south side
def coop(b):
    f = E(b, 0); W = f.len; flat(f, "Red", None, None, H2, .55)
    for t in (.27, .73): f.win(W * t, 1.15, *UP, **SASH, head="Stone")
    f.shop(.05, W - .05, "Lilac", "Frame", n=3, door=.5, pil="White"); name(f, W / 2, "Co-op Funeralcare", 3.08, .34, w=4.2); f.rect("Stone", 0, W, 6.55, 6.75, 0, .14)
    q = E(b, 2); q.row(.3, 5.3, 2, 1.0, *UP, **SASH); door(q, 1.4)


def yaya(b):
    f = E(b, 4); W = f.len; flat(f, "Cream", None, None, 6.6, .45, "White")
    f.round(1.35, 1.5, 4.25, 5.2, head="White"); 
    for t in (.5, .82): f.win(W * t, 1.15, 4.35, 5.85, **SASH, head="White")
    f.shop(.05, W - .05, "Black", "Black", n=5, door=.45, pil="Black"); name(f, W / 2, "YAYA", 3.05, .4, "Ivory"); f.rect("White", 0, W, 6.3, 6.5, 0, .18)
    for i in (0, 2): E(b, i).win(2, 1.1, 4.4, 5.8, **SASH)


def santander(b):
    f = b.front(3, 0); W = f.len; h = 8.0; shop2(b, f, "Brown", 16.5, h, 4.0, None, .5, "White", 0); u = W / 6
    f.rect("White", 0, W, 7.05, 7.35, 0, .12); f.rect("White", 0, W, 4.05, 4.3, 0, .1)
    for i in (0, 2, 5):
        c = u * (i + .5); f.rect("White", c - .85, c + .85, 4.3, 7.1, 0, .6); f.rect("Glass", c - .7, c + .7, 5.2, 6.9, .6, .64); f.rect("White", c - .04, c + .04, 5.2, 6.9, .6, .7)
        for sd in (-1, 1): x = c + sd * .85; f.rect("Glass", min(x, x + sd * .03), max(x, x + sd * .03), 5.2, 6.9, .12, .5)
    for i in (1, 3, 4): f.win(u * (i + .5), 1.15, 5.0, 6.8, v=1, h=1, sill="White")
    S = W * .38
    f.shop(.05, S, "Green", "Frame", n=3, door=.5, pil="White", z=3.05, top=3.85); f.shop(S + .1, W - .05, "White", "RedSign", n=5, door=.45, pil="White", z=3.05, top=3.85); name(f, S + (W - S) / 2, "Santander", 3.2, .42, "RedSign")
    f.block("Plant", 4, 7, 6, 10, h, h + 1.5, "Grey"); f.block("Plant", 8, 11, 11, 14, h, h + 1.2, "Grey"); g = E(b, 0); g.row(.8, 16, 6, 1.2, 5.0, 6.6, v=1); g.rect("White", 0, 16.4, 4.05, 4.3, 0, .1); rear(f, 16.5, 4, ((5.2, 6.6),))


def zizzi(b):
    f = E(b, 5); W = f.len; D = depth(f, b); flat(f, "BlueGrey", None, 21, 7.4, .5, "Dark"); flat(f, "Brown", 21, None, 4, .3, None)
    f.rect("BlueGrey", 0, W, 3.6, 4.2, 0, .15); f.strip(.7, W * .47, 4.7, 6.3, 3, "DarkFrame", "ShopGlass"); f.strip(W * .53, W - .7, 4.7, 6.3, 3, "DarkFrame", "ShopGlass"); f.rect("BlueGrey", 0, W, 6.6, 6.85, 0, .1)
    f.shop(.3, W - .3, "BlueGrey", n=4, door=.5, pil="BlueGrey", top=3.7); name(f, W / 2, "ZIZZI", 3.05, .46, "Copper"); f.block("Plant", 2, 5, 9, 12, 7.4, 8.6, "Grey"); rear(f, 21, 3, ((4.8, 6.1),))


def greggs_w(b):
    f = E(b, 5); W = f.len; K = 10; shop2(b, f, "White", K, 6.5, 3.8, "Stock", .45, "Stone", 0)
    f.rect("DarkFrame", W * .22, W * .78, 4.1, 6.0, 0, .55); f.rect("Glass", W * .22 + .1, W * .78 - .1, 4.35, 5.8, .55, .59)
    for t in (.41, .59): f.rect("DarkFrame", W * t - .04, W * t + .04, 4.35, 5.8, .55, .63)
    for s in (W * .22 - .02, W * .78): f.rect("Glass", s, s + .02, 4.35, 5.8, .1, .48)
    f.shop(.05, W - .05, "BlueSign", n=4, door=.75, pil="White"); name(f, W / 2, "GREGGS", 3.05, .42); f.rect("OrangeSign", W / 2 - 1.85, W / 2 - 1.5, 3.08, 3.43, .2, .24); rear(f, K, 2, ((4.3, 5.6),))


def sue_ryder(b):
    f = E(b, 7); W = f.len; shop2(b, f, "Red", 14, 6.8, 5.0, "Red", .5, "White", 0)
    f.row(.3, W - .3, 3, 1.15, *UP, **SASH, head="White"); f.rect("White", 0, W, 6.45, 6.8, 0, .3)
    f.shop(.05, W - .05, "PaleBlue", "Frame", n=4, door=.5, pil="White"); name(f, W / 2, "Sue Ryder", 3.05, .4, "Navy"); f.block("Plant", 2, 4, 20, 23, 5, 6, "Grey"); E(b, 4).row(1, 18, 5, 1.1, 1.2, 2.4); E(b, 5).row(.5, 8.4, 2, 1.4, 1.2, 2.4)


def stellisons(b):
    f = E(b, 2); W = f.len; shop2(b, f, "Red", 16, 7.0, 6.0, "Red", .5, "White", 0)
    f.rect("White", 0, W, 6.05, 6.5, 0, .1); f.rect("White", 0, W, 3.95, 4.2, 0, .1); f.row(.3, W - .3, 4, 1.4, 4.4, 5.9, v=1, sill=None)
    f.shop(.05, W - .05, "BlueSign", n=5, door=.5); name(f, W / 2, "stellisons", 3.03, .42); f.block("Plant", 2, 5, 20, 24, 6, 7.2, "Grey"); f.block("Plant", 5, 7, 28, 31, 6, 7, "Grey"); E(b, 0).row(.6, 10, 3, 1.3, 4, 5.2)
    E(b, 1).row(3, 34, 7, 1.2, 3.9, 5.2)


def natwest(b):
    f = E(b, 0); g = E(b, 3); h = 10.2; flat(f, "PaleConc", None, None, h, .5, "PaleConc")
    for q, n in ((f, 9), (g, 9)):
        L = q.len; u = L / n
        for i in range(n):
            c = u * (i + .5)
            for z0, z1 in ((4.5, 6.6), (7.4, 9.5)): q.rect("Glass", c - .48, c + .48, z0, z1, 0, .04); q.rect("DarkFrame", c - .48, c + .48, z0 + .6, z0 + .68, 0, .08)
        for i in range(n + 1): s = min(max(u * i, .14), L - .14); q.rect("PaleConc", s - .14, s + .14, 3.9, h + .3, 0, .3)
        for z in (3.7, 6.8, 9.8): q.rect("PaleConc", 0, L, z, z + .45, 0, .22)
        q.shop(.1, L - .1, "Dark", n=6, door=.3 if q is g else .7, pil="PaleConc")
    f.block("Plant", 4, 9, 4, 9, h, h + 1.9, "Grey"); name(f, f.len / 2, "NatWest", 3.05, .4)
    for e in (1, 2): E(b, e).row(1, E(b, e).len - 1, 4, 1.1, *UP, v=1); E(b, e).row(1, E(b, e).len - 1, 4, 1.1, *UP2, v=1)


def iceland(b):
    f = b.front(5, 7); W = f.len; h = 7.2; flat(f, "Red", None, 20, h, .45, "White"); flat(f, "Red", 20, None, 5.2, .3, None)
    f.rect("White", 0, W, 3.95, 4.25, 0, .16); f.rect("White", 0, W, 6.65, 7.0, 0, .16); f.strip(.5, W - .5, 4.3, 6.6, 9, "Frame"); f.rect("Frame", .5, W - .5, 5.2, 5.28, 0, .1)
    for s in (0, W / 2 - .25, W - .5): f.rect("White", s, s + .5, 0, 7.0, 0, .13)
    f.shop(.1, W - .1, "RedSign", "RedSign", n=8, door=.3, z=3.0, top=3.85); name(f, W * .3, "Iceland", 3.15, .5); f.block("Plant", 3, 6, 9, 12, h, h + 1.3, "Grey"); f.block("Plant", 8, 10, 23, 25, 5.2, 6.4, "Grey")
    E(b, 7).row(1, 12, 3, 1.3, *UP); E(b, 4).row(8, 26, 5, 1.2, 3.6, 4.6)


def ingle(b):
    f = E(b, 3); W = f.len; m = W / 2; flat(f, "Red", None, None, 6.8, .5)
    for a, c, sg, n, col in ((0, m, "Black", 2, "Ivory"), (m, W, "RedSign", 2, "White")):
        f.row(a + .4, c - .4, n, 1.5, 4.4, 5.9, v=1, h=0, head="White"); f.shop(a + .05, c - .05, sg, n=3, door=.7, pil="White")
    f.rect("White", m - .2, m + .2, 0, 7.3, 0, .1); f.block("Plant", 2, 4, 5, 7, 6.8, 7.8, "Grey"); E(b, 1).row(.5, 12, 4, 1.1, 4.4, 5.7); E(b, 1).row(.5, 12, 3, 1.2, .9, 2.3)


def royalmail(b):
    f, g = E(b, 3), E(b, 2); W = f.len; D = g.len; e = 7.3
    b.mass("Red", b.o, 0, e)
    oo = [b.o[i] for i in (0, 1, 3, 4)]; lo = [(*p, e) for p in Model.inset(oo, -.4)]; hi = [(*p, 10.2) for p in Model.inset(oo, 4.6)]
    fs = b.loft("BrownRoof", lo, hi); fs[1].material_index = b.names.index("Roof"); b.ring("BrownRoof", [p[:2] for p in hi], -.1, .3, 10.1, 10.4)
    for i in range(3): f.block("Plant", 8 + i * 4.5, 11 + i * 4.5, 9 + i * 2, 12 + i * 2, 10.2, 11.2, "Grey")
    for w, n in ((f, 9), (g, 8), (E(b, 0), 7), (E(b, 4), 7)):
        L = w.len; w.rect("White", 0, L, e - .4, e, 0, .38); w.rect("Stone", 0, L, 3.75, 3.95, 0, .08)
        for i in range(n):
            c = L * (i + .5) / n; w.win(c, 1.2, 4.55, 6.4, v=1, h=2, sill="White")
            if w in (f, g) and i == n // 2 and w is f: continue
            w.win(c, 1.2, 1.0, 3.0, v=1, h=2, sill="White")
    E(b, 1).rect("White", 0, 3.6, e - .4, e, 0, .38); E(b, 1).rect("Stone", 0, 3.6, 3.75, 3.95, 0, .08)
    c = W * 4.5 / 9; f.rect("Stone", c - 1.1, c + 1.1, 0, 3.4, 0, .2); f.rect("Timber", c - .7, c + .7, .1, 2.6, .2, .24); f.rect("RedSign", c - 3.2, c + 3.2, 3.42, 3.75, .08, .16); name(f, c, "Royal Mail", 3.46, .24, "Yellow", .18)


def halifax(b):
    f = b.front(4, 6); W = f.len; K = 11.5; e = 7.1
    f.mass("Orange", None, None, None, K, e); lo = [(*p, e) for p in f.quad(-.35, W + .35, -.35, K + .35)]; hi = [(*p, 9.9) for p in f.quad(3.6, W - 3.6, 3.6, K - 3.6)]
    b.loft("BrownRoof", lo, hi)[1].material_index = b.names.index("Roof"); b.ring("BrownRoof", [p[:2] for p in hi], -.1, .25, 9.8, 10.1); flat(f, "Orange", K, None, 5.6, .35)
    f.rect("White", 0, W, e - .35, e, 0, .3); f.rect("Stone", 0, W, 3.7, 3.95, 0, .1)
    for i in range(5):
        c = W * (i + .5) / 5; f.win(c, 1.1, 4.6, 6.3, v=1, h=2, sill="Stone", head="StoneRed")
        if i: f.round(c, 1.5, .8, 2.35, head="Stone", seg=8)
    c = W * .1; f.arch_band(c, .7, 2.3, .7, .25, "Stone", 0, .14, 8); f.poly("BlueSign", [(c - .7, .05), (c + .7, .05)] + [(c + .7 * math.cos(math.pi * i / 8), 2.3 + .7 * math.sin(math.pi * i / 8)) for i in range(9)], 0, .08)
    f.rect("BlueSign", W * .32, W * .88, 3.28, 3.68, .1, .2); name(f, W * .6, "HALIFAX", 3.33, .3, d=.22); f.stack(W - 1.2, K * .55, 7.5, 11.6, "Orange"); rear(f, K, 4, ((5.9, 6.7),)); E(b, 3).row(1, 11, 3, 1.1, 4.6, 6.2, h=1); E(b, 6).row(.5, 9, 3, 1.1, 4.6, 6.2, h=1)


def kfc(b):
    f = E(b, 7); W = f.len; K = 11; e = 6.9
    f.mass("Red", None, None, None, K, e); roof(f, 0, W + 1.2, 0, K, e, 10.0, "Slate", "Red", 1, 1); flat(f, "Red", K, None, 4.2, .35); P = 11.1
    f.rect("White", .3, P, 4.15, 6.3, 0, .06); f.row(.3, P, 4, 1.5, 4.4, 6.0, v=1, sill=None); f.win((P + W) / 2, .8, 4.5, 5.9, v=0)
    for i in range(5): s = .3 + (P - .3) * i / 4; f.rect("Red", max(.3, s - .15), min(P, s + .15), 4.15, 6.3, 0, .1)
    f.shop(.05, P - .05, "Black", n=6, door=.5, pil="Black"); name(f, P / 2, "KFC", 3.02, .48, "RedSign"); f.rect("Dark", P + .2, W - .25, 0, 2.8, 0, .06); f.rect("Stone", P + .1, W - .1, 2.8, 3.1, 0, .1)
    f.stack(2.2, K * .5, 7.3, 11.6, "Red"); rear(f, K, 3, ((4.7, 6.0),)); f.block("Plant", 5, 8, 14, 17, 4.2, 5.4, "Grey")


def nero(b):
    f = E(b, 2); W = f.len; g = E(b, 3); flat(f, "Red", None, None, 6.8, .7, "White")
    for q, n in ((f, 2), (g, 3)):
        L = q.len; q.rect("White", 0, L, 3.75, 4.05, 0, .1); q.row(.8 if q is g else .3, L - (.8 if q is f else .3), n, 1.4, 4.5, 6.0, v=1)
    f.shop(.05, W - .6, "BlueSign", n=4, door=.35); g.shop(.6, 6, "BlueSign", n=4, door=.9); f.rect("White", W - .6, W, 0, 7.5, 0, .14); g.rect("White", 0, .6, 0, 7.5, 0, .14); name(f, (W - .6) / 2, "CAFFE NERO", 3.08, .36, w=4.6)
    E(b, 0).row(.5, 6.4, 2, 1.1, 4.5, 5.8); E(b, 1).row(1, 9, 3, 1.1, 4.5, 5.8); f.block("Plant", 2, 4, 5, 7, 6.8, 7.7, "Grey")


def specs_voda(b, e, left, sign, word):
    f = E(b, e); W = f.len; K = 8.6; h = 9.2
    f.mass("Stock", None, None, None, K, h); roof(f, 0, W, 0, K, h, 11.9, "Slate", "Stock", int(left), int(not left), ol=None if left else 0, orr=0 if left else None); flat(f, "Stock", K, None, 3.6, .3, None)
    for z in (UP, UP2): f.row(.2, W - .2, 2, 1.1, *z, **SASH, head="Red")
    f.rect("Stone", 0, W, 6.7, 6.85, 0, .06); f.shop(.05, W - .05, sign, "Frame" if left else "DarkFrame", n=3, door=.5, pil="White"); name(f, W / 2, word, 3.05, .38, w=W - 1); rear(f, K, 2, (UP, UP2), .9)
    g = E(b, 3 if left else 2); x = lambda t: g.len - t if left else t; g.win(x(2.6), .9, *UP, **SASH); g.win(x(2.6), .9, *UP2, **SASH); g.win(x(6), .9, *UP2, **SASH); f.stack(.55 if left else W - .55, K * .5, 10, 13, "Stock")


# ------------------------------------------------------------------ Greggs east and The Beeches
def greggs_e(b):
    """Same proportions as the neighbouring terrace models 861, 862 and 1304 (eaves 9.7, ridge 11.3)."""
    f = E(b, 0); W = f.len; D = depth(f, b); f.mass("Stock", None, None, None, None, 9.7); roof(f, 0, W, 0, D, 9.7, 11.3, "Slate", "Stock", ov=.3)
    for a, h in ((9.2, 9.5), (9.5, 9.66), (6.86, 7.0)): f.rect("StoneRed", 0, W, a, h, 0, .22 if a == 9.5 else .1)
    for c in (.27, .73):
        for z0, z1 in ((4.55, 6.15), (7.45, 8.75)):
            s = W * c; f.win(s, .95, z0, z1, sill="White", **SASH)
            for a in (s - .72, s + .48): f.rect("StoneRed", a, a + .24, z0, z1, 0, .06)
            f.rect("StoneRed", s - .72, s + .72, z1, z1 + .28, 0, .06)
            if z0 < 5: f.rect("Brown", s - .84, s + .84, z1 + .28, z1 + .44, 0, .16)
    for s in (0, W - .16): f.m.loft("Stock", *[[(*f.q(x, k), z) for k, z in ((-.1, 9.7), (D + .1, 9.7), (D + .1, 9.95), (D / 2, 11.55), (-.1, 9.95))] for x in (s, s + .16)])
    f.stack(W - .6, D * .5, 10.1, 12.6, "Stock", .75, 1.9); f.shop(.05, W - .05, "BlueSign", n=3, door=.75, pil="Dark"); name(f, W / 2, "GREGGS", 3.05, .42); f.rect("OrangeSign", W / 2 - 1.85, W / 2 - 1.5, 3.08, 3.43, .2, .24)
    r = E(b, 2)
    for z in (4.7, 7.4): r.row(.2, W - .2, 2, .85, z, z + 1.3, **SASH)
    door(r, 1.5, "Dark"); r.win(3.4, .9, 1.1, 2.2)


def beeches(b):
    f, g = E(b, 10), E(b, 7); e = 9.0; R = "Tile"; X = 30.5; U = "Red"
    west = f.cut(X, None); east = g.cut(None, 44, None, 19.2) + [[b.o[8], b.o[9], g.q(44, 14), g.q(44, 0)]]; link = [p for p in f.cut(None, X, poly=g.cut(44)) if len(p) > 3] + f.cut(None, X, poly=g.cut(None, 44, 19.2))
    for ps, m, h in ((west, U, e), (east, U, e), (link, "Buff", 6.6)):
        for p in ps: b.mass(m, p, 0, h, "Roof")

    def top(q, s0, s1, k0, k1, z0, z1, ins, ov=.45):
        lo = [(*p, z0) for p in q.quad(s0 - ov, s1 + ov, k0 - ov, k1 + ov)]; hi = q.quad(s0 + ins, s1 - ins, k0 + ins, k1 - ins)
        b.loft(R, lo, [(*p, z1) for p in hi])[1].material_index = b.names.index("Clad"); b.ring(R, hi, -.12, .25, z1 - .05, z1 + .3)
    top(f, X, 79.9, 0, 20.6, e, 12.6, 4.6); top(g, 0, 44, 0, 17.9, e, 12.6, 4.3); top(f, 4, X + 3, 0, 13.9, 6.6, 9.4, 4.2)
    for s, k, w, d in ((38, 7, 7, 6), (49, 7, 5, 6), (58, 6, 8, 7), (69, 7, 5, 6)): f.block("Plant", s, s + w, k, k + d, 12.6, 13.5, "Grey")
    for s, k, w, d in ((7, 6, 7, 5), (18, 6, 8, 5), (31, 6, 6, 5)): g.block("Plant", s, s + w, k, k + d, 12.6, 13.5, "Grey")

    def gab(q, s, w, stone=True, dd=.0, back=6.0, z=9.0, wall=U, up=.55, n=3):
        """Gabled facade section with a stone bay."""
        cross(q, s - w / 2, s + w / 2, 0, back, z, z + w * up, R, wall, .25, "Stone", dd)
        q.rect(wall, s - w / 2, s + w / 2, 0, z, 0, .3)
        if stone:
            q.rect("Stone", s - 1.45, s + 1.45, 0, 6.3, .3, .8)
            for i in range(2): [pane(q, "Glass", s + x - .37, s + x + .37, .9 + i * 3, 2.7 + i * 3, .84) for x in (-.83, 0, .83)]
            lite(q, s, 1.5, 7.0, 8.5, .3)
        else:
            for i in range(n): lite(q, s, 1.5, .9 + i * 3, 2.5 + i * 3, .3)

    def rows(q, s0, s1, n, fl=3, z=.95, skip=()):
        for j in range(fl):
            for i in range(n):
                c = s0 + (s1 - s0) * (i + .5) / n
                if any(abs(c - a) < w / 2 + .7 for a, w in skip): continue
                lite(q, c, 1.25, z + 3 * j, z + 1.45 + 3 * j)
    # road side
    G1 = ((38, 6), (54.5, 6), (72, 6)); rows(f, X + .5, 79.4, 16, skip=G1)
    for s, w in G1: gab(f, s, w, s != 54.5)
    q = E(b, 11); rows(q, .5, 28.3, 8, skip=((8, 6.5), (24.5, 0))); gab(q, 8, 6.5)
    # south-west corner wing
    c = f.cut(59.9, None, 20.6)[0]; b.loft(R, [(*p, e) for p in Model.inset(c, -.4)], [(*p, 12.2) for p in Model.inset(c, 3.7)])
    q = E(b, 0); rows(q, .4, 17.1, 5, skip=((8.7, 5.5),)); gab(q, 8.7, 5.5)
    q = E(b, 1); q.row(.5, 8.4, 2, 1.2, .95, 2.4); q.row(.5, 8.4, 2, 1.2, 3.95, 5.4); q.row(.5, 8.4, 2, 1.2, 6.95, 8.4)
    q = E(b, 2); rows(q, .4, 29.2, 9, skip=((7, 5.5), (22, 5.5))); gab(q, 7, 5.5); gab(q, 22, 5.5)
    # east block
    rows(g, .5, 44.5, 13, skip=((9, 6), (35, 6))); gab(g, 9, 6); gab(g, 35, 6); q = E(b, 6); rows(q, .4, 17.5, 5, skip=((9, 6),)); gab(q, 9, 6); q = E(b, 8); rows(q, .4, 13.7, 4, skip=((7, 5.5),)); gab(q, 7, 5.5, False)
    q = E(b, 5); rows(q, .5, 39, 12, skip=((10, 5.5), (28, 5.5))); gab(q, 10, 5.5); gab(q, 28, 5.5)
    # link: double-height arches, dormers, entrance gable with an open timber truss
    q = E(b, 4); L = q.len; ent = 19.5

    def arch(w, c, r=1.35, sp=3.9):
        w.arch_band(c, r, sp, r, .35, "Red", 0, .1, 8); w.poly("Dark", [(c - r, .1), (c + r, .1)] + [(c + r * math.cos(math.pi * i / 8), sp + r * math.sin(math.pi * i / 8)) for i in range(9)], 0, .04)
        for x in (-.45, .45): pane(w, "Clad", c + x - .04, c + x + .04, .1, sp + 1.1, .06)
        for x in (-r - .35, r): w.rect("Red", c + x, c + x + .35, 0, sp, 0, .1)
        w.rect("Red", c - r, c + r, 2.9, 3.15, 0, .09)
    for c in (2.6, 6.8, 11, 26.2): arch(q, c)
    for c in (4, 9, 14, 19, 24, 28.5): arch(f, c)
    for w, cs in ((q, (4.7, 9, 13.6)), (f, (6.5, 16.5, 26))):
        for c in cs: cross(w, c - 1.2, c + 1.2, -.05, 4, 7.7, 9.0, R, "Buff", .2, "Frame", 0); w.rect("Buff", c - 1.2, c + 1.2, 6.4, 7.7, -.2, .05); w.rect("Glass", c - .75, c + .75, 6.75, 7.75, .05, .1); w.rect("Frame", c - .04, c + .04, 6.75, 7.75, .05, .13)
    w = 7.2; q.rect("Buff", ent - w / 2, ent + w / 2, 0, 8.6, -.3, .35); q.gable(ent - w / 2 - .4, ent + w / 2 + .4, -1.0, 7, 8.5, 12.7, R, "Buff")
    q.rect("Dark", ent - 2.3, ent + 2.3, 0, 7.6, .35, .4); [q.rect("DarkFrame", ent + x - .05, ent + x + .05, 0, 7.6, .4, .46) for x in (-1.15, 0, 1.15)]; q.rect("Red", ent - 2.3, ent + 2.3, 3.3, 3.7, .4, .47)
    for x0, x1, z0, z1 in ((-w / 2 - .4, 0, 8.4, 12.7), (0, w / 2 + .4, 12.7, 8.4)): q.poly("Timber", [(ent + x0, z0 - .1), (ent + x1, z1 - .1), (ent + x1, z1 + .15), (ent + x0, z0 + .15)], .95, 1.12)
    q.rect("Timber", ent - w / 2 - .3, ent + w / 2 + .3, 8.4, 8.65, .95, 1.12); q.rect("Timber", ent - .1, ent + .1, 8.6, 12.5, .95, 1.1)
    for sg in (-1, 1): q.poly("Timber", [(ent, 9.0), (ent, 8.75), (ent + sg * 1.9, 10.5), (ent + sg * 1.7, 10.65)], .97, 1.09); q.rect("Timber", ent + sg * w / 2 - .12, ent + sg * w / 2 + .12, 6.8, 8.4, .35, 1.1)
    q = E(b, 3); q.win(3.4, 1.4, .9, 2.6, v=1); q.win(3.4, 1.4, 3.9, 5.4, v=1)
    q = E(b, 9); q.win(3.7, 1.4, .9, 2.6, v=1); q.win(3.7, 1.4, 3.9, 5.4, v=1)
    for w, s, k in ((f, 46, 2.6), (f, 63, 2.6), (f, 75.5, 17), (f, 40, 17), (g, 15, 2.6), (g, 28, 2.6), (g, 22, 15)): w.stack(s, k, 10, 14.2, "Red", .8, 1.7)


FUN = {633: royalmail, 624: mands, 625: boots, 626: superdrug, 627: lloyds, 1006: schmidt_gails, 1005: tesco, 854: puregym, 629: iceland, 615: merchant, 766: coop, 764: yaya, 850: nandos, 767: dyas, 855: hsbc, 844: santander,
       856: eightea, 864: zizzi, 852: greggs_w, 853: beresfords, 758: sue_ryder, 759: stellisons, 1028: natwest, 867: ingle, 1031: lambda b: specs_voda(b, 1, False, "Green", "Specsavers"), 1030: lambda b: specs_voda(b, 4, True, "RedSign", "vodafone"),
       631: halifax, 632: kfc, 1029: nero, 546: beeches, 760: greggs_e}

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else list(FUN); info, bad = {}, []; lon0, lat0 = .3005, 51.6204
    for pid in ids:
        try:
            b = B(pid); FUN[pid](b); b.prune(); print(pid, end=" "); ob = b.finish("hs2_%d" % pid, "HS2_", b.anchor, cleanup=()); me = ob.data; me.calc_loop_triangles(); v = [q.co for q in me.vertices]; ox, oy = zip(*B(pid).o)
            info[pid] = {"triangles": len(me.loop_triangles), "height": round(max(q.z for q in v), 1), "min_z": round(min(q.z for q in v), 3),
                         "outside": round(max(min(ox) - min(q.x for q in v), max(q.x for q in v) - max(ox), min(oy) - min(q.y for q in v), max(q.y for q in v) - max(oy)), 2)}
            bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, ob.name + ".glb"), export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_cameras=False, export_lights=False, export_animations=False)
            lo, la = PLOTS[pid]["c"]; ob.location = ((lo - lon0) * 69200, (la - lat0) * 111250, 0)
        except Exception:
            import traceback; traceback.print_exc(); bad.append(pid)
    if len(ids) == len(FUN):
        json.dump(info, open(os.path.join(HERE, "build_info.json"), "w"), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "highstreet2.blend"), compress=True)
    print("INFO", {k: tuple(x.values()) for k, x in info.items()}); print("BAD", bad)
