"""The Merchant, 125-127 High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
frontage faces south-east onto the High Street, immediately west of The Swan
(whose party wall it shares).

Source: Martin Addison's Geograph photo 957099 (CC BY-SA 2.0, the same photograph
used for The Swan model) shows this building at its left edge: a three-storey
stone-clad block with large windows separated by red panels, a flat parapet, and a
timber-framed shopfront at street level under a white fascia. See
merchant-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619644, 0.298599)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Render":     ((0.620, 0.600, 0.550), .90, 0),
    "RenderDk":   ((0.450, 0.440, 0.400), .90, 0),
    "RedPanel":   ((0.300, 0.080, 0.050), .80, 0),
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "WoodDark":   ((0.160, 0.090, 0.050), .75, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
}

RAW = [(-4.8, -10.6), (3.0, -7.8), (10.3, -5.5), (5.1, 10.5), (-10.5, 5.3)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0, z1, cols=2, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Render", RAW, 0.0, 8.80)
m.prism("RoofFlat", m.inset(RAW, -0.15), 8.80, 9.05)
m.ring("RenderDk", RAW, -0.05, 0.38, 9.05, 9.45)
m.ring("Stone", RAW, -0.12, 0.30, 9.45, 9.55)
for bx, by, bw_, bd in ((0.0, 2.0, 3.5, 2.2), (-4.0, -4.0, 3.0, 2.0), (4.0, 4.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 9.05, 9.75)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 9.75, 9.83)
m.prism("CladRib", m.ngon(8, 0.20, 1.0, 0.0, 0), 9.05, 9.95)

# ------------------------------------------------------------------ south-east frontage (edges 0, 1)
for ei in (0, 1):
    w_ = edge_wall(ei)
    # timber-framed shopfront at street level
    w_.rect("WoodDark", 0.0, w_.len, 0.0, 0.35, 0, 0.10)
    w_.rect("GlassLite", 0.0, w_.len, 0.35, 3.30, 0.05, 0.10)
    su = 0.9
    while su < w_.len - 0.4:
        w_.rect("WoodDark", su - 0.07, su + 0.07, 0.35, 3.30, 0.10, 0.16)
        su += 1.8
    w_.rect("White", 0.0, w_.len, 3.30, 4.15, 0, 0.12)
    # upper floors: large windows with red panels between
    for s in (1.6, 5.2, 8.8):
        if s < w_.len - 1.2:
            sash(w_, s, 2.4, 4.65, 6.05, cols=3, rows=2)
            sash(w_, s, 2.4, 6.55, 7.95, cols=3, rows=2)
    for s in (3.4, 7.0, 10.6):
        if s < w_.len - 0.4:
            w_.rect("RedPanel", s - 0.35, s + 0.35, 4.30, 8.30, 0, 0.05)
f0 = edge_wall(0)
f0.rect("WoodDark", f0.len / 2 - 0.85, f0.len / 2 + 0.85, 0.10, 3.05, 0.10, 0.16)
f0.rect("Silver", f0.len / 2 - 0.05, f0.len / 2 + 0.05, 1.20, 1.85, 0.16, 0.20) if False else None

# ------------------------------------------------------------------ other elevations
for ei, ss in ((2, (3.5,)), (3, (4.0, 9.0)), (4, (4.0, 10.0))):
    w_ = edge_wall(ei)
    w_.rect("RenderDk", 0.0, w_.len, 0.0, 0.60, 0, 0.05)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.6, 4.65, 6.80, cols=2, rows=3)
            sash(w_, s, 1.4, 1.20, 2.90, cols=2, rows=2)

m.finish("TheMerchant", "ME_", ANCHOR)
