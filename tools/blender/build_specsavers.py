"""Specsavers, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront wraps the south-east corner facing the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. The optician
is a small ground-floor unit in a brick building on the north side of the High
Street; its frontage is distant in the imagery, so the model is estimated from
the footprint and the surrounding frontages. See specsavers-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620671, 0.304235)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaGrn":  ((0.050, 0.550, 0.250), .55, 0.05),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(4.4, -2.4), (0.3, 6.6), (-5.0, 4.2), (0.6, -8.1), (3.7, -6.6),
       (2.3, -3.4)]  # counter-clockwise

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=3):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="Stone",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


def shopfront(w_, door_s, door_w=1.0):
    w_.rect("FasciaGrn", 0.2, w_.len - 0.2, 2.80, 3.45, 0, 0.09)
    w_.rect("GlassLite", 0.35, w_.len - 0.35, 0.25, 2.70, 0, 0.07)
    n = max(2, int(w_.len / 1.8))
    for k in range(n + 1):
        ms = 0.35 + (w_.len - 0.7) * k / n
        if ms < w_.len - 0.45:
            w_.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
    w_.rect("DoorDark", door_s, door_s + door_w, 0.05, 2.55, 0.09, 0.14)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 7.00)
m.prism("BrickDark", m.inset(RAW, -0.18), 6.95, 7.30)
m.prism("Slate", m.inset(RAW, 0.90), 7.30, 7.50)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ corner shopfront (edges 3 and 0)
shopfront(edge_wall(3), 1.2, 1.0)
shopfront(edge_wall(0), 4.2, 1.05)
for ei in (3, 0):
    w_ = edge_wall(ei)
    for s in (1.8, 4.8, 7.8):
        if s < w_.len - 0.8:
            sash(w_, s, 1.05, 4.00, 5.40)
            sash(w_, s, 1.05, 5.95, 6.85, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((2, (5.0,)), (1, (3.0,)), (4, (1.8,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.0, 4.00, 5.40)
            sash(w_, s, 1.0, 1.15, 2.80, rows=2)

m.finish("Specsavers", "SP_", ANCHOR)
