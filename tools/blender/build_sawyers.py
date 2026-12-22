"""Sawyers Church, Sawyers Hall Lane / Shenfield Road, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline (the church building footprint itself, OSM way
243825554). Origin = footprint centre at ground level. The entrance gable faces
north-east to Sawyers Hall Lane; the worship hall extends south-west.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from Sawyers Hall Lane and Shenfield Road)
used as a modelling reference only and not redistributed; no photo credit is
registered. It shows a modern red-brick church: a full-height glazed entrance
gable with a tall brick pier, a horizontal strip window in the brick wing beside
it, a flat dark roof over the foyer end and a grey barrel-vault roof over the
hall behind, seen from Shenfield Road. See sawyers-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.622504, 0.307015)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.095, 0.065, 0.050), .95, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "Clad":       ((0.300, 0.320, 0.340), .55, 0.35),
    "CladDark":   ((0.150, 0.160, 0.175), .60, 0.20),
    "RedPanel":   ((0.420, 0.045, 0.030), .55, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Concrete":   ((0.330, 0.320, 0.300), .95, 0),
}

RAW = [(-19.7, -1.0), (-10.0, -16.8), (19.7, 1.0), (10.1, 16.8)]  # CCW order

# local axes: u along the hall (SW gable -> NE gable), w across (SE -> NW)
C0 = (-14.85, -8.90)                    # SW gable centre, world offset
UX, UY = 0.8588, 0.5127                 # unit vector along u (NE)
VX, VY = -0.5127, 0.8588                # unit vector along w (NW)

m = Model(MATS)


def PW(u, w, z):
    return (C0[0] + UX * u + VX * w, C0[1] + UY * u + VY * w, z)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(a, b)


def sash(wall, s, w, z0, z1, cols=2, rows=3):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="White", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


def box_u(mat, u0, u1, w0, w1, z0, z1):
    """Axis-aligned box in the local (u, w) frame, emitted in world coordinates."""
    vs = [PW(u0, w0, z0), PW(u1, w0, z0), PW(u1, w1, z0), PW(u0, w1, z0),
          PW(u0, w0, z1), PW(u1, w0, z1), PW(u1, w1, z1), PW(u0, w1, z1)]
    m.solid(mat, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2),
                      (2, 6, 7, 3), (3, 7, 4, 0)])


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


# ------------------------------------------------------------------ main mass
m.prism("Brick", RAW, 0.0, 6.80)
for ei in range(4):
    w_ = edge_wall(ei)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.60, 0, 0.05)

# barrel-vault roof over the hall (SW portion), arc across the width
WSEG = [-9.1, -6.5, -3.5, 0.0, 3.5, 6.5, 9.1]


def vault_z(w):
    return 6.75 + 3.10 * math.cos(w / 9.1 * math.pi / 2)


U0, U1 = 0.05, 23.5
vs, fs = [], []


def vadd(p):
    vs.append(p)
    return len(vs) - 1


for i in range(len(WSEG) - 1):
    wa, wb = WSEG[i], WSEG[i + 1]
    za, zb = vault_z(wa), vault_z(wb)
    a = vadd(PW(U0, wa, za)); b = vadd(PW(U1, wa, za))
    c = vadd(PW(U1, wb, zb)); d = vadd(PW(U0, wb, zb))
    fs.append((a, b, c, d))
for w in (WSEG[0], WSEG[-1]):
    z = vault_z(w)
    a = vadd(PW(U0, w, z)); b = vadd(PW(U1, w, z))
    c = vadd(PW(U1, w, 6.55)); d = vadd(PW(U0, w, 6.55))
    fs.append((a, b, c, d))
m.solid("Clad", vs, fs)


def vault_cap(u, mat, flip):
    pts = [(WSEG[0], 6.55)] + [(w, vault_z(w)) for w in WSEG] + [(WSEG[-1], 6.55)]
    vs = [PW(u, w, z) for w, z in pts]
    faces = []
    for i in range(1, len(pts) - 1):
        faces.append((0, i + 1, i) if flip else (0, i, i + 1))
    m.solid(mat, vs, faces)


vault_cap(U0, "Brick", True)    # SW gable end of the vault
vault_cap(U1, "CladDark", False)

# flat foyer roof (NE portion) with overhang, tall NW pier, roof vent, apron
box_u("CladDark", 23.0, 35.1, -9.8, 9.8, 6.72, 7.18)
box_u("Brick", 33.9, 35.15, -9.45, -7.3, 0.0, 7.95)
vc = PW(28.0, 0.0, 0)
m.prism("CladDark", m.ngon(10, 1.45, vc[0], vc[1], 0), 7.18, 7.45)
blob("Clad", vc[0], vc[1], 7.55, 1.25, 1.25, 0.55, 10, 3)
box_u("Concrete", 34.7, 41.0, -7.0, 7.0, 0.0, 0.06)

# ------------------------------------------------------------------ NE entrance gable (edge 2)
g = edge_wall(2)
g.rect("GlassLite", 3.2, 11.5, 0.25, 6.15, 0, 0.07)
for ms in (3.2, 4.9, 6.6, 8.3, 10.0, 11.5):
    g.rect("White", ms - 0.05, ms + 0.05, 0.25, 6.15, 0.07, 0.13)
g.rect("White", 3.2, 11.5, 3.08, 3.22, 0.07, 0.13)
g.rect("DoorDark", 6.55, 8.45, 0.05, 2.60, 0.10, 0.16)
g.rect("Silver", 7.42, 7.48, 1.20, 1.70, 0.16, 0.20)
g.rect("Silver", 7.52, 7.58, 1.20, 1.70, 0.16, 0.20)
g.rect("RedPanel", 9.1, 10.3, 1.60, 2.50, 0.10, 0.15)
g.rect("White", 12.6, 18.0, 4.70, 5.90, 0, 0.08)
g.rect("Glass", 12.75, 17.85, 4.82, 5.78, 0.08, 0.12)
for ms in (14.4, 16.2):
    g.rect("White", ms - 0.04, ms + 0.04, 4.82, 5.78, 0.12, 0.15)

# ------------------------------------------------------------------ SW gable (edge 0)
sw = edge_wall(0)
sw.rect("White", 7.35, 11.15, 7.30, 8.90, 0, 0.10)
sw.rect("GlassLite", 7.50, 11.00, 7.45, 8.75, 0.10, 0.14)
sw.rect("White", 9.20, 9.30, 7.45, 8.75, 0.14, 0.17)
sw.rect("White", 7.50, 11.00, 8.05, 8.15, 0.14, 0.17)
sw.rect("DoorDark", 8.45, 10.05, 0.05, 2.45, 0, 0.10)
sash(sw, 4.0, 1.0, 1.30, 2.90, rows=2, cols=1)
sash(sw, 14.5, 1.0, 1.30, 2.90, rows=2, cols=1)

# ------------------------------------------------------------------ long sides
nw = edge_wall(3)  # NW long side
for s0, s1 in ((3.0, 8.0), (11.0, 16.0), (19.0, 24.0), (27.0, 32.0)):
    nw.rect("White", s0, s1, 4.80, 6.05, 0, 0.08)
    nw.rect("Glass", s0 + 0.12, s1 - 0.12, 4.92, 5.93, 0.08, 0.12)
for s in (5.5, 13.5, 21.5, 29.5):
    sash(nw, s, 1.1, 1.30, 2.90, rows=3, cols=2)

se = edge_wall(1)  # SE long side, behind the hedge
for s in (4.0, 9.0, 14.0, 19.0, 24.0, 29.0):
    sash(se, s, 1.0, 4.60, 5.90, rows=2, cols=1)
se.rect("DoorDark", 7.4, 8.9, 0.05, 2.45, 0, 0.08)
sash(se, 18.0, 1.1, 1.30, 2.90, rows=3, cols=2)
sash(se, 28.0, 1.1, 1.30, 2.90, rows=3, cols=2)

m.finish("SawyersChurch", "SW_", ANCHOR)
