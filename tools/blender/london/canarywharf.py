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


# ------------------------------------------------------------------ facade helpers (revamp)
def hsh(*a):
    x = 54321
    for v in a:
        x = (x * 1103515 + int(v) * 12347 + 1013904223) & 0x7FFFFFFF
    return x


def curtain(h, w, z0, z1, floors, bay=2.8, glass="GlassBlue", alt="GlassDk", spandrel="Frame", mullion="Frame",
            mullion_w=0.12, glass_frac=0.7, d=0.06, m_d=0.15, s_d=0.1, x0=0.0, x1=None, shadow=True):
    """Modern curtain wall on one wall: stacked glass bands, spandrel bands, shadow lines and mullions."""
    x1 = w.len if x1 is None else x1
    L = x1 - x0
    if L < 0.3:
        return
    fh = (z1 - z0) / floors
    for f in range(floors):
        zb = z0 + f * fh
        zg1 = zb + fh * glass_frac
        h.pane(glass if f % 2 else alt, w, x0, x1, zb + 0.05, zg1, d)
        h.pane(spandrel, w, x0, x1, zg1, zb + fh, s_d)
        if shadow:
            h.pane("Dark", w, x0, x1, zg1 - 0.05, zg1 + 0.03, d + 0.05)
    n = max(1, round(L / bay))
    for i in range(n + 1):
        s = x0 + L * i / n
        h.pane(mullion, w, max(x0, s - mullion_w / 2), min(x1, s + mullion_w / 2), z0, z1, m_d)


def fins(h, w, z0, z1, step=3.0, mat="Metal", wide=0.24, d=0.5, x0=0.0, x1=None):
    """Projecting vertical fins every `step` metres."""
    x1 = w.len if x1 is None else x1
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        s = x0 + (x1 - x0) * i / n
        h.pane(mat, w, max(x0, s - wide / 2), min(x1, s + wide / 2), z0, z1, d)


def slats(h, w, z, hgt, mat="Frame", n=3, d=0.16, x0=0.0, x1=None):
    """A band of horizontal louvres."""
    x1 = w.len if x1 is None else x1
    for i in range(n):
        zz = z + hgt * i / n
        h.pane(mat, w, x0, x1, zz, zz + hgt / n * 0.55, d + 0.05 * i)


def corner_piers(h, f, z0, z1, size=0.9, mat="Metal", d=0.25):
    """Square corner piers hugging the four corners of Frame f, aligned with the tower."""
    for da in (-1, 1):
        for db in (-1, 1):
            a0, a1 = sorted((da * (f.L / 2 - size), da * (f.L / 2 + d)))
            b0, b1 = sorted((db * (f.W / 2 - size), db * (f.W / 2 + d)))
            f.prism(h, mat, a0, a1, b0, b1, z0, z1)


def mast(h, x, y, z0, z1, wide=0.5, mat="Metal", flood=True, fh=1.2):
    h.box(mat, x - wide / 2, x + wide / 2, y - wide / 2, y + wide / 2, z0, z1)
    if flood:
        h.box("Flood", x - wide * 0.7, x + wide * 0.7, y - wide * 0.7, y + wide * 0.7, z1, z1 + fh)


def slope_face_pts(base, apex, i, u, t, lift=1.0):
    A, B = base[i], base[(i + 1) % 4]
    x = A[0] + (B[0] - A[0]) * u
    y = A[1] + (B[1] - A[1]) * u
    z = A[2] + (B[2] - A[2]) * u
    px = apex[0] + (x - apex[0]) * (1 - t)
    py = apex[1] + (y - apex[1]) * (1 - t)
    pz = apex[2] + (z - apex[2]) * (1 - t)
    return (apex[0] + (px - apex[0]) * lift, apex[1] + (py - apex[1]) * lift, apex[2] + (pz - apex[2]) * lift)


def pyramid_roof(h, f, half_a, half_b, z0, z_apex, mat="Metal", band="White", tiers=4, ribs=2):
    """Four-sided pyramid with horizontal stepped bands and ribs up the slopes."""
    base = [(f.p(-half_a, -half_b, z0)), (f.p(half_a, -half_b, z0)), (f.p(half_a, half_b, z0)), (f.p(-half_a, half_b, z0))]
    apex = f.p(0, 0, z_apex)
    cx = sum(p[0] for p in base) / 4
    cy = sum(p[1] for p in base) / 4
    for i in range(4):
        A, B = base[i], base[(i + 1) % 4]
        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        out = (mx - cx, my - cy, 0.7)
        h.face(mat, [A, B, apex], out)
        for k in range(tiers):
            t0 = (k + 0.72) / tiers
            t1 = t0 + 0.5 / tiers
            h.face(band, [slope_face_pts(base, apex, i, 0.0, t0, 1.012), slope_face_pts(base, apex, i, 1.0, t0, 1.012),
                          slope_face_pts(base, apex, i, 1.0, t1, 1.012), slope_face_pts(base, apex, i, 0.0, t1, 1.012)], out)
        for k in range(ribs + 1):
            u = k / ribs
            du = 0.014
            h.face(band, [slope_face_pts(base, apex, i, max(0.0, u - du), 0.0, 1.016), slope_face_pts(base, apex, i, min(1.0, u + du), 0.0, 1.016),
                          slope_face_pts(base, apex, i, min(1.0, u + du), 1.0, 1.016), slope_face_pts(base, apex, i, max(0.0, u - du), 1.0, 1.016)], out)
    return base, apex


def fine_podium(h, s, G=10.0, wall="StoneDk", base_mat="Stone", shop=True, piers=0.42, cornice=0.55, colonnade=False):
    """Stone podium with a colonnade of piers, transomed shopfronts, deep cornice and roof terrace."""
    p = plan(s, least=0.2)
    h.shell(wall, p, 0, G)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane(base_mat, w, 0, w.len, 0, 0.85, 0.09)
        h.pane("Dark", w, 0, w.len, G - 0.9, G - 0.1, 0.07)
        n = max(1, round(w.len / 5.0))
        if shop:
            for i in range(n):
                a, b = w.len * i / n + piers * 0.7, w.len * (i + 1) / n - piers * 0.7
                h.pane("Frame", w, a - 0.12, b + 0.12, 1.15, G - 1.55, 0.09)
                h.pane("ShopCool" if i % 2 else "Shop", w, a, b, 1.25, G - 1.62, 0.12)
                h.pane("Frame", w, (a + b) / 2 - 0.06, (a + b) / 2 + 0.06, 1.25, G - 1.62, 0.16)
                h.pane("Frame", w, a, b, G - 1.85, G - 1.7, 0.16)
                if i % 3 == 0:
                    h.pane("Awning", w, a, b, G - 1.72, G - 1.58, 0.36)
        else:
            for i in range(n):
                a, b = w.len * i / n + 0.8, w.len * (i + 1) / n - 0.8
                h.pane(base_mat, w, a, b, 1.3, G - 1.5, 0.08)
                h.pane("GlassDk", w, (a + b) / 2 - 0.7, (a + b) / 2 + 0.7, 2.2, G - 2.0, 0.11)
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("Trim" if colonnade else wall, w, max(0.2, ss - piers / 2), min(w.len - 0.2, ss + piers / 2), 0.85, G - 0.85,
                   0.3 if colonnade else 0.2)
        h.pane("Trim", w, -0.15, w.len + 0.15, G - 1.05, G - cornice, 0.32)
        h.pane(wall, w, -0.3, w.len + 0.3, G - cornice, G - 0.1, 0.55)
        h.pane("Trim", w, -0.35, w.len + 0.35, G - 0.1, G + 0.15, 0.68)
    flat_roof(h, p, G + 0.15, rim=0.55, material="Roof")
    return p, walls


# ------------------------------------------------------------------ the tall towers
def canada_square(h, s):
    """One Canada Square (1991, 235 m): square stainless-steel and glass tower with corner piers,
    closely spaced vertical fins, a stepped louvred collar and a floodlit pyramid with mast and flag."""
    H = float(s.get("h") or 235.0)
    p0 = plan(s, least=0.2)
    G = 11.0
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.5, cornice=0.6)
    top = H - 31.0
    p = p0.buffer(-3.2)
    if p.is_empty or p.geom_type != "Polygon" or p.area < 250:
        p = p0
    h.shell("GlassDk", p, G + 0.15, top)
    walls = outer(h, p)
    nf = max(20, round((top - G - 0.15) / 3.7))
    for w in walls:
        if w.len < 1.2:
            continue
        curtain(h, w, G + 0.15, top, nf, bay=2.3, glass="GlassBlue", alt="GlassDk", spandrel="Metal", mullion="White",
                mullion_w=0.22, glass_frac=0.6, d=0.06, m_d=0.28, s_d=0.14)
        fins(h, w, G + 0.15, top, step=6.9, mat="White", wide=0.34, d=0.62)
        for k in range(0, nf + 1, 8):
            zz = G + 0.15 + k * (top - G - 0.15) / nf
            h.pane("White", w, 0, w.len, zz - 0.2, zz + 0.1, 0.46)
        h.pane("White", w, 0, w.len, top - 1.0, top + 0.2, 0.55)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    corner_piers(h, f, G + 0.15, top + 0.2, size=1.7, mat="Metal", d=0.36)
    # louvred collar
    col = 1.2
    f.prism(h, "Metal", -L / 2 - col, L / 2 + col, -W / 2 - col, W / 2 + col, top + 0.2, top + 2.4)
    cw = [f.side_wall(h, -L / 2 - col, L / 2 + col, W / 2 + col), f.side_wall(h, -L / 2 - col, L / 2 + col, -W / 2 - col),
          f.end_wall(h, L / 2 + col, -W / 2 - col, W / 2 + col), f.end_wall(h, -L / 2 - col, -W / 2 - col, W / 2 + col)]
    for w in cw:
        slats(h, w, top + 0.4, 1.75, mat="White", n=3, d=0.1)
    f.prism(h, "White", -L / 2 - col - 0.25, L / 2 + col + 0.25, -W / 2 - col - 0.25, W / 2 + col + 0.25, top + 2.4, top + 3.0)
    # stepped tiers carrying the pyramid
    tiers = ((2.0, top + 3.0, top + 5.6, "Metal"), (3.8, top + 5.6, top + 8.4, "White"), (5.4, top + 8.4, top + 10.8, "Metal"))
    for ins, za, zb, mat in tiers:
        f.prism(h, mat, -L / 2 + ins, L / 2 - ins, -W / 2 + ins, W / 2 - ins, za, zb)
        for w in (f.side_wall(h, -L / 2 + ins, L / 2 - ins, W / 2 - ins), f.end_wall(h, L / 2 - ins, -W / 2 + ins, W / 2 - ins)):
            h.pane("White", w, 0, w.len, za + 0.35, zb - 0.3, 0.12)
    # floodlit stainless pyramid, pyramid light, mast and flag
    pa = L / 2 - 5.4
    pb = W / 2 - 5.4
    z_base = top + 10.8
    apex_z = H - 2.5
    base, apex = pyramid_roof(h, f, pa, pb, z_base, apex_z, mat="Metal", band="White", tiers=5, ribs=2)
    f.prism(h, "Flood", -1.9, 1.9, -1.9, 1.9, apex_z - 1.2, apex_z + 1.6)
    f.prism(h, "Trim", -2.3, 2.3, -2.3, 2.3, apex_z + 1.6, apex_z + 2.1)
    h.box("Steel", c.x - 0.17, c.x + 0.17, c.y - 0.17, c.y + 0.17, apex_z + 2.1, H + 14.0)
    a = f.p(0, 0.2, 0)
    face2(h, "SignRed", [(a[0], a[1], H + 13.0), (a[0] + v.x * 3.4, a[1] + v.y * 3.4, H + 11.4),
                         (a[0] + v.x * 3.4, a[1] + v.y * 3.4, H + 10.4), (a[0], a[1], H + 12.0)], (u.x, u.y, 0.0))
    label(h, outer(h, p0), "ONE CANADA SQUARE", G - 2.0, 0.8, mat="Board", letters="DarkBlue", frac=0.5)


def hsbc(h, s):
    """8 Canada Square (HSBC, 2002, 200 m): glass tower with dense white sunshade bands, vertical
    fins, a glazed crown, twin lift-overrun towers with tall masts, and the HSBC sign near the top."""
    H = float(s.get("h") or 200.0)
    p0 = plan(s, least=0.2)
    G = 10.5
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    top = H - 13.0
    p, walls = shaft(h, s, top, inset=4.0, mat="GlassBlue", band="Frame", spandrel="White", G=G, floor=3.9, bay=2.6)
    for w in walls:
        if w.len < 1.2:
            continue
        nf = max(20, round((top - G - 0.15) / 3.9))
        fh = (top - G - 0.15) / nf
        for k in range(nf):
            zz = G + 0.15 + k * fh + fh * 0.76
            h.pane("White", w, 0, w.len, zz, zz + 0.36, 0.3)
            h.pane("Frame", w, 0, w.len, zz - 0.14, zz, 0.17)
        fins(h, w, G + 0.15, top, step=5.2, mat="Frame", wide=0.22, d=0.34)
        h.pane("White", w, 0, w.len, top - 0.9, top + 0.25, 0.42)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    # glazed roof structure and twin lift-overrun towers
    f.prism(h, "Frame", -L / 2 * 0.94, L / 2 * 0.94, -W / 2 * 0.94, W / 2 * 0.94, top + 0.25, top + 3.4)
    f.prism(h, "GlassBlue", -L / 2 * 0.94 - 0.12, L / 2 * 0.94 + 0.12, -W / 2 * 0.94 - 0.12, W / 2 * 0.94 + 0.12, top + 1.3, top + 2.2)
    for w in (f.side_wall(h, -L / 2 * 0.94, L / 2 * 0.94, W / 2 * 0.94), f.side_wall(h, -L / 2 * 0.94, L / 2 * 0.94, -W / 2 * 0.94)):
        slats(h, w, top + 0.5, 2.5, mat="White", n=4, d=0.06)
    for sgn in (-1, 1):
        ax = sgn * L * 0.31
        f.prism(h, "Frame", ax - 3.4, ax + 3.4, -W * 0.24, W * 0.24, top + 3.4, H - 1.5)
        f.prism(h, "GlassBlue", ax - 2.8, ax + 2.8, -W * 0.24 - 0.1, W * 0.24 + 0.1, top + 5.0, top + 5.9)
        f.prism(h, "White", ax - 3.6, ax + 3.6, -W * 0.26, W * 0.26, H - 1.5, H + 1.2)
        x, y, _ = f.p(ax, 0, 0)
        mast(h, x, y, H + 1.2, H + 16.0, wide=0.6)
    f.prism(h, "Vent", -L * 0.16, L * 0.16, -W * 0.16, W * 0.16, top + 3.4, top + 6.4)
    f.prism(h, "Duct", -L * 0.1, L * 0.1, -W * 0.09, W * 0.09, top + 6.4, top + 7.3)
    w = max(walls, key=lambda q: q.len)
    h.text(w, w.len / 2, top - 15.0, 3.1, "HSBC", "White", 0.26, most=min(w.len - 6, 16.0))
    label(h, outer(h, p0), "8 CANADA SQUARE", G - 2.0, 0.8, frac=0.3)


def citi(h, s):
    """25 Canada Square (Citigroup Centre, 2001, 200 m): blue glass tower with dense silver
    spandrel bands, dark corner pilasters, a crown of angled fins and the red citi sign."""
    H = float(s.get("h") or 200.0)
    p0 = plan(s, least=0.2)
    G = 10.5
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    top = H - 12.0
    p, walls = shaft(h, s, top, inset=5.0, mat="GlassBlue", band="Frame", spandrel="White", G=G, floor=3.9, bay=2.8)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("GlassDk", w, 0, 1.0, G + 0.15, top, 0.14)
        h.pane("GlassDk", w, w.len - 1.0, w.len, G + 0.15, top, 0.14)
        h.pane("Frame", w, 0.6, 1.3, G + 0.15, top, 0.32)
        h.pane("Frame", w, w.len - 1.3, w.len - 0.6, G + 0.15, top, 0.32)
        nf = max(20, round((top - G - 0.15) / 3.9))
        fh = (top - G - 0.15) / nf
        for k in range(nf):
            zz = G + 0.15 + k * fh + fh * 0.77
            h.pane("Frame", w, 0, w.len, zz, zz + 0.32, 0.24)
            h.pane("White", w, 0, w.len, zz + 0.32, zz + 0.42, 0.14)
        fins(h, w, G + 0.15, top, step=8.4, mat="White", wide=0.18, d=0.4)
        h.pane("Frame", w, 0, w.len, top - 0.9, top + 0.3, 0.5)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    # crown: collar, glazed lantern and sloped fin blades leaning to the mast
    f.prism(h, "Metal", -L / 2 * 0.9, L / 2 * 0.9, -W / 2 * 0.9, W / 2 * 0.9, top + 0.3, top + 3.6)
    f.prism(h, "GlassBlue", -L / 2 * 0.9 - 0.12, L / 2 * 0.9 + 0.12, -W / 2 * 0.9 - 0.12, W / 2 * 0.9 + 0.12, top + 1.5, top + 2.4)
    for w in (f.side_wall(h, -L / 2 * 0.9, L / 2 * 0.9, W / 2 * 0.9), f.side_wall(h, -L / 2 * 0.9, L / 2 * 0.9, -W / 2 * 0.9)):
        slats(h, w, top + 0.6, 2.6, mat="White", n=4, d=0.06)
    for da in (-1, 1):
        for db in (-1, 1):
            x, y, _ = f.p(da * L * 0.41, db * W * 0.41, 0)
            h.box("Metal", x - 0.5, x + 0.5, y - 0.5, y + 0.5, top + 0.3, H + 5.5)
            h.box("White", x - 0.34, x + 0.34, y - 0.34, y + 0.34, H + 5.5, H + 7.5)
    # angled crown fins along the long sides
    for sgn in (-1, 1):
        for k in range(-3, 4):
            a0 = k * L * 0.1
            x0_, y0_, _ = f.p(a0, sgn * W * 0.42, 0)
            x1_, y1_, _ = f.p(a0 - sgn * 0, sgn * W * 0.3, 0)
            h.solid("White", [(x0_ - 0.16, y0_ - 0.16, top + 3.6), (x0_ + 0.16, y0_ - 0.16, top + 3.6), (x0_ + 0.16, y0_ + 0.16, top + 3.6), (x0_ - 0.16, y0_ + 0.16, top + 3.6),
                              (x1_ - 0.16, y1_ - 0.16, H - 1.0), (x1_ + 0.16, y1_ - 0.16, H - 1.0), (x1_ + 0.16, y1_ + 0.16, H - 1.0), (x1_ - 0.16, y1_ + 0.16, H - 1.0)],
                    [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    f.prism(h, "Vent", -L * 0.15, L * 0.15, -W * 0.14, W * 0.14, top + 3.6, top + 6.6)
    w = max(walls, key=lambda q: q.len)
    h.pane("DarkBlue", w, w.len / 2 - 7.5, w.len / 2 + 7.5, top - 17.0, top - 9.5, 0.34)
    h.text(w, w.len / 2, top - 15.8, 5.0, "citi", "SignRed", 0.42, most=min(w.len - 8, 11.0))
    label(h, outer(h, p0), "25 CANADA SQUARE", G - 2.0, 0.8, frac=0.55)


def churchill(h, s):
    """One Churchill Place (Barclays, 2005, 156 m): glass tower with dense white floor bands,
    a sloping wedge crown rising to the prow, and the bank's name on the high end."""
    H = float(s.get("h") or 156.0)
    p0 = plan(s, least=0.2)
    G = 11.0
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    top = H - 22.0
    p, walls = shaft(h, s, top, inset=8.0, mat="GlassBlue", band="Frame", spandrel="White", G=G, floor=4.1, bay=3.1)
    for w in walls:
        if w.len < 1.2:
            continue
        nf = max(18, round((top - G - 0.15) / 4.1))
        fh = (top - G - 0.15) / nf
        for k in range(nf):
            zz = G + 0.15 + k * fh + fh * 0.77
            h.pane("White", w, 0, w.len, zz, zz + 0.34, 0.3)
            h.pane("Frame", w, 0, w.len, zz - 0.12, zz, 0.16)
        fins(h, w, G + 0.15, top, step=6.2, mat="Frame", wide=0.2, d=0.32)
        h.pane("White", w, 0, w.len, top - 0.9, top + 0.3, 0.45)
    c, u, v, L, W = rect_of(p, 0.6)
    f = Frame(c, u, L, W)
    wedge_cap(h, f, -L / 2, L / 2, -W / 2, W / 2, top, H, mat="GlassBlue", rib="White")
    # high end: name band and the projecting white prow fin with mast
    we = f.end_wall(h, L / 2 + 0.14, -W * 0.34, W * 0.34)
    if we.len > 8.0:
        h.pane("DarkBlue", we, 0, we.len, H - 17.0, H - 13.6, 0.16)
        h.text(we, we.len / 2, H - 16.6, 2.7, "BARCLAYS", "White", 0.22, most=we.len - 2.6)
    x, y, _ = f.p(L / 2 + 0.6, 0, 0)
    h.box("White", x - 0.55, x + 0.55, y - 0.55, y + 0.55, top + 2.0, H + 5.5)
    h.box("Flood", x - 0.68, x + 0.68, y - 0.68, y + 0.68, H + 5.5, H + 6.5)
    f.prism(h, "Vent", -L * 0.18, L * 0.18, -W * 0.16, W * 0.16, top + 0.2, top + 1.2)
    label(h, outer(h, p0), "ONE CHURCHILL PLACE", G - 2.0, 0.8, frac=0.3)


def upperbank(h, s):
    """10 Upper Bank Street (Clifford Chance, 2003, 151 m): broad glass tower with dense curtain
    wall, white fins, a stepped louvred crown and tall corner fins."""
    H = float(s.get("h") or 151.0)
    p0 = plan(s, least=0.2)
    G = 13.0
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.5)
    top = H - 13.0
    p, walls = shaft(h, s, top, inset=13.0, mat="Glass", band="Frame", spandrel="GlassBlue", G=G, floor=3.9, bay=3.0)
    for w in walls:
        if w.len < 1.2:
            continue
        curtain(h, w, G + 0.15, top, max(18, round((top - G - 0.15) / 3.9)), bay=2.2, glass="GlassBlue", alt="Glass",
                spandrel="Frame", mullion="White", mullion_w=0.14, glass_frac=0.74, d=0.06, m_d=0.2, s_d=0.11)
        nf = max(18, round((top - G - 0.15) / 3.9))
        fh = (top - G - 0.15) / nf
        for k in range(0, nf, 3):
            zz = G + 0.15 + k * fh
            h.pane("White", w, 0, w.len, zz, zz + 0.22, 0.34)
        h.pane("White", w, 0, w.len, top - 0.9, top + 0.3, 0.45)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    f.prism(h, "Frame", -L / 2 * 0.76, L / 2 * 0.76, -W / 2 * 0.76, W / 2 * 0.76, top + 0.3, top + 6.2)
    f.prism(h, "GlassBlue", -L / 2 * 0.76 - 0.12, L / 2 * 0.76 + 0.12, -W / 2 * 0.76 - 0.12, W / 2 * 0.76 + 0.12, top + 2.0, top + 2.9)
    for w in (f.side_wall(h, -L / 2 * 0.76, L / 2 * 0.76, W / 2 * 0.76), f.side_wall(h, -L / 2 * 0.76, L / 2 * 0.76, -W / 2 * 0.76)):
        slats(h, w, top + 0.8, 4.6, mat="Frame", n=5, d=0.06)
    for da in (-1, 1):
        for db in (-1, 1):
            x, y, _ = f.p(da * L * 0.41, db * W * 0.41, 0)
            h.box("White", x - 0.5, x + 0.5, y - 0.5, y + 0.5, top + 0.3, H + 6.5)
            h.box("Flood", x - 0.62, x + 0.62, y - 0.62, y + 0.62, H + 6.5, H + 7.3)
    f.prism(h, "Vent", -L * 0.22, L * 0.22, -W * 0.18, W * 0.18, top + 6.2, top + 8.8)
    label(h, outer(h, p0), "10 UPPER BANK STREET", G - 2.0, 0.8, frac=0.5)


def bank25(h, s):
    """25 Bank Street (JPMorgan, 2003, 153 m): glass tower with a sloping crown, mast, J.P. MORGAN
    sign and a set-back louvred plant screen."""
    H = float(s.get("h") or 153.0)
    p0 = plan(s, least=0.2)
    G = 11.0
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    top = H - 15.0
    p, walls = shaft(h, s, top, inset=11.0, mat="GlassBlue", band="Frame", spandrel="White", G=G, floor=3.9, bay=3.0)
    for w in walls:
        if w.len < 1.2:
            continue
        nf = max(18, round((top - G - 0.15) / 3.9))
        fh = (top - G - 0.15) / nf
        for k in range(nf):
            zz = G + 0.15 + k * fh + fh * 0.78
            h.pane("White", w, 0, w.len, zz, zz + 0.32, 0.26)
        fins(h, w, G + 0.15, top, step=6.0, mat="Frame", wide=0.2, d=0.36)
        h.pane("White", w, 0, w.len, top - 0.9, top + 0.3, 0.45)
    c, u, v, L, W = rect_of(p, 0.6)
    f = Frame(c, u, L, W)
    wedge_cap(h, f, -L / 2, L / 2, -W / 2, W / 2, top, H, mat="GlassBlue", rib="White")
    x, y, _ = f.p(L * 0.36, 0, 0)
    mast(h, x, y, H - 0.5, H + 12.0, wide=0.5)
    f.prism(h, "Vent", -L * 0.2, L * 0.2, -W * 0.2, W * 0.2, top, top + 2.0)
    w = max(walls, key=lambda q: q.len)
    h.pane("DarkBlue", w, w.len / 2 - 8.6, w.len / 2 + 8.6, top - 11.0, top - 7.6, 0.3)
    h.text(w, w.len / 2, top - 10.6, 2.5, "J.P. MORGAN", "White", 0.22, most=min(w.len - 6, 17.0))
    label(h, outer(h, p0), "25 BANK STREET", G - 2.0, 0.8, frac=0.5)


def bank40(h, s):
    """40 Bank Street (2003, 153 m): rounded glass tower on cylindrical corner piers, dense white
    floor bands, a set-back lantern and mast."""
    H = float(s.get("h") or 153.0)
    p0 = plan(s, least=0.2)
    G = 10.5
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    top = H - 11.5
    p, walls = shaft(h, s, top, inset=4.0, mat="GlassBlue", band="Frame", spandrel="White", G=G, floor=3.9, bay=2.8)
    for w in walls:
        if w.len < 1.2:
            continue
        nf = max(18, round((top - G - 0.15) / 3.9))
        fh = (top - G - 0.15) / nf
        for k in range(nf):
            zz = G + 0.15 + k * fh + fh * 0.77
            h.pane("White", w, 0, w.len, zz, zz + 0.34, 0.28)
        fins(h, w, G + 0.15, top, step=5.6, mat="Frame", wide=0.22, d=0.34)
        h.pane("White", w, 0, w.len, top - 0.9, top + 0.3, 0.45)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    # cylindrical corner piers (the rounded corners of the tower)
    for da in (-1, 1):
        for db in (-1, 1):
            x, y, _ = f.p(da * (L / 2 - 0.4), db * (W / 2 - 0.4), 0)
            ring = h.ngon(10, 1.7, x, y)
            h.prism("Frame", ring, G + 0.15, top)
            for k in range(0, max(18, round((top - G) / 3.9)) + 1, 2):
                zz = G + 0.15 + k * (top - G - 0.15) / max(18, round((top - G) / 3.9))
                h.prism("White", h.ngon(10, 1.85, x, y), zz, min(top, zz + 0.3))
    f.prism(h, "Frame", -L / 2 * 0.74, L / 2 * 0.74, -W / 2 * 0.74, W / 2 * 0.74, top + 0.3, top + 5.4)
    f.prism(h, "GlassBlue", -L / 2 * 0.74 - 0.12, L / 2 * 0.74 + 0.12, -W / 2 * 0.74 - 0.12, W / 2 * 0.74 + 0.12, top + 1.7, top + 2.6)
    for w in (f.side_wall(h, -L / 2 * 0.74, L / 2 * 0.74, W / 2 * 0.74), f.side_wall(h, -L / 2 * 0.74, L / 2 * 0.74, -W / 2 * 0.74)):
        slats(h, w, top + 0.7, 4.2, mat="Frame", n=4, d=0.06)
    f.prism(h, "Vent", -L * 0.16, L * 0.16, -W * 0.14, W * 0.14, top + 5.4, top + 7.4)
    x, y, _ = f.p(0, 0, 0)
    mast(h, x, y, top + 7.4, H + 10.5, wide=0.45)
    label(h, outer(h, p0), "40 BANK STREET", G - 2.0, 0.8, frac=0.5)


def westindia(h, s):
    """1 West India Quay (2004, 111 m): a slender glass-and-aluminium tower with white floor bands
    and a knife-edge sloping top with aluminium blades, rising behind a four-storey brick hotel
    wing with sash windows, stone bands, hipped slate roof, dormers and chimneys."""
    H = float(s.get("h") or 111.0)
    p0 = plan(s, least=0.2)
    G = 8.0
    h.shell("StoneDk", p0, 0, G)
    walls0 = outer(h, p0)
    for w in walls0:
        if w.len < 1.0:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.7, 0.08)
        h.pane("ShopCool", w, 0.6, w.len - 0.6, 1.3, G - 1.4, 0.1)
        n = max(1, round(w.len / 4.4))
        for i in range(n + 1):
            ss = 0.6 + (w.len - 1.2) * i / n
            h.pane("Trim", w, max(0.3, ss - 0.16), min(w.len - 0.3, ss + 0.16), 1.3, G - 1.3, 0.18)
        h.pane("Trim", w, -0.2, w.len + 0.2, G - 1.0, G - 0.3, 0.36)
        h.pane("Stone", w, -0.25, w.len + 0.25, G - 0.3, G + 0.15, 0.48)
    flat_roof(h, p0, G + 0.15, rim=0.4, material="Roof")
    # brick hotel wing over the western part of the plot
    wing = p0.buffer(-1.2)
    if not wing.is_empty and wing.geom_type == "Polygon":
        c0, u0, L0, W0 = axes(p0)
        f0 = Frame(c0, u0, L0, W0)
        LW = L0 * 0.56
        rect = f0.rect(-L0 / 2 + 1.2, -L0 / 2 + 1.2 + LW, -W0 / 2 + 1.6, W0 / 2 - 1.6)
        from shapely.geometry import Polygon
        wp = Polygon(rect).buffer(-0.8)
        if not wp.is_empty and wp.geom_type == "Polygon":
            Hw = 23.0
            h.shell("Brick", wp, G + 0.15, Hw)
            for w in outer(h, wp):
                if w.len < 1.2:
                    continue
                h.pane("Stone", w, 0, w.len, G + 0.15, G + 0.9, 0.1)
                for zc in (G + 5.1, G + 9.0):
                    h.pane("Stone", w, 0, w.len, zc, zc + 0.35, 0.14)
                n = max(2, round(w.len / 3.4))
                for f in range(4):
                    z0 = G + 1.6 + f * 3.95
                    for i in range(n):
                        ss = w.len * (i + 0.5) / n
                        window(h, w, ss, 0.68, z0, z0 + 2.05, frame="Frame", glass="Glass", trim="Stone")
                for i in range(n + 1):
                    ss = w.len * i / n
                    h.pane("BrickDk", w, max(0.0, ss - 0.28), min(w.len, ss + 0.28), G + 0.15, Hw, 0.1)
                h.pane("Trim", w, 0, w.len, Hw - 0.6, Hw + 0.1, 0.34)
            # pitched slate roof with dormers and chimney stacks
            try:
                h.roof("Slate", wp.buffer(0.5), Hw + 0.35, slope=0.85, eaves=0.45, wall="Brick", top="Slate")
            except Exception:
                flat_roof(h, wp, Hw + 0.15, rim=0.6, material="Slate")
            cw, uw, _vw, Lw, Ww = rect_of(wp, 0)
            fw = Frame(cw, uw, Lw, Ww)
            for k in (-1, 1):
                for j in (-0.3, 0.1, 0.42):
                    a = Lw * j
                    x, y, _ = fw.p(a, k * Ww * 0.3, Hw + 1.4)
                    h.box("Brick", x - 0.6, x + 0.58, y - 0.45, y + 0.45, Hw + 0.8, Hw + 2.7)
                    h.box("Roof", x - 0.7, x + 0.68, y - 0.55, y + 0.55, Hw + 2.7, Hw + 2.95)
            for a in (-Lw * 0.22, Lw * 0.3):
                x, y, _ = fw.p(a, Ww * 0.24, Hw + 1.0)
                h.box("BrickDk", x - 0.9, x + 0.9, y - 0.55, y + 0.55, Hw + 2.6, Hw + 4.8)
                h.box("Stone", x - 1.0, x + 1.0, y - 0.65, y + 0.65, Hw + 4.8, Hw + 5.15)
    top = H - 24.0
    p, walls = shaft(h, s, top, inset=4.5, mat="Glass", band="White", spandrel="Metal", G=G + 0.15, floor=3.5, bay=2.6)
    for w in walls:
        if w.len < 1.2:
            continue
        nf = max(18, round((top - G - 0.15) / 3.5))
        fh = (top - G - 0.15) / nf
        for k in range(nf):
            zz = G + 0.15 + k * fh + fh * 0.78
            h.pane("White", w, 0, w.len, zz, zz + 0.3, 0.26)
        fins(h, w, G + 0.15, top, step=5.2, mat="Metal", wide=0.18, d=0.34)
        h.pane("White", w, 0, w.len, top - 0.9, top + 0.3, 0.42)
    c, u, v, L, W = rect_of(p, 0.4)
    f = Frame(c, u, L, W)
    wedge_cap(h, f, -L / 2, L / 2, -W / 2, W / 2, top, H, mat="GlassBlue", rib="White")
    # tall aluminium blades on the high edge
    for bb in (-W / 2, W / 2, -W * 0.17, W * 0.17):
        x0, y0, _ = f.p(L / 2, bb, 0)
        h.box("Metal", x0 - 0.3, x0 + 0.3, y0 - 0.3, y0 + 0.3, top, H + 6.0)
    f.prism(h, "Vent", -L * 0.2, L * 0.2, -W * 0.18, W * 0.18, top, top + 1.8)
    label(h, outer(h, p0), "1 WEST INDIA QUAY", G - 0.9, 0.7, frac=0.72)


# ------------------------------------------------------------------ the estate's lower buildings
def arch_z(b, W, ze, rise):
    return ze + rise * math.cos(math.pi * b / W)


def crossrail(h, s):
    """Crossrail Place (2015): the long ship-like building over the North Dock, home of Canary
    Wharf's Elizabeth line station: timber-and-stone base with glazed shops, a glazed barrel vault
    wrapped in a timber diagrid with heavy transverse arches, and the roof garden along the ridge."""
    p = plan(s, least=0.2)
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    L, W = long - 2.0, wide - 1.5
    ze, rise = 6.4, 10.8
    h.shell("StoneDk", p, 0, ze)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.9, 0.08)
        h.pane("ShopCool", w, 0.6, w.len - 0.6, 1.5, 4.7, 0.09)
        n = max(1, round(w.len / 4.2))
        for i in range(n + 1):
            ss = 0.6 + (w.len - 1.2) * i / n
            h.pane("WoodDk", w, max(0.3, ss - 0.22), min(w.len - 0.3, ss + 0.22), 1.5, 4.7, 0.16)
        h.pane("Frame", w, 0.6, w.len - 0.6, 3.05, 3.2, 0.14)
        h.pane("Wood", w, 0, w.len, 4.7, ze + 0.45, 0.3)
        h.pane("WoodDk", w, 0, w.len, ze + 0.15, ze + 0.3, 0.34)
    flat_roof(h, p, ze, rim=0.35, material="Roof")
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len * 0.25, 4.95, 1.05, "CROSSRAIL PLACE", "Board", "DarkBlue", wide=min(w.len * 0.4, 15.0))
    sign(h, w, w.len * 0.68, 4.95, 1.05, "ELIZABETH LINE", "Board", "DarkBlue", wide=min(w.len * 0.28, 11.0))
    # the barrel vault: continuous glazing, dense white grid, timber diagrid diamonds, heavy arches
    na, nb = 26, 10
    bs = [-W / 2 + W * i / nb for i in range(nb + 1)]
    aas = [-L / 2 + L * i / na for i in range(na + 1)]

    def surf(a, b, off=0.0):
        k = math.sin(math.pi * b / W)
        ln = math.hypot(k * 0.78, 1.0)
        return f.p(a, b + off * k * 0.78 / ln, arch_z(b, W, ze, rise) + off / ln)

    for i in range(nb):
        for j in range(na):
            quad = [surf(aas[j], bs[i]), surf(aas[j + 1], bs[i]), surf(aas[j + 1], bs[i + 1]), surf(aas[j], bs[i + 1])]
            face2(h, "ShopCool", quad)
    # light longitudinal purlins
    for b in bs:
        for j in range(na):
            q0, q1 = surf(aas[j], b, 0.07), surf(aas[j + 1], b, 0.07)
            face2(h, "Frame", [q0, q1, surf(aas[j + 1], b, 0.22), surf(aas[j], b, 0.22)])
    # diagonal timber lattice in both directions (the diagrid of diamonds)
    for j in range(na):
        for i in range(nb):
            a0, a1 = aas[j], aas[j + 1]
            b0, b1 = bs[i], bs[i + 1]
            face2(h, "Wood", [surf(a0, b0, 0.16), surf(a1, b1, 0.16), surf(a1, b1, 0.4), surf(a0, b0, 0.4)])
            face2(h, "WoodDk", [surf(a0, b1, 0.18), surf(a1, b0, 0.18), surf(a1, b0, 0.42), surf(a0, b1, 0.42)])
    # heavy transverse timber arches every sixth frame and slimmer ribs between
    for k, a in enumerate(aas):
        heavy = k % 5 == 0
        wd = 0.55 if heavy else 0.2
        for i in range(nb):
            q0, q1 = surf(a, bs[i], 0.3), surf(a, bs[i + 1], 0.3)
            face2(h, "WoodDk" if heavy else "Wood", [q0, q1, surf(a, bs[i + 1], 0.3 + wd), surf(a, bs[i], 0.3 + wd)])
    # glazed and timber-clad ends with the name boards
    for a in (-L / 2, L / 2):
        out_dir = (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0)
        pts = [f.p(a, -W / 2, ze)] + [f.p(a, b, arch_z(b, W, ze, rise)) for b in bs] + [f.p(a, W / 2, ze)]
        face2(h, "GlassBlue", pts, out_dir)
        keel = [f.p(a, -W * 0.46, ze), f.p(a, -W * 0.3, ze + rise * 0.62), f.p(a, 0, ze + rise),
                f.p(a, W * 0.3, ze + rise * 0.62), f.p(a, W * 0.46, ze)]
        face2(h, "Wood", keel, out_dir)
        for bb in (-W * 0.3, W * 0.3):
            p0 = f.p(a, bb, ze)
            p1 = f.p(a, bb, arch_z(bb, W, ze, rise))
            h.solid("WoodDk", [(p0[0] - 0.3, p0[1] - 0.3, ze), (p0[0] + 0.3, p0[1] + 0.3, ze), (p0[0] + 0.3, p0[1] + 0.3, arch_z(bb, W, ze, rise)),
                               (p0[0] - 0.3, p0[1] - 0.3, arch_z(bb, W, ze, rise))], [(0, 1, 2, 3)])
        we = f.end_wall(h, a + (0.35 if a > 0 else -0.35), -W * 0.24, W * 0.24)
        if we.len > 4.0:
            h.pane("Board", we, 0.3, we.len - 0.3, ze + 1.1, ze + 2.4, 0.12)
            h.text(we, we.len / 2, ze + 1.35, 0.85, "CROSSRAIL PLACE", "DarkBlue", 0.2, most=we.len - 1.2)
    # the roof garden along the ridge: timber deck, lawns, paths, shrubs and trees
    deck_w = 4.6
    for k in range(na):
        a0, a1 = aas[k], aas[k + 1]
        face2(h, "Path" if k % 2 else "Wood", [f.p(a0, -deck_w / 2, ze + rise - 0.05), f.p(a1, -deck_w / 2, ze + rise - 0.05),
                                                f.p(a1, deck_w / 2, ze + rise - 0.05), f.p(a0, deck_w / 2, ze + rise - 0.05)])
    for k in range(0, na, 2):
        a = aas[k] + L / na * 0.5
        face2(h, "Leaf", [f.p(a - 3.2, -2.1, ze + rise + 0.02), f.p(a + 3.2, -2.1, ze + rise + 0.02),
                          f.p(a + 3.2, 2.1, ze + rise + 0.02), f.p(a - 3.2, 2.1, ze + rise + 0.02)])
    for k in range(10):
        a = -L / 2 + 14 + k * (L - 28) / 9
        for sgn in (-1, 1):
            ring = [f.p(a + sgn * 1.6 + 1.5 * math.cos(t), sgn * 2.9 + 1.0 * math.sin(t))[:2] for t in [i * math.pi / 5 for i in range(10)]]
            h.prism("Leaf" if (k + sgn) % 2 else "LeafLt", ring, ze + rise - 0.2, ze + rise + 0.95)
        if k % 2 == 0:
            tx, ty, _ = f.p(a, 0.0, 0)
            h.prism("Trunk", h.ngon(6, 0.2, tx, ty), ze + rise - 0.1, ze + rise + 2.5)
            h.cone("Leaf", [(tx + 1.6 * math.cos(t), ty + 1.6 * math.sin(t), ze + rise + 2.5) for t in [i * math.pi / 3 for i in range(6)]], (tx, ty, ze + rise + 5.4))
            h.cone("LeafLt", [(tx + 1.05 * math.cos(t), ty + 1.05 * math.sin(t), ze + rise + 3.6) for t in [i * math.pi / 3 for i in range(6)]], (tx, ty, ze + rise + 6.2))
    # glass balustrade along both edges of the roof garden
    for sgn in (-1, 1):
        for k in range(na):
            face2(h, "Net", [f.p(aas[k], sgn * deck_w / 2, ze + rise), f.p(aas[k + 1], sgn * deck_w / 2, ze + rise),
                             f.p(aas[k + 1], sgn * deck_w / 2, ze + rise + 1.05), f.p(aas[k], sgn * deck_w / 2, ze + rise + 1.05)])
            q0 = f.p(aas[k], sgn * deck_w / 2, ze + rise + 1.05)
            q1 = f.p(aas[k + 1], sgn * deck_w / 2, ze + rise + 1.06)
            h.solid("Steel", [(q0[0], q0[1], q0[2]), (q1[0], q1[1], q1[2]), (q1[0], q1[1], q1[2] + 0.12), (q0[0], q0[1], q0[2] + 0.12)], [(0, 1, 2, 3)])
        for k in range(0, na + 1, 2):
            q = f.p(aas[k], sgn * deck_w / 2, ze + rise)
            h.box("Steel", q[0] - 0.06, q[0] + 0.06, q[1] - 0.06, q[1] + 0.06, ze + rise, ze + rise + 1.15)


def dlr(h, s):
    """Canary Wharf DLR station (1991): raised deck on columns under a pale glazed barrel-vault
    canopy with a fine white grid, red-brown structural arches, platforms, tracks, benches,
    information screens and blue DLR roundels with the station name boards at both ends."""
    p = plan(s, least=0.2)
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    L, W = long - 8.0, wide - 2.0
    half = W / 2
    ze, zr = 7.0, 14.2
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
    # platforms with yellow tactile edges and platform furniture
    plats = [(-half + 0.4, -6.1), (-4.0, -1.0), (1.0, 4.0), (6.1, half - 0.4)]
    for b0, b1 in plats:
        f.prism(h, "Stone", -L / 2 + 1.0, L / 2 - 1.0, b0, b1, ze - 0.2, ze + 0.92)
        f.prism(h, "Path", -L / 2 + 1.0, L / 2 - 1.0, b0, b1, ze + 0.92, ze + 0.98)
        for edge in (b0, b1):
            nb = edge + (0.18 if abs(edge - b0) > abs(edge - b1) else -0.18)
            f.prism(h, "Yellow", -L / 2 + 1.0, L / 2 - 1.0, nb - 0.16, nb + 0.16, ze + 0.98, ze + 1.0)
        midb = (b0 + b1) / 2
        if b1 - b0 > 2.4:
            for a in (-L * 0.28, 0.0, L * 0.28):
                f.prism(h, "Wood", a - 1.5, a + 1.5, midb - 0.32, midb + 0.32, ze + 1.3, ze + 1.38)
                for db in (-1.25, 1.25):
                    f.prism(h, "Steel", a + db - 0.07, a + db + 0.07, midb - 0.3, midb + 0.3, ze + 0.98, ze + 1.3)
                f.prism(h, "Steel", a - 1.45, a + 1.45, midb + 0.26, midb + 0.32, ze + 1.38, ze + 1.85)
            for a in (-L * 0.12, L * 0.16):
                f.prism(h, "Steel", a - 0.1, a + 0.1, midb - 0.1, midb + 0.1, ze + 0.98, ze + 2.4)
                f.prism(h, "DarkBlue", a - 0.7, a + 0.7, midb - 0.08, midb + 0.08, ze + 2.3, ze + 3.0)
                f.prism(h, "ShopCool", a - 0.62, a + 0.62, midb - 0.11, midb + 0.11, ze + 2.37, ze + 2.93)
                h.pane("Board", h.wall(f.p(a - 0.7, midb - 0.12)[:2], f.p(a + 0.7, midb - 0.12)[:2]), 0.0, 1.4, ze + 2.38, ze + 2.9, 0.0)
    # the glazed canopy
    nb, na = 10, 26
    bs = [-half + W * i / nb for i in range(nb + 1)]
    aas = [-L / 2 + L * i / na for i in range(na + 1)]
    rise = zr - ze

    def surf(a, b, off=0.0):
        k = math.sin(math.pi * b / W)
        ln = math.hypot(k * 0.7, 1.0)
        return f.p(a, b + off * k * 0.7 / ln, arch_z(b, W, ze, rise) + off / ln)

    for i in range(nb):
        for j in range(na):
            quad = [surf(aas[j], bs[i]), surf(aas[j + 1], bs[i]), surf(aas[j + 1], bs[i + 1]), surf(aas[j], bs[i + 1])]
            face2(h, "ShopCool", quad)
    # fine white grid: longitudinal and transverse members
    for k, a in enumerate(aas):
        heavy = k % 4 == 0
        rib = "Red" if heavy else "Trim"
        wd = 0.4 if heavy else 0.14
        for i in range(nb):
            q0, q1 = surf(a, bs[i], 0.1), surf(a, bs[i + 1], 0.1)
            face2(h, rib, [q0, q1, surf(a, bs[i + 1], 0.1 + wd), surf(a, bs[i], 0.1 + wd)])
    for b in bs:
        for j in range(na):
            q0, q1 = surf(aas[j], b, 0.08), surf(aas[j + 1], b, 0.08)
            face2(h, "Trim", [q0, q1, surf(aas[j + 1], b, 0.2), surf(aas[j], b, 0.2)])
    # eaves gutters along both sides
    for b in (-half, half):
        for j in range(na):
            q0, q1 = surf(aas[j], b, 0.05), surf(aas[j + 1], b, 0.05)
            face2(h, "Trim", [q0, q1, surf(aas[j + 1], b, 0.3), surf(aas[j], b, 0.3)])
    f.prism(h, "White", -L / 2, L / 2, -0.24, 0.24, zr - 0.12, zr + 0.34)
    # glazed end screens with the station name and blue DLR roundel
    for a in (-L / 2, L / 2):
        pts = [f.p(a, -half, ze - 0.7)] + [f.p(a, b, arch_z(b, W, ze, rise)) for b in bs] + [f.p(a, half, ze - 0.7)]
        face2(h, "GlassBlue", pts, (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0))
        we = f.end_wall(h, a + (0.3 if a > 0 else -0.3), -half * 0.45, half * 0.45)
        zc = ze + rise * 0.5
        h.pane("Board", we, we.len / 2 - 3.6, we.len / 2 + 3.6, zc + 0.8, zc + 2.0, 0.12)
        h.text(we, we.len / 2, zc + 0.98, 0.95, "CANARY WHARF", "DarkBlue", 0.2, most=6.8)
        rr = 1.35
        cxp, czp = -we.len / 2 + 3.6, zc - 2.6
        disc = [we.p(cxp + rr * math.cos(t * math.pi / 8), czp + rr * math.sin(t * math.pi / 8), 0.14) for t in range(16)]
        h.face("Blue", disc, (we.n.x, we.n.y, 0))
        bar = [we.p(cxp - rr, czp - 0.36, 0.18), we.p(cxp + rr, czp - 0.36, 0.18), we.p(cxp + rr, czp + 0.36, 0.18), we.p(cxp - rr, czp + 0.36, 0.18)]
        h.face("Board", bar, (we.n.x, we.n.y, 0))
        h.text(we, cxp, czp - 0.3, 0.46, "DLR", "Blue", 0.22, most=2.0)


def tube(h, s):
    """Canary Wharf Jubilee line station entrance (1999, Foster + Partners): a glazed elliptical
    drum with white steel ribs, a shallow ribbed glass dome and lantern set on a stone plinth with
    steps, the Underground roundel and CANARY WHARF board over the entrance."""
    p = plan(s, least=0.2)
    h.shell("StoneDk", p, 0, 0.9)
    h.ring("Stone", p.exterior.coords[:], 0.0, 0.55, 0.7, 1.35)
    dp = p.buffer(-0.8)
    if dp.is_empty or dp.geom_type != "Polygon":
        dp = p
    pts = list(dp.exterior.coords)[:-1]
    cx = sum(q[0] for q in pts) / len(pts)
    cy = sum(q[1] for q in pts) / len(pts)
    # smooth elliptical ring approximating the footprint
    c, u, long, wide = axes(dp)
    a_rad, b_rad = long / 2 * 0.92, wide / 2 * 0.92
    n = 32

    def ring3(sc, z):
        return [(c.x + u.x * a_rad * sc * math.cos(2 * math.pi * i / n) + (-u.y) * b_rad * sc * math.sin(2 * math.pi * i / n),
                 c.y + u.y * a_rad * sc * math.cos(2 * math.pi * i / n) + u.x * b_rad * sc * math.sin(2 * math.pi * i / n), z) for i in range(n)]

    z0, z1, zt = 1.2, 7.0, 7.6
    # plinth, glazed drum panels and white radial ribs
    r0, r1 = ring3(1.0, z0), ring3(1.0, z1)
    for i in range(n):
        j = (i + 1) % n
        h.face("ShopCool" if i % 3 == 0 else "GlassDk", [r0[i], r0[j], r1[j], r1[i]], (r0[i][0] - c.x, r0[i][1] - c.y, 0))
        # white radial rib standing proud of the glass
        ox_i = (r0[i][0] - c.x) * 0.045 + (r0[i][1] - c.y) * 0.0
        oy_i = (r0[i][1] - c.y) * 0.045
        ax, ay = r0[i][0] + ox_i, r0[i][1] + oy_i
        bx, by = r1[i][0] + ox_i, r1[i][1] + oy_i
        h.box("White", ax - 0.16, ax + 0.16, ay - 0.16, ay + 0.16, z0, z1)
    # ring beams at the base and head of the drum
    h.ring("White", [(q[0], q[1]) for q in r1], -0.05, 0.45, z1 - 0.15, zt)
    h.ring("Stone", [(q[0], q[1]) for q in r0], 0.0, 0.6, z0 - 0.25, z0 + 0.15)
    # the shallow dome: stepped glazed rings with radial white ribs up to the lantern
    levels = ((1.0, zt), (0.88, 8.7), (0.66, 9.9), (0.38, 10.7), (0.16, 11.1))
    for (sa, za), (sb, zb) in zip(levels[:-1], levels[1:]):
        ra, rb = ring3(sa, za), ring3(sb, zb)
        for i in range(n):
            j = (i + 1) % n
            mat = "Net" if (i // 2) % 2 == 0 else "GlassBlue"
            h.face(mat, [ra[i], ra[j], rb[j], rb[i]], (ra[i][0] - c.x, ra[i][1] - c.y, 1.0))
            h.face(mat, [ra[i], ra[j], rb[j], rb[i]], (-(ra[i][0] - c.x), -(ra[i][1] - c.y), 1.0))
        # ring beam at each level
        for i in range(n):
            j = (i + 1) % n
            h.solid("White", [(ra[i][0], ra[i][1], za), (ra[j][0], ra[j][1], za), (ra[j][0], ra[j][1], za + 0.18), (ra[i][0], ra[i][1], za + 0.18)], [(0, 1, 2, 3)])
    for i in range(0, n, 2):
        for (sa, za), (sb, zb) in zip(levels[:-1], levels[1:]):
            a = ring3(sa, za + 0.2)[i]
            b = ring3(sb, zb + 0.2)[i]
            h.solid("White", [(a[0] - 0.12, a[1] - 0.12, a[2]), (a[0] + 0.12, a[1] + 0.12, a[2]), (b[0] + 0.12, b[1] + 0.12, b[2]), (b[0] - 0.12, b[1] - 0.12, b[2])], [(0, 1, 2, 3)])
    # lantern and cap
    lr = ring3(0.16, 11.1)
    h.prism("ShopCool", [(q[0], q[1]) for q in lr], 11.1, 11.9)
    h.ring("White", [(q[0], q[1]) for q in lr], 0.0, 0.25, 11.85, 12.15)
    h.lid("White", __import__("shapely.geometry", fromlist=["Polygon"]).Polygon([(q[0], q[1]) for q in lr]), 11.9)
    # entrance: glazed portal on the longest front with the roundel and name board
    w = max(h.walls(p), key=lambda q: q.len)
    mid = w.len / 2
    h.pane("Stone", w, mid - 3.0, mid + 3.0, 0.9, 5.2, 0.2)
    h.pane("DarkBlue", w, mid - 2.5, mid + 2.5, 1.0, 4.5, 0.24)
    h.pane("ShopCool", w, mid - 2.25, mid + 2.25, 1.1, 4.35, 0.27)
    h.pane("Frame", w, mid - 0.08, mid + 0.08, 1.1, 4.35, 0.3)
    h.pane("Frame", w, mid - 1.3, mid - 1.18, 1.1, 4.35, 0.3)
    h.pane("Frame", w, mid + 1.18, mid + 1.3, 1.1, 4.35, 0.3)
    h.pane("Frame", w, mid - 2.8, mid + 2.8, 4.5, 4.75, 0.42)
    if w.len > 9.0:
        h.pane("Board", w, mid - 3.3, mid + 3.3, 5.05, 5.85, 0.3)
        h.text(w, mid, 5.18, 0.55, "CANARY WHARF", "DarkBlue", 0.34, most=6.2)
    rz = 7.6
    r = 0.78
    outer_pts = [w.p(mid + r * math.cos(t * math.pi / 8), rz + r * math.sin(t * math.pi / 8), 0.34) for t in range(16)]
    inner_pts = [w.p(mid + r * 0.56 * math.cos(t * math.pi / 8), rz + r * 0.56 * math.sin(t * math.pi / 8), 0.38) for t in range(16)]
    h.face("SignRed", outer_pts, (w.n.x, w.n.y, 0))
    h.face("Board", inner_pts, (w.n.x, w.n.y, 0))
    bar = [w.p(mid - r * 1.25, rz - 0.27, 0.42), w.p(mid + r * 1.25, rz - 0.27, 0.42), w.p(mid + r * 1.25, rz + 0.27, 0.42), w.p(mid - r * 1.25, rz + 0.27, 0.42)]
    h.face("Blue", bar, (w.n.x, w.n.y, 0))
    h.text(w, mid, rz - 0.2, 0.36, "UNDERGROUND", "White", 0.46, most=1.9)


def museum(h, s):
    """Museum of London Docklands (opened 2003 in the 1802 Georgian sugar warehouses at West
    India Quay): three joined brick warehouse ranges with stone quoins and bands, rows of sash
    windows, loading doors with hoist beams, pitched slate roofs with dormers and lanterns, a
    pedimented name and an entrance canopy."""
    H = float(s.get("h") or 12.8)
    p = plan(s, least=0.2)
    h.shell("Brick", p, 0, H)
    walls = outer(h, p)
    for wi, w in enumerate(walls):
        if w.len < 1.2:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.0, 0.1)
        h.pane("Stone", w, 0, w.len, 4.9, 5.2, 0.16)
        h.pane("Stone", w, 0, w.len, H - 1.0, H - 0.55, 0.2)
        n = max(2, round(w.len / 3.7))
        for i in range(n):
            ss = w.len * (i + 0.5) / n
            if hsh(s["id"], wi, i) % 5 == 0 and w.len > 16:
                # loading door with a black hoist beam and pulley above (warehouse detail)
                h.pane("Dark", w, ss - 1.0, ss + 1.0, 1.2, 4.6, 0.12)
                h.pane("WoodDk", w, ss - 0.06, ss + 0.06, 1.2, 4.6, 0.16)
                h.pane("Iron", w, ss - 1.2, ss + 1.2, 4.6, 4.95, 0.22)
                h.pane("Iron", w, ss - 0.12, ss + 0.12, 4.95, 7.5, 0.4)
                continue
            for f, (z0, z1) in enumerate(((1.9, 4.3), (5.5, 7.9), (8.8, 11.0))):
                if z1 > H - 1.4:
                    continue
                window(h, w, ss, 0.6, z0, z1, frame="Frame", glass="GlassDk", trim="Stone")
                h.pane("Trim", w, ss - 0.9, ss + 0.9, z1 + 0.22, z1 + 0.42, 0.14)
        # stone quoins at the corners
        for ss in (0.55, w.len - 0.55):
            for k in range(0, int(H / 1.1)):
                mat = "Stone" if k % 2 == 0 else "StoneDk"
                h.pane(mat, w, max(0.0, ss - (0.62 if k % 2 == 0 else 0.42)), min(w.len, ss + (0.62 if k % 2 == 0 else 0.42)), k * 1.1, k * 1.1 + 0.52, 0.2)
        h.pane("Trim", w, 0, w.len, H - 0.75, H - 0.1, 0.34)
    # pitched slate roof over the whole range, with dormers, chimneys and roof lanterns
    hp = p.buffer(-0.15)
    try:
        h.roof("Slate", p.buffer(0.4), H + 0.25, slope=0.8, eaves=0.35, most=3.4, wall="Brick", top="Lead")
    except Exception:
        h.lid("Slate", p, H + 0.3)
        h.ring("Trim", p.exterior.coords[:], 0, 0.5, H - 0.3, H + 0.7)
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    for k in (-1, 0, 1):
        a = long * 0.26 * k
        f.prism(h, "Vent", a - 3.0, a + 3.0, -1.6, 1.6, H + 0.6, H + 2.4)
        f.prism(h, "Roof", a - 3.25, a + 3.25, -1.85, 1.85, H + 2.4, H + 2.75)
        for db in (-1.6, 1.6):
            f.prism(h, "GlassDk", a - 2.6, a + 2.6, db - 0.06, db + 0.06, H + 1.1, H + 2.15)
            f.prism(h, "Frame", a - 2.7, a + 2.7, db - 0.03, db + 0.03, H + 2.15, H + 2.25)
        for da in (-3.0, 3.0):
            f.prism(h, "Frame", a + da - 0.05, a + da + 0.05, -1.6, 1.6, H + 1.1, H + 2.4)
    for a in (-long * 0.36, long * 0.36):
        x, y, _ = f.p(a, 0, 0)
        h.box("BrickDk", x - 0.75, x + 0.75, y - 1.1, y + 1.1, H + 0.4, H + 3.6)
        h.box("Stone", x - 0.85, x + 0.85, y - 1.2, y + 1.2, H + 3.6, H + 3.95)
        h.box("Brick", x - 0.32, x + 0.32, y - 0.32, y + 0.32, H + 3.95, H + 4.7)
    for a in (-long * 0.2, -long * 0.02, long * 0.18, long * 0.33):
        for sgn in (-1, 1):
            p0 = f.p(a, sgn * wide * 0.3, 0)
            h.box("Lead", p0[0] - 0.75, p0[0] + 0.75, p0[1] - 0.7, p0[1] + 0.7, H + 1.3, H + 2.7)
            h.box("Slate", p0[0] - 0.9, p0[0] + 0.9, p0[1] - 0.85, p0[1] + 0.85, H + 2.7, H + 2.95)
    # pedimented entrance bay on the longest front
    w = max(walls, key=lambda q: q.len)
    mid = w.len / 2
    h.pane("Stone", w, mid - 10.0, mid + 10.0, H - 3.2, H - 1.1, 0.4)
    h.text(w, mid, H - 2.85, 1.05, "MUSEUM OF LONDON DOCKLANDS", "DarkBlue", 0.5, most=18.6)
    h.face("Stone", [w.p(mid - 10.6, H - 1.1, 0.42), w.p(mid + 10.6, H - 1.1, 0.42), w.p(mid, H + 3.4, 0.42)], (w.n.x, w.n.y, 0))
    h.face("Brick", [w.p(mid - 9.2, H - 1.3, 0.36), w.p(mid + 9.2, H - 1.3, 0.36), w.p(mid, H + 2.5, 0.36)], (w.n.x, w.n.y, 0))
    h.pane("Stone", w, mid - 0.4, mid + 0.4, H - 0.9, H + 1.9, 0.46)
    # doorway with stone surround and glazed entrance canopy on brackets
    h.pane("Stone", w, mid - 2.5, mid + 2.5, 0.0, 4.5, 0.16)
    h.pane("Dark", w, mid - 1.85, mid + 1.85, 0.0, 3.95, 0.2)
    h.pane("Frame", w, mid - 0.06, mid + 0.06, 0.0, 3.95, 0.24)
    h.pane("GlassBlue", w, mid - 1.7, mid - 0.12, 0.2, 3.8, 0.24)
    h.pane("GlassBlue", w, mid + 0.12, mid + 1.7, 0.2, 3.8, 0.24)
    h.pane("Trim", w, mid - 2.8, mid + 2.8, 4.05, 4.55, 0.34)
    h.pane("WoodDk", w, mid - 3.0, mid + 3.0, 3.95, 4.08, 0.9)
    for ss in (mid - 2.6, mid + 2.6):
        h.pane("Iron", w, ss - 0.06, ss + 0.06, 3.2, 3.95, 0.86)
    h.pane("Leaf", w, mid - 2.9, mid + 2.9, 4.55, 4.95, 0.5)


def billingsgate(h, s):
    """Billingsgate Fish Market (1982, the UK's largest inland fish market): a huge brick and
    concrete market hall with tall brick piers, clerestory glazing, a shallow silver barrel roof
    with ribs and ridge lights, smoke vents, roller-shutter loading bays and the market's name."""
    H = float(s.get("h") or 10.9)
    p = plan(s, least=0.2)
    c, u, long, wide = axes(p)
    f = Frame(c, u, long, wide)
    L, W = long - 2.0, wide - 2.0
    ze, rise = H - 1.5, 5.6
    h.shell("Brick", p, 0, ze)
    walls = outer(h, p)
    for wi, w in enumerate(walls):
        if w.len < 1.2:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.1, 0.1)
        h.pane("Stone", w, 0, w.len, 4.6, 5.1, 0.18)
        h.pane("GlassDk", w, 0, w.len, ze - 1.9, ze - 0.8, 0.12)
        h.pane("Vent", w, 0, w.len, ze - 0.8, ze + 0.35, 0.42)
        n = max(1, round(w.len / 10.5))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("BrickDk", w, max(0.15, ss - 0.55), min(w.len - 0.15, ss + 0.55), 0.6, ze - 0.2, 0.26)
            h.pane("Stone", w, max(0.1, ss - 0.68), min(w.len - 0.1, ss + 0.68), ze - 0.3, ze + 0.45, 0.34)
        if w.len > 22.0:
            n = max(2, round(w.len / 12))
            for i in range(n):
                ss = w.len * (i + 0.5) / n
                h.pane("Dark", w, ss - 2.5, ss + 2.5, 0.0, 4.3, 0.14)
                h.pane("Vent", w, ss - 2.7, ss + 2.7, 4.3, 4.85, 0.24)
                for k in range(6):
                    h.pane("Metal", w, ss - 2.5, ss + 2.5, 0.05 + k * 0.7, 0.12 + k * 0.7, 0.17)
                h.pane("Frame", w, ss - 0.07, ss + 0.07, 0.0, 4.3, 0.18)
        else:
            for ss in (w.len * 0.3, w.len * 0.7):
                h.pane("Dark", w, ss - 0.8, ss + 0.8, 0.0, 2.6, 0.14)
                h.pane("Vent", w, ss - 0.95, ss + 0.95, 2.6, 2.95, 0.22)
    h.lid("Roof", p, ze)
    # shallow silver barrel roof with ribs
    nb, na = 10, 16
    bs = [-W / 2 + W * i / nb for i in range(nb + 1)]
    aas = [-L / 2 + L * i / na for i in range(na + 1)]

    def surf(a, b, off=0.0):
        k = math.sin(math.pi * b / W)
        ln = math.hypot(k * 0.32, 1.0)
        return f.p(a, b + off * k * 0.32 / ln, arch_z(b, W, ze, rise) + off / ln)

    for i in range(nb):
        for j in range(na):
            quad = [surf(aas[j], bs[i]), surf(aas[j + 1], bs[i]), surf(aas[j + 1], bs[i + 1]), surf(aas[j], bs[i + 1])]
            face2(h, "Metal" if i % 2 else "Roof", quad)
    for j in range(0, na + 1, 2):
        a = aas[j]
        for i in range(nb):
            q0, q1 = surf(a, bs[i], 0.08), surf(a, bs[i + 1], 0.08)
            face2(h, "Vent", [q0, q1, surf(a, bs[i + 1], 0.34), surf(a, bs[i], 0.34)])
    # longitudinal ridge lights and smoke vents
    for k in (-1, 1):
        b = k * W * 0.2
        f.prism(h, "GlassBlue", -L * 0.36, L * 0.36, b - 1.1, b + 1.1, arch_z(b, W, ze, rise) - 0.15, arch_z(b, W, ze, rise) + 0.9)
        f.prism(h, "Vent", -L * 0.37, L * 0.37, b - 1.25, b + 1.25, arch_z(b, W, ze, rise) + 0.9, arch_z(b, W, ze, rise) + 1.15)
        for k2 in range(-3, 4):
            a = L * 0.1 * k2
            f.prism(h, "Vent", a - 0.35, a + 0.35, b - 1.25, b + 1.25, arch_z(b, W, ze, rise) + 0.9, arch_z(b, W, ze, rise) + 1.2)
    for k in range(-2, 3):
        a = L * 0.14 * k
        f.prism(h, "Vent", a - 1.3, a + 1.3, -1.0, 1.0, ze + rise - 0.2, ze + rise + 1.5)
        f.prism(h, "Duct", a - 1.65, a + 1.65, -1.35, 1.35, ze + rise + 1.5, ze + rise + 1.9)
        f.prism(h, "Metal", a - 0.4, a + 0.4, -0.4, 0.4, ze + rise + 1.9, ze + rise + 2.3)
    for a in (-L / 2, L / 2):
        pts = [f.p(a, -W / 2, ze)] + [f.p(a, b, arch_z(b, W, ze, rise)) for b in bs] + [f.p(a, W / 2, ze)]
        face2(h, "Metal", pts, (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0))
        # glazed gable strip under the roof
        face2(h, "GlassDk", [f.p(a, -W * 0.35, ze + 0.2), f.p(a, W * 0.35, ze + 0.2),
                             f.p(a, W * 0.35, arch_z(W * 0.35, W, ze, rise) - 0.15), f.p(a, -W * 0.35, arch_z(-W * 0.35, W, ze, rise) - 0.15)], (u.x if a > 0 else -u.x, u.y if a > 0 else -u.y, 0.0))
    # the name on the long front, with the FISH MARKET panel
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
