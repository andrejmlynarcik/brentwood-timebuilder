"""Santander, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
bank frontage wraps the south-east corner facing the High Street junction.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
bank with a white fascia and glazed frontage, red ATM machines either side of
the doors, and a brick building above with a white band, oriel bay windows and
sash windows under a parapet. See santander-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619758, 0.300592)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.700, 0.650, 0.550), .85, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "RedPanel":   ((0.500, 0.050, 0.040), .55, 0),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-10.5, 8.0), (-2.9, -12.5), (10.6, -7.4), (3.0, 12.3), (-7.5, 8.8)]  # CCW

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
m.prism("Brick", RAW, 0.0, 8.60)
m.prism("BrickDark", m.inset(RAW, -0.18), 8.55, 8.90)
m.prism("Slate", m.inset(RAW, 1.00), 8.90, 9.10)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 3.55, 3.80, 0, 0.06)  # pale band over ground floor

# ------------------------------------------------------------------ bank frontage (edges 2 and 1)
fw = edge_wall(2)
fw.rect("White", 0.3, fw.len - 0.3, 0.15, 3.45, 0, 0.08)
fw.rect("RedPanel", 1.2, 4.4, 2.95, 3.35, 0.08, 0.12)
fw.rect("GlassLite", 0.6, fw.len - 0.6, 0.25, 2.75, 0.08, 0.12)
for ms in (1.4, 4.2, 7.0, 9.8, 12.6, 15.4, 18.2):
    if ms < fw.len - 0.6:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.75, 0.12, 0.16)
fw.rect("DoorDark", fw.len / 2 - 0.9, fw.len / 2 + 0.9, 0.05, 2.60, 0.12, 0.18)
for s0 in (fw.len / 2 - 2.6, fw.len / 2 + 1.6):
    fw.rect("RedPanel", s0, s0 + 1.1, 0.55, 1.85, 0.12, 0.30)  # ATM machines
for s in (4.5, 8.0, 11.5, 15.0, 18.5):
    sash(fw, s, 1.2, 4.30, 5.70)
    sash(fw, s, 1.2, 6.40, 7.70, rows=2)
sw = edge_wall(1)
sw.rect("White", 0.3, sw.len - 0.3, 0.15, 3.45, 0, 0.08)
sw.rect("GlassLite", 0.5, sw.len - 0.5, 0.25, 2.70, 0.08, 0.12)
for s in (3.5, 7.0, 10.5):
    if s < sw.len - 0.8:
        sash(sw, s, 1.15, 4.30, 5.70)
        sash(sw, s, 1.15, 6.40, 7.70, rows=2)

# oriel bay windows on the upper frontage (projecting boxes along edge 2)
a2 = RAW[2]
b2 = RAW[3]
d2 = (b2[0] - a2[0], b2[1] - a2[1])
ln2 = math.hypot(*d2)
dx, dy = d2[0] / ln2, d2[1] / ln2
nx, ny = dy, -dx  # outward normal of edge 2
for sf in (0.16, 0.42):
    cx = a2[0] + d2[0] * sf + nx * 0.45
    cy = a2[1] + d2[1] * sf + ny * 0.45
    m.box("Brick", cx - 0.85, cx + 0.85, cy - 0.55, cy + 0.55, 3.90, 7.80)
    w_ = m.wall((cx - dx * 0.7 + nx * 0.55, cy - dy * 0.7 + ny * 0.55),
                (cx + dx * 0.7 + nx * 0.55, cy + dy * 0.7 + ny * 0.55))
    sash(w_, w_.len / 2, 1.15, 4.35, 5.60)
    sash(w_, w_.len / 2, 1.15, 6.35, 7.45, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((3, (3.0, 7.0)), (0, (6.0, 12.0))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.30, 5.70)
            sash(w_, s, 1.1, 1.15, 2.80, rows=2)

m.finish("Santander", "SA_", ANCHOR)
