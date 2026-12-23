"""Imperial Peking, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
cafe frontage with a dark fascia (left blank here) and glazing at ground level
in a grey-brick block with dark-framed windows above. See imperialpeking-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620726, 0.301673)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "GreyBrick":  ((0.420, 0.380, 0.340), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlk":  ((0.030, 0.032, 0.036), .50, 0.20),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-9.0, 3.8), (-5.3, -8.3), (9.0, -4.0), (5.3, 8.2)]  # counter-clockwise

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
m.prism("GreyBrick", RAW, 0.0, 9.60)
m.prism("BrickDark", m.inset(RAW, -0.18), 9.55, 9.90)
m.prism("Slate", m.inset(RAW, 1.00), 9.90, 10.10)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 1, south)
fw = edge_wall(1)
fw.rect("FasciaBlk", 0.3, fw.len - 0.3, 2.80, 3.45, 0, 0.10)
fw.rect("GlassLite", 0.45, fw.len - 0.45, 0.25, 2.70, 0, 0.07)
for ms in (0.45, 3.4, 6.35, 9.3, 12.25):
    if ms < fw.len - 0.5:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
fw.rect("DoorDark", fw.len * 0.68, fw.len * 0.68 + 1.1, 0.05, 2.55, 0.09, 0.14)
for s in (2.2, 5.2, 8.2, 11.2, 13.6):
    darkwin(fw, s, 1.3, 4.20, 5.50)
    darkwin(fw, s, 1.3, 6.30, 7.50)
    darkwin(fw, s, 1.3, 8.10, 9.10)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (5.0,)), (2, (5.0,)), (0, (5.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            darkwin(w_, s, 1.2, 4.20, 5.50)
            darkwin(w_, s, 1.2, 6.30, 7.50)
            w_.rect("GlassLite", s - 0.75, s + 0.75, 1.10, 2.60, 0, 0.07)

m.finish("ImperialPeking", "IP_", ANCHOR)
