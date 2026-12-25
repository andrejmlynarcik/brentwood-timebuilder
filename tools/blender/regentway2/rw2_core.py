"""House and terrace parts for the Regent Way / Ongar Road plots (used by build_regentway2.py)."""
import bpy
from rf_core import *

MATS.update({
    "PinkWall": G(.66, .36, .33, .85), "Pebble": G(.33, .23, .13, .95), "Ivory": G(.70, .64, .50, .85), "LightGrey": G(.42, .43, .44, .85),
    "Solar": G(.015, .022, .055, .3), "Ridge": G(.36, .10, .05), "BrownRoof": G(.13, .085, .06), "RedTile": G(.27, .085, .045), "Plaster": G(.74, .71, .62, .85),
})
SASH = dict(v=0, h=1)
CASE = dict(v=1, h=0)


def E(b, i):
    """Facade on outline edge i, seen from outside."""
    f = b.front(i, (i + 1) % len(b.o)); f.i = i
    return f


def sk(f, p):
    d = Vector(p) - f.o
    return d.dot(f.a), -d.dot(f.n)


def depth(f, b):
    return max(sk(f, p)[1] for p in b.o)


def roof(f, s0, s1, k0, k1, z0, z1, mat="Slate", wall="Red", hl=0, hr=0, ol=None, orr=None, ov=.3, cap=None):
    """Pitched roof with the ridge along the front; hl / hr hip the left / right end."""
    ol = (ov if hl else .06) if ol is None else ol
    orr = (ov if hr else .06) if orr is None else orr
    a0, a1, half, km = s0 - ol, s1 + orr, (k1 - k0) / 2 + ov, (k0 + k1) / 2
    r0, r1 = a0 + (half if hl else 0), a1 - (half if hr else 0)
    if r1 - r0 < .1: r0 = r1 = (r0 + r1) / 2; r0 -= .04; r1 += .04
    lo = [(*f.q(s, k), z0) for s, k in ((a0, k0 - ov), (a1, k0 - ov), (a1, k1 + ov), (a0, k1 + ov))]
    hi = [(*f.q(s, k), z1) for s, k in ((r0, km - .03), (r1, km - .03), (r1, km + .03), (r0, km + .03))]
    fs = f.m.loft(mat, lo, hi)
    for i, h in ((3, hr), (5, hl)):
        if not h: fs[i].material_index = f.m.names.index(wall)
    if cap: f.block(cap, r0, r1, km - .13, km + .13, z1 - .06, z1 + .09, cap)
    g = Front(f.m, f.q(a0 + .02, k0), f.q(a1 - .02, k0)); g.rect("Frame", 0, g.len, z0 - .16, z0, ov - .04 if ov > .1 else 0, ov + .02)


def cross(f, s0, s1, k0, k1, z0, z1, mat="Slate", wall="Red", ov=.25, trim="Frame", d=.0):
    """Roof with the ridge running back from the facade; gable face at k0 (minus d)."""
    f.gable(s0, s1, k0 - d, k1, z0, z1, mat, wall, ov)
    g = Front(f.m, f.q(s0, k0 - d), f.q(s1, k0 - d)); w = s1 - s0
    r = (z1 - z0) / (w / 2 + ov)
    if trim:
        for x0, x1, e0, e1 in ((-ov, w / 2, z0, z1), (w / 2, w + ov, z1, z0)):
            g.poly(trim, [(x0, e0 - .12), (x1, e1 - .12), (x1, e1 + .1), (x0, e0 + .1)], 0, .16)
    return g


def lean(f, s0, s1, z0, z1, d, mat="Tile", back=0):
    f.m.loft(mat, *[[f.p(s, z, x) for x, z in ((-back, z1), (d, z0), (d, z0 - .12), (-back, z0 - .12))] for s in (s0, s1)])


def door(f, s, mat="Navy", w=1.0, h=2.15, frame="Frame", light=True):
    f.rect(frame, s - w / 2 - .1, s + w / 2 + .1, 0, h + .1, 0, .06)
    f.rect(mat, s - w / 2, s + w / 2, .08, h, 0, .09)
    if light: f.rect("Glass", s - w * .25, s + w * .25, h * .6, h - .2, 0, .11)


def bay(f, s, w, top="hip", fl=((.8, 2.5),), mat="Red", z=None, d=.65, c=.55, rmat="Slate", gab="Frame", frame="Frame", rise=.9, trim="Frame", zb=0):
    """Canted bay; fl are the window bands; top is hip, gable or flat."""
    z = z or fl[-1][1] + .25
    pts = [f.p(s - w / 2, 0, 0)[:2], f.p(s - w / 2 + c, 0, d)[:2], f.p(s + w / 2 - c, 0, d)[:2], f.p(s + w / 2, 0, 0)[:2]]
    f.m.mass(mat, pts, zb, z, rmat)
    for i in range(3):
        g = Front(f.m, pts[i], pts[i + 1]); L = g.len
        for z0, z1 in fl:
            g.rect(frame, .04, L - .04, z0 - .08, z1 + .1, 0, .04)
            n = 2 if i == 1 and L > 1.3 else 1
            for j in range(n):
                g.rect("Glass", .1 + (L - .14) * j / n, (L - .14) * (j + 1) / n + .04, z0, z1, 0, .055)
            g.rect(frame, .06, L - .06, (z0 + z1) / 2 + .1, (z0 + z1) / 2 + .17, 0, .07)
        if trim and len(fl) > 1: g.rect(trim, 0, L, fl[0][1] + .1, fl[0][1] + .28, 0, .05)
    if top == "hip":
        lo = [f.p(s - w / 2 - .15, z, -.3), f.p(s - w / 2 - .15, z, .05), f.p(s - w / 2 + c - .1, z, d + .18), f.p(s + w / 2 - c + .1, z, d + .18), f.p(s + w / 2 + .15, z, .05), f.p(s + w / 2 + .15, z, -.3)]
        f.m.cone(rmat, lo, f.p(s, z + rise, -.3))
    elif top == "gable":
        return cross(f, s - w / 2, s + w / 2, 0, 3.2, z, z + w * .42, rmat, gab, .15, "Frame", d + .02)
    elif top == "flat":
        f.m.loft("Frame", [(*p, z) for p in pts], [(*p, z + .14) for p in pts])


def porch(f, s, kind="slab", mat="Slate", w=1.7, z=2.5, d=.9, arch="Frame"):
    if kind == "slab": f.rect("Frame", s - w / 2, s + w / 2, z, z + .16, 0, d)
    elif kind == "lean": lean(f, s - w / 2, s + w / 2, z, z + .65, d, mat)
    elif kind == "gable":
        f.gable(s - w / 2, s + w / 2, -d, 0, z, z + w * .42, mat, "Frame", .1)
        for x in (s - w / 2 + .08, s + w / 2 - .08): f.rect("Frame", x - .07, x + .07, 0, z, d - .16, d - .02)
    elif kind == "arch":
        f.rect("Dark", s - .62, s + .62, 0, 2.2, 0, .03); f.arch_band(s, .62, 2.2, .5, .28, arch, 0, .08, 6)
        f.poly("Dark", [(s - .62, 2.2), (s + .62, 2.2)] + [(s + .62 * math.cos(math.pi * i / 6), 2.2 + .5 * math.sin(math.pi * i / 6)) for i in range(1, 6)], 0, .03)
        for x in (s - .76, s + .76): f.rect(arch, x - .14, x + .14, 0, 2.2, 0, .08)


def house(b, i, mat="Red", up=None, eaves=5.4, rise=2.9, rmat="Slate", main=None, L="join", R="join", front=(), up_w=(.28, .72), ww=1.05, uz=(3.65, 5.05), style=None,
          head=None, sill="Stone", dr=None, dm="Navy", po="slab", pm=None, gw=(), gz=(.85, 2.25), gww=1.4, bays=(), canopy=None, stacks=(), smat=None, gable=None,
          rear=True, rw=None, plinth=None, sidewin=True):
    """One house on outline edge i. L / R: join, gable or hip. Positions along the front are fractions."""
    f = E(b, i); W, D = f.len, depth(f, b); m = min(main or 8.2, D)
    if D - m < 1.2: m = D
    st = style or SASH
    if up:
        f.mass(mat, None, None, None, m, 2.75); f.mass(up, None, None, None, m, eaves, 2.75)
    else: f.mass(mat, None, None, None, m, eaves)
    w = up or mat
    if gable is None:
        roof(f, 0, W, 0, m, eaves, eaves + rise, rmat, w, L == "hip", R == "hip", 0 if L == "join" else None, 0 if R == "join" else None)
        fr = f
    else:
        fr = cross(f, 0, W, 0, m, eaves, eaves + gable, rmat, w)
    for x in up_w: f.win(W * x, ww, *uz, head=head, sill=sill, **st)
    for x in gw: f.win(W * x, gww, *gz, head=head, sill=sill, **st)
    for x, bw, top, kw in bays: bay(f, W * x, bw, top, rmat=kw.pop("rmat", rmat) if kw else rmat, mat=(kw or {}).pop("mat", mat), **(kw or {}))
    if dr is not None:
        door(f, W * dr, dm)
        if po: porch(f, W * dr, po, pm or rmat)
    if canopy: lean(f, 0 if L == "join" else .05, W if R == "join" else W - .05, 2.65, 3.25, .75, canopy)
    if plinth: f.rect(plinth, 0, W, 0, .45, 0, .05)
    for x, k in stacks: f.stack(min(max(W * x, .42), W - .42), m * k, eaves + rise * .45, eaves + (rise if gable is None else gable) + 1.1, smat or mat if (smat or mat) in ("Red", "Stock", "Brown", "Orange") else "Red", .7, 1.3)
    bk = f.back(0, W, m)
    rw = rw or mat
    if m < D and rear:
        f.mass(rw, None, None, m, None, 2.8, 0, "Roof")
        r1 = W * .55; k1 = min(D, m + 4.5) - .02
        f.block(rw, .05, r1, m, k1, 2.8, 4.7); f.gable(.05, r1, m - 1.5, k1, 4.7, 6.0, rmat, rw, .05)
        f.back(0, W, D).win(W * .3, min(2, W * .4), .3, 2.2, sill=None); f.back(0, W, m).win(W * .22, 1, 3.6, 4.9, **st)
    else:
        for x in (.27, .73): bk.win(W * x, 1.1, 3.6, 4.9, **st)
        bk.win(W * .3, 1.8, .3, 2.2, sill=None); bk.win(W * .75, 1.1, 1.0, 2.2, **st)
    if sidewin:
        for sd, rt in ((R, True), (L, False)):
            if sd != "join": f.side(W if rt else 0, 0, m, rt).win(m * (.6 if rt else .4), .8, 3.7, 4.9, **st)
    return f


def text(f, s, z, h, word, mat="White", d=.22, w=None):
    """Raised lettering centred on s; Blender's built-in font at the lowest curve resolution."""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = word; cu.size = h * 1.4; cu.resolution_u = 1; cu.align_x = "CENTER"
    ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    xs = [v.co.x for v in me.vertices]; k = 1 if not w or max(xs) - min(xs) <= w else w / (max(xs) - min(xs))
    vs = [f.m.bm.verts.new(f.p(s + v.co.x * k, z + v.co.y, d)) for v in me.vertices]; n = Vector((f.n.x, f.n.y, 0))
    for p in me.polygons:
        c = f.m.bm.faces.new([vs[i] for i in p.vertices]); c.normal_update()
        if c.normal.dot(n) < 0: c.normal_flip()
        c.material_index = f.m.names.index(mat)
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu)


def solar(f, s0, s1, k0, k1, z0, z1, ke, kr, t0=.2, t1=.8, back=False):
    """Panels on a roof slope from the eaves (ke) to the ridge (kr)."""
    q = lambda s, t: (*f.q(s, ke + (kr - ke) * t), z0 + (z1 - z0) * t + .06)
    c = [q(s0, t0), q(s1, t0), q(s1, t1), q(s0, t1)]
    f.m.solid("Solar", c + [(x, y, z - .05) for x, y, z in c], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def mews(f, s0, s1, n, eaves=5.2, dmat="Black", po="slab", ww=1.1, gable_at=(), chim=True, d0=.3, mat="Orange", rmat="Slate", ov=.02):
    """Windows, doors and porches of a row of n modern brick houses."""
    u = (s1 - s0) / n
    for j in range(n):
        a = s0 + u * j; m = j % 2
        x = lambda t: a + u * (1 - t if m else t)
        door(f, x(d0 - .08), dmat); porch(f, x(d0 - .08), po, rmat, 1.5)
        f.win(x(.7), min(1.5, u * .3), .8, 2.2, v=1, sill="Stone")
        for t in (.24, .7): f.win(x(t), ww, 3.6, 4.85, v=1, sill="Stone")
        if j in gable_at: cross(f, x(.7) - 1.5, x(.7) + 1.5, 0, 2.6, eaves - .1, eaves + 1.5, rmat, mat, .15, "Frame", ov)
