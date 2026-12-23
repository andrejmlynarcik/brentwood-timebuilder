"""KFC, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
restaurant frontage faces south-south-east to the High Street, with a set-back
west bay and a projecting east entrance bay; the plot's east side is shared with
the next unit (plot 641).

Reference: current Google Street View imagery (©2026, accessed December 2026 via the
Street View thumbnail service, from the High Street) used as a modelling reference
only and not redistributed; no photo credit is registered. The north-side parade
at this point is red brick with tall white sash windows over dark-framed glazed
shopfronts (under scaffolding when captured, not modelled). The fascia is left
blank in KFC brand red. See kfc-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620854, 0.305013)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaRed":  ((0.600, 0.015, 0.030), .50, 0.05),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

# Plot 632, anticlockwise. Edges 0 and 2 face the High Street (0 is the set-back
# west bay, 2 the projecting east entrance bay); 1 is the south-west flank, 3 the
# east return, 4-6 the party wall shared with plot 641, 7/8 the rear and 9 the
# west flank facing the alley beside Halifax.
RAW = [(-3.8, -8.5), (3.1, -5.5), (7.1, -14.8), (10.7, -13.3), (9.3, -9.8),
       (3.7, 4.3), (5.2, 4.8), (2.7, 11.3), (-9.3, 7.3), (-10.5, 6.7)]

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


def fascia_band(w_, sl=0.03, sr=None):
    if sr is None:
        sr = w_.len - 0.03
    w_.rect("FasciaRed", sl, sr, 2.75, 3.45, 0, 0.11)
    w_.rect("FrameDark", sl, sr, 2.67, 2.75, 0, 0.09)


def shopfront(w_, door_s=None, door_w=1.0):
    fascia_band(w_)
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
w_west_bay = edge_wall(0)      # 7.5 m, set back
shopfront(w_west_bay)
w_east_bay = edge_wall(2)      # 3.9 m, projecting entrance bay
shopfront(w_east_bay, 1.35, 1.2)
w_east_ret = edge_wall(3)      # return of the projecting bay
fascia_band(w_east_ret, 0.0, w_east_ret.len)
w_east_ret.rect("GlassLite", 0.30, w_east_ret.len - 0.30, 0.25, 2.67, 0, 0.07)
w_east_ret.rect("FrameDark", w_east_ret.len * 0.5 - 0.05,
                w_east_ret.len * 0.5 + 0.05, 0.25, 2.67, 0.07, 0.12)

for w_, ss, wd in ((w_west_bay, (1.9, 5.6), 1.45),
                   (w_east_bay, (w_east_bay.len * 0.5,), 1.45)):
    for s in ss:
        sash(w_, s, wd, 4.20, 5.85)
        sash(w_, s, wd - 0.10, 6.55, 8.10)

# ------------------------------------------------------------------ south-west flank (to the alley)
w_sw = edge_wall(1)            # 10.1 m
for s in (2.0, 5.0, 8.0):
    sash(w_sw, s, 1.30, 4.20, 5.85)
    sash(w_sw, s, 1.25, 6.55, 8.10)
w_sw.rect("DoorDark", 1.2, 2.2, 0.05, 2.45, 0.05, 0.12)
darkwin(w_sw, 4.9, 1.40, 1.15, 2.55)
darkwin(w_sw, 8.0, 1.40, 1.15, 2.55)

# ------------------------------------------------------------------ west flank (to the alley beside Halifax)
w_west = edge_wall(9)          # 16.6 m
for s in (2.6, 6.2, 9.8, 13.4):
    sash(w_west, s, 1.35, 4.20, 5.85)
    sash(w_west, s, 1.30, 6.55, 8.10)
for s in (4.2, 10.8):
    darkwin(w_west, s, 1.40, 1.15, 2.66)
w_west.rect("DoorDark", 14.0, 15.0, 0.05, 2.45, 0.05, 0.12)

# ------------------------------------------------------------------ rear walls
w_rear = edge_wall(7)          # 12.6 m
for s in (2.5, 6.3, 10.1):
    sash(w_rear, s, 1.35, 4.20, 5.85)
    sash(w_rear, s, 1.30, 6.55, 8.10)
    darkwin(w_rear, s, 1.35, 1.15, 2.66)

m.finish("KFC", "KF_", ANCHOR)
