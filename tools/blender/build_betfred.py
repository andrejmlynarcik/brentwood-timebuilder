"""Betfred, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces north-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
betting shop with a blue fascia and glazed shopfront at ground level in a
pale-rendered building with a horizontal strip-window band above and a parapet
roof. See betfred-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619649, 0.299976)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Render":     ((0.620, 0.580, 0.520), .90, 0),
    "RenderDark": ((0.400, 0.380, 0.340), .90, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlue": ((0.020, 0.160, 0.520), .45, 0.10),
    "RedPanel":   ((0.450, 0.050, 0.040), .55, 0),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Poster":     ((0.780, 0.760, 0.720), .70, 0),
}

RAW = [(-6.3, 5.4), (-1.7, -7.7), (3.0, -6.1), (3.2, -6.9), (6.2, -5.9),
       (1.6, 8.2)]  # counter-clockwise order

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def stripwin(w_, s0, s1, z0, z1):
    w_.rect("FrameDark", s0, s1, z0, z1, 0, 0.07)
    w_.rect("GlassLite", s0 + 0.09, s1 - 0.09, z0 + 0.09, z1 - 0.09, 0.07, 0.11)
    n = max(2, int((s1 - s0) / 1.5))
    for k in range(1, n):
        ms = s0 + (s1 - s0) * k / n
        w_.rect("FrameDark", ms - 0.04, ms + 0.04, z0 + 0.09, z1 - 0.09, 0.11, 0.14)


def sash(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="White",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Render", RAW, 0.0, 7.20)
m.prism("RenderDark", m.inset(RAW, -0.18), 7.15, 7.50)
m.prism("Slate", m.inset(RAW, 1.00), 7.50, 7.75)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 5)
fw = edge_wall(5)
fw.rect("FasciaBlue", 0.25, fw.len - 0.25, 2.80, 3.50, 0, 0.11)
fw.rect("RedPanel", 0.55, 2.1, 2.95, 3.35, 0.11, 0.14)
fw.rect("GlassLite", 0.4, fw.len - 0.4, 0.25, 2.70, 0, 0.07)
for ms in (0.4, 2.4, 4.4, 6.4):
    if ms < fw.len - 0.5:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
fw.rect("DoorDark", 2.5, 3.5, 0.05, 2.55, 0.09, 0.14)
for ps in (4.6, 6.6):
    if ps + 1.15 < fw.len:
        fw.rect("Poster", ps, ps + 1.15, 0.55, 2.25, 0.08, 0.11)
        fw.rect("RedPanel", ps, ps + 1.15, 1.95, 2.25, 0.11, 0.13)
fw.rect("Stone", 0.3, fw.len - 0.3, 3.85, 4.08, 0, 0.08)
stripwin(fw, 0.5, fw.len - 0.5, 4.25, 5.45)
for s in (2.0, 4.5, 7.0):
    if s < fw.len - 0.8:
        sash(fw, s, 1.05, 5.95, 6.90, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((4, (5.0, 10.0)), (0, (4.0, 9.0)), (1, (2.5,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            stripwin(w_, s - 1.0, s + 1.0, 4.25, 5.45)
            sash(w_, s, 1.05, 1.15, 2.60, rows=2)

m.finish("Betfred", "BF_", ANCHOR)
