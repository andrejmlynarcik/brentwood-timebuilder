"""Low-poly White Hart (Sugar Hut), High Street, Brentwood. Run inside Blender.

Frame: metres, +X east, +Y north, +Z up, origin = centre of the footprint's bounding box
at ground level. The model is built in a local frame with u along the High Street frontage
and v back into the site, then rotated onto the OpenStreetMap footprint.

KNOWN:
  - Footprint: OpenStreetMap way 1396481727 (amenity=nightclub, name=Sugar Hut), ODbL.
  - Front elevation from the 2005 Geograph photo by John Winfield (CC BY-SA 2.0), the same
    image the game shows for this landmark: three storeys, 11 upper window bays, red brick
    above a white-painted ground floor with a black plinth, stone cornice and brick
    parapet, carriage arch flanked by potted palms and wall lanterns, 3 ground windows,
    arch, 2 windows, classical doorway, 2 windows, hanging 'White Hart' sign with a white
    hart, green window boxes under every upper window, TV aerial on the ridge.
ESTIMATED:
  - Storey heights, window sizes, brick and stone colours: no height tags in OSM and no
    Mapillary coverage of this stretch of the High Street.
  - Rear wing (two-storey nightclub extension): flat roof, windows and roof plant are
    guessed from the footprint; it is not visible in the photo.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

ANCHOR = (51.62013735, 0.30031135)      # lat, lon of the model origin (footprint bbox centre)
A = (-4.92, -23.17)                      # west end of the High Street frontage, metres from origin
B = (15.16, -15.01)                      # east end of the frontage

# --- estimated dimensions, metres -------------------------------------------------
L = math.hypot(B[0] - A[0], B[1] - A[1])  # frontage length, 21.67 m
BAYS = 11
BAY = L / BAYS
Z_PLINTH = 0.55
Z_STRING = 4.35                           # top of white ground floor / start of brick
Z_CORNICE = 10.75
Z_EAVES = 12.25                           # top of brick parapet
Z_TOP = 12.42                             # top of stone coping
GROUND_WIN = (1.25, 3.35)
FIRST_WIN = (5.15, 7.15)
SECOND_WIN = (8.45, 10.00)
WIN_W_UP, WIN_W_GROUND = 1.08, 1.22
ARCH_S, ARCH_HALF, ARCH_SPRING, ARCH_RISE = 4 * BAY, 1.65, 2.85, 1.12
DOOR_S, DOOR_W, DOOR_TOP = 8 * BAY, 1.50, 3.25
SIGN_S = 6 * BAY - BAY / 2                # bay 6 centre
REAR_DECK, REAR_TOP = 7.55, 7.95
TAIL_DECK, TAIL_TOP = 4.90, 5.30
# ----------------------------------------------------------------------------------

MATS = {  # linear base colour, roughness, metallic
    "Brick":       ((0.36, 0.13, 0.068), .95, 0),
    "BrickLight":  ((0.56, 0.22, 0.095), .95, 0),
    "BrickRear":   ((0.29, 0.105, 0.060), .95, 0),
    "White":       ((0.86, 0.84, 0.79), .9, 0),
    "Stone":       ((0.72, 0.69, 0.62), .85, 0),
    "Black":       ((0.022, 0.024, 0.027), .6, 0),
    "Roof":        ((0.075, 0.08, 0.092), .8, 0),
    "RoofFlat":    ((0.11, 0.115, 0.12), .9, 0),
    "GlassDark":   ((0.030, 0.038, 0.045), .25, 0),
    "Curtain":     ((0.66, 0.68, 0.66), .65, 0),
    "CurtainRed":  ((0.40, 0.065, 0.065), .65, 0),
    "Frame":       ((0.88, 0.87, 0.83), .6, 0),
    "BoxGreen":    ((0.035, 0.10, 0.035), .85, 0),
    "Plant":       ((0.10, 0.27, 0.06), .9, 0),
    "Flower":      ((0.75, 0.32, 0.38), .8, 0),
    "FlowerWhite": ((0.85, 0.83, 0.76), .8, 0),
    "Tunnel":      ((0.008, 0.008, 0.010), .95, 0),
    "Mat":         ((0.32, 0.025, 0.025), .95, 0),
    "Pot":         ((0.055, 0.058, 0.062), .7, 0),
    "Palm":        ((0.065, 0.21, 0.05), .85, 0),
    "LampGlass":   ((0.88, 0.80, 0.56), .35, 0),
    "SignWhite":   ((0.84, 0.83, 0.78), .7, 0),
    "Metal":       ((0.42, 0.44, 0.45), .6, 0.3),
    "Yellow":      ((0.80, 0.60, 0.06), .6, 0),
    "ChimneyPot":  ((0.42, 0.19, 0.10), .9, 0),
}
NAMES = list(MATS)
bm = bmesh.new()


def solid(mat, verts, faces):
    vs = [bm.verts.new(v) for v in verts]
    fs = [bm.faces.new([vs[i] for i in f]) for f in faces]
    for f in fs:
        f.material_index = NAMES.index(mat)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    return fs


def loft(mat, a, b):
    n = len(a)
    return solid(mat, list(a) + list(b),
                 [tuple(range(n)), tuple(range(n, 2 * n))] +
                 [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def cone(mat, ring, tip):
    n = len(ring)
    return solid(mat, list(ring) + [tip],
                 [tuple(range(n))] + [(i, (i + 1) % n, n) for i in range(n)])


def prism(mat, poly, z0, z1):
    return loft(mat, [(p[0], p[1], z0) for p in poly], [(p[0], p[1], z1) for p in poly])


def ngon(n, r, cu=0.0, cv=0.0, phase=0.0):
    return [(cu + r * math.cos(phase + 2 * math.pi * i / n),
             cv + r * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


def inset(poly, d):
    """Offset an anticlockwise polygon inwards by d (negative = outwards)."""
    out = []
    for i, p in enumerate(poly):
        a, b, c = Vector(poly[i - 1]), Vector(p), Vector(poly[(i + 1) % len(poly)])
        e, f = (b - a).normalized(), (c - b).normalized()
        n, m = Vector((-e.y, e.x)), Vector((-f.y, f.x))
        q = b + (n + m) * (d / (1 + n.dot(m)))
        out.append((q.x, q.y))
    return out


def ring(mat, poly, d0, d1, z0, z1):
    """Closed wall running round a polygon, between insets d0 and d1."""
    n, o, i_ = len(poly), inset(poly, d0), inset(poly, d1)
    v = [(*p, z) for z in (z0, z1) for r in (o, i_) for p in r]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i),
               (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
    solid(mat, v, fs)


class Wall:
    """Wall plane seen from outside: s runs left to right, d is distance out of the wall."""
    def __init__(self, left, right):
        self.o = Vector((left[0], left[1]))
        r = Vector((right[0], right[1]))
        self.len = (r - self.o).length
        self.a = (r - self.o).normalized()
        self.n = Vector((self.a.y, -self.a.x))

    def p(self, s, z, d):
        q = self.o + self.a * s + self.n * d
        return (q.x, q.y, z)

    def slab(self, mat, pts, d0, d1):
        fs = loft(mat, [self.p(s, z, d0) for s, z in pts], [self.p(s, z, d1) for s, z in pts])
        if d0 == 0:                       # flush with the wall: never seen
            bm.faces.remove(fs[0])

    def rect(self, mat, s0, s1, z0, z1, d0, d1):
        self.slab(mat, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], d0, d1)

    def window(self, s, w, z0, z1, glass="Curtain", frame="Frame", trim="Stone", cols=3, rows=4,
               t=0.075, depth=0.07, sill=True, lintel=None, box=False, flowers=None):
        a, b = s - w / 2, s + w / 2
        self.rect(glass, a, b, z0, z1, 0, 0.035)
        for x0, x1, y0, y1 in ((a, a + t, z0, z1), (b - t, b, z0, z1),
                               (a + t, b - t, z0, z0 + t), (a + t, b - t, z1 - t, z1)):
            self.rect(frame, x0, x1, y0, y1, 0, depth)
        for i in range(cols - 1):
            c = a + t + (w - 2 * t) * (i + 1) / cols
            self.rect(frame, c - 0.032, c + 0.032, z0 + t, z1 - t, 0, depth - 0.012)
        for j in range(rows - 1):
            c = z0 + t + (z1 - z0 - 2 * t) * (j + 1) / rows
            self.rect(frame, a + t, b - t, c - 0.032, c + 0.032, 0, depth - 0.008)
        zm = (z0 + z1) / 2                # meeting rail of the sash, a little thicker
        self.rect(frame, a + t, b - t, zm - 0.048, zm + 0.048, 0, depth + 0.022)
        if sill:
            self.rect(trim, a - 0.14, b + 0.14, z0 - 0.15, z0, 0, 0.18)
        if lintel:
            self.rect(lintel, a - 0.16, b + 0.16, z1 + 0.03, z1 + 0.28, 0, 0.055)
        if box:
            self.rect("BoxGreen", a - 0.05, b + 0.05, z0 - 0.42, z0 - 0.15, 0.12, 0.38)
            self.rect("Plant", a - 0.02, b + 0.02, z0 - 0.15, z0 + 0.03, 0.15, 0.37)
            for k in range(4):
                x = a + (k + 0.5) * w / 4
                h = 0.09 + 0.05 * ((k * 7 + int(abs(s) * 10)) % 3)
                self.rect("Plant", x - w / 10, x + w / 10, z0 + 0.03, z0 + 0.03 + h, 0.16, 0.36)
            if flowers:
                for k in range(3):
                    x = a + w * (k + 0.5) / 3
                    self.rect(flowers, x - 0.055, x + 0.055, z0 + 0.02, z0 + 0.14, 0.17, 0.37)

    def arch_band(self, s_c, hw, spring, rise, trim, mat, d0, d1, seg=12):
        """Arch ring between the opening (hw, rise) and an outer edge trim wider."""
        for i in range(seg):
            a0, a1 = math.pi * i / seg, math.pi * (i + 1) / seg
            pts = [(s_c + hw * math.cos(a0), spring + rise * math.sin(a0)),
                   (s_c + hw * math.cos(a1), spring + rise * math.sin(a1)),
                   (s_c + (hw + trim) * math.cos(a1), spring + (rise + trim) * math.sin(a1)),
                   (s_c + (hw + trim) * math.cos(a0), spring + (rise + trim) * math.sin(a0))]
            self.slab(mat, pts, d0, d1)

    def arch(self, s_c, hw, spring, rise, mat="Tunnel", trim_mat="White", trim=0.20, seg=12):
        self.rect(trim_mat, s_c - hw - trim, s_c - hw, 0, spring, 0, 0.10)
        self.rect(trim_mat, s_c + hw, s_c + hw + trim, 0, spring, 0, 0.10)
        self.arch_band(s_c, hw, spring, rise, trim, trim_mat, 0, 0.10, seg)
        pts = [(s_c - hw, 0), (s_c + hw, 0)]
        pts += [(s_c + hw * math.cos(math.pi * i / seg), spring + rise * math.sin(math.pi * i / seg))
                for i in range(seg + 1)]
        self.slab(mat, pts, 0, 0.045)


# ---------------------------------------------------------------- footprint in (u, v)
FRONT = [(0.0, 0.0), (L, 0.0), (21.325, 11.52), (0.18, 11.15)]
REAR = [(0.18, 11.15), (21.325, 11.52), (22.402, 12.096), (28.93, 33.395), (29.64, 35.697),
        (28.129, 38.513), (26.858, 39.105), (13.253, 43.662), (7.04, 43.662)]
TAIL = [(7.04, 43.662), (13.253, 43.662), (7.422, 45.461)]

# ---------------------------------------------------------------- building masses
prism("White", FRONT, 0, Z_STRING)
prism("Brick", FRONT, Z_STRING, Z_EAVES)
ring("Stone", FRONT, -0.06, 0.16, Z_EAVES, Z_TOP)
prism("Roof", inset(FRONT, 0.18), Z_EAVES, Z_EAVES + 0.04)

prism("BrickRear", REAR, 0, REAR_DECK)
prism("RoofFlat", inset(REAR, 0.25), REAR_DECK, REAR_DECK + 0.05)
ring("BrickRear", REAR, 0, 0.28, REAR_DECK, REAR_TOP)
ring("Stone", REAR, -0.05, 0.33, REAR_TOP, REAR_TOP + 0.12)

prism("BrickRear", TAIL, 0, TAIL_DECK)
prism("RoofFlat", inset(TAIL, 0.20), TAIL_DECK, TAIL_DECK + 0.04)
ring("BrickRear", TAIL, 0, 0.22, TAIL_DECK, TAIL_TOP)
ring("Stone", TAIL, -0.04, 0.26, TAIL_TOP, TAIL_TOP + 0.10)

# ---------------------------------------------------------------- High Street front
f = Wall((0.0, 0.0), (L, 0.0))
f.rect("White", 0, L, Z_STRING, Z_STRING + 0.20, 0, 0.14)          # string course
f.rect("Stone", 0, L, Z_STRING + 0.20, Z_STRING + 0.25, 0, 0.18)
f.rect("Stone", 0, L, Z_CORNICE, Z_CORNICE + 0.16, 0, 0.14)        # bed mould
f.rect("Stone", 0, L, Z_CORNICE + 0.16, Z_CORNICE + 0.40, 0, 0.34) # main cornice
f.rect("Stone", 0, L, Z_CORNICE + 0.40, Z_CORNICE + 0.50, 0, 0.22) # top fillet

# black plinth, broken by the arch and the doorway
for a, b in ((0.0, ARCH_S - ARCH_HALF - 0.20), (ARCH_S + ARCH_HALF + 0.20, DOOR_S - 1.10),
             (DOOR_S + 1.10, L)):
    f.rect("Black", a, b, 0, Z_PLINTH, 0, 0.07)
    f.rect("Black", a, b, Z_PLINTH - 0.06, Z_PLINTH, 0, 0.11)

# upper windows, 11 bays on each floor, with brick lintels and green window boxes
for i in range(BAYS):
    s = BAY * (i + 0.5)
    fl1 = "Flower" if i in (2, 8) else ("FlowerWhite" if i in (4, 9) else None)
    f.window(s, WIN_W_UP, *FIRST_WIN, glass="CurtainRed" if i == 5 else "Curtain",
             frame="Frame", cols=3, rows=4, sill=True, lintel="BrickLight", box=True, flowers=fl1)
    fl2 = "Flower" if i in (1, 6) else ("FlowerWhite" if i == 10 else None)
    f.window(s, WIN_W_UP, *SECOND_WIN, glass="Curtain",
             frame="Frame", cols=3, rows=4, sill=True, lintel="BrickLight", box=True, flowers=fl2)

# ground-floor windows, dark frames and glass: bays 1-3, 6-7 and 10-11
for i in (0, 1, 2, 5, 6, 9, 10):
    s = BAY * (i + 0.5)
    f.window(s, WIN_W_GROUND, *GROUND_WIN, glass="GlassDark", frame="Black", trim="Stone",
             cols=3, rows=4, t=0.07, depth=0.06, sill=True, lintel=None, box=False)

# carriage arch with potted palms, lanterns and red mat
f.arch(ARCH_S, ARCH_HALF, ARCH_SPRING, ARCH_RISE, mat="Tunnel", trim_mat="White")
f.rect("Mat", ARCH_S - 0.95, ARCH_S + 0.95, 0.015, 0.07, 0.05, 0.52)
f.rect("Yellow", 5.82, 5.96, 1.52, 1.74, 0, 0.045)                # small notice on the wall


def leaf(mat, base, tip, w, t):
    b, p = Vector(base), Vector(tip)
    d = p - b
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(d).normalized()
    c = b + d * 0.35
    r = [c + side * w, c + up * t, c - side * w, c - up * t]
    solid(mat, [b] + r + [p],
          [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)])


for side in (-1, 1):
    s = ARCH_S + side * (ARCH_HALF + 0.16)
    q = f.o + f.a * s + f.n * 0.56
    prism("Pot", ngon(8, 0.26, q.x, q.y, math.pi / 8), 0.0, 0.62)
    prism("Pot", ngon(8, 0.29, q.x, q.y, math.pi / 8), 0.52, 0.64)
    for k in range(9):
        ang = k * 2 * math.pi / 9 + (0.35 if side > 0 else 0.0)
        reach = 0.42 + 0.20 * ((k * 5 + (1 if side > 0 else 0)) % 3) / 2
        if math.sin(ang) > 0.2:       # fronds pointing into the wall stay short
            reach *= 0.35
        tip = (q.x + reach * math.cos(ang), q.y + reach * math.sin(ang),
               1.80 + 0.62 * ((k * 3) % 4) / 3)
        leaf("Palm", (q.x, q.y, 0.60), tip, 0.11, 0.05)

# wall lanterns either side of the arch
for side in (-1, 1):
    s = ARCH_S + side * (ARCH_HALF + 0.34)
    d, z = 0.30, 2.72
    f.rect("Black", s - 0.06, s + 0.06, 2.86, 3.30, 0, 0.04)
    f.rect("Black", s - 0.025, s + 0.025, 3.16, 3.21, 0, d + 0.05)
    sq = lambda zz, half: [f.p(s - half, zz, d - half), f.p(s + half, zz, d - half),
                           f.p(s + half, zz, d + half), f.p(s - half, zz, d + half)]
    loft("LampGlass", sq(z, 0.065), sq(3.04, 0.10))
    loft("Black", sq(3.04, 0.115), sq(3.12, 0.05))
    cone("Black", sq(3.12, 0.04), f.p(s, 3.22, d))

# classical doorway with red-curtained glazed double doors
ds = DOOR_S
for sg in (-1, 1):
    s0, s1 = sorted((ds + sg * 0.75, ds + sg * 1.02))
    f.rect("White", s0, s1, 0.0, 3.42, 0, 0.14)                    # pilaster
    f.rect("White", s0 - 0.03, s1 + 0.03, 3.26, 3.42, 0, 0.20)     # capital
    f.rect("White", s0 - 0.03, s1 + 0.03, 0.0, 0.22, 0, 0.18)      # plinth block
f.rect("White", ds - 1.12, ds + 1.12, 3.42, 3.72, 0, 0.20)         # entablature
f.rect("White", ds - 1.24, ds + 1.24, 3.72, 3.90, 0, 0.34)         # hood
f.rect("White", ds - 1.16, ds + 1.16, 3.90, 3.98, 0, 0.24)
f.rect("White", ds - 0.78, ds + 0.78, DOOR_TOP, 3.42, 0, 0.10)     # lintel over leaves
f.rect("Black", ds - 0.75, ds + 0.75, 0.13, DOOR_TOP, 0, 0.05)
for sg in (-1, 1):
    a, b = sorted((ds + sg * 0.03, ds + sg * 0.73))
    f.rect("Black", a, b, 0.13, DOOR_TOP, 0.05, 0.09)
    f.rect("CurtainRed", a + 0.10, b - 0.10, 1.25, 3.05, 0.09, 0.105)
    f.rect("Black", a + 0.10, b - 0.10, 0.45, 1.12, 0.09, 0.12)
    f.rect("Black", (a + b) / 2 - 0.028, (a + b) / 2 + 0.028, 1.25, 3.05, 0.105, 0.125)
    for zz in (1.70, 2.15, 2.60):
        f.rect("Black", a + 0.10, b - 0.10, zz - 0.028, zz + 0.028, 0.105, 0.125)
    hs = ds + sg * 0.14
    f.rect("Metal", hs - 0.025, hs + 0.025, 1.22, 1.52, 0.09, 0.17)
f.rect("Stone", ds - 1.06, ds + 1.06, 0.0, 0.13, 0, 0.62)           # step

# black downpipes at each end and just right of the arch
for s in (0.22, ARCH_S + ARCH_HALF + 0.42, L - 0.22):
    f.rect("Black", s - 0.065, s + 0.065, 0.05, Z_CORNICE + 0.25, 0, 0.11)
    f.rect("Black", s - 0.11, s + 0.11, Z_CORNICE - 0.20, Z_CORNICE + 0.25, 0, 0.17)
    f.rect("Black", s - 0.09, s + 0.09, 0.38, 0.48, 0, 0.15)
    f.rect("Black", s - 0.09, s + 0.09, 5.60, 5.70, 0, 0.15)

# hanging 'White Hart' sign on an iron bracket, bay 6
sg_s = SIGN_S
f.rect("Black", sg_s - 0.028, sg_s + 0.028, 8.62, 8.68, 0.0, 1.46)   # main arm
f.rect("Black", sg_s - 0.022, sg_s + 0.022, 8.30, 8.34, 0.0, 1.18)   # lower bar
f.rect("Black", sg_s - 0.022, sg_s + 0.022, 8.30, 8.68, 1.14, 1.18)  # end post
f.rect("Black", sg_s - 0.06, sg_s + 0.06, 7.90, 8.74, 0.0, 0.05)     # wall plate
f.rect("Black", sg_s - 0.018, sg_s + 0.018, 8.38, 8.62, 0.52, 0.56)  # hangers
f.rect("Black", sg_s - 0.018, sg_s + 0.018, 8.38, 8.62, 1.14, 1.18)
f.rect("Black", sg_s - 0.035, sg_s + 0.035, 7.30, 8.40, 0.42, 1.28)  # board


def sign_bar(p0, p1, w, mat="Black", half=0.022, plane="dz"):
    """Flat iron bar in the plane of the bracket: (d, z) endpoints, thickness across s."""
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dz)
    nx, nz = -dz / ln * w / 2, dx / ln * w / 2
    pts = [(p0[0] + nx, p0[1] + nz), (p0[0] - nx, p0[1] - nz),
           (p1[0] - nx, p1[1] - nz), (p1[0] + nx, p1[1] + nz)]
    vs = [f.p(sg_s - half, z, d) for d, z in pts] + [f.p(sg_s + half, z, d) for d, z in pts]
    solid(mat, vs, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


sign_bar((0.06, 7.98), (0.82, 8.63), 0.05)                           # diagonal brace
sign_bar((1.18, 8.34), (1.30, 8.62), 0.04)                           # small stay
for k in range(8):                                                   # curled rosette at arm end
    a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
    sign_bar((1.40 + 0.09 * math.cos(a0), 8.65 + 0.09 * math.sin(a0)),
             (1.40 + 0.09 * math.cos(a1), 8.65 + 0.09 * math.sin(a1)), 0.035)

# white border on both faces of the board
for sg in (-1, 1):
    sc = sg_s + sg * 0.040
    f.rect("SignWhite", sc - 0.006, sc + 0.006, 7.34, 7.37, 0.45, 1.25)
    f.rect("SignWhite", sc - 0.006, sc + 0.006, 8.33, 8.36, 0.45, 1.25)
    f.rect("SignWhite", sc - 0.006, sc + 0.006, 7.37, 8.33, 0.45, 0.48)
    f.rect("SignWhite", sc - 0.006, sc + 0.006, 7.37, 8.33, 1.22, 1.25)

SIGN_D, SIGN_Z = 0.80, 7.80          # centre of the white hart on the board


def hart_plate(pts, mat="SignWhite", half=0.052):
    vs = [f.p(sg_s - half, SIGN_Z + z, SIGN_D + d) for d, z in pts] + \
         [f.p(sg_s + half, SIGN_Z + z, SIGN_D + d) for d, z in pts]
    n = len(pts)
    solid(mat, vs, [tuple(range(n)), tuple(range(n, 2 * n))] +
          [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def hart_ellipse(cx, cz, rx, rz, n=10):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n))
            for k in range(n)]


def hart_bar(p0, p1, w):
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dz)
    nx, nz = -dz / ln * w / 2, dx / ln * w / 2
    return [(p0[0] + nx, p0[1] + nz), (p0[0] - nx, p0[1] - nz),
            (p1[0] - nx, p1[1] - nz), (p1[0] + nx, p1[1] + nz)]


hart_plate(hart_ellipse(-0.02, -0.02, 0.22, 0.085))                   # body
hart_plate(hart_bar((0.12, 0.0), (0.28, 0.20), 0.105))                # neck
hart_plate(hart_ellipse(0.32, 0.225, 0.085, 0.05, 8))                 # head
hart_plate(hart_bar((0.29, 0.26), (0.38, 0.50), 0.028))               # antlers
hart_plate(hart_bar((0.335, 0.375), (0.25, 0.44), 0.024))
hart_plate(hart_bar((0.355, 0.43), (0.45, 0.455), 0.024))
hart_plate(hart_bar((0.31, 0.31), (0.40, 0.36), 0.022))
for p0, p1 in (((-0.16, -0.07), (-0.20, -0.31)), ((-0.09, -0.07), (-0.07, -0.31)),
               ((0.08, -0.07), (0.06, -0.31)), ((0.15, -0.07), (0.20, -0.31))):
    hart_plate(hart_bar(p0, p1, 0.03))                                # legs
hart_plate(hart_bar((-0.22, 0.0), (-0.29, 0.05), 0.03))               # tail

# ---------------------------------------------------------------- side walls of the front block
for wall in (Wall((0.18, 11.15), (0.0, 0.0)), Wall((L, 0.0), (21.325, 11.52))):
    ln = wall.len
    wall.rect("Black", 0, ln, 0, Z_PLINTH, 0, 0.06)
    wall.rect("White", 0, ln, Z_STRING, Z_STRING + 0.20, 0, 0.10)
    wall.rect("Stone", 0, ln, Z_CORNICE, Z_CORNICE + 0.16, 0, 0.10)
    wall.rect("Stone", 0, ln, Z_CORNICE + 0.16, Z_CORNICE + 0.40, 0, 0.26)
    for s in (ln * 0.25, ln * 0.5, ln * 0.75):
        wall.window(s, 1.0, *FIRST_WIN, glass="Curtain", frame="Frame", cols=3, rows=4,
                    sill=True, lintel="BrickLight")
        wall.window(s, 1.0, *SECOND_WIN, glass="Curtain", frame="Frame", cols=3, rows=4,
                    sill=True, lintel="BrickLight")
    for s in (ln * 0.3, ln * 0.7):
        wall.window(s, 1.1, *GROUND_WIN, glass="GlassDark", frame="Black", trim="Stone",
                    cols=3, rows=4, t=0.07, depth=0.06)

# ---------------------------------------------------------------- hipped roof, chimneys, aerial
rb = [(0.45, 0.60), (L - 0.45, 0.60), (21.20, 10.90), (0.40, 10.90)]
zr = Z_EAVES - 0.05
solid("Roof", [(p[0], p[1], zr) for p in rb] + [(7.2, 5.75, 14.30), (14.6, 5.75, 14.30)],
      [(0, 1, 2, 3), (0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)])

for cu in (8.0, 13.6):
    prism("Brick", [(cu - 0.62, 5.75 - 0.40), (cu + 0.62, 5.75 - 0.40),
                    (cu + 0.62, 5.75 + 0.40), (cu - 0.62, 5.75 + 0.40)], 13.2, 15.05)
    prism("Stone", [(cu - 0.72, 5.75 - 0.50), (cu + 0.72, 5.75 - 0.50),
                    (cu + 0.72, 5.75 + 0.50), (cu - 0.72, 5.75 + 0.50)], 15.05, 15.20)
    for du in (-0.40, 0.0, 0.40):
        prism("ChimneyPot", ngon(8, 0.13, cu + du, 5.75, math.pi / 8), 15.20, 15.66)

for u0, u1, z in ((10.55, 11.65, 15.92), (10.75, 11.45, 16.14), (10.85, 11.35, 15.68)):
    prism("Black", [(u0, 5.72), (u1, 5.72), (u1, 5.78), (u0, 5.78)], z, z + 0.035)
prism("Black", [(11.08, 5.72), (11.12, 5.72), (11.12, 5.78), (11.08, 5.78)], 14.25, 16.30)

# ---------------------------------------------------------------- rear wing windows and roof plant
r_left = Wall((7.04, 43.662), (0.18, 11.15))
r_right = Wall((22.402, 12.096), (28.93, 33.395))
r_back = Wall((26.858, 39.105), (13.253, 43.662))
for wall, uppers, lowers in (
    (r_left, (3.0, 8.0, 13.0, 18.0, 23.0, 28.0), (4.5, 11.5, 18.5, 26.0)),
    (r_right, (4.0, 9.0, 14.0, 19.0), (5.0, 12.0, 18.0)),
    (r_back, (4.0, 7.5, 11.0), (7.5,)),
):
    for s in uppers:
        wall.window(s, 1.2, 4.25, 5.75, glass="GlassDark", frame="Stone", cols=2, rows=2,
                    t=0.07, depth=0.06, sill=True)
    for s in lowers:
        wall.window(s, 1.2, 1.20, 2.90, glass="GlassDark", frame="Stone", cols=2, rows=2,
                    t=0.07, depth=0.06, sill=True)
for wall, s in ((r_left, 15.6), (r_right, 15.5)):
    wall.rect("Black", s - 0.55, s + 0.55, 0, 2.45, 0, 0.08)          # service doors


def roof_unit(u, v, w, l, h, fan=True, mat="Metal"):
    z = REAR_DECK + 0.05
    prism(mat, [(u - w / 2, v - l / 2), (u + w / 2, v - l / 2),
                (u + w / 2, v + l / 2), (u - w / 2, v + l / 2)], z, z + h)
    if fan:
        m = min(w, l) * 0.33
        prism("Black", ngon(8, m, u, v), z + h, z + h + 0.05)


roof_unit(11.5, 20.5, 2.2, 3.2, 1.15)
roof_unit(15.5, 26.0, 1.8, 2.2, 1.0)
roof_unit(13.0, 32.0, 2.0, 3.0, 1.1)
for u, v in ((7.5, 24.0), (8.0, 30.0)):                              # skylights
    prism("GlassDark", [(u - 0.8, v - 1.6), (u + 0.8, v - 1.6),
                        (u + 0.8, v + 1.6), (u - 0.8, v + 1.6)], REAR_DECK + 0.05, REAR_DECK + 0.35)
    prism("Roof", [(u - 0.88, v - 1.68), (u + 0.88, v - 1.68),
                   (u + 0.88, v + 1.68), (u - 0.88, v + 1.68)], REAR_DECK + 0.05, REAR_DECK + 0.15)
prism("BrickRear", [(18.6, 14.6), (21.6, 14.6), (21.6, 17.4), (18.6, 17.4)], REAR_DECK, REAR_DECK + 2.1)
prism("RoofFlat", [(18.45, 14.45), (21.75, 14.45), (21.75, 17.55), (18.45, 17.55)],
      REAR_DECK + 2.1, REAR_DECK + 2.2)

# ---------------------------------------------------------------- finish
ux, uy = (B[0] - A[0]) / L, (B[1] - A[1]) / L
vx, vy = -uy, ux
M = Matrix(((ux, vx, 0, A[0]), (uy, vy, 0, A[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
bm.transform(M)
for name in ("Cube", "BrentwoodWhiteHart"):
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
old = bpy.data.meshes.get("BrentwoodWhiteHart")
if old:
    bpy.data.meshes.remove(old)
me = bpy.data.meshes.new("BrentwoodWhiteHart")
for n, (c, rough, metal) in MATS.items():
    m = bpy.data.materials.get("WH_" + n) or bpy.data.materials.new("WH_" + n)
    m.use_nodes = True
    s = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    s.inputs["Base Color"].default_value = (*c, 1)
    s.inputs["Roughness"].default_value = rough
    s.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*c, 1)
    me.materials.append(m)
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new("BrentwoodWhiteHart", me)
ob["origin_lat"], ob["origin_lon"] = ANCHOR
bpy.context.scene.collection.objects.link(ob)
me.calc_loop_triangles()
lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
print("triangles", len(me.loop_triangles), "bbox", [round(x, 2) for x in lo], [round(x, 2) for x in hi])
