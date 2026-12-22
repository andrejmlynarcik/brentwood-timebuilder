"""Brentwood Railway Station, Queens Road, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the street (north) frontage
from the east end westward and v back through the building toward the platforms on
the south side, then rotated onto the game's OSM plot outline. Origin = footprint
centre at ground level.

Source: Sunil060902's 2022 Commons photo (CC BY-SA 4.0) shows the station entrance
from Queens Road: red-brick Victorian buildings (1842, extended) with steep brown
tile roofs, stone-coped gables, tall white-framed windows and an arched window group
in the east gable bay, a recessed entrance with three teal-framed glazed doorways
under a purple Elizabeth line fascia reading "Brentwood", Elizabeth line roundels,
tall brick chimney stacks and an aerial. Smiley.toerist's 2016 interior photo shows
the platform canopies with white valances and iron brackets on the south side.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.613810, 0.299465)    # lat, lon of the footprint centre
A = (10.8526, 4.3111)             # north-east corner, metres from origin
UX, UY = -0.990811, 0.135257      # unit vector along the frontage (west)

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.54), .90, 0),
    "StoneLight": ((0.80, 0.75, 0.62), .88, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.12, 0.15, 0.17), .30, 0),
    "RoofTile":   ((0.115, 0.045, 0.028), .92, 0),
    "Purple":     ((0.100, 0.012, 0.270), .50, 0),
    "Teal":       ((0.020, 0.220, 0.240), .45, 0.10),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
    "RedBox":     ((0.420, 0.030, 0.030), .50, 0),
    "Forecourt":  ((0.300, 0.290, 0.270), .95, 0),
    "Concrete":   ((0.380, 0.370, 0.350), .95, 0),
    "PosterBlue": ((0.040, 0.100, 0.380), .60, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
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


def sash(wall, s, w, z0, z1, cols=1, rows=4, surround=True, d=0.10, glass="Glass"):
    a, b = s - w / 2, s + w / 2
    if surround:
        wall.rect("Stone", a - 0.10, b + 0.10, z1 + 0.02, z1 + 0.14, 0, 0.06)
        wall.rect("Stone", a - 0.12, b + 0.12, z0 - 0.13, z0, 0, 0.16)
    wall.window(s, w, z0, z1, glass=glass, frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.075, depth=d, sill=not surround)


def band(wall, z0, z1, mat="Stone", d=0.08, s0=None, s1=None):
    wall.rect(mat, 0.0 if s0 is None else s0, wall.len if s1 is None else s1, z0, z1, 0, d)


def downpipe(wall, s, z0, z1):
    wall.rect("BrickDark", s - 0.055, s + 0.055, z0, z1, 0.02, 0.13)


def pitched_u(u0, u1, v0, v1, ze, zr):
    """Pitched tile roof, ridge along u at mid-v, gable ends left as tile triangles."""
    vm = (v0 + v1) / 2
    A, B, C, D = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (u0, vm, zr), (u1, vm, zr)
    m.solid("RoofTile", [A, B, C, D, R0, R1],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def pitched_v(u0, u1, v0, v1, ze, zr):
    """Pitched tile roof, ridge along v at mid-u (gable facing -v at v0)."""
    um = (u0 + u1) / 2
    A, B, C, D = (u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)
    R0, R1 = (um, v0, zr), (um, v1, zr)
    m.solid("RoofTile", [A, B, C, D, R0, R1],
            [(0, 3, 5, 4), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5), (0, 3, 2, 1)])


def gable_tri(wall, s0, s1, ze, za, coping=True):
    """Brick gable triangle on a wall plane with stone coping bars."""
    sc = (s0 + s1) / 2
    wall.poly("Brick", [(s0, ze - 0.05), (s1, ze - 0.05), (sc, za)], 0, 0.24)
    if coping:
        bar2d(wall, (s0, ze - 0.05), (sc, za), 0.20, "Stone", 0, 0.32)
        bar2d(wall, (sc, za), (s1, ze - 0.05), 0.20, "Stone", 0, 0.32)
        wall.rect("Stone", sc - 0.11, sc + 0.11, za - 0.02, za + 0.30, 0.02, 0.28)


def disc_v(cu, cv, cz, r, mat, t=0.10, bar=True):
    """Roundel disc facing -v (front), centred on (cu, cz) at depth cv."""
    n = 16
    vs = []
    for vv in (cv - t / 2, cv + t / 2):
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append((cu + r * math.cos(a), vv, cz + r * math.sin(a)))
    c0, c1 = len(vs), len(vs) + 1
    vs += [(cu, cv - t / 2, cz), (cu, cv + t / 2, cz)]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs.append((c0, j, i))
        fs.append((c1, n + i, n + j))
        fs.append((i, j, n + j, n + i))
    m.solid(mat, vs, fs)
    if bar:
        m.box("White", cu - r * 0.98, cu + r * 0.98, cv - t / 2 - 0.07, cv - t / 2 - 0.01,
              cz - r * 0.27, cz + r * 0.27)


def disc_u(cu, cv, cz, r, mat, t=0.10, bar=True):
    """Roundel disc facing -u (east end), centred on (cv, cz) at u = cu."""
    n = 16
    vs = []
    for uu in (cu - t / 2, cu + t / 2):
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append((uu, cv + r * math.cos(a), cz + r * math.sin(a)))
    c0, c1 = len(vs), len(vs) + 1
    vs += [(cu - t / 2, cv, cz), (cu + t / 2, cv, cz)]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs.append((c0, i, j))
        fs.append((c1, n + j, n + i))
        fs.append((i, n + i, n + j, j))
    m.solid(mat, vs, fs)
    if bar:
        m.box("White", cu - t / 2 - 0.07, cu - t / 2 - 0.01, cv - r * 0.98, cv + r * 0.98,
              cz - r * 0.27, cz + r * 0.27)


def stack(cu, cv, zb, zt, w=1.05, d=0.85):
    m.box("Brick", cu - w / 2, cu + w / 2, cv - d / 2, cv + d / 2, zb, zt)
    m.box("Stone", cu - w / 2 - 0.07, cu + w / 2 + 0.07, cv - d / 2 - 0.07, cv + d / 2 + 0.07,
          zt - 0.28, zt - 0.06)
    for dv in (-d / 4, d / 4):
        m.prism("BrickDark", m.ngon(8, 0.14, cu, cv + dv, math.pi / 8), zt - 0.06, zt + 0.42)


def canopy(u0, u1, vw, vf, zt, zf):
    """Sloped platform canopy from the wall (vw, zt) down to the front edge (vf, zf)."""
    th = 0.13
    tv = [(u0, vw, zt), (u1, vw, zt), (u1, vf, zf), (u0, vf, zf)]
    bv = [(u, v, z - th) for (u, v, z) in tv]
    vs = tv + bv
    fs_top = [tuple(range(4))]
    # build as two lofted quads plus edges via solid with explicit faces
    faces = [(0, 1, 2, 3), (5, 4, 7, 6), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    m.solid("RoofTile", vs, faces)
    # white valance strip along the front edge
    m.box("White", u0, u1, vf - 0.03, vf + 0.04, zf - th - 0.30, zf - th + 0.02)
    # iron brackets under the canopy
    for cu in [u0 + 1.2 + 2.3 * k for k in range(int((u1 - u0 - 1.6) / 2.3) + 1)]:
        if cu > u1 - 0.8:
            continue
        p = [(vw + 0.02, zt - 0.95), (vw + 0.02, zt - 0.16), (vf - 0.55, zf + 0.10)]
        vsb = [(cu - 0.035, v, z) for v, z in p] + [(cu + 0.035, v, z) for v, z in p]
        m.solid("Iron", vsb, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])


# ------------------------------------------------------------------ lettering
LETTERS = {
    "B": [(0, .16, 0, 1), (.16, .62, .84, 1), (.16, .58, .42, .58), (.16, .64, 0, .16),
          (.55, .68, .58, .84), (.57, .68, 0, .42)],
    "r": [(0, .15, 0, .62), (.15, .52, .46, .62)],
    "e": [(0, .15, 0, .62), (.15, .55, .46, .62), (.15, .50, .24, .36)],
    "n": [(0, .15, 0, .62), (.45, .60, 0, .62), (.15, .45, .46, .62)],
    "t": [(0, .15, 0, .85), (.15, .48, .70, .85), (.15, .42, 0, .18)],
    "w": [(0, .13, .15, .62), (.47, .60, .15, .62), (.09, .26, 0, .38), (.33, .50, 0, .38)],
    "o": [(0, .14, 0, .62), (.46, .60, 0, .62), (.14, .46, .46, .62), (.14, .46, 0, .16)],
    "d": [(0, .15, 0, .62), (.15, .45, .46, .62), (.15, .45, 0, .16), (.45, .60, 0, 1)],
}
LWIDE = {"B": 0.68, "r": 0.52, "e": 0.55, "n": 0.60, "t": 0.48, "w": 0.60, "o": 0.60, "d": 0.60}


def text_width(text, h, gap=0.07):
    return sum(LWIDE[c] * h + gap for c in text) - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1, gap=0.07):
    s = s0
    for ch in text:
        w = LWIDE[ch] * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + gap
    return s


# ------------------------------------------------------------------ main blocks and roofs
EE, WE = 5.40, 5.00     # eaves heights: east block, west wing
m.box("Brick", -0.15, 11.55, -0.05, 10.32, 0.0, EE)
m.box("Brick", 11.20, 20.42, 4.72, 11.40, 0.0, WE)
m.box("BrickDark", -0.20, 11.60, -0.10, 10.37, 0.0, 0.55)
m.box("BrickDark", 11.15, 20.47, 4.67, 11.45, 0.0, 0.55)

pitched_u(-0.22, 11.68, -0.45, 10.75, EE - 0.05, 7.70)
pitched_u(10.85, 20.55, 4.35, 11.80, WE - 0.05, 7.30)
stack(3.2, 5.15, 6.6, 9.15)
stack(9.8, 5.15, 6.8, 8.85, w=0.9, d=0.75)
stack(15.5, 6.8, 5.6, 9.25)
stack(19.7, 8.2, 5.6, 8.95)
# aerial mast at the west end
m.prism("Silver", m.ngon(6, 0.045, 20.1, 9.8, 0), WE + 0.4, WE + 6.4)
m.box("Silver", 19.55, 20.65, 9.76, 9.84, WE + 4.6, WE + 4.68)
m.box("Silver", 19.75, 20.45, 9.76, 9.84, WE + 5.4, WE + 5.48)

# ------------------------------------------------------------------ east gabled bay (arched window)
m.box("Brick", 0.05, 4.70, -1.35, 0.60, 0.0, EE)
pitched_v(-0.30, 5.05, -1.48, 1.15, EE - 0.05, 8.35)
bf = m.wall((0.05, -1.35), (4.70, -1.35))
BW = bf.len
band(bf, 0.0, 0.85, "BrickDark", 0.05)
band(bf, 0.82, 1.02, "Stone", 0.10)
band(bf, 4.92, 5.18, "Stone", 0.12)
gk = 0
for zq in [0.95 + 0.55 * k for k in range(8)]:
    wq = 0.34 if gk % 2 == 0 else 0.26
    bf.rect("Stone", 0.0, wq, zq, zq + 0.48, 0, 0.09)
    bf.rect("Stone", BW - wq, BW, zq, zq + 0.48, 0, 0.09)
    gk += 1
gable_tri(bf, 0.0, BW, EE - 0.05, 8.32)
for dx in (1.55, 2.33, 3.11):
    bf.poly("BrickDark", [(dx - 0.16, 7.55), (dx + 0.16, 7.55), (dx, 7.23)], 0.24, 0.285)
# centre arched window with stone surround and mullions
CS = BW / 2
bf.rect("Stone", CS - 0.86, CS - 0.62, 1.05, 3.55, 0, 0.12)
bf.rect("Stone", CS + 0.62, CS + 0.86, 1.05, 3.55, 0, 0.12)
bf.arch_band(CS, 0.62, 3.55, 0.95, 0.24, "Stone", 0, 0.12, 10)
apts = [(CS - 0.62, 1.05), (CS + 0.62, 1.05)]
apts += [(CS + 0.62 * math.cos(math.pi * i / 10), 3.55 + 0.95 * math.sin(math.pi * i / 10))
         for i in range(11)]
bf.slab("Glass", apts, 0, 0.05)
bf.rect("Stone", CS - 0.05, CS + 0.05, 1.05, 4.28, 0.05, 0.11)
bf.rect("Stone", CS - 0.62, CS + 0.62, 2.55, 2.65, 0.05, 0.11)
bf.arch_band(CS, 0.52, 3.55, 0.85, 0.10, "Stone", 0.05, 0.11, 10)
bf.rect("Stone", CS - 0.95, CS + 0.95, 0.88, 1.05, 0, 0.18)
for s in (0.95, BW - 0.95):
    sash(bf, s, 0.72, 1.05, 4.05, cols=1, rows=4)
# bay side windows (east and west faces)
bew = m.wall((0.05, 0.60), (0.05, -1.35))
sash(bew, 0.98, 0.72, 1.05, 4.05, cols=1, rows=4, surround=False)
bww = m.wall((4.70, -1.35), (4.70, 0.60))
sash(bww, 0.98, 0.72, 1.05, 4.05, cols=1, rows=4, surround=False)
band(bww, 4.92, 5.18, "Stone", 0.10)

# ------------------------------------------------------------------ entrance front (purple fascia, teal doors)
ef = m.wall((5.20, 0.0), (11.45, 0.0))
band(ef, 0.0, 0.55, "BrickDark", 0.04)
m.box("Purple", 5.00, 11.60, -0.30, 0.02, 3.02, 3.92)
sf = m.wall((5.20, -0.30), (11.45, -0.30))
tw = text_width("Brentwood", 0.52)
wall_text(sf, "Brentwood", sf.len / 2 - tw / 2, 3.22, 0.52, "White", 0.0, 0.05)
ef.rect("Teal", 0.0, ef.len, 2.72, 3.02, 0, 0.10)
ef.rect("Clad", 0.0, 0.35, 0.30, 2.72, 0, 0.08)
ef.rect("Clad", ef.len - 0.30, ef.len, 0.30, 2.72, 0, 0.08)
for cs in (1.40, 3.40, 5.35):
    ef.rect("Teal", cs - 0.82, cs + 0.82, 0.18, 2.72, 0, 0.12)
    ef.rect("Glass", cs - 0.66, cs + 0.66, 0.28, 2.58, 0.10, 0.16)
    ef.rect("Silver", cs - 0.035, cs + 0.035, 0.28, 2.58, 0.16, 0.205)
    ef.rect("Teal", cs - 0.82, cs + 0.82, 2.02, 2.16, 0.12, 0.17)
    for hx in (cs - 0.14, cs + 0.14):
        ef.rect("Silver", hx - 0.022, hx + 0.022, 1.02, 1.42, 0.16, 0.22)
ef.rect("RedBox", 4.35, 4.75, 1.35, 1.85, 0, 0.10)
ef.rect("White", 4.38, 4.72, 1.68, 1.82, 0.10, 0.12)
# information board on the step face west of the entrance; timetable board by the bay
stw = m.wall((11.47, 0.0), (11.47, 4.80))
stw.rect("White", 1.75, 2.65, 1.25, 2.45, 0, 0.07)
stw.rect("PosterBlue", 1.82, 2.58, 2.18, 2.38, 0.07, 0.085)
stw.rect("GlassLite", 1.82, 2.58, 1.35, 2.10, 0.07, 0.085)
bww.rect("White", 1.55, 2.25, 1.30, 2.30, 0, 0.06)
bww.rect("PosterBlue", 1.60, 2.20, 2.05, 2.22, 0.06, 0.075)
downpipe(ef, 0.18, 0.0, 3.0)
# ticket machine on the forecourt
m.box("Clad", 5.45, 6.25, -1.75, -1.30, 0.06, 1.50)
m.box("White", 5.45, 6.25, -1.75, -1.30, 1.50, 1.56)
tmw = m.wall((5.45, -1.75), (6.25, -1.75))
tmw.rect("Glass", 0.18, 0.62, 0.95, 1.35, 0, 0.04)


# ------------------------------------------------------------------ west gabled bays
m.box("Brick", 13.40, 17.60, 3.55, 5.30, 0.0, WE)
pitched_v(13.10, 17.90, 3.42, 5.60, WE - 0.05, 7.55)
wbf = m.wall((13.40, 3.55), (17.60, 3.55))
band(wbf, 0.0, 0.55, "BrickDark", 0.04)
band(wbf, 4.62, 4.85, "Stone", 0.10)
for s in (1.05, 3.15):
    sash(wbf, s, 0.70, 1.05, 3.90, cols=1, rows=4)
gable_tri(wbf, 0.0, wbf.len, WE - 0.05, 7.52)
disc_v(15.50, 3.24, 6.30, 0.50, "Purple")

m.box("Brick", 18.80, 20.55, 3.90, 5.30, 0.0, 4.60)
pitched_v(18.50, 20.85, 3.78, 5.40, 4.55, 6.70)
w2f = m.wall((18.80, 3.90), (20.55, 3.90))
sash(w2f, w2f.len / 2, 0.80, 1.00, 3.40, cols=1, rows=3)
gable_tri(w2f, 0.0, w2f.len, 4.55, 6.68)

wnw = m.wall((11.45, 4.80), (20.35, 4.80))
sash(wnw, 0.85, 0.70, 1.05, 3.90, cols=1, rows=4, surround=False)
sash(wnw, 6.65, 0.65, 1.20, 3.60, cols=1, rows=3, surround=False)
band(wnw, 0.0, 0.55, "BrickDark", 0.04)
downpipe(wnw, 0.30, 0.0, WE - 0.05)

# ------------------------------------------------------------------ end walls and gables
ew = wall_e = m.wall((0.0, 10.32), (0.0, 0.0))
band(ew, 4.92, 5.18, "Stone", 0.12)
band(ew, 0.0, 0.55, "BrickDark", 0.04)
for s in (3.4, 6.9):
    sash(ew, s, 1.05, 1.20, 4.20, cols=2, rows=4)
ew.poly("Brick", [(0.0, EE - 0.05), (10.32, EE - 0.05), (5.16, 7.68)], 0, 0.24)
bar2d(ew, (0.0, EE - 0.05), (5.16, 7.68), 0.20, "Stone", 0, 0.31)
bar2d(ew, (5.16, 7.68), (10.32, EE - 0.05), 0.20, "Stone", 0, 0.31)
ew.rect("Stone", 5.05, 5.27, 7.62, 7.92, 0.02, 0.22)
downpipe(ew, 0.30, 0.0, EE - 0.05)
disc_u(-0.62, 0.35, 4.35, 0.62, "Purple")
m.box("Iron", -0.57, 0.05, 0.30, 0.40, 4.30, 4.40)

wgt = m.wall((11.55, 0.0), (11.55, 10.32))
wgt.poly("Brick", [(0.0, EE - 0.05), (10.32, EE - 0.05), (5.16, 7.68)], 0, 0.24)
bar2d(wgt, (0.0, EE - 0.05), (5.16, 7.68), 0.20, "Stone", 0, 0.31)
bar2d(wgt, (5.16, 7.68), (10.32, EE - 0.05), 0.20, "Stone", 0, 0.31)

we_ = m.wall((20.42, 4.72), (20.42, 11.40))
band(we_, 0.0, 0.55, "BrickDark", 0.04)
sash(we_, 1.90, 0.90, 1.20, 3.60, cols=1, rows=3, surround=False)
we_.rect("DoorDark", 4.90, 5.95, 0.12, 2.50, 0, 0.06)
we_.rect("White", 4.82, 6.03, 2.50, 2.62, 0, 0.08)
we_.rect("Stone", 4.75, 6.10, 0.0, 0.14, 0, 0.30)
we_.poly("Brick", [(0.0, WE - 0.05), (6.68, WE - 0.05), (3.34, 7.28)], 0, 0.24)
bar2d(we_, (0.0, WE - 0.05), (3.34, 7.28), 0.20, "Stone", 0, 0.31)
bar2d(we_, (3.34, 7.28), (6.68, WE - 0.05), 0.20, "Stone", 0, 0.31)

# ------------------------------------------------------------------ platform (south) side
es = m.wall((11.55, 10.32), (0.0, 10.32))
band(es, 0.0, 0.55, "BrickDark", 0.04)
for d0, d1 in ((1.2, 2.8), (5.6, 7.2)):
    es.rect("White", d0 - 0.09, d1 + 0.09, 0.08, 2.68, 0, 0.06)
    es.rect("DoorDark", d0, d1, 0.12, 2.55, 0.06, 0.11)
    es.rect("Silver", (d0 + d1) / 2 - 0.03, (d0 + d1) / 2 + 0.03, 1.15, 1.75, 0.11, 0.16)
for s in (4.2, 8.6, 10.6):
    sash(es, s, 1.30, 1.30, 3.30, cols=2, rows=3, surround=False)
downpipe(es, 0.35, 0.0, EE - 0.05)
downpipe(es, 11.2, 0.0, EE - 0.05)

ws_ = m.wall((20.42, 11.40), (11.20, 11.40))
band(ws_, 0.0, 0.55, "BrickDark", 0.04)
for s in (3.0, 6.0):
    sash(ws_, s, 1.20, 1.20, 3.40, cols=2, rows=3, surround=False)
ws_.rect("DoorDark", 7.4, 8.6, 0.12, 2.50, 0, 0.08)
sash(ws_, 9.0, 1.20, 1.20, 3.40, cols=2, rows=3, surround=False)

canopy(-0.30, 11.70, 10.32, 14.30, 4.25, 3.30)
canopy(11.10, 20.60, 11.40, 14.90, 3.95, 3.02)
m.box("Iron", 4.90, 6.30, 13.88, 14.02, 2.70, 3.22)
m.box("Glass", 5.02, 6.18, 13.86, 13.90, 2.82, 3.10)
m.box("Concrete", -1.20, 21.80, 10.10, 15.30, 0.0, 0.12)
m.box("White", -1.00, 21.60, 14.82, 15.02, 0.12, 0.135)

# ------------------------------------------------------------------ street forecourt (north)
m.box("Forecourt", -1.40, 22.40, -4.70, 0.45, 0.0, 0.06)
m.box("Forecourt", 11.00, 22.40, 2.50, 4.75, 0.0, 0.06)
m.box("Clad", -1.90, -0.70, 2.20, 4.10, 0.06, 2.30)
m.box("CladRib", -1.98, -0.62, 2.12, 4.18, 2.30, 2.42)
# silver crowd railings in front of the entrance
cu = 4.4
while cu <= 12.4:
    m.box("Silver", cu - 0.03, cu + 0.03, -3.44, -3.36, 0.06, 1.08)
    cu += 1.6
m.box("Silver", 4.35, 12.45, -3.44, -3.36, 1.00, 1.10)
m.box("Silver", 4.35, 12.45, -3.44, -3.36, 0.52, 0.60)
# black iron railings on a dwarf wall along the west wing front
m.box("Brick", 11.40, 21.00, 3.18, 3.42, 0.06, 0.48)
m.box("Stone", 11.35, 21.05, 3.13, 3.47, 0.48, 0.54)
cu = 11.5
while cu <= 21.0:
    m.box("Iron", cu - 0.022, cu + 0.022, 3.26, 3.34, 0.54, 1.30)
    cu += 0.9
m.box("Iron", 11.40, 21.00, 3.26, 3.34, 1.26, 1.34)

m.finish("BrentwoodStation", "ST_", ANCHOR, frame=(A[0], A[1], UX, UY))
