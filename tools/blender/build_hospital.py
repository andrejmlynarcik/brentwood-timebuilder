"""Brentwood Community Hospital, Crescent Drive, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline (OpenStreetMap way 122850043, building=hospital).
The complex is a bent arrangement of two-storey brown-brick ranges around a
courtyard: a long north-east range facing Crescent Drive, a west range, a
south-east annex and a small inner wing.

Source: John Winfield's Geograph photo 22892 (CC BY-SA 2.0) shows the north-east
range from its car park: brown brick with white sash windows on two floors, a stone
sill band, a central projecting entrance bay with a triangular pediment, stone
quoins and a canopy hood over the door, and a brown tile hipped roof with white
dormers. The game's landmark photo is the same image.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.623308, 0.316522)  # lat, lon of the plot centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.155, 0.052, 0.033), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "StoneDark":  ((0.42, 0.40, 0.34), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "RoofTile":   ((0.105, 0.045, 0.028), .92, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Concrete":   ((0.330, 0.320, 0.300), .95, 0),
    "Path":       ((0.420, 0.400, 0.360), .95, 0),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
    "LeafLight":  ((0.115, 0.260, 0.070), .95, 0),
    "Trunk":      ((0.100, 0.070, 0.045), .95, 0),
}

PLOT = [(-37.9, -54.8), (-35.5, -26.6), (-30.3, -27.1), (-30.4, -30.0),
        (-25.7, -30.1), (-22.7, -17.8), (-29.7, -15.5), (-30.8, -18.1),
        (-33.9, -17.0), (-24.7, 7.7), (-23.6, 6.7), (-13.7, 20.3),
        (-10.5, 20.9), (3.6, 11.9), (2.4, 10.3), (18.7, -1.3), (20.0, 0.4),
        (33.2, -8.7), (35.5, -11.5), (32.7, -13.9), (31.9, -13.2),
        (22.2, -21.0), (28.3, -39.6), (44.4, -26.3), (44.9, -27.0),
        (49.7, -23.0), (50.0, -23.5), (63.9, -11.9), (48.9, 6.2),
        (22.5, 25.3), (24.2, 27.6), (19.0, 31.0), (17.3, 29.0),
        (-7.3, 46.3), (-16.6, 44.7), (-38.0, 14.8), (-40.6, 15.6),
        (-41.6, 12.4), (-38.9, 11.5), (-48.8, -15.5), (-46.8, -16.4),
        (-48.1, -21.4), (-50.1, -21.3), (-52.5, -47.2), (-57.4, -43.6),
        (-59.5, -46.5), (-50.8, -53.9)]

m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def frame_of(a, b):
    """Unit axis (a->b) and its left perpendicular for a block between points a, b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    return (ux, uy), (-uy, ux), ln


def pt(c, ax, perp, along, side):
    return (c[0] + ax[0] * along + perp[0] * side, c[1] + ax[1] * along + perp[1] * side)


def block_rot(mat, c, L, W, ax, perp, z0, z1):
    """Rectangular block centred on c, L along ax, W along perp."""
    corners = [pt(c, ax, perp, -L / 2, -W / 2), pt(c, ax, perp, L / 2, -W / 2),
               pt(c, ax, perp, L / 2, W / 2), pt(c, ax, perp, -L / 2, W / 2)]
    vs = [(x, y, z0) for x, y in corners] + [(x, y, z1) for x, y in corners]
    return m.solid(mat, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2),
                             (2, 6, 7, 3), (3, 7, 4, 0)])


def hip_roof(c, L, W, ax, perp, ze, zr):
    """Brown tile hipped roof over a rotated block."""
    ov = 0.35
    corners = [pt(c, ax, perp, -L / 2 - ov, -W / 2 - ov), pt(c, ax, perp, L / 2 + ov, -W / 2 - ov),
               pt(c, ax, perp, L / 2 + ov, W / 2 + ov), pt(c, ax, perp, -L / 2 - ov, W / 2 + ov)]
    inset = L / 2 - (W / 2 + ov)
    R0 = pt(c, ax, perp, -inset, 0)
    R1 = pt(c, ax, perp, inset, 0)
    vs = [(x, y, ze) for x, y in corners] + [(R0[0], R0[1], zr), (R1[0], R1[1], zr)]
    m.solid("RoofTile", vs, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def sash(wall, s, w, z0, z1, sill=True, lintel=True):
    """White sash window with stone sill and dark lintel."""
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=2, rows=3,
                t=0.075, depth=0.09, sill=False)
    if lintel:
        wall.rect("BrickDark", s - w / 2 - 0.12, s + w / 2 + 0.12, z1 + 0.02, z1 + 0.16, 0, 0.07)
    if sill:
        wall.rect("Stone", s - w / 2 - 0.12, s + w / 2 + 0.12, z0 - 0.13, z0, 0, 0.15)


def dormer(c, ax, perp, along, side_face):
    """White dormer poking from the front roof slope at axis offset `along`."""
    base = pt(c, ax, perp, along, side_face)
    # body
    block_rot("Brick", pt(base, ax, perp, 0, -0.4), 2.3, 2.0, ax, perp, 6.55, 8.35)
    # window: white frame box proud of the front face, dark glass in front of it
    block_rot("White", pt(base, ax, perp, 0, 0.62), 2.0, 0.14, ax, perp, 7.05, 8.25)
    block_rot("Glass", pt(base, ax, perp, 0, 0.70), 1.75, 0.10, ax, perp, 7.20, 8.10)
    # pitched cap: triangular cross-section in (along, z) extruded across perp
    def P(al, si, z):
        q = pt(base, ax, perp, al, si)
        return (q[0], q[1], z)
    vs = [P(-1.35, 0.85, 8.35), P(1.35, 0.85, 8.35), P(0, 0.85, 9.05),
          P(-1.35, -1.15, 8.35), P(1.35, -1.15, 8.35), P(0, -1.15, 9.05)]
    m.solid("RoofTile", vs, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])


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


# ------------------------------------------------------------------ north-east range (photo frontage)
NEA, NEP, NE_LEN = frame_of((-7.3, 46.3), (63.9, -11.9))
NE_C = pt((28.3, 17.2), NEA, NEP, 0, -7.5)
NE_L, NE_W, NE_E = 88.0, 15.0, 6.80
block_rot("Brick", NE_C, NE_L, NE_W, NEA, NEP, 0.0, NE_E)
hip_roof(NE_C, NE_L, NE_W, NEA, NEP, NE_E - 0.05, 9.40)

F_SE = pt(NE_C, NEA, NEP, NE_L / 2, NE_W / 2)
F_NW = pt(NE_C, NEA, NEP, -NE_L / 2, NE_W / 2)
nf = m.wall(F_SE, F_NW)
nf.rect("BrickDark", 4.0, NE_L - 4.0, 0.0, 0.70, 0, 0.05)
nf.rect("Stone", 4.0, NE_L - 4.0, 3.90, 4.12, 0, 0.07)
k = 0
while True:
    s = 5.0 + 4.4 * k
    if s > NE_L - 4.0:
        break
    if abs(s - NE_L / 2) > 4.4:
        sash(nf, s, 1.15, 1.15, 3.05)
        sash(nf, s, 1.15, 4.20, 6.05)
    k += 1
B_NW = pt(NE_C, NEA, NEP, -NE_L / 2, -NE_W / 2)
B_SE = pt(NE_C, NEA, NEP, NE_L / 2, -NE_W / 2)
nb = m.wall(B_NW, B_SE)
s = 5.0
while s < NE_L - 4.0:
    sash(nb, s, 1.00, 1.15, 3.00, sill=False, lintel=False)
    sash(nb, s, 1.00, 4.20, 5.95, sill=False, lintel=False)
    s += 5.5
ne_end = m.wall(pt(NE_C, NEA, NEP, NE_L / 2, -NE_W / 2), F_SE)
for s in (4.5, 10.5):
    sash(ne_end, s, 1.05, 1.15, 3.05, sill=False, lintel=False)
    sash(ne_end, s, 1.05, 4.20, 6.05, sill=False, lintel=False)

# pedimented central entrance bay
BAY_C = pt(NE_C, NEA, NEP, 0, NE_W / 2 - 0.3)
block_rot("Brick", BAY_C, 7.2, 2.6, NEA, NEP, 0.0, NE_E)
hip_roof(BAY_C, 7.2, 2.6, NEA, NEP, NE_E - 0.05, 7.60)
bf = m.wall(pt(BAY_C, NEA, NEP, 3.6, 1.3), pt(BAY_C, NEA, NEP, -3.6, 1.3))
BS = bf.len / 2
bf.rect("BrickDark", 0.0, bf.len, 0.0, 0.70, 0, 0.05)
bf.rect("Stone", 0.0, bf.len, 3.90, 4.12, 0, 0.07)
for s in (1.35, BS, 5.85):
    sash(bf, s, 1.05, 4.25, 6.05)
for s in (1.35, 5.85):
    sash(bf, s, 0.95, 1.20, 3.00)
bf.rect("Stone", BS - 1.12, BS - 0.88, 0.20, 3.35, 0, 0.13)
bf.rect("Stone", BS + 0.88, BS + 1.12, 0.20, 3.35, 0, 0.13)
bf.rect("Stone", BS - 1.12, BS + 1.12, 3.35, 3.58, 0, 0.13)
bf.rect("DoorDark", BS - 0.88, BS + 0.88, 0.20, 3.35, 0.05, 0.10)
bf.rect("Silver", BS - 0.30, BS - 0.24, 1.30, 1.90, 0.10, 0.15)
bf.rect("Silver", BS + 0.24, BS + 0.30, 1.30, 1.90, 0.10, 0.15)
# quoins and pediment
qk = 0
for zq in [0.85 + 0.55 * j for j in range(11)]:
    mat = "Stone" if qk % 2 == 0 else "StoneDark"
    wdt = 0.40 if qk % 2 == 0 else 0.28
    bf.rect(mat, 0.0, wdt, zq, zq + 0.48, 0, 0.09)
    bf.rect(mat, bf.len - wdt, bf.len, zq, zq + 0.48, 0, 0.09)
    qk += 1
bf.poly("Brick", [(0.15, NE_E - 0.05), (bf.len - 0.15, NE_E - 0.05), (BS, 8.55)], 0, 0.24)
bar2d(bf, (0.15, NE_E - 0.05), (BS, 8.55), 0.20, "Stone", 0, 0.32)
bar2d(bf, (BS, 8.55), (bf.len - 0.15, NE_E - 0.05), 0.20, "Stone", 0, 0.32)
# canopy hood over the door on stone brackets
hood_c = pt(BAY_C, NEA, NEP, 0, 1.9)
block_rot("Stone", hood_c, 3.4, 1.3, NEA, NEP, 3.30, 3.52)
for al in (-1.35, 1.35):
    block_rot("Stone", pt(BAY_C, NEA, NEP, al, 1.55), 0.22, 0.7, NEA, NEP, 2.85, 3.30)
block_rot("Stone", pt(BAY_C, NEA, NEP, 0, 1.45), 4.4, 0.5, NEA, NEP, 0.0, 0.22)

# dormers on the NE slope, including one over the entrance
for al in (-32.0, -21.0, -10.0, 0.0, 10.0, 21.0, 32.0):
    dormer(NE_C, NEA, NEP, al, NE_W / 2 - 1.6)


# ------------------------------------------------------------------ west range, corner, annex, inner wing
WA, WP, W_LEN = frame_of((-14.0, 42.0), (-47.0, -50.0))
W_C = (-30.5, -4.0)
W_L, W_W, W_E = 94.0, 14.0, 6.80
block_rot("Brick", W_C, W_L, W_W, WA, WP, 0.0, W_E)
hip_roof(W_C, W_L, W_W, WA, WP, W_E - 0.05, 9.30)
for sgn, lst in ((1, (7.0, 19.0, 31.0, 43.0, 55.0, 67.0, 79.0)),
                 (-1, (7.0, 19.0, 31.0, 43.0, 55.0, 67.0, 79.0))):
    if sgn > 0:
        w_ = m.wall(pt(W_C, WA, WP, W_L / 2, W_W / 2), pt(W_C, WA, WP, -W_L / 2, W_W / 2))
    else:
        w_ = m.wall(pt(W_C, WA, WP, -W_L / 2, -W_W / 2), pt(W_C, WA, WP, W_L / 2, -W_W / 2))
    w_.rect("BrickDark", 3.0, W_L - 3.0, 0.0, 0.70, 0, 0.05)
    w_.rect("Stone", 3.0, W_L - 3.0, 3.90, 4.12, 0, 0.07)
    for s in lst:
        sash(w_, s, 1.05, 1.15, 3.00, sill=False, lintel=False)
        sash(w_, s, 1.05, 4.20, 5.95, sill=False, lintel=False)
wend = m.wall(pt(W_C, WA, WP, W_L / 2, -W_W / 2), pt(W_C, WA, WP, W_L / 2, W_W / 2))
for s in (4.0, 10.0):
    sash(wend, s, 1.0, 1.15, 3.00, sill=False, lintel=False)
    sash(wend, s, 1.0, 4.20, 5.95, sill=False, lintel=False)
for al in (-35.0, -17.0, 17.0, 35.0):
    dormer(W_C, WA, WP, al, W_W / 2 - 1.6)

# corner block joining the two ranges, with a pyramidal roof
COR_C = (-11.0, 40.0)
block_rot("Brick", COR_C, 17.0, 17.0, NEA, NEP, 0.0, 6.80)
corners = [pt(COR_C, NEA, NEP, -8.85, -8.85), pt(COR_C, NEA, NEP, 8.85, -8.85),
           pt(COR_C, NEA, NEP, 8.85, 8.85), pt(COR_C, NEA, NEP, -8.85, 8.85)]
m.solid("RoofTile", [(x, y, 6.75) for x, y in corners] + [(COR_C[0], COR_C[1], 9.60)],
        [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)])

# south-east annex
EA, EP, E_LEN = frame_of((32.0, -16.0), (55.0, -27.0))
E_C = (43.5, -21.5)
E_L, E_W = 24.0, 13.0
block_rot("Brick", E_C, E_L, E_W, EA, EP, 0.0, 6.80)
hip_roof(E_C, E_L, E_W, EA, EP, 6.75, 9.00)
for w_ in (m.wall(pt(E_C, EA, EP, E_L / 2, E_W / 2), pt(E_C, EA, EP, -E_L / 2, E_W / 2)),
           m.wall(pt(E_C, EA, EP, -E_L / 2, -E_W / 2), pt(E_C, EA, EP, E_L / 2, -E_W / 2))):
    w_.rect("BrickDark", 2.0, E_L - 2.0, 0.0, 0.70, 0, 0.05)
    for s in (4.0, 9.0, 14.0, 19.0):
        sash(w_, s, 1.0, 1.15, 3.00, sill=False, lintel=False)
        sash(w_, s, 1.0, 4.20, 5.95, sill=False, lintel=False)
eend = m.wall(pt(E_C, EA, EP, E_L / 2, -E_W / 2), pt(E_C, EA, EP, E_L / 2, E_W / 2))
for s in (4.0, 9.0):
    sash(eend, s, 1.0, 1.15, 3.00, sill=False, lintel=False)
    sash(eend, s, 1.0, 4.20, 5.95, sill=False, lintel=False)

# small inner wing pointing into the courtyard
TA = (0.982, -0.191)
TP = (0.191, 0.982)
T_C = (-28.0, -18.0)
block_rot("Brick", T_C, 11.0, 8.0, TA, TP, 0.0, 6.00)
hip_roof(T_C, 11.0, 8.0, TA, TP, 5.95, 7.60)
tw_ = m.wall(pt(T_C, TA, TP, 5.5, 4.0), pt(T_C, TA, TP, -5.5, 4.0))
for s in (3.0, 8.0):
    sash(tw_, s, 0.95, 1.15, 2.90, sill=False, lintel=False)
    sash(tw_, s, 0.95, 3.90, 5.40, sill=False, lintel=False)
tend = m.wall(pt(T_C, TA, TP, 5.5, -4.0), pt(T_C, TA, TP, 5.5, 4.0))
sash(tend, 4.0, 0.95, 1.15, 2.90, sill=False, lintel=False)
sash(tend, 4.0, 0.95, 3.90, 5.40, sill=False, lintel=False)

# ------------------------------------------------------------------ grounds
m.prism("Grass", PLOT, 0.0, 0.05)
block_rot("Concrete", pt(NE_C, NEA, NEP, 0, NE_W / 2 + 9.5), NE_L - 8.0, 19.0, NEA, NEP, 0.0, 0.07)
block_rot("Path", pt(NE_C, NEA, NEP, 0, NE_W / 2 + 9.5), 7.0, 19.0, NEA, NEP, 0.07, 0.10)
block_rot("Path", pt(NE_C, NEA, NEP, 0, NE_W / 2 + 0.4), 100.0, 2.0, NEA, NEP, 0.05, 0.09)
tree(2.0, -2.0, 9.0, 2.4)
tree(-9.0, -4.0, 8.0, 2.2)
tree(-56.0, -44.0, 8.5, 2.3)
tree(58.0, 14.0, 7.5, 2.1)

m.finish("BrentwoodCommunityHospital", "HC_", ANCHOR)
