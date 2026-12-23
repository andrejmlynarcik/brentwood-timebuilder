"""Clintons, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. The card
shop is a ground-floor unit in a brick building on the north side of the High
Street; its frontage is distant in the imagery, so the model is estimated from
the footprint and the surrounding frontages. See clintons-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620795, 0.303000)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaRed":  ((0.550, 0.060, 0.060), .55, 0.05),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-13.1, 13.4), (3.8, -17.6), (6.0, -16.5), (13.1, -12.6),
       (-4.3, 17.7)]  # counter-clockwise

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=3):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="Stone",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


def shopfront(w_, door_s):
    w_.rect("FasciaRed", 0.25, w_.len - 0.25, 2.80, 3.45, 0, 0.10)
    w_.rect("GlassLite", 0.4, w_.len - 0.4, 0.25, 2.70, 0, 0.07)
    n = max(2, int(w_.len / 2.0))
    for k in range(n + 1):
        ms = 0.4 + (w_.len - 0.8) * k / n
        if ms < w_.len - 0.5:
            w_.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
    w_.rect("DoorDark", door_s, door_s + 1.05, 0.05, 2.55, 0.09, 0.14)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 8.80)
m.prism("BrickDark", m.inset(RAW, -0.18), 8.75, 9.05)
m.prism("Slate", m.inset(RAW, 1.00), 9.05, 9.25)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfronts wrapping the south corner
shopfront(edge_wall(2), 3.4)
shopfront(edge_wall(1), 0.6)
for ei in (1, 2):
    w_ = edge_wall(ei)
    for s in (2.4, 5.4):
        if s < w_.len - 0.9:
            sash(w_, s, 1.1, 4.10, 5.50)
            sash(w_, s, 1.1, 6.30, 7.70, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (8.0, 16.0, 24.0)), (0, (10.0, 20.0)), (4, (5.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.10, 5.50)
            sash(w_, s, 1.1, 6.30, 7.70, rows=2)
            sash(w_, s, 1.1, 1.15, 2.80, rows=2)

m.finish("Clintons", "CL_", ANCHOR)
