"""Low-poly Brentwood Cathedral (St Mary & St Helen). Run inside Blender.

Local frame while building: u = along the main front (towards Ingrave Road),
v = outwards from the main front, z = up, metres. At the end everything is rotated
onto the OpenStreetMap footprint: +X east, +Y north, origin = footprint centre, ground.
Footprint: OSM way 157027875. Heights: measured from calibrated Mapillary photos where
visible; south and west sides follow the Historic England text and are estimated.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

ANGLE = math.radians(30.2)        # main front runs 30.2 deg anticlockwise from east
CENTRE = (0.04, 1.17)             # footprint bbox centre relative to the survey point
ANCHOR = (51.6196805, 0.3065106)  # lat, lon of the model origin

# name: (linear-ish base colour, roughness, metallic)
MATS = {
    "Ragstone":      ((0.47, 0.43, 0.35), .95, 0),
    "PortlandStone": ((0.78, 0.75, 0.67), .8, 0),
    "YellowBrick":   ((0.50, 0.33, 0.14), .95, 0),
    "GothicStone":   ((0.58, 0.53, 0.43), .9, 0),
    "Slate":         ((0.085, 0.09, 0.105), .75, 0),
    "Lead":          ((0.21, 0.235, 0.27), .6, .0),
    "Glass":         ((0.025, 0.035, 0.05), .25, 0),
    "Door":          ((0.03, 0.035, 0.03), .6, 0),
    "Gold":          ((0.85, 0.52, 0.10), .35, .8),
    "Iron":          ((0.02, 0.02, 0.022), .6, 0),
}
NAMES = list(MATS)
bm = bmesh.new()


def solid(mat, verts, faces):
    """Add one closed solid with outward normals."""
    vs = [bm.verts.new(v) for v in verts]
    fs = [bm.faces.new([vs[i] for i in f]) for f in faces]
    for f in fs:
        f.material_index = NAMES.index(mat)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    return fs


def loft(mat, a, b):
    """Solid between two equal-length rings."""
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


def box(mat, u0, u1, v0, v1, z0, z1):
    return prism(mat, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z0, z1)


def ngon(n, r, cu=0, cv=0, phase=0.0):
    return [(cu + r * math.cos(phase + 2 * math.pi * i / n),
             cv + r * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


def ball(mat, u, v, z, r, seg=8, rings=5):
    rows = []
    for j in range(1, rings):
        t = math.pi * j / rings
        rows += [(u + r * math.sin(t) * math.cos(2 * math.pi * i / seg),
                  v + r * math.sin(t) * math.sin(2 * math.pi * i / seg),
                  z - r * math.cos(t)) for i in range(seg)]
    lo, hi = len(rows), len(rows) + 1
    fs = [(i, (i + 1) % seg, lo) for i in range(seg)]
    for j in range(rings - 2):
        fs += [(j * seg + i, j * seg + (i + 1) % seg,
                (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    k = (rings - 2) * seg
    fs += [(k + i, k + (i + 1) % seg, hi) for i in range(seg)]
    solid(mat, rows + [(u, v, z - r), (u, v, z + r)], fs)


class Wall:
    """A wall plane: s runs along it, d is the distance out of it."""
    def __init__(self, origin, along, out):
        self.o, self.a, self.n = Vector(origin), Vector(along).normalized(), Vector(out).normalized()

    def p(self, s, z, d):
        q = self.o + self.a * s + self.n * d
        return (q.x, q.y, z)

    def slab(self, mat, pts, d0, d1):
        fs = loft(mat, [self.p(s, z, d0) for s, z in pts], [self.p(s, z, d1) for s, z in pts])
        if d0 == 0:                      # flush against the wall: the back is never seen
            bm.faces.remove(fs[0])

    def rect(self, mat, s0, s1, z0, z1, d0, d1):
        self.slab(mat, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], d0, d1)

    def sheet(self, mat, pts, d):
        f = bm.faces.new([bm.verts.new(self.p(s, z, d)) for s, z in pts])
        f.material_index = NAMES.index(mat)
        f.normal_update()
        if f.normal.dot(Vector((self.n.x, self.n.y, 0))) < 0:
            f.normal_flip()

    def opening(self, outline, t, frame, fill="Glass", depth=.12, sill=True):
        """Dark panel with a raised surround. outline(grow) -> open polyline, foot to foot."""
        inner, outer = outline(0), outline(t)
        self.sheet(fill, inner, .03)
        for i in range(len(inner) - 1):
            self.slab(frame, [inner[i], inner[i + 1], outer[i + 1], outer[i]], 0, depth)
        if sill:
            z = inner[0][1]
            self.rect(frame, outer[0][0] - .06, outer[-1][0] + .06, z - .2, z, 0, depth + .08)

    def round_window(self, s, w, z0, spring, t=.2, frame="PortlandStone", seg=8, **k):
        def o(g):
            r = w / 2 + g
            return ([(s - r, z0)] +
                    [(s - r * math.cos(math.pi * i / seg), spring + r * math.sin(math.pi * i / seg))
                     for i in range(seg + 1)] + [(s + r, z0)])
        self.opening(o, t, frame, **k)

    def lancet(self, s, w, z0, spring, t=.18, frame="GothicStone", lights=1, seg=4, **k):
        rise = w * .9
        def arch(g):
            h, top = w / 2 + g, rise + g * 1.3
            left = [(s - h * math.cos(math.pi / 2 * i / seg) ** 1.0,
                     spring + top * math.sin(math.pi / 2 * i / seg) ** .85) for i in range(seg)]
            right = [(2 * s - a, b) for a, b in reversed(left)]
            return [(s - h, z0)] + left + [(s, spring + top)] + right + [(s + h, z0)]
        self.opening(arch, t, frame, **k)
        for i in range(1, lights):                                  # mullions
            x = s - w / 2 + w * i / lights
            self.rect(frame, x - .05, x + .05, z0, spring + rise * .45, .03, .1)
        if lights > 2:                                              # simplified tracery
            self.rect(frame, s - w / 2, s + w / 2, spring - .05, spring + .06, .03, .1)

    def square_window(self, s, w, z0, z1, t=.15, frame="PortlandStone", fill="Glass", sill=True, **k):
        self.opening(lambda g: [(s - w / 2 - g, z0), (s - w / 2 - g, z1 + g),
                                (s + w / 2 + g, z1 + g), (s + w / 2 + g, z0)], t, frame, fill, sill=sill, **k)

    def gable(self, mat, s0, s1, z0, z1, d0, d1):
        self.slab(mat, [(s0, z0), (s1, z0), ((s0 + s1) / 2, z1)], d0, d1)


# ------------------------------------------------------------------ classical
HU, VN, VS = 17.3, 13.55, -6.3           # half width, north front, south edge
BAY0, BAY = 7.3, 4.55                    # triple-width portico bay, three bays each side
Z_ARCH, Z_FRIEZE, Z_CORN, Z_PAR, Z_TOP = 6.5, 6.75, 7.65, 8.3, 9.8

box("Ragstone", -HU + .02, HU, VS, VN, 0, Z_PAR)
box("YellowBrick", -HU, -HU + .02, VS, VN, 0, Z_PAR)
north = Wall((0, VN), (1, 0), (0, 1))
east = Wall((HU, (VN + VS) / 2), (0, -1), (1, 0))
west = Wall((-HU, (VN + VS) / 2), (0, 1), (-1, 0))
DEPTH = VN - VS
# parapets
box("Ragstone", -HU, HU, VN - .35, VN, Z_PAR, Z_TOP)
box("Ragstone", HU - .35, HU, VS, VN - .35, Z_PAR, Z_TOP)
box("YellowBrick", -HU, -HU + .35, VS, VN - .35, Z_PAR, Z_TOP)


def entablature(w, half, triglyphs=True):
    e = .45
    w.rect("PortlandStone", -half - .1, half + .1, Z_ARCH, Z_FRIEZE, 0, .22)
    w.rect("PortlandStone", -half - .08, half + .08, Z_FRIEZE, Z_CORN, 0, .12)
    w.rect("PortlandStone", -half - e * .6, half + e * .6, Z_CORN, Z_CORN + .2, 0, e * .6)
    w.rect("PortlandStone", -half - e, half + e, Z_CORN + .2, Z_PAR, 0, e)
    w.rect("PortlandStone", -half - .06, half + .06, Z_TOP, Z_TOP + .12, -.4, .06)
    w.rect("PortlandStone", -half - .1, half + .1, 0, .35, 0, .1)
    if triglyphs:
        n = round(2 * half / 1.14)
        for i in range(n + 1):
            s = -half + .1 + (2 * half - .2) * i / n
            if w is north and abs(s) < 3.4:
                continue
            w.rect("PortlandStone", s - .22, s + .22, Z_FRIEZE, Z_CORN, .12, .2)


def pilaster(w, s, finial=True):      # finial=False: pedestal only, the ball belongs to the other front
    w.rect("PortlandStone", s - .5, s + .5, .35, Z_ARCH, 0, .16)
    w.rect("PortlandStone", s - .6, s + .6, .35, .62, 0, .25)
    w.rect("PortlandStone", s - .6, s + .6, Z_ARCH - .22, Z_ARCH, 0, .25)
    w.rect("PortlandStone", s - .52, s + .52, Z_PAR, Z_TOP, 0, .08)
    if not finial:
        return
    o = w.p(s, 0, -.18)
    prism("Lead", ngon(6, .24, o[0], o[1]), Z_TOP + .12, Z_TOP + .5)
    ball("Lead", o[0], o[1], Z_TOP + .8, .37)


def serlian(w, s):
    """Venetian window: arched centre light, two flat-headed side lights."""
    w.round_window(s, 1.45, 1.8, 4.25, t=.22, depth=.2)
    for k in (-1, 1):
        w.square_window(s + k * 1.28, .55, 1.8, 4.0, t=.16, depth=.14)
        for x in (.86, 1.66):
            w.rect("PortlandStone", s + k * x - .1, s + k * x + .1, 1.8, 4.1, 0, .22)


entablature(north, HU)
entablature(east, DEPTH / 2)
entablature(west, DEPTH / 2, triglyphs=False)

edges = [BAY0 / 2 + BAY * i for i in range(4)]
for k in (-1, 1):
    for i, e in enumerate(edges):
        pilaster(north, k * min(e, HU - .52))
    for i in range(3):
        c = k * (edges[i] + BAY / 2)
        if k > 0 and i == 2:                       # day-to-day entrance, road corner
            north.square_window(c, 1.8, .05, 3.0, t=.3, fill="Door", sill=False, depth=.14)
            north.rect("PortlandStone", c - 1.35, c + 1.35, 3.3, 3.55, 0, .32)
            north.square_window(c, 1.15, 5.15, 5.85)
            north.rect("Iron", c - .03, c + .03, 4.05, 4.1, 0, 1.1)
            prism("Iron", ngon(6, .2, c, VN + 1.0), 3.5, 4.05)
        else:
            north.round_window(c, 1.8, 1.8, 4.1)
        if i == 0:                                 # pedimented bays either side of the portico
            h = BAY / 2 + .5
            north.gable("PortlandStone", c - h, c + h, Z_PAR, Z_PAR + 1.8, 0, .5)
            north.gable("Ragstone", c - h + .9, c + h - .9, Z_PAR + .2, Z_PAR + 1.45, .5, .52)

b5 = DEPTH / 5
for i in range(6):
    pilaster(east, max(-DEPTH / 2 + .52, min(DEPTH / 2 - .52, -DEPTH / 2 + b5 * i)), finial=i > 0)
for i in range(5):
    c = -DEPTH / 2 + b5 * (i + .5)
    for w in (east, west):
        serlian(w, c) if i == 2 else w.round_window(c, 1.7, 1.8, 4.1)


# semicircular Doric portico
def half_disc(r, n=16, back=0.0):
    return [(r * math.cos(math.pi * i / n), VN + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


for i, r in enumerate((4.3, 3.98, 3.66)):
    prism("PortlandStone", half_disc(r), i * .15, (i + 1) * .15)
for a in (9, 41.4, 73.8, 106.2, 138.6, 171):
    u, v = 3.12 * math.cos(math.radians(a)), VN + 3.12 * math.sin(math.radians(a))
    prism("PortlandStone", ngon(10, .54, u, v), .45, .62)
    loft("PortlandStone", [(x, y, .62) for x, y in ngon(10, .45, u, v)],
         [(x, y, 6.2) for x, y in ngon(10, .38, u, v)])
    prism("PortlandStone", ngon(4, .62, u, v, math.radians(a + 45)), 6.2, Z_ARCH)
for r, z0, z1 in ((3.5, Z_ARCH, Z_FRIEZE), (3.42, Z_FRIEZE, Z_CORN), (3.75, Z_CORN, Z_CORN + .2), (3.95, Z_CORN + .2, Z_PAR)):
    prism("PortlandStone", half_disc(r), z0, z1)
for i in range(11):
    a = math.pi * (i + .5) / 11
    w = Wall((3.42 * math.cos(a), VN + 3.42 * math.sin(a)), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)))
    w.rect("PortlandStone", -.22, .22, Z_FRIEZE, Z_CORN, -.05, .06)
cone("Lead", [(x, y, Z_PAR) for x, y in half_disc(3.7)], (0, VN, Z_TOP))
north.square_window(0, 2.0, .45, 3.9, t=.32, fill="Door", sill=False, depth=.16)
north.rect("PortlandStone", -1.55, 1.55, 4.22, 4.65, 0, .25)
north.gable("PortlandStone", -1.75, 1.75, 4.65, 5.5, 0, .4)

# clerestory set back over the five-by-three-bay hall
CU, CN, CS = 12.4, 8.4, -7.6
ZE, ZR = 14.2, 17.9
cm = (CN + CS) / 2
# lean-to lead roofs of the aisles
solid("Lead", [(-HU + .35, VS, Z_PAR), (HU - .35, VS, Z_PAR), (HU - .35, VN - .35, Z_PAR), (-HU + .35, VN - .35, Z_PAR),
               (-CU, VS, 9.6), (CU, VS, 9.6), (CU, CN, 9.6), (-CU, CN, 9.6)],
      [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
box("YellowBrick", -CU, CU, CS, CN, Z_PAR, ZE)
box("Ragstone", -CU, -10.2, CS, VS, 0, Z_PAR)      # carries the hall's south-west corner
for g, z0, z1 in ((.14, ZE - .55, ZE - .38), (.5, ZE - .18, ZE + .04)):
    box("PortlandStone", -CU - g, CU + g, CS - g, CN + g, z0, z1)
cn = Wall((0, CN), (1, 0), (0, 1))
ce = Wall((CU, cm), (0, -1), (1, 0))
cw = Wall((-CU, cm), (0, 1), (-1, 0))
for i in range(5):
    cn.round_window((i - 2) * 4.15, 1.3, 11.1, 12.4, t=.17, seg=6)
for i in range(3):
    for w in (ce, cw):
        w.round_window((i - 1) * 3.9, 1.3, 11.1, 12.4, t=.17, seg=6)
for w, half in ((cn, CU), (ce, (CN - CS) / 2), (cw, (CN - CS) / 2)):      # modillions
    n = round(2 * half / .75)
    for i in range(n + 1):
        s = -half + 2 * half * i / n
        w.rect("PortlandStone", s - .1, s + .1, ZE - .38, ZE - .18, 0, .4)
o, rh = .5, (CN - CS) / 2
rl = CU - rh
solid("Slate", [(-CU - o, CS - o, ZE + .04), (CU + o, CS - o, ZE + .04), (CU + o, CN + o, ZE + .04), (-CU - o, CN + o, ZE + .04),
                (-rl, cm, ZR), (rl, cm, ZR)],
      [(0, 1, 2, 3), (0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])

# domed octagonal cupola
P8 = math.pi / 8
def oct_(r, z):
    return [(x, y, z) for x, y in ngon(8, r, 0, cm, P8)]
loft("Lead", oct_(3.6, 16.0), oct_(3.55, 19.3))
prism("Lead", ngon(8, 3.75, 0, cm, P8), 19.3, 19.5)
prism("Glass", ngon(8, 2.4, 0, cm, P8), 19.5, 22.4)
R = 2.6
ap = R * math.cos(P8)
hw = R * math.sin(P8)
for i in range(8):
    a = i * math.pi / 4
    w = Wall((ap * math.cos(a), cm + ap * math.sin(a)), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)))
    gw, sp = hw - .24, 21.35
    for k in (-1, 1):
        w.rect("PortlandStone", min(k * gw, k * hw), max(k * gw, k * hw), 19.5, 22.5, -.2, 0)
    w.rect("PortlandStone", -gw, gw, 19.5, 19.8, -.2, 0)
    arc = [(-gw * math.cos(math.pi * j / 6), sp + gw * math.sin(math.pi * j / 6)) for j in range(7)]
    for j in range(6):
        (a0, b0), (a1, b1) = arc[j], arc[j + 1]
        w.slab("PortlandStone", [(a0, b0), (a1, b1), (a1, 22.5), (a0, 22.5)], -.2, 0)
    w.rect("PortlandStone", -.025, .025, 19.8, sp + gw, -.2, -.1)       # glazing bars
    w.rect("PortlandStone", -gw, gw, 20.6, 20.65, -.2, -.1)
    # gallery railing
    ra, rw = 3.62 * math.cos(P8), 3.62 * math.sin(P8)
    g = Wall((ra * math.cos(a), cm + ra * math.sin(a)), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)))
    g.rect("Iron", -rw, rw, 20.5, 20.55, -.04, 0)
    for j in range(7):
        s = -rw + 2 * rw * j / 7
        g.rect("Iron", s - .015, s + .015, 19.5, 20.5, -.035, -.005)
for r, z0, z1 in ((2.78, 22.5, 22.68), (3.05, 22.68, 22.9)):
    prism("PortlandStone", ngon(8, r, 0, cm, P8), z0, z1)
prof = [(2.42, 22.9), (2.33, 23.45), (2.0, 24.05), (1.45, 24.5), (.75, 24.77), (.14, 24.85)]
for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
    loft("Lead", [(x, y, z0) for x, y in ngon(16, r0, 0, cm)], [(x, y, z1) for x, y in ngon(16, r1, 0, cm)])
prism("Gold", ngon(6, .1, 0, cm), 24.85, 25.05)
ball("Gold", 0, cm, 25.35, .34)
box("Iron", -.04, .04, cm - .04, cm + .04, 25.6, 27.3)
box("Iron", -.42, .42, cm - .04, cm + .04, 26.5, 26.6)
for x in (-.42, .42):
    ball("Gold", x, cm, 26.55, .07, 6, 4)
ball("Gold", 0, cm, 27.3, .07, 6, 4)

# ------------------------------------------------------------------ Gothic church, 1861
def gabled(u0, u1, v0, v1, eave, ridge, ends=(True, True), axis="u", roof="Slate"):
    """Gabled block with a slate roof and stone-coped gables."""
    if axis == "u":
        pt = lambda l, c, z: (l, c, z)
        l0, l1, c0, c1 = u0, u1, v0, v1
    else:
        pt = lambda l, c, z: (c, l, z)
        l0, l1, c0, c1 = v0, v1, u0, u1
    m = (c0 + c1) / 2
    sec = lambda l: [pt(l, c0, 0), pt(l, c1, 0), pt(l, c1, eave), pt(l, m, ridge), pt(l, c0, eave)]
    loft("Ragstone", sec(l0), sec(l1))
    k = (ridge - eave) / ((c1 - c0) / 2)
    e, th = .25, .2
    for sg, c in ((-1, c0), (1, c1)):
        q = lambda l: [pt(l, c + sg * e, eave - e * k), pt(l, m, ridge), pt(l, m, ridge + th * 1.6), pt(l, c + sg * e, eave - e * k + th * 1.6)]
        loft(roof, q(l0 + (.3 if ends[0] else 0)), q(l1 - (.3 if ends[1] else 0)))
        for on, a, b in ((ends[0], l0 - .06, l0 + .34), (ends[1], l1 - .34, l1 + .06)):
            if on:
                r = lambda l: [pt(l, c + sg * .3, eave - .3 * k), pt(l, m, ridge), pt(l, m, ridge + .65), pt(l, c + sg * .3, eave - .3 * k + .65)]
                loft("GothicStone", r(a), r(b))


def cross(u, v, z, along_u):
    d = (.3, .06) if along_u else (.06, .3)
    box("GothicStone", u - .07, u + .07, v - .07, v + .07, z - .1, z + .95)
    box("GothicStone", u - d[0], u + d[0], v - d[1], v + d[1], z + .5, z + .64)


def buttress(w, s, h, out=.6, t=.5):
    w.rect("Ragstone", s - t / 2, s + t / 2, 0, h * .55, 0, out)
    for i, (z0, z1, d) in enumerate(((h * .55, h * .62, out), (h, h * 1.08, out * .55))):
        low = z0 if i == 0 else h * .62
        a, b = s - t / 2, s + t / 2
        d2 = out * .55 if i == 0 else 0.0
        if i == 1:
            w.rect("Ragstone", a, b, h * .55, h, 0, d)
        solid("GothicStone", [w.p(a, z0, d), w.p(b, z0, d), w.p(a, z0, 0), w.p(b, z0, 0), w.p(a, z1, d2), w.p(b, z1, d2), w.p(a, z1, -.02), w.p(b, z1, -.02)],
              [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)])


NV0, NV1 = -12.9, VS                         # nave south wall, north arcade line
nm = (NV0 + NV1) / 2
gabled(-10.3, 4.9, NV0, NV1, 8.3, 14.3)      # nave
gabled(4.6, 17.5, -12.95, -6.35, 7.0, 12.8, ends=(False, True))   # chancel
cross(17.35, (-12.95 - 6.35) / 2, 13.4, False)
cross(4.75, nm, 14.9, False)
ge = Wall((17.5, -9.65), (0, -1), (1, 0))
ge.lancet(0, 3.2, 4.4, 7.0, lights=5, seg=5)
ge.rect("GothicStone", -3.3, 3.3, 3.7, 3.85, 0, .12)
for s in (-2.9, 2.9):
    buttress(ge, s, 5.2)
gw_ = Wall((-10.3, nm), (0, 1), (-1, 0))
gw_.lancet(0, 3.2, 4.4, 7.6, lights=5, seg=5)
gw_.square_window(.0, 1.3, .05, 2.5, frame="GothicStone", fill="Door", sill=False)

south = Wall((0, NV0), (-1, 0), (0, -1))
for u in (-4.6, -.8, 3.0):                   # cusped triangular clerestory openings
    pts = lambda g: [(-u - .62 - g * 1.5, 6.4 - g), (-u, 7.6 + g * 1.6), (-u + .62 + g * 1.5, 6.4 - g)]
    i_, o_ = pts(0), pts(.13)
    south.sheet("Glass", i_, .03)
    for j in range(3):
        k = (j + 1) % 3
        south.slab("GothicStone", [i_[j], i_[k], o_[k], o_[j]], 0, .1)
# lean-to south aisle
AV = -15.4
def leanto(u0, u1, v0, v1, z0, z1):
    solid("Ragstone", [(u0, v0, 0), (u1, v0, 0), (u1, v1, 0), (u0, v1, 0), (u0, v0, z0), (u1, v0, z0), (u1, v1, z1), (u0, v1, z1)],
          [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    k = (z1 - z0) / (v1 - v0)
    loft("Slate", [(u0, v0 - .25, z0 - .25 * k), (u0, v1, z1), (u0, v1, z1 + .2), (u0, v0 - .25, z0 - .25 * k + .2)],
         [(u1, v0 - .25, z0 - .25 * k), (u1, v1, z1), (u1, v1, z1 + .2), (u1, v0 - .25, z0 - .25 * k + .2)])
leanto(-6.8, 7.0, AV, NV0, 3.9, 5.9)
aisle = Wall((0, AV), (-1, 0), (0, -1))
for u in (-5.4, 1.0, 3.6, 5.8):
    aisle.lancet(-u, 1.05, 1.4, 2.5, lights=2, t=.14)
for u in (-.2, 2.3, 4.7):
    buttress(aisle, -u, 2.7, .5, .42)
# south porch, transeptal vestry
gabled(-3.9, -1.1, -16.9, AV, 2.7, 5.0, ends=(True, False), axis="v")
porch = Wall((-2.5, -16.9), (-1, 0), (0, -1))
porch.lancet(0, 1.25, .05, 1.75, fill="Door", sill=False, t=.25)
cross(-2.5, -16.75, 5.6, True)
gabled(7.0, 11.0, -16.5, -12.9, 4.9, 8.9, ends=(True, False), axis="v")
vestry = Wall((9.0, -16.5), (-1, 0), (0, -1))
vestry.lancet(0, 1.7, 1.9, 3.8, lights=3)
ch = Wall((0, -12.95), (-1, 0), (0, -1))
for u in (12.8, 15.4):
    ch.lancet(-u, 1.05, 2.8, 4.7, lights=2, t=.14)
buttress(ch, -14.1, 5.2)

# south-west tower: two stages, shouldered base, octagonal lantern, stone spirelet
tu, tv, th_ = -8.65, -14.55, 2.05
box("Ragstone", tu - th_, tu + th_, tv - th_, tv + th_, 0, 6.8)
loft("GothicStone", [(tu + a * (th_ + .08), tv + b * (th_ + .08), 6.8) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
     [(tu + a * (th_ - .15), tv + b * (th_ - .15), 7.1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
h2 = th_ - .15
box("Ragstone", tu - h2, tu + h2, tv - h2, tv + h2, 6.8, 14.4)
box("GothicStone", tu - h2 - .15, tu + h2 + .15, tv - h2 - .15, tv + h2 + .15, 14.4, 14.65)
oc = lambda r, z: [(x, y, z) for x, y in ngon(8, r, tu, tv, P8)]
sq = lambda h, z: [(tu + a * h, tv + b * h, z) for a, b in ((1, .414), (.414, 1), (-.414, 1), (-1, .414), (-1, -.414), (-.414, -1), (.414, -1), (1, -.414))]
corner = [(tu + a * h2, tv + b * h2, 14.65) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
cone("GothicStone", corner, (tu, tv, 18.0))                       # shoulders die into the lantern
loft("Ragstone", oc(1.5, 14.65), oc(1.5, 17.4))
prism("GothicStone", ngon(8, 1.68, tu, tv, P8), 17.4, 17.6)
cone("GothicStone", oc(1.55, 17.6), (tu, tv, 21.6))
ball("GothicStone", tu, tv, 21.6, .14, 6, 4)
for i in range(8):
    a = i * math.pi / 4
    r = 1.5 * math.cos(P8)
    Wall((tu + r * math.cos(a), tv + r * math.sin(a)), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))).lancet(
        0, .45, 15.75, 16.6, t=.1, seg=2, depth=.07, sill=False)
for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    w = Wall((tu + du * h2, tv + dv * h2), (-dv, du), (du, dv))
    for s in (-.6, .6):
        if (du, dv) == (0, -1):
            s *= 1.35
        w.lancet(s, .5, 11.0, 12.8, t=.12, seg=3)
    if (du, dv) in ((-1, 0), (0, -1)):
        Wall((tu + du * th_, tv + dv * th_), (-dv, du), (du, dv)).lancet(0, 1.2, 2.4, 4.1, lights=2)
    if (du, dv) == (0, -1):
        w.lancet(0, .5, 8.3, 9.4, t=.14, seg=3)                  # image niche
for a, b in ((-1, -1), (1, -1), (-1, 1)):                           # diagonal buttresses
    d = Vector((a, b)).normalized()
    buttress(Wall((tu + a * (th_ - .12), tv + b * (th_ - .12)), (-d.y, d.x), d), 0, 7.8, .8, .55)

# ------------------------------------------------------------------ finish
M = Matrix.Translation((-CENTRE[0], -CENTRE[1], 0)) @ Matrix.Rotation(ANGLE, 4, "Z")
bm.transform(M)
for name in ("Cube", "BrentwoodCathedral"):
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
old = bpy.data.meshes.get("BrentwoodCathedral")
if old:
    bpy.data.meshes.remove(old)
me = bpy.data.meshes.new("BrentwoodCathedral")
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
ob = bpy.data.objects.new("BrentwoodCathedral", me)
ob["origin_lat"], ob["origin_lon"] = ANCHOR
bpy.context.scene.collection.objects.link(ob)
me.calc_loop_triangles()
lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
print("triangles", len(me.loop_triangles), "bbox", [round(x, 2) for x in lo], [round(x, 2) for x in hi])
