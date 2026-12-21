"""Brentwood School, Ingrave Road side of town. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the frontage and v back into
the plot, then rotated onto the game's OSM plot outline. Origin = footprint centre at
ground level. Ingrave Road lies to the south-west, so that edge is the frontage.

Source: John Winfield's Geograph photo (CC BY-SA 2.0) shows the red-brick Victorian
school behind iron railings and trees: a central stone-based tower with an arched
entrance, a tall arched window, a clock stage, an open belfry with bell and an
octagonal cupola with weathervane; gabled brick wings with stone-mullioned windows, a
steep slate roof, tall chimney stacks, and a pale "OPEN MORNING" banner tied to the
railings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619966, 0.3075035)  # lat, lon of the footprint centre
A = (-24.92, 3.65)               # front-left corner of the plot, metres from origin
UX, UY = 0.583465, -0.812138     # unit vector along the frontage (south-east)

MATS = {  # linear base colour, roughness, metallic
    "Brick":       ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":   ((0.155, 0.044, 0.026), .95, 0),
    "Stone":       ((0.74, 0.68, 0.54), .9, 0),
    "StoneShade":  ((0.50, 0.45, 0.35), .9, 0),
    "StoneLight":  ((0.83, 0.78, 0.64), .85, 0),
    "Slate":       ((0.070, 0.082, 0.105), .8, 0),
    "SlateLight":  ((0.105, 0.120, 0.150), .75, 0),
    "Glass":       ((0.028, 0.036, 0.048), .25, 0),
    "DoorDark":    ((0.022, 0.018, 0.015), .7, 0),
    "DoorWood":    ((0.10, 0.055, 0.025), .75, 0),
    "BelfryDark":  ((0.015, 0.015, 0.018), .8, 0),
    "Bell":        ((0.42, 0.30, 0.10), .45, 0.55),
    "Iron":        ((0.020, 0.022, 0.026), .55, 0.25),
    "Gold":        ((0.58, 0.42, 0.10), .4, 0.6),
    "ClockFace":   ((0.78, 0.74, 0.58), .7, 0),
    "ClockDark":   ((0.025, 0.022, 0.02), .6, 0),
    "Grass":       ((0.095, 0.20, 0.065), .95, 0),
    "Path":        ((0.40, 0.37, 0.31), .95, 0),
    "Pavement":    ((0.33, 0.32, 0.30), .95, 0),
    "LeafDark":    ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":        ((0.070, 0.19, 0.050), .95, 0),
    "LeafLight":   ((0.115, 0.26, 0.070), .95, 0),
    "Trunk":       ((0.10, 0.07, 0.045), .95, 0),
    "Banner":      ((0.80, 0.74, 0.50), .85, 0),
    "BannerBlue":  ((0.045, 0.14, 0.38), .8, 0),
    "Pot":         ((0.48, 0.20, 0.10), .9, 0),
}

m = Model(MATS)

# building box and roof in (u, v)
U0, U1 = 0.8, 34.0
V0, V1 = 4.8, 28.5
EAVE, RIDGE = 11.4, 15.0
VM = (V0 + V1) / 2
TU0, TU1 = 15.2, 19.3
TV0, TV1 = 3.4, 7.4
TU, TV = (TU0 + TU1) / 2, (TV0 + TV1) / 2
PH = math.pi / 8


def bar2d(wall, p0, p1, w, mat, d0, d1):
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def ring3(n, r, cu, cv, z, phase=0.0):
    return [(cu + r * math.cos(phase + 2 * math.pi * i / n),
             cv + r * math.sin(phase + 2 * math.pi * i / n), z) for i in range(n)]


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


def tree(cx, cy, h, spread, seed=0):
    m.prism("Trunk", m.ngon(7, 0.25, cx, cy, 0.3), 0.05, h * 0.52)
    blob("LeafDark", cx, cy, h * 0.70, spread * 0.95, spread * 0.90, spread * 0.78, 8, 4)
    blob("Leaf", cx - spread * 0.45, cy + 0.15, h * 0.60, spread * 0.68, spread * 0.62, spread * 0.55, 8, 3)
    blob("LeafLight", cx + spread * 0.42, cy - 0.10, h * 0.66, spread * 0.65, spread * 0.60, spread * 0.55, 8, 3)
    blob("Leaf", cx + 0.1, cy + 0.2, h * 0.86, spread * 0.60, spread * 0.55, spread * 0.50, 7, 3)


# ------------------------------------------------------------------ wall helpers
def school_window(wall, s, w, z0, z1, lights=3, rows=3, surround=True, d=0.10, t=0.095):
    a, b = s - w / 2, s + w / 2
    if surround:
        wall.rect("Stone", a - 0.20, a, z0 - 0.04, z1 + 0.03, 0, 0.06)
        wall.rect("Stone", b, b + 0.20, z0 - 0.04, z1 + 0.03, 0, 0.06)
        wall.rect("Stone", a - 0.20, b + 0.20, z1 + 0.03, z1 + 0.20, 0, 0.075)
    wall.window(s, w, z0, z1, glass="Glass", frame="Stone", trim="Stone", cols=lights,
                rows=rows, t=t, depth=d, sill=True, lintel="Stone")


def arched_opening(wall, s, z0, spring, rise, hw, trim, glass="Glass", mat="Stone",
                   d0=0.0, d=0.12, seg=8, sill=True):
    wall.rect(mat, s - hw - trim, s - hw, z0, spring, d0, d0 + d)
    wall.rect(mat, s + hw, s + hw + trim, z0, spring, d0, d0 + d)
    wall.arch_band(s, hw, spring, rise, trim, mat, d0, d0 + d, seg)
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / seg), spring + rise * math.sin(math.pi * i / seg))
            for i in range(seg + 1)]
    wall.slab(glass, pts, d0, d0 + 0.045)
    if sill:
        wall.rect(mat, s - hw - trim - 0.07, s + hw + trim + 0.07, z0 - 0.14, z0, d0, d0 + d + 0.04)


def arched_mullion(wall, s, z0, spring, rise, hw, lights=3, rows=2, trim=0.22, d=0.12, seg=10):
    wall.rect("Stone", s - hw - trim, s - hw, z0, spring, 0, d)
    wall.rect("Stone", s + hw, s + hw + trim, z0, spring, 0, d)
    wall.arch_band(s, hw, spring, rise, trim, "Stone", 0, d, seg)
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / seg), spring + rise * math.sin(math.pi * i / seg))
            for i in range(seg + 1)]
    wall.slab("Glass", pts, 0, 0.045)
    wall.rect("Stone", s - hw, s - hw + 0.09, z0, spring, 0.045, d)
    wall.rect("Stone", s + hw - 0.09, s + hw, z0, spring, 0.045, d)
    wall.arch_band(s, hw - 0.09, spring, rise - 0.07, 0.09, "Stone", 0.045, d, seg)
    wall.rect("Stone", s - hw, s + hw, z0, z0 + 0.09, 0.045, d)
    for i in range(1, lights):
        sm = s - hw + 2 * hw * i / lights
        top = spring + rise * math.sqrt(max(0.0, 1 - ((sm - s) / hw) ** 2)) - 0.08
        wall.rect("Stone", sm - 0.05, sm + 0.05, z0 + 0.09, top, 0.045, d)
    for j in range(1, rows):
        zt = z0 + (spring - z0) * j / rows
        wall.rect("Stone", s - hw + 0.09, s + hw - 0.09, zt - 0.05, zt + 0.05, 0.045, d)
    wall.rect("Stone", s - hw - trim - 0.10, s + hw + trim + 0.10, z0 - 0.18, z0, 0, d + 0.10)
    wall.rect("StoneShade", s - hw - trim - 0.16, s + hw + trim + 0.16, z0 - 0.26, z0 - 0.18, 0, d + 0.04)


def tower_door(wall, s, hw, z0, spring, rise, trim=0.22, seg=10, d=0.14):
    wall.rect("StoneShade", s - hw - trim, s - hw, z0, spring, 0, d)
    wall.rect("StoneShade", s + hw, s + hw + trim, z0, spring, 0, d)
    wall.arch_band(s, hw, spring, rise, trim, "StoneShade", 0, d, seg)
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / seg), spring + rise * math.sin(math.pi * i / seg))
            for i in range(seg + 1)]
    wall.slab("DoorDark", pts, 0, 0.04)
    wall.arch_band(s, hw - 0.08, spring, rise - 0.07, 0.08, "DoorWood", 0.04, 0.09, seg)
    wall.rect("DoorWood", s - hw, s - hw + 0.08, z0, spring, 0.04, 0.09)
    wall.rect("DoorWood", s + hw - 0.08, s + hw, z0, spring, 0.04, 0.09)
    wall.rect("DoorWood", s - hw, s + hw, z0, z0 + 0.08, 0.04, 0.09)
    wall.rect("DoorWood", s - hw, s + hw, spring - 0.10, spring, 0.04, 0.10)
    wall.rect("DoorWood", s - 0.045, s + 0.045, z0, spring + rise * 0.72, 0.045, 0.10)
    for k in (1, 2, 3):
        a = math.pi * k / 4
        bar2d(wall, (s, spring), (s + (hw - 0.1) * math.cos(a), spring + (rise - 0.1) * math.sin(a)),
              0.045, "DoorWood", 0.045, 0.095)
    for sx in (-1, 1):
        wall.rect("DoorWood", s + sx * 0.34 - 0.025, s + sx * 0.34 + 0.025, z0 + 0.12, spring - 0.18, 0.045, 0.085)
        wall.rect("DoorWood", s + sx * 0.62 - 0.025, s + sx * 0.62 + 0.025, z0 + 0.12, spring - 0.18, 0.045, 0.085)
    wall.rect("StoneShade", s - hw - trim - 0.10, s + hw + trim + 0.10, z0 - 0.20, z0, 0, d + 0.08)


def clock_face(wall, s, z, r=0.62, d=0.10):
    wall.slab("StoneShade", m.ngon(18, r + 0.14, s, z), 0, 0.07)
    wall.slab("Stone", m.ngon(18, r + 0.07, s, z), 0, 0.085)
    wall.slab("ClockFace", m.ngon(18, r, s, z), 0, d)
    for k in range(12):
        a = 2 * math.pi * k / 12
        c, sn = math.cos(a), math.sin(a)
        bar2d(wall, (s + 0.80 * r * c, z + 0.80 * r * sn), (s + 0.93 * r * c, z + 0.93 * r * sn),
              0.055 if k % 3 == 0 else 0.035, "ClockDark", d, d + 0.018)
    # ten past ten
    for ang, ln, w in ((-math.pi / 3, 0.52 * r, 0.075), (math.pi / 3, 0.80 * r, 0.05)):
        bar2d(wall, (s, z), (s + ln * math.sin(ang), z + ln * math.cos(ang)), w, "ClockDark", d, d + 0.025)
    wall.slab("Gold", m.ngon(10, 0.07, s, z), d, d + 0.035)


def belfry_opening(wall, s, z0, spring, hw, rise, bell=True, trim=0.16, d=0.12, seg=8):
    wall.rect("StoneShade", s - hw - trim, s - hw, z0, spring, 0, d)
    wall.rect("StoneShade", s + hw, s + hw + trim, z0, spring, 0, d)
    wall.arch_band(s, hw, spring, rise, trim, "StoneShade", 0, d, seg)
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / seg), spring + rise * math.sin(math.pi * i / seg))
            for i in range(seg + 1)]
    wall.slab("BelfryDark", pts, 0, 0.04)
    wall.rect("Stone", s - hw - trim - 0.07, s + hw + trim + 0.07, z0 - 0.14, z0, 0, d + 0.05)
    if bell:
        zc = z0 + 0.46
        pts_b = [(s - 0.16, zc + 0.50), (s + 0.16, zc + 0.50), (s + 0.24, zc + 0.06),
                 (s + 0.34, zc - 0.10), (s + 0.37, zc - 0.20), (s - 0.37, zc - 0.20),
                 (s - 0.34, zc - 0.10), (s - 0.24, zc + 0.06)]
        wall.poly("Bell", pts_b, 0.04, 0.075)
        wall.rect("Bell", s - 0.045, s + 0.045, zc - 0.34, zc - 0.20, 0.04, 0.07)


def quoins(wall, z0, z1, long=0.44, short=0.30, h=0.44, step=0.62, d=0.055):
    k = 0
    z = z0
    while z + h <= z1 + 0.01:
        w = long if k % 2 == 0 else short
        wall.rect("Stone", 0.0, w, z, z + h, 0, d)
        wall.rect("Stone", wall.len - w, wall.len, z, z + h, 0, d)
        k += 1
        z += step


# ------------------------------------------------------------------ main block
m.box("Brick", U0, U1, V0, V1, 0.0, EAVE)
m.box("StoneShade", U0 - 0.05, U1 + 0.05, V0 - 0.08, V1 + 0.05, 0.0, 0.85)
m.box("Stone", U0 - 0.07, U1 + 0.07, V0 - 0.10, V1 + 0.07, 0.85, 1.00)

front = m.wall((U0, V0), (U1, V0))
right = m.wall((U1, V0), (U1, V1))
left = m.wall((U0, V1), (U0, V0))
rear = m.wall((U1, V1), (U0, V1))
FW = U1 - U0
SW = V1 - V0


def fs(u):
    return u - U0


def front_band(wall, z0, z1, d, mat="Stone"):
    wall.rect(mat, 0.0, wall.len, z0, z1, 0, d)


# string courses, cornice and corner quoins on every side
for wall in (front, right, left, rear):
    front_band(wall, 4.55, 4.86, 0.09)
    front_band(wall, 8.52, 8.84, 0.09)
    front_band(wall, 10.95, 11.18, 0.22)
    front_band(wall, 11.18, 11.42, 0.30, "StoneShade")
    quoins(wall, 0.98, 10.95)

# slate roof, ridge tiles and brick gable ends
A0 = (U0 - 0.15, V0 - 0.25, EAVE - 0.05)
B0 = (U1 + 0.15, V0 - 0.25, EAVE - 0.05)
C0 = (U1 + 0.15, V1 + 0.25, EAVE - 0.05)
D0 = (U0 - 0.15, V1 + 0.25, EAVE - 0.05)
R1 = (U0 - 0.15, VM, RIDGE)
R2 = (U1 + 0.15, VM, RIDGE)
m.solid("Slate", [A0, B0, C0, D0, R1, R2],
        [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])
m.box("SlateLight", U0 - 0.22, U1 + 0.22, VM - 0.12, VM + 0.12, RIDGE - 0.05, RIDGE + 0.12)
for wall in (right, left):
    wall.poly("Brick", [(0, EAVE - 0.05), (SW, EAVE - 0.05), (SW / 2, RIDGE - 0.02)], 0, 0.15)
    bar2d(wall, (0, EAVE - 0.05), (SW / 2, RIDGE - 0.02), 0.26, "Stone", 0, 0.23)
    bar2d(wall, (SW / 2, RIDGE - 0.02), (SW, EAVE - 0.05), 0.26, "Stone", 0, 0.23)
    wall.rect("Stone", SW / 2 - 0.16, SW / 2 + 0.16, RIDGE - 0.08, RIDGE + 0.38, 0, 0.24)
    arched_opening(wall, SW / 2, 12.0, 12.72, 0.30, 0.34, 0.12, d0=0.15, d=0.10, seg=8)

# chimney stacks on the ridge
for cu in (2.0, 12.8, 21.6, 32.8):
    m.box("Brick", cu - 0.55, cu + 0.55, VM - 0.42, VM + 0.42, 13.5, 17.05)
    m.box("Stone", cu - 0.60, cu + 0.60, VM - 0.47, VM + 0.47, 16.30, 16.52)
    m.box("StoneShade", cu - 0.64, cu + 0.64, VM - 0.51, VM + 0.51, 16.88, 17.08)
    for dv in (-0.20, 0.20):
        m.prism("Pot", m.ngon(8, 0.13, cu, VM + dv, math.pi / 8), 17.08, 17.72)


# ------------------------------------------------------------------ front elevations
GABLES = [4.8, 10.8, 23.6, 29.8]
GABLE_HALF = 2.2
GABLE_BAYS = [(c, 2.55) for c in GABLES]
NARROW_BAYS = [(1.62, 1.15), (7.8, 0.84), (14.1, 1.25), (20.4, 1.15), (26.7, 0.84)]
FLOORS = [(1.35, 4.05, 3), (5.45, 8.05, 3), (9.10, 10.45, 2)]

for cu in GABLES:
    sc = fs(cu)
    pts = [(sc - GABLE_HALF, 11.08), (sc + GABLE_HALF, 11.08), (sc + GABLE_HALF, 11.85),
           (sc, 14.25), (sc - GABLE_HALF, 11.85)]
    front.poly("Brick", pts, 0.0, 0.25)
    bar2d(front, (sc - GABLE_HALF, 11.85), (sc, 14.25), 0.22, "Stone", 0.0, 0.34)
    bar2d(front, (sc, 14.25), (sc + GABLE_HALF, 11.85), 0.22, "Stone", 0.0, 0.34)
    front.rect("Stone", sc - GABLE_HALF - 0.12, sc - GABLE_HALF + 0.22, 11.68, 11.96, 0, 0.34)
    front.rect("Stone", sc + GABLE_HALF - 0.22, sc + GABLE_HALF + 0.12, 11.68, 11.96, 0, 0.34)
    front.rect("Stone", sc - 0.11, sc + 0.11, 14.22, 14.64, 0.04, 0.27)
    arched_opening(front, sc, 12.02, 12.90, 0.32, 0.34, 0.11, d0=0.25, d=0.10, seg=8)

for cu, w in GABLE_BAYS:
    for z0, z1, rows in FLOORS:
        school_window(front, fs(cu), w, z0, z1, lights=3, rows=rows)
for cu, w in NARROW_BAYS:
    for z0, z1, rows in FLOORS:
        school_window(front, fs(cu), w, z0, z1, lights=2, rows=rows, t=0.085)

# brick pilasters at the gable edges with stone caps and bases
for pu in (2.6, 7.0, 8.6, 13.0, 21.4, 25.8, 27.6, 32.0):
    s = fs(pu)
    front.rect("BrickDark", s - 0.17, s + 0.17, 0.98, 10.95, 0, 0.10)
    front.rect("Stone", s - 0.22, s + 0.22, 10.42, 10.92, 0, 0.16)
    front.rect("Stone", s - 0.21, s + 0.21, 0.98, 1.26, 0, 0.14)

# side and rear elevations
for wall in (right, left):
    for s in (3.4, 8.7, 14.0, 19.3):
        for z0, z1, rows in FLOORS:
            school_window(wall, s, 1.9, z0, z1, lights=3, rows=rows, surround=False, d=0.09)
for s in (3.3, 8.6, 13.9, 19.2, 24.5, 29.8):
    for z0, z1, rows in FLOORS:
        school_window(rear, s, 1.9, z0, z1, lights=3, rows=rows, surround=False, d=0.09)


# ------------------------------------------------------------------ central tower
m.box("StoneShade", TU0 - 0.10, TU1 + 0.10, TV0 - 0.10, TV1 + 0.10, 0.0, 0.45)
m.box("Stone", TU0, TU1, TV0, TV1, 0.0, 4.78)
m.box("StoneShade", TU0 - 0.08, TU1 + 0.08, TV0 - 0.08, TV1 + 0.08, 4.72, 5.02)
m.box("Brick", TU0, TU1, TV0, TV1, 5.02, 9.25)
m.box("Stone", TU0 - 0.10, TU1 + 0.10, TV0 - 0.10, TV1 + 0.10, 9.20, 9.55)
m.box("Brick", TU0, TU1, TV0, TV1, 9.55, 13.05)
m.box("Stone", TU0 - 0.15, TU1 + 0.15, TV0 - 0.15, TV1 + 0.15, 13.00, 13.38)
m.box("Stone", TU0, TU1, TV0, TV1, 13.35, 15.30)
m.box("StoneShade", TU0 - 0.18, TU1 + 0.18, TV0 - 0.18, TV1 + 0.18, 15.30, 15.68)

tf = m.wall((TU0, TV0), (TU1, TV0))
te = m.wall((TU1, TV0), (TU1, TV1))
tw = m.wall((TU0, TV1), (TU0, TV0))

# stone ground stage: arched doorway, columns and entablature
tower_door(tf, 2.05, 0.82, 0.45, 2.75, 0.85, trim=0.22, seg=10)
for wall, s in ((tf, 2.05), (te, 2.0), (tw, 2.0)):
    wall.rect("StoneLight", 0.45, 0.88, 0.52, 4.30, 0, 0.14)
    wall.rect("StoneLight", wall.len - 0.88, wall.len - 0.45, 0.52, 4.30, 0, 0.14)
    wall.rect("StoneShade", 0.36, 0.97, 0.45, 0.74, 0, 0.18)
    wall.rect("StoneShade", wall.len - 0.97, wall.len - 0.36, 0.45, 0.74, 0, 0.18)
    wall.rect("StoneShade", 0.34, 0.99, 4.00, 4.32, 0, 0.19)
    wall.rect("StoneShade", wall.len - 0.99, wall.len - 0.34, 4.00, 4.32, 0, 0.19)
    wall.rect("StoneLight", 0.0, wall.len, 4.32, 4.62, 0, 0.10)
    wall.rect("StoneShade", 0.0, wall.len, 4.62, 4.78, 0, 0.17)
for wall in (te, tw):
    arched_opening(wall, wall.len / 2, 1.45, 2.85, 0.42, 0.42, 0.18, glass="Glass", mat="StoneShade", seg=8)

# stone steps up to the doorway
m.box("Stone", 15.82, 18.68, 2.10, 3.40, 0.0, 0.15)
m.box("Stone", 15.96, 18.54, 2.50, 3.40, 0.15, 0.30)
m.box("Stone", 16.10, 18.40, 2.88, 3.40, 0.30, 0.45)

# brick upper stages: quoins, arched window and clocks
for wall in (tf, te, tw):
    quoins(wall, 5.12, 13.0, long=0.40, short=0.28, h=0.42, step=0.60, d=0.05)

arched_mullion(tf, 2.05, 5.65, 7.70, 0.75, 0.75, lights=3, rows=2, trim=0.22, seg=10)
for wall in (te, tw):
    arched_opening(wall, 2.0, 5.75, 7.75, 0.40, 0.40, 0.16, seg=8)

for wall, s in ((tf, 2.05), (te, 2.0), (tw, 2.0)):
    wall.rect("StoneShade", s - 1.05, s - 0.97, 10.30, 12.20, 0, 0.045)
    wall.rect("StoneShade", s + 0.97, s + 1.05, 10.30, 12.20, 0, 0.045)
    wall.rect("StoneShade", s - 1.05, s + 1.05, 10.30, 10.38, 0, 0.045)
    wall.rect("StoneShade", s - 1.05, s + 1.05, 12.12, 12.20, 0, 0.045)
    clock_face(wall, s, 11.25, r=0.62)

# stone belfry stage with open arches and bells
for wall, s in ((tf, 2.05), (te, 2.0), (tw, 2.0)):
    belfry_opening(wall, s, 13.65, 14.35, 0.52, 0.52, bell=True, trim=0.16, seg=8)
    wall.rect("StoneLight", 0.0, 0.30, 13.42, 15.25, 0, 0.10)
    wall.rect("StoneLight", wall.len - 0.30, wall.len, 13.42, 15.25, 0, 0.10)

# octagonal cupola, bell openings, ogee cap and weathervane
m.prism("Stone", m.ngon(8, 2.00, TU, TV, PH), 15.68, 15.95)
m.prism("StoneShade", m.ngon(8, 1.86, TU, TV, PH), 15.95, 16.12)
CR = 1.60
m.prism("Stone", m.ngon(8, CR, TU, TV, PH), 16.10, 18.55)
for i in range(8):
    a0 = PH + i * math.pi / 4
    a1 = a0 + math.pi / 4
    fw = m.wall((TU + CR * math.cos(a0), TV + CR * math.sin(a0)),
                (TU + CR * math.cos(a1), TV + CR * math.sin(a1)))
    belfry_opening(fw, fw.len / 2, 16.42, 17.35, 0.30, 0.30, bell=False, trim=0.10, d=0.10, seg=6)
m.prism("StoneShade", m.ngon(8, 1.86, TU, TV, PH), 18.45, 18.80)
m.loft("Slate", ring3(8, 1.50, TU, TV, 18.80, PH), ring3(8, 1.08, TU, TV, 19.55, PH))
m.cone("Slate", ring3(8, 1.08, TU, TV, 19.55, PH), (TU, TV, 20.65))
m.prism("Gold", m.ngon(8, 0.15, TU, TV, PH), 20.65, 20.98)
m.box("Iron", TU - 0.025, TU + 0.025, TV - 0.025, TV + 0.025, 20.65, 22.38)
m.box("Gold", TU - 0.55, TU + 0.55, TV - 0.03, TV + 0.03, 22.02, 22.08)
m.box("Gold", TU - 0.025, TU + 0.025, TV - 0.32, TV + 0.32, 22.03, 22.08)
m.prism("Gold", [(TU + 0.52, TV - 0.15), (TU + 0.52, TV + 0.15), (TU + 0.84, TV)], 22.02, 22.09)
m.prism("Gold", [(TU - 0.54, TV - 0.11), (TU - 0.54, TV + 0.11), (TU - 0.78, TV)], 22.02, 22.09)


# ------------------------------------------------------------------ forecourt, railings and banner
m.box("Pavement", 0.2, 34.5, 0.0, 0.22, 0.0, 0.07)
m.box("Grass", 0.35, 34.35, 0.55, 4.78, 0.0, 0.07)
m.box("Path", 15.55, 18.95, 0.55, 3.40, 0.0, 0.085)

RAIL_V = 0.36
m.box("BrickDark", 0.95, 14.72, 0.22, 0.50, 0.0, 0.40)
m.box("Stone", 0.95, 14.72, 0.18, 0.54, 0.40, 0.50)
m.box("BrickDark", 19.88, 33.75, 0.22, 0.50, 0.0, 0.40)
m.box("Stone", 19.88, 33.75, 0.18, 0.54, 0.40, 0.50)


def railing(u0, u1, z0, z1, spacing=0.36, rails=(0.62, 1.88)):
    n = max(1, int((u1 - u0) / spacing))
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        m.box("Iron", u - 0.022, u + 0.022, RAIL_V - 0.022, RAIL_V + 0.022, z0, z1)
        m.cone("Iron", [(u - 0.042, RAIL_V - 0.042, z1), (u + 0.042, RAIL_V - 0.042, z1),
                        (u + 0.042, RAIL_V + 0.042, z1), (u - 0.042, RAIL_V + 0.042, z1)],
               (u, RAIL_V, z1 + 0.14))
    for zr in rails:
        m.box("Iron", u0 - 0.02, u1 + 0.02, RAIL_V - 0.03, RAIL_V + 0.03, zr, zr + 0.06)


railing(0.95, 14.72, 0.50, 1.98, rails=(0.60, 1.22, 1.86))
railing(19.88, 33.75, 0.50, 1.98, rails=(0.60, 1.22, 1.86))

# closed iron gates between the taller gate piers
for i in range(13):
    u = 15.38 + i * (19.22 - 15.38) / 12
    m.box("Iron", u - 0.022, u + 0.022, RAIL_V - 0.022, RAIL_V + 0.022, 0.12, 2.15)
    m.cone("Iron", [(u - 0.042, RAIL_V - 0.042, 2.15), (u + 0.042, RAIL_V - 0.042, 2.15),
                    (u + 0.042, RAIL_V + 0.042, 2.15), (u - 0.042, RAIL_V + 0.042, 2.15)],
           (u, RAIL_V, 2.29))
for zr in (0.24, 1.14, 2.04):
    m.box("Iron", 15.35, 19.25, RAIL_V - 0.035, RAIL_V + 0.035, zr, zr + 0.06)
m.box("Iron", 17.27, 17.33, RAIL_V - 0.04, RAIL_V + 0.04, 0.10, 2.20)


def pier(cu, half, top, gate=False):
    base_h = 0.42 if gate else 0.34
    m.box("Brick", cu - half, cu + half, 0.68 - 2 * half, 0.68, 0.0, top)
    m.box("StoneShade", cu - half - 0.05, cu + half + 0.05, 0.68 - 2 * half - 0.05, 0.73, 0.0, base_h)
    m.box("Stone", cu - half - 0.08, cu + half + 0.08, 0.68 - 2 * half - 0.08, 0.76, top, top + 0.20)
    hh = half + 0.02
    cy = 0.38
    m.cone("Stone", [(cu - hh, cy - hh, top + 0.20), (cu + hh, cy - hh, top + 0.20),
                     (cu + hh, cy + hh, top + 0.20), (cu - hh, cy + hh, top + 0.20)],
           (cu, cy, top + (0.58 if gate else 0.42)))


for cu in (0.65, 7.2, 13.8, 20.9, 27.6, 34.05):
    pier(cu, 0.30, 2.18)
for cu in (15.05, 19.55):
    pier(cu, 0.33, 2.55, gate=True)

# pale "OPEN MORNING" banner tied to the railings right of the gate
bw = m.wall((21.5, 0.20), (27.5, 0.20))
bw.rect("Banner", 0.0, 6.0, 0.78, 2.08, 0.0, 0.03)
bw.rect("BannerBlue", 0.0, 6.0, 1.99, 2.08, 0.03, 0.045)
bw.rect("BannerBlue", 0.0, 6.0, 0.78, 0.86, 0.03, 0.045)
bw.rect("BannerBlue", 0.0, 0.07, 0.86, 1.99, 0.03, 0.045)
bw.rect("BannerBlue", 5.93, 6.0, 0.86, 1.99, 0.03, 0.045)

LETTERS = {
    "O": [(0, .22, 0, 1), (.78, 1, 0, 1), (.22, .78, .82, 1), (.22, .78, 0, .18)],
    "P": [(0, .22, 0, 1), (.22, 1, .82, 1), (.78, 1, .58, .82), (.22, .78, .58, .70), (0, .22, .58, .70)],
    "E": [(0, .22, 0, 1), (.22, 1, .82, 1), (.22, .78, .42, .58), (.22, 1, 0, .18)],
    "N": [(0, .22, 0, 1), (.78, 1, 0, 1), (.22, .42, .70, .9), (.38, .58, .40, .62), (.54, .78, .10, .36)],
    "M": [(0, .22, 0, 1), (.78, 1, 0, 1), (.22, .46, .52, 1), (.54, .78, .52, 1), (.36, .64, .20, .56)],
    "R": [(0, .22, 0, 1), (.22, 1, .82, 1), (.78, 1, .58, .82), (.22, .78, .58, .70), (0, .22, .58, .70),
          (.42, .62, .30, .62), (.58, .8, .06, .36)],
    "I": [(.39, .61, 0, 1), (.2, .8, .84, 1), (.2, .8, 0, .16)],
    "G": [(0, .22, 0, 1), (.78, 1, .42, 1), (.22, 1, .82, 1), (.22, .78, 0, .18), (.22, 1, .42, .58),
          (.55, .78, .42, .58), (.78, 1, 0, .42)],
}
WIDE = {"M": 1.05, "I": 0.38, "R": 0.80, "G": 0.82}


def banner_text(text, s0, z0, h, mat, d0, d1, gap=0.055, space=0.16):
    s = s0
    for ch in text:
        if ch == " ":
            s += space
            continue
        w = h * WIDE.get(ch, 0.78)
        for x0, x1, y0, y1 in LETTERS[ch]:
            bw.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + gap
    return s


banner_text("OPEN MORNING", 0.42, 1.50, 0.30, "BannerBlue", 0.03, 0.055)
# small print and a blue picture block on the right
for row, (z, segs) in enumerate(((1.20, 5), (1.04, 4))):
    x = 0.44
    for k in range(segs):
        w = 0.42 + 0.13 * ((k * 3 + row) % 3)
        bw.rect("BannerBlue", x, x + w, z, z + 0.075, 0.03, 0.05)
        x += w + 0.11
bw.rect("BannerBlue", 4.15, 5.56, 0.98, 1.84, 0.03, 0.05)
bw.rect("StoneLight", 4.32, 4.92, 1.38, 1.70, 0.05, 0.062)
bw.rect("Banner", 4.30, 5.42, 1.16, 1.28, 0.05, 0.06)
bw.rect("Banner", 4.30, 5.16, 1.02, 1.10, 0.05, 0.06)

# trees in the forecourt
tree(5.6, 2.65, 8.2, 1.95)
tree(10.9, 2.55, 8.5, 2.00)
tree(22.3, 2.65, 8.0, 1.95)
tree(29.6, 2.65, 8.4, 1.95)

m.finish("BrentwoodSchool", "BS_", ANCHOR, frame=(A[0], A[1], UX, UY))
