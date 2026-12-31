"""Canary Wharf and the Isle of Dogs: thirteen hand-made models on their real tiles in the new
eastern columns (27_* and 28_*). Usage:
    blender --background --python tools/blender/london/canarywharf.py -- <raw folder> [ids...]
Then compress raw lo_<id>.glb with gltf-transform optimize --compress meshopt into public/models,
run register.py, and update src/game/london/landmarks.ts and photos.ts. Sources and guesses:
docs/build/london.md."""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from london_kit import GLOW, axes, base, export, flat_roof, outer, plan, plot_shape, sign, window  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# landmark id -> (plot id, builder)
JOBS = {
    "onecanadasquare": (2224766, "canada_square"),
    "hsbctower": (2224788, "hsbc"),
    "cititower": (2224779, "citi"),
    "onechurchillplace": (2224809, "churchill"),
    "upperbankstreet": (2224793, "upperbank"),
    "bankstreet25": (2220174, "bank25"),
    "bankstreet40": (2224768, "bank40"),
    "westindiaquay1": (2220245, "westindia"),
    "crossrailplace": (2224785, "crossrail"),
    "canarywharfdlr": (2220173, "dlr"),
    "canarywharfstation": (2224767, "tube"),
    "museumdocklands": (2216869, "museum"),
    "billingsgatemarket": (2224813, "billingsgate"),
}


class Frame:
    """A local frame along a plot's long axis (a) and across it (b), in metres from the plot centre."""

    def __init__(self, c, u, L, W):
        self.cx, self.cy = c.x, c.y
        self.ux, self.uy = u.x, u.y
        self.vx, self.vy = -u.y, u.x
        self.L, self.W = L, W

    def p(self, a, b, z=0.0):
        return (self.cx + self.ux * a + self.vx * b, self.cy + self.uy * a + self.vy * b, z)

    def rect(self, a0, a1, b0, b1):
        return [self.p(a0, b0)[:2], self.p(a1, b0)[:2], self.p(a1, b1)[:2], self.p(a0, b1)[:2]]

    def prism(self, h, mat, a0, a1, b0, b1, z0, z1):
        h.prism(mat, self.rect(a0, a1, b0, b1), z0, z1)

    def side_wall(self, h, a0, a1, b):
        """An outward wall along the side at b (+W/2 is the +v side)."""
        p1, p2 = self.p(a0, b), self.p(a1, b)
        w = h.wall((p1[0], p1[1]), (p2[0], p2[1]))
        mx, my = (p1[0] + p2[0]) / 2 - self.cx + self.vx * b, (p1[1] + p2[1]) / 2 - self.cy + self.vy * b
        if w.n.x * (self.vx * (1 if b > 0 else -1)) + w.n.y * (self.vy * (1 if b > 0 else -1)) < 0:
            w = h.wall((p2[0], p2[1]), (p1[0], p1[1]))
        return w

    def end_wall(self, h, a, b0, b1):
        """An outward wall across the end at a (+L/2 faces +u)."""
        p1, p2 = self.p(a, b0), self.p(a, b1)
        w = h.wall((p1[0], p1[1]), (p2[0], p2[1]))
        sgn = 1 if a > 0 else -1
        if w.n.x * self.ux * sgn + w.n.y * self.uy * sgn < 0:
            w = h.wall((p2[0], p2[1]), (p1[0], p1[1]))
        return w


def face2(h, mat, pts, out=(0.0, 0.0, 1.0)):
    """A flat panel seen from both sides."""
    h.face(mat, list(pts), out)
    h.face(mat, list(reversed(pts)), (-out[0], -out[1], -out[2]))


def podium(h, s, G=9.0, wall="StoneDk", base_mat="Stone", shop=True):
    """A stone podium with glazed shopfronts and a canopy band on the full plot outline."""
    p = plan(s, least=0.2)
    h.shell(wall, p, 0, G)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane(base_mat, w, 0, w.len, 0, 0.7, 0.08)
        if shop:
            h.pane("ShopCool", w, 0.5, w.len - 0.5, 1.4, G - 1.3, 0.1)
            n = max(1, round(w.len / 4.4))
            for i in range(n + 1):
                ss = 0.5 + (w.len - 1.0) * i / n
                h.pane("Frame", w, max(0.3, ss - 0.16), min(w.len - 0.3, ss + 0.16), 1.4, G - 1.3, 0.15)
        else:
            h.pane(base_mat, w, 0.4, w.len - 0.4, 1.2, G - 1.0, 0.07)
            n = max(1, round(w.len / 5.0))
            for i in range(1, n):
                ss = w.len * i / n
                h.pane(wall, w, ss - 0.25, ss + 0.25, 1.2, G - 1.0, 0.12)
        h.pane("Trim", w, -0.25, w.len + 0.25, G - 1.0, G - 0.35, 0.4)
    flat_roof(h, p, G, rim=0.5, material="Roof")
    return p, walls


def shaft(h, s, H, inset=4.0, mat="GlassBlue", band="Frame", spandrel=None, G=9.0, floor=4.0, bay=3.2, alt="GlassDk"):
    """A glass tower shaft cut from the plot outline: alternating glass floors, light bands,
    mullions and a cornice at the top."""
    p0 = plan(s, least=0.2)
    p = p0.buffer(-inset)
    if p.is_empty or p.geom_type != "Polygon" or p.area < 250:
        p = p0
    h.shell(mat, p, 0, H)
    walls = outer(h, p)
    NF = max(1, round((H - G) / floor))
    F = (H - G) / NF
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("GlassDk", w, 0, w.len, G - 0.7, G - 0.05, 0.12)
        for f in range(NF):
            z0 = G + f * F
            h.pane(mat if f % 2 else alt, w, 0, w.len, z0 + 0.05, z0 + F - 1.05, 0.06)
            h.pane(spandrel or band, w, 0, w.len, z0 + F - 1.05, z0 + F - 0.55, 0.1)
            h.pane(band, w, 0, w.len, z0 + F - 0.55, z0 + F - 0.05, 0.08)
        n = max(2, round(w.len / bay))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane(band, w, max(0.0, ss - 0.13), min(w.len, ss + 0.13), G, H - 0.6, 0.14)
        h.pane(band, w, 0, w.len, H - 0.9, H + 0.35, 0.32)
    flat_roof(h, p, H, rim=0.4, material="Roof")
    return p, walls


def rect_of(p, shrink=0.0):
    c, u, long, wide = axes(p)
    return c, u, Vector((-u.y, u.x)), long - 2 * shrink, wide - 2 * shrink


def wedge_cap(h, f, a0, a1, b0, b1, z0, z1, mat="GlassBlue", rib="Frame"):
    """A sloping crown rising along +a from z0 at a0 to z1 at a1."""
    A, B, C, D = f.p(a0, b0, z0), f.p(a1, b0, z0), f.p(a1, b1, z0), f.p(a0, b1, z0)
    Bt, Ct = f.p(a1, b0, z1), f.p(a1, b1, z1)
    h.solid(mat, [A, B, C, D, Bt, Ct], [(0, 1, 2, 3), (0, 4, 5, 3), (0, 1, 4), (2, 3, 5), (1, 2, 5, 4)])
    # light ribs running up the slope
    for k in range(5):
        bb = b0 + (b1 - b0) * k / 4
        quad = [f.p(a0, bb - 0.16, z0 + 0.14), f.p(a1, bb - 0.16, z1 + 0.14), f.p(a1, bb + 0.16, z1 + 0.14), f.p(a0, bb + 0.16, z0 + 0.14)]
        h.face(rib, quad, (0, 0, 1))
    # and light transverse bands across the slope
    for k in range(1, 8):
        t = k / 8.0
        aa = a0 + (a1 - a0) * t
        zz = z0 + (z1 - z0) * t + 0.14
        quad = [f.p(aa, b0, zz), f.p(aa, b1, zz), f.p(aa, b1, zz + 0.28), f.p(aa, b0, zz + 0.28)]
        face2(h, rib, quad)


def roof_plant(h, p, z, masts=0, mast_h=12.0, inset=0.3):
    """Plant room on the roof, with optional slim masts."""
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    f.prism(h, "Vent", -L * inset, L * inset, -W * inset, W * inset, z, z + 3.6)
    f.prism(h, "Duct", -L * inset * 0.7, L * inset * 0.7, -W * inset * 0.7, W * inset * 0.7, z + 3.6, z + 4.6)
    for k in range(masts):
        b = (k - (masts - 1) / 2) * W * 0.5
        x, y, _ = f.p(0, b, 0)
        h.box("Metal", x - 0.45, x + 0.45, y - 0.45, y + 0.45, z + 4.6, z + 4.6 + mast_h)
        h.box("Flood", x - 0.55, x + 0.55, y - 0.55, y + 0.55, z + 4.6 + mast_h, z + 5.4 + mast_h)


def label(h, walls, word, z, high, mat="Board", letters="DarkBlue", frac=0.42, most=None):
    w = max(walls, key=lambda q: q.len)
    if w.len < len(word) * high * 0.35 + 2.0:
        return
    wide = min(w.len - 1.5, most or (len(word) * high * 0.6 + 1.6))
    sign(h, w, w.len * frac, z, high, word, mat, letters, wide=wide)


# ------------------------------------------------------------------ the tall towers
def canada_square(h, s):
    """One Canada Square (1991, 235 m): stainless-steel and glass tower with a pyramid crown."""
    H = float(s.get("h") or 235.0)
    podium(h, s, G=10.0, wall="StoneDk", base_mat="Stone")
    top = H - 30.0
    p, walls = shaft(h, s, top, inset=4.0, mat="Metal", band="White", spandrel="Metal", G=10.0, floor=4.3, bay=3.9)
    c, u, v, L, W = rect_of(p, 1.0)
    f = Frame(c, u, L, W)
    # stepped collar and pyramid
    f.prism(h, "Trim", -L / 2 - 0.6, L / 2 + 0.6, -W / 2 - 0.6, W / 2 + 0.6, top - 0.5, top + 1.4)
    base = [f.p(-L / 2, -W / 2, top + 1.4), f.p(L / 2, -W / 2, top + 1.4), f.p(L / 2, W / 2, top + 1.4), f.p(-L / 2, W / 2, top + 1.4)]
    apex = f.p(0, 0, H - 2.0)
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        mx, my = (a[0] + b[0]) / 2 - c.x, (a[1] + b[1]) / 2 - c.y
        h.face("Metal", [a, b, apex], (mx, my, 1.0))
        # a lighter panel band part-way up each face, as the pyramid's stepped cladding
        h.face("White", [(a[0] + (apex[0] - a[0]) * 0.25, a[1] + (apex[1] - a[1]) * 0.25, top + 1.4 + (apex[2] - top - 1.4) * 0.25),
                         (b[0] + (apex[0] - b[0]) * 0.25, b[1] + (apex[1] - b[1]) * 0.25, top + 1.4 + (apex[2] - top - 1.4) * 0.25),
                         (b[0] + (apex[0] - b[0]) * 0.45, b[1] + (apex[1] - b[1]) * 0.45, top + 1.4 + (apex[2] - top - 1.4) * 0.45),
                         (a[0] + (apex[0] - a[0]) * 0.45, a[1] + (apex[1] - a[1]) * 0.45, top + 1.4 + (apex[2] - top - 1.4) * 0.45)], (mx, my, 1.0))
    # hip ribs up the pyramid
    for i in range(4):
        a = base[i]
        h.solid("White", [(a[0] - 0.16, a[1] - 0.16, top + 1.4), (a[0] + 0.16, a[1] - 0.16, top + 1.4), (a[0] + 0.16, a[1] + 0.16, top + 1.4), (a[0] - 0.16, a[1] + 0.16, top + 1.4),
                          (apex[0] - 0.16, apex[1] - 0.16, apex[2]), (apex[0] + 0.16, apex[1] - 0.16, apex[2]), (apex[0] + 0.16, apex[1] + 0.16, apex[2]), (apex[0] - 0.16, apex[1] + 0.16, apex[2])],
                [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    # pyramid light, mast and flag
    f.prism(h, "Flood", -2.2, 2.2, -2.2, 2.2, H - 2.4, H + 0.4)
    f.prism(h, "Trim", -2.5, 2.5, -2.5, 2.5, H + 0.4, H + 0.9)
    h.box("Steel", c.x - 0.16, c.x + 0.16, c.y - 0.16, c.y + 0.16, H + 0.9, H + 14.0)
    a = f.p(0, 0.2, H + 13.2)
    b = f.p(0, 3.4, H + 11.4)
    face2(h, "SignRed", [(a[0], a[1], H + 13.2), (b[0], b[1], H + 13.2), (b[0], b[1], H + 11.4), (a[0], a[1], H + 11.4)], (u.x, u.y, 0.0))
    # dark corner slots and the name on the podium
    label(h, outer(h, plan(s, least=0.2)), "ONE CANADA SQUARE", 9.8, 0.95, frac=0.5)


def hsbc(h, s):
    """8 Canada Square (HSBC, 2002, 200 m): glass tower with pale bands and twin roof masts."""
    H = float(s.get("h") or 200.0)
    podium(h, s, G=9.0, wall="StoneDk", base_mat="Stone")
    top = H - 8.0
    p, walls = shaft(h, s, top, inset=4.0, mat="GlassBlue", band="Frame", spandrel="White", G=9.0, floor=4.0, bay=2.6)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    f.prism(h, "White", -L / 2 * 0.86, L / 2 * 0.86, -W / 2 * 0.86, W / 2 * 0.86, top, top + 3.8)
    f.prism(h, "GlassBlue", -L / 2 * 0.86 - 0.12, L / 2 * 0.86 + 0.12, -W / 2 * 0.86 - 0.12, W / 2 * 0.86 + 0.12, top + 1.4, top + 2.3)
    for sgn in (-1, 1):
        x, y, _ = f.p(0, sgn * W * 0.26, 0)
        h.box("Metal", x - 0.5, x + 0.5, y - 0.5, y + 0.5, top + 3.8, H + 13.0)
        h.box("Flood", x - 0.62, x + 0.62, y - 0.62, y + 0.62, H + 13.0, H + 14.0)
    f.prism(h, "Vent", -L * 0.25, L * 0.25, -W * 0.2, W * 0.2, top + 3.8, top + 6.2)
    w = max(walls, key=lambda q: q.len)
    h.text(w, w.len / 2, top - 12.0, 3.0, "HSBC", "White", 0.22, most=min(w.len - 6, 16.0))
    label(h, outer(h, plan(s, least=0.2)), "8 CANADA SQUARE", 8.8, 0.9, frac=0.3)


def citi(h, s):
    """25 Canada Square (Citigroup Centre, 2001, 200 m): tall glass tower with a crown of fins
    and the red Citi sign near the top."""
    H = float(s.get("h") or 200.0)
    podium(h, s, G=9.0, wall="StoneDk", base_mat="Stone")
    top = H - 9.0
    p, walls = shaft(h, s, top, inset=6.0, mat="GlassBlue", band="Frame", spandrel="White", G=9.0, floor=4.0, bay=3.0)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    f.prism(h, "Metal", -L / 2 * 0.8, L / 2 * 0.8, -W / 2 * 0.8, W / 2 * 0.8, top, top + 4.2)
    f.prism(h, "GlassBlue", -L / 2 * 0.8 - 0.1, L / 2 * 0.8 + 0.1, -W / 2 * 0.8 - 0.1, W / 2 * 0.8 + 0.1, top + 1.6, top + 2.6)
    for da in (-1, 1):
        for db in (-1, 1):
            x, y, _ = f.p(da * L * 0.42, db * W * 0.42, 0)
            h.box("Metal", x - 0.5, x + 0.5, y - 0.5, y + 0.5, top, H + 6.0)
    f.prism(h, "Vent", -L * 0.2, L * 0.2, -W * 0.2, W * 0.2, top + 4.2, top + 7.0)
    w = max(walls, key=lambda q: q.len)
    h.text(w, w.len / 2, top - 13.0, 3.4, "citi", "SignRed", 0.22, most=min(w.len - 6, 12.0))
    label(h, outer(h, plan(s, least=0.2)), "25 CANADA SQUARE", 8.8, 0.9, frac=0.55)


def churchill(h, s):
    """One Churchill Place (Barclays, 2005, 156 m): glass tower with a sloping wedge crown."""
    H = float(s.get("h") or 156.0)
    podium(h, s, G=10.0, wall="StoneDk", base_mat="Stone")
    top = H - 20.0
    p, walls = shaft(h, s, top, inset=8.0, mat="GlassBlue", band="Frame", spandrel="Blue", G=10.0, floor=4.2, bay=3.1)
    c, u, v, L, W = rect_of(p, 0.6)
    f = Frame(c, u, L, W)
    wedge_cap(h, f, -L / 2, L / 2, -W / 2, W / 2, top, H, mat="GlassBlue", rib="Frame")
    # the high end carries the bank's name, with the projecting prow fin
    we = f.end_wall(h, L / 2 + 0.12, -W * 0.32, W * 0.32)
    if we.len > len("BARCLAYS") * 1.3:
        h.text(we, we.len / 2, H - 16.0, 2.6, "BARCLAYS", "White", 0.2, most=we.len - 3.0)
    h.box("Frame", c.x - 0.6, c.x + 0.6, c.y - 0.6, c.y + 0.6, H - 4.0, H + 5.0)
    label(h, outer(h, plan(s, least=0.2)), "ONE CHURCHILL PLACE", 9.8, 0.95, frac=0.3)


def upperbank(h, s):
    """10 Upper Bank Street (Clifford Chance, 2003, 151 m): broad glass tower with a stepped
    crown and tall corner fins."""
    H = float(s.get("h") or 151.0)
    podium(h, s, G=12.0, wall="StoneDk", base_mat="Stone")
    top = H - 12.0
    p, walls = shaft(h, s, top, inset=14.0, mat="Glass", band="Frame", spandrel="GlassBlue", G=12.0, floor=4.0, bay=3.2)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    f.prism(h, "Frame", -L / 2 * 0.74, L / 2 * 0.74, -W / 2 * 0.74, W / 2 * 0.74, top, top + 6.0)
    f.prism(h, "GlassBlue", -L / 2 * 0.74 - 0.12, L / 2 * 0.74 + 0.12, -W / 2 * 0.74 - 0.12, W / 2 * 0.74 + 0.12, top + 2.0, top + 3.2)
    for da in (-1, 1):
        for db in (-1, 1):
            x, y, _ = f.p(da * L * 0.4, db * W * 0.4, 0)
            h.box("White", x - 0.45, x + 0.45, y - 0.45, y + 0.45, top, H + 7.0)
    f.prism(h, "Vent", -L * 0.25, L * 0.25, -W * 0.2, W * 0.2, top + 6.0, top + 8.6)
    label(h, outer(h, plan(s, least=0.2)), "10 UPPER BANK STREET", 11.8, 0.95, frac=0.5)


def bank25(h, s):
    """25 Bank Street (JPMorgan, 2003, 153 m): glass tower with a sloping crown and mast."""
    H = float(s.get("h") or 153.0)
    podium(h, s, G=10.0, wall="StoneDk", base_mat="Stone")
    top = H - 14.0
    p, walls = shaft(h, s, top, inset=12.0, mat="GlassBlue", band="Frame", spandrel="White", G=10.0, floor=3.9, bay=3.0)
    c, u, v, L, W = rect_of(p, 0.6)
    f = Frame(c, u, L, W)
    wedge_cap(h, f, -L / 2, L / 2, -W / 2, W / 2, top, H, mat="GlassBlue", rib="Frame")
    x, y, _ = f.p(L * 0.36, 0, 0)
    h.box("Metal", x - 0.45, x + 0.45, y - 0.45, y + 0.45, H, H + 11.0)
    h.box("Flood", x - 0.55, x + 0.55, y - 0.55, y + 0.55, H + 11.0, H + 11.8)
    w = max(walls, key=lambda q: q.len)
    h.text(w, w.len / 2, top - 8.0, 2.2, "J.P. MORGAN", "White", 0.2, most=min(w.len - 4, 20.0))
    label(h, outer(h, plan(s, least=0.2)), "25 BANK STREET", 9.8, 0.95, frac=0.5)


def bank40(h, s):
    """40 Bank Street (2003, 153 m): rounded glass tower with a set-back crown and mast."""
    H = float(s.get("h") or 153.0)
    podium(h, s, G=9.0, wall="StoneDk", base_mat="Stone")
    top = H - 10.0
    p, walls = shaft(h, s, top, inset=4.0, mat="GlassBlue", band="Frame", spandrel="White", G=9.0, floor=4.0, bay=2.8)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    f.prism(h, "Frame", -L / 2 * 0.72, L / 2 * 0.72, -W / 2 * 0.72, W / 2 * 0.72, top, top + 5.0)
    f.prism(h, "GlassBlue", -L / 2 * 0.72 - 0.12, L / 2 * 0.72 + 0.12, -W / 2 * 0.72 - 0.12, W / 2 * 0.72 + 0.12, top + 1.6, top + 2.6)
    x, y, _ = f.p(0, 0, 0)
    h.box("Metal", x - 0.4, x + 0.4, y - 0.4, y + 0.4, top + 5.0, H + 10.0)
    h.box("Flood", x - 0.5, x + 0.5, y - 0.5, y + 0.5, H + 10.0, H + 10.8)
    label(h, outer(h, plan(s, least=0.2)), "40 BANK STREET", 8.8, 0.9, frac=0.5)


def westindia(h, s):
    """1 West India Quay (2004, 111 m): a slender glass-and-aluminium tower with a knife-edge
    sloping top, rising from a brick hotel wing."""
    H = float(s.get("h") or 111.0)
    p0 = plan(s, least=0.2)
    G = 8.0
    h.shell("StoneDk", p0, 0, G)
    for w in outer(h, p0):
        if w.len < 1.0:
            continue
        h.pane("ShopCool", w, 0.5, w.len - 0.5, 1.4, G - 1.3, 0.1)
        h.pane("Trim", w, -0.2, w.len + 0.2, G - 0.9, G - 0.3, 0.35)
    flat_roof(h, p0, G, rim=0.4, material="Roof")
    # the lower brick wing covers the western two thirds of the plot
    wing = p0.buffer(-1.2)
    if not wing.is_empty and wing.geom_type == "Polygon":
        c0, u0, L0, W0 = axes(p0)
        f0 = Frame(c0, u0, L0, W0)
        LW = L0 * 0.56
        rect = f0.rect(-L0 / 2 + 1.2, -L0 / 2 + 1.2 + LW, -W0 / 2 + 1.6, W0 / 2 - 1.6)
        from shapely.geometry import Polygon
        wp = Polygon(rect).buffer(-0.8)
        if not wp.is_empty and wp.geom_type == "Polygon":
            h.shell("Brick", wp, G, 26.0)
            for w in outer(h, wp):
                if w.len < 1.2:
                    continue
                n = max(2, round(w.len / 3.6))
                for f in range(5):
                    z0 = G + 1.2 + f * 3.4
                    for i in range(n):
                        ss = w.len * (i + 0.5) / n
                        window(h, w, ss, 0.72, z0, z0 + 1.9, frame="Frame", glass="Glass", trim="Stone")
                h.pane("Trim", w, 0, w.len, 25.2, 26.2, 0.25)
            flat_roof(h, wp, 26.0, rim=0.6, material="Roof")
    top = H - 24.0
    p, walls = shaft(h, s, top, inset=4.5, mat="Glass", band="White", spandrel="Metal", G=G, floor=3.5, bay=2.6)
    c, u, v, L, W = rect_of(p, 0.4)
    f = Frame(c, u, L, W)
    wedge_cap(h, f, -L / 2, L / 2, -W / 2, W / 2, top, H, mat="GlassBlue", rib="White")
    # a tall aluminium blade on the high edge
    x0, y0, _ = f.p(L / 2, -W / 2, 0)
    x1, y1, _ = f.p(L / 2, W / 2, 0)
    h.box("Metal", x0 - 0.3, x0 + 0.3, y0 - 0.3, y0 + 0.3, top, H + 6.0)
    h.box("Metal", x1 - 0.3, x1 + 0.3, y1 - 0.3, y1 + 0.3, top, H + 6.0)
    label(h, outer(h, plan(s, least=0.2)), "1 WEST INDIA QUAY", 7.8, 0.85, frac=0.72)


# ------------------------------------------------------------------ the estate's lower buildings
def arch_z(b, W, ze, rise):
    return ze + rise * math.cos(math.pi * b / W)


def crossrail(h, s):
    """Crossrail Place (2015): the long ship-like building over the North Dock, home of Canary
    Wharf's Elizabeth line station, with its glazed barrel vault under a timber diagrid and the
    roof garden along the ridge."""
    p = plan(s, least=0.2)
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    L, W = long - 2.0, wide - 1.5
    ze, rise = 6.4, 11.4
    h.shell("StoneDk", p, 0, ze)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.9, 0.08)
        h.pane("ShopCool", w, 0.6, w.len - 0.6, 1.5, 4.7, 0.09)
        n = max(1, round(w.len / 4.5))
        for i in range(n + 1):
            ss = 0.6 + (w.len - 1.2) * i / n
            h.pane("WoodDk", w, max(0.3, ss - 0.2), min(w.len - 0.3, ss + 0.2), 1.5, 4.7, 0.13)
        h.pane("Wood", w, 0, w.len, 4.7, ze + 0.3, 0.22)
    flat_roof(h, p, ze, rim=0.4, material="Roof")
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len * 0.28, 4.95, 1.05, "CROSSRAIL PLACE", "Board", "DarkBlue", wide=min(w.len * 0.42, 15.0))
    sign(h, w, w.len * 0.68, 4.95, 1.05, "ELIZABETH LINE", "Board", "DarkBlue", wide=min(w.len * 0.26, 11.0))
    # the vault
    nb, na = 6, 12
    bs = [-W / 2 + W * i / nb for i in range(nb + 1)]
    aas = [-L / 2 + L * i / na for i in range(na + 1)]

    def surf(a, b, off=0.0):
        k = math.sin(math.pi * b / W)
        ln = math.hypot(k * 0.85, 1.0)
        return f.p(a, b + off * k * 0.85 / ln, arch_z(b, W, ze, rise) + off / ln)

    for i in range(nb):
        for j in range(na):
            quad = [surf(aas[j], bs[i]), surf(aas[j + 1], bs[i]), surf(aas[j + 1], bs[i + 1]), surf(aas[j], bs[i + 1])]
            # pale ETFE/glass infill under the timber diagrid (the first draft's blue/white
            # checkerboard panels hid the lattice)
            face2(h, "Net", quad)
            for (a0, b0, a1, b1) in ((aas[j], bs[i], aas[j + 1], bs[i + 1]), (aas[j + 1], bs[i], aas[j], bs[i + 1])):
                q0, q1 = surf(a0, b0, 0.12), surf(a1, b1, 0.12)
                q2, q3 = surf(a1, b1, 0.34), surf(a0, b0, 0.34)
                face2(h, "Wood" if (i + j) % 2 else "WoodDk", [q0, q1, q2, q3])
    for b in bs:
        for j in range(na):
            q0, q1 = surf(aas[j], b, 0.14), surf(aas[j + 1], b, 0.14)
            q2, q3 = surf(aas[j + 1], b, 0.4), surf(aas[j], b, 0.4)
            face2(h, "WoodDk", [q0, q1, q2, q3])
    for a in (-L / 2, L / 2):
        pts = [f.p(a, -W / 2, ze)] + [f.p(a, b, arch_z(b, W, ze, rise)) for b in bs] + [f.p(a, W / 2, ze)]
        face2(h, "GlassBlue", pts, (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0))
        keel = [f.p(a, -W * 0.42, ze), f.p(a, -W * 0.25, ze + rise * 0.72), f.p(a, 0, ze + rise), f.p(a, W * 0.25, ze + rise * 0.72), f.p(a, W * 0.42, ze)]
        face2(h, "Wood", keel, (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0))
        we = f.end_wall(h, a + (0.3 if a > 0 else -0.3), -W * 0.2, W * 0.2)
        if we.len > len("CROSSRAIL PLACE") * 0.5 + 1.5:
            sign(h, we, we.len / 2, ze + rise * 0.45, 0.95, "CROSSRAIL PLACE", "Board", "DarkBlue", wide=we.len - 0.6)
    # the roof garden along the ridge: path, shrubs and small trees
    for k in range(9):
        a = -L / 2 + 16 + k * (L - 32) / 8
        f.prism(h, "Path", a - 4.0, a + 4.0, -1.2, 1.2, ze + rise - 0.25, ze + rise + 0.12)
        ring = [f.p(a + 2.6 * math.cos(t), 2.4 * math.sin(t))[:2] for t in [i * math.pi / 5 for i in range(10)]]
        h.prism("Leaf" if k % 2 else "LeafLt", ring, ze + rise - 0.1, ze + rise + 0.85)
        ring2 = [f.p(a - 3.6 + 1.9 * math.cos(t), 1.7 * math.sin(t))[:2] for t in [i * math.pi / 5 for i in range(10)]]
        h.prism("LeafLt" if k % 2 else "Leaf", ring2, ze + rise - 0.1, ze + rise + 0.65)
        if k % 2 == 0:
            tx, ty, _ = f.p(a + 1.0, -2.2, 0)
            h.prism("Trunk", h.ngon(6, 0.22, tx, ty), ze + rise - 0.1, ze + rise + 2.4)
            h.prism("Leaf", h.ngon(8, 1.7, tx, ty), ze + rise + 2.4, ze + rise + 4.4)
            h.prism("LeafLt", h.ngon(8, 1.1, tx, ty), ze + rise + 4.4, ze + rise + 5.3)


def dlr(h, s):
    """Canary Wharf DLR station (1991): three tracks with platforms on both sides on a raised
    deck under a glazed barrel-vault canopy, with its blue roundel and name boards."""
    p = plan(s, least=0.2)
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    L, W = long - 8.0, wide - 2.0
    half = W / 2
    ze, zr = 7.0, 14.2
    # columns and deck
    for i in range(9):
        a = -L / 2 + L * i / 8
        for b in (-half + 1.6, half - 1.6):
            f.prism(h, "Vent", a - 0.55, a + 0.55, b - 0.55, b + 0.55, 0.0, ze - 0.7)
            f.prism(h, "StoneDk", a - 0.75, a + 0.75, b - 0.75, b + 0.75, 0.0, 0.7)
    f.prism(h, "StoneDk", -L / 2, L / 2, -half, half, ze - 0.7, ze)
    f.prism(h, "Trim", -L / 2 - 0.2, L / 2 + 0.2, -half - 0.25, half + 0.25, ze - 0.25, ze - 0.02)
    # three tracks
    for tb in (-5.0, 0.0, 5.0):
        for db in (-0.72, 0.72):
            f.prism(h, "Steel", -L / 2, L / 2, tb + db - 0.06, tb + db + 0.06, ze, ze + 0.2)
        for k in range(11):
            a = -L / 2 + 3 + (L - 6) * k / 10
            f.prism(h, "WoodDk", a - 0.2, a + 0.2, tb - 1.05, tb + 1.05, ze + 0.02, ze + 0.1)
    # platforms with yellow safety lines
    plats = [(-half + 0.4, -6.1), (-4.0, -1.0), (1.0, 4.0), (6.1, half - 0.4)]
    for b0, b1 in plats:
        f.prism(h, "Stone", -L / 2 + 1.0, L / 2 - 1.0, b0, b1, ze - 0.2, ze + 0.92)
        f.prism(h, "Path", -L / 2 + 1.0, L / 2 - 1.0, b0, b1, ze + 0.92, ze + 0.98)
        for edge in (b0, b1):
            nb = edge + (0.22 if abs(edge - (b0 + b1) / 2) > 0 and (b0 + b1) / 2 > edge else -0.22)
            f.prism(h, "Yellow", -L / 2 + 1.0, L / 2 - 1.0, nb - 0.12, nb + 0.12, ze + 0.98, ze + 1.0)
    # the glazed canopy
    nb, na = 8, 16
    bs = [-half + W * i / nb for i in range(nb + 1)]
    aas = [-L / 2 + L * i / na for i in range(na + 1)]
    rise = zr - ze

    def surf(a, b, off=0.0):
        k = math.sin(math.pi * b / W)
        ln = math.hypot(k * 0.7, 1.0)
        return f.p(a, b + off * k * 0.7 / ln, arch_z(b, W, ze, rise) + off / ln)

    # pale glazed vault with a fine white grid and red-brown structural arch ribs, as in the photo
    for i in range(nb):
        for j in range(na):
            quad = [surf(aas[j], bs[i]), surf(aas[j + 1], bs[i]), surf(aas[j + 1], bs[i + 1]), surf(aas[j], bs[i + 1])]
            face2(h, "ShopCool", quad)
    for k, a in enumerate(aas):
        rib = "Red" if k % 4 == 0 else "Trim"
        wd = 0.34 if k % 4 == 0 else 0.16
        for i in range(nb):
            q0, q1 = surf(a, bs[i], 0.1), surf(a, bs[i + 1], 0.1)
            face2(h, rib, [q0, q1, surf(a, bs[i + 1], 0.1 + wd), surf(a, bs[i], 0.1 + wd)])
    for b in bs:
        for j in range(na):
            q0, q1 = surf(aas[j], b, 0.08), surf(aas[j + 1], b, 0.08)
            face2(h, "Trim", [q0, q1, surf(aas[j + 1], b, 0.2), surf(aas[j], b, 0.2)])
    f.prism(h, "White", -L / 2, L / 2, -0.22, 0.22, zr - 0.1, zr + 0.3)
    for a in (-L / 2, L / 2):
        pts = [f.p(a, -half, ze - 0.7)] + [f.p(a, b, arch_z(b, W, ze, rise)) for b in bs] + [f.p(a, half, ze - 0.7)]
        face2(h, "GlassBlue", pts, (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0))
        we = f.end_wall(h, a + (0.3 if a > 0 else -0.3), -half * 0.45, half * 0.45)
        zc = ze + rise * 0.5
        h.pane("Board", we, we.len / 2 - 3.6, we.len / 2 + 3.6, zc + 0.8, zc + 2.0, 0.12)
        h.text(we, we.len / 2, zc + 0.98, 0.95, "CANARY WHARF", "DarkBlue", 0.2, most=6.8)
        # the blue DLR roundel
        rr = 1.35
        cxp, czp = -we.len / 2 + 3.6, zc - 2.6
        disc = [we.p(cxp + rr * math.cos(t * math.pi / 8), czp + rr * math.sin(t * math.pi / 8), 0.14) for t in range(16)]
        h.face("Blue", disc, (we.n.x, we.n.y, 0))
        bar = [we.p(cxp - rr, czp - 0.36, 0.18), we.p(cxp + rr, czp - 0.36, 0.18), we.p(cxp + rr, czp + 0.36, 0.18), we.p(cxp - rr, czp + 0.36, 0.18)]
        h.face("Board", bar, (we.n.x, we.n.y, 0))
        h.text(we, cxp, czp - 0.3, 0.46, "DLR", "Blue", 0.22, most=2.0)


def tube(h, s):
    """Canary Wharf Jubilee line station entrance (1999): a glazed drum with a shallow glass dome,
    white steel ribs and the Underground roundel over the door."""
    p = plan(s, least=0.2)
    h.shell("StoneDk", p, 0, 1.0)
    h.ring("Stone", p.exterior.coords[:], 0.0, 0.5, 0.8, 1.4)
    dp = p.buffer(-0.8)
    if dp.is_empty or dp.geom_type != "Polygon":
        dp = p
    h.shell("GlassBlue", dp, 1.0, 7.0)
    walls = outer(h, dp)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Stone", w, 0, w.len, 1.0, 1.5, 0.1)
        n = max(2, round(w.len / 2.4))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("White", w, max(0.0, ss - 0.12), min(w.len, ss + 0.12), 1.0, 7.0, 0.14)
        h.pane("White", w, 0, w.len, 3.95, 4.4, 0.13)
        h.pane("White", w, 0, w.len, 6.7, 7.3, 0.28)
    # the dome: shrinking rings lofted from the drum to a lantern
    cx = sum(q[0] for q in dp.exterior.coords[:-1]) / (len(dp.exterior.coords) - 1)
    cy = sum(q[1] for q in dp.exterior.coords[:-1]) / (len(dp.exterior.coords) - 1)
    ring0 = [(q[0], q[1]) for q in dp.exterior.coords[:-1]]
    def scaled(sc, z):
        return [(cx + (q[0] - cx) * sc, cy + (q[1] - cy) * sc, z) for q in ring0]
    prev = scaled(1.0, 7.3)
    for sc, z, mat in ((0.74, 9.0, "Net"), (0.42, 10.3, "GlassBlue"), (0.2, 11.0, "White")):
        cur = scaled(sc, z)
        h.loft(mat, prev, cur)
        prev = cur
    h.loft("Trim", prev, scaled(0.2, 11.5))
    h.prism("Vent", [(cx + (q[0] - cx) * 0.12, cy + (q[1] - cy) * 0.12) for q in ring0], 11.5, 12.4)
    # entrance with the roundel on the longest front
    w = max(walls, key=lambda q: q.len)
    mid = w.len / 2
    h.pane("Dark", w, mid - 2.0, mid + 2.0, 1.0, 4.5, 0.18)
    h.pane("ShopCool", w, mid - 1.8, mid + 1.8, 1.0, 4.3, 0.21)
    h.pane("Frame", w, mid - 0.07, mid + 0.07, 1.0, 4.3, 0.25)
    if w.len > 9.0:
        sign(h, w, mid, 4.45, 0.72, "CANARY WHARF", "Board", "DarkBlue", wide=min(w.len - 2.0, 7.0), d=0.24)
    # roundel: red ring, white centre, blue bar and lettering
    rz = 6.05
    r = 0.72
    outer_pts = [w.p(mid + r * math.cos(t * math.pi / 8), rz + r * math.sin(t * math.pi / 8), 0.3) for t in range(16)]
    inner_pts = [w.p(mid + r * 0.58 * math.cos(t * math.pi / 8), rz + r * 0.58 * math.sin(t * math.pi / 8), 0.33) for t in range(16)]
    h.face("SignRed", outer_pts, (w.n.x, w.n.y, 0))
    h.face("Board", inner_pts, (w.n.x, w.n.y, 0))
    bar = [w.p(mid - r * 1.25, rz - 0.26, 0.38), w.p(mid + r * 1.25, rz - 0.26, 0.38), w.p(mid + r * 1.25, rz + 0.26, 0.38), w.p(mid - r * 1.25, rz + 0.26, 0.38)]
    h.face("Blue", bar, (w.n.x, w.n.y, 0))
    h.text(w, mid, rz - 0.19, 0.34, "UNDERGROUND", "White", 0.42, most=1.75)


def museum(h, s):
    """Museum of London Docklands (opened 2003 in the 1802 Georgian sugar warehouses at West
    India Quay): brick warehouse with rows of sash windows, a pedimented name and roof lantern."""
    H = float(s.get("h") or 12.8)
    p = plan(s, least=0.2)
    h.shell("Brick", p, 0, H)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.0, 0.1)
        h.pane("Stone", w, 0, w.len, 4.9, 5.2, 0.16)
        n = max(2, round(w.len / 3.9))
        for f, (z0, z1) in enumerate(((1.9, 4.3), (5.5, 7.9), (8.8, 11.0))):
            if z1 > H - 1.2:
                continue
            for i in range(n):
                ss = w.len * (i + 0.5) / n
                window(h, w, ss, 0.62, z0, z1, frame="Frame", glass="GlassDk", trim="Stone")
            if f <= 1:
                for i in range(n):
                    ss = w.len * (i + 0.5) / n
                    h.pane("Trim", w, ss - 0.9, ss + 0.9, z1 + 0.14, z1 + 0.36, 0.12)
        for ss in (0.5, w.len - 0.5):
            h.pane("BrickDk", w, max(0.0, ss - 0.45), min(w.len, ss + 0.45), 0.0, H - 0.6, 0.2)
        h.pane("Trim", w, 0, w.len, H - 0.9, H - 0.35, 0.3)
    h.ring("Trim", p.exterior.coords[:], 0.0, 0.55, H - 0.3, H + 0.75)
    h.lid("Roof", p, H)
    # pedimented entrance bay on the longest front
    w = max(walls, key=lambda q: q.len)
    mid = w.len / 2
    h.pane("Trim", w, mid - 10.0, mid + 10.0, H - 2.9, H - 1.0, 0.42)
    h.text(w, mid, H - 2.55, 1.05, "MUSEUM OF LONDON DOCKLANDS", "DarkBlue", 0.52, most=18.6)
    h.face("Trim", [w.p(mid - 10.6, H - 1.0, 0.45), w.p(mid + 10.6, H - 1.0, 0.45), w.p(mid, H + 3.6, 0.45)], (w.n.x, w.n.y, 0))
    h.face("Brick", [w.p(mid - 9.4, H - 1.2, 0.38), w.p(mid + 9.4, H - 1.2, 0.38), w.p(mid, H + 2.7, 0.38)], (w.n.x, w.n.y, 0))
    # doorway with stone surround
    h.pane("Stone", w, mid - 2.4, mid + 2.4, 0.0, 4.4, 0.14)
    h.pane("Dark", w, mid - 1.8, mid + 1.8, 0.0, 3.9, 0.18)
    h.pane("WoodDk", w, mid - 1.6, mid - 0.03, 0.0, 3.6, 0.22)
    h.pane("WoodDk", w, mid + 0.03, mid + 1.6, 0.0, 3.6, 0.22)
    h.pane("Trim", w, mid - 2.7, mid + 2.7, 4.05, 4.5, 0.3)
    # roof lanterns
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    for k in (-1, 0, 1):
        a = long * 0.26 * k
        f.prism(h, "Vent", a - 3.0, a + 3.0, -1.9, 1.9, H, H + 1.9)
        f.prism(h, "Roof", a - 3.2, a + 3.2, -2.1, 2.1, H + 1.9, H + 2.3)
        for db in (-1.9, 1.9):
            f.prism(h, "GlassDk", a - 2.6, a + 2.6, db - 0.05, db + 0.05, H + 0.5, H + 1.5)


def billingsgate(h, s):
    """Billingsgate Fish Market (1982, the UK's largest inland fish market): a huge brick and
    steel market hall with a shallow curved metal roof, ridge lights and the market's name."""
    H = float(s.get("h") or 10.9)
    p = plan(s, least=0.2)
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    L, W = long - 2.0, wide - 2.0
    ze, rise = H - 2.0, 5.2
    h.shell("Brick", p, 0, ze)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.1, 0.1)
        h.pane("Stone", w, 0, w.len, 4.9, 5.4, 0.18)
        h.pane("Vent", w, 0, w.len, ze - 0.65, ze + 0.25, 0.38)
        if w.len > 20.0:
            n = max(2, round(w.len / 13))
            for i in range(n):
                ss = w.len * (i + 0.5) / n
                h.pane("Dark", w, ss - 2.6, ss + 2.6, 0.0, 4.4, 0.12)
                h.pane("Vent", w, ss - 2.8, ss + 2.8, 4.4, 4.9, 0.2)
                h.pane("Frame", w, ss - 0.06, ss + 0.06, 0.0, 4.4, 0.16)
    h.lid("Roof", p, ze)
    # shallow barrel roof with ribs
    nb, na = 8, 10
    bs = [-W / 2 + W * i / nb for i in range(nb + 1)]
    aas = [-L / 2 + L * i / na for i in range(na + 1)]

    def surf(a, b, off=0.0):
        k = math.sin(math.pi * b / W)
        ln = math.hypot(k * 0.35, 1.0)
        return f.p(a, b + off * k * 0.35 / ln, arch_z(b, W, ze, rise) + off / ln)

    for i in range(nb):
        for j in range(na):
            quad = [surf(aas[j], bs[i]), surf(aas[j + 1], bs[i]), surf(aas[j + 1], bs[i + 1]), surf(aas[j], bs[i + 1])]
            face2(h, "Roof" if (i + j) % 2 else "Metal", quad)
    for a in aas:
        for i in range(nb):
            q0, q1 = surf(a, bs[i], 0.08), surf(a, bs[i + 1], 0.08)
            face2(h, "Vent", [q0, q1, surf(a, bs[i + 1], 0.32), surf(a, bs[i], 0.32)])
    # ridge lights and smoke vents
    for k in (-1, 1):
        b = k * W * 0.2
        f.prism(h, "GlassBlue", -L * 0.36, L * 0.36, b - 1.1, b + 1.1, arch_z(b, W, ze, rise) - 0.2, arch_z(b, W, ze, rise) + 0.85)
        f.prism(h, "Vent", -L * 0.37, L * 0.37, b - 1.25, b + 1.25, arch_z(b, W, ze, rise) + 0.85, arch_z(b, W, ze, rise) + 1.1)
    for k in range(-2, 3):
        a = L * 0.14 * k
        f.prism(h, "Vent", a - 1.3, a + 1.3, -1.0, 1.0, ze + rise - 0.2, ze + rise + 1.4)
        f.prism(h, "Duct", a - 1.6, a + 1.6, -1.3, 1.3, ze + rise + 1.4, ze + rise + 1.8)
    for a in (-L / 2, L / 2):
        pts = [f.p(a, -W / 2, ze)] + [f.p(a, b, arch_z(b, W, ze, rise)) for b in bs] + [f.p(a, W / 2, ze)]
        face2(h, "Metal", pts, (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0))
    # the name on the long front
    w = max(walls, key=lambda q: q.len)
    mid = w.len / 2
    h.pane("Board", w, mid - 17.5, mid + 17.5, 5.6, 7.5, 0.32)
    h.text(w, mid, 6.0, 1.55, "BILLINGSGATE MARKET", "DarkBlue", 0.4, most=32.0)
    h.pane("Blue", w, mid - 3.4, mid + 3.4, 7.9, 8.8, 0.28)
    h.text(w, mid, 8.08, 0.62, "FISH MARKET", "White", 0.36, most=5.8)


BUILDERS = {
    "canada_square": canada_square, "hsbc": hsbc, "citi": citi, "churchill": churchill,
    "upperbank": upperbank, "bank25": bank25, "bank40": bank40, "westindia": westindia,
    "crossrail": crossrail, "dlr": dlr, "tube": tube, "museum": museum, "billingsgate": billingsgate,
}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for lid, (pid, kind) in JOBS.items():
        if ONLY and lid not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        h = base()
        print("#", lid, pid, kind)
        try:
            BUILDERS[kind](h, s)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", lid)
            continue
        export(h, f"lo_{lid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
