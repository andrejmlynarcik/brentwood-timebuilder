"""Caffe Nero, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
cafe is a corner unit: its white-painted shopfront with a navy fascia wraps the
High Street frontage (south-south-east) and the west return (south-west).

Reference: current Google Street View imagery (©2026, accessed December 2026 via the
Street View thumbnail service, from the High Street) used as a modelling reference
only and not redistributed; no photo credit is registered. The cafe occupies the
corner of a three-storey red-brick building: white-painted ground floor with
pilasters, cornice and a deep navy fascia over dark-framed glazing, and two upper
storeys of white sash windows in red brick. The fascia is left blank. See
caffenro-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620578, 0.303891)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.800, 0.790, 0.760), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaNavy": ((0.020, 0.032, 0.140), .45, 0.05),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

# Plot 1029, anticlockwise. Edge 0 is the High Street frontage (south-south-east);
# edge 3 is the west return facing the side lane (south-west), where the corner
# cafe frontage wraps round; 1 is the east flank and 2 the rear.
RAW = [(-0.9, -6.1), (5.3, -3.1), (0.9, 5.7), (-5.3, 2.8)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="Stone",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True,
              lintel="BrickDark")


def darkwin(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="FrameDark", trim="Stone",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


def cafe_front(w_, door_s=None, door_w=1.0):
    """White-painted cafe frontage: pilasters, cornice, navy fascia and glazing."""
    L = w_.len
    # white cornice band above the fascia and white base course
    w_.rect("White", 0.0, L, 3.45, 3.82, 0, 0.16)
    w_.rect("White", 0.0, L, 0.0, 0.24, 0, 0.09)
    # white corner pilasters
    for a, b in ((0.0, 0.42), (L - 0.42, L)):
        w_.rect("White", a, b, 0.0, 3.45, 0, 0.15)
    # navy fascia panel set between the pilasters with white edge trim
    w_.rect("White", 0.42, L - 0.42, 2.74, 3.45, 0, 0.085)
    w_.rect("FasciaNavy", 0.55, L - 0.55, 2.86, 3.42, 0.085, 0.13)
    # glazing between the pilasters
    w_.rect("GlassLite", 0.48, L - 0.48, 0.24, 2.72, 0, 0.065)
    n = max(2, int((L - 0.96) / 1.35))
    for k in range(n + 1):
        ms = 0.48 + (L - 0.96) * k / n
        if 0.06 < ms < L - 0.06:
            w_.rect("FrameDark", ms - 0.045, ms + 0.045, 0.24, 2.72, 0.065, 0.11)
    if door_s is not None:
        w_.rect("DoorDark", door_s, door_s + door_w, 0.03, 2.56, 0.07, 0.13)
        w_.rect("GlassLite", door_s + 0.12, door_s + door_w - 0.12, 0.92, 2.40,
                0.13, 0.145)
        w_.rect("FrameDark", door_s + door_w / 2 - 0.03, door_s + door_w / 2 + 0.03,
                0.03, 2.56, 0.13, 0.155)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 8.75)
m.prism("BrickDark", m.inset(RAW, -0.16), 8.70, 9.08)
m.prism("Slate", m.inset(RAW, 0.60), 9.08, 9.28)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

# ------------------------------------------------------------------ ground floor
w_front = edge_wall(0)         # 6.9 m High Street frontage
cafe_front(w_front, 4.35, 1.0)
w_west = edge_wall(3)          # 9.9 m corner return
cafe_front(w_west, w_west.len - 2.35, 1.0)

# upper storeys on the two cafe elevations
for s in (1.85, 5.0):
    sash(w_front, s, 1.30, 4.25, 5.88)
    sash(w_front, s, 1.30, 6.58, 8.10)
for s in (1.9, 4.95, 8.0):
    sash(w_west, s, 1.30, 4.25, 5.88)
    sash(w_west, s, 1.30, 6.58, 8.10)

# ------------------------------------------------------------------ east flank and rear
w_east = edge_wall(1)          # 9.8 m flank towards the alley beside The Bowl
for s in (1.9, 4.9, 7.9):
    sash(w_east, s, 1.30, 4.25, 5.88)
    sash(w_east, s, 1.30, 6.58, 8.10)
darkwin(w_east, 4.9, 1.30, 1.15, 2.62)

w_rear = edge_wall(2)          # 6.8 m rear
for s in (1.9, 4.9):
    sash(w_rear, s, 1.25, 4.25, 5.88)
    sash(w_rear, s, 1.25, 6.58, 8.10)
    darkwin(w_rear, s, 1.20, 1.15, 2.62)
w_rear.rect("DoorDark", 3.0, 3.9, 0.05, 2.45, 0.05, 0.11)

m.finish("CaffeNero", "CN_", ANCHOR)
