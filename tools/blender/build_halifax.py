"""Halifax, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
bank frontage faces south-south-east to the High Street, with a set-back west bay
and a projecting east bay; the long tail of the plot runs back from the street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via the
Street View thumbnail service, from the High Street) used as a modelling reference
only and not redistributed; no photo credit is registered. The parade east of the
corner cafe is a red-brick block with tall white sash windows over dark-framed
glazed shopfronts (scaffolded for roof works at the time of capture). The fascia
is left blank in the Halifax brand blue. See halifax-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620791, 0.30479)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlue": ((0.020, 0.160, 0.520), .50, 0.05),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

# Plot 631, anticlockwise. Edges 0 and 2 face the High Street (0 is the set-back
# west bay, 2 the projecting east bay); 1 is the west return of the projecting
# bay, 3 the long east flank, 4/5 the rear and 6 the west flank of the tail.
RAW = [(-7.7, -3.8), (-0.3, -0.7), (5.5, -14.1), (10.8, -11.9), (1.1, 10.9),
       (-5.3, 8.1), (-11.6, 5.5)]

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


def darkwin(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="FrameDark", trim="Stone",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


def shopfront(w_, door_s=None, door_w=1.0):
    w_.rect("FasciaBlue", 0.03, w_.len - 0.03, 2.75, 3.45, 0, 0.11)
    w_.rect("FrameDark", 0.03, w_.len - 0.03, 2.67, 2.75, 0, 0.09)
    w_.rect("GlassLite", 0.16, w_.len - 0.16, 0.25, 2.67, 0, 0.07)
    n = max(2, int(w_.len / 1.5))
    for k in range(n + 1):
        ms = 0.16 + (w_.len - 0.32) * k / n
        if 0.04 < ms < w_.len - 0.04:
            w_.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.67, 0.07, 0.12)
    if door_s is not None:
        w_.rect("DoorDark", door_s, door_s + door_w, 0.05, 2.55, 0.09, 0.14)
        w_.rect("GlassLite", door_s + 0.12, door_s + door_w - 0.12, 0.95, 2.40,
                0.14, 0.15)
        w_.rect("FrameDark", door_s + door_w / 2 - 0.03, door_s + door_w / 2 + 0.03,
                0.05, 2.55, 0.14, 0.16)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 8.75)
m.prism("BrickDark", m.inset(RAW, -0.16), 8.70, 9.08)
m.prism("Slate", m.inset(RAW, 0.70), 9.08, 9.28)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ street frontage
w_west_bay = edge_wall(0)      # 8.0 m, set back
shopfront(w_west_bay, 5.3, 1.6)
w_east_bay = edge_wall(2)      # 5.7 m, projecting
shopfront(w_east_bay, 2.05, 1.6)
edge_wall(1).rect("FasciaBlue", 0.0, edge_wall(1).len, 2.75, 3.45, 0, 0.11)

for w_ in (w_west_bay, w_east_bay):
    n = max(2, int(round(w_.len / 2.6)))
    for k in range(n):
        s = w_.len * (k + 0.5) / n
        sash(w_, s, 1.45, 4.20, 5.85)
        sash(w_, s, 1.35, 6.55, 8.10)

# ------------------------------------------------------------------ west flank of the tail
w_side_w = edge_wall(6)
for s in (2.6, 7.4):
    sash(w_side_w, s, 1.20, 4.20, 5.85)
    sash(w_side_w, s, 1.15, 6.55, 8.10)
darkwin(w_side_w, 5.2, 1.20, 1.15, 2.55)
w_side_w.rect("DoorDark", 1.3, 2.3, 0.05, 2.45, 0.05, 0.12)

# ------------------------------------------------------------------ return and east flank
w_ret = edge_wall(1)           # 14.6 m return of the projecting bay
for s in (4.2, 8.0, 11.8):
    sash(w_ret, s, 1.30, 4.20, 5.85)
    sash(w_ret, s, 1.25, 6.55, 8.10)
darkwin(w_ret, 4.2, 1.30, 1.15, 2.55)
darkwin(w_ret, 11.8, 1.30, 1.15, 2.55)
w_ret.rect("DoorDark", 7.4, 8.4, 0.05, 2.45, 0.05, 0.12)

w_east = edge_wall(3)          # 24.8 m east flank
for s in (3.8, 8.2, 12.6, 17.0, 21.4):
    sash(w_east, s, 1.40, 4.20, 5.85)
    sash(w_east, s, 1.30, 6.55, 8.10)
for s in (5.5, 12.6, 19.5):
    darkwin(w_east, s, 1.40, 1.15, 2.55)

# ------------------------------------------------------------------ rear walls
w_rear_a = edge_wall(4)
for s in (2.1, 5.1):
    sash(w_rear_a, s, 1.15, 4.20, 5.85)
    sash(w_rear_a, s, 1.10, 6.55, 8.10)
    darkwin(w_rear_a, s, 1.10, 1.15, 2.55)
w_rear_b = edge_wall(5)
for s in (1.9, 4.9):
    sash(w_rear_b, s, 1.15, 4.20, 5.85)
    sash(w_rear_b, s, 1.10, 6.55, 8.10)
    darkwin(w_rear_b, s, 1.10, 1.15, 2.55)

m.finish("Halifax", "HX_", ANCHOR)
