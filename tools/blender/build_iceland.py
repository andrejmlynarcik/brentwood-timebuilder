"""Iceland, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south-east onto the High Street.

No freely licensed photograph of this store was found (Commons and Geograph were
searched in December 2026), so the storefront, signage and roofscape are estimated
in the manner of the McDonald's, Marks & Spencer, Boots, Superdrug, Waterstones,
Tesco Express and PureGym models: a two-storey brick unit with a flat roof and
parapet, a glazed ground floor under a blue "ICELAND" fascia, and ribbon windows
above. See iceland-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620255, 0.303323)  # lat, lon of the footprint centre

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

RAW = [(-4.4, -0.3), (-11.9, -3.9), (-4.4, -19.6), (15.2, -10.4), (11.2, -2.4),
       (-0.7, 22.3), (-6.0, 19.6), (-12.2, 16.7), (-6.9, 4.8)]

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
    "I": [(0.39, 0.61, 0, 1), (0.2, 0.8, 0.84, 1), (0.2, 0.8, 0, 0.16)],
    "C": [(0, .18, 0, 1), (.18, .85, .82, 1), (.18, .85, 0, .18)],
    "E": [(0, .15, 0, 1), (.15, .64, .84, 1), (.15, .56, .42, .58), (.15, .64, 0, .16)],
    "L": [(0, .15, 0, 1), (.15, .64, 0, .16)],
    "A": [(0, .16, 0, .7), (.84, 1, 0, .7), (.28, .72, .68, 1), (.16, .84, .28, .42)],
    "N": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .36, .40, .80), (.32, .53, .20, .60)],
    "D": [(0, .15, 0, 1), (.15, .52, .84, 1), (.15, .52, 0, .16), (.50, .68, .16, .84)],
}
LWIDE = {"I": 0.42, "C": 0.85, "E": 0.64, "L": 0.64, "A": 0.78, "N": 0.68, "D": 0.68}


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
for bx, by, bw_, bd in ((2.0, 0.0, 3.5, 2.2), (-4.0, 10.0, 3.0, 2.0), (6.0, -6.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 7.25, 7.95)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 7.95, 8.03)
m.prism("CladRib", m.ngon(8, 0.20, 0.0, -4.0, 0), 7.25, 8.15)

# ------------------------------------------------------------------ south-east frontage (edges 1, 2)
for ei in (1, 2):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.06)
    w_.rect("GlassLite", 0.0, w_.len, 0.35, 3.50, 0, 0.06)
    su = 1.1
    while su < w_.len - 0.5:
        w_.rect("CladRib", su - 0.06, su + 0.06, 0.35, 3.50, 0.06, 0.11)
        su += 2.2
    w_.rect("BlueFascia", 0.0, w_.len, 3.50, 4.35, 0, 0.14)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
f2 = edge_wall(2)
tw = text_width("ICELAND", 0.58)
wall_text(f2, "ICELAND", f2.len / 2 - tw / 2, 3.62, 0.58, "White", 0.14, 0.19)
f2.rect("DoorDark", f2.len / 2 - 0.9, f2.len / 2 + 0.9, 0.15, 3.30, 0.06, 0.12)
f2.rect("Silver", f2.len / 2 - 0.08, f2.len / 2 - 0.02, 1.25, 1.90, 0.12, 0.17)
f2.rect("Silver", f2.len / 2 + 0.02, f2.len / 2 + 0.08, 1.25, 1.90, 0.12, 0.17)
for s in (3.0, 7.0, 11.0, 15.0, 19.0):
    if s < f2.len - 0.9:
        sash(f2, s, 1.9, 5.30, 6.70, cols=2, rows=2)
f1 = edge_wall(1)
for s in (3.0, 7.0, 11.0):
    if s < f1.len - 0.9:
        sash(f1, s, 1.9, 5.30, 6.70, cols=2, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (3.0, 8.0)), (4, (6.0, 14.0, 22.0)), (0, (3.0,))):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.80, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.4, 5.30, 6.70, cols=2, rows=2)
            sash(w_, s, 1.2, 1.30, 2.90, cols=2, rows=2)

m.finish("IcelandBrentwood", "IC_", ANCHOR)
