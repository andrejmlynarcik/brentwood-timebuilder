"""Stellisons Euronics, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces north-east to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows an
electronics shop with a blue fascia and roller-shutter frontage at ground level
in a two-storey red-brick building with a pale cornice band above, east of the
Sue Ryder shop. See stellisons-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619897, 0.301561)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlue": ((0.020, 0.160, 0.520), .45, 0.10),
    "Shutter":    ((0.300, 0.310, 0.320), .45, 0.50),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-13.1, 15.0), (3.2, -17.9), (13.4, -13.9), (-4.2, 18.3)]  # counter-clockwise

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
m.prism("Brick", RAW, 0.0, 7.80)
m.prism("BrickDark", m.inset(RAW, -0.18), 7.75, 8.05)
m.prism("Slate", m.inset(RAW, 1.00), 8.05, 8.25)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 7.05, 7.35, 0, 0.08)  # pale cornice band

# ------------------------------------------------------------------ shopfront (edge 2, north-east)
fw = edge_wall(2)
fw.rect("FasciaBlue", 0.3, fw.len - 0.3, 2.80, 3.50, 0, 0.10)
for s0 in (1.0, 7.5, 14.0, 20.5):
    if s0 + 5.2 < fw.len:
        fw.rect("Shutter", s0, s0 + 5.2, 0.15, 2.70, 0, 0.08)
        for lz in (0.95, 1.55, 2.15):
            fw.rect("FrameDark", s0, s0 + 5.2, lz, lz + 0.05, 0.08, 0.10)
fw.rect("GlassLite", fw.len * 0.60, fw.len * 0.60 + 3.4, 0.25, 2.70, 0, 0.07)
fw.rect("DoorDark", fw.len * 0.60 + 1.1, fw.len * 0.60 + 2.2, 0.05, 2.55, 0.07, 0.12)
for s in (3.5, 8.0, 12.5, 17.0, 21.5, 26.0, 30.5):
    if s < fw.len - 0.9:
        sash(fw, s, 1.2, 4.10, 5.50)
        sash(fw, s, 1.2, 5.90, 6.90, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((0, (10.0, 20.0)), (3, (8.0,)), (1, (4.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.10, 5.50)
            sash(w_, s, 1.1, 1.15, 2.80, rows=2)

m.finish("Stellisons", "ST_", ANCHOR)
