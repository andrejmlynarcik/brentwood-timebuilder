"""St Helen's Catholic Junior School, Sawyers Hall Lane, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the school building outline (OSM way 169276108) added to the game data as a
new civic plot. Origin = footprint centre at ground level. The entrance faces
south-west to Sawyers Hall Lane.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from Sawyers Hall Lane) used as a modelling
reference only and not redistributed; no photo credit is registered. It shows a
low-rise red-brick school campus behind the lane gates: single-storey teaching
blocks with dark pitched roofs and rows of white windows, and a gabled entrance
building with a yellow sign panel. See sthelens-sources.md.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "public", "data", "brentwood.json")
NAME = "St Helen's Catholic Junior School"
plots = json.load(open(DATA, encoding="utf-8"))["plots"]
P = next(p for p in plots if p.get("n") == NAME)
ANCHOR = (P["c"][1], P["c"][0])  # lat, lon
lat0, lon0 = P["c"][1], P["c"][0]
kx = 111320 * math.cos(math.radians(lat0))
ky = 110540
RAW = [((x - lon0) * kx, (y - lat0) * ky) for x, y in P["g"]]
if RAW[0] == RAW[-1]:
    RAW = RAW[:-1]
_sarea = 0.5 * sum(RAW[i][0] * RAW[(i + 1) % len(RAW)][1] -
                   RAW[(i + 1) % len(RAW)][0] * RAW[i][1] for i in range(len(RAW)))
if _sarea < 0:
    RAW = RAW[::-1]

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "Cream":      ((0.62, 0.56, 0.44), .80, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "GoldPanel":  ((0.55, 0.38, 0.06), .55, 0.10),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Concrete":   ((0.330, 0.320, 0.300), .95, 0),
}

m = Model(MATS)


def shrink(poly, f):
    cx = sum(q[0] for q in poly) / len(poly)
    cy = sum(q[1] for q in poly) / len(poly)
    return [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in poly]


# ------------------------------------------------------------------ main mass and roofs
m.prism("Concrete", m.inset(RAW, -1.2), 0.0, 0.05)
m.prism("Brick", RAW, 0.0, 3.40)
m.prism("Slate", m.inset(RAW, -0.25), 3.35, 4.15)
m.prism("Slate", shrink(RAW, 0.82), 4.15, 4.95)
m.prism("Slate", shrink(RAW, 0.62), 4.95, 5.55)
for bx, by in ((-18.0, 6.0), (10.0, -8.0), (20.0, 10.0)):
    m.box("Brick", bx - 0.7, bx + 0.7, by - 0.45, by + 0.45, 4.6, 6.3)
    m.box("Stone", bx - 0.8, bx + 0.8, by - 0.55, by + 0.55, 6.3, 6.48)


def sash(w_, s, wd, z0=1.05, z1=2.45, rows=2):
    w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="White",
              cols=2, rows=rows, t=0.06, depth=0.08, sill=True)


# entrance edge: the edge whose midpoint is nearest the lane viewpoint
lane_pt = ((0.303311 - lon0) * kx, (51.628154 - lat0) * ky)
fe, bestd = 0, 1e18
for i in range(len(RAW)):
    ax, ay = RAW[i]
    bx, by = RAW[(i + 1) % len(RAW)]
    mx, my = (ax + bx) / 2, (ay + by) / 2
    dd = math.hypot(mx - lane_pt[0], my - lane_pt[1])
    if dd < bestd:
        fe, bestd = i, dd

for i in range(len(RAW)):
    w_ = m.wall(RAW[i], RAW[(i + 1) % len(RAW)])
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.40, 0, 0.05)
    if i == fe:
        continue
    s = 2.2
    while s < w_.len - 1.4:
        sash(w_, s, 1.5)
        s += 3.4

fw = m.wall(RAW[fe], RAW[(fe + 1) % len(RAW)])
fw.rect("DoorDark", fw.len / 2 - 0.9, fw.len / 2 + 0.9, 0.05, 2.40, 0, 0.09)
fw.rect("Cream", fw.len / 2 - 2.6, fw.len / 2 + 2.6, 2.50, 3.30, 0, 0.07)
fw.rect("GoldPanel", fw.len / 2 - 2.3, fw.len / 2 + 2.3, 2.62, 3.18, 0.07, 0.11)
for sf in (0.18, 0.82):
    if 1.6 < fw.len * sf < fw.len - 1.6:
        sash(fw, fw.len * sf, 1.6)

m.finish("StHelensJuniorSchool", "SH_", ANCHOR)
