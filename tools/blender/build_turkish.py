"""Turkish Kitchen (The Kor), High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
restaurant frontage faces north-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
restaurant with a black fascia and full-height glazing at ground level in a
three-storey red-brick block with horizontal strip windows above. See
turkish-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619320, 0.298591)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlk":  ((0.030, 0.032, 0.036), .50, 0.20),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-8.8, 6.4), (-5.9, -0.8), (-4.6, -1.4), (-2.2, -9.9), (8.6, -7.5),
       (1.9, 10.4)]  # counter-clockwise order

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def stripwin(w_, s0, s1, z0, z1):
    w_.rect("FrameDark", s0, s1, z0, z1, 0, 0.07)
    w_.rect("GlassLite", s0 + 0.09, s1 - 0.09, z0 + 0.09, z1 - 0.09, 0.07, 0.11)
    n = max(2, int((s1 - s0) / 1.6))
    for k in range(1, n):
        ms = s0 + (s1 - s0) * k / n
        w_.rect("FrameDark", ms - 0.04, ms + 0.04, z0 + 0.09, z1 - 0.09, 0.11, 0.14)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 8.40)
m.prism("BrickDark", m.inset(RAW, -0.20), 8.35, 8.80)
m.prism("Slate", m.inset(RAW, 1.20), 8.80, 9.05)

for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.50, 0, 0.05)

# ------------------------------------------------------------------ restaurant frontage (edge 5)
fw = edge_wall(5)
fw.rect("FasciaBlk", 0.3, fw.len - 0.3, 2.95, 3.65, 0, 0.12)
fw.rect("GlassLite", 0.5, fw.len - 0.5, 0.25, 2.85, 0, 0.07)
for ms in (0.5, 3.0, 5.5, 8.0, 10.5):
    if ms < fw.len - 0.6:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.85, 0.07, 0.12)
fw.rect("DoorDark", fw.len * 0.58, fw.len * 0.58 + 1.4, 0.05, 2.50, 0.09, 0.14)
stripwin(fw, 0.8, fw.len - 0.8, 4.05, 5.15)
stripwin(fw, 0.8, fw.len - 0.8, 6.15, 7.25)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((4, (5.0, 12.0)), (0, (5.0,)), (3, (4.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.2:
            stripwin(w_, s - 1.1, s + 1.1, 4.05, 5.15)
            stripwin(w_, s - 1.1, s + 1.1, 6.15, 7.25)
            w_.rect("GlassLite", s - 0.7, s + 0.7, 1.10, 2.50, 0, 0.07)

m.finish("TurkishKitchen", "TK_", ANCHOR)
