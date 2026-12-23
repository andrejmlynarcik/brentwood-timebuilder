"""The Co-operative Funeralcare, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces north-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
shop unit with a black fascia and glazed frontage at ground level (currently
trading as a dessert parlour) in a white-painted building with sash windows
above. See funeralcare-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619548, 0.299251)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Stucco":     ((0.700, 0.660, 0.580), .85, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlk":  ((0.030, 0.032, 0.036), .50, 0.20),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(1.7, 3.1), (-3.6, 1.3), (-1.7, -4.0), (3.5, -2.2)]  # counter-clockwise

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
m.prism("Stucco", RAW, 0.0, 7.60)
m.prism("BrickDark", m.inset(RAW, -0.15), 7.55, 7.85)
m.prism("Slate", m.inset(RAW, 0.80), 7.85, 8.05)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.40, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 0)
fw = edge_wall(0)
fw.rect("FasciaBlk", 0.25, fw.len - 0.25, 2.75, 3.35, 0, 0.10)
fw.rect("GlassLite", 0.4, fw.len - 0.4, 0.25, 2.65, 0, 0.07)
for ms in (0.4, 2.0, 3.6, 5.2):
    if ms < fw.len - 0.4:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.65, 0.07, 0.12)
fw.rect("DoorDark", fw.len - 1.9, fw.len - 0.8, 0.05, 2.45, 0.09, 0.13)
sash(fw, 1.6, 1.05, 4.00, 5.30)
sash(fw, 4.1, 1.05, 4.00, 5.30)
sash(fw, 1.6, 1.05, 5.95, 7.05, rows=2)
sash(fw, 4.1, 1.05, 5.95, 7.05, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (2.6,)), (2, (2.2,)), (1, (2.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.0, 4.00, 5.30)
            sash(w_, s, 1.0, 1.15, 2.60, rows=2)

m.finish("CoopFuneralcare", "CF_", ANCHOR)
