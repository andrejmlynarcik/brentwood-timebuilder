"""Low-poly McDonald's, 99 High Street, Brentwood. Run inside Blender.

Frame: metres, +X east, +Y north, +Z up, origin = centre of the footprint's bounding box
at ground level. No rotation needed.

KNOWN:    footprint = OSM way 1387851672 (the whole building is tagged as the McDonald's).
          Two storeys: footprint 447 m2 x 2 = 894 m2; the energy certificate says 892 m2.
          Illuminated signs on the rear (planning ref. 25/00289/ADV).
GUESSED:  everything else. Mapillary has no photo of this stretch of the High Street, so
          heights, brick colour, window layout, shopfront and sign design are invented.
          The main guesses are the constants below, to make corrections easy.
"""
import bpy, bmesh, math
from mathutils import Vector

ANCHOR = (51.6201073, 0.29999605)     # lat, lon of the model origin

# --- guesses, metres -------------------------------------------------------------
FRONT_DECK, FRONT_PARAPET = 7.5, 8.5  # roof level and parapet top, High Street block
REAR_DECK, REAR_PARAPET = 7.0, 7.5    # same for the long rear block
SIGN0, SIGN1 = 3.05, 3.95             # fascia bottom and top
UPPER_WINDOWS = 3                     # first-floor windows facing the High Street
WIN_W, WIN_SILL, WIN_HEAD = 1.35, 4.85, 6.75
# ---------------------------------------------------------------------------------

SE, SW, W1, W2 = (8.81, -22.75), (0.11, -26.49), (-3.35, -15.99), (-5.84, -3.16)
NW, NE, E1, E2, E3, E4 = (-8.81, 25.53), (-1.90, 26.49), (0.35, 13.18), (6.04, -14.16), (6.30, -15.04), (5.86, -15.16)
FRONT = [SW, SE, E4, W1]              # anticlockwise
REAR = [W1, E4, E3, E2, E1, NE, NW, W2]

MATS = {  # linear base colour, roughness, metallic
    "Brick":     ((0.36, 0.15, 0.085), .95, 0),
    "RearBrick": ((0.40, 0.27, 0.17), .95, 0),
    "Stone":     ((0.72, 0.68, 0.58), .85, 0),
    "Roof":      ((0.13, 0.135, 0.14), .95, 0),
    "Frame":     ((0.035, 0.037, 0.04), .55, 0),
    "WhiteFrame": ((0.80, 0.80, 0.78), .6, 0),
    "Glass":     ((0.03, 0.045, 0.06), .2, 0),
    "McRed":     ((0.60, 0.008, 0.012), .5, 0),
    "McYellow":  ((1.0, 0.50, 0.005), .45, 0),
    "Metal":     ((0.42, 0.44, 0.45), .6, 0),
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


def prism(mat, poly, z0, z1):
    return loft(mat, [(*p, z0) for p in poly], [(*p, z1) for p in poly])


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
        self.o, r = Vector(left), Vector(right)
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

    def window(self, s, w, z0, z1, frame="WhiteFrame", trim="Stone", bars=(1, 1), t=.09):
        a, b = s - w / 2, s + w / 2
        self.rect("Glass", a, b, z0, z1, 0, .03)
        for x0, x1, y0, y1 in ((a, a + t, z0, z1), (b - t, b, z0, z1), (a + t, b - t, z0, z0 + t), (a + t, b - t, z1 - t, z1)):
            self.rect(frame, x0, x1, y0, y1, 0, .08)
        for i in range(bars[0]):
            c = a + w * (i + 1) / (bars[0] + 1)
            self.rect(frame, c - .03, c + .03, z0 + t, z1 - t, 0, .065)
        for i in range(bars[1]):
            c = z0 + (z1 - z0) * (i + 1) / (bars[1] + 1)
            self.rect(frame, a + t, b - t, c - .035, c + .035, 0, .07)
        if trim:
            self.rect(trim, a - .12, b + .12, z0 - .14, z0, 0, .16)
            self.rect(trim, a - .14, b + .14, z1, z1 + .24, 0, .07)

    def arches(self, s, z, h, d0, d1, seg=14):
        """Simple golden-arches M: two tall overlapping arches built from geometry."""
        t, half = .15 * h, .31 * h
        for c in (s - half + t / 2, s + half - t / 2):
            o = [(c - half * math.cos(math.pi * i / seg), z + h * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
            n = [(c - (half - t) * math.cos(math.pi * i / seg), z + (h - .09 * h) * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
            k = seg + 1
            v = [self.p(x, y, d) for d in (d0, d1) for r in (o, n) for x, y in r]
            fs = [(0, k, 3 * k, 2 * k), (k - 1, 2 * k - 1, 4 * k - 1, 3 * k - 1)]
            for i in range(seg):
                fs += [(i, i + 1, k + i + 1, k + i), (2 * k + i, 2 * k + i + 1, 3 * k + i + 1, 3 * k + i),
                       (i, i + 1, 2 * k + i + 1, 2 * k + i), (k + i, k + i + 1, 3 * k + i + 1, 3 * k + i)]
            solid("McYellow", v, fs)


# ---------------------------------------------------------------- building mass
prism("Brick", FRONT, 0, FRONT_DECK)
prism("RearBrick", REAR, 0, REAR_DECK)
for poly, deck, top, mat in ((FRONT, FRONT_DECK, FRONT_PARAPET, "Brick"), (REAR, REAR_DECK, REAR_PARAPET, "RearBrick")):
    prism("Roof", inset(poly, .2), deck, deck + .04)
    ring(mat, poly, 0, .28, deck, top)
    ring("Stone", poly, -.05, .33, top, top + .1)

# ---------------------------------------------------------------- High Street front
f = Wall(SW, SE)
L = f.len
P = .45                                                     # end pilasters
for s in (0, L - P):
    f.rect("Stone", s, s + P, 0, SIGN1 + .1, 0, .22)
f.rect("McRed", P, L - P, SIGN0, SIGN1, 0, .26)             # fascia
f.rect("McYellow", P, L - P, SIGN0 - .09, SIGN0, 0, .29)
f.rect("Stone", -.02, L + .02, SIGN1 + .1, SIGN1 + .26, 0, .36)
f.arches(L / 2, SIGN0 + .1, .7, .26, .33)

a, b = P, L - P
f.rect("Glass", a, b, 0, SIGN0 - .09, 0, .05)               # shopfront glazing
f.rect("Frame", a, b, 0, .38, 0, .13)                       # stallriser
f.rect("Frame", a, b, 2.36, 2.46, 0, .13)                   # transom
DW = 1.9                                                    # double door, centred
d0, d1 = L / 2 - DW / 2, L / 2 + DW / 2
f.rect("Glass", d0, d1, 0, .38, .13, .14)
panes = 3
for x0, x1 in ((a, d0), (d1, b)):
    for i in range(panes + 1):
        c = x0 + (x1 - x0) * i / panes
        c = min(max(c, a + .05), b - .05)
        f.rect("Frame", c - .05, c + .05, 0, SIGN0 - .09, 0, .16)
f.rect("Frame", L / 2 - .05, L / 2 + .05, 0, 2.36, 0, .17)
for s in (-.14, .14):
    f.rect("Metal", L / 2 + s - .02, L / 2 + s + .02, .85, 1.5, .17, .23)
f.rect("Frame", d0, d1, 0, .12, .0, .17)

for i in range(UPPER_WINDOWS):
    f.window(L * (i + .5) / UPPER_WINDOWS, WIN_W, WIN_SILL, WIN_HEAD)
f.rect("Stone", 0, L, FRONT_DECK - .1, FRONT_DECK + .08, 0, .14)  # string course

# projecting sign, at right angles to the shopfront
s = L - .28
f.rect("Frame", s - .04, s + .04, 5.02, 5.10, 0, 1.0)
f.rect("McRed", s - .07, s + .07, 4.22, 5.02, .18, .98)
o = f.o + f.a * s
for sg in (1, -1):
    c = o + f.a * (.07 * sg)
    e = [c + f.n * .18, c + f.n * .98]
    Wall(*(e[::-1] if sg == 1 else e)).arches(.4, 4.35, .52, 0, .035, seg=10)

# ---------------------------------------------------------------- William Hunter Way rear
r = Wall(NE, NW)
R = r.len
r.rect("McRed", .5, R - .5, 3.0, 3.8, 0, .16)
r.arches(R / 2, 3.08, .64, .16, .23)
r.rect("Glass", .9, 3.7, .0, 2.75, 0, .04)                  # glazed entrance
for x in (.9, 1.8, 2.75, 3.65):
    r.rect("Frame", x, x + .07, 0, 2.75, 0, .12)
for z in (0, 2.2, 2.68):
    r.rect("Frame", .9, 3.72, z, z + .07, 0, .11)
r.rect("Frame", 4.6, 5.9, 0, 2.3, 0, .06)                   # service door
r.rect("Metal", 5.22, 5.28, 0, 2.3, .06, .08)
for s in (R * .27, R * .73):
    r.window(s, 1.5, 4.6, 6.1, frame="Frame", bars=(1, 0))

# ---------------------------------------------------------------- roof plant on the rear block
def unit(x, y, w, l, h, fan=True):
    ax = Vector((E1[0] - E2[0], E1[1] - E2[1])).normalized()
    if y > 12:
        ax = Vector((NE[0] - E1[0], NE[1] - E1[1])).normalized()
    n = Vector((ax.y, -ax.x))
    c = Vector((x, y))
    q = [c + n * (w / 2 * i) + ax * (l / 2 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    z = REAR_DECK + .04
    prism("Metal", [tuple(v) for v in q], z, z + h)
    if fan:
        m = min(w, l) * .34
        prism("Frame", [(x + m * math.cos(math.pi * i / 4), y + m * math.sin(math.pi * i / 4)) for i in range(8)], z + h, z + h + .08)

unit(0.6, -5.5, 2.0, 3.0, 1.2)
unit(-0.4, -0.8, 1.6, 1.6, 1.0)
unit(-2.6, 8.5, 1.6, 4.0, .9, fan=False)
unit(-4.6, 18.0, 1.5, 1.5, 1.0)

# ---------------------------------------------------------------- finish
for coll, name in ((bpy.data.objects, "BrentwoodMcDonalds"), (bpy.data.meshes, "BrentwoodMcDonalds")):
    old = coll.get(name)
    if old:
        coll.remove(old, do_unlink=True)
me = bpy.data.meshes.new("BrentwoodMcDonalds")
for n, (c, rough, metal) in MATS.items():
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    m.use_nodes = True
    s = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    s.inputs["Base Color"].default_value = (*c, 1)
    s.inputs["Roughness"].default_value = rough
    s.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*c, 1)
    me.materials.append(m)
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new("BrentwoodMcDonalds", me)
ob["origin_lat"], ob["origin_lon"] = ANCHOR
bpy.context.scene.collection.objects.link(ob)
me.calc_loop_triangles()
lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
print("triangles", len(me.loop_triangles), "bbox", [round(x, 2) for x in lo], [round(x, 2) for x in hi])
