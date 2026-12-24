"""Low-poly models of 22 plots on Brentwood High Street, one mesh per plot.

Run inside Blender (Text Editor, or ``blender --background --python build_highstreet.py``).
Set ONLY to a list of plot ids to rebuild just those. Each plot is built on its outline in
plots.json, in metres, +X east, +Y north, +Z up, with the origin at the centre of the
outline's bounding box at ground level. Exports hs_<plot>.glb and highstreet.blend.
What is known and what is guessed is written per plot in hs_<plot>-sources.md.
"""
import importlib
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = globals().get("HS_DIR") or os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import lowpoly

importlib.reload(lowpoly)
from lowpoly import Model

ONLY = globals().get("ONLY")
STREET = (51.6204, 0.3005)  # lat, lon of the scene origin in the .blend

MATS = {  # linear base colour, roughness, metallic
    "Stock":     ((0.200, 0.145, 0.082), .95, 0),   # yellow-brown London stock brick
    "StockDark": ((0.120, 0.088, 0.055), .95, 0),
    "RedTrim":   ((0.300, 0.075, 0.035), .95, 0),
    "RedBrick":  ((0.215, 0.060, 0.036), .95, 0),
    "OrangeBrick": ((0.330, 0.110, 0.055), .95, 0),
    "Ochre":     ((0.400, 0.215, 0.070), .95, 0),
    "GreyBrick": ((0.330, 0.300, 0.255), .95, 0),
    "DarkBrick": ((0.150, 0.140, 0.130), .95, 0),
    "Cream":     ((0.640, 0.590, 0.500), .9, 0),
    "White":     ((0.780, 0.780, 0.760), .8, 0),
    "Render":    ((0.480, 0.480, 0.480), .9, 0),
    "Stone":     ((0.560, 0.530, 0.460), .9, 0),
    "Panel":     ((0.360, 0.330, 0.300), .6, 0),
    "Terracotta": ((0.440, 0.225, 0.135), .75, 0),
    "Slate":     ((0.085, 0.090, 0.100), .9, 0),
    "Roof":      ((0.130, 0.135, 0.140), .95, 0),
    "Metal":     ((0.300, 0.310, 0.320), .6, 0),
    "Charcoal":  ((0.032, 0.036, 0.042), .7, 0),
    "Black":     ((0.012, 0.012, 0.013), .6, 0),
    "Frame":     ((0.780, 0.780, 0.760), .6, 0),
    "DarkFrame": ((0.025, 0.028, 0.032), .55, 0),
    "Glass":     ((0.075, 0.100, 0.125), .25, 0),
    "Curtain":   ((0.200, 0.230, 0.250), .4, 0),
    "ShopGlass": ((0.045, 0.055, 0.062), .2, 0),
    "Pot":       ((0.500, 0.270, 0.140), .9, 0),
    "Ivy":       ((0.120, 0.190, 0.035), .95, 0),
    "Wood":      ((0.210, 0.090, 0.045), .8, 0),
    "BrightRed": ((0.550, 0.014, 0.012), .5, 0),
    "Crimson":   ((0.330, 0.018, 0.030), .5, 0),
    "Purple":    ((0.120, 0.025, 0.120), .5, 0),
    "Lilac":     ((0.330, 0.210, 0.440), .5, 0),
    "Navy":      ((0.010, 0.030, 0.065), .5, 0),
    "Blue":      ((0.010, 0.060, 0.220), .5, 0),
    "Green":     ((0.020, 0.260, 0.050), .5, 0),
    "DeepGreen": ((0.045, 0.070, 0.068), .6, 0),
    "Yellow":    ((0.800, 0.520, 0.020), .5, 0),
    "Gold":      ((0.560, 0.330, 0.100), .5, 0),
    "Sage":      ((0.360, 0.410, 0.350), .8, 0),
    "Silver":    ((0.420, 0.430, 0.440), .5, 0),
}

PLOTS = {p[0]: p for p in json.load(open(os.path.join(HERE, "plots.json")))}
BUILD, INFO = {}, {}


def outline(pid):
    """Local anticlockwise outline in metres and the anchor (lat, lon)."""
    ring = PLOTS[pid][4][:-1]
    lons, lats = [p[0] for p in ring], [p[1] for p in ring]
    lon0, lat0 = (min(lons) + max(lons)) / 2, (min(lats) + max(lats)) / 2
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    pts = [((a - lon0) * kx, (b - lat0) * ky) for a, b in ring]
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return (pts if area > 0 else pts[::-1]), (lat0, lon0)


class B(Model):
    """Model plus the building parts that repeat along the street."""

    def __init__(self, pid):
        super().__init__(MATS)
        self.pts, self.anchor = outline(pid)

    def v(self, x, y):
        """Outline corner nearest to an approximate position."""
        return min(self.pts, key=lambda p: math.hypot(p[0] - x, p[1] - y))

    def prune(self):
        used = sorted({f.material_index for f in self.bm.faces})
        for f in self.bm.faces:
            f.material_index = used.index(f.material_index)
        self.mats = {self.names[i]: self.mats[self.names[i]] for i in used}

    # ---- masses
    def flat(self, mat, poly, z0, deck, top, cope="Stone", t=.25):
        """Block with a flat roof behind a parapet."""
        self.prism(mat, poly, z0, deck)
        self.prism("Roof", self.inset(poly, t * .8), deck, deck + .04)
        self.ring(mat, poly, 0, t, deck, top)
        self.ring(cope, poly, -.05, t + .05, top, top + .09)

    def pitched(self, a, b, c, d, z0, z1, hip_l=0, hip_r=0, over=.3, end_l=-.06, end_r=-.06, mat="Slate"):
        """Roof with its ridge parallel to front a-b (back is c-d). hip_* pulls the ridge in."""
        a, b, c, d = (Vector(p) for p in (a, b, c, d))
        ab, dc = (b - a).normalized(), (c - d).normalized()
        ad, bc = (d - a).normalized(), (c - b).normalized()
        drop = .12
        a2, b2 = a - ad * over - ab * end_l, b - bc * over + ab * end_r
        d2, c2 = d + ad * over - dc * end_l, c + bc * over + dc * end_r
        l, r = (a + d) / 2, (b + c) / 2
        u = (r - l).normalized()
        l2, r2 = l + u * (hip_l or -end_l), r - u * (hip_r or -end_r)
        lo = [(*p, z0 - drop) for p in (a2, b2, c2, d2)]
        hi = [(*p, z0) for p in (a2, b2, c2, d2)]
        self.solid(mat, lo + hi + [(*l2, z1), (*r2, z1)], [
            (0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
            (4, 5, 9, 8), (6, 7, 8, 9), (5, 6, 9), (7, 4, 8)])

    def party(self, mat, f, b, z0, z1, t=.16, up=.22):
        """Raised party-wall parapet over a pitched roof, from front f to back b."""
        f, b = Vector(f), Vector(b)
        w = Wall2(self, f, b)
        n = w.len
        w.m.loft(mat, *[[w.p(s, z, k) for s, z in ((0, z0 - .1), (n, z0 - .1), (n, z0 + up), (n / 2, z1 + up), (0, z0 + up))]
                        for k in (-t, t)])

    def stack(self, x, y, along, w, l, z0, z1, pots=4, mat="Stock", band="StockDark"):
        """Chimney stack; ``along`` is a direction vector for its long side."""
        a = Vector(along).normalized()
        n = Vector((-a.y, a.x))
        c = Vector((x, y))

        def q(k):
            return [tuple(c + a * (l / 2 + k) * i + n * (w / 2 + k) * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.prism(mat, q(0), z0, z1)
        self.prism(band, q(.08), z1 - .32, z1 - .1)
        for i in range(pots):
            o = c + a * (l * ((i + .5) / pots - .5))
            self.prism("Pot", self.ngon(6, .13, o.x, o.y), z1, z1 + .42)

    # ---- facade parts
    @staticmethod
    def surround(w, s, ww, z0, z1, mat="RedTrim", hood=None, t=.24):
        a, b = s - ww / 2, s + ww / 2
        w.rect(mat, a - t, a, z0, z1, 0, .06)
        w.rect(mat, b, b + t, z0, z1, 0, .06)
        w.rect(mat, a - t, b + t, z1, z1 + .28, 0, .06)
        if hood:
            w.rect(hood, a - t - .12, b + t + .12, z1 + .28, z1 + .44, 0, .16)

    @staticmethod
    def shop(w, s0, s1, fascia, frame="DarkFrame", z0=2.9, z1=3.6, stall=.45, stall_mat=None, panes=4,
             door=None, door_w=1.0, pil=None, cornice=None, d=.2):
        """Shopfront: glazing, stallriser, mullions, a door at ``door`` (fraction) and a blank fascia."""
        k = .28 if pil else 0
        if pil:
            for s in (s0, s1 - k):
                w.rect(pil, s, s + k, 0, z1 + .05, 0, d + .05)
        a, b = s0 + k, s1 - k
        w.rect("ShopGlass", a, b, 0, z0, 0, .04)
        dr = None
        if door is not None:
            c = a + (b - a) * door
            c = min(max(c, a + door_w / 2), b - door_w / 2)
            dr = (c - door_w / 2, c + door_w / 2)
        for x0, x1 in (((a, dr[0]), (dr[1], b)) if dr else ((a, b),)):
            if x1 - x0 > .1:
                w.rect(stall_mat or frame, x0, x1, 0, stall, 0, .12)
                n = max(1, round(panes * (x1 - x0) / (b - a)))
                for i in range(n + 1):
                    c = min(max(x0 + (x1 - x0) * i / n, a + .04), b - .04)
                    w.rect(frame, c - .04, c + .04, stall, z0, 0, .11)
        w.rect(frame, a, b, 2.3, 2.38, 0, .09)
        if dr:
            w.rect(frame, *dr, 0, .16, 0, .09)
            if door_w > 1.4:
                w.rect(frame, (dr[0] + dr[1]) / 2 - .04, (dr[0] + dr[1]) / 2 + .04, 0, 2.3, 0, .09)
        w.rect(fascia, a if pil else s0, b if pil else s1, z0, z1, 0, d)
        if cornice:
            w.rect(cornice, s0 - .02, s1 + .02, z1, z1 + .12, 0, d + .14)

    @staticmethod
    def awning(w, s0, s1, mat, z=2.95, out=1.1, drop=.45):
        prof = ((.18, z), (out, z - drop), (out, z - drop - .16), (.18, z - .1))
        w.m.loft(mat, [w.p(s0, h, d) for d, h in prof], [w.p(s1, h, d) for d, h in prof])

    @staticmethod
    def ribbon(w, s0, s1, z0, z1, n, frame="Frame", glass="Glass", d=.07, t=.06, rail=None):
        """Horizontal strip of glazing with n lights."""
        w.rect(glass, s0, s1, z0, z1, 0, .03)
        w.rect(frame, s0, s1, z0, z0 + t, 0, d)
        w.rect(frame, s0, s1, z1 - t, z1, 0, d)
        for i in range(n + 1):
            c = min(max(s0 + (s1 - s0) * i / n, s0 + t / 2), s1 - t / 2)
            w.rect(frame, c - t / 2, c + t / 2, z0 + t, z1 - t, 0, d)
        if rail:
            w.rect(frame, s0, s1, rail - t / 2, rail + t / 2, 0, d - .01)

    @staticmethod
    def plain(w, s, ww, z0, z1, frame="Frame", trim="Stone", cols=1, rows=2, glass="Glass", sill=True):
        w.window(s, ww, z0, z1, glass=glass, frame=frame, trim=trim, cols=cols, rows=rows, sill=sill)


def lite(w, s, ww, z0, z1, frame="Frame", trim="Stone"):
    """Two-pane window in 40 triangles, for long repetitive facades."""
    a, b, t = s - ww / 2, s + ww / 2, .08
    zm = (z0 + z1) / 2
    w.rect(frame, a, b, z0, z1, 0, .05)
    w.rect("Glass", a + t, b - t, z0 + t, zm - .03, .05, .06)
    w.rect("Glass", a + t, b - t, zm + .03, z1 - t, .05, .06)
    w.rect(trim, a - .12, b + .12, z0 - .14, z0, 0, .16)


class Wall2(lowpoly.Wall):
    pass


def build(pid):
    def deco(fn):
        BUILD[pid] = fn
        return fn
    return deco


def mix(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def along(p, q, dist):
    return mix(p, q, dist / math.hypot(q[0] - p[0], q[1] - p[1]))


# ==================================================== Victorian terrace, 1-23 High Street
EAVES, RIDGE = 9.7, 11.3


def terrace(m, fl, fr, br, bl, pairs=1, chimneys=((.85, 6),), party=(1, 1), rear=True, win=.95):
    """Three-storey stock-brick unit. fl-fr is the High Street front, seen from outside."""
    quad = [fl, fr, br, bl]
    m.prism("Stock", quad, 0, EAVES)
    m.pitched(*quad, EAVES + .02, RIDGE)
    f, r = m.wall(fl, fr), m.wall(br, bl)
    n = f.len
    # gable triangles under the roof ends
    for a, b in ((fr, br), (bl, fl)):
        w = m.wall(a, b)
        w.poly("Stock", [(0, EAVES - .1), (w.len, EAVES - .1), (w.len / 2, RIDGE - .12)], -.12, .0)
    if party[0]:
        m.party("Stock", mix(fl, fr, .16 / n), mix(bl, br, .16 / n), EAVES, RIDGE)
    if party[1]:
        m.party("Stock", mix(fr, fl, .16 / n), mix(br, bl, .16 / n), EAVES, RIDGE)
    f.rect("RedTrim", 0, n, 9.2, 9.5, 0, .1)                  # brick cornice
    f.rect("RedTrim", 0, n, 9.5, 9.66, 0, .22)
    f.rect("RedTrim", 0, n, 6.86, 7.0, 0, .07)                # string course
    unit = n / pairs
    for k in range(pairs):
        for c in (.27, .73):
            s = unit * (k + c)
            f.window(s, win, 4.55, 6.15, frame="Frame", trim="White", cols=1, rows=2)
            m.surround(f, s, win, 4.55, 6.15, hood="StockDark")
            f.window(s, win, 7.45, 8.75, frame="Frame", trim="White", cols=1, rows=2)
            m.surround(f, s, win, 7.45, 8.75)
    if rear:
        for k in range(pairs):
            for c in (.28, .72):
                for z in (4.7, 7.4):
                    m.plain(r, unit * (k + c), .85, z, z + 1.3, trim="Stone")
        m.plain(r, r.len * .3, .9, 0, 2.1, sill=False, rows=1, frame="DarkFrame")
    d = Vector(bl) - Vector(fl)
    for t, pots in chimneys:
        c = mix(mix(fl, bl, .5), mix(fr, br, .5), t)
        m.stack(*c, d, .75, 1.9, EAVES + .4, 12.6, pots)
    return f


def quad(m, *approx):
    return [m.v(*p) for p in approx]


@build(1592)
def giggling_squid(m):
    fl, fr, j = quad(m, (.2, -6.4), (5.9, -3.9), (-2.5, .3))
    depth = math.dist(fl, j)
    br = along(fr, m.v(2.4, 5), depth)
    f = terrace(m, fl, fr, br, j, chimneys=((.45, 6),))
    m.shop(f, .1, f.len - .1, "Cream", "White", door=.62, panes=5, pil="Cream", cornice="Cream")
    m.awning(f, .4, f.len - .4, "Sage")
    rear = [br] + [p for p in (m.v(2.4, 5), m.v(1.8, 6.4), m.v(-3, 4.5), m.v(-2.5, 3.2), m.v(-5.9, 1.8), m.v(-4.8, -.4))] + [j]
    m.flat("Stock", rear, 0, 4.3, 4.7)
    w = m.wall(m.v(1.8, 6.4), m.v(-3, 4.5))
    m.plain(w, w.len * .3, .95, 0, 2.1, sill=False, rows=1, frame="DarkFrame")
    m.plain(w, w.len * .7, 1.0, 1.1, 2.3)
    w.rect("Crimson", 1.2, 3.6, 3.1, 4.1, 0, .08)


@build(861)
def saffron(m):
    q = quad(m, (-.9, -5.5), (4.5, -3.2), (.9, 5.5), (-4.5, 3.4))
    f = terrace(m, *q, chimneys=((.12, 6),))
    m.shop(f, .05, f.len - .05, "Purple", "Charcoal", door=.75, door_w=1.5, panes=3, cornice="Purple")


@build(862)
def rossi(m):
    q = quad(m, (-.9, -5.5), (4.5, -3.4), (.7, 5.5), (-4.5, 3.3))
    f = terrace(m, *q, chimneys=((.86, 6),))
    m.shop(f, .05, f.len - .05, "Crimson", "Silver", door=.45, door_w=1.5, panes=3, stall=.2, pil="Charcoal")
    f.rect("Black", .33, f.len - .33, 2.72, 2.9, 0, .24)


@build(1304)
def beauty_bar(m):
    q = quad(m, (-.4, -5.4), (4.2, -3.5), (.7, 5.4), (-4.2, 3.4))
    f = terrace(m, *q, chimneys=((.12, 4),))
    m.shop(f, .05, f.len - .05, "Silver", "DarkFrame", panes=2, stall=.4, pil="Charcoal")
    f.rect("White", .35, 1.65, 0, 2.9, 0, .15)                # closed white shutter
    f.rect("DeepGreen", 1.7, f.len - .33, .4, 1.45, 0, .06)   # obscured lower glass


@build(863)
def dogs_trust(m):
    q = quad(m, (-.8, -5.5), (4.4, -3.4), (.8, 5.5), (-4.4, 3.5))
    f = terrace(m, *q, chimneys=((.5, 6),))
    m.shop(f, .05, f.len - .05, "DeepGreen", "DeepGreen", door=.88, panes=3, pil="DeepGreen", cornice="DeepGreen", z1=3.7)
    f.rect("Yellow", f.len * .3, f.len * .7, 3.0, 3.55, .2, .25)


@build(1306)
def mini_market(m):
    q = quad(m, (-.3, -5.5), (4.5, -3.3), (.2, 5.5), (-4.5, 3.2))
    f = terrace(m, *q, chimneys=((.55, 6),))
    m.shop(f, .05, f.len - .05, "Sage", "Frame", door=.5, door_w=1.3, panes=4, stall=.65, stall_mat="RedBrick", pil="Blue", cornice="Silver", z0=3.0)
    m.awning(f, .35, f.len - .35, "Silver", z=3.0, out=.7, drop=.2)


@build(1307)
def pizza_express(m):
    fl, fr, bl = quad(m, (-.3, -6.7), (4.7, -4.1), (-4.5, 2))
    br = along(fr, m.v(-1.4, 6.7), math.dist(fl, bl))
    f = terrace(m, fl, fr, br, bl, chimneys=((.1, 4),))
    m.shop(f, .05, f.len - .05, "Black", "DarkFrame", door=.18, panes=4, stall=.25, pil="Black", cornice="Gold")
    rear = [br, m.v(-1.4, 6.7), m.v(-4.7, 4.6), m.v(-3.1, 2.5), bl]
    m.prism("Stock", rear, 0, 3.2)                             # too sharp a corner for a mitred parapet
    m.prism("Roof", rear, 3.2, 3.32)
    w = m.wall(rear[1], rear[2])
    m.plain(w, w.len * .7, .9, 1.1, 2.3, rows=1)
    w.rect("DarkFrame", .5, 1.4, 0, 2.1, 0, .06)


@build(1588)
def navateet(m):
    a, b, c, d, e, g = quad(m, (-.1, -15.1), (-3.7, -6.2), (-10.2, 9.9), (-1.6, 15.1), (6, -1.9), (10.2, -10.6))
    f = terrace(m, a, g, e, b, pairs=2, chimneys=((.5, 6), (.95, 4)))
    n = f.len
    m.shop(f, .05, n - .05, "Navy", "Navy", door=.42, door_w=1.6, panes=6, stall=.5, pil="Navy", cornice="RedTrim")
    for s0, s1 in ((.5, n * .33), (n * .52, n - .5)):
        f.rect("Gold", s0, s1, .4, .45, .12, .15)
    # link, then the four-storey block on Ongar Place
    b2, e2 = along(b, c, math.dist(b, c) - 10.5), along(e, d, math.dist(e, d) - 10.5)
    m.flat("Stock", [b, e, e2, b2], 0, 4.4, 4.8)
    m.flat("Cream", [b2, e2, d, c], 0, 12.1, 12.6)
    w = m.wall(d, c)
    n = w.len
    for z in (3.0, 6.4, 9.2):
        w.rect("White", 0, n, z - .12, z + .12, 0, .06)
    w.rect("White", n * .47, n * .47 + .3, 0, 12.1, 0, .07)
    m.ribbon(w, .3, n * .45, 3.3, 4.2, 4, "Silver")
    m.ribbon(w, n * .52, n - .3, 3.3, 4.2, 5, "Silver")
    for z in (6.75, 9.5):
        for s in (.16, .36):
            lite(w, n * s, 1.0, z + .6, z + 1.9, frame="DarkFrame", trim="DarkFrame")
        m.ribbon(w, n * .62, n - .5, z, z + 2.1, 4, "DarkFrame")
        w.rect("Metal", n * .6, n - .35, z - .12, z, 0, .55)
        w.rect("Curtain", n * .6, n - .35, z, z + .95, .5, .54)
    w.rect("Navy", n * .66, n - .3, 2.0, 2.85, 0, .12)
    w.rect("DeepGreen", n * .72, n - .6, 0, 2.0, 0, .06)
    w.rect("Black", n * .52, n * .64, .3, 1.9, 0, .06)
    w.rect("Black", n * .08, n * .24, 0, 2.1, 0, .06)
    for p, q in ((e2, d), (c, b2)):
        w = m.wall(p, q)
        for z in (7.3, 10.0):
            lite(w, w.len * .5, 1.1, z, z + 1.3, frame="DarkFrame", trim="DarkFrame")


@build(1305)
def cut_n_shave(m):
    wq, s, e, nq = quad(m, (-4.6, 2.4), (.1, -6), (4.6, -2.8), (-.3, 6))
    ev, top = 9.9, 12.1
    m.prism("Stock", [s, e, nq, wq], 0, ev)
    m.pitched(e, nq, wq, s, ev + .02, top, hip_l=2.9, hip_r=2.9, over=.35, end_l=.35, end_r=-.06)
    f, g, b = m.wall(s, e), m.wall(e, nq), m.wall(nq, wq)
    for w in (f, g, b):
        w.rect("RedTrim", 0, w.len, 9.2, 9.55, 0, .1)
        w.rect("RedTrim", 0, w.len, 9.55, 9.8, 0, .24)
        w.rect("RedTrim", 0, w.len, 6.95, 7.09, 0, .07)
    spots = [(f, f.len * c, .82) for c in (.42, .8)] + [(g, g.len * c, .95) for c in (.27, .8)]
    for w, c, ww in spots:
        w.window(c, ww, 4.6, 6.25, frame="Frame", trim="White", cols=2, rows=2)
        m.surround(w, c, ww, 4.6, 6.25, hood="StockDark")
        w.window(c, ww, 7.5, 8.8, frame="Frame", trim="White", cols=2, rows=2)
        m.surround(w, c, ww, 7.5, 8.8)
    c = g.len * .8                                             # ground-floor sash on Ongar Road
    g.window(c, .95, 1.0, 2.9, frame="Frame", trim="White", cols=2, rows=2)
    m.surround(g, c, .95, 1.0, 2.9, hood="StockDark")
    m.shop(f, 0, f.len, "Black", "White", z0=2.8, z1=3.75, door=.9, door_w=.95, panes=3, stall=.5, cornice="Charcoal")
    m.shop(g, 0, g.len * .62, "Black", "White", z0=2.8, z1=3.75, panes=3, stall=.5, cornice="Charcoal")
    g.rect("White", g.len * .62, g.len * .62 + .35, 0, 4.0, 0, .32)
    m.plain(b, b.len * .35, .85, 7.4, 8.8, trim="White")
    m.plain(b, b.len * .35, .85, 4.7, 6.2, trim="White")
    f.rect("Blue", f.len - .5, f.len - .3, 4.0, 4.75, .1, .3)  # barber's pole
    f.rect("BrightRed", f.len - .5, f.len - .3, 4.25, 4.5, .09, .31)
    d = Vector(e) - Vector(s)
    ctr = mix(mix(s, wq, .5), mix(e, nq, .5), .18)
    m.stack(*ctr, Vector(wq) - Vector(s), 1.1, 2.3, 10.4, 13.7, 5)
    m.stack(*mix(mix(s, wq, .85), mix(e, nq, .85), .3), d, .7, .9, 10.2, 12.9, 2)


# ==================================================== High Street / Ingrave Road corner block
@build(641)
def corner_block(m):
    a, b, c, d, e, f, g, h = quad(m, (-23, 3.1), (-20.5, -3.4), (-22, -3.9), (-16.4, -18), (-5.5, -13.9), (-6.5, -11.4), (23, -.2), (16, 18))
    lf = math.dist(g, f)
    n1, s1, n2 = along(h, a, 18.4), along(g, f, 18.4), along(h, a, lf)
    q = along(n2, f, math.dist(a, b))
    hi, lo, br = 10.7, 7.4, "RedBrick"
    m.flat(br, [s1, g, h, n1], 0, hi - .4, hi)
    m.flat(br, [f, s1, n1, n2], 0, lo - .3, lo)
    m.flat(br, [q, n2, a, b], 0, hi - .4, hi)
    m.flat(br, [b, c, d, e, f, q], 0, lo - .3, lo)
    # stair tower
    t = [mix(mix(s1, g, x), mix(n1, h, x), y) for x, y in ((.55, .03), (.95, .03), (.95, .24), (.55, .24))]
    m.prism(br, t, hi - .4, hi + 1.7)
    m.ring("Stone", t, -.05, .2, hi + 1.7, hi + 1.78)
    north, east = m.wall(h, a), m.wall(g, h)
    n = north.len
    for w, s0, s1_ in ((north, 0, n), (east, 4.6, east.len)):
        w.rect("Stone", s0 - (.0 if w is north else 0), s1_, 3.85, 4.1, 0, 1.4)  # continuous canopy
    corner = [m.wall(h, a).p(0, 0, 1.4), m.wall(g, h).p(east.len, 0, 1.4)]
    cx = (corner[0][0] + corner[1][0] - h[0], corner[0][1] + corner[1][1] - h[1])
    m.prism("Stone", [h, corner[1][:2], cx, corner[0][:2]], 3.85, 4.1)
    for i in range(6):
        for z in (4.95, 7.95):
            lite(north, 18.4 * (i + .5) / 6, 1.15, z, z + 1.75)
            lite(east, 5.6 + (east.len - 6.0) * (i + .5) / 6, 1.15, z, z + 1.75)
    for i in range(5):
        lite(north, 18.4 + (lf - 18.4) * (i + .5) / 5, 1.1, 4.95, 6.6)
    for i in range(3):
        for z in (4.95, 7.95):
            lite(north, lf + (n - lf) * (i + .5) / 3, 1.1, z, z + 1.7)
    units = [(0, 7.2, "BrightRed"), (7.2, 12.2, "Lilac"), (12.2, 20.6, "Navy"), (20.6, 26.0, "Silver"),
             (26.0, 31.2, "Green"), (32.6, n, "Charcoal")]
    for s0, s1_, col in units:
        m.shop(north, s0 + .12, s1_ - .12, col, "DarkFrame", door=.5, door_w=1.3, panes=4, z0=2.95, z1=3.7, d=.14)
    north.rect("Black", 31.2, 32.6, 0, 3.7, 0, .05)            # passage
    m.shop(east, 9.0, east.len - .12, "BrightRed", "DarkFrame", panes=5, z0=2.95, z1=3.7, d=.14)
    south = m.wall(f, g)
    for i in range(6):
        s = south.len * (i + .5) / 6
        lite(south, s, 1.1, 4.95, 6.5)
        if s > south.len - 18:
            lite(south, s, 1.1, 7.95, 9.5)
    south.rect("DarkFrame", 4, 7, 0, 2.6, 0, .06)
    west = m.wall(d, e)
    for i in range(3):
        lite(west, west.len * (i + .5) / 3, 1.2, 4.9, 6.3)
    west.rect("DarkFrame", 1.5, 4.2, 0, 2.6, 0, .06)


# ==================================================== 1591 / 1589
@build(1591)
def ochre_shop(m):
    m.flat("Ochre", m.pts, 0, 6.3, 6.75, cope="StockDark")
    f = m.wall(m.v(1.8, -10.7), m.v(6.9, -8.2))
    n = f.len
    for c in (.3, .73):
        m.plain(f, n * c, .95, 4.3, 5.75, rows=2)
    m.shop(f, .35, n - .75, "Charcoal", "DarkFrame", door=.82, panes=3, stall=.35, z1=3.65)
    side = m.wall(m.v(6.9, -8.2), m.v(-3.5, 10.7))
    for s in (.35, .6, .85):
        m.plain(side, side.len * s, .9, 4.2, 5.4, rows=1)
    back = m.wall(m.v(-3.5, 10.7), m.v(-6.9, 9))
    m.plain(back, back.len / 2, 1.2, 4.0, 5.2, rows=1)
    back.rect("DarkFrame", .6, 1.6, 0, 2.1, 0, .06)
    # set-back brick upstand seen above the parapet
    a, b, c, d = m.v(1.8, -10.7), m.v(6.9, -8.2), m.v(-3.5, 10.7), m.v(.2, -5)
    p = [mix(mix(a, b, x), mix(d, along(b, c, 6), x), y) for x, y in ((.12, .5), (.9, .5), (.9, 1.0), (.12, 1.0))]
    m.prism("Ochre", p, 6.3, 7.3)
    m.ring("StockDark", p, -.05, .2, 7.3, 7.38)


@build(1589)
def pets_corner(m):
    fl, fr, br, bl = quad(m, (-1.7, -8.9), (8.4, -3.9), (1.3, 8.9), (-8.4, 3.6))
    top, z0, z1 = 10.3, 4.15, 9.15
    r = .55
    il, ir = along(fl, bl, r), along(fr, br, r)
    m.prism("OrangeBrick", [fl, fr, br, bl], 0, z0)
    m.prism("OrangeBrick", [il, ir, br, bl], z0, z1)
    m.flat("OrangeBrick", [fl, fr, br, bl], z1, top - .35, top, cope="Charcoal")
    f, g = m.wall(fl, fr), m.wall(il, ir)
    n = f.len
    for s0, s1 in ((0, .75), (n - .75, n)):                    # piers either side of the recess
        g.rect("OrangeBrick", s0, s1, z0, z1, 0, r)
    f.rect("Charcoal", .75, n - .75, z1 - .12, z1 + .12, -r, .12)
    for i in range(4):
        s = .75 + (n - 1.5) * (i + .5) / 4
        for z in (4.6, 6.95):
            m.plain(g, s, 1.15, z, z + 1.65, frame="Charcoal", trim="Stone")
    m.shop(f, .1, n - 1.75, "Charcoal", "Charcoal", door=.5, door_w=2.0, panes=6, stall=.2, z0=2.95, z1=4.1)
    f.rect("Charcoal", n - 1.75, n - .1, 0, 4.1, 0, .2)
    f.rect("Metal", n - 1.4, n - .45, .05, 2.5, .2, .24)
    b = m.wall(br, bl)
    for i in range(4):
        for z in (4.6, 6.95):
            m.plain(b, b.len * (i + .5) / 4, 1.1, z, z + 1.4, frame="Charcoal", rows=1)
    b.rect("Charcoal", 2, 4.6, 0, 2.6, 0, .06)
    m.prism("Metal", [mix(mix(bl, br, x), mix(fl, fr, x), y) for x, y in ((.3, .25), (.3, .5), (.55, .5), (.55, .25))], top - .35, top + .9)


# ==================================================== 73 and 75 High Street
class Frame:
    """u along a front (left to right), v into the plot."""

    def __init__(self, a, b):
        self.a, self.b = Vector(a), Vector(b)
        self.u = (self.b - self.a).normalized()
        self.n = Vector((-self.u.y, self.u.x))

    def __call__(self, u, v):
        p = self.a + self.u * u + self.n * v
        return (p.x, p.y)


@build(857)
def office_75(m):
    a, b, c, d, e = quad(m, (-3, -21.1), (13.7, -16.1), (2.6, 21.1), (-11.9, 16.9), (-13.7, 15.1))
    F = Frame(a, b)
    W = math.dist(a, b)
    split, back, dep = 10.4, 3.3, 15.0
    al, bl = along(a, e, dep), along(b, c, dep)
    g0, g1 = along(a, e, 2.4), along(b, c, 2.4)
    z1, top = 4.2, 10.7
    m.prism("GreyBrick", [g0, g1, bl, al], 0, z1)
    up = [a, F(split, 0), F(split, back), along(b, c, back), bl, al]
    m.flat("Cream", up, z1, top - .3, top, cope="Charcoal")
    m.prism("Roof", [F(split, 0), b, along(b, c, back), F(split, back)], z1 - .25, z1 + .02)
    m.flat("Stock", [al, bl, c, d, e], 0, 6.9, 7.3)
    f = m.wall(a, b)
    f.rect("Black", 0, W, 3.25, z1 + .1, -.35, .12)
    f.rect("Cream", 0, 3.2, 0, 3.25, -2.4, 0)                  # solid bay on the left
    f.rect("Black", 0, 3.2, 0, .4, 0, .05)
    for s in (5.6, 8.4):
        f.rect("Stone", s - .25, s + .25, 0, 3.25, -.5, 0)
    f.rect("GreyBrick", W - .7, W, 0, z1 + .25, -2.4, .02)
    gr = m.wall(g0, g1)
    m.shop(gr, 8.6, W - .8, "Metal", "Charcoal", panes=4, stall=.3, z0=2.9, z1=3.2, d=.1)
    gr.rect("ShopGlass", 5.9, 7.9, 0, 2.6, 0, .05)
    gr.rect("Charcoal", 6.86, 6.94, 0, 2.6, .05, .1)
    f.rect("Stone", 8.7, W - .75, 0, .35, -2.3, -.3)           # ramp plinth
    f.rect("Metal", 8.8, W - .8, 1.15, 1.2, -.4, -.35)
    for s in (8.8, 10.9, 13.0, W - .85):
        f.rect("Metal", s, s + .05, .35, 1.15, -.4, -.35)
    ret, rb = m.wall(F(split, 0), F(split, back)), m.wall(F(split, back), along(b, c, back))
    for z in (5.0, 7.95):
        for w, s0, s1, k in ((f, .3, split, 9), (ret, 0, ret.len, 3), (rb, 0, rb.len, 6)):
            m.ribbon(w, s0, s1, z, z + 1.6, k, "Metal", "Curtain", rail=z + .75)
    side = m.wall(e, a)
    for z in (5.0, 7.95):
        m.ribbon(side, side.len - 12, side.len - 2, z, z + 1.6, 7, "Metal", "Curtain", rail=z + .75)
    for s in (3, 8, 13, 18):
        m.plain(side, s, 1.4, 4.4, 5.9, rows=1)
    r = m.wall(c, d)
    for i in range(4):
        m.plain(r, r.len * (i + .5) / 4, 1.4, 4.2, 5.7, rows=1)
    r.rect("Metal", 2, 5.2, 0, 3, 0, .06)
    m.prism("Metal", [F(5, 6), F(8, 6), F(8, 9), F(5, 9)], top - .3, top + 1.3)


@build(1666)
def costa_bk(m):
    a, b, c, d = quad(m, (-.8, -20.4), (11.9, -16.6), (.9, 20.4), (-11.9, 16.8))
    W = math.dist(a, b)
    sp = 8.4
    s0, s1 = along(a, b, sp), along(d, c, math.dist(d, c) * sp / W)
    dep, top = 16.0, 10.2
    al, sl = along(a, d, dep), along(s0, s1, dep)
    m.flat("GreyBrick", [a, s0, sl, al], 0, top - .35, top, cope="Charcoal")
    m.flat("GreyBrick", [al, sl, s1, d], 0, 4.4, 4.9, cope="Charcoal")
    # gabled Burger King range, front to back
    k = W - sp
    prof = [(0, 0), (k, 0), (k, 10.7), (k * .3, 13.5), (0, 12.2)]
    f2, r2 = m.wall(s0, b), m.wall(c, s1)
    L = r2.len
    m.loft("DarkBrick", [f2.p(s, z, 0) for s, z in prof], [r2.p(L - s * L / k, z, 0) for s, z in prof])
    for (p, q) in ((prof[2], prof[3]), (prof[3], prof[4])):
        sec = [p, q, (q[0], q[1] + .16), (p[0], p[1] + .16)]
        m.loft("Charcoal", [f2.p(s, z, .12) for s, z in sec], [r2.p(L - s * L / k, z, .12) for s, z in sec])
    f = m.wall(a, b)
    for i in range(4):
        for z in (5.0, 7.8):
            m.plain(f, sp * (i + .5) / 4, .95, z, z + 1.5, frame="DarkFrame", trim="DarkFrame", rows=1)
    m.shop(f, .55, sp - .5, "Charcoal", "DarkFrame", panes=6, stall=.5, stall_mat="DarkBrick", z0=2.95, z1=3.95)
    f.rect("Metal", sp * .38, sp * .64, 0, 2.95, 0, .14)       # roller shutter
    for i in range(6):
        f.rect("DarkFrame", sp * .38, sp * .64, .4 * (i + 1), .4 * (i + 1) + .05, .14, .16)
    f.rect("Crimson", sp - .55, sp - .47, 2.75, 3.45, .2, .85)  # hanging sign
    f.rect("Wood", sp + .1, W - .1, 3.1, 4.0, 0, .2)
    f.rect("BrightRed", sp + .1, W - .1, 2.98, 3.1, 0, .32)
    f.rect("ShopGlass", sp + .15, sp + 1.3, 0, 2.98, 0, .04)
    m.shop(f, sp + 1.75, W - .45, "Wood", "DarkFrame", panes=4, stall=.35, z0=2.95, z1=2.98, d=.05)
    f.rect("BrightRed", W - .75, W - .67, 3.1, 3.75, .2, .85)
    s = sp + k * .66                                           # tall strip of windows
    for w, c_ in ((f, s), (r2, L * .5)):
        w.rect("Charcoal", c_ - .5, c_ + .5, 4.7, 11.0 if w is f else 11.6, 0, .05)
        for z in (4.85, 7.1, 9.3):
            w.rect("Curtain", c_ - .4, c_ + .4, z, z + 1.45, .05, .08)
    r2.rect("BrightRed", .3, L - .3, 2.98, 3.1, 0, .3)
    r2.rect("Charcoal", .3, L - .3, 3.1, 3.9, 0, .18)
    r2.rect("ShopGlass", .4, L - .4, 0, 2.98, 0, .04)
    for i in range(5):
        x = .4 + (L - .8) * i / 4
        r2.rect("DarkFrame", max(x - .04, .4), min(x + .04, L - .4), 0, 2.98, .0, .1)
    e = m.wall(b, c)
    for i in range(5):
        for z in (5.0, 7.8):
            m.plain(e, e.len * (i + .5) / 5, .95, z, z + 1.5, frame="DarkFrame", trim="DarkFrame", rows=1)


# ==================================================== 78 / 82-84 High Street
@build(761)
def boxes_block(m):
    ne, se, sw, w1, nw = quad(m, (8.6, 11.2), (13.4, -3.5), (-8.5, -11.2), (-13.1, 2.9), (-13.4, 4.2))
    top = 10.0
    m.flat("Render", m.pts, 0, top - .15, top, cope="Metal")
    pent = m.inset(m.pts, 2.1)
    m.prism("Panel", pent, top - .15, 12.1)
    m.prism("Metal", m.inset(m.pts, 1.2), 12.1, 12.4)          # overhanging penthouse roof
    f = m.wall(ne, nw)
    n = f.len
    for k in range(6):                                         # projecting boxes over the shop
        c = n * (k + .5) / 6
        a, b = c - 1.35, c + 1.35
        f.rect("Terracotta", a, b, 4.1, 9.85, 0, .75)
        for z in (5.35, 8.0):
            f.rect("DarkFrame", a + .5, b - .5, z, z + 1.6, .75, .79)
            f.rect("Glass", a + .57, b - .57, z + .07, z + .55, .79, .81)
            f.rect("Curtain", a + .57, c - .04, z + .63, z + 1.53, .79, .81)
            f.rect("Curtain", c + .04, b - .57, z + .63, z + 1.53, .79, .81)
    f.rect("White", .1, n * .5 - .2, 2.7, 3.25, 0, .14)
    f.rect("Stone", n * .5 + .2, n - 2.2, 2.7, 3.25, 0, .14)
    for s0, s1 in ((.1, n * .5 - .2), (n * .5 + .2, n - 2.2)):
        m.ribbon(f, s0, s1, .75, 2.7, 6, "White", "ShopGlass", d=.1, t=.08)
        f.rect("White", s0, s1, .2, .75, 0, .1)
        f.rect("Charcoal", s0, s1, 0, .2, 0, .12)
    f.rect("DarkFrame", n - 1.9, n - .4, 0, 2.7, 0, .06)
    e = m.wall(se, ne)                                          # Crown Street
    L = e.len
    e.rect("Panel", 0, L, 5.3, top, 0, .1)
    e.rect("DarkFrame", 0, L, 5.2, 5.3, 0, .16)
    for i in range(4):
        for z in (5.95, 8.05):
            s = L * (i + .5) / 4
            e.rect("DarkFrame", s - .85, s + .85, z, z + 1.5, .1, .15)
            e.rect("Glass", s - .78, s + .78, z + .07, z + .5, .15, .17)
            e.rect("Curtain", s - .78, s - .04, z + .58, z + 1.43, .15, .17)
            e.rect("Curtain", s + .04, s + .78, z + .58, z + 1.43, .15, .17)
    e.rect("White", 0, L, 2.75, 5.2, 0, .06)
    e.rect("Metal", 4.0, 6.6, 0, 2.6, 0, .06)
    for i in range(6):
        e.rect("DarkFrame", 4.0, 6.6, .4 * i + .2, .4 * i + .25, .06, .08)
    e.rect("Charcoal", 1.2, 3.4, 0, 2.6, 0, .06)
    e.rect("ShopGlass", 1.35, 2.3, .2, 2.4, .06, .08)
    for p, q in ((sw, se), (w1, sw)):
        w = m.wall(p, q)
        c = max(2, round(w.len / 4.5))
        for i in range(c):
            for z in (5.9, 8.0):
                m.plain(w, w.len * (i + .5) / c, 1.5, z, z + 1.3, frame="DarkFrame", trim="DarkFrame", rows=1, cols=2)


@build(763)
def no_82_84(m):
    ne, nw, se, sw = quad(m, (2, 12.7), (-9.6, 8.7), (9.6, -9.2), (-.9, -12.7))
    top = 10.3
    m.flat("RedBrick", m.pts, 0, top - .5, top, cope="Charcoal")
    f = m.wall(ne, nw)
    n = f.len
    a, b = .65, n - .75
    f.rect("Charcoal", 0, n, 9.35, top + .1, 0, .2)
    f.rect("White", a, b, 4.15, 9.35, 0, .08)

    def curtain(w, a, b, k, floors):
        for z0, z1 in floors:
            w.rect("Curtain", a, b, z0, z1, .08, .1)
            for i in range(k):
                s0, s1 = a + (b - a) * i / k, a + (b - a) * (i + 1) / k
                h = z0 + (.45 if i % 2 else 1.0)
                w.rect("Frame", s0, s1, h, h + .06, .1, .14)
        for i in range(k + 1):
            s = min(max(a + (b - a) * i / k, a + .05), b - .05)
            w.rect("Frame", s - .05, s + .05, 4.2, 9.3, .08, .2)

    curtain(f, a, b, 9, ((4.3, 6.15), (7.35, 9.2)))
    f.rect("Charcoal", a - .1, b + .1, 2.9, 4.15, 0, .28)
    for s0, s1 in ((a, n * .36), (n * .62, b)):                 # boarded-up shopfront
        f.rect("Charcoal", s0, s1, 0, 2.5, 0, .1)
        f.rect("ShopGlass", s0, s1, 2.5, 2.9, 0, .06)
        for i in range(5):
            s = s0 + (s1 - s0) * i / 4
            f.rect("DarkFrame", max(s - .04, s0), min(s + .04, s1), 0, 2.9, .0, .14)
    f.rect("Charcoal", n * .42, n * .57, 0, 2.3, 0, .06)
    # Hart Street side
    r = m.wall(sw, se)
    n = r.len
    r.rect("Charcoal", 0, n, 3.9, 4.6, 0, .25)
    r.rect("Charcoal", .1, n * .8, 0, 3.9, 0, .08)
    for i in range(9):
        r.rect("DarkFrame", n * .42, n * .78, .4 * i + .2, .4 * i + .25, .08, .12)
    r.rect("ShopGlass", .5, n * .38, 2.4, 2.75, .08, .1)
    for s in (.1, n * .4, n * .8 - .2):
        r.rect("DarkFrame", s, s + .2, 0, 3.9, .08, .16)
    r.rect("DarkFrame", n * .86, n * .95, 0, 2.2, 0, .05)
    a, b = n * .22, n * .76
    r.rect("White", a, b, 4.6, 9.6, 0, .08)
    for i in range(6):
        s = a + (b - a) * i / 5
        r.rect("Frame", max(s - .05, a), min(s + .05, b), 4.6, 9.6, .08, .16)
    r.rect("Curtain", a, b, 7.5, 9.2, .08, .11)
    for s in (.06, .16, .82, .93):
        for z in (5.4, 8.2):
            m.plain(r, n * s, .6, z, z + .6, rows=1, trim="Charcoal")
    c = m.wall(se, ne)
    for i in range(5):
        for z in (5.0, 7.9):
            m.plain(c, c.len * (i + .5) / 5, 1.2, z, z + 1.3, rows=1)
    # flue on the west pier
    p = m.wall(ne, nw).p(m.wall(ne, nw).len - .45, 0, -.6)
    m.stack(p[0], p[1], (1, .35), .6, .7, top - .5, top + 1.9, 1, mat="Stock")


# ==================================================== 17-25 Tower Hill (flats)
@build(197)
def flats(m):
    top = 9.2
    m.prism("RedBrick", m.pts, 0, top - .55)
    m.prism("White", m.inset(m.pts, -.06), top - .55, top)
    m.prism("Roof", m.inset(m.pts, -.14), top, top + .08)
    zs = (.95, 3.75, 6.55)

    def bays(w, k, lights, m0=.3, gap=.42, door=False):
        for i in range(k):
            s0 = m0 + (w.len - 2 * m0 + gap) * i / k
            s1 = m0 + (w.len - 2 * m0 + gap) * (i + 1) / k - gap
            for j, z in enumerate(zs):
                x1 = s1
                if door and i == k - 1 and j == 0:
                    x1 = s1 - 1.5
                    w.rect("Frame", x1, s1, .1, z + 1.55, 0, .08)
                    w.rect("Glass", x1 + .1, s1 - .1, .25, z + 1.4, .08, .1)
                    w.rect("Frame", (x1 + s1) / 2 - .04, (x1 + s1) / 2 + .04, .25, z + 1.4, .1, .13)
                m.ribbon(w, s0, x1, z, z + 1.55, lights, "Frame", "Curtain", rail=z + 1.15)
                if j:
                    w.rect("White", s0, s1, zs[j - 1] + 1.55, z, 0, .06)
            w.rect("White", s0, s1, zs[2] + 1.55, top - .5, 0, .06)

    bays(m.wall(m.v(-7.9, -11.4), m.v(10.6, -5.2)), 4, 4, door=True)
    bays(m.wall(m.v(.3, 11.4), m.v(-8.8, 8.3)), 2, 3, m0=.9)
    bays(m.wall(m.v(7.9, 2.8), m.v(2.1, .8)), 1, 3, m0=.7)
    w = m.wall(m.v(2.5, 4.9), m.v(.3, 11.4))
    for z in zs:
        m.ribbon(w, 2.0, 4.6, z, z + 1.4, 2, "Frame", "Curtain")
    w = m.wall(m.v(-8.8, 8.3), m.v(-6.7, 2.1))
    for z in zs:
        m.ribbon(w, 2.0, 4.6, z, z + 1.4, 2, "Frame", "Curtain")
    m.box("RedBrick", -3.6, -1.2, 1.0, 3.6, top, top + 1.5)     # tank room


# ==================================================== west-end houses
@build(1415)
def villa(m):
    s, e, n, w_ = quad(m, (-.7, -6.9), (6.9, -.2), (.7, 6.9), (-6.9, .2))
    ev = 6.0
    m.prism("Stock", [s, e, n, w_], 0, ev)
    m.pitched(s, e, n, w_, ev + .05, 7.9, hip_l=4.0, hip_r=4.0, over=.4, end_l=.4, end_r=.4)
    f = m.wall(s, e)
    L = f.len
    f.rect("White", -.3, L + .3, ev - .25, ev - .07, 0, .38)
    side = m.wall(w_, s)
    side.rect("OrangeBrick", 0, side.len, 0, ev - .1, 0, .03)
    for c in (.2, .5, .8):
        f.window(L * c, 1.0, 3.75, 5.25, frame="Frame", trim="White", cols=2, rows=2)
        m.surround(f, L * c, 1.0, 3.75, 5.25, mat="White", t=.16)
    for c in (.2, .8):                                          # canted bays
        x = L * c
        pl = [(x - 1.25, 0), (x - .7, .75), (x + .7, .75), (x + 1.25, 0)]
        for z0, z1, mat in ((0, .8, "White"), (.8, 2.65, "Glass"), (2.65, 2.9, "White")):
            m.loft(mat, [f.p(a, z0, d) for a, d in pl], [f.p(a, z1, d) for a, d in pl])
        m.loft("Slate", [f.p(a, 2.9, d * 1.12) for a, d in pl], [f.p(x + (a - x) * .75, 3.3, d * .15) for a, d in pl])
        for a, d in pl[1:3] + [(x, .75)]:
            f.rect("White", a - .08, a + .08, .8, 2.65, d - .06, d + .03)
    x = L / 2
    f.rect("White", x - .85, x + .85, 0, 2.6, 0, .08)
    f.rect("Charcoal", x - .5, x + .5, .1, 2.15, .08, .12)
    f.rect("Slate", x - 1.0, x + 1.0, 2.6, 2.75, 0, .9)
    f.rect("Stone", x - .9, x + .9, 0, .12, .1, .9)
    b = m.wall(n, w_)
    for c in (.25, .75):
        for z in (.9, 3.75):
            m.plain(b, b.len * c, 1.1, z, z + 1.4, cols=2)
    g = m.wall(e, n)
    m.plain(g, g.len * .5, .9, 3.75, 5.2, cols=2)
    d = Vector(n) - Vector(e)
    m.stack(*mix(mix(s, w_, .45), mix(e, n, .45), .07), d, .75, 1.5, 6.1, 10.1, 4, mat="White", band="Pot")
    m.stack(*mix(mix(s, w_, .85), mix(e, n, .85), .07), d, .75, 1.1, 6.0, 9.6, 3, mat="White", band="Pot")
    m.stack(*mix(mix(s, w_, .5), mix(e, n, .5), .93), d, .7, 1.4, 6.1, 9.3, 3, mat="StockDark", band="Stock")


def tower_hill(pid, hip_l=0, hip_r=0, ivy=False, stacks=((.92, .3),)):
    """One house of the three-storey terrace of four."""
    @build(pid)
    def fn(m):
        fl, fr, br, bl = quad(m, (-.8, -6), (5, -3.5), (.8, 6), (-5, 3.5))
        ev, top = 9.1, 10.9
        m.prism("OrangeBrick", [fl, fr, br, bl], 0, ev)
        m.pitched(fl, fr, br, bl, ev + .02, top, hip_l=hip_l, hip_r=hip_r, over=.4,
                  end_l=.4 if hip_l else -.06, end_r=.4 if hip_r else -.06)
        for a, b, h in ((fr, br, hip_r), (bl, fl, hip_l)):
            if not h:
                w = m.wall(a, b)
                w.poly("OrangeBrick", [(0, ev - .1), (w.len, ev - .1), (w.len / 2, top - .12)], -.12, 0)
        f, r = m.wall(fl, fr), m.wall(br, bl)
        n = f.len
        f.rect("White", 0, n, ev - .3, ev - .12, 0, .32)
        dx, wx = n * .27, n * .73
        for s in (dx, wx):
            f.window(s, 1.05, 4.1, 5.9, frame="Frame", trim="White", cols=3, rows=4)
            f.window(s, 1.05, 7.0, 8.35, frame="Frame", trim="White", cols=3, rows=2)
        f.window(wx, 1.15, 1.0, 2.85, frame="Frame", trim="White", cols=3, rows=4)
        f.rect("White", dx - .72, dx + .72, .35, 3.0, 0, .12)
        f.rect("Charcoal", dx - .46, dx + .46, .4, 2.35, .12, .16)
        f.rect("Glass", dx - .46, dx + .46, 2.43, 2.8, .12, .14)
        f.rect("Stone", dx - .95, dx + .95, 0, .18, 0, 1.0)
        f.rect("Stone", dx - .95, dx + .95, .18, .35, 0, .6)
        back = "White" if ivy else "Stock"
        r.rect(back, 0, r.len, 0, ev - .1, 0, .03)
        for s in (.3, .72):
            for z in (1.0, 4.1, 7.0):
                m.plain(r, r.len * s, .95, z, z + 1.4, cols=2)
        if hip_l:                                               # exposed west end
            w = m.wall(bl, fl)
            w.rect("Stock", 0, w.len, 0, ev - .1, 0, .03)
        if ivy:
            w = m.wall(fr, br)
            w.poly("Ivy", [(0, .3), (w.len * .75, .2), (w.len, 1.5), (w.len, 7.6), (w.len * .8, ev - .1), (0, ev - .1)], 0, .14)
            e0, e1 = dx - .53 - .16, dx + .53 + .16
            g0, g1 = wx - .6 - .16, wx + .6 + .16
            for s0, s1, z0, z1 in ((e1, g0, 2.0, 8.8), (g1, n, .4, 8.8), (.15, e0, 3.4, 8.0),
                                   (e0, e1, 3.1, 3.9), (g0, g1, 3.0, 3.9), (e0, e1, 6.0, 6.8), (g0, g1, 6.0, 6.8), (g0, g1, 8.4, 8.8)):
                f.rect("Ivy", s0, s1, z0, z1, 0, .13)
        d = Vector(bl) - Vector(fl)
        for t, k in stacks:
            m.stack(*mix(mix(fl, bl, k), mix(fr, br, k), t), d, .7, 1.2, 9.4, 12.3, 3, mat="RedTrim", band="RedBrick")


tower_hill(1416, hip_l=3.2, stacks=((.92, .35),))
tower_hill(1417, stacks=((.92, .35),))
tower_hill(1418, stacks=((.92, .35),))
tower_hill(1419, hip_r=3.2, ivy=True, stacks=((.82, .3), (.82, .72)))


# ==================================================== run
def run(only=None):
    out = {}
    kx, ky = 111320 * math.cos(math.radians(STREET[0])), 110540
    for pid in PLOTS:
        if only and pid not in only:
            continue
        m = B(pid)
        BUILD[pid](m)
        m.prune()
        name = "hs_%d" % pid
        ob = m.finish(name, "HS_", m.anchor)
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.name in bpy.context.view_layer.objects:
                o.select_set(o is ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(
            filepath=os.path.join(HERE, name + ".glb"), export_format="GLB", use_selection=True,
            export_yup=True, export_apply=True, export_cameras=False, export_lights=False,
            export_animations=False)
        ob.data.calc_loop_triangles()
        lat, lon = m.anchor
        out[pid] = dict(at=[round(lon, 7), round(lat, 7)], triangles=len(ob.data.loop_triangles),
                        height=round(max(v.co.z for v in ob.data.vertices), 2))
        ob.location = ((lon - STREET[1]) * kx, (lat - STREET[0]) * ky, 0)  # street layout in the .blend only
    path = os.path.join(HERE, "build_info.json")
    info = json.load(open(path)) if os.path.exists(path) else {}
    info.update({str(k): v for k, v in out.items()})
    json.dump(info, open(path, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "highstreet.blend"))
    for k, v in out.items():
        print(k, v)


run(ONLY)
