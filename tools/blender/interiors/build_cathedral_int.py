"""Brentwood Cathedral: unchanged exterior + entrance glow + cutaway interior. blender -b --python build_cathedral_int.py
Frame: u along the main front (30.2 deg anticlockwise from east), v towards Ingrave Road, floor = 0 (lifted .3 at the end)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from int_core import *
YAW, OFF = 30.2, (-.04, -1.17)
MATS = {"Wall": ((.74, .71, .65), .9, 0), "Stone": ((.58, .48, .33), .85, 0), "Floor": ((.54, .48, .38), .8, 0), "Slab2": ((.55, .50, .42), .8, 0), "Slate": ((.10, .11, .13), .7, 0), "Altar": ((.86, .83, .76), .6, 0),
        "Wood": ((.25, .115, .045), .7, 0), "Seat": ((.36, .19, .08), .8, 0), "DarkWood": ((.12, .06, .03), .7, 0), "Gold": ((.80, .50, .12), .4, .5), "Terra": ((.46, .20, .12), .9, 0), "Grille": ((.42, .42, .42), .8, 0),
        "Sky": ((.72, .86, 1.0), .3, 0, .55), "Bar": ((.80, .80, .78), .6, 0), "Pipe": ((.55, .57, .60), .35, .5), "Cream": ((.78, .70, .50), .7, 0), "Red": ((.42, .03, .04), .8, 0), "Green": ((.05, .16, .07), .9, 0), "White": ((.86, .86, .84), .7, 0),
        "PaneRed": ((.70, .05, .05), .4, 0, .5), "PaneBlue": ((.05, .16, .70), .4, 0, .5), "PaneGold": ((.90, .60, .10), .4, 0, .5), "PaneGreen": ((.06, .42, .18), .4, 0, .5), "Flame": ((1, .75, .3), .5, 0, 1),
        "EnterGlow": ((1.0, .78, .30), .5, 0, 1), "EnterGlass": ((.10, .55, 1.0), .2, 0, .8), "ExitGlow": ((1.0, .78, .30), .5, 0, 1), "ExitGlass": ((.10, .55, 1.0), .2, 0, .8)}
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = load("C:/3dobjects/brentwood-cathedral/cathedral.glb"); ext.name = "BrentwoodCathedral"

# ---- entrance on the outside: the great door in the portico and the everyday door by the road
VN = 13.55; e = M(MATS); f = Wall(e, (17.3, VN), (-17.3, VN)); S = lambda u: 17.3 - u
for u, w, z0, z1 in ((0, 2.0, .45, 3.9), (3.65 + 4.55 * 2.5, 1.8, .05, 3.0)):
    s = S(u); g = .16; f.rect("EnterGlass", s - w / 2 + g, s + w / 2 - g, z0, z1 - g, .04, .1)
    for a, b, c, d in ((s - w / 2, s - w / 2 + g, z0, z1), (s + w / 2 - g, s + w / 2, z0, z1), (s - w / 2 + g, s + w / 2 - g, z1 - g, z1)): f.rect("EnterGlow", a, b, c, d, .04, .22)
    f.rect("EnterGlow", s - .04, s + .04, z0, z1 - g, .1, .16)
eo = e.make("CAT_", "enter"); eo.matrix_world = Matrix.Translation((*OFF, 0)) @ Matrix.Rotation(math.radians(YAW), 4, "Z"); bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT"); eo.select_set(True); bpy.context.view_layer.objects.active = eo; bpy.ops.object.transform_apply(location=True, rotation=True, scale=False); ext = join(ext, eo)

# ---- inside
b = M(MATS); HU, VS = 17.0, -6.3; CU, CN, CS = 11.9, 8.0, -7.2; cm = .4; P = 4.15; Q = 3.9; T = .7
b.prism("Floor", [(-HU, VS), (-12.3, VS), (-12.3, -15.2), (7, -15.2), (7, -12.9), (17.4, -12.9), (17.4, VS), (HU, VS), (HU, 13.3), (-HU, 13.3)], -.3, 0)
for i in range(-10, 11):                                                     # small slate diamonds between the slabs
    for j in range(-3, 9):
        x, y = i * 1.6 + .8 * (j % 2), j * 1.6 + .3
        if abs(x) < 16.5 and -6 < y < 12.9: q = .19; b.quad("Slate", [(x - q, y, .012), (x, y - q, .012), (x + q, y, .012), (x, y + q, .012)])
south, east, west = Wall(b, (CU, CS), (-CU, CS)), Wall(b, (CU, CN), (CU, CS)), Wall(b, (-CU, CS), (-CU, CN))


def column(x, y, h=4.0, r=.36, stub=False):
    b.box("Stone", x - .5, x + .5, y - .5, y + .5, 0, .16); b.cyl("Stone", x, y, .46, .16, .32, .4, top=stub)
    if stub: b.cyl("Stone", x, y, r, .32, .95); return
    b.cyl("Stone", x, y, r, .32, h - .32, r * .86, top=False); b.cyl("Stone", x, y, .4, h - .32, h - .16, .5, top=False); b.box("Stone", x - .52, x + .52, y - .52, y + .52, h - .16, h)


def side(f, pitch, n, centre, roundels):
    """One side of the hall: arcade, Doric entablature, grilles, clerestory, cornice."""
    c = [centre + (i - (n - 1) / 2) * pitch for i in range(n)]; a, z = c[0] - pitch / 2, c[-1] + pitch / 2; r = pitch - .8
    for i, s in enumerate(c):
        L = arc(s, r, 4.0, 8); over_arch(f, "Wall", s - pitch / 2, s + pitch / 2, L, 6.4, -T, 0); arch_ring(f, "Stone", L, .3, 0, .06, edge=False); f.slab("Stone", [(s - .16, 5.65), (s + .16, 5.65), (s + .22, 6.2), (s - .22, 6.2)], 0, .14)
        if i: x, y, _ = f.p(s - pitch / 2, 0, -T / 2); column(x, y)
        window(f, s, 1.35, 10.7, 12.0, "Stone", "Sky", 6, 0, .16, .1, "Bar"); f.rect("Grille", s - .8, s + .8, 8.6, 9.6, 0, .05)
        for k in range(5): x = s - .62 + k * .31; sheet(f, "Wall", [(x - .05, 8.6), (x + .05, 8.6), (x + .05, 9.6), (x - .05, 9.6)], .07)
        if i and i in roundels: disc(f, "Stone", s - pitch / 2, 5.72, .52, .07, 8); disc(f, "Terra", s - pitch / 2, 5.72, .42, .1, 8); f.rect("Cream", s - pitch / 2 - .06, s - pitch / 2 + .06, 5.45, 6.0, .1, .14); f.rect("Cream", s - pitch / 2 - .2, s - pitch / 2 + .2, 5.76, 5.86, .1, .14)
    for s0, s1 in ((0, a), (z, f.len)):
        f.rect("Wall", s0, s1, 0, 6.4, -T, 0); m = (s0 + s1) / 2; w = min(.55, (s1 - s0) / 2 - .05); f.rect("Stone", m - w, m + w, 0, 6.15, 0, .16); f.rect("Stone", m - w - .08, m + w + .08, 0, .35, 0, .24); f.rect("Stone", m - w - .1, m + w + .1, 6.15, 6.4, 0, .26)
    f.rect("Wall", 0, f.len, 6.4, 13.6, -T, 0)
    f.rect("Stone", 0, f.len, 6.4, 7.45, 0, .12); f.rect("Stone", 0, f.len, 7.45, 7.75, 0, .42); n = round(f.len / 1.3)
    for i in range(n): s = f.len * (i + .5) / n; f.rect("Stone", s - .2, s + .2, 6.72, 7.45, .12, .19)
    f.rect("Stone", 0, f.len, 13.2, 13.6, 0, .4); f.rect("Gold", 0, f.len, 12.98, 13.14, 0, .1)


side(south, P, 5, south.len / 2, (1, 2, 3, 4)); side(east, Q, 3, CN - cm, (1, 2)); side(west, Q, 3, cm - CS, (1, 2))
for i in (-1.5, -.5, .5, 1.5): column(i * P, CN - T / 2 + .35, stub=True)           # north arcade cut down to its column feet
for x in (-1, 1): b.box("Wall", *sorted((x * 10.5, x * 12.3)), CN - .1, CN + .6, 0, .95)

# outer aisles, east and west: tall window walls with a Venetian window in the middle
for f in (Wall(b, (HU, 13.3), (HU, VS)), Wall(b, (-HU, VS), (-HU, 13.3))):
    f.rect("Wall", 0, f.len, 0, 6.5, -.35, 0); f.rect("Stone", 0, f.len, 6.2, 6.5, 0, .2); d = f.len / 5
    for i in range(5):
        s = d * (i + .5)
        if i == 2:
            window(f, s, 1.4, 1.8, 4.2, "Stone", "Sky", 6, 0, .2, .14, "Bar")
            for k in (-1.3, 1.3): f.rect("Sky", s + k - .28, s + k + .28, 1.8, 4.0, 0, .04); f.rect("Stone", s + k - .4, s + k + .4, 4.0, 4.25, 0, .14); f.rect("Stone", s + k * 1.36 - .1, s + k * 1.36 + .1, 1.64, 4.0, 0, .14)
        else: window(f, s, 1.6, 1.8, 4.0, "Stone", "Sky", 6, 0, .16, .1, "Bar")
for a, c in ((-HU, -CU), (CU, HU)):                                          # south ends of the aisles
    f = Wall(b, (c, VS), (a, VS)); f.rect("Wall", 0, f.len, 0, 6.5, -.35, 0); f.rect("Wood", f.len / 2 - .7, f.len / 2 + .7, 0, 2.6, 0, .08); f.rect("Stone", f.len / 2 - .95, f.len / 2 + .95, 2.6, 2.85, 0, .14)
# north wall cut low, with the exit at the great door
D = 14.9 + .125
for a, c in ((-HU - .35, -1.35), (1.35, D - 1.1), (D + 1.1, HU + .35)): b.box("Wall", a, c, 13.3, 13.65, -.3, .75); b.box("Stone", a, c, 13.25, 13.7, .75, .85)
b.doorway(0, 13.47, "u", 2.0, 3.0); b.box("Wood", D - .9, D + .9, 13.42, 13.52, 0, .8)

# ---- sanctuary: altar in the centre, ambo to the north, bishop's chair in the south arcade
b.box("Stone", -2.6, 2.6, cm - 2.1, cm + 2.1, 0, .16); b.box("Slab2", -2.2, 2.2, cm - 1.7, cm + 1.7, .16, .2)
b.box("Altar", -1.15, 1.15, cm - .75, cm + .75, .2, .32); b.box("Altar", -1.3, 1.3, cm - .9, cm + .9, 1.14, 1.32); b.box("Altar", -1.18, 1.18, cm - .78, cm + .78, 1.02, 1.14); b.box("White", -.75, .75, cm - .92, cm + .92, 1.32, 1.345)
for x in (-1, -.34, .34, 1):
    for y in (-.6, .6): b.cyl("Altar", x, cm + y, .11, .32, 1.02, .09, 6)
for x in (-1.05, 1.05):
    for y in (-.6, .6): b.cyl("White", x, cm + y, .045, 1.32, 1.72, n=6); b.cone("Flame", [(*p, 1.72) for p in b.ngon(5, .035, x, cm + y)], (x, cm + y, 1.86))
b.cyl("Stone", 0, 4.3, .95, 0, .18, n=8, ph=pi / 8); b.cyl("Altar", 0, 4.3, .5, .18, 1.12, .5, 8, pi / 8); b.cyl("Stone", 0, 4.3, .6, 1.12, 1.24, .6, 8, pi / 8)      # ambo
b.solid("Gold", [(-.55, 4.5, 1.72), (0, 4.42, 1.5), (0, 4.62, 1.34), (.55, 4.5, 1.72), (0, 4.3, 1.62)], [(0, 1, 2), (1, 3, 2), (0, 4, 1), (4, 3, 1), (0, 2, 4), (2, 3, 4)]); b.cyl("Gold", 0, 4.45, .1, 1.24, 1.62, .05, 6)
hd = lambda r: [(r * math.cos(-pi * i / 12 + pi), CS - .1 + r * 1.05 * math.sin(pi * i / 12)) for i in range(13)][::-1]
b.prism("Stone", hd(2.0), 0, .17); b.prism("Slate", hd(1.55), .17, .34); b.box("Stone", -2.0, 2.0, CS - .8, CS - .1, 0, .34)
y = CS + .1
b.box("White", -.55, .55, y - .35, y + .35, .34, .85); b.box("Red", -.42, .42, y - .1, y + .33, .85, .93); b.box("White", -.55, .55, y - .5, y - .3, .34, 2.25)
for x in (-.62, .62): b.box("White", x - .1, x + .1, y - .35, y + .4, .34, 1.15); b.cyl("White", x, y + .38, .14, .34, 1.2, n=8)
f = Wall(b, (.75, y - .3), (-.75, y - .3)); f.slab("White", [(0, 2.25)] + [(.75 - .75 * math.cos(pi * i / 6), 2.35 + .42 * math.sin(pi * i / 6)) for i in range(7)] + [(1.5, 2.25)], -.25, .12); f.rect("Gold", .6, .9, 1.5, 2.0, 0, .04)
# seats on three sides
for r in range(5):
    for i in range((6, 8, 8, 8, 6)[r]):
        for x in (-1, 1): b.chair(x * (1.75 + i * .95), 3.9 + r * .92 if r < 4 else 9.7, 3, "Wood", "Seat")
for r in range(5):
    for i in range(7):
        for x in (-1, 1): b.chair(x * (4.1 + r * 1.12 + (.9 if r == 5 else 0)), -5.6 + i * 1.05 + (.3 if i > 3 else 0), 2 if x > 0 else 0, "Wood", "Seat")
b.cyl("Stone", 8.3, 11.2, 1.05, 0, .16, n=8, ph=pi / 8); b.cyl("Altar", 8.3, 11.2, .42, .16, .75, .5, 8, pi / 8); b.cyl("Altar", 8.3, 11.2, .72, .75, 1.12, .78, 8, pi / 8); b.cyl("Sky", 8.3, 11.2, .55, 1.12, 1.13, n=8, ph=pi / 8)      # font
for x, y in ((-1.9, 5.4), (1.9, -1.2)): b.cyl("Gold", x, y, .16, 0, .06, n=8); b.cyl("Gold", x, y, .04, .06, 1.3, n=6); b.cyl("White", x, y, .05, 1.3, 1.9, n=6)
for x in (-1.6, 1.6): b.cyl("Green", x, CS + 1.4, .3, 0, .9, .45, 7)

# ---- the older Gothic church behind the south arcade
GS = -12.9; g = Wall(b, (17.4, GS), (-10.3, GS)); G = lambda u: 17.4 - u; ed = [6.6, 2.6, -1.4, -5.4, -9.4]
for a, c in zip(ed, ed[1:]):
    m = G((a + c) / 2); L = arc(m, 3.3, 2.7, 8, .8); over_arch(g, "Wall", G(a), G(c), L, 6.6, -.5, 0); arch_ring(g, "Stone", L, .22, 0, .08, edge=False)
for u in ed: x, y, _ = g.p(G(u), 0, -.25); b.cyl("Stone", x, y, .36, 0, 2.45); b.cyl("Stone", x, y, .4, 2.45, 2.7, .5)
g.rect("Wall", G(-9.4), g.len, 0, 6.6, -.5, 0); g.rect("Wall", 0, G(6.6), 0, 6.6, -.5, 0); f = Wall(b, (7, -15.2), (-10.3, -15.2)); f.rect("Wall", 0, f.len, 0, 3.9, -.3, 0)
for a, c in zip(ed, ed[1:]): window(f, 7 - (a + c) / 2, 1.2, 1.3, 2.4, "Stone", "Sky", 6, .9, .14, .08, None, ("PaneBlue", "PaneRed", "PaneGold", "PaneGreen"), 3)
f = Wall(b, (17.4, VS), (17.4, GS)); f.rect("Wall", 0, f.len, 0, 6.6, -.4, 0)                                  # chapel east wall and tabernacle
for i, h in enumerate((4.2, 4.8, 5.2, 4.8, 4.2)): window(f, f.len / 2 + (i - 2) * .78, .6, 2.5, h, "Stone", "Sky", 6, .9, .08, .08, None, ("PaneBlue", "PaneRed", "PaneGold", "PaneGreen"), 3)
b.box("Altar", 15.6, 16.3, -9.95, -9.25, 0, 1.2); b.box("Gold", 15.7, 16.2, -9.85, -9.35, 1.2, 1.8)
f = Wall(b, (-6.0, -12.2), (-10.0, -12.2)); f.rect("Cream", 0, 4, 0, 1.9, -.6, .3); f.rect("Cream", 0, 4, 1.9, 5.4, -.6, 0)      # organ
pipes(f, "Pipe", .25, 3.75, 2.1, 11, 4.9, 4.2)
for s in (0, 1.25, 2.55, 3.8): f.rect("Cream", s, s + .2, 1.9, 5.5, 0, .2)
f.rect("Gold", -.1, 4.1, 5.4, 5.6, -.6, .28); f.slab("Cream", [(1.2, 5.6), (2.8, 5.6), (2, 6.2)], -.1, .1); f.rect("DarkWood", 1.3, 2.7, .75, 1.25, .3, .8)
f = Wall(b, (-10.3, GS), (-10.3, CS)); f.rect("Wall", 0, f.len, 0, 6.6, -.4, 0)
for y in (-10.6,):                                                    # choir stalls
    for u0, u1 in ((-4.9, -1.9), (-.9, 2.1), (3.1, 6.1)): b.box("Wood", u0, u1, y - .2, y + .2, 0, .5); b.box("Wood", u0, u1, y - .28, y - .2, 0, 1.05)

inn = b.make("CAT_", "CathedralInterior", .3, YAW); inn.data.transform(Matrix.Translation((*OFF, 0)))
export("cathedral_int", ext, inn, {"eye": [0, 31.5, 21.5], "target": [0, .8, 2.6], "yaw": YAW}, {"sun": [.35, .75, 1.1], "door": {"eye": [7, 33, 6], "target": [4, 12, 4]}})
