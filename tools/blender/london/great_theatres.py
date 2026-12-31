"""The great London playhouses that can be entered: the Royal Opera House, the National Theatre,
Shakespeare's Globe and Theatre Royal Drury Lane. Each GLB carries the detailed exterior on its
real tile plot and a *Interior cutaway node with glowing Enter/Exit doorways, compressed with
gltf-transform meshopt only (never optimize, which drops the node and door materials).

Designs follow the latest street-level pictures (Mapillary street view coverage of London, viewed
December 2026, reference only) and open photographs of the buildings; details and guesses:
docs/build/theatres.md and docs/build/london.md.

Usage: blender --background --python tools/blender/london/great_theatres.py -- <raw folder> [names...]
Then compress each raw lo_<name>.glb with gltf-transform meshopt into public/models.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "interiors"), os.path.join(HERE, "..", "bratislava")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from int_core import M  # noqa: E402
from london_kit import GLOW, House, axes, base, load_plots, plot_shape, poly_of, rgb  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
WALK_GLOW = {**GLOW, "EnterGlass": 0.85, "EnterGlow": 1.0, "ExitGlass": 0.85, "ExitGlow": 1.0, "Warm": 0.9,
             "Letters": 0.25, "Marquee": 0.18, "Gold": 0.06, "Lamp": 0.0}


# ============================================================================== shared interior kit
def mats(cols):
    out = {}
    for k, v in cols.items():
        if isinstance(v, str):
            out[k] = (*rgb(v, 0.82, 0.0), 0)
        elif len(v) == 4:
            out[k] = (*rgb(v[0], v[1], v[2]), v[3])
        else:
            out[k] = (*rgb(v[0], v[1], v[2]), 0)
    out.update({"EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "EnterGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0),
                "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "ExitGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0)})
    return out


def sbox(b, mat, x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    b.solid(mat, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], True)


def prism(b, mat, pts, z0, z1, bottom=False, top=True):
    n = len(pts)
    v = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if top:
        fs.append(tuple(range(n, 2 * n)))
    if bottom:
        fs.append(tuple(range(n - 1, -1, -1)))
    b.solid(mat, v, fs, True)


def disc(b, mat, cx, cy, z, r, n=20, down=False):
    """A flat coloured disc (ceiling painting or light) at height z."""
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    vs = [(cx, cy, z)] + [(x, y, z) for x, y in pts]
    fs = [(0, 1 + (k + 1) % n, 1 + k) if down else (0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    b.solid(mat, vs, fs, False)


def ring_face(b, mat, cx, cy, z, r0, r1, n=24, down=True):
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = [(cx + r0 * math.cos(t0), cy + r0 * math.sin(t0), z), (cx + r1 * math.cos(t0), cy + r1 * math.sin(t0), z),
             (cx + r1 * math.cos(t1), cy + r1 * math.sin(t1), z), (cx + r0 * math.cos(t1), cy + r0 * math.sin(t1), z)]
        b.quad(mat, p)


def bench_x(b, x0, x1, y, z=0.0, face=1, mat="Seat", back="SeatDk", depth=0.52, arms=4):
    """A bench of seats along x; face=+1 looks toward +y."""
    sbox(b, mat, x0, x1, y, y + depth, z + 0.36, z + 0.50)
    yb0, yb1 = (y + depth - 0.11, y + depth) if face > 0 else (y, y + 0.11)
    sbox(b, back, x0, x1, yb0, yb1, z + 0.50, z + 1.0)
    for i in range(arms + 1):
        xx = x0 + (x1 - x0) * i / max(1, arms)
        sbox(b, back, xx - 0.04, xx + 0.04, y, y + depth, z + 0.38, z + 0.70)


def bench_y(b, y0, y1, x, z=0.0, face=1, mat="Seat", back="SeatDk", depth=0.52, arms=4):
    """A bench of seats along y; face=+1 looks toward +x."""
    sbox(b, mat, x, x + depth, y0, y1, z + 0.36, z + 0.50)
    xb0, xb1 = (x, x + 0.11) if face > 0 else (x + depth - 0.11, x + depth)
    sbox(b, back, xb0, xb1, y0, y1, z + 0.50, z + 1.0)
    for i in range(arms + 1):
        yy = y0 + (y1 - y0) * i / max(1, arms)
        sbox(b, back, x, x + depth, yy - 0.04, yy + 0.04, z + 0.38, z + 0.70)


def column(b, mat, x, y, r0, z0, z1, r1=None, n=12):
    b.cyl(mat, x, y, r0, z0, z1, r1 if r1 is not None else r0, n=n)


def person(b, x, y, z=0.0, high=1.72, skin="Skin", shirt="Dress", trousers="Dark", hair="Hair", coat=None):
    k = high / 1.72
    sbox(b, trousers, x - 0.19 * k, x - 0.02 * k, y - 0.11 * k, y + 0.11 * k, z, z + 0.84 * k)
    sbox(b, trousers, x + 0.02 * k, x + 0.19 * k, y - 0.11 * k, y + 0.11 * k, z, z + 0.84 * k)
    sbox(b, coat or shirt, x - 0.25 * k, x + 0.25 * k, y - 0.14 * k, y + 0.14 * k, z + 0.84 * k, z + 1.42 * k)
    sbox(b, coat or shirt, x - 0.34 * k, x - 0.25 * k, y - 0.12 * k, y + 0.12 * k, z + 0.86 * k, z + 1.36 * k)
    sbox(b, coat or shirt, x + 0.25 * k, x + 0.34 * k, y - 0.12 * k, y + 0.12 * k, z + 0.86 * k, z + 1.36 * k)
    sbox(b, skin, x - 0.11 * k, x + 0.11 * k, y - 0.11 * k, y + 0.11 * k, z + 1.42 * k, z + 1.50 * k)
    sbox(b, skin, x - 0.12 * k, x + 0.12 * k, y - 0.12 * k, y + 0.12 * k, z + 1.50 * k, z + 1.70 * k)
    sbox(b, hair, x - 0.13 * k, x + 0.13 * k, y - 0.13 * k, y + 0.13 * k, z + 1.66 * k, z + 1.74 * k)
    sbox(b, hair, x - 0.13 * k, x + 0.13 * k, y + 0.08 * k, y + 0.13 * k, z + 1.5 * k, z + 1.68 * k)


def chair_x(b, x, y, z=0.0, face=1):
    b.box("Wood", x - 0.24, x + 0.24, y, y + 0.46, z + 0.42, z + 0.48)
    yb = y + 0.42 if face > 0 else y
    b.box("Wood", x - 0.24, x + 0.24, yb, yb + 0.05, z + 0.48, z + 0.94)


def proscenium(b, P, W, y_wall, half_open, spring, rise, z_ceil, th=0.6, stage_z=1.15, curtain=True, gold="Gold"):
    P = {"Wall": "Wall", "Wall2": "Wall2", "Art": "Art", "Curtain": "Curtain", "CurtainDk": "CurtainDk"}
    """The stage wall with a true arched opening, gilded columns, arch band, keystone and curtains."""
    def zb(x):
        return spring + rise * math.sqrt(max(0.0, 1 - (x / half_open) ** 2))
    # solid side piers
    for sgn in (-1, 1):
        x0, x1 = (half_open, W) if sgn > 0 else (-W, -half_open)
        sbox(b, P["Wall"], x0, x1, y_wall, y_wall + th, stage_z - 0.3, z_ceil)
        # panel moulding on the auditorium face
        sbox(b, P.get("Wall2", P["Wall"]), x0 + 0.45, x1 - 0.45, y_wall - 0.07, y_wall, 2.6, spring - 1.1)
        # gilded engaged column on a base and pedestal
        cx = sgn * (half_open + 0.62)
        sbox(b, gold, cx - 0.42, cx + 0.42, y_wall - 0.58, y_wall, stage_z - 0.2, stage_z + 0.55)
        bx0, bx1 = (cx - 0.34, cx + 0.34)
        column(b, gold, cx, y_wall - 0.28, 0.26, stage_z + 0.55, spring - 0.25, n=12)
        sbox(b, gold, cx - 0.4, cx + 0.4, y_wall - 0.6, y_wall, spring - 0.25, spring + 0.05)
    # arched spandrel above the opening
    n = 16
    for i in range(n):
        xa = -half_open + 2 * half_open * i / n
        xb = -half_open + 2 * half_open * (i + 1) / n
        za, zbv = zb(xa), zb(xb)
        front = [(xa, y_wall, za), (xb, y_wall, zbv), (xb, y_wall, z_ceil), (xa, y_wall, z_ceil)]
        back = [(xb, y_wall + th, zbv), (xa, y_wall + th, za), (xa, y_wall + th, z_ceil), (xb, y_wall + th, z_ceil)]
        b.quad(P["Wall"], front)
        b.quad(P["Wall"], back)
        b.quad(P.get("Wall2", P["Wall"]), [(xa, y_wall, za), (xb, y_wall, zbv), (xb, y_wall + th, zbv), (xa, y_wall + th, za)])
        b.quad(gold, [(xa, y_wall - 0.06, za), (xb, y_wall - 0.06, zbv), (xb, y_wall - 0.06, zbv + 0.4), (xa, y_wall - 0.06, za + 0.4)])
        b.quad(gold, [(xb, y_wall + th + 0.04, zbv), (xa, y_wall + th + 0.04, za), (xa, y_wall + th + 0.04, za + 0.4), (xb, y_wall + th + 0.04, zbv + 0.4)])
    # keystone and painted panel above
    sbox(b, gold, -0.28, 0.28, y_wall - 0.12, y_wall + th + 0.06, spring + rise - 0.3, spring + rise + 0.55)
    sbox(b, gold, -0.5, 0.5, y_wall - 0.16, y_wall + th + 0.08, spring + rise - 0.42, spring + rise - 0.28)
    if z_ceil - (spring + rise) > 1.6:
        sbox(b, P.get("Art", "Art"), -half_open * 0.55, half_open * 0.55, y_wall - 0.08, y_wall, spring + rise + 0.9, z_ceil - 1.2)
        sbox(b, gold, -half_open * 0.55 - 0.18, half_open * 0.55 + 0.18, y_wall - 0.12, y_wall, spring + rise + 0.72, spring + rise + 0.9)
        sbox(b, gold, -half_open * 0.55 - 0.18, half_open * 0.55 + 0.18, y_wall - 0.12, y_wall, z_ceil - 1.2, z_ceil - 1.02)
    if curtain:
        # velvet drapes gathered at both sides, with deep folds, and a swagged valance
        for sgn in (-1, 1):
            for j in range(6):
                w = 0.34
                x_in = sgn * (half_open - 0.1 - j * 0.36)
                x0, x1 = sorted((x_in - w / 2, x_in + w / 2))
                mat = P["Curtain"] if j % 2 == 0 else P["CurtainDk"]
                top = spring + rise * 0.86 - j * 0.12
                sbox(b, mat, x0, x1, y_wall + 0.18, y_wall + 0.42, stage_z + 0.02, top)
        sbox(b, P["Curtain"], -half_open + 0.1, half_open - 0.1, y_wall + 0.16, y_wall + 0.4, spring + rise - 0.85, spring + rise - 0.05)
        sbox(b, gold, -half_open + 0.1, half_open - 0.1, y_wall + 0.13, y_wall + 0.17, spring + rise - 0.95, spring + rise - 0.82)
    # footlights along the stage edge
    for i in range(9):
        x = -half_open + 0.7 + (2 * half_open - 1.4) * i / 8
        sbox(b, "Lamp", x - 0.16, x + 0.16, y_wall - 0.12, y_wall + 0.1, stage_z, stage_z + 0.1)


def chandelier(b, cx, cy, z_top, z_bot, mat_gold="Gold", mat_crystal="Crystal", tiers=3, scale=1.0):
    sbox(b, mat_gold, cx - 0.04, cx + 0.04, cy - 0.04, cy + 0.04, z_bot + 1.2 * scale, z_top)
    zs = z_bot
    for k in range(tiers):
        r = (1.35 - 0.25 * k) * scale
        h = 0.34 * scale
        z = zs + k * 0.78 * scale
        column(b, mat_crystal if k % 2 else mat_gold, cx, cy, r * 0.72, z, z + h, r, n=14)
        ring_face(b, mat_crystal if k % 2 else mat_gold, cx, cy, z + h + 0.01, r * 0.45, r, n=18, down=False)
        column(b, mat_gold, cx, cy, r * 0.3, z - 0.22 * scale, z, r * 0.72, n=12)
    # drops around the widest ring
    for k in range(12):
        t = 2 * math.pi * k / 12
        x = cx + 1.25 * scale * math.cos(t)
        y = cy + 1.25 * scale * math.sin(t)
        sbox(b, mat_crystal, x - 0.05, x + 0.05, y - 0.05, y + 0.05, zs - 0.32 * scale, zs + 0.2 * scale)


def exit_sign(b, x, y, z, w=0.9):
    sbox(b, "ExitGlow", x - w / 2, x + w / 2, y - 0.04, y + 0.04, z, z + 0.28)
    sbox(b, "Dark", x - w / 2 - 0.05, x + w / 2 + 0.05, y - 0.02, y + 0.02, z - 0.05, z)


# ============================================================================== ROYAL OPERA HOUSE
ROH_COLS = dict(
    Wall="e9e1d0", Wall2="d4c8b1", Trim="f7f2e6", Frame="fbf8f0", Stone="d8cebb", StoneDk="b6aa92", Plinth="858073",
    Frieze="d9d0bd", Gold="d2a648", Letters="f3d47c", Slate="545d63", Lead="6b767c", Roof="7a8184", Vent="a7aaa8",
    Metal="9aa1a3", Glass="34566a", GlassDk="243d4c", GlassBlue="7097ab", Bronze="544736", Dark="25292d", Board="2e3a42",
    Marquee="2e3a42", Warm="ffe2a8", Brick="9a5c48", BrickDk="7b4737", Copper="6fa08a", White="f4f1e8",
    Iron="3b4145", Green="4c8151", Leaf="4f7c49", LeafLt="679a58", Wood="8e6e4f", WoodDk="5d4632",
    EnterGlass="4ab0ff", EnterGlow="ffd070", Red="a5282d", BannerR="b4493c", BannerY="d7b451", BannerB="3d6f8f")
ROH_INT = dict(
    Floor=("d8cbb2", 0.35, 0.05), FloorDk=("6c665e", 0.3, 0.1), Carpet=("8c1f26", 0.9, 0.0), Aisle=("6f1820", 0.9, 0.0),
    Stage=("7c5a38", 0.55, 0.05), StageDk=("4b3420", 0.6, 0.0), Wall=("efe2c3", 0.7, 0.0), Wall2=("d8c59d", 0.65, 0.0),
    Ceil=("3a3836", 0.8, 0.0), Gold=("d7a948", 0.3, 0.82), GoldLt=("f0cd78", 0.3, 0.7, 0.22),
    Balcony=("8c1d27", 0.9, 0.0), BalconyDk=("64121a", 0.9, 0.0), Seat=("a2232d", 0.9, 0.0), SeatDk=("68131b", 0.9, 0.0),
    Curtain=("a31f2b", 0.9, 0.0), CurtainDk=("6b1119", 0.9, 0.0), Wood=("8a6239", 0.6, 0.0), WoodDk=("583b24", 0.65, 0.0),
    Sky=("6f97c4", 0.6, 0.0, 0.12), Sky2=("e6d4a4", 0.6, 0.0), Crystal=("fff2cf", 0.2, 0.0, 1.1),
    Lamp=("ffe1a8", 0.4, 0.0, 0.95), Mirror=("9fc0d4", 0.15, 0.2, 0.2), Trim=("d9cdb6", 0.5, 0.0), Dark=("2a2621", 0.7, 0.0),
    Art=("b5573c", 0.7, 0.0), Art2=("2f5d78", 0.7, 0.0), Art3=("d9b24a", 0.7, 0.0), Skin=("d8ad8a", 0.8, 0.0),
    Dress=("3d4d66", 0.8, 0.0), Dress2=("7a2f3a", 0.8, 0.0), Hair=("3a2a20", 0.9, 0.0), Leaf=("3f7c4c", 0.8, 0.0),
    Pot=("5d5f62", 0.5, 0.2), Glass=("9dc3d3", 0.15, 0.05, 0.25))


def roh_site():
    s = plot_shape(2126346)
    return s, poly_of(s, 0.25)


def roh_exterior(h, p):
    """The Royal Opera House from Covent Garden: the Portland-stone arcaded terrace with its
    carved frieze and balustrade, the tall glass-and-iron Paul Hamlyn Hall (Floral Hall) rising
    behind the roof, the modern glazed Bow Street entrance, and the brick chimney stacks."""
    z = 17.2
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # stone base, frieze, cornice, arcade and windows on every elevation
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.85, 0.1)
        h.pane("StoneDk", w, 0, w.len, 0.85, 1.0, 0.07)
        # arcaded ground and mezzanine storeys: broad stone piers carrying big arches
        n = max(1, int((w.len - 1.2) / 4.6))
        sc = w.len / 2
        for i in range(n):
            s = (i + 0.5) * w.len / n
            a = w.len * i / n
            wide_bay = w.len / n
            half = min(1.75, wide_bay * 0.36)
            # stone surround and dark recessed arched opening
            arc = [(s - half - 0.3, 1.0), (s + half + 0.3, 1.0)] + House.arc(s, half + 0.3, 6.6, half + 0.3, "round", 8)
            h.shape("StoneDk", w, arc, 0.08)
            inner = [(s - half, 1.15), (s + half, 1.15)] + House.arc(s, half, 6.6, half, "round", 8)
            h.shape("Dark" if (i % 3) else "GlassDk", w, inner, 0.11)
            # glazed shopfront and warm light inside the arch
            h.pane("Bronze", w, s - half + 0.22, s + half - 0.22, 1.4, 6.2, 0.14)
            h.pane("GlassDk" if (i + int(w.len)) % 2 else "Warm", w, s - half + 0.36, s + half - 0.36, 1.55, 5.9, 0.17)
            h.pane("Bronze", w, s - 0.05, s + 0.05, 1.55, 5.9, 0.2)
            h.pane("Bronze", w, s - half + 0.36, s + half - 0.36, 3.6, 3.72, 0.2)
            h.pane("Stone", w, s - 0.22, s + 0.22, 7.9, 8.55, 0.16)
            # stone pier between the bays
            if i > 0:
                h.pane("Stone", w, a - 0.48, a + 0.48, 1.0, 9.0, 0.22)
        # storey band over the arcade and the frieze with the house's name
        h.pane("Trim", w, 0, w.len, 9.0, 9.35, 0.28)
        for ss in (0.3, w.len - 0.3):
            h.pane("Stone", w, max(0, ss - 0.5), min(w.len, ss + 0.5), 1.0, z - 0.9, 0.26)
        # upper storey: square windows with stone surrounds between pilasters
        zf = 9.8
        floors = 0
        while zf + 2.4 < z - 1.3 and floors < 2:
            nb = max(1, int((w.len - 1.2) / 3.5))
            for i in range(nb):
                s = (i + 0.5) * w.len / nb
                if s < 1.0 or s > w.len - 1.0:
                    continue
                h.pane("Trim", w, s - 0.95, s + 0.95, zf - 0.25, zf + 2.3, 0.07)
                h.pane("StoneDk", w, s - 1.1, s + 1.1, zf + 2.28, zf + 2.48, 0.16)
                h.pane("Frame", w, s - 0.72, s + 0.72, zf, zf + 2.1, 0.1)
                h.pane("GlassDk" if (i + floors) % 3 == 0 else "Glass", w, s - 0.62, s + 0.62, zf + 0.1, zf + 2.0, 0.13)
                h.pane("Frame", w, s - 0.04, s + 0.04, zf + 0.1, zf + 2.0, 0.16)
                h.pane("Frame", w, s - 0.62, s + 0.62, zf + 1.02, zf + 1.1, 0.16)
            zf += 3.35
            floors += 1
        npil = max(2, round(w.len / 5.6))
        for i in range(npil + 1):
            s = min(max(0.35, w.len * i / npil), w.len - 0.35)
            h.pane("Stone", w, s - 0.28, s + 0.28, 9.35, z - 0.95, 0.18)
        # frieze and deep cornice with balustraded parapet
        h.pane("Frieze", w, 0, w.len, z - 1.55, z - 0.95, 0.15)
        h.pane("Stone", w, 0, w.len, z - 0.95, z - 0.62, 0.32)
        h.pane("Trim", w, 0, w.len, z - 0.62, z - 0.36, 0.48)
        h.pane("StoneDk", w, 0, w.len, z - 0.36, z - 0.18, 0.26)
        nb_ = max(3, int(w.len / 1.35))
        for i in range(nb_):
            s = 0.5 + (w.len - 1.0) * i / max(1, nb_ - 1)
            h.pane("Trim", w, s - 0.12, s + 0.12, z - 0.18, z + 0.62, 0.24)
        h.pane("Stone", w, 0.3, w.len - 0.3, z + 0.56, z + 0.8, 0.26)
    # carved name on the frieze of the long elevations
    for w in sorted(walls, key=lambda q: -q.len)[:2]:
        if w.len > 18:
            h.pane("Frieze", w, 0.8, w.len - 0.8, 15.78, 16.22, 0.19)
            h.text(w, w.len / 2, 15.86, 0.5, "ROYAL OPERA HOUSE", "Letters", 0.23, most=w.len - 3.0)
    # ---- the main front: Covent Garden arcade, portico entablature and the glowing entrance
    w, sc = main, main.len / 2
    h.pane("Stone", w, 0, w.len, 9.0, 9.6, 0.5)
    # projecting stone arcade piers and entablature along the front
    npier = max(4, int(w.len / 4.8))
    for i in range(npier + 1):
        s = min(max(0.55, 0.55 + (w.len - 1.1) * i / npier), w.len - 0.55)
        if abs(s - sc) < 1.3:
            continue
        h.pane("Stone", w, s - 0.46, s + 0.46, 0.0, 8.6, 1.55)
        h.pane("Trim", w, s - 0.6, s + 0.6, 0.0, 0.55, 1.62)
        h.pane("Trim", w, s - 0.58, s + 0.58, 7.95, 8.4, 1.62)
    w.slab("Stone", [(0.1, 8.55), (w.len - 0.1, 8.55), (w.len - 0.1, 9.15), (0.1, 9.15)], 0.1, 1.9)
    w.slab("Trim", [(0.1, 9.15), (w.len - 0.1, 9.15), (w.len - 0.1, 9.45), (0.1, 9.45)], 0.1, 2.05)
    h.pane("Frieze", w, 0.5, w.len - 0.5, 14.6, 15.35, 0.18)
    if w.len > 9:
        h.text(w, sc, 14.72, 0.58, "ROYAL OPERA HOUSE", "Letters", 0.23, most=min(w.len - 2.0, 13.0))
    # the main entrance at the centre of the front: bronze screen with glowing doors
    hw = min(2.0, w.len * 0.11)
    h.pane("StoneDk", w, sc - hw - 0.55, sc + hw + 0.55, 0.0, 7.6, 0.24)
    h.pane("Bronze", w, sc - hw, sc + hw, 0.15, 7.3, 0.3)
    h.pane("EnterGlow", w, sc - hw + 0.24, sc + hw - 0.24, 0.28, 6.95, 0.34)
    h.pane("EnterGlass", w, sc - hw + 0.42, sc + hw - 0.42, 0.45, 6.75, 0.38)
    for dx in (-1.15, -0.4, 0.4, 1.15):
        if abs(dx) < hw - 0.6:
            h.pane("Bronze", w, sc + dx - 0.055, sc + dx + 0.055, 0.45, 6.75, 0.42)
    h.pane("Bronze", w, sc - hw + 0.42, sc + hw - 0.42, 3.4, 3.55, 0.42)
    h.pane("Bronze", w, sc - hw + 0.42, sc + hw - 0.42, 5.3, 5.42, 0.42)
    w.slab("Bronze", [(sc - hw - 0.5, 7.35), (sc + hw + 0.5, 7.35), (sc + hw + 0.5, 7.65), (sc - hw - 0.5, 7.65)], 0.1, 2.0)
    h.pane("Gold", w, sc - hw - 0.55, sc + hw + 0.55, 7.62, 7.74, 2.0)
    # ---- the Paul Hamlyn Hall (Floral Hall): glass and iron conservatory rising above the roof
    fl = c - u * (long * 0.1) + v * (wide * 0.06)
    z0, z1, z2 = z - 0.4, 24.6, 28.2
    HL, HW = min(24.0, long * 0.5), min(12.0, wide * 0.4)
    # stone base drum
    bx0, bx1, by0, by1 = fl.x - HL / 2, fl.x + HL / 2, fl.y - HW / 2, fl.y + HW / 2
    sbox = lambda m, a, b, c0, d, e, f: h.box(m, a, b, c0, d, e, f)
    h.box("Stone", bx0 - 0.3, bx1 + 0.3, by0 - 0.3, by1 + 0.3, z0, z0 + 1.8)
    h.box("Trim", bx0 - 0.5, bx1 + 0.5, by0 - 0.5, by1 + 0.5, z0 + 1.8, z0 + 2.15)
    # iron frame arcade: posts, big warm glazed arches, roof ribs and glazed barrel roof
    bays = max(5, int(HL / 3.2))
    for side in (0, 1):
        yy = by0 if side == 0 else by1
        for i in range(bays + 1):
            xx = bx0 + HL * i / bays
            h.box("White", xx - 0.14, xx + 0.14, yy - 0.12, yy + 0.12, z0 + 2.15, z0 + 7.0)
        for i in range(bays):
            xa, xb = bx0 + HL * i / bays + 0.2, bx0 + HL * (i + 1) / bays - 0.2
    # glazed body with white ribs and a glazed hipped roof
    h.box("GlassBlue", bx0 + 0.3, bx1 - 0.3, by0 + 0.05, by1 - 0.05, z0 + 2.15, z0 + 6.8)
    for i in range(bays + 1):
        xx = bx0 + HL * i / bays
        for yy in (by0, by1):
            h.box("White", xx - 0.1, xx + 0.1, yy - 0.1, yy + 0.1, z0 + 2.15, z0 + 7.0)
    for yy in (by0, by1):
        h.box("White", bx0, bx1, yy - 0.09, yy + 0.09, z0 + 4.5, z0 + 4.66)
        h.box("White", bx0, bx1, yy - 0.09, yy + 0.09, z0 + 6.86, z0 + 7.0)
    # glazed ridge and roof: long gabled glass hall running along u
    ridge_h = 5.4
    a0 = c - u * (long * 0.1 - HL / 2) + v * (wide * 0.06)
    def P3(along, across, z):  # point at along-u metres from fl, across-v metres, height z
        q = fl + u * along + v * across
        return (q.x, q.y, z)
    # gable ends (glass triangles)
    for sgn in (-1, 1):
        xa = bx0 - 0.3 if sgn < 0 else bx1 + 0.3
        h.face("GlassBlue", [(xa, by0 - 0.3, z0 + 7.0), (xa, by1 + 0.3, z0 + 7.0), (xa, (by0 + by1) / 2, z0 + 7.0 + ridge_h)], (-sgn, 0, 0))
        for k in range(1, 6):
            yy = by0 + (by1 - by0) * k / 6
            h.box("White", xa - 0.08, xa + 0.08, yy - 0.08, yy + 0.08, z0 + 7.0, z0 + 7.0 + ridge_h * (1 - abs(k / 6 - 0.5) * 2))
    # two glass roof slopes with white glazing bars
    for side in (-1, 1):
        ya, yb = (by0 - 0.35, (by0 + by1) / 2) if side < 0 else ((by0 + by1) / 2, by1 + 0.35)
        h.face("GlassBlue", [(bx0 - 0.3, ya, z0 + 7.0), (bx1 + 0.3, ya, z0 + 7.0), (bx1 + 0.3, yb, z0 + 7.0 + ridge_h), (bx0 - 0.3, yb, z0 + 7.0 + ridge_h)], (0, side * -1, 1))
        for i in range(bays + 1):
            xx = bx0 - 0.3 + (HL + 0.6) * i / bays
            h.box("White", xx - 0.09, xx + 0.09, min(ya, yb) - 0.09, max(ya, yb) + 0.09, z0 + 7.0 + ridge_h * 0.5, z0 + 7.0 + ridge_h * 0.5 + 0.13)
    h.box("White", bx0 - 0.4, bx1 + 0.4, (by0 + by1) / 2 - 0.14, (by0 + by1) / 2 + 0.14, z0 + 7.0 + ridge_h - 0.1, z0 + 7.0 + ridge_h + 0.16)
    # brick chimney stacks of the Opera House plant
    for k, (iu, iv) in enumerate(((0.34, -0.16), (0.4, 0.14), (-0.32, -0.2))):
        q = c + u * (long * iu) + v * (wide * iv)
        h.box("Brick", q.x - 1.2, q.x + 1.2, q.y - 1.2, q.y + 1.2, z - 0.4, z + 5.2)
        h.box("BrickDk", q.x - 1.35, q.x + 1.35, q.y - 1.35, q.y + 1.35, z + 5.0, z + 5.5)
        for dx in (-0.65, 0.0, 0.65):
            h.box("Terracotta" if False else "BrickDk", q.x + dx - 0.22, q.x + dx + 0.22, q.y - 0.22, q.y + 0.22, z + 5.5, z + 6.5)
    # roof plant and glazed lanterns
    for k, (iu, iv, l, wd, hh) in enumerate(((0.1, 0.22, 5.0, 3.0, 1.3), (-0.2, 0.24, 4.0, 2.4, 1.0), (0.26, -0.02, 3.4, 2.2, 0.9))):
        q = c + u * (long * iu) + v * (wide * iv)
        h.block("Vent", (q.x, q.y), u, l, wd, z, z + hh)
        h.block("Metal", (q.x, q.y), u, l * 0.7, wd * 0.6, z + hh, z + hh + 0.12)
    # Bow Street banners on the main wall
    for k, (mat, dx) in enumerate((("BannerR", -0.28), ("BannerY", -0.17))):
        if w.len > 14:
            x = sc + dx * w.len
            h.pane(mat, w, x - 1.0, x + 1.0, 9.9, 13.6, 0.28)
            h.pane("White", w, x - 0.65, x + 0.65, 11.2, 12.9, 0.31)
            h.pane("Board", w, x - 0.7, x + 0.7, 10.2, 10.75, 0.31)


def roh_interior(b):
    """The horseshoe auditorium: four tiers of red-and-gold balconies, stalls, orchestra pit,
    a gilded proscenium with the red velvet curtain, stage, painted ceiling and a crystal
    chandelier; entrance foyer and glowing Exit doorway at the lower left."""
    W = 12.8
    yb, yf = -13.0, 21.0
    y_wall = 11.6
    z_ceil = 19.2
    half_open, spring, rise = 6.8, 8.8, 2.6
    floor_z = 0.0
    stage_z = 1.15
    # floor (stalls carpet), stage, pit
    sbox(b, "Floor", -W, W, yb - 0.2, y_wall, -0.3, floor_z)
    sbox(b, "Carpet", -7.3, 7.3, -8.5, 8.4, floor_z, floor_z + 0.03)
    sbox(b, "Aisle", -0.55, 0.55, -8.5, 8.4, floor_z + 0.03, floor_z + 0.045)
    # orchestra pit between stalls and stage
    sbox(b, "Dark", -8.2, 8.2, 8.5, y_wall + 0.2, -1.7, -1.55)
    sbox(b, "StageDk", -8.2, -8.05, 8.5, y_wall, -1.7, floor_z + 0.05)
    sbox(b, "StageDk", 8.05, 8.2, 8.5, y_wall, -1.7, floor_z + 0.05)
    sbox(b, "Gold", -8.25, 8.25, 8.42, 8.6, floor_z, floor_z + 0.72)
    sbox(b, "GoldLt", -8.3, 8.3, 8.4, 8.62, floor_z + 0.72, floor_z + 0.8)
    for k in range(10):
        x = -7.2 + 14.4 * k / 9
        sbox(b, "WoodDk", x - 0.05, x + 0.05, 8.44, 8.58, floor_z, floor_z + 0.72)
        # music stands in the pit
        if k % 2 == 0:
            sbox(b, "Dark", x + 0.3, x + 0.36, 9.4, 9.46, -1.55, -0.45)
            b.quad("Lamp", [(x + 0.1, 9.3, -0.42), (x + 0.56, 9.3, -0.42), (x + 0.6, 9.65, -0.18), (x + 0.14, 9.65, -0.18)])
    # stage deck and back wall
    sbox(b, "Stage", -W, W, y_wall, yf, stage_z - 0.25, stage_z)
    sbox(b, "StageDk", -W, W, y_wall - 0.02, y_wall + 0.22, stage_z - 0.25, stage_z)
    sbox(b, "Wall2", -W - 0.3, W + 0.3, yf, yf + 0.3, 0, z_ceil + 0.4)
    # painted backdrop and set pieces on the stage
    sbox(b, "Sky", -7.2, 7.2, yf - 0.12, yf, stage_z, stage_z + 8.6)
    sbox(b, "Sky2", -7.2, 7.2, yf - 0.14, yf, stage_z, stage_z + 3.2)
    for k, (x, hh, mat) in enumerate(((-5.4, 7.0, "Art"), (5.2, 7.4, "Art2"), (-3.6, 5.2, "Art3"))):
        sbox(b, mat, x - 0.7, x + 0.7, 14.6 - k * 0.5, 14.75 - k * 0.5, stage_z, stage_z + hh)
    sbox(b, "StageDk", -2.0, 2.2, 15.8, 18.2, stage_z, stage_z + 0.8)
    sbox(b, "Art2", -1.9, 2.1, 16.0, 17.9, stage_z + 0.8, stage_z + 1.0)
    # proscenium wall with gilded arch and red velvet curtains
    proscenium(b, ROH_INT, W, y_wall, half_open, spring, rise, z_ceil, stage_z=stage_z)
    # side walls, rear cut wall edges and pilasters
    for sgn in (-1, 1):
        x0, x1 = (W, W + 0.3) if sgn > 0 else (-W - 0.3, -W)
        sbox(b, "Wall", x0, x1, yb, yf + 0.3, 0, z_ceil + 0.4)
        # gilded pilasters with capitals up the side walls
        for k in range(6):
            yy = yb + 2.0 + (yf - yb - 4.0) * k / 5
            xp = sgn * (W - 0.08)
            sbox(b, "GoldLt" if k % 2 else "Gold", min(xp, xp + sgn * 0.22), max(xp, xp + sgn * 0.22), yy - 0.3, yy + 0.3, 0.2, z_ceil - 0.9)
            sbox(b, "Gold", min(xp, xp + sgn * 0.3), max(xp, xp + sgn * 0.3), yy - 0.42, yy + 0.42, z_ceil - 1.25, z_ceil - 0.9)
            sbox(b, "Gold", min(xp, xp + sgn * 0.3), max(xp, xp + sgn * 0.3), yy - 0.42, yy + 0.42, 0.2, 0.55)
    # stalls: carpeted floor, central aisle, ten rows of red seats on both sides
    for k in range(9):
        yy = -7.6 + k * 1.72
        for sgn in (-1, 1):
            xa, xb = (0.95, 7.9) if sgn > 0 else (-7.9, -0.95)
            bench_x(b, xa, xb, yy, floor_z, face=1, arms=6)
    # four tiers of horseshoe balconies along both sides, stepping out over the stage
    tiers_z = (4.5, 7.7, 10.7, 13.5)
    depth = 2.9
    for ti, z in enumerate(tiers_z):
        for sgn in (-1, 1):
            xo = sgn * W
            xi = sgn * (W - depth)
            xa, xb = sorted((xi, xo))
            y0 = -8.8 + ti * 0.25
            y1 = 10.6 - ti * 0.35
            # slab, carpet top, front fascia and gilded rails
            sbox(b, "BalconyDk", xa, xb, y0, y1, z - 0.34, z)
            sbox(b, "Carpet", xa + 0.25, xb - 0.25 * 0 - 0.16, y0 + 0.1, y1 - 0.1, z, z + 0.035)
            fx0, fx1 = sorted((xi, xi + sgn * 0.2))
            sbox(b, "Balcony", fx0, fx1, y0, y1, z, z + 1.0)
            sbox(b, "Gold", fx0 - 0.03, fx1 + 0.03, y0 - 0.04, y1 + 0.04, z + 1.0, z + 1.12)
            sbox(b, "Gold", fx0 - 0.02, fx1 + 0.02, y0, y1, z + 0.08, z + 0.17)
            npst = 8
            for k in range(npst + 1):
                yy = y0 + (y1 - y0) * k / npst
                sbox(b, "Gold", fx0 - 0.04, fx1 + 0.04, yy - 0.055, yy + 0.055, z, z + 1.0)
            # two rows of seats on each tier facing the stage
            for row in range(2):
                if sgn < 0:
                    xs = xi + 0.32 + row * 1.1
                    bench_y(b, y0 + 0.5, y1 - 0.4, xs, z, face=1, depth=0.55, arms=7)
                else:
                    xs = xi - 0.32 - row * 1.1 - 0.55
                    bench_y(b, y0 + 0.5, y1 - 0.4, xs, z, face=-1, depth=0.55, arms=7)
            # gilded mirrors on the side walls behind each tier
            for k in range(4):
                yy = y0 + 1.8 + (y1 - y0 - 3.6) * k / 3
                mx = sgn * (W - 0.1)
                sbox(b, "Mirror", min(mx, mx + sgn * 0.06), max(mx, mx + sgn * 0.06), yy - 0.7, yy + 0.7, z + 1.45, z + 2.85)
                for (ya, yb, za, zb) in ((yy - 0.85, yy + 0.85, z + 2.85, z + 2.98), (yy - 0.85, yy + 0.85, z + 1.32, z + 1.45),
                                         (yy - 0.85, yy - 0.72, z + 1.45, z + 2.85), (yy + 0.72, yy + 0.85, z + 1.45, z + 2.85)):
                    sbox(b, "Gold", min(mx, mx + sgn * 0.1), max(mx, mx + sgn * 0.1), ya, yb, za, zb)
    # parterre boxes beside the proscenium on both sides
    for sgn in (-1, 1):
        for ti, z in enumerate(tiers_z):
            x0, x1 = (W - 3.3, W) if sgn > 0 else (-W, -W + 3.3)
            sbox(b, "Balcony", x0, x1, 10.6, 11.55, z, z + 1.0)
            sbox(b, "Gold", x0 - 0.02, x1 + 0.02, 10.56, 10.66, z, z + 1.0)
            sbox(b, "Gold", x0 + 0.1, x1 - 0.1, 10.56, 11.55, z + 0.96, z + 1.08)
    # ceiling with painted dome panel, gold frame and cove
    sbox(b, "Wall", -W - 0.3, W + 0.3, yf, yf + 0.3, 0, z_ceil + 0.4)
    sbox(b, "Ceil", -W, W, -3.2, yf, z_ceil, z_ceil + 0.35)
    sbox(b, "GoldLt", -W + 0.2, W - 0.2, -3.2, -2.75, z_ceil - 0.22, z_ceil + 0.02)
    sbox(b, "GoldLt", -W + 0.2, -W + 0.65, -2.75, yf, z_ceil - 0.22, z_ceil + 0.02)
    sbox(b, "GoldLt", W - 0.65, W - 0.2, -2.75, yf, z_ceil - 0.22, z_ceil + 0.02)
    sbox(b, "GoldLt", -W + 0.2, W - 0.2, yf - 0.35, yf, z_ceil - 0.22, z_ceil + 0.02)
    disc(b, "Gold", 0, 2.5, z_ceil - 0.06, 5.2, n=24, down=True)
    disc(b, "Sky", 0, 2.5, z_ceil - 0.08, 4.55, n=24, down=True)
    ring_face(b, "Sky2", 0, 2.5, z_ceil - 0.1, 3.3, 3.7, n=24, down=True)
    disc(b, "Sky2", 0, 2.5, z_ceil - 0.1, 1.1, n=16, down=True)
    # crystal chandelier with gold rings
    chandelier(b, 0, 0.6, z_ceil - 0.05, 13.2, tiers=4, scale=1.25)
    # foyer and Exit doorway at the lower left rear (marble floor, two columns, plant stand)
    sbox(b, "Floor", -W, -8.2, yb - 0.2, -8.8, floor_z, floor_z + 0.04)
    sbox(b, "FloorDk", -W, -8.2, -10.6, -9.8, floor_z + 0.04, floor_z + 0.07)
    for k in range(2):
        sbox(b, "Trim", -10.9 + k * 2.2, -10.4 + k * 2.2, -11.6, -11.1, floor_z, z_ceil - 0.2)
    b.doorway(-9.6, -11.2, "v", 0.9, 2.5, z=floor_z + 0.04)
    exit_sign(b, -9.6, -11.55, 2.85, w=1.0)
    # two visitors in the stalls and a programme seller by the exit
    person(b, -3.0, -2.2, floor_z, shirt="Dress", trousers="Dark")
    person(b, 2.4, 0.4, floor_z, shirt="Dress2", trousers="Dark")
    person(b, -9.2, -8.6, floor_z + 0.04, shirt="Dress2", trousers="Dark", hair="Hair")
    # small potted plants beside the exit
    for k, (x, y) in enumerate(((-11.7, -10.0), (-11.7, -12.1))):
        column(b, "Pot", x, y, 0.36, floor_z, floor_z + 0.8, 0.42, n=8)
        sbox(b, "Leaf", x - 0.5, x + 0.5, y - 0.5, y + 0.5, floor_z + 0.8, floor_z + 2.1)


# ============================================================================== THEATRE ROYAL DRURY LANE
DRURY_COLS = dict(
    Wall="f1e8d6", Wall2="dbcfb7", Trim="fbf6ea", Frame="fbf8f1", Stone="e2d7c0", StoneDk="bcb098", Plinth="8a8374",
    Frieze="9ab8c9", Letters="f8de8a", Gold="d9b04c", Slate="566066", Lead="6a7479", Roof="7a8184", Glass="33586b",
    GlassDk="24404f", GlassBlue="7098ac", Bronze="4f4334", Dark="262b2e", Board="28343a", Marquee="2c3a42",
    Warm="ffe2a8", PosterA="c23b3f", PosterB="2f6a8a", PosterC="e0b345", PosterD="3d5c46", Vent="a7aaa8",
    Metal="9aa1a3", White="f6f4ee", Red="a5282d", EnterGlass="4ab0ff", EnterGlow="ffd070", Statue="e8dfcc", Coat="5a4c3c")
DRURY_INT = dict(
    Floor=("d8c9ab", 0.35, 0.05), FloorDk=("6d665c", 0.3, 0.1), Carpet=("7e1f26", 0.9, 0.0), Aisle=("64161d", 0.9, 0.0),
    Stage=("7a5733", 0.55, 0.05), StageDk=("49321d", 0.6, 0.0), Wall=("f0e3c5", 0.7, 0.0), Wall2=("d9c59c", 0.65, 0.0),
    Ceil=("f1e6cc", 0.8, 0.0), Gold=("d5a642", 0.3, 0.82), GoldLt=("f2d37c", 0.3, 0.7, 0.22),
    Balcony=("8d1f28", 0.9, 0.0), BalconyDk=("64131b", 0.9, 0.0), Seat=("96232d", 0.9, 0.0), SeatDk=("611219", 0.9, 0.0),
    Curtain=("9e1f2a", 0.9, 0.0), CurtainDk=("6a1119", 0.9, 0.0), Wood=("8a6239", 0.6, 0.0), WoodDk=("583b24", 0.65, 0.0),
    Sky=("7da4c4", 0.6, 0.0, 0.12), Sky2=("edd9a6", 0.6, 0.0), Crystal=("fff2cf", 0.2, 0.0, 1.1),
    Lamp=("ffe1a8", 0.4, 0.0, 0.95), Mirror=("9fc0d4", 0.15, 0.2, 0.25), Trim=("dacdb4", 0.5, 0.0), Dark=("2a2621", 0.7, 0.0),
    Art=("b5573c", 0.7, 0.0), Art2=("2f5d78", 0.7, 0.0), Art3=("d9b24a", 0.7, 0.0), Skin=("d8ad8a", 0.8, 0.0),
    Dress=("3d4d66", 0.8, 0.0), Dress2=("7a2f3a", 0.8, 0.0), Hair=("3a2a20", 0.9, 0.0), Leaf=("3f7c4c", 0.8, 0.0),
    Pot=("5d5f62", 0.5, 0.2), Glass=("9dc3d3", 0.15, 0.05, 0.25), Royal=("8a1f28", 0.9, 0.0), Blue=("3f6f92", 0.6, 0.0))


def drury_site():
    s = plot_shape(2126479)
    return s, poly_of(s, 0.25)


def drury_exterior(h, p):
    """Theatre Royal Drury Lane after the 2021-22 restoration: the cream Portland-stone block,
    its giant hexastyle portico with the pale-blue frieze and gold lettering on Catherine Street,
    a matching blue band with the name along Drury Lane, arched ground-floor windows, the
    balustraded parapet, a marble statue on the corner pier, poster boards and a glowing marquee."""
    eave = 14.6
    h.shell("Wall", p, 0, eave)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.1:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.9, 0.1)
        h.pane("StoneDk", w, 0, w.len, 0.9, 1.05, 0.07)
        for zb in (2.3, 3.6, 4.9):
            if w.len > 2.4:
                h.pane("StoneDk", w, 0, w.len, zb, zb + 0.06, 0.05)
        # ground floor: tall round-arched openings between stone piers
        n = max(1, int((w.len - 1.0) / 3.2))
        sc = w.len / 2
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 1.05 or s > w.len - 1.05:
                continue
            if w is main and abs(s - sc) < 1.9:
                continue
            arc = [(s - 0.95, 0.95), (s + 0.95, 0.95)] + House.arc(s, 0.95, 3.35, 0.95, "round", 8)
            h.shape("StoneDk", w, [(s - 1.14, 0.95), (s + 1.14, 0.95)] + House.arc(s, 1.14, 3.35, 1.14, "round", 8), 0.08)
            h.shape("Frame", w, arc, 0.11)
            h.shape("GlassDk" if (i + int(w.len)) % 3 == 0 else "Glass", w, [(s - 0.82, 1.12), (s + 0.82, 1.12)] + House.arc(s, 0.82, 3.35, 0.82, "round", 8), 0.14)
            h.pane("Frame", w, s - 0.04, s + 0.04, 1.12, 4.1, 0.17)
            h.pane("Frame", w, s - 0.82, s + 0.82, 3.31, 3.39, 0.17)
            h.pane("Frame", w, s - 0.82, s + 0.82, 2.2, 2.27, 0.17)
            h.pane("Stone", w, s - 0.2, s + 0.2, 4.25, 4.72, 0.16)
        # first-floor tall sash windows
        nb = max(1, int((w.len - 1.2) / 3.3))
        for i in range(nb):
            s = (i + 0.5) * w.len / nb
            if s < 1.0 or s > w.len - 1.0:
                continue
            h.pane("Stone", w, s - 0.95, s + 0.95, 5.45, 8.85, 0.08)
            h.pane("StoneDk", w, s - 1.08, s + 1.08, 8.82, 9.08, 0.16)
            h.pane("Frame", w, s - 0.72, s + 0.72, 5.75, 8.55, 0.1)
            h.pane("GlassDk" if (i + 1) % 4 == 0 else "Glass", w, s - 0.62, s + 0.62, 5.85, 8.45, 0.13)
            h.pane("Frame", w, s - 0.04, s + 0.04, 5.85, 8.45, 0.16)
            h.pane("Frame", w, s - 0.62, s + 0.62, 7.12, 7.2, 0.16)
            h.pane("Stone", w, s - 0.95, s + 0.95, 5.32, 5.48, 0.2)
        # second-floor square windows in the attic storey
        for i in range(nb):
            s = (i + 0.5) * w.len / nb
            if s < 1.0 or s > w.len - 1.0:
                continue
            h.pane("Stone", w, s - 0.75, s + 0.75, 10.0, 12.2, 0.07)
            h.pane("Frame", w, s - 0.56, s + 0.56, 10.2, 12.0, 0.1)
            h.pane("GlassDk" if (i + 3) % 4 == 0 else "Glass", w, s - 0.47, s + 0.47, 10.3, 11.9, 0.13)
            h.pane("Frame", w, s - 0.04, s + 0.04, 10.3, 11.9, 0.16)
            h.pane("Frame", w, s - 0.47, s + 0.47, 11.06, 11.14, 0.16)
            h.pane("Stone", w, s - 0.85, s + 0.85, 9.88, 10.02, 0.16)
        # cornice, blue frieze with the name on every long wall, and balustraded parapet
        for i in range(max(2, round(w.len / 3.6))):
            s = w.len * (i + 0.5) / max(2, round(w.len / 3.6))
            if w is main and abs(s - sc) < 2.4:
                continue
            h.pane("Wall", w, s - 0.25, s + 0.25, 5.05, 13.1, 0.12)
            h.pane("Stone", w, s - 0.33, s + 0.33, 13.1, 13.42, 0.18)
        h.pane("Stone", w, 0, w.len, 13.1, 13.42, 0.26)
        h.pane("Frieze", w, 0, w.len, 13.42, 14.42, 0.2)
        h.pane("Gold", w, 0, w.len, 13.38, 13.5, 0.24)
        h.pane("Gold", w, 0, w.len, 14.34, 14.46, 0.24)
        h.pane("Trim", w, 0, w.len, 14.42, 14.95, 0.4)
        h.pane("StoneDk", w, 0, w.len, 14.95, 15.12, 0.26)
        nb_ = max(3, int(w.len / 1.35))
        for i in range(nb_):
            s = 0.5 + (w.len - 1.0) * i / max(1, nb_ - 1)
            if w is main and abs(s - sc) < 4.2:
                continue
            h.pane("Trim", w, s - 0.12, s + 0.12, 15.12, 16.0, 0.24)
        h.pane("Stone", w, 0.3, w.len - 0.3, 15.94, 16.18, 0.26)
        if w.len > 12 and w is not main:
            h.text(w, w.len / 2, 13.62, 0.46, "THEATRE ROYAL DRURY LANE", "Letters", 0.24, most=w.len - 3.0)
    # ---- main front: giant hexastyle portico, blue frieze with gold name, arched entrance windows
    w, sc = main, main.len / 2
    pw = min(w.len * 0.78, 19.5)
    x0, x1 = sc - pw / 2, sc + pw / 2
    # stylobate steps and column pedestals
    w.slab("Stone", [(x0 - 1.0, 0.0), (x1 + 1.0, 0.0), (x1 + 1.0, 0.5), (x0 - 1.0, 0.5)], 0.1, 2.4)
    ncol = 6
    for k in range(ncol):
        xs = x0 + 0.45 + (pw - 0.9) * k / (ncol - 1)
        # pedestal, Ionic base, shaft and capital
        h.pane("Stone", w, xs - 0.55, xs + 0.55, 0.0, 1.45, 1.9)
        h.pane("Trim", w, xs - 0.6, xs + 0.6, 1.45, 1.72, 1.96)
        h.pane("Wall", w, xs - 0.42, xs + 0.42, 1.72, 12.9, 1.95)
        h.pane("Trim", w, xs - 0.56, xs + 0.56, 1.72, 2.05, 2.02)
        h.pane("Trim", w, xs - 0.58, xs + 0.58, 12.55, 12.9, 2.02)
        h.pane("Stone", w, xs - 0.36, xs + 0.36, 2.05, 12.55, 2.05)
        # fluting lines
        for dx in (-0.2, 0.0, 0.2):
            h.pane("StoneDk", w, xs + dx - 0.02, xs + dx + 0.02, 2.2, 12.4, 2.07)
    # entablature and blue frieze projecting over the portico
    w.slab("Stone", [(x0 - 0.7, 12.9), (x1 + 0.7, 12.9), (x1 + 0.7, 13.42), (x0 - 0.7, 13.42)], 0.1, 2.45)
    w.slab("Frieze", [(x0 - 0.7, 13.42), (x1 + 0.7, 13.42), (x1 + 0.7, 14.42), (x0 - 0.7, 14.42)], 0.2, 2.5)
    w.slab("Trim", [(x0 - 0.85, 14.42), (x1 + 0.85, 14.42), (x1 + 0.85, 14.95), (x0 - 0.85, 14.95)], 0.1, 2.6)
    # gilded mouldings and gold letters on the blue frieze
    h.pane("Gold", w, x0 - 0.72, x1 + 0.72, 13.36, 13.5, 2.55)
    h.pane("Gold", w, x0 - 0.72, x1 + 0.72, 14.34, 14.46, 2.55)
    h.text(w, sc, 13.67, 0.52, "THEATRE ROYAL DRURY LANE", "Letters", 2.58, most=pw - 1.6)
    # balustraded parapet over the portico
    h.pane("Stone", w, x0 - 0.7, x1 + 0.7, 16.14, 16.4, 2.5)
    h.pane("Trim", w, x0 - 0.7, x1 + 0.7, 15.0, 15.18, 2.5)
    nbal = int(pw / 1.05)
    for i in range(nbal + 1):
        xs = x0 - 0.5 + (pw + 1.0) * i / nbal
        h.pane("Trim", w, xs - 0.11, xs + 0.11, 15.18, 16.14, 2.5)
    # central entrance: bronze doors with glowing opening and fanlight, below a giant arched window
    hw = 1.75
    h.pane("StoneDk", w, sc - hw - 0.45, sc + hw + 0.45, 0.0, 4.3, 0.22)
    h.pane("Bronze", w, sc - hw, sc + hw, 0.1, 3.95, 0.28)
    h.pane("EnterGlow", w, sc - hw + 0.2, sc + hw - 0.2, 0.2, 3.55, 0.32)
    h.pane("EnterGlass", w, sc - hw + 0.36, sc + hw - 0.36, 0.32, 3.4, 0.36)
    for dx in (-1.0, -0.35, 0.35, 1.0):
        if abs(dx) < hw - 0.4:
            h.pane("Bronze", w, sc + dx - 0.055, sc + dx + 0.055, 0.32, 3.4, 0.4)
    h.pane("Warm", w, sc - hw + 0.36, sc + hw - 0.36, 3.52, 3.85, 0.34)
    h.pane("Bronze", w, sc - hw + 0.36, sc + hw - 0.36, 2.3, 2.42, 0.4)
    # giant arched window above the doors
    gz0, gz1 = 5.9, 11.6
    gr = 1.95
    ar = [(sc - 1.95, gz0), (sc + 1.95, gz0)] + House.arc(sc, 1.95, gz1 - gr, gr, "round", 10)
    h.shape("StoneDk", w, [(sc - 2.3, gz0 - 0.22), (sc + 2.3, gz0 - 0.22)] + House.arc(sc, 2.3, gz1 - gr, gr + 0.35, "round", 10), 0.22)
    h.shape("Stone", w, [(sc - 2.05, gz0 - 0.05), (sc + 2.05, gz0 - 0.05)] + House.arc(sc, 2.05, gz1 - gr, gr + 0.1, "round", 10), 0.28)
    h.shape("Frame", w, ar, 0.3)
    h.shape("GlassDk", w, [(sc - 1.78, gz0 + 0.12), (sc + 1.78, gz0 + 0.12)] + House.arc(sc, 1.78, gz1 - gr, gr - 0.17, "round", 10), 0.33)
    h.pane("Frame", w, sc - 0.05, sc + 0.05, gz0 + 0.12, gz1 - 0.05, 0.36)
    h.pane("Frame", w, sc - 1.78, sc + 1.78, gz1 - gr - 0.05, gz1 - gr + 0.05, 0.36)
    for zz in (gz0 + 1.4, gz0 + 2.85):
        h.pane("Frame", w, sc - 1.78, sc + 1.78, zz - 0.04, zz + 0.04, 0.36)
    # statue of Shakespeare on the corner pedestal (left hand end of the portico)
    sx = x0 + 0.45
    h.pane("Stone", w, sx - 0.55, sx + 0.55, 16.4, 17.5, 2.35)
    h.pane("Trim", w, sx - 0.45, sx + 0.45, 17.5, 17.65, 2.45)
    h.pane("Coat", w, sx - 0.28, sx + 0.28, 17.65, 18.55, 2.45)
    h.pane("Statue", w, sx - 0.2, sx + 0.2, 17.75, 18.25, 2.65)   # folded arms / scroll
    h.pane("Statue", w, sx - 0.16, sx + 0.16, 18.55, 18.9, 2.45)
    h.pane("Statue", w, sx - 0.24, sx + 0.24, 18.9, 19.0, 2.4)
    # poster boards on the columns and a projecting name marquee over the doorway
    for k, (dx, mat) in enumerate(((-4.6, "PosterA"), (4.6, "PosterB"))):
        if abs(dx) < pw / 2 - 1.0:
            h.pane("Marquee", w, sc + dx - 1.05, sc + dx + 1.05, 2.0, 5.25, 2.16)
            h.pane(mat, w, sc + dx - 0.9, sc + dx + 0.9, 2.2, 4.85, 2.2)
            h.pane("White", w, sc + dx - 0.75, sc + dx + 0.75, 3.0, 4.3, 2.23)
            h.pane("PosterC", w, sc + dx - 0.75, sc + dx + 0.75, 2.45, 2.85, 2.23)
    ma, mb = sc - 2.9, sc + 2.9
    w.slab("Marquee", [(ma, 4.42), (mb, 4.42), (mb, 5.25), (ma, 5.25)], 0.2, 2.85)
    h.pane("Gold", w, ma - 0.06, mb + 0.06, 5.25, 5.38, 2.85)
    h.pane("Gold", w, ma - 0.06, mb + 0.06, 4.3, 4.42, 2.85)
    for i in range(11):
        xs = ma + 0.25 + (mb - ma - 0.5) * i / 10
        h.pane("Warm", w, xs - 0.075, xs + 0.075, 4.36, 4.5, 2.88)
        h.pane("Warm", w, xs - 0.075, xs + 0.075, 5.12, 5.26, 2.88)
    h.text(w, sc, 4.58, 0.48, "DRURY LANE", "Letters", 2.92, most=mb - ma - 0.9)
    # ---- low hipped slate roof behind the balustrade, lantern and chimneys
    pts = list(p.exterior.coords)[:-1]
    top = list(scaled(p, 0.42).exterior.coords)[:-1]
    h.loft("Slate", [(x, y, 16.18) for x, y in pts], [(x, y, 20.4) for x, y in top])
    h.lid("Lead", scaled(p, 0.42), 20.4)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    q = c + u * (long * 0.16)
    h.block("Wall", (q.x, q.y), u, min(7.0, long * 0.3), min(4.2, wide * 0.34), 20.0, 22.0)
    h.block("Slate", (q.x, q.y), u, min(7.6, long * 0.3 + 0.6), min(4.8, wide * 0.34 + 0.6), 22.0, 22.35)
    for k in range(5):
        xx = q.x + u.x * (-2.4 + k * 1.2)
        yy = q.y + u.y * (-2.4 + k * 1.2)
        h.block("Dark", (xx, yy), v, 0.7, 0.2, 20.5, 21.8)
    for k, (iu, iv) in enumerate(((0.32, -0.12), (0.3, 0.14))):
        qq = c + u * (long * iu) + v * (wide * iv)
        h.box("Brick" if "Brick" in h.names else "StoneDk", qq.x - 0.8, qq.x + 0.8, qq.y - 0.8, qq.y + 0.8, 16.5, 21.4)
        h.box("StoneDk", qq.x - 0.95, qq.x + 0.95, qq.y - 0.95, qq.y + 0.95, 21.3, 21.65)
        for dx in (-0.4, 0.0, 0.4):
            h.box("StoneDk", qq.x + dx - 0.16, qq.x + dx + 0.16, qq.y - 0.16, qq.y + 0.16, 21.65, 22.4)


def scaled(p, k):
    c = p.centroid
    return Polygon([(c.x + (x - c.x) * k, c.y + (y - c.y) * k) for x, y in list(p.exterior.coords)[:-1]])


def drury_interior(b):
    """The Georgian auditorium: four crimson-and-gold tiers with a gilded royal box, stalls,
    orchestra pit, arched proscenium with the red curtain, painted ceiling with a great crystal
    chandelier, and the marble foyer with the glowing Exit doorway at the lower left."""
    W = 11.4
    yb, yf = -13.0, 20.5
    y_wall = 11.2
    z_ceil = 18.2
    half_open, spring, rise = 6.2, 8.9, 2.4
    floor_z = 0.0
    stage_z = 1.1
    sbox(b, "Floor", -W, W, yb - 0.2, y_wall, -0.3, floor_z)
    sbox(b, "Carpet", -6.8, 6.8, -8.4, 8.2, floor_z, floor_z + 0.03)
    sbox(b, "Aisle", -0.5, 0.5, -8.4, 8.2, floor_z + 0.03, floor_z + 0.045)
    # orchestra pit
    sbox(b, "Dark", -7.6, 7.6, 8.3, y_wall + 0.2, -1.6, -1.45)
    sbox(b, "StageDk", -7.6, -7.45, 8.3, y_wall, -1.6, floor_z + 0.05)
    sbox(b, "StageDk", 7.45, 7.6, 8.3, y_wall, -1.6, floor_z + 0.05)
    sbox(b, "Gold", -7.65, 7.65, 8.22, 8.4, floor_z, floor_z + 0.68)
    sbox(b, "GoldLt", -7.7, 7.7, 8.2, 8.42, floor_z + 0.68, floor_z + 0.76)
    for k in range(9):
        x = -6.6 + 13.2 * k / 8
        sbox(b, "WoodDk", x - 0.05, x + 0.05, 8.24, 8.38, floor_z, floor_z + 0.68)
    # stage
    sbox(b, "Stage", -W, W, y_wall, yf, stage_z - 0.25, stage_z)
    sbox(b, "StageDk", -W, W, y_wall - 0.02, y_wall + 0.22, stage_z - 0.25, stage_z)
    sbox(b, "Wall2", -W - 0.3, W + 0.3, yf, yf + 0.3, 0, z_ceil + 0.4)
    sbox(b, "Sky", -6.6, 6.6, yf - 0.12, yf, stage_z, stage_z + 8.4)
    sbox(b, "Sky2", -6.6, 6.6, yf - 0.14, yf, stage_z, stage_z + 3.0)
    for k, (x, hh, mat) in enumerate(((-4.9, 6.8, "Art3"), (4.8, 7.0, "Art"), (-2.9, 4.8, "Art2"))):
        sbox(b, mat, x - 0.65, x + 0.65, 14.2 - k * 0.5, 14.35 - k * 0.5, stage_z, stage_z + hh)
    sbox(b, "StageDk", -1.8, 2.0, 15.2, 17.6, stage_z, stage_z + 0.75)
    sbox(b, "Art", -1.7, 1.9, 15.4, 17.4, stage_z + 0.75, stage_z + 0.95)
    proscenium(b, DRURY_INT, W, y_wall, half_open, spring, rise, z_ceil, stage_z=stage_z)
    # side walls with gilded pilasters
    for sgn in (-1, 1):
        x0, x1 = (W, W + 0.3) if sgn > 0 else (-W - 0.3, -W)
        sbox(b, "Wall", x0, x1, yb, yf + 0.3, 0, z_ceil + 0.4)
        for k in range(6):
            yy = yb + 2.0 + (yf - yb - 4.0) * k / 5
            xp = sgn * (W - 0.08)
            xa, xb = sorted((xp, xp + sgn * 0.22))
            sbox(b, "GoldLt" if k % 2 else "Gold", xa, xb, yy - 0.3, yy + 0.3, 0.2, z_ceil - 0.9)
            xa, xb = sorted((xp, xp + sgn * 0.3))
            sbox(b, "Gold", xa, xb, yy - 0.42, yy + 0.42, z_ceil - 1.25, z_ceil - 0.9)
            sbox(b, "Gold", xa, xb, yy - 0.42, yy + 0.42, 0.2, 0.55)
    # stalls
    for k in range(9):
        yy = -7.6 + k * 1.68
        for sgn in (-1, 1):
            xa, xb = (0.9, 7.1) if sgn > 0 else (-7.1, -0.9)
            bench_x(b, xa, xb, yy, floor_z, face=1, arms=6)
    # three tiers and a gallery, crimson with gold
    tiers_z = (4.7, 8.1, 11.2, 14.1)
    depth = 2.75
    for ti, z in enumerate(tiers_z):
        for sgn in (-1, 1):
            xo = sgn * W
            xi = sgn * (W - depth)
            xa, xb = sorted((xi, xo))
            y0 = -8.9 + ti * 0.35
            y1 = 10.1 - ti * 0.5
            sbox(b, "BalconyDk", xa, xb, y0, y1, z - 0.34, z)
            sbox(b, "Carpet", xa + 0.25, xb - 0.16, y0 + 0.1, y1 - 0.1, z, z + 0.035)
            fx0, fx1 = sorted((xi, xi + sgn * 0.2))
            sbox(b, "Balcony", fx0, fx1, y0, y1, z, z + 1.0)
            sbox(b, "Gold", fx0 - 0.03, fx1 + 0.03, y0 - 0.04, y1 + 0.04, z + 1.0, z + 1.12)
            sbox(b, "Gold", fx0 - 0.02, fx1 + 0.02, y0, y1, z + 0.08, z + 0.17)
            # swag medallions along the fascia
            nsw = max(3, int((y1 - y0) / 2.2))
            for k in range(nsw):
                yy = y0 + (y1 - y0) * (k + 0.5) / nsw
                sbox(b, "GoldLt", fx0 - 0.06, fx1 + 0.06, yy - 0.28, yy + 0.28, z + 0.44, z + 0.68)
            for k in range(8):
                yy = y0 + (y1 - y0) * k / 7
                sbox(b, "Gold", fx0 - 0.04, fx1 + 0.04, yy - 0.055, yy + 0.055, z, z + 1.0)
            for row in range(2):
                if sgn < 0:
                    bench_y(b, y0 + 0.5, y1 - 0.4, xi + 0.3 + row * 1.05, z, face=1, depth=0.52, arms=7)
                else:
                    bench_y(b, y0 + 0.5, y1 - 0.4, xi - 0.3 - row * 1.05 - 0.52, z, face=-1, depth=0.52, arms=7)
            # mirrors behind the tiers
            for k in range(3):
                yy = y0 + 2.1 + (y1 - y0 - 4.2) * k / 2
                mx = sgn * (W - 0.1)
                xa2, xb2 = sorted((mx, mx + sgn * 0.06))
                sbox(b, "Mirror", xa2, xb2, yy - 0.75, yy + 0.75, z + 1.5, z + 2.9)
                for (ya, yb, za, zb) in ((yy - 0.9, yy + 0.9, z + 2.9, z + 3.03), (yy - 0.9, yy + 0.9, z + 1.37, z + 1.5),
                                         (yy - 0.9, yy - 0.76, z + 1.5, z + 2.9), (yy + 0.76, yy + 0.9, z + 1.5, z + 2.9)):
                    sbox(b, "Gold", xa2, xb2 + sgn * 0.04, ya, yb, za, zb)
    # the royal box on the right, first tier: gilded canopy, crimson drapes, gilt chairs, two people
    bx0, bx1, by0, by1 = W - 3.1, W, 1.5, 5.9
    zbx = 8.1
    sbox(b, "Royal", bx0, bx1, by0, by1, zbx - 0.34, zbx)
    sbox(b, "Royal", bx0, bx0 + 0.24, by0, by1, zbx, zbx + 1.5)
    sbox(b, "Gold", bx0 - 0.05, bx0 + 0.3, by0 - 0.12, by1 + 0.12, zbx + 1.5, zbx + 1.68)
    sbox(b, "Gold", bx0 - 0.05, bx0 + 0.3, by0 - 0.12, by0 + 0.14, zbx, zbx + 1.5)
    sbox(b, "Gold", bx0 - 0.05, bx0 + 0.3, by1 - 0.14, by1 + 0.12, zbx, zbx + 1.5)
    # canopy and drapes
    sbox(b, "Royal", bx0 - 0.5, bx1, by0 - 0.1, by1 + 0.1, zbx + 3.15, zbx + 3.55)
    sbox(b, "Gold", bx0 - 0.56, bx0 - 0.42, by0 - 0.16, by1 + 0.16, zbx + 3.05, zbx + 3.6)
    sbox(b, "GoldLt", bx0 - 0.55, bx0 - 0.46, by0 + 0.5, by1 - 0.5, zbx + 2.55, zbx + 2.95)
    for yy in (by0 + 0.05, by1 - 0.55):
        for j in range(3):
            sbox(b, "Curtain" if j % 2 else "CurtainDk", bx0 - 0.45 + j * 0.16, bx0 - 0.3 + j * 0.16, yy, yy + 0.5, zbx, zbx + 3.1)
    for k in range(3):
        yy = by0 + 1.2 + k * 1.05
        sbox(b, "Wood", bx0 + 0.9, bx0 + 1.25, yy - 0.25, yy + 0.25, zbx + 0.42, zbx + 0.5)
        sbox(b, "Wood", bx0 + 1.18, bx0 + 1.25, yy - 0.25, yy + 0.25, zbx + 0.5, zbx + 0.98)
        sbox(b, "Royal", bx0 + 0.95, bx0 + 1.2, yy - 0.22, yy + 0.22, zbx + 0.5, zbx + 0.62)
    person(b, bx0 + 1.7, by0 + 1.3, zbx, shirt="Dress", trousers="Dark", coat="Royal")
    person(b, bx0 + 1.7, by0 + 3.1, zbx, shirt="Dress2", trousers="Dark", coat="Blue", high=1.64)
    # ceiling: painted panels (sky and gold), cove and great chandelier
    sbox(b, "Ceil", -W, W, -3.0, yf, z_ceil, z_ceil + 0.35)
    sbox(b, "GoldLt", -W + 0.2, W - 0.2, -3.0, -2.55, z_ceil - 0.22, z_ceil + 0.02)
    sbox(b, "GoldLt", -W + 0.2, -W + 0.65, -2.55, yf, z_ceil - 0.22, z_ceil + 0.02)
    sbox(b, "GoldLt", W - 0.65, W - 0.2, -2.55, yf, z_ceil - 0.22, z_ceil + 0.02)
    sbox(b, "GoldLt", -W + 0.2, W - 0.2, yf - 0.35, yf, z_ceil - 0.22, z_ceil + 0.02)
    disc(b, "Gold", 0, 2.4, z_ceil - 0.06, 4.9, n=24, down=True)
    disc(b, "Sky", 0, 2.4, z_ceil - 0.08, 4.25, n=24, down=True)
    ring_face(b, "Sky2", 0, 2.4, z_ceil - 0.1, 2.8, 3.25, n=24, down=True)
    disc(b, "Sky2", 0, 2.4, z_ceil - 0.1, 1.0, n=16, down=True)
    for k in range(6):
        t = 2 * math.pi * k / 6
        xx, yy = 2.2 * math.cos(t), 2.4 + 2.2 * math.sin(t)
        disc(b, "GoldLt", xx, yy, z_ceil - 0.12, 0.42, n=8, down=True)
    chandelier(b, 0, 0.4, z_ceil - 0.05, 12.2, tiers=4, scale=1.3)
    # marble foyer at the lower left with columns, stairs and the Exit doorway
    sbox(b, "Floor", -W, -7.2, yb - 0.2, -8.9, floor_z, floor_z + 0.04)
    sbox(b, "FloorDk", -W, -7.2, -10.4, -9.7, floor_z + 0.04, floor_z + 0.07)
    for k in range(2):
        sbox(b, "Trim", -9.8 + k * 1.9, -9.35 + k * 1.9, -11.4, -10.95, floor_z, z_ceil - 0.2)
        sbox(b, "Gold", -9.9 + k * 1.9, -9.25 + k * 1.9, -11.45, -10.9, 0.0, 0.5)
        sbox(b, "Gold", -9.9 + k * 1.9, -9.25 + k * 1.9, -11.45, -10.9, z_ceil - 0.9, z_ceil - 0.5)
    b.doorway(-8.6, -11.0, "v", 0.9, 2.5, z=floor_z + 0.04)
    exit_sign(b, -8.6, -11.35, 2.85, w=1.0)
    person(b, -2.6, -2.6, floor_z, shirt="Dress", trousers="Dark")
    person(b, 2.2, -0.6, floor_z, shirt="Dress2", trousers="Dark")
    person(b, -8.3, -8.5, floor_z + 0.04, shirt="Dress", trousers="Dark", hair="Hair")
    for x, y in ((-10.8, -9.9), (-10.8, -11.9)):
        column(b, "Pot", x, y, 0.36, floor_z, floor_z + 0.8, 0.42, n=8)
        sbox(b, "Leaf", x - 0.5, x + 0.5, y - 0.5, y + 0.5, floor_z + 0.8, floor_z + 2.1)


# ============================================================================== NATIONAL THEATRE
NT_COLS = dict(
    Wall="cdc6b6", Wall2="b6af9f", Trim="e5dfd0", Frame="3a3f43", Stone="d2cbbe", StoneDk="9c9585", Plinth="827b6d",
    Concrete="cdc6b6", Concrete2="bdb6a6", ConcreteDk="9a9383", Roof="757c7e", Slate="4d555a", Vent="a7aaa8",
    Metal="9aa1a3", Duct="9aa1a2", Dark="24282c", Board="2b2e30", Letters="f4f1e8", Glass="2c4a5c", GlassDk="1f3543",
    GlassBlue="6f9cb2", Warm="ffe2a8", Steel="929a9d", BannerY="e0b93c", BannerR="b94a3a", BannerB="3a6a8a",
    White="f4f1e8", Wood="9a7650", Gold="d5aa42", Accent="d5aa42", EnterGlass="4ab0ff", EnterGlow="ffd070")
NT_INT = dict(
    Concrete=("cbc4b4", 0.86, 0.0), Concrete2=("b8b1a0", 0.86, 0.0), ConcreteDk=("989180", 0.86, 0.0),
    Floor=("bdb6a6", 0.8, 0.0), FloorDk=("7f796c", 0.8, 0.0), Seat=("2f5a76", 0.9, 0.0), SeatDk=("1f3d52", 0.9, 0.0),
    Stage=("a8834f", 0.55, 0.05), StageDk=("6f5232", 0.6, 0.0), Wood=("9a7650", 0.6, 0.0), WoodDk=("5e4630", 0.65, 0.0),
    Steel=("9aa4a8", 0.35, 0.72), Dark=("23272a", 0.7, 0.0), Gold=("d5a642", 0.3, 0.0), Light=("ffe6b0", 0.4, 0.0, 1.15),
    Blue=("3f6f92", 0.6, 0.0), Red=("a43b33", 0.7, 0.0), Yellow=("e0b93c", 0.7, 0.0), White=("f0ede4", 0.5, 0.0),
    Sky=("7aa0c0", 0.6, 0.0, 0.15), Glass=("a8c8d8", 0.15, 0.05, 0.25), Art=("b5573c", 0.7, 0.0), Art2=("2f5d78", 0.7, 0.0),
    Art3=("d9b24a", 0.7, 0.0), Skin=("d8ad8a", 0.8, 0.0), Dress=("3d4d66", 0.8, 0.0), Dress2=("7a3f36", 0.8, 0.0),
    Hair=("3a2a20", 0.9, 0.0), Lamp=("ffe1a8", 0.4, 0.0, 0.9), Mirror=("9fb8c4", 0.2, 0.2, 0.15))


def nt_site():
    s = plot_shape(2134123)
    return s, poly_of(s, 0.3)


def nt_exterior(h, p):
    """The National Theatre on the South Bank (Denys Lasdun, 1976): stepped board-marked concrete
    terraces and balconies wrapping glazed foyers, the two fly towers with vertical concrete
    fins, the round glazed drum with red banners seen from the river, exhibition banners and
    the dark lettering over the entrance."""
    z1, z2, z3 = 5.2, 8.9, 12.6
    h.shell("Concrete", p, 0, z3)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    terraces = ((z1, 2.5, 1.08), (z2, 2.15, 1.08), (z3, 1.9, 1.15))
    for w in walls:
        if w.len < 1.5:
            continue
        # glazed foyer bands: under the first terrace, between the terraces
        bands = ((0.55, z1 - 0.75, 2.5, True), (z1 + 1.25, z2 - 0.85, 2.6, False),
                 (z2 + 1.25, z3 - 0.8, 2.6, False))
        for z0, zt, step, lit in bands:
            n = max(2, int((w.len - 0.8) / step))
            for i in range(n):
                a, b = 0.4 + (w.len - 0.8) * i / n, 0.4 + (w.len - 0.8) * (i + 1) / n
                h.pane("Frame", w, a, b, z0, zt, 0.1)
                glass = "Warm" if lit and (i + int(w.len)) % 4 == 1 else ("GlassBlue" if (i + int(w.len)) % 5 == 0 else "Glass")
                h.pane(glass, w, a + 0.1, b - 0.1, z0 + 0.1, zt - 0.06, 0.14)
                if b - a > 1.7:
                    h.pane("Frame", w, (a + b) / 2 - 0.05, (a + b) / 2 + 0.05, z0 + 0.1, zt - 0.06, 0.18)
                if b - a > 2.7:
                    h.pane("Frame", w, a + 0.1, b - 0.1, (z0 + zt) / 2 - 0.04, (z0 + zt) / 2 + 0.04, 0.18)
        # stepped concrete terraces: slab, solid parapet and steel handrail
        for zi, proj, rail in terraces:
            w.slab("Concrete2", [(0.05, zi - 0.62), (w.len - 0.05, zi - 0.62), (w.len - 0.05, zi), (0.05, zi)], 0.1, proj)
            w.slab("Concrete", [(0.05, zi), (w.len - 0.05, zi), (w.len - 0.05, zi + rail), (0.05, zi + rail)], proj - 0.24, proj)
            w.slab("Trim", [(0.0, zi + rail), (w.len, zi + rail), (w.len, zi + rail + 0.11), (0.0, zi + rail + 0.11)], proj - 0.3, proj + 0.08)
            w.slab("Steel", [(0.1, zi + rail - 0.22), (w.len - 0.1, zi + rail - 0.22), (w.len - 0.1, zi + rail - 0.18), (0.1, zi + rail - 0.18)], proj + 0.08, proj + 0.12)
            # board-marked concrete joints on the parapet face
            nj = max(2, int(w.len / 3.0))
            for k in range(1, nj):
                s = w.len * k / nj
                w.slab("ConcreteDk", [(s - 0.03, zi + 0.05), (s + 0.03, zi + 0.05), (s + 0.03, zi + rail - 0.05), (s - 0.03, zi + rail - 0.05)], proj - 0.02, proj + 0.02)
    # ---- main front: entrance under the first terrace, name on the concrete beams, banners
    w, sc = main, main.len / 2
    hw = min(2.6, w.len * 0.1)
    h.pane("Dark", w, sc - hw - 0.45, sc + hw + 0.45, 0.0, 3.7, 0.22)
    h.pane("Frame", w, sc - hw, sc + hw, 0.05, 3.55, 0.26)
    h.pane("EnterGlow", w, sc - hw + 0.18, sc + hw - 0.18, 0.12, 3.42, 0.3)
    h.pane("EnterGlass", w, sc - hw + 0.34, sc + hw - 0.34, 0.28, 3.28, 0.34)
    for dx in (-hw * 0.55, -hw * 0.2, hw * 0.2, hw * 0.55):
        if abs(dx) < hw - 0.4:
            h.pane("Frame", w, sc + dx - 0.055, sc + dx + 0.055, 0.28, 3.28, 0.38)
    h.pane("Warm", w, sc - hw + 0.34, sc + hw - 0.34, 3.34, 3.46, 0.34) if False else None
    # the lettering over the first terrace beam (dark letters on the concrete)
    h.text(w, sc, z1 - 0.52, 0.46, "NATIONAL THEATRE", "Board", 2.62, most=min(w.len * 0.5, 15.0))
    h.text(w, sc, z3 - 0.53, 0.5, "ROYAL NATIONAL THEATRE", "Board", 2.02, most=min(w.len * 0.55, 17.0))
    # big exhibition banners hanging on the upper foyer
    if w.len > 16:
        for k, (dx, mat, art) in enumerate(((0.0, "BannerY", "Board"), (-0.26, "BannerR", "White"))):
            bx = sc + dx * w.len
            zt = z2 + 2.0 + k * 0.4
            zb = z3 - 0.9 - k * 0.5
            h.pane(mat, w, bx - 1.5, bx + 1.5, zb, zt, 2.2)
            h.pane(art, w, bx - 1.1, bx + 1.1, zb + 0.7, zt - 0.7, 2.24)
            h.pane("BannerB", w, bx - 1.1, bx + 1.1, zb + 0.25, zb + 0.55, 2.24)
    # ---- roof deck, fly towers, glass drum, plant and roof details
    h.lid("Roof", p, z3)
    h.ring("Trim", list(p.exterior.coords)[:-1], 0, 0.3, z3 - 0.02, z3 + 0.5)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # the two fly towers: concrete boxes with vertical fins and louvred plant tops
    for (iu, iv, L, Wd, hh, fin) in ((0.16, -0.1, min(27.0, long * 0.44), min(18.0, wide * 0.42), 15.2, 1.55),
                                     (-0.2, 0.12, min(15.0, long * 0.26), min(12.0, wide * 0.28), 9.2, 1.5)):
        q = c + u * (long * iu) + v * (wide * iv)
        h.block("Concrete", (q.x, q.y), u, L, Wd, z3 - 0.3, z3 + hh)
        h.block("Concrete2", (q.x, q.y), u, L + 0.7, Wd + 0.7, z3 + hh, z3 + hh + 0.55)
        h.block("Roof", (q.x, q.y), u, L - 0.5, Wd - 0.5, z3 + hh + 0.55, z3 + hh + 0.68)
        # vertical fins on the long faces and ends
        nf = int(L / fin)
        for k in range(nf + 1):
            fx = q.x + u.x * (-L / 2 + L * k / nf)
            fy = q.y + u.y * (-L / 2 + L * k / nf)
            for sgn in (-1, 1):
                px, py = fx + v.x * sgn * (Wd / 2 + 0.14), fy + v.y * sgn * (Wd / 2 + 0.14)
                h.block("Concrete2", (px, py), u, 0.34, 0.34, z3 + 0.4, z3 + hh - 1.2)
        ne = int(Wd / fin)
        for k in range(ne + 1):
            fy = q.y + u.y * 0 + v.y * (-Wd / 2 + Wd * k / ne)
            fx = q.x + v.x * (-Wd / 2 + Wd * k / ne)
            for sgn in (-1, 1):
                px, py = fx + u.x * sgn * (L / 2 + 0.14), fy + u.y * sgn * (L / 2 + 0.14)
                h.block("Concrete2", (px, py), v, 0.34, 0.34, z3 + 0.4, z3 + hh - 1.2)
        # louvre band and rooftop plant
        h.block("ConcreteDk", (q.x, q.y), u, L * 0.55, Wd * 0.5, z3 + hh + 0.68, z3 + hh + 1.5)
        h.block("Vent", (q.x, q.y), u, L * 0.4, Wd * 0.36, z3 + hh + 1.5, z3 + hh + 2.0)
    # the round glazed drum on the riverside corner, with mullions and red banners
    qd = c + u * (long * 0.02) + v * (wide * 0.33)
    Rd = min(6.6, wide * 0.17)
    if Rd > 3.5:
        NG = 20
        h.prism("Glass", h.ngon(NG, Rd, qd.x, qd.y), z3 - 0.2, z3 + 6.6)
        h.prism("Trim", h.ngon(NG, Rd + 0.3, qd.x, qd.y), z3 + 6.6, z3 + 7.0)
        h.prism("Roof", h.ngon(NG, Rd - 0.6, qd.x, qd.y), z3 + 7.0, z3 + 7.25)
        for k in range(NG):
            a = 2 * math.pi * k / NG
            px, py = qd.x + (Rd + 0.07) * math.cos(a), qd.y + (Rd + 0.07) * math.sin(a)
            h.block("Frame", (px, py), Vector((-math.sin(a), math.cos(a))), 0.16, 0.14, z3, z3 + 6.6)
        for zz in (z3 + 2.4, z3 + 4.8):
            wd_ = h.wall((qd.x - Rd - 0.1, qd.y), (qd.x + Rd + 0.1, qd.y))
        for k in range(4):
            a = math.radians(200 + k * 70)
            nx, ny = math.cos(a), math.sin(a)
            tx, ty = -ny, nx
            cx2, cy2 = qd.x + nx * (Rd + 0.16), qd.y + ny * (Rd + 0.16)
            pts = [(cx2 - tx * 0.9, cy2 - ty * 0.9, z3 + 1.0), (cx2 + tx * 0.9, cy2 + ty * 0.9, z3 + 1.0),
                   (cx2 + tx * 0.9, cy2 + ty * 0.9, z3 + 5.4), (cx2 - tx * 0.9, cy2 - ty * 0.9, z3 + 5.4)]
            h.face("BannerR", pts, (nx, ny, 0))
        # glazed entrance drum at pavement level beneath it
        h.prism("GlassDk", h.ngon(NG, Rd * 0.82, qd.x, qd.y), 0.0, z3 - 0.2)
        h.prism("Concrete2", h.ngon(NG, Rd * 0.9, qd.x, qd.y), z3 - 0.75, z3 - 0.3)
    # roof plant, ducts and rooflights
    for k, (iu, iv, l, wd, hh) in enumerate(((-0.05, 0.26, 5.5, 3.0, 1.4), (0.3, 0.24, 4.0, 2.4, 1.0), (-0.3, -0.22, 3.6, 2.2, 0.9))):
        q = c + u * (long * iu) + v * (wide * iv)
        h.block("Vent", (q.x, q.y), u, l, wd, z3, z3 + hh)
        h.block("Metal", (q.x, q.y), u, l * 0.66, wd * 0.6, z3 + hh, z3 + hh + 0.14)
    # three flagpoles and flags beside the riverside terrace
    qf = c + u * (long * 0.42) + v * (wide * 0.3)
    for k in range(3):
        px, py = qf.x + u.x * k * 1.6, qf.y + u.y * k * 1.6
        h.box("Steel", px - 0.06, px + 0.06, py - 0.06, py + 0.06, 0.0, 11.0 + k * 0.6)
        h.face(("BannerR", "BannerB", "BannerY")[k], [(px, py, 9.6 + k * 0.6), (px + 1.5, py + 0.3, 9.4 + k * 0.6),
                                                       (px + 1.5, py + 0.3, 10.6 + k * 0.6), (px, py, 10.8 + k * 0.6)], (0.2, -1, 0))


def nt_interior(b):
    """The Olivier auditorium cutaway: a timber thrust stage projecting into banks of blue
    seats on stepped concrete terraces wrapping round it, the drum revolve, concrete fly tower
    walls with steel lighting bars and lamps, and the Exit doorway on the concrete landing."""
    W = 12.4
    yb, yf = -12.4, 21.4
    z_ceil = 16.8
    # floor slab, stage deck and thrust apron
    sbox(b, "Concrete2", -W - 0.3, W + 0.3, yb - 0.6, yf + 0.3, -0.35, 0.12)
    thrust = [(-8.0, yf), (8.0, yf), (8.0, 8.0), (7.4, 6.0), (6.2, 4.2), (4.4, 2.8), (2.4, 1.8), (0.0, 1.45),
              (-2.4, 1.8), (-4.4, 2.8), (-6.2, 4.2), (-7.4, 6.0), (-8.0, 8.0)]
    prism(b, "Stage", thrust, 0.12, 1.2, bottom=False, top=True)
    # stage front fascia (dark timber)
    for i in range(len(thrust) - 3):
        (xa, ya), (xb, yb2) = thrust[2 + i], thrust[3 + i]
        b.quad("StageDk", [(xa, ya, 0.12), (xb, yb2, 0.12), (xb, yb2, 1.2), (xa, ya, 1.2)])
    # drum revolve on the thrust and trap doors
    disc(b, "StageDk", 0.0, 6.0, 1.215, 2.45, n=24, down=False)
    ring_face(b, "Steel", 0.0, 6.0, 1.225, 2.1, 2.42, n=24, down=False)
    disc(b, "Stage", 0.0, 6.0, 1.225, 1.9, n=24, down=False)
    sbox(b, "StageDk", -0.55, 0.55, 4.6, 5.55, 1.225, 1.245)
    sbox(b, "StageDk", 2.6, 3.5, 9.5, 10.6, 1.225, 1.245)
    # back wall, stage house side walls, ceiling grid and fly bars
    sbox(b, "Concrete", -W - 0.3, W + 0.3, yf, yf + 0.35, 0, z_ceil + 0.4)
    for sgn in (-1, 1):
        x0, x1 = (W, W + 0.3) if sgn > 0 else (-W - 0.3, -W)
        sbox(b, "Concrete", x0, x1, yb, yf + 0.35, 0, z_ceil + 0.4)
        # height-reducing upper side walls that frame the fly tower
        xa, xb = sorted((sgn * 9.6, sgn * 9.9))
        sbox(b, "Concrete", xa, xb, 8.0, yf, 1.2, z_ceil + 0.2)
    sbox(b, "ConcreteDk", -W, W, 8.2, 8.5, 1.2, z_ceil + 0.2) if False else None
    # steel lighting bars with lamps in the fly tower and over the stage
    for zbar in (13.4, 14.8, 15.9):
        for yy in (10.5, 14.0, 17.5):
            sbox(b, "Steel", -9.3, 9.3, yy - 0.09, yy + 0.09, zbar, zbar + 0.18)
            for k in range(5):
                xx = -8.0 + 4.0 * k
                sbox(b, "Dark", xx - 0.18, xx + 0.18, yy - 0.2, yy + 0.2, zbar - 0.38, zbar)
                sbox(b, "Light", xx - 0.11, xx + 0.11, yy - 0.13, yy + 0.13, zbar - 0.56, zbar - 0.38)
    sbox(b, "Concrete", -W, W, 8.0, yf + 0.35, z_ceil, z_ceil + 0.35)
    # board-marked concrete wall panels and acoustic fins on the back wall
    for k in range(9):
        xx = -8.4 + k * 2.1
        sbox(b, "ConcreteDk", xx - 0.12, xx + 0.12, yf - 0.16, yf, 1.4, z_ceil)
        sbox(b, "Concrete2", xx - 0.5, xx + 0.5, yf - 0.06, yf, 3.0, 8.2)
    # onstage set: steel portal frame, timber platforms, steps and a painted backdrop panel
    for sx in (-5.5, 5.5):
        sbox(b, "Steel", sx - 0.13, sx + 0.13, 17.0, 17.3, 1.2, 11.8)
    sbox(b, "Steel", -5.7, 5.7, 17.0, 17.3, 11.5, 11.8)
    sbox(b, "ConcreteDk", -5.0, 5.0, yf - 0.2, yf - 0.05, 1.2, 11.2)
    sbox(b, "Art", -3.6, -0.4, yf - 0.24, yf - 0.18, 3.0, 8.5)
    sbox(b, "Art2", 0.4, 3.6, yf - 0.24, yf - 0.18, 2.4, 7.8)
    sbox(b, "Wood", -2.4, -0.2, 11.0, 12.8, 1.2, 1.85)
    sbox(b, "WoodDk", -2.4, -0.2, 11.0, 12.8, 1.85, 1.95)
    sbox(b, "Wood", 1.5, 3.3, 12.4, 14.0, 1.2, 2.6)
    sbox(b, "WoodDk", 1.5, 3.3, 12.4, 14.0, 2.6, 2.7)
    sbox(b, "StageDk", -3.2, -1.2, 9.6, 10.3, 1.2, 1.6)
    # amphitheatre banks: stepped concrete terraces wrapping the thrust stage
    NROW = 9
    for sgn in (-1, 1):
        for i in range(NROW):
            d0 = 8.3 + i * 0.46
            d1 = d0 + 0.46
            xa, xb = (sgn * d0, sgn * d1)
            xa, xb = sorted((xa, xb))
            zt = 0.62 + i * 0.56
            # y range narrows slightly toward the stage in a fan
            y0 = -9.4 + i * 0.12
            y1 = 9.5 - i * 0.18
            sbox(b, "Concrete2" if i % 2 else "Concrete", xa, xb, y0, y1, 0.12, zt)
            # seat bench on the terrace, facing the stage
            if sgn < 0:
                bench_y(b, y0 + 0.4, y1 - 0.3, xa + 0.02, zt, face=1, mat="Seat", back="SeatDk", depth=0.42, arms=8)
            else:
                bench_y(b, y0 + 0.4, y1 - 0.3, xb - 0.44, zt, face=-1, mat="Seat", back="SeatDk", depth=0.42, arms=8)
            # concrete end cheek
            sbox(b, "ConcreteDk", xa - 0.02 if sgn < 0 else xb - 0.02, xa + 0.04 if sgn < 0 else xb + 0.04, y0 - 0.12, y1 + 0.12, 0.12, zt + 0.08)
    # rear bank of six terraced rows with a central concrete aisle and steps
    for j in range(6):
        ya0 = -9.2 - (j + 1) * 0.46
        ya1 = -9.2 - j * 0.46
        zt = 0.62 + j * 0.56
        for xa, xb in ((-12.5, -0.85), (0.85, 12.5)):
            sbox(b, "Concrete" if j % 2 else "Concrete2", xa, xb, ya0, ya1, 0.12, zt)
            bench_x(b, xa + 0.4, xb - 0.4, ya1 - 0.44, zt, face=1, mat="Seat", back="SeatDk", depth=0.42, arms=6)
        # centre stair treads
        sbox(b, "ConcreteDk", -0.85, 0.85, ya0, ya1, 0.12, zt - 0.26)
    # side cheek walls at the cut ends of the banks
    for sgn in (-1, 1):
        xa, xb = sorted((sgn * 12.45, sgn * 12.75))
        sbox(b, "Concrete", xa, xb, -12.4, -9.2, 0.12, 4.2)
    # concrete landing across the front with the Exit doorway and sign
    sbox(b, "Concrete2", -W - 0.3, W + 0.3, yb - 1.5, yb - 0.6, -0.35, 0.22)
    sbox(b, "ConcreteDk", -W - 0.3, W + 0.3, yb - 0.62, yb - 0.55, 0.12, 0.24)
    b.doorway(8.4, yb - 1.1, "u", 0.9, 2.45, z=0.22)
    exit_sign(b, 8.4, yb - 1.5, 2.78, w=1.05)
    # a few people: two on the stage, one on the front landing, two in the seats
    person(b, -1.6, 7.4, 1.2, shirt="Dress", trousers="Dark")
    person(b, 1.1, 8.2, 1.2, shirt="Dress2", trousers="Dark", high=1.64)
    person(b, 6.6, yb - 1.0, 0.22, shirt="Dress2", trousers="Dark")
    person(b, -10.3, 0.5, 0.62 + 2 * 0.56, shirt="Dress", trousers="Dark", coat="Blue")
    person(b, 10.4, 1.5, 0.62 + 3 * 0.56, shirt="Dress2", trousers="Dark", coat="Art")
    # painted title panel high on the back wall
    sbox(b, "White", -3.2, 3.2, yf - 0.2, yf - 0.08, 12.4, 13.3)
    # the National's black sign over the foyer cut
    sbox(b, "Concrete2", -9.0, 9.0, yb - 1.45, yb - 1.25, 4.9, 5.55)
    sbox(b, "Concrete", -9.0, 9.0, yb - 1.25, yb - 0.6, 5.05, 5.4) if False else None


# ============================================================================== SHAKESPEARE'S GLOBE
GLOBE_COLS = dict(
    Wall="f2ede1", Wall2="ddd5c4", Trim="f7f2e7", Frame="4a3828", Stone="cfc5ae", StoneDk="a89d87", Plinth="8a7f6c",
    Wood="9a7650", WoodDk="3f3023", Thatch="bf9a58", ThatchDk="9c7b44", Slate="54595d", Tile="a34a36", Roof="6f7678",
    Brick="9a5a48", BrickDk="784536", Dark="221f1c", Gold="d5aa42", Letters="f4e6b0", Board="27474d", Marquee="27474d",
    Red="b23a32", White="f6f3ea", Green="4d7d4f", Leaf="4f7c49", LeafLt="679a58", GlassDk="24333a", Glass="34505c",
    Warm="ffe2a8", Iron="2f3437", EnterGlass="4ab0ff", EnterGlow="ffd070", Art="b5573c", Art2="2f6a8a", Art3="e0b345",
    FlagR="c0392b", FlagW="f4f1e8", FlagB="2a4d8f", Plaster="f1ebde")
GLOBE_INT = dict(
    Yard=("b0a48c", 0.9, 0.0), Yard2=("978c77", 0.9, 0.0), Plaster=("f0e9da", 0.86, 0.0), Plaster2=("dbd2be", 0.86, 0.0),
    Timber=("4a3828", 0.86, 0.0), Timber2=("33261b", 0.86, 0.0), Wood=("8e6c46", 0.7, 0.0), WoodDk=("5a422c", 0.8, 0.0),
    Thatch=("c7a35c", 0.95, 0.0), ThatchDk=("9c7b44", 0.95, 0.0), RoofRed=("a34a36", 0.82, 0.0),
    Stage=("7c5a38", 0.6, 0.05), StageDk=("4b3420", 0.6, 0.0), Gold=("d7ad4e", 0.3, 0.8), GoldLt=("efd07c", 0.3, 0.7, 0.25),
    Sky=("5f8ec2", 0.6, 0.0, 0.12), SkyDk=("31527f", 0.6, 0.0), Star=("f4e2a0", 0.4, 0.2, 0.7),
    Curtain=("9b2029", 0.9, 0.0), CurtainDk=("6c131a", 0.9, 0.0), Dark=("231f1b", 0.8, 0.0), Lamp=("ffe2a8", 0.4, 0.0, 1.0),
    Skin=("d8ad8a", 0.8, 0.0), Dress=("3d4d66", 0.8, 0.0), Dress2=("7a3f36", 0.8, 0.0), Hair=("3a2a20", 0.9, 0.0),
    Blue=("3f6f92", 0.7, 0.0), Yellow=("d9b44a", 0.7, 0.0), Green=("4d7d54", 0.8, 0.0), White=("f4f0e4", 0.7, 0.0),
    Leaf=("3f7c4c", 0.8, 0.0), Pot=("5d5f62", 0.5, 0.2), Red=("a3362f", 0.8, 0.0),
    Art=("b5573c", 0.75, 0.0), Art2=("2f6a8a", 0.75, 0.0), Art3=("d9b24a", 0.75, 0.0))


def globe_site():
    s = plot_shape(2151768)
    return s, poly_of(s, 0.3)


def globe_exterior(h, p):
    """Shakespeare's Globe on Bankside as rebuilt in 1997: the brick plinth, three jettied
    timber-framed galleries with white lime-plaster infill and dark oak posts and braces, the
    ring of thatch (open to the sky over the yard), the small lantern with its flag, and the
    gabled timber entrance porch with the name and red banners."""
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    R = max(10.5, min(13.0, min(long, wide) * 0.44))
    N = 16
    def ringp(r, z, phase=0.0):
        return [(cx + r * math.cos(2 * math.pi * i / N + phase), cy + r * math.sin(2 * math.pi * i / N + phase), z) for i in range(N)]
    def poly16(r, phase=0.0):
        return [(cx + r * math.cos(2 * math.pi * i / N + phase), cy + r * math.sin(2 * math.pi * i / N + phase)) for i in range(N)]
    # brick plinth and stone capping
    h.prism("Brick", poly16(R + 0.55), 0.0, 1.75)
    h.ring("Stone", poly16(R + 0.55), -0.28, 0.2, 1.7, 1.98)
    h.ring("BrickDk", poly16(R + 0.56), -0.02, 0.12, 0.55, 0.75)
    # three plastered timber-framed storeys, jettied out as they rise
    tiers = ((1.98, 5.25, R, 0), (5.25, 8.55, R + 0.34, -0.2), (8.55, 11.9, R + 0.66, -0.4))
    for li, (z0, z1, r, sh) in enumerate(tiers):
        h.prism("Wall", poly16(r), z0, z1)
        h.ring("WoodDk", poly16(r + 0.02), -0.02, 0.16, z0, z0 + 0.3)
        h.ring("WoodDk", poly16(r + 0.02), -0.02, 0.16, z1 - 0.3, z1)
        h.ring("WoodDk", poly16(r + 0.02), -0.02, 0.1, (z0 + z1) / 2 - 0.09, (z0 + z1) / 2 + 0.09)
        # corner posts, rails and braces on each of the sixteen bays
        for i in range(N):
            a = 2 * math.pi * i / N
            px, py = cx + (r + 0.05) * math.cos(a), cy + (r + 0.05) * math.sin(a)
            h.prism("WoodDk", h.ngon(4, 0.2, px, py, a + math.pi / 4), z0, z1)
        for i in range(N):
            a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
            p0 = (cx + (r + 0.04) * math.cos(a0), cy + (r + 0.04) * math.sin(a0))
            p1 = (cx + (r + 0.04) * math.cos(a1), cy + (r + 0.04) * math.sin(a1))
            w = h.wall(p0, p1)
            mid = w.len / 2
            if li == 0:
                # ground storey: dark arched openings and doors between the posts
                if i % 2 == 0:
                    h.pane("WoodDk", w, 0.55, w.len - 0.55, 0.35, 3.0, 0.05)
                    h.pane("GlassDk" if (i // 2) % 3 else "Warm", w, 0.72, w.len - 0.72, 0.55, 2.85, 0.1)
                    h.pane("WoodDk", w, mid - 0.04, mid + 0.04, 0.55, 2.85, 0.14)
            else:
                # upper galleries: timber-framed plaster panels, some with leaded windows
                if i % 3 != 0:
                    h.pane("WoodDk", w, mid - 0.55, mid + 0.55, z0 + 0.95, z1 - 0.65, 0.05)
                    h.pane("GlassDk" if (i + li) % 4 else "Warm", w, mid - 0.45, mid + 0.45, z0 + 1.05, z1 - 0.75, 0.1)
                    h.pane("WoodDk", w, mid - 0.035, mid + 0.035, z0 + 1.05, z1 - 0.75, 0.14)
                    h.pane("WoodDk", w, mid - 0.45, mid + 0.45, (z0 + z1) / 2 - 0.03, (z0 + z1) / 2 + 0.03, 0.14)
                # diagonal oak braces in alternate bays
                if (i + li) % 3 == 1:
                    q0 = (cx + (r + 0.11) * math.cos(a0 + 0.12), cy + (r + 0.11) * math.sin(a0 + 0.12))
                    q1 = (cx + (r + 0.11) * math.cos(a1 - 0.12), cy + (r + 0.11) * math.sin(a1 - 0.12))
                    nx, ny = math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)
                    tx, ty = -ny, nx
                    def br(z_a, z_b):
                        h.face("WoodDk", [(q0[0] - tx * 0.1, q0[1] - ty * 0.1, z_a), (q0[0] + tx * 0.1, q0[1] + ty * 0.1, z_a),
                                          (q1[0] + tx * 0.1, q1[1] + ty * 0.1, z_b), (q1[0] - tx * 0.1, q1[1] - ty * 0.1, z_b)], (nx, ny, 0))
                    br(z0 + 0.35, z1 - 0.4) if (i + li) % 2 == 0 else br(z1 - 0.4, z0 + 0.35)
    # thatched ring roof: outer slope, ridge cap and the inner slope facing the yard
    def slope(mat, ra, za, rb, zb, up):
        for i in range(N):
            a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
            pts = [(cx + ra * math.cos(a0), cy + ra * math.sin(a0), za), (cx + ra * math.cos(a1), cy + ra * math.sin(a1), za),
                   (cx + rb * math.cos(a1), cy + rb * math.sin(a1), zb), (cx + rb * math.cos(a0), cy + rb * math.sin(a0), zb)]
            am = (a0 + a1) / 2
            h.face(mat, pts, (math.cos(am) * (0.2 if up else -0.3), math.sin(am) * (0.2 if up else -0.3), 1.0 if up else -1.0))
    slope("Thatch", R + 2.0, 11.55, R + 0.62, 15.45, True)
    slope("Thatch", R + 2.05, 11.4, R + 1.98, 11.58, True)
    # ridge cap between the outer top and the inner top
    slope("ThatchDk", R + 0.62, 15.45, R - 0.55, 15.55, True)
    slope("ThatchDk", R - 0.55, 15.55, R - 3.05, 12.25, False)
    # inner galleries of the yard, visible from above and in the open centre
    RI = R - 3.0
    for li, (z0, z1, r, _) in enumerate(tiers):
        h.prism("Wall2", poly16(RI, 0.0), z0 + 0.5, z1 + 0.5) if False else None
        # inner gallery wall and front with posts
        for i in range(N):
            a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
            pa = (cx + RI * math.cos(a0), cy + RI * math.sin(a0))
            pb = (cx + RI * math.cos(a1), cy + RI * math.sin(a1))
            h.face("Wall2", [(pa[0], pa[1], z0), (pb[0], pb[1], z0), (pb[0], pb[1], z1 + 0.6), (pa[0], pa[1], z1 + 0.6)], (-math.cos(a0), -math.sin(a0), 0))
            px, py = cx + (RI - 0.08) * math.cos(a0), cy + (RI - 0.08) * math.sin(a0)
            h.prism("WoodDk", h.ngon(4, 0.17, px, py, a0 + math.pi / 4), z0, z1 + 0.6)
        h.ring("WoodDk", poly16(RI - 0.02), -0.14, 0.02, z0 + 0.45, z0 + 0.68)
    # yard floor and a simplified stage with its pillars and painted canopy (seen from above)
    h.prism("StoneDk", poly16(RI - 0.15), 0.0, 0.35)
    h.prism("Path" if "Path" in h.names else "Stone", h.ngon(14, RI - 2.0, cx, cy), 0.35, 0.38)
    h.box("WoodDk", cx - 4.4, cx + 4.4, cy + 1.4, cy + 8.2, 0.3, 1.55)
    for sx in (-3.7, 3.7):
        h.box("Wood", cx + sx - 0.2, cx + sx + 0.2, cy + 2.0, cy + 2.4, 1.55, 8.2)
    h.box("Gold", cx + 3.7 - 0.28, cx + 3.7 + 0.28, cy + 1.92, cy + 2.48, 1.55, 1.75)
    h.box("Gold", cx - 3.7 - 0.28, cx - 3.7 + 0.28, cy + 1.92, cy + 2.48, 1.55, 1.75)
    h.box("SkyDk" if "SkyDk" in h.names else "Art2", cx - 4.7, cx + 4.7, cy + 1.1, cy + 8.6, 8.2, 8.55)
    h.box("Gold", cx - 4.8, cx + 4.8, cy + 1.05, cy + 8.65, 8.55, 8.68)
    h.box("Wood", cx - 4.9, cx + 4.9, cy + 8.1, cy + 8.9, 0.3, 9.6)
    # the small thatched lantern / flag turret on the roof ridge
    lx, ly = cx + 0.0, cy + R * 0.45
    h.prism("WoodDk", h.ngon(8, 1.1, lx, ly), 15.2, 17.3)
    h.prism("Wall", h.ngon(8, 0.95, lx, ly), 15.5, 16.8) if False else None
    h.cone("Lead" if "Lead" in h.names else "Slate", [(lx + 1.35 * math.cos(2 * math.pi * k / 8), ly + 1.35 * math.sin(2 * math.pi * k / 8), 17.3) for k in range(8)], (lx, ly, 19.4))
    h.box("WoodDk", lx - 0.05, lx + 0.05, ly - 0.05, ly + 0.05, 19.3, 21.4)
    h.face("FlagR", [(lx + 0.05, ly, 21.3), (lx + 1.5, ly + 0.1, 21.2), (lx + 1.5, ly + 0.1, 20.5), (lx + 0.05, ly, 20.4)], (0.5, -1, 0))
    h.face("FlagW", [(lx + 0.05, ly + 0.02, 20.42), (lx + 1.5, ly + 0.12, 20.52), (lx + 1.5, ly + 0.12, 20.18), (lx + 0.05, ly + 0.02, 20.08)], (0.5, -1, 0))
    # gabled timber entrance porch on the south bay, with glowing doors, name board and lantern
    k = N * 3 // 4  # angle 270 deg, facing south
    a = 2 * math.pi * k / N
    nx, ny = math.cos(a), math.sin(a)
    tx, ty = -ny, nx
    def P(d, s, z):
        return (cx + nx * d + tx * s, cy + ny * d + ty * s, z)
    r0 = R + 0.78
    h.prism("Stone", [P(r0 - 0.2, -2.6, 0)[:2], P(r0 + 3.3, -2.6, 0)[:2], P(r0 + 3.3, 2.6, 0)[:2], P(r0 - 0.2, 2.6, 0)[:2]], 0.0, 0.55)
    h.prism("StoneDk", [P(r0 + 1.2, -2.3, 0)[:2], P(r0 + 3.3, -2.3, 0)[:2], P(r0 + 3.3, 2.3, 0)[:2], P(r0 + 1.2, 2.3, 0)[:2]], 0.0, 1.05)
    # timber posts, gable plaster and beams
    for s in (-2.15, 2.15):
        for d in (r0 + 0.45, r0 + 3.0):
            h.prism("WoodDk", h.ngon(4, 0.2, P(d, s, 0)[0], P(d, s, 0)[1], a + math.pi / 4), 0.55, 4.75)
        h.face("WoodDk", [P(r0 + 0.45, s, 2.75), P(r0 + 3.0, s, 2.75), P(r0 + 3.0, s, 2.98), P(r0 + 0.45, s, 2.98)], (tx * (1 if s > 0 else -1), ty * (1 if s > 0 else -1), 0))
    # red glowing door in the shell behind the porch
    d0 = r0 - 0.02
    pts_glow = [P(d0, -1.35, 0.55), P(d0, 1.35, 0.55), P(d0, 1.35, 4.35), P(d0, -1.35, 4.35)]
    h.face("EnterGlow", pts_glow, (nx, ny, 0))
    h.face("EnterGlass", [P(d0 + 0.03, -1.1, 0.75), P(d0 + 0.03, 1.1, 0.75), P(d0 + 0.03, 1.1, 4.1), P(d0 + 0.03, -1.1, 4.1)], (nx, ny, 0))
    for s in (-0.55, 0.0, 0.55):
        h.face("WoodDk", [P(d0 + 0.05, s - 0.05, 0.75), P(d0 + 0.05, s + 0.05, 0.75), P(d0 + 0.05, s + 0.05, 4.1), P(d0 + 0.05, s - 0.05, 4.1)], (nx, ny, 0))
    # front gable plaster triangle and timber gable beams
    gz0, gz1, gr = 4.75, 5.05, 7.35
    gd = r0 + 3.02
    h.face("Wall", [P(gd, -2.15, gz0), P(gd, 2.15, gz0), P(gd, 0.0, gr)], (nx, ny, 0))
    for s in (-2.15, 2.15):
        h.face("WoodDk", [P(gd, s, gz0), P(gd, s, gz1), P(gd, 0.0, gr + 0.1), P(gd, 0.0, gr - 0.15)], (nx, ny, 0))
    h.face("WoodDk", [P(gd, -2.15, gz0 + 0.42), P(gd, 2.15, gz0 + 0.42), P(gd, 2.15, gz0 + 0.62), P(gd, -2.15, gz0 + 0.62)], (nx, ny, 0))
    h.face("WoodDk", [P(gd, -0.07, gz0), P(gd, 0.07, gz0), P(gd, 0.07, gr - 0.1), P(gd, -0.07, gr - 0.1)], (nx, ny, 0))
    # pitched tile roof over the porch
    ra, rb, rt, rr = r0 - 0.25, r0 + 3.55, 4.72, 7.75
    for sgn in (-1, 1):
        e0, e1 = (ra, sgn * 2.75, rt), (rb, sgn * 2.75, rt)
        r0_, r1_ = (ra, 0.0, rr), (rb, 0.0, rr)
        h.face("Tile", [P(e0[0], e0[1], e0[2]), P(e1[0], e1[1], e1[2]), P(r1_[0], r1_[1], r1_[2]), P(r0_[0], r0_[1], r0_[2])], (tx * sgn * 0.6, ty * sgn * 0.6, 1.0))
        h.face("WoodDk", [P(e0[0] - 0.0, e0[1], e0[2]), P(e1[0], e1[1], e1[2]), P(e1[0], e1[1], e1[2] - 0.18), P(e0[0], e0[1], e0[2] - 0.18)], (tx * sgn, ty * sgn, 0))
    h.face("WoodDk", [P(ra, 0, rr - 0.1), P(ra + 0.2, 0, rr - 0.1), P(rb, 0, rr - 0.1), P(rb, 0, rr - 0.1)] if False else
           [P(ra, 0.0, rr + 0.06), P(rb, 0.0, rr + 0.06), P(rb, 0.14, rr - 0.05), P(ra, 0.14, rr - 0.05)], (0, nx, 0.4))
    # name board over the porch opening, with glowing gold lettering
    wb = h.wall((P(gd, 2.1, 0)[0], P(gd, 2.1, 0)[1]), (P(gd, -2.1, 0)[0], P(gd, -2.1, 0)[1]))
    h.pane("Board", wb, 0.15, wb.len - 0.15, 4.72, 5.42, 0.1)
    h.pane("Gold", wb, 0.15, wb.len - 0.15, 4.68, 4.74, 0.12)
    h.text(wb, wb.len / 2, 4.86, 0.4, "SHAKESPEARE'S GLOBE", "Letters", 0.16, most=wb.len - 0.6)
    # hanging lantern in the porch and two red banners outside on poles
    h.box("Iron", *[v for v in ((min(P(r0 + 1.5, 0, 0)[0], P(r0 + 1.5, 0, 0)[0] + 0.1)), (max(P(r0 + 1.5, 0, 0)[0], P(r0 + 1.5, 0, 0)[0] + 0.1)))], *[v for v in ((min(P(r0 + 1.5, 0, 0)[1], P(r0 + 1.5, 0, 0)[1] + 0.1)), (max(P(r0 + 1.5, 0, 0)[1], P(r0 + 1.5, 0, 0)[1] + 0.1)))], 3.6, 4.75) if False else None
    for ang, col in ((math.radians(205), "Red"), (math.radians(335), "Red")):
        bx, by = cx + (R + 2.9) * math.cos(ang), cy + (R + 2.9) * math.sin(ang)
        h.box("WoodDk", bx - 0.07, bx + 0.07, by - 0.07, by + 0.07, 0.0, 8.4)
        bnx, bny = math.cos(ang), math.sin(ang)
        btx, bty = -bny, bnx
        def B(s, z):
            return (bx + btx * s, by + bty * s, z)
        h.face(col, [B(-0.85, 3.1), B(0.85, 3.1), B(0.85, 7.4), B(-0.85, 7.4)], (bnx, bny, 0))
        h.face("White", [B(-0.55, 4.5), B(0.55, 4.5), B(0.55, 6.2), B(-0.55, 6.2)], (bnx + 0.01, bny + 0.01, 0))
        h.face("White", [B(-0.55, 3.5), B(0.55, 3.5), B(0.55, 4.0), B(-0.55, 4.0)], (bnx + 0.01, bny + 0.01, 0))
    # notice boards on the brick plinth beside the porch
    for s in (-3.6, 3.6):
        px, py = P(R + 0.62, s, 0)[0], P(R + 0.62, s, 0)[1]
        h.face("Board", [P(R + 0.66, s - 0.55, 0.55), P(R + 0.66, s + 0.55, 0.55), P(R + 0.66, s + 0.55, 1.55), P(R + 0.66, s - 0.55, 1.55)], (nx, ny, 0))
        h.face("Red", [P(R + 0.69, s - 0.42, 0.68), P(R + 0.69, s + 0.42, 0.68), P(R + 0.69, s + 0.42, 1.42), P(R + 0.69, s - 0.42, 1.42)], (nx, ny, 0))


def globe_interior(b):
    """Inside the Globe: the open yard with its cobbled ground, three timbered galleries round
    it (plaster panels, painted red balustrades, oak posts and rails), the stage with its
    painted heavens held on two great pillars, the tiring-house wall with doors and balcony,
    groundlings standing in the yard, players on the stage, and the Exit gate at the left."""
    R_out = 9.9
    R_in = 5.9
    R_roof_out = 10.8
    # yard floor: big circular slab with a darker ring near the galleries
    NG = 24
    prism(b, "Yard2", [(R_out * math.cos(2 * math.pi * k / NG), R_out * math.sin(2 * math.pi * k / NG)) for k in range(NG)], -0.2, 0.12)
    disc(b, "Yard", 0.0, 0.0, 0.135, 7.4, n=28, down=False)
    ring_face(b, "Yard2", 0.0, 0.0, 0.145, R_in - 1.1, R_in - 0.2, n=28, down=False)
    # built arc of galleries: leave the south front open for the cutaway camera
    A0, A1 = math.radians(-56), math.radians(236)
    NSEG = 26
    levels = ((1.95, 3.25), (5.35, 3.25), (8.75, 3.25))
    # back wall of galleries round the built arc
    for k in range(NSEG):
        a0 = A0 + (A1 - A0) * k / NSEG
        a1 = A0 + (A1 - A0) * (k + 1) / NSEG
        for sgn, rr in ((0, R_out),):
            p0 = (rr * math.cos(a0), rr * math.sin(a0))
            p1 = (rr * math.cos(a1), rr * math.sin(a1))
            b.quad("Plaster", [(p0[0], p0[1], 0.1), (p1[0], p1[1], 0.1), (p1[0], p1[1], 12.6), (p0[0], p0[1], 12.6)])
    # gallery decks, fronts, rails, interior back-wall panels and posts
    for li, (z0, hh) in enumerate(levels):
        for k in range(NSEG):
            a0 = A0 + (A1 - A0) * k / NSEG
            a1 = A0 + (A1 - A0) * (k + 1) / NSEG
            def pt(r, a, z):
                return (r * math.cos(a), r * math.sin(a), z)
            amid = (a0 + a1) / 2
            out = (math.cos(amid), math.sin(amid), 0)
            # deck top (timber), underside and inner fascia
            b.quad("Wood", [pt(R_in, a0, z0), pt(R_out, a0, z0), pt(R_out, a1, z0), pt(R_in, a1, z0)])
            b.quad("Timber2", [pt(R_in, a1, z0 - 0.24), pt(R_out, a1, z0 - 0.24), pt(R_out, a0, z0 - 0.24), pt(R_in, a0, z0 - 0.24)])
            b.quad("Timber", [pt(R_in, a0, z0 - 0.24), pt(R_in, a1, z0 - 0.24), pt(R_in, a1, z0), pt(R_in, a0, z0)])
            # painted balustrade panel at the front edge with timber rails
            b.quad("RoofRed" if (k + li) % 3 else "Plaster2", [pt(R_in, a0, z0 + 0.14), pt(R_in, a1, z0 + 0.14), pt(R_in, a1, z0 + 0.96), pt(R_in, a0, z0 + 0.96)])
            b.quad("Timber", [pt(R_in - 0.02, a0, z0 + 0.96), pt(R_in - 0.06, a1, z0 + 0.96), pt(R_in - 0.06, a1, z0 + 1.1), pt(R_in - 0.02, a0, z0 + 1.1)])
            b.quad("Timber", [pt(R_in - 0.02, a0, z0), pt(R_in - 0.02, a1, z0), pt(R_in, a1, z0 + 0.16), pt(R_in, a0, z0 + 0.16)])
            # back wall panels between posts: red recesses and white plaster
            if k % 2 == 0:
                b.quad("RoofRed", [pt(R_out - 0.07, a0 + 0.06, z0 + 1.05), pt(R_out - 0.07, a1 - 0.06, z0 + 1.05), pt(R_out - 0.07, a1 - 0.06, z0 + hh - 0.35), pt(R_out - 0.07, a0 + 0.06, z0 + hh - 0.35)])
        # posts on the back wall and at the front edge of the galleries
        for k in range(NSEG + 1):
            a = A0 + (A1 - A0) * k / NSEG
            for rr, w in ((R_out - 0.05, 0.16), (R_in - 0.02, 0.13)):
                xx, yy = rr * math.cos(a), rr * math.sin(a)
                sbox(b, "Timber", xx - w, xx + w, yy - w, yy + w, z0 - 0.2, z0 + hh + 0.25)
            xx, yy = (R_out - 0.05) * math.cos(a), (R_out - 0.05) * math.sin(a)
            sbox(b, "Timber", xx - 0.19, xx + 0.19, yy - 0.19, yy + 0.19, 0.1, 12.6)
        # gallery rails around the back wall and the mid-height of each storey
        for rr, d in ((R_out - 0.08, 0.14),):
            for zz in (z0 + hh - 0.32, z0 + hh * 0.5):
                for k in range(NSEG):
                    a0 = A0 + (A1 - A0) * k / NSEG
                    a1 = A0 + (A1 - A0) * (k + 1) / NSEG
                    p0 = ((rr - d) * math.cos(a0), (rr - d) * math.sin(a0))
                    p1 = ((rr - d) * math.cos(a1), (rr - d) * math.sin(a1))
                    am = (a0 + a1) / 2
                    b.quad("Timber", [(p0[0], p0[1], zz), (p1[0], p1[1], zz), (p1[0], p1[1], zz + 0.2), (p0[0], p0[1], zz + 0.2)])
    # the roof ring over the galleries: thatch underside (and top)
    for k in range(NSEG):
        a0 = A0 + (A1 - A0) * k / NSEG
        a1 = A0 + (A1 - A0) * (k + 1) / NSEG
        def pt(r, a, z):
            return (r * math.cos(a), r * math.sin(a), z)
        # underside thatch slope from the outer eaves to the inner ring
        b.quad("ThatchDk", [pt(R_out - 0.2, a0, 12.55), pt(R_in - 0.5, a0, 14.2), pt(R_in - 0.5, a1, 14.2), pt(R_out - 0.2, a1, 12.55)])
        # top of the thatch (seen above the cut)
        b.quad("Thatch", [pt(R_roof_out, a0, 12.4), pt(R_roof_out, a1, 12.4), pt(R_in - 0.3, a1, 14.6), pt(R_in - 0.3, a0, 14.6)])
        # timber eave beam
        b.quad("Timber", [pt(R_out - 0.16, a0, 12.25), pt(R_out - 0.16, a1, 12.25), pt(R_out - 0.16, a1, 12.55), pt(R_out - 0.16, a0, 12.55)])
    # ---- the stage at the north: deck, front panel, pillars, painted heavens and tiring house
    sx0, sx1, sy0, sy1 = -4.8, 4.8, 3.7, 10.2
    sbox(b, "Stage", sx0, sx1, sy0, sy1, 0.92, 1.45)
    sbox(b, "StageDk", sx0 - 0.12, sx1 + 0.12, sy0 - 0.1, sy0 + 0.08, 0.1, 0.95)
    sbox(b, "StageDk", sx0, sx1, sy0, sy1, 0.1, 0.92)
    # painted front panel with gold columns and diamond
    sbox(b, "Plaster2", sx0 + 0.3, sx1 - 0.3, sy0 - 0.14, sy0 - 0.02, 0.18, 0.88)
    for i in range(7):
        xx = sx0 + 0.5 + (sx1 - sx0 - 1.0) * i / 6
        sbox(b, "Timber", xx - 0.07, xx + 0.07, sy0 - 0.18, sy0 - 0.12, 0.18, 0.88)
    # two great marbled pillars carrying the heavens
    for sxp in (sx0 + 0.75, sx1 - 0.75):
        column(b, "Gold", sxp, sy0 + 0.7, 0.42, 0.1, 0.5, 0.46, n=10)
        column(b, "Wood", sxp, sy0 + 0.7, 0.3, 0.5, 8.45, 0.27, n=12)
        column(b, "Timber", sxp, sy0 + 0.7, 0.34, 2.6, 2.75, 0.32, n=12)
        column(b, "Timber", sxp, sy0 + 0.7, 0.34, 5.6, 5.75, 0.32, n=12)
        column(b, "Gold", sxp, sy0 + 0.7, 0.34, 8.45, 8.72, 0.42, n=10)
    # the painted heavens: a canopy with a blue underside, gold sun, stars and zodiac band
    hx0, hx1, hy0, hy1, hz = sx0 - 0.1, sx1 + 0.1, sy0 - 0.05, sy1 - 0.4, 8.78
    sbox(b, "SkyDk", hx0, hx1, hy0, hy1, hz, hz + 0.22)
    b.quad("Sky", [(hx0 + 0.2, hy0 + 0.15, hz - 0.015), (hx0 + 0.2, hy1 - 0.15, hz - 0.015), (hx1 - 0.2, hy1 - 0.15, hz - 0.015), (hx1 - 0.2, hy0 + 0.15, hz - 0.015)])
    for zz, mat, r_ in ((hz - 0.03, "GoldLt", 2.0), (hz - 0.03, "Gold", 1.15)):
        disc(b, mat, 0.0, (hy0 + hy1) / 2, zz, r_, n=18, down=True)
    for k in range(12):
        t = 2 * math.pi * k / 12
        disc(b, "Star", 3.2 * math.cos(t), (hy0 + hy1) / 2 + 1.8 * math.sin(t), hz - 0.035, 0.16, n=6, down=True)
    # red/gold painted sun rays and edge band
    for (xa, xb, ya, yb) in ((hx0, hx1, hy0, hy0 + 0.15), (hx0, hx1, hy1 - 0.15, hy1), (hx0, hx0 + 0.15, hy0, hy1), (hx1 - 0.15, hx1, hy0, hy1)):
        sbox(b, "Gold", xa, xb, ya, yb, hz - 0.08, hz + 0.02)
    # the tiring-house wall behind the stage: plaster, two doors, balcony with rail, gold trim
    sbox(b, "Plaster2", sx0 - 0.2, sx1 + 0.2, sy1 - 0.2, sy1 + 0.1, 0.1, 9.3)
    sbox(b, "Timber", sx0 - 0.25, sx1 + 0.25, sy1 - 0.24, sy1 - 0.14, 9.15, 9.45)
    for sxd in (-2.7, 2.7):
        sbox(b, "Timber", sxd - 0.72, sxd + 0.72, sy1 - 0.27, sy1 - 0.2, 1.45, 4.35)
        sbox(b, "Dark", sxd - 0.55, sxd + 0.55, sy1 - 0.3, sy1 - 0.24, 1.45, 4.05)
        sbox(b, "Warm" if sxd > 0 else "Curtain", sxd - 0.42, sxd + 0.42, sy1 - 0.33, sy1 - 0.28, 2.6, 3.8) if False else None
    # central opening with curtains and the gallery balcony above it
    sbox(b, "Timber", -1.3, 1.3, sy1 - 0.27, sy1 - 0.2, 1.45, 4.35)
    sbox(b, "Dark", -1.12, 1.12, sy1 - 0.3, sy1 - 0.24, 1.45, 4.05)
    for sxc in (-0.92, 0.92):
        sbox(b, "Curtain" if sxc < 0 else "CurtainDk", sxc - 0.2, sxc + 0.2, sy1 - 0.34, sy1 - 0.28, 1.45, 4.05)
    sbox(b, "Timber", -2.5, 2.5, sy1 - 0.75, sy1 - 0.2, 5.0, 5.22)
    sbox(b, "RoofRed", -2.2, 2.2, sy1 - 0.72, sy1 - 0.66, 5.22, 6.3)
    sbox(b, "Timber", -2.5, 2.5, sy1 - 0.8, sy1 - 0.72, 6.3, 6.56)
    for i in range(7):
        xx = -2.3 + 4.6 * i / 6
        sbox(b, "Timber", xx - 0.06, xx + 0.06, sy1 - 0.8, sy1 - 0.72, 5.22, 6.4)
    for sxp in (-3.6, 3.6):
        sbox(b, "RoofRed", sxp - 0.75, sxp + 0.75, sy1 - 0.3, sy1 - 0.22, 5.3, 6.9)
        sbox(b, "Timber", sxp - 0.85, sxp + 0.85, sy1 - 0.34, sy1 - 0.26, 5.15, 5.3)
    # a throne / chair and a painted cloth on the stage, boards and a bench
    sbox(b, "WoodDk", -0.5, 0.5, 7.6, 8.4, 1.45, 2.35)
    sbox(b, "Gold", -0.56, 0.56, 7.55, 8.45, 2.35, 2.52)
    sbox(b, "Curtain", -0.35, 0.35, 7.5, 7.68, 2.1, 2.35) if False else None
    sbox(b, "Art", -3.6, -1.4, 9.6, 9.75, 2.2, 7.0)
    sbox(b, "Art2", 1.4, 3.6, 9.6, 9.75, 2.2, 7.0)
    sbox(b, "Art3", -0.9, 0.9, 9.6, 9.75, 3.4, 6.4)
    sbox(b, "WoodDk", 2.2, 3.6, 5.8, 6.6, 1.45, 2.05)
    sbox(b, "StageDk", -3.0, -1.6, 6.2, 6.8, 1.45, 2.25)
    # players on the stage and groundlings standing in the yard (a few, in period colours)
    person(b, -1.4, 6.4, 1.45, shirt="Dress2", trousers="Dark", coat="Curtain", high=1.72)
    person(b, 1.2, 6.9, 1.45, shirt="Dress", trousers="Dark", coat="Blue", high=1.68)
    person(b, 0.2, 8.7, 1.45, shirt="Yellow", trousers="Dark", high=1.7)
    grounds = ((-2.6, 1.4, "Dress"), (2.2, 1.0, "Dress2"), (-0.6, -0.6, "Dress"), (3.5, -1.6, "Dress2"),
               (-3.8, -1.4, "Blue"), (0.8, -2.6, "Dress"), (-1.8, -3.0, "Dress2"), (2.6, -3.6, "Green"),
               (-4.2, 0.6, "Dress"), (4.2, 0.4, "Dress"))
    for x, y, sh in grounds:
        person(b, x, y, 0.15, shirt=sh, trousers="Dark", high=1.62 + 0.12 * ((int(x * 7) + int(y * 5)) % 3))
    # the Exit gate on the left of the yard: timber frame, glowing doorway, red sign, potted bay
    gx, gy = -4.4, -5.0
    for xx in (gx - 0.95, gx + 0.95):
        sbox(b, "Timber", xx - 0.1, xx + 0.1, gy - 0.12, gy + 0.12, 0.12, 3.15)
    sbox(b, "Timber", gx - 1.15, gx + 1.15, gy - 0.13, gy + 0.13, 3.0, 3.3)
    b.doorway(gx, gy, "u", 0.85, 2.35, z=0.14)
    exit_sign(b, gx, gy - 0.2, 2.55, w=0.95)
    for xx in (gx - 1.5, gx + 1.5):
        column(b, "Pot", xx, gy + 0.2, 0.34, 0.12, 0.75, 0.4, n=8)
        sbox(b, "Leaf", xx - 0.42, xx + 0.42, gy - 0.22, gy + 0.62, 0.75, 1.9)


# ============================================================================== builder plumbing
def finish_exterior(h, model, at, glow=WALK_GLOW):
    for f in [f for f in h.bm.faces if f.calc_area() < 1e-6]:
        h.bm.faces.remove(f)
    used = {f.material_index for f in h.bm.faces}
    ob = h.finish(model, "LO_", (at[1], at[0]))
    for i, mat in enumerate(ob.data.materials):
        k = glow.get(mat.name[3:].split(".")[0])
        if k and i in used:
            p = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
            p.inputs["Emission Strength"].default_value = k
    return ob


def build(name, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if name == "royaloperahouse":
        s, poly = roh_site()
        h = base(**ROH_COLS)
        roh_exterior(h, poly)
        ext = finish_exterior(h, "lo_royaloperahouse", s["c"])
        b = M(mats(ROH_INT))
        roh_interior(b)
        inn = b.make("LOI_", "RoyalOperaHouseInterior", 0.0, 0.0)
    elif name == "drurylane":
        s, poly = drury_site()
        h = base(**DRURY_COLS)
        drury_exterior(h, poly)
        ext = finish_exterior(h, "lo_theatreroyaldrurylane", s["c"])
        b = M(mats(DRURY_INT))
        drury_interior(b)
        inn = b.make("LOI_", "DruryLaneInterior", 0.0, 0.0)
    elif name == "nationaltheatre":
        s, poly = nt_site()
        h = base(**NT_COLS)
        nt_exterior(h, poly)
        ext = finish_exterior(h, "lo_nationaltheatre", s["c"])
        b = M(mats(NT_INT))
        nt_interior(b)
        inn = b.make("LOI_", "OlivierInterior", 0.0, 0.0)
    elif name == "globe":
        s, poly = globe_site()
        h = base(**GLOBE_COLS)
        globe_exterior(h, poly)
        ext = finish_exterior(h, "lo_globe", s["c"])
        b = M(mats(GLOBE_INT))
        globe_interior(b)
        inn = b.make("LOI_", "GlobeInterior", 0.0, 0.0)
    else:
        raise SystemExit("unknown theatre " + name)
    for ob in (ext, inn):
        ob.data.calc_loop_triangles()
        print(ob.name, len(ob.data.loop_triangles), "triangles")
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, ext.name + ".glb"), export_format="GLB", use_selection=True)
    return ext, inn


NAMES = {"royaloperahouse": "lo_royaloperahouse", "nationaltheatre": "lo_nationaltheatre", "globe": "lo_globe",
         "drurylane": "lo_theatreroyaldrurylane"}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(REPO, "public", "models")
    os.makedirs(out, exist_ok=True)
    for name in (args[1:] or list(NAMES)):
        print("==", name)
        build(name, out)
        print("OK", name)


if __name__ == "__main__":
    main()
