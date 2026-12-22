"""PureGym, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south-east onto the High Street.

No freely licensed photograph of this gym was found (Commons and Geograph were
searched in December 2026), so the storefront, signage and roofscape are estimated
in the manner of the McDonald's, Marks & Spencer, Boots, Superdrug, Waterstones
and Tesco Express models: a two-storey brick unit with a flat roof and parapet, a
glazed ground floor under a purple "PureGym" fascia, and ribbon windows above. See
puregym-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620158, 0.300921)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "Purple":     ((0.200, 0.020, 0.180), .50, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
}

RAW = [(-4.5, -9.1), (-6.7, -0.9), (-8.4, 8.8), (-2.8, 10.1), (-1.9, 5.3),
       (-1.2, 2.9), (-0.1, 3.2), (-0.6, 4.2), (4.3, 6.1), (5.1, 3.4),
       (7.7, 4.3), (10.4, -4.0)]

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
    "P": [(0, .22, 0, 1), (.22, 1, .82, 1), (.78, 1, .58, .82), (.22, .78, .58, .70),
          (0, .22, .58, .70)],
    "u": [(0, .15, 0, .62), (.45, .60, 0, .62), (.15, .45, 0, .16)],
    "r": [(0, .15, 0, .62), (.15, .52, .46, .62)],
    "e": [(0, .15, 0, .62), (.15, .55, .46, .62), (.15, .50, .24, .36)],
    "G": [(0, .22, 0, 1), (.78, 1, .82, 1), (.22, 1, .42, .58), (.22, .78, 0, .18),
          (.55, .78, .42, .58), (.78, 1, 0, .42)],
    "y": [(0, .15, .40, 1), (.42, .57, .40, 1), (.14, .44, 0, .50)],
    "m": [(0, .15, 0, .62), (.15, .38, .42, .62), (.38, .62, .42, .62), (.62, .85, 0, .62)],
}
LWIDE = {"P": 0.78, "u": 0.60, "r": 0.52, "e": 0.55, "G": 0.85, "y": 0.57, "m": 0.85}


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
m.prism("Brick", RAW[::-1], 0.0, 7.00)
m.prism("RoofFlat", m.inset(RAW[::-1], -0.15), 7.00, 7.25)
m.ring("Brick", RAW[::-1], -0.05, 0.38, 7.25, 7.75)
m.ring("Stone", RAW[::-1], -0.12, 0.30, 7.75, 7.86)
for bx, by, bw_, bd in ((-4.0, 4.0, 3.0, 2.0), (1.0, -2.0, 3.5, 2.2), (5.0, 2.0, 2.5, 1.8)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 7.25, 7.95)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 7.95, 8.03)
m.prism("CladRib", m.ngon(8, 0.20, 0.0, 0.0, 0), 7.25, 8.15)

# ------------------------------------------------------------------ south frontage (edges 11, 0)
for ei in (11, 0):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.06)
    w_.rect("GlassLite", 0.0, w_.len, 0.35, 3.50, 0, 0.06)
    su = 1.1
    while su < w_.len - 0.5:
        w_.rect("CladRib", su - 0.06, su + 0.06, 0.35, 3.50, 0.06, 0.11)
        su += 2.2
    w_.rect("Purple", 0.0, w_.len, 3.50, 4.35, 0, 0.14)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
f11 = edge_wall(11)
tw = text_width("PureGym", 0.58)
wall_text(f11, "PureGym", f11.len / 2 - tw / 2, 3.62, 0.58, "White", 0.14, 0.19)
f11.rect("DoorDark", f11.len / 2 - 0.9, f11.len / 2 + 0.9, 0.15, 3.30, 0.06, 0.12)
f11.rect("Silver", f11.len / 2 - 0.08, f11.len / 2 - 0.02, 1.25, 1.90, 0.12, 0.17)
f11.rect("Silver", f11.len / 2 + 0.02, f11.len / 2 + 0.08, 1.25, 1.90, 0.12, 0.17)
for s in (2.0, 5.0, 8.0, 11.0):
    if s < f11.len - 0.9:
        sash(f11, s, 1.8, 5.30, 6.70, cols=2, rows=2)
f0 = edge_wall(0)
for s in (2.0, 5.0):
    if s < f0.len - 0.9:
        sash(f0, s, 1.8, 5.30, 6.70, cols=2, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((1, (3.0, 7.0)), (8, (2.0,)), (10, (3.0,))):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.80, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.4, 5.30, 6.70, cols=2, rows=2)
            sash(w_, s, 1.2, 1.30, 2.90, cols=2, rows=2)

m.finish("PureGymBrentwood", "PG_", ANCHOR)
