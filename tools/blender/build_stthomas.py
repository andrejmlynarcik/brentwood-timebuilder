"""St Thomas of Canterbury Church, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u running from the tower front
through the nave to the chancel (south-south-east) and v along the transepts
(east-north-east), then rotated onto the game's OSM plot outline. Origin = footprint
centre at ground level.

Source: John Salmon's Geograph photos 2657566/2657573 (CC BY-SA 2.0) show the west
tower from St Thomas Road and the north transept; ECetc Church Photos' tower view
(CC BY 4.0) gives the flint tower detail — paired louvred belfry openings, clock,
five small lights over the west door, diagonal buttresses, corner pinnacles and the
tall slate broach spire with lucarnes and a gold weathervane. Philip Airey's 2016
photo (Geograph 2136157, the game's landmark photo) shows the spire over the trees.
The church is knapped flint with stone dressings throughout: aisled nave with
clerestory, transepts with three lancets and a wheel window, red tile roofs, and a
small north porch near the tower.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619670, 0.304627)    # lat, lon of the footprint centre
A = (-21.285, 12.27)              # tower front centre, metres from origin
UX, UY = 0.412365, -0.911019      # unit vector through the church (SSE)

MATS = {  # linear base colour, roughness, metallic
    "Flint":      ((0.085, 0.072, 0.058), .95, 0),
    "FlintDark":  ((0.055, 0.048, 0.040), .95, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "StoneDark":  ((0.42, 0.40, 0.34), .90, 0),
    "Glass":      ((0.025, 0.030, 0.040), .25, 0),
    "GlassWarm":  ((0.30, 0.16, 0.05), .40, 0),
    "RoofTile":   ((0.200, 0.065, 0.040), .92, 0),
    "Slate":      ((0.045, 0.055, 0.070), .70, 0.05),
    "SlateLight": ((0.070, 0.082, 0.098), .70, 0.05),
    "WoodDark":   ((0.090, 0.050, 0.030), .80, 0),
    "Gold":       ((0.58, 0.42, 0.10), .40, 0.60),
    "ClockFace":  ((0.030, 0.040, 0.100), .50, 0),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
    "Path":       ((0.320, 0.300, 0.260), .95, 0),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
    "LeafLight":  ((0.115, 0.260, 0.070), .95, 0),
    "Trunk":      ((0.100, 0.070, 0.045), .95, 0),
    "Gravestone": ((0.450, 0.440, 0.400), .90, 0),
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


def lancet(wall, s, w, z0, z1, arch_h=None, glass="Glass", surround=True, d=0.11):
    """Tall pointed lancet window with stone surround and sill."""
    hw = w / 2
    if arch_h is None:
        arch_h = min(0.9, w * 0.7)
    spring = z1 - arch_h
    if surround:
        wall.rect("Stone", s - hw - 0.16, s - hw, z0 - 0.06, spring, 0, d)
        wall.rect("Stone", s + hw, s + hw + 0.16, z0 - 0.06, spring, 0, d)
        wall.arch_band(s, hw, spring, arch_h, 0.16, "Stone", 0, d, 8)
        wall.rect("Stone", s - hw - 0.22, s + hw + 0.22, z0 - 0.22, z0 - 0.06, 0, d + 0.06)
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / 8), spring + arch_h * math.sin(math.pi * i / 8))
            for i in range(9)]
    wall.slab(glass, pts, 0, 0.05)
    wall.rect("Stone", s - 0.035, s + 0.035, z0, spring + arch_h * 0.55, 0.05, d)


def two_light(wall, s, w, z0, z1, glass="Glass"):
    """Aisle window: two lancets under a circle, in a stone frame."""
    hw = w / 2
    wall.rect("Flint", s - hw - 0.22, s - hw, z0 - 0.05, z1, 0, 0.06)
    wall.rect("Flint", s + hw, s + hw + 0.22, z0 - 0.05, z1, 0, 0.06)
    wall.rect("Stone", s - hw - 0.24, s - hw - 0.05, z0 - 0.05, z1 - 0.55, 0, 0.10)
    wall.rect("Stone", s + hw + 0.05, s + hw + 0.24, z0 - 0.05, z1 - 0.55, 0, 0.10)
    wall.rect("Stone", s - hw - 0.24, s + hw + 0.24, z1 - 0.55, z1 - 0.38, 0, 0.10)
    wall.rect("Stone", s - hw - 0.30, s + hw + 0.30, z0 - 0.22, z0 - 0.05, 0, 0.16)
    for sx in (-hw / 2, hw / 2):
        lo = z0 + 0.02
        spring = z1 - 1.05
        pts = [(s + sx - hw / 2 + 0.06, lo), (s + sx + hw / 2 - 0.06, lo)]
        pts += [(s + sx + (hw / 2 - 0.06) * math.cos(math.pi * i / 6),
                 spring + 0.55 * math.sin(math.pi * i / 6)) for i in range(7)]
        wall.slab(glass, pts, 0, 0.045)
    cz = z1 - 0.28
    wall.slab("Stone", m.ngon(12, 0.27, s, cz), 0, 0.09)
    wall.slab(glass, m.ngon(12, 0.19, s, cz), 0, 0.10)


def wheel_window(wall, s, cz, r):
    """Circular window with stone ring and spokes."""
    wall.slab("Stone", m.ngon(16, r + 0.18, s, cz), 0, 0.10)
    wall.slab("Glass", m.ngon(16, r, s, cz), 0, 0.06)
    for k in range(6):
        a = math.pi * k / 3
        bar2d(wall, (s - r * math.cos(a), cz - r * math.sin(a)),
              (s + r * math.cos(a), cz + r * math.sin(a)), 0.09, "Stone", 0.06, 0.11)
    wall.slab("Stone", m.ngon(10, r * 0.30, s, cz), 0.06, 0.12)


def rbox(mat, cu, cv, z0, z1, dx, dy, ang):
    """Box in the (u, v) plane rotated by ang radians, centred on (cu, cv)."""
    c, sn = math.cos(ang), math.sin(ang)
    pts = []
    for (lx, ly) in ((-dx / 2, -dy / 2), (dx / 2, -dy / 2), (dx / 2, dy / 2), (-dx / 2, dy / 2)):
        pts.append((cu + lx * c - ly * sn, cv + lx * sn + ly * c))
    vs = [(u, v, z0) for u, v in pts] + [(u, v, z1) for u, v in pts]
    m.solid(mat, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2),
                      (2, 6, 7, 3), (3, 7, 4, 0)])


def buttress(cu, cv, ang, h=9.0):
    """Stepped diagonal buttress pointing along ang (outward direction in uv)."""
    ux, uy = math.cos(ang), math.sin(ang)
    tiers = [(0.0, h * 0.38, 1.15, 0.62), (h * 0.38, h * 0.68, 0.95, 0.40),
             (h * 0.68, h * 0.92, 0.75, 0.22)]
    for z0, z1, wd, off in tiers:
        rbox("Flint", cu + ux * off, cv + uy * off, z0, z1, wd, wd, ang)
        rbox("StoneDark", cu + ux * off, cv + uy * off, z1 - 0.16, z1, wd + 0.10, wd + 0.10, ang)


def pitched_v(u0, u1, v0, v1, ze, zr):
    """Tile roof, ridge along v at mid-u (nave and chancel)."""
    um = (u0 + u1) / 2
    A, B, C, D = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (um, v0, zr), (um, v1, zr)
    m.solid("RoofTile", [A, B, C, D, R0, R1],
            [(0, 3, 5, 4), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5), (0, 3, 2, 1)])


def pitched_u(u0, u1, v0, v1, ze, zr):
    """Tile roof, ridge along u at mid-v (transepts and porch)."""
    vm = (v0 + v1) / 2
    A, B, C, D = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (u0, vm, zr), (u1, vm, zr)
    m.solid("RoofTile", [A, B, C, D, R0, R1],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def gable_end(wall, s0, s1, ze, za, cross=True):
    """Flint gable triangle with stone coping and a stone apex cross."""
    sc = (s0 + s1) / 2
    wall.poly("Flint", [(s0, ze - 0.05), (s1, ze - 0.05), (sc, za)], 0, 0.24)
    bar2d(wall, (s0, ze - 0.05), (sc, za), 0.20, "Stone", 0, 0.32)
    bar2d(wall, (sc, za), (s1, ze - 0.05), 0.20, "Stone", 0, 0.32)
    if cross:
        wall.rect("Stone", sc - 0.06, sc + 0.06, za - 0.04, za + 0.62, 0.04, 0.20)
        wall.rect("Stone", sc - 0.30, sc + 0.30, za + 0.28, za + 0.44, 0.04, 0.20)


def lean_to(u_inner, u_outer, v0, v1, z_top, z_eave, side):
    """Sloped aisle roof from the vessel wall (inner) down to the outer wall."""
    th = 0.14
    tv = [(u_inner, v0, z_top), (u_inner, v1, z_top), (u_outer, v1, z_eave), (u_outer, v0, z_eave)]
    bv = [(u, vv, z - th) for (u, vv, z) in tv]
    m.solid("RoofTile", tv + bv,
            [(0, 1, 2, 3), (5, 4, 7, 6), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])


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


# ------------------------------------------------------------------ main masses
m.box("FlintDark", -0.12, 8.17, -4.19, 4.14, 0.0, 1.15)
m.box("Flint", 0.0, 8.05, -4.07, 4.02, 0.0, 18.80)
m.box("Flint", 9.90, 16.90, 2.0, 32.0, 0.0, 10.50)        # nave vessel and crossing
m.box("Flint", 9.90, 16.90, 32.0, 39.60, 0.0, 10.00)       # chancel vessel
m.box("Flint", 6.90, 9.90, 4.0, 26.0, 0.0, 4.20)           # nave aisles
m.box("Flint", 16.90, 19.90, 4.0, 26.0, 0.0, 4.20)
m.box("Flint", 6.90, 9.90, 32.0, 38.50, 0.0, 4.20)         # chancel aisles
m.box("Flint", 16.90, 19.90, 32.0, 38.50, 0.0, 4.20)
m.box("Flint", 0.50, 9.90, 26.0, 32.0, 0.0, 10.50)         # north transept (-u arm)
m.box("Flint", 16.90, 38.0, 26.0, 32.0, 0.0, 10.50)        # south transept (+u arm)
m.box("Flint", 19.90, 28.50, 33.0, 37.30, 0.0, 4.60)       # vestry
m.box("Flint", 4.30, 6.90, 9.0, 12.50, 0.0, 3.80)          # north porch

# roofs
pitched_v(9.35, 17.45, 1.50, 32.60, 10.45, 15.00)
pitched_v(9.35, 17.45, 31.40, 39.72, 9.95, 14.30)
pitched_u(0.38, 38.12, 25.50, 32.50, 10.45, 15.00)
pitched_v(19.50, 28.90, 32.60, 37.42, 4.55, 6.10)
pitched_u(4.18, 7.30, 8.60, 12.90, 3.75, 5.35)
lean_to(9.90, 6.45, 3.60, 26.40, 6.90, 4.55, -1)
lean_to(16.90, 20.35, 3.60, 26.40, 6.90, 4.55, 1)
lean_to(9.90, 6.45, 31.60, 38.90, 6.50, 4.30, -1)
lean_to(16.90, 20.35, 31.60, 38.90, 6.50, 4.30, 1)

# sanctus bellcote over the crossing
m.box("Stone", 12.60, 14.20, 28.30, 29.70, 14.60, 17.00)
m.solid("Slate", [(12.45, 28.15, 17.00), (14.35, 28.15, 17.00), (14.35, 29.85, 17.00),
                  (12.45, 29.85, 17.00), (13.40, 29.00, 17.95)],
        [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)])
for vv, flip in ((28.30, True), (29.70, False)):
    bw_ = m.wall((12.60, vv), (14.20, vv)) if flip else m.wall((14.20, vv), (12.60, vv))
    lancet(bw_, 0.80, 0.72, 15.35, 16.55, arch_h=0.40, glass="Glass", surround=False, d=0.06)
m.box("Stone", 13.34, 13.46, 28.94, 29.06, 17.95, 18.55)
m.box("Stone", 13.10, 13.70, 28.94, 29.06, 18.22, 18.34)

# stepped diagonal buttresses
D = math.pi / 4
buttress(0.50, 26.0, -3 * D, 10.5)
buttress(0.50, 32.0, 3 * D, 10.5)
buttress(38.0, 26.0, -D, 10.5)
buttress(38.0, 32.0, D, 10.5)
buttress(9.90, 26.0, -3 * D, 10.5)
buttress(9.90, 32.0, 3 * D, 10.5)
buttress(16.90, 26.0, -D, 10.5)
buttress(16.90, 32.0, D, 10.5)
buttress(9.90, 39.60, 3 * D, 10.0)
buttress(16.90, 39.60, D, 10.0)
buttress(6.90, 4.0, -3 * D, 6.0)
buttress(19.90, 4.0, -D, 6.0)
buttress(0.0, -4.07, -3 * D, 13.0)
buttress(0.0, 4.02, 3 * D, 13.0)


# ------------------------------------------------------------------ tower dressing
def band(wall, z0, z1, mat="Stone", d=0.09):
    wall.rect(mat, 0.0, wall.len, z0, z1, 0, d)


def quoins(wall, ends):
    k = 0
    z = 1.15
    while z < 17.3:
        wdt = 0.44 if k % 2 == 0 else 0.30
        mat = "Stone" if k % 2 == 0 else "StoneDark"
        for s_edge in ends:
            if s_edge == 0.0:
                wall.rect(mat, 0.0, wdt, z, z + 0.50, 0, 0.07)
            else:
                wall.rect(mat, wall.len - wdt, wall.len, z, z + 0.50, 0, 0.07)
        k += 1
        z += 0.55


def belfry(wall, s):
    """Paired louvred belfry opening with stone surround and tracery circle."""
    hw = 0.78
    wall.rect("Stone", s - hw - 0.20, s - hw, 13.55, 16.30, 0, 0.12)
    wall.rect("Stone", s + hw, s + hw + 0.20, 13.55, 16.30, 0, 0.12)
    wall.arch_band(s, hw, 16.30, 0.85, 0.20, "Stone", 0, 0.12, 8)
    pts = [(s - hw + 0.06, 13.62), (s + hw - 0.06, 13.62)]
    pts += [(s + (hw - 0.06) * math.cos(math.pi * i / 8), 16.30 + 0.78 * math.sin(math.pi * i / 8))
            for i in range(9)]
    wall.slab("Glass", pts, 0, 0.05)
    wall.rect("Stone", s - 0.05, s + 0.05, 13.62, 16.30, 0.05, 0.11)
    for sx in (-hw / 2, hw / 2):
        for lz in (14.05, 14.65, 15.25):
            wall.rect("WoodDark", s + sx - 0.30, s + sx + 0.30, lz, lz + 0.13, 0.05, 0.10)
    wall.slab("Stone", m.ngon(10, 0.30, s, 16.52), 0.05, 0.10)
    wall.slab("Glass", m.ngon(10, 0.20, s, 16.52), 0.10, 0.13)
    wall.rect("Stone", s - hw - 0.28, s + hw + 0.28, 13.38, 13.58, 0, 0.16)


tf = m.wall((0.0, 4.02), (0.0, -4.07))
tb = m.wall((8.05, -4.07), (8.05, 4.02))
tsw = m.wall((0.0, -4.07), (8.05, -4.07))
tne = m.wall((8.05, 4.02), (0.0, 4.02))
for w_ in (tf, tb, tsw, tne):
    quoins(w_, (0.0, w_.len))
    band(w_, 6.70, 6.92, "Stone", 0.09)
    band(w_, 10.20, 10.42, "Stone", 0.09)
    band(w_, 13.10, 13.32, "Stone", 0.09)

# west doorway with gablet and trefoil, five small lights, clock, belfry (front face)
DS = tf.len / 2
tf.rect("Stone", DS - 1.32, DS - 1.05, 0.30, 2.60, 0, 0.15)
tf.rect("Stone", DS + 1.05, DS + 1.32, 0.30, 2.60, 0, 0.15)
tf.arch_band(DS, 1.05, 2.60, 1.10, 0.27, "Stone", 0, 0.15, 10)
dpts = [(DS - 0.94, 0.36), (DS + 0.94, 0.36)]
dpts += [(DS + 0.94 * math.cos(math.pi * i / 10), 2.60 + 0.98 * math.sin(math.pi * i / 10))
         for i in range(11)]
tf.slab("WoodDark", dpts, 0, 0.05)
tf.rect("WoodDark", DS - 0.04, DS + 0.04, 0.36, 3.30, 0.05, 0.08)
for hx in (DS - 0.38, DS + 0.38):
    tf.rect("Iron", hx - 0.03, hx + 0.03, 1.30, 1.75, 0.05, 0.10)
tf.slab("Iron", m.ngon(10, 0.10, DS + 0.34, 1.52), 0.08, 0.12)
tf.poly("Flint", [(DS - 1.60, 3.72), (DS + 1.60, 3.72), (DS, 5.35)], 0, 0.22)
bar2d(tf, (DS - 1.60, 3.72), (DS, 5.35), 0.20, "Stone", 0, 0.30)
bar2d(tf, (DS, 5.35), (DS + 1.60, 3.72), 0.20, "Stone", 0, 0.30)
for tx, tz in ((DS, 4.72), (DS - 0.30, 4.42), (DS + 0.30, 4.42)):
    tf.slab("Stone", m.ngon(10, 0.20, tx, tz), 0.22, 0.26)
    tf.slab("Glass", m.ngon(10, 0.12, tx, tz), 0.26, 0.29)
m.box("Stone", -1.25, 0.0, -1.35, 1.35, 0.0, 0.18)
m.box("Stone", -0.70, 0.0, -1.15, 1.15, 0.18, 0.36)
for k, off in enumerate((-2.2, -1.1, 0.0, 1.1, 2.2)):
    cs = DS + off
    gl = "GlassWarm" if k in (1, 3) else "Glass"
    tf.rect("Stone", cs - 0.34, cs - 0.24, 5.55, 6.15, 0, 0.09)
    tf.rect("Stone", cs + 0.24, cs + 0.34, 5.55, 6.15, 0, 0.09)
    tf.arch_band(cs, 0.24, 6.15, 0.30, 0.10, "Stone", 0, 0.09, 6)
    pts = [(cs - 0.24, 5.60), (cs + 0.24, 5.60)]
    pts += [(cs + 0.24 * math.cos(math.pi * i / 6), 6.15 + 0.30 * math.sin(math.pi * i / 6))
            for i in range(7)]
    tf.slab(gl, pts, 0, 0.05)
# clock (about ten past seven in the close-up photo: minute hand left, hour low-left)
tf.rect("Stone", DS - 1.08, DS + 1.08, 10.55, 12.75, 0, 0.06)
tf.slab("StoneDark", m.ngon(18, 0.98, DS, 11.65), 0.06, 0.10)
tf.slab("ClockFace", m.ngon(18, 0.84, DS, 11.65), 0.10, 0.15)
tf.slab("Gold", m.ngon(18, 0.92, DS, 11.65), 0.10, 0.13)
tf.slab("ClockFace", m.ngon(18, 0.84, DS, 11.65), 0.13, 0.155)
for k in range(12):
    a = 2 * math.pi * k / 12
    bar2d(tf, (DS + 0.66 * math.cos(a), 11.65 + 0.66 * math.sin(a)),
          (DS + 0.77 * math.cos(a), 11.65 + 0.77 * math.sin(a)),
          0.06 if k % 3 == 0 else 0.04, "Gold", 0.155, 0.175)
bar2d(tf, (DS, 11.65), (DS - 0.62, 11.58), 0.07, "Gold", 0.155, 0.185)
bar2d(tf, (DS, 11.65), (DS - 0.30, 11.08), 0.11, "Gold", 0.155, 0.185)
tf.slab("Gold", m.ngon(10, 0.10, DS, 11.65), 0.155, 0.20)
for s in (DS - 1.55, DS + 1.55):
    belfry(tf, s)
for w_, centres in ((tsw, (2.0, 6.05)), (tne, (2.0, 6.05)), (tb, (2.0, 6.05))):
    for s in centres:
        belfry(w_, s)
for s in (2.0, 4.05, 6.1):
    tf.rect("Glass", s - 0.18, s + 0.18, 17.95, 18.45, 0, 0.05)
for s in (2.0, 6.05):
    tsw.rect("Glass", s - 0.18, s + 0.18, 17.95, 18.45, 0, 0.05)
    tne.rect("Glass", s - 0.18, s + 0.18, 17.95, 18.45, 0, 0.05)

# parapet and corner pinnacles; stair turret at the back NE corner
def ring3d(cu, cv, r, z, phase, n=8):
    return [(cu + r * math.cos(phase + 2 * math.pi * i / n),
             cv + r * math.sin(phase + 2 * math.pi * i / n), z) for i in range(n)]


m.box("Stone", -0.30, 0.04, -4.22, 4.17, 18.80, 19.38)
m.box("Stone", 8.01, 8.35, -4.22, 4.17, 18.80, 19.38)
m.box("Stone", -0.30, 8.35, -4.42, -4.03, 18.80, 19.38)
m.box("Stone", -0.30, 8.35, 3.98, 4.37, 18.80, 19.38)
m.box("StoneDark", -0.36, 8.41, -4.48, 4.43, 19.38, 19.52)
for cu, cv in ((0.35, -3.75), (0.35, 3.72), (7.70, -3.75)):
    m.prism("Stone", m.ngon(8, 0.34, cu, cv, math.pi / 8), 19.38, 20.55)
    m.cone("Slate", ring3d(cu, cv, 0.42, 20.55, math.pi / 8), (cu, cv, 21.65))
    m.prism("Gold", m.ngon(8, 0.09, cu, cv, 0), 21.65, 21.88)
m.prism("Flint", m.ngon(8, 0.98, 8.05, 4.02, math.pi / 8), 0.0, 19.80)
m.prism("StoneDark", m.ngon(8, 1.04, 8.05, 4.02, math.pi / 8), 5.90, 6.12)
m.prism("StoneDark", m.ngon(8, 1.04, 8.05, 4.02, math.pi / 8), 11.90, 12.12)
m.cone("Slate", ring3d(8.05, 4.02, 1.08, 19.80, math.pi / 8), (8.05, 4.02, 21.90))
m.prism("Gold", m.ngon(8, 0.09, 8.05, 4.02, 0), 21.90, 22.12)

# broach spire with lucarnes and gold weathervane
UC, VC = 4.025, -0.025
def spire_ring(z, sc):
    pts = [(3.8, 3.8), (3.8, 0), (3.8, -3.8), (0, -3.8), (-3.8, -3.8), (-3.8, 0), (-3.8, 3.8), (0, 3.8)]
    return [(UC + x * sc, VC + y * sc, z) for x, y in pts]


m.loft("Slate", spire_ring(19.35, 1.0), spire_ring(21.50, 0.94))
m.loft("Slate", spire_ring(21.50, 0.94), spire_ring(32.50, 0.04))
m.cone("Slate", spire_ring(32.50, 0.04), (UC, VC, 33.00))


def lucarne(direction):
    if direction == "-u":
        m.box("Slate", UC - 3.55, UC - 2.55, VC - 0.50, VC + 0.50, 20.90, 22.40)
        m.box("Glass", UC - 3.62, UC - 3.50, VC - 0.32, VC + 0.32, 21.15, 22.15)
        for lz in (21.48, 21.82):
            m.box("StoneDark", UC - 3.66, UC - 3.58, VC - 0.34, VC + 0.34, lz, lz + 0.09)
        vs = [(UC - 3.75, VC - 0.62, 22.40), (UC - 2.45, VC - 0.62, 22.40), (UC - 3.10, VC - 0.62, 22.95),
              (UC - 3.75, VC + 0.62, 22.40), (UC - 2.45, VC + 0.62, 22.40), (UC - 3.10, VC + 0.62, 22.95)]
    elif direction == "+u":
        m.box("Slate", UC + 2.55, UC + 3.55, VC - 0.50, VC + 0.50, 20.90, 22.40)
        m.box("Glass", UC + 3.50, UC + 3.62, VC - 0.32, VC + 0.32, 21.15, 22.15)
        for lz in (21.48, 21.82):
            m.box("StoneDark", UC + 3.58, UC + 3.66, VC - 0.34, VC + 0.34, lz, lz + 0.09)
        vs = [(UC + 2.45, VC - 0.62, 22.40), (UC + 3.75, VC - 0.62, 22.40), (UC + 3.10, VC - 0.62, 22.95),
              (UC + 2.45, VC + 0.62, 22.40), (UC + 3.75, VC + 0.62, 22.40), (UC + 3.10, VC + 0.62, 22.95)]
    elif direction == "-v":
        m.box("Slate", UC - 0.50, UC + 0.50, VC - 3.55, VC - 2.55, 20.90, 22.40)
        m.box("Glass", UC - 0.32, UC + 0.32, VC - 3.62, VC - 3.50, 21.15, 22.15)
        for lz in (21.48, 21.82):
            m.box("StoneDark", UC - 0.34, UC + 0.34, VC - 3.66, VC - 3.58, lz, lz + 0.09)
        vs = [(UC - 0.62, VC - 3.75, 22.40), (UC - 0.62, VC - 2.45, 22.40), (UC - 0.62, VC - 3.10, 22.95),
              (UC + 0.62, VC - 3.75, 22.40), (UC + 0.62, VC - 2.45, 22.40), (UC + 0.62, VC - 3.10, 22.95)]
    else:
        m.box("Slate", UC - 0.50, UC + 0.50, VC + 2.55, VC + 3.55, 20.90, 22.40)
        m.box("Glass", UC - 0.32, UC + 0.32, VC + 3.50, VC + 3.62, 21.15, 22.15)
        for lz in (21.48, 21.82):
            m.box("StoneDark", UC - 0.34, UC + 0.34, VC + 3.58, VC + 3.66, lz, lz + 0.09)
        vs = [(UC - 0.62, VC + 2.45, 22.40), (UC - 0.62, VC + 3.75, 22.40), (UC - 0.62, VC + 3.10, 22.95),
              (UC + 0.62, VC + 2.45, 22.40), (UC + 0.62, VC + 3.75, 22.40), (UC + 0.62, VC + 3.10, 22.95)]
    m.solid("SlateLight", vs, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])


for d_ in ("-u", "+u", "-v", "+v"):
    lucarne(d_)
m.prism("Iron", m.ngon(6, 0.05, UC, VC, 0), 32.85, 33.65)
m.prism("Gold", m.ngon(8, 0.13, UC, VC, 0), 33.35, 33.55)
m.box("Gold", UC - 0.55, UC + 0.75, VC - 0.03, VC + 0.03, 33.50, 33.59)
m.box("Gold", UC + 0.62, UC + 0.95, VC - 0.025, VC + 0.025, 33.52, 33.85)
m.box("Gold", UC - 0.25, UC + 0.15, VC - 0.03, VC + 0.03, 33.59, 33.82)
m.box("Gold", UC - 0.38, UC - 0.22, VC - 0.03, VC + 0.03, 33.80, 33.98)


# ------------------------------------------------------------------ windows and gable ends
def transept_end(wall):
    """Three lancets and a wheel window in a transept or chancel gable wall."""
    wall.rect("Stone", 0.05, wall.len - 0.05, 1.92, 2.20, 0, 0.10)
    lancet(wall, wall.len / 2, 1.15, 2.20, 8.60, arch_h=1.30)
    lancet(wall, 1.35, 0.85, 2.20, 7.40, arch_h=1.00)
    lancet(wall, wall.len - 1.35, 0.85, 2.20, 7.40, arch_h=1.00)
    wheel_window(wall, wall.len / 2, 11.35, 1.05)


nte = m.wall((0.50, 32.0), (0.50, 26.0))
transept_end(nte)
gable_end(nte, 0.0, nte.len, 10.45, 15.00)
ste = m.wall((38.0, 26.0), (38.0, 32.0))
transept_end(ste)
gable_end(ste, 0.0, ste.len, 10.45, 15.00)

ce = m.wall((16.90, 39.60), (9.90, 39.60))
ce.rect("Stone", 0.05, ce.len - 0.05, 1.92, 2.20, 0, 0.10)
lancet(ce, ce.len / 2, 1.30, 2.20, 8.40, arch_h=1.20)
lancet(ce, 1.60, 0.90, 2.20, 7.20, arch_h=1.00)
lancet(ce, ce.len - 1.60, 0.90, 2.20, 7.20, arch_h=1.00)
wheel_window(ce, ce.len / 2, 11.50, 1.05)
gable_end(ce, 0.0, ce.len, 9.95, 14.30)

# clerestory windows and aisle windows along the nave
vsw = m.wall((9.90, 26.0), (9.90, 2.0))
vsw.rect("Stone", 0.0, vsw.len, 6.70, 6.90, 0, 0.09)
for s in (3.0, 7.0, 11.0, 15.0, 19.0):
    lancet(vsw, s, 0.75, 6.95, 9.20, arch_h=0.50, surround=False)
vne = m.wall((16.90, 2.0), (16.90, 32.0))
vne.rect("Stone", 0.0, vne.len, 6.70, 6.90, 0, 0.09)
for s in (5.0, 9.0, 13.0, 17.0, 21.0, 25.0):
    lancet(vne, s, 0.75, 6.95, 9.20, arch_h=0.50, surround=False)
asw = m.wall((6.90, 26.0), (6.90, 4.0))
for s in (4.0, 8.0, 12.0, 20.0):
    two_light(asw, s, 2.0, 1.00, 3.60)
ane = m.wall((19.90, 4.0), (19.90, 26.0))
for s in (2.5, 6.5, 10.5, 14.5, 18.5):
    two_light(ane, s, 2.0, 1.00, 3.60)

# chancel side windows
csw = m.wall((9.90, 39.60), (9.90, 32.0))
for s in (2.0, 5.0):
    lancet(csw, s, 0.80, 6.80, 9.10, arch_h=0.55, surround=False)
cne = m.wall((16.90, 32.0), (16.90, 39.60))
for s in (2.6, 5.6):
    lancet(cne, s, 0.80, 6.80, 9.10, arch_h=0.55, surround=False)
casw = m.wall((6.90, 38.50), (6.90, 32.0))
for s in (1.8, 4.8):
    two_light(casw, s, 1.9, 1.00, 3.60)
cane = m.wall((19.90, 32.0), (19.90, 38.50))
for s in (1.8, 4.8):
    two_light(cane, s, 1.9, 1.00, 3.60)

# transept side windows
for w_, s_list in ((m.wall((0.50, 26.0), (9.90, 26.0)), (4.7,)),
                   (m.wall((9.90, 32.0), (0.50, 32.0)), (4.7,)),
                   (m.wall((16.90, 26.0), (38.0, 26.0)), (6.0, 13.0)),
                   (m.wall((38.0, 32.0), (16.90, 32.0)), (8.0, 15.0))):
    for s in s_list:
        lancet(w_, s, 1.00, 2.00, 7.80, arch_h=0.90)
    w_.rect("Stone", 0.05, w_.len - 0.05, 1.72, 2.00, 0, 0.09)

# porch door and windows; vestry door and windows
pf = m.wall((4.30, 12.50), (4.30, 9.0))
PS = pf.len / 2
pf.rect("Stone", PS - 0.80, PS - 0.62, 0.05, 1.90, 0, 0.12)
pf.rect("Stone", PS + 0.62, PS + 0.80, 0.05, 1.90, 0, 0.12)
pf.arch_band(PS, 0.62, 1.90, 0.55, 0.18, "Stone", 0, 0.12, 8)
dpts3 = [(PS - 0.62, 0.05), (PS + 0.62, 0.05)]
dpts3 += [(PS + 0.62 * math.cos(math.pi * i / 8), 1.90 + 0.55 * math.sin(math.pi * i / 8))
          for i in range(9)]
pf.slab("WoodDark", dpts3, 0, 0.05)
pf.rect("Iron", PS + 0.30, PS + 0.36, 1.05, 1.45, 0.05, 0.10)
gable_end(pf, 0.0, pf.len, 3.75, 5.35, cross=False)
for w_ in (m.wall((4.30, 9.0), (6.90, 9.0)), m.wall((6.90, 12.50), (4.30, 12.50))):
    lancet(w_, 1.30, 0.70, 1.10, 2.90, arch_h=0.45, surround=False)
ve = m.wall((28.50, 37.30), (19.90, 37.30))
lancet(ve, ve.len / 2, 1.00, 1.20, 3.80, arch_h=0.60)
gable_end(ve, 0.0, ve.len, 4.55, 6.10, cross=False)
vs_ = m.wall((19.90, 33.0), (28.50, 33.0))
vs_.rect("WoodDark", 4.0, 5.2, 0.10, 2.40, 0, 0.07)
vs_.rect("Stone", 3.9, 5.3, 2.40, 2.55, 0, 0.09)
lancet(vs_, 7.3, 0.85, 1.20, 3.60, arch_h=0.55, surround=False)

# ------------------------------------------------------------------ churchyard
PLOT_UV = [(6.78, 3.98), (6.96, 29.32), (8.66, 29.31), (8.71, 39.60), (24.60, 39.61),
           (24.66, 37.32), (28.53, 37.31), (28.52, 34.05), (27.18, 34.05), (27.23, 29.86),
           (30.15, 29.90), (30.16, 32.32), (39.74, 32.31), (39.53, 7.44), (29.85, 7.50),
           (29.84, -2.97), (8.04, -2.88), (7.98, -4.07), (0.0, -4.02), (0.0, 4.02)]
m.prism("Grass", PLOT_UV[::-1], 0.0, 0.05)
m.box("Path", -8.0, 0.30, -0.90, 0.90, 0.05, 0.09)
m.box("Path", 0.0, 4.30, 9.90, 11.60, 0.05, 0.09)
m.box("Path", 0.0, 1.80, 0.90, 10.75, 0.05, 0.09)
m.box("Path", 5.10, 6.90, 3.60, 26.40, 0.05, 0.08)
m.box("Path", 19.90, 21.70, 3.60, 26.40, 0.05, 0.08)
for i in range(16):
    gu = 10.0 + (i * 37) % 26
    gv = -5.5 - (i * 53) % 7
    if i % 4 == 0:
        m.box("Gravestone", gu - 0.09, gu + 0.09, gv - 0.07, gv + 0.07, 0.05, 1.25)
        m.box("Gravestone", gu - 0.30, gu + 0.30, gv - 0.07, gv + 0.07, 0.85, 1.05)
    else:
        m.box("Gravestone", gu - 0.28, gu + 0.28, gv - 0.07, gv + 0.07, 0.05, 0.80)
        m.box("StoneDark", gu - 0.28, gu + 0.28, gv - 0.08, gv + 0.08, 0.80, 0.88)
tree(2.0, -14.0, 9.0, 2.6)
tree(18.0, -15.0, 10.0, 2.8)
tree(34.0, -10.0, 8.5, 2.4)
tree(36.0, 18.0, 9.0, 2.5)
tree(6.0, 36.0, 8.0, 2.2)
tree(-3.0, 10.0, 7.5, 2.0)

m.finish("StThomasCanterbury", "SC_", ANCHOR, frame=(A[0], A[1], UX, UY))
