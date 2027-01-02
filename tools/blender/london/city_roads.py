"""Buildings along the main roads of the City of London (Central London core), drawn from the
latest Google Street View pictures (viewed January 2027, reference only) and the OSM/tile outlines
and names. Each unmodelled frontage plot along a class-0 main road inside the City of London has
its own model lo_city_<plot>.glb, keyed "#<plot>" in src/game/london/models.ts.

Run: blender --background --python tools/blender/london/city_roads.py -- <out folder> [plot ids]
Then compress each raw lo_city_<plot>.glb with gltf-transform optimize --compress meshopt into
public/models and run tools/blender/london/register.py.

The per-building colours, style and fascia name are in city_roads.json (built from the Street
View review); the module-level helpers below turn them into a detailed London building on the
real plot outline: stone or glass City offices, Victorian and Edwardian shop rows, pubs, the
City churches, halls and a few hand-built specials.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from london_kit import GLOW, axes, base, export, outer, plan, plant_units, plot_shape, window  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

EXTRA = dict(
    BrickRed="9d5742", BrickBrown="7c4a3b", BrickYellow="b29a72", BrickBuff="b8a17c",
    BrickDark="5e3d34", StoneLight="e8e1d3", StoneWarm="d8cebb", StoneGrey="c4bfb2",
    Stucco="eee8db", RenderCream="e5dbc6", RenderWhite="f3f0e7", RenderPink="d8bfa9",
    GlassTeal="4f7b86", GlassGreen="5b8b8c", GlassNavy="2c4861", GlassSky="7da0b5",
    Spandrel="bcc3c4", PanelGrey="a9aeac", PanelDark="40484d", PanelSilver="c5c9c7",
    BronzeDark="4c4033", PubGreen="233e33", PubBurgundy="5c1e23", PubNavy="1f2a30",
    FasciaBlack="17191b", Letters="f6e8bd", SlateDark="4e555b", RoofGrey="6d7578",
    CopperGreen="6f9f8b", LeadGrey="6d777b", BrickOrange="a96245", TileRed="9a543f",
    StonePortland="e6dfcf", StoneBath="d7c9ad", Concrete="b9b5aa", ConcreteDk="8e8a80",
    GlassWarm="6d7f78", YellowStock="bfa97e", RedBrown="8e4d3a", DarkFrame="23282c",
)
GLOW2 = {**GLOW, "GlassTeal": 0.05, "GlassGreen": 0.05, "GlassNavy": 0.04, "GlassSky": 0.07,
         "GlassWarm": 0.05, "ShopCool": 0.22, "Shop": 0.2, "Letters": 0.16,
         "Gold": 0.05, "BronzeDark": 0.04, "FasciaBlack": 0.04}


def hash01(pid, salt=0):
    x = (int(pid) * 2654435761 + salt * 40503) & 0xFFFFFFFF
    x ^= x >> 13
    x = (x * 1274126177) & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF) / 65535.0


# --------------------------------------------------------------------------------------------- helpers
def sash(h, w, s, z0, z1, wide=1.15, frame="Frame", glass="GlassDk", trim="Stone", d=0.07, bars=True):
    h.pane(trim, w, s - wide / 2 - 0.16, s + wide / 2 + 0.16, z0 - 0.12, z1 + 0.22, d - 0.01)
    h.pane(frame, w, s - wide / 2, s + wide / 2, z0, z1, d)
    h.pane(glass, w, s - wide / 2 + 0.09, s + wide / 2 - 0.09, z0 + 0.1, z1 - 0.1, d + 0.02)
    if bars:
        h.pane(frame, w, s - 0.045, s + 0.045, z0 + 0.1, z1 - 0.1, d + 0.035)
        h.pane(frame, w, s - wide / 2 + 0.09, s + wide / 2 - 0.09, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, d + 0.035)
    h.pane(trim, w, s - wide / 2 - 0.24, s + wide / 2 + 0.24, z0 - 0.22, z0 - 0.08, d + 0.06)


def arched(h, w, s, half, z0, z1, trim="Stone", glass="GlassDk", d=0.08, sur=0.18):
    r = half
    spring = z1 - r
    a, b = s - half, s + half
    h.shape(trim, w, [(a - sur, z0 - sur), (b + sur, z0 - sur)] + HouseArc(s, half + sur, spring, r + sur, "round", 8), d)
    h.shape("Frame", w, [(a - 0.03, z0), (b + 0.03, z0)] + HouseArc(s, half, spring, r, "round", 8), d + 0.03)
    h.shape(glass, w, [(a + 0.09, z0 + 0.09), (b - 0.09, z0 + 0.09)] + HouseArc(s, half - 0.09, spring, r - 0.09, "round", 8), d + 0.06)
    h.pane("Frame", w, s - 0.045, s + 0.045, z0 + 0.09, z1 - 0.09, d + 0.09)
    h.pane("Frame", w, a + 0.09, b - 0.09, spring - 0.04, spring + 0.04, d + 0.09)
    h.pane("Frame", w, a + 0.09, b - 0.09, (z0 + spring) / 2 - 0.035, (z0 + spring) / 2 + 0.035, d + 0.09)
    h.pane(trim, w, s - 0.17, s + 0.17, spring + r - 0.05, spring + r + 0.42, d + 0.12)
    h.pane(trim, w, a - sur - 0.06, b + sur + 0.06, z0 - sur - 0.15, z0 - sur, d + 0.14)


def HouseArc(s, half, spring, rise, kind="round", n=8):
    from kit import House
    return House.arc(s, half, spring, rise, kind, n)


def gothic_win(h, w, s, half, z0, z1, trim="Stone", glass="GlassDk", d=0.08):
    a, b = s - half, s + half
    spring = z1 - half * 1.35
    h.pane(trim, w, a - 0.16, b + 0.16, z0 - 0.16, spring, d - 0.01)
    h.shape(trim, w, [(a - 0.16, spring), (b + 0.16, spring), (s, z1 + 0.34), ], d - 0.01)
    h.pane("Frame", w, a, b, z0, spring, d + 0.01)
    h.pane(glass, w, a + 0.09, b - 0.09, z0 + 0.08, spring, d + 0.03)
    h.shape(glass, w, [(a + 0.09, spring), (b - 0.09, spring), (s, z1 - 0.04)], d + 0.03)
    h.pane("Frame", w, s - 0.045, s + 0.045, z0 + 0.08, z1 - 0.1, d + 0.055)
    for zz in (z0 + 0.08 + (spring - z0) * 0.45, spring - 0.04):
        h.pane("Frame", w, a + 0.09, b - 0.09, zz - 0.035, zz + 0.035, d + 0.055)
    h.pane(trim, w, a - 0.26, b + 0.26, z0 - 0.24, z0 - 0.08, d + 0.07)


def cone(h, mat, ring, tip, zbase):
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        h.face(mat, [(a[0], a[1], zbase), (b[0], b[1], zbase), (tip[0], tip[1], tip[2])], (0, 0, 1))


def sign_board(h, w, label, z0, z1, board="Board", letters="DarkBlue", d=0.22, mat_frame="Frame"):
    s0, s1 = 0.22, max(0.28, w.len - 0.22)
    h.pane(mat_frame, w, s0 - 0.08, s1 + 0.08, z0 - 0.08, z1 + 0.08, d - 0.04)
    h.pane(board, w, s0, s1, z0, z1, d)
    if label and w.len > 1.6:
        high = min(0.46, (z1 - z0) * 0.55)
        most = w.len - 0.85
        if len(label) * high * 0.42 + 0.3 < most or len(label) <= 14:
            h.text(w, w.len / 2, z0 + (z1 - z0 - high) * 0.5 - high * 0.05, high, label, letters, d + 0.05, most=most)


def flat_roof(h, p, z, rim=0.65, mat="Roof", trim="Trim"):
    h.lid(mat, p, z)
    h.ring(trim, list(p.exterior.coords)[:-1], 0, 0.32, z - 0.02, z + rim)
    for r in p.interiors:
        h.ring(trim, list(r.coords), 0, 0.32, z - 0.02, z + rim)


def roof_plant(h, p, z, seed, n=3, solar=0, scale=1.0):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    mats = (("Vent", "Dark"), ("Metal", "Vent"), ("Duct", "Dark"))
    if long < 7 or wide < 5:
        return
    spots = ((0.22, 0.12, 4.0, 2.3, 1.1), (-0.18, -0.12, 3.0, 2.0, 0.9), (0.0, 0.2, 2.2, 1.5, 0.7), (-0.25, 0.2, 2.6, 1.5, 0.8))
    for k, (i, j, l, wd, hh) in enumerate(spots[:n]):
        l *= scale
        wd *= scale
        q = c + u * (long * i) + v * (wide * j)
        a, b = mats[(k + seed) % len(mats)]
        h.block(a, (q.x, q.y), u, l, wd, z, z + hh)
        h.block(b, (q.x, q.y), u, l * 0.72, wd * 0.6, z + hh, z + hh + 0.1)
    if solar and long > 15 and wide > 9:
        q = c - u * (long * 0.22) + v * (wide * 0.24)
        h.block("Solar", (q.x, q.y), u, min(6.5, long * 0.25), 2.2, z + 0.35, z + 0.5)
        q2 = c + u * (long * 0.16) + v * (wide * 0.24)
        h.block("Solar", (q2.x, q2.y), u, min(5.0, long * 0.2), 2.2, z + 0.35, z + 0.5)


def chimneys(h, p, H, wall, seed, n=2):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    if long < 5:
        return
    for k in range(n):
        a = (k - (n - 1) / 2) * long * 0.42 + (0.3 if seed % 2 else -0.2)
        q = c + u * a + v * (wide * (0.05 if k % 2 else -0.05))
        h.box(wall, q.x - 0.42, q.x + 0.42, q.y - 0.62, q.y + 0.62, H, H + 2.1)
        h.box("StoneDk", q.x - 0.52, q.x + 0.52, q.y - 0.72, q.y + 0.72, H + 2.1, H + 2.3)
        for dx in (-0.25, 0.25):
            h.box("Terracotta", q.x + dx - 0.14, q.x + dx + 0.14, q.y - 0.14, q.y + 0.14, H + 2.3, H + 2.85)


def ground_floor_of(s, style, H):
    if style in ("office_glass",):
        return min(4.6, H * 0.5)
    if style in ("office_stone", "office_clad", "office_brick"):
        return min(4.3, H * 0.45)
    if style in ("kiosk",):
        return H
    return min(4.05, H * 0.55) if H > 5.2 else H


def is_shop_style(style):
    return style in ("shop_brick", "shop_stone", "pub", "special_shop")


def front_walls(walls, yaw, min_len=1.5):
    fv = Vector((math.sin(math.radians(yaw)), math.cos(math.radians(yaw))))
    fs = [w for w in walls if w.len >= min_len and w.n.dot(fv) > 0.38]
    if not fs:
        fs = [max(walls, key=lambda q: q.len)]
    return fs


# --------------------------------------------------------------------------------------------- shop fronts
def traditional_shop(h, w, spec, ground, front=True, pid=0):
    board = spec.get("board", "Navy")
    letters = spec.get("letters", "White")
    label = spec.get("label", "")
    glass = spec.get("shopglass", "ShopCool")
    stall = spec.get("stall", "Plinth")
    frame = spec.get("frame", "Frame")
    pub = spec.get("style") == "pub"
    if w.len < 1.8:
        h.pane(frame, w, 0.12, w.len - 0.12, 0.45, ground - 0.55, 0.14)
        h.pane(glass, w, 0.24, w.len - 0.24, 0.62, ground - 0.68, 0.17)
        h.pane(board, w, 0.1, w.len - 0.1, ground - 0.55, ground + 0.18, 0.22)
        if label:
            sign_board(h, w, label, ground - 0.5, ground + 0.13, board, letters, 0.24)
        return
    n = max(1, round((w.len - 0.4) / 3.9))
    if pub and w.len > 9:
        n = max(1, round((w.len - 0.4) / 4.4))
    bay = (w.len - 0.5) / n
    for i in range(n):
        a = 0.25 + i * bay + 0.08
        b = 0.25 + (i + 1) * bay - 0.08
        if b - a < 0.8:
            continue
        mid = (a + b) / 2
        h.pane(frame, w, a - 0.09, b + 0.09, 0.48, ground - 0.66, 0.13)
        h.pane(stall, w, a, b, 0.55, 1.0 if not pub else 0.9, 0.18)
        h.pane(glass, w, a + 0.1, b - 0.1, 1.0 if not pub else 0.9, ground - 0.78, 0.2)
        h.pane(frame, w, a + 0.1, b - 0.1, (ground - 0.78) * 0.62, (ground - 0.78) * 0.62 + 0.1, 0.23)
        # door on the left of the first bay, or centred on narrow bays
        if (i == 0 or (pub and i == n // 2)) and bay > 2.2:
            dx = a + 0.95
            h.pane(frame, w, dx - 0.62, dx + 0.62, 0.5, ground - 0.68, 0.21)
            h.pane("WoodDk" if not pub else "PubGreen", w, dx - 0.5, dx + 0.5, 0.58, ground - 0.78, 0.25)
            h.pane(glass, w, dx - 0.36, dx + 0.36, 1.45, ground - 1.1, 0.28)
            h.pane("Gold", w, dx + 0.31, dx + 0.39, 1.25, 1.55, 0.31)
            h.pane(frame, w, a + 0.1, dx - 0.68, 0.62, ground - 0.78, 0.16)
        else:
            h.pane(frame, w, mid - 0.06, mid + 0.06, 1.0, ground - 0.78, 0.24)
            h.pane(frame, w, a + 0.1, b - 0.1, 1.0, ground - 0.78, 0.17)
    # stall riser seam and fascia
    h.pane(frame, w, 0.2, w.len - 0.2, 0.43, 0.53, 0.16)
    h.pane(board, w, 0.16, w.len - 0.16, ground - 0.66, ground + 0.22, 0.26)
    h.pane(frame, w, 0.1, w.len - 0.1, ground + 0.16, ground + 0.3, 0.3)
    h.pane(frame, w, 0.12, w.len - 0.12, ground - 0.72, ground - 0.62, 0.3)
    if label:
        sign_board(h, w, label, ground - 0.53, ground + 0.16, board, letters, 0.29)
    if pub:
        # hanging sign and warm lantern by the door
        try:
            s = w.len * 0.35
            p0 = w.p(s, ground - 0.25, 0.15)
            p1 = w.p(s, ground - 0.25, 1.0)
            h.solid("BronzeDark", [
                (p0[0] - 0.04, p0[1] - 0.04, p0[2]), (p0[0] + 0.04, p0[1] + 0.04, p0[2]),
                (p1[0] + 0.04, p1[1] + 0.04, p1[2]), (p1[0] - 0.04, p1[1] - 0.04, p1[2]),
                (p0[0] - 0.04, p0[1] - 0.04, p0[2] + 0.08), (p0[0] + 0.04, p0[1] + 0.04, p0[2] + 0.08),
                (p1[0] + 0.04, p1[1] + 0.04, p1[2] + 0.08), (p1[0] - 0.04, p1[1] - 0.04, p1[2] + 0.08),
            ], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
            q = w.p(s, ground - 0.95, 0.65)
            h.box("FasciaBlack", q[0] - 0.5, q[0] + 0.5, q[1] - 0.06, q[1] + 0.06, q[2] - 0.35, q[2] + 0.35)
            h.box("Gold", q[0] - 0.45, q[0] + 0.45, q[1] - 0.075, q[1] + 0.075, q[2] + 0.31, q[2] + 0.37)
            h.box("Flood", q[0] - 0.56, q[0] - 0.42, q[1] - 0.12, q[1] + 0.12, q[2] - 0.65, q[2] - 0.35)
        except Exception:
            pass


def modern_shop(h, w, spec, ground, front=True):
    board = spec.get("board", "FasciaBlack")
    letters = spec.get("letters", "White")
    label = spec.get("label", "")
    frame = spec.get("frame", "Frame")
    if w.len < 1.6:
        return
    h.pane(frame, w, 0.18, w.len - 0.18, 0.45, ground - 0.5, 0.14)
    h.pane(spec.get("shopglass", "GlassBlue"), w, 0.32, w.len - 0.32, 0.62, ground - 0.62, 0.17)
    nb = max(2, round(w.len / 2.7))
    for i in range(nb + 1):
        ss = 0.32 + (w.len - 0.64) * i / nb
        h.pane(frame, w, max(0.24, ss - 0.07), min(w.len - 0.24, ss + 0.07), 0.56, ground - 0.5, 0.21)
    h.pane(frame, w, 0.32, w.len - 0.32, (ground - 0.62) * 0.62, (ground - 0.62) * 0.62 + 0.1, 0.21)
    # entrance bay
    es = 0.32 + (w.len - 0.64) * 0.5
    h.pane(frame, w, es - 0.7, es + 0.7, 0.45, ground - 0.5, 0.23)
    h.pane("Glass", w, es - 0.57, es + 0.57, 0.56, ground - 0.65, 0.26)
    h.pane("Frame", w, es - 0.045, es + 0.045, 0.56, ground - 0.65, 0.29)
    h.pane("Gold", w, es + 0.34, es + 0.42, 1.35, 1.7, 0.31)
    h.pane(board, w, 0.16, w.len - 0.16, ground - 0.55, ground + 0.18, 0.25)
    h.pane(frame, w, 0.08, w.len - 0.08, ground + 0.12, ground + 0.28, 0.3)
    if label and w.len > 2.0:
        sign_board(h, w, label, ground - 0.44, ground + 0.12, board, letters, 0.28)


def plain_ground(h, w, spec, ground, front=False, pid=0):
    """Ground floor windows and a door for non-shop elevations."""
    wall = spec.get("wall", "Stone")
    trim = spec.get("trim", "Trim")
    if w.len < 1.6:
        return
    h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.1)
    n = max(1, round((w.len - 0.6) / 3.2))
    door_at = 0 if front else None
    for i in range(n):
        s = (i + 0.5) * w.len / n
        if front and i == door_at and w.len > 2.2:
            h.pane(trim, w, s - 0.72, s + 0.72, 0.45, 3.0, 0.14)
            h.pane("WoodDk", w, s - 0.58, s + 0.58, 0.55, 2.85, 0.18)
            h.pane("GlassDk", w, s - 0.38, s + 0.38, 1.15, 2.6, 0.21)
            h.pane("Gold", w, s + 0.32, s + 0.4, 1.1, 1.4, 0.24)
        else:
            half = min(0.85, w.len / n * 0.28)
            z0, z1 = 1.25, min(3.2, ground - 0.7)
            if z1 - z0 > 0.7:
                if spec.get("style") in ("office_stone", "shop_stone") and i % 3 == 1:
                    arched(h, w, s, half, z0, z1, trim=trim, glass="GlassDk")
                else:
                    window(h, w, s, min(half, 0.75), z0, z1, trim=trim, glass="GlassDk")


# --------------------------------------------------------------------------------------------- upper facades
def upper_sash(h, w, spec, ground, H, front=False, pid=0, stone=False, brick=False, band=True):
    wall = spec.get("wall", "Stone")
    trim = spec.get("trim", "Trim")
    frame = spec.get("frame", "Frame")
    glass = spec.get("upperglass", "GlassDk")
    top = H - 0.9
    if top - ground < 1.4:
        return
    nf = max(1, round((top - ground) / 3.0))
    fh = (top - ground) / nf
    for f in range(nf):
        z0 = ground + f * fh + 0.55
        z1 = ground + (f + 1) * fh - 0.55
        if z1 - z0 < 0.75:
            continue
        if band and f > 0:
            h.pane(trim if not stone else spec.get("band", trim), w, 0, w.len, ground + f * fh - 0.08, ground + f * fh + 0.1, 0.1)
        nb = max(2, round(w.len / (2.8 if brick else 3.1)))
        for i in range(nb):
            s = (i + 0.5) * w.len / nb
            wide = min(1.25, w.len / nb * (0.44 if brick else 0.40))
            if stone and f == 0 and i in (0, nb - 1) and w.len > 6:
                continue
            if stone and f == 0 and nb > 3 and i in (0, nb - 1):
                pass
            if stone and f == 0 and (i + pid) % 4 == 0:
                arched(h, w, s, min(wide * 0.5, 0.62), z0 - 0.1, z1 + 0.35, trim=trim, glass=glass)
            else:
                sash(h, w, s, z0, z1, wide=wide, trim=trim, frame=frame, glass=glass)
    # pilasters / piers for stone fronts
    if stone and front and w.len > 3.0:
        np = max(2, round(w.len / 4.4))
        for i in range(np + 1):
            ss = min(max(0.16, w.len * i / np), w.len - 0.16)
            h.pane(trim, w, ss - 0.15, ss + 0.15, ground - 0.05, H - 0.85, 0.14)
            if i in (0, np):
                h.pane(spec.get("quoins", trim), w, ss - 0.22, ss + 0.22, ground - 0.05, H - 0.85, 0.18)


def upper_glass(h, w, spec, ground, H, front=False, pid=0, band_only=False):
    glass1 = spec.get("glass", "GlassBlue")
    glass2 = spec.get("glass2", "GlassTeal")
    frame = spec.get("frame", "DarkFrame")
    # dark or bright frame material fallbacks
    top = H - 0.55
    if top - ground < 1.0:
        return
    nf = max(1, round((top - ground) / 3.25))
    fh = (top - ground) / nf
    nb = max(2, round(w.len / 2.4))
    bay = w.len / nb
    for f in range(nf):
        z0 = ground + f * fh + 0.25
        z1 = ground + (f + 1) * fh - 0.45
        if z1 - z0 < 0.55:
            continue
        # spandrel band
        h.pane(spec.get("spandrel", "Spandrel"), w, 0, w.len, z0 - 0.45, z0 - 0.06, 0.09)
        for i in range(nb):
            a = i * bay + 0.09
            b = (i + 1) * bay - 0.09
            g = glass1 if ((i * 3 + f + pid) % 5) else glass2
            h.pane(g, w, a, b, z0, z1, 0.105)
            if bay > 1.7:
                h.pane(frame, w, (a + b) / 2 - 0.045, (a + b) / 2 + 0.045, z0, z1, 0.13)
        for i in range(nb + 1):
            ss = min(max(0.045, i * bay), w.len - 0.045)
            h.pane(frame, w, ss - 0.055, ss + 0.055, z0, z1, 0.16)
        h.pane(frame, w, 0, w.len, (z0 + z1) / 2 - 0.045, (z0 + z1) / 2 + 0.045, 0.145)
    # continuous piers and horizontal belt at each third floor
    for i in range(0, nb + 1, 2):
        ss = min(max(0.1, i * bay), w.len - 0.1)
        h.pane(spec.get("pier", frame), w, ss - 0.12, ss + 0.12, ground, top, 0.19)
    h.pane(spec.get("band", "Trim"), w, 0, w.len, ground - 0.1, ground + 0.24, 0.22)


def upper_stone_office(h, w, spec, ground, H, front=False, pid=0):
    trim = spec.get("trim", "StoneLight")
    wall = spec.get("wall", "StonePortland")
    glass = spec.get("glass", "GlassDk")
    glass2 = spec.get("glass2", "GlassSky")
    top = H - 0.7
    if top - ground < 1.2:
        return
    nf = max(1, round((top - ground) / 3.5))
    fh = (top - ground) / nf
    nb = max(2, round(w.len / 3.05))
    bay = w.len / nb
    for f in range(nf):
        z0 = ground + f * fh + 0.5
        z1 = ground + (f + 1) * fh - 0.5
        if z1 - z0 < 0.6:
            continue
        h.pane(trim, w, 0, w.len, z0 - 0.34, z0 - 0.12, 0.1)
        for i in range(nb):
            sc = (i + 0.5) * bay
            half = min(0.95, bay * 0.30)
            g = glass if ((i + f * 2 + pid) % 4) else glass2
            h.pane(spec.get("surround", "Trim"), w, sc - half - 0.14, sc + half + 0.14, z0 - 0.14, z1 + 0.16, 0.11)
            h.pane(g, w, sc - half, sc + half, z0, z1, 0.14)
            h.pane(trim, w, sc - 0.045, sc + 0.045, z0, z1, 0.17)
            h.pane(trim, w, sc - half, sc + half, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, 0.17)
    for i in range(nb + 1):
        ss = min(max(0.18, i * bay), w.len - 0.18)
        h.pane(trim, w, ss - 0.2, ss + 0.2, ground - 0.05, H - 0.6, 0.17)
        if i in (0, nb):
            h.pane(trim, w, ss - 0.28, ss + 0.28, ground - 0.05, H - 0.6, 0.21)


def upper_clad(h, w, spec, ground, H, front=False, pid=0):
    wall = spec.get("panel", "PanelGrey")
    frame = spec.get("frame", "Frame")
    glass = spec.get("glass", "GlassNavy")
    top = H - 0.6
    if top - ground < 1.2:
        return
    # horizontal ribbon windows and panel seams
    nf = max(1, round((top - ground) / 3.3))
    fh = (top - ground) / nf
    n = max(2, round(w.len / 2.7))
    for f in range(nf):
        z0 = ground + f * fh + 0.7
        z1 = ground + (f + 1) * fh - 0.55
        if z1 - z0 < 0.55:
            continue
        if f % 2 == 0 or nf <= 2:
            h.pane(frame, w, 0.18, w.len - 0.18, z0 - 0.08, z1 + 0.08, 0.12)
            h.pane(glass, w, 0.28, w.len - 0.28, z0, z1, 0.15)
            for i in range(1, n):
                ss = 0.28 + (w.len - 0.56) * i / n
                h.pane(frame, w, ss - 0.07, ss + 0.07, z0, z1, 0.19)
            h.pane(frame, w, 0.28, w.len - 0.28, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, 0.18)
        else:
            h.pane(spec.get("spandrel", wall), w, 0, w.len, z0 - 0.2, z1 + 0.2, 0.09)
    # vertical panel seams every bay
    for i in range(1, max(2, round(w.len / 2.2))):
        ss = w.len * i / max(2, round(w.len / 2.2))
        h.pane(spec.get("seam", "Metal"), w, ss - 0.045, ss + 0.045, ground, top, 0.12)
    h.pane(spec.get("band", frame), w, 0, w.len, ground - 0.1, ground + 0.22, 0.2)


# --------------------------------------------------------------------------------------------- styles
def office_glass(h, s, spec):
    p = orient(plan(s, least=0.35), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "StoneGrey")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = ground_floor_of(s, "office_glass", H)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.4, 0.1)
        if w in fronts and w.len > 2.0:
            modern_shop(h, w, spec, ground)
        else:
            h.pane("GlassDk", w, 0.4, w.len - 0.4, 0.8, min(ground - 0.4, 3.2), 0.12)
            for i in range(1, max(2, round(w.len / 3.0))):
                ss = w.len * i / max(2, round(w.len / 3.0))
                h.pane(spec.get("frame", "DarkFrame"), w, ss - 0.07, ss + 0.07, 0.8, min(ground - 0.4, 3.2), 0.16)
        # upper curtain wall
        upper_glass(h, w, spec, ground, H, front=w in fronts, pid=spec["plot"])
        # cornice/parapet
        h.pane(spec.get("trim", "Trim"), w, 0, w.len, H - 0.55, H - 0.22, 0.2)
        h.pane(spec.get("trim", "Trim"), w, -0.1, w.len + 0.1, H - 0.22, H, 0.32)
    flat_roof(h, p, H, rim=0.72, mat=spec.get("roof", "Roof"), trim=spec.get("trim", "Trim"))
    # roof plant, plus a set-back penthouse on tall blocks
    plant_units(h, p, H + 0.05, spec["plot"], n=3, solar=1 if H > 20 and (spec["plot"] % 3 == 0) else 0)
    if H > 19:
        c, u, long, wide = axes(p)
        if long > 16 and wide > 10:
            q = c + u * (-long * 0.15)
            h.block(spec.get("wall", "StoneGrey"), (q.x, q.y), u, min(8.5, long * 0.35), min(5.5, wide * 0.35), H + 0.05, H + 2.4)
            h.block("Metal", (q.x, q.y), u, min(8.0, long * 0.32), min(5.0, wide * 0.3), H + 2.4, H + 2.55)


def office_stone(h, s, spec):
    p = orient(plan(s, least=0.35), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "StonePortland")
    trim = spec.get("trim", "StoneLight")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = ground_floor_of(s, "office_stone", H)
    fronts = front_walls(walls, spec.get("yaw", 0))
    shop_ground = spec.get("shopstyle", "traditional")
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.11)
        if w in fronts and w.len > 2.0:
            if shop_ground == "modern":
                modern_shop(h, w, spec, ground)
            elif shop_ground != "none":
                traditional_shop(h, w, spec, ground)
            else:
                plain_ground(h, w, spec, ground, front=True)
        else:
            plain_ground(h, w, spec, ground, front=False)
            # ground level string course
            h.pane(trim, w, 0, w.len, ground - 0.12, ground + 0.12, 0.13)
        upper_stone_office(h, w, spec, ground, H, front=w in fronts, pid=spec["plot"])
        # classical cornice and parapet
        h.pane(spec.get("band", trim), w, -0.1, w.len + 0.1, H - 0.72, H - 0.36, 0.34)
        h.pane(trim, w, -0.2, w.len + 0.2, H - 0.36, H - 0.12, 0.5)
        h.pane(trim, w, -0.06, w.len + 0.06, H - 0.12, H + 0.22, 0.34)
    flat_roof(h, p, H, rim=0.78, mat=spec.get("roof", "Roof"), trim=trim)
    plant_units(h, p, H + 0.05, spec["plot"], n=3, solar=1 if H > 18 else 0)
    if H > 21:
        c, u, long, wide = axes(p)
        if long > 14 and wide > 9:
            q = c + u * (long * 0.12)
            h.block(wall, (q.x, q.y), u, min(7.0, long * 0.3), min(4.8, wide * 0.32), H + 0.05, H + 2.1)
            h.block("Metal", (q.x, q.y), u, min(6.4, long * 0.27), min(4.2, wide * 0.28), H + 2.1, H + 2.25)


def office_brick(h, s, spec):
    p = orient(plan(s, least=0.35), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "BrickRed")
    trim = spec.get("trim", "StoneLight")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = ground_floor_of(s, "office_brick", H)
    fronts = front_walls(walls, spec.get("yaw", 0))
    roof_type = spec.get("roof_type", "flat")
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.6, 0.11)
        if w in fronts and w.len > 2.0:
            if spec.get("shopstyle") == "none":
                plain_ground(h, w, spec, ground, front=True)
            elif spec.get("shopstyle") == "modern":
                modern_shop(h, w, spec, ground)
            else:
                traditional_shop(h, w, spec, ground)
        else:
            plain_ground(h, w, spec, ground, front=False)
        upper_sash(h, w, spec, ground, H, front=w in fronts, pid=spec["plot"], stone=False, brick=True)
        h.pane(trim, w, 0, w.len, H - 0.52, H - 0.22, 0.2)
        h.pane(trim, w, -0.12, w.len + 0.12, H - 0.22, H, 0.32)
    if roof_type in ("slate", "tile"):
        mat = spec.get("roofmat", "Slate")
        h.roof(mat, p, H + 0.25, slope=0.85, eaves=0.32, wall=wall, top=mat)
        chimneys(h, p, H + 1.0, wall, spec["plot"], n=2 if H < 18 else 1)
    else:
        flat_roof(h, p, H, rim=0.8, mat=spec.get("roof", "Roof"), trim=trim)
        plant_units(h, p, H + 0.05, spec["plot"], n=2, solar=1 if H > 16 else 0)
    # optional dormers on pitched roofs
    if roof_type in ("slate", "tile") and spec.get("dormers", 0):
        c, u, long, wide = axes(p)
        v = Vector((-u.y, u.x))
        wfront = max(fronts, key=lambda q: q.len)
        # approximate row of small dormer boxes on the road pitch
        nd = max(1, min(4, spec["dormers"]))
        for i in range(nd):
            s = (i + 0.5) * wfront.len / nd
            q = wfront.p(s, H + 2.2, 0.75)
            h.box(trim, q[0] - 0.62, q[0] + 0.62, q[1] - 0.45, q[1] + 0.45, H + 1.5, H + 3.0)
            h.box("SlateDark", q[0] - 0.74, q[0] + 0.74, q[1] - 0.55, q[1] + 0.55, H + 3.0, H + 3.22)
            h.pane("GlassDk", wfront, s - 0.35, s + 0.35, H + 1.85, H + 2.7, 1.22)


def shop_brick(h, s, spec):
    p = orient(plan(s, least=0.3), 1.0)
    H = float(spec.get("height") or s["h"] or 8.0)
    wall = spec.get("wall", "BrickRed")
    trim = spec.get("trim", "Cream")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = ground_floor_of(s, "shop_brick", H)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.1)
        if w in fronts and w.len > 1.8:
            if spec.get("shopstyle") == "none":
                plain_ground(h, w, spec, ground, front=True)
            else:
                traditional_shop(h, w, spec, ground, pid=spec["plot"])
            # ground-floor string / pilaster ends
            if spec.get("ground_trim", True):
                h.pane(trim, w, 0, w.len, ground + 0.24, ground + 0.4, 0.15)
        else:
            plain_ground(h, w, spec, ground, front=False)
        upper_sash(h, w, spec, ground, H, front=w in fronts, pid=spec["plot"], stone=False, brick=True)
        h.pane(trim, w, -0.08, w.len + 0.08, H - 0.52, H - 0.25, 0.28)
        h.pane(trim, w, -0.14, w.len + 0.14, H - 0.25, H - 0.05, 0.38)
        h.pane(trim, w, -0.04, w.len + 0.04, H - 0.05, H + 0.2, 0.3)
    roof_type = spec.get("roof_type", "slate")
    if roof_type in ("slate", "tile"):
        mat = spec.get("roofmat", "Slate")
        h.roof(mat, p, H + 0.22, slope=0.95, eaves=0.28, wall=wall, top=mat)
        chimneys(h, p, H + 0.8, wall, spec["plot"], n=2 if H < 16 else 1)
    else:
        flat_roof(h, p, H, rim=0.75, mat=spec.get("roof", "Roof"), trim=trim)
        plant_units(h, p, H + 0.05, spec["plot"], n=2)
    if spec.get("dormers"):
        wfront = max(fronts, key=lambda q: q.len)
        nd = max(1, min(4, spec["dormers"]))
        for i in range(nd):
            s = (i + 0.5) * wfront.len / nd
            q = wfront.p(s, H + 2.0, 0.75)
            h.box(trim, q[0] - 0.55, q[0] + 0.55, q[1] - 0.4, q[1] + 0.4, H + 1.4, H + 2.75)
            h.box("SlateDark", q[0] - 0.68, q[0] + 0.68, q[1] - 0.52, q[1] + 0.52, H + 2.75, H + 2.95)
            h.pane("GlassDk", wfront, s - 0.32, s + 0.32, H + 1.72, H + 2.48, 1.2)


def shop_stone(h, s, spec):
    p = orient(plan(s, least=0.3), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "Stucco")
    trim = spec.get("trim", "White")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = ground_floor_of(s, "shop_stone", H)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.1)
        if w in fronts and w.len > 1.8:
            if spec.get("shopstyle") == "modern":
                modern_shop(h, w, spec, ground)
            elif spec.get("shopstyle") == "none":
                plain_ground(h, w, spec, ground, front=True)
            else:
                traditional_shop(h, w, spec, ground, pid=spec["plot"])
            h.pane(trim, w, 0, w.len, ground + 0.24, ground + 0.42, 0.16)
        else:
            plain_ground(h, w, spec, ground, front=False)
        upper_sash(h, w, spec, ground, H, front=w in fronts, pid=spec["plot"], stone=True, brick=False)
        # stucco banding / cornice
        h.pane(trim, w, -0.08, w.len + 0.08, H - 0.7, H - 0.4, 0.3)
        h.pane(trim, w, -0.16, w.len + 0.16, H - 0.4, H - 0.16, 0.45)
        h.pane(trim, w, -0.06, w.len + 0.06, H - 0.16, H + 0.26, 0.36)
    if spec.get("roof_type", "flat") == "slate":
        h.roof(spec.get("roofmat", "Slate"), p, H + 0.25, slope=0.8, eaves=0.25, wall=wall, top=spec.get("roofmat", "Slate"))
        chimneys(h, p, H + 0.9, wall, spec["plot"], n=2)
    else:
        flat_roof(h, p, H, rim=0.85, mat=spec.get("roof", "Roof"), trim=trim)
        plant_units(h, p, H + 0.05, spec["plot"], n=2)
        if spec.get("balustrade"):
            wfront = max(fronts, key=lambda q: q.len)
            n = max(2, round(wfront.len / 1.3))
            for i in range(n + 1):
                ss = wfront.len * i / n
                q = wfront.p(ss, H + 0.3, 0.17)
                h.box(trim, q[0] - 0.11, q[0] + 0.11, q[1] - 0.11, q[1] + 0.11, H + 0.26, H + 1.0)
            h.pane(trim, wfront, 0, wfront.len, H + 0.9, H + 1.08, 0.24)


def pub_building(h, s, spec):
    p = orient(plan(s, least=0.3), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "BrickDark")
    trim = spec.get("trim", "Cream")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = min(4.35, H * 0.46) if H > 6.5 else H
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.12)
        if w in fronts and w.len > 1.8:
            traditional_shop(h, w, spec, ground, pid=spec["plot"])
            h.pane(trim, w, 0, w.len, ground + 0.28, ground + 0.5, 0.2)
        else:
            plain_ground(h, w, spec, ground, front=False)
        if H > ground + 1.5:
            upper_sash(h, w, spec, ground, H, front=w in fronts, pid=spec["plot"], stone=spec.get("upper_stone", False), brick=not spec.get("upper_stone", False))
        h.pane(trim, w, -0.08, w.len + 0.08, H - 0.55, H - 0.26, 0.28)
        h.pane(trim, w, -0.14, w.len + 0.14, H - 0.26, H - 0.04, 0.4)
        h.pane(trim, w, -0.04, w.len + 0.04, H - 0.04, H + 0.22, 0.3)
    mat = spec.get("roofmat", "Slate")
    h.roof(mat, p, H + 0.22, slope=0.9, eaves=0.28, wall=wall, top=mat)
    chimneys(h, p, H + 0.75, wall, spec["plot"], n=2)


def kiosk(h, s, spec):
    p = orient(plan(s, least=0.12), 1.0)
    H = float(spec.get("height") or min(s["h"] or 3.2, 4.2))
    H = max(2.8, min(H, 4.4))
    wall = spec.get("wall", "Dark")
    trim = spec.get("trim", "Metal")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=1.0)
    board = spec.get("board", "Navy")
    letters = spec.get("letters", "White")
    label = spec.get("label", "")
    for w in walls:
        if w.len < 0.9:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.09)
        if w in fronts:
            h.pane("Frame", w, 0.16, w.len - 0.16, 0.75, H - 0.65, 0.12)
            h.pane(spec.get("shopglass", "ShopCool"), w, 0.28, w.len - 0.28, 0.9, H - 0.8, 0.15)
            if w.len > 2.2:
                ss = w.len * 0.5
                h.pane("Frame", w, ss - 0.05, ss + 0.05, 0.9, H - 0.8, 0.19)
            h.pane(board, w, 0.08, w.len - 0.08, H - 0.78, H - 0.18, 0.24)
            if label:
                h.text(w, w.len / 2, H - 0.7, 0.34, label, letters, 0.28, most=w.len - 0.25)
        else:
            h.pane("GlassDk", w, w.len * 0.25, w.len * 0.75, 0.9, H - 0.8, 0.12)
        h.pane(trim, w, 0, w.len, H - 0.16, H, 0.2)
    flat_roof(h, p, H, rim=0.35, mat=spec.get("roof", "Roof"), trim=trim)


def church(h, s, spec):
    """City church: stone/church-brick box with Gothic or classical windows and a west/front
    tower, following the real plot outline; tower position/side and spire from the manifest."""
    p = orient(plan(s, least=0.3), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "StoneWarm")
    trim = spec.get("trim", "StoneLight")
    roofmat = spec.get("roofmat", "Slate")
    style = spec.get("church_style", "gothic")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    c, u, long, wide = axes(p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.0, 0.12)
        if style == "gothic":
            nb = max(2, round(w.len / 3.4))
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                gothic_win(h, w, sc, min(0.72, w.len / nb * 0.26), 2.0, min(H - 1.4, 8.2), trim=trim, glass="GlassDk")
            for i in range(nb + 1):
                ss = min(max(0.35, w.len * i / nb), w.len - 0.35)
                if i not in (0, nb):
                    h.pane(trim, w, ss - 0.26, ss + 0.26, 0, H - 0.7, 0.3)
                    h.pane("StoneDk", w, ss - 0.34, ss + 0.34, 0, 1.25, 0.36)
        else:
            nb = max(2, round(w.len / 3.5))
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                if i % 2 == 0:
                    arched(h, w, sc, min(0.8, w.len / nb * 0.27), 2.0, min(H - 1.5, 7.6), trim=trim, glass="GlassDk")
                else:
                    window(h, w, sc, 0.68, 2.1, min(H - 1.5, 7.6), trim=trim, glass="GlassDk")
            for i in range(nb + 1):
                ss = min(max(0.28, w.len * i / nb), w.len - 0.28)
                h.pane(trim, w, ss - 0.32, ss + 0.32, 0, H - 0.7, 0.34)
                if i in (0, nb):
                    h.pane("StoneDk", w, ss - 0.42, ss + 0.42, 0, 1.5, 0.4)
        # cornice / parapet
        h.pane(trim, w, 0, w.len, H - 0.65, H - 0.3, 0.28)
        h.pane(trim, w, -0.12, w.len + 0.12, H - 0.3, H - 0.05, 0.38)
        if style == "gothic":
            # battlemented parapet
            n = max(3, round(w.len / 1.5))
            for i in range(n):
                ss = (i + 0.5) * w.len / n
                q = w.p(ss, H + 0.28, 0.2)
                h.box(trim, q[0] - 0.28, q[0] + 0.28, q[1] - 0.28, q[1] + 0.28, H - 0.05, H + 0.55)
            h.pane(trim, w, 0, w.len, H - 0.05, H + 0.2, 0.26)
    # roof
    if style == "gothic":
        h.roof(roofmat, p, H + 0.3, slope=0.9, eaves=0.25, wall=wall, top=roofmat)
    else:
        flat_roof(h, p, H, rim=0.8, mat=roofmat, trim=trim)
    # tower on the front side
    tw = float(spec.get("tower_w", 3.2))
    th = float(spec.get("tower_h", max(H + 5.0, 17.0)))
    tside = spec.get("tower_side", "front")
    if tside != "none":
        fv = Vector((math.sin(math.radians(spec.get("yaw", 0))), math.cos(math.radians(spec.get("yaw", 0)))))
        if tside == "left":
            q = c - u * (long * 0.5 - tw * 0.62) + fv * (wide * 0.18)
            tcx, tcy = q.x, q.y
        elif tside == "right":
            q = c + u * (long * 0.5 - tw * 0.62) + fv * (wide * 0.18)
            tcx, tcy = q.x, q.y
        else:
            q = c + fv * (wide * 0.5 - tw * 0.66)
            tcx, tcy = q.x, q.y
        hw = tw / 2
        tp = [(tcx - hw, tcy - hw), (tcx + hw, tcy - hw), (tcx + hw, tcy + hw), (tcx - hw, tcy + hw)]
        h.prism(wall, tp, 0, th)
        h.prism(trim, [ (tcx-hw-0.12,tcy-hw-0.12),(tcx+hw+0.12,tcy-hw-0.12),(tcx+hw+0.12,tcy+hw+0.12),(tcx-hw-0.12,tcy+hw+0.12) ], th - 0.5, th + 0.25)
        for w in h.walls(Polygon(tp)):
            sc = w.len / 2
            if style == "gothic":
                # belfry louvres and west window
                h.pane("Dark", w, sc - 0.5, sc + 0.5, th - 3.8, th - 1.3, 0.12)
                for k in (-0.25, 0.0, 0.25):
                    h.pane(trim, w, sc + k - 0.04, sc + k + 0.04, th - 3.8, th - 1.3, 0.16)
                if w.n.y * fv.y + w.n.x * fv.x > 0.3:
                    gothic_win(h, w, sc, min(0.65, tw * 0.22), 2.2, min(th - 5.5, 8.2), trim=trim)
                    h.pane(trim, w, sc - 0.85, sc + 0.85, 1.0, 2.5, 0.14)
                    h.pane("WoodDk", w, sc - 0.68, sc + 0.68, 1.1, 2.65, 0.18)
            else:
                arched(h, w, sc, min(0.6, tw * 0.2), th - 4.2, th - 1.6, trim=trim)
        if style == "gothic":
            if spec.get("spire", True):
                cone(h, roofmat, h.ngon(8, tw * 0.66, tcx, tcy), (tcx, tcy, th + float(spec.get("spire_h", 6.0)) + 6.0), th + 0.3)
                h.box("Gold", tcx - 0.09, tcx + 0.09, tcy - 0.09, tcy + 0.09, th + float(spec.get("spire_h", 6.0)) + 5.0, th + float(spec.get("spire_h", 6.0)) + 8.0)
            else:
                for dx, dy in ((-hw + 0.35, -hw + 0.35), (hw - 0.35, -hw + 0.35), (hw - 0.35, hw - 0.35), (-hw + 0.35, hw - 0.35)):
                    h.box(trim, tcx + dx - 0.22, tcx + dx + 0.22, tcy + dy - 0.22, tcy + dy + 0.22, th + 0.25, th + 1.0)
        elif spec.get("dome", False):
            h.prism(trim, h.ngon(12, tw * 0.46, tcx, tcy), th + 0.25, th + 1.0)
            h.turned(trim, tcx, tcy, [(tw * 0.43, th + 1.0), (tw * 0.36, th + 2.3), (tw * 0.2, th + 3.4), (0.35, th + 4.2)], 12)
            h.box("Gold", tcx - 0.16, tcx + 0.16, tcy - 0.16, tcy + 0.16, th + 4.2, th + 5.4)


def storey_office(h, s, spec):
    """A generic mid-century/post-war stone or concrete office, for blocks whose Street View shows
    plain horizontal bands rather than classical detail."""
    p = orient(plan(s, least=0.35), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "Concrete")
    trim = spec.get("trim", "ConcreteDk")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = ground_floor_of(s, "office_brick", H)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.6, 0.11)
        if w in fronts and w.len > 2.0:
            modern_shop(h, w, spec, ground) if spec.get("shopstyle", "modern") != "none" else plain_ground(h, w, spec, ground, True)
        else:
            plain_ground(h, w, spec, ground)
        # ribbon window bands
        top = H - 0.7
        nf = max(1, round((top - ground) / 3.2))
        fh = (top - ground) / nf
        for f in range(nf):
            z0 = ground + f * fh + 0.78
            z1 = ground + (f + 1) * fh - 0.62
            if z1 - z0 < 0.55:
                continue
            h.pane(spec.get("band", trim), w, 0.14, w.len - 0.14, z0 - 0.15, z1 + 0.15, 0.12)
            h.pane(spec.get("glass", "GlassNavy"), w, 0.28, w.len - 0.28, z0, z1, 0.15)
            nb = max(2, round(w.len / 2.6))
            for i in range(1, nb):
                ss = 0.28 + (w.len - 0.56) * i / nb
                h.pane(spec.get("frame", "Frame"), w, ss - 0.06, ss + 0.06, z0, z1, 0.19)
            h.pane(spec.get("frame", "Frame"), w, 0.28, w.len - 0.28, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, 0.18)
        h.pane(spec.get("band", trim), w, 0, w.len, H - 0.62, H - 0.24, 0.25)
        h.pane(trim, w, 0, w.len, H - 0.24, H, 0.32)
    flat_roof(h, p, H, rim=0.8, mat=spec.get("roof", "Roof"), trim=trim)
    plant_units(h, p, H + 0.05, spec["plot"], n=3, solar=1 if H > 18 else 0)


# special buildings whose fronts need a different hand (Tudor, gatehouse, grand bank, Art Nouveau pub)
def special_tudor(h, s, spec):
    """Prince Henry's Room / small timber-framed front: jettied upper floors, dark timber and
    white infill, leaded small windows and steep tiled roof."""
    p = orient(plan(s, least=0.25), 1.0)
    H = float(spec.get("height") or s["h"] or 7.0)
    wall = spec.get("wall", "RenderWhite")
    trim = spec.get("trim", "BrickDark")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.1)
        if w in fronts:
            traditional_shop(h, w, {**spec, "style": "shop_brick"}, min(3.2, H * 0.45), pid=spec["plot"])
            # jettied timber storeys
            for zz in (3.4, 5.2):
                h.pane(trim, w, -0.12, w.len + 0.12, zz, zz + 0.22, 0.42)
                h.pane("RenderCream", w, 0, w.len, zz - 1.7, zz, 0.26)
                n = max(2, round(w.len / 1.9))
                for i in range(n):
                    ss = (i + 0.5) * w.len / n
                    if ss < 0.75 or ss > w.len - 0.75:
                        continue
                    h.pane("GlassDk", w, ss - 0.55, ss + 0.55, zz - 1.35, zz - 0.35, 0.3)
                    for k in (-0.55, 0, 0.55):
                        h.pane(trim, w, ss + k - 0.055, ss + k + 0.055, zz - 1.4, zz - 0.3, 0.34)
                    h.pane(trim, w, ss - 0.6, ss + 0.6, zz - 0.75, zz - 0.67, 0.34)
                for i in range(n + 1):
                    ss = w.len * i / n
                    h.pane(trim, w, ss - 0.09, ss + 0.09, zz - 1.7, zz, 0.3)
        else:
            plain_ground(h, w, spec, min(3.2, H * 0.45))
            upper_sash(h, w, spec, min(3.2, H * 0.45), H, pid=spec["plot"], brick=True)
    h.roof("TileRed", p, H + 0.25, slope=1.05, eaves=0.15, wall=wall, top="TileRed")
    chimneys(h, p, H + 0.9, trim, spec["plot"], n=1)


def special_bank(h, s, spec):
    """Grand Victorian bank / banking hall (The Old Bank of England, Hoare & Co etc.): stone
    palace front with giant pilasters, arched ground openings, deep cornice and balustrade."""
    p = orient(plan(s, least=0.35), 1.0)
    H = float(spec.get("height") or s["h"] or 15.0)
    wall = spec.get("wall", "StonePortland")
    trim = spec.get("trim", "StoneLight")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = min(5.0, H * 0.38)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.85, 0.13)
        if w in fronts and w.len > 2.0:
            # rusticated ground storey with arched openings
            nb = max(2, round(w.len / 4.2))
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                if i == nb // 2:
                    h.pane(trim, w, sc - 1.15, sc + 1.15, 0.8, ground - 0.35, 0.17)
                    h.pane("WoodDk", w, sc - 0.92, sc + 0.92, 0.92, ground - 0.5, 0.21)
                    h.pane("GlassDk", w, sc - 0.68, sc + 0.68, 1.2, ground - 0.8, 0.24)
                    h.pane("Gold", w, sc - 0.06, sc + 0.06, 1.3, 1.55, 0.27)
                else:
                    if "pub" in spec.get("style", "") or spec.get("bankshop"):
                        h.pane(spec.get("board", "PubGreen"), w, sc - 1.2, sc + 1.2, 0.8, ground - 0.55, 0.18)
                        h.pane("ShopCool" if spec.get("shopglass") else "GlassDk", w, sc - 1.0, sc + 1.0, 1.05, ground - 0.8, 0.21)
                        h.pane(trim, w, sc - 0.06, sc + 0.06, 1.05, ground - 0.8, 0.25)
                    else:
                        arched(h, w, sc, min(1.05, w.len / nb * 0.28), 1.15, ground - 0.9, trim=trim, glass="GlassDk", sur=0.22)
            for i in range(nb + 1):
                ss = min(max(0.3, w.len * i / nb), w.len - 0.3)
                h.pane(trim, w, ss - 0.26, ss + 0.26, 0.8, ground - 0.1, 0.32)
                h.pane("StoneDk", w, ss - 0.34, ss + 0.34, 0.8, 1.4, 0.38)
            h.pane(trim, w, 0, w.len, ground - 0.3, ground + 0.2, 0.32)
            if spec.get("label"):
                sign_board(h, w, spec["label"], ground - 0.12, ground + 0.62, spec.get("board", "PubGreen"), spec.get("letters", "Gold"), 0.38)
        else:
            plain_ground(h, w, spec, ground)
        # giant pilasters and upper arched/sash windows
        top = H - 1.3
        nf = max(1, round((top - ground - 0.4) / 3.5))
        for i in range(max(2, round(w.len / 4.2)) + 1):
            ss = min(max(0.25, w.len * i / max(2, round(w.len / 4.2))), w.len - 0.25)
            h.pane(trim, w, ss - 0.28, ss + 0.28, ground + 0.2, top, 0.28)
            h.pane(spec.get("quoins", trim), w, ss - 0.38, ss + 0.38, ground + 0.2, ground + 0.62, 0.34)
            h.pane(trim, w, ss - 0.38, ss + 0.38, top - 0.42, top, 0.36)
        nb = max(2, round(w.len / 4.2))
        for f in range(nf):
            z0 = ground + 0.65 + f * (top - ground - 0.65) / nf + 0.3
            z1 = ground + 0.65 + (f + 1) * (top - ground - 0.65) / nf - 0.45
            if z1 - z0 < 0.7:
                continue
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                if f == 0 and w in fronts:
                    arched(h, w, sc, min(0.82, w.len / nb * 0.25), z0 - 0.1, z1 + 0.25, trim=trim, glass="GlassDk")
                else:
                    window(h, w, sc, min(0.68, w.len / nb * 0.22), z0, z1, trim=trim, glass="GlassDk")
        h.pane(trim, w, -0.12, w.len + 0.12, H - 1.5, H - 1.0, 0.42)
        h.pane(trim, w, -0.3, w.len + 0.3, H - 1.0, H - 0.62, 0.62)
        h.pane(trim, w, -0.08, w.len + 0.08, H - 0.62, H + 0.45, 0.42)
        if spec.get("balustrade", True):
            n = max(2, round(w.len / 1.35))
            for i in range(n + 1):
                ss = w.len * i / n
                q = w.p(ss, H + 1.0, 0.25)
                h.box(trim, q[0] - 0.11, q[0] + 0.11, q[1] - 0.11, q[1] + 0.11, H + 0.45, H + 1.15)
            h.pane(trim, w, 0, w.len, H + 1.05, H + 1.23, 0.3)
    flat_roof(h, p, H + 0.4, rim=0.6, mat=spec.get("roof", "LeadGrey"), trim=trim)
    plant_units(h, p, H + 0.45, spec["plot"], n=2)


def special_blackfriar(h, s, spec):
    """The Blackfriar pub: narrow wedge Art Nouveau/Arts & Crafts front in dark red brick and
    stone with mosaic band, arched windows and green/copper trim."""
    p = orient(plan(s, least=0.22), 1.0)
    H = float(spec.get("height") or s["h"] or 10.3)
    wall = spec.get("wall", "BrickDark")
    trim = spec.get("trim", "StoneWarm")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.0, 0.13)
        if w in fronts:
            h.pane(spec.get("board", "PubGreen"), w, 0.15, w.len - 0.15, 1.0, 1.45, 0.2)
            nb = max(2, round(w.len / 3.0))
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                if i == nb // 2 and w.len > 4.0:
                    h.pane(trim, w, sc - 0.8, sc + 0.8, 1.0, 3.0, 0.16)
                    h.pane("WoodDk", w, sc - 0.62, sc + 0.62, 1.1, 2.95, 0.2)
                    h.pane("GlassDk", w, sc - 0.38, sc + 0.38, 1.45, 2.65, 0.23)
                else:
                    arched(h, w, sc, min(0.85, w.len / nb * 0.34), 1.15, 2.9, trim=trim, glass="GlassDk")
            h.pane(trim, w, 0, w.len, 3.05, 3.85, 0.24)
            for i in range(max(2, round(w.len / 4.0))):
                ss = w.len * i / max(2, round(w.len / 4.0))
                h.pane(spec.get("band", "Green"), w, ss - 0.12, ss + 0.12, 3.05, 3.85, 0.28)
            bm = spec.get("label", "THE BLACKFRIAR")
            h.pane(spec.get("board", "PubGreen"), w, 0.2, w.len - 0.2, 3.12, 3.8, 0.29)
            h.text(w, w.len / 2, 3.27, 0.42, bm, spec.get("letters", "Gold"), 0.34, most=w.len - 0.6)
        else:
            plain_ground(h, w, spec, 3.6)
        # upper floors in dark brick with stone bands and arched windows
        if H > 4.2:
            for f in range(max(1, round((H - 0.9 - 3.9) / 3.1))):
                fh = (H - 0.9 - 3.9) / max(1, round((H - 0.9 - 3.9) / 3.1))
                z0 = 4.1 + f * fh + 0.35
                z1 = 4.1 + (f + 1) * fh - 0.45
                if z1 - z0 < 0.6:
                    continue
                nb2 = max(2, round(w.len / 2.9))
                for i in range(nb2):
                    sc = (i + 0.5) * w.len / nb2
                    if f == 0 and i % 2 == 0 and w.len > 4:
                        arched(h, w, sc, min(0.58, w.len / nb2 * 0.26), z0, z1 + 0.3, trim=trim, glass="GlassDk")
                    else:
                        sash(h, w, sc, z0, z1, wide=min(1.05, w.len / nb2 * 0.42), trim=trim, glass="GlassDk")
                h.pane(trim, w, 0, w.len, 4.1 + f * fh - 0.12, 4.1 + f * fh + 0.1, 0.13)
            h.pane(trim, w, 0, w.len, H - 0.7, H - 0.38, 0.28)
            h.pane(trim, w, -0.12, w.len + 0.12, H - 0.38, H - 0.1, 0.38)
            h.pane(trim, w, 0, w.len, H - 0.1, H + 0.2, 0.3)
    h.roof("Slate", p, H + 0.22, slope=0.9, eaves=0.28, wall=wall, top="Slate")
    chimneys(h, p, H + 0.8, wall, spec["plot"], n=1)


def special_gatehouse(h, s, spec):
    """Middle Temple Gatehouse: red brick and stone Tudor-Gothic gateway building with a wide
    four-centred carriage arch, stone mullioned windows and a battlemented parapet."""
    p = orient(plan(s, least=0.22), 1.0)
    H = float(spec.get("height") or s["h"] or 12.8)
    wall = spec.get("wall", "BrickBrown")
    trim = spec.get("trim", "StoneWarm")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.8, 0.12)
        if w in fronts and w.len > 2.0:
            sc = w.len / 2
            # stone gateway with pointed arch
            h.pane(trim, w, sc - 1.75, sc + 1.75, 0, 4.8, 0.2)
            h.pane("Dark", w, sc - 1.35, sc + 1.35, 0, 2.9, 0.26)
            h.shape("Dark", w, [(sc - 1.35, 2.9), (sc + 1.35, 2.9), (sc + 0.7, 3.55), (sc, 3.85), (sc - 0.7, 3.55)], 0.26)
            h.pane("WoodDk", w, sc - 1.1, sc - 0.08, 0.2, 2.75, 0.3)
            h.pane("WoodDk", w, sc + 0.08, sc + 1.1, 0.2, 2.75, 0.3)
            h.pane(trim, w, sc - 1.85, sc + 1.85, 4.7, 5.15, 0.26)
            # mullioned windows either side and above
            for ss in (sc - 2.7, sc + 2.7, sc - 1.9, sc, sc + 1.9):
                if 0.5 < ss < w.len - 0.5 and abs(ss - sc) > 1.8 or abs(ss - sc) < 0.1:
                    for z0, z1 in ((1.4, 3.6), (6.0, 8.6)):
                        h.pane(trim, w, ss - 0.68, ss + 0.68, z0 - 0.12, z1 + 0.16, 0.13)
                        h.pane("GlassDk", w, ss - 0.55, ss + 0.55, z0, z1, 0.16)
                        for k in (-0.28, 0, 0.28):
                            h.pane(trim, w, ss + k - 0.04, ss + k + 0.04, z0, z1, 0.19)
                        h.pane(trim, w, ss - 0.55, ss + 0.55, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, 0.19)
        else:
            plain_ground(h, w, spec, 3.6)
            upper_sash(h, w, spec, 4.2, H, pid=spec["plot"], brick=True)
        # stone bands, mullioned upper windows and battlemented parapet
        if H > 6:
            for zz in (5.0, 8.7):
                h.pane(trim, w, 0, w.len, zz, zz + 0.22, 0.16)
        h.pane(trim, w, 0, w.len, H - 0.62, H - 0.3, 0.27)
        n = max(3, round(w.len / 1.45))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            q = w.p(ss, H + 0.3, 2.0)
            h.box(trim, q[0] - 0.27, q[0] + 0.27, q[1] - 0.27, q[1] + 0.27, H - 0.25, H + 0.62)
        h.pane(trim, w, 0, w.len, H - 0.25, H + 0.08, 0.25)
    flat_roof(h, p, H, rim=0.55, mat=spec.get("roof", "LeadGrey"), trim=trim)


def special_civic(h, s, spec):
    """Large civic/public building (City of London School, GPO King Edward's Building, Mermaid
    Theatre, halls, big 19th/20th-century institutions): stone block with giant pilasters,
    multi-storey windows, deep cornice and roof plant or pediment."""
    p = orient(plan(s, least=0.35), 1.0)
    H = float(spec.get("height") or s["h"] or 15.0)
    wall = spec.get("wall", "StoneWarm")
    trim = spec.get("trim", "StoneLight")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = min(4.8, H * 0.36)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.8, 0.12)
        if w in fronts and w.len > 2.0:
            if spec.get("shopstyle", "none") == "traditional":
                traditional_shop(h, w, spec, ground, pid=spec["plot"])
            else:
                # rows of tall arched or rectangular windows
                nb = max(2, round(w.len / 3.7))
                for i in range(nb):
                    sc = (i + 0.5) * w.len / nb
                    if i == nb // 2 and w.len > 6:
                        h.pane(trim, w, sc - 0.95, sc + 0.95, 0.65, 3.5, 0.18)
                        h.pane("WoodDk", w, sc - 0.78, sc + 0.78, 0.78, 3.4, 0.22)
                        h.pane("GlassDk", w, sc - 0.5, sc + 0.5, 1.2, 3.05, 0.25)
                    elif spec.get("arched_ground", True):
                        arched(h, w, sc, min(0.92, w.len / nb * 0.28), 1.15, ground - 0.75, trim=trim, glass="GlassDk")
                    else:
                        window(h, w, sc, min(0.78, w.len / nb * 0.26), 1.2, ground - 0.8, trim=trim, glass="GlassDk")
                for i in range(nb + 1):
                    ss = min(max(0.25, w.len * i / nb), w.len - 0.25)
                    h.pane(trim, w, ss - 0.24, ss + 0.24, 0.8, ground - 0.2, 0.3)
                h.pane(trim, w, 0, w.len, ground - 0.3, ground + 0.16, 0.3)
        else:
            plain_ground(h, w, spec, ground)
        # upper storeys with tall windows between pilasters
        top = H - 1.1
        nf = max(1, round((top - ground - 0.3) / 3.7))
        nb = max(2, round(w.len / 4.0))
        for f in range(nf):
            z0 = ground + 0.55 + f * (top - ground - 0.55) / nf + 0.35
            z1 = ground + 0.55 + (f + 1) * (top - ground - 0.55) / nf - 0.45
            if z1 - z0 < 0.7:
                continue
            if f > 0:
                h.pane(trim, w, 0, w.len, z0 - 0.48, z0 - 0.3, 0.13)
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                if f == 0:
                    arched(h, w, sc, min(0.72, w.len / nb * 0.23), z0 - 0.1, z1 + 0.1, trim=trim, glass="GlassDk")
                else:
                    window(h, w, sc, min(0.68, w.len / nb * 0.22), z0, z1, trim=trim, glass="GlassDk")
        for i in range(nb + 1):
            ss = min(max(0.22, w.len * i / nb), w.len - 0.22)
            h.pane(trim, w, ss - 0.26, ss + 0.26, ground + 0.2, top, 0.27)
            h.pane(trim, w, ss - 0.38, ss + 0.38, ground + 0.15, ground + 0.55, 0.33)
        h.pane(trim, w, -0.1, w.len + 0.1, H - 1.25, H - 0.72, 0.4)
        h.pane(trim, w, -0.25, w.len + 0.25, H - 0.72, H - 0.34, 0.58)
        h.pane(trim, w, -0.06, w.len + 0.06, H - 0.34, H + 0.28, 0.38)
    if spec.get("pediment"):
        w = max(fronts, key=lambda q: q.len)
        s0, s1 = w.len * 0.3, w.len * 0.7
        sc = (s0 + s1) / 2
        pts = [w.p(s0, H + 0.28, 0.5), w.p(sc, H + 2.9, 0.5), w.p(s1, H + 0.28, 0.5)]
        h.solid(trim, pts + [(p[0], p[1], p[2] + 0.3) for p in pts], [(0, 1, 2), (3, 5, 4), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
    flat_roof(h, p, H + 0.3, rim=0.75, mat=spec.get("roof", "LeadGrey" if spec.get("roofmat") == "lead" else spec.get("roof", "Roof")), trim=trim)
    plant_units(h, p, H + 0.35, spec["plot"], n=2, solar=1 if H > 20 else 0)


def special_church_classical(h, s, spec):
    """A classical City church (St Mary Woolnoth style): Portland-stone box with giant pilasters,
    arched windows, balustrade and twin west towers or dome."""
    p = orient(plan(s, least=0.3), 1.0)
    H = float(spec.get("height") or s["h"] or 15.0)
    wall = spec.get("wall", "StonePortland")
    trim = spec.get("trim", "StoneLight")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = min(4.8, H * 0.38)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.95, 0.14)
        # rusticated base
        for zz in (1.3, 2.0, 2.7, 3.4):
            if zz + 0.08 < ground:
                h.pane("StoneDk", w, 0, w.len, zz, zz + 0.07, 0.09)
        nb = max(2, round(w.len / 4.0))
        for i in range(nb):
            sc = (i + 0.5) * w.len / nb
            if i == nb // 2 and w in fronts:
                arched(h, w, sc, min(0.95, w.len / nb * 0.27), 1.1, ground - 0.2, trim=trim, glass="GlassDk")
                h.pane(trim, w, sc - 1.15, sc + 1.15, 1.45, ground + 0.3, 0.18)
            else:
                arched(h, w, sc, min(0.9, w.len / nb * 0.27), 1.2, ground - 0.18, trim=trim, glass="GlassDk")
        for i in range(nb + 1):
            ss = min(max(0.25, w.len * i / nb), w.len - 0.25)
            h.pane(trim, w, ss - 0.26, ss + 0.26, 0.95, H - 0.6, 0.3)
            h.pane(trim, w, ss - 0.36, ss + 0.36, 0.95, 1.4, 0.36)
        h.pane(trim, w, 0, w.len, ground + 0.2, ground + 0.62, 0.3)
        nb2 = max(2, round(w.len / 3.8))
        for i in range(nb2):
            sc = (i + 0.5) * w.len / nb2
            if w in fronts and i == nb2 // 2:
                window(h, w, sc, 0.72, ground + 1.1, H - 2.2, trim=trim, glass="GlassDk")
            else:
                arched(h, w, sc, min(0.74, w.len / nb2 * 0.23), ground + 1.0, H - 1.8, trim=trim, glass="GlassDk")
        for i in range(nb2 + 1):
            ss = min(max(0.24, w.len * i / nb2), w.len - 0.24)
            h.pane(trim, w, ss - 0.26, ss + 0.26, ground + 1.0, H - 1.4, 0.3)
        h.pane(trim, w, -0.12, w.len + 0.12, H - 1.3, H - 0.85, 0.4)
        h.pane(trim, w, -0.28, w.len + 0.28, H - 0.85, H - 0.45, 0.6)
        # balustrade
        n = max(2, round(w.len / 1.4))
        for i in range(n + 1):
            ss = w.len * i / n
            q = w.p(ss, H - 0.45, 0.18)
            h.box(trim, q[0] - 0.1, q[0] + 0.1, q[1] - 0.1, q[1] + 0.1, H - 0.45, H + 0.3)
        h.pane(trim, w, 0, w.len, H + 0.2, H + 0.38, 0.24)
    flat_roof(h, p, H, rim=0.6, mat=spec.get("roof", "LeadGrey"), trim=trim)
    # projecting portico/columns on the front, and a tower or dome
    wfront = max(fronts, key=lambda q: q.len)
    if spec.get("portico"):
        sc = wfront.len / 2
        for k in (-1.0, -0.5, 0.0, 0.5, 1.0):
            q = wfront.p(sc + k * 1.25, 0.0, 1.1)
            h.column(q[0], q[1], 0.32, 0.4, ground + 2.4, trim, 12)
        q = wfront.p(sc, ground + 2.4, 1.2)
        h.box(trim, q[0] - 2.9, q[0] + 2.9, q[1] - 0.7, q[1] + 0.7, ground + 2.4, ground + 3.2)
        h.box(trim, q[0] - 3.1, q[0] + 3.1, q[1] - 0.85, q[1] + 0.85, ground + 3.2, ground + 3.6)
    c, u, long, wide = axes(p)
    if spec.get("dome"):
        dc = c + Vector((0, 0))
        h.prism(trim, h.ngon(16, min(long, wide) * 0.24, dc.x, dc.y), H + 0.35, H + 1.9)
        h.prism(wall, h.ngon(16, min(long, wide) * 0.21, dc.x, dc.y), H + 1.9, H + 3.6)
        h.turned(trim, dc.x, dc.y, [(min(long, wide) * 0.22, H + 3.6), (min(long, wide) * 0.18, H + 5.0), (min(long, wide) * 0.1, H + 6.2), (0.4, H + 7.0)], 16)
        h.box("Gold", dc.x - 0.15, dc.x + 0.15, dc.y - 0.15, dc.y + 0.15, H + 7.0, H + 8.4)
    if spec.get("towers") == 1:
        side = spec.get("tower_side", "front")
        if side == "left":
            q = c - u * (long * 0.5 - 2.2)
        elif side == "right":
            q = c + u * (long * 0.5 - 2.2)
        else:
            q = c + Vector((math.sin(math.radians(spec.get("yaw", 0))), math.cos(math.radians(spec.get("yaw", 0))))) * (wide * 0.5 - 2.2)
        hw = 1.95
        tp = [(q.x - hw, q.y - hw), (q.x + hw, q.y - hw), (q.x + hw, q.y + hw), (q.x - hw, q.y + hw)]
        th = H + float(spec.get("tower_h", 8.0))
        h.prism(wall, tp, H - 0.2, th)
        h.prism(trim, [(q.x - hw - 0.1, q.y - hw - 0.1), (q.x + hw + 0.1, q.y - hw - 0.1), (q.x + hw + 0.1, q.y + hw + 0.1), (q.x - hw - 0.1, q.y + hw + 0.1)], th - 0.45, th + 0.25)
        for w in h.walls(Polygon(tp)):
            sc = w.len / 2
            arched(h, w, sc, 0.55, th - 4.0, th - 1.4, trim=trim, glass="GlassDk")
        h.turned(trim, q.x, q.y, [(hw * 0.85, th + 0.25), (hw * 0.55, th + 1.5), (hw * 0.22, th + 2.6), (0.25, th + 3.2)], 8)
        h.box("Gold", q.x - 0.12, q.x + 0.12, q.y - 0.12, q.y + 0.12, th + 3.2, th + 4.2)
    if spec.get("towers") == 2:
        for side in (-1, 1):
            q = c + u * (side * (long * 0.5 - 2.2)) + Vector((0, 0))
            hw = 1.85
            tp = [(q.x - hw, q.y - hw), (q.x + hw, q.y - hw), (q.x + hw, q.y + hw), (q.x - hw, q.y + hw)]
            th = H + float(spec.get("tower_h", 8.0))
            h.prism(wall, tp, H - 0.2, th)
            h.prism(trim, [(q.x - hw - 0.1, q.y - hw - 0.1), (q.x + hw + 0.1, q.y - hw - 0.1), (q.x + hw + 0.1, q.y + hw + 0.1), (q.x - hw - 0.1, q.y + hw + 0.1)], th - 0.45, th + 0.25)
            for w in h.walls(Polygon(tp)):
                sc = w.len / 2
                arched(h, w, sc, 0.55, th - 4.0, th - 1.4, trim=trim, glass="GlassDk")
            h.turned(trim, q.x, q.y, [(hw * 0.85, th + 0.25), (hw * 0.55, th + 1.5), (hw * 0.22, th + 2.6), (0.25, th + 3.2)], 8)
            h.box("Gold", q.x - 0.12, q.x + 0.12, q.y - 0.12, q.y + 0.12, th + 3.2, th + 4.2)


def special(h, s, spec):
    name = spec.get("special", "")
    if name == "tudor":
        special_tudor(h, s, spec)
    elif name == "bank":
        special_bank(h, s, spec)
    elif name == "blackfriar":
        special_blackfriar(h, s, spec)
    elif name == "gatehouse":
        special_gatehouse(h, s, spec)
    elif name == "civic":
        special_civic(h, s, spec)
    elif name == "church_classical":
        special_church_classical(h, s, spec)
    else:
        office_stone(h, s, spec)


BUILDERS = {
    "office_glass": office_glass,
    "office_stone": office_stone,
    "office_brick": office_brick,
    "shop_brick": shop_brick,
    "shop_stone": shop_stone,
    "pub": pub_building,
    "kiosk": kiosk,
    "church": church,
    "church_classical": special_church_classical,
    "storey_office": storey_office,
    "special": special,
}


def office_clad(h, s, spec):
    p = orient(plan(s, least=0.35), 1.0)
    H = float(spec.get("height") or s["h"] or 12.0)
    wall = spec.get("wall", "PanelGrey")
    trim = spec.get("trim", "Metal")
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    ground = min(4.3, H * 0.45)
    fronts = front_walls(walls, spec.get("yaw", 0))
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.11)
        if w in fronts and w.len > 2.0:
            if spec.get("shopstyle", "modern") == "modern":
                modern_shop(h, w, spec, ground)
            elif spec.get("shopstyle") == "none":
                plain_ground(h, w, spec, ground, True)
            else:
                traditional_shop(h, w, spec, ground)
        else:
            plain_ground(h, w, spec, ground)
        upper_clad(h, w, spec, ground, H, front=w in fronts, pid=spec["plot"])
        h.pane(trim, w, 0, w.len, H - 0.55, H - 0.22, 0.2)
        h.pane(trim, w, -0.1, w.len + 0.1, H - 0.22, H, 0.32)
    flat_roof(h, p, H, rim=0.72, mat=spec.get("roof", "Roof"), trim=trim)
    plant_units(h, p, H + 0.05, spec["plot"], n=3, solar=1 if H > 18 else 0)
    if H > 21:
        c, u, long, wide = axes(p)
        if long > 14 and wide > 9:
            q = c - u * (long * 0.12)
            h.block(wall, (q.x, q.y), u, min(7.5, long * 0.32), min(4.8, wide * 0.3), H + 0.05, H + 2.2)
            h.block("Metal", (q.x, q.y), u, min(6.8, long * 0.29), min(4.2, wide * 0.27), H + 2.2, H + 2.35)


BUILDERS["office_clad"] = office_clad


def build_one(spec, outdir):
    pid = spec["plot"]
    s = plot_shape(pid)
    s["id"] = pid
    s["h"] = spec.get("height") or s["h"]
    s["n"] = spec.get("label") or s.get("n")
    h = base(**EXTRA)
    style = spec.get("style", "shop_brick")
    fn = BUILDERS.get(style)
    if fn is None:
        raise ValueError(f"unknown style {style}")
    fn(h, s, spec)
    export(h, f"lo_city_{pid}", s["c"], outdir, GLOW2)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT = args[0]
    if len(args) > 1:
        ONLY = set(int(x) for x in args[1:])
    os.makedirs(OUT, exist_ok=True)
    manifest = json.load(open(os.path.join(HERE, "city_roads.json"), encoding="utf8"))
    specs = manifest["plots"] if isinstance(manifest, dict) else manifest
    for i, spec in enumerate(specs):
        pid = spec["plot"]
        if ONLY and pid not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            build_one(spec, OUT)
            print("OK", pid, spec.get("style"), spec.get("label", "")[:30], flush=True)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid, flush=True)


if __name__ == "__main__":
    main()
