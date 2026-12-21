"""The Swan, 123 High Street, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the High Street frontage and
v back into the plot, then rotated onto the OSM outline. Origin = footprint centre at
ground level.

Source: Martin Addison's Geograph photo 957099 (CC BY-SA 2.0) shows the two-storey red
brick pub: white stone pilasters and window surrounds, four upper sash windows with
maroon frames, three arched ground-floor windows under a maroon fascia reading
'THE SWAN', a splayed corner entrance, hanging baskets and lanterns, a projecting
black swan sign, a red clay tile roof with coped gables, and tall brick chimneys.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.6196815, 0.2987865)  # lat, lon of the footprint centre
A = (-0.10, -8.90)                # west end of the main frontage, metres from origin
UX, UY = 0.952461, 0.304661       # unit vector along the frontage (east-north-east)

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.25, 0.072, 0.038), .95, 0),
    "BrickDark":  ((0.17, 0.048, 0.026), .95, 0),
    "Stone":      ((0.78, 0.74, 0.65), .85, 0),
    "StoneShade": ((0.56, 0.52, 0.45), .9, 0),
    "Maroon":     ((0.135, 0.014, 0.030), .65, 0),
    "MaroonDark": ((0.065, 0.007, 0.015), .7, 0),
    "Glass":      ((0.030, 0.038, 0.046), .25, 0),
    "Curtain":    ((0.56, 0.58, 0.55), .65, 0),
    "RoofTile":   ((0.30, 0.100, 0.055), .9, 0),
    "RoofRidge":  ((0.22, 0.070, 0.040), .9, 0),
    "Black":      ((0.024, 0.025, 0.028), .6, 0),
    "Plant":      ((0.075, 0.22, 0.055), .9, 0),
    "Flower":     ((0.72, 0.25, 0.35), .8, 0),
    "FlowerW":    ((0.86, 0.83, 0.78), .8, 0),
    "SignWhite":  ((0.87, 0.85, 0.79), .7, 0),
    "Plinth":     ((0.065, 0.060, 0.060), .85, 0),
    "LampGlass":  ((0.90, 0.80, 0.55), .35, 0),
    "ChimneyPot": ((0.48, 0.20, 0.10), .9, 0),
}

# footprint in (u, v): main frontage on v=0, splayed west corner on the left
UV = [(0.0, 0.0), (8.35, 0.0), (8.29, 16.85), (-2.73, 16.89), (-2.67, 0.04)]
L = 8.35
Z_EAVES = 6.35
Z_CORNICE = 6.05

m = Model(MATS)
m.prism("Brick", UV, 0.0, Z_EAVES)
m.prism("Plinth", UV, 0.0, 0.04)

# walls seen from outside, in (u, v)
f = m.wall((0.0, 0.0), (L, 0.0))            # High Street frontage
c = m.wall((-2.67, 0.04), (0.0, 0.0))       # splayed west corner
r = m.wall((8.35, 0.0), (8.29, 16.85))      # east side
l = m.wall((-2.73, 16.89), (-2.67, 0.04))   # west side
b = m.wall((8.29, 16.85), (-2.73, 16.89))   # rear


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


LETTERS = {
    "T": [(0, 1, .84, 1), (.41, .59, 0, 1)],
    "H": [(0, .18, 0, 1), (.82, 1, 0, 1), (.18, .82, .42, .58)],
    "E": [(0, .18, 0, 1), (.18, 1, .84, 1), (.18, .78, .42, .58), (.18, 1, 0, .16)],
    "S": [(0, 1, .84, 1), (0, .18, .42, 1), (0, 1, .42, .58), (.82, 1, 0, .58), (0, 1, 0, .16)],
    "W": [(0, .16, .2, 1), (.36, .52, 0, .6), (.48, .64, 0, .6), (.84, 1, .2, 1),
          (0, .52, 0, .16), (.48, 1, 0, .16)],
    "A": [(0, .16, 0, .7), (.84, 1, 0, .7), (.28, .72, .68, 1), (.16, .84, .28, .42)],
    "N": [(0, .16, 0, 1), (.84, 1, 0, 1), (.16, .36, .66, .9), (.34, .56, .36, .68), (.54, .86, .08, .4)],
}


def wall_text(wall, text, s0, z0, h, mat, d0, d1, space=0.18):
    s = s0
    for ch in text:
        if ch == " ":
            s += space
            continue
        w = h * (1.05 if ch == "W" else 0.78)
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + 0.07
    return s


def sash(wall, s, w, z0, z1, glass="Curtain", frame="Maroon", cols=3, rows=4, surround=True, d=0.10):
    a, b = s - w / 2, s + w / 2
    if surround:
        wall.rect("Stone", a - 0.16, b + 0.16, z0 - 0.04, z1 + 0.14, 0, 0.045)
        wall.rect("Stone", a - 0.22, b + 0.22, z1 + 0.14, z1 + 0.32, 0, 0.11)
        wall.rect("Stone", a - 0.20, b + 0.20, z0 - 0.18, z0, 0, 0.17)
    wall.window(s, w, z0, z1, glass=glass, frame=frame, trim="Stone", cols=cols, rows=rows,
                t=0.08, depth=d, sill=not surround)


def arched_pub_window(wall, s, hw, z0, spring, rise, trim=0.18, seg=10):
    # stone surround jambs and arch ring
    wall.rect("Stone", s - hw - trim, s - hw, z0, spring, 0, 0.10)
    wall.rect("Stone", s + hw, s + hw + trim, z0, spring, 0, 0.10)
    wall.arch_band(s, hw, spring, rise, trim, "Stone", 0, 0.10, seg)
    # glass starting at the sill
    pts = [(s - hw, z0), (s + hw, z0)]
    pts += [(s + hw * math.cos(math.pi * i / seg), spring + rise * math.sin(math.pi * i / seg))
            for i in range(seg + 1)]
    wall.slab("Glass", pts, 0, 0.045)
    # maroon inner frame, mullions and transoms
    wall.arch_band(s, hw - 0.09, spring, rise - 0.06, 0.09, "Maroon", 0.045, 0.10, seg)
    wall.rect("Maroon", s - hw, s - hw + 0.09, z0, spring, 0.045, 0.10)
    wall.rect("Maroon", s + hw - 0.09, s + hw, z0, spring, 0.045, 0.10)
    wall.rect("Maroon", s - hw, s + hw, z0, z0 + 0.09, 0.045, 0.10)
    wall.rect("Maroon", s - hw, s + hw, spring - 0.055, spring + 0.035, 0.045, 0.10)
    wall.rect("Maroon", s - 0.035, s + 0.035, z0, spring + rise * 0.86, 0.05, 0.11)
    wall.rect("Maroon", s - hw, s + hw, 1.42, 1.48, 0.05, 0.11)
    wall.rect("Stone", s - hw - 0.20, s + hw + 0.20, z0 - 0.16, z0, 0, 0.22)


# ------------------------------------------------------------------ High Street front
f.rect("Plinth", 0.0, L, 0.0, 0.55, 0.0, 0.07)
f.rect("StoneShade", 0.0, L, 0.50, 0.57, 0.0, 0.10)

for s in (2.20, 6.15):
    arched_pub_window(f, s, 0.78, 0.55, 1.85, 0.58)

# maroon fascia with gold lines and 'THE SWAN'
f.rect("Maroon", 0.22, 8.13, 2.62, 3.22, 0.0, 0.16)
f.rect("SignWhite", 0.22, 8.13, 3.18, 3.23, 0.16, 0.18)
f.rect("SignWhite", 0.22, 8.13, 2.61, 2.66, 0.16, 0.18)
wall_text(f, "THE SWAN", 2.98, 2.76, 0.30, "SignWhite", 0.16, 0.19)

# upper floor: stone pilasters and two wide sash windows (a third sits on the corner)
for s0, s1 in ((0.0, 0.27), (4.05, 4.25), (8.08, L)):
    f.rect("Stone", s0, s1, 3.26, Z_CORNICE, 0.0, 0.085)
    f.rect("Stone", s0 - 0.035, s1 + 0.035, 5.86, 6.05, 0.0, 0.13)
    f.rect("Stone", s0 - 0.025, s1 + 0.025, 3.26, 3.48, 0.0, 0.11)

for s in (2.20, 6.15):
    sash(f, s, 1.46, 4.02, 5.72)

# stone cornice and brick parapet with a central coped gable
f.rect("StoneShade", 0.0, L, Z_CORNICE - 0.04, Z_CORNICE + 0.14, 0.0, 0.20)
f.rect("Stone", 0.0, L, Z_CORNICE + 0.14, Z_CORNICE + 0.32, 0.0, 0.32)
f.rect("Stone", 0.0, L, Z_CORNICE + 0.32, Z_CORNICE + 0.40, 0.0, 0.20)
f.rect("Brick", 0.0, 2.85, Z_CORNICE + 0.40, Z_CORNICE + 0.86, 0.0, 0.26)
f.rect("Brick", 5.55, L, Z_CORNICE + 0.40, Z_CORNICE + 0.86, 0.0, 0.26)
f.rect("Stone", -0.04, 2.89, Z_CORNICE + 0.86, Z_CORNICE + 0.98, 0.0, 0.32)
f.rect("Stone", 5.51, L + 0.04, Z_CORNICE + 0.86, Z_CORNICE + 0.98, 0.0, 0.32)
# central shaped gable
gable = [(2.85, Z_CORNICE + 0.40), (5.55, Z_CORNICE + 0.40), (5.20, 7.22), (4.20, 8.02), (3.20, 7.22)]
f.poly("Brick", gable, 0.0, 0.30)
bar2d(f, (2.85, Z_CORNICE + 0.43), (3.20, 7.22), 0.16, "Stone", 0.0, 0.36)
bar2d(f, (3.20, 7.22), (4.20, 8.02), 0.16, "Stone", 0.0, 0.36)
bar2d(f, (4.20, 8.02), (5.20, 7.22), 0.16, "Stone", 0.0, 0.36)
bar2d(f, (5.20, 7.22), (5.55, Z_CORNICE + 0.43), 0.16, "Stone", 0.0, 0.36)
f.rect("Stone", 4.10, 4.30, 8.02, 8.42, 0.0, 0.20)      # finial
m.box("Stone", -0.02, 0.14, 0.0, 0.30, Z_CORNICE + 0.4, 8.55)

# splayed corner: corner entrance, small fascia, upper window and quoins
c.rect("Plinth", 0.0, c.len, 0.0, 0.50, 0.0, 0.07)
c.rect("Stone", 0.0, 0.26, 0.0, Z_CORNICE, 0.0, 0.09)
c.rect("Stone", c.len - 0.26, c.len, 0.0, Z_CORNICE, 0.0, 0.09)
c.rect("StoneShade", 0.0, c.len, Z_CORNICE - 0.04, Z_CORNICE + 0.14, 0.0, 0.20)
c.rect("Stone", 0.0, c.len, Z_CORNICE + 0.14, Z_CORNICE + 0.32, 0.0, 0.30)
c.rect("Brick", 0.0, c.len, Z_CORNICE + 0.40, Z_CORNICE + 0.78, 0.0, 0.26)
c.rect("Stone", 0.0, c.len, Z_CORNICE + 0.78, Z_CORNICE + 0.90, 0.0, 0.32)
# door opening (s = 0.62..1.82)
c.rect("Stone", 0.48, 0.62, 0.0, 2.56, 0.0, 0.12)
c.rect("Stone", 1.82, 1.96, 0.0, 2.56, 0.0, 0.12)
c.rect("Stone", 0.48, 1.96, 2.42, 2.62, 0.0, 0.14)
c.rect("MaroonDark", 0.62, 1.82, 0.06, 2.42, 0.0, 0.06)
c.rect("Glass", 0.78, 1.66, 1.25, 2.22, 0.06, 0.085)
c.rect("Maroon", 1.18, 1.26, 1.25, 2.22, 0.085, 0.10)
c.rect("MaroonDark", 0.78, 1.66, 0.28, 1.05, 0.06, 0.09)
c.rect("Stone", 0.45, 2.02, 0.0, 0.10, 0.0, 0.45)
c.rect("Maroon", 0.30, 2.24, 2.70, 3.14, 0.0, 0.16)
c.rect("SignWhite", 0.30, 2.24, 3.10, 3.15, 0.16, 0.18)
wall_text(c, "SWAN", 0.76, 2.82, 0.22, "SignWhite", 0.16, 0.19)
sash(c, 1.34, 0.98, 4.02, 5.72, cols=2, rows=4)

# hanging baskets on the frontage
for u in (0.50, 2.25, 3.95, 5.65, 7.45):
    m.box("Black", u - 0.02, u + 0.02, -0.50, 0.0, 3.45, 3.49)
    m.box("Black", u - 0.20, u + 0.20, -0.56, -0.22, 3.18, 3.44)
    m.box("Plant", u - 0.30, u + 0.30, -0.66, -0.16, 3.42, 3.78)
    m.box("Plant", u - 0.36, u + 0.36, -0.70, -0.22, 3.36, 3.56)
    for k, dx in enumerate((-0.22, 0.0, 0.22)):
        mat = ("Flower", "FlowerW", "Flower")[k]
        m.box(mat, u + dx - 0.07, u + dx + 0.07, -0.72, -0.66, 3.54, 3.68)

# wall lanterns at either end of the fascia
for u in (0.34, 8.01):
    m.box("Black", u - 0.05, u + 0.05, -0.34, 0.0, 2.96, 3.00)
    m.box("Black", u - 0.02, u + 0.02, -0.32, 0.0, 2.88, 2.98)
    m.box("LampGlass", u - 0.09, u + 0.09, -0.42, -0.24, 2.66, 2.88)
    m.box("Black", u - 0.11, u + 0.11, -0.44, -0.22, 2.62, 2.67)
    m.box("Black", u - 0.12, u + 0.12, -0.45, -0.21, 2.88, 2.93)
    m.cone("Black", [(u - 0.11, -0.44, 2.93), (u + 0.11, -0.44, 2.93),
                     (u + 0.11, -0.22, 2.93), (u - 0.11, -0.22, 2.93)], (u, -0.33, 3.06))

# downpipes
for u in (0.12, 8.22):
    f.rect("Black", u - 0.055, u + 0.055, 0.05, Z_CORNICE + 0.10, 0.0, 0.11)
    f.rect("Black", u - 0.09, u + 0.09, 0.40, 0.50, 0.0, 0.15)
    f.rect("Black", u - 0.09, u + 0.09, 5.50, 5.60, 0.0, 0.15)

# ------------------------------------------------------------------ projecting swan sign
SU, SZ = 4.15, 5.22
m.box("Black", SU - 0.03, SU + 0.03, -1.05, 0.0, 5.86, 5.91)       # top bracket arm
m.box("Black", SU - 0.06, SU + 0.06, -0.05, 0.0, 5.60, 6.05)      # wall plate
m.box("Black", SU - 0.025, SU + 0.025, -0.80, 0.0, 5.20, 5.24)    # lower support arm
m.box("Black", SU - 0.025, SU + 0.025, -0.97, -0.92, 5.36, 5.86)  # hanger
m.box("Black", SU - 0.04, SU + 0.04, -1.14, -0.32, 4.72, 5.76)    # board


def sign_plate(pts, mat="SignWhite", half=0.045):
    vs = [(SU - half, -v, SZ + z) for v, z in pts] + [(SU + half, -v, SZ + z) for v, z in pts]
    n = len(pts)
    m.solid(mat, vs, [tuple(range(n)), tuple(range(n, 2 * n))] +
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def sign_ellipse(cv, cz, rv, rz, n=10):
    return [(cv + rv * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]


def sign_bar(p0, p1, w):
    dv, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dv, dz)
    nv, nz = -dz / ln * w / 2, dv / ln * w / 2
    return [(p0[0] + nv, p0[1] + nz), (p0[0] - nv, p0[1] - nz),
            (p1[0] - nv, p1[1] - nz), (p1[0] + nv, p1[1] + nz)]


# white border on both faces
for half0, half1 in ((-0.043, -0.049), (0.043, 0.049)):
    for a, b2 in (((0.36, -0.02), (1.10, -0.02)), ((0.36, 0.52), (1.10, 0.52)),
                  ((0.36, -0.02), (0.36, 0.52)), ((1.10, -0.02), (1.10, 0.52))):
        dv, dz = b2[0] - a[0], b2[1] - a[1]
        ln = math.hypot(dv, dz)
        nv, nz = -dz / ln * 0.018, dv / ln * 0.018
        vs = [(SU + half0, -(a[0] + nv), SZ + a[1] + nz), (SU + half0, -(a[0] - nv), SZ + a[1] - nz),
              (SU + half0, -(b2[0] - nv), SZ + b2[1] - nz), (SU + half0, -(b2[0] + nv), SZ + b2[1] + nz),
              (SU + half1, -(a[0] + nv), SZ + a[1] + nz), (SU + half1, -(a[0] - nv), SZ + a[1] - nz),
              (SU + half1, -(b2[0] - nv), SZ + b2[1] - nz), (SU + half1, -(b2[0] + nv), SZ + b2[1] + nz)]
        m.solid("SignWhite", vs, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                                  (2, 3, 7, 6), (3, 0, 4, 7)])

sign_plate(sign_ellipse(0.66, -0.07, 0.25, 0.105))                    # swan body
sign_plate(sign_bar((0.45, -0.02), (0.40, 0.22), 0.09))               # neck
sign_plate(sign_ellipse(0.42, 0.25, 0.07, 0.045, 8))                  # head
sign_plate(sign_bar((0.36, 0.24), (0.32, 0.21), 0.035))               # beak
sign_plate(sign_bar((0.68, 0.02), (0.82, 0.11), 0.065))               # wing
sign_plate(sign_bar((0.72, 0.05), (0.88, 0.03), 0.045))

# ------------------------------------------------------------------ side and rear elevations
for wall, up, low in (
    (r, (3.0, 6.8, 10.6, 14.2), (3.4, 8.0, 12.4)),
    (l, (4.2, 8.4, 12.6), (5.0, 10.0)),
    (b, (3.0, 6.2, 9.4), (4.5, 8.2)),
):
    wall.rect("Plinth", 0.0, wall.len, 0.0, 0.55, 0.0, 0.06)
    wall.rect("StoneShade", 0.0, wall.len, Z_CORNICE - 0.04, Z_CORNICE + 0.14, 0.0, 0.16)
    wall.rect("Stone", 0.0, wall.len, Z_CORNICE + 0.14, Z_CORNICE + 0.32, 0.0, 0.26)
    wall.rect("Brick", 0.0, wall.len, Z_CORNICE + 0.40, Z_CORNICE + 0.78, 0.0, 0.24)
    wall.rect("Stone", 0.0, wall.len, Z_CORNICE + 0.78, Z_CORNICE + 0.90, 0.0, 0.30)
    for s in up:
        sash(wall, s, 1.10, 4.02, 5.72, surround=True, d=0.09)
    for s in low:
        wall.window(s, 1.30, 1.10, 2.95, glass="Curtain", frame="Maroon", trim="Stone",
                    cols=3, rows=4, t=0.08, depth=0.09, sill=True, lintel="Stone")

# service doors on the east side and rear
for wall, s in ((r, 15.4), (b, 10.9)):
    wall.rect("MaroonDark", s - 0.55, s + 0.55, 0.05, 2.35, 0.0, 0.07)
    wall.rect("Stone", s - 0.70, s + 0.70, 2.35, 2.55, 0.0, 0.14)
    wall.rect("Stone", s - 0.70, s - 0.55, 0.0, 2.35, 0.0, 0.12)
    wall.rect("Stone", s + 0.55, s + 0.70, 0.0, 2.35, 0.0, 0.12)

for wall, s in ((r, 1.2), (r, 16.2), (l, 1.4), (l, 16.2)):
    wall.rect("Black", s - 0.055, s + 0.055, 0.05, Z_CORNICE + 0.10, 0.0, 0.11)

# ------------------------------------------------------------------ roof, chimneys and aerial
A0, B0, C0, D0 = (0.0, 0.22, Z_EAVES - 0.05), (L, 0.22, Z_EAVES - 0.05), (8.29, 16.62, Z_EAVES - 0.05), (-2.55, 16.62, Z_EAVES - 0.05)
R1, R2 = (0.80, 8.35, 8.55), (7.45, 8.35, 8.55)
m.solid("RoofTile", [A0, B0, C0, D0, R1, R2],
        [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])
# ridge tiles
m.box("RoofRidge", 0.78, 7.47, 8.25, 8.45, 8.50, 8.62)

for cu, cv, z0, z1, pots in ((1.10, 4.40, 7.10, 9.55, 2), (7.05, 11.40, 7.55, 9.70, 2)):
    m.box("Brick", cu - 0.50, cu + 0.50, cv - 0.38, cv + 0.38, z0, z1)
    m.box("Stone", cu - 0.55, cu + 0.55, cv - 0.43, cv + 0.43, z1 - 0.38, z1 - 0.22)
    m.box("StoneShade", cu - 0.58, cu + 0.58, cv - 0.46, cv + 0.46, z1 - 0.16, z1)
    for dv in (-0.20, 0.20):
        m.prism("ChimneyPot", m.ngon(8, 0.12, cu, cv + dv, math.pi / 8), z1, z1 + 0.55)

# TV aerial on the ridge
for x0, x1, z in ((1.58, 2.44, 9.30), (1.70, 2.32, 9.55), (1.78, 2.24, 9.80), (1.84, 2.18, 10.05)):
    m.box("Black", x0, x1, 8.36, 8.40, z, z + 0.035)
m.box("Black", 1.99, 2.03, 8.36, 8.40, 8.62, 10.10)

m.finish("BrentwoodSwan", "SW_", ANCHOR, frame=(A[0], A[1], UX, UY))
