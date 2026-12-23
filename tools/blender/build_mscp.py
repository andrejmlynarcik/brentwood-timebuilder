"""Coptfold Road Multi-Storey Car Park, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline (OSM way 149534355). Origin = footprint centre at
ground level. The long open-deck elevations face west to Coptfold Road and east
toward the town centre; the vehicle entrance is at the southern end.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from Coptfold Road to the west) used as a
modelling reference only and not redistributed; no photo credit is registered.
It shows a four-deck red-brick car park: broad brick spandrel bands separated by
dark open-deck slots with pale concrete slab edges, a darker ground floor, and a
railing round the open top deck. See mscp-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.618528, 0.301666)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.280, 0.085, 0.050), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Concrete":   ((0.480, 0.460, 0.420), .90, 0),
    "SlotDark":   ((0.045, 0.045, 0.050), .95, 0),
    "Asphalt":    ((0.075, 0.075, 0.080), .95, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "RedPanel":   ((0.420, 0.045, 0.030), .55, 0),
}

RAW = [(-6.0, -32.2), (1.7, -29.3), (2.6, -31.6), (10.0, -29.6), (11.5, -33.5),
       (22.5, -29.5), (25.9, -28.3), (4.1, 35.8), (-25.8, 25.3)]  # counter-clockwise

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


# ------------------------------------------------------------------ main decks
m.prism("Brick", RAW, 0.0, 10.80)
m.prism("Asphalt", RAW, 10.80, 10.95)  # open top deck surface

SLOTS = [(2.55, 3.25), (5.65, 6.35), (8.75, 9.45)]
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.05)
    for z0, z1 in SLOTS:
        w_.rect("SlotDark", 0.0, w_.len, z0, z1, 0, 0.06)
        w_.rect("Concrete", 0.0, w_.len, z0 - 0.22, z0, 0, 0.09)
    w_.rect("SlotDark", 0.0, w_.len, 10.80, 11.32, 0, 0.05)   # top-deck railing band
    w_.rect("Concrete", 0.0, w_.len, 11.28, 11.36, 0.05, 0.09)

# ground-floor openings on the long west and east sides (edges 8 and 6)
for ei in (8, 6):
    w_ = edge_wall(ei)
    w_.rect("SlotDark", 1.0, w_.len - 1.0, 0.30, 2.45, 0, 0.05)
    for zs in (4.2,):
        w_.rect("Concrete", 1.0, w_.len - 1.0, zs, zs + 0.15, 0, 0.04)

# corner piers on the west elevation
wf = edge_wall(8)
for qs in (0.35, wf.len - 0.35):
    wf.rect("Concrete", qs - 0.35, qs + 0.35, 0.35, 10.80, 0, 0.08)

# vehicle entrance at the southern end (edge 4), with a plain barrier panel
se = edge_wall(4)
se.rect("SlotDark", 2.0, 9.0, 0.10, 2.60, 0, 0.06)
se.rect("RedPanel", 4.4, 6.0, 2.85, 3.35, 0, 0.08)
se.rect("White", 4.55, 5.85, 3.02, 3.18, 0.08, 0.10)

# stair/lift cores at the north corners
m.box("Brick", 1.2, 5.0, 31.5, 35.3, 0.0, 11.9)
m.box("Asphalt", 0.9, 5.3, 31.2, 35.6, 11.9, 12.08)
m.box("Brick", -27.5, -23.7, 22.8, 26.6, 0.0, 11.9)
m.box("Asphalt", -27.8, -23.4, 22.5, 26.9, 11.9, 12.08)
for cx, cy in ((3.1, 35.35), (-25.6, 26.65)):
    pass
nw = edge_wall(7)
nw.rect("SlotDark", 12.0, 13.2, 3.4, 10.6, 0, 0.06)
edge_wall(8).rect("SlotDark", 0.4, 1.6, 3.4, 10.6, 0.08, 0.14)

m.finish("CoptfoldRoadCarPark", "MSCP_", ANCHOR)
