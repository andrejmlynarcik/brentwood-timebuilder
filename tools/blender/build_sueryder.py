"""Sue Ryder, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces north-east to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
charity shop with a blue and white fascia (left blank here), glazed frontage and
a roller-shutter door at ground level in a two-storey red-brick building with a
pale cornice band above. See sueryder-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619869, 0.301433)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlue": ((0.100, 0.450, 0.750), .55, 0.05),
    "FasciaWht":  ((0.780, 0.770, 0.740), .60, 0),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Shutter":    ((0.300, 0.310, 0.320), .45, 0.50),
}

RAW = [(-10.9, 16.0), (-8.2, 9.2), (-9.9, 8.4), (-5.9, -1.2), (-3.5, -0.7),
       (4.0, -18.5), (12.1, -14.8), (-4.3, 18.1)]  # counter-clockwise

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

# ------------------------------------------------------------------ shopfront (edge 6, north-east)
fw = edge_wall(6)
fw.rect("FasciaWht", 0.3, fw.len - 0.3, 2.80, 3.50, 0, 0.09)
fw.rect("FasciaBlue", 0.5, fw.len * 0.55, 2.92, 3.38, 0.09, 0.12)
fw.rect("GlassLite", 0.5, fw.len - 0.5, 0.25, 2.70, 0, 0.07)
for ms in (0.5, 6.0, 11.5, 17.0, 22.5, 28.0, 33.5):
    if ms < fw.len - 0.6:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
# roller-shutter door near the south end, entrance door mid-frontage
fw.rect("Shutter", 2.0, 4.6, 0.10, 2.65, 0.07, 0.11)
for lz in (0.85, 1.45, 2.05):
    fw.rect("FrameDark", 2.0, 4.6, lz, lz + 0.05, 0.11, 0.13)
fw.rect("DoorDark", fw.len * 0.52, fw.len * 0.52 + 1.15, 0.05, 2.55, 0.09, 0.14)
for s in (4.0, 9.0, 14.0, 19.0, 24.0, 29.0, 34.0):
    if s < fw.len - 0.9:
        sash(fw, s, 1.2, 4.10, 5.50)
        sash(fw, s, 1.2, 5.90, 6.90, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((2, (4.0,)), (4, (7.0, 13.0)), (7, (4.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.10, 5.50)
            sash(w_, s, 1.1, 1.15, 2.80, rows=2)

m.finish("SueRyder", "SR_", ANCHOR)
