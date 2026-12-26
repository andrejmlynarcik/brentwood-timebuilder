"""Shared parts for the church interiors: materials with glow, arcades, chairs, doorways, export. Metres; +u along the building, +v to its left, z up."""
import bpy, math, os, json
from mathutils import Matrix, Vector
from lowpoly import Model, Wall
HERE = os.path.dirname(os.path.abspath(__file__)); pi = math.pi
KX, KY = 69200, 111250


class M(Model):
    """mats: name -> ((r, g, b), roughness, metallic[, emission strength])"""
    def make(self, prefix, name, lift=0, yaw=0):
        self.bm.transform(Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Translation((0, 0, lift)))
        used = sorted({f.material_index for f in self.bm.faces}); me = bpy.data.meshes.new(name)
        for f in self.bm.faces: f.material_index = used.index(f.material_index)
        for i in used:
            n = self.names[i]; c, r, k, *e = self.mats[n]; m = bpy.data.materials.new(prefix + n); m.use_nodes = True
            s = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); I = s.inputs
            I["Base Color"].default_value = (*c, 1); I["Roughness"].default_value = r; I["Metallic"].default_value = k
            if e: I["Emission Color"].default_value = (*c, 1); I["Emission Strength"].default_value = e[0]
            m.diffuse_color = (*c, 1); me.materials.append(m)
        self.bm.to_mesh(me); self.bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

    def cyl(self, mat, x, y, r0, z0, z1, r1=None, n=8, ph=0, top=True):
        """Round shaft without its underside (and without a top where something stands on it)."""
        r1 = r0 if r1 is None else r1; v = [(*p, z0) for p in self.ngon(n, r0, x, y, ph)] + [(*p, z1) for p in self.ngon(n, r1, x, y, ph)]
        self.solid(mat, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + ([tuple(range(n, 2 * n))] if top else []), False)

    def box(self, mat, x0, x1, y0, y1, z0, z1): self.open_box(mat, x0, x1, y0, y1, z0, z1)

    def open_box(self, mat, x0, x1, y0, y1, z0, z1, top=True):
        """Box without a bottom (and without a top if hidden)."""
        v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        self.solid(mat, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] + ([(4, 5, 6, 7)] if top else []), False)

    def quad(self, mat, pts): self.solid(mat, pts, [(0, 1, 2, 3)], False)

    def chair(self, x, y, face, wood, seat):
        """face: 0 = sitter looks along +u, 1 = +v, 2 = -u, 3 = -v"""
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[face]; w = .23; t = lambda a, b, z: (x + a * c - b * s, y + a * s + b * c, z)
        def bx(mat, a0, a1, z0, z1, ends, back):
            v = [t(a, b, z) for z in (z0, z1) for a, b in ((a0, -w), (a1, -w), (a1, w), (a0, w))]
            self.solid(mat, v, [(1, 2, 6, 5), (4, 5, 6, 7)] + ([(0, 1, 5, 4), (2, 3, 7, 6)] if ends else []) + ([(3, 0, 4, 7)] if back else []), False)
        bx(seat, -.2, .22, .4, .47, True, False); bx(wood, -.25, -.2, 0, .92, False, True); self.quad(wood, [t(.2, -w, 0), t(.2, w, 0), t(.2, w, .4), t(.2, -w, .4)])

    def doorway(self, x, y, axis, w, h, glow="ExitGlow", glass="ExitGlass", t=.28, d=.16, z=0, pointed=False):
        """Free-standing glowing door frame with bright glass, the same from both sides. axis 'u' = the wall runs along u."""
        a, b = ((x - w, y), (x + w, y)) if axis == "u" else ((x, y - w), (x, y + w)); f = Wall(self, a, b); c = w; r = w / 2
        if pointed:
            sp = h - w * .85; o = lambda e: [(c - r - e, z)] + [(c - (r + e) * math.cos(k * pi / 8), sp + (h - sp + e * 1.3) * math.sin(k * pi / 8) ** .85) for k in range(5)] + [(c + (r + e) * math.cos(k * pi / 8), sp + (h - sp + e * 1.3) * math.sin(k * pi / 8) ** .85) for k in (3, 2, 1, 0)] + [(c + r + e, z)]
        else: o = lambda e: [(c - r - e, z), (c - r - e, z + h + e), (c + r + e, z + h + e), (c + r + e, z)]
        i, e = o(0), o(t); f.slab(glass, i, -.04, .04)
        for k in range(len(i) - 1): f.slab(glow, [i[k], i[k + 1], e[k + 1], e[k]], -d, d)


def arc(c, w, sp, seg=8, pointed=0):
    """Left-to-right arch line; pointed = rise as a share of the width (0 = half circle)."""
    r = w / 2
    if not pointed: return [(c - r * math.cos(pi * k / seg), sp + r * math.sin(pi * k / seg)) for k in range(seg + 1)]
    R = (r * r + (w * pointed) ** 2) / w; h = seg // 2                       # each side is part of a circle of radius R
    A = math.asin(min(1, w * pointed / R)); A = pi - A if R < r else A
    L = [(c - r + R - R * math.cos(A * k / h), sp + R * math.sin(A * k / h)) for k in range(h + 1)]
    return L + [(2 * c - s, z) for s, z in L[-2::-1]]


def sheet(f, mat, pts, d): f.m.solid(mat, [f.p(s, z, d) for s, z in pts], [tuple(range(len(pts)))], False)


def reveal(f, mat, line, d0, d1, up=False):
    """Strip of faces through the thickness of a wall along a line (underside of an arch, or its outer edge)."""
    for (a, y), (b, z) in zip(line, line[1:]): q = [f.p(a, y, d1), f.p(b, z, d1), f.p(b, z, d0), f.p(a, y, d0)]; f.m.quad(mat, q if up else q[::-1])


def over_arch(f, mat, s0, s1, line, top, d0, d1):
    """Wall above an arch line, from s0 to s1, up to top (its upper edge is hidden by what stands on it)."""
    if line[0][0] - s0 > .01: f.rect(mat, s0, line[0][0], line[0][1], top, d0, d1)
    for (a, y), (b, z) in zip(line, line[1:]): sheet(f, mat, [(a, y), (b, z), (b, top), (a, top)], d1)
    reveal(f, mat, line, d0, d1)
    if s1 - line[-1][0] > .01: f.rect(mat, line[-1][0], s1, line[-1][1], top, d0, d1)


def arch_ring(f, mat, line, t, d0, d1, both=False, edge=True):
    o = []
    for i, (s, z) in enumerate(line):
        a = line[max(i - 1, 0)]; b = line[min(i + 1, len(line) - 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); o.append((s - dz / L * t, z + dx / L * t))
    for i in range(len(line) - 1):
        sheet(f, mat, [line[i], line[i + 1], o[i + 1], o[i]], d1)
        if both: sheet(f, mat, [line[i + 1], line[i], o[i], o[i + 1]], d0)
    reveal(f, mat, line, d0, d1)
    if edge: reveal(f, mat, o, d0, d1, True)


def disc(f, mat, s, z, r, d, n=10): f.slab(mat, [(s + r * math.cos(2 * pi * k / n), z + r * math.sin(2 * pi * k / n)) for k in range(n)], 0, d)


def window(f, s, w, z0, sp, frame, glass, seg=6, pointed=0, t=.16, d=.1, bars=None, panes=None, rows=5):
    L = arc(s, w, sp, seg, pointed); out = [(s - w / 2, z0)] + L + [(s + w / 2, z0)]
    f.m.solid(glass, [f.p(a, z, .03) for a, z in out], [tuple(range(len(out)))], False); top = max(z for _, z in L)
    if panes:                                                                # flat coloured panes: a border and medallions
        H = sp + (top - sp) * .35 - z0; k = 0
        for r in range(rows):
            for c in range(2):
                a = s - w / 2 + .05 + (w - .1) * c / 2; b = a + (w - .1) / 2; y0 = z0 + H * r / rows; y1 = z0 + H * (r + 1) / rows
                f.m.quad(panes[(r * 2 + c + int(s * 3)) % len(panes)], [f.p(*q, .045) for q in ((a + .02, y0 + .03), (b - .02, y0 + .03), (b - .02, y1 - .03), (a + .02, y1 - .03))])
            y = z0 + H * (r + .5) / rows; q = min(w * .26, H / rows * .36)
            f.m.quad(panes[(r + 1 + int(s * 5)) % len(panes)], [f.p(*q_, .06) for q_ in ((s - q, y), (s, y - q), (s + q, y), (s, y + q))])
    arch_ring(f, frame, L, t, 0, d, False, d > .15)
    for a, b in ((s - w / 2 - t, s - w / 2), (s + w / 2, s + w / 2 + t)): f.rect(frame, a, b, z0, sp, 0, d)
    f.rect(frame, s - w / 2 - t - .08, s + w / 2 + t + .08, z0 - .16, z0, 0, d + .08)
    if bars:
        for a, c, y0, y1 in ((s - .035, s + .035, z0, top),) + tuple((s - w / 2, s + w / 2, z - .035, z + .035) for z in (z0 + (sp - z0) / 2, sp)): sheet(f, bars, [(a, y0), (c, y0), (c, y1), (a, y1)], .06)


def pipes(f, mat, s0, s1, z0, n, hi, lo, d=.12):
    """Organ pipes: tallest in the middle."""
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n; t = abs(i - (n - 1) / 2) / ((n - 1) / 2); w = (s1 - s0) / n * .4; f.rect(mat, s - w, s + w, z0, hi + (lo - hi) * t, 0, d)


def load(path):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); n = [o for o in bpy.data.objects if o not in b]; ms = [o for o in n if o.type == "MESH"]; assert len(ms) == 1, n
    o = ms[0]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; o.parent = None; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o


def join(a, b):
    bpy.ops.object.select_all(action="DESELECT"); a.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active = a; bpy.ops.object.join(); return a


def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def export(file, ext, inn, view, info):
    bpy.ops.object.select_all(action="DESELECT"); ext.select_set(True); inn.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, file + ".glb"), export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_cameras=False, export_lights=False, export_animations=False)
    z = [(o.matrix_world @ v.co).z for o in (ext,) for v in o.data.vertices]; info.update(triangles=tris(ext) + tris(inn), exterior=tris(ext), interior=tris(inn), height=round(max(z), 1), view=view)
    p = os.path.join(HERE, "churches.json"); J = json.load(open(p)) if os.path.exists(p) else {}; J[file] = info; json.dump(J, open(p, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, file + ".blend"), compress=True); print("OK", file, info)
