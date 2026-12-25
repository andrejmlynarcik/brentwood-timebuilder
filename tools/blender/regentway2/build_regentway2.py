"""Regent Way / Ongar Road plots, Brentwood. Run: blender --background --python build_regentway2.py [-- id id ...]"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from rw2_core import *

TWO = ((.8, 2.45), (3.75, 5.15))
FUN = {}


def H(pid, i, **k):
    FUN[pid] = lambda b: house(b, i, **k)


# ---------------------------------------------------------------- Ongar Road, north-east side by the church (numbers 287-309)
def edw(pid, i, right, mat="Red", bm=None, gab=False):
    """Edwardian semi half: canted two-storey bay on the outer side, arched door by the party wall."""
    s = .66 if right else .34
    H(pid, i, mat=mat, L="join" if right else "gable", R="gable" if right else "join", eaves=5.6, rise=2.7, up_w=(1 - s - (.06 if right else -.06),), ww=.75, uz=(3.8, 5.1),
      head="Frame", bays=((s, 2.4, "gable" if gab else "hip", dict(fl=TWO, z=5.55, mat=bm or mat, rise=1.3)),), dr=.18 if right else .82, po="arch", dm="Dark", stacks=((1.0 if right else 0, .5),), main=8.5)


for p, i, r, m in ((26653, 1, 0, "Red"), (26654, 1, 1, "Red"), (26659, 1, 0, "Red"), (26662, 2, 1, "Red"), (26665, 1, 0, "Plaster"), (26666, 2, 1, "Plaster"), (26672, 2, 0, "Red"), (26673, 2, 1, "Red")):
    edw(p, i, r, m)


def b26677(b):  # 283-285, wide house by the mini-roundabout
    f = E(b, 4); W = f.len
    f.mass("Red", None, 12.4, None, None, 2.75); f.mass("Plaster", None, 12.4, None, 9, 5.4, 2.75)
    roof(f, 0, 12.4, 0, 9, 5.4, 8.4, "RedTile", "Plaster", hl=1)
    f.mass("Plaster", 12.4, None, None, None, 2.6)
    roof(f, 12.4, W, 0, 8.6, 2.6, 4.6, "Slate", "Plaster", ol=0)
    g = cross(f, 8.2, 12.3, 0, 4.5, 5.4, 7.7, "RedTile", "Plaster", d=.02)
    for s in (2, 5.6): f.win(s, 1.5, 3.7, 5, **CASE); f.win(s, 1.9, .9, 2.3, v=2)
    f.win(10.2, 1.8, 3.7, 5.1, v=2); f.win(10.2, 2, .9, 2.3, v=2); door(f, 7.6, "Black"); porch(f, 7.6, "gable", "RedTile")
    f.rect("Black", 13.4, 16.6, .05, 2.2, 0, .06)
    f.stack(6, 4.5, 7, 9.6, "Red"); k = f.back(0, 12.4, 9)
    for s in (2.5, 6, 9.6): k.win(s, 1.2, 3.7, 5, **CASE)
    f.side(12.4, 0, 9).win(4.5, .8, 3.7, 4.9, **CASE)


FUN[26677] = b26677


def b26627(b):  # St George's Church
    A, C = b.front(5, 6), b.front(0, 1)     # west link wall, long north wall
    f = E(b, 6)                               # south side of the tall hall
    x = E(b, 0)
    b.mass("Red", b.o, 0, 3.6, "LightGrey")
    # lower hall to the west
    w = E(b, 1)
    w.mass("Red", None, None, None, 10.8, 4.4, 3.6, "LightGrey")
    w.rect("Stone", 0, w.len, 4.2, 4.45, 0, .08); w.row(1, w.len - 1, 6, 1.6, 1.2, 2.8, v=1)
    s = E(b, 3); s.rect("Frame", 1, 4.8, .1, 2.6, 0, .06); s.rect("Glass", 1.2, 4.6, .2, 2.4, 0, .08)
    for a in (2.0, 2.9, 3.8): s.rect("Frame", a - .06, a + .06, .2, 2.4, 0, .1)
    s.rect("Dark", 6, 9.5, .1, 2.4, 0, .06); s.rect("Stone", 0, s.len, 4.2, 4.45, 0, .08)
    # tall nave
    L = f.len
    p = [f.q(0, 0), f.q(L, 0), (f.q(L, 0)[0] - f.n.x * 13.0, f.q(L, 0)[1] - f.n.y * 13.0), (f.q(0, 0)[0] - f.n.x * 13.0, f.q(0, 0)[1] - f.n.y * 13.0)]
    b.mass("Red", p, 3.6, 9.6, "LightGrey")
    for g in (Front(b, p[0], p[1]), Front(b, p[2], p[3])):
        for i in range(6):
            a = g.len * i / 6
            g.rect("Black", a + .1, a + .24, 3.6, 9.4, 0, .12)
            for c in (.32, .55): g.rect("Frame", a + g.len / 6 * c, a + g.len / 6 * c + .5, 4.6, 8.9, 0, .05); g.rect("Glass", a + g.len / 6 * c + .07, a + g.len / 6 * c + .43, 4.7, 8.8, 0, .07)
        g.cope(0, g.len, 9.6, "Stone", .28, .1)
    for i in range(1, 6): b.mass("Grey", [f.q(L * i / 6 - .1, .2), f.q(L * i / 6 + .1, .2), f.q(L * i / 6 + .1, 12.8), f.q(L * i / 6 - .1, 12.8)], 9.6, 9.75, "Grey")
    for g in (Front(b, p[1], p[2]), Front(b, p[3], p[0])): g.cope(0, g.len, 9.6, "Stone", .28, .1)
    g = Front(b, p[1], p[2]); g.rect("Stone", 6.35, 6.65, 5, 9, 0, .18); g.rect("Stone", 5.5, 7.5, 7.6, 7.9, 0, .18)
    s = E(b, 10); s.rect("Brown", 0, s.len, 0, 3.4, 0, .04); s.row(1, s.len - 1, 4, 1.2, 1.4, 2.6, v=1)
    door(E(b, 17), 1.8, "Dark", 1.6)


FUN[26627] = b26627

# ---------------------------------------------------------------- south side, numbers 298-272
H(26699, 2, mat="Stock", L="hip", R="join", rmat="BrownRoof", rise=2.8, up_w=(.3, .72), ww=1.3, style=CASE, bays=((.66, 2.6, "none", dict(fl=((.7, 2.3),), z=2.6)),), canopy="Tile", dr=.2, po=None, dm="Maroon", stacks=((1, .5),))
H(26696, 2, mat="Stock", L="join", R="hip", rmat="BrownRoof", rise=2.8, up_w=(.28, .7), ww=1.3, style=CASE, bays=((.34, 2.6, "none", dict(fl=((.7, 2.3),), z=2.6)),), canopy="Tile", dr=.8, po=None, dm="Maroon")


def semi30(pid, mat, left):
    def fn(b):
        f = house(b, 0 if pid == 1602 else 2, mat=mat, L="hip" if left else "join", R="join" if left else "hip", rmat="BrownRoof", rise=2.9, up_w=(.17, .46, .8) if left else (.2, .54, .83), ww=1.4, style=CASE,
                  gw=(.68,) if left else (.32,), gww=2, canopy="Tile", dr=.45 if left else .55, po=None, dm="Dark", stacks=((1 if left else 0, .5),))
        s = f.len * (.17 if left else .83); f.rect("Frame", s - 1.35, s + 1.35, 0, 2.4, 0, .05); f.rect("Black", s - 1.2, s + 1.2, .05, 2.25, 0, .09)
    FUN[pid] = fn


semi30(1602, "Stock", True); semi30(26708, "LightGrey", False)

for n, p in enumerate((1611, 1612, 1613, 1614)):       # flat-fronted red terrace
    m = n % 2
    H(p, 2, mat="Red", L="gable" if n == 0 else "join", R="gable" if n == 3 else "join", eaves=5.3, rise=2.4, up_w=(.27, .73), ww=.85, uz=(3.7, 5.0), head="Frame",
      bays=((.68 if m else .32, 2.1, "none", dict(fl=((.8, 2.3),), z=2.6, frame="Frame")),), canopy="Slate", dr=.2 if m else .8, po=None, dm="Dark", stacks=((1.0 if m else 0, .5),) if n != 0 else ((0, .5),), main=8.6)
for p, l, r, m, t, s in ((1604, "gable", "join", "Red", "hip", .36), (1606, "join", "join", "Red", "hip", .64), (1605, "join", "gable", "Pebble", "gable", .64)):
    H(p, 0, mat=m, L=l, R=r, eaves=6.0, rise=2.9, up_w=(1.12 - s if s > .5 else .82 - .0,) if s < .5 else (.17,), ww=.7, uz=(4.1, 5.5), head="Frame",
      bays=((s, 2.7, t, dict(fl=((.8, 2.55), (4.05, 5.6)), z=6.0, rise=1.5, mat=m)),), dr=.83 if s < .5 else .17, po="arch", dm="Black", stacks=((1 if s < .5 else 0, .5),) if p != 1605 else ((1, .5),))


def b26705(b):  # yellow-brick flats with dormers
    f = E(b, 0); W = f.len; b.mass("Tan", b.o, 0, 5.5)
    s6, k6 = sk(f, b.o[6]); s3 = sk(f, b.o[3])[0]; k5 = sk(f, b.o[5])[1]
    roof(f, 0, W, 0, 8.3, 5.5, 9.0, "Slate", "Tan", hl=1, hr=1)
    cross(f.back(0, W, k5), W - s3, W - s6, 0, k5 - 4.2, 5.5, 8.6, "Slate", "Tan")
    f.rect("Stone", 0, W, 2.75, 2.9, 0, .05)
    for i in range(6):
        s = W * (i + .5) / 6
        if i == 4: f.rect("Tan", s - 1.4, s + 1.4, 0, 5.5, 0, .35)
        g = f if i != 4 else Front(b, f.p(0, 0, .35)[:2], f.p(W, 0, .35)[:2])
        g.win(s, 1.25, .8, 2.15, v=1, h=1); g.win(s, 1.25, 3.5, 4.85, v=1, h=1)
        f.block("Frame", s - .75, s + .75, .7, 3.2, 6.0, 7.3, None); g = f.m; d = Front(b, f.q(s - .75, .7), f.q(s + .75, .7))
        d.win(.75, 1.1, 6.2, 7.2, v=1, h=1, sill=None); f.gable(s - .75, s + .75, .6, 3.9, 7.3, 7.95, "Slate", "Frame", .12)
    k = f.back(0, W, 8.1); k.row(.5, W - s3 - .5, 1, 1.2, 3.5, 4.8, **CASE); k.row(W - s6 + .3, W - .3, 3, 1.2, 3.5, 4.8, **CASE); k.row(W - s6 + .3, W - .3, 3, 1.2, .9, 2.2, **CASE)
    for e in (4, 6): g = E(b, e); g.row(.6, g.len - .6, 2, 1.1, .9, 2.2, **CASE); g.row(.6, g.len - .6, 2, 1.1, 3.5, 4.8, **CASE)
    g = E(b, 6); door(g, g.len / 2, "Navy"); porch(g, g.len / 2, "gable")


FUN[26705] = b26705


def b26728(b):  # the Robin (Robin Hood) pub
    f = E(b, 3); W = f.len; R = E(b, 4)
    f.mass("Plaster", None, None, None, 13.2, 4.7); f.mass("Plaster", None, None, 13.2, None, 3.3, 0, "Roof")
    g = cross(f, 0, W, 0, 13.2, 4.7, 9.1, "RedTile", "Plaster", .35, "Black")
    for z in (9.12,):
        for i in range(12): f.block("Ridge", W / 2 - .06, W / 2 + .06, .3 + i * 1.07, .9 + i * 1.07, 9.05, 9.4, "Ridge")
    f.rect("Black", 0, W, 0, .55, 0, .06); R.rect("Black", 0, R.len, 0, .55, 0, .06)
    f.win(W / 2, 1.7, 4.7, 6.2, v=2, h=1); f.win(W / 2, 3.4, 1.0, 2.6, v=4, h=1); f.rect("Black", W / 2 - 2, W / 2 + 2, 2.75, 3.0, 0, .35)
    f.rect("Stone", W / 2 - 2.6, W / 2 + 2.6, 3.3, 4.2, 0, .1); text(f, W / 2, 3.5, .6, "the robin", "Maroon", .13, 4.4)
    f.rect("Dark", W / 2 - .08, W / 2 + .08, 9.0, 10.1, -.1, .1)
    for s, w in ((3, 1.6), (6.2, 2.6), (10.2, 2.6)): R.win(s, w, 1.0, 2.5, v=2 if w > 2 else 1, h=1)
    R.rect("Black", 11.9, 13.1, 0, 2.3, 0, .1); R.win(15.5, 1.8, 1, 2.3, v=1)
    for s in (1.6, 4.6, 8.3, 11.6): R.rect("Black", s - .12, s + .12, 2.9, 3.3, 0, .3)
    for k in (5.5, 11.5): f.stack(W / 2 + (1.6 if k > 6 else -1.6), k, 7, 10.3, "Red")
    L = f.side(0, 0, 13.2, False); L.row(4.5, 12.5, 3, 1.3, 1, 2.4, v=1)


FUN[26728] = b26728

# ---------------------------------------------------------------- shops
def b29165(b):  # sandwich bakery and Wong's
    f = E(b, 2); W = f.len
    f.mass("Red", None, None, None, 8.6, 5.9); f.mass("Red", None, None, 8.6, 13.5, 3.2); f.mass("Red", None, None, 13.5, None, 5.2)
    roof(f, 0, W, 0, 8.6, 5.9, 8.3, "BrownRoof"); D = depth(f, b); roof(f, .2, W - .2, 13.6, D - .2, 5.2, 7.6, "RedTile", hl=1, hr=1)
    f.row(.4, W - .4, 4, 1.25, 3.95, 5.45, v=0, h=1, head="Stone")
    f.shop(.15, W / 2 - .1, "Purple", "Frame", awn="Green", n=3); f.shop(W / 2 + .1, W - .15, "DeepGreen", "DarkFrame", awn="DeepGreen", n=3)
    text(f, W / 4, 3.08, .38, "SANDWICH BAKERY", "White", .21, 4.4); text(f, W * .75, 3.05, .42, "WONG'S", "Yellow", .21, 4)
    f.stack(W / 2, 4.3, 7.4, 9.6, "Red"); k = f.back(0, W, D); k.row(.5, W - .5, 3, 1.1, 3.4, 4.6, **CASE); k.row(.5, W - .5, 3, 1.1, .9, 2.2, **CASE)


FUN[29165] = b29165


def b29174(b):  # Morrisons Daily / Post Office with the parade up to Ongar Kebab
    f = E(b, 1); W = f.len; D = 8.8
    b.mass("Red", b.o, 0, 3.2)
    a, c = 7.0, 15.2
    for s0, s1, m in ((0, a, "Red"), (a, c, "Plaster"), (c, W, "Red")):
        f.mass(m, s0 or None, s1 if s1 < W else None, None, D, 5.8, 3.2)
    roof(f, 0, W, 0, D, 5.8, 8.2, "BrownRoof")
    # rear wings
    f.block("Red", 1, 6, D, 12.5, 3.2, 5); f.gable(1, 6, D - 2, 12.6, 5, 6.6, "Slate"); f.block("Red", 18, 26, D, 12, 3.2, 5); roof(f, 18, 26, D - 2, 12, 5, 6.6, "BrownRoof")
    bay(f, 3.5, 4.4, "flat", ((4.1, 5.4),), "Frame", 5.65, zb=3.7)
    f.row(a + .3, c - .3, 3, 1.5, 4.0, 5.3, v=1)
    u = (W - c) / 2
    for j in range(2):
        s = c + u * (j + .5)
        cross(f, s - 2.1, s + 2.1, 0, 4.4, 5.8, 8.0, "BrownRoof", "Frame", .2, "Frame", .05)
        f.rect("Frame", s - 1.7, s + 1.7, 3.95, 5.75, 0, .3); g = Front(b, f.p(0, 0, .3)[:2], f.p(W, 0, .3)[:2])
        for q in (-1.02, 0, 1.02): g.rect("Glass", s + q - .42, s + q + .42, 4.15, 5.5, 0, .03); g.rect("Frame", s + q - .42, s + q + .42, 4.85, 4.92, 0, .06)
    f.shop(.15, a - .1, "Navy", "Frame", n=4); text(f, a / 2, 3.08, .4, "ONGAR KEBAB", "White", .21, 5.5)
    f.shop(a + .1, a + 3.4, "Black", n=2, door=.8); f.rect("RedSign", a + 3.45, a + 4.9, .3, 3, 0, .14)
    f.shop(a + 5, c + u - .05, "DeepGreen", "Grey", n=6, door=.3); text(f, a + 8, 3.08, .4, "Post Office", "White", .21, 5); text(f, c + u / 2 + .5, 3.08, .4, "Post Office", "White", .21, 4)
    f.shop(c + u + .05, W - .1, "White", "Grey", n=4, door=.45, z=2.85, top=3.7)
    text(f, c + u * 1.36, 3.04, .5, "Morrisons", "DeepGreen", .21, 4); text(f, c + u * 1.8, 3.04, .5, "Daily", "Yellow", .21, 2)
    for s in (a, c + u): f.stack(s, D / 2, 7.4, 9.7, "Red")
    k = f.back(0, W, D); k.row(1, 11, 3, 1.1, 3.9, 5.1, **CASE)
    e = E(b, 2); e.rect("Dark", 4, 5.2, 0, 2.2, 0, .06)


FUN[29174] = b29174


def b29190(b):  # Ongar Road Pharmacy (Medicspot), DIY store, hire shop
    f = E(b, 1); W = f.len; D = 9.4; b.mass("Red", b.o, 0, 3.1)
    f.mass("Red", None, W / 2, None, D, 5.6, 3.1); f.mass("Plaster", W / 2, None, None, D, 5.6, 3.1)
    roof(f, 0, W, 0, D, 5.6, 8.6, "RedTile", hl=1, hr=1); f.stack(W / 2, D / 2, 7.6, 9.8, "Red")
    u = W / 4
    for j, (s, t, m, fr) in enumerate((("Grey", "PHARMACY", "White", "LightGrey"), ("RedSign", "DIY STORE", "White", "RedSign"), ("BlueSign", "ESSEX HIRE", "White", "BlueSign"), ("Yellow", "& SALES", "Navy", "DarkFrame"))):
        f.shop(u * j + .1, u * (j + 1) - .1, s, fr, n=3); text(f, u * (j + .5), 3.08, .4, t, m, .21, u - .6)
        f.win(u * (j + .5), 2.3, 3.95, 5.1, v=2)
    k = f.back(0, W, D); k.row(1, W - 1, 4, 1.1, 3.8, 5, **CASE)
    e = E(b, 3); 


FUN[29190] = b29190


def b29181(b):  # outbuilding behind the parade
    f = E(b, 2); D = depth(f, b); b.mass("Brown", b.o, 0, 3.0); roof(f, 0, f.len, 0, D, 3.0, 4.6, "Slate", "Brown")
    f.row(.8, 6, 3, 1.1, 1, 2.1, **CASE); door(f, 7.8, "Green"); f.rect("Dark", 8.6, f.len - .2, .05, 2.3, 0, .05)


def b29193(b):  # flat-roofed store behind the pharmacy
    b.mass("LightGrey", b.o, 0, 2.8, "Roof"); f = E(b, 2); f.rect("Dark", 1.2, 4.2, .05, 2.3, 0, .06)
    for i in range(4): g = E(b, i); g.cope(0, g.len, 2.8, "Grey", .2, .06)
    g = E(b, 1); door(g, 2, "Grey"); g.win(5.5, 1.4, 1, 2, **CASE)


FUN[29181], FUN[29193] = b29181, b29193

# ---------------------------------------------------------------- north side, east of the shops (old "bungalows" 1620-1623, 1599-1601 included)
H(1620, 2, mat="Pebble", gable=2.7, rmat="BrownRoof", L="gable", R="gable", up_w=(.2, .62), ww=1.5, uz=(3.7, 5.0), style=CASE, gw=(.68,), gww=2.0, dr=.2, po="gable", pm="BrownRoof", dm="Brown", stacks=((.9, .55),), main=8.6, sidewin=False)
H(1621, 2, mat="Plaster", gable=2.6, rmat="Slate", L="gable", R="gable", up_w=(.24, .68), ww=1.35, uz=(3.7, 5.0), style=dict(v=1, h=1), gw=(.72,), gww=1.8, dr=.27, po="gable", dm="White", stacks=((.85, .6),), main=8.8)
H(1622, 4, mat="Tan", gable=2.6, rmat="BrownRoof", L="gable", R="gable", up_w=(.27, .73), ww=1.2, uz=(3.7, 5.0), style=CASE, gw=(.72,), gww=1.7, dr=.26, po="slab", dm="Brown", stacks=((.88, .6),), main=9)
H(1623, 2, mat="Red", up="White", rmat="RedTile", L="hip", R="hip", rise=2.6, up_w=(.25, .62, .82), ww=1.05, style=CASE, gw=(.2, .8), gww=1.9, canopy="Tile", dr=.5, po="gable", pm="RedTile", dm="Dark", stacks=((.5, .6),), main=10.5)


def b1601(b):  # 1960s pair of flats / maisonettes with white panels
    f = house(b, 2, mat="Red", rmat="BrownRoof", L="gable", R="gable", rise=2.6, up_w=(), main=10.4)
    for t in (.25, .75):
        s = f.len * t
        for z in (.35, 3.0): f.rect("White", s - 1.3, s + 1.3, z, z + 2.3, 0, .05); f.win(s, 2.1, z + .95, z + 2.15, v=2, sill=None)
    f.stack(f.len * .5, 5.2, 7.2, 9.2, "Red"); g = f.side(f.len, 0, 10.4); door(g, 5, "White"); porch(g, 5, "slab")


FUN[1601] = b1601
H(1599, 2, mat="Stock", L="gable", R="join", rmat="BrownRoof", rise=2.6, up_w=(.3, .78), ww=1.2, style=CASE, gw=(.38,), gww=2.1, canopy="Tile", dr=.84, po=None)
H(1600, 2, mat="Stock", L="join", R="gable", rmat="BrownRoof", rise=2.6, up_w=(.22, .7), ww=1.2, style=CASE, gw=(.62,), gww=2.1, canopy="Tile", dr=.16, po=None, stacks=((1, .5),))
for p, l in ((1624, 1), (1627, 0)):
    H(p, 2, mat="Red", L="gable" if l else "join", R="join" if l else "gable", eaves=5.6, rise=2.4, up_w=(.3, .8) if l else (.2, .7), ww=.8, head="Frame",
      bays=((.36 if l else .64, 2.1, "hip", dict(fl=((.8, 2.4),), z=2.6, rise=.7)),), dr=.84 if l else .16, po="arch", dm="Navy", stacks=((0 if l else 1, .5),))
for p, l in ((1625, 1), (1628, 0)):  # gabled Edwardian pair, tile-hung white and red
    H(p, 2, mat="Red", up="Red", L="gable" if l else "join", R="join" if l else "gable", eaves=5.7, rise=2.9, rmat="Slate", up_w=(.84,) if l else (.16,), ww=.9, head="Frame",
      bays=((.36 if l else .64, 2.8, "gable", dict(fl=TWO, z=5.7, mat="Red", gab="White")),), canopy="Slate", dr=.84 if l else .16, po=None, dm="Black", stacks=((0 if l else 1, .5),))
for p, l in ((1626, 1), (1629, 0)):
    H(p, 2, mat="Red", L="hip" if l else "join", R="join" if l else "hip", eaves=5.4, rise=2.6, rmat="Slate", up_w=(.33, .82) if l else (.18, .67), ww=1.0, gw=(.35,) if l else (.65,), gww=1.9, canopy="Tile",
      dr=.84 if l else .16, po=None, dm="Dark", stacks=((1, .5),) if l else ())
for p, l in ((1596, 1), (1597, 0)):
    H(p, 2, mat="Red", L="hip" if l else "join", R="join" if l else "hip", eaves=5.4, rise=2.6, rmat="Slate", up_w=(.3, .8) if l else (.2, .7), ww=1.25, style=dict(v=1, h=1), gw=(.34,) if l else (.66,), gww=2.0, canopy="Tile",
      dr=.82 if l else .18, po=None, dm="DeepGreen" if l else "Black", stacks=((1, .5),) if l else ())
for p, l in ((1595, 1), (1598, 0)):
    H(p, 2, mat="White" if l else "Ivory", L="hip" if l else "join", R="join" if l else "hip", eaves=5.3, rise=2.7, rmat="RedTile", up_w=(.25, .7), ww=1.3, style=CASE, gw=(.68,) if l else (.32,), gww=2.0, canopy="RedTile" if l else "Slate",
      dr=.2 if l else .8, po=None, dm="Black", stacks=((1 if l else 0, .5),))


def b1594(b):  # detached, pink with a gabled bay
    f = house(b, 2, mat="Red", up="PinkWall", L="hip", R="hip", rise=2.6, rmat="Slate", up_w=(.8,), ww=1.2, style=CASE, dr=.8, po="slab", dm="White", stacks=((.5, .5),), main=8.5,
              bays=((.33, 3.0, "gable", dict(fl=TWO, z=5.45, mat="PinkWall", gab="PinkWall")),))


FUN[1594] = b1594


def b1630(b):  # white rendered pair
    f = E(b, 2); W = f.len; D = depth(f, b)
    b.mass("White", b.o, 0, 5.3); roof(f, 0, W, 0, D, 5.3, 8.4, "RedTile", "White", hl=1, hr=1); lean(f, .05, W - .05, 2.65, 3.25, .75, "RedTile")
    for t, w in ((.12, 1.1), (.34, 1.7), (.66, 1.7), (.88, 1.1)): f.win(W * t, w, 3.65, 5, v=2 if w > 1.5 else 1)
    for t in (.33, .67): f.win(W * t, 2, .8, 2.3, v=3)
    door(f, W * .12, "DeepGreen"); door(f, W * .88, "Black"); f.stack(W / 2, D / 2, 7.4, 9.4, "Red")
    k = f.back(0, W, D); k.row(.4, W - .4, 4, 1.2, 3.7, 5, **CASE); k.row(.4, W - .4, 2, 2.4, .2, 2.2, sill=None)


FUN[1630] = b1630


def b1593(b):  # new red-brick block with rooflights
    f = E(b, 2); W = f.len; D = depth(f, b)
    b.mass("Red", b.o, 0, 5.5); roof(f, 0, W, 0, D, 5.5, 8.3, "Slate", "Red"); f.row(.2, W - .2, 4, 1.05, 3.6, 4.95, v=1); f.row(.2, W - .2, 4, 1.05, .8, 2.2, v=1)
    f.rect("Stone", 0, W, 2.8, 2.95, 0, .05); km = D / 2
    for i in range(4): solar(f, W * (i + .5) / 4 - .4, W * (i + .5) / 4 + .4, 0, D, 5.5, 8.3, -.3, km, .4, .7)
    k = f.back(0, W, D); k.row(.4, W - .4, 3, 1.1, 3.6, 4.9, **CASE); door(k, W / 2, "Dark"); k.win(1.6, 1.4, .9, 2.2, **CASE)


FUN[1593] = b1593


def pair(pid, i, mat, up=None, D=8.6, hl=1, hr=1, rmat="BrownRoof", eaves=5.7, rise=2.9, kind="bay", rear=True):
    """Pair of villas on one plot."""
    def fn(b):
        f = E(b, i); W = f.len; T = depth(f, b); m = min(D, T)
        f.mass(mat, None, None, None, m, 2.8 if up else eaves)
        if up: f.mass(up, None, None, None, m, eaves, 2.8)
        roof(f, 0, W, 0, m, eaves, eaves + rise, rmat, up or mat, hl, hr)
        if kind == "bay":
            for t in (.2, .8): bay(f, W * t, 2.6, "hip", TWO if W > 8 else ((.8, 2.4),), mat, eaves - .05, rmat=rmat, rise=1.4)
            for t in (.42, .58): f.win(W * t, .8, 3.8, 5.2, v=0, h=1, head="Frame"); door(f, W * t, "Dark", .9)
            lean(f, W * .36, W * .64, 2.6, 3.2, .8, rmat)
        elif kind == "flat":
            for t in (.2, .8): bay(f, W * t, 2.5, "none", ((.8, 2.4),), mat, 2.65, rmat=rmat)
            for t in (.13, .32, .68, .87): f.win(W * t, .95, 3.7, 5.15, v=0, h=1, head="Frame")
            lean(f, .1, W - .1, 2.65, 3.2, .8, rmat)
            for t in (.42, .58): door(f, W * t, "Navy", .9)
        elif kind == "canopy":
            for t in (.14, .38, .62, .86): f.win(W * t, 1.35, 3.8, 5.1, v=2, h=1)
            lean(f, .1, W - .1, 2.65, 3.3, .85, rmat)
            for t in (.16, .84): bay(f, W * t, 2.4, "none", ((.8, 2.35),), mat, 2.6, d=.5, rmat=rmat)
            for t in (.4, .6): door(f, W * t, "Dark", .95); f.win(W * (t - .1 if t < .5 else t + .1), .6, 1, 2.2, v=0)
        for s in (.42, W - .42): f.stack(s, m * .5, eaves + .4, eaves + rise + 1.0, "Red" if mat == "Red" or up else "Stock", .75, 1.5)
        k = f.back(0, W, m)
        for t in (.12, .88): k.win(W * t, .9, 3.8, 5.1, v=0, h=1)
        if T - m > 1.5:
            f.mass(mat, None, None, m, None, 2.9)
            s0, s1 = W * .25, W * .75; k1 = min(T, m + 5) - .3
            pc = f.cut(s0, s1, m, k1)
            for c in pc: b.mass(mat, c, 2.9, 4.8, "Roof")
            f.gable(s0, s1, m - 2, k1, 4.8, 6.4, rmat, mat, .1)
    FUN[pid] = fn


pair(29048, 2, "Stock"); pair(29053, 0, "Stock", rmat="Slate", kind="flat"); pair(29056, 1, "Red", "Ivory", kind="canopy", rise=2.7); pair(29061, 2, "Red", "Ivory", kind="canopy", rise=2.7)


def b29054(b):
    f = house(b, 2, mat="Red", up="White", L="gable", R="hip", eaves=5.7, rise=2.8, rmat="Slate", up_w=(.82,), ww=1.1, dr=.82, po=None, canopy="Slate", dm="Dark", stacks=((.55, .5),), main=8.6)
    s = f.len * .36
    f.rect("Red", s - 1.9, s + 1.9, 0, 2.8, 0, .6); f.rect("White", s - 1.9, s + 1.9, 2.8, 5.7, 0, .6)
    g = cross(f, s - 1.9, s + 1.9, 0, 4.5, 5.7, 8.3, "Slate", "White", .25, "Frame", .62); 
    for z0, z1 in ((.8, 2.4), (3.7, 5.2)): g.rect("Red", .55, 3.25, z0 - .25, z1 + .25, 0, .03); g.win(1.2, .9, z0, z1, v=0, h=1); g.win(2.6, .9, z0, z1, v=0, h=1)


FUN[29054] = b29054
for p, l in ((1632, 1), (1631, 0)):  # brown Victorian pair next to the flats
    H(p, 0, mat="Brown" if 0 else "Stock", L="gable" if l else "join", R="join" if l else "gable", eaves=5.6, rise=2.5, rmat="BrownRoof", up_w=(.25, .72), ww=.8, head="Frame",
      bays=((.36 if not l else .64, 2.2, "none", dict(fl=((.8, 2.4),), z=2.6)),), canopy="BrownRoof", dr=.82 if not l else .18, po=None, dm="Dark", stacks=((1 if l else 0, .5),))
for n, p in enumerate((1649, 1647, 1646, 1645)):
    m = n % 2
    H(p, 0, mat="Stock", L="gable" if n == 0 else "join", R="join", eaves=5.4, rise=2.4, rmat="BrownRoof", up_w=(.25, .72), ww=.8, head="Frame",
      bays=((.34 if not m else .66, 2.1, "hip", dict(fl=((.8, 2.4),), z=2.6, rise=.6)),), dr=.8 if not m else .2, po="gable", dm="Navy", stacks=((0, .5),) if n in (0, 2) else ())


def b1648(b):  # 1960s-70s flats
    f = E(b, 1); W = f.len; D = depth(f, b); b.mass("Tan", b.o, 0, 5.3); roof(f, 0, W, 0, D, 5.3, 7.6, "BrownRoof", "Red")
    for s0, s1 in ((0, 3.3), (W - 1.2, W)): f.rect("Red", s0, s1, 0, 5.3, 0, .025)
    for e in (0, 2): g = E(b, e); g.rect("Red", 0, g.len, 0, 5.3, 0, .05)
    for t in (.11, .36, .62, .86):
        for z in (.95, 3.65): f.win(W * t, 2.0, z, z + 1.3, v=2)
    g = E(b, 2); door(g, g.len / 2, "Dark"); porch(g, g.len / 2); k = f.back(0, W, D); k.row(.4, W - .4, 4, 1.8, .95, 2.2, **CASE); k.row(.4, W - .4, 4, 1.8, 3.65, 4.9, **CASE)


FUN[1648] = b1648

# ---------------------------------------------------------------- south side, 194-204 and 181-187
def b29028(b):  # twin steep front gables
    f = E(b, 4); W = f.len; D = depth(f, b); f.mass("Stock", None, None, None, 9, 5.2); f.mass("Stock", None, None, 9, None, 2.9)
    for s0, s1 in ((0, W / 2), (W / 2, W)):
        cross(f, s0 + .05, s1 - .05, 0, 9, 5.2, 9.0, "Slate", "Stock", .1); c = (s0 + s1) / 2
        bay(f, c, 2.8, "none", ((.8, 2.4),), "Stock", 2.65); f.win(c, 2, 3.7, 5.1, v=2, h=1); f.win(c, .8, 6.2, 7.2, v=0, h=1)
        door(f, s0 + .7 if s0 == 0 else s1 - .7, "Navy", .85)
    lean(f, .05, W - .05, 2.65, 3.2, .8, "Slate"); f.stack(W / 2, 4.5, 7, 10, "Stock"); k = f.back(0, W, 9); k.row(.4, W - .4, 3, 1.1, 3.8, 5, **CASE)


def b29035(b):  # white pair, number 200
    f = E(b, 0); W = f.len; D = depth(f, b); f.mass("White", None, None, None, 8.4, 5.3); f.mass("White", None, None, 8.4, None, 2.9)
    roof(f, 0, W, 0, 8.4, 5.3, 7.9, "Slate", "White"); f.stack(W / 2, 4.2, 7, 9.2, "Stock")
    for t in (.1, .36, .64, .9): f.win(W * t, .9, 3.7, 5.0, v=1)
    for t in (.36, .64): bay(f, W * t, 2.3, "hip", ((.8, 2.35),), "White", 2.55, rmat="Tile")
    for t in (.1, .9): door(f, W * t, "Navy"); porch(f, W * t, "gable", "Tile", 1.6)
    k = f.back(0, W, 8.4); k.row(.4, W - .4, 4, 1.1, 3.8, 5, **CASE)


def b29039(b):  # red-brick, stepped front
    f = E(b, 6); W = f.len; b.mass("Red", b.o, 0, 5.5)
    roof(f, -5.2, W, 3.2, 11.6, 5.5, 8.3, "Slate", hl=1, hr=1); roof(f, .0, W, 0, 6.0, 5.5, 8.0, "Slate", hl=1, hr=1)
    g = E(b, 4)
    for q in (f, g):
        L = q.len; bay(q, L * .3, 2.4, "flat", ((.8, 2.4),), "Red", 2.65)
        for t in (.3, .78): q.win(L * t, 1.0, 3.75, 5.15, v=0, h=1, head="Frame")
        door(q, L * .78, "Navy"); porch(q, L * .78, "arch")
    f.stack(.3, 7, 7, 9.6, "Red"); f.stack(6.5, 7, 6.5, 9.2, "Red"); k = f.back(-5.2, W, 11.5); k.row(.4, 9, 3, 1.1, 3.8, 5, **CASE)


def b29045(b):  # buff pair with slate hipped roof
    f = E(b, 2); W = f.len; D = depth(f, b); f.mass("Tan", None, None, None, 8.6, 5.5); f.mass("Tan", None, None, 8.6, None, 2.9)
    roof(f, 0, W, 0, 8.6, 5.5, 7.8, "Slate", "Tan", hl=1, hr=1); f.stack(W / 2, 4.3, 7, 9.2, "Stock", 1.1)
    for t in (.1, .34, .66, .9): f.win(W * t, .9, 3.75, 5.15, v=0, h=1, head="Frame")
    for t in (.33, .67): bay(f, W * t, 2.3, "hip", ((.8, 2.4),), "Tan", 2.6)
    for t in (.1, .9): door(f, W * t, "Black"); f.rect("Frame", W * t - .75, W * t + .75, 2.3, 2.55, 0, .3)
    k = f.back(0, W, 8.6); k.row(.4, W - .4, 4, 1.1, 3.8, 5, **CASE)


def b29052(b):  # cream-over-brick pair, long tiled porch
    f = E(b, 0); W = f.len; D = depth(f, b); b.mass("Red", b.o, 0, 2.8); b.mass("Ivory", b.o, 2.8, 5.3); roof(f, 0, W, 0, D, 5.3, 7.5, "BrownRoof", "Red")
    lean(f, .6, W - .6, 2.5, 3.1, .9, "BrownRoof")
    for t in (.14, .38, .62, .86): f.win(W * t, 1.7, 3.7, 4.95, v=2)
    for t in (.16, .84): f.win(W * t, 2.2, .8, 2.2, v=2)
    for t in (.4, .6): door(f, W * t, "Dark")
    f.stack(W / 2, D / 2, 6.8, 8.6, "Red"); k = f.back(0, W, D); k.row(.4, W - .4, 4, 1.3, 3.7, 4.9, **CASE); k.row(.4, W - .4, 2, 2.4, .2, 2.2, sill=None)


def b29060(b):  # flats at Geary Court
    f = E(b, 2); W = f.len; D = depth(f, b); b.mass("Red", b.o, 0, 5.6); b.mass("Dark", b.o, 5.6, 8.1); roof(f, 0, W, 0, D, 8.1, 10.0, "BrownRoof", "Dark")
    for g in (f, f.back(0, W, D)):
        for z in (.9, 3.6, 6.2): g.row(.5, W - .5, 6, 1.8, z, z + 1.35, v=1, sill=None)
        g.rect("White", 0, W, 5.5, 5.65, 0, .06)
    door(f, W / 2, "Navy", 1.4); porch(f, W / 2, "slab", w=2.6)
    for i in range(4): f.rect("Frame", W * i / 3 - .06 if i else 0, W * i / 3 + .06, 5.65, 8.1, 0, .05)


FUN.update({29028: b29028, 29035: b29035, 29039: b29039, 29045: b29045, 29052: b29052, 29060: b29060})

# ---------------------------------------------------------------- Regent Way
def b28955(b):  # terrace facing the green, solar on the west slope
    f = E(b, 1); W = f.len; D = depth(f, b); b.mass("Orange", b.o, 0, 5.2); roof(f, 0, W, 0, D, 5.2, 8.2, "Slate", "Orange")
    mews(f, 0, W, 5, gable_at=(0, 2, 4), po="gable"); u = W / 5
    for i in (1, 3, 5): f.stack(min(u * i, W - .5), D / 2, 7.2, 9.4, "Red")
    k = f.back(0, W, D); k.row(.3, W - .3, 10, 1.0, 3.6, 4.8, **CASE); k.row(.3, W - .3, 5, 2.2, .2, 2.2, sill=None)
    solar(f, W * .3, W * .72, 0, D, 5.2, 8.2, D + .3, D / 2)
    for e in (0, 2): g = E(b, e); g.win(g.len / 2, .9, 3.6, 4.8, **CASE)


def b28975(b):  # 16-26 Regent Way: long terrace with projecting gables and rear wings
    f = E(b, 2); b.mass("Orange", b.o, 0, 5.3); W0 = 44.4; s5, k5 = sk(f, b.o[5]); D = 8.7
    roof(f, 0, W0, 0, D, 5.3, 8.4, "Slate", "Orange"); roof(f, W0, s5, k5, k5 + 8.4, 5.3, 8.4, "Slate", "Orange")
    for a, c in ((19, 17), (15, 13), (9, 7)):
        s0, k1 = sk(f, b.o[a]); s1, _ = sk(f, b.o[c]); t = f.back(s0, s1, k1); cross(t, 0, t.len, 0, k1 - (9 if a == 9 else 5), 5.3, 8.0, "Slate", "Orange", .15)
        t.row(.4, t.len - .4, 2, 1.1, 3.6, 4.8, **CASE); t.row(.4, t.len - .4, 2, 1.8, .2, 2.2, sill=None); f.stack((s0 + s1) / 2, k1 - 1, 7, 9.4, "Red")
    sg, kg = sk(f, b.o[1]); r = E(b, 4)
    for g, L, n in ((f, b.front(2, 3).len, 7), (r, r.len, 3)):
        u = L / n
        for j in range(n):
            c = u * (j + .5)
            g.rect("Orange", c - 1.5, c + 1.5, 0, 5.4, 0, .45); h = cross(g, c - 1.5, c + 1.5, 0, 3.2, 5.4, 7.0, "Slate", "Orange", .22, "Frame", .46)
            h.win(1.5, 1.0, 3.6, 4.95, v=0, h=1); porch(h, 1.5, "arch", arch="Orange"); door(h, 1.5, "LightGrey" if j % 2 else "Navy", .95, 2.0)
            for q in (-1, 1):
                x = c + q * (u / 2 - .95); g.win(x, 1.0, 3.6, 4.95, v=1, h=1)
                if (j + (q > 0)) % 3 == 0: g.rect("Frame", x - .85, x + .85, .7, 2.6, 0, .4); g.rect("Glass", x - .7, x + .7, .95, 2.4, 0, .43); g.rect("Frame", x - .05, x + .05, .95, 2.4, 0, .46)
                else: g.win(x, 1.1, .85, 2.3, v=1, h=1)
        for j in range(0, n + 1, 1 if n == 3 else 2): g.stack(min(max(u * j, .5), L - .5), 4.2, 7.4, 9.8, "Red")


def b28989(b):  # former hospital pavilions round a yard
    f = E(b, 11); b.mass("Orange", b.o, 0, 3.4)
    f.mass("Orange", 8.2, None, None, 8, 4.9, 3.4); roof(f, 8.2, f.len, 0, 8, 4.9, 7.6, "Slate", "Orange", hl=1, hr=1)
    roof(f, 0, 8.2, .0, 7.4, 3.4, 6.2, "Slate", "Orange", hl=1, hr=1)
    f.mass("Orange", None, 9.2, 8, 28.6, 5.4, 3.4); g = f.side(9.2, 8, 28.6); roof(g, 0, 20.6, 0, 9.0, 5.4, 8.2, "Slate", "Orange")
    f.mass("Orange", 9.2, 19, 8, 26, 4.6, 3.4); roof(g, 0, 18, -9.8, -.3, 4.6, 7.4, "Slate", "Orange", ov=.1)
    f.mass("Orange", 1, 22.4, 26.2, None, 5.4, 3.4); e = E(b, 2); roof(e, 0, e.len, 0, 8, 5.4, 8.2, "Slate", "Orange", hl=1, hr=1)
    for s in (10.2, 12.6, 15, 17.4, 19.8): f.win(s, 1.35, .95, 4.3, v=1, h=3)
    f.rect("Frame", 8.2, f.len, 4.65, 4.9, 0, .12); f.rect("Frame", 0, 8, 3.2, 3.4, 0, .12)
    for s in (2.2, 5.6): f.win(s, 1.7, 1.0, 2.6, v=2, h=1)
    f.rect("Dark", 7.2, 8.6, 0, 2.6, 0, .05); door(f, 7.9, "Navy"); f.rect("Slate", 0, f.len, 0, .5, 0, .06)
    n = E(b, 8); N = n.len
    n.row(.6, N - .6, 7, 1.15, 3.7, 5.0, v=1, h=1); n.row(.6, N - .6, 7, 1.15, .8, 2.4, v=1, h=1); door(n, N * .5, "Navy"); porch(n, N * .5, "gable")
    e.row(.6, e.len - .6, 7, 1.15, 3.6, 4.9, v=1, h=1)
    for i in range(3): door(e, e.len * (i + .5) / 3, "Black"); porch(e, e.len * (i + .5) / 3); e.win(e.len * (i + .5) / 3 + 2.2, 1.3, .8, 2.3, v=1, h=1)
    for e_ in (1, 14): q = E(b, e_); q.row(.6, q.len - .6, max(2, int(q.len / 3)), 1.15, .9, 2.6, v=1, h=1)
    for s, k in ((8.2, 7), (9, 12), (9, 22), (14, 30.5), (3, 10)): f.stack(s, k, 5, 9.6, "Red", .8, 1.2)


def b28994(b):  # 28 and neighbours: link over a drive, gabled house at the right
    f = E(b, 0); W = f.len; D = depth(f, b); m = 9.2; f.mass("Orange", None, None, None, m, 5.2)
    for c in f.cut(None, None, m, None): b.mass("Orange", c, 0, 2.8)
    roof(f, 0, 6, 0, m, 5.2, 7.6, "Slate", "Orange", hl=1, orr=0); f.block("Orange", 6, 12.6, .02, m, 5.2, 5.8); roof(f, 6, 12.6, 0, m, 5.8, 8.8, "Slate", "Orange")
    roof(f, 12.6, 16.6, .2, m, 5.2, 7.8, "Slate", "Orange", ol=0, orr=0); roof(f, 16.6, W, 0, m, 5.2, 8.4, "Slate", "Orange")
    f.rect("Dark", 13, 16.2, 0, 2.6, 0, .05); f.back(0, W, m).rect("Dark", W - 16.2, W - 13, 0, 2.7, 0, .05); f.win(14.6, 1.5, 3.6, 4.8, v=2)
    for s in (2, 4.6): f.win(s, 1, 3.6, 4.8, **CASE)
    f.win(3.6, 1.7, .9, 2.2, v=2); door(f, 1.4, "Black"); porch(f, 1.4)
    for s in (7.7, 10.8): f.win(s, 1.1, 3.8, 5.0, **CASE)
    f.win(8, 1.5, .9, 2.2, v=1); door(f, 11, "Black"); porch(f, 11)
    s = W - 3; f.rect("Orange", s - 2.4, s + 2.4, 0, 5.2, 0, .5); g = cross(f, s - 2.4, s + 2.4, 0, 4.6, 5.2, 7.7, "Slate", "Orange", .25, "Frame", .52)
    g.win(2.4, 2.2, 3.6, 4.9, v=2, h=1); bay(g, 2.4, 3.2, "flat", ((.8, 2.4),), "Frame", 2.6, d=.5); door(f, 18, "LightGrey"); porch(f, 18); f.win(18, .9, 3.6, 4.8, **CASE)
    for s in (6, 20, W - .5): f.stack(s, m / 2, 6.8, 9.6, "Red")
    k = f.back(0, W, m); k.row(.4, 8, 3, 1.1, 3.6, 4.8, **CASE); k.row(13, W - .4, 4, 1.1, 3.6, 4.8, **CASE)


def b29000(b):  # former hospital block with the pyramid-roofed tower
    f = E(b, 26); b.mass("Orange", b.o, 0, 5.4)
    R = lambda s0, s1, k0, k1, z=5.4, h=2.6, **q: roof(f, s0, s1, k0, k1, z, z + h, "Slate", "Orange", **q)
    x = lambda s0, s1, k0, k1, z=5.4, h=2.5: f.gable(s0, s1, k0, k1, z, z + h, "Slate", "Orange", .2)
    R(-5.9, 30, 1.0, 8.3, hl=1, hr=1); x(5.6, 11.4, -.02, 5); x(-1.3, 7.9, 4.5, 15); x(23.2, 29.1, 4.5, 13.4); x(27, 32.8, -.86, 6.1); x(12, 18.7, 4.5, 19.5, 5.4, 2.4)
    R(3, 26.6, 19.1, 27.8, hl=1, hr=1)
    # tower
    s, k = 15.3, 11.8; T = 2.9; f.block("Orange", s - T, s + T, k - T, k + T, 5.4, 10.6)
    for g in (Front(b, f.q(s - T, k - T), f.q(s + T, k - T)), f.side(s + T, k - T, k + T), f.side(s - T, k - T, k + T, False), f.back(s - T, s + T, k + T)):
        g.rect("Frame", 0, g.len, 10.35, 10.6, 0, .2); g.row(.8, g.len - .8, 2, .7, 8.4, 9.9, v=0, h=1)
    b.cone("Slate", [(*p, 10.6) for p in f.quad(s - T - .35, s + T + .35, k - T - .35, k + T + .35)], (*f.q(s, k), 15.8)); 
    # south front
    L = f.len; f.row(.6, 5.2, 1, 1.1, 3.6, 5, v=0, h=1)
    for c in (2.6, 8.5, 13.2, 17.4, 21.4, 25): 
        f.win(c, 1.15, 3.55, 5, v=0, h=1, head="Stone")
        if c in (2.6, 13.2, 21.4): bay(f, c, 2.6, "flat", ((.8, 2.5),), "Frame", 2.7)
        else: f.win(c, 1.2, .8, 2.5, v=0, h=1, head="Stone")
    door(f, 8.5 + 2.1, "Navy"); porch(f, 10.6, "slab"); door(f, 15.3, "Dark", 1.4); porch(f, 15.3, "gable")
    q = E(b, 24 if len(b.o) > 24 else 0); q.row(.4, q.len - .4, 3, 1.1, 3.6, 5, v=0, h=1); q.row(.4, q.len - .4, 3, 1.1, .9, 2.4, v=0, h=1)
    q = E(b, 1); q.win(q.len / 2, 1.8, .8, 2.5, v=2, h=1); q.win(q.len / 2, 1.2, 3.6, 5, v=0, h=1)
    q = E(b, 13 - 1 + 1); mews(q, 0, q.len, 4, 5.4)
    q = E(b, 25); 
    for s_, k_ in ((-2.5, 4.6), (3.3, 9.5), (11, 4.6), (21, 4.6), (26, 9), (8, 23.4), (20, 23.4)): f.stack(s_, k_, 6.8, 9.9, "Red", .8, 1.4)


def b29006(b):  # 26-32 Chelsea Way: mews terrace with solar roof
    f = E(b, 1); W = f.len; D = depth(f, b); b.mass("Orange", b.o, 0, 5.1); roof(f, 0, W, 0, D, 5.1, 8.3, "Slate", "Orange")
    mews(f, 0, W, 4, 5.1); solar(f, 1, W - 1, 0, D, 5.1, 8.3, -.3, D / 2, .25, .6)
    k = f.back(0, W, D); k.row(.4, W - .4, 8, 1.0, 3.6, 4.8, **CASE); k.row(.4, W - .4, 4, 2.2, .2, 2.2, sill=None)
    for e in (0, 2): g = E(b, e); g.win(g.len / 2, .9, 3.6, 4.8, **CASE)


def b29150(b):  # pair facing Regent Way
    f = E(b, 2); W = f.len; D = depth(f, b); b.mass("Orange", b.o, 0, 5.2); roof(f, 0, W, 0, D, 5.2, 8.2, "Slate", "Orange"); mews(f, 0, W, 2, 5.2, ww=1.7)
    solar(f, 1.2, W - 1.2, 0, D, 5.2, 8.2, -.3, D / 2); k = f.back(0, W, D); k.row(.4, W - .4, 4, 1.2, 3.6, 4.8, **CASE); k.row(.4, W - .4, 2, 2.4, .2, 2.2, sill=None)
    for e in (1, 3): g = E(b, e); g.win(g.len * .4, .8, 3.6, 4.8, **CASE); g.win(g.len * .55, .8, 1, 2.1, **CASE)


def b26730(b):  # 59-63 Little Highwood Way
    f = E(b, 5); W = f.len; D = depth(f, b); m = 8.4; b.mass("Orange", b.o, 0, 5.2); roof(f, 0, W, 0, m, 5.2, 8.0, "Slate", "Orange"); mews(f, 0, W, 3, 5.2, ww=1.8)
    s = sk(f, b.o[3])[0]
    cross(f.back(0, W, D), 0, W - s, 0, D - 4, 5.2, 7.8, "Slate", "Orange", .1)
    solar(f, W * .45, W - 1, 0, m, 5.2, 8.0, -.3, m / 2); k = f.back(0, W, m); k.row(W - s + .3, W - .3, 2, 1.2, 3.6, 4.8, **CASE)
    k = f.back(0, W, D); k.row(.3, W - s - .3, 4, 1.2, 3.6, 4.8, **CASE); k.row(.3, W - s - .3, 3, 2.2, .2, 2.2, sill=None)


def b26737(b):  # 65 Little Highwood Way and its carport
    f = E(b, 1); W = f.len; g = E(b, 5); D = depth(f, b)
    s = 0.0
    f.mass("Orange", .03, None, None, None, 5.2); roof(f, 0, W, 0, D, 5.2, 8.2, "Slate", "Orange", hl=0)
    door(f, 1.4, "Black"); porch(f, 1.4); f.win(4.6, 1.7, 3.6, 4.85, v=2); f.win(1.6, 1.0, 3.6, 4.85, v=1); f.win(5.2, 1.5, .8, 2.2, v=1); f.win(8.4, 1.5, .8, 2.2, v=1); f.win(8.4, 1.7, 3.6, 4.85, v=2)
    k = f.back(0, W, D); k.row(.4, W - .4, 3, 1.2, 3.6, 4.8, **CASE); k.row(.4, W - .4, 2, 2.2, .2, 2.2, sill=None)
    # open carport: posts, back wall and slate roof
    x = g.len - .1; d = min(6.0, E(b, 4).len) - .1; roof(g, 0, x, .3, d, 2.4, 4.2, "Slate", "Frame", ol=0, orr=0)
    for a in (.15, x / 2, x - .15): g.block("Brown", a - .11, a + .11, .3, .52, 0, 2.4)
    g.block("Orange", 0, x, d - .25, d, 0, 2.4)


FUN.update({28955: b28955, 28975: b28975, 28989: b28989, 28994: b28994, 29000: b29000, 29006: b29006, 29150: b29150, 26730: b26730, 26737: b26737})


def b411(b):  # Brentwood Resource Centre
    f = E(b, 13); b.mass("Ivory", b.o, 0, 5.2)
    n = E(b, 12); W, N = f.len, n.len
    roof(f, 0, W, 0, 13, 5.2, 8.8, "Slate", "Ivory", hl=1, hr=1); roof(n, 0, N, 0, 18.7, 5.2, 9.6, "Slate", "Ivory", hr=1)
    e = E(b, 11); e2 = E(b, 10); c = cross(e2, 1.6, 10.6, 0, 9, 5.2, 8.2, "Slate", "Ivory")
    for s in (2.6, 4.2, 6.2): c.win(s, .9, 1.0, 2.3, v=0)
    c.win(4.5, 1.4, 3.7, 5.0, v=1)
    for g, k in ((f, 9), (n, 7)): g.row(1, g.len - 1, k, 1.5, 1.0, 2.4, v=1); g.row(1, g.len - 1, k, 1.5, 3.6, 4.7, v=1); g.rect("Red", 0, g.len, 0, .7, 0, .05)
    g = E(b, 3); g.row(.6, g.len - .6, 3, 1.5, 1, 2.4, v=1); g.row(.6, g.len - .6, 3, 1.5, 3.6, 4.7, v=1)
    g = E(b, 9); g.row(.6, g.len - .6, 3, 1.5, 1, 2.4, v=1); g.row(.6, g.len - .6, 3, 1.5, 3.6, 4.7, v=1)
    for i in (0, 1, 2, 17, 18): g = E(b, i); g.win(g.len / 2, min(1.4, g.len * .6), 1, 2.4, v=1)
    # two-storey glazed entrance and the glass fan above it
    P, Q = Vector(b.o[5]), Vector(b.o[9]); g = Front(b, tuple(P), tuple(Q)); L = g.len
    c = Vector(f.q(17, 13.0)); pk = f.q(12.5, 11.0)
    g.rect("BlueGlass", .4, L - .4, .1, 5.6, 0, 1.7)
    for i in range(6): a = .4 + (L - .9) * i / 5; g.rect("Frame", a, a + .1, 0, 5.7, 1.65, 1.8)
    for z in (0, 2.7, 5.5): g.rect("Frame", .4, L - .4, z, z + .16, 1.65, 1.8)
    b.cone("Skylight", [(*g.p(.4, 0, 1.75)[:2], 5.7), (*g.p(L / 2, 0, 1.95)[:2], 5.7), (*g.p(L - .4, 0, 1.75)[:2], 5.7), (*g.p(L - .4, 0, -1.5)[:2], 5.7), (*g.p(.4, 0, -1.5)[:2], 5.7)], (*pk, 10.2))
    d = E(b, 14); d.win(d.len / 2, 1.2, 1, 2.3, v=1)


FUN[411] = b411


def nursing(b, front, hipz=2.6):
    """Hawthorn nursing home: single-storey red brick, hipped roof with red ridges."""


def b877(b):
    b.mass("Red", b.o, 0, 2.9)
    a, c = E(b, 5), E(b, 2); W1, W2 = a.len, c.len        # west end wall, east wing inner side
    s = E(b, 8); n = E(b, 4)
    roof(n, 0, n.len, 0, 11, 2.9, 6.3, "BrownRoof", "Red", hl=1, hr=1, cap="Ridge"); t = E(b, 6); roof(E(b, 7), 0, E(b, 7).len, 0, 9.6, 2.9, 6.0, "BrownRoof", "Red", hl=1, hr=1, cap="Ridge")
    e = E(b, 0); roof(e, 0, e.len, 0, 9.4, 2.9, 5.9, "BrownRoof", "Red", hl=1, hr=1, cap="Ridge"); roof(s, 0, s.len, 0, 10.5, 2.9, 6.1, "BrownRoof", "Red", hl=1, hr=1, cap="Ridge")
    for i in (0, 2, 4, 5, 6, 7, 8):
        g = E(b, i); g.row(.5, g.len - .5, max(1, round(g.len / 3.2)), 1.5, .95, 2.15, v=2); g.rect("Frame", 0, g.len, 2.7, 2.9, 0, .25)
    door(s, s.len / 2 - .2, "Dark", 1.6); porch(s, s.len / 2 - .2, "gable", "BrownRoof", 2.6)


def hip1(awn):
    def fn(b):
        f = E(b, 2); W = f.len; D = depth(f, b); b.mass("Red", b.o, 0, 2.9); r = E(b, 3); roof(r, 0, r.len, 0, W, 2.9, 6.2, "BrownRoof", "Red", hl=1, hr=1, cap="Ridge")
        for i in range(4):
            g = E(b, i); g.rect("Frame", 0, g.len, 2.7, 2.9, 0, .25)
            if i != 2: g.row(.5, g.len - .5, max(2, round(g.len / 3.3)), 1.5, .95, 2.15, v=2)
        f.win(W * .74, 1.9, .95, 2.15, v=2); f.rect("Glass", W * .12, W * .5, .1, 2.3, 0, .06)
        for i in range(5): x = W * (.12 + .095 * i); f.rect("Frame", x - .05, x + .05, .1, 2.35, 0, .1)
        if awn: f.awning(W * .1, W * .55, "BlueSign", 2.65, 1.6, .5)
        door(r, r.len / 2, "Dark"); porch(r, r.len / 2, "slab")
    return fn


FUN.update({877: b877, 876: hip1(True), 875: hip1(False)})

# the two surgeries are two parts of one long single-storey building: shared eaves, ridge and gable profile
SURG = dict(z0=3.0, z1=6.4)


def surgery(b, gable_edge, side_l, side_r, south):
    g = E(b, gable_edge); W = g.len; D = depth(g, b); b.mass("Red", b.o, 0, 3.0)
    cross(g, 0, W, 0, D, 3.0, 6.4, "BrownRoof" if 0 else "Roof", "Plaster", .3, "Frame")
    if south:
        g.rect("Red", 0, W, 0, 3.0, 0, .05); g.win(W * .3, 1.8, 1.0, 2.2, v=2); g.win(W * .7, 1.8, 1.0, 2.2, v=2)
        for t in (.36, .64): g.poly("Frame", [(W * t + .55 * math.cos(math.pi * i / 4), 4.1 + .55 * math.sin(math.pi * i / 4)) for i in range(8)], 0, .06); g.poly("Glass", [(W * t + .42 * math.cos(math.pi * i / 4), 4.1 + .42 * math.sin(math.pi * i / 4)) for i in range(8)], 0, .09)
    else: g.row(.8, W - .8, 3, 1.6, 1, 2.2, v=2)
    for e in (side_l, side_r):
        q = E(b, e); q.row(.5, q.len - .5, max(2, round(q.len / 3.4)), 1.6, 1.0, 2.2, v=2); q.rect("Frame", 0, q.len, 2.85, 3.0, 0, .3)
    # solar panels on the south-east slope
    q = E(b, side_r); 
    solar(q, .8, q.len - .8, 0, W, 3.0, 6.4, -.3, W / 2, .15, .85)
    return g


def b434(b):
    surgery(b, 1, 0, 2, True); q = E(b, 2); door(q, 4, "Navy", 1.5); porch(q, 4, "gable", "Roof", 2.4); q.rect("White", 6, 9.4, 2.3, 2.75, 0, .1); text(q, 7.7, 2.4, .26, "The Brambles Surgery", "Navy", .11, 3.1)


def b285(b):
    surgery(b, 0, 1, 3, False); q = E(b, 3); door(q, 7, "Navy", 1.5); porch(q, 7, "gable", "Roof", 2.4); q.rect("White", 2, 5, 2.3, 2.75, 0, .1); text(q, 3.5, 2.4, .26, "Highwood Surgery", "Navy", .11, 2.7)


FUN.update({434: b434, 285: b285})

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else list(PLOTS)
    info, bad = {}, [p for p in PLOTS if p not in FUN]
    lon0, lat0 = .2962, 51.6275
    for pid in ids:
        if pid not in FUN: continue
        try:
            b = B(pid); FUN[pid](b); b.prune()
            print(pid, end=" ")
            ob = b.finish("rw2_%d" % pid, "RW2_", b.anchor, cleanup=())
            me = ob.data; me.calc_loop_triangles(); v = [q.co for q in me.vertices]
            ox, oy = zip(*B(pid).o)
            info[pid] = {"triangles": len(me.loop_triangles), "height": round(max(q.z for q in v), 1), "min_z": round(min(q.z for q in v), 3),
                         "outside": round(max(min(ox) - min(q.x for q in v), max(q.x for q in v) - max(ox), min(oy) - min(q.y for q in v), max(q.y for q in v) - max(oy)), 2)}
            bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, ob.name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                                      export_apply=True, export_cameras=False, export_lights=False, export_animations=False)
            lo, la = PLOTS[pid]["c"]
            ob.location = ((lo - lon0) * 111320 * math.cos(math.radians(lat0)), (la - lat0) * 110540, 0)
        except Exception:
            import traceback; traceback.print_exc(); bad.append(pid)
    if len(ids) == len(PLOTS):
        json.dump(info, open(os.path.join(HERE, "build_info.json"), "w"), indent=1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "regentway2.blend"), compress=True)
    print("INFO", {k: tuple(x.values()) for k, x in info.items()})
    print("BAD", bad)
