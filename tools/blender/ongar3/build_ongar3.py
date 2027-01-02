"""Remaining buildings along Ongar Road, Brentwood (east section towards the High Street).

17 buildings on their game plots: four 1930s brick semis (plots 1726-1729), Brentwood Lock &
Safe workshop (1693), the rendered cottage terrace 1694-1701, Endways Court (574), Pinney
Talfourd Solicitors (770), the long flat-roofed commercial building at 771, and Ongar Road Fish
Bar (769). Footprints are the game plots (OSM), models were drawn following current Google
Street View imagery viewed January 2027 (reference only, not redistributed) and satellite views.
Run: blender --background --python build_ongar3.py [-- id id ...]
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import bpy
from rw2_core import *

TWO = ((.85, 2.45), (3.65, 5.1))
FUN = {}


def H(pid, i, **k):
    FUN[pid] = lambda b: house(b, i, **k)


# ------------------------------------------------------------------ 1726-1729 semi-detached houses
def semi_plot(pid, side):
    def fn(b):
        f = E(b, 7); W = f.len; D = depth(f, b)
        hw = 7.4
        hs0, hs1 = (W - hw, W) if side == "R" else (0, hw)
        m = min(8.7, D - 1.0)
        f.mass("Buff", hs0, hs1, 0, m, 5.45)
        roof(f, hs0, hs1, 0, m, 5.45, 8.05, "BrownRoof", "Buff", hl=1 if side == "R" else 0,
             hr=0 if side == "R" else 1, ol=.16, orr=.16, ov=.28)
        # two-storey canted bay on the outer side, arched porch & door by the party wall
        bs = hs0 + 1.6 if side == "R" else hs1 - 1.6
        bay(f, bs, 2.1, "hip", fl=TWO, mat="Buff", rmat="BrownRoof", z=5.45, rise=1.15, frame="Frame", trim="Cream")
        ds = hs1 - 1.9 if side == "R" else hs0 + 1.9
        door(f, ds, "Dark", .95)
        porch(f, ds, "arch", "Cream", w=1.6, z=2.55, d=.5)
        f.win(ds, .9, 3.65, 5.0, frame="Frame", glass="Glass", v=1, h=0, sill="Frame")
        # outer side windows and rear windows
        out_s = hs1 if side == "R" else hs0
        f.side(out_s, 0, m, side == "R").win(m * .40, .85, 3.65, 5.0, frame="Frame", glass="Glass", v=1, sill="Frame")
        f.side(out_s, 0, m, side == "R").win(m * .40, .85, .9, 2.2, frame="Frame", glass="Glass", v=1, sill="Frame")
        bk = f.back(hs0, hs1, m)
        bk.win((hs1 - hs0) * .3, 1.1, 3.65, 4.95, frame="Frame", glass="Glass", v=1, sill="Frame")
        bk.win((hs1 - hs0) * .72, 1.1, 1.0, 2.2, frame="Frame", glass="Glass", v=1, sill="Frame")
        # single-storey rear extension and garden, tarmac drive beside the house
        if D - m > 2.5:
            ext = min(D - .8, m + 3.1)
            f.mass("Buff", hs0, hs1, m, ext, 2.8)
            roof(f, hs0, hs1, m, ext, 2.8, 4.15, "BrownRoof", "Buff", hl=0, hr=0, ol=0, orr=0, ov=.15)
        if side == "R":
            f.block("Grey", .15, hs0 - .15, .15, D - .6, 0, .04)
            f.block("Red", 0, hs0 - .25, -.3, -.1, 0, .72)
        else:
            f.block("Grey", hs1 + .15, W - .15, .15, D - .6, 0, .04)
            f.block("Red", hs1 + .25, W, -.3, -.1, 0, .72)
        f.stack(hs0 + hw * .5, m * .5, 6.2, 8.85, "Buff", .72, 1.15)
    FUN[pid] = fn


semi_plot(1726, "R"); semi_plot(1727, "L"); semi_plot(1728, "R"); semi_plot(1729, "L")


# ------------------------------------------------------------------ 1693 Brentwood Lock & Safe
def b1693(b):
    f = E(b, 3); W = f.len; D = depth(f, b)
    m = min(6.6, D - 1.1)
    # single-storey white-rendered workshop with brown tiled roof
    f.mass("White", None, None, None, m, 3.2)
    roof(f, 0, W, 0, m, 3.2, 4.55, "BrownRoof", "White", hl=1, hr=1, ol=.2, orr=.2, ov=.32)
    f.rect("Black", 0, W, 0, .36, 0, .06)
    # long shop windows and glazed double door
    for a, c in ((.65, 3.55), (4.05, 6.9)):
        f.rect("Frame", a - .08, c + .08, .62, 2.72, 0, .07)
        f.rect("ShopGlass", a, c, .76, 2.58, 0, .10)
        f.rect("Frame", (a + c) / 2 - .04, (a + c) / 2 + .04, .76, 2.58, 0, .13)
    f.rect("Frame", 7.35, 9.25, .05, 2.7, 0, .08)
    f.rect("DarkFrame", 7.47, 9.13, .10, 2.6, 0, .11)
    f.rect("Glass", 7.6, 8.24, 1.05, 2.35, 0, .14)
    f.rect("Glass", 8.36, 9.0, 1.05, 2.35, 0, .14)
    # orange Call Out signs
    for a, c in ((1.0, 3.2), (4.4, 6.6)):
        f.rect("OrangeSign", a, c, 1.5, 2.5, 0, .13)
        text(f, (a + c) / 2, 1.62, .34, "CALL OUT", "White", .17, c - a - .25)
        text(f, (a + c) / 2, 2.06, .24, "LOCKSMITHS", "White", .17, c - a - .4)
    f.rect("OrangeSign", 9.45, 10.75, 1.3, 2.55, 0, .12)
    text(f, 10.1, 1.55, .25, "CALL", "White", .16, 1.05)
    text(f, 10.1, 1.95, .25, "OUT", "White", .16, 1.05)
    # right-hand solid wall bay and rear yard
    f.rect("White", 10.95, W - .2, .36, 3.15, 0, .04)
    f.win(11.9, .8, 1.2, 2.35, frame="Frame", glass="Glass", v=1, sill=None)
    f.block("Grey", 0, W, m, D - .3, 0, .04)
    bk = f.back(0, W, m)
    bk.rect("DarkFrame", 1.0, 3.0, 0, 2.4, 0, .08)
    bk.win(W * .55, 1.4, 1.3, 2.5, frame="Frame", glass="Glass", v=2, sill=None)
    f.block("Red", .2, W - .2, -.3, -.1, 0, .65)


FUN[1693] = b1693

# ------------------------------------------------------------------ 1694-1701 Ongar Road cottages
H(1694, 6, mat="Plaster", L="gable", R="gable", eaves=5.5, rise=2.55, rmat="Slate", up_w=(.28, .72), ww=1.0,
  style=CASE, gw=(.68,), gww=1.3, dr=.2, po="slab", dm="Black", stacks=((.86, .5),), main=9.0)
H(1695, 2, mat="Plaster", L="gable", R="join", eaves=5.4, rise=2.5, rmat="Slate", up_w=(.28, .72), ww=.9,
  style=CASE, gw=(.68,), gww=1.2, dr=.2, po="slab", dm="Black", stacks=((1, .5),), main=8.2)
H(1696, 2, mat="White", L="join", R="join", eaves=5.35, rise=2.4, rmat="Slate", up_w=(.32, .7), ww=.62,
  style=CASE, gw=(.68,), gww=1.1, dr=.22, po="arch", dm="Black", stacks=((0, .5),), main=8.1)
H(1697, 2, mat="Red", L="join", R="join", eaves=5.35, rise=2.4, rmat="Slate", up_w=(.32, .7), ww=.62,
  style=CASE, gw=(.68,), gww=1.1, dr=.78, po=None, dm="Dark", stacks=((1, .5),), main=8.1)
H(1698, 2, mat="Stock", L="join", R="join", eaves=5.35, rise=2.4, rmat="Slate", up_w=(.32, .7), ww=.62,
  style=CASE, gw=(.68,), gww=1.1, dr=.22, po="slab", dm="Green", stacks=((0, .5),), main=8.1)
H(1699, 2, mat="Plaster", L="join", R="join", eaves=5.35, rise=2.4, rmat="Slate", up_w=(.32, .7), ww=.62,
  style=CASE, gw=(.68,), gww=1.1, dr=.78, po=None, dm="Maroon", stacks=((1, .5),), main=8.1)
H(1700, 0, mat="Red", L="join", R="join", eaves=5.35, rise=2.4, rmat="Slate", up_w=(.32, .7), ww=.62,
  style=CASE, gw=(.68,), gww=1.1, dr=.22, po="slab", dm="Black", stacks=((0, .5),), main=8.1)
H(1701, 0, mat="Cream", L="join", R="gable", eaves=5.4, rise=2.5, rmat="Slate", up_w=(.32, .7), ww=.62,
  style=CASE, gw=(.68,), gww=1.1, dr=.78, po="arch", dm="Black", stacks=((1, .5),), main=8.1)


# ------------------------------------------------------------------ 574 Endways Court
def b574(b):
    f = E(b, 2); W = f.len; D = depth(f, b)
    m = min(11.0, D - 2.0)
    f.mass("Brown", None, None, None, m, 5.65)
    roof(f, 0, W, 0, m, 5.65, 8.15, "Slate", "Brown", hl=1, hr=1, ol=.24, orr=.24, ov=.35)
    # a cream rendered section at the right-hand end
    f.rect("Plaster", W - 7.0, W - .15, 0, 5.6, 0, .07)
    nd = 4
    u = W / nd
    for j in range(nd):
        a = j * u
        dx = a + (1.15 if j % 2 == 0 else u - 1.15)
        door(f, dx, "White" if j % 2 == 0 else "Dark", .95)
        porch(f, dx, "slab", "Slate", w=1.45, z=2.35, d=.55)
        for s in (a + u * .76, a + u * .5):
            if abs(s - dx) > 1.4:
                f.win(s, 1.05, .85, 2.2, frame="Frame", glass="Glass", v=1, h=0, sill="Stone")
        for s in (a + u * .28, a + u * .72):
            f.win(s, 1.1, 3.6, 4.95, frame="Frame", glass="Glass", v=1, h=0, sill="Stone")
    for j in (1, 2, 3):
        f.stack(j * u, m * .5, 6.2, 8.85, "Brown", .72, 1.15)
    # front path/drive and low boundary wall
    f.block("Grey", .2, W - .2, .15, D - .4, 0, .04)
    f.block("Red", .2, W - .2, -.3, -.1, 0, .6)
    bk = f.back(0, W, m)
    bk.row(1, W - 1, 5, 1.2, 3.6, 4.9, frame="Frame", glass="Glass", v=1, sill="Stone")


FUN[574] = b574


# ------------------------------------------------------------------ 770 Pinney Talfourd Solicitors
def b770(b):
    f = E(b, 2); W = f.len; D = depth(f, b)
    m = min(11.0, D - 2.0)
    f.mass("Ivory", None, None, None, m, 3.1)
    f.mass("LightGrey", None, None, None, m, 7.8, 3.1)
    f.rect("Frame", 0, W, 7.35, 8.1, 0, .22)
    # flat roof plant, rooflights and parapet
    for s in (4, 11, 18, 25, 32, 39):
        f.block("Skylight", s, s + 3.0, 2.5, 5.0, 8.12, 8.32)
    for s in (7, 21, 34):
        f.block("Clad", s, s + 2.6, 7.0, 9.6, 8.1, 9.15)
    f.block("Frame", 2, 44, 0, .25, 8.12, 8.55)
    # ground floor glazed bays and first-floor ribbon windows
    for a, c in ((1.0, 13.5), (15.0, 29.0), (30.5, 44.5)):
        f.rect("Frame", a, c, .75, 2.9, 0, .10)
        f.rect("BlueGlass", a + .12, c - .12, .88, 2.76, 0, .13)
        n = max(2, round((c - a) / 2.6))
        for i in range(n + 1):
            x = a + .12 + (c - a - .24) * i / n
            f.rect("Frame", x - .06, x + .06, .88, 2.76, 0, .16)
        f.rect("Clad", a - .15, c + .15, 2.9, 3.35, 0, .18)
        f.rect("Frame", a, c, 4.4, 6.35, 0, .10)
        f.rect("Glass", a + .14, c - .14, 4.55, 6.2, 0, .13)
        for i in range(1, n):
            x = a + .14 + (c - a - .28) * i / n
            f.rect("Frame", x - .06, x + .06, 4.55, 6.2, 0, .16)
    # entrance bay, glazed door and canopy with name
    f.rect("Frame", 15.0, 19.0, .05, 2.65, 0, .14)
    f.rect("BlueGlass", 15.2, 16.9, .15, 2.5, 0, .17)
    f.rect("ShopGlass", 17.05, 18.8, .15, 2.5, 0, .17)
    f.rect("Frame", 16.9, 17.05, .1, 2.6, 0, .2)
    f.rect("Navy", 14.4, 29.6, 3.1, 3.62, 0, 1.15)
    f.rect("Frame", 14.4, 29.6, 3.62, 3.76, 0, 1.22)
    text(f, 22.0, 3.2, .36, "PINNEY TALFOURD", "White", .9, 13.5)
    # car park strip and low rail
    f.block("Grey", .3, W - .3, .15, D - .5, 0, .04)
    f.block("Red", .2, W - .2, -.3, -.1, 0, .58)


FUN[770] = b770


# ------------------------------------------------------------------ 771 long flat-roofed commercial building
def b771(b):
    f = E(b, 3); W = f.len; D = depth(f, b)
    m = min(15.2, D - .9)
    f.mass("LightGrey", None, None, None, m, 8.0)
    f.rect("Frame", 0, W, 7.55, 8.25, 0, .22)
    f.rect("Clad", 0, W, 0, .8, 0, .12)
    # industrial window rows on the long frontage
    for a, c in ((1.0, 40.5),):
        # upper row
        f.rect("Frame", a, c, 4.4, 6.35, 0, .10)
        f.rect("Glass", a + .1, c - .1, 4.55, 6.2, 0, .13)
        n = 14
        for i in range(n + 1):
            x = a + .1 + (c - a - .2) * i / n
            f.rect("Frame", x - .07, x + .07, 4.55, 6.2, 0, .17)
        # ground row with loading doors
        for i in range(n):
            x0 = a + (c - a) * i / n + .08; x1 = a + (c - a) * (i + 1) / n - .08
            if i in (2, 8, 12):
                f.rect("DarkFrame", x0, x1, 0, 2.95, 0, .12)
                f.rect("Clad", x0 + .1, x1 - .1, 0, 2.82, 0, .15)
                for yy in (.55, 1.15, 1.75, 2.35):
                    f.rect("Dark", x0 + .1, x1 - .1, yy, yy + .05, 0, .17)
            else:
                f.rect("Frame", x0, x1, .85, 2.85, 0, .09)
                f.rect("Glass", x0 + .08, x1 - .08, .97, 2.73, 0, .12)
                f.rect("Frame", (x0 + x1) / 2 - .04, (x0 + x1) / 2 + .04, .97, 2.73, 0, .15)
    # rows of roof lights on the flat roof
    for k in (2.2, 8.6):
        for i in range(10):
            s = 1.4 + i * 4.1
            f.block("Skylight", s, s + 2.3, k, k + 3.4, 8.02, 8.23)
    for s in (5, 17, 29, 38):
        f.block("Clad", s, s + 1.8, 5.7, 7.6, 8.0, 8.9)
    # rear wall windows
    bk = f.back(0, W, m)
    bk.row(1.0, W - 1.0, 8, 2.1, 4.55, 6.2, frame="Frame", glass="Glass", v=2, sill="Stone")
    bk.row(1.0, W - 1.0, 8, 1.8, .9, 2.6, frame="Frame", glass="Glass", v=2, sill=None)
    # dark boundary hoarding seen along the pavement in Street View
    g = Front(b, f.q(0, -1.0), f.q(W, -1.0))
    g.rect("Dark", 0, W, 0, 2.05, 0, .12)
    for i in range(0, 12):
        x = W * i / 11
        g.rect("DarkFrame", max(0, x - .12), min(W, x + .12), 0, 2.15, 0, .18)
    f.block("Grey", 0, W, m, D - .3, 0, .04)


FUN[771] = b771


# ------------------------------------------------------------------ 769 Ongar Road Fish Bar
def b769(b):
    f = E(b, 4); W = f.len; D = depth(f, b)
    m = min(10.2, D - 1.2)
    f.mass("White", None, None, None, m, 5.85)
    roof(f, 0, W, 0, m, 5.85, 8.25, "Slate", "White", hl=1, hr=0, ol=.2, orr=.05, ov=.32)
    # ground floor fish bar shopfront (dark navy fascia, white-framed windows, dark door)
    s0, s1 = .35, W - .25
    f.rect("Navy", s0, s1, 2.5, 3.42, 0, .2)
    f.rect("Frame", s0, s1, 3.42, 3.54, 0, .24)
    f.rect("Dark", s0, s0 + .22, 0, 3.42, 0, .18)
    f.rect("Dark", s1 - .22, s1, 0, 3.42, 0, .18)
    win_end = s1 - 3.45
    f.rect("Frame", s0 + .22, win_end, .45, 2.5, 0, .14)
    f.rect("ShopGlass", s0 + .36, win_end - .12, .58, 2.36, 0, .17)
    for x in (s0 + 2.1, s0 + 3.75, s0 + 5.4):
        f.rect("Frame", x - .07, x + .07, .58, 2.36, 0, .20)
    f.rect("Frame", s0 + .36, win_end - .12, 1.55, 1.68, 0, .19)
    # blue menu posters on the lower glass
    for x, mat in ((s0 + 1.0, "BlueSign"), (s0 + 2.7, "Yellow"), (s0 + 4.4, "BlueSign")):
        f.rect(mat, x - .45, x + .45, .72, 1.42, 0, .21)
    # entrance door with glass panel
    f.rect("Frame", win_end + .05, s1 - .22, .05, 2.5, 0, .16)
    f.rect("Dark", win_end + .16, s1 - .33, .12, 2.4, 0, .19)
    f.rect("Glass", win_end + .28, s1 - .45, 1.0, 2.25, 0, .22)
    f.rect("Frame", win_end + .28, s1 - .45, 1.55, 1.67, 0, .24)
    # shop name on the fascia and a projecting FISH BAR sign
    text(f, (s0 + s1) / 2 - .1, 2.72, .46, "Ongar Road Fish Bar", "White", .38, min(8.6, W - 2.0))
    text(f, (s0 + s1) / 2 - .1, 3.12, .22, "FULLY LICENSED RESTAURANT & TAKE AWAY", "Frame", .38, 7.4)
    f.rect("White", s0 + .45, s0 + 1.25, 3.55, 4.75, 0, .72)
    text(f, s0 + .85, 3.78, .2, "FISH", "BlueSign", .74, .7)
    text(f, s0 + .85, 4.15, .2, "BAR", "BlueSign", .74, .7)
    # first-floor painted white brick and sash windows
    f.rect("Plaster", 0, W, 3.5, 5.8, 0, .05)
    for sc in (1.7, 6.4, 10.7):
        f.win(sc, 1.05, 3.75, 5.15, frame="Frame", glass="Glass", v=1, h=1, sill="Stone")
    f.stack(3.1, m * .5, 6.4, 8.9, "Red", .7, 1.15)
    # yard / service strip behind and side wall
    f.block("Grey", 0, W, m, D - .4, 0, .04)
    f.win(W * .5, .8, 3.6, 4.9, frame="Frame", glass="Glass", v=1, sill="Stone")
    bk = f.back(0, W, m)
    bk.win(W * .4, 1.2, 1.1, 2.4, frame="Frame", glass="Glass", v=1, sill="Frame")
    bk.win(W * .4, 1.2, 3.6, 4.9, frame="Frame", glass="Glass", v=1, sill="Frame")
    f.rect("DarkFrame", 1.5, 3.3, 0, 2.35, 0, .08)


FUN[769] = b769


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else list(FUN)
    info, bad = {}, []
    lon0, lat0 = .2962, 51.6275
    for pid in ids:
        if pid not in FUN:
            print("no fun", pid); continue
        try:
            b = B(pid); FUN[pid](b); b.prune()
            print(pid, end=" ")
            ob = b.finish("og3_%d" % pid, "OG3_", b.anchor, cleanup=())
            me = ob.data; me.calc_loop_triangles(); v = [q.co for q in me.vertices]
            info[pid] = {"triangles": len(me.loop_triangles), "height": round(max(q.z for q in v), 1),
                         "min_z": round(min(q.z for q in v), 3)}
            bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, ob.name + ".glb"), export_format="GLB", use_selection=True,
                                      export_yup=True, export_apply=True, export_cameras=False, export_lights=False, export_animations=False)
            lo, la = PLOTS[pid]["c"]
            ob.location = ((lo - lon0) * 111320 * math.cos(math.radians(lat0)), (la - lat0) * 110540, 0)
        except Exception:
            import traceback; traceback.print_exc(); bad.append(pid)
    print("INFO", info)
    print("BAD", bad)
