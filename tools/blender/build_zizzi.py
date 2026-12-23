"""Zizzi, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
restaurant frontage wraps the north-west corner facing the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street junction) used as a
modelling reference only and not redistributed; no photo credit is registered.
The restaurant is a ground-floor unit in the modern block on the south side of
the High Street; its frontage is distant in the imagery, so the model is
estimated from the footprint and the block's massing. See zizzi-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619749, 0.300766)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Render":     ((0.600, 0.570, 0.520), .90, 0),
    "RenderDark": ((0.390, 0.370, 0.330), .90, 0),
    "Tan":        ((0.620, 0.480, 0.360), .85, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaGrn":  ((0.050, 0.090, 0.070), .55, 0.15),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-9.1, 13.3), (-1.5, -6.4), (1.0, -14.9), (2.8, -15.4), (9.1, -12.7),
       (5.5, -3.6), (-1.9, 15.9)]  # counter-clockwise

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def darkwin(w_, s, wd, z0, z1):
    w_.rect("FrameDark", s - wd / 2, s + wd / 2, z0, z1, 0, 0.07)
    w_.rect("Glass", s - wd / 2 + 0.08, s + wd / 2 - 0.08, z0 + 0.08, z1 - 0.08, 0.07, 0.10)


def shopfront(w_, s0, s1, door_s):
    w_.rect("FasciaGrn", s0 + 0.15, s1 - 0.15, 2.80, 3.45, 0, 0.10)
    w_.rect("GlassLite", s0 + 0.3, s1 - 0.3, 0.25, 2.70, 0, 0.07)
    n = max(2, int((s1 - s0) / 2.2))
    for k in range(n + 1):
        ms = s0 + 0.3 + (s1 - s0 - 0.6) * k / n
        if ms < s1 - 0.4:
            w_.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
    w_.rect("DoorDark", door_s, door_s + 1.1, 0.05, 2.55, 0.09, 0.14)
    # awning slab
    a = w_.p(s0 + 0.2, 2.82, 0.04)
    b = w_.p(s1 - 0.2, 2.82, 0.04)
    c = w_.p(s1 - 0.2, 2.52, 1.0)
    d = w_.p(s0 + 0.2, 2.52, 1.0)
    m.solid("FasciaGrn", [a, b, c, d], [(0, 1, 2, 3)])


# ------------------------------------------------------------------ main mass and roof
m.prism("Render", RAW, 0.0, 10.20)
m.prism("RenderDark", m.inset(RAW, -0.18), 10.15, 10.50)
m.prism("Slate", m.inset(RAW, 1.00), 10.50, 10.75)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ frontages (edges 6 and 0)
shopfront(edge_wall(6), 0.3, edge_wall(6).len - 0.3, 2.2)
shopfront(edge_wall(0), 0.2, 8.5, 5.2)
for ei in (6, 0, 5):
    w_ = edge_wall(ei)
    for s in (1.8, 4.6, 7.4, 10.2):
        if s < w_.len - 0.9:
            darkwin(w_, s, 1.35, 4.30, 5.60)
            darkwin(w_, s, 1.35, 6.40, 7.70)
            darkwin(w_, s, 1.35, 8.40, 9.50)
    for s0 in (3.2, 8.8):
        if s0 + 1.1 < w_.len:
            w_.rect("Tan", s0, s0 + 1.1, 3.90, 9.90, 0, 0.04)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((4, (4.0,)), (3, (3.0,)), (5, (8.0, 14.0))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            darkwin(w_, s, 1.3, 4.30, 5.60)
            darkwin(w_, s, 1.3, 6.40, 7.70)
            w_.rect("GlassLite", s - 0.8, s + 0.8, 1.10, 2.60, 0, 0.07)

m.finish("Zizzi", "ZZ_", ANCHOR)
