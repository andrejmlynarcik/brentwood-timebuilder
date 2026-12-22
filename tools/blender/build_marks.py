"""Marks & Spencer, 43-45 High Street, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the High Street frontage
(from the north-west corner) and v back into the plot toward the north-east, then
rotated onto the game's OSM plot outline. Origin = footprint centre at ground level.

No freely licensed photograph of this store was found (Commons and Geograph were
searched in December 2026), so the storefront, signage and roofscape are estimated
in the manner of the gatehouse-free McDonald's model: a two-storey brick department
store with a glazed ground floor, a dark green "MARKS & SPENCER" fascia, ribbon
windows above, an entrance canopy, and a pitched slate roof. See
marksandspencer-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620972, 0.303360)  # lat, lon of the footprint centre
A = (-22.67, 13.49)             # north-west corner of the plot, metres from origin
UX, UY = 0.470315, -0.882499    # unit vector along the frontage (SSE)

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "SignGreen":  ((0.020, 0.130, 0.075), .50, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Path":       ((0.350, 0.330, 0.300), .95, 0),
}

m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def sash(wall, s, w, z0, z1, cols=2, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


LETTERS = {
    "M": [(0, .16, 0, 1), (.84, 1, 0, 1), (.16, .42, .45, 1), (.58, .84, .45, 1)],
    "A": [(0, .16, 0, .7), (.84, 1, 0, .7), (.28, .72, .68, 1), (.16, .84, .28, .42)],
    "R": [(0, .15, 0, 1), (.15, .58, .84, 1), (.15, .56, .42, .58), (.53, .68, .58, .84),
          (.42, .58, 0, .42)],
    "K": [(0, .15, 0, 1), (.15, .45, .55, .85), (.45, .85, .45, .55), (.55, .85, 0, .30)],
    "S": [(0, 1, .84, 1), (0, .18, .42, 1), (0, 1, .42, .58), (.82, 1, 0, .58), (0, 1, 0, .16)],
    "&": [(0, .20, .50, 1), (.20, .80, .35, .65), (.80, 1, 0, .35), (.30, .70, 0, .30)],
    "P": [(0, .22, 0, 1), (.22, 1, .82, 1), (.78, 1, .58, .82), (.22, .78, .58, .70),
          (0, .22, .58, .70)],
    "E": [(0, .15, 0, 1), (.15, .64, .84, 1), (.15, .56, .42, .58), (.15, .64, 0, .16)],
    "N": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .36, .40, .80), (.32, .53, .20, .60)],
    "C": [(0, .18, 0, 1), (.18, .85, .82, 1), (.18, .85, 0, .18)],
}
LWIDE = {"M": 1.0, "A": 0.78, "R": 0.68, "K": 0.85, "S": 1.0, "&": 0.95, "P": 0.78,
         "E": 0.64, "N": 0.68, "C": 0.85}


def text_width(text, h, gap=0.09, space=0.38):
    w = 0.0
    for ch in text:
        w += space * h if ch == " " else LWIDE[ch] * h + gap
    return w - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1):
    s = s0
    for ch in text:
        if ch == " ":
            s += 0.38 * h
            continue
        w = LWIDE[ch] * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + 0.09
    return s


def pitched_u(u0, u1, v0, v1, ze, zr):
    """Slate pitched roof, ridge along u at mid-v, gable ends as triangles."""
    vm = (v0 + v1) / 2
    A_, B_, C_, D_ = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (u0, vm, zr), (u1, vm, zr)
    m.solid("Slate", [A_, B_, C_, D_, R0, R1],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def gable_tri(wall, s0, s1, ze, za):
    sc = (s0 + s1) / 2
    wall.poly("Brick", [(s0, ze - 0.05), (s1, ze - 0.05), (sc, za)], 0, 0.24)
    bar2d(wall, (s0, ze - 0.05), (sc, za), 0.20, "Stone", 0, 0.32)
    bar2d(wall, (sc, za), (s1, ze - 0.05), 0.20, "Stone", 0, 0.32)


# ------------------------------------------------------------------ store block and roof
m.box("Brick", 2.0, 43.0, 3.0, 24.0, 0.0, 7.40)
pitched_u(1.65, 43.35, 2.65, 24.35, 7.35, 10.20)
m.box("BrickDark", 1.95, 43.05, 2.95, 24.05, 0.0, 0.80)
# roof plant boxes and vents
for bu, bv in ((10.0, 13.5), (22.0, 13.5), (34.0, 13.5)):
    m.box("Clad", bu - 1.6, bu + 1.6, bv - 1.1, bv + 1.1, 9.70, 10.55)
for vu, vv in ((16.0, 13.5), (28.0, 13.5)):
    m.prism("Clad", m.ngon(8, 0.18, vu, vv, 0), 9.70, 11.00)


# ------------------------------------------------------------------ frontage (High Street)
mf = m.wall((2.0, 3.0), (43.0, 3.0))
mf.rect("BrickDark", 3.0, 38.0, 0.0, 0.35, 0, 0.06)
mf.rect("GlassLite", 3.0, 38.0, 0.35, 3.55, 0, 0.06)
su = 4.6
while su < 37.5:
    mf.rect("CladRib", su - 0.06, su + 0.06, 0.35, 3.55, 0.06, 0.11)
    su += 2.2
mf.rect("DoorDark", 19.3, 21.7, 0.15, 3.40, 0.06, 0.12)
mf.rect("Silver", 20.42, 20.58, 0.15, 3.40, 0.12, 0.16)
for hx in (20.05, 20.95):
    mf.rect("Silver", hx - 0.025, hx + 0.025, 1.25, 1.90, 0.12, 0.17)
mf.rect("SignGreen", 2.0, 39.0, 3.60, 4.50, 0, 0.14)
tw = text_width("MARKS & SPENCER", 0.55)
wall_text(mf, "MARKS & SPENCER", mf.len / 2 - tw / 2, 3.75, 0.55, "White", 0.14, 0.19)
mf.rect("Stone", 3.0, 38.0, 5.05, 5.22, 0, 0.07)
for k in range(10):
    sash(mf, 4.6 + 3.4 * k, 2.2, 5.30, 6.85, cols=3, rows=2)
mf.rect("Stone", 2.0, 39.0, 6.95, 7.40, 0, 0.14)
m.box("Clad", 18.5, 26.5, 0.80, 3.10, 3.45, 3.62)
m.box("SignGreen", 18.5, 26.5, 0.72, 0.92, 3.28, 3.62)

# ------------------------------------------------------------------ side and back elevations
ef = m.wall((43.0, 3.0), (43.0, 24.0))
gable_tri(ef, 0.0, ef.len, 7.35, 10.20)
ef.rect("Stone", 0.0, ef.len, 6.95, 7.40, 0, 0.14)
for s in (4.5, 9.5, 14.5, 19.5):
    sash(ef, s, 1.6, 5.30, 6.85, cols=2, rows=2)
    sash(ef, s, 1.3, 1.20, 3.00, cols=2, rows=2)
ef.rect("DoorDark", 17.0, 18.3, 0.15, 2.80, 0, 0.08)
wf = m.wall((2.0, 24.0), (2.0, 3.0))
gable_tri(wf, 0.0, wf.len, 7.35, 10.20)
wf.rect("Stone", 0.0, wf.len, 6.95, 7.40, 0, 0.14)
for s in (5.0, 10.5, 16.0):
    sash(wf, s, 1.6, 5.30, 6.85, cols=2, rows=2)
    sash(wf, s, 1.3, 1.20, 3.00, cols=2, rows=2)
bf = m.wall((43.0, 24.0), (2.0, 24.0))
bf.rect("Stone", 0.0, bf.len, 6.95, 7.40, 0, 0.14)
for s in (6.0, 16.0, 26.0, 36.0):
    sash(bf, s, 1.6, 5.30, 6.85, cols=2, rows=2)
for s in (10.0, 22.0, 34.0):
    sash(bf, s, 1.3, 1.20, 3.00, cols=2, rows=2)

m.box("Path", -1.0, 44.0, -3.50, 3.05, 0.0, 0.06)

m.finish("MarksAndSpencer", "MS_", ANCHOR, frame=(A[0], A[1], UX, UY))
