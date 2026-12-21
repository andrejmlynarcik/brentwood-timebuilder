"""Brentwood Theatre, 15 Shenfield Road, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the frontage (left to right
as seen from Shenfield Road) and v back into the plot, then rotated onto the game's
OSM plot outline. Origin = footprint centre at ground level. The theatre sits behind
the Hermitage with its entrance front facing south-east toward Shenfield Road.

Source: John Winfield's Geograph photo 34064 (CC BY-SA 2.0) shows the yellow rendered
community theatre opened in 1993: a curved grey barrel-vaulted canopy roof overhanging
the projecting centre bay, carried on a tall blue steel column at its left front;
grey vertical-ribbed cladding with blue 'BRENTWOOD THEATRE' block letters above a band
of six white-framed upper windows; deep blue doors either side of a white-framed
servery hatch with blue starry panels and a small blue notice board; floodlights on
the yellow wall; and red-brown block paving in front.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.6222195, 0.3064755)  # lat, lon of the footprint centre
A = (-18.4875, -16.0836)          # left end of the long front edge, metres from origin
UX, UY = 0.859541, 0.511067       # unit vector along the frontage (east-north-east)

MATS = {  # linear base colour, roughness, metallic
    "Yellow":      ((0.74, 0.50, 0.075), .90, 0),
    "YellowDark":  ((0.56, 0.365, 0.050), .92, 0),
    "YellowLite":  ((0.82, 0.60, 0.12), .90, 0),
    "Roof":        ((0.052, 0.060, 0.074), .55, 0.25),
    "RoofUnder":   ((0.090, 0.096, 0.108), .65, 0.15),
    "Steel":       ((0.032, 0.036, 0.044), .55, 0.30),
    "Clad":        ((0.300, 0.310, 0.315), .55, 0.35),
    "CladRib":     ((0.205, 0.215, 0.225), .55, 0.35),
    "RoofFlat":    ((0.080, 0.086, 0.096), .70, 0.10),
    "White":       ((0.82, 0.82, 0.80), .55, 0),
    "GlassSky":    ((0.20, 0.235, 0.26), .18, 0),
    "Glass":       ((0.030, 0.038, 0.046), .25, 0),
    "BlueDoor":    ((0.022, 0.045, 0.240), .55, 0),
    "BlueDark":    ((0.012, 0.024, 0.130), .60, 0),
    "BlueCol":     ((0.030, 0.062, 0.330), .42, 0.15),
    "BlueSign":    ((0.026, 0.048, 0.250), .50, 0.10),
    "BluePanel":   ((0.040, 0.090, 0.350), .55, 0),
    "StarBlue":    ((0.050, 0.065, 0.300), .55, 0),
    "Poster":      ((0.80, 0.30, 0.36), .80, 0),
    "Paving":      ((0.195, 0.098, 0.075), .95, 0),
    "PavingLite":  ((0.30, 0.17, 0.125), .95, 0),
    "Plinth":      ((0.070, 0.066, 0.066), .85, 0),
    "Lamp":        ((0.030, 0.030, 0.035), .50, 0.30),
    "LampGlass":   ((0.90, 0.85, 0.65), .30, 0),
    "Silver":      ((0.55, 0.56, 0.57), .35, 0.70),
}

# ------------------------------------------------------------------ plot footprint
# Game plot 387 (OpenStreetMap way 551333853), in the local (u, v) frame, anticlockwise.
PLOT = [
    (0.000, 0.000), (21.629, 0.000), (21.647, -6.055), (29.149, -6.014),
    (29.135, -10.636), (38.274, -10.411), (38.113, -5.814), (39.985, -5.641),
    (39.845, 13.732), (27.652, 13.781), (27.556, 4.964), (1.134, 4.341),
]

# blocks: wing along the back, tall recessed left bay, projecting main auditorium, low right bay
WING = [(0.0, 0.0), (21.647, 0.0), (27.556, 4.964), (1.134, 4.341)]
WING_H = 4.55
LU0, LU1, LVF, LVR = 21.647, 29.135, -6.02, 13.76
LEFT_H = 6.30
MU0, MU1, MVF, MVR = 29.135, 38.274, -10.55, 13.76
MAIN_H = 6.25
RU0, RU1, RVF, RVR = 38.274, 39.985, -5.68, 13.76
RIGHT_H = 2.95

# barrel-vault roof over the main auditorium
UL, UR = 28.20, 39.30
UC, UA = (UL + UR) / 2, (UR - UL) / 2
SPRING, RISE, VTHICK = 6.55, 1.90, 0.16
VF0, VR0 = -13.02, 13.92       # canopy front edge and rear edge
COL_U, COL_V = 30.75, -12.60   # blue steel column


def zarch(u, drop=0.0):
    """Height of the outer roof arch at u, minus drop."""
    x = max(-1.0, min(1.0, (u - UC) / UA))
    return SPRING + RISE * math.sqrt(1.0 - x * x) - drop


def zs(s, drop=0.0):
    """Arch height for the main front wall helper (s from MU0)."""
    return zarch(MU0 + s, drop)


def arch_pts(u0, u1, drop, n=14):
    return [(u0 + (u1 - u0) * i / n, zarch(u0 + (u1 - u0) * i / n, drop)) for i in range(n + 1)]


m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def arch_band(v_a, v_b, drop_top, drop_bot, mat, u0=UL, u1=UR, n=14):
    """Curved band following the roof arch between v_a and v_b, from drop_top to drop_bot."""
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    S = n + 1
    verts = []
    for v in (v_a, v_b):
        for d in (drop_top, drop_bot):
            for u in us:
                verts.append((u, v, zarch(u) - d))

    def ix(vi, di, i):
        return vi * 2 * S + di * S + i

    faces = []
    for i in range(n):
        faces.append((ix(0, 0, i), ix(0, 0, i + 1), ix(0, 1, i + 1), ix(0, 1, i)))
        faces.append((ix(1, 0, i), ix(1, 1, i), ix(1, 1, i + 1), ix(1, 0, i + 1)))
        faces.append((ix(0, 0, i), ix(1, 0, i), ix(1, 0, i + 1), ix(0, 0, i + 1)))
        faces.append((ix(0, 1, i), ix(0, 1, i + 1), ix(1, 1, i + 1), ix(1, 1, i)))
    faces.append((ix(0, 0, 0), ix(0, 1, 0), ix(1, 1, 0), ix(1, 0, 0)))
    faces.append((ix(0, 0, n), ix(1, 0, n), ix(1, 1, n), ix(0, 1, n)))
    m.solid(mat, verts, faces)


def vault_shell(v0, v1, n=14):
    """Thick barrel-vault shell: outer surface Roof, underside RoofUnder."""
    us = [UL + (UR - UL) * i / n for i in range(n + 1)]
    S = n + 1
    verts = []
    for v in (v0, v1):
        for drop in (0.0, VTHICK):
            for u in us:
                verts.append((u, v, zarch(u, drop)))

    def ix(vi, di, i):
        return vi * 2 * S + di * S + i

    faces = []
    for i in range(n):
        faces.append((ix(0, 0, i), ix(0, 0, i + 1), ix(1, 0, i + 1), ix(1, 0, i)))      # top
        faces.append((ix(0, 1, i), ix(1, 1, i), ix(1, 1, i + 1), ix(0, 1, i + 1)))      # underside
        faces.append((ix(0, 0, i), ix(0, 1, i), ix(0, 1, i + 1), ix(0, 0, i + 1)))      # front edge
        faces.append((ix(1, 0, i), ix(1, 0, i + 1), ix(1, 1, i + 1), ix(1, 1, i)))      # rear edge
    faces.append((ix(0, 0, 0), ix(1, 0, 0), ix(1, 1, 0), ix(0, 1, 0)))
    faces.append((ix(0, 0, n), ix(0, 1, n), ix(1, 1, n), ix(1, 0, n)))
    fs = m.solid("Roof", verts, faces)
    under = m.names.index("RoofUnder")
    for f in fs[n:2 * n]:
        f.material_index = under


# ------------------------------------------------------------------ lettering
LETTERS = {
    "B": [(0, .15, 0, 1), (.15, .60, .84, 1), (.15, .56, .42, .58), (.15, .62, 0, .16),
          (.53, .68, .58, .84), (.55, .68, 0, .42)],
    "R": [(0, .15, 0, 1), (.15, .58, .84, 1), (.15, .56, .42, .58), (.53, .68, .58, .84),
          (.42, .58, 0, .42)],
    "E": [(0, .15, 0, 1), (.15, .64, .84, 1), (.15, .56, .42, .58), (.15, .64, 0, .16)],
    "N": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .36, .40, .80), (.32, .53, .20, .60)],
    "T": [(0, .68, .84, 1), (.265, .415, 0, .84)],
    "W": [(0, .15, .22, 1), (.60, .75, .22, 1), (.12, .30, 0, .50), (.45, .63, 0, .50),
          (.12, .63, 0, .16)],
    "O": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .53, .84, 1), (.15, .53, 0, .16)],
    "D": [(0, .15, 0, 1), (.15, .52, .84, 1), (.15, .52, 0, .16), (.50, .68, .16, .84)],
    "H": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .53, .42, .58)],
    "A": [(0, .15, 0, .68), (.53, .68, 0, .68), (.15, .53, .68, 1), (.15, .53, .38, .54)],
}
LWIDE = {"W": 0.78}


def text_width(text, h, gap=0.085, space=0.34):
    w = 0.0
    for ch in text:
        w += space if ch == " " else LWIDE.get(ch, 0.68) * h + gap
    return w - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1, gap=0.085, space=0.34):
    s = s0
    for ch in text:
        if ch == " ":
            s += space
            continue
        w = LWIDE.get(ch, 0.68) * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + gap
    return s


def star_pts(cs, cz, r, inner=0.34):
    pts = []
    for k in range(8):
        a = math.pi / 4 * k
        rr = r if k % 2 == 0 else r * inner
        pts.append((cs + rr * math.sin(a), cz + rr * math.cos(a)))
    return pts


# ------------------------------------------------------------------ wall details helpers
def blue_door(wall, s, w, z1=2.20, leaves=1, d=0.07, sign=False):
    a, b = s, s + w
    wall.rect("White", a - 0.09, b + 0.09, 0.0, z1 + 0.09, 0, 0.045)
    wall.rect("BlueDoor", a, b, 0.04, z1, 0.045, d)
    wall.rect("BlueDark", a, b, 0.04, 0.20, d, d + 0.012)
    wall.rect("White", a - 0.06, b + 0.06, 0.0, 0.055, 0, d + 0.03)
    if leaves == 2:
        c = (a + b) / 2
        wall.rect("White", c - 0.028, c + 0.028, 0.04, z1, d - 0.005, d + 0.014)
        for hx in (c - 0.11, c + 0.11):
            wall.rect("Silver", hx - 0.022, hx + 0.022, 1.02, 1.36, d, d + 0.05)
    else:
        hx = a + 0.14
        wall.rect("Silver", hx - 0.022, hx + 0.022, 1.02, 1.36, d, d + 0.05)
    if sign:
        wall.rect("White", b - 0.36, b - 0.16, 1.50, 1.62, d, d + 0.012)


def grey_window(wall, s, w, z0, z1, frame="CladRib", glass="Glass", cols=2, rows=2, t=0.07, d=0.08):
    wall.window(s, w, z0, z1, glass=glass, frame=frame, trim=frame, cols=cols, rows=rows,
                t=t, depth=d, sill=False)
    wall.rect(frame, s - w / 2 - 0.07, s + w / 2 + 0.07, z0 - 0.07, z0, 0, d + 0.05)


def floodlight(wall, s, z):
    wall.rect("Steel", s - 0.035, s + 0.035, z - 0.035, z + 0.035, 0, 0.27)
    wall.rect("Lamp", s - 0.15, s + 0.15, z - 0.08, z + 0.08, 0.25, 0.42)
    wall.rect("LampGlass", s - 0.11, s + 0.11, z - 0.11, z - 0.07, 0.27, 0.40)


def downpipe(wall, s, z0, z1, mat="CladRib"):
    wall.rect(mat, s - 0.055, s + 0.055, z0, z1, 0.02, 0.13)
    wall.rect("Plinth", s - 0.07, s + 0.07, z1 - 0.16, z1 + 0.02, 0.01, 0.16)


def vent(wall, s, z, w=0.55, h=0.34):
    wall.rect("CladRib", s - w / 2, s + w / 2, z - h / 2, z + h / 2, 0, 0.05)
    for k in range(4):
        zz = z - h / 2 + 0.05 + k * (h - 0.10) / 3
        wall.rect("Steel", s - w / 2 + 0.05, s + w / 2 - 0.05, zz - 0.018, zz + 0.018, 0.05, 0.065)


# ------------------------------------------------------------------ main structure
# low backstage / studio wing along the rear boundary
m.prism("Yellow", WING, 0.0, WING_H)
m.prism("RoofFlat", m.inset(WING, -0.07), WING_H - 0.02, WING_H + 0.15)

# recessed left bay (tall, flat roof)
m.box("Yellow", LU0, LU1, LVF, LVR, 0.0, LEFT_H)
m.box("RoofFlat", LU0 - 0.08, LU1 + 0.08, LVF - 0.08, LVR + 0.08, LEFT_H - 0.02, LEFT_H + 0.14)

# projecting main auditorium: yellow walls, grey curved gable infill up to the vault
m.box("Yellow", MU0, MU1, MVF, MVR, 0.0, MAIN_H)
INF_N = 14
inf_pts = [(MU0, MAIN_H - 0.05), (MU1, MAIN_H - 0.05)]
inf_pts += [(MU1 + (MU0 - MU1) * i / INF_N, zarch(MU1 + (MU0 - MU1) * i / INF_N, VTHICK) - 0.015)
            for i in range(INF_N + 1)]
k = len(inf_pts)
verts = [(u, MVF, z) for u, z in inf_pts] + [(u, MVR, z) for u, z in inf_pts]
faces = [tuple(range(k)), tuple(range(k, 2 * k))]
for i in range(k):
    j = (i + 1) % k
    faces.append((i, j, k + j, k + i))
m.solid("Clad", verts, faces)

# low right bay
m.box("Yellow", RU0, RU1, RVF, RVR, 0.0, RIGHT_H)
m.box("RoofFlat", RU0 - 0.08, RU1 + 0.08, RVF - 0.08, RVR + 0.08, RIGHT_H - 0.02, RIGHT_H + 0.13)

# barrel-vault roof, front and rear fascia bands and dark ribs under the canopy
vault_shell(VF0, VR0)
m.box("Roof", UC - 0.10, UC + 0.10, VF0 - 0.06, VR0 + 0.06, SPRING + RISE - 0.03, SPRING + RISE + 0.035)
for sv in (-6.6, 0.2, 7.0):
    arch_band(sv - 0.035, sv + 0.035, -0.03, 0.015, "Steel")
arch_band(VF0 - 0.07, VF0 + 0.05, -0.015, 0.44, "Roof")
arch_band(VR0 - 0.05, VR0 + 0.07, -0.015, 0.36, "Roof")
arch_band(COL_V - 0.05, COL_V + 0.05, VTHICK - 0.01, VTHICK + 0.17, "Steel")
arch_band(-11.25 - 0.05, -11.25 + 0.05, VTHICK - 0.01, VTHICK + 0.17, "Steel", u0=28.75, u1=38.75)

# tall blue steel column carrying the canopy front at the left
CT = zarch(COL_U) - (VTHICK + 0.16)
m.prism("Plinth", m.ngon(12, 0.24, COL_U, COL_V, 0), 0.0, 0.36)
m.prism("Steel", m.ngon(12, 0.17, COL_U, COL_V, 0), 0.36, 0.44)
m.prism("BlueCol", m.ngon(12, 0.15, COL_U, COL_V, 0), 0.44, CT - 0.52)
m.prism("BlueDark", m.ngon(12, 0.18, COL_U, COL_V, 0), CT - 0.54, CT - 0.46)
m.box("BlueCol", COL_U - 0.22, COL_U + 0.22, COL_V - 0.22, COL_V + 0.22, CT - 0.46, CT)
m.box("Steel", COL_U - 0.07, COL_U + 0.07, COL_V, MVF, CT - 0.15, CT)

# roof-top plant: air handling boxes on the wing and left bay, flue pipe
m.box("CladRib", 6.1, 7.9, 1.25, 2.65, WING_H + 0.15, WING_H + 0.58)
m.box("Clad", 6.0, 8.0, 1.15, 2.75, WING_H + 0.58, WING_H + 0.66)
for gx in (6.35, 6.75, 7.15, 7.55):
    m.box("Steel", gx - 0.04, gx + 0.04, 1.22, 1.26, WING_H + 0.22, WING_H + 0.50)
m.box("CladRib", 23.0, 24.7, 2.4, 4.1, LEFT_H + 0.14, LEFT_H + 0.66)
m.box("Clad", 22.9, 24.8, 2.3, 4.2, LEFT_H + 0.66, LEFT_H + 0.74)
m.prism("CladRib", m.ngon(10, 0.13, 26.4, 8.6, 0), LEFT_H + 0.14, LEFT_H + 1.35)
m.prism("Clad", m.ngon(10, 0.19, 26.4, 8.6, 0), LEFT_H + 1.35, LEFT_H + 1.44)

# ------------------------------------------------------------------ projecting entrance front
front = m.wall((MU0, MVF), (MU1, MVF))
MW = MU1 - MU0
front.rect("YellowDark", 0.0, MW, 0.0, 0.16, 0, 0.035)

# grey vertical-ribbed cladding from the window head up to the roof arch
CL0, CL1, CLZ = 0.30, 8.84, 4.78
cl_pts = [(CL0, CLZ), (CL1, CLZ)]
cl_pts += [(CL1 - (CL1 - CL0) * i / 16, zs(CL1 - (CL1 - CL0) * i / 16, VTHICK) - 0.02) for i in range(17)]
front.slab("Clad", cl_pts, 0, 0.04)
front.rect("CladRib", CL0 - 0.02, CL1 + 0.02, CLZ - 0.03, CLZ + 0.04, 0.04, 0.075)
rs = CL0 + 0.14
while rs < CL1 - 0.08:
    front.rect("CladRib", rs - 0.022, rs + 0.022, CLZ + 0.04, zs(rs, VTHICK) - 0.035, 0.04, 0.062)
    rs += 0.28

# blue 'BRENTWOOD THEATRE' block letters
SIGN = "BRENTWOOD THEATRE"
SIGN_H = 0.46
sw = text_width(SIGN, SIGN_H)
wall_text(front, SIGN, MW / 2 - sw / 2, 5.06, SIGN_H, "BlueSign", 0.04, 0.135)

# six white-framed upper windows
WB0, WB1, WGAP, ZW0, ZW1 = 0.34, 8.80, 0.14, 3.30, 4.75
ww = (WB1 - WB0 - 5 * WGAP) / 6
front.rect("YellowDark", WB0 - 0.13, WB1 + 0.13, ZW0 - 0.19, ZW0 - 0.13, 0, 0.06)
front.rect("White", WB0 - 0.10, WB1 + 0.10, ZW0 - 0.13, ZW0, 0, 0.15)
for i in range(6):
    cs = WB0 + ww / 2 + i * (ww + WGAP)
    front.window(cs, ww, ZW0, ZW1, glass="GlassSky", frame="White", trim="White",
                 cols=2, rows=2, t=0.085, depth=0.10, sill=False)
front.rect("White", WB0 - 0.10, WB1 + 0.10, ZW1, ZW1 + 0.055, 0, 0.075)

# doors: deep blue double door on the left, single door on the right
blue_door(front, 0.46, 2.0, leaves=2)
blue_door(front, 7.86, 1.06, leaves=1, sign=True)

# white-framed servery hatch: blue panels, poster and stars
H0, H1, HZ0, HZ1 = 3.86, 6.36, 0.98, 2.42
HM = (H0 + H1) / 2
front.rect("BluePanel", H0, HM - 0.05, HZ0, HZ1, 0, 0.03)
front.rect("StarBlue", HM + 0.05, H1, HZ0, HZ1, 0, 0.03)
front.rect("White", H0 - 0.11, H1 + 0.11, HZ1, HZ1 + 0.12, 0, 0.14)
front.rect("White", H0 - 0.11, H0, HZ0, HZ1, 0, 0.14)
front.rect("White", H1, H1 + 0.11, HZ0, HZ1, 0, 0.14)
front.rect("White", HM - 0.05, HM + 0.05, HZ0, HZ1, 0, 0.13)
front.rect("White", H0 - 0.17, H1 + 0.17, HZ0 - 0.11, HZ0, 0, 0.22)
front.rect("White", H0, H1, HZ1 - 0.34, HZ1 - 0.28, 0.03, 0.11)
front.rect("White", 4.16, 4.54, 1.80, 2.28, 0.03, 0.042)
front.rect("Poster", 4.22, 4.48, 2.06, 2.22, 0.042, 0.05)
front.rect("BlueDark", 4.22, 4.48, 1.86, 2.00, 0.042, 0.05)
front.rect("White", 4.66, 4.92, 1.98, 2.22, 0.03, 0.04)
front.rect("Poster", 4.70, 4.88, 2.10, 2.18, 0.04, 0.046)
for cs, cz, r in ((5.62, 1.90, 0.095), (5.98, 1.96, 0.075), (6.16, 1.62, 0.065), (5.86, 1.52, 0.10),
                  (5.52, 1.48, 0.075), (5.70, 1.18, 0.07), (6.08, 1.20, 0.085), (5.56, 1.80, 0.06)):
    front.poly("White", star_pts(cs, cz, r), 0.03, 0.045)

# small blue notice board with a white header and little posters
front.rect("BlueSign", 2.96, 3.50, 1.00, 1.74, 0, 0.09)
front.rect("BlueDark", 2.96, 3.50, 1.72, 1.74, 0.09, 0.095)
front.rect("White", 3.00, 3.46, 1.62, 1.70, 0.09, 0.10)
front.rect("BlueSign", 3.06, 3.40, 1.655, 1.67, 0.10, 0.104)
front.rect("Poster", 3.02, 3.20, 1.34, 1.56, 0.09, 0.10)
front.rect("White", 3.24, 3.44, 1.36, 1.58, 0.09, 0.10)
front.rect("Poster", 3.26, 3.42, 1.46, 1.54, 0.10, 0.104)
front.rect("BluePanel", 3.02, 3.44, 1.06, 1.28, 0.09, 0.10)
front.rect("White", 3.06, 3.26, 1.12, 1.22, 0.10, 0.104)

# floodlights and a small sensor box
floodlight(front, 2.55, 3.05)
floodlight(front, 6.85, 3.05)
front.rect("White", 7.05, 7.32, 2.50, 2.62, 0, 0.09)
front.rect("YellowDark", 7.05, 7.32, 2.47, 2.50, 0, 0.09)

# ------------------------------------------------------------------ recessed left bay
lfront = m.wall((LU0, LVF), (LU1, LVF))
LW = LU1 - LU0
lfront.rect("YellowDark", 0.0, LW, 0.0, 0.16, 0, 0.035)
lfront.rect("YellowDark", 0.0, LW, 4.86, 4.96, 0, 0.045)
lfront.rect("YellowLite", 0.0, LW, 4.96, 5.02, 0, 0.055)
blue_door(lfront, LW - 2.35, 2.0, leaves=2, sign=True)
floodlight(lfront, LW - 1.35, 2.75)
downpipe(lfront, 0.22, 0.0, LEFT_H - 0.05)

lret = m.wall((MU0, LVF), (MU0, MVF))
downpipe(lret, 0.20, 0.0, MAIN_H - 0.05)

lleft = m.wall((LU0, LVR), (LU0, LVF))
lleft.rect("YellowDark", 0.0, 19.78, 0.0, 0.16, 0, 0.035)
blue_door(lleft, 16.9, 1.05, z1=2.15, leaves=1, sign=True)
floodlight(lleft, 16.3, 2.70)
grey_window(lleft, 7.5, 1.3, 4.95, 5.75, cols=2, rows=1)
grey_window(lleft, 12.0, 1.3, 4.95, 5.75, cols=2, rows=1)
downpipe(lleft, 19.35, 0.0, LEFT_H - 0.05)

# ------------------------------------------------------------------ main block sides and rear
mright = m.wall((MU1, MVR), (MU1, MVF))
RW = MVR - MVF
mright.rect("YellowDark", 0.0, RW, 0.0, 0.16, 0, 0.035)
mright.rect("Clad", 21.2, RW, 5.30, MAIN_H - 0.02, 0, 0.035)
for s in (3.2, 6.9, 10.6, 14.3, 18.0):
    grey_window(mright, s, 1.5, 3.95, 5.15, cols=2, rows=2)
blue_door(mright, 21.55, 1.05, z1=2.15, leaves=1, sign=True)
downpipe(mright, 0.25, 0.0, MAIN_H - 0.05)
downpipe(mright, 20.90, 0.0, MAIN_H - 0.05)

rmain = m.wall((MU1, MVR), (MU0, MVR))
rmain.rect("YellowDark", 0.0, MW, 0.0, 0.16, 0, 0.035)
for s in (2.5, 6.6):
    grey_window(rmain, s, 1.7, 3.95, 5.15, cols=2, rows=2)
blue_door(rmain, 4.25, 1.05, z1=2.15, leaves=1)

rleft = m.wall((LU1, LVR), (LU0, LVR))
rleft.rect("YellowDark", 0.0, LW, 0.0, 0.16, 0, 0.035)
grey_window(rleft, 2.2, 1.5, 3.95, 5.15, cols=2, rows=2)
grey_window(rleft, 5.4, 1.5, 3.95, 5.15, cols=2, rows=2)

# ------------------------------------------------------------------ low right bay
rfront = m.wall((RU0, RVF), (RU1, RVF))
RBW = RU1 - RU0
rfront.rect("YellowDark", 0.0, RBW, 0.0, 0.16, 0, 0.035)
vent(rfront, RBW / 2, 2.15, w=0.62, h=0.36)
downpipe(rfront, RBW - 0.16, 0.0, RIGHT_H - 0.03)

rright = m.wall((RU1, RVR), (RU1, RVF))
rright.rect("YellowDark", 0.0, 19.44, 0.0, 0.16, 0, 0.035)
for s in (5.0, 9.8):
    grey_window(rright, s, 1.1, 1.75, 2.45, cols=2, rows=1)
blue_door(rright, 14.55, 1.05, z1=2.05, leaves=1, sign=True)
vent(rright, 12.2, 2.2, w=0.55, h=0.32)
downpipe(rright, 0.3, 0.0, RIGHT_H - 0.03)

rright_r = m.wall((RU1, RVR), (RU0, RVR))
rright_r.rect("YellowDark", 0.0, RBW, 0.0, 0.16, 0, 0.035)

# ------------------------------------------------------------------ backstage wing walls
wfront = m.wall((0.0, 0.0), (21.647, 0.0))
wfront.rect("YellowDark", 0.0, 21.647, 0.0, 0.16, 0, 0.035)
wfront.rect("YellowDark", 0.0, 21.647, 3.02, 3.10, 0, 0.04)
for s in (3.3, 9.5, 15.7):
    blue_door(wfront, s, 1.08, z1=2.15, leaves=1, sign=True)
    floodlight(wfront, s + 0.54, 2.62)
for s in (6.3, 12.5, 18.7):
    grey_window(wfront, s, 1.35, 2.30, 2.86, cols=2, rows=1)
downpipe(wfront, 0.28, 0.0, WING_H - 0.05)
downpipe(wfront, 21.32, 0.0, WING_H - 0.05)
vent(wfront, 20.2, 3.55, w=0.6, h=0.36)

wwest = m.wall((0.0, 4.341), (0.0, 0.0))
wwest.rect("YellowDark", 0.0, 4.341, 0.0, 0.16, 0, 0.035)
blue_door(wwest, 1.05, 1.05, z1=2.15, leaves=1, sign=True)
grey_window(wwest, 3.05, 1.25, 2.30, 2.86, cols=2, rows=1)
floodlight(wwest, 2.25, 2.72)

wrear = m.wall((27.556, 4.964), (1.134, 4.341))
wrear.rect("YellowDark", 0.0, wrear.len, 0.0, 0.16, 0, 0.035)
for s in (4.2, 9.6, 15.0, 20.4):
    grey_window(wrear, s, 1.3, 2.30, 2.86, cols=2, rows=1)
blue_door(wrear, 23.4, 1.05, z1=2.15, leaves=1)
downpipe(wrear, 0.35, 0.0, WING_H - 0.05)
downpipe(wrear, wrear.len - 0.4, 0.0, WING_H - 0.05)

# ------------------------------------------------------------------ block paving apron
m.box("Paving", 21.45, 40.15, -13.78, -10.55, 0.0, 0.045)
m.box("Paving", 21.45, 29.135, -10.55, -6.0, 0.0, 0.045)
m.box("Paving", 38.274, 40.15, -10.55, -5.66, 0.0, 0.045)
m.box("PavingLite", 21.40, 40.20, -13.90, -13.78, 0.0, 0.06)
m.box("PavingLite", 21.33, 21.45, -13.90, -6.0, 0.0, 0.06)
m.box("PavingLite", 21.45, 40.15, -12.35, -12.20, 0.045, 0.05)
m.box("Paving", 0.0, 21.647, -1.15, 0.0, 0.0, 0.04)
m.box("PavingLite", 0.0, 21.647, -1.27, -1.15, 0.0, 0.055)

m.finish("BrentwoodTheatre", "BT_", ANCHOR, frame=(A[0], A[1], UX, UY))
