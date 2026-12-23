"""Anytime Fitness, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
gym frontage faces south-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
ground-floor gym unit with a grey fascia and glazed frontage in a three-storey
red-brick residential block with steep pitched slate roofs and white sash
windows. See anytime-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619707, 0.297763)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "Fascia":     ((0.140, 0.145, 0.155), .55, 0.30),
    "DoorGrey":   ((0.160, 0.170, 0.180), .45, 0.40),
}

RAW = [(15.1, -13.5), (9.3, 2.2), (6.0, 0.9), (1.0, 12.5), (5.3, 14.3),
       (1.5, 23.1), (0.1, 24.1), (-14.4, 7.1), (-0.3, -19.9)]  # counter-clockwise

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
m.prism("Brick", RAW, 0.0, 8.60)
m.prism("Slate", m.inset(RAW, -0.25), 8.55, 9.00)
m.prism("Slate", m.inset(RAW, 1.60), 9.00, 9.45)
m.prism("Slate", m.inset(RAW, 3.00), 9.45, 9.85)
for bx, by in ((-8.0, 2.0), (2.0, 16.0)):
    m.box("Brick", bx - 0.7, bx + 0.7, by - 0.45, by + 0.45, 9.2, 11.1)
    m.box("Stone", bx - 0.8, bx + 0.8, by - 0.55, by + 0.55, 11.1, 11.28)

for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.55, 0, 0.05)

# ------------------------------------------------------------------ gym frontage (edge 7)
fw = edge_wall(7)
fw.rect("Fascia", 4.0, 27.0, 3.15, 3.80, 0, 0.10)
fw.rect("GlassLite", 6.0, 24.5, 0.25, 3.05, 0, 0.07)
for ms in (6.0, 9.4, 12.8, 16.2, 19.6, 23.0, 24.5):
    fw.rect("White", ms - 0.05, ms + 0.05, 0.25, 3.05, 0.07, 0.12)
fw.rect("DoorGrey", 14.4, 16.0, 0.05, 2.65, 0.10, 0.15)
for s in (3.5, 7.0, 10.5, 14.0, 17.5, 21.0, 24.5, 28.0):
    if s < fw.len - 1.2:
        sash(fw, s, 1.25, 4.30, 5.60)
        sash(fw, s, 1.25, 6.30, 7.60, rows=2)
for gs, ga in ((2.0, 8.5), (12.0, 18.5), (22.0, 28.5)):  # steep front gables
    gc = (gs + ga) / 2
    fw.poly("Brick", [(gs, 8.55), (ga, 8.55), (gc, 10.35)], 0, 0.22)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((6, (8.0, 18.0)), (0, (8.0,)), (2, (4.0,)), (5, (3.0,)), (8, (4.0, 9.0, 14.0))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.15, 4.30, 5.60)
            sash(w_, s, 1.15, 6.30, 7.60, rows=2)
            sash(w_, s, 1.15, 1.25, 2.95)

m.finish("AnytimeFitness", "AF_", ANCHOR)
