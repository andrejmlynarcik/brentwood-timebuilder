"""Low-poly models for Regent Way, Brentwood: 1-11 (plot 29142) and the bungalows 12-14.

Run: blender --background --python build_regentway.py
Metres, +X east, +Y north, +Z up; origin at the centre of the outline's bounding box at
ground level. Exports rw_<id>.glb, regentway.blend, manifest.json and previews.
Known and guessed parts are listed in rw_<id>-sources.md.
"""
import json, math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lowpoly import Model

MATS = {  # linear base colour, roughness, metallic
    "RedBrick":  ((0.330, 0.085, 0.040), .95, 0),
    "BrickDull": ((0.250, 0.095, 0.065), .95, 0),
    "Plinth":    ((0.030, 0.034, 0.042), .9, 0),
    "Slate":     ((0.085, 0.090, 0.100), .9, 0),
    "BrownTile": ((0.130, 0.110, 0.095), .95, 0),
    "Ridge":     ((0.330, 0.110, 0.060), .9, 0),
    "White":     ((0.780, 0.780, 0.760), .7, 0),
    "Stone":     ((0.560, 0.530, 0.460), .9, 0),
    "Glass":     ((0.075, 0.100, 0.125), .25, 0),
    "Black":     ((0.012, 0.012, 0.013), .6, 0),
    "DoorPurple": ((0.075, 0.045, 0.080), .6, 0),
    "DoorBlue":  ((0.200, 0.330, 0.370), .6, 0),
    "DoorGreen": ((0.012, 0.035, 0.028), .6, 0),
}

R29142 = [[0.295384, 51.627148], [0.295465, 51.62726], [0.295031, 51.62738], [0.294968, 51.627293],
          [0.295004, 51.627283], [0.294986, 51.627258]]


def bungalow_ring():
    """20 x 10.4 m rectangle: centred between the published points of 12 and 14, parallel to plot 877."""
    lon0, lat0 = 0.295565, 51.626935
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    a = Vector(((0.295695 - 0.295557) * kx, (51.627216 - 51.627054) * ky)).normalized()
    n = Vector((a.y, -a.x))
    return [[round(lon0 + p.x / kx, 7), round(lat0 + p.y / ky, 7)]
            for p in (a * i * 10 + n * j * 5.2 for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1)))]


RINGS = {"29142": R29142, "12-14": bungalow_ring()}


def outline(ring):
    lons, lats = [p[0] for p in ring], [p[1] for p in ring]
    lon0, lat0 = (min(lons) + max(lons)) / 2, (min(lats) + max(lats)) / 2
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    return [Vector(((a - lon0) * kx, (b - lat0) * ky)) for a, b in ring], (lat0, lon0)


class B(Model):
    def __init__(self, o, u):
        super().__init__(MATS)
        self.o, self.u, self.n = o, u, Vector((-u.y, u.x))

    def P(self, u, v):
        q = self.o + self.u * u + self.n * v
        return (q.x, q.y)

    def rect4(self, u0, u1, v0, v1):
        return [self.P(u0, v0), self.P(u1, v0), self.P(u1, v1), self.P(u0, v1)]

    def pitched(self, u0, u1, v0, v1, z0, z1, hip0=0, hip1=0, over=.3, end=0, mat="Slate", along="u"):
        """Roof over a rectangle, ridge parallel to u or v, with optional hipped ends."""
        P = self.P if along == "u" else (lambda a, b: self.P(b, a))
        if along == "v":
            u0, u1, v0, v1 = v0, v1, u0, u1
        e0, e1 = (over if hip0 else end), (over if hip1 else end)
        c = [P(u0 - e0, v0 - over), P(u1 + e1, v0 - over), P(u1 + e1, v1 + over), P(u0 - e0, v1 + over)]
        vm = (v0 + v1) / 2
        r0, r1 = P(u0 + hip0 if hip0 else u0 - end, vm), P(u1 - hip1 if hip1 else u1 + end, vm)
        self.solid(mat, [(*p, z0 - .12) for p in c] + [(*p, z0) for p in c] + [(*r0, z1), (*r1, z1)], [
            (0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
            (4, 5, 9, 8), (6, 7, 8, 9), (5, 6, 9), (7, 4, 8)])
        self.bar(r0, z1, r1, z1)
        for hip, r, k in ((hip0, r0, (0, 3)), (hip1, r1, (1, 2))):
            if hip:
                for i in k:
                    self.bar(c[i], z0, r, z1)

    def bar(self, p, zp, q, zq, w=.12, h=.07):
        """Ridge or hip tiles: a slim triangular strip."""
        a = (Vector(q) - Vector(p)).normalized()
        s = Vector((-a.y, a.x)) * w
        ends = [[(x[0] + s.x, x[1] + s.y, z - .05), (x[0] - s.x, x[1] - s.y, z - .05), (x[0], x[1], z + h)]
                for x, z in ((p, zp), (q, zq))]
        self.loft("Ridge", *ends)

    def prune(self):
        used = sorted({f.material_index for f in self.bm.faces})
        for f in self.bm.faces:
            f.material_index = used.index(f.material_index)
        self.mats = {self.names[i]: self.mats[self.names[i]] for i in used}


def proud(w, mat, a, b, z0, z1, d0, d1):
    """Raised panel without its hidden back face."""
    pts = [(a, z0), (b, z0), (b, z1), (a, z1)]
    fs = w.m.loft(mat, [w.p(s, z, d0) for s, z in pts], [w.p(s, z, d1) for s, z in pts])
    w.m.bm.faces.remove(fs[0])


def sash(w, s, ww, z0, z1, sill=True, mid=True):
    """White 2-over-2 sash window."""
    a, b, t, zm = s - ww / 2, s + ww / 2, .09, (z0 + z1) / 2
    w.rect("White", a, b, z0, z1, 0, .05)
    proud(w, "Glass", a + t, b - t, z0 + t, zm - .035, .05, .06)
    proud(w, "Glass", a + t, b - t, zm + .035, z1 - t, .05, .06)
    if mid:
        proud(w, "White", s - .025, s + .025, z0 + t, z1 - t, .05, .075)
    if sill:
        w.rect("Stone", a - .1, b + .1, z0 - .13, z0, 0, .14)


def door(w, s, mat, side=-1, ww=1.35):
    """Door with a glazed side light, in a white frame."""
    a, b = s - ww / 2, s + ww / 2
    w.rect("White", a, b, .12, 2.5, 0, .06)
    g = .32
    d0, d1 = (a + g + .1, b - .08) if side < 0 else (a + .08, b - g - .1)
    g0, g1 = (a + .08, a + g) if side < 0 else (b - g, b - .08)
    proud(w, mat, d0, d1, .15, 2.42, .06, .09)
    proud(w, "Glass", g0, g1, .3, 2.42, .06, .075)
    w.rect("Stone", a - .15, b + .15, 0, .12, 0, .8)


def roundel(w, s, z, r=.42):
    w.poly("White", w.m.ngon(8, r, s, z, math.pi / 8), .05, .09)
    w.poly("Glass", w.m.ngon(8, r - .1, s, z, math.pi / 8), .09, .1)


def block_1_11():
    pts, anchor = outline(R29142)
    a, b, c, d, e, f = pts
    m = B(f, (a - f).normalized())
    loc = lambda p: ((p - f).dot(m.u), (p - f).dot(m.n))
    L, W = (loc(a)[0] + loc(b)[0]) / 2, (loc(b)[1] + loc(c)[1]) / 2
    ww, nv = loc(d)[0], loc(d)[1]                    # west annexe: out to ww (<0), from nv northwards
    print("block", round(L, 2), "x", round(W, 2), "annexe", round(ww, 2), round(nv, 2))
    s0, n0, mid, ev, top = .55, W - .55, W / 2, 6.2, 8.55
    m.prism("RedBrick", m.rect4(0, L, s0, n0), 0, ev)
    m.pitched(0, L, s0, mid, ev + .02, top)
    m.pitched(0, L, mid, n0, ev + .02, top)
    east, west = m.wall(m.P(L, s0), m.P(L, n0)), m.wall(m.P(0, n0), m.P(0, s0))
    g = (n0 - s0) / 2
    for w in (east, west):
        for k in (0, 1):
            w.poly("RedBrick", [(k * g, ev - .1), (k * g + g, ev - .1), (k * g + g / 2, top - .1)], 0, .05)
            roundel(w, k * g + g / 2, 6.75)
    for k in (0, 1):                                  # east end, two gables of windows
        for x in (.24, .76) if k == 0 else (.2, .52, .8):
            sw = .7 if (k == 1 and x == .2) else 1.05
            sash(east, k * g + g * x, sw, 3.75, 5.3, mid=sw > .8)
            sash(east, k * g + g * x, sw, .85, 2.5, mid=sw > .8)
    # long fronts: (left edge, right edge) seen from outside; bays between flat brick piers
    for side in ("S", "N"):
        w = m.wall(m.P(0, s0), m.P(L, s0)) if side == "S" else m.wall(m.P(L, n0), m.P(0, n0))
        w.rect("Plinth", 0, L, 0, .4, 0, .06)
        proj = (22.6, 26.2) if side == "S" else (L - 26.2, L - 22.6)   # gabled bay near the east end
        x0, x1 = (3.6, proj[0]) if side == "S" else (proj[1], L)
        n = 6
        p = (x1 - x0) / n
        for i in range(n + 1):
            if (side == "S" and i == n) or (side == "N" and i == 0):
                continue
            s = min(x0 + i * p, L - .3)
            w.rect("BrickDull", s - .3, s + .3, .4, ev - .42, 0, .11)
        w.rect("BrickDull", x0, x1, ev - .42, ev - .12, 0, .11)          # corbelled head of the bays
        doors = {3: "DoorPurple", 5: "DoorBlue"} if side == "S" else {0: "DoorGreen", 2: "Black"}
        for i in range(n):
            s = x0 + (i + .5) * p
            small = side == "S" and i == 0
            sash(w, s, .75 if small else 1.15, 3.75, 5.2, mid=not small)
            if i in doors:
                door(w, s, doors[i])
            else:
                sash(w, s, .75 if small else 1.15, .8, 2.5, mid=not small)
        # end bay beyond the projecting gable
        s = (proj[1] + L) / 2 if side == "S" else proj[0] / 2
        sash(w, s, 1.5 if side == "S" else 1.1, 3.75, 5.2)
        sash(w, s, 1.5 if side == "S" else 1.1, .8, 2.5)
        for s in (proj[0] - .1, proj[1] + .1, x0 + 2 * p):               # downpipes
            w.rect("Black", s - .05, s + .05, .3, ev - .1, .11, .2)
        # projecting gabled bay, out to the plot outline
        u0, u1 = 22.6, 26.2
        v0, v1 = (0, s0 + 2.6) if side == "S" else (n0 - 2.6, W)
        m.prism("RedBrick", m.rect4(u0, u1, *((0, s0) if side == "S" else (n0, W))), 0, ev)
        gt = ev + 1.6
        m.pitched(u0, u1, v0, v1, ev + .02, gt, along="v", over=.2)
        gw = m.wall(m.P(u0, 0), m.P(u1, 0)) if side == "S" else m.wall(m.P(u1, W), m.P(u0, W))
        gw.poly("RedBrick", [(0, ev - .1), (gw.len, ev - .1), (gw.len / 2, gt - .1)], 0, .05)
        gw.rect("Plinth", 0, gw.len, 0, .4, 0, .06)
        gw.poly("Black", m.ngon(6, .16, gw.len / 2, ev + .45), .05, .08)
        sash(gw, gw.len / 2, 1.2, 3.75, 5.2)
        sash(gw, gw.len / 2, 1.2, .8, 2.5)
    # stair tower at the west end of the south front, with the door of number 1
    t0, t1, v0, v1, th = .55, 3.35, -.45, 2.35, 9.3
    m.prism("RedBrick", m.rect4(t0, t1, v0, v1), 0, th)
    for z, h, k in ((6.75, .22, .12), (th - .28, .28, .14)):
        m.prism("BrickDull", m.rect4(t0 - k, t1 + k, v0 - k, v1 + k), z, z + h)
    q = m.rect4(t0 - .28, t1 + .28, v0 - .28, v1 + .28)
    m.cone("Slate", [(*p, th) for p in q], (*m.P((t0 + t1) / 2, (v0 + v1) / 2), th + 1.0))
    tw = m.wall(m.P(t0, v0), m.P(t1, v0))
    tw.rect("Plinth", 0, tw.len, 0, .4, 0, .05)
    door(tw, tw.len / 2, "DoorBlue", ww=1.25)
    # single-storey annexe across the west end, lean-to roof, and its chimney
    m.prism("RedBrick", m.rect4(ww, 0, nv, W), 0, 2.75)
    lo, hi = m.rect4(ww - .25, 0, nv - .2, W + .2), 4.1
    m.solid("Slate", [(*p, 2.65) for p in lo] + [(*p, 2.78) for p in lo] + [(*m.P(0, nv + 1.6), hi), (*m.P(0, W - 1.6), hi)],
            [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 9, 8, 5), (2, 3, 7, 6), (3, 0, 4, 7),
             (4, 5, 8), (7, 4, 8, 9), (6, 7, 9)])
    aw = m.wall(m.P(ww, W), m.P(ww, nv))
    for x in (.3, .7):
        sash(aw, aw.len * x, 1.0, .95, 2.2)
    m.prism("RedBrick", m.rect4(.1, .8, mid - .45, mid + .45), ev, 9.35)
    m.prism("BrickDull", m.rect4(.02, .88, mid - .53, mid + .53), 9.05, 9.2)
    for k in (-.2, .2):
        m.prism("Ridge", m.ngon(6, .12, *m.P(.45, mid + k)), 9.35, 9.75)
    return m, anchor


def bungalows():
    pts, anchor = outline(RINGS["12-14"])
    sw, se, ne, nw = pts
    m = B(sw, (se - sw).normalized())                 # u along the south front, v northwards to number 12
    U, V = (se - sw).length, (nw - sw).length
    ev, top = 2.6, 5.1
    m.prism("RedBrick", m.rect4(0, U, 0, V), 0, ev)
    m.pitched(0, U, 0, V, ev + .02, top, hip0=5.2, hip1=5.2, over=.45, mat="BrownTile", along="v")
    walls = {"S": m.wall(sw, se), "E": m.wall(se, ne), "N": m.wall(ne, nw), "W": m.wall(nw, sw)}
    for w in walls.values():
        w.rect("BrickDull", 0, w.len, 0, .25, 0, .04)
        w.rect("White", 0, w.len, ev - .22, ev - .1, .3, .47)              # fascia under the eaves
    s = walls["S"]                                    # number 14: door between two windows
    door(s, U * .5, "Black", ww=1.3)
    s.rect("White", U * .5 - .95, U * .5 + .95, 2.52, 2.64, 0, 1.0)
    for k in (-.85, .85):
        s.rect("White", U * .5 + k - .06, U * .5 + k + .06, 0, 2.52, .85, .97)
    sash(s, U * .22, 1.5, .85, 2.15)
    sash(s, U * .79, 1.5, .85, 2.15)
    e = walls["E"]                                    # number 12's door faces the parking court
    door(e, V * .70, "Black", ww=1.3)
    e.rect("White", V * .70 - .95, V * .70 + .95, 2.52, 2.64, 0, .9)
    for x, ww in ((.12, 1.5), (.33, 1.8), (.57, 1.2), (.86, 1.5)):
        sash(e, V * x, ww, .85, 2.15)
    for x, ww in ((.1, 1.2), (.26, 1.5), (.42, 1.2), (.6, 1.2), (.75, 1.5), (.9, 1.2)):
        sash(walls["W"], V * x, ww, .85, 2.15)
    for x in (.25, .75):
        sash(walls["N"], U * x, 1.5, .85, 2.15)
    # roof windows seen on the aerial view: two on the east slope, a pair on the west
    slope = (top - ev) / (U / 2 + .45)
    for side, vs in ((1, (5.2, 8.0)), (-1, (12.6, 13.6))):
        for v in vs:
            q = []
            for d, dv in ((1.5, -.35), (1.5, .35), (2.5, .35), (2.5, -.35)):
                q.append((d - .45, v + dv, ev + .02 + slope * d))
            p = [(*m.P(U - x if side > 0 else x, y), z) for x, y, z in q]
            m.loft("Glass", [(x, y, z - .05) for x, y, z in p], [(x, y, z + .06) for x, y, z in p])
    return m, anchor


META = {
    "29142": dict(plot=29142, numbers=[1, 3, 5, 7, 9, 11], name="1-11 Regent Way"),
    "12-14": dict(plot=None, numbers=[12, 14], name="12-14 Regent Way"),
}
if __name__ == "__main__":
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    manifest, obs = [], []
    for key, fn in (("29142", block_1_11), ("12-14", bungalows)):
        m, anchor = fn()
        m.prune()
        ob = m.finish("rw_" + key, "RW_", anchor)
        for o in bpy.data.objects:
            o.select_set(o is ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(
            filepath=os.path.join(HERE, "rw_%s.glb" % key), export_format="GLB", use_selection=True, export_yup=True,
            export_apply=True, export_cameras=False, export_lights=False, export_animations=False)
        ob.data.calc_loop_triangles()
        e = dict(META[key], file="rw_%s.glb" % key, at=[round(anchor[1], 7), round(anchor[0], 7)], rotation=0,
                 triangles=len(ob.data.loop_triangles), source="streetview", credit=None)
        if e["plot"] is None:
            e["outline"] = RINGS[key] + RINGS[key][:1]
        manifest.append(e)
        obs.append((ob, anchor))
    json.dump(manifest, open(os.path.join(HERE, "manifest.json"), "w"), indent=1)
    lat0, lon0 = obs[0][1]
    for ob, (lat, lon) in obs:                        # street layout, in the .blend only
        ob.location = ((lon - lon0) * 111320 * math.cos(math.radians(lat0)), (lat - lat0) * 110540, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "regentway.blend"))
    # previews: reuse the High Street camera helper without its plot loop
    src = open(os.path.join(HERE, "..", "highstreet", "render_previews.py")).read().split("\nplots = [")[0]
    ns = {"HS_DIR": HERE, "__name__": "previews"}
    exec(compile(src, "render_previews", "exec"), ns)
    for ob, _ in obs:
        for o, _ in obs:
            o.hide_render = o is not ob
        for tag, brg in (("", 185 if "29142" in ob.name else 195), ("-back", 45), ("-west", 300), ("-east", 85)):
            ns["shoot"]([ob], brg, os.path.join(HERE, "previews", ob.name + tag + ".png"), 14)
    for o, _ in obs:
        o.hide_render = False
    ns["shoot"]([o for o, _ in obs], 200, os.path.join(HERE, "previews", "street.png"), 35)
