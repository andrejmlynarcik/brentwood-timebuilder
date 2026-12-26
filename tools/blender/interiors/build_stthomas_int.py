"""St Thomas of Canterbury: unchanged exterior + west door glow + cutaway interior. blender -b --python build_stthomas_int.py
Frame: u along the nave (24.4 deg anticlockwise from east), nave v 3.1 to 10, floor = 0 (lifted .3 at the end)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from int_core import *
YAW = 24.4; PANES = ("PaneBlue", "PaneRed", "PaneGold", "PaneGreen", "PaneBlue", "PaneWhite", "PaneRed")
MATS = {"Wall": ((.72, .68, .60), .9, 0), "Stone": ((.52, .36, .18), .85, 0), "Pale": ((.55, .49, .38), .85, 0), "Tiles": ((.40, .12, .07), .75, 0), "Cream": ((.72, .64, .46), .75, 0), "Black": ((.02, .02, .022), .5, 0), "Block": ((.36, .20, .10), .75, 0), "Block2": ((.30, .16, .08), .75, 0),
        "Oak": ((.10, .05, .025), .7, 0), "ChairWood": ((.58, .36, .17), .7, 0), "Seat": ((.24, .02, .03), .8, 0), "Carpet": ((.42, .03, .04), .9, 0), "Gold": ((.80, .50, .12), .4, .5), "White": ((.86, .85, .82), .7, 0), "Red": ((.50, .05, .05), .7, 0), "Pipe": ((.52, .54, .57), .35, .5),
        "Marble": ((.52, .28, .22), .4, 0), "Blue": ((.05, .13, .32), .7, 0), "Sky": ((.80, .88, .95), .3, 0, .5), "Skin": ((.60, .40, .28), .8, 0), "Flame": ((1, .75, .3), .5, 0, 1),
        "PaneRed": ((.72, .05, .05), .4, 0, .5), "PaneBlue": ((.05, .16, .72), .4, 0, .5), "PaneGold": ((.92, .62, .10), .4, 0, .5), "PaneGreen": ((.06, .44, .18), .4, 0, .5), "PaneWhite": ((.85, .88, .85), .4, 0, .4),
        "EnterGlow": ((1.0, .78, .30), .5, 0, 1), "EnterGlass": ((.10, .55, 1.0), .2, 0, .8), "ExitGlow": ((1.0, .78, .30), .5, 0, 1), "ExitGlass": ((.10, .55, 1.0), .2, 0, .8)}
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = load("C:/3dobjects/brentwood-rest/br_stthomas.glb"); ext.name = "br_stthomas"
W, E, S, N, C = -12.33, 17.65, 3.08, 10.05, 6.55; CH = 8.0                  # west, east, south, north, centre line, chancel step
e = M(MATS); e.doorway(W - .02, C, "v", 2.0, 3.6, "EnterGlow", "EnterGlass", .3, .2, 0, True); ext = join(ext, e.make("STT_", "enter", 0, YAW))

b = M(MATS); AS, AN = .1, 13.05; P = (CH - W - .9) / 7; X = [W + .5 + i * P for i in range(8)]
b.box("Pale", W, E, S - .4, N + .4, -.3, 0); b.box("Pale", W + 1, 13.5, AS, S - .4, -.3, 0); b.box("Pale", W + 1, 13.5, N + .4, AN, -.3, 0)
b.quad("Tiles", [(W + .1, C - .85, .012), (CH - 3, C - .85, .012), (CH - 3, C + .85, .012), (W + .1, C + .85, .012)])
for y in (C - .85, C + .72): b.quad("Cream", [(W + .1, y, .02), (CH - 3, y, .02), (CH - 3, y + .13, .02), (W + .1, y + .13, .02)])
for i in range(16):
    x = W + 1 + i * 1.02; q = .2; b.quad("Black" if i % 2 else "Cream", [(x - q, C, .025), (x, C - q, .025), (x + q, C, .025), (x, C + q, .025)])
for i in range(15):                                                         # wood blocks under the seats
    for y0, y1 in ((S + .5, C - .95), (C + .95, N - .5)): x = W + 2.9 + i * .84; b.quad("Block" if i % 2 else "Block2", [(x, y0, .012), (x + .84, y0, .012), (x + .84, y1, .012), (x, y1, .012)])
north = Wall(b, (W, N), (E, N)); u = lambda x: x - W


def pier(x, y, i, stub=False):
    h = .75 if stub else 3.7; b.cyl("Stone", x, y, .62, 0, .3, .55, 12); b.cyl("Stone", x, y, .42, .3, h, n=12)
    if i % 2:
        for k in range(4): a = pi / 4 + k * pi / 2; b.cyl("Stone", x + .42 * math.cos(a), y + .42 * math.sin(a), .12, .3, h, n=6)
    if not stub: b.cyl("Stone", x, y, .46, h, h + .4, .68, 12); b.cyl("Stone", x, y, .7, h + .4, h + .55, n=12)


H = 11.4; SP = 4.25                                                          # north arcade and clerestory
for i in range(7):
    m = (u(X[i]) + u(X[i + 1])) / 2; L = arc(m, P - .75, SP, 10, .82); over_arch(north, "Wall", m - P / 2, m + P / 2, L, H, -.7, 0); arch_ring(north, "Stone", L, .26, -.05, .12); arch_ring(north, "Stone", arc(m, P - .3, SP, 10, .82), .12, 0, .2)
    for k in (-.55, .55): window(north, m + k, .62, 8.4, 10.0, "Pale", "Sky", 6, 1, .12, .1)
    for k in (-1.1, 0, 1.1): b.cyl("Pale", *north.p(m + k, 0, .1)[:2], .06, 8.2, 10.0, n=5)
for i, x in enumerate(X):
    if 0 < i < 7: pier(x, N + .35, i); pier(x, S - .35, i, True)
    else:
        for y in (N + .35, S - .35): b.box("Stone", x - .4, x + .4, y - .4, y + .4, 0, SP if y > C else .75)
north.rect("Wall", 0, u(X[0]), 0, H, -.7, 0); north.rect("Stone", 0, u(CH), 7.75, 7.95, 0, .16); north.rect("Stone", 0, u(E), H - .2, H + .05, -.7, .22)
for i in range(8): s = u(X[i]); north.rect("Oak", s - .12, s + .12, 10.6, H + .3, 0, .5); north.slab("Oak", [(s - .1, 9.7), (s + .1, 9.7), (s + .1, 10.6), (s - .1, 10.6)], 0, .22)      # feet of the timber roof
f = Wall(b, (W + 1, AN), (13.5, AN)); f.rect("Wall", 0, f.len, 0, 4.4, -.35, 0); f.rect("Stone", 0, f.len, 4.25, 4.45, -.35, .1)      # north aisle
for i in range(7): window(f, (X[i] + X[i + 1]) / 2 - W - 1, 1.15, 1.4, 2.7, "Stone", "Sky", 6, .9, .16, .1, None, PANES, 4)
for a, c in ((W + 1, 13.5),): b.box("Wall", a, c, AS - .3, AS, -.3, .7); b.box("Stone", a, c, AS - .35, AS + .05, .7, .8)
for x in (W + .7, 13.5):
    b.box("Wall", x, x + .3, AS - .3, S - .7, -.3, .7); b.box("Wall", x, x + .3, N + .7, AN + .35, -.3, 4.4 if x > 0 else .7)
# west end cut low, exit in the west doorway
for a, c in ((S - .7, C - 1.35), (C + 1.35, N + .7)): b.box("Wall", W - .35, W, a, c, -.3, .75); b.box("Stone", W - .4, W + .05, a, c, .75, .85)
b.doorway(W - .15, C, "v", 2.0, 3.4, pointed=True)

# ---- chancel
for i, x in enumerate((CH, CH + .4, 13.6, 14.0)): b.box("Pale" if i % 2 else "Stone", x, E, S, N, i * .15, (i + 1) * .15)
z = .6; b.box("Carpet", CH + .8, 13.6, C - .8, C + .8, .3, .32)
f = Wall(b, (CH, N), (CH, S)); L = arc(f.len / 2, 5.5, 5.4, 12, .72); arch_ring(f, "Stone", L, .5, -.35, .35, True); arch_ring(f, "Pale", arc(f.len / 2, 6.5, 5.4, 12, .72), .15, -.2, .2, True)
for y in (S + .45, N - .45): b.cyl("Stone", CH, y, .42, 0, 5.0, n=10); b.cyl("Stone", CH, y, .45, 5.0, 5.4, .62, 10)
north.rect("Wall", u(X[7]), u(E), 0, H, -.5, 0); north.rect("Stone", u(CH) + .4, u(E), 7.75, 7.95, 0, .14)
for s in (u(14.9), u(16.4)): window(north, s, .8, 4.4, 6.6, "Stone", "Sky", 6, 1, .14, .1, None, PANES, 5)
f = Wall(b, (E, N), (E, S)); f.rect("Wall", 0, f.len, 0, H, -.5, 0); f.slab("Wall", [(0, H), (f.len, H), (f.len / 2, 14.4)], -.5, 0); f.slab("Oak", [(-.1, H), (f.len / 2, 14.4), (f.len / 2, 14.7), (-.1, H + .3)], -.6, .3); f.slab("Oak", [(f.len / 2, 14.4), (f.len + .1, H), (f.len + .1, H + .3), (f.len / 2, 14.7)], -.6, .3)
for k, w, h in ((-1.75, 1.05, 9.2), (0, 1.25, 10.3), (1.75, 1.05, 9.2)): window(f, f.len / 2 + k, w, 5.7, h, "Stone", "Sky", 8, 1, .18, .14, None, PANES, 8)
m = f.len / 2                                                                 # tall reredos in red, white and gold
f.rect("White", m - 2.3, m + 2.3, .6, 4.3, 0, .3); f.rect("Gold", m - 2.4, m + 2.4, 4.3, 4.45, 0, .4)
for i in range(6):
    s = m - 1.9 + i * .76
    if i not in (2, 3): L = arc(s, .55, 3.2, 6, .9); f.slab("Red" if i % 2 else "Blue", [(s - .275, 1.9)] + L + [(s + .275, 1.9)], .3, .33); f.rect("Gold", s - .12, s + .12, 2.0, 3.0, .33, .42); disc(f, "Skin", s, 3.12, .1, .43, 6)
f.rect("Gold", m - .75, m + .75, 1.9, 5.0, .3, .45); f.slab("Gold", [(m - .85, 5.0), (m + .85, 5.0), (m, 6.3)], .1, .5); f.rect("Red", m - .6, m + .6, 2.6, 4.9, .45, .48); f.rect("Oak", m - .07, m + .07, 2.7, 4.8, .48, .56); f.rect("Oak", m - .5, m + .5, 4.05, 4.2, .48, .56); f.rect("Skin", m - .09, m + .09, 3.2, 4.35, .56, .66); f.rect("Skin", m - .42, m + .42, 4.08, 4.17, .56, .62)
for s in (m - 2.3, m + 2.3): f.slab("Gold", [(s - .2, 4.45), (s + .2, 4.45), (s, 5.5)], .05, .3)
b.box("White", 15.6, 16.6, C - 1.5, C + 1.5, z, z + 1.0); b.box("Red", 15.56, 15.6, C - 1.3, C + 1.3, z + .1, z + .85); b.box("Gold", 15.53, 15.56, C - .3, C + .3, z + .25, z + .75); b.box("White", 15.5, 16.65, C - 1.6, C + 1.6, z + 1.0, z + 1.08); b.box("Gold", 16.7, 17.1, C - .35, C + .35, z, z + 1.75)
for y in (-1.2, -.8, .8, 1.2): b.cyl("Gold", 16.4, C + y, .05, z + 1.08, z + 1.35, n=6); b.cyl("White", 16.4, C + y, .035, z + 1.35, z + 1.85, n=5); b.cone("Flame", [(*p, z + 1.85) for p in b.ngon(5, .035, 16.4, C + y)], (16.4, C + y, z + 2.0))
for y, k in ((N - .75, 1), (S + .75, -1)):                                     # carved choir stalls
    b.box("Oak", CH + 1.2, 13.0, y - .25, y + .25, .3, .75); b.box("Oak", CH + 1.2, 13.0, *sorted((y + k * .25, y + k * .35)), .3, 1.9 if k > 0 else 1.2); b.box("Oak", CH + 1.2, 13.0, *sorted((y - k * .75, y - k * .85)), .3, 1.1)
f = Wall(b, (CH + 1.0, N - .02), (CH + 4.4, N - .02)); f.rect("Oak", 0, 3.4, 1.9, 3.3, 0, .55); pipes(f, "Pipe", .2, 3.2, 3.3, 13, 6.2, 5.2, .4)      # organ
for s in (0, 1.0, 2.2, 3.2): f.rect("Oak", s, s + .2, 3.3, 5.6 if s in (0, 3.2) else 6.6, 0, .5)
f.rect("Oak", -.1, 3.5, 4.4, 4.55, 0, .46)
for s in (1.1, 2.3): f.slab("Oak", [(s - .2, 6.6), (s + .2, 6.6), (s, 7.3)], 0, .4)
for y in (S + .02, N - .15):                                                    # black and gold iron screens
    for x0, x1 in ((13.2, 14.7),):
        for i in range(8): x = x0 + (x1 - x0) * i / 7; b.box("Black", x - .025, x + .025, y, y + .06, .3, 2.4 if y > C else 1.5)
        b.box("Gold", x0, x1, y, y + .06, 2.4 if y > C else 1.5, 2.52 if y > C else 1.62); b.box("Black", x0, x1, y, y + .06, 1.2, 1.28)

# ---- nave
b.box("Pale", CH - 2.9, CH, S + .6, N - .6, 0, .15); b.box("Carpet", CH - 2.7, CH, S + .8, N - .8, .15, .2)
b.box("White", CH - 1.7, CH - .9, C - .9, C + .9, .2, 1.15); b.box("Gold", CH - 1.73, CH - 1.7, C - .35, C + .35, .4, .95); b.box("White", CH - 1.8, CH - .8, C - 1.0, C + 1.0, 1.15, 1.22)
x, y = CH - 1.0, N - 1.0; b.cyl("Pale", x, y, .3, .2, 1.1, .3, 8); b.cyl("Pale", x, y, .4, 1.1, 1.3, .75, 8); b.cyl("Stone", x, y, .75, 1.3, 2.2, .75, 8); b.cyl("Pale", x, y, .82, 2.2, 2.32, .82, 8)      # pulpit
for i in range(4): b.box("Pale", x + .7 + i * .28, x + .98 + i * .28, y - .1, y + .6, .2, 1.3 - i * .27)
b.box("Oak", CH - 2.3, CH - 1.95, S + 1.2, S + 1.7, .2, 1.3); b.box("Gold", CH - 2.4, CH - 1.9, S + 1.1, S + 1.8, 1.3, 1.38)
for r in range(14):
    x = W + 3.3 + r * .88
    for i in range(4):
        for y in (S + .75 + i * .56, N - .75 - i * .56): b.chair(x, y, 0, "ChairWood", "Seat")
    if r % 7 not in (3,):
        for y in (N + 1.35, N + 1.95): b.chair(x, y, 0, "ChairWood", "Seat")
        b.chair(x, S - 1.5, 0, "ChairWood", "Seat"); b.chair(x, S - 2.1, 0, "ChairWood", "Seat")
x, y = W + 1.75, N - 1.55; b.cyl("Pale", x, y, 1.25, 0, .15, n=12); b.cyl("Marble", x, y, .55, .15, .4, .7, 12); b.cyl("Marble", x, y, .75, .4, 1.1, .85, 12)       # font with iron cover
for k in range(8):
    a = k * pi / 4; p = lambda r, z: (x + r * math.cos(a), y + r * math.sin(a), z); t = (-math.sin(a) * .03, math.cos(a) * .03)
    for (r0, z0), (r1, z1) in zip(((.8, 1.1), (.66, 1.55), (.36, 1.85)), ((.66, 1.55), (.36, 1.85), (.04, 2.1))):
        q0, q1 = p(r0, z0), p(r1, z1); b.solid("Black", [(q0[0] - t[0], q0[1] - t[1], z0), (q0[0] + t[0], q0[1] + t[1], z0), (q1[0] + t[0], q1[1] + t[1], z1), (q1[0] - t[0], q1[1] - t[1], z1), (*p(r0 - .05, z0 - .05)[:2], z0 - .05), (*p(r1 - .05, z1 - .05)[:2], z1 - .05)], [(0, 1, 2, 3), (0, 3, 5, 4), (1, 4, 5, 2)])
b.cyl("Black", x, y, .87, 1.08, 1.16, n=12); b.box("Black", x - .03, x + .03, y - .03, y + .03, 2.1, 2.55); b.box("Black", x - .14, x + .14, y - .03, y + .03, 2.32, 2.39)
for i in range(1, 7, 2): x, y, _ = north.p(u(X[i]), 0, .1); b.box("Gold", x - .16, x + .16, y - .05, y + .02, 2.0, 2.45)      # small stations on the piers
inn = b.make("STT_", "StThomasInterior", .3, YAW)
export("stthomas_int", ext, inn, {"eye": [-22, -13.2, 18.5], "target": [1.1, 8.0, 2.2], "yaw": YAW}, {"sun": [-.75, -.6, 1.1], "door": {"eye": [-34, 0, 6], "target": [-12, 8, 6]}})
