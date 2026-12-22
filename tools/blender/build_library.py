"""Brentwood Library, Library Hill, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
frontage faces south-east toward Library Hill.

Reference: a current Brentwood Connected directory photograph of the library
(brentwoodconnected.co.uk/brentwood-library, 2024) used as a modelling reference
only and not redistributed; no photo credit is registered. It shows a yellow
stock-brick library of three floors plus an attic band, with horizontal strip
windows, a dark pitched roof with wide eaves, a recessed entrance with steps, and
a lower wing to the east. See library-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.618945, 0.303172)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "StockBrick": ((0.420, 0.330, 0.200), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "RedPanel":   ((0.420, 0.045, 0.030), .55, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Concrete":   ((0.330, 0.320, 0.300), .95, 0),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
}

RAW = [(2.5, 10.7), (-1.9, 22.0), (-19.0, 15.4), (-14.8, 4.6), (-19.6, 2.8),
       (-22.0, -2.1), (-19.2, -11.4), (-13.4, -13.5), (-0.2, -8.4), (4.3, -19.9),
       (22.1, -12.9), (19.4, -6.0), (25.6, -3.5), (23.0, 3.3), (16.0, 0.6),
       (10.8, 13.9)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0, z1, cols=3, rows=1):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Grass", RAW, 0.0, 0.05)
m.prism("StockBrick", RAW, 0.0, 9.60)
m.prism("Slate", m.inset(RAW, -0.35), 9.55, 10.40)
m.prism("Slate", m.inset(RAW, 1.80), 10.40, 11.20)
m.prism("Slate", m.inset(RAW, 3.40), 11.20, 12.00)
for bx, by, bw_, bd in ((0.0, 8.0, 3.5, 2.2), (-8.0, -4.0, 3.0, 2.0), (10.0, -2.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 11.2, 11.9)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 11.9, 11.98)

# ------------------------------------------------------------------ south-east frontage (edges 8, 9, 10)
for ei in (8, 9, 10):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.70, 0, 0.05)
    for s in (2.5, 6.5, 10.5, 14.5, 18.5):
        if s < w_.len - 1.2:
            sash(w_, s, 2.6, 1.20, 2.90)
            sash(w_, s, 2.6, 4.40, 6.10)
            sash(w_, s, 2.2, 7.60, 8.90, rows=1)
f9 = edge_wall(9)
f9.rect("DoorDark", f9.len / 2 - 1.9, f9.len / 2 + 1.9, 0.30, 3.10, 0.02, 0.10)
f9.rect("Silver", f9.len / 2 - 0.08, f9.len / 2 - 0.02, 1.30, 1.90, 0.10, 0.15)
f9.rect("Silver", f9.len / 2 + 0.02, f9.len / 2 + 0.08, 1.30, 1.90, 0.10, 0.15)
f9.rect("RedPanel", f9.len - 4.4, f9.len - 1.4, 2.95, 3.55, 0, 0.08)
m.box("Concrete", -6.0, 14.0, -21.5, -12.5, 0.0, 0.07)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((11, (3.0, 7.0)), (12, (3.0,)), (2, (4.0, 12.0)), (6, (4.0, 10.0)), (1, (5.0,))):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.70, 0, 0.05)
    for s in ss:
        if s < w_.len - 1.2:
            sash(w_, s, 2.2, 4.40, 6.10)
            sash(w_, s, 2.0, 1.20, 2.90)
            sash(w_, s, 1.8, 7.60, 8.90, rows=1)

m.finish("BrentwoodLibrary", "LB2_", ANCHOR)
