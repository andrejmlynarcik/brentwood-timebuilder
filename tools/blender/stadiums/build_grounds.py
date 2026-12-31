"""Football grounds for Brentwood's clubs and the remaining football stadiums of Bratislava.
Each model is keyed by the park plot that holds the pitch (Brentwood plots #id in glbModels.ts;
Bratislava files ba_<plot id>.glb registered by register.py).
Usage: blender --background --python tools/blender/stadiums/build_grounds.py -- <raw folder> [names...]
Then compress with gltf-transform optimize --compress meshopt and register/update glbModels.ts.
Sources and guesses: docs/build/stadiums.md.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from lowpoly import Model  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
KX_B, KY_B = 69200, 111250
KX_A, KY_A = 74280, 110540


def lin(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        x = int(h[i:i + 2], 16) / 255.0
        out.append(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4)
    return tuple(out)


MATS = {
    "Grass": (lin("4f7d47"), 0.95, 0), "GrassDk": (lin("456f41"), 0.95, 0), "GrassLt": (lin("5e8d52"), 0.95, 0),
    "Pitch": (lin("3f7f45"), 0.92, 0), "PitchLt": (lin("4c914f"), 0.92, 0), "Line": (lin("f3f3e8"), 0.8, 0),
    "Track": (lin("b25a48"), 0.95, 0), "TrackLine": (lin("f1e6d8"), 0.85, 0),
    "Stand": (lin("d9d5c9"), 0.85, 0), "StandDk": (lin("6c7072"), 0.85, 0), "Seat": (lin("b33a32"), 0.7, 0),
    "Seat2": (lin("3f5f8a"), 0.7, 0), "Seat3": (lin("e0c15a"), 0.7, 0), "SeatW": (lin("e9e6dc"), 0.7, 0),
    "Roof": (lin("dfe2e1"), 0.55, 0.25), "RoofDk": (lin("4f5a60"), 0.6, 0.2), "Steel": (lin("8d979b"), 0.5, 0.5),
    "SteelDk": (lin("3c464b"), 0.55, 0.4), "Brick": (lin("995841"), 0.9, 0), "Cream": (lin("e6dcc4"), 0.9, 0),
    "Slate": (lin("596166"), 0.8, 0), "Tarmac": (lin("777b7b"), 0.95, 0), "Path": (lin("c9c2b2"), 0.95, 0),
    "Board": (lin("f3f0e6"), 0.75, 0), "BoardDk": (lin("263a4a"), 0.75, 0), "BoardRed": (lin("b53a32"), 0.75, 0),
    "BoardBlue": (lin("325f91"), 0.75, 0), "BoardYellow": (lin("e0b33a"), 0.75, 0), "Net": (lin("e8ebe8"), 0.8, 0),
    "Trunk": (lin("5b4533"), 0.95, 0), "Leaf": (lin("3e6f45"), 0.95, 0), "LeafLt": (lin("5b8c52"), 0.95, 0),
    "Flood": (lin("fff4cc"), 0.4, 0), "Dark": (lin("253137"), 0.8, 0), "Glass": (lin("3f6170"), 0.25, 0.1),
    "WindowWarm": (lin("f0d9a2"), 0.6, 0),
}


def flat(m, mat, x0, x1, y0, y1, z):
    m.solid(mat, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], False)


def flat_poly(m, mat, pts, z):
    m.solid(mat, [(x, y, z) for x, y in pts], [tuple(range(len(pts)))], False)


def line_rect(m, mat, x0, x1, y0, y1, z, t=0.12):
    flat(m, mat, x0 - t / 2, x1 + t / 2, y0 - t / 2, y1 + t / 2, z + 0.012)


def circle_line(m, mat, cx, cy, r, z, width=0.12, n=24):
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = 2 * math.pi * (i + 1) / n
        p0, p1 = (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1))
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.01:
            continue
        nx, ny = -dy / L * width / 2, dx / L * width / 2
        flat_poly(m, mat, [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)], z + 0.014)


def pitch(m, cx, cy, L=100.0, W=64.0, z=0.11, stripes=10, track=False, goals=True):
    # grass base with a little surround
    pad = 6.0 if not track else 11.0
    m.box("GrassDk", cx - L / 2 - pad, cx + L / 2 + pad, cy - W / 2 - pad, cy + W / 2 + pad, 0.0, 0.09)
    if track:
        flat(m, "Track", cx - L / 2 - 9.0, cx + L / 2 + 9.0, cy - W / 2 - 9.0, cy + W / 2 + 9.0, 0.095)
    flat(m, "Pitch", cx - L / 2, cx + L / 2, cy - W / 2, cy + W / 2, z)
    sw = L / stripes
    for i in range(stripes):
        if i % 2 == 0:
            flat(m, "PitchLt", cx - L / 2 + i * sw, cx - L / 2 + (i + 1) * sw, cy - W / 2, cy + W / 2, z + 0.008)
    zl = z + 0.04
    line_rect(m, "Line", cx - L / 2, cx - L / 2, cy - W / 2, cy + W / 2, zl)
    line_rect(m, "Line", cx + L / 2, cx + L / 2, cy - W / 2, cy + W / 2, zl)
    line_rect(m, "Line", cx - L / 2, cx + L / 2, cy - W / 2, cy - W / 2, zl)
    line_rect(m, "Line", cx - L / 2, cx + L / 2, cy + W / 2, cy + W / 2, zl)
    line_rect(m, "Line", cx, cx, cy - W / 2, cy + W / 2, zl)
    circle_line(m, "Line", cx, cy, min(W * 0.145, 9.15), zl, 0.11)
    flat(m, "Line", cx - 0.18, cx + 0.18, cy - 0.18, cy + 0.18, zl + 0.02)
    for s in (-1, 1):
        gx = cx + s * L / 2
        bx = gx - s * W * 0.16
        x0, x1 = sorted((gx, bx))
        line_rect(m, "Line", x0, x0, cy - W * 0.30, cy + W * 0.30, zl)
        line_rect(m, "Line", x1, x1, cy - W * 0.30, cy + W * 0.30, zl)
        line_rect(m, "Line", x0, x1, cy - W * 0.30, cy - W * 0.30, zl)
        line_rect(m, "Line", x0, x1, cy + W * 0.30, cy + W * 0.30, zl)
        sx = gx - s * W * 0.055
        x0, x1 = sorted((gx, sx))
        line_rect(m, "Line", x0, x0, cy - W * 0.14, cy + W * 0.14, zl)
        line_rect(m, "Line", x1, x1, cy - W * 0.14, cy + W * 0.14, zl)
        line_rect(m, "Line", x0, x1, cy - W * 0.14, cy - W * 0.14, zl)
        line_rect(m, "Line", x0, x1, cy + W * 0.14, cy + W * 0.14, zl)
        flat(m, "Line", gx - s * W * 0.12 - 0.12, gx - s * W * 0.12 + 0.12, cy - 0.14, cy + 0.14, zl + 0.02)
        if goals:
            gw = 3.66
            gdepth = 1.9
            for yy in (cy - gw, cy + gw):
                m.box("Line", gx - 0.07, gx + 0.07, yy - 0.07, yy + 0.07, zl, 2.55)
                m.box("Line", gx - 0.07, gx + 0.07, min(yy, cy - gw) - 0.0, max(yy, cy - gw) + 0.0, 2.48, 2.56)
            m.box("Line", gx - 0.07, gx + 0.07, cy - gw - 0.07, cy + gw + 0.07, 2.46, 2.56)
            xb = gx + s * gdepth
            for yy in (cy - gw, cy + gw):
                m.box("Steel", min(gx, xb), max(gx, xb), yy - 0.045, yy + 0.045, zl, 2.52)
            for zz in (0.55, 1.05, 1.55, 2.05):
                m.box("Net", min(gx, xb), max(gx, xb), cy - gw, cy + gw, zz, zz + 0.04)
            m.box("Net", min(gx, xb), max(gx, xb), cy - gw - 0.04, cy - gw, zl, 2.52) if False else None
    # corner flags
    for sx in (-1, 1):
        for sy in (-1, 1):
            xx, yy = cx + sx * L / 2, cy + sy * W / 2
            m.box("Board", xx - 0.03, xx + 0.03, yy - 0.03, yy + 0.03, zl, zl + 1.45)
            m.box("BoardYellow", xx - 0.03, xx + 0.03, yy, yy + 0.42, zl + 1.2, zl + 1.42)


def stand(m, cx, cy, length=70.0, depth=9.0, rows=6, side=1, z=0.1, seat=True, roof=True, sign_color="BoardBlue",
          name_x=None):
    """A stepped covered terrace beside the pitch. side=+1 on +y, -1 on -y.
    Its foot is at cy + side*adj, seats face the pitch."""
    x0, x1 = cx - length / 2, cx + length / 2
    y0 = cy + side * 34.0  # just beyond the pitch touchline (pitch half-width 32 + 2)
    for i in range(rows):
        yy = y0 + side * i * (depth / rows)
        yy2 = y0 + side * (i + 1) * (depth / rows)
        za = z + i * 0.42
        za2 = z + (i + 1) * 0.42
        ya0, ya1 = sorted((yy, yy2))
        m.box("Stand", x0, x1, ya0, ya1, z, za2)
        # seat strip or terrace bar in club colour on each row
        seat_mat = "Seat" if (i + (0 if seat else 1)) % 3 else ("SeatW" if i % 2 else "Seat2")
        sy = yy + side * 0.12
        m.box(seat_mat if seat else "StandDk", x0 + 0.3, x1 - 0.3, sy - 0.18, sy + 0.18, za2, za2 + (0.18 if seat else 0.32))
    yb0 = y0
    yb1 = y0 + side * depth
    yb0, yb1 = sorted((yb0, yb1))
    back = y0 + side * depth
    # back wall and front low wall
    m.box("StandDk", x0, x1, back - 0.35 if side > 0 else back, back if side > 0 else back + 0.35, z, z + rows * 0.42 + 2.4)
    front = y0 - side * 0.5
    fy0, fy1 = sorted((front, y0 + side * 0.15))
    m.box("Stand", x0, x1, fy0, fy1, z, z + 0.9)
    # roof on slim steel posts, slight overhang
    rz = z + rows * 0.42 + 4.3
    ry0 = y0 - side * 1.7
    ry1 = back + side * 0.4
    if roof:
        m.box("RoofDk", x0 - 0.5, x1 + 0.5, min(ry0, ry1), max(ry0, ry1), rz, rz + 0.32)
        m.box("Roof", x0 - 0.5, x1 + 0.5, min(ry0, ry1), max(ry0, ry1), rz + 0.32, rz + 0.5)
        n = max(2, round(length / 12.0))
        for k in range(n + 1):
            xx = x0 + length * k / n
            m.box("Steel", xx - 0.12, xx + 0.12, y0 - side * 0.2, y0 + side * 0.2, z, rz)
            if k in (0, n):
                m.box("SteelDk", xx - 0.14, xx + 0.14, back - 0.4 if side > 0 else back, back if side > 0 else back + 0.4, z, rz + 0.5)
        # fascia board facing the pitch, with club colour panels
        fy = ry0 - side * 0.12
        m.box(sign_color, x0 - 0.5, x1 + 0.5, min(fy, ry0), max(fy, ry0), rz - 0.52, rz)
        m.box("Board", x0 + 1.5, x0 + 1.5 + min(12.0, length * 0.25), min(fy, ry0) - (0.06 if side < 0 else 0), max(fy, ry0) + (0.06 if side > 0 else 0), rz - 0.36, rz - 0.12)
        for k in range(3):
            xx = x1 - 2.0 - k * 2.2
            m.box(("BoardRed", "BoardYellow", "BoardBlue")[k], xx - 0.7, xx + 0.7, min(fy, ry0) - 0.04, max(fy, ry0) + 0.04, rz - 0.35, rz - 0.14)
    # steps up the middle
    mx = cx
    for k in range(rows):
        yy = y0 + side * k * (depth / rows)
        m.box("Path", mx - 0.8, mx + 0.8, min(yy, yy + side * depth / rows), max(yy, yy + side * depth / rows), z + k * 0.42 + 0.42, z + k * 0.42 + 0.48)


def floodlight(m, x, y, h=24.0, side=1):
    m.box("Steel", x - 0.26, x + 0.26, y - 0.26, y + 0.26, 0.0, h)
    m.box("SteelDk", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, 0.8)
    for k in range(3):
        zz = h * (0.35 + 0.2 * k)
        m.box("SteelDk", x - 0.1, x + 0.1, y - 0.7, y + 0.7, zz, zz + 0.12)
    # lamp bank, 4x3
    for i in range(4):
        for j in range(3):
            xx = x - 1.8 + i * 1.2
            zz = h + j * 0.55
            m.box("SteelDk", xx - 0.45, xx + 0.45, y - 0.22, y + 0.22, zz, zz + 0.48)
            m.box("Flood", xx - 0.36, xx + 0.36, y + side * 0.2, y + side * 0.26, zz + 0.06, zz + 0.42)


def fence(m, cx, cy, L, W, z=0.12):
    x0, x1, y0, y1 = cx - L / 2 - 2.2, cx + L / 2 + 2.2, cy - W / 2 - 2.2, cy + W / 2 + 2.2
    for y in (y0, y1):
        m.box("SteelDk", x0, x1, y - 0.06, y + 0.06, z, z + 1.15)
        for k in range(1, 7):
            xx = x0 + (x1 - x0) * k / 7
            m.box("Steel", xx - 0.07, xx + 0.07, y - 0.09, y + 0.09, z, z + 1.45)
    for x in (x0, x1):
        m.box("SteelDk", x - 0.06, x + 0.06, y0, y1, z, z + 1.15)
    # advertising boards along the two long sides
    for y, sy in ((y0 - 0.1, -1), (y1 + 0.1, 1)):
        cols = ["BoardDk", "BoardRed", "BoardBlue", "BoardYellow", "Board"]
        for k in range(6):
            xa = x0 + (x1 - x0) * k / 6 + 0.4
            xb = x0 + (x1 - x0) * (k + 1) / 6 - 0.4
            m.box(cols[k % len(cols)], xa, xb, y - 0.08, y + 0.08, 0.15, 0.95)


def goal_net_extra(m, cx, cy, L=100.0, W=64.0, z=0.15):
    pass


def clubhouse(m, x, y, w=12.0, d=7.0, h=3.2, wall="Brick", roof="Slate", label="BoardBlue"):
    m.box("Path", x - w / 2 - 2, x + w / 2 + 2, y - d / 2 - 2, y + d / 2 + 2, 0.0, 0.06)
    m.box(wall, x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0.0, h)
    m.box("Cream", x - w / 2 - 0.1, x + w / 2 + 0.1, y - d / 2 - 0.1, y + d / 2 + 0.1, 0.0, 0.6)
    # hipped roof from loft
    a, b = w / 2 + 0.45, d / 2 + 0.45
    eave = [(x - a, y - b, h), (x + a, y - b, h), (x + a, y + b, h), (x - a, y + b, h)]
    ridge = [(x - w * 0.22, y, h + 2.0), (x + w * 0.22, y, h + 2.0)]
    m.solid(roof, eave + ridge, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 3, 2, 1)])
    m.box("Board", x - w / 2, x + w / 2, y - d / 2 - 0.07, y - d / 2 - 0.02, h - 0.55, h - 0.05)
    m.box(label, x - w / 2 + 1.2, x + w / 2 - 1.2, y - d / 2 - 0.1, y - d / 2 - 0.05, h - 0.45, h - 0.15)
    for k in range(3):
        xx = x - w / 2 + 1.5 + k * (w - 3.0) / 3
        m.box("Glass" if k % 2 else "WindowWarm", xx, xx + 1.6, y - d / 2 - 0.09, y - d / 2 - 0.04, 1.1, 2.35)
    m.box("BoardDk", x + w / 2 - 1.6, x + w / 2 - 0.4, y - d / 2 - 0.1, y - d / 2 - 0.04, 0.12, 2.3)


def scoreboard(m, x, y, w=9.0, h=3.6, label="BoardRed"):
    for sx in (-w / 2 + 0.4, w / 2 - 0.4):
        m.box("SteelDk", x + sx - 0.16, x + sx + 0.16, y - 0.16, y + 0.16, 0.0, 4.2)
    m.box("BoardDk", x - w / 2, x + w / 2, y - 0.22, y + 0.22, 2.2, 2.2 + h)
    m.box(label, x - w / 2 + 0.4, x + w / 2 - 0.4, y - 0.27, y - 0.22, 2.2 + h - 0.65, 2.2 + h - 0.18)
    m.box("Board", x - w / 2 + 0.5, x + w / 2 - 0.5, y - 0.28, y - 0.23, 2.6, 2.2 + h - 0.85)


def tree(m, x, y, h=6.0, r=2.0):
    m.box("Trunk", x - 0.18, x + 0.18, y - 0.18, y + 0.18, 0.0, h * 0.5)
    m.prism("Leaf", m.ngon(7, r, x, y), h * 0.38, h * 0.78)
    m.cone("LeafLt", [(x + r * 0.72 * math.cos(2 * math.pi * i / 7), y + r * 0.72 * math.sin(2 * math.pi * i / 7), h * 0.74) for i in range(7)], (x, y, h))


def build_stadium(m, cfg):
    L, W = cfg.get("pitch", (100.0, 64.0))
    track = cfg.get("track", False)
    pitch(m, 0.0, 0.0, L, W, track=track)
    if cfg.get("fence", True):
        fence(m, 0.0, 0.0, L, W)
    main = cfg.get("stand", dict(length=min(76.0, L * 0.76), depth=9.0, rows=6, side=1))
    stand(m, 0.0, 0.0, **main)
    if cfg.get("opposite"):
        opp = cfg["opposite"] if isinstance(cfg["opposite"], dict) else dict(length=min(62.0, L * 0.62), depth=5.5, rows=4, side=-1, roof=False, seat=False)
        stand(m, 0.0, 0.0, **opp)
    if cfg.get("end"):
        # a small terrace at the east end, running across the pitch
        m.box("Stand", L / 2 + 12.0, L / 2 + 18.0, -W * 0.32, W * 0.32, 0.1, 1.5)
        m.box("StandDk", L / 2 + 17.6, L / 2 + 18.2, -W * 0.32, W * 0.32, 0.1, 2.4)
    if cfg.get("floodlights", 4) >= 2:
        for sx in (-1, 1):
            for sy in ((-1, 1) if cfg.get("floodlights", 4) == 4 else (1,)):
                floodlight(m, sx * (L / 2 + 10.0), sy * (W / 2 + 12.0), cfg.get("flood_h", 24.0), side=-sy)
    if cfg.get("clubhouse"):
        cx, cy = cfg["clubhouse"]
        clubhouse(m, cx, cy, cfg.get("house_w", 12.0), cfg.get("house_d", 7.0), cfg.get("house_h", 3.2), cfg.get("house_wall", "Brick"),
                  cfg.get("house_roof", "Slate"), cfg.get("sign", "BoardBlue"))
    if cfg.get("scoreboard"):
        scoreboard(m, *cfg["scoreboard"], label=cfg.get("sign", "BoardRed"))
    # car park / forecourt strip behind the main stand
    if cfg.get("carpark", True):
        y0 = W / 2 + 20.0
        m.box("Tarmac", -L * 0.42, L * 0.42, y0, y0 + 15.0, 0.0, 0.05)
        for k in range(10):
            xx = -L * 0.40 + k * (L * 0.80 / 10)
            m.box("Line", xx, xx + 0.08, y0 + 0.5, y0 + 4.8, 0.05, 0.065)
            m.box("Line", xx, xx + 0.08, y0 + 9.5, y0 + 13.8, 0.05, 0.065)
    # a few trees around the outside
    for tx, ty, th, tr in cfg.get("trees", [(-L / 2 - 19, W / 2 + 15, 7.0, 2.2), (L / 2 + 19, W / 2 + 15, 7.5, 2.4), (-L / 2 - 20, -W / 2 - 14, 7.0, 2.1), (L / 2 + 20, -W / 2 - 15, 6.5, 2.0)]):
        tree(m, tx, ty, th, tr)


def build_fields(m, cfg):
    """A recreation ground with one or more pitches, rail, small pavilion and car park."""
    pitches = cfg.get("pitches", [(0.0, 0.0, 98.0, 62.0)])
    for (px, py, L, W) in pitches:
        pitch(m, px, py, L, W, stripes=10)
        fence(m, px, py, L, W)
    if cfg.get("clubhouse"):
        cx, cy = cfg["clubhouse"]
        clubhouse(m, cx, cy, cfg.get("house_w", 10.0), cfg.get("house_d", 6.0), cfg.get("house_h", 2.9), cfg.get("house_wall", "Cream"),
                  cfg.get("house_roof", "Slate"), cfg.get("sign", "BoardBlue"))
    if cfg.get("stand"):
        stand(m, cfg["stand_pitch"][0], cfg["stand_pitch"][1], **cfg["stand"])
    if cfg.get("floodlights", 4):
        p0 = pitches[0]
        for sx in (-1, 1):
            for sy in ((-1, 1) if cfg.get("floodlights", 4) == 4 else (1,)):
                floodlight(m, p0[0] + sx * (p0[2] / 2 + 7.0), p0[1] + sy * (p0[3] / 2 + 7.0), cfg.get("flood_h", 16.0), side=-sy)
    if cfg.get("carpark"):
        x, y, w, d = cfg["carpark"]
        m.box("Tarmac", x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0.0, 0.05)
        for k in range(int(w / 2.8)):
            xx = x - w / 2 + 0.4 + k * 2.6
            m.box("Line", xx, xx + 0.07, y - d / 2 + 0.4, y + d / 2 - 0.4, 0.05, 0.065)
    for tx, ty, th, tr in cfg.get("trees", []):
        tree(m, tx, ty, th, tr)


BRENTWOOD = {
    29439: dict(kind="stadium", name="Brentwood Town FC", pitch=(100.0, 64.0), stand=dict(length=64.0, depth=9.5, rows=6, side=1), opposite=None,
                end=True, floodlights=4, flood_h=22.0, clubhouse=(44.0, 47.0), scoreboard=(-52.0, 48.0), sign="BoardBlue", house_wall="Brick", house_roof="Slate",
                trees=[(-69, 47, 7.5, 2.4), (69, 48, 8.0, 2.5), (-68, -45, 7.0, 2.2), (67, -46, 7.2, 2.2)]),
    99044: dict(kind="stadium", name="Hornchurch FC", pitch=(100.0, 66.0), stand=dict(length=74.0, depth=10.5, rows=8, side=1), opposite=dict(length=68.0, depth=6.0, rows=4, side=-1, roof=False, seat=False),
                floodlights=4, flood_h=27.0, clubhouse=(-58.0, 48.0), scoreboard=(52.0, 48.0), sign="BoardRed", house_wall="Brick", house_roof="Slate",
                trees=[(-70, -48, 7.5, 2.4), (68, -47, 7.0, 2.2)]),
    104943: dict(kind="fields", name="Emerson & Upminster FC", pitches=[(-46.0, 0.0, 96.0, 60.0), (44.0, 1.0, 96.0, 60.0)], clubhouse=(-3.0, 48.0),
                 house_w=15.0, house_d=8.0, house_h=3.1, house_wall="Cream", house_roof="Slate", sign="BoardBlue", floodlights=4, flood_h=15.0,
                 stand=dict(length=26.0, depth=5.0, rows=3, side=1, roof=False, seat=False), stand_pitch=(-46.0, 0.0),
                 carpark=(4.0, -48.0, 45.0, 12.0), trees=[(-105, 48, 8, 2.5), (104, 48, 8, 2.5), (-105, -48, 8, 2.5), (104, -48, 8, 2.5), (0, -44, 6.5, 2.0)]),
    38935: dict(kind="stadium", name="Shenfield Association FC", pitch=(94.0, 60.0), stand=dict(length=38.0, depth=5.5, rows=3, side=1, roof=False, seat=False),
                opposite=None, floodlights=2, flood_h=15.0, clubhouse=(-56.0, 44.0), house_w=10.0, house_d=6.0, house_h=2.8, house_wall="Cream", house_roof="Slate",
                sign="BoardBlue", scoreboard=None, carpark=(-2.0, 46.0, 60.0, 13.0), trees=[(-65, -42, 7, 2.3), (62, -42, 7, 2.3)]),
    103193: dict(kind="stadium", name="Ongar Town FC", pitch=(96.0, 60.0), stand=dict(length=50.0, depth=7.5, rows=5, side=1), opposite=None,
                 floodlights=4, flood_h=18.0, clubhouse=(-55.0, 45.0), house_w=11.0, house_d=6.0, house_h=2.9, house_wall="Brick", house_roof="Slate",
                 sign="BoardRed", scoreboard=(48.0, 45.0), trees=[(-65, -42, 8, 2.5), (60, -43, 7.5, 2.4)]),
    56979: dict(kind="stadium", name="Romford FC", pitch=(92.0, 60.0), stand=dict(length=36.0, depth=5.5, rows=3, side=1, roof=False, seat=False),
                opposite=None, floodlights=2, flood_h=15.0, clubhouse=(-52.0, 44.0), house_w=10.0, house_d=6.0, house_h=2.8, house_wall="Brick", house_roof="Slate",
                sign="BoardBlue", scoreboard=None, trees=[(-62, -42, 7.2, 2.2), (60, -42, 7.0, 2.2)]),
    20436: dict(kind="stadium", name="Harold Hill FC", pitch=(70.0, 46.0), stand=dict(length=22.0, depth=4.2, rows=2, side=1, roof=False, seat=False),
                opposite=None, floodlights=0, clubhouse=(-40.0, 32.0), house_w=8.0, house_d=5.0, house_h=2.6, house_wall="Cream", house_roof="Slate",
                sign="BoardBlue", scoreboard=None, carpark=False, fence=False, trees=[(44, 33, 6.0, 2.0), (-43, -31, 6.0, 2.0)]),
    19857: dict(kind="stadium", name="Harold Wood Athletic FC", pitch=(94.0, 60.0), stand=dict(length=34.0, depth=5.0, rows=3, side=1, roof=False, seat=False),
                opposite=None, floodlights=2, flood_h=14.0, clubhouse=(-53.0, 43.0), house_w=9.5, house_d=5.6, house_h=2.7, house_wall="Cream", house_roof="Slate",
                sign="BoardBlue", scoreboard=None, trees=[(-64, -42, 7, 2.2), (61, -42, 7, 2.2)]),
    138056: dict(kind="stadium", name="Forest Glade FC", pitch=(90.0, 58.0), stand=dict(length=32.0, depth=5.0, rows=3, side=1, roof=False, seat=False),
                 opposite=None, floodlights=2, flood_h=14.0, clubhouse=(-50.0, 42.0), house_w=9.0, house_d=5.5, house_h=2.7, house_wall="Brick", house_roof="Slate",
                 sign="BoardRed", scoreboard=None, trees=[(-60, -41, 7, 2.2), (58, -41, 7, 2.2)]),
}

BRATISLAVA = {
    1051589: dict(kind="stadium", name="SKP Inter Dubravka", pitch=(100.0, 64.0), stand=dict(length=58.0, depth=8.0, rows=5, side=1), opposite=dict(length=48.0, depth=4.5, rows=3, side=-1, roof=False, seat=False),
                  floodlights=4, flood_h=22.0, clubhouse=(-56.0, 48.0), house_w=12.0, house_d=7.0, house_h=3.2, house_wall="Cream", house_roof="Slate",
                  sign="BoardBlue", scoreboard=(48.0, 47.0), trees=[(-67, -45, 7, 2.2), (65, -45, 7, 2.2)]),
    1015210: dict(kind="stadium", name="FC Petrzalka", pitch=(96.0, 62.0), stand=dict(length=62.0, depth=8.5, rows=6, side=1), opposite=dict(length=52.0, depth=5.0, rows=3, side=-1, roof=False, seat=False),
                  floodlights=4, flood_h=22.0, clubhouse=(-56.0, 46.0), house_w=12.0, house_d=7.0, house_h=3.1, house_wall="Cream", house_roof="Slate",
                  sign="BoardBlue", scoreboard=(46.0, 46.0), trees=[(-66, -44, 7, 2.2), (64, -44, 7, 2.2)]),
    1026872: dict(kind="stadium", name="FC Ruzinov", pitch=(90.0, 58.0), stand=dict(length=46.0, depth=6.5, rows=4, side=1), opposite=None,
                  floodlights=2, flood_h=17.0, clubhouse=(-50.0, 43.0), house_w=10.0, house_d=6.0, house_h=2.9, house_wall="Cream", house_roof="Slate",
                  sign="BoardBlue", scoreboard=None, trees=[(-60, -40, 7, 2.2), (58, -40, 7, 2.2)]),
    1040540: dict(kind="stadium", name="FK Rapid Ruzinov", pitch=(88.0, 56.0), stand=dict(length=40.0, depth=6.0, rows=4, side=1, roof=False, seat=False), opposite=None,
                  floodlights=2, flood_h=16.0, clubhouse=(-49.0, 42.0), house_w=10.0, house_d=5.8, house_h=2.8, house_wall="Brick", house_roof="Slate",
                  sign="BoardRed", scoreboard=None, trees=[(-58, -39, 7, 2.1), (57, -39, 7, 2.1)]),
    1005188: dict(kind="stadium", name="MSK Iskra Petrzalka", pitch=(82.0, 54.0), stand=dict(length=30.0, depth=5.0, rows=3, side=1, roof=False, seat=False), opposite=None,
                  floodlights=2, flood_h=14.0, clubhouse=(-46.0, 40.0), house_w=9.0, house_d=5.5, house_h=2.7, house_wall="Cream", house_roof="Slate",
                  sign="BoardBlue", scoreboard=None, trees=[(-55, -37, 6.5, 2.0), (54, -37, 6.5, 2.0)]),
}


def load_tiles(city):
    if city == "brentwood":
        files = [os.path.join(REPO, "public", "data", "tiles", f) for f in os.listdir(os.path.join(REPO, "public", "data", "tiles")) if f.endswith(".json") and f != "index.json"]
        kx, ky = KX_B, KY_B
    else:
        folder = os.path.join(REPO, "public", "data", "bratislava", "tiles")
        files = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".json") and f != "index.json"]
        kx, ky = KX_A, KY_A
    out = {}
    for f in files:
        try:
            d = json.load(open(f, encoding="utf8"))
        except Exception:
            continue
        for p in d.get("plots", []):
            if "id" in p:
                out[p["id"]] = p
    return out, kx, ky


def axes_of(p, kx, ky):
    lon0, lat0 = p["c"]
    pts = [((x - lon0) * kx, (y - lat0) * ky) for x, y in p["g"]]
    best = (0.0, 1.0, 0.0)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
            L = math.hypot(dx, dy)
            if L > best[0]:
                best = (L, dx / L if L else 1, dy / L if L else 0)
    return best[1], best[2]


def build_one(city, pid, cfg, plots, kx, ky, out):
    p = plots.get(pid)
    if not p:
        print("MISSING", city, pid)
        return
    ux, uy = axes_of(p, kx, ky)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = Model(MATS)
    (build_fields if cfg["kind"] == "fields" else build_stadium)(m, cfg)
    name = f"{'bwfc' if city == 'brentwood' else 'ba'}_{pid}"
    ob = m.finish(name, "FC_", (p["c"][1], p["c"][0]), frame=(0.0, 0.0, ux, uy))
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    path = os.path.join(out, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
    print("# built", name, cfg.get("name", ""))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(REPO, "public", "models")
    only = set(args[1:]) or None
    os.makedirs(out, exist_ok=True)
    for city, table, kx, ky in (("brentwood", BRENTWOOD, KX_B, KY_B), ("bratislava", BRATISLAVA, KX_A, KY_A)):
        plots, kx2, ky2 = load_tiles(city)
        for pid, cfg in table.items():
            if only and str(pid) not in only and city not in only:
                continue
            build_one(city, pid, cfg, plots, kx, ky, out)


if __name__ == "__main__":
    main()
