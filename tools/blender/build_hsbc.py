"""HSBC UK, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
bank frontage faces south-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
bank with a classical stone portico (pilasters and entablature, red sign panel)
at ground level in a brick building with sash windows above. See hsbc-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620150, 0.300577)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.700, 0.650, 0.550), .85, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "RedPanel":   ((0.450, 0.050, 0.040), .55, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(4.8, 15.8), (-6.6, 13.5), (-5.2, -4.8), (-1.1, -15.6), (8.3, -11.8),
       (4.4, 0.7), (3.7, 1.8), (1.7, 11.9), (5.5, 12.6)]  # counter-clockwise

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=3):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="Stone",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 8.80)
m.prism("BrickDark", m.inset(RAW, -0.20), 8.75, 9.05)
m.prism("Slate", m.inset(RAW, 1.20), 9.05, 9.25)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ stone portico frontage (edges 2-3)
for ei in (2, 3):
    w_ = edge_wall(ei)
    w_.rect("Stone", 0.4, w_.len - 0.4, 0.10, 3.30, 0, 0.14)
    w_.rect("Stone", 0.25, w_.len - 0.25, 3.30, 3.85, 0, 0.30)  # entablature
    n = max(3, int(w_.len / 2.6))
    for k in range(n + 1):
        ps = 0.9 + (w_.len - 1.8) * k / n
        if ps < w_.len - 0.8:
            w_.rect("Stone", ps - 0.28, ps + 0.28, 0.10, 3.30, 0.14, 0.34)  # pilasters
    w_.rect("GlassLite", 1.3, w_.len - 1.3, 0.45, 2.95, 0.14, 0.20)
    w_.rect("Stone", 0.2, w_.len - 0.2, 8.05, 8.35, 0, 0.10)  # cornice band
    for s in (2.4, 5.4, 8.4):
        if s < w_.len - 1.0:
            sash(w_, s, 1.15, 4.60, 6.00)
            sash(w_, s, 1.15, 6.70, 7.80, rows=2)
# entrance door on edge 3, red sign panel on edge 2 entablature
edge_wall(3).rect("DoorDark", 3.6, 4.9, 0.05, 2.95, 0.20, 0.26)
edge_wall(2).rect("RedPanel", 4.6, 6.4, 3.45, 3.75, 0.30, 0.36)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((6, (4.0,)), (8, (3.0,)), (1, (6.0, 12.0)), (5, (5.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.60, 6.00)
            sash(w_, s, 1.1, 1.15, 2.80, rows=2)

m.finish("HSBCUK", "HS_", ANCHOR)
