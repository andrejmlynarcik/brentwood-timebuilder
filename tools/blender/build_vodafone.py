"""Vodafone, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south-south-east to the High Street, in a narrow two-storey brick
block shared with the unit to the west (Specsavers).

Reference: current Google Street View imagery (©2026, accessed December 2026 via the
Street View thumbnail service, from the High Street) used as a modelling reference
only and not redistributed; no photo credit is registered. The parade is a red-brick
two-storey block with tall white sash windows over a dark-framed glazed shopfront,
covered in scaffolding at the time of capture. The unit's fascia is left blank in
the Vodafone brand red. See vodafone-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.62069, 0.304309)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaRed":  ((0.700, 0.020, 0.015), .50, 0.05),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

# Plot 1030, anticlockwise from the game's OSM outline (the frontage edges 0 and 2
# face the street; edge 1 is the return wall of the projecting entrance bay).
RAW = [(-0.7, -4.5), (1.2, -3.6), (2.6, -6.4), (5.2, -5.2), (-0.6, 6.3),
       (-4.8, 4.5)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="Stone",
              cols=2, rows=rows, t=0.07, depth=0.09, sill=True,
              lintel="BrickDark")


def shopfront(w_, door_s=None, door_w=1.0):
    w_.rect("FasciaRed", 0.04, w_.len - 0.04, 2.75, 3.40, 0, 0.10)
    w_.rect("GlassLite", 0.14, w_.len - 0.14, 0.25, 2.67, 0, 0.07)
    n = max(1, int(w_.len / 1.4))
    for k in range(n + 1):
        ms = 0.14 + (w_.len - 0.28) * k / n
        if 0.05 < ms < w_.len - 0.05:
            w_.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.67, 0.07, 0.12)
    if door_s is not None:
        w_.rect("DoorDark", door_s, door_s + door_w, 0.05, 2.55, 0.09, 0.14)
        w_.rect("GlassLite", door_s + 0.12, door_s + door_w - 0.12, 0.95, 2.40,
                0.14, 0.15)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 6.80)
m.prism("BrickDark", m.inset(RAW, -0.16), 6.75, 7.15)
m.prism("Slate", m.inset(RAW, 0.55), 7.15, 7.32)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ ground-floor shopfront
shopfront(edge_wall(2))                      # projecting bay, full glazing
shopfront(edge_wall(0), 0.55, 1.0)           # recessed bay with the entrance door
edge_wall(1).rect("FasciaRed", 0.0, edge_wall(1).len, 2.75, 3.40, 0, 0.10)
edge_wall(1).rect("FrameDark", 0.0, edge_wall(1).len, 2.67, 2.75, 0, 0.09)

# ------------------------------------------------------------------ upper floor windows
w_front = edge_wall(2)
sash(w_front, w_front.len * 0.5, 1.55, 4.05, 5.98)
w_back = edge_wall(0)
sash(w_back, w_back.len * 0.5, 1.35, 4.05, 5.98)
w_ret = edge_wall(1)
sash(w_ret, w_ret.len * 0.5, 1.30, 4.05, 5.98)

# side elevation to the east and rear elevation
w_east = edge_wall(3)
for s in (2.6, 6.4, 10.2):
    if s < w_east.len - 1.0:
        sash(w_east, s, 1.35, 4.05, 5.98)
w_east.window(6.4, 1.30, 1.15, 2.65, glass="Glass", frame="White", trim="Stone",
              cols=2, rows=2, t=0.07, depth=0.09, sill=True)
w_rear = edge_wall(4)
sash(w_rear, w_rear.len * 0.5, 1.30, 4.05, 5.98)
w_rear.window(w_rear.len * 0.5, 1.20, 1.15, 2.65, glass="Glass", frame="White",
              trim="Stone", cols=2, rows=2, t=0.07, depth=0.09, sill=True)

m.finish("Vodafone", "VD_", ANCHOR)
