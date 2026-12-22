"""The Baytree Centre, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline (OpenStreetMap way 156883797). The centre is a
Y-shaped covered mall: arms run north-west and north-east toward the High Street,
south-west toward South Street and south-east toward New Road, wrapping around the
Becket's Chapel garden courtyard on the west side.

Source: Glyn Baker's Geograph photo 3359817 (CC BY-SA 2.0) shows the west entrance
from beside the chapel ruins: a glazed entrance with a dark green "the baytree"
sign, a white rendered block to the north-west, a red-brick and glass block to the
south-east, and an orange-clad unit further south, all over paved pedestrian ground.
Other entrances (South Street, east, High Street) follow the same treatment.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.6195235, 0.3023615)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Render":     ((0.62, 0.60, 0.55), .90, 0),
    "Stone":      ((0.72, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.12, 0.15, 0.17), .30, 0),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "RoofGrey":   ((0.110, 0.115, 0.125), .65, 0.15),
    "SignGreen":  ((0.020, 0.160, 0.090), .50, 0),
    "Orange":     ((0.450, 0.160, 0.030), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
    "Paving":     ((0.330, 0.320, 0.300), .95, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
    "LeafLight":  ((0.115, 0.260, 0.070), .95, 0),
    "Trunk":      ((0.100, 0.070, 0.045), .95, 0),
}

PLOT = [(-59.54, 59.64), (-41.92, 27.36), (-29.82, -1.71), (-25.26, -10.22),
        (-28.03, -11.44), (-20.63, -30.23), (-45.24, -39.19), (-35.01, -68.15),
        (-0.93, -56.10), (-0.38, -57.98), (3.84, -56.32), (-1.56, -39.96),
        (21.12, -31.12), (26.71, -46.81), (56.92, -36.09), (56.02, -33.00),
        (59.54, -31.56), (45.24, 6.91), (32.45, 2.60), (26.02, 20.39),
        (31.14, 21.83), (20.70, 56.43), (8.12, 51.57), (6.88, 54.99),
        (-8.33, 50.13), (2.80, 12.99), (-2.94, 10.11), (-6.88, 9.34),
        (-26.92, 48.80), (-30.24, 55.88), (-34.87, 68.15), (-47.72, 64.06)]

m = Model(MATS)


def edge_wall(i):
    """Wall for plot edge i (points i -> i+1), s along the edge, outward normal."""
    a = PLOT[i]
    b = PLOT[(i + 1) % len(PLOT)]
    return m.wall(a, b)


def shopfront(wall, s0, s1, fascia="Clad"):
    """Ground-floor shopfront: stallriser, dark glazing with mullions, fascia band."""
    wall.rect("BrickDark", s0, s1, 0.0, 0.30, 0, 0.06)
    wall.rect("Glass", s0, s1, 0.30, 3.00, 0, 0.05)
    wall.rect(fascia, s0, s1, 3.00, 3.72, 0, 0.12)
    wall.rect("Stone", s0, s1, 3.72, 3.86, 0, 0.14)
    su = s0 + 0.9
    while su < s1 - 0.3:
        wall.rect("CladRib", su - 0.05, su + 0.05, 0.30, 3.00, 0.05, 0.10)
        su += 1.8


def ribbon(wall, s0, s1, z0=4.30, z1=5.50):
    """Upper ribbon windows: dark segments with brick piers between."""
    su = s0 + 1.2
    wall.rect("Stone", s0, s1, z0 - 0.14, z0, 0, 0.07)
    while su < s1 - 1.0:
        wall.rect("Glass", su, su + 2.0, z0, z1, 0, 0.05)
        wall.rect("White", su - 0.04, su + 2.04, z1, z1 + 0.08, 0, 0.06)
        su += 3.0


LETTERS = {
    "t": [(0, .14, 0, .85), (.14, .46, .70, .85), (.14, .40, 0, .16)],
    "h": [(0, .15, 0, 1), (.45, .60, 0, .62), (.15, .45, .46, .62)],
    "e": [(0, .15, 0, .62), (.15, .55, .46, .62), (.15, .50, .24, .36)],
    "b": [(0, .15, 0, 1), (.15, .50, .46, .62), (.15, .52, 0, .16), (.45, .60, 0, .62)],
    "a": [(0, .14, 0, .62), (.44, .58, 0, .62), (.14, .44, .46, .62), (.14, .44, 0, .14)],
    "y": [(0, .15, .40, 1), (.42, .57, .40, 1), (.14, .44, 0, .50)],
    "r": [(0, .15, 0, .62), (.15, .52, .46, .62)],
}
LWIDE = {"t": 0.46, "h": 0.60, "e": 0.55, "b": 0.60, "a": 0.58, "y": 0.57, "r": 0.52}


def text_width(text, h, gap=0.08, space=0.30):
    w = 0.0
    for ch in text:
        w += space * h if ch == " " else LWIDE[ch] * h + gap
    return w - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1):
    s = s0
    for ch in text:
        if ch == " ":
            s += 0.30 * h
            continue
        w = LWIDE[ch] * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + 0.08
    return s


def entrance(wall, sign=True, canopy=True, fascia_z=4.55):
    """Glazed mall entrance with doors, mullions and a green 'the baytree' sign."""
    L = wall.len
    wall.rect("BrickDark", 0.0, L, 0.0, 0.30, 0, 0.06)
    wall.rect("Glass", 0.0, L, 0.30, fascia_z - 0.55, 0, 0.06)
    su = 0.75
    while su < L - 0.4:
        wall.rect("CladRib", su - 0.06, su + 0.06, 0.30, fascia_z - 0.55, 0.06, 0.12)
        su += 1.5
    dc = L / 2
    wall.rect("Glass", dc - 1.15, dc + 1.15, 0.30, 2.85, 0.06, 0.11)
    wall.rect("Silver", dc - 0.035, dc + 0.035, 0.30, 2.85, 0.11, 0.15)
    for hx in (dc - 0.16, dc + 0.16):
        wall.rect("Silver", hx - 0.022, hx + 0.022, 1.05, 1.50, 0.11, 0.16)
    wall.rect("CladRib", dc - 1.15, dc + 1.15, 2.55, 2.65, 0.11, 0.14)
    if sign:
        wall.rect("SignGreen", 0.0, L, fascia_z, fascia_z + 0.95, 0, 0.18)
        tw = text_width("the baytree", 0.52)
        wall_text(wall, "the baytree", L / 2 - tw / 2, fascia_z + 0.20, 0.52, "White", 0.18, 0.23)
        wall.slab("White", m.ngon(10, 0.16, L - 0.55, fascia_z + 0.72), 0.18, 0.22)


def arm_roof(p0, p1, hw, ze, zr):
    """Shallow pitched grey roof over a mall arm between centreline points p0, p1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    px, py = -dy / ln * hw, dx / ln * hw
    A = (p0[0] - px, p0[1] - py, ze)
    B = (p0[0] + px, p0[1] + py, ze)
    C = (p1[0] + px, p1[1] + py, ze)
    D = (p1[0] - px, p1[1] - py, ze)
    R0 = (p0[0], p0[1], zr)
    R1 = (p1[0], p1[1], zr)
    m.solid("RoofGrey", [A, B, C, D, R0, R1],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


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


# ------------------------------------------------------------------ main body, parapet, roofs
m.prism("Brick", PLOT, 0.0, 6.20)
m.prism("RoofFlat", m.inset(PLOT, -0.15), 6.20, 6.45)
m.ring("Brick", PLOT, -0.05, 0.38, 6.45, 7.05)
m.ring("Stone", PLOT, -0.12, 0.30, 7.05, 7.16)
arm_roof((-48, 52), (-14, 20), 7.0, 6.45, 8.00)
arm_roof((17, 46), (26, 24), 6.5, 6.45, 8.00)
arm_roof((48, -29), (24, -33), 7.0, 6.45, 8.00)
arm_roof((-34, -52), (-20, -34), 7.0, 6.45, 8.00)
for bx, by, bw_, bd in ((-40, 45, 4.0, 2.5), (-25, 30, 3.0, 2.0), (18, 40, 3.5, 2.5),
                        (24, 28, 3.0, 2.0), (40, -28, 4.0, 2.5), (25, -36, 3.0, 2.0),
                        (-28, -48, 3.5, 2.5), (-12, -38, 3.0, 2.0), (2, 2, 4.0, 3.0),
                        (10, -8, 3.0, 2.0), (-6, 22, 3.0, 2.0)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 6.45, 7.15)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 7.15, 7.24)
for vx, vy in ((-33, 38), (20, 34), (33, -32), (-20, -44), (6, -2)):
    m.prism("CladRib", m.ngon(8, 0.20, vx, vy, 0), 6.45, 7.35)

# white rendered upper panels on the west-entrance flank and NE arm (photo)
for ei in (27, 28, 24):
    w_ = edge_wall(ei)
    w_.rect("Render", 0.0, w_.len, 3.86, 6.20, 0, 0.035)
# glazed corner tower on the brick block south-east of the west entrance
m.box("GlassLite", 1.60, 3.40, 11.80, 14.20, 0.0, 6.20)
m.box("Brick", 1.60, 3.40, 11.80, 14.20, 6.20, 6.55)


# ------------------------------------------------------------------ perimeter treatment
ENTRANCE_EDGES = {9, 15, 21, 25, 26, 31}
for i in range(len(PLOT)):
    w_ = edge_wall(i)
    w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.35, 0, 0.04)
    if i in ENTRANCE_EDGES:
        continue
    fascia = "Orange" if i in (6, 7) else ("White" if i in (27, 28) else "Clad")
    if w_.len >= 4.0:
        shopfront(w_, 0.0, w_.len, fascia)
    if w_.len >= 9.0:
        ribbon(w_, 0.0, w_.len)

# entrances: west (hero, from the Geograph photo), south, east, and the two High Street ends
entrance(m.wall((2.80, 12.99), (-6.88, 9.34)))
entrance(edge_wall(9))
entrance(edge_wall(15))
entrance(edge_wall(21))
entrance(edge_wall(31))

# paving apron at the west entrance and a few trees by the chapel garden
m.box("Paving", -11.0, 3.0, 4.5, 15.5, 0.0, 0.05)
m.box("Brick", -12.0, -8.0, 10.5, 13.5, 0.0, 0.55)
blob("Leaf", -10.0, 12.0, 0.85, 1.5, 1.2, 0.5, 8, 3)
tree(-8.0, 28.0, 8.0, 2.2)
tree(-1.0, 17.0, 9.0, 2.4)
tree(-14.0, -62.0, 7.0, 2.0)

m.finish("TheBaytreeCentre", "BT_", ANCHOR)
