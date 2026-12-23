"""NatWest, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
bank frontage faces south to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. The bank
frontage is out of frame in the fetched imagery, so the model is estimated from
the footprint and the neighbouring bank frontages. See natwest-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620066, 0.301797)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.700, 0.650, 0.550), .85, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaPurp": ((0.320, 0.050, 0.450), .50, 0.10),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(8.8, -4.1), (4.1, 8.2), (-8.7, 4.1), (-4.4, -8.1)]  # counter-clockwise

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
m.prism("BrickDark", m.inset(RAW, -0.18), 8.75, 9.05)
m.prism("Slate", m.inset(RAW, 1.00), 9.05, 9.25)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ bank frontage (edge 3, south)
fw = edge_wall(3)
fw.rect("Stone", 0.3, fw.len - 0.3, 0.15, 3.50, 0, 0.10)
fw.rect("FasciaPurp", 0.45, fw.len - 0.45, 2.85, 3.45, 0.10, 0.14)
fw.rect("GlassLite", 0.6, fw.len - 0.6, 0.25, 2.75, 0.10, 0.16)
for ms in (0.6, 3.2, 5.8, 8.4, 11.0):
    if ms < fw.len - 0.6:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.75, 0.16, 0.20)
fw.rect("DoorDark", fw.len / 2 - 0.6, fw.len / 2 + 0.6, 0.05, 2.60, 0.16, 0.22)
fw.rect("FasciaPurp", fw.len / 2 - 2.4, fw.len / 2 - 1.2, 0.55, 1.85, 0.16, 0.30)  # ATM
for s in (2.2, 5.0, 7.8, 10.6):
    sash(fw, s, 1.15, 4.10, 5.50)
    sash(fw, s, 1.15, 6.30, 7.70, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((1, (4.0, 9.0)), (0, (5.0,)), (2, (5.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.10, 5.50)
            sash(w_, s, 1.1, 1.15, 2.80, rows=2)

m.finish("NatWest", "NW_", ANCHOR)
