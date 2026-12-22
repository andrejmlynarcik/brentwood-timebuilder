"""Lloyds Bank, High Street, Brentwood (Wilsons Corner). Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the High Street frontage
(from the west corner) and v back into the plot toward the north-east, then rotated
onto the game's OSM plot outline. Origin = footprint centre at ground level.

Source: John Winfield's Geograph photo 50657 "Wilsons Corner, Brentwood"
(CC BY-SA 2.0) shows the bank at the right of the frame: a red-brick building with
stone quoins and mullioned sash windows, a dentil stone cornice, a projecting white
ground-floor fascia over recessed banking glass, and a square clock turret with a
pyramidal cap at the west corner.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620839, 0.303121)  # lat, lon of the footprint centre
A = (-12.6479, 12.8226)         # west corner of the plot, metres from origin
UX, UY = 0.497009, -0.867745    # unit vector along the frontage (SSE)

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "StoneDark":  ((0.42, 0.40, 0.34), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofTile":   ((0.100, 0.042, 0.028), .92, 0),
    "ClockFace":  ((0.030, 0.040, 0.100), .50, 0),
    "Gold":       ((0.58, 0.42, 0.10), .40, 0.60),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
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


def sash(wall, s, w, z0, z1, cols=2, rows=3):
    """Stone-mullioned sash window with stone sill and lintel."""
    wall.rect("Stone", s - w / 2 - 0.14, s - w / 2, z0 - 0.06, z1 + 0.10, 0, 0.09)
    wall.rect("Stone", s + w / 2, s + w / 2 + 0.14, z0 - 0.06, z1 + 0.10, 0, 0.09)
    wall.rect("Stone", s - w / 2 - 0.14, s + w / 2 + 0.14, z1 + 0.10, z1 + 0.24, 0, 0.09)
    wall.rect("Stone", s - w / 2 - 0.20, s + w / 2 + 0.20, z0 - 0.20, z0 - 0.06, 0, 0.16)
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.08, sill=False)


def pitched_u(u0, u1, v0, v1, ze, zr):
    """Tile pitched roof, ridge along u at mid-v, gable ends as triangles."""
    vm = (v0 + v1) / 2
    A_, B_, C_, D_ = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (u0, vm, zr), (u1, vm, zr)
    m.solid("RoofTile", [A_, B_, C_, D_, R0, R1],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def gable_tri(wall, s0, s1, ze, za):
    sc = (s0 + s1) / 2
    wall.poly("Brick", [(s0, ze - 0.05), (s1, ze - 0.05), (sc, za)], 0, 0.24)
    bar2d(wall, (s0, ze - 0.05), (sc, za), 0.20, "Stone", 0, 0.32)
    bar2d(wall, (sc, za), (s1, ze - 0.05), 0.20, "Stone", 0, 0.32)


def clock_face(wall, s, z, r=0.82):
    wall.slab("StoneDark", m.ngon(18, r + 0.16, s, z), 0, 0.07)
    wall.slab("Gold", m.ngon(18, r + 0.07, s, z), 0, 0.10)
    wall.slab("ClockFace", m.ngon(18, r, s, z), 0, 0.13)
    for k in range(12):
        a = 2 * math.pi * k / 12
        bar2d(wall, (s + 0.78 * r * math.cos(a), z + 0.78 * r * math.sin(a)),
              (s + 0.92 * r * math.cos(a), z + 0.92 * r * math.sin(a)),
              0.055 if k % 3 == 0 else 0.035, "Gold", 0.13, 0.15)
    # about ten past ten
    bar2d(wall, (s, z), (s - 0.42 * r, z + 0.40 * r), 0.10, "Gold", 0.13, 0.17)
    bar2d(wall, (s, z), (s + 0.58 * r, z + 0.62 * r), 0.07, "Gold", 0.13, 0.17)
    wall.slab("Gold", m.ngon(10, 0.09, s, z), 0.13, 0.18)


def quoins(wall, ends, z_top=7.55):
    k = 0
    z = 0.30
    while z < z_top - 0.4:
        wdt = 0.46 if k % 2 == 0 else 0.32
        mat = "Stone" if k % 2 == 0 else "StoneDark"
        for s_edge in ends:
            if s_edge == 0.0:
                wall.rect(mat, 0.0, wdt, z, z + 0.46, 0, 0.08)
            else:
                wall.rect(mat, wall.len - wdt, wall.len, z, z + 0.46, 0, 0.08)
        k += 1
        z += 0.50


# ------------------------------------------------------------------ main block
m.box("Brick", 0.30, 34.60, 0.30, 8.90, 0.0, 7.60)
pitched_u(0.12, 34.78, 0.12, 9.08, 7.55, 10.30)
m.box("Clad", 12.0, 14.5, 4.2, 5.4, 9.55, 10.35)
m.box("Clad", 24.0, 26.5, 4.2, 5.4, 9.55, 10.35)


# ------------------------------------------------------------------ clock turret (west corner)
m.box("Brick", -0.45, 2.65, -0.45, 2.65, 0.0, 11.20)
m.box("Stone", -0.55, 2.75, -0.55, 2.75, 9.25, 11.20)
m.box("StoneDark", -0.65, 2.85, -0.65, 2.85, 11.20, 11.42)
m.solid("RoofTile", [(-0.75, -0.75, 11.42), (2.95, -0.75, 11.42), (2.95, 2.95, 11.42),
                     (-0.75, 2.95, 11.42), (1.10, 1.10, 13.10)],
        [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)])
m.prism("Gold", m.ngon(8, 0.14, 1.10, 1.10, 0), 13.05, 13.35)
m.prism("Iron", m.ngon(6, 0.04, 1.10, 1.10, 0), 13.30, 13.85)
twf = m.wall((-0.45, -0.45), (2.65, -0.45))
tww = m.wall((-0.45, 2.65), (-0.45, -0.45))
clock_face(twf, twf.len / 2, 10.25)
clock_face(tww, tww.len / 2, 10.25)
for w_ in (twf, tww):
    quoins(w_, (0.0, w_.len), 9.25)
    sash(w_, w_.len / 2, 0.95, 5.60, 7.40, cols=1, rows=3)
    sash(w_, w_.len / 2, 0.95, 2.60, 4.40, cols=1, rows=3)

# ------------------------------------------------------------------ frontage and elevations
mf = m.wall((0.30, 0.30), (34.60, 0.30))
mf.rect("BrickDark", 0.0, mf.len, 0.0, 0.85, 0, 0.04)
mf.rect("GlassLite", 0.0, mf.len, 0.30, 3.05, 0.04, 0.09)
su = 1.2
while su < mf.len - 0.6:
    mf.rect("White", su - 0.06, su + 0.06, 0.30, 3.05, 0.09, 0.14)
    su += 2.4
mf.rect("White", 0.0, mf.len, 3.05, 4.05, 0, 0.85)
mf.rect("DoorDark", 7.30, 9.20, 0.12, 2.95, 0.09, 0.14)
mf.rect("White", 8.18, 8.32, 0.12, 2.95, 0.14, 0.17)
for hx in (7.95, 8.55):
    mf.rect("Silver", hx - 0.025, hx + 0.025, 1.25, 1.85, 0.14, 0.19)
mf.rect("Stone", 0.0, mf.len, 4.35, 4.55, 0, 0.08)
for s in (3.6, 6.2, 8.8, 11.4, 14.0, 16.6, 19.2, 21.8, 24.4, 27.0, 29.6, 32.2):
    sash(mf, s, 1.25, 4.75, 6.90, cols=2, rows=3)
mf.rect("Stone", 0.0, mf.len, 7.00, 7.35, 0, 0.20)
su = 0.25
while su < mf.len - 0.2:
    mf.rect("StoneDark", su, su + 0.22, 6.72, 7.00, 0, 0.24)
    su += 0.50
for s in (6.0, 18.0, 30.0):
    mf.rect("BrickDark", s - 0.08, s + 0.08, 0.0, 7.50, 0.02, 0.14)
quoins(mf, (0.0, mf.len), 7.0)
m.box("White", 0.20, 34.70, -0.55, 0.35, 4.00, 4.12)

ef = m.wall((34.60, 0.30), (34.60, 8.90))
gable_tri(ef, 0.0, ef.len, 7.55, 10.30)
ef.rect("Stone", 0.0, ef.len, 7.00, 7.35, 0, 0.20)
for s in (2.2, 4.6, 7.0):
    sash(ef, s, 1.1, 4.75, 6.90, cols=2, rows=3)
for s in (3.0, 6.5):
    sash(ef, s, 1.0, 1.30, 2.90, cols=2, rows=2)
wf = m.wall((0.30, 8.90), (0.30, 0.30))
gable_tri(wf, 0.0, wf.len, 7.55, 10.30)
wf.rect("Stone", 0.0, wf.len, 7.00, 7.35, 0, 0.20)
for s in (2.0, 5.0):
    sash(wf, s, 1.1, 4.75, 6.90, cols=2, rows=3)
bf = m.wall((34.60, 8.90), (0.30, 8.90))
bf.rect("Stone", 0.0, bf.len, 7.00, 7.35, 0, 0.20)
for s in (5.0, 12.0, 19.0, 26.0, 32.0):
    sash(bf, s, 1.2, 4.75, 6.90, cols=2, rows=3)
for s in (8.0, 20.0, 28.0):
    sash(bf, s, 1.1, 1.30, 2.90, cols=2, rows=2)

m.finish("LloydsBank", "LB_", ANCHOR, frame=(A[0], A[1], UX, UY))
