"""Shared building parts for the Romford plots (used by build_romford.py). Metres, +X east, +Y north."""
import json, math, os
import bmesh
from mathutils import Vector
import lowpoly
from lowpoly import Model

HERE = os.path.dirname(os.path.abspath(__file__))
KX, KY = 69200, 111250                                  # metres per degree in Romford
G = lambda r, g, b, k=.9, m=0: ((r, g, b), k, m)
MATS = {
    "Stock": G(.30, .21, .105), "Brown": G(.17, .10, .062), "Red": G(.27, .075, .042), "Orange": G(.36, .13, .07),
    "Buff": G(.47, .29, .13), "GreyBrick": G(.22, .215, .21), "Tan": G(.50, .34, .15), "Cream": G(.66, .60, .46),
    "White": G(.78, .78, .75, .8), "Stone": G(.56, .52, .44), "Concrete": G(.43, .42, .39), "Grey": G(.30, .31, .32),
    "Dark": G(.05, .055, .062, .7), "Black": G(.013, .013, .015, .6), "Roof": G(.13, .135, .14), "Slate": G(.085, .09, .10),
    "Tile": G(.17, .075, .045), "Clad": G(.50, .52, .53, .6), "OrangeClad": G(.62, .25, .06, .6), "Maroon": G(.115, .03, .032),
    "Glass": G(.075, .10, .125, .25), "BlueGlass": G(.09, .20, .33, .25), "ShopGlass": G(.045, .055, .062, .2),
    "Skylight": G(.33, .52, .52, .3), "Turquoise": G(.10, .42, .42, .6), "GreenPanel": G(.27, .36, .29, .6),
    "Frame": G(.78, .78, .76, .6), "DarkFrame": G(.025, .028, .032, .55), "RedSign": G(.50, .015, .02, .5),
    "Pink": G(.70, .06, .30, .5), "BlueSign": G(.015, .08, .38, .5), "Navy": G(.012, .025, .08, .5), "Purple": G(.13, .035, .26, .5),
    "Green": G(.03, .30, .05, .5), "DeepGreen": G(.02, .10, .06, .5), "Yellow": G(.80, .50, .02, .5), "OrangeSign": G(.75, .17, .02, .5),
    "Crimson": G(.27, .02, .035), "PaleBlue": G(.40, .56, .70, .6), "DarkTile": G(.075, .055, .045),
    "Pot": G(.50, .27, .14), "Mural": G(.55, .20, .22, .8), "MuralGreen": G(.08, .28, .20, .8),
}
PLOTS = {p["id"]: p for p in json.load(open(os.path.join(HERE, "plots.json"), encoding="utf8"))}


def merge(faces):
    """Outer loops of a set of adjoining counter-clockwise vertex loops."""
    nxt, sides = {}, {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]): sides[a, b] = sides.get((a, b), 0) + 1
    for (a, b), n in sides.items():
        for _ in range(n - sides.get((b, a), 0)): nxt.setdefault(a, []).append(b)
    out = []
    while nxt:
        a = next(iter(nxt)); loop, prev, cur = [a], None, a
        while True:
            c = nxt[cur]
            if prev is None or len(c) == 1: n = c[0]
            else:
                r = math.atan2(prev[1] - cur[1], prev[0] - cur[0])
                n = min(c, key=lambda v: (r - math.atan2(v[1] - cur[1], v[0] - cur[0])) % (2 * math.pi))
            c.remove(n)
            if not c: del nxt[cur]
            if n == a: break
            loop.append(n); prev, cur = cur, n
        out.append(loop)
    return out


def clip(poly, planes):
    """Parts of a (possibly concave) polygon on the inner side of every (point, inward normal) line."""
    ar = lambda q: sum(s[0] * t[1] - t[0] * s[1] for s, t in zip(q, q[1:] + q[:1])) / 2
    if ar(poly) < 0: poly = poly[::-1]
    poly = [(round(x, 5), round(y, 5)) for x, y in poly]
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in poly]; bm.verts.index_update()
    bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    fs = [[poly[v.index] for v in f.verts] for f in bm.faces]
    bm.free()
    for p, n in planes:
        def dist(a):
            d = (a[0] - p[0]) * n[0] + (a[1] - p[1]) * n[1]
            return 0 if abs(d) < 1e-3 else d
        def cross(a, b):                       # same answer whichever way the edge runs
            a, b = sorted((a, b)); da, db = dist(a), dist(b); t = da / (da - db)
            return (round(a[0] + (b[0] - a[0]) * t, 5), round(a[1] + (b[1] - a[1]) * t, 5))
        res = []
        for f in fs:
            o = []
            for a, b in zip(f, f[1:] + f[:1]):
                if dist(a) >= 0: o.append(a)
                if dist(a) * dist(b) < 0: o.append(cross(a, b))
            if len(o) > 2 and any(dist(a) > 0 for a in o): res.append(o)
        fs = res
    want, out, got = sum(ar(f) for f in fs), [], 0
    for q in merge(fs):
        got += ar(q)
        while True:                            # drop collinear points and zero-width spikes
            k = [p for i, p in enumerate(q) if abs((p[0] - q[i - 1][0]) * (q[(i + 1) % len(q)][1] - p[1]) - (p[1] - q[i - 1][1]) * (q[(i + 1) % len(q)][0] - p[0])) > 5e-3]
            if len(k) == len(q): break
            q = k
        if len(q) > 2 and ar(q) > .05: out.append(q)
    assert abs(want - got) < .05, ("clip lost area", want, got)
    return out


class B(Model):
    def __init__(self, pid):
        super().__init__(MATS)
        lon, lat = PLOTS[pid]["c"]
        self.anchor = (lat, lon)
        q = [((x - lon) * KX, (y - lat) * KY) for x, y in PLOTS[pid]["g"][:-1]]
        self.o = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]

    def prune(self):
        used = sorted({f.material_index for f in self.bm.faces})
        for f in self.bm.faces:
            f.material_index = used.index(f.material_index)
        self.mats = {self.names[i]: self.mats[self.names[i]] for i in used}

    def mass(self, mat, poly, z0, z1, roof="Roof"):
        fs = self.prism(mat, poly, z0, z1)
        if roof:
            fs[1].material_index = self.names.index(roof)
        self.bm.faces.remove(fs[0])

    def front(self, a, b):
        """Facade line; a and b are outline corner numbers or points, left to right from outside."""
        return Front(self, self.o[a] if isinstance(a, int) else a, self.o[b] if isinstance(b, int) else b)


class Front(lowpoly.Wall):
    """Wall with depth: k is metres inwards from the facade line."""

    def slab(self, mat, pts, d0, d1):
        if getattr(self.m, "lite", 0) and d0 == 0 and d1 <= self.m.lite:   # large plots: thin parts become flat panels
            self.m.solid(mat, [self.p(s, z, d1) for s, z in pts], [tuple(range(len(pts)))], False)
        else: super().slab(mat, pts, d0, d1)

    def q(self, s, k):
        v = self.o + self.a * s - self.n * k
        return (v.x, v.y)

    def cut(self, s0=None, s1=None, k0=None, k1=None, poly=None):
        pl = []
        if s0 is not None: pl.append((self.q(s0, 0), self.a))
        if s1 is not None: pl.append((self.q(s1, 0), -self.a))
        if k0 is not None: pl.append((self.q(0, k0), -self.n))
        if k1 is not None: pl.append((self.q(0, k1), self.n))
        src = poly or getattr(self, "src", None) or self.m.o
        if not isinstance(src[0][0], (tuple, list)): src = [src]
        return [c for p in src for c in clip(p, pl)]

    def mass(self, mat, s0, s1, k0, k1, z1, z0=0, roof="Roof", poly=None):
        """Block that fills the plot outline between the given cuts."""
        for p in self.cut(s0, s1, k0, k1, poly):
            self.m.mass(mat, p, z0, z1, roof)

    def quad(self, s0, s1, k0, k1):
        return [self.q(s0, k0), self.q(s1, k0), self.q(s1, k1), self.q(s0, k1)]

    def block(self, mat, s0, s1, k0, k1, z0, z1, roof="Roof"):
        self.m.mass(mat, self.quad(s0, s1, k0, k1), z0, z1, roof)

    def side(self, s, k0, k1, right=True):
        """Wall on the end of a block, facing right (or left)."""
        return Front(self.m, self.q(s, k0), self.q(s, k1)) if right else Front(self.m, self.q(s, k1), self.q(s, k0))

    def back(self, s0, s1, k):
        return Front(self.m, self.q(s1, k), self.q(s0, k))

    def ridge(self, s0, s1, k0, k1, z0, z1, mat="Tile", wall="Red", over=.3):
        """Pitched roof, ridge along the front."""
        km = (k0 + k1) / 2
        e = [[(*self.q(s, k), z) for k, z in ((k0 - over, z0), (k1 + over, z0), (km, z1))] for s in (s0, s1)]
        for f in self.m.loft(mat, *e)[:2]:
            f.material_index = self.m.names.index(wall)

    def gable(self, s0, s1, k0, k1, z0, z1, mat="Slate", wall="Red", over=0):
        """Pitched roof, gable towards the street."""
        e = [[(*self.q(s, k), z) for s, z in ((s0 - over, z0), (s1 + over, z0), ((s0 + s1) / 2, z1))] for k in (k0, k1)]
        for f in self.m.loft(mat, *e)[:2]:
            f.material_index = self.m.names.index(wall)

    def hip(self, s0, s1, k0, k1, z0, z1, mat="Slate", over=.4, inset=None):
        """Hipped roof; inset < half depth leaves a flat top (mansard)."""
        lo = [(*p, z0) for p in self.quad(s0 - over, s1 + over, k0 - over, k1 + over)]
        d = min(s1 - s0, k1 - k0) / 2 + over - .02
        i = d if inset is None else inset
        hi = [(*p, z1) for p in self.quad(s0 - over + i, s1 + over - i, k0 - over + i, k1 + over - i)]
        self.m.loft(mat, lo, hi)

    def stack(self, s, k, z0, z1, mat="Brown", w=.8, l=1.4):
        self.block(mat, s - w / 2, s + w / 2, k - l / 2, k + l / 2, z0, z1)
        for i in (-.3, .3):
            self.block("Pot", s - .13, s + .13, k + i * l - .13, k + i * l + .13, z1, z1 + .45, "Pot")

    # ---- facade parts
    def win(self, s, w, z0, z1, frame="Frame", glass="Glass", v=1, h=0, sill="Stone", head=None, t=.09):
        a, b = s - w / 2, s + w / 2
        self.rect(frame, a, b, z0, z1, 0, .05)
        self.rect(glass, a + t, b - t, z0 + t, z1 - t, 0, .07)
        for i in range(v):
            c = a + w * (i + 1) / (v + 1)
            self.rect(frame, c - .035, c + .035, z0 + t, z1 - t, 0, .10)
        for i in range(h):
            c = z0 + (z1 - z0) * (i + 1) / (h + 1)
            self.rect(frame, a + t, b - t, c - .035, c + .035, 0, .095)
        if sill: self.rect(sill, a - .1, b + .1, z0 - .13, z0, 0, .16)
        if head: self.rect(head, a - .15, b + .15, z1, z1 + .25, 0, .08)

    def row(self, s0, s1, n, w, z0, z1, **k):
        for i in range(n):
            self.win(s0 + (s1 - s0) * (i + .5) / n, w, z0, z1, **k)

    def strip(self, s0, s1, z0, z1, n, frame="Frame", glass="Glass", d=.10):
        """Ribbon window with n lights."""
        self.rect(glass, s0, s1, z0, z1, 0, .04)
        for i in range(n + 1):
            c = min(max(s0 + (s1 - s0) * i / n, s0 + .05), s1 - .05)
            self.rect(frame, c - .05, c + .05, z0, z1, 0, d)

    def round(self, s, w, z0, z1, frame="Frame", glass="Glass", head=None, seg=6):
        """Round-headed window: z1 is the springing line."""
        def pts(r):
            return [(s - r, z0), (s + r, z0)] + [(s + r * math.cos(math.pi * i / seg), z1 + r * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
        if head: self.arch_band(s, w / 2, z1, w / 2, .28, head, 0, .05, seg)
        self.poly(frame, pts(w / 2), 0, .05)
        self.poly(glass, pts(w / 2 - .1), 0, .07)
        self.rect(frame, s - .035, s + .035, z0, z1 + w / 2 - .1, 0, .10)
        self.rect(frame, s - w / 2, s + w / 2, z1 - .04, z1 + .04, 0, .10)

    def shop(self, s0, s1, sign, frame="DarkFrame", z=2.9, top=3.6, n=3, door=.5, pil=None, stall=.4, d=.2, awn=None):
        self.rect("ShopGlass", s0, s1, 0, z, 0, .04)
        if pil:
            for c in (s0, s1 - .3): self.rect(pil, c, c + .3, 0, top, 0, d + .06)
        c = s0 + (s1 - s0) * door
        if stall:
            for a, b in ((s0, c - .55), (c + .55, s1)):
                if b - a > .2: self.rect(frame, a, b, 0, stall, 0, .12)
        for x in (c - .55, c + .55): self.rect(frame, x - .05, x + .05, 0, z, 0, .12)
        for i in range(n + 1):
            x = min(max(s0 + (s1 - s0) * i / n, s0 + .05), s1 - .05)
            if abs(x - c) > .75: self.rect(frame, x - .05, x + .05, stall, z, 0, .11)
        self.rect(sign, s0, s1, z, top, 0, d)
        if awn: self.awning(s0 + .1, s1 - .1, awn, z)

    def awning(self, s0, s1, mat, z=2.95, out=1.2, drop=.4):
        prof = ((.15, z), (out, z - drop), (out, z - drop - .18), (.15, z - .1))
        self.m.loft(mat, *[[self.p(s, h, d) for d, h in prof] for s in (s0, s1)])

    def cope(self, s0, s1, z, mat="Stone", h=.25, d=.15):
        self.rect(mat, s0, s1, z - h, z + .04, 0, d)

    def balcony(self, s0, s1, z, out=1.4, mat="Dark", rail="Skylight"):
        self.rect(mat, s0, s1, z - .2, z, 0, out)
        self.rect(rail, s0, s1, z, z + 1.05, out - .06, out)
        for c in (s0, s1 - .06): self.rect(rail, c, c + .06, z, z + 1.05, 0, out - .06)

    def tri(self, mat, s0, s1, z0, z1, d=.08):
        self.poly(mat, [(s0, z0), (s1, z0), ((s0 + s1) / 2, z1)], 0, d)

    def unit(self, s0, s1, mat, h, k=10, n=2, w=1.2, fl=((4.4, 6.1),), sign=None, cope="Stone", roof="Roof", awn=None, sn=3,
             pil=None, door=.5, frame2="DarkFrame", z0=0, m0=.3, **win):
        """One building of a row: mass, upper windows, shopfront and coping."""
        e0, e1 = (None if s0 <= .01 else s0), (None if s1 >= self.len - .01 else s1)
        self.mass(mat, e0, e1, None, k, h, z0, roof)
        self.dress(s0, s1, h, n, w, fl, sign, cope, awn, sn, pil, door, frame2, m0, **win)

    def dress(self, s0, s1, h, n=2, w=1.2, fl=(), sign=None, cope="Stone", awn=None, sn=3, pil=None, door=.5,
              frame2="DarkFrame", m0=.3, **win):
        win["h"] = win.pop("bars", 0)
        for a, b in fl: self.row(s0 + m0, s1 - m0, n, w, a, b, **win)
        if sign: self.shop(s0 + .1, s1 - .1, sign, frame2, n=sn, awn=awn, pil=pil, door=door)
        if cope: self.cope(s0, s1, h, cope)

    def over(self, mat, s0, s1, h, base, k=10):
        """Storeys on top of a base block, with the base wall recoloured to match."""
        if h > base: self.mass(mat, s0, s1, 0, k, h, base)
        self.rect(mat, s0, s1, 0, min(h, base) + (.02 if h > base else .3), 0, .08)

    def out(self, d=.08):
        f = Front(self.m, self.p(0, 0, d)[:2], self.p(self.len, 0, d)[:2])
        return f


def band(b, ids, k, poly=None):
    """Strip of depth k behind consecutive outline edges -> ([Front with .src], remaining polygon)."""
    o, m = b.o, len(b.o)
    pt = lambda i: Vector(o[i % m])
    fr = [b.front(i, j) for i, j in zip(ids, ids[1:])]
    ls = [(f.o - f.n * k, f.a) for f in fr]
    ls = [(pt(ids[0]), pt(ids[0] - 1) - pt(ids[0]))] + ls + [(pt(ids[-1]), pt(ids[-1] + 1) - pt(ids[-1]))]
    inn = []
    for (p, u), (q, v) in zip(ls, ls[1:]):
        d = u.x * v.y - u.y * v.x
        t = ((q - p).x * v.y - (q - p).y * v.x) / d
        r = p + u * t
        inn.append((r.x, r.y))
    for i, f in enumerate(fr):
        f.src = [[o[ids[i]], o[ids[i + 1]], inn[i + 1], inn[i]]]
    rest, i = list(inn), (ids[-1] + 1) % m
    while i != ids[0]:
        rest.append(o[i]); i = (i + 1) % m
    ar = lambda q: sum(s[0] * t[1] - t[0] * s[1] for s, t in zip(q, q[1:] + q[:1])) / 2
    tot = ar(rest) + sum(ar(f.src[0]) for f in fr)
    assert abs(tot - ar(o)) < 1 and all(ar(f.src[0]) > 0 for f in fr), ("band does not fit", ids, k, tot, ar(o))
    return fr, rest
