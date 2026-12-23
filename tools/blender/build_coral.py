"""Coral, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces north-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street junction) used as a
modelling reference only and not redistributed; no photo credit is registered.
The betting shop is a ground-floor unit in the modern pale-rendered block on the
south side of the High Street, with dark-framed windows above. See coral-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619556, 0.300171)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Render":     ((0.600, 0.570, 0.520), .90, 0),
    "RenderDark": ((0.390, 0.370, 0.330), .90, 0),
    "Tan":        ((0.620, 0.480, 0.360), .85, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlue": ((0.020, 0.100, 0.360), .45, 0.10),
    "YelPanel":   ((0.850, 0.650, 0.050), .55, 0.10),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-8.6, -7.2), (11.7, -0.9), (9.3, 6.6), (3.7, 4.6), (3.2, 6.0),
       (-11.1, 1.3)]  # counter-clockwise

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def darkwin(w_, s, wd, z0, z1):
    w_.rect("FrameDark", s - wd / 2, s + wd / 2, z0, z1, 0, 0.07)
    w_.rect("Glass", s - wd / 2 + 0.08, s + wd / 2 - 0.08, z0 + 0.08, z1 - 0.08, 0.07, 0.10)


# ------------------------------------------------------------------ main mass and roof
m.prism("Render", RAW, 0.0, 10.20)
m.prism("RenderDark", m.inset(RAW, -0.18), 10.15, 10.50)
m.prism("Slate", m.inset(RAW, 1.00), 10.50, 10.75)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 4, north-west)
fw = edge_wall(4)
fw.rect("FasciaBlue", 0.3, fw.len - 0.3, 2.80, 3.50, 0, 0.10)
fw.rect("YelPanel", 0.55, 2.4, 2.95, 3.35, 0.10, 0.13)
fw.rect("GlassLite", 0.45, fw.len - 0.45, 0.25, 2.70, 0, 0.07)
for ms in (0.45, 3.2, 5.95, 8.7, 11.45, 14.2):
    if ms < fw.len - 0.5:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
fw.rect("DoorDark", 1.6, 2.7, 0.05, 2.55, 0.09, 0.14)
for s in (2.4, 5.2, 8.0, 10.8, 13.6):
    if s < fw.len - 0.8:
        darkwin(fw, s, 1.5, 4.30, 5.60)
        darkwin(fw, s, 1.5, 6.40, 7.70)
        darkwin(fw, s, 1.5, 8.40, 9.50)
for s0 in (3.6, 9.2):
    fw.rect("Tan", s0, s0 + 1.1, 3.90, 9.90, 0, 0.04)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((0, (5.0, 11.0, 17.0)), (1, (4.0,)), (5, (3.5,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            darkwin(w_, s, 1.4, 4.30, 5.60)
            darkwin(w_, s, 1.4, 6.40, 7.70)
            w_.rect("GlassLite", s - 0.8, s + 0.8, 1.10, 2.60, 0, 0.07)

m.finish("Coral", "CO_", ANCHOR)
