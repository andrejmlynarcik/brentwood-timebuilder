"""Beresfords Letting Agents, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows an
estate agency with a green fascia and glazed frontage at ground level in a
three-storey brown-brick building with tall sash windows above. See
beresfords-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620212, 0.301097)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.270, 0.085, 0.050), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaGrn":  ((0.050, 0.350, 0.250), .55, 0.10),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-1.8, -9.9), (7.1, -7.0), (1.1, 10.4), (-6.5, 7.6), (-4.6, 2.4),
       (-5.7, 2.0), (-4.5, -1.7)]  # counter-clockwise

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
m.prism("Brick", RAW, 0.0, 9.60)
m.prism("BrickDark", m.inset(RAW, -0.18), 9.55, 9.90)
m.prism("Slate", m.inset(RAW, 1.00), 9.90, 10.10)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 0, south)
fw = edge_wall(0)
fw.rect("FasciaGrn", 0.25, fw.len - 0.25, 2.85, 3.50, 0, 0.10)
fw.rect("GlassLite", 0.4, fw.len - 0.4, 0.25, 2.75, 0, 0.07)
for ms in (0.4, 2.6, 4.8, 7.0):
    if ms < fw.len - 0.5:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.75, 0.07, 0.12)
fw.rect("DoorDark", 1.1, 2.15, 0.05, 2.60, 0.09, 0.14)
for s in (2.0, 4.5, 7.0):
    sash(fw, s, 1.15, 4.00, 5.60)
    sash(fw, s, 1.15, 6.30, 7.80, rows=2)
    sash(fw, s, 1.15, 8.30, 9.30, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((1, (6.0, 12.0)), (5, (3.0,)), (3, (4.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.00, 5.60)
            sash(w_, s, 1.1, 6.30, 7.80, rows=2)
            sash(w_, s, 1.1, 1.15, 2.80, rows=2)

m.finish("Beresfords", "BE_", ANCHOR)
