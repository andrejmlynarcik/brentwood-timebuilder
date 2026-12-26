"""Shared low-poly helpers for the Billericay town places models (tools/blender/billericay-places).

One model per Overture tile plot: origin at the plot centroid on the ground, +X east, +Y north,
metres. Buildings follow the local satellite / Street View references; greenery (parks, meadows,
woods) is scattered deterministically and lakes are drawn from the water rings in the tile files.

Build with build_btp.py (see btp_reg.py for the plot ids), export Y-up and meshopt-compress.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLD = os.path.dirname(HERE)
BHS = os.path.join(BLD, "billericayhs")
for _p in (BLD, BHS):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bmesh
from mathutils import Vector

import lowpoly
from lowpoly import Model
import rf_core as rf
import rw2_core as rw2
import bh_core as bh

G = rf.G
KX, KY = 69200.0, 111250.0
TILES = os.path.normpath(os.path.join(HERE, "..", "..", "..", "public", "data", "tiles"))
MATS = rf.MATS  # updated by rw2_core / bh_core on import
MATS.update({
    # ground
    "Grass": G(.07, .17, .045, .95), "GrassLight": G(.105, .22, .06, .95), "GrassDark": G(.045, .12, .035, .95),
    "Meadow": G(.16, .20, .07, .95), "Rough": G(.12, .16, .06, .95), "Moss": G(.09, .15, .05, .95),
    "Tarmac": G(.055, .06, .065, .92), "TarmacLight": G(.105, .11, .115, .92), "Path": G(.30, .26, .20, .95),
    "Gravel": G(.36, .32, .26, .95), "Soil": G(.10, .065, .04, .95), "Bark": G(.085, .055, .035, .9),
    "Water": G(.025, .075, .095, .14), "WaterLight": G(.05, .14, .17, .16), "Reed": G(.20, .22, .08, .9),
    # planting
    "LeafDark": G(.022, .07, .03, .9), "Leaf": G(.04, .125, .038, .9), "LeafMid": G(.06, .17, .045, .9),
    "LeafLight": G(.105, .23, .06, .9), "LeafOlive": G(.14, .18, .055, .9), "LeafLime": G(.17, .27, .07, .9),
    "LeafCopper": G(.24, .13, .045, .9), "Pine": G(.028, .085, .05, .9), "Hedge": G(.035, .11, .04, .9),
    # lines, sports surfaces
    "Line": G(.80, .80, .76, .8), "LineDark": G(.18, .18, .18, .8), "CourtBlue": G(.05, .16, .32, .85),
    "CourtGreen": G(.10, .32, .16, .85), "CourtRed": G(.46, .14, .07, .85), "CourtGrey": G(.12, .13, .15, .85),
    "Pitch": G(.065, .22, .07, .9), "PitchDark": G(.04, .15, .05, .9), "SandPit": G(.52, .42, .26, .95),
    # brand colours
    "AldiBlue": G(.008, .075, .34, .5), "AldiNavy": G(.004, .035, .14, .5), "AldiOrange": G(.85, .24, .02, .5),
    "AldiYellow": G(.86, .56, .03, .5), "SainsOrange": G(.80, .22, .02, .5), "TescoBlue": G(.008, .14, .52, .5),
    "TescoRed": G(.55, .03, .05, .5), "TescoLight": G(.02, .25, .70, .5), "CoopTeal": G(.02, .36, .40, .5),
    "CoopBlue": G(.02, .12, .42, .5), "PremYellow": G(.86, .60, .025, .5), "PremPurple": G(.17, .04, .33, .5),
    "OneStopBlue": G(.02, .18, .55, .5), "PgymYellow": G(.82, .66, .02, .5), "PgymDark": G(.03, .035, .04, .75),
    # flowers & play
    "FlowerRed": G(.62, .06, .07, .8), "FlowerPink": G(.72, .26, .42, .8), "FlowerYellow": G(.82, .64, .08, .8),
    "FlowerPurple": G(.32, .16, .52, .8), "FlowerWhite": G(.80, .80, .76, .8), "FlowerBlue": G(.16, .30, .68, .8),
    "PlayRed": G(.55, .08, .06, .6), "PlayBlue": G(.05, .22, .50, .6), "PlayYellow": G(.80, .60, .05, .6),
    "PlayGreen": G(.10, .40, .16, .6), "Rubber": G(.30, .13, .10, .9), "RubberGreen": G(.06, .22, .13, .9),
    # roofs / metal
    "RoofLight": G(.55, .57, .58, .5, .25), "RoofBlue": G(.30, .36, .44, .5, .2), "RoofGreen": G(.28, .36, .34, .55, .2),
    "ZincLight": G(.62, .64, .65, .45, .45), "SlateBlue": G(.10, .12, .16, .8), "Charcoal": G(.035, .038, .042, .8),
    "AldiRoof": G(.115, .105, .10, .78), "SainsRoof": G(.72, .74, .75, .5, .25), "CafeRoof": G(.10, .11, .12, .78),
    "Cladding": G(.40, .43, .45, .55, .35), "BlueDoor": G(.02, .17, .50, .55), "CreamWall": G(.74, .69, .58, .88),
    "Pitch3G": G(.035, .155, .055, .92), "PitchLine": G(.82, .84, .80, .8), "HedgeDark": G(.028, .085, .032, .9),
})


# --------------------------------------------------------------------------- small utilities
def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2.0


def perim(poly):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(poly, poly[1:] + poly[:1]))


def centroid(poly):
    a = area(poly)
    if abs(a) < 1e-9:
        return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
    cx = sum((x0 + x1) * (x0 * y1 - x1 * y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1])) / (6 * a)
    cy = sum((y0 + y1) * (x0 * y1 - x1 * y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1])) / (6 * a)
    return cx, cy


def _seg_dist(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / l2))
    return math.hypot(x - (a[0] + dx * t), y - (a[1] + dy * t))


def inpoly(x, y, poly):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def m2ll(x, y, lon, lat):
    return lon + x / KX, lat + y / KY


def rect_pts(cx, cy, w, d, deg=0.0):
    """CCW corners of a w (local X) x d (local Y) rectangle rotated deg CCW about (cx, cy)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    p = lambda x, y: (cx + x * c - y * s, cy + x * s + y * c)
    return [p(-w / 2, -d / 2), p(w / 2, -d / 2), p(w / 2, d / 2), p(-w / 2, d / 2)]


def clip_inset(poly, margin):
    """Polygon offset inwards by margin (negative = outwards) using half-plane clipping."""
    if abs(margin) < 1e-6:
        return [poly]
    if area(poly) < 0:
        poly = poly[::-1]
    planes = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        nx, ny = -dy / L, dx / L
        planes.append(((a[0] + nx * margin, a[1] + ny * margin), (nx, ny)))
    return rf.clip(poly, planes)


class Rng:
    """Tiny deterministic LCG so every build of a plot produces the same scatter."""

    def __init__(self, seed=1):
        self.s = (int(seed) * 2654435761 + 1013904223) & 0xFFFFFFFF or 1

    def r(self):
        self.s = (self.s * 1664525 + 1013904223) & 0xFFFFFFFF
        return self.s / 4294967296.0

    def u(self, a, b):
        return a + (b - a) * self.r()

    def i(self, a, b):
        return a + int(self.r() * (b - a + 1))

    def ch(self, p):
        return self.r() < p

    def pick(self, seq):
        return seq[int(self.r() * len(seq)) % len(seq)]


def _rings(v):
    """Yield coordinate rings from the nested water values in the tile files."""
    if isinstance(v, dict):
        v = v.get("value")
    if not isinstance(v, list) or not v:
        return
    if isinstance(v[0], (int, float)):
        return
    if isinstance(v[0], list) and v[0] and isinstance(v[0][0], (int, float)):
        yield v
        return
    for x in v:
        yield from _rings(x)


_ALL = None


def tiles():
    global _ALL
    if _ALL is None:
        _ALL = {}
        for fn in sorted(os.listdir(TILES)):
            if fn.endswith(".json") and fn != "index.json":
                with open(os.path.join(TILES, fn), encoding="utf8") as f:
                    _ALL[fn[:-5]] = json.load(f)
    return _ALL


def plot_data(pid):
    for tid, d in tiles().items():
        for p in d.get("plots", []):
            if p["id"] == pid:
                return tid, d, p
    raise KeyError("plot %s not found" % pid)


# --------------------------------------------------------------------------- site model
class Site(Model):
    """One plot as a low-poly model, local metres with the plot centroid at (0, 0)."""

    def __init__(self, pid):
        super().__init__(MATS)
        tid, d, pl = plot_data(pid)
        self.pid, self.tid, self.tile, self.pl = pid, tid, d, pl
        self.lon, self.lat = pl["c"]
        self.anchor = (self.lat, self.lon)
        self.name = pl.get("n") or ""
        self.h0 = float(pl.get("h") or 0)
        g = pl["g"]
        if g[0] == g[-1]:
            g = g[:-1]
        q = [((x - self.lon) * KX, (y - self.lat) * KY) for x, y in g]
        self.o = q if area(q) > 0 else q[::-1]
        self.area = abs(area(self.o))

    # ---- geometry helpers
    def bbox(self, pad=0.0, poly=None):
        q = poly or self.o
        xs = [p[0] for p in q]
        ys = [p[1] for p in q]
        return min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad

    def inside(self, x, y, poly=None):
        return inpoly(x, y, poly or self.o)

    def ll(self, lon, lat):
        return (lon - self.lon) * KX, (lat - self.lat) * KY

    def rng(self, salt=0):
        return Rng(self.pid * 31 + salt * 7 + 1)

    def waters(self, minw=1.2, pad=0.0, poly=None, inside=True):
        """Water rings in local metres; minw = minimum mean width (filters field ditches)."""
        out = []
        bx = self.bbox(pad, poly or self.o)
        src = poly or self.o
        for w in self.tile.get("water", []):
            for v in _rings(w):
                q = [self.ll(x, y) for x, y in v]
                if len(q) < 3:
                    continue
                xs = [p[0] for p in q]
                ys = [p[1] for p in q]
                if max(xs) < bx[0] or min(xs) > bx[1] or max(ys) < bx[2] or min(ys) > bx[3]:
                    continue
                A, P = abs(area(q)), perim(q)
                if P < 1e-6 or 2 * A / P < minw:
                    continue
                if inside and not any(inpoly(x, y, src) for x, y in q):
                    continue
                out.append(q)
        return out

    # ---- solids
    def mass(self, mat, poly, z0, z1, roof=None, base=False):
        """Prism with its top face in `roof` material; bottom face dropped unless base."""
        fs = Model.prism(self, mat, poly, z0, z1)
        if roof:
            fs[1].material_index = self.names.index(roof)
        if not base:
            self.bm.faces.remove(fs[0])
        return fs

    def plane(self, mat, poly, z=0.05, drop=0.05, top=None):
        """Flat ground/water surface: triangulated top at z, shallow skirt down to z - drop."""
        if area(poly) < 0:
            poly = poly[::-1]
        fs = Model.prism(self, mat, poly, z - drop, z)
        ti = self.names.index(top or mat)
        fs[1].material_index = ti
        self.bm.faces.remove(fs[0])
        bmesh.ops.triangulate(self.bm, faces=[fs[1]])
        return fs

    def box(self, mat, x0, x1, y0, y1, z0, z1, roof=None):
        return self.mass(mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, roof)

    def obox(self, mat, cx, cy, w, d, deg, z0, z1, roof=None):
        return self.mass(mat, rect_pts(cx, cy, w, d, deg), z0, z1, roof)

    def faces(self, cx, cy, w, d, deg=0.0):
        q = rect_pts(cx, cy, w, d, deg)
        return {
            "S": rf.Front(self, q[0], q[1]), "E": rf.Front(self, q[1], q[2]),
            "N": rf.Front(self, q[2], q[3]), "W": rf.Front(self, q[3], q[0]),
        }

    def face(self, p0, p1):
        return rf.Front(self, p0, p1)

    def front(self, a, b):
        """Facade between outline vertices (indices or points), left to right from outside."""
        return rf.Front(self, self.o[a] if isinstance(a, int) else a, self.o[b] if isinstance(b, int) else b)

    def line(self, x0, y0, x1, y1, w=0.12, z=0.085, mat="Line"):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-3:
            return
        self.obox(mat, (x0 + x1) / 2, (y0 + y1) / 2, L + w * 0.6, w, math.degrees(math.atan2(y1 - y0, x1 - x0)), z - 0.022, z)

    def path(self, pts, w=1.8, mat="Path", z=0.07, drop=0.03):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            if L < 0.05:
                continue
            self.obox(mat, (ax + bx) / 2, (ay + by) / 2, L + w * 0.45, w, math.degrees(math.atan2(by - ay, bx - ax)), z - drop, z)

    def ring_wall(self, mat, poly, d0, d1, z0, z1):
        self.ring(mat, poly, d0, d1, z0, z1)

    def tree(self, x, y, h=8.0, r=2.6, kind="round", col=None, seed=0):
        tree(self, x, y, h, r, kind, col, seed)

    def scatter_safe(self, n, rng, kinds=("round",), h=(6, 10), r=(2.2, 3.4), margin=1.2,
                     region=None, exclude=(), avoid_water=True, seed=0, attempt=40, density_r=None):
        """Scatter n trees inside region, keeping margin from its boundary and avoiding water/excluded polygons."""
        poly = region or self.o
        if len(poly) < 3:
            return []
        bx0, bx1, by0, by1 = self.bbox(0, poly)
        edges = list(zip(poly, poly[1:] + poly[:1]))
        blocks = [q for q in exclude if len(q) >= 3]
        if avoid_water:
            for q in self.waters(minw=0.5, poly=poly):
                if abs(area(q)) > 25:
                    blocks.append(q)
        out, tries = [], 0
        while len(out) < n and tries < n * attempt:
            tries += 1
            x, y = rng.u(bx0, bx1), rng.u(by0, by1)
            if not inpoly(x, y, poly):
                continue
            if margin and any(_seg_dist(x, y, a, b) < margin for a, b in edges):
                continue
            if any(inpoly(x, y, q) for q in blocks):
                continue
            kind = rng.pick(kinds)
            hh = rng.u(h[0], h[1]) * (0.8 if kind == "shrub" else 1.0)
            rr = rng.u(r[0], r[1]) * (0.8 if kind == "shrub" else 1.0)
            self.tree(x, y, hh, rr, kind, tree_colour(rng, kind), seed + tries)
            out.append((x, y, rr))
        return out

    def scatter_rect(self, n, rng, cx, cy, w, d, deg, kinds=("round",), h=(6, 10), r=(2.2, 3.4), seed=0, exclude=()):
        """Scatter n trees inside a rotated rectangle, avoiding excluded polygons."""
        q = rect_pts(cx, cy, w, d, deg)
        blocks = list(exclude) + [wq for wq in self.waters(minw=0.5) if abs(area(wq)) > 25]
        out, tries = [], 0
        while len(out) < n and tries < n * 25:
            tries += 1
            x, y = rng.u(cx - max(w, d) / 2, cx + max(w, d) / 2), rng.u(cy - max(w, d) / 2, cy + max(w, d) / 2)
            if not inpoly(x, y, q) or any(inpoly(x, y, b) for b in blocks):
                continue
            kind = rng.pick(kinds)
            hh = rng.u(h[0], h[1]) * (0.8 if kind == "shrub" else 1.0)
            rr = rng.u(r[0], r[1]) * (0.8 if kind == "shrub" else 1.0)
            self.tree(x, y, hh, rr, kind, tree_colour(rng, kind), seed + tries)
            out.append((x, y, rr))
        return out

    def scatter(self, n, rng, kinds=("round",), h=(6, 10), r=(2.2, 3.4), margin=1.5, avoid=0.0,
                region=None, attempt=40, seed=0):
        """Scatter n trees inside the plot (shrunk by margin) avoiding water and other blockers."""
        poly = region or self.o
        if len(poly) < 3:
            return []
        bx0, bx1, by0, by1 = self.bbox(0, poly)
        edges = list(zip(poly, poly[1:] + poly[:1]))
        waters = []
        if avoid:
            for q in self.waters(minw=0.6, inside=False, poly=poly):
                xs = [p[0] for p in q]; ys = [p[1] for p in q]
                waters.append((min(xs) - avoid, max(xs) + avoid, min(ys) - avoid, max(ys) + avoid))
        out, tries = [], 0
        while len(out) < n and tries < n * attempt:
            tries += 1
            x, y = rng.u(bx0, bx1), rng.u(by0, by1)
            if not inpoly(x, y, poly):
                continue
            if margin and any(_seg_dist(x, y, a, b) < margin for a, b in edges):
                continue
            if any(a <= x <= c and bb <= y <= d for a, c, bb, d in waters):
                continue
            kind = rng.pick(kinds)
            hh = rng.u(h[0], h[1]) * (0.8 if kind == "shrub" else 1.0)
            rr = rng.u(r[0], r[1]) * (0.8 if kind == "shrub" else 1.0)
            col = tree_colour(rng, kind)
            self.tree(x, y, hh, rr, kind, col, seed + tries)
            out.append((x, y, rr))
        return out

    # ---- finish
    def prune(self):
        used = sorted({f.material_index for f in self.bm.faces})
        for f in self.bm.faces:
            f.material_index = used.index(f.material_index)
        names = list(self.names)
        self.mats = {names[i]: self.mats[names[i]] for i in used}
        self.names = list(self.mats)

    def clip(self, poly):
        """Parts of poly inside the plot outline."""
        planes = []
        for a, b in zip(self.o, self.o[1:] + self.o[:1]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            if L > 1e-6:
                planes.append((a, (-dy / L, dx / L)))
        return rf.clip(poly, planes)

    def gable(self, mat, wall, cx, cy, w, d, deg, z0, rise, x_off=0.0, y_off=0.0, ov=0.25):
        """Gable roof block: ridge along local Y (length d), slopes across local X (width w)."""
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

        def W(lx, ly, z):
            lx += x_off
            ly += y_off
            return (cx + lx * c - ly * s, cy + lx * s + ly * c, z)

        prof = [(-w / 2 - ov, z0), (w / 2 + ov, z0), (0.0, z0 + rise)]
        fs = self.loft(mat, [W(px, -d / 2, z) for px, z in prof], [W(px, d / 2, z) for px, z in prof])
        if wall:
            wi = self.names.index(wall)
            fs[0].material_index = wi
            fs[1].material_index = wi
        return fs

    def roof_x(self, cx, cy, w, d, deg, z0, rise, mat="Slate", wall=None, hl=0, hr=0, ov=0.3):
        """Hipped/gabled roof over a w x d box with the ridge along local X (width w)."""
        f = self.faces(cx, cy, w, d, deg)["S"]
        return rw2.roof(f, 0, w, 0, d, z0, z0 + rise, mat, wall or mat, hl, hr, ov, ov, ov)

    def roof_y(self, cx, cy, w, d, deg, z0, rise, mat="Roof", wall=None, hl=0, hr=0, ov=0.3):
        """Hipped/gabled roof over a w x d box with the ridge along local Y (depth d)."""
        f = self.faces(cx, cy, w, d, deg)["W"]
        return rw2.roof(f, 0, d, 0, w, z0, z0 + rise, mat, wall or mat, hl, hr, ov, ov, ov)

    def slope_slab(self, mat, cx, cy, deg, pts, t=0.07):
        """Thin slab on a roof: pts are local (x, y, z) top vertices (convex, anticlockwise from above)."""
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        top = [(cx + x * c - y * s, cy + x * s + y * c, z) for x, y, z in pts]
        bot = [(x, y, z - t) for x, y, z in top]
        n = len(top)
        return self.solid(mat, top + bot, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

    def finish(self, name=None, prefix="BTP_"):
        self.prune()
        return Model.finish(self, name or ("btp_%d" % self.pid), prefix, self.anchor, cleanup=())


# --------------------------------------------------------------------------- planting
LEAF_COLS = ("Leaf", "LeafMid", "LeafMid", "LeafLight", "LeafOlive", "Leaf")


def tree_colour(rng, kind):
    if kind == "conifer":
        return rng.pick(("Pine", "DeepGreen", "LeafDark", "Pine"))
    if kind == "copper":
        return rng.pick(("LeafCopper", "LeafCopper", "LeafOlive"))
    if kind == "birch":
        return rng.pick(("LeafLime", "LeafLight", "LeafLime"))
    if kind == "shrub":
        return rng.pick(("LeafMid", "LeafOlive", "Leaf", "LeafLight", "FlowerPurple", "FlowerYellow"))
    if rng.ch(0.12):
        return rng.pick(("LeafOlive", "LeafLime", "LeafCopper"))
    return rng.pick(LEAF_COLS)


def tree(S, x, y, h=8.0, r=2.6, kind="round", col=None, seed=0):
    """Low-poly tree: 5-sided trunk plus a ringed crown (about 40-60 triangles)."""
    rg = Rng(seed * 7919 + int(abs(x) * 13 + abs(y) * 7) + 17)
    col = col or tree_colour(rg, kind)
    if kind == "shrub":
        n = 6
        ph = rg.u(0, 6.28)
        ring = [(x + r * rg.u(.82, 1.15) * math.cos(ph + i * 2 * math.pi / n), y + r * rg.u(.82, 1.15) * math.sin(ph + i * 2 * math.pi / n)) for i in range(n)]
        z0 = max(0.05, h * 0.18)
        S.loft(col, [(px, py, z0) for px, py in ring], [(x + (px - x) * .86, y + (py - y) * .86, h * .72) for px, py in ring])
        S.cone(col, [(x + (px - x) * .86, y + (py - y) * .86, h * .72) for px, py in ring], (x, y, h + .15))
        return
    tr = 0.14 + h * 0.021
    bark = "Frame" if kind == "birch" else "Bark"
    n = 5
    ph = rg.u(0, 6.28)
    base = [(x + tr * 1.25 * math.cos(ph + i * 2 * math.pi / n), y + tr * 1.25 * math.sin(ph + i * 2 * math.pi / n), 0.0) for i in range(n)]
    if kind == "conifer":
        top = [(x + tr * .8 * math.cos(ph + i * 2 * math.pi / n), y + tr * .8 * math.sin(ph + i * 2 * math.pi / n), h * .42) for i in range(n)]
        S.loft(bark, base, top)
        m = 7
        ph2 = rg.u(0, 6.28)
        ringq = lambda rad, z, j=0.0: [(x + j + rad * rg.u(.85, 1.12) * math.cos(ph2 + i * 2 * math.pi / m), y + rad * rg.u(.85, 1.12) * math.sin(ph2 + i * 2 * math.pi / m), z) for i in range(m)]
        S.cone(col, ringq(r, h * .24), (x, y, h * .72))
        S.cone(col, ringq(r * .62, h * .46), (x, y, h))
        return
    topz = h * (0.46 if kind == "tall" else 0.42)
    top = [(x + tr * .72 * math.cos(ph + i * 2 * math.pi / n), y + tr * .72 * math.sin(ph + i * 2 * math.pi / n), topz) for i in range(n)]
    S.loft(bark, base, top)
    m = 7
    ph2 = rg.u(0, 6.28)
    ox, oy = rg.u(-r * .18, r * .18), rg.u(-r * .18, r * .18)

    def ringq(rad, z, jx=0.0, jy=0.0, var=0.15):
        return [(x + ox + jx + rad * rg.u(1 - var, 1 + var) * math.cos(ph2 + i * 2 * math.pi / m),
                 y + oy + jy + rad * rg.u(1 - var, 1 + var) * math.sin(ph2 + i * 2 * math.pi / m), z) for i in range(m)]

    if kind == "tall":
        A, B, C = ringq(r * .62, h * .16), ringq(r, h * .42), ringq(r * .74, h * .80)
    elif kind == "willow":
        A, B, C = ringq(r * .5, h * .30), ringq(r * 1.12, h * .52), ringq(r * .86, h * .86)
    elif kind == "birch":
        A, B, C = ringq(r * .55, h * .40), ringq(r, h * .60), ringq(r * .6, h * .86)
    else:
        A, B, C = ringq(r * .55, h * .30), ringq(r, h * .55), ringq(r * .66, h * .84)
    verts = A + B + C + [(x + ox * .5, y + oy * .5, h)]
    faces = [tuple(range(m))]
    for ra, rb in ((0, m), (m, 2 * m)):
        for i in range(m):
            j = (i + 1) % m
            faces.append((ra + i, ra + j, rb + j, rb + i))
    for i in range(m):
        j = (i + 1) % m
        faces.append((2 * m + i, 2 * m + j, 3 * m))
    S.solid(col, verts, faces)


def hedge(S, pts, w=1.2, h=1.8, mat="Hedge", seed=0, bumps=True, z0=0.04):
    rg = Rng(seed * 131 + 7)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.1:
            continue
        ang = math.atan2(by - ay, bx - ax)
        hh = h * rg.u(.94, 1.06)
        S.obox(mat, (ax + bx) / 2, (ay + by) / 2, L + w * .35, w, math.degrees(ang), z0, hh)
        if bumps:
            nb = max(1, int(L / 1.9))
            for i in range(nb):
                t = (i + .5) / nb
                px, py = ax + (bx - ax) * t + rg.u(-.1, .1), ay + (by - ay) * t + rg.u(-.1, .1)
                tree(S, px, py, hh + rg.u(.55, .95), w * rg.u(.50, .66), "shrub", col=rg.pick(("Hedge", "LeafMid", "Leaf")), seed=int(abs(px * 5 + py * 3)) + i)


def flowerbed(S, cx, cy, w, d, deg, cols=("FlowerRed", "FlowerPink", "FlowerWhite"), z=0.085, rng=None, edge="Soil", n=None):
    rg = rng or S.rng(3)
    q = rect_pts(cx, cy, w, d, deg)
    S.plane(edge or "Soil", q, z)
    n = n or max(6, int(w * d * 2.2))
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for i in range(n):
        lx, ly = rg.u(-w / 2 + .2, w / 2 - .2), rg.u(-d / 2 + .2, d / 2 - .2)
        px, py = cx + lx * c - ly * s, cy + lx * s + ly * c
        r = rg.u(.16, .34)
        col = rg.pick(cols)
        ring = [(px + r * math.cos(a), py + r * math.sin(a)) for a in (j * 2 * math.pi / 5 + rg.u(0, 1) for j in range(5))]
        S.mass(col, ring, z, z + rg.u(.18, .38), col)


def bench(S, x, y, deg=0.0, mat="Timber", legs="DarkFrame", w=1.7):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    S.obox(mat, x, y, w, .46, deg, .40, .47)
    S.obox(mat, x - s * .21, y + c * .21, w, .07, deg, .52, .88)   # back towards local +Y
    for off in (-w / 2 + .18, w / 2 - .18):
        lx, ly = off, 0.0
        S.obox(legs, x + lx * c - ly * s, y + lx * s + ly * c, .09, .42, deg, .04, .40)


def picnic(S, x, y, deg=0.0, mat="Timber", legs="DarkFrame"):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    S.obox(mat, x, y, 1.6, .8, deg, .72, .78)
    for o in (-.62, .62):
        S.obox(mat, x - s * o, y + c * o, 1.6, .28, deg, .43, .48)
    for o in (-.6, .6):
        for v in (-.36, .36):
            lx, ly = o, v
            px, py = x + lx * c - ly * s, y + lx * s + ly * c
            S.obox(legs, px, py, .1, .1, deg, .04, .72)


def bin_(S, x, y, mat="DarkFrame", h=0.95):
    S.loft(mat, [(x + .2 * math.cos(a), y + .2 * math.sin(a), 0.04) for a in (i * math.pi / 3 for i in range(6))],
           [(x + .22 * math.cos(a), y + .22 * math.sin(a), h) for a in (i * math.pi / 3 for i in range(6))])


def lamp(S, x, y, h=4.2, mat="DarkFrame", head="Lamp"):
    S.loft(mat, [(x + .07 * math.cos(a), y + .07 * math.sin(a), 0.04) for a in (i * math.pi / 2.5 for i in range(5))],
           [(x + .05 * math.cos(a), y + .05 * math.sin(a), h) for a in (i * math.pi / 2.5 for i in range(5))])
    S.box(head, x - .18, x + .18, y - .12, y + .12, h - .02, h + .12)
    S.box(mat, x - .21, x + .21, y - .15, y + .15, h + .12, h + .18)


def fence(S, pts, h=1.05, mat="DarkFrame", post_every=2.4, rails=(.35, .85), z0=0.04, thick=.06):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.05:
            continue
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        for r in rails:
            S.obox(mat, (ax + bx) / 2, (ay + by) / 2, L, thick, ang, z0 + h * r - thick, z0 + h * r + thick)
        n = max(1, int(round(L / post_every)))
        for i in range(n + 1):
            t = i / n
            S.obox(mat, ax + (bx - ax) * t, ay + (by - ay) * t, thick * 2, thick * 2, ang, z0, z0 + h)


def park_bin_lamp(S, pts, every=55, h=4.2, seed=0, rng=None):
    rg = rng or Rng(seed + 5)
    for p in pts:
        lamp(S, p[0], p[1], h)
        if rg.ch(.55):
            bench(S, p[0] + rg.u(-1.8, 1.8), p[1] + rg.u(-1.8, 1.8), rg.u(-90, 90) if rg.ch(.3) else 90)


def car_bays(S, cx, cy, w, d, deg, cols, rows=2, bay=2.5, deep=4.8, aisle=6.0, mat="Line", z=0.085):
    """White parking bay markings in an oriented block w (across bays) x d (along the rows)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def P(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    total = rows * deep + (rows - 1) * aisle
    y0 = -total / 2
    for r in range(rows):
        ya, yb = y0 + r * (deep + aisle), y0 + r * (deep + aisle) + deep
        for side in (0, 1):
            yy = ya if side == 0 else yb
            a, b = P(-w / 2, yy), P(w / 2, yy)
            S.line(a[0], a[1], b[0], b[1], 0.1, z, mat)
        for i in range(cols + 1):
            x = -w / 2 + w * i / cols
            a, b = P(x, ya), P(x, yb)
            S.line(a[0], a[1], b[0], b[1], 0.1, z, mat)
        if cols > 1 and r == 0:
            for i in range(cols):
                x = -w / 2 + w * (i + .5) / cols
                a, b = P(x, ya + deep * .55), P(x, ya + deep * .75)
                S.line(a[0], a[1], b[0], b[1], 0.1, z, mat)


def say(f, s, zmid, h, word, mat="White", d=0.22, w=None):
    """Centred raised lettering on face f."""
    rw2.text(f, s, zmid - h * .48, h, word, mat, d, w)


def face_win(f, s, w, z0, z1, frame="Frame", glass="Glass", v=1, hb=0, sill="Stone", head=None, t=.08, d=.06):
    f.win(s, w, z0, z1, frame=frame, glass=glass, v=v, h=hb, sill=sill, head=head, t=t, d=d)


def sign_band(f, s0, s1, z0, z1, mat, d=.22):
    f.rect(mat, s0, s1, z0, z1, 0, d)


def sign_fit(f, s, zmid, h, word, mat="White", d=.23, w=None):
    """Raised lettering centred on s at zmid."""
    rw2.text(f, s, zmid - h * .36, h, word, mat, d, w)


CAR_COLS = ("White", "Frame", "Grey", "Silver", "Red", "BlueSign", "Navy", "Dark", "SlateGrey")


def car(S, x, y, deg=0.0, col=None, seed=0):
    """Simple parked car, 4.2 x 1.8 m, facing local +Y at deg=0."""
    rg = Rng(seed * 53 + int(abs(x) * 7 + abs(y) * 11) + 3)
    col = col or rg.pick(CAR_COLS if "Silver" in MATS else ("White", "Frame", "Grey", "Red", "BlueSign", "Navy", "Dark"))
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def P(lx, ly):
        return x + lx * c - ly * s, y + lx * s + ly * c

    S.obox(col, x, y, 1.78, 4.2, deg, .28, .94, col)
    bx, by = P(0, -.15)
    S.obox("Glass", bx, by, 1.58, 2.15, deg, .94, 1.40, col)
    rx, ry = P(0, -.15)
    S.obox(col, rx, ry, 1.50, 1.95, deg, 1.40, 1.47, col)
    for lx, ly in ((-.86, 1.32), (.86, 1.32), (-.86, -1.34), (.86, -1.34)):
        wx, wy = P(lx, ly)
        S.obox("Dark", wx, wy, .16, .62, deg, .05, .56)


def park_bays(f, s0, s1, k0, rows=1, deep=4.8, aisle=6.0, bay=2.5, z=.085, mark="Line", mat="Tarmac"):
    """Parking bays in a strip behind Front f: s along the front, k inwards from k0."""
    if mat:
        f.block(mat, s0 - .4, s1 + .4, k0 - 1.2, k0 + rows * (deep + aisle) + .6, .03, z, mat)
    n = max(1, int(round((s1 - s0) / bay)))
    for r in range(rows):
        ka = k0 + r * (deep + aisle)
        kb = ka + deep
        for kk in (ka, kb):
            a, b = f.q(s0, kk), f.q(s1, kk)
            S_line(f.m, a, b, z, mark)
        for i in range(n + 1):
            s = s0 + (s1 - s0) * i / n
            a, b = f.q(s, ka), f.q(s, kb)
            S_line(f.m, a, b, z, mark)
    return n


def S_line(S, a, b, z, mark="Line"):
    S.line(a[0], a[1], b[0], b[1], .1, z, mark)


def word_wrap(f, cx, zmid, h, words, mats, d=.23, gap=0.6, widths=None, ws=None):
    """Several words centred as a row on a facade: words list, mats list (or single)."""
    if isinstance(mats, str):
        mats = [mats] * len(words)
    widths = widths or [None] * len(words)
    ws = ws or [len(w) * h * .58 + gap for w in words]
    total = sum(ws)
    x = cx - total / 2
    for w, m, ww, sw in zip(words, mats, widths, ws):
        sign_fit(f, x + sw / 2, zmid, h, w, m, d, ww)
        x += sw


def render_factory_roof(S, x, y, w=1.4, d=1.0, h=.8, deg=0.0, mat="Grey"):
    S.obox(mat, x, y, w, d, deg, 0, h, mat)


def pyramid(S, mat, x, y, base=3.0, h=1.1, deg=0.0, z=0.0, apex=None, col2=None):
    """Square pyramid roof lantern on top of a roof at z."""
    q = rect_pts(x, y, base, base, deg)
    lo = [(px, py, z) for px, py in q]
    ax, ay = apex if apex else (x, y)
    S.solid(mat, lo + [(ax, ay, z + h)], [(0, 1, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


def plane_poly_clipped(S, mat, poly, z=.03, drop=.03, top=None):
    S.plane(mat, poly, z, drop, top)


def tarmac_patch(S, cx, cy, w, d, deg, mat="Tarmac", z=.035, clipped=False):
    q = rect_pts(cx, cy, w, d, deg)
    for p in (S.clip(q) if clipped else [q]):
        S.plane(mat, p, z)


def sports_pitch(S, cx, cy, w, d, deg, mat="Pitch", line="Line", z=.06, margin=1.6, round_=False):
    """Marked football / 3G pitch, w across (local X), d along (local Y)."""
    S.plane(mat, rect_pts(cx, cy, w, d, deg), z)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def P(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    def L(a, b, wd=.11):
        S.line(a[0], a[1], b[0], b[1], wd, z + .025, line)

    hw, hd = w / 2 - margin, d / 2 - margin
    L(P(-hw, -hd), P(hw, -hd)); L(P(hw, -hd), P(hw, hd)); L(P(hw, hd), P(-hw, hd)); L(P(-hw, hd), P(-hw, -hd))
    L(P(-hw, 0), P(hw, 0))
    # centre circle
    n = 16
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        r = min(w, d) * .12
        L(P(r * math.cos(a0), r * math.sin(a0)), P(r * math.cos(a1), r * math.sin(a1)), .1)
    # penalty boxes and goals at both ends (along local Y)
    bw, bd = min(w * .32, 18.0), min(d * .15, 12.0)
    gw = min(w * .14, 6.5)
    for sg in (-1, 1):
        ya, yb = sg * hd, sg * (hd - bd)
        L(P(-bw / 2, ya), P(-bw / 2, yb)); L(P(bw / 2, ya), P(bw / 2, yb)); L(P(-bw / 2, yb), P(bw / 2, yb))
        ya, yb = sg * hd, sg * (hd - bd * .45)
        L(P(-gw / 2, ya), P(-gw / 2, yb)); L(P(gw / 2, ya), P(gw / 2, yb)); L(P(-gw / 2, yb), P(gw / 2, yb))
        # goal frame
        gx, gy = P(-gw / 2, ya)
        S.obox(line, (P(-gw / 2, ya)[0] + P(-gw / 2, ya + sg * .9)[0]) / 2, (P(-gw / 2, ya)[1] + P(-gw / 2, ya + sg * .9)[1]) / 2, .12, .12, deg, z, z + 2.1, line)
        S.obox(line, (P(gw / 2, ya)[0] + P(gw / 2, ya + sg * .9)[0]) / 2, (P(gw / 2, ya)[1] + P(gw / 2, ya + sg * .9)[1]) / 2, .12, .12, deg, z, z + 2.1, line)
        S.obox(line, P(0, ya + sg * .9)[0], P(0, ya + sg * .9)[1], gw, .1, deg, z + 2.02, z + 2.12, line)
    # spot
    for i in range(6):
        a0, a1 = 2 * math.pi * (i + .5) / 6, 2 * math.pi * (i + 1) / 6
        r = .35
        L(P(r * math.cos(a0), r * math.sin(a0)), P(r * math.cos(a1), r * math.sin(a1)), .09)


def tennis_court(S, cx, cy, w, d, deg, mat="CourtGreen", line="Line", z=.055, col2=None):
    """Tennis court, w across (local X) x d along (local Y), with white markings and net."""
    S.plane(mat, rect_pts(cx, cy, w, d, deg), z)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def P(lx, ly):
        return cx + lx * c - ly * s, cy + lx * s + ly * c

    def L(a, b, wd=.08):
        S.line(a[0], a[1], b[0], b[1], wd, z + .02, line)

    sw, sl = w / 2 - 1.65, d / 2 - 2.2
    for lx in (-sw, sw):
        L(P(lx, -sl), P(lx, sl))
    for ly in (-sl, sl):
        L(P(-sw, ly), P(sw, ly))
    dw = sw * .62
    for lx in (-dw, dw):
        L(P(lx, -sl), P(lx, sl))
    for ly in (-sl * .52, sl * .52):
        L(P(-dw, ly), P(dw, ly))
    L(P(0, -sl * .52), P(0, sl * .52))
    # net
    S.obox("DarkFrame", cx, cy, w - .4, .06, deg, z, z + 1.0, "DarkFrame")
    S.obox("Line", cx, cy, w - .4, .08, deg, z + .95, z + 1.03, "Line")


def play_tower(S, x, y, deg=0.0, col="PlayRed", col2="PlayYellow", seed=0):
    S.plane("Rubber", rect_pts(x, y, 7.0, 6.0, deg), .06)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    # posts
    for lx in (-1.2, 1.2):
        for ly in (-1.0, 1.0):
            px, py = x + lx * c - ly * s, y + lx * s + ly * c
            S.obox("Timber", px, py, .16, .16, deg, .05, 2.5)
    S.obox(col, x, y, 2.8, 2.3, deg, 1.1, 1.25)
    S.obox(col2, x, y, 3.1, 2.6, deg, 2.5, 2.72, col2)
    # slide
    q = [(-1.0, 1.0), (-.4, 1.0), (-.4, 3.4), (-1.0, 3.4)]
    S.poly(col2, [(x + lx * c - ly * s, y + lx * s + ly * c) for lx, ly in q], 2.5, 2.55) if False else None
    S.obox("PlayBlue", x - 1.6 * s * 0 + (-1.8) * c - 2.4 * s, y + (-1.8) * s + 2.4 * c, .9, 3.2, deg, .25, .4, "PlayBlue")
    S.obox("DarkFrame", x + 2.2 * c - 1.6 * s, y + 2.2 * s + 1.6 * c, .12, 2.2, deg, 1.6, 1.72)

