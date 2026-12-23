"""Figo Brentwood (Figo Italian Restaurant), High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
restaurant frontage faces north-west to the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
cream stucco two-storey building: a restaurant frontage with cream panelling,
dark awnings and glazed doors at ground level, tall sash windows with pediments
on the floor above, and a cornice parapet. See figo-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619568, 0.299381)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Stucco":     ((0.660, 0.600, 0.500), .85, 0),
    "StuccoDark": ((0.420, 0.380, 0.320), .85, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "Awning":     ((0.120, 0.115, 0.110), .80, 0),
    "Cream":      ((0.700, 0.650, 0.545), .70, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(4.8, 5.7), (-7.3, 0.9), (-5.5, -4.4), (-5.0, -5.4), (-3.9, -5.5),
       (7.3, -1.3)]  # counter-clockwise order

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
m.prism("Stucco", RAW, 0.0, 6.80)
m.prism("StuccoDark", m.inset(RAW, -0.18), 6.75, 7.05)
m.prism("Slate", m.inset(RAW, 1.20), 7.05, 7.30)

for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.40, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 6.25, 6.50, 0, 0.09)  # cornice band

# ------------------------------------------------------------------ restaurant frontage (edge 0)
fw = edge_wall(0)
fw.rect("Cream", 0.3, fw.len - 0.3, 0.15, 2.85, 0, 0.05)
for s0 in (0.8, 3.6, 6.4, 9.2):
    if s0 + 2.2 < fw.len:
        fw.rect("GlassLite", s0, s0 + 2.2, 0.45, 2.55, 0.05, 0.09)
        fw.rect("Cream", s0 + 1.02, s0 + 1.18, 0.45, 2.55, 0.09, 0.12)
        fw.rect("Cream", s0, s0 + 2.2, 1.45, 1.55, 0.09, 0.12)
fw.rect("DoorDark", 4.9, 6.1, 0.05, 2.55, 0.09, 0.13)
# awnings: sloped canopy slabs projecting from the frontage
for s0, s1 in ((0.5, 5.8), (6.2, 11.5)):
    if s1 > fw.len - 0.4:
        s1 = fw.len - 0.4
    pts = [fw.p(s0, 2.82, 0.02), fw.p(s1, 2.82, 0.02),
           fw.p(s1, 2.48, 1.0), fw.p(s0, 2.48, 1.0)]
    m.solid("Awning", pts, [(0, 1, 2, 3)])
    edge = [fw.p(s0, 2.48, 1.0), fw.p(s1, 2.48, 1.0)]
    m.solid("Awning", [edge[0], edge[1],
                       fw.p(s1, 2.28, 1.0), fw.p(s0, 2.28, 1.0)], [(0, 1, 2, 3)])
for s in (2.2, 5.2, 8.2, 10.9):
    if s < fw.len - 1.0:
        sash(fw, s, 1.35, 3.95, 5.85)
        fw.poly("Stone", [(s - 0.85, 5.95), (s + 0.85, 5.95), (s, 6.30)], 0, 0.14)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((5, (3.0, 8.0)), (2, (3.0,)), (4, (4.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.2:
            sash(w_, s, 1.2, 3.95, 5.85)
            sash(w_, s, 1.2, 1.15, 2.60, rows=2)

m.finish("FigoBrentwood", "FG_", ANCHOR)
