"""Boots, 51 High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south-east onto the High Street.

No freely licensed photograph of this store was found (Commons and Geograph were
searched in December 2026), so the storefront, signage and roofscape are estimated
in the manner of the McDonald's and Marks & Spencer models: a two-storey brick
unit with a flat roof and parapet, a glazed ground floor under a blue "Boots"
fascia, and ribbon windows above. See boots-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620713, 0.302581)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "BlueFascia": ((0.020, 0.090, 0.420), .50, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
}

PLOT = [(17.9, -16.4), (9.7, -21.4), (4.3, -24.9), (1.6, -26.5),
        (-17.6, 18.7), (-0.8, 25.5), (3.3, 16.7), (1.9, 16.0)]
# PLOT above is reordered to start at the SE tip; edges are the game polygon order.
RAW = [(-17.6, 18.7), (-0.8, 25.5), (3.3, 16.7), (1.9, 16.0),
       (17.9, -16.4), (9.7, -21.4), (4.3, -24.9), (1.6, -26.5)]

m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(b, a)


def sash(wall, s, w, z0, z1, cols=2, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


LETTERS = {
    "B": [(0, .16, 0, 1), (.16, .62, .84, 1), (.16, .58, .42, .58), (.16, .64, 0, .16),
          (.55, .68, .58, .84), (.57, .68, 0, .42)],
    "o": [(0, .15, 0, .62), (.45, .60, 0, .62), (.15, .45, .46, .62), (.15, .45, 0, .16)],
    "t": [(0, .15, 0, .85), (0, .50, .68, .85)],
    "s": [(0, 1, .52, .62), (0, .18, .26, .62), (0, 1, .26, .36), (.82, 1, 0, .36),
          (0, 1, 0, .16)],
}
LWIDE = {"B": 0.68, "o": 0.60, "t": 0.44, "s": 0.95}


def text_width(text, h, gap=0.09):
    return sum(LWIDE[c] * h + gap for c in text) - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1):
    s = s0
    for ch in text:
        w = LWIDE[ch] * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + 0.09
    return s


# ------------------------------------------------------------------ main mass and roof
CCW = RAW[::-1]
m.prism("Brick", CCW, 0.0, 7.00)
m.prism("RoofFlat", m.inset(CCW, -0.15), 7.00, 7.25)
m.ring("Brick", CCW, -0.05, 0.38, 7.25, 7.75)
m.ring("Stone", CCW, -0.12, 0.30, 7.75, 7.86)
for bx, by, bw_, bd in ((0.0, 5.0, 3.5, 2.2), (6.0, -5.0, 3.0, 2.0), (-6.0, 8.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 7.25, 7.95)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 7.95, 8.03)
for vx, vy in ((3.0, 2.0), (-3.0, -2.0)):
    m.prism("CladRib", m.ngon(8, 0.20, vx, vy, 0), 7.25, 8.15)


# ------------------------------------------------------------------ south-east frontage (High Street)
for ei in (4, 5):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.06)
    w_.rect("GlassLite", 0.0, w_.len, 0.35, 3.50, 0, 0.06)
    su = 1.1
    while su < w_.len - 0.5:
        w_.rect("CladRib", su - 0.06, su + 0.06, 0.35, 3.50, 0.06, 0.11)
        su += 2.2
    w_.rect("BlueFascia", 0.0, w_.len, 3.50, 4.35, 0, 0.14)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
f4 = edge_wall(4)
tw = text_width("Boots", 0.58)
wall_text(f4, "Boots", f4.len / 2 - tw / 2, 3.62, 0.58, "White", 0.14, 0.19)
f4.rect("DoorDark", 5.60, 7.40, 0.15, 3.30, 0.06, 0.12)
f4.rect("Silver", 6.42, 6.48, 1.25, 1.90, 0.12, 0.17)
f4.rect("Silver", 6.58, 6.64, 1.25, 1.90, 0.12, 0.17)
for s in (1.6, 4.4, 7.2, 9.0):
    if s < f4.len - 0.9:
        sash(f4, s, 1.7, 5.30, 6.70, cols=2, rows=2)
f5 = edge_wall(5)
for s in (1.4, 3.9):
    sash(f5, s, 1.9, 5.30, 6.70, cols=2, rows=2)
f6 = edge_wall(6)
f6.rect("BrickDark", 0.0, f6.len, 0.0, 0.80, 0, 0.05)
sash(f6, f6.len / 2, 1.4, 5.30, 6.70, cols=2, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (4.0, 11.0, 18.0, 25.0, 32.0)), (7, (6.0, 14.0, 22.0, 30.0, 38.0))):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.80, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.4, 5.30, 6.70, cols=2, rows=2)
            sash(w_, s, 1.2, 1.30, 2.90, cols=2, rows=2)
for ei, s in ((0, 9.0), (1, 4.0)):
    w_ = edge_wall(ei)
    if s < w_.len - 1.0:
        sash(w_, s, 1.3, 5.30, 6.70, cols=2, rows=2)
        sash(w_, s, 1.1, 1.30, 2.90, cols=2, rows=2)

m.finish("BootsBrentwood", "BT2_", ANCHOR)
