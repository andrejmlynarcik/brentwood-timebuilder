"""Brentwood United Reformed Church, Library Hill, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u running from the entrance wing
through the church hall to its far gable (north-north-east) and v across the hall,
then rotated onto the game's OSM plot outline. Origin = footprint centre at ground
level. The entrance front faces south-west toward Library Hill.

Source: Stephen McKay's Geograph photo 7381477 (CC BY-SA 2.0) shows the church from
its lawn: a tall stock-brick hall with a steep slate roof and white-barged gable, a
faceted glazed lantern with a conical slate cap over the entrance wing, and a
single-storey entrance wing with a hipped slate roof, blue double doors under a
stone lintel inscribed "UNITED REFORMED CHURCH", and white multi-pane windows
either side. A small east side wing has a round-arched window.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.618579, 0.302716)  # lat, lon of the footprint centre
A = (0.0, -1.0)                 # hall south wall centre, metres from origin
UX, UY = 0.510172, 0.860072     # unit vector along the hall axis (NNE)

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.240, 0.175, 0.105), .95, 0),
    "BrickDark":  ((0.190, 0.125, 0.070), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.055, 0.062, 0.075), .75, 0.05),
    "BlueDoor":   ((0.060, 0.200, 0.500), .50, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
    "WoodDark":   ((0.090, 0.050, 0.030), .80, 0),
    "Path":       ((0.380, 0.360, 0.320), .95, 0),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
    "LeafLight":  ((0.115, 0.260, 0.070), .95, 0),
    "Trunk":      ((0.100, 0.070, 0.045), .95, 0),
}

PLOT_UV = [(-1.51, -8.93), (-0.09, -7.21), (-10.40, 1.95), (-6.94, 5.85),
           (-8.26, 7.00), (-6.03, 9.52), (-4.27, 8.08), (-0.90, 11.92),
           (12.60, 0.00), (3.41, -10.51), (2.11, -12.01)]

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
    """White multi-pane sash window with stone sill and dark lintel."""
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=False)
    wall.rect("BrickDark", s - w / 2 - 0.12, s + w / 2 + 0.12, z1 + 0.02, z1 + 0.15, 0, 0.07)
    wall.rect("Stone", s - w / 2 - 0.12, s + w / 2 + 0.12, z0 - 0.13, z0, 0, 0.15)


def lancet(wall, s, w, z0, z1, arch_h=None):
    """Round-arched window with stone surround."""
    hw = w / 2
    if arch_h is None:
        arch_h = hw
    spring = z1 - arch_h
    wall.rect("Stone", s - hw - 0.18, s - hw, z0 - 0.06, spring, 0, 0.11)
    wall.rect("Stone", s + hw, s + hw + 0.18, z0 - 0.06, spring, 0, 0.11)
    wall.arch_band(s, hw, spring, arch_h, 0.18, "Stone", 0, 0.11, 8)
    wall.rect("Stone", s - hw - 0.24, s + hw + 0.24, z0 - 0.22, z0 - 0.06, 0, 0.17)
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / 8), spring + arch_h * math.sin(math.pi * i / 8))
            for i in range(9)]
    wall.slab("Glass", pts, 0, 0.05)
    wall.rect("White", s - 0.035, s + 0.035, z0, spring + arch_h * 0.6, 0.05, 0.10)
    wall.rect("White", s - hw, s + hw, z0 + (spring - z0) / 2 - 0.04,
              z0 + (spring - z0) / 2 + 0.04, 0.05, 0.10)


def pt(c, ax, perp, along, side):
    return (c[0] + ax[0] * along + perp[0] * side, c[1] + ax[1] * along + perp[1] * side)


def block_rot(mat, c, L, W, ax, perp, z0, z1):
    corners = [pt(c, ax, perp, -L / 2, -W / 2), pt(c, ax, perp, L / 2, -W / 2),
               pt(c, ax, perp, L / 2, W / 2), pt(c, ax, perp, -L / 2, W / 2)]
    vs = [(x, y, z0) for x, y in corners] + [(x, y, z1) for x, y in corners]
    return m.solid(mat, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2),
                             (2, 6, 7, 3), (3, 7, 4, 0)])


def hip_roof(c, L, W, ax, perp, ze, zr, mat="Slate"):
    ov = 0.35
    corners = [pt(c, ax, perp, -L / 2 - ov, -W / 2 - ov), pt(c, ax, perp, L / 2 + ov, -W / 2 - ov),
               pt(c, ax, perp, L / 2 + ov, W / 2 + ov), pt(c, ax, perp, -L / 2 - ov, W / 2 + ov)]
    inset = L / 2 - (W / 2 + ov)
    R0 = pt(c, ax, perp, -inset, 0)
    R1 = pt(c, ax, perp, inset, 0)
    vs = [(x, y, ze) for x, y in corners] + [(R0[0], R0[1], zr), (R1[0], R1[1], zr)]
    m.solid(mat, vs, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def pitched_u(u0, u1, v0, v1, ze, zr):
    """Slate roof, ridge along u at mid-v (hall), gable ends as tile triangles."""
    vm = (v0 + v1) / 2
    A, B, C, D = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (u0, vm, zr), (u1, vm, zr)
    m.solid("Slate", [A, B, C, D, R0, R1],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def gable_end(wall, s0, s1, ze, za, cross=False):
    sc = (s0 + s1) / 2
    wall.poly("Brick", [(s0, ze - 0.05), (s1, ze - 0.05), (sc, za)], 0, 0.24)
    bar2d(wall, (s0, ze - 0.05), (sc, za), 0.20, "White", 0, 0.32)
    bar2d(wall, (sc, za), (s1, ze - 0.05), 0.20, "White", 0, 0.32)
    if cross:
        wall.rect("Stone", sc - 0.06, sc + 0.06, za - 0.04, za + 0.62, 0.04, 0.20)
        wall.rect("Stone", sc - 0.30, sc + 0.30, za + 0.28, za + 0.44, 0.04, 0.20)


def ring3d(cu, cv, r, z, phase, n=8):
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


def tree(cu, cv, h, spread):
    m.prism("Trunk", m.ngon(7, 0.28, cu, cv, 0.3), 0.05, h * 0.52)
    blob("LeafDark", cu, cv, h * 0.70, spread * 0.95, spread * 0.90, spread * 0.78, 8, 4)
    blob("Leaf", cu - spread * 0.45, cv + 0.15, h * 0.60, spread * 0.68, spread * 0.62, spread * 0.55, 8, 3)
    blob("LeafLight", cu + spread * 0.42, cv - 0.10, h * 0.66, spread * 0.65, spread * 0.60, spread * 0.55, 8, 3)
    blob("Leaf", cu + 0.1, cv + 0.2, h * 0.86, spread * 0.60, spread * 0.55, spread * 0.50, 7, 3)


def orient_ccw(poly):
    area = 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1]
                     - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if area > 0 else poly[::-1]


# ------------------------------------------------------------------ hall and entrance wing
m.box("Brick", -3.50, 12.20, -8.60, 8.60, 0.0, 7.60)
pitched_u(-3.62, 12.32, -9.00, 9.00, 7.55, 12.20)
hs = m.wall((-3.50, 8.60), (-3.50, -8.60))
gable_end(hs, 0.0, hs.len, 7.55, 12.20, cross=False)
hs.rect("Glass", hs.len / 2 - 0.22, hs.len / 2 + 0.22, 10.85, 11.45, 0, 0.06)
hn = m.wall((12.20, -8.60), (12.20, 8.60))
gable_end(hn, 0.0, hn.len, 7.55, 12.20, cross=True)

WING_POLY = orient_ccw([(-1.51, -8.93), (-0.09, -7.21), (-10.40, 1.95), (-6.94, 5.85),
                        (-8.26, 7.00), (-6.03, 9.52), (-4.27, 8.08), (3.41, -10.51)])
m.prism("Brick", WING_POLY, 0.0, 3.60)
m.prism("Slate", m.inset(WING_POLY, -0.30), 3.55, 3.95)
m.prism("Slate", m.inset(WING_POLY, 1.10), 3.95, 4.60)
m.prism("Slate", m.inset(WING_POLY, 2.30), 4.60, 5.25)

# east side wing with round-arched window; thin west wall bump
m.box("Brick", -1.0, 5.0, -12.0, -8.60, 0.0, 4.60)
pitched_u(-1.40, 5.40, -12.40, -8.20, 4.55, 6.30)
ew_end = m.wall((-1.0, -8.60), (-1.0, -12.0))
ew_end.poly("Brick", [(0.0, 4.55), (3.40, 4.55), (1.70, 6.30)], 0, 0.20)
ee_end = m.wall((5.0, -12.0), (5.0, -8.60))
ee_end.poly("Brick", [(0.0, 4.55), (3.40, 4.55), (1.70, 6.30)], 0, 0.20)
m.box("Brick", -6.0, -2.0, 8.60, 9.60, 0.0, 4.40)

# polygonal glazed lantern over the entrance wing, against the hall gable
LC = (-3.20, 0.0)
def oct_pts(r):
    return [(LC[0] + r * math.cos(math.radians(22.5 + 45 * k)),
             LC[1] + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


m.prism("Stone", oct_pts(3.08), 4.65, 4.95)
m.prism("Glass", oct_pts(2.90), 4.95, 8.15)
m.prism("Stone", oct_pts(3.08), 8.15, 8.35)
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    radial = (math.cos(a), math.sin(a))
    tangent = (-math.sin(a), math.cos(a))
    cpt = (LC[0] + radial[0] * 2.90, LC[1] + radial[1] * 2.90)
    block_rot("White", cpt, 0.20, 0.24, tangent, radial, 4.95, 8.15)
m.cone("Slate", ring3d(LC[0], LC[1], 3.35, 8.35, math.radians(22.5)), (LC[0], LC[1], 10.10))
m.prism("Stone", m.ngon(8, 0.14, LC[0], LC[1], 0), 10.10, 10.32)


# ------------------------------------------------------------------ windows and doors
hw_ = m.wall((12.20, 8.60), (-3.50, 8.60))
for s in (4.0, 8.0, 12.0):
    lancet(hw_, s, 1.50, 2.00, 5.80, arch_h=0.75)
he_ = m.wall((-3.50, -8.60), (12.20, -8.60))
for s in (11.0, 14.0):
    lancet(he_, s, 1.50, 2.00, 5.80, arch_h=0.75)
ew_ = m.wall((-1.0, -12.0), (5.0, -12.0))
lancet(ew_, 3.0, 1.60, 1.20, 4.00, arch_h=0.80)
ww_ = m.wall((-2.0, 9.60), (-6.0, 9.60))
lancet(ww_, 2.0, 1.20, 1.20, 3.60, arch_h=0.60)

# entrance door and flanking windows on the diagonal frontage
F_RAW = (0.748, -0.664)
PERP_IN = (0.664, 0.748)
DOOR_P = (-8.20, 0.0)
dw_a = (DOOR_P[0] - F_RAW[0] * 3.4, DOOR_P[1] - F_RAW[1] * 3.4)
dw_b = (DOOR_P[0] + F_RAW[0] * 3.4, DOOR_P[1] + F_RAW[1] * 3.4)
dw = m.wall(dw_a, dw_b)
DS = dw.len / 2
dw.rect("Stone", DS - 1.20, DS - 0.95, 0.15, 3.10, 0, 0.13)
dw.rect("Stone", DS + 0.95, DS + 1.20, 0.15, 3.10, 0, 0.13)
dw.rect("Stone", DS - 1.28, DS + 1.28, 3.10, 3.42, 0, 0.13)
dw.rect("BlueDoor", DS - 0.95, DS + 0.95, 0.15, 3.10, 0, 0.09)
dw.rect("Silver", DS - 0.035, DS + 0.035, 0.15, 3.10, 0.09, 0.13)
for bx in (-0.62, -0.31, 0.31, 0.62):
    dw.rect("Silver", DS + bx - 0.025, DS + bx + 0.025, 0.35, 2.90, 0.09, 0.12)
for hx in (-0.16, 0.16):
    dw.rect("Silver", DS + hx - 0.025, DS + hx + 0.025, 1.20, 1.70, 0.12, 0.17)
sash(dw, DS - 2.25, 1.35, 1.15, 2.95, cols=3, rows=4)
sash(dw, DS + 2.25, 1.35, 1.15, 2.95, cols=3, rows=4)
block_rot("Stone", pt(DOOR_P, F_RAW, PERP_IN, 0, -0.45), 3.0, 0.9, F_RAW, PERP_IN, 0.0, 0.16)
# short return faces either side of the door bay
for w_, sc in ((m.wall(pt(DOOR_P, F_RAW, PERP_IN, -3.4, 0), pt(DOOR_P, F_RAW, PERP_IN, -3.4, -3.4)), 1.7),
               (m.wall(pt(DOOR_P, F_RAW, PERP_IN, 3.4, -3.4), pt(DOOR_P, F_RAW, PERP_IN, 3.4, 0)), 1.7)):
    sash(w_, sc, 1.30, 1.15, 2.95, cols=3, rows=4)

# ------------------------------------------------------------------ grounds
m.prism("Grass", orient_ccw(PLOT_UV), 0.0, 0.05)
OUT = (-PERP_IN[0], -PERP_IN[1])
p_far = (DOOR_P[0] + OUT[0] * 15.0, DOOR_P[1] + OUT[1] * 15.0)
pc = [(DOOR_P[0] - F_RAW[0] * 1.6, DOOR_P[1] - F_RAW[1] * 1.6),
      (DOOR_P[0] + F_RAW[0] * 1.6, DOOR_P[1] + F_RAW[1] * 1.6),
      (p_far[0] + F_RAW[0] * 1.6, p_far[1] + F_RAW[1] * 1.6),
      (p_far[0] - F_RAW[0] * 1.6, p_far[1] - F_RAW[1] * 1.6)]
vs = [(x, y, 0.05) for x, y in pc] + [(x, y, 0.09) for x, y in pc]
m.solid("Path", vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2),
                     (2, 6, 7, 3), (3, 7, 4, 0)])
# bench and lamp posts flanking the path
bench_c = (DOOR_P[0] + OUT[0] * 6.0 - F_RAW[0] * 2.2, DOOR_P[1] + OUT[1] * 6.0 - F_RAW[1] * 2.2)
block_rot("WoodDark", bench_c, 2.2, 0.55, F_RAW, PERP_IN, 0.45, 0.54)
block_rot("WoodDark", pt(bench_c, F_RAW, PERP_IN, 0, 0.30), 2.2, 0.10, F_RAW, PERP_IN, 0.72, 1.02)
for al in (-0.9, 0.9):
    block_rot("Iron", pt(bench_c, F_RAW, PERP_IN, al, 0), 0.10, 0.45, F_RAW, PERP_IN, 0.0, 0.45)
for al in (-3.2, 3.2):
    lp = pt(DOOR_P, F_RAW, PERP_IN, al, -5.0)
    m.prism("Iron", m.ngon(8, 0.06, lp[0], lp[1], 0), 0.0, 4.1)
    block_rot("White", lp, 0.55, 0.28, F_RAW, PERP_IN, 4.1, 4.32)
for al in (-2.8, 2.8):
    bp = pt(DOOR_P, F_RAW, PERP_IN, al, -0.9)
    blob("LeafDark", bp[0], bp[1], 0.55, 0.85, 0.85, 0.55, 7, 3)
tree(-16.0, -11.0, 8.5, 2.3)
tree(-15.0, 9.0, 9.0, 2.4)
tree(14.0, -6.0, 8.0, 2.2)

m.finish("BrentwoodURC", "UR_", ANCHOR, frame=(A[0], A[1], UX, UY))
