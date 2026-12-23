"""Nando's, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
restaurant frontage faces west/south-west to the High Street junction.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from the High Street) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
restaurant with a black shopfront, striped awning and dark fascia at ground
level, and a colourful geometric patterned cladding panel with small windows on
the upper west gable, under a pitched roof. See nandos-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619971, 0.299883)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "FasciaBlk":  ((0.030, 0.032, 0.036), .50, 0.20),
    "AwningGrn":  ((0.080, 0.200, 0.140), .80, 0),
    "RedPanel":   ((0.450, 0.050, 0.040), .55, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "PatGreen":   ((0.090, 0.320, 0.190), .70, 0),
    "PatRed":     ((0.480, 0.120, 0.080), .70, 0),
    "PatCream":   ((0.710, 0.650, 0.540), .70, 0),
    "PatDark":   ((0.120, 0.130, 0.130), .70, 0),
    "FrameDark":  ((0.050, 0.055, 0.060), .45, 0.40),
}

RAW = [(7.9, -11.3), (4.5, -0.8), (2.0, 11.9), (-7.3, 10.9), (-7.0, 7.3),
       (-4.8, 4.0), (-7.7, 1.5), (-3.6, -4.0), (-2.7, -3.5), (0.6, -13.4)]  # CCW

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(w_, s, wd, z0, z1, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="White",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 6.90)
m.prism("Slate", m.inset(RAW, -0.25), 6.85, 7.60)
m.prism("Slate", m.inset(RAW, 1.60), 7.60, 8.30)
m.prism("Slate", m.inset(RAW, 3.00), 8.30, 8.80)
for ei in range(len(RAW)):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)

PAT = ["PatGreen", "PatCream", "PatRed", "PatDark", "PatCream", "PatGreen", "PatDark"]


def frontage(ei, door_s):
    """Black shopfront + patterned cladding for one west-facing edge."""
    w_ = edge_wall(ei)
    w_.rect("FasciaBlk", 0.15, w_.len - 0.15, 2.80, 3.45, 0, 0.10)
    w_.rect("RedPanel", w_.len - 2.6, w_.len - 0.5, 2.92, 3.33, 0.10, 0.13)
    w_.rect("GlassLite", 0.3, w_.len - 0.3, 0.25, 2.70, 0, 0.07)
    n = max(3, int(w_.len / 1.7))
    for k in range(n + 1):
        ms = 0.3 + (w_.len - 0.6) * k / n
        if ms < w_.len - 0.35:
            w_.rect("FrameDark", ms - 0.05, ms + 0.05, 0.25, 2.70, 0.07, 0.12)
    w_.rect("DoorDark", door_s, door_s + 1.15, 0.05, 2.50, 0.09, 0.14)
    # striped awning slab
    a = w_.p(0.25, 2.82, 0.04)
    b = w_.p(w_.len - 0.25, 2.82, 0.04)
    c = w_.p(w_.len - 0.25, 2.50, 1.0)
    d = w_.p(0.25, 2.50, 1.0)
    m.solid("AwningGrn", [a, b, c, d], [(0, 1, 2, 3)])
    # patterned upper cladding strips
    seg = (w_.len - 0.4) / 7
    for k in range(7):
        s0 = 0.2 + seg * k
        w_.rect(PAT[k % len(PAT)], s0, s0 + seg - 0.07, 3.85, 6.55, 0, 0.05)
    w_.rect("Glass", w_.len * 0.68, w_.len * 0.68 + 1.0, 4.60, 5.80, 0.05, 0.09)


frontage(6, 3.4)
frontage(5, 1.2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((2, (3.0, 8.0)), (1, (6.0, 12.0)), (9, (3.0,))):
    w_ = edge_wall(ei)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.1, 4.10, 5.40)
            sash(w_, s, 1.1, 1.15, 2.60, rows=2)

m.finish("Nandos", "ND_", ANCHOR)
