"""The Gardeners Arms, Hart Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
pub frontage faces south-west and south-east onto Hart Street, with a chamfered
corner bar bay at the junction.

Reference: a 2017 photograph of the pub front on the Girl Meets Pint blog (not
redistributed here; no photo credit is registered) shows a red-brick corner pub:
stone sash windows and a white dentil cornice on the upper floor, a white-rendered
ground floor with black pilasters, a black fascia reading "THE GARDENERS ARMS",
tall windows with blinds, a projecting chamfered corner bay, a slate pitched roof
and a brick chimney. See gardeners-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619170, 0.299203)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "StoneDark":  ((0.42, 0.40, 0.34), .90, 0),
    "Render":     ((0.78, 0.76, 0.72), .90, 0),
    "Black":      ((0.030, 0.030, 0.035), .60, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.350, 0.430, 0.420), .35, 0),
    "Curtain":    ((0.080, 0.200, 0.200), .60, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "Gold":       ((0.58, 0.42, 0.10), .40, 0.60),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "FlowerBox":  ((0.070, 0.160, 0.045), .90, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
}

RAW = [(-7.7, 8.3), (-4.9, -0.8), (-3.1, -0.3), (1.0, -14.0), (6.4, -12.5),
       (2.2, 1.2), (5.2, 2.1), (2.4, 11.3), (-3.2, 9.6)]

m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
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


def sash(wall, s, w, z0, z1, cols=2, rows=3, flower=False):
    """Stone-surround sash window; flower adds a window box below the sill."""
    wall.rect("Stone", s - w / 2 - 0.16, s - w / 2, z0 - 0.06, z1 + 0.12, 0, 0.09)
    wall.rect("Stone", s + w / 2, s + w / 2 + 0.16, z0 - 0.06, z1 + 0.12, 0, 0.09)
    wall.rect("Stone", s - w / 2 - 0.16, s + w / 2 + 0.16, z1 + 0.12, z1 + 0.26, 0, 0.09)
    wall.rect("Stone", s - w / 2 - 0.22, s + w / 2 + 0.22, z0 - 0.20, z0 - 0.06, 0, 0.16)
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.08, sill=False)
    if flower:
        wall.rect("FlowerBox", s - w / 2 - 0.10, s + w / 2 + 0.10, z0 - 0.52, z0 - 0.20, 0.02, 0.30)
        wall.rect("Leaf", s - w / 2 - 0.06, s + w / 2 + 0.06, z0 - 0.28, z0 - 0.14, 0.05, 0.32)


LETTERS = {
    "T": [(0, 1, .84, 1), (.42, .58, 0, .84)],
    "H": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .53, .42, .58)],
    "E": [(0, .15, 0, 1), (.15, .64, .84, 1), (.15, .56, .42, .58), (.15, .64, 0, .16)],
    "G": [(0, .22, 0, 1), (.78, 1, .82, 1), (.22, 1, .42, .58), (.22, .78, 0, .18),
          (.55, .78, .42, .58), (.78, 1, 0, .42)],
    "A": [(0, .16, 0, .7), (.84, 1, 0, .7), (.28, .72, .68, 1), (.16, .84, .28, .42)],
    "R": [(0, .15, 0, 1), (.15, .58, .84, 1), (.15, .56, .42, .58), (.53, .68, .58, .84),
          (.42, .58, 0, .42)],
    "D": [(0, .15, 0, 1), (.15, .52, .84, 1), (.15, .52, 0, .16), (.50, .68, .16, .84)],
    "N": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .36, .40, .80), (.32, .53, .20, .60)],
    "S": [(0, 1, .84, 1), (0, .18, .42, 1), (0, 1, .42, .58), (.82, 1, 0, .58), (0, 1, 0, .16)],
    "M": [(0, .16, 0, 1), (.84, 1, 0, 1), (.16, .42, .45, 1), (.58, .84, .45, 1)],
}
LWIDE = {"T": 1.0, "H": 0.68, "E": 0.64, "G": 0.85, "A": 0.78, "R": 0.68, "D": 0.68,
         "N": 0.68, "S": 1.0, "M": 1.0}


def text_width(text, h, gap=0.08, space=0.36):
    w = 0.0
    for ch in text:
        w += space * h if ch == " " else LWIDE[ch] * h + gap
    return w - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1):
    s = s0
    for ch in text:
        if ch == " ":
            s += 0.36 * h
            continue
        w = LWIDE[ch] * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + 0.08
    return s


# ------------------------------------------------------------------ main mass and stepped slate roof
m.prism("Grass", RAW, 0.0, 0.05)
m.prism("Brick", RAW, 0.0, 6.40)
m.prism("Slate", m.inset(RAW, -0.30), 6.35, 6.90)
m.prism("Slate", m.inset(RAW, 1.60), 6.90, 7.90)
m.prism("Slate", m.inset(RAW, 3.20), 7.90, 8.90)
m.box("Brick", 1.90, 3.10, -7.20, -6.00, 8.10, 10.60)
m.box("Stone", 1.80, 3.20, -7.30, -5.90, 10.35, 10.62)
m.prism("BrickDark", m.ngon(8, 0.16, 2.50, -6.60, 0), 10.62, 11.25)


# ------------------------------------------------------------------ pub frontage (south-west and south-east)
def pubwin(wall, s, w, z0, z1):
    wall.window(s, w, z0, z1, glass="Curtain", frame="White", trim="White", cols=3,
                rows=2, t=0.07, depth=0.09, sill=True)


e2 = edge_wall(2)
e2.rect("Render", 0.0, e2.len, 0.0, 3.10, 0, 0.06)
e2.rect("Black", 0.0, e2.len, 3.10, 3.55, 0, 0.14)
for s in (0.8, 4.8, 8.3, 11.8, 13.9):
    e2.rect("Black", s - 0.17, s + 0.17, 0.0, 3.55, 0.06, 0.16)
for s in (2.8, 6.5, 10.1):
    pubwin(e2, s, 1.5, 1.05, 2.95)
e2.rect("DoorDark", 12.55, 13.65, 0.15, 2.95, 0.06, 0.11)
e2.rect("Silver", 13.05, 13.11, 1.20, 1.75, 0.11, 0.16)
e2.rect("Stone", 0.0, e2.len, 5.95, 6.30, 0, 0.12)
su = 0.3
while su < e2.len - 0.3:
    e2.rect("StoneDark", su, su + 0.24, 5.68, 5.95, 0, 0.16)
    su += 0.48
for s in (2.5, 6.0, 9.5, 13.0):
    sash(e2, s, 1.25, 4.30, 6.05, flower=(s in (6.0, 9.5)))

e3 = edge_wall(3)
e3.rect("Render", 0.0, e3.len, 0.0, 3.10, 0, 0.06)
e3.rect("Black", 0.0, e3.len, 3.10, 3.55, 0, 0.14)
tw = text_width("THE GARDENERS ARMS", 0.34)
wall_text(e3, "THE GARDENERS ARMS", e3.len / 2 - tw / 2, 3.18, 0.34, "Gold", 0.14, 0.19)
for s in (1.5, 3.3, 5.1):
    pubwin(e3, s, 1.35, 1.05, 2.95)
e3.rect("Black", 0.15, 0.49, 0.0, 3.55, 0.06, 0.16)
e3.rect("Black", e3.len - 0.49, e3.len - 0.15, 0.0, 3.55, 0.06, 0.16)
e3.rect("Stone", 0.0, e3.len, 5.95, 6.30, 0, 0.12)
su = 0.3
while su < e3.len - 0.3:
    e3.rect("StoneDark", su, su + 0.24, 5.68, 5.95, 0, 0.16)
    su += 0.48
for s in (1.8, 4.8):
    sash(e3, s, 1.25, 4.30, 6.05, flower=True)
e3.rect("BrickDark", 0.35, 0.49, 0.0, 6.40, 0.02, 0.14)

# chamfered corner bay at the south corner (point 3)
BA = (0.71, -13.04)
BB = (1.96, -13.73)
BC = (0.44, -15.01)
BP = (1.0, -14.0)
m.prism("Render", [BA, BC, BB, BP], 0.0, 3.10)
m.prism("Slate", [BA, BC, BB, BP], 3.10, 3.32)
for bx, by in (BA, BC, BB):
    m.box("Black", bx - 0.17, bx + 0.17, by - 0.17, by + 0.17, 0.0, 3.55)
bw1 = m.wall(BA, BC)
bw1.rect("Black", 0.0, bw1.len, 3.10, 3.55, 0, 0.10)
pubwin(bw1, bw1.len / 2, 1.35, 1.05, 2.95)
bw2 = m.wall(BC, BB)
bw2.rect("Black", 0.0, bw2.len, 3.10, 3.55, 0, 0.10)
pubwin(bw2, bw2.len / 2, 1.35, 1.05, 2.95)

# ------------------------------------------------------------------ other elevations
for ei, ss in ((4, (3.0, 7.0, 11.0)), (6, (3.0, 7.0)), (0, (4.0, 9.0))):
    w_ = edge_wall(ei)
    w_.rect("Stone", 0.0, w_.len, 5.95, 6.30, 0, 0.12)
    for s in ss:
        if s < w_.len - 1.0:
            sash(w_, s, 1.25, 4.30, 6.05)
            sash(w_, s, 1.15, 1.20, 2.90)

m.finish("TheGardenersArms", "GA_", ANCHOR)
