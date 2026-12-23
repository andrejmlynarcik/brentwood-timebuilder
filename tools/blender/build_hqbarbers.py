"""HQ Barbers Station, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces north-west to the High Street side street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street junction) used as a
modelling reference only and not redistributed; no photo credit is registered.
The barber's is a ground-floor unit in the block on the south side of the
junction; its frontage is distant in the imagery, so the model is estimated from
the footprint and the block's massing. See hqbarbers-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619410, 0.300196)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Render":     ((0.580, 0.540, 0.480), .90, 0),
    "RenderDark": ((0.380, 0.360, 0.320), .90, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlk":  ((0.030, 0.032, 0.036), .50, 0.20),
    "GoldPanel":  ((0.550, 0.380, 0.060), .55, 0.10),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-4.9, 3.9), (-2.7, -3.5), (-2.0, -5.9), (4.9, -3.9), (2.0, 6.0)]  # CCW

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="FrameDark", trim="White",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Render", RAW, 0.0, 8.60)
m.prism("RenderDark", m.inset(RAW, -0.18), 8.55, 8.90)
m.prism("Slate", m.inset(RAW, 1.00), 8.90, 9.10)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ shopfront (edge 4)
fw = edge_wall(4)
fw.rect("FasciaBlk", 0.25, fw.len - 0.25, 2.80, 3.40, 0, 0.10)
fw.rect("GoldPanel", 0.45, 2.6, 2.92, 3.28, 0.10, 0.13)
fw.rect("GlassLite", 0.4, fw.len - 0.4, 0.25, 2.70, 0, 0.07)
for ms in (0.4, 2.6, 4.8, 7.0):
    if ms < fw.len - 0.5:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
fw.rect("DoorDark", fw.len * 0.55, fw.len * 0.55 + 1.05, 0.05, 2.50, 0.09, 0.14)
for s in (1.9, 4.3, 6.7):
    if s < fw.len - 0.8:
        sash(fw, s, 1.1, 4.10, 5.50)
        sash(fw, s, 1.1, 6.40, 7.70, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (3.0,)), (1, (3.5,)), (0, (3.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.05, 4.10, 5.50)
            sash(w_, s, 1.05, 1.15, 2.60, rows=2)

m.finish("HQBarbers", "HQ_", ANCHOR)
