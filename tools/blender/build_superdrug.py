"""Superdrug, 49 High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
shopfront faces south-east onto the High Street.

No freely licensed photograph of this store was found (Commons and Geograph were
searched in December 2026), so the storefront, signage and roofscape are estimated
in the manner of the McDonald's, Marks & Spencer and Boots models: a two-storey
brick unit with a flat roof and parapet, a glazed ground floor under a pink
"Superdrug" fascia, and ribbon windows above. See superdrug-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620773, 0.302799)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "PinkFascia": ((0.550, 0.020, 0.260), .50, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
}

RAW = [(17.7, -15.1), (0.8, 15.8), (-4.0, 14.0), (-10.9, 25.5), (-18.0, 23.9),
       (-11.7, 10.1), (-13.1, 9.4), (2.8, -23.0), (8.6, -20.6)]

m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0, z1, cols=2, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


LETTERS = {
    "S": [(0, 1, .84, 1), (0, .18, .42, 1), (0, 1, .42, .58), (.82, 1, 0, .58), (0, 1, 0, .16)],
    "u": [(0, .15, 0, .62), (.45, .60, 0, .62), (.15, .45, 0, .16)],
    "p": [(0, .16, -.30, .62), (.16, .52, .46, .62), (.16, .52, 0, .16), (.44, .52, 0, .16)],
    "e": [(0, .15, 0, .62), (.15, .55, .46, .62), (.15, .50, .24, .36)],
    "r": [(0, .15, 0, .62), (.15, .52, .46, .62)],
    "d": [(0, .15, 0, .62), (.15, .45, .46, .62), (.15, .45, 0, .16), (.45, .60, 0, 1)],
    "g": [(0, .15, .08, .62), (.45, .60, .08, .62), (.15, .45, .46, .62),
          (.15, .45, .08, .24), (.45, .60, -.30, .24)],
}
LWIDE = {"S": 1.0, "u": 0.60, "p": 0.52, "e": 0.55, "r": 0.52, "d": 0.60, "g": 0.60}


def text_width(text, h, gap=0.09):
    return sum(LWIDE[c] * h + gap for c in text) - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1):
    s = s0
    for ch in text:
        w = LWIDE[ch] * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + 0.09
    return s


# ------------------------------------------------------------------ main mass and roof
m.prism("Brick", RAW, 0.0, 7.00)
m.prism("RoofFlat", m.inset(RAW, -0.15), 7.00, 7.25)
m.ring("Brick", RAW, -0.05, 0.38, 7.25, 7.75)
m.ring("Stone", RAW, -0.12, 0.30, 7.75, 7.86)
for bx, by, bw_, bd in ((0.0, 2.0, 3.5, 2.2), (-6.0, -6.0, 3.0, 2.0), (5.0, 8.0, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 7.25, 7.95)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 7.95, 8.03)
m.prism("CladRib", m.ngon(8, 0.20, 2.0, -3.0, 0), 7.25, 8.15)

# ------------------------------------------------------------------ south-east frontage
for ei in (7, 8):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.06)
    w_.rect("GlassLite", 0.0, w_.len, 0.35, 3.50, 0, 0.06)
    su = 1.1
    while su < w_.len - 0.5:
        w_.rect("CladRib", su - 0.06, su + 0.06, 0.35, 3.50, 0.06, 0.11)
        su += 2.2
    w_.rect("PinkFascia", 0.0, w_.len, 3.50, 4.35, 0, 0.14)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
f7 = edge_wall(7)
tw = text_width("Superdrug", 0.58)
wall_text(f7, "Superdrug", f7.len / 2 - tw / 2, 3.66, 0.58, "White", 0.14, 0.19)
f7.rect("DoorDark", 2.6, 4.4, 0.15, 3.30, 0.06, 0.12)
f7.rect("Silver", 3.42, 3.48, 1.25, 1.90, 0.12, 0.17)
f7.rect("Silver", 3.58, 3.64, 1.25, 1.90, 0.12, 0.17)
for s in (1.4, 4.2, 7.0):
    if s < f7.len - 0.9:
        sash(f7, s, 1.7, 5.30, 6.70, cols=2, rows=2)
f8 = edge_wall(8)
for s in (1.8, 4.6, 7.4):
    if s < f8.len - 0.9:
        sash(f8, s, 1.7, 5.30, 6.70, cols=2, rows=2)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((0, (6.0, 14.0, 22.0, 30.0)), (6, (6.0, 14.0, 22.0, 30.0, 38.0))):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.80, 0, 0.05)
    w_.rect("Stone", 0.0, w_.len, 6.75, 7.00, 0, 0.10)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.4, 5.30, 6.70, cols=2, rows=2)
            sash(w_, s, 1.2, 1.30, 2.90, cols=2, rows=2)
for ei, s in ((3, 3.0), (4, 8.0)):
    w_ = edge_wall(ei)
    if s < w_.len - 1.0:
        sash(w_, s, 1.3, 5.30, 6.70, cols=2, rows=2)
        sash(w_, s, 1.1, 1.30, 2.90, cols=2, rows=2)

m.finish("SuperdrugBrentwood", "SD_", ANCHOR)
