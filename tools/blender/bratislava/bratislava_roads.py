"""Remaining roadside objects along the main roads of all Bratislava districts: the low garages,
kiosks, shops, service buildings and larger commercial/office/civic blocks that still stood in
the standard shader, drawn from the real tile outlines and the latest Google Street View
(reference only, viewed January 2027). Each plot gets one ba_<plot>.glb keyed "#<plot>".
Ordinary family houses, concrete panel blocks and tiny outbuildings keep the standard shader
looks as GAME_RULES.md requires; the first 148 Petr?alka objects include the named special
structures (parking deck, passage, renovated panel blocks).

Run: blender --background --python tools/blender/bratislava/bratislava_roads.py -- <raw folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt into
public/models and run tools/blender/bratislava/register.py.

The per-building style, colours, roof, doors, shopfront and visible fascia name are recorded in
bratislava_roads.json; the builders below turn them into low-poly Bratislava buildings on the real
plot outlines.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from sustekova import COLOURS as SCOLS, GLOW, plot_shape, sign  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

EXTRA = dict(
    Brick="a8644c", BrickDark="7a4a3b", BrickYellow="b69a6e", PlasterGrey="c9c6bd",
    PlasterCream="e7ddc8", PlasterPink="dcc0ad", PlasterGreen="c2cdb8", PlasterBlue="b8c9d2",
    PlasterYellow="e6d7a8", PanelGrey="b5bab8", PanelWhite="e8e7e1", PanelBeige="d8cfbc",
    PanelBlue="8aa4b5", PanelGreen="9bae99", PanelDark="4a5054", PanelBrown="8a7768",
    RoofRed="984f3d", RoofBrown="7c5140", RoofGrey="737a7c", RoofDark="4f5559", RoofFlat="83898a",
    Asphalt="5c6163", Garage="7d8588", GarageDk="5d6669", GarageGreen="5d7767", GarageBrown="7c6452",
    ShopWarm="e8c48c", SignOrange="dd7a24", SignYellow="e8c53c", SignGreenDk="1f5c3a",
    SignPurple="6a3c78", Fascia="23282c", Warm="ffe0a8", GlassWarm="8a7a58", WhiteFascia="f2efe8",
    AwningRed="b23a32", AwningGreen="2f6b4d", AwningBlue="2d5f88", AwningCream="e2d6b8",
    FlowerRed="cc4455", FlowerPink="e58aa0", FlowerYellow="e6cf55", MetalDark="3a4044",
    Duct="9ea5a5", Seam="c2c7c8", Mint="8fbfae", KrajBlue="1b3d6e", PanelPink="d8b0b0",
    PanelRose="c99696", GraffitiOrange="de7a2b", GraffitiRed="c84732", GraffitiYellow="e2b63a",
    ConcreteLight="cfd0ca", Parking="8f9392", Pillar="bdbdb5", PanelTeal="79a79c",
    Salmon="c4675c", PanelHoney="b7a27a", PubBurgundy="7a2a2e", Concrete="a9aaa4",
    GlassSky="9fc0d4", BrickBrown="7a4a3b", GlassTeal="4f7b86", Gold="d5aa42",
    DarkFrame="23282c", Cream="ece2cb", Beige="e0d6c2", GlassNavy="2c4861",
)
GLOW2 = {**GLOW, "Letters": 0.16, "Warm": 0.85, "Shop": 0.18, "ShopCool": 0.2, "ShopWarm": 0.2,
         "SignOrange": 0.05, "SignRed": 0.05, "SignYellow": 0.06, "SignGreen": 0.05,
         "GlassWarm": 0.15, "Lamp": 0.9}


def hsh(*a):
    x = 54321
    for v in a:
        x = (x * 1103515 + int(v) * 12347 + 1013904223) & 0x7FFFFFFF
    return x


def is_front(w, yaw, least=0.35):
    """The wall faces the nearest main road. yaw runs from the road point to the plot centre,
    so the road-facing outward normal is opposite that direction."""
    fv = Vector((-math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))))
    return w.n.dot(fv) > least


def front_walls(walls, yaw, min_len=1.2):
    fs = [w for w in walls if w.len >= min_len and is_front(w, yaw)]
    if not fs:
        fs = [max(walls, key=lambda q: q.len)]
    return fs


def flat_roof(h, p, z, rim=0.42, mat="Roof", trim="Trim"):
    h.lid(mat, p, z)
    h.ring(trim, list(p.exterior.coords)[:-1], 0, 0.3, z - 0.08, z + rim)
    for r in p.interiors:
        h.ring(trim, list(r.coords), 0, 0.3, z - 0.08, z + rim)


def roof_units(h, p, z, seed, n=2, scale=1.0):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    if long < 6 or wide < 4:
        return
    spots = ((0.18, 0.12, 3.2, 1.8, 0.8), (-0.2, -0.1, 2.4, 1.5, 0.65), (0.0, 0.18, 2.0, 1.2, 0.5))
    mats = (("Vent", "Metal"), ("Metal", "Vent"), ("Duct", "Dark"))
    for k, (i, j, l, wd, hh) in enumerate(spots[:n]):
        q = c + u * (long * i) + v * (wide * j)
        a, b = mats[(k + seed) % len(mats)]
        h.block(a, (q.x, q.y), u, l * scale, wd * scale, z, z + hh)
        h.block(b, (q.x, q.y), u, l * scale * 0.7, wd * scale * 0.6, z + hh, z + hh + 0.08)


def sign_board(h, w, label, board="SignBlue", letters="Board", z0=2.7, z1=3.2, d=0.16):
    if not label or w.len < 1.4:
        return
    wide = min(w.len - 0.3, max(len(label) * (z1 - z0) * 0.5 + 0.35, (z1 - z0) * 2.6))
    if wide < (z1 - z0) * 1.4:
        wide = max(0.4, w.len - 0.25)
    s0, s1 = max(0.12, w.len / 2 - wide / 2), min(w.len - 0.12, w.len / 2 + wide / 2)
    h.pane("Trim", w, s0 - 0.06, s1 + 0.06, z0 - 0.06, z1 + 0.06, d - 0.03)
    h.pane(board, w, s0, s1, z0, z1, d)
    high = min(0.46, (z1 - z0) * 0.62)
    if wide > 0.6:
        h.text(w, w.len / 2, z0 + (z1 - z0 - high) * 0.5 - high * 0.05, high, label, letters, d + 0.05, most=wide - 0.25)


def roller_door(h, w, a, b, z0, z1, door="Garage", frame="Frame", dark="GarageDk"):
    h.pane(frame, w, a - 0.12, b + 0.12, z0 - 0.08, z1 + 0.12, 0.09)
    h.pane(door, w, a, b, z0, z1, 0.125)
    n = max(3, int((z1 - z0) / 0.42))
    for k in range(1, n):
        zz = z0 + (z1 - z0) * k / n
        h.pane(dark, w, a, b, zz - 0.03, zz + 0.03, 0.15)
    h.pane(dark, w, a, b, z1 - 0.23, z1 - 0.14, 0.16)
    if b - a > 2.5:
        mid = (a + b) / 2
        h.pane(dark, w, mid - 0.65, mid + 0.65, z1 - 0.38, z1 - 0.27, 0.17)
        h.pane("GlassDk", w, mid - 0.56, mid + 0.56, z1 - 0.36, z1 - 0.29, 0.18)


def framed_window(h, w, s, half, z0, z1, trim="Trim", frame="Frame", glass="GlassDk", d=0.07, bars=True, sill=True):
    h.pane(trim, w, s - half - 0.14, s + half + 0.14, z0 - 0.12, z1 + 0.18, d - 0.01)
    h.pane(frame, w, s - half, s + half, z0, z1, d)
    h.pane(glass, w, s - half + 0.08, s + half - 0.08, z0 + 0.08, z1 - 0.08, d + 0.02)
    if bars:
        h.pane(frame, w, s - 0.04, s + 0.04, z0 + 0.08, z1 - 0.08, d + 0.04)
        h.pane(frame, w, s - half + 0.08, s + half - 0.08, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, d + 0.04)
    if sill:
        h.pane(trim, w, s - half - 0.22, s + half + 0.22, z0 - 0.2, z0 - 0.08, d + 0.05)


def shopfront(h, w, spec, z0=0.45, z1=2.9, front=True):
    """Glazed shopfront with stall riser, mullions, door and fascia."""
    if not front or w.len < 1.8:
        # side/back: simple service door and a small window
        if w.len < 1.2:
            return
        n = max(1, int((w.len - 0.6) / 3.0))
        for i in range(n):
            sc = w.len * (i + 0.5) / n
            if i == 0 and w.len > 2.2:
                h.pane("Frame", w, sc - 0.55, sc + 0.55, 0.0, 2.1, 0.09)
                h.pane(spec.get("door", "DoorDk"), w, sc - 0.44, sc + 0.44, 0.05, 2.0, 0.12)
            elif w.len > 2.0:
                framed_window(h, w, sc, 0.65, 1.15, 2.05, trim="Trim", glass="GlassDk", bars=True, sill=False)
        return
    board = spec.get("board", "SignBlue")
    letters = spec.get("letters", "Board")
    glass = spec.get("shopglass", "ShopCool")
    stall = spec.get("stall", "Plinth")
    frame = spec.get("frame", "Frame")
    door = spec.get("door", "DoorDk")
    # plinth and glazing bays
    h.pane(stall, w, 0.15, w.len - 0.15, z0, z0 + 0.42, 0.11)
    h.pane(frame, w, 0.12, w.len - 0.12, z0 - 0.06, z1 + 0.08, 0.09)
    nb = max(1, min(24, round((w.len - 0.3) / (2.7 if w.len > 3 else 1.8))))
    bay = (w.len - 0.3) / nb
    door_set = False
    for i in range(nb):
        a = 0.15 + i * bay + 0.08
        b = 0.15 + (i + 1) * bay - 0.08
        if b - a < 0.7:
            continue
        # door in the first bay on wider fronts, or centred on narrow ones
        if not door_set and (i == 0 or w.len < 3.2):
            dx = (a + b) / 2 if w.len < 3.2 else a + min(0.85, (b - a) * 0.32)
            h.pane(frame, w, dx - 0.62, dx + 0.62, 0.0, z1 - 0.12, 0.12)
            h.pane(door, w, dx - 0.5, dx + 0.5, 0.06, z1 - 0.22, 0.15)
            h.pane(glass, w, dx - 0.36, dx + 0.36, 1.15, z1 - 0.48, 0.18)
            h.pane("Lamp", w, dx + 0.28, dx + 0.36, 1.05, 1.3, 0.21)
            door_set = True
            # remaining glazing beside the door
            if dx - a > 1.3:
                h.pane(frame, w, a, dx - 0.68, 0.9, z1 - 0.12, 0.14)
                h.pane(glass, w, a + 0.1, dx - 0.78, 0.98, z1 - 0.24, 0.17)
                h.pane(frame, w, (a + dx - 0.68) / 2 - 0.04, (a + dx - 0.68) / 2 + 0.04, 0.98, z1 - 0.24, 0.2)
        else:
            h.pane(frame, w, a, b, 0.92, z1 - 0.12, 0.14)
            h.pane(glass, w, a + 0.1, b - 0.1, 1.0, z1 - 0.24, 0.17)
            mid = (a + b) / 2
            h.pane(frame, w, mid - 0.045, mid + 0.045, 1.0, z1 - 0.24, 0.2)
            h.pane(frame, w, a + 0.1, b - 0.1, 1.92, 2.0, 0.2)
            h.pane(stall, w, a + 0.1, b - 0.1, z0 + 0.08, 0.94, 0.15)
    # fascia board across the front
    fz0, fz1 = z1 + 0.12, min(z1 + 0.72, (spec.get("height") or z1 + 1.4) - 0.1)
    h.pane(board, w, 0.08, w.len - 0.08, fz0, fz1, 0.2)
    h.pane(frame, w, 0.04, w.len - 0.04, fz1, fz1 + 0.1, 0.26)
    h.pane(frame, w, 0.04, w.len - 0.04, fz0 - 0.07, fz0, 0.24)
    if spec.get("label"):
        sign_board(h, w, spec["label"], board, letters, fz0 + 0.07, fz1 - 0.05, 0.24)
    aw = spec.get("awning")
    if aw:
        h.pane(aw, w, 0.25, w.len - 0.25, z1 + 0.04, z1 + 0.16, 0.9)
        h.pane(aw, w, 0.25, w.len - 0.25, z1 - 0.12, z1 + 0.04, 0.98)


def draw_low(h, s, spec):
    """Low flat-roof garage, workshop, technical building or small shed."""
    pid = spec["plot"]
    p = orient(plan(s, least=0.16), 1.0)
    H = float(spec.get("height") or s.get("h") or 4.0)
    wall = spec.get("wall", "Wall")
    trim = spec.get("trim", "Trim")
    h.shell(wall, p, 0, H)
    walls = h.walls(p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=1.0)
    for w in walls:
        if w.len < 0.7:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.32, 0.07)
        front = w in fronts
        if front and w.len > 3.6 and spec.get("doors", "roller") == "roller":
            n = max(1, min(20, int((w.len - 0.3) / 3.0)))
            bay = (w.len - 0.3) / n
            for i in range(n):
                a, b = 0.15 + i * bay + 0.1, 0.15 + (i + 1) * bay - 0.1
                if b - a > 1.8:
                    roller_door(h, w, a, b, 0.05, min(H - 0.55, 2.5), spec.get("garage", "Garage"), frame=spec.get("frame", "Frame"), dark=spec.get("garagedark", "GarageDk"))
                else:
                    framed_window(h, w, (a + b) / 2, min(0.55, (b - a) * 0.3), 1.2, min(H - 0.9, 2.2), trim=trim, glass="GlassDk", bars=False)
        elif front:
            n = max(1, int((w.len - 0.4) / 2.8))
            for i in range(n):
                sc = w.len * (i + 0.5) / n
                if i == 0 and w.len > 2.0:
                    h.pane("Frame", w, sc - 0.52, sc + 0.52, 0.04, min(H - 0.55, 2.15), 0.1)
                    h.pane(spec.get("door", "DoorDk"), w, sc - 0.42, sc + 0.42, 0.1, min(H - 0.65, 2.05), 0.13)
                elif w.len > 1.8:
                    framed_window(h, w, sc, min(0.58, w.len / n * 0.3), 1.15, min(H - 0.75, 2.15), trim=trim, glass="GlassDk", bars=False)
        else:
            if w.len > 2.2:
                n = max(1, int((w.len - 0.5) / 3.2))
                for i in range(n):
                    sc = w.len * (i + 0.5) / n
                    if i == 0 and spec.get("side_door", True) and w.len > 3.0:
                        h.pane("Frame", w, sc - 0.48, sc + 0.48, 0.04, 2.05, 0.09)
                        h.pane(spec.get("door", "DoorDk"), w, sc - 0.38, sc + 0.38, 0.1, 1.95, 0.12)
                    elif w.len > 2.4:
                        framed_window(h, w, sc, 0.5, 1.35, 2.05, trim=trim, glass="GlassDk", bars=False, sill=False)
        h.pane(trim, w, 0, w.len, H - 0.24, H, 0.13)
    if spec.get("label"):
        wf = max(fronts, key=lambda q: q.len)
        sign_board(h, wf, spec["label"], spec.get("board", "Board"), spec.get("letters", "SignBlue"),
                   min(H - 0.62, 3.05), min(H - 0.12, 3.55), 0.19)
    if spec.get("roof_type", "flat") in ("gable", "mono") and H < 5.5:
        mat = spec.get("roofmat", "RoofGrey")
        if spec.get("roof_type") == "gable":
            h.roof(mat, p, H + 0.18, slope=0.75, eaves=0.25, wall=wall, top=mat)
        else:
            flat_roof(h, p, H, 0.25, mat=spec.get("roof", "RoofFlat"), trim=trim)
    else:
        flat_roof(h, p, H, 0.42, mat=spec.get("roof", "Roof"), trim=trim)
        roof_units(h, p, H, pid, n=1 if p.area < 90 else 2)


def draw_kiosk(h, s, spec):
    pid = spec["plot"]
    p = orient(plan(s, least=0.12), 1.0)
    H = float(spec.get("height") or min(s.get("h") or 3.2, 4.2))
    H = max(2.7, min(H, 4.6))
    wall = spec.get("wall", "Wall")
    trim = spec.get("trim", "Trim")
    h.shell(wall, p, 0, H)
    walls = h.walls(p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=0.8)
    for w in walls:
        if w.len < 0.7:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.32, 0.07)
        if w in fronts:
            shopfront(h, w, {**spec, "height": H}, z0=0.42, z1=min(2.75, H - 0.75))
            h.pane(trim, w, 0, w.len, H - 0.2, H, 0.16)
        else:
            n = max(1, int((w.len - 0.4) / 2.8))
            for i in range(n):
                sc = w.len * (i + 0.5) / n
                if i == 0 and w.len > 2.0:
                    h.pane("Frame", w, sc - 0.48, sc + 0.48, 0.04, min(H - 0.5, 2.05), 0.09)
                    h.pane(spec.get("door", "DoorDk"), w, sc - 0.38, sc + 0.38, 0.1, min(H - 0.6, 1.95), 0.12)
                elif w.len > 1.8:
                    framed_window(h, w, sc, 0.52, 1.2, min(H - 0.65, 2.05), trim=trim, glass="GlassDk", bars=False)
            h.pane(trim, w, 0, w.len, H - 0.2, H, 0.16)
    flat_roof(h, p, H, 0.38, mat=spec.get("roof", "Roof"), trim=trim)
    roof_units(h, p, H, pid, n=1)


def draw_shop(h, s, spec):
    """Single/two-storey shop or service pavilion with glazed shopfront(s)."""
    pid = spec["plot"]
    p = orient(plan(s, least=0.2), 1.0)
    H = float(spec.get("height") or s.get("h") or 4.4)
    wall = spec.get("wall", "Wall")
    trim = spec.get("trim", "Trim")
    h.shell(wall, p, 0, H)
    walls = h.walls(p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=1.2)
    G = min(3.45, H * 0.55) if H > 4.2 else H
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.36, 0.08)
        front = w in fronts
        if front and w.len > 1.8:
            shopfront(h, w, spec, z0=0.42, z1=G - 0.42)
            if H > G + 0.6:
                h.pane(trim, w, 0, w.len, G + 0.02, G + 0.22, 0.16)
        else:
            shopfront(h, w, spec, front=False)
        # upper storeys on taller pavilions
        top = H - 0.35
        if top - G > 1.0:
            # panel seams or one row of windows
            if spec.get("upper", "windows") == "windows":
                nf = max(1, round((top - G - 0.25) / 2.9))
                for f in range(nf):
                    z0 = G + 0.45 + f * (top - G - 0.35) / nf
                    z1 = G + 0.45 + (f + 1) * (top - G - 0.35) / nf - 0.35
                    if z1 - z0 < 0.6:
                        continue
                    nb = max(2, round(w.len / 2.9))
                    for i in range(nb):
                        sc = (i + 0.5) * w.len / nb
                        framed_window(h, w, sc, min(0.68, w.len / nb * 0.28), z0, z1, trim=trim, glass=spec.get("glass", "GlassDk"))
            else:
                for i in range(1, max(2, round(w.len / 2.4))):
                    ss = w.len * i / max(2, round(w.len / 2.4))
                    h.pane(spec.get("seam", "PanelDk"), w, ss - 0.04, ss + 0.04, G + 0.1, top, 0.07)
                h.pane(spec.get("band", trim), w, 0, w.len, top - 0.35, top - 0.16, 0.12)
        h.pane(trim, w, 0, w.len, H - 0.28, H, 0.16)
    if spec.get("roof_type", "flat") == "slate":
        mat = spec.get("roofmat", "RoofRed")
        h.roof(mat, p, H + 0.25, slope=0.8, eaves=0.3, wall=wall, top=mat)
    else:
        flat_roof(h, p, H, 0.48, mat=spec.get("roof", "Roof"), trim=trim)
        roof_units(h, p, H, pid, n=2 if H > 5 else 1)
        cv = spec.get("canopy")
        if cv:
            wf = max(fronts, key=lambda q: q.len)
            h.pane(cv if isinstance(cv, str) else trim, wf, 0.2, wf.len - 0.2, G + 0.12, G + 0.26, 0.85)


def draw_office(h, s, spec):
    """Larger low/mid-rise commercial, office, health-service or school building."""
    pid = spec["plot"]
    p = orient(plan(s, least=0.25), 1.0)
    H = float(spec.get("height") or s.get("h") or 8.0)
    wall = spec.get("wall", "PanelGrey")
    trim = spec.get("trim", "Trim")
    glass = spec.get("glass", "GlassDk")
    glass2 = spec.get("glass2", "Glass")
    h.shell(wall, p, 0, H)
    walls = h.walls(p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=1.5)
    style = spec.get("facade", "grid")
    G = spec.get("ground", min(4.0, H * 0.42)) if H > 5.2 else H
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.09)
        front = w in fronts
        if front and w.len > 2.0:
            if spec.get("shopstyle") == "roller":
                n = max(1, min(20, int((w.len - 0.3) / 3.0)))
                bay = (w.len - 0.3) / n
                for i in range(n):
                    a, b = 0.15 + i * bay + 0.1, 0.15 + (i + 1) * bay - 0.1
                    if b - a > 1.8:
                        roller_door(h, w, a, b, 0.05, min(H - 0.55, 2.7), spec.get("garage", "Garage"), frame=spec.get("frame", "Frame"), dark=spec.get("garagedark", "GarageDk"))
            elif spec.get("shopstyle") == "shopfront":
                shopfront(h, w, {**spec, "height": G + 0.1}, z0=0.45, z1=G - 0.48)
            else:
                # office/school entrance: glazed bays, central door, canopy
                h.pane("Frame", w, 0.3, w.len - 0.3, 0.55, G - 0.35, 0.12)
                h.pane(spec.get("shopglass", "ShopCool"), w, 0.45, w.len - 0.45, 0.68, G - 0.5, 0.15)
                nb = max(2, round(w.len / 2.6))
                for i in range(1, nb):
                    ss = 0.45 + (w.len - 0.9) * i / nb
                    h.pane("Frame", w, ss - 0.06, ss + 0.06, 0.68, G - 0.5, 0.18)
                es = w.len / 2
                h.pane("Frame", w, es - 0.72, es + 0.72, 0.45, G - 0.35, 0.2)
                h.pane(glass, w, es - 0.6, es + 0.6, 0.55, G - 0.45, 0.23)
                h.pane("Frame", w, es - 0.045, es + 0.045, 0.55, G - 0.45, 0.26)
                if spec.get("canopy", True):
                    h.pane(trim, w, 0.15, w.len - 0.15, G - 0.32, G - 0.14, 0.62)
            h.pane(trim, w, 0, w.len, G - 0.08, G + 0.16, 0.17)
        else:
            shopfront(h, w, spec, front=False)
        # upper floors
        top = H - 0.55
        if top - G > 0.9:
            if style == "ribbon":
                nf = max(1, round((top - G) / 3.0))
                fh = (top - G) / nf
                for f in range(nf):
                    z0 = G + f * fh + 0.55
                    z1 = G + (f + 1) * fh - 0.45
                    if z1 - z0 < 0.55:
                        continue
                    h.pane("Frame", w, 0.22, w.len - 0.22, z0 - 0.09, z1 + 0.09, 0.11)
                    h.pane(glass if (f + pid) % 3 else glass2, w, 0.32, w.len - 0.32, z0, z1, 0.14)
                    nb = max(2, min(30, round(w.len / 2.6)))
                    for i in range(1, nb):
                        ss = 0.32 + (w.len - 0.64) * i / nb
                        h.pane("Frame", w, ss - 0.06, ss + 0.06, z0, z1, 0.18)
                    h.pane("Frame", w, 0.32, w.len - 0.32, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, 0.17)
            elif style == "glass":
                nf = max(1, round((top - G) / 3.1))
                fh = (top - G) / nf
                nb = max(2, min(16 if H > 60 else 28, round(w.len / 2.4)))
                bay = w.len / nb
                for f in range(nf):
                    z0 = G + f * fh + 0.3
                    z1 = G + (f + 1) * fh - 0.35
                    if z1 - z0 < 0.55:
                        continue
                    h.pane(spec.get("band", "PanelWhite"), w, 0, w.len, z0 - 0.35, z0 - 0.05, 0.09)
                    for i in range(nb):
                        a, b = i * bay + 0.08, (i + 1) * bay - 0.08
                        g = glass if (i + f + pid) % 4 else glass2
                        h.pane(g, w, a, b, z0, z1, 0.115)
                        if bay > 1.6:
                            h.pane("Frame", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, z0, z1, 0.15)
                    for i in range(nb + 1):
                        ss = min(max(0.05, i * bay), w.len - 0.05)
                        h.pane("Frame", w, ss - 0.06, ss + 0.06, z0, z1, 0.17)
                    h.pane("Frame", w, 0, w.len, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, 0.16)
                for i in range(0, nb + 1, 2):
                    ss = min(max(0.12, i * bay), w.len - 0.12)
                    h.pane(spec.get("pier", "PanelWhite"), w, ss - 0.13, ss + 0.13, G, top, 0.2)
            else:
                nf = max(1, round((top - G) / 3.05))
                fh = (top - G) / nf
                for f in range(nf):
                    z0 = G + f * fh + 0.55
                    z1 = G + (f + 1) * fh - 0.5
                    if z1 - z0 < 0.6:
                        continue
                    if spec.get("bands", True) and f > 0:
                        h.pane(spec.get("band", "PanelDk"), w, 0, w.len, G + f * fh - 0.1, G + f * fh + 0.07, 0.09)
                    nb = max(2, min(32, round(w.len / 3.0)))
                    for i in range(nb):
                        sc = (i + 0.5) * w.len / nb
                        framed_window(h, w, sc, min(0.78, w.len / nb * 0.3), z0, z1, trim=spec.get("surround", trim), glass=glass if (i + f) % 3 else glass2)
                # panel seams every bay
                for i in range(1, max(2, round(w.len / 2.8))):
                    ss = w.len * i / max(2, round(w.len / 2.8))
                    h.pane(spec.get("seam", "PanelDk"), w, ss - 0.035, ss + 0.035, G, top, 0.075)
        if spec.get("accent") and top - G > 0.9:
            ns = max(1, round(w.len / spec.get("accent_gap", 6.5)))
            for i in range(ns):
                ss = (i + 0.5) * w.len / ns
                if i % max(1, spec.get("accent_every", 2)) == 0:
                    h.pane(spec["accent"], w, ss - 0.42, ss + 0.42, G + 0.05, top - 0.05, 0.13)
        h.pane(trim, w, 0, w.len, H - 0.5, H - 0.22, 0.2)
        h.pane(trim, w, -0.08, w.len + 0.08, H - 0.22, H, 0.3)
    if spec.get("roof_type") in ("gable", "mono"):
        mat = spec.get("roofmat", "RoofGrey")
        h.roof(mat, p, H + 0.25, slope=0.7, eaves=0.3, wall=wall, top=mat)
    else:
        flat_roof(h, p, H, 0.55, mat=spec.get("roof", "RoofFlat"), trim=trim)
        roof_units(h, p, H, pid, n=3 if p.area > 600 else 2, scale=1.15)
        if p.area > 1200:
            c, u, long, wide = axes(p)
            if long > 14 and wide > 9:
                q = c + u * (long * 0.18)
                h.block(spec.get("penthouse", wall), (q.x, q.y), u, min(7.0, long * 0.24), min(4.5, wide * 0.25), H + 0.05, H + 1.9)
                h.block("Metal", (q.x, q.y), u, min(6.4, long * 0.21), min(4.0, wide * 0.22), H + 1.9, H + 2.05)
    if spec.get("label"):
        wf = max(fronts, key=lambda q: q.len)
        z0 = min(G - 0.62, H - 1.3)
        sign_board(h, wf, spec["label"], spec.get("board", "Board"), spec.get("letters", "SignBlue"), z0, z0 + 0.62, 0.26)


def draw_house(h, s, spec):
    pid = spec["plot"]
    p = orient(plan(s, least=0.2), 1.0)
    H = float(spec.get("height") or s.get("h") or 5.0)
    wall = spec.get("wall", "PlasterCream")
    trim = spec.get("trim", "Trim")
    roofmat = spec.get("roofmat", "RoofRed")
    h.shell(wall, p, 0, H)
    walls = h.walls(p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=1.0)
    for w in walls:
        if w.len < 0.7:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.45, 0.08)
        front = w in fronts
        if front and w.len > 1.5:
            # door and one or two casement windows
            n = max(1, int((w.len - 0.4) / 2.6))
            for i in range(n):
                sc = w.len * (i + 0.5) / n
                if i == 0 and w.len > 2.0:
                    h.pane("Frame", w, sc - 0.58, sc + 0.58, 0.02, min(2.25, H - 0.25), 0.09)
                    h.pane(spec.get("door", "Door"), w, sc - 0.46, sc + 0.46, 0.08, min(2.12, H - 0.35), 0.12)
                    h.pane("GlassDk", w, sc - 0.3, sc + 0.3, 1.25, min(1.95, H - 0.6), 0.15)
                    h.pane("Lamp", w, sc + 0.3, sc + 0.4, 1.15, 1.45, 0.18)
                elif w.len > 1.9:
                    framed_window(h, w, sc, min(0.62, w.len / n * 0.3), 1.15 if H < 5.5 else 1.5, min(H - 0.8, 2.35 if H < 5.5 else 2.9), trim=trim, glass="GlassDk")
        else:
            if w.len > 2.0:
                n = max(1, int((w.len - 0.4) / 3.0))
                for i in range(n):
                    sc = w.len * (i + 0.5) / n
                    framed_window(h, w, sc, min(0.6, w.len / n * 0.28), 1.2 if H < 5.5 else 1.6, min(H - 0.75, 2.35 if H < 5.5 else 2.85), trim=trim, glass="GlassDk")
        if H > 4.6 and spec.get("upper", True):
            h.pane(trim, w, 0, w.len, H - 0.15, H + 0.12, 0.18)
    if spec.get("roof_type", "gable") == "flat":
        flat_roof(h, p, H, 0.4, mat=spec.get("roof", "RoofFlat"), trim=trim)
    else:
        h.roof(roofmat, p, H + 0.22, slope=spec.get("slope", 0.85), eaves=0.3, wall=wall, top=roofmat)
        c, u, long, wide = axes(p)
        if long > 5:
            q = c + u * (long * 0.18)
            h.box(wall, q.x - 0.38, q.x + 0.38, q.y - 0.52, q.y + 0.52, H + 0.5, H + 2.1)
            h.box("Trim", q.x - 0.47, q.x + 0.47, q.y - 0.62, q.y + 0.62, H + 2.1, H + 2.28)
            for dx in (-0.2, 0.2):
                h.box("DoorDk", q.x + dx - 0.12, q.x + dx + 0.12, q.y - 0.12, q.y + 0.12, H + 2.28, H + 2.75)


def draw_panel(h, s, spec):
    """Renovated concrete panel block or slab: rows of white-framed windows, panel seams,
    optional coloured accent panels, shop arcade, graffiti base and roof lift boxes."""
    pid = spec["plot"]
    p = orient(plan(s, least=0.22), 1.0)
    H = float(spec.get("height") or s.get("h") or 16.0)
    wall = spec.get("wall", "PanelGrey")
    trim = spec.get("trim", "Trim")
    glass = spec.get("glass", "GlassDk")
    frame = spec.get("frame", "Frame")
    h.shell(wall, p, 0, H)
    walls = h.walls(p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=1.2)
    G = float(spec.get("ground_h", 2.9))
    ground = spec.get("ground", "plain")
    for w in walls:
        if w.len < 0.8:
            continue
        front = w in fronts
        # plinth and ground floor
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.08)
        h.pane(spec.get("base", "Plinth"), w, 0, w.len, 0.55, G, 0.06)
        if ground in ("shops", "arcade"):
            if w.len > 1.8:
                shopfront(h, w, {**spec, "height": G + 0.25}, z0=0.42, z1=G - 0.42, front=front)
            elif w.len > 0.8:
                h.pane(frame, w, 0.1, w.len - 0.1, 0.6, G - 0.4, 0.1)
        elif ground == "graffiti":
            # service doors, small barred windows and painted graffiti panels
            gcols = spec.get("graffiti", ["GraffitiOrange", "GraffitiYellow", "GraffitiRed"])
            n = max(1, round(w.len / 3.2))
            for i in range(n):
                a, b = w.len * i / n + 0.2, w.len * (i + 1) / n - 0.2
                if b - a < 0.8:
                    continue
                col = gcols[hsh(pid, i, int(w.n.x * 10)) % len(gcols)]
                h.pane(col, w, a, b, 0.75, G - 0.5, 0.09)
                h.pane("Trim", w, a - 0.05, b + 0.05, G - 0.5, G - 0.38, 0.11)
                # looping paint marks
                for k in range(2):
                    ss = a + (b - a) * (0.25 + 0.45 * k)
                    h.pane(gcols[(i + k + 1) % len(gcols)], w, ss, min(b - 0.05, ss + 0.55), 1.05, G - 0.85, 0.12)
                if i == 0 and w.len > 2.4:
                    h.pane("Frame", w, (a + b) / 2 - 0.5, (a + b) / 2 + 0.5, 0.05, 2.15, 0.11)
                    h.pane(spec.get("door", "DoorDk"), w, (a + b) / 2 - 0.4, (a + b) / 2 + 0.4, 0.1, 2.05, 0.14)
        else:
            # plain plinth with entrance and small windows or barred openings
            n = max(1, round(w.len / 3.4))
            for i in range(n):
                sc = w.len * (i + 0.5) / n
                if front and i == n // 2 and w.len > 2.6:
                    h.pane("Frame", w, sc - 0.85, sc + 0.85, 0.05, G - 0.15, 0.11)
                    h.pane("DoorDk", w, sc - 0.72, sc + 0.72, 0.1, G - 0.25, 0.14)
                    h.pane("GlassDk", w, sc - 0.3, sc + 0.3, 1.0, G - 0.55, 0.17)
                    h.pane("Trim", w, sc - 1.15, sc + 1.15, G - 0.1, G + 0.06, 0.3)
                elif w.len > 2.2:
                    h.pane("Frame", w, sc - 0.7, sc + 0.7, 1.25, min(G - 0.45, 2.15), 0.09)
                    h.pane("GlassDk", w, sc - 0.58, sc + 0.58, 1.33, min(G - 0.55, 2.07), 0.12)
                    for k in (-0.25, 0.25):
                        h.pane("Frame", w, sc + k - 0.035, sc + k + 0.035, 1.33, min(G - 0.55, 2.07), 0.15)
        # upper storeys: regular window rows and panel joints
        top = H - 0.55
        if top - G > 1.2:
            nf = max(1, round((top - G) / 2.85))
            fh = (top - G) / nf
            for f in range(nf):
                z0 = G + f * fh + 0.62
                z1 = G + (f + 1) * fh - 0.62
                if z1 - z0 < 0.6:
                    continue
                h.pane(spec.get("spandrel", "PanelGrey" if wall != "PanelWhite" else "PanelWhite"), w, 0, w.len, G + f * fh - 0.07, G + f * fh + 0.07, 0.075)
                nb = max(2, min(30, round(w.len / 2.9)))
                for i in range(nb):
                    sc = (i + 0.5) * w.len / nb
                    half = min(0.78, w.len / nb * 0.3)
                    h.pane(trim, w, sc - half - 0.14, sc + half + 0.14, z0 - 0.13, z1 + 0.15, 0.09)
                    h.pane(frame, w, sc - half, sc + half, z0, z1, 0.12)
                    g = glass if (i + f + pid) % 4 else "Glass"
                    h.pane(g, w, sc - half + 0.08, sc + half - 0.08, z0 + 0.08, z1 - 0.08, 0.145)
                    h.pane(frame, w, sc - 0.04, sc + 0.04, z0 + 0.08, z1 - 0.08, 0.17)
                    h.pane(frame, w, sc - half + 0.08, sc + half - 0.08, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, 0.17)
                # panel seams between bays
                for i in range(1, nb):
                    ss = w.len * i / nb
                    h.pane(spec.get("seam", "PanelDk"), w, ss - 0.03, ss + 0.03, G + f * fh, G + (f + 1) * fh, 0.065)
            # coloured accent panels on the upper part
            if spec.get("accent_panels"):
                cols = spec["accent_panels"]
                zt0, zt1 = H - 2.35, H - 0.85
                if zt1 > G + 1.0:
                    n = len(cols) * max(1, round(w.len / 12.0))
                    for i in range(n):
                        a, b = w.len * i / n, w.len * (i + 1) / n
                        if i % len(cols) < len(cols) or True:
                            col = cols[i % len(cols)]
                            h.pane(col, w, a + 0.05, b - 0.05, zt0, zt1, 0.085)
        h.pane(trim, w, 0, w.len, H - 0.56, H - 0.22, 0.19)
        h.pane(trim, w, -0.08, w.len + 0.08, H - 0.22, H, 0.3)
    # roof, lift rooms, antenna
    flat_roof(h, p, H, 0.55, mat=spec.get("roof", "RoofFlat"), trim=trim)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    boxes = spec.get("roof_boxes", 2)
    mats = (spec.get("box_mat", "PanelGrey"), "PanelWhite", "PlasterCream")
    for k in range(boxes):
        if long < 8 or wide < 6:
            break
        q = c + u * (long * (0.26 - 0.3 * k)) + v * (wide * (0.08 if k % 2 else -0.08))
        col = spec.get("box_cols", mats)[k % len(spec.get("box_cols", mats))]
        h.block(col, (q.x, q.y), u, min(4.2, long * 0.18), min(2.6, wide * 0.22), H, H + 2.0)
        h.block("Metal", (q.x, q.y), u, min(4.5, long * 0.2), min(2.9, wide * 0.24), H + 2.0, H + 2.16)
    if spec.get("antenna", True):
        q = c + u * (long * 0.25)
        h.box("Metal", q.x - 0.08, q.x + 0.08, q.y - 0.08, q.y + 0.08, H + 2.1, H + 4.6)
        h.box("Metal", q.x - 0.45, q.x + 0.45, q.y - 0.05, q.y + 0.05, H + 4.2, H + 4.3)


def draw_parking(h, s, spec):
    """Open concrete parking deck / park-and-ride along the road."""
    pid = spec["plot"]
    p = orient(plan(s, least=0.3), 1.0)
    H = float(spec.get("height") or 4.4)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # ground slab and low perimeter wall, concrete columns and upper deck slab
    h.lid("Asphalt", p, 0.12)
    h.ring("ConcreteLight", list(p.exterior.coords)[:-1], 0, 0.35, 0.05, 1.0)
    # upper deck: edge parapet ring and slab, supported on a grid of pillars
    deck = H - 0.75
    h.lid("ConcreteLight", p, deck)
    h.ring("Pillar", list(p.exterior.coords)[:-1], 0, 0.38, deck - 0.85, deck + 0.05)
    h.ring("Concrete", list(p.exterior.coords)[:-1], 0, 0.62, deck + 0.05, deck + 0.42)
    # columns inside near the perimeter
    cols=[]
    try:
        inner = p.buffer(-1.2)
        if inner.geom_type == "Polygon":
            cs = list(inner.exterior.coords)[:-1]
            step = max(1, len(cs)//12)
            cols = cs[::step]
    except Exception:
        pass
    if not cols:
        for i in (-0.3, 0.1, 0.4):
            q = c + u * (long * i)
            cols.append((q.x, q.y))
    for (x, y) in cols[:16]:
        h.box("Pillar", x - 0.26, x + 0.26, y - 0.26, y + 0.26, 0.1, deck - 0.85)
    # parked cars on the upper deck, drawn as simple low-poly bodies
    car_cols = ["Pillar", "AwningRed", "PanelBlue", "Dark", "PanelGrey", "PanelWhite", "SignYellow"]
    if long > 10 and wide > 7:
        n = min(10, max(2, int(long / 7)))
        for i in range(n):
            q = c + u * (long * (i + 0.5) / n - 0.38) + v * (wide * (0.18 if i % 2 == 0 else -0.18))
            col = car_cols[(i + pid) % len(car_cols)]
            h.block(col, (q.x, q.y), u, 4.0, 1.75, deck + 0.12, deck + 0.95)
            h.block("GlassDk", (q.x, q.y), u, 2.0, 1.6, deck + 0.95, deck + 1.35)
    # roof sign / booth at the road corner
    wf = max(front_walls(h.walls(p), spec.get("yaw", 0), min_len=1.5), key=lambda q: q.len)
    h.pane("Trim", wf, wf.len * 0.2, wf.len * 0.82, deck + 0.35, deck + 1.15, 0.18)
    h.pane(spec.get("board", "Board"), wf, wf.len * 0.22, wf.len * 0.8, deck + 0.42, deck + 1.05, 0.22)
    if spec.get("label"):
        h.text(wf, wf.len * 0.51, deck + 0.5, 0.42, spec["label"], spec.get("letters", "SignBlue"), 0.27, most=wf.len * 0.52)


def draw_passage(h, s, spec):
    """A building bridging a road: open passage below, enclosed upper storeys and shops on piers."""
    pid = spec["plot"]
    p = orient(plan(s, least=0.22), 1.0)
    H = float(spec.get("height") or 7.4)
    wall = spec.get("wall", "PanelGrey")
    trim = spec.get("trim", "Trim")
    clr = float(spec.get("clearance", 3.6))
    # upper storeys only, plus ceiling slab over the passage
    h.shell(wall, p, clr, H)
    h.lid("PanelGrey", p, clr)
    walls = h.walls(p)
    fronts = front_walls(walls, spec.get("yaw", 0), min_len=1.2)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane(trim, w, 0, w.len, clr, clr + 0.22, 0.15)
        # upper strip: glazed shop / office band and fascia
        front = w in fronts
        n = max(1, round(w.len / 2.5))
        for i in range(n):
            a, b = 0.2 + (w.len - 0.4) * i / n + 0.08, 0.2 + (w.len - 0.4) * (i + 1) / n - 0.08
            if b - a < 0.5:
                continue
            h.pane("Frame", w, a, b, clr + 0.45, H - 0.65, 0.11)
            h.pane(spec.get("shopglass", "ShopCool"), w, a + 0.08, b - 0.08, clr + 0.55, H - 0.75, 0.14)
            h.pane("Frame", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, clr + 0.55, H - 0.75, 0.17)
        h.pane(spec.get("board", "Fascia"), w, 0.08, w.len - 0.08, H - 0.62, H - 0.06, 0.2)
        if front and spec.get("label"):
            sign_board(h, w, spec["label"], spec.get("board", "Fascia"), spec.get("letters", "White"), H - 0.56, H - 0.1, 0.24)
        h.pane(trim, w, 0, w.len, H - 0.05, H + 0.15, 0.25)
    # support piers at the corners of the plot, leaving the road passage open beneath
    cs = list(p.exterior.coords)[:-1]
    if len(cs) > 8:
        step = max(1, len(cs) // 6)
        cs = cs[::step]
    for (x, y) in cs:
        q = [(x - 0.3, y - 0.3), (x + 0.3, y - 0.3), (x + 0.3, y + 0.3), (x - 0.3, y + 0.3)]
        h.prism(spec.get("pillar", "Pillar"), q, 0, clr)
        h.prism("PanelGrey", [(x - 0.4, y - 0.4), (x + 0.4, y - 0.4), (x + 0.4, y + 0.4), (x - 0.4, y + 0.4)], clr - 0.25, clr + 0.05)
    flat_roof(h, p, H, 0.45, mat=spec.get("roof", "RoofFlat"), trim=trim)
    roof_units(h, p, H, pid, n=2)


BUILDERS = {
    "low": draw_low, "kiosk": draw_kiosk, "shop": draw_shop, "office": draw_office,
    "house": draw_house, "panel": draw_panel, "parking": draw_parking, "passage": draw_passage,
}


def build_one(spec, outdir):
    pid = spec["plot"]
    s = plot_shape(pid)
    s["id"] = pid
    s["h"] = spec.get("height") or s.get("h")
    s["n"] = spec.get("label") or s.get("n")
    h = House(**{**SCOLS, **EXTRA})
    style = spec.get("style", "low")
    fn = BUILDERS.get(style)
    if fn is None:
        raise ValueError(f"unknown style {style}")
    fn(h, s, spec)
    export(h, f"ba_{pid}", s["c"], outdir, GLOW2)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT = args[0]
    if len(args) > 1:
        ONLY = set(int(x) for x in args[1:])
    os.makedirs(OUT, exist_ok=True)
    manifest = json.load(open(os.path.join(HERE, "bratislava_roads.json"), encoding="utf8"))
    specs = manifest["plots"] if isinstance(manifest, dict) else manifest
    for spec in specs:
        pid = spec["plot"]
        if ONLY and pid not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            build_one(spec, OUT)
            print("OK", pid, spec.get("style"), spec.get("label", "")[:36], flush=True)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid, flush=True)


if __name__ == "__main__":
    main()
