"""Shared low-poly helpers for the Brentwood landmark Blender scripts.

Run the build_*.py scripts with Blender's Python (``blender --background --python`` or
from Blender's Text Editor) so that this module can be imported. Coordinates are metres,
+X east, +Y north, +Z up. Each script builds in a local frame, then ``Model.finish``
creates one mesh object with its origin at the model anchor.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix


class Model:
    def __init__(self, mats):
        self.mats = mats  # name -> (linear rgb, roughness, metallic)
        self.names = list(mats)
        self.bm = bmesh.new()

    # ------------------------------------------------------------ solid primitives
    def solid(self, mat, verts, faces, recalc=True):
        vs = [self.bm.verts.new(v) for v in verts]
        fs = [self.bm.faces.new([vs[i] for i in f]) for f in faces]
        for f in fs:
            f.material_index = self.names.index(mat)
        if recalc:
            bmesh.ops.recalc_face_normals(self.bm, faces=fs)
        return fs

    def loft(self, mat, a, b):
        n = len(a)
        return self.solid(
            mat,
            list(a) + list(b),
            [tuple(range(n)), tuple(range(n, 2 * n))]
            + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)],
        )

    def cone(self, mat, ring, tip):
        n = len(ring)
        return self.solid(
            mat,
            list(ring) + [tip],
            [tuple(range(n))] + [(i, (i + 1) % n, n) for i in range(n)],
        )

    def prism(self, mat, poly, z0, z1):
        return self.loft(mat, [(p[0], p[1], z0) for p in poly], [(p[0], p[1], z1) for p in poly])

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        return self.prism(mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    @staticmethod
    def ngon(n, r, cu=0.0, cv=0.0, phase=0.0):
        return [
            (cu + r * math.cos(phase + 2 * math.pi * i / n), cv + r * math.sin(phase + 2 * math.pi * i / n))
            for i in range(n)
        ]

    @staticmethod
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

    def ring(self, mat, poly, d0, d1, z0, z1):
        """Closed parapet wall running round a polygon, between insets d0 and d1."""
        n, o, i_ = len(poly), self.inset(poly, d0), self.inset(poly, d1)
        v = [(*p, z) for z in (z0, z1) for r in (o, i_) for p in r]
        fs = []
        for i in range(n):
            j = (i + 1) % n
            fs += [
                (i, j, n + j, n + i),
                (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i),
                (i, j, 2 * n + j, 2 * n + i),
                (n + i, n + j, 3 * n + j, 3 * n + i),
            ]
        self.solid(mat, v, fs)

    def wall(self, left, right):
        return Wall(self, left, right)

    # ------------------------------------------------------------ finish
    def finish(self, name, prefix, anchor, frame=None, cleanup=("Cube",)):
        """Turn the bmesh into a scene object called ``name``.

        ``anchor`` is (lat, lon) of the local origin. ``frame`` optionally maps local
        (u, v) to the anchor-relative world frame: (ax, ay, ux, uy), where (ax, ay) is
        the local origin's offset from the anchor and (ux, uy) is the unit vector along
        +u; +v is (-uy, ux). Without a frame, local (x, y) is east/north.
        """
        if frame is not None:
            ax, ay, ux, uy = frame
            vx, vy = -uy, ux
            m = Matrix(((ux, vx, 0, ax), (uy, vy, 0, ay), (0, 0, 1, 0), (0, 0, 0, 1)))
            self.bm.transform(m)
        for old in (name, *cleanup):
            ob = bpy.data.objects.get(old)
            if ob:
                bpy.data.objects.remove(ob, do_unlink=True)
        old_mesh = bpy.data.meshes.get(name)
        if old_mesh:
            bpy.data.meshes.remove(old_mesh)
        me = bpy.data.meshes.new(name)
        for n, (c, rough, metal) in self.mats.items():
            m = bpy.data.materials.get(prefix + n) or bpy.data.materials.new(prefix + n)
            m.use_nodes = True
            s = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            s.inputs["Base Color"].default_value = (*c, 1)
            s.inputs["Roughness"].default_value = rough
            s.inputs["Metallic"].default_value = metal
            m.diffuse_color = (*c, 1)
            me.materials.append(m)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        ob["origin_lat"], ob["origin_lon"] = anchor
        bpy.context.scene.collection.objects.link(ob)
        me.calc_loop_triangles()
        lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
        hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
        print("triangles", len(me.loop_triangles), "bbox", [round(x, 2) for x in lo], [round(x, 2) for x in hi])
        return ob


class Wall:
    """A vertical wall plane seen from outside: s runs left to right, d is outward."""

    def __init__(self, model, left, right):
        self.m = model
        self.o = Vector((left[0], left[1]))
        r = Vector((right[0], right[1]))
        self.len = (r - self.o).length
        self.a = (r - self.o).normalized()
        self.n = Vector((self.a.y, -self.a.x))

    def p(self, s, z, d):
        q = self.o + self.a * s + self.n * d
        return (q.x, q.y, z)

    def slab(self, mat, pts, d0, d1):
        fs = self.m.loft(mat, [self.p(s, z, d0) for s, z in pts], [self.p(s, z, d1) for s, z in pts])
        if d0 == 0:  # flush with the wall: never seen
            self.m.bm.faces.remove(fs[0])

    def rect(self, mat, s0, s1, z0, z1, d0, d1):
        self.slab(mat, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], d0, d1)

    def poly(self, mat, pts, d0, d1):
        self.slab(mat, pts, d0, d1)

    def window(
        self,
        s,
        w,
        z0,
        z1,
        glass="Curtain",
        frame="Frame",
        trim="Stone",
        cols=2,
        rows=3,
        t=0.075,
        depth=0.07,
        sill=True,
        lintel=None,
        box=False,
        flowers=None,
    ):
        a, b = s - w / 2, s + w / 2
        self.rect(glass, a, b, z0, z1, 0, 0.035)
        for x0, x1, y0, y1 in (
            (a, a + t, z0, z1),
            (b - t, b, z0, z1),
            (a + t, b - t, z0, z0 + t),
            (a + t, b - t, z1 - t, z1),
        ):
            self.rect(frame, x0, x1, y0, y1, 0, depth)
        for i in range(cols - 1):
            c = a + t + (w - 2 * t) * (i + 1) / cols
            self.rect(frame, c - 0.032, c + 0.032, z0 + t, z1 - t, 0, depth - 0.012)
        for j in range(rows - 1):
            c = z0 + t + (z1 - z0 - 2 * t) * (j + 1) / rows
            self.rect(frame, a + t, b - t, c - 0.032, c + 0.032, 0, depth - 0.008)
        if rows >= 4:  # meeting rail of a sash, a little thicker
            zm = (z0 + z1) / 2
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
            pts = [
                (s_c + hw * math.cos(a0), spring + rise * math.sin(a0)),
                (s_c + hw * math.cos(a1), spring + rise * math.sin(a1)),
                (s_c + (hw + trim) * math.cos(a1), spring + (rise + trim) * math.sin(a1)),
                (s_c + (hw + trim) * math.cos(a0), spring + (rise + trim) * math.sin(a0)),
            ]
            self.slab(mat, pts, d0, d1)

    def arch(self, s_c, hw, spring, rise, mat="Tunnel", trim_mat="White", trim=0.20, seg=12, d=0.10):
        self.rect(trim_mat, s_c - hw - trim, s_c - hw, 0, spring, 0, d)
        self.rect(trim_mat, s_c + hw, s_c + hw + trim, 0, spring, 0, d)
        self.arch_band(s_c, hw, spring, rise, trim, trim_mat, 0, d, seg)
        pts = [(s_c - hw, 0), (s_c + hw, 0)]
        pts += [
            (s_c + hw * math.cos(math.pi * i / seg), spring + rise * math.sin(math.pi * i / seg))
            for i in range(seg + 1)
        ]
        self.slab(mat, pts, 0, 0.045)
