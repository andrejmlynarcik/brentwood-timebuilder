"""The Square, High Street / Hart Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
frontage faces south-east onto the High Street.

Reference: a current Rightmove listing photograph of an apartment in the building
(rightmove.co.uk/properties/96483849) used as a modelling reference only and not
redistributed; no photo credit is registered. It shows a three-storey grey-brown
brick block with red brick window surrounds and gauged arches, white sash windows,
a brick cornice, and a dark restaurant shopfront with a plain fascia at street
level. See square-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.618929, 0.298303)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "GreyBrick":  ((0.280, 0.240, 0.200), .95, 0),
    "RedPanel":   ((0.350, 0.100, 0.060), .90, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "ShopDark":   ((0.160, 0.180, 0.200), .60, 0.10),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
}

RAW = [(-7.3, 17.8), (1.2, 20.1), (3.2, 12.6), (-3.7, 10.7), (-3.2, 8.8),
       (-1.5, 9.3), (0.4, 2.7), (2.4, 3.2), (4.1, -3.1), (9.5, -1.7),
       (12.8, -13.6), (-0.9, -17.4), (-4.1, -5.9), (-3.3, -5.6), (-4.9, 0.1),
       (-8.0, -0.8), (-11.7, 12.3), (-6.2, 13.8)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(b, a)


def sash(wall, s, w, z0, z1, cols=2, rows=3):
    """White sash with red brick surround and stone sill."""
    wall.rect("RedPanel", s - w / 2 - 0.18, s - w / 2, z0 - 0.06, z1 + 0.14, 0, 0.09)
    wall.rect("RedPanel", s + w / 2, s + w / 2 + 0.18, z0 - 0.06, z1 + 0.14, 0, 0.09)
    wall.rect("RedPanel", s - w / 2 - 0.18, s + w / 2 + 0.18, z1 + 0.14, z1 + 0.30, 0, 0.09)
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.08, sill=True)


# ------------------------------------------------------------------ main mass and roof
CCW = RAW[::-1]
m.prism("GreyBrick", CCW, 0.0, 9.60)
m.prism("RoofFlat", m.inset(CCW, -0.15), 9.60, 9.85)
m.ring("GreyBrick", CCW, -0.05, 0.38, 9.85, 10.35)
m.ring("Stone", CCW, -0.12, 0.30, 10.35, 10.45)
for bx, by, bw_, bd in ((2.0, 8.0, 3.5, 2.2), (-4.0, -2.0, 3.0, 2.0), (6.0, -8.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 9.85, 10.55)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 10.55, 10.63)
m.prism("CladRib", m.ngon(8, 0.20, 0.0, 0.0, 0), 9.85, 10.95)

# ------------------------------------------------------------------ High Street frontage (edges 9, 10)
for ei in (9, 10):
    w_ = edge_wall(ei)
    w_.rect("ShopDark", 0.0, w_.len, 0.0, 0.30, 0, 0.08)
    w_.rect("GlassLite", 0.0, w_.len, 0.30, 3.20, 0.04, 0.09)
    su = 1.2
    while su < w_.len - 0.5:
        w_.rect("ShopDark", su - 0.07, su + 0.07, 0.30, 3.20, 0.09, 0.15)
        su += 2.4
    # plain fascia band (tenant signage omitted)
    w_.rect("ShopDark", 0.0, w_.len, 3.20, 4.05, 0, 0.16)
    w_.rect("Stone", 0.0, w_.len, 6.15, 6.32, 0, 0.07)
    w_.rect("RedPanel", 0.0, w_.len, 8.95, 9.60, 0, 0.10)
    for s in (2.2, 5.2, 8.2, 11.2):
        if s < w_.len - 1.0:
            sash(w_, s, 1.35, 4.60, 6.05)
            sash(w_, s, 1.35, 7.00, 8.45)
f10 = edge_wall(10)
f10.rect("DoorDark", f10.len / 2 - 0.95, f10.len / 2 + 0.95, 0.15, 3.05, 0.09, 0.14)
f10.rect("Silver", f10.len / 2 - 0.08, f10.len / 2 - 0.02, 1.25, 1.85, 0.14, 0.19)
f10.rect("Silver", f10.len / 2 + 0.02, f10.len / 2 + 0.08, 1.25, 1.85, 0.14, 0.19)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((11, (3.0, 8.0)), (12, (3.0, 7.0)), (16, (4.0, 9.0)), (2, (3.0,))):
    w_ = edge_wall(ei)
    w_.rect("RedPanel", 0.0, w_.len, 8.95, 9.60, 0, 0.10)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.3, 4.60, 6.05)
            sash(w_, s, 1.3, 7.00, 8.45)
            sash(w_, s, 1.2, 1.20, 2.90, rows=2)

m.finish("TheSquare", "SQ_", ANCHOR)
