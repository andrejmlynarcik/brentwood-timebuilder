"""Papa John's, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront wraps the north-west corner facing the High Street.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
takeaway with a grey fascia and glazed shopfront at ground level in a
three-storey red-brick block: a long horizontal window band on the first floor
and a row of small square windows on the second. See papajohns-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619342, 0.298707)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "Fascia":     ((0.320, 0.330, 0.340), .55, 0.30),
    "RedPanel":   ((0.420, 0.045, 0.030), .55, 0),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
}

RAW = [(-6.1, 8.0), (0.6, -9.9), (5.9, -8.6), (-0.1, 10.2)]  # counter-clockwise

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def stripwin(w_, s0, s1, z0, z1):
    w_.rect("FrameDark", s0, s1, z0, z1, 0, 0.07)
    w_.rect("GlassLite", s0 + 0.09, s1 - 0.09, z0 + 0.09, z1 - 0.09, 0.07, 0.11)
    n = max(2, int((s1 - s0) / 1.5))
    for k in range(1, n):
        ms = s0 + (s1 - s0) * k / n
        w_.rect("FrameDark", ms - 0.04, ms + 0.04, z0 + 0.09, z1 - 0.09, 0.11, 0.14)


def sash(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="GlassLite", frame="White", trim="White",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 9.00)
m.prism("BrickDark", m.inset(RAW, -0.20), 8.95, 9.40)
m.prism("Slate", m.inset(RAW, 1.20), 9.40, 9.65)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.50, 0, 0.05)

# ------------------------------------------------------------------ north frontage (edge 3)
fw = edge_wall(3)
fw.rect("Fascia", 0.25, fw.len - 0.25, 3.00, 3.70, 0, 0.11)
fw.rect("RedPanel", 0.55, 3.3, 3.12, 3.58, 0.11, 0.14)
fw.rect("GlassLite", 0.4, fw.len - 0.4, 0.25, 2.90, 0, 0.07)
for ms in (0.4, 2.2, 4.0, 5.6):
    if ms < fw.len - 0.5:
        fw.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.90, 0.07, 0.12)
stripwin(fw, 0.5, fw.len - 0.5, 4.25, 5.45)
for s in (1.6, 3.4, 5.2):
    if s < fw.len - 0.6:
        sash(fw, s, 0.95, 6.45, 7.55, rows=2)

# ------------------------------------------------------------------ west return frontage (edge 0)
ww = edge_wall(0)
ww.rect("Fascia", 0.2, 7.2, 3.00, 3.70, 0, 0.11)
ww.rect("GlassLite", 0.4, 7.0, 0.25, 2.90, 0, 0.07)
for ms in (0.4, 2.4, 4.4, 6.4):
    ww.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.90, 0.07, 0.12)
ww.rect("DoorDark", 1.3, 2.4, 0.05, 2.55, 0.09, 0.14)
stripwin(ww, 0.6, 6.8, 4.25, 5.45)
for s in (2.2, 5.2, 8.2, 11.2, 14.2, 17.2):
    sash(ww, s, 0.95, 6.45, 7.55, rows=2)

# ------------------------------------------------------------------ east and south elevations
ew = edge_wall(2)
for s in (4.0, 9.0, 14.0):
    stripwin(ew, s - 1.0, s + 1.0, 4.25, 5.45)
    sash(ew, s, 0.95, 6.45, 7.55, rows=2)
    ew.rect("GlassLite", s - 0.7, s + 0.7, 1.10, 2.50, 0, 0.07)
sw = edge_wall(1)
sash(sw, 2.7, 0.95, 6.45, 7.55, rows=2)
sw.rect("GlassLite", 1.8, 3.6, 1.10, 2.50, 0, 0.07)

m.finish("PapaJohns", "PJ_", ANCHOR)
