"""YAYA, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces north-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
shop unit with a coloured fascia and glazed frontage at ground level in a
red-brick building east of the Figo restaurant. See yaya-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619602, 0.299514)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "Fascia":     ((0.180, 0.120, 0.300), .55, 0.10),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-4.4, 2.0), (-1.9, -5.1), (1.7, -3.8), (1.0, -2.0), (4.7, -0.7),
       (2.8, 4.5)]  # counter-clockwise order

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
m.prism("Brick", RAW, 0.0, 7.40)
m.prism("BrickDark", m.inset(RAW, -0.18), 7.35, 7.70)
m.prism("Slate", m.inset(RAW, 0.90), 7.70, 7.95)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 5)
fw = edge_wall(5)
fw.rect("Fascia", 0.25, fw.len - 0.25, 2.80, 3.40, 0, 0.09)
fw.rect("GlassLite", 0.4, fw.len - 0.4, 0.25, 2.70, 0, 0.07)
for ms in (0.4, 2.2, 4.0, 5.8):
    if ms < fw.len - 0.4:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
fw.rect("DoorDark", fw.len * 0.42, fw.len * 0.42 + 1.05, 0.05, 2.45, 0.09, 0.13)
for s in (1.8, 4.2, 6.6):
    if s < fw.len - 0.8:
        sash(fw, s, 1.1, 4.00, 5.30)
        sash(fw, s, 1.1, 5.95, 6.95, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((4, (2.5,)), (0, (3.0,)), (2, (2.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.05, 4.00, 5.30)
            sash(w_, s, 1.05, 1.15, 2.60, rows=2)

m.finish("YAYA", "YY_", ANCHOR)
