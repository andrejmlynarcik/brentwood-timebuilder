"""Tesco Express, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south-east onto the High Street.

No freely licensed photograph of this store was found (Commons and Geograph were
searched in December 2026), so the storefront, signage and roofscape are estimated
in the manner of the McDonald's, Marks & Spencer, Boots, Superdrug and Waterstones
models: a two-storey brick unit with a flat roof and parapet, a glazed ground
floor under a blue "TESCO express" fascia, and ribbon windows above. See
tesco-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620448, 0.301970)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "BlueFascia": ((0.020, 0.090, 0.420), .50, 0),
    "RedSign":    ((0.420, 0.030, 0.030), .50, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
}

RAW = [(11.1, -12.7), (8.0, -3.9), (4.4, 4.5), (5.1, 4.8),
       (0.9, 16.6), (-11.2, 12.6), (-6.8, 1.1), (-0.5, -16.8)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0, z1, cols=2, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


LETTERS = {
    "T": [(0, 1, .84, 1), (.42, .58, 0, .84)],
    "E": [(0, .15, 0, 1), (.15, .64, .84, 1), (.15, .56, .42, .58), (.15, .64, 0, .16)],
    "S": [(0, 1, .84, 1), (0, .18, .42, 1), (0, 1, .42, .58), (.82, 1, 0, .58), (0, 1, 0, .16)],
    "C": [(0, .18, 0, 1), (.18, .85, .82, 1), (.18, .85, 0, .18)],
    "O": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .53, .84, 1), (.15, .53, 0, .16)],
    "e": [(0, .15, 0, .62), (.15, .55, .46, .62), (.15, .50, .24, .36)],
    "x": [(0, .18, .44, .62), (.42, .60, .44, .62), (.18, .44, 0, .18), (.42, .68, 0, .18),
          (.30, .48, .18, .44)],
    "p": [(0, .16, -.30, .62), (.16, .52, .46, .62), (.16, .52, 0, .16), (.44, .52, 0, .16)],
    "r": [(0, .15, 0, .62), (.15, .52, .46, .62)],
    "s": [(0, 1, .52, .62), (0, .18, .26, .62), (0, 1, .26, .36), (.82, 1, 0, .36),
          (0, 1, 0, .16)],
}
LWIDE = {"T": 0.72, "E": 0.64, "S": 1.0, "C": 0.85, "O": 0.68, "e": 0.55, "x": 0.68,
         "p": 0.52, "r": 0.52, "s": 0.95}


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
m.prism("Brick", RAW, 0.0, 7.00)
m.prism("RoofFlat", m.inset(RAW, -0.15), 7.00, 7.25)
m.ring("Brick", RAW, -0.05, 0.38, 7.25, 7.75)
m.ring("Stone", RAW, -0.12, 0.30, 7.75, 7.86)
for bx, by, bw_, bd in ((0.0, 2.0, 3.5, 2.2), (-4.0, 8.0, 3.0, 2.0), (4.0, -8.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 7.25, 7.95)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 7.95, 8.03)
m.prism("CladRib", m.ngon(8, 0.20, 1.0, -2.0, 0), 7.25, 8.15)


# ------------------------------------------------------------------ south-west frontage
for ei in (5, 6, 7):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.06)
    w_.rect("GlassLite", 0.0, w_.len, 0.35, 3.50, 0, 0.06)
    su = 1.1
    while su < w_.len - 0.5:
        w_.rect("CladRib", su - 0.06, su + 0.06, 0.35, 3.50, 0.06, 0.11)
        su += 2.2
    w_.rect("BlueFascia", 0.0, w_.len, 3.50, 4.35, 0, 0.14)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
f7 = edge_wall(7)
tw = text_width("TESCO", 0.58)
wall_text(f7, "TESCO", 1.2, 3.62, 0.58, "White", 0.14, 0.19)
wall_text(f7, "express", 1.2 + tw + 0.35, 3.72, 0.40, "RedSign", 0.14, 0.19)
f7.rect("DoorDark", 8.6, 10.4, 0.15, 3.30, 0.06, 0.12)
f7.rect("Silver", 9.42, 9.48, 1.25, 1.90, 0.12, 0.17)
f7.rect("Silver", 9.58, 9.64, 1.25, 1.90, 0.12, 0.17)
for s in (2.5, 6.5, 10.0):
    if s < f7.len - 0.9:
        sash(f7, s, 1.9, 5.30, 6.70, cols=2, rows=2)
f6 = edge_wall(6)
for s in (3.0, 7.0, 11.0, 15.0):
    if s < f6.len - 0.9:
        sash(f6, s, 1.9, 5.30, 6.70, cols=2, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (4.0, 12.0)), (1, (4.0, 10.0)), (0, (3.0, 7.0))):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.80, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.4, 5.30, 6.70, cols=2, rows=2)
            sash(w_, s, 1.2, 1.30, 2.90, cols=2, rows=2)
w4 = edge_wall(4)
sash(w4, w4.len / 2, 1.5, 5.30, 6.70, cols=2, rows=2)
sash(w4, w4.len / 2, 1.3, 1.30, 2.90, cols=2, rows=2)

m.finish("TescoExpress", "TE_", ANCHOR)
