"""Brentwood Baptist Church, Library Hill, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
frontage faces south-west onto Library Hill.

Reference: Google Street View imagery on Library Hill (current, post-2015) used as
a modelling reference only and not redistributed; no photo credit is registered.
It shows a two-storey red-brick church hall behind a tall dark brick boundary wall:
white sash windows on the upper floor, a small barred ground-floor window, a red
brick arched porch projection, and a slate pitched roof with a chimney at the north
end. See baptist-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.618152, 0.302987)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.095, 0.065, 0.050), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-10.9, 10.8), (-9.9, 4.6), (-6.8, 5.1), (-4.9, -7.1), (-3.0, -6.7),
       (-2.0, -13.3), (5.3, -12.2), (5.2, -11.4), (7.8, -10.9), (7.4, -8.2),
       (13.0, -7.3), (12.4, -3.3), (7.5, -4.1), (6.3, 3.1), (2.5, 2.5),
       (0.8, 12.9), (0.0, 12.8), (-0.4, 15.3), (-5.2, 14.6), (-4.9, 12.6),
       (-5.4, 12.5), (-5.3, 11.7)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0, z1, cols=2, rows=3):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


def wall_strip(pa, pb, width, z0, z1, mat):
    """Low wall prism along segment pa->pb, offset outward (right of travel)."""
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    ln = math.hypot(dx, dy)
    ox, oy = dy / ln * width, -dx / ln * width
    quad = [(pa[0], pa[1]), (pb[0], pb[1]), (pb[0] + ox, pb[1] + oy), (pa[0] + ox, pa[1] + oy)]
    vs = [(x, y, z0) for x, y in quad] + [(x, y, z1) for x, y in quad]
    m.solid(mat, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2),
                      (2, 6, 7, 3), (3, 7, 4, 0)])


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 6.80)
m.prism("Slate", m.inset(RAW, -0.30), 6.75, 7.60)
m.prism("Slate", m.inset(RAW, 1.60), 7.60, 8.50)
m.prism("Slate", m.inset(RAW, 3.20), 8.50, 9.40)
m.box("Brick", -1.2, 0.2, 12.2, 13.6, 8.9, 11.3)
m.box("Stone", -1.35, 0.35, 12.05, 13.75, 11.3, 11.55)
m.prism("BrickDark", m.ngon(8, 0.15, -0.5, 12.9, 0), 11.55, 12.1)

# boundary wall along the Library Hill frontage (edges 1, 2, 3) with stone coping
for i in (1, 2, 3):
    a = RAW[i]
    b = RAW[i + 1]
    wall_strip(a, b, 0.45, 0.0, 2.05, "BrickDark")
    wall_strip(a, b, 0.55, 2.05, 2.18, "Stone")

# ------------------------------------------------------------------ frontage windows and porch (edge 2)
f2 = edge_wall(2)
for s in (2.5, 5.5, 8.5, 11.5):
    sash(f2, s, 1.25, 4.40, 6.30)
f2.rect("Glass", 10.6, 12.2, 1.55, 2.45, 0, 0.06)
for bx in (11.1, 11.55, 12.0):
    f2.rect("White", bx - 0.04, bx + 0.04, 1.55, 2.45, 0.06, 0.10)
# arched brick porch projection near the south end of the frontage
f2.rect("Brick", 4.1, 6.3, 0.0, 3.15, 0, 0.85)
f2.arch_band(5.2, 0.85, 2.35, 0.75, 0.22, "BrickDark", 0.85, 0.98, 9)
f2.rect("BrickDark", 4.35, 4.55, 0.0, 2.35, 0.85, 0.98)
f2.rect("BrickDark", 5.85, 6.05, 0.0, 2.35, 0.85, 0.98)
f2.slab("DoorDark", [(5.2 - 0.85, 0.05), (5.2 + 0.85, 0.05), (5.2 + 0.85, 2.35),
                     (5.2, 3.05), (5.2 - 0.85, 2.35)], 0.90, 0.97)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((1, (2.5,)), (3, (1.8,)), (5, (3.0, 6.0)), (10, (3.0,)), (12, (3.5,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.2, 4.40, 6.30)
            sash(w_, s, 1.1, 1.30, 2.90, rows=2)
for ei, s in ((16, 2.0), (17, 3.0)):
    w_ = edge_wall(ei)
    if s < w_.len - 0.8:
        sash(w_, s, 1.1, 4.40, 6.30)

m.finish("BrentwoodBaptistChurch", "BC_", ANCHOR)
