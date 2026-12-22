"""Brentwood Ambulance Station, Merrymeade Chase, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline (OSM way 891302809). Origin = footprint centre at
ground level. The vehicle bays face south-east onto the station yard.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from Merrymeade Chase and Sawyers Hall Lane)
used as a modelling reference only and not redistributed; no photo credit is
registered. The station stands among trees behind the lane and is only glimpsed
through them: a single-storey red-brick building with a flat roof and white
fascia, white-framed windows, and grey roller-shutter vehicle bays on its
south-east side. See ambulance-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.624247, 0.306623)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.095, 0.065, 0.050), .95, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladDark":   ((0.150, 0.160, 0.175), .60, 0.20),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Concrete":   ((0.330, 0.320, 0.300), .95, 0),
}

RAW = [(-15.1, 10.4), (1.1, -13.7), (18.2, -2.3), (14.7, 3.0), (5.1, -3.3),
       (-7.5, 15.4)]  # counter-clockwise order (reversed from the plot data)

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0=1.20, z1=2.90, cols=2, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="White", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


def shutter(wall, s, w):
    wall.rect("Clad", s - w / 2, s + w / 2, 0.15, 3.00, 0, 0.07)
    for lz in (0.95, 1.60, 2.25):
        wall.rect("BrickDark", s - w / 2, s + w / 2, lz, lz + 0.05, 0.07, 0.09)


# ------------------------------------------------------------------ main mass and roof
m.prism("Concrete", m.inset(RAW, -1.6), 0.0, 0.05)
m.prism("Brick", RAW, 0.0, 3.60)
m.prism("CladDark", m.inset(RAW, -0.20), 3.55, 3.85)
m.prism("CladDark", m.inset(RAW, 0.9), 3.85, 4.00)
for bx, by in ((-4.0, 6.0), (6.0, -6.0)):
    m.box("Clad", bx - 1.1, bx + 1.1, by - 0.7, by + 0.7, 4.00, 4.45)

for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)
    w_.rect("White", 0.0, w_.len, 3.15, 3.60, 0, 0.07)  # white fascia band

# ------------------------------------------------------------------ south-east vehicle side (edge 1)
se = edge_wall(1)
shutter(se, 3.5, 3.2)
shutter(se, 7.6, 3.2)
se.rect("DoorDark", 11.3, 12.5, 0.05, 2.35, 0, 0.08)
sash(se, 15.2, 1.4)
sash(se, 18.3, 1.4)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((0, (6.0, 12.0)), (5, (3.5,)), (2, (3.5,)), (4, (5.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.2)
edge_wall(0).rect("DoorDark", 15.5, 16.7, 0.05, 2.35, 0, 0.08)

m.finish("BrentwoodAmbulanceStation", "AMB_", ANCHOR)
