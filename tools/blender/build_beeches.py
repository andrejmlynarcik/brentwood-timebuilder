"""The Beeches (Signature at The Beeches), Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
extra-care complex runs south-west to north-east: a long red-brick garden range
with cross-gabled bays facing the south-east gardens, a cream-rendered wing with
tall arched windows, and a yellow stock-brick entrance pavilion with a great
arched window and open glazed gable loggia at the east end.

Reference: developer project photographs of the completed scheme (Higgins
Partnerships project gallery, c.2019) used as modelling reference only and not
redistributed; no photo credit is registered. See beeches-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.617550, 0.292767)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "StockBrick": ((0.420, 0.330, 0.200), .95, 0),
    "Render":     ((0.780, 0.740, 0.660), .90, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Path":       ((0.380, 0.360, 0.320), .95, 0),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
    "WoodDark":   ((0.090, 0.050, 0.030), .80, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
    "LeafLight":  ((0.115, 0.260, 0.070), .95, 0),
    "Trunk":      ((0.100, 0.070, 0.045), .95, 0),
}

RAW = [(-33.6, -42.2), (-19.4, -32.2), (-24.2, -24.8), (-0.7, -6.9), (-5.5, -2.1),
       (17.5, 15.3), (52.9, -1.9), (60.4, 14.3), (20.1, 35.3), (15.1, 22.1),
       (10.4, 27.9), (-52.7, -20.8)]

m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def pt(c, ax, perp, along, side):
    return (c[0] + ax[0] * along + perp[0] * side, c[1] + ax[1] * along + perp[1] * side)


def block_rot(mat, c, L, W, ax, perp, z0, z1):
    """Rectangular block centred on c, L along ax, W along perp."""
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


def pitched_rot(c, L, W, ax, perp, ze, zr, mat="Slate"):
    """Pitched roof with ridge along ax through centre c, gable ends included."""
    ov = 0.35
    corners = [pt(c, ax, perp, -L / 2 - ov, -W / 2 - ov), pt(c, ax, perp, L / 2 + ov, -W / 2 - ov),
               pt(c, ax, perp, L / 2 + ov, W / 2 + ov), pt(c, ax, perp, -L / 2 - ov, W / 2 + ov)]
    R0 = pt(c, ax, perp, -L / 2 - ov, 0)
    R1 = pt(c, ax, perp, L / 2 + ov, 0)
    vs = [(x, y, ze) for x, y in corners] + [(R0[0], R0[1], zr), (R1[0], R1[1], zr)]
    m.solid(mat, vs, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def sash(wall, s, w, z0, z1, cols=2, rows=3):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


def lancet(wall, s, w, z0, spring, arch_mat="BrickDark"):
    """Round-arched window with brick arch band and white mullions."""
    hw = w / 2
    wall.rect(arch_mat, s - hw - 0.22, s - hw, z0 - 0.06, spring, 0, 0.10)
    wall.rect(arch_mat, s + hw, s + hw + 0.22, z0 - 0.06, spring, 0, 0.10)
    wall.arch_band(s, hw, spring, hw, 0.22, arch_mat, 0, 0.10, 10)
    wall.rect("Stone", s - hw - 0.28, s + hw + 0.28, z0 - 0.22, z0 - 0.06, 0, 0.16)
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / 10), spring + hw * math.sin(math.pi * i / 10))
            for i in range(11)]
    wall.slab("GlassLite", pts, 0, 0.05)
    wall.rect("White", s - 0.04, s + 0.04, z0, spring + hw * 0.7, 0.05, 0.10)
    for zz in (z0 + (spring - z0) / 3, z0 + 2 * (spring - z0) / 3):
        wall.rect("White", s - hw, s + hw, zz - 0.04, zz + 0.04, 0.05, 0.10)


def gable_face(wall, s0, s1, ze, za, mat="Brick"):
    """Gable triangle with white barge coping bars."""
    sc = (s0 + s1) / 2
    wall.poly(mat, [(s0, ze - 0.05), (s1, ze - 0.05), (sc, za)], 0, 0.22)
    bar2d(wall, (s0, ze - 0.05), (sc, za), 0.22, "White", 0, 0.30)
    bar2d(wall, (sc, za), (s1, ze - 0.05), 0.22, "White", 0, 0.30)
    wall.rect("White", sc - 0.06, sc + 0.06, za - 0.04, za + 0.45, 0.04, 0.18)


# ------------------------------------------------------------------ main garden range
AX, AP, _ln = (0.81, 0.58), (-0.58, 0.81), 0
MC = (0.0, 2.0)
R_L, R_W, R_E = 78.0, 13.0, 9.60
block_rot("Brick", MC, R_L, R_W, AX, AP, 0.0, R_E)
pitched_rot(MC, R_L, R_W, AX, AP, R_E - 0.05, 12.20)
# cross-gabled bays projecting to the garden (south-east) face
BAY_ALONGS = (-28.0, -9.0, 10.0, 29.0)
for al in BAY_ALONGS:
    bc = pt(MC, AX, AP, al, -(R_W / 2 + 0.7))
    block_rot("Brick", bc, 5.6, 2.6, AX, AP, 0.0, 7.40)
    pitched_rot(bc, 5.6, 2.6, AX, AP, 7.35, 9.30)
    bf_ = m.wall(pt(bc, AX, AP, -2.8, -1.3), pt(bc, AX, AP, 2.8, -1.3))
    gable_face(bf_, 0.0, bf_.len, 7.35, 9.30)
    lancet(bf_, bf_.len / 2, 1.5, 7.55, 8.55)
    for s in (1.4, 4.2):
        sash(bf_, s, 1.1, 4.60, 6.20, cols=2, rows=2)
        sash(bf_, s, 1.1, 1.15, 3.30, cols=2, rows=3)
# chimney stacks on the ridge
for al in (-20.0, 2.0, 24.0):
    cc = pt(MC, AX, AP, al, 0)
    block_rot("Brick", cc, 1.7, 1.5, AX, AP, 8.6, 13.2)
    block_rot("Stone", cc, 1.95, 1.75, AX, AP, 13.2, 13.45)
    m.prism("BrickDark", m.ngon(8, 0.16, cc[0], cc[1], 0), 13.45, 14.05)
# garden (south-east) elevation windows between the bays
gf = m.wall(pt(MC, AX, AP, -R_L / 2, -R_W / 2), pt(MC, AX, AP, R_L / 2, -R_W / 2))
al = -R_L / 2 + 4.0
while al < R_L / 2 - 3.0:
    if all(abs(al - b) > 3.6 for b in BAY_ALONGS):
        s = al + R_L / 2
        sash(gf, s, 1.3, 1.20, 3.20, cols=2, rows=3)
        sash(gf, s, 1.3, 4.60, 6.20, cols=2, rows=2)
        sash(gf, s, 1.1, 7.70, 8.90, cols=2, rows=2)
    al += 4.4
# back (north-west) elevation
bw_ = m.wall(pt(MC, AX, AP, R_L / 2, R_W / 2), pt(MC, AX, AP, -R_L / 2, R_W / 2))
al = -R_L / 2 + 5.0
while al < R_L / 2 - 4.0:
    s = al + R_L / 2
    sash(bw_, s, 1.3, 1.20, 3.20, cols=2, rows=3)
    sash(bw_, s, 1.3, 4.60, 6.20, cols=2, rows=2)
    sash(bw_, s, 1.1, 7.70, 8.90, cols=2, rows=2)
    al += 5.0
# end gables
for sgn in (-1, 1):
    ew_ = m.wall(pt(MC, AX, AP, sgn * R_L / 2, -sgn * R_W / 2),
                 pt(MC, AX, AP, sgn * R_L / 2, sgn * R_W / 2))
    gable_face(ew_, 0.0, ew_.len, R_E - 0.05, 12.20)
    sash(ew_, ew_.len / 2, 1.2, 4.60, 6.20, cols=2, rows=3)
    sash(ew_, ew_.len / 2, 1.2, 1.20, 3.20, cols=2, rows=3)


# ------------------------------------------------------------------ cream wing and entrance pavilion
CW_C = pt(MC, AX, AP, 30.0, -11.0)
block_rot("Render", CW_C, 20.0, 9.0, AX, AP, 0.0, 6.60)
pitched_rot(CW_C, 20.0, 9.0, AX, AP, 6.55, 8.80)
cw_f = m.wall(pt(CW_C, AX, AP, -10.0, -4.5), pt(CW_C, AX, AP, 10.0, -4.5))
for s in (4.0, 10.0, 16.0):
    lancet(cw_f, s, 2.0, 1.10, 4.60)
for al in (-6.0, 0.0, 6.0):
    dc = pt(CW_C, AX, AP, al, -3.4)
    block_rot("BrickDark", dc, 2.2, 1.8, AX, AP, 6.55, 8.15)
    block_rot("GlassLite", pt(dc, AX, AP, 0, -1.0), 1.7, 0.15, AX, AP, 6.85, 7.85)
    block_rot("Slate", dc, 2.6, 2.2, AX, AP, 8.15, 8.45)

PV_C = pt(MC, AX, AP, 44.0, -10.0)
block_rot("StockBrick", PV_C, 15.0, 12.0, AX, AP, 0.0, 7.80)
pitched_rot(PV_C, 15.0, 12.0, AX, AP, 7.75, 10.40)
pf = m.wall(pt(PV_C, AX, AP, -7.5, -6.0), pt(PV_C, AX, AP, 7.5, -6.0))
lancet(pf, pf.len / 2, 5.6, 3.10, 5.20)
pf.rect("DoorDark", pf.len / 2 - 1.4, pf.len / 2 + 1.4, 0.15, 2.90, 0.06, 0.12)
pf.rect("Silver", pf.len / 2 - 0.30, pf.len / 2 - 0.24, 1.20, 1.80, 0.12, 0.17)
pf.rect("Silver", pf.len / 2 + 0.24, pf.len / 2 + 0.30, 1.20, 1.80, 0.12, 0.17)
# glazed gable panel and white truss above the arch
pf.poly("GlassLite", [(pf.len / 2 - 2.6, 7.80), (pf.len / 2 + 2.6, 7.80), (pf.len / 2, 10.20)], 0, 0.08)
bar2d(pf, (pf.len / 2 - 2.6, 7.80), (pf.len / 2, 10.20), 0.18, "White", 0.08, 0.16)
bar2d(pf, (pf.len / 2, 10.20), (pf.len / 2 + 2.6, 7.80), 0.18, "White", 0.08, 0.16)
bar2d(pf, (pf.len / 2 - 2.6, 7.80), (pf.len / 2 + 2.6, 7.80), 0.18, "White", 0.08, 0.16)
bar2d(pf, (pf.len / 2, 7.80), (pf.len / 2, 10.20), 0.14, "White", 0.08, 0.15)
for s in (2.0, 5.0, 10.0, 13.0):
    sash(pf, s, 1.2, 4.60, 6.80, cols=2, rows=3)
# pavilion end walls
for sgn in (-1, 1):
    pw_ = m.wall(pt(PV_C, AX, AP, sgn * 7.5, -sgn * 6.0), pt(PV_C, AX, AP, sgn * 7.5, sgn * 6.0))
    gable_face(pw_, 0.0, pw_.len, 7.75, 10.40)
    sash(pw_, pw_.len / 2, 1.3, 4.60, 6.80, cols=2, rows=3)

# ------------------------------------------------------------------ gardens
m.prism("Grass", RAW, 0.0, 0.05)
block_rot("Path", pt(MC, AX, AP, 0, -13.0), 84.0, 7.0, AX, AP, 0.05, 0.09)
for al, off in ((-24.0, -13.0), (0.0, -13.5), (24.0, -13.0)):
    bc = pt(MC, AX, AP, al, off)
    block_rot("WoodDark", bc, 2.2, 0.55, AX, AP, 0.45, 0.54)
    block_rot("WoodDark", pt(bc, AX, AP, 0, 0.30), 2.2, 0.10, AX, AP, 0.70, 1.0)


def tree(cu, cv, h, spread):
    m.prism("Trunk", m.ngon(7, 0.28, cu, cv, 0.3), 0.05, h * 0.52)
    blob("LeafDark", cu, cv, h * 0.70, spread * 0.95, spread * 0.90, spread * 0.78, 8, 4)
    blob("Leaf", cu - spread * 0.45, cv + 0.15, h * 0.60, spread * 0.68, spread * 0.62, spread * 0.55, 8, 3)
    blob("LeafLight", cu + spread * 0.42, cv - 0.10, h * 0.66, spread * 0.65, spread * 0.60, spread * 0.55, 8, 3)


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


for tx, ty, th, ts in ((-20.0, -25.0, 9.0, 2.4), (15.0, -20.0, 8.0, 2.2),
                       (35.0, -5.0, 8.5, 2.3), (-35.0, 5.0, 7.5, 2.0)):
    tree(tx, ty, th, ts)

m.finish("TheBeeches", "BE_", ANCHOR)
