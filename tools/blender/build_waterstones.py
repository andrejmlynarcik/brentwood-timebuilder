"""Waterstones, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south-west onto the High Street.

No freely licensed photograph of this store was found (Commons and Geograph were
searched in December 2026), so the storefront, signage and roofscape are estimated
in the manner of the McDonald's, Marks & Spencer, Boots and Superdrug models: a
two-storey brick unit with a flat roof and parapet, a glazed ground floor under a
dark green "Waterstones" fascia, and ribbon windows above. See
waterstones-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620381, 0.301733)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "SignGreen":  ((0.015, 0.090, 0.060), .50, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
}

RAW = [(14.1, -9.7), (-2.1, -14.7), (-11.5, 15.4), (-8.0, 16.5), (-8.4, 18.0),
       (-5.7, 18.9), (-5.2, 17.5), (-3.3, 18.1), (2.9, -1.8), (10.9, 0.7)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(b, a)


def sash(wall, s, w, z0, z1, cols=2, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


LETTERS = {
    "W": [(0, .16, .2, 1), (.36, .52, 0, .6), (.48, .64, 0, .6), (.84, 1, .2, 1),
          (0, .52, 0, .16), (.48, 1, 0, .16)],
    "a": [(0, .14, 0, .62), (.44, .58, 0, .62), (.14, .44, .46, .62), (.14, .44, 0, .14)],
    "t": [(0, .15, 0, .85), (0, .50, .68, .85)],
    "e": [(0, .15, 0, .62), (.15, .55, .46, .62), (.15, .50, .24, .36)],
    "r": [(0, .15, 0, .62), (.15, .52, .46, .62)],
    "s": [(0, 1, .52, .62), (0, .18, .26, .62), (0, 1, .26, .36), (.82, 1, 0, .36),
          (0, 1, 0, .16)],
    "o": [(0, .15, 0, .62), (.45, .60, 0, .62), (.15, .45, .46, .62), (.15, .45, 0, .16)],
    "n": [(0, .15, 0, .62), (.45, .60, 0, .62), (.15, .45, .46, .62)],
}
LWIDE = {"W": 1.0, "a": 0.58, "t": 0.44, "e": 0.55, "r": 0.52, "s": 0.95, "o": 0.60, "n": 0.60}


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
for bx, by, bw_, bd in ((0.0, 2.0, 3.5, 2.2), (-4.0, 10.0, 3.0, 2.0), (5.0, -6.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 7.25, 7.95)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 7.95, 8.03)
m.prism("CladRib", m.ngon(8, 0.20, 2.0, 6.0, 0), 7.25, 8.15)


# ------------------------------------------------------------------ south-west frontage
for ei in (1, 0):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.06)
    w_.rect("GlassLite", 0.0, w_.len, 0.35, 3.50, 0, 0.06)
    su = 1.1
    while su < w_.len - 0.5:
        w_.rect("CladRib", su - 0.06, su + 0.06, 0.35, 3.50, 0.06, 0.11)
        su += 2.2
    w_.rect("SignGreen", 0.0, w_.len, 3.50, 4.35, 0, 0.14)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
f1 = edge_wall(1)
tw = text_width("Waterstones", 0.58)
wall_text(f1, "Waterstones", f1.len / 2 - tw / 2, 3.62, 0.58, "White", 0.14, 0.19)
f1.rect("DoorDark", 14.9, 16.7, 0.15, 3.30, 0.06, 0.12)
f1.rect("Silver", 15.72, 15.78, 1.25, 1.90, 0.12, 0.17)
f1.rect("Silver", 15.88, 15.94, 1.25, 1.90, 0.12, 0.17)
for s in (4.0, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0):
    sash(f1, s, 1.9, 5.30, 6.70, cols=2, rows=2)
f0 = edge_wall(0)
for s in (4.0, 8.0, 12.0):
    if s < f0.len - 0.9:
        sash(f0, s, 1.9, 5.30, 6.70, cols=2, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((9, (4.0, 9.0)), (7, (6.0, 14.0, 22.0)), (2, (3.0,))):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.80, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.5, 5.30, 6.70, cols=2, rows=2)
            sash(w_, s, 1.2, 1.30, 2.90, cols=2, rows=2)

m.finish("WaterstonesBrentwood", "WS_", ANCHOR)
