"""EightTea9, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. The shop is
a small ground-floor unit in a brick building on the north side of the High
Street; the model is estimated from the footprint and the surrounding frontages.
See eighttea9-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620104, 0.300698)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaPnk":  ((0.850, 0.620, 0.660), .60, 0),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-0.1, -6.7), (4.0, -5.4), (1.0, 4.1), (0.1, 7.0), (-4.0, 5.7)]  # CCW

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
m.prism("Brick", RAW, 0.0, 8.40)
m.prism("BrickDark", m.inset(RAW, -0.18), 8.35, 8.70)
m.prism("Slate", m.inset(RAW, 1.00), 8.70, 8.90)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 0, south)
fw = edge_wall(0)
fw.rect("FasciaPnk", 0.2, fw.len - 0.2, 2.80, 3.40, 0, 0.09)
fw.rect("GlassLite", 0.35, fw.len - 0.35, 0.25, 2.70, 0, 0.07)
fw.rect("FrameDark", fw.len * 0.48 - 0.05, fw.len * 0.48 + 0.05, 0.25, 2.70, 0.07, 0.12)
fw.rect("DoorDark", fw.len * 0.58, fw.len * 0.58 + 1.0, 0.05, 2.50, 0.09, 0.14)
sash(fw, fw.len / 2, 1.15, 4.10, 5.50)
sash(fw, fw.len / 2, 1.15, 6.30, 7.60, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((2, (3.5,)), (4, (3.5,)), (1, (3.5,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.05, 4.10, 5.50)
            sash(w_, s, 1.05, 1.15, 2.80, rows=2)

m.finish("EightTea9", "ET_", ANCHOR)
