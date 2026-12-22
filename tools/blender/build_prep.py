"""Brentwood Preparatory School, Middleton Hall Lane, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline (OSM way 199011569, the school building footprint).
Origin = footprint centre at ground level. The main frontage faces west to
Middleton Hall Lane.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from Middleton Hall Lane) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
red-brick school: a three-storey southern block with stone quoins, a cornice and
parapet, white sash windows and a cream-painted ground-floor bay; and a lower
northern range with steep slate gables, stone-coped brickwork and tall chimneys.
See prep-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.622830, 0.311942)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "Cream":      ((0.62, 0.56, 0.44), .80, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "CladDark":   ((0.150, 0.160, 0.175), .60, 0.20),
}

RAW = [(-20.1, 16.2), (-19.0, -10.4), (-17.3, -10.3), (-4.4, -9.7), (-3.9, -21.6),
       (22.3, -20.3), (21.2, 3.1), (8.6, 2.4), (7.6, 21.8), (-20.7, 20.7),
       (-21.6, 20.6), (-21.5, 16.1)]  # counter-clockwise order
NORTH = [(-20.1, 16.2), (-19.0, -10.4), (-17.3, -10.3), (-4.4, -9.7), (8.6, 2.4),
         (7.6, 21.8), (-20.7, 20.7), (-21.6, 20.6), (-21.5, 16.1)]
SOUTH = [(-19.52, 2.25), (8.6, 2.4), (21.2, 3.1), (22.3, -20.3), (-3.9, -21.6),
         (-4.4, -9.7), (-17.3, -10.3), (-19.0, -10.4)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0, z1, cols=2, rows=3):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


# ------------------------------------------------------------------ masses and roofs
m.prism("Brick", RAW, 0.0, 7.00)
m.prism("Brick", SOUTH, 7.00, 9.30)                       # southern block upper storey
# northern range roofs (plain rectangles; the concave NORTH outline insets badly)
NA = [(-20.9, -9.8), (2.0, -9.8), (2.0, 21.0), (-20.9, 21.0)]
NB = [(2.0, 4.0), (7.8, 4.0), (7.8, 21.0), (2.0, 21.0)]
for rp in (NA, NB):
    m.prism("Slate", m.inset(rp, 0.55), 6.95, 7.80)
    m.prism("Slate", m.inset(rp, 1.80), 7.80, 8.60)
    m.prism("Slate", m.inset(rp, 3.40), 8.60, 9.20)
# roofs behind the parapet (plain rectangles; the concave SOUTH outline insets badly)
ROOFE = [(9.0, -19.5), (20.8, -19.5), (20.8, -0.5), (9.0, 0.5)]
m.prism("Slate", ROOFE, 9.45, 9.90)
m.prism("Slate", m.inset(ROOFE, 1.8), 9.90, 10.12)
ROOFM = [(-4.2, -20.9), (8.8, -20.9), (8.8, 1.8), (-4.2, 1.8)]
ROOFN = [(-18.2, -8.2), (-4.2, -8.6), (-4.2, 1.9), (-18.2, 1.9)]
m.prism("Slate", ROOFM, 9.45, 9.90)
m.prism("Slate", m.inset(ROOFM, 1.8), 9.90, 10.12)
m.prism("Slate", ROOFN, 9.45, 9.90)
for cx, cy, z0, z1 in ((-16.0, 18.0, 8.4, 10.7), (0.0, 16.0, 8.4, 10.4),
                       (-2.0, -14.0, 9.6, 11.5), (13.0, -12.0, 9.6, 11.3)):
    m.box("Brick", cx - 0.8, cx + 0.8, cy - 0.5, cy + 0.5, z0, z1)
    m.box("Stone", cx - 0.9, cx + 0.9, cy - 0.6, cy + 0.6, z1, z1 + 0.18)
    for px in (-0.45, 0.0, 0.45):
        m.box("BrickDark", cx + px - 0.11, cx + px + 0.11, cy - 0.18, cy + 0.18,
              z1 + 0.18, z1 + 0.62)

# ------------------------------------------------------------------ cream bay on the west frontage
m.box("Cream", -22.3, -19.5, -5.8, 0.2, 0.0, 3.35)
m.box("CladDark", -22.7, -19.3, -6.2, 0.6, 3.35, 3.62)
bw = m.wall((-22.3, 0.2), (-22.3, -5.8))
bw.rect("White", 0.25, 5.75, 0.35, 3.05, 0, 0.08)
bw.rect("Glass", 0.40, 5.60, 0.50, 2.90, 0.08, 0.12)
for ms in (1.75, 3.40, 5.05):
    bw.rect("White", ms - 0.05, ms + 0.05, 0.50, 2.90, 0.12, 0.16)
bw.rect("White", 0.40, 5.60, 1.62, 1.74, 0.12, 0.16)
for a, b in (((-22.3, -5.8), (-19.5, -5.8)), ((-19.5, 0.2), (-22.3, 0.2))):
    sw_ = m.wall(a, b)
    sw_.rect("White", 0.7, 2.1, 0.55, 2.85, 0, 0.08)
    sw_.rect("Glass", 0.82, 1.98, 0.70, 2.70, 0.08, 0.12)

# ------------------------------------------------------------------ west frontage (edge 0)
wf = edge_wall(0)
wf.rect("BrickDark", 0.0, wf.len, 0.0, 0.70, 0, 0.05)
wf.rect("White", 0.0, wf.len, 6.55, 6.85, 0, 0.10)            # cornice band
wf.rect("White", 14.0, wf.len, 8.95, 9.25, 0, 0.10)           # southern block cornice
for qs in (0.28, wf.len - 0.28):                               # stone quoins
    wf.rect("Stone", qs - 0.28, qs + 0.28, 0.0, 7.00, 0, 0.07)
wf.rect("Stone", wf.len - 0.56, wf.len, 7.00, 9.30, 0, 0.07)
for gs, ga in ((0.8, 6.3), (7.8, 13.3)):                       # northern range gables
    gc = (gs + ga) / 2
    wf.poly("Brick", [(gs, 6.95), (ga, 6.95), (gc, 9.35)], 0, 0.22)
for s in (3.0, 6.5, 10.0, 13.5, 24.5):
    sash(wf, s, 1.15, 1.30, 3.10)
for s in (3.0, 6.5, 10.0, 13.5, 17.0, 20.5, 24.0):
    sash(wf, s, 1.15, 4.30, 5.90)
for s in (16.5, 19.5, 22.5, 25.3):
    sash(wf, s, 1.0, 7.40, 8.70, rows=2)

# ------------------------------------------------------------------ other elevations
plan = {
    10: [(2.2, 4.30, 5.90)],
    8: [(4.0, 4.30, 5.90), (10.0, 4.30, 5.90), (16.0, 4.30, 5.90), (22.0, 4.30, 5.90),
        (7.0, 1.30, 3.10), (19.0, 1.30, 3.10)],
    7: [(4.0, 4.30, 5.90), (10.0, 4.30, 5.90), (16.0, 4.30, 5.90)],
    2: [(3.0, 4.30, 5.90), (8.0, 4.30, 5.90)],
    6: [(3.0, 4.30, 5.90), (8.0, 4.30, 5.90), (5.5, 7.40, 8.70)],
    5: [(4.0, 1.30, 3.10), (10.0, 1.30, 3.10), (16.0, 1.30, 3.10), (21.0, 1.30, 3.10),
        (4.0, 4.30, 5.90), (10.0, 4.30, 5.90), (16.0, 4.30, 5.90), (21.0, 4.30, 5.90),
        (7.0, 7.40, 8.70), (13.0, 7.40, 8.70), (19.0, 7.40, 8.70)],
    4: [(5.0, 1.30, 3.10), (11.0, 1.30, 3.10), (17.0, 1.30, 3.10), (23.0, 1.30, 3.10),
        (5.0, 4.30, 5.90), (11.0, 4.30, 5.90), (17.0, 4.30, 5.90), (23.0, 4.30, 5.90),
        (8.0, 7.40, 8.70), (14.0, 7.40, 8.70), (20.0, 7.40, 8.70)],
    3: [(3.0, 1.30, 3.10), (6.5, 1.30, 3.10), (10.0, 1.30, 3.10),
        (4.7, 4.30, 5.90), (8.7, 4.30, 5.90)],
}
for ei, wins in plan.items():
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.70, 0, 0.05)
    for s, z0, z1 in wins:
        if s < w_.len - 0.8:
            sash(w_, s, 1.1, z0, z1, rows=2 if z1 - z0 < 1.5 else 3)

m.finish("BrentwoodPrepSchool", "PS_", ANCHOR)
