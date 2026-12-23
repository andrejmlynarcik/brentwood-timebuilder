"""Nest Creperie, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level.

The plot is the small old two-storey red-brick house on the south side of the High
Street at the corner of New Road (west) and the chapel yard / Baytree Centre plaza
(east). The High Street frontage faces north-north-east; the New Road elevation
faces west-south-west.

Reference: current Google Street View imagery (copyright 2026, accessed December 2026
via the Street View thumbnail service, from both the High Street and the New Road
corner) used as a modelling reference only and not redistributed; no photo credit is
registered. The house is a Georgian red-brick building: a two-storey canted bay at
the east end of the front, a dark green front door in a white pedimented doorcase,
white multi-pane sash and casement windows, a pale dentil cornice with a brick
parapet and stone coping, and a brown tiled hipped roof with two dormers and a
brick chimney. The west elevation has white casement windows, blocked former
openings and the NEW ROAD enamel street plate (left blank for a later signage
pass). See nestcreperie-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.62014, 0.302007)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":         ((0.255, 0.062, 0.030), .95, 0),
    "BrickArch":     ((0.190, 0.042, 0.020), .95, 0),
    "BrickRecess":   ((0.205, 0.052, 0.028), .95, 0),
    "PlinthLight":   ((0.500, 0.460, 0.380), .90, 0),
    "White":         ((0.800, 0.790, 0.750), .55, 0),
    "WhiteShade":    ((0.600, 0.590, 0.560), .70, 0),
    "CorniceGrey":   ((0.610, 0.600, 0.560), .80, 0),
    "CopingGrey":    ((0.500, 0.490, 0.460), .85, 0),
    "SignWhite":     ((0.820, 0.820, 0.800), .45, 0),
    "SignDark":      ((0.030, 0.030, 0.030), .60, 0),
    "Glass":         ((0.030, 0.038, 0.046), .20, 0),
    "GlassLite":     ((0.095, 0.125, 0.160), .18, 0),
    "DoorGreen":     ((0.012, 0.085, 0.045), .45, 0),
    "DoorTrim":      ((0.030, 0.140, 0.075), .50, 0),
    "Brass":         ((0.450, 0.320, 0.080), .35, 0.80),
    "Tile":          ((0.190, 0.085, 0.035), .95, 0),
    "TileDark":      ((0.105, 0.046, 0.020), .95, 0),
    "ChimneyPot":    ((0.350, 0.140, 0.060), .90, 0),
    "Gutter":        ((0.025, 0.028, 0.030), .50, 0.30),
}

# Plot 202, anticlockwise from the south-west corner: SW, SE, NE, NW.
# Edge 0 (SW-SE) faces the chapel yard (south-south-east); edge 1 (SE-NE) the
# Baytree Centre plaza (east-north-east); edge 2 (NE-NW) the High Street frontage
# (north-north-east); edge 3 (NW-SW) New Road (west-south-west).
RAW = [(-3.5, -4.6), (5.5, -1.7), (3.5, 4.6), (-5.5, 1.8)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    return m.wall(RAW[i], RAW[(i + 1) % len(RAW)])


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    return (dx / L, dy / L)


def line_isect(p, u, q, v):
    det = u[0] * v[1] - u[1] * v[0]
    t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / det
    return (p[0] + t * u[0], p[1] + t * u[1])


def edge_line(i, off):
    a, b = RAW[i], RAW[(i + 1) % len(RAW)]
    u = unit(a, b)
    n = (u[1], -u[0])
    return ((a[0] + n[0] * off, a[1] + n[1] * off), u)


# ------------------------------------------------------------------ walls and plinth
m.prism("Brick", RAW, 0.0, 6.00)
m.ring("CopingGrey", RAW, -0.09, 0.01, 6.00, 6.10)
m.ring("PlinthLight", RAW, -0.05, 0.01, 0.0, 0.44)

fw = edge_wall(2)   # front: s = 0 at NE (east) corner -> 9.43 at NW (west) corner
ww = edge_wall(3)   # west:  s = 0 at NW corner -> 6.71 at SW corner
sw = edge_wall(0)   # south/yard side: s = 0 at SW -> 9.46 at SE
ew = edge_wall(1)   # east/plaza side:  s = 0 at SE -> 6.61 at NE


# ------------------------------------------------------------------ window helpers
def casement(w_, s, wd, z0, z1, lights=2, rows=3, cols=2, glass="Glass",
             frame="White", t=0.065, bar=0.024, depth=0.10, sill=True, head=False):
    """White-painted multi-light casement window in a wall face."""
    a, b = s - wd / 2, s + wd / 2
    w_.rect(glass, a + 0.03, b - 0.03, z0 + 0.03, z1 - 0.03, 0.0, 0.028)
    lw = (wd - 2 * t - (lights - 1) * 0.085) / lights
    for i in range(lights):
        la = a + t + i * (lw + 0.085)
        lb = la + lw
        for c in range(1, cols):
            x = la + lw * c / cols
            w_.rect(frame, x - bar / 2, x + bar / 2, z0 + t, z1 - t, 0.0, depth - 0.018)
        for r in range(1, rows):
            z = z0 + t + (z1 - z0 - 2 * t) * r / rows
            w_.rect(frame, la, lb, z - bar / 2, z + bar / 2, 0.0, depth - 0.012)
    w_.rect(frame, a, a + t, z0, z1, 0.0, depth)
    w_.rect(frame, b - t, b, z0, z1, 0.0, depth)
    w_.rect(frame, a, b, z0, z0 + t, 0.0, depth)
    w_.rect(frame, a, b, z1 - t, z1, 0.0, depth)
    for i in range(lights - 1):
        mc = a + t + (i + 1) * lw + i * 0.085 + 0.0425
        w_.rect(frame, mc - 0.0425, mc + 0.0425, z0 + t, z1 - t, 0.0, depth + 0.02)
    if sill:
        w_.rect(frame, a - 0.14, b + 0.14, z0 - 0.16, z0, 0.0, 0.16)
    if head:
        w_.rect(frame, a - 0.10, b + 0.10, z1, z1 + 0.11, 0.0, 0.12)


def sash6x6(w_, s, wd, z0, z1, glass="Glass"):
    """Six-over-six white sash window in a white painted timber surround."""
    w_.window(s, wd, z0, z1, glass=glass, frame="White", trim="White",
              cols=2, rows=6, t=0.055, depth=0.10, sill=True)
    w_.rect("White", s - wd / 2 - 0.085, s - wd / 2, z0, z1 + 0.09, 0.0, 0.085)
    w_.rect("White", s + wd / 2, s + wd / 2 + 0.085, z0, z1 + 0.09, 0.0, 0.085)
    w_.rect("White", s - wd / 2 - 0.105, s + wd / 2 + 0.105, z1, z1 + 0.10, 0.0, 0.10)


def glaze_grid(w_, z0, z1, cols, rows, margin, glass, bar=0.024, thick=0.058):
    """Glazing grid laid over a white-painted frame face (bay and dormer fronts)."""
    a, b = margin, w_.len - margin
    w_.rect(glass, a, b, z0, z1, 0.0, 0.022)
    d_bar = 0.066
    w_.rect("White", a - 0.055, a, z0 - 0.055, z1 + 0.055, 0.0, d_bar)
    w_.rect("White", b, b + 0.055, z0 - 0.055, z1 + 0.055, 0.0, d_bar)
    w_.rect("White", a - 0.055, b + 0.055, z0 - 0.055, z0, 0.0, d_bar)
    w_.rect("White", a - 0.055, b + 0.055, z1, z1 + 0.055, 0.0, d_bar)
    for i in range(1, cols):
        c = a + (b - a) * i / cols
        if cols % 2 == 0 and i == cols // 2:
            w_.rect("White", c - thick / 2, c + thick / 2, z0, z1, 0.0, d_bar + 0.012)
        else:
            w_.rect("White", c - bar / 2, c + bar / 2, z0, z1, 0.0, d_bar)
    for j in range(1, rows):
        c = z0 + (z1 - z0) * j / rows
        w_.rect("White", a, b, c - bar / 2, c + bar / 2, 0.0, d_bar)


# ------------------------------------------------------------------ front facade
# Dentil cornice (pale grey stone/wood) along the top of the first-floor wall.
fw.rect("CorniceGrey", 0.02, 9.41, 4.92, 5.04, 0.0, 0.10)
N_CORN = 41
for k in range(N_CORN):
    c = 0.03 + (9.40 - 0.03) * (k + 0.5) / N_CORN
    fw.rect("CorniceGrey", c - 0.048, c + 0.048, 5.04, 5.17, 0.0, 0.18)
fw.rect("CorniceGrey", 0.0, 9.43, 5.17, 5.36, 0.0, 0.28)
# short return of the cornice round the west corner
ww.rect("CorniceGrey", 0.0, 0.18, 4.92, 5.04, 0.0, 0.10)
ww.rect("CorniceGrey", 0.0, 0.18, 5.17, 5.36, 0.0, 0.28)

# --- canted two-storey bay at the east (left) end, wall coordinates (s, d)
BAY_A, BAY_B, BAY_C, BAY_D = (0.85, 0.0), (1.30, 0.55), (2.80, 0.55), (3.25, 0.0)


def bay_pt(sd, z=0.0):
    x, y, _ = fw.p(sd[0], z, sd[1])
    return (x, y)


BAY = [bay_pt(BAY_A), bay_pt(BAY_B), bay_pt(BAY_C), bay_pt(BAY_D)]
m.prism("PlinthLight", BAY, 0.0, 0.45)
m.prism("Brick", BAY, 0.45, 0.80)
m.prism("White", BAY, 0.80, 2.44)
m.prism("Brick", BAY, 2.44, 3.20)
m.prism("White", BAY, 3.20, 5.36)

bay_faces = [
    (m.wall(bay_pt(BAY_A), bay_pt(BAY_B)), 2),   # east cant
    (m.wall(bay_pt(BAY_B), bay_pt(BAY_C)), 4),   # front centre face
    (m.wall(bay_pt(BAY_C), bay_pt(BAY_D)), 2),   # west cant
]
for face, cols in bay_faces:
    L = face.len
    mg = 0.085 if cols == 2 else 0.09
    glaze_grid(face, 0.86, 2.20, cols, 3, mg, "GlassLite")
    glaze_grid(face, 3.42, 4.78, cols, 3, mg, "Glass")
    for z0, z1, d in ((2.22, 2.44, 0.11), (3.20, 3.33, 0.13), (4.80, 4.96, 0.13)):
        face.rect("White", -0.025, L + 0.025, z0, z1, 0.0, d)
    face.rect("White", -0.02, L + 0.02, 0.80, 0.91, 0.0, 0.08)
    # bay dentil cornice, aligned with the main cornice
    face.rect("White", -0.03, L + 0.03, 4.94, 5.06, 0.0, 0.12)
    n = max(2, int(L / 0.22))
    for k in range(n):
        c = L * (k + 0.5) / n
        face.rect("White", c - 0.045, c + 0.045, 5.06, 5.19, 0.0, 0.21)
    face.rect("White", -0.04, L + 0.04, 5.19, 5.36, 0.0, 0.31)
# cellar vent on the bay's stone base
bay_faces[1][0].rect("Gutter", 0.64, 0.86, 0.18, 0.32, 0.0, 0.025)

# --- small ground-floor window, 3 x 3 panes, under a brick segmental arch
casement(fw, 4.17, 0.96, 0.95, 2.22, lights=1, rows=3, cols=3, glass="GlassLite",
         sill=True, head=False)
fw.arch_band(4.17, 0.50, 2.22, 0.19, 0.13, "BrickArch", 0.0, 0.045)

# --- front door in a white pedimented doorcase
DS = 5.50   # door centre along the frontage
fw.rect("DoorGreen", DS - 0.45, DS + 0.45, 0.03, 2.04, 0.0, 0.085)
fw.rect("Glass", DS - 0.29, DS + 0.29, 1.20, 1.84, 0.085, 0.103)
fw.rect("DoorGreen", DS - 0.015, DS + 0.015, 1.20, 1.84, 0.085, 0.108)
fw.rect("DoorGreen", DS - 0.29, DS + 0.29, 1.50, 1.535, 0.085, 0.108)
fw.rect("DoorTrim", DS - 0.35, DS - 0.03, 0.26, 0.78, 0.085, 0.102)
fw.rect("DoorTrim", DS + 0.03, DS + 0.35, 0.26, 0.78, 0.085, 0.102)
fw.rect("DoorTrim", DS - 0.35, DS - 0.03, 0.92, 1.08, 0.085, 0.102)
fw.rect("DoorTrim", DS + 0.03, DS + 0.35, 0.92, 1.08, 0.085, 0.102)
fw.rect("Brass", DS - 0.14, DS + 0.14, 0.875, 0.94, 0.085, 0.108)       # letterbox
fw.rect("Brass", DS + 0.33, DS + 0.39, 0.94, 1.02, 0.085, 0.13)         # knob
# doorcase: jambs, pilasters, entablature and pediment
fw.rect("White", DS - 0.52, DS - 0.45, 0.0, 2.06, 0.0, 0.11)
fw.rect("White", DS + 0.45, DS + 0.52, 0.0, 2.06, 0.0, 0.11)
fw.rect("White", DS - 0.75, DS - 0.53, 0.0, 2.06, 0.0, 0.15)
fw.rect("White", DS + 0.53, DS + 0.75, 0.0, 2.06, 0.0, 0.15)
fw.rect("White", DS - 0.79, DS + 0.79, 2.06, 2.15, 0.0, 0.17)
fw.rect("White", DS - 0.84, DS + 0.84, 2.15, 2.31, 0.0, 0.22)
fw.poly("White", [(DS - 0.78, 2.31), (DS + 0.78, 2.31), (DS, 2.82)], 0.0, 0.15)
fw.poly("WhiteShade", [(DS - 0.56, 2.335), (DS + 0.56, 2.335), (DS, 2.71)], 0.15, 0.165)

# --- wide three-light casement window west of the door, under a white canopy
casement(fw, 7.55, 2.02, 0.94, 2.26, lights=3, rows=3, cols=2, glass="GlassLite",
         sill=True, head=False)
fw.rect("White", 6.38, 8.72, 2.27, 2.46, 0.0, 0.15)
fw.rect("White", 6.34, 8.76, 2.42, 2.50, 0.0, 0.18)
fw.rect("White", 6.38, 6.50, 1.78, 2.27, 0.0, 0.11)
fw.rect("White", 8.60, 8.72, 1.78, 2.27, 0.0, 0.11)

# --- first-floor sash windows
sash6x6(fw, 5.60, 0.92, 3.20, 4.64)
sash6x6(fw, 8.14, 0.92, 3.20, 4.64)

# --- black iron wall-tie bracket between the bay and the first-floor sashes
fw.rect("SignDark", 4.40, 4.435, 2.92, 4.95, 0.0, 0.085)
fw.rect("SignDark", 4.24, 4.44, 4.40, 4.44, 0.0, 0.15)
fw.rect("SignDark", 4.24, 4.28, 3.44, 4.42, 0.0, 0.14)
fw.rect("SignDark", 4.40, 4.435, 2.92, 3.00, 0.0, 0.12)

# --- cellar vent grille in the plinth under the wide window
fw.rect("Gutter", 7.78, 8.38, 0.10, 0.32, 0.0, 0.075)
for k in range(5):
    s = 7.84 + 0.48 * k / 4
    fw.rect("PlinthLight", s - 0.018, s + 0.018, 0.10, 0.32, 0.075, 0.085)

# ------------------------------------------------------------------ west side (New Road)
# NEW ROAD enamel plate, left blank for the later signage pass
ww.rect("SignDark", 0.52, 1.31, 2.25, 2.47, 0.0, 0.025)
ww.rect("SignWhite", 0.56, 1.27, 2.29, 2.43, 0.025, 0.042)

# ground-floor two-light casement, below the blocked former upper opening
casement(ww, 2.22, 1.46, 0.96, 2.10, lights=2, rows=3, cols=2, glass="Glass", head=True)

# blocked former tall first-floor opening with an arched brick head and stone sill
PA, PB, PZ, PSPRING, PRISE = 1.30, 3.14, 2.56, 4.18, 0.50
P_C = (PA + PB) / 2
panel = [(PA, PZ), (PB, PZ)]
panel += [(P_C + (PB - P_C) * math.cos(math.pi * k / 12),
           PSPRING + PRISE * math.sin(math.pi * k / 12)) for k in range(0, 13)]
ww.poly("BrickRecess", panel, 0.0, 0.022)
ww.arch_band(P_C, (PB - P_C), PSPRING, PRISE, 0.13, "BrickArch", 0.0, 0.05)
ww.rect("CopingGrey", PA - 0.12, PB + 0.12, 2.40, PZ, 0.0, 0.07)

# blind arched recess (old doorway/window) in the south bay
B_C, B_HW, B_Z0, B_SPR, B_RISE = 4.42, 0.63, 0.52, 2.04, 0.52
recess = [(B_C - B_HW, B_Z0), (B_C + B_HW, B_Z0)]
recess += [(B_C + B_HW * math.cos(math.pi * k / 12),
            B_SPR + B_RISE * math.sin(math.pi * k / 12)) for k in range(0, 13)]
ww.poly("BrickRecess", recess, 0.0, 0.012)
ww.rect("BrickArch", B_C - B_HW - 0.14, B_C - B_HW, B_Z0, B_SPR, 0.0, 0.05)
ww.rect("BrickArch", B_C + B_HW, B_C + B_HW + 0.14, B_Z0, B_SPR, 0.0, 0.05)
ww.arch_band(B_C, B_HW, B_SPR, B_RISE, 0.14, "BrickArch", 0.0, 0.05)
for sg in (-1, 1):   # pale stone springers and keystone
    ww.rect("PlinthLight", B_C + sg * 0.70 - 0.08, B_C + sg * 0.70 + 0.08,
            B_SPR - 0.06, B_SPR + 0.12, 0.0, 0.065)
ww.rect("PlinthLight", B_C - 0.09, B_C + 0.09, B_SPR + B_RISE - 0.02,
        B_SPR + B_RISE + 0.19, 0.0, 0.065)

# first-floor two-light casement over the blind arch
casement(ww, B_C, 1.46, 3.22, 4.64, lights=2, rows=3, cols=2, glass="Glass",
         sill=True, head=False)

# ------------------------------------------------------------------ south (chapel yard) side
for s in (2.55, 6.75):
    casement(sw, s, 1.40, 0.98, 2.10, lights=2, rows=3, cols=2, glass="GlassLite", head=True)
    sash6x6(sw, s, 0.90, 3.20, 4.64)

# ------------------------------------------------------------------ east (plaza) side
for s in (1.95, 4.75):
    casement(ew, s, 1.40, 0.98, 2.10, lights=2, rows=3, cols=2, glass="GlassLite", head=True)
    sash6x6(ew, s, 0.90, 3.20, 4.64)

# ------------------------------------------------------------------ hipped tiled roof
# Eaves ring: flush-ish at the front (hidden behind the parapet), overhanging on
# the sides and rear. Front eave line is shifted 0.15 m back from the wall face.
l0 = edge_line(0, 0.32)     # rear/south eave
l1 = edge_line(1, 0.32)     # east eave
l2 = edge_line(2, -0.15)    # front/north eave (behind the parapet)
l3 = edge_line(3, 0.32)     # west eave
R_SW = line_isect(l3[0], l3[1], l0[0], l0[1])
R_SE = line_isect(l0[0], l0[1], l1[0], l1[1])
R_NE = line_isect(l1[0], l1[1], l2[0], l2[1])
R_NW = line_isect(l2[0], l2[1], l3[0], l3[1])

ZEAVE, ZRIDGE = 5.76, 8.62
u_fr = unit(RAW[2], RAW[3])             # east -> west along the front
u2 = u_fr
n_front = (u2[1], -u2[0])               # outward (north-ish)
inward = (-n_front[0], -n_front[1])
depth = (R_SE[0] - R_NE[0]) * inward[0] + (R_SE[1] - R_NE[1]) * inward[1]
m_e = ((R_SE[0] + R_NE[0]) / 2, (R_SE[1] + R_NE[1]) / 2)
m_w = ((R_SW[0] + R_NW[0]) / 2, (R_SW[1] + R_NW[1]) / 2)
R_E = (m_e[0] + u2[0] * depth / 2, m_e[1] + u2[1] * depth / 2)
R_W = (m_w[0] - u2[0] * depth / 2, m_w[1] - u2[1] * depth / 2)

m.solid(
    "Tile",
    [(*R_SW, ZEAVE), (*R_SE, ZEAVE), (*R_NE, ZEAVE), (*R_NW, ZEAVE),
     (*R_E, ZRIDGE), (*R_W, ZRIDGE)],
    [(2, 3, 5, 4), (0, 1, 4, 5), (3, 0, 5), (1, 2, 4), (0, 1, 2, 3)],
)
rw = m.wall(R_E, R_W)
rw.rect("TileDark", -0.04, rw.len + 0.04, 8.55, 8.68, -0.12, 0.12)
for a, b in ((R_SW, R_SE), (R_SE, R_NE), (R_NW, R_SW)):
    gw = m.wall(a, b)
    gw.rect("Gutter", 0.0, gw.len, 5.66, 5.80, 0.0, 0.06)

# ------------------------------------------------------------------ dormers
def dormer(sc, w=1.12):
    s0, s1 = sc - w / 2, sc + w / 2
    df = -0.46
    fw.rect("White", s0, s0 + 0.05, 6.06, 7.16, -1.9, df - 0.02)
    fw.rect("White", s1 - 0.05, s1, 6.06, 7.16, -1.9, df - 0.02)
    fw.rect("White", s0, s1, 6.06, 7.16, df - 0.06, df)
    face = m.wall(fw.p(s0, 0.0, df)[:2], fw.p(s1, 0.0, df)[:2])
    for k in range(2):
        a = w * k / 2 + 0.105
        b = w * (k + 1) / 2 - 0.105
        face.rect("Glass", a, b, 6.18, 7.02, 0.0, 0.025)
        face.rect("White", a - 0.05, a, 6.13, 7.07, 0.0, 0.07)
        face.rect("White", b, b + 0.05, 6.13, 7.07, 0.0, 0.07)
        face.rect("White", a - 0.05, b + 0.05, 6.13, 6.18, 0.0, 0.07)
        face.rect("White", a - 0.05, b + 0.05, 7.02, 7.07, 0.0, 0.07)
        face.rect("White", (a + b) / 2 - 0.018, (a + b) / 2 + 0.018, 6.18, 7.02, 0.0, 0.06)
        for j in (1, 2):
            z = 6.18 + (7.02 - 6.18) * j / 3
            face.rect("White", a, b, z - 0.018, z + 0.018, 0.0, 0.06)
    face.rect("White", w / 2 - 0.06, w / 2 + 0.06, 6.13, 7.07, 0.0, 0.085)
    fw.rect("White", s0 - 0.08, s1 + 0.08, 6.03, 6.12, -0.62, -0.36)
    fw.slab("Tile", [(s0 - 0.10, 7.12), (s1 + 0.10, 7.12), (sc, 7.66)], -1.9, df + 0.04)


dormer(2.68)
dormer(6.75)

# ------------------------------------------------------------------ chimney
fw.rect("Brick", 2.45, 3.30, 6.90, 9.15, -4.15, -3.40)
fw.rect("CopingGrey", 2.37, 3.38, 9.15, 9.26, -4.22, -3.33)
fw.rect("ChimneyPot", 2.55, 2.78, 9.26, 9.60, -3.98, -3.75)
fw.rect("ChimneyPot", 3.00, 3.23, 9.26, 9.56, -3.98, -3.75)

m.finish("NestCreperie", "NC_", ANCHOR)
