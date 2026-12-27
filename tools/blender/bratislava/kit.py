"""What the buildings of Bratislava are made with: walls with windows and mouldings, shop fronts with
names, roofs that follow any outline, towers and domes. Coordinates are metres from the middle of
the plot (its `c`), x east and y north. Used by landmarks.py and core.py.
"""
import math
import os
import sys

import bpy
from compas_cgal.straight_skeleton_2 import interior_straight_skeleton, interior_straight_skeleton_with_holes
from mathutils import Vector
from shapely import make_valid
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from lowpoly import Model  # noqa: E402

KX, KY = 74280, 110540  # metres per degree, as in src/game/city.ts

BASE = {
    "Glass": "3d4d58", "Shop": "5b6f7a", "Frame": "f4f2ea", "Dark": "2a2623", "Wood": "5a3a24", "Tile": "a8543b",
    "Slate": "5d6268", "Copper": "6fa08a", "Tin": "8b908f", "Gold": "d8a93a", "Stone": "cfc6b4", "Pave": "c9c1b0",
    "Flat": "b1ada2", "White": "f3efe4", "Letters": "fbf6e6", "Iron": "3a3d40", "Green": "5d8a4a",
}
GLOW = {"Glass": 0.05, "Shop": 0.3, "Letters": 0.35, "Gold": 0.1}


def rgb(h, rough=1.0, metal=0.0):
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c), rough, metal


def parts_of(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0.5]


def biggest(g):
    return max(parts_of(g), key=lambda p: p.area)


def tidy_ring(ring, least=0.12):
    """Corners without the closing point, doubles, and points along a straight side."""
    p = [tuple(q[:2]) for q in ring]
    if math.dist(p[0], p[-1]) < 0.05:
        p = p[:-1]
    p = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 0.2]
    again = True
    while again and len(p) > 3:
        again = False
        for i in range(len(p)):
            a, b, c = Vector(p[i - 1]), Vector(p[i]), Vector(p[(i + 1) % len(p)])
            d = c - a
            if abs(d.x * (b.y - a.y) - d.y * (b.x - a.x)) / (d.length or 1) < least:
                p.pop(i)
                again = True
                break
    return p


def tidy(poly, least=0.12):
    """An anticlockwise outline with clockwise courtyards."""
    poly = biggest(poly if poly.is_valid else make_valid(poly))
    holes = [h for h in poly.interiors if Polygon(h).area > 9]
    out = Polygon(tidy_ring(poly.exterior.coords, least), [tidy_ring(h.coords, least) for h in holes])
    return orient(out if out.is_valid else biggest(out.buffer(0)))


def rings(poly):
    yield tidy_ring(poly.exterior.coords, 0.001)
    for h in poly.interiors:
        yield tidy_ring(h.coords, 0.001)


def axes(poly):
    """The tightest rectangle round a shape: middle, long direction, length and width."""
    r = list(poly.minimum_rotated_rectangle.exterior.coords)
    a, b = Vector(r[1]) - Vector(r[0]), Vector(r[2]) - Vector(r[1])
    long, wide = (a, b) if a.length >= b.length else (b, a)
    c = poly.minimum_rotated_rectangle.centroid
    return Vector((c.x, c.y)), long.normalized(), long.length, wide.length


class House(Model):
    def __init__(self, **colours):
        super().__init__({k: rgb(v, 0.25 if k in ("Glass", "Shop") else 1.0) for k, v in {**BASE, **colours}.items()})

    # -------------------------------------------------------------- plain faces
    def face(self, mat, pts, out=None):
        """One flat face; `out` is a direction it must be seen from."""
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        f.material_index = self.names.index(mat)
        f.normal_update()
        if out is not None and f.normal.dot(Vector(out)) < 0:
            f.normal_flip()
        return f

    def pane(self, mat, w, s0, s1, z0, z1, d):
        n = (w.n.x, w.n.y, 0)
        return self.face(mat, [w.p(s0, z0, d), w.p(s1, z0, d), w.p(s1, z1, d), w.p(s0, z1, d)], n)

    def shape(self, mat, w, pts, d):
        return self.face(mat, [w.p(s, z, d) for s, z in pts], (w.n.x, w.n.y, 0))

    def lid(self, mat, poly, z):
        """A flat top on an outline of any shape, courtyards left open."""
        from shapely import constrained_delaunay_triangles

        for t in constrained_delaunay_triangles(poly).geoms:
            self.face(mat, [(*p[:2], z) for p in t.exterior.coords[:-1]], (0, 0, 1))

    def shell(self, mat, poly, z0, z1):
        """Walls without a top or bottom, round the outline and its courtyards."""
        for r in rings(poly):
            for a, b in zip(r, r[1:] + r[:1]):
                d = Vector(b) - Vector(a)
                self.face(mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (d.y, -d.x, 0))

    def walls(self, poly):
        """Every wall, the outer ones first."""
        return [self.wall(a, b) for r in rings(poly) for a, b in zip(r, r[1:] + r[:1]) if math.dist(a, b) > 0.05]

    def solid_block(self, mat, poly, z0, z1, top="Flat"):
        self.shell(mat, poly, z0, z1)
        self.lid(top, poly, z1)

    def block(self, mat, at, u, long, wide, z0, z1):
        v = Vector((-u.y, u.x))
        c = Vector(at)
        q = [c + u * (i * long / 2) + v * (j * wide / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.prism(mat, [tuple(p) for p in q], z0, z1)

    # -------------------------------------------------------------- lettering
    def text(self, wall, s, z, h, word, mat="Letters", d=0.1, most=None):
        """Flat lettering on a wall, centred on s, with its foot at z."""
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.resolution_u, cu.align_x = word, h * 1.4, 1, "CENTER"
        cu.offset = h * 0.04  # bolder, to be read from the game's height
        ob = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(ob)
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        if me and me.vertices:
            xs = [v.co.x for v in me.vertices]
            k = min(1, most / max(0.01, max(xs) - min(xs))) if most else 1
            vs = [self.bm.verts.new(wall.p(s + v.co.x * k, z + v.co.y * k + h * (1 - k) / 2, d)) for v in me.vertices]
            n = Vector((wall.n.x, wall.n.y, 0))
            for p in me.polygons:
                try:
                    f = self.bm.faces.new([vs[i] for i in p.vertices])
                except ValueError:
                    continue
                f.normal_update()
                if f.normal.dot(n) < 0:
                    f.normal_flip()
                f.material_index = self.names.index(mat)
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.curves.remove(cu)

    # -------------------------------------------------------------- walls
    def opening(self, w, s, z, wide, high, trim="Trim", kind="flat", head=None, glass="Glass", bars=True, sill=True):
        """A window in a moulded frame. kind: flat, round or pointed top. head: None, "ledge", "gable" or "bow"."""
        a, b = s - wide / 2, s + wide / 2
        top = z + high
        if kind == "flat":
            if trim:
                self.rect_(trim, w, a - 0.16, b + 0.16, z - 0.12, top + 0.16, 0.07)
            self.pane("Frame", w, a, b, z, top, 0.085)
            self.panes(glass, w, a, b, z, top, 0.095, bars)
        else:
            rise = wide / 2 if kind == "round" else wide * 0.95
            arc = self.arc(s, wide / 2, top - rise, rise, kind)
            if trim:
                big = self.arc(s, wide / 2 + 0.17, top - rise, rise + 0.17, kind)
                self.shape(trim, w, [(a - 0.17, z - 0.12), (b + 0.17, z - 0.12), *big], 0.06)
            self.shape("Frame", w, [(a, z), (b, z), *arc], 0.075)
            g = 0.07
            inner = self.arc(s, wide / 2 - g, top - rise, rise - g, kind)
            self.shape(glass, w, [(a + g, z + g), (b - g, z + g), *inner], 0.085)
            if bars:
                self.pane("Frame", w, s - 0.035, s + 0.035, z + g, top - g, 0.095)
                self.pane("Frame", w, a + g, b - g, top - rise - 0.04, top - rise + 0.04, 0.095)
        if sill and trim:
            w.rect(trim, a - 0.24, b + 0.24, z - 0.24, z - 0.1, 0, 0.2)
        if head and trim:
            z1 = top + 0.3
            if head == "ledge":
                w.rect(trim, a - 0.3, b + 0.3, z1, z1 + 0.14, 0, 0.26)
            elif head == "gable":
                w.poly(trim, [(a - 0.34, z1), (b + 0.34, z1), (s, z1 + wide * 0.36)], 0, 0.22)
            else:
                w.poly(trim, [(a - 0.32, z1), (b + 0.32, z1), *self.arc(s, wide / 2 + 0.32, z1, wide * 0.3, "round", 6)], 0, 0.22)

    def rect_(self, mat, w, s0, s1, z0, z1, d):
        """A shallow moulding, drawn as its front only."""
        self.pane(mat, w, s0, s1, z0, z1, d)

    def panes(self, glass, w, a, b, z0, z1, d, bars):
        g = 0.08
        if not bars or b - a < 0.7:
            self.pane(glass, w, a + g, b - g, z0 + g, z1 - g, d)
            return
        m, t = (a + b) / 2, z0 + (z1 - z0) * 0.68
        for x0, x1 in ((a + g, m - 0.04), (m + 0.04, b - g)):
            self.pane(glass, w, x0, x1, z0 + g, t - 0.04, d)
            self.pane(glass, w, x0, x1, t + 0.04, z1 - g, d)

    @staticmethod
    def arc(s, half, spring, rise, kind="round", n=8):
        if kind == "pointed":
            pts = []
            for i in range(n + 1):
                t = i / n
                side = 1 if t < 0.5 else -1
                k = 1 - abs(t - 0.5) * 2  # 0 at the foot, 1 at the point
                pts.append((s + side * half * math.sqrt(max(0, 1 - k * k)) if k < 1 else s, spring + rise * math.sin(k * math.pi / 2)))
            return pts
        return [(s + half * math.cos(math.pi * i / n), spring + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]

    def door(self, w, s, wide=1.7, high=3.0, trim="Trim", arch=True, mat="Wood"):
        a, b = s - wide / 2, s + wide / 2
        if arch:
            w.poly(trim, [(a - 0.28, 0), (b + 0.28, 0), *self.arc(s, wide / 2 + 0.28, high - wide / 2, wide / 2 + 0.28)], 0, 0.14)
            self.shape(mat, w, [(a, 0), (b, 0), *self.arc(s, wide / 2, high - wide / 2, wide / 2)], 0.16)
            self.shape("Glass", w, self.arc(s, wide / 2 - 0.12, high - wide / 2 + 0.05, wide / 2 - 0.12), 0.175)
        else:
            w.rect(trim, a - 0.22, b + 0.22, 0, high + 0.22, 0, 0.12)
            self.pane(mat, w, a, b, 0, high, 0.14)
            self.pane("Glass", w, a + 0.1, b - 0.1, high - 0.6, high - 0.1, 0.15)
        self.pane("Dark", w, s - 0.03, s + 0.03, 0, high - (wide / 2 if arch else 0.65), 0.18)

    def shopfront(self, w, s0, s1, name, board="Board", high=3.0, arch=False, awning=None):
        """A shop window between s0 and s1 with its name on a board above, or over an arch."""
        mid, wide = (s0 + s1) / 2, s1 - s0
        n = max(1, round(wide / 2.3))
        bay = wide / n
        for i in range(n):
            a, b = s0 + i * bay + 0.14, s0 + (i + 1) * bay - 0.14
            foot = 0.05 if i == n // 2 else 0.5
            if arch:
                r = min((b - a) / 2, 1.1)
                w.poly("Trim", [(a - 0.12, 0), (b + 0.12, 0), *self.arc((a + b) / 2, (b - a) / 2 + 0.12, high - r, r + 0.12)], 0, 0.07)
                self.shape("Shop", w, [(a, foot), (b, foot), *self.arc((a + b) / 2, (b - a) / 2, high - r, r)], 0.09)
            else:
                w.rect("Dark", a - 0.08, b + 0.08, 0.03, high, 0, 0.06)
                self.pane("Shop", w, a, b, foot, high - 0.12, 0.08)
            self.pane("Dark", w, (a + b) / 2 - 0.03, (a + b) / 2 + 0.03, foot, high - 0.2, 0.1)
        if name:
            size = 0.42
            z = high + 0.13
            w.rect(board, s0 + 0.08, s1 - 0.08, z, z + 0.66, 0, 0.12)
            self.text(w, mid, z + 0.12, size, name, d=0.135, most=wide - 0.5)
        if awning:
            for i in range(n):
                a, b = s0 + i * bay + 0.1, s0 + (i + 1) * bay - 0.1
                z = high - 0.05
                self.face(awning, [w.p(a, z, 0.12), w.p(b, z, 0.12), w.p(b, z - 0.55, 1.35), w.p(a, z - 0.55, 1.35)], (0, 0, 1))
                self.pane(awning, w, a, b, z - 0.78, z - 0.55, 1.35)

    def cornice(self, w, z, high=0.5, out=0.45, mat="Trim", s0=0, s1=None):
        s1 = w.len if s1 is None else s1
        w.rect(mat, s0 - 0.02, s1 + 0.02, z - high, z - high * 0.45, 0, out * 0.5)
        w.rect(mat, s0 - 0.04, s1 + 0.04, z - high * 0.45, z, 0, out)

    def pilaster(self, w, s, z0, z1, wide=0.5, mat="Trim", d=0.14):
        w.rect(mat, s - wide / 2, s + wide / 2, z0, z1, 0, d)
        w.rect(mat, s - wide / 2 - 0.1, s + wide / 2 + 0.1, z1 - 0.35, z1, 0, d + 0.1)
        w.rect(mat, s - wide / 2 - 0.08, s + wide / 2 + 0.08, z0, z0 + 0.3, 0, d + 0.07)

    def column(self, x, y, r, z0, z1, mat="Trim", n=10):
        self.prism(mat, self.ngon(n, r, x, y), z0, z1)
        self.prism(mat, self.ngon(4, r * 1.75, x, y, math.pi / 4), z1 - 0.3, z1)
        self.prism(mat, self.ngon(4, r * 1.75, x, y, math.pi / 4), z0, z0 + 0.25)

    # -------------------------------------------------------------- roofs
    def roof(self, mat, poly, z, slope=0.8, eaves=0.4, gables=(), most=None, wall="Wall", top="Tin"):
        """A pitched roof on any outline: every side slopes to a ridge (a straight skeleton). gables
        are walls (pairs of points) it runs straight up to instead. most: height at which it is cut
        off flat. Returns the height of the ridge."""
        poly = tidy(poly)
        ends = [(Vector(a), Vector(b)) for a, b in gables]
        longer, beyond = [poly], []
        for a, b in ends:
            u = (b - a).normalized()
            n = Vector((u.y, -u.x))
            far = 14.0
            longer.append(Polygon([a, b, b + n * far, a + n * far]).buffer(0.01, join_style="mitre"))
            q, r = a - u * (eaves + 0.05), b + u * (eaves + 0.05)
            beyond.append(Polygon([q, r, r + n * 3, q + n * 3]))
        clip = poly.buffer(eaves, join_style="mitre", mitre_limit=2.5) if eaves else poly
        if ends:
            clip = biggest(clip.difference(unary_union(beyond)))
            whole = tidy(biggest(unary_union(longer)).buffer(eaves, join_style="mitre", mitre_limit=2.5), 0.2)
        else:
            whole = clip = tidy(clip)
        z -= eaves * slope
        faces, _ = self.skeleton(whole)
        cap = most + eaves * slope if most else None
        ridge = 0
        for (a, b), pts in faces:
            a, b = Vector(a), Vector(b)
            d = (b - a).normalized()
            up = lambda p: max(0.0, abs(d.x * (p[1] - a.y) - d.y * (p[0] - a.x))) * slope
            piece = Polygon([p[:2] for p in pts])
            for f in parts_of(piece.intersection(clip) if ends else piece):
                ring3 = [(x, y, up((x, y))) for x, y in f.exterior.coords[:-1]]
                for g0, g1 in ends:
                    past = (g1 - g0).normalized() * (eaves + 0.1)
                    on = [p for p in ring3 if LineString([g0 - past, g1 + past]).distance(Point(p[:2])) < 0.03]
                    if len(on) >= 2:
                        gu = (g1 - g0).normalized()
                        on.sort(key=lambda p: gu.dot(Vector(p[:2])))
                        p, q = on[0], on[-1]
                        if math.dist(p[:2], q[:2]) > 0.05:
                            h0, h1 = (min(p[2], cap), min(q[2], cap)) if cap else (p[2], q[2])
                            base = eaves * slope
                            if max(h0, h1) > base:
                                quad = [(p[0], p[1], z + base), (q[0], q[1], z + base), (q[0], q[1], z + max(h1, base)), (p[0], p[1], z + max(h0, base))]
                                quad = [v for k, v in enumerate(quad) if math.dist(v, quad[k - 1]) > 0.01]
                                if len(quad) > 2:
                                    self.face(wall, quad, (gu.y, -gu.x, 0))
                if cap:
                    ring3 = self.below(ring3, cap)
                if len(ring3) > 2:
                    self.face(mat, [(x, y, z + h) for x, y, h in ring3], (0, 0, 1))
                    ridge = max(ridge, max(p[2] for p in ring3))
        if cap and ridge > cap - 0.01:
            for p in parts_of(whole.buffer(-cap / slope, join_style="mitre").intersection(clip)):
                self.lid(top, tidy(p, 0.01), z + cap)
                edge = list(p.exterior.coords)
                for a, b in zip(edge, edge[1:]):
                    m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    if math.dist(a, b) > 0.05 and any(LineString(g).distance(m) < 0.05 for g in ends):
                        self.face(wall, [(*a, z + eaves * slope), (*b, z + eaves * slope), (*b, z + cap), (*a, z + cap)], (b[1] - a[1], a[0] - b[0], 0))
        if eaves:
            for r in rings(clip):
                for a, b in zip(r, r[1:] + r[:1]):
                    m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    if any(LineString(g).distance(m) < 0.03 for g in ends):
                        continue
                    d = Vector(b) - Vector(a)
                    self.face("Trim", [(*a, z - 0.16), (*b, z - 0.16), (*b, z), (*a, z)], (d.y, -d.x, 0))
        return z + ridge

    @staticmethod
    def below(ring3, cap):
        """The part of a sloping face under a height."""
        out = []
        for i, b in enumerate(ring3):
            a = ring3[i - 1]
            if (a[2] <= cap) != (b[2] <= cap):
                t = (cap - a[2]) / (b[2] - a[2])
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, cap))
            if b[2] <= cap:
                out.append(b)
        return out

    @staticmethod
    def skeleton(poly):
        """The faces of a hipped roof: for each side of the outline, its corners as x, y and distance
        from that side. Also the greatest distance."""
        flat = lambda r, back=False: [[x, y, 0.0] for x, y in (r[::-1] if back else r)]
        all_ = list(rings(poly))
        if len(all_) == 1:
            g = interior_straight_skeleton(flat(all_[0]))
        else:
            g = interior_straight_skeleton_with_holes(flat(all_[0]), [flat(h) for h in all_[1:]])
        at = {int(n): tuple(g.node_attributes(n, "xyz"))[:2] for n in g.nodes()}
        lines = [LineString([at[int(a)], at[int(b)]]) for a, b in g.edges() if math.dist(at[int(a)], at[int(b)]) > 1e-6]
        faces, high = [], 0
        edges = [(a, b) for r in all_ for a, b in zip(r, r[1:] + r[:1])]
        for f in polygonize(unary_union(lines)):
            if not poly.contains(f.representative_point()):
                continue
            pts = [p[:2] for p in f.exterior.coords[:-1]]
            best = None
            for a, b in edges:
                m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if f.exterior.distance(m) < 0.01:
                    best = (a, b)
                    break
            if not best:
                continue
            a, b = Vector(best[0]), Vector(best[1])
            d = (b - a).normalized()
            out = [(x, y, max(0, abs(d.x * (y - a.y) - d.y * (x - a.x)))) for x, y in pts]
            high = max(high, max(p[2] for p in out))
            faces.append((best, out))
        return faces, high

    def dormer(self, w, s, z, wide=1.3, high=1.3, back=1.0, deep=1.8, mat="Tile", wall="Wall"):
        """A little window in the roof above a wall, set back from it."""
        a, b = s - wide / 2, s + wide / 2
        q = lambda x, zz, d: w.p(x, zz, -d)
        n = (w.n.x, w.n.y, 0)
        self.face(wall, [q(a, z, back), q(b, z, back), q(b, z + high, back), q(s, z + high + wide * 0.4, back), q(a, z + high, back)], n)
        self.pane("Frame", w, a + 0.14, b - 0.14, z + 0.2, z + high - 0.02, -back + 0.03)
        self.panes("Glass", w, a + 0.16, b - 0.16, z + 0.22, z + high - 0.04, -back + 0.05, True)
        far = back + deep
        self.face(wall, [q(a, z, back), q(a, z + high, back), q(a, z + high, far)], (-w.a.x, -w.a.y, 0))
        self.face(wall, [q(b, z, back), q(b, z + high, back), q(b, z + high, far)], (w.a.x, w.a.y, 0))
        top = z + high + wide * 0.4
        o = 0.15
        for x, y in ((a - o, -1), (b + o, 1)):
            self.face(mat, [q(x, z + high - 0.06, back - 0.2), q(s, top + 0.05, back - 0.2), q(s, top + 0.05, far + 0.9), q(x, z + high - 0.06, far + 0.3)], (0, 0, 1))

    def chimney(self, x, y, z0, z1, mat="Wall", wide=0.7, long=1.1, u=Vector((1, 0))):
        self.block(mat, (x, y), u, long, wide, z0, z1)
        self.block("Trim", (x, y), u, long + 0.16, wide + 0.16, z1 - 0.12, z1 + 0.05)

    # -------------------------------------------------------------- towers
    def turned(self, mat, x, y, profile, n=12, phase=0.0):
        """A shape turned on a lathe: profile is (radius, height) from the foot up."""
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            lo, hi = self.ngon(n, r0, x, y, phase), self.ngon(n, r1, x, y, phase)
            for i in range(n):
                j = (i + 1) % n
                m = math.pi * 2 * (i + 0.5) / n + phase
                out = (math.cos(m), math.sin(m), 0.001 if r1 < r0 else 0)
                if abs(z1 - z0) < 1e-6:
                    out = (0, 0, 1 if r1 < r0 else -1)
                if r1 < 0.01:
                    self.face(mat, [(*lo[i], z0), (*lo[j], z0), (x, y, z1)], out)
                elif r0 < 0.01:
                    self.face(mat, [(x, y, z0), (*hi[j], z1), (*hi[i], z1)], out)
                else:
                    self.face(mat, [(*lo[i], z0), (*lo[j], z0), (*hi[j], z1), (*hi[i], z1)], out)

    def cross(self, x, y, z, high=1.8, mat="Gold", u=Vector((1, 0))):
        self.block(mat, (x, y), u, 0.14, 0.14, z, z + high)
        self.block(mat, (x, y), u, high * 0.55, 0.14, z + high * 0.6, z + high * 0.6 + 0.14)


def lonlat(poly, c):
    """Metres from the plot's middle."""
    f = lambda r: [((p[0] - c[0]) * KX, (p[1] - c[1]) * KY) for p in r]
    return Polygon(f(poly[0]), [f(h) for h in poly[1:]])


def export(h, name, at, out, glow=GLOW):
    for f in [f for f in h.bm.faces if f.calc_area() < 1e-6]:
        h.bm.faces.remove(f)
    used = {f.material_index for f in h.bm.faces}
    ob = h.finish(name, "BA_", (at[1], at[0]))
    for i, mat in enumerate(ob.data.materials):
        k = glow.get(mat.name[3:].split(".")[0])
        if k and i in used:
            b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
            b.inputs["Emission Strength"].default_value = k
    for o in bpy.context.scene.objects:
        o.select_set(o is ob)
    bpy.ops.export_scene.gltf(filepath=f"{out}/{name}.glb", export_format="GLB", use_selection=True)
    return ob


def render(ob, path, size, high=0, turn=0.0, samples=8):
    """A quick look from the south-east, turned by `turn` degrees."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sun.data.energy, sun.rotation_euler = 3.2, (0.7, 0.2, 0.5)
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("w")
    sc.world.color = (0.5, 0.55, 0.6)
    sc.render.resolution_x, sc.render.resolution_y = 560, 460
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.lens, cam.data.clip_end = 42, 3000
    k = max(size, high) * 0.95 + 8
    a = math.radians(turn)
    cam.location = (k * (0.75 * math.cos(a) + 1.1 * math.sin(a)), k * (0.75 * math.sin(a) - 1.1 * math.cos(a)), k * 0.8 + high * 0.3)
    cam.rotation_euler = (Vector((0, 0, high * 0.42)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
