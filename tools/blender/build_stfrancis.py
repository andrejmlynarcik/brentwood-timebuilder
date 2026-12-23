"""St Francis Hospice, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
pale shopfront with a blank fascia, poster window and recessed entrance at
ground level (currently vacant, signed "VIRGO") in a three-storey brick block
with sash windows above; the neighbouring west frontage has a dark glazed
frontage. See stfrancis-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619891, 0.299666)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Cream":      ((0.750, 0.680, 0.620), .80, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "SignBlue":   ((0.050, 0.150, 0.440), .45, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlk":  ((0.030, 0.032, 0.036), .50, 0.20),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-7.5, 5.1), (-2.3, -10.6), (7.5, -7.4), (4.0, 4.1), (3.5, 4.0),
       (2.8, 11.9), (0.4, 11.2), (0.9, 9.5), (-6.4, 7.2), (-6.0, 5.4)]  # CCW

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=3):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="White",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 8.80)
m.prism("BrickDark", m.inset(RAW, -0.20), 8.75, 9.05)
m.prism("Slate", m.inset(RAW, 1.20), 9.05, 9.25)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ south shopfront (edge 1)
fw = edge_wall(1)
fw.rect("Cream", 0.2, fw.len - 0.2, 0.15, 3.55, 0, 0.06)
fw.rect("White", 0.35, 1.35, 0.10, 2.55, 0.06, 0.10)          # side door
fw.rect("SignBlue", 1.65, 3.45, 0.90, 2.45, 0.06, 0.10)        # poster window
fw.rect("Cream", 1.55, 3.55, 0.80, 2.55, 0, 0.05)
fw.rect("SignBlue", 1.70, 3.40, 0.95, 2.40, 0.05, 0.10)
fw.rect("DoorDark", 5.4, 6.9, 0.05, 2.60, 0.12, 0.20)          # recessed entrance
fw.rect("GlassLite", 7.3, fw.len - 0.5, 0.30, 2.65, 0.06, 0.10)
for ms in (8.1, 9.0):
    if ms < fw.len - 0.6:
        fw.rect("Cream", ms - 0.05, ms + 0.05, 0.30, 2.65, 0.10, 0.14)
for s in (1.8, 4.2, 6.6, 9.0):
    if s < fw.len - 0.8:
        sash(fw, s, 1.15, 4.30, 5.60)
        sash(fw, s, 1.15, 6.30, 7.50, rows=2)

# ------------------------------------------------------------------ west frontage (edge 0): dark glazed unit
ww = edge_wall(0)
ww.rect("FasciaBlk", 4.0, ww.len - 1.0, 2.85, 3.50, 0, 0.09)
ww.rect("GlassLite", 4.6, ww.len - 1.6, 0.25, 2.70, 0, 0.07)
ww.rect("DoorDark", ww.len * 0.55, ww.len * 0.55 + 1.1, 0.05, 2.50, 0.07, 0.12)
for s in (5.0, 10.0, 15.0):
    if s < ww.len - 1.0:
        sash(ww, s, 1.1, 4.30, 5.60)
        sash(ww, s, 1.1, 6.30, 7.50, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((4, (3.0,)), (6, (3.0,)), (2, (5.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.30, 5.60)
            sash(w_, s, 1.1, 1.15, 2.60, rows=2)

m.finish("StFrancisHospice", "SF_", ANCHOR)
