"""Royal Mail Brentwood Delivery Office, High Street, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the High Street frontage
(east-north-east) and v back into the plot toward the north-west, then rotated onto
the game's OSM plot outline. Origin = footprint centre at ground level. The main
post office frontage faces south-east to the street; the sorting yard lies behind
the single-storey wing to the west.

Source: John Winfield's Geograph photo 50647 (CC BY-SA 2.0) shows the red-brick
sorting office from the street corner: a two-storey main block with a stone cornice,
rows of tall white windows, a slate pitched roof with a tall brick chimney, a red
Royal Mail sign and a glazed corner door; a single-storey wing with a mono-pitch
grey roof and roller shutters fronts the yard to the west, enclosed by a brick wall
with railings, red signs and a red gate. The red sign was confirmed unchanged in
current Google Street View imagery (accessed December 2026, used as a modelling
reference only and not redistributed; see royalmail-sources.md).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620400, 0.303583)  # lat, lon of the plot centre
A = (-18.66, 6.30)              # west corner of the plot, metres from origin
UX, UY = 0.903819, 0.427914     # unit vector along the frontage (ENE)

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "RoofGrey":   ((0.150, 0.160, 0.175), .60, 0.20),
    "RedDoor":    ((0.420, 0.045, 0.030), .55, 0.10),
    "RedBox":     ((0.420, 0.030, 0.030), .50, 0),
    "Gold":       ((0.58, 0.42, 0.10), .40, 0.60),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
    "Concrete":   ((0.330, 0.320, 0.300), .95, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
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


def sash(wall, s, w, z0, z1, rows=3, cols=2, vent=False):
    """White sash window with sill; vent=True adds a diagonal open top light."""
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)
    if vent:
        bar2d(wall, (s - w / 2 + 0.10, z1 - 0.55), (s + w / 2 - 0.10, z1 - 0.04),
              0.09, "White", 0.10, 0.16)


def pitched_u(u0, u1, v0, v1, ze, zr):
    """Slate pitched roof, ridge along u at mid-v, gable ends as triangles."""
    vm = (v0 + v1) / 2
    A, B, C, D = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (u0, vm, zr), (u1, vm, zr)
    m.solid("Slate", [A, B, C, D, R0, R1],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def gable_tri(wall, s0, s1, ze, za):
    sc = (s0 + s1) / 2
    wall.poly("Brick", [(s0, ze - 0.05), (s1, ze - 0.05), (sc, za)], 0, 0.24)
    bar2d(wall, (s0, ze - 0.05), (sc, za), 0.20, "Stone", 0, 0.32)
    bar2d(wall, (sc, za), (s1, ze - 0.05), 0.20, "Stone", 0, 0.32)


def blob(mat, cx, cy, cz, rx, ry, rz, n=8, rings=4):
    vs, fs = [], []
    top = len(vs)
    vs.append((cx, cy, cz + rz))
    ring_ids = []
    for j in range(1, rings):
        phi = math.pi * j / rings
        r, z = math.sin(phi), math.cos(phi)
        ids = []
        for i in range(n):
            a = 2 * math.pi * i / n + (j % 2) * math.pi / n
            ids.append(len(vs))
            vs.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a), cz + rz * z))
        ring_ids.append(ids)
    bot = len(vs)
    vs.append((cx, cy, cz - rz))
    for i in range(n):
        fs.append((top, ring_ids[0][i], ring_ids[0][(i + 1) % n]))
    for j in range(len(ring_ids) - 1):
        a, b = ring_ids[j], ring_ids[j + 1]
        for i in range(n):
            fs.append((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    last = ring_ids[-1]
    for i in range(n):
        fs.append((bot, last[(i + 1) % n], last[i]))
    m.solid(mat, vs, fs)


# ------------------------------------------------------------------ main block and wing
m.box("Brick", 16.0, 28.23, 1.50, 27.43, 0.0, 6.60)
pitched_u(15.88, 28.35, 1.10, 27.83, 6.55, 9.40)
m.box("Brick", 0.0, 16.20, 10.0, 20.20, 0.0, 4.10)
tv = [(0.0, 9.60, 5.70), (16.40, 9.60, 5.70), (16.40, 20.60, 4.00), (0.0, 20.60, 4.00)]
bv = [(u, v, z - 0.18) for (u, v, z) in tv]
m.solid("RoofGrey", tv + bv,
        [(0, 1, 2, 3), (5, 4, 7, 6), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
# chimney stack and aerial at the back-west corner of the main block
m.box("Brick", 17.70, 19.00, 4.40, 5.70, 6.0, 11.60)
m.box("Stone", 17.60, 19.10, 4.30, 5.80, 11.35, 11.62)
m.prism("Iron", m.ngon(6, 0.04, 18.35, 5.05, 0), 11.62, 13.10)
m.box("Iron", 17.90, 18.80, 5.01, 5.09, 12.60, 12.68)
m.box("Iron", 18.10, 18.60, 5.01, 5.09, 12.95, 13.03)
# yard slab (north yard behind the wing and the apron in front of the shutters)
m.box("Concrete", -0.30, 16.50, -0.30, 27.60, 0.0, 0.06)


# ------------------------------------------------------------------ main block elevations
mf = m.wall((28.23, 27.43), (16.00, 27.43))
mf.rect("BrickDark", 0.0, mf.len, 0.0, 0.85, 0, 0.05)
mf.rect("Stone", 0.0, mf.len, 6.05, 6.45, 0, 0.16)
mf.rect("Stone", 0.0, mf.len, 3.95, 4.15, 0, 0.07)
for s in (1.6, 3.3, 5.0, 6.7, 8.4, 10.1):
    sash(mf, s, 0.78, 4.25, 6.00, rows=3, cols=1)
for s in (2.4, 4.6, 6.8):
    sash(mf, s, 0.95, 1.25, 3.05, rows=3, cols=2, vent=True)
for s in (9.3, 11.0):
    sash(mf, s, 0.80, 1.30, 2.90, rows=3, cols=1)

ef = m.wall((28.23, 1.50), (28.23, 27.43))
ef.rect("BrickDark", 0.0, ef.len, 0.0, 0.85, 0, 0.05)
ef.rect("Stone", 0.0, ef.len, 6.05, 6.45, 0, 0.16)
ef.rect("Stone", 0.0, ef.len, 3.95, 4.15, 0, 0.07)
gable_tri(ef, 0.0, ef.len, 6.55, 9.40)
for s in (4.5, 8.5, 12.5, 16.5, 20.5, 24.0):
    sash(ef, s, 0.78, 4.25, 6.00, rows=3, cols=1)
for s, vt in ((6.5, True), (14.5, False), (22.5, False)):
    sash(ef, s, 0.90, 1.30, 2.90, rows=3, cols=1, vent=vt)

wf = m.wall((16.00, 27.43), (16.00, 1.50))
gable_tri(wf, 0.0, wf.len, 6.55, 9.40)
wf.rect("Stone", 0.0, wf.len, 6.05, 6.45, 0, 0.16)
# red Royal Mail sign on the west face: the 2005 photo's sign was verified still in
# place (same red board) in current Google Street View imagery (see sources file)
wf.rect("White", 20.2, 23.4, 4.55, 5.55, 0, 0.07)
wf.rect("RedDoor", 20.45, 23.15, 4.75, 5.25, 0.07, 0.11)
wf.rect("Gold", 21.65, 22.15, 4.85, 5.15, 0.11, 0.13)
wf.rect("BrickDark", 24.25, 24.39, 0.0, 6.50, 0.02, 0.13)
wf.rect("White", 0.55, 2.55, 0.10, 3.00, 0, 0.08)
wf.rect("GlassLite", 0.70, 2.40, 0.15, 2.90, 0.08, 0.12)
wf.rect("White", 1.50, 1.60, 0.15, 2.90, 0.12, 0.15)
wf.rect("Silver", 1.72, 1.78, 1.25, 1.80, 0.12, 0.17)
wf.rect("RedBox", 2.75, 3.05, 1.45, 1.95, 0, 0.09)

bf2 = m.wall((16.00, 1.50), (28.23, 1.50))
for s in (3.5, 8.5):
    sash(bf2, s, 0.85, 4.20, 5.90, rows=2, cols=1)
sash(bf2, 6.0, 0.90, 1.30, 2.80, rows=2, cols=1)

# ------------------------------------------------------------------ wing front, shutters, fence
wwf = m.wall((16.20, 20.20), (0.0, 20.20))
for cs in (2.8, 7.3, 11.8):
    wwf.rect("Clad", cs - 1.3, cs + 1.3, 0.20, 2.95, 0, 0.07)
    for lz in (0.85, 1.45, 2.05, 2.65):
        wwf.rect("BrickDark", cs - 1.3, cs + 1.3, lz, lz + 0.06, 0.07, 0.09)
for s in (5.05, 9.75, 14.05):
    sash(wwf, s, 1.10, 1.30, 2.90, rows=3, cols=2)
wwf.rect("RedDoor", 0.65, 1.95, 0.15, 2.75, 0, 0.08)
wwf.rect("Silver", 1.62, 1.68, 1.15, 1.60, 0.08, 0.13)
wwe = m.wall((0.0, 20.20), (0.0, 10.0))
sash(wwe, 5.1, 1.10, 1.30, 2.90, rows=3, cols=2)
wwb = m.wall((0.0, 10.0), (16.20, 10.0))
for s in (4.0, 9.0, 13.0):
    sash(wwb, s, 1.0, 1.30, 2.70, rows=2, cols=2)

m.box("Brick", 0.0, 13.80, 27.45, 27.65, 0.0, 0.95)
m.box("Stone", -0.05, 13.85, 27.40, 27.70, 0.95, 1.03)
fu = 0.4
while fu <= 13.6:
    m.box("Iron", fu - 0.025, fu + 0.025, 27.50, 27.60, 0.95, 1.75)
    fu += 0.9
m.box("Iron", 0.0, 13.80, 27.52, 27.58, 1.68, 1.76)
m.box("RedDoor", 13.90, 15.10, 27.48, 27.62, 0.05, 1.65)
fw = m.wall((13.80, 27.65), (0.0, 27.65))
fw.rect("RedDoor", 0.30, 2.20, 0.32, 0.85, 0, 0.04)
fw.rect("White", 0.45, 1.05, 0.55, 0.75, 0.04, 0.05)
fw.rect("RedDoor", 2.70, 4.10, 0.32, 0.85, 0, 0.04)
fw.rect("White", 2.85, 3.35, 0.55, 0.75, 0.04, 0.05)
blob("LeafDark", 14.5, 25.0, 0.55, 1.1, 1.0, 0.6, 7, 3)
blob("Leaf", 2.0, 24.0, 0.55, 1.2, 1.0, 0.6, 7, 3)

from mathutils import Matrix as _Mx
import bmesh as _bm
_m = _Mx(((UX, 0.427914, 0, A[0]), (UY, -0.903819, 0, A[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
m.bm.transform(_m)
_bm.ops.recalc_face_normals(m.bm, faces=list(m.bm.faces))
m.finish("RoyalMailBrentwood", "RM_", ANCHOR)
