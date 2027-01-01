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



# ------------------------------------------------------------------ roof and massing helpers (aerial revamp)
def clip(p, f, a0, a1, b0, b1):
    """Pieces (Polygons, area > 1.5 m2) of p inside the frame rectangle a0..a1, b0..b1."""
    from shapely.geometry import Polygon as _Poly
    q = p.intersection(_Poly(f.rect(a0, a1, b0, b1)))
    if q.is_empty:
        return []
    gs = [q] if q.geom_type == "Polygon" else [g for g in getattr(q, "geoms", []) if g.geom_type == "Polygon"]
    return [g for g in gs if g.area > 1.5]


def white_rim(h, p, z, mat="White", rim=1.4, thick=0.45):
    """Parapet ring round a polygon."""
    if p.is_empty:
        return
    h.ring(mat, p.exterior.coords[:], 0, thick, z - 0.05, z + rim)
    for r in p.interiors:
        h.ring(mat, list(r.coords), 0, thick, z - 0.05, z + rim)


def strip_f(h, f, mat, pts, z, w=0.3):
    """A flat strip of width w along (a, b) frame points at height z."""
    for i in range(len(pts) - 1):
        a0, b0 = pts[i]
        a1, b1 = pts[i + 1]
        d = math.hypot(a1 - a0, b1 - b0)
        if d < 0.05:
            continue
        nx, ny = -(b1 - b0) / d * w / 2, (a1 - a0) / d * w / 2
        q = [(a0 + nx, b0 + ny, z), (a1 + nx, b1 + ny, z), (a1 - nx, b1 - ny, z), (a0 - nx, b0 - ny, z)]
        h.face(mat, [f.p(*p) for p in q], (0, 0, 1))


def roof_face(h, f, mat, a0, a1, b0, b1, z):
    h.face(mat, [f.p(a0, b0, z), f.p(a1, b0, z), f.p(a1, b1, z), f.p(a0, b1, z)], (0, 0, 1))


def roof_rect(h, f, mat, a0, a1, b0, b1, z, w=0.3):
    strip_f(h, f, mat, [(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], z, w)


def solar(h, f, a0, a1, b0, b1, z, rows=4, cols=2):
    """A solar array: white frame, dark blue panel, white grid."""
    f.prism(h, "Frame", a0, a1, b0, b1, z, z + 0.22)
    h.face("Solar", [f.p(a0 + 0.18, b0 + 0.18, z + 0.26), f.p(a1 - 0.18, b0 + 0.18, z + 0.26),
                     f.p(a1 - 0.18, b1 - 0.18, z + 0.26), f.p(a0 + 0.18, b1 - 0.18, z + 0.26)], (0, 0, 1))
    for i in range(1, cols):
        aa = a0 + (a1 - a0) * i / cols
        strip_f(h, f, "Frame", [(aa, b0 + 0.18), (aa, b1 - 0.18)], z + 0.3, 0.14)
    for j in range(1, rows):
        bb = b0 + (b1 - b0) * j / rows
        strip_f(h, f, "Frame", [(a0 + 0.18, bb), (a1 - 0.18, bb)], z + 0.3, 0.14)


def fan_unit(h, f, a, b, z, w=2.6, d=2.2, hgt=1.0, fans=2, along="a", body="Frame"):
    """A rooftop air-handling unit with circular fans on top."""
    if along == "a":
        f.prism(h, body, a - w / 2, a + w / 2, b - d / 2, b + d / 2, z, z + hgt)
        for k in range(fans):
            aa = a - w / 2 + w * (k + 0.5) / fans
            r = min(w / fans * 0.36, d * 0.38)
            for rr, zz, mat in ((r * 1.15, z + hgt + 0.015, "Metal"), (r, z + hgt + 0.03, "Duct")):
                h.face(mat, [f.p(aa + rr * math.cos(2 * math.pi * i / 12), b + rr * math.sin(2 * math.pi * i / 12), zz) for i in range(12)], (0, 0, 1))
    else:
        f.prism(h, body, a - d / 2, a + d / 2, b - w / 2, b + w / 2, z, z + hgt)
        for k in range(fans):
            bb = b - w / 2 + w * (k + 0.5) / fans
            r = min(w / fans * 0.36, d * 0.38)
            for rr, zz, mat in ((r * 1.15, z + hgt + 0.015, "Metal"), (r, z + hgt + 0.03, "Duct")):
                h.face(mat, [f.p(a + rr * math.cos(2 * math.pi * i / 12), bb + rr * math.sin(2 * math.pi * i / 12), zz) for i in range(12)], (0, 0, 1))


def louvre_unit(h, f, a0, a1, b0, b1, z, hgt=1.1, mat="Frame", panel="ShopCool", slats=3):
    """A white-framed louvred skylight or plant box on a roof."""
    f.prism(h, mat, a0, a1, b0, b1, z, z + hgt)
    roof_face(h, f, panel, a0 + 0.25, a1 - 0.25, b0 + 0.25, b1 - 0.25, z + hgt + 0.02)
    n = slats - 1
    if (a1 - a0) >= (b1 - b0):
        for k in range(1, n + 1):
            bb = b0 + (b1 - b0) * k / slats
            strip_f(h, f, mat, [(a0 + 0.25, bb), (a1 - 0.25, bb)], z + hgt + 0.04, 0.14)
    else:
        for k in range(1, n + 1):
            aa = a0 + (a1 - a0) * k / slats
            strip_f(h, f, mat, [(aa, b0 + 0.25), (aa, b1 - 0.25)], z + hgt + 0.04, 0.14)


def tree(h, x, y, z, high=3.2, r=1.2):
    h.prism("Trunk", h.ngon(5, 0.12, x, y), z, z + high * 0.45)
    h.cone("Leaf", [(x + r * math.cos(t), y + r * math.sin(t), z + high * 0.4) for t in [i * math.pi / 3 for i in range(6)]], (x, y, z + high))


def bush(h, x, y, z, r=1.0, mat="Leaf"):
    h.cone(mat, [(x + r * math.cos(t), y + r * math.sin(t), z) for t in [i * math.pi / 4 for i in range(8)]], (x, y, z + r * 0.55))


def glass_block(h, poly, z1, G=0.0, wall="StoneDk", glass="GlassBlue", alt="Glass", band="Frame", floor=3.8,
                bay=3.0, parapet="White", top="Roof", shop=True, rim=1.1, thick=0.4):
    """A mid-rise block on polygon poly: glazed horizontal bands, stone base, roof and parapet."""
    if poly.is_empty:
        return
    h.shell(wall, poly, 0, z1)
    walls = outer(h, poly)
    if G > 0.0:
        for w in walls:
            if w.len < 1.2:
                continue
            h.pane("Stone", w, 0, w.len, 0, 0.8, 0.08)
            if shop:
                h.pane("ShopCool", w, 0.6, w.len - 0.6, 1.4, min(G - 1.0, z1 - 0.8), 0.1)
            h.pane("Trim", w, -0.15, w.len + 0.15, min(G - 0.9, z1 - 0.6), min(G - 0.2, z1 - 0.1), 0.3)
    nf = max(1, round((z1 - G) / floor))
    fh = (z1 - G) / nf
    for w in walls:
        if w.len < 1.2:
            continue
        for f in range(nf):
            z0 = G + f * fh
            h.pane(glass if f % 2 == 0 else alt, w, 0, w.len, z0 + fh * 0.22, z0 + fh * 0.86, 0.06)
            h.pane(band, w, 0, w.len, z0 + fh * 0.86, z0 + fh * 0.98, 0.1)
            h.pane(band, w, 0, w.len, z0, z0 + fh * 0.12, 0.12)
        bayn = max(1, round(w.len / bay))
        for i in range(bayn + 1):
            ss = w.len * i / bayn
            h.pane("Frame", w, max(0.0, ss - 0.08), min(w.len, ss + 0.08), G, z1 - 0.4, 0.14)
        h.pane(parapet, w, 0, w.len, z1 - 0.5, z1 + 0.25, 0.34)
    h.lid(top, poly, z1)
    white_rim(h, poly, z1, mat=parapet, rim=rim, thick=thick)


def grid_roof(h, f, mat_glass, mat_line, a0, a1, b0, b1, z, na=8, nb=4, line_w=0.16):
    """A glass roof panel with a white grid of glazing bars."""
    roof_face(h, f, mat_glass, a0, a1, b0, b1, z)
    for i in range(na + 1):
        aa = a0 + (a1 - a0) * i / na
        strip_f(h, f, mat_line, [(aa, b0), (aa, b1)], z + 0.05, line_w)
    for j in range(nb + 1):
        bb = b0 + (b1 - b0) * j / nb
        strip_f(h, f, mat_line, [(a0, bb), (a1, bb)], z + 0.05, line_w)


# ------------------------------------------------------------------ the tall towers
def canada_square(h, s):
    """One Canada Square (1991, 235 m): square stainless-steel and glass tower on a colonnaded
    podium, dense mullion grid on dark glass, a louvred collar, a lattice pyramid with bright hip
    ribs and panel courses inside a flat roof border, floodlit lantern, mast and red flag. Aerial
    view (January 2027): the shaft fills most of the plot (inset 3 m), the pyramid sits inside a
    ~2 m flat metal border, and the pyramid faces are lined with horizontal courses."""
    H = float(s.get("h") or 235.0)
    p0 = plan(s, least=0.2)
    G = 11.0
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.5, cornice=0.6)
    top = H - 32.0
    p = p0.buffer(-3.0)
    if p.is_empty or p.geom_type != "Polygon" or p.area < 250:
        p = p0
    h.shell("GlassDk", p, G + 0.15, top)
    walls = outer(h, p)
    nf = max(20, round((top - G - 0.15) / 3.72))
    for w in walls:
        if w.len < 1.2:
            continue
        curtain(h, w, G + 0.15, top, nf, bay=2.2, glass="GlassBlue", alt="GlassDk", spandrel="Metal", mullion="White",
                mullion_w=0.22, glass_frac=0.6, d=0.06, m_d=0.28, s_d=0.16)
        fins(h, w, G + 0.15, top, step=6.9, mat="White", wide=0.34, d=0.62)
        for k in range(0, nf + 1, 8):
            zz = G + 0.15 + k * (top - G - 0.15) / nf
            h.pane("White", w, 0, w.len, zz - 0.2, zz + 0.1, 0.46)
        h.pane("White", w, 0, w.len, top - 1.0, top + 0.2, 0.55)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    corner_piers(h, f, G + 0.15, top + 0.2, size=1.7, mat="Metal", d=0.36)
    # louvred collar and stepped tiers carrying the pyramid
    col = 1.1
    f.prism(h, "Metal", -L / 2 - col, L / 2 + col, -W / 2 - col, W / 2 + col, top + 0.2, top + 2.2)
    for w in (f.side_wall(h, -L / 2 - col, L / 2 + col, W / 2 + col), f.side_wall(h, -L / 2 - col, L / 2 + col, -W / 2 - col),
              f.end_wall(h, L / 2 + col, -W / 2 - col, W / 2 + col), f.end_wall(h, -L / 2 - col, -W / 2 - col, W / 2 + col)):
        slats(h, w, top + 0.35, 1.65, mat="White", n=3, d=0.1)
    f.prism(h, "White", -L / 2 - col - 0.25, L / 2 + col + 0.25, -W / 2 - col - 0.25, W / 2 + col + 0.25, top + 2.2, top + 2.8)
    f.prism(h, "Metal", -L / 2 + 0.9, L / 2 - 0.9, -W / 2 + 0.9, W / 2 - 0.9, top + 2.8, top + 4.6)
    f.prism(h, "White", -L / 2 + 1.7, L / 2 - 1.7, -W / 2 + 1.7, W / 2 - 1.7, top + 4.6, top + 6.0)
    # flat roof border round the pyramid
    z_b = top + 6.0
    zb_out = 2.0
    f.prism(h, "Metal", -L / 2 + zb_out, L / 2 - zb_out, -W / 2 + zb_out, W / 2 - zb_out, top + 6.0, z_b)
    hp_a, hp_b = L / 2 - 4.4, W / 2 - 4.4
    apex_z = H - 1.6
    roof_face(h, f, "Metal", -hp_a - 0.25, hp_a + 0.25, -hp_b - 0.25, hp_b + 0.25, z_b + 0.04)
    # border panel seams and parapet
    for k in (-1, 1):
        strip_f(h, f, "Frame", [(k * hp_a, hp_b), (k * hp_a, W / 2 - zb_out)], z_b + 0.07, 0.16)
        strip_f(h, f, "Frame", [(k * hp_a, -hp_b), (k * hp_a, -W / 2 + zb_out)], z_b + 0.07, 0.16)
        strip_f(h, f, "Frame", [(hp_a, k * hp_b), (L / 2 - zb_out, k * hp_b)], z_b + 0.07, 0.16)
        strip_f(h, f, "Frame", [(-hp_a, k * hp_b), (-L / 2 + zb_out, k * hp_b)], z_b + 0.07, 0.16)
    h.ring("White", f.rect(-L / 2 + zb_out, L / 2 - zb_out, -W / 2 + zb_out, W / 2 - zb_out), 0, 0.32, z_b - 0.05, z_b + 0.7)
    # the lattice pyramid: stainless faces, 20 horizontal courses, seam lines and bright hip ribs
    base = [f.p(-hp_a, -hp_b, z_b), f.p(hp_a, -hp_b, z_b), f.p(hp_a, hp_b, z_b), f.p(-hp_a, hp_b, z_b)]
    apex = f.p(0, 0, apex_z)
    for i in range(4):
        A, B = base[i], base[(i + 1) % 4]
        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        out = (mx - c.x, my - c.y, 0.7)
        h.face("Metal", [A, B, apex], out)
        for k in range(20):
            t0 = 0.03 + k * 0.047
            t1 = t0 + 0.021
            if t1 > 0.99:
                break
            h.face("White" if k % 2 else "Frame",
                   [slope_face_pts(base, apex, i, 0.0, t0, 1.012), slope_face_pts(base, apex, i, 1.0, t0, 1.012),
                    slope_face_pts(base, apex, i, 1.0, t1, 1.012), slope_face_pts(base, apex, i, 0.0, t1, 1.012)], out)
        for k in range(1, 8):
            uu = k / 8.0
            face2(h, "Frame", [slope_face_pts(base, apex, i, max(0, uu - 0.006), 0.0, 1.016), slope_face_pts(base, apex, i, min(1, uu + 0.006), 0.0, 1.016),
                               slope_face_pts(base, apex, i, min(1, uu + 0.006), 1.0, 1.016), slope_face_pts(base, apex, i, max(0, uu - 0.006), 1.0, 1.016)], out)
    for sa in (-1, 1):
        for sb in (-1, 1):
            a0, b0 = sa * hp_a, sb * hp_b
            dx, dy = -a0, -b0
            d = math.hypot(dx, dy)
            nx, ny = -dy / d * 0.34, dx / d * 0.34
            q = [(a0 + nx, b0 + ny, z_b + 0.14), (nx, ny, apex_z - 0.3), (-nx, -ny, apex_z - 0.3), (a0 - nx, b0 - ny, z_b + 0.14)]
            top_pts = [f.p(*p) for p in q]
            h.solid("White", top_pts + [(p[0], p[1], p[2] - 0.32) for p in top_pts],
                    [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    # floodlit lantern, mast and red flag
    f.prism(h, "Flood", -1.9, 1.9, -1.9, 1.9, apex_z - 1.4, apex_z + 1.4)
    f.prism(h, "Trim", -2.3, 2.3, -2.3, 2.3, apex_z + 1.4, apex_z + 1.9)
    h.box("Steel", c.x - 0.17, c.x + 0.17, c.y - 0.17, c.y + 0.17, apex_z + 1.9, H + 14.0)
    a = f.p(0, 0.2, 0)
    face2(h, "SignRed", [(a[0], a[1], H + 13.0), (a[0] + v.x * 3.4, a[1] + v.y * 3.4, H + 11.4),
                         (a[0] + v.x * 3.4, a[1] + v.y * 3.4, H + 10.4), (a[0], a[1], H + 12.0)], (u.x, u.y, 0.0))
    label(h, outer(h, p0), "ONE CANADA SQUARE", G - 2.0, 0.8, mat="Board", letters="DarkBlue", frac=0.5)


def hsbc(h, s):
    """8 Canada Square (HSBC, 2002, 200 m): rounded-corner glass tower wrapped in white sunshade
    shelves every floor with chrome fins, a thick white roof parapet, rooftop solar arrays, rows
    of louvred plant boxes along both roof edges, and the HSBC name near the top (aerial view,
    January 2027; the earlier twin roof towers and masts are not on the roof)."""
    H = float(s.get("h") or 200.0)
    p0 = plan(s, least=0.2)
    G = 10.5
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    p = p0.buffer(-1.0)
    if p.is_empty or p.geom_type != "Polygon":
        p = p0
    top = H - 3.8
    h.shell("GlassDk", p, G + 0.15, top)
    walls = outer(h, p)
    nf = max(30, round((top - G - 0.15) / 3.96))
    fh = (top - G - 0.15) / nf
    for w in walls:
        if w.len < 1.2:
            continue
        for k in range(nf):
            z0 = G + 0.15 + k * fh
            h.pane("GlassBlue" if k % 2 else "Glass", w, 0, w.len, z0 + 0.12, z0 + fh * 0.72, 0.06)
            h.pane("White", w, 0, w.len, z0 + fh * 0.72, z0 + fh * 0.9, 0.12)
            h.pane("White", w, 0, w.len, z0 + fh * 0.86, z0 + fh * 0.95, 0.55)
            h.pane("Frame", w, 0, w.len, z0 + fh * 0.95, z0 + fh, 0.2)
            h.pane("GlassDk", w, 0, w.len, z0 + fh * 0.95 + 0.05, z0 + fh, 0.24)
        bay = max(2, round(w.len / 2.3))
        for i in range(bay + 1):
            ss = w.len * i / bay
            h.pane("Frame", w, max(0.0, ss - 0.07), min(w.len, ss + 0.07), G + 0.15, top, 0.16)
        fins(h, w, G + 0.15, top, step=5.2, mat="Frame", wide=0.22, d=0.38)
        h.pane("White", w, 0, w.len, top - 3.2, top + 0.1, 0.5)
    # thick white roof parapet
    zr = top
    h.lid("Roof", p, zr)
    white_rim(h, p, zr, mat="White", rim=1.7, thick=2.1)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    # roof: louvred plant boxes along north and south edges, solar arrays, corner plant
    for sb in (-1, 1):
        bb = sb * (W / 2 - 3.4)
        for k in range(6):
            aa = -L / 2 + 6.0 + k * (L - 12.0) / 5.0
            louvre_unit(h, f, aa - 2.7, aa + 2.7, bb - 1.55, bb + 1.55, zr, hgt=1.15, mat="Frame", panel="ShopCool", slats=3)
    solar(h, f, -6.7, -0.3, -W * 0.31, W * 0.30, zr, rows=5, cols=1)
    solar(h, f, 0.3, 6.7, -W * 0.31, W * 0.30, zr, rows=5, cols=1)
    solar(h, f, -L / 2 + 6.0, -9.4, 2.0, W / 2 - 8.0, zr, rows=3, cols=2)
    solar(h, f, 9.4, L / 2 - 6.0, -W / 2 + 8.0, -1.0, zr, rows=3, cols=2)
    solar(h, f, 9.4, L / 2 - 6.0, 2.0, W / 2 - 8.0, zr, rows=3, cols=2)
    for (aa, bb, ww, dd, hh) in ((-L / 2 + 4.6, -W / 2 + 4.4, 4.2, 3.4, 1.8), (L / 2 - 4.6, W / 2 - 4.4, 4.2, 3.4, 1.8),
                                  (-L / 2 + 4.6, W / 2 - 10.5, 3.6, 3.0, 1.4), (L / 2 - 4.6, -W / 2 + 10.5, 3.6, 3.0, 1.4),
                                  (-L / 2 + 10.5, -W / 2 + 10.0, 3.2, 2.8, 1.2), (L / 2 - 11.0, W / 2 - 10.0, 3.2, 2.8, 1.2)):
        f.prism(h, "Duct" if hh > 1.5 else "Vent", aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, zr, zr + hh)
        f.prism(h, "Metal", aa - ww / 2 - 0.1, aa + ww / 2 + 0.1, bb - dd / 2 - 0.1, bb + dd / 2 + 0.1, zr + hh, zr + hh + 0.12)
    louvre_unit(h, f, -L / 2 + 2.4, -L / 2 + 4.8, -W / 2 + 12.0, -1.0, zr, hgt=1.0, mat="Frame", panel="ShopCool", slats=3)
    # the HSBC name near the top on the two main faces
    wanted = sorted(walls, key=lambda q: q.len, reverse=True)[:2]
    for w in wanted:
        h.text(w, w.len * 0.5, top - 15.0, 3.1, "HSBC", "White", 0.3, most=min(w.len - 8, 15.0))
    label(h, outer(h, p0), "8 CANADA SQUARE", G - 2.0, 0.8, frac=0.3)


def citi(h, s):
    """25 Canada Square (Citigroup Centre, 2001, 200 m): blue-grey glass tower with dense silver
    white bands, dark vertical corner strips, and an open rooftop crown frame around a flat
    stone-brown roof terrace with white border lines, glass balustrade, louvred plant screens and
    the red citi sign. Aerial view (January 2027): the roof is a flat terrace inside an open
    rectangular crown of white posts and beams, not a set of leaning fins."""
    H = float(s.get("h") or 200.0)
    p0 = plan(s, least=0.2)
    G = 10.5
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    zr = H - 9.0
    p = p0.buffer(-2.5)
    if p.is_empty or p.geom_type != "Polygon":
        p = p0
    h.shell("GlassDk", p, G + 0.15, zr)
    walls = outer(h, p)
    nf = max(20, round((zr - G - 0.15) / 3.9))
    fh = (zr - G - 0.15) / nf
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("GlassDk", w, 0, 1.2, G + 0.15, zr, 0.14)
        h.pane("GlassDk", w, w.len - 1.2, w.len, G + 0.15, zr, 0.14)
        h.pane("Frame", w, 0.9, 1.7, G + 0.15, zr, 0.32)
        h.pane("Frame", w, w.len - 1.7, w.len - 0.9, G + 0.15, zr, 0.32)
        for k in range(nf):
            z0 = G + 0.15 + k * fh
            h.pane("GlassBlue" if k % 2 == 0 else "Glass", w, 0, w.len, z0 + 0.06, z0 + fh * 0.72, 0.06)
            h.pane("White", w, 0, w.len, z0 + fh * 0.72, z0 + fh * 0.9, 0.24)
            h.pane("Frame", w, 0, w.len, z0 + fh * 0.9, z0 + fh * 0.96, 0.16)
        bay = max(2, round(w.len / 2.6))
        for i in range(bay + 1):
            ss = w.len * i / bay
            h.pane("Frame", w, max(0.0, ss - 0.08), min(w.len, ss + 0.08), G + 0.15, zr, 0.15)
        fins(h, w, G + 0.15, zr, step=8.4, mat="Frame", wide=0.2, d=0.42)
        h.pane("White", w, 0, w.len, zr - 1.0, zr + 0.35, 0.5)
    # roof terrace and open crown frame
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    h.lid("Roof", p, zr)
    white_rim(h, p, zr, mat="Frame", rim=0.5, thick=0.3)
    ia, ib = L / 2 - 6.0, W / 2 - 6.0
    roof_rect(h, f, "White", -ia, ia, -ib, ib, zr + 0.05, w=0.42)
    strip_f(h, f, "White", [(-ia, ib), (-ia * 0.15, -ib)], zr + 0.05, 0.42)
    strip_f(h, f, "White", [(-ia, -ib), (-ia * 0.35, ib)], zr + 0.05, 0.42)
    strip_f(h, f, "White", [(ia, -ib), (ia * 0.55, -ib * 0.35)], zr + 0.05, 0.42)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Net", w, 0.2, w.len - 0.2, zr + 0.1, zr + 1.15, 0.08)
        h.pane("Frame", w, 0.15, w.len - 0.15, zr + 1.15, zr + 1.3, 0.16)
        h.pane("Frame", w, 0, w.len, zr + 3.0, zr + 3.24, 0.3)
        h.pane("White", w, 0, w.len, H - 0.75, H - 0.15, 0.4)
        h.pane("White", w, 0, w.len, H + 0.35, H + 0.62, 0.34)
        n = max(2, round(w.len / 3.8))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("White", w, max(0.0, ss - 0.15), min(w.len, ss + 0.15), zr, H + 0.6, 0.3)
        if w.len > (L + W) * 0.45:
            h.pane("Panel", w, w.len * 0.12, w.len * 0.88, zr + 0.45, zr + 2.7, 0.14)
            nl = max(2, round(w.len * 0.76 / 3.0))
            for i in range(nl + 1):
                ss = w.len * (0.12 + 0.76 * i / nl)
                h.pane("Frame", w, ss - 0.07, ss + 0.07, zr + 0.45, zr + 2.7, 0.19)
    for da in (-1, 1):
        for db in (-1, 1):
            a0, b0 = da * (L / 2 - 0.2), db * (W / 2 - 0.2)
            f.prism(h, "White", a0 - 0.45, a0 + 0.45, b0 - 0.45, b0 + 0.45, zr, H + 1.6)
    for (aa, bb, ww, dd, hh) in ((-ia + 4.5, ib - 4.0, 5.0, 4.0, 1.5), (ia - 5.0, ib - 5.0, 4.2, 3.4, 1.3),
                                  (ia - 6.0, -ib + 8.0, 5.0, 4.0, 1.6), (-ia + 5.0, -ib + 5.0, 3.6, 3.0, 1.1)):
        f.prism(h, "Vent", aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, zr, zr + hh)
    w = max(walls, key=lambda q: q.len)
    h.pane("DarkBlue", w, w.len / 2 - 7.5, w.len / 2 + 7.5, zr - 18.5, zr - 11.0, 0.34)
    h.text(w, w.len / 2, zr - 17.3, 5.0, "citi", "SignRed", 0.42, most=min(w.len - 8, 11.0))
    label(h, outer(h, p0), "25 CANADA SQUARE", G - 2.0, 0.8, frac=0.55)


def churchill(h, s):
    """One Churchill Place (Barclays, 2005, 156 m): glass tower with dense white floor bands and
    a flat roof (aerial view, January 2027): a wildflower/sedum bed on the north half, a big
    glazed atrium skylight on the south half, rows of white condenser units with circular fans,
    perimeter plant and a white parapet, plus the BARCLAYS name near the top."""
    H = float(s.get("h") or 156.0)
    p0 = plan(s, least=0.2)
    G = 11.0
    fine_podium(h, s, G=G, wall="StoneDk", base_mat="Stone", piers=0.45)
    zr = H - 0.8
    p = p0.buffer(-4.5)
    if p.is_empty or p.geom_type != "Polygon":
        p = p0
    h.shell("GlassDk", p, G + 0.15, zr)
    walls = outer(h, p)
    nf = max(18, round((zr - G - 0.15) / 4.1))
    fh = (zr - G - 0.15) / nf
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("GlassDk", w, 0, 1.0, G + 0.15, zr, 0.13)
        h.pane("GlassDk", w, w.len - 1.0, w.len, G + 0.15, zr, 0.13)
        for k in range(nf):
            z0 = G + 0.15 + k * fh
            h.pane("GlassBlue" if k % 2 == 0 else "Glass", w, 0, w.len, z0 + 0.06, z0 + fh * 0.74, 0.06)
            h.pane("White", w, 0, w.len, z0 + fh * 0.74, z0 + fh * 0.92, 0.3)
            h.pane("Frame", w, 0, w.len, z0 + fh * 0.92, z0 + fh, 0.16)
        bay = max(2, round(w.len / 2.9))
        for i in range(bay + 1):
            ss = w.len * i / bay
            h.pane("Frame", w, max(0.0, ss - 0.09), min(w.len, ss + 0.09), G + 0.15, zr, 0.16)
        fins(h, w, G + 0.15, zr, step=6.2, mat="Frame", wide=0.2, d=0.34)
        h.pane("White", w, 0, w.len, zr - 1.1, zr + 0.35, 0.5)
    h.lid("Roof", p, zr)
    white_rim(h, p, zr, mat="White", rim=1.5, thick=0.5)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    # a = north, b = west in this frame
    A, B = L / 2 - 2.2, W / 2 - 2.2
    roof_rect(h, f, "Metal", -A, A, -B, B, zr + 0.06, w=0.18)
    n_edge = max(4, round(2 * A / 4.0))
    for i in range(n_edge + 1):
        aa = -A + 2 * A * i / n_edge
        for sb in (-1, 1):
            q0 = f.p(aa, sb * B, zr)
            h.box("Metal", q0[0] - 0.06, q0[0] + 0.06, q0[1] - 0.06, q0[1] + 0.06, zr, zr + 1.15)
    # north half: wildflower / sedum bed
    roof_face(h, f, "Trim", 9.0, 27.5, -20.0, 20.0, zr + 0.08)
    roof_face(h, f, "Green", 9.7, 26.8, -19.3, 19.3, zr + 0.12)
    roof_face(h, f, "Leaf", 11.0, 18.5, -13.0, 12.0, zr + 0.16)
    roof_face(h, f, "Thatch", 15.0, 25.5, -9.0, 8.0, zr + 0.16)
    for (aa, bb) in ((12.0, -4.0), (20.5, 6.0), (16.0, 11.0), (23.0, -10.0)):
        q0 = f.p(aa, bb, zr)
        bush(h, q0[0], q0[1], zr + 0.15, r=1.1, mat="Leaf" if (int(aa) % 2) else "Thatch")
    # south half: big glazed atrium skylight with white grid
    roof_face(h, f, "Frame", -25.0, 3.5, -14.5, 12.5, zr + 0.08)
    roof_face(h, f, "Dark", -24.2, 2.7, -13.7, 11.7, zr + 0.11)
    grid_roof(h, f, "ShopCool", "Frame", -23.8, 2.3, -13.3, 11.3, zr + 0.85, na=10, nb=9, line_w=0.24)
    for (aa, bb) in ((-23.8, -13.3), (-23.8, 11.3), (2.3, -13.3), (2.3, 11.3)):
        q0 = f.p(aa, bb, zr)
        h.box("White", q0[0] - 0.3, q0[0] + 0.3, q0[1] - 0.3, q0[1] + 0.3, zr, zr + 0.95)
    # rows of condenser units with circular fans between bed and skylight and along the sides
    for bb in (-15.0, -7.5, 0.0, 7.5, 15.0):
        fan_unit(h, f, 6.2, bb, zr, w=4.8, d=2.6, hgt=1.25, fans=2, along="a", body="Frame")
    for aa in (-24.0, -15.0):
        for bb in (-20.0, 19.5):
            fan_unit(h, f, aa, bb, zr, w=4.6, d=2.8, hgt=1.25, fans=2, along="a", body="Frame")
    for (aa, bb, fans) in ((26.0, -25.0, 4), (26.0, 25.0, 4), (12.0, -26.0, 3), (12.0, 26.0, 3)):
        fan_unit(h, f, aa, bb, zr, w=2.2, d=7.2, hgt=1.25, fans=fans, along="b", body="Frame")
    for (aa, bb, ww, dd) in ((-26.5, -22.5, 4.0, 3.0), (28.0, 6.0, 3.0, 4.0), (-27.0, 17.0, 3.0, 3.5),
                              (28.5, -14.0, 2.8, 4.0), (4.0, 24.0, 4.0, 2.4), (4.0, -24.0, 4.0, 2.4)):
        f.prism(h, "Duct", aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, zr, zr + 1.2)
        f.prism(h, "Metal", aa - ww / 2 - 0.1, aa + ww / 2 + 0.1, bb - dd / 2 - 0.1, bb + dd / 2 + 0.1, zr + 1.2, zr + 1.32)
    q0 = f.p(27.0, -7.0, zr)
    h.box("Blue", q0[0] - 1.3, q0[0] + 1.3, q0[1] - 1.8, q0[1] + 1.8, zr, zr + 1.6)
    w = max(walls, key=lambda q: q.len)
    h.pane("DarkBlue", w, w.len * 0.34, w.len * 0.66, zr - 17.5, zr - 13.8, 0.34)
    h.text(w, w.len / 2, zr - 16.9, 2.9, "BARCLAYS", "White", 0.42, most=min(w.len * 0.3, 16.0))
    label(h, outer(h, p0), "ONE CHURCHILL PLACE", G - 2.0, 0.8, frac=0.3)


def upperbank(h, s):
    """10 Upper Bank Street (Clifford Chance, 2003, 151 m): from the aerial view (January 2027)
    the tower stands on the northern part of the plot, its flat roof carrying two rows of white
    chillers either side of a long bronze plant penthouse; south of it a stepped riverside
    podium: a glazed atrium roof, a gravel terrace with five skylights, a lower wing with a white
    tensile canopy and timber deck, and a low glass-roofed wing on the river."""
    from shapely.ops import unary_union
    H = float(s.get("h") or 151.0)
    p0 = plan(s, least=0.2)
    c0, u0, _v, L0, W0 = rect_of(p0)
    f0 = Frame(c0, u0, L0, W0)   # a = north, b = west
    G = 13.0
    zones = [
        (6, 28, 34.0, "GlassDk", "GlassBlue", "Glass"),
        (-12, 6, 24.0, "Path", "GlassBlue", "Glass"),
        (-36, -12, 16.0, "Roof", "GlassBlue", "Glass"),
        (-58, -36, 11.0, "Roof", "GlassBlue", "Glass"),
    ]
    for (aa0, aa1, z1, top, gl, alt) in zones:
        for q in clip(p0, f0, aa0, aa1, -58, 58):
            glass_block(h, q, z1, G=0.0, wall="StoneDk", glass=gl, alt=alt, band="Frame", floor=3.8, bay=3.0,
                        parapet="White", top=top, rim=1.0, thick=0.4)
    tp = clip(p0, f0, 28, 70, -58, 58)
    for q in tp:
        h.shell("StoneDk", q, 0, G)
        for w in outer(h, q):
            if w.len < 1.2:
                continue
            h.pane("Stone", w, 0, w.len, 0, 0.8, 0.08)
            h.pane("ShopCool", w, 0.6, w.len - 0.6, 1.4, G - 1.2, 0.1)
            ns = max(1, round(w.len / 4.6))
            for i in range(ns + 1):
                ss = 0.6 + (w.len - 1.2) * i / ns
                h.pane("Frame", w, max(0.3, ss - 0.18), min(w.len - 0.3, ss + 0.18), 1.4, G - 1.2, 0.16)
            h.pane("Trim", w, -0.15, w.len + 0.15, G - 1.0, G - 0.35, 0.42)
        zr = H - 0.6
        h.shell("GlassDk", q, G + 0.12, zr)
        wl = outer(h, q)
        nf = max(18, round((zr - G - 0.12) / 3.9))
        fh = (zr - G - 0.12) / nf
        for w in wl:
            if w.len < 1.2:
                continue
            for k in range(nf):
                z0 = G + 0.12 + k * fh
                h.pane("GlassBlue" if k % 2 == 0 else "Glass", w, 0, w.len, z0 + 0.05, z0 + fh * 0.72, 0.06)
                h.pane("Frame", w, 0, w.len, z0 + fh * 0.72, z0 + fh * 0.96, 0.11)
                if k % 3 == 0:
                    h.pane("White", w, 0, w.len, z0 + fh * 0.78, z0 + fh * 0.9, 0.34)
            bay = max(2, round(w.len / 2.2))
            for i in range(bay + 1):
                ss = w.len * i / bay
                h.pane("Frame", w, max(0.0, ss - 0.07), min(w.len, ss + 0.07), G + 0.12, zr, 0.15)
            fins(h, w, G + 0.12, zr, step=4.4, mat="White", wide=0.3, d=0.48)
            h.pane("White", w, 0, w.len, zr - 0.9, zr + 0.35, 0.5)
        h.lid("Roof", q, zr)
        white_rim(h, q, zr, mat="White", rim=1.3, thick=0.45)
        cq, uq, _vq, Lq, Wq = rect_of(q, 0)
        fq = Frame(cq, uq, Lq, Wq)
        A, B = Lq / 2, Wq / 2
        # bronze plant penthouse along the roof centre with chiller rows either side
        fq.prism(h, "Bronze", -3.0, 3.0, -14.0, 14.0, zr, zr + 3.0)
        fq.prism(h, "Trim", -3.25, 3.25, -14.4, 14.4, zr + 3.0, zr + 3.25)
        for k in range(5):
            bb = -16.0 + k * 8.0
            fan_unit(h, fq, 8.6, bb, zr, w=6.0, d=2.7, hgt=1.3, fans=3, along="b", body="Frame")
            fan_unit(h, fq, -8.6, bb, zr, w=6.0, d=2.7, hgt=1.3, fans=3, along="b", body="Frame")
        for bb in (-22.0, 22.0):
            for aa in (-9.5, 9.5):
                fan_unit(h, fq, aa, bb, zr, w=5.0, d=2.6, hgt=1.3, fans=2, along="b", body="Frame")
        louvre_unit(h, fq, -A + 4.0, -A + 7.5, -12.0, 12.0, zr, hgt=1.0, mat="Frame", panel="ShopCool", slats=4)
        louvre_unit(h, fq, A - 6.5, A - 4.0, -10.0, 10.0, zr, hgt=1.0, mat="Frame", panel="ShopCool", slats=4)
    # podium roofs (absolute plot-frame coordinates)
    grid_roof(h, f0, "GlassDk", "Frame", 8.5, 25.5, -26.0, 26.0, 34.16, na=8, nb=20, line_w=0.2)
    for sb in (-1, 1):
        roof_face(h, f0, "Path", 8.5, 25.5, sb * 26.0, sb * 34.0, 34.08)
    roof_face(h, f0, "Path", 25.5, 27.9, -34.0, 34.0, 34.08)
    roof_face(h, f0, "Path", 6.0, 8.5, -34.0, 34.0, 34.08)
    for bc in (-20.0, -12.0, -4.0, 4.0, 12.0):
        roof_face(h, f0, "Bronze", -8.4, 2.4, bc - 2.5, bc + 2.5, 24.1)
        louvre_unit(h, f0, -7.4, 1.4, bc - 1.8, bc + 1.8, 24.16, hgt=0.55, mat="Frame", panel="ShopCool", slats=4)
    # lower wing: timber deck, white hipped tensile canopy, shrubs and two trees
    roof_face(h, f0, "Wood", -34.5, -29.0, -28.0, 26.0, 16.08)
    ca, cb, hw, hd, zc = -22.0, 0.0, 8.5, 8.0, 16.1
    pts = [f0.p(ca - hw, cb - hd, zc + 0.4), f0.p(ca + hw, cb - hd, zc + 0.4),
           f0.p(ca + hw, cb + hd, zc + 0.4), f0.p(ca - hw, cb + hd, zc + 0.4)]
    ridge0, ridge1 = f0.p(ca - hw * 0.45, cb, zc + 3.0), f0.p(ca + hw * 0.45, cb, zc + 3.0)
    h.solid("White", pts + [ridge0, ridge1], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 3, 2, 1)])
    for db in (-24.0, 24.0):
        q0 = f0.p(-22.0, db, 16.08)
        bush(h, q0[0], q0[1], 16.08, r=1.3, mat="Leaf")
    for da in (-11.5, 11.5):
        q0 = f0.p(-36.5 + 0.0, da, 11.08) if False else f0.p(da, -28.0, 16.08)
        tree(h, q0[0], q0[1], 16.08, high=3.0, r=1.1)
    for da in (-12.0, 12.0):
        q0 = f0.p(da, 27.0, 24.08)
        bush(h, q0[0], q0[1], 24.08, r=1.0, mat="Leaf")
    # glazed strip on the river wing
    grid_roof(h, f0, "ShopCool", "Frame", -53.5, -48.5, -24.0, 10.0, 11.12, na=2, nb=12, line_w=0.18)
    label(h, outer(h, p0), "10 UPPER BANK STREET", G - 2.0, 0.8, frac=0.5)


def bank25(h, s):
    """25 Bank Street (J.P. Morgan, 2003, 153 m): glass tower with dense white floor bands on the
    north part of the plot, flat roof with a row of eight white skylight/plant boxes and chillers
    (aerial view, January 2027); a large beige-roofed podium to the south and west with skylights
    and hatches, a glazed roof strip beside the tower, and a low louvred wing on the river."""
    from shapely.ops import unary_union
    H = float(s.get("h") or 153.0)
    p0 = plan(s, least=0.2)
    c0, u0, _v, L0, W0 = rect_of(p0)
    f0 = Frame(c0, u0, L0, W0)   # a = south (towards the river), b = east
    G = 11.0
    tp = clip(p0, f0, -50, -14, -33, 30)
    gp = clip(p0, f0, -14, -4, -34, 24)
    sw = clip(p0, f0, 33, 50, -48, 48)
    for q in gp:
        glass_block(h, q, 30.0, G=0.0, wall="StoneDk", glass="GlassBlue", alt="Glass", band="Frame", floor=3.8,
                    bay=3.0, parapet="White", top="GlassDk", rim=1.0, thick=0.4)
    for q in sw:
        h.shell("Dark", q, 0, 12.0)
        for w in outer(h, q):
            if w.len < 1.2:
                continue
            for k in range(5):
                z0 = 0.6 + k * 2.2
                h.pane("GlassDk", w, 0.4, w.len - 0.4, z0, z0 + 1.2, 0.08)
                h.pane("White", w, 0, w.len, z0 + 1.25, z0 + 1.6, 0.22)
            h.pane("White", w, 0, w.len, 11.4, 12.2, 0.34)
        h.lid("Path", q, 12.0)
        white_rim(h, q, 12.0, mat="White", rim=1.0, thick=0.4)
    cut = unary_union([g.buffer(0) for g in tp + gp + sw]) if (tp or gp or sw) else None
    rest = p0.difference(cut) if cut is not None else p0
    parts = [rest] if rest.geom_type == "Polygon" else [g for g in getattr(rest, "geoms", []) if g.geom_type == "Polygon"]
    for q in parts:
        if q.area < 1.5:
            continue
        glass_block(h, q, 24.0, G=0.0, wall="StoneDk", glass="GlassBlue", alt="Glass", band="Frame", floor=3.8,
                    bay=3.0, parapet="White", top="Path", rim=1.0, thick=0.4)
    # tower
    for q in tp:
        h.shell("StoneDk", q, 0, G)
        for w in outer(h, q):
            if w.len < 1.2:
                continue
            h.pane("Stone", w, 0, w.len, 0, 0.8, 0.08)
            h.pane("ShopCool", w, 0.6, w.len - 0.6, 1.4, G - 1.2, 0.1)
            ns = max(1, round(w.len / 4.6))
            for i in range(ns + 1):
                ss = 0.6 + (w.len - 1.2) * i / ns
                h.pane("Frame", w, max(0.3, ss - 0.18), min(w.len - 0.3, ss + 0.18), 1.4, G - 1.2, 0.16)
            h.pane("Trim", w, -0.15, w.len + 0.15, G - 1.0, G - 0.35, 0.42)
        zr = H - 1.0
        h.shell("GlassDk", q, G + 0.12, zr)
        wl = outer(h, q)
        nf = max(18, round((zr - G - 0.12) / 3.9))
        fh = (zr - G - 0.12) / nf
        for w in wl:
            if w.len < 1.2:
                continue
            for k in range(nf):
                z0 = G + 0.12 + k * fh
                h.pane("GlassBlue" if k % 2 == 0 else "Glass", w, 0, w.len, z0 + 0.05, z0 + fh * 0.74, 0.06)
                h.pane("White", w, 0, w.len, z0 + fh * 0.74, z0 + fh * 0.9, 0.26)
                h.pane("Frame", w, 0, w.len, z0 + fh * 0.9, z0 + fh * 0.97, 0.15)
            bay = max(2, round(w.len / 2.4))
            for i in range(bay + 1):
                ss = w.len * i / bay
                h.pane("Frame", w, max(0.0, ss - 0.08), min(w.len, ss + 0.08), G + 0.12, zr, 0.15)
            fins(h, w, G + 0.12, zr, step=6.0, mat="Frame", wide=0.2, d=0.36)
            h.pane("White", w, 0, w.len, zr - 0.9, zr + 0.38, 0.5)
        h.lid("Path", q, zr)
        white_rim(h, q, zr, mat="White", rim=1.4, thick=0.5)
        cq, uq, _vq, Lq, Wq = rect_of(q, 0)
        ft = Frame(cq, uq, Lq, Wq)
        A, B = Lq / 2, Wq / 2
        # eight white plant/skylight boxes along the south edge of the roof
        for k in range(8):
            bb = -B + 8.0 + k * (2 * B - 16.0) / 7.0
            louvre_unit(h, ft, A - 13.5, A - 4.5, bb - 1.9, bb + 1.9, zr, hgt=1.25, mat="Frame", panel="ShopCool", slats=3)
        for bb in (-B + 9.0, -B + 19.0, B - 22.0, B - 12.0, B - 4.0):
            fan_unit(h, ft, -A + 8.0, bb, zr, w=6.0, d=2.6, hgt=1.3, fans=3, along="b", body="Frame")
        for (aa, bb) in ((-A + 5.0, -B + 5.0), (-A + 5.0, B - 6.0), (A - 4.0, -B + 5.0)):
            fan_unit(h, ft, aa, bb, zr, w=3.0, d=3.0, hgt=1.2, fans=2, along="a", body="Frame")
        q0 = ft.p(A - 20.0, 0.0, zr)
        h.box("Blue", q0[0] - 1.6, q0[0] + 1.6, q0[1] - 2.2, q0[1] + 2.2, zr, zr + 1.1)
        w = max(wl, key=lambda z: z.len)
        h.text(w, w.len / 2, zr - 13.5, 2.4, "J.P. Morgan", "White", 0.36, most=min(w.len - 8, 16.0))
    # podium roofs: glazed strip beside the tower, skylights and hatches
    grid_roof(h, f0, "ShopCool", "Frame", -13.0, -4.5, -26.0, 10.0, 30.14, na=4, nb=14, line_w=0.22)
    louvre_unit(h, f0, 8.0, 22.0, -16.0, -12.0, 24.14, hgt=0.6, mat="Frame", panel="ShopCool", slats=4)
    louvre_unit(h, f0, -34.0, -26.0, -37.0, -29.0, 24.14, hgt=0.7, mat="Frame", panel="GlassDk", slats=3)
    for (aa, bb, ww, dd) in ((2.0, -24.0, 2.2, 2.8), (14.0, -34.0, 2.6, 2.2), (18.0, 18.0, 2.4, 2.2), (28.0, 10.0, 3.0, 2.4),
                              (-2.0, 26.0, 2.2, 2.4), (10.0, 6.0, 2.8, 2.0), (30.0, -30.0, 2.4, 2.2), (35.0, -10.0, 2.2, 2.6),
                              (4.0, 20.0, 2.0, 2.0), (20.0, -20.0, 2.0, 2.4)):
        f0.prism(h, "Frame", aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, 24.0, 24.7)
        f0.prism(h, "Vent", aa - ww / 2 + 0.25, aa + ww / 2 - 0.25, bb - dd / 2 + 0.25, bb + dd / 2 - 0.25, 24.7, 24.82)
    label(h, outer(h, p0), "25 BANK STREET", G - 2.0, 0.8, frac=0.5)


def bank40(h, s):
    """40 Bank Street (2003, 153 m): a cream stone tower with a regular grid of paired windows
    between stone piers, rounded cylindrical corner piers with white bands, and a flat roof with
    rows of white chiller units and a central framed plant enclosure (aerial view, January 2027;
    the facade is stone-coloured, not blue glass)."""
    H = float(s.get("h") or 153.0)
    p0 = plan(s, least=0.2)
    G = 10.5
    p = p0.buffer(-1.0)
    if p.is_empty or p.geom_type != "Polygon":
        p = p0
    zr = H - 1.0
    h.shell("StoneDk", p, 0, G)
    for w in outer(h, p):
        if w.len < 1.2:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.85, 0.09)
        h.pane("ShopCool", w, 0.7, w.len - 0.7, 1.5, G - 1.4, 0.1)
        ns = max(1, round(w.len / 4.8))
        for i in range(ns + 1):
            ss = 0.7 + (w.len - 1.4) * i / ns
            h.pane("Cream", w, max(0.3, ss - 0.3), min(w.len - 0.3, ss + 0.3), 1.5, G - 1.4, 0.18)
        h.pane("Trim", w, -0.2, w.len + 0.2, G - 1.1, G - 0.3, 0.42)
    h.shell("Cream", p, G + 0.15, zr)
    walls = outer(h, p)
    nf = max(18, round((zr - G - 0.15) / 3.85))
    fh = (zr - G - 0.15) / nf
    for w in walls:
        if w.len < 1.2:
            continue
        bay = max(2, round(w.len / 2.9))
        bw = w.len / bay
        for k in range(nf):
            z0 = G + 0.15 + k * fh
            z1 = z0 + fh
            h.pane("Stone", w, 0, w.len, z0, z0 + 0.28, 0.1)
            zw0, zw1 = z0 + fh * 0.24, z1 - fh * 0.16
            for i in range(bay):
                sc = (i + 0.5) * bw
                hw_ = bw * 0.27
                h.pane("Frame", w, sc - hw_ - 0.09, sc + hw_ + 0.09, zw0 - 0.08, zw1 + 0.08, 0.1)
                h.pane("GlassDk" if (k + i) % 4 else "GlassBlue", w, sc - hw_, sc + hw_, zw0, zw1, 0.14)
        for i in range(bay + 1):
            ss = w.len * i / bay
            h.pane("Cream", w, max(0.0, ss - 0.28), min(w.len, ss + 0.28), G + 0.15, zr, 0.3)
        h.pane("White", w, 0, w.len, zr - 1.1, zr + 0.4, 0.5)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    for sa in (-1, 1):
        for sb in (-1, 1):
            x, y, _ = f.p(sa * (L / 2 - 0.8), sb * (W / 2 - 0.8), 0)
            ring = h.ngon(12, 2.1, x, y)
            h.prism("Cream", ring, 0, zr + 0.3)
            h.prism("StoneDk", h.ngon(12, 2.25, x, y), 0, G)
            for k in range(nf + 1):
                zz = G + 0.15 + k * fh
                h.prism("White", h.ngon(12, 2.26, x, y), zz - 0.15, zz + 0.16)
            h.prism("White", h.ngon(12, 2.3, x, y), zr - 0.4, zr + 0.55)
    h.lid("Path", p, zr)
    white_rim(h, p, zr, mat="White", rim=1.4, thick=0.5)
    A, B = L / 2 - 2.6, W / 2 - 2.6
    roof_rect(h, f, "Metal", -A, A, -B, B, zr + 0.06, w=0.16)
    for k in range(4):
        aa = -A + 5.0 + k * (2 * A - 10.0) / 3.0
        fan_unit(h, f, aa, B - 4.0, zr, w=5.4, d=2.8, hgt=1.3, fans=2, along="a", body="Frame")
        fan_unit(h, f, aa, -B + 4.0, zr, w=5.4, d=2.8, hgt=1.3, fans=2, along="a", body="Frame")
    for (aa, bb) in ((-A + 4.0, 0.0), (A - 4.0, 0.0)):
        fan_unit(h, f, aa, bb, zr, w=2.8, d=4.0, hgt=1.3, fans=2, along="b", body="Frame")
    roof_rect(h, f, "Metal", -10.0, 10.0, -4.0, 6.0, zr + 3.05, w=0.32)
    for aa in (-10.0, -3.3, 3.3, 10.0):
        for bb in (-4.0, 1.0, 6.0):
            q0 = f.p(aa, bb, zr)
            h.box("Metal", q0[0] - 0.08, q0[0] + 0.08, q0[1] - 0.08, q0[1] + 0.08, zr, zr + 3.1)
    f.prism(h, "Duct", -8.5, -2.0, -2.4, 4.4, zr, zr + 1.5)
    f.prism(h, "Bronze", -8.3, -2.2, -2.2, 1.0, zr + 1.5, zr + 2.2)
    f.prism(h, "Bronze", -6.0, 8.5, 0.2, 4.2, zr, zr + 1.8)
    f.prism(h, "Duct", -7.0, 6.0, 1.0, 3.0, zr + 1.8, zr + 2.4)
    label(h, outer(h, p0), "40 BANK STREET", G - 2.0, 0.8, frac=0.5)


def westindia(h, s):
    """1 West India Quay (2004, 111 m): from the aerial view and Commons photos (January 2027) the
    plot is the single crescent-shaped residential tower only: a curved glass facade wrapped in
    white balcony ribbons every floor, a glazed top storey under a projecting curved white roof
    slab, and a flat gravel roof with two white triangular skylights. No brick hotel wing stands
    on this plot."""
    H = float(s.get("h") or 111.0)
    p0 = plan(s, least=0.2)
    G = 7.6
    zr = H - 4.2
    p = p0
    h.shell("StoneDk", p, 0, G)
    for w in outer(h, p):
        if w.len < 1.0:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.8, 0.08)
        h.pane("ShopCool", w, 0.5, w.len - 0.5, 1.5, G - 1.5, 0.1)
        nb = max(1, round(w.len / 4.2))
        for i in range(nb + 1):
            ss = 0.5 + (w.len - 1.0) * i / nb
            h.pane("Frame", w, max(0.2, ss - 0.16), min(w.len - 0.2, ss + 0.16), 1.5, G - 1.5, 0.16)
        h.pane("White", w, -0.5, w.len + 0.5, G - 1.3, G - 0.25, 0.75)
        h.pane("Trim", w, 0, w.len, G - 0.25, G + 0.15, 0.35)
    flat_roof(h, p, G + 0.15, rim=0.35, material="Roof")
    h.shell("GlassDk", p, G + 0.15, zr)
    walls = h.walls(p)
    nf = max(18, round((zr - G - 0.15) / 3.15))
    fh = (zr - G - 0.15) / nf
    for w in walls:
        if w.len < 0.8:
            continue
        for k in range(nf):
            z0 = G + 0.15 + k * fh
            h.pane("GlassBlue" if k % 2 == 0 else "Glass", w, 0, w.len, z0 + 0.08, z0 + fh * 0.72, 0.06)
            h.pane("White", w, 0, w.len, z0 + fh * 0.72, z0 + fh * 0.98, 0.36)
            h.pane("Frame", w, 0, w.len, z0 + fh * 0.66, z0 + fh * 0.72, 0.22)
        bay = max(1, round(w.len / 2.0))
        for i in range(bay + 1):
            ss = w.len * i / bay
            h.pane("Frame", w, max(0.0, ss - 0.07), min(w.len, ss + 0.07), G + 0.15, zr, 0.16)
        h.pane("White", w, 0, w.len, zr - 0.6, zr + 0.4, 0.5)
    # glazed top storey under the projecting curved white roof slab
    h.shell("GlassBlue", p, zr + 0.4, H - 0.6)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("GlassDk", w, 0, w.len, zr + 0.5, H - 0.7, 0.08)
        ncol = max(1, round(w.len / 3.2))
        for i in range(ncol + 1):
            ss = w.len * i / ncol
            h.pane("White", w, max(0.0, ss - 0.16), min(w.len, ss + 0.16), zr + 0.4, H - 0.6, 0.2)
        h.pane("Frame", w, 0, w.len, zr + 2.4, zr + 2.62, 0.16)
    h.lid("Roof", p, H - 0.6)
    h.ring("White", p.exterior.coords[:], -1.15, 0.45, H - 0.75, H - 0.25)
    h.ring("Trim", p.exterior.coords[:], -0.2, 0.4, H - 0.25, H + 0.05)
    c, u, v, L, W = rect_of(p, 0)
    f = Frame(c, u, L, W)
    for tri in (((-20.0, -4.0), (-3.0, 4.0), (-12.0, 0.0)), ((6.0, -4.0), (22.0, 4.0), (14.0, 0.0))):
        h.prism("White", [(f.p(a, b, 0)[0], f.p(a, b, 0)[1]) for a, b in tri], H - 0.55, H + 0.75)
    for (aa, bb, ww, dd) in ((-24.0, 2.0, 3.6, 2.4), (18.0, -2.0, 3.0, 2.2), (0.0, 4.0, 2.6, 2.0)):
        f.prism(h, "Vent", aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, H - 0.6, H + 0.5)
    label(h, outer(h, p0), "1 WEST INDIA QUAY", G - 1.6, 0.7, frac=0.72)


def arch_z(b, W, ze, rise):
    return ze + rise * math.cos(math.pi * b / W)


def crossrail(h, s):
    """Crossrail Place (2015): the long boat-shaped building over North Dock: a stone-and-timber
    hull base with glazed shops and a timber soffit band, pale ETFE cushion roof in a triangular
    diagrid tapering to pointed ends, the roof garden as staggered planted green diamonds along
    the spine, dark diamond glass clusters near both ends, and an open timber fan over the west
    end (aerial view, January 2027)."""
    from shapely.geometry import Polygon
    p0 = plan(s, least=0.2)
    c0, u0, _v0, L0, W0 = rect_of(p0, 0)
    f = Frame(c0, u0, L0, W0)
    A, B = 149.0, 17.6
    ze, rise = 8.4, 8.8

    def hw(a):
        q = max(0.0, 1.0 - (abs(a) / A) ** 2.4)
        return B * (q ** 0.58)

    NS = 36
    top_ring = [f.p(-A + 2 * A * i / NS, hw(-A + 2 * A * i / NS) * 0.985, 0)[:2] for i in range(NS + 1)]
    bot_ring = [f.p(-A + 2 * A * i / NS, -hw(-A + 2 * A * i / NS) * 0.985, 0)[:2] for i in range(NS, -1, -1)]
    hull = Polygon(top_ring + bot_ring[1:])
    h.shell("StoneDk", hull, 0, ze)
    walls = outer(h, hull)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.9, 0.08)
        h.pane("ShopCool", w, 0.4, w.len - 0.4, 1.5, ze - 2.0, 0.1)
        nb = max(1, round(w.len / 4.0))
        for i in range(nb + 1):
            ss = 0.4 + (w.len - 0.8) * i / nb
            h.pane("WoodDk", w, max(0.2, ss - 0.18), min(w.len - 0.2, ss + 0.18), 1.5, ze - 2.0, 0.17)
        h.pane("Frame", w, 0.4, w.len - 0.4, 3.1, 3.26, 0.14)
        h.pane("Wood", w, 0, w.len, ze - 1.9, ze + 0.22, 0.34)
        h.pane("WoodDk", w, 0, w.len, ze - 0.22, ze, 0.38)
    # signs on the long hull sides
    long_walls = [w for w in walls if w.len > 12.0]
    for wsign in long_walls[:2]:
        sign(h, wsign, wsign.len * 0.35, ze - 2.6, 1.0, "CROSSRAIL PLACE", "Board", "DarkBlue", wide=min(wsign.len * 0.3, 15.0))
        sign(h, wsign, wsign.len * 0.65, ze - 2.6, 1.0, "ELIZABETH LINE", "Board", "DarkBlue", wide=min(wsign.len * 0.24, 11.0))
    # ETFE roof: triangular facets on a curved lens plan
    NA, NT = 46, 8
    aas = [-A + 2 * A * i / NA for i in range(NA + 1)]
    ts = [-1.0 + 2.0 * j / NT for j in range(NT + 1)]

    def sp(a, t, lift=0.0):
        w = hw(a) * 0.985
        zz = ze + rise * (max(0.0, 1.0 - t * t) ** 0.62) + lift
        return f.p(a, t * w, zz)

    def cell_mat(i, j):
        am = (aas[i] + aas[i + 1]) / 2
        tm = (ts[j] + ts[j + 1]) / 2
        # central planted diamonds, staggered north and south of the spine
        if -88.0 < am < 94.0:
            if j in (5, 6) and i % 3 != 0:
                return "Leaf" if i % 2 else "Green"
            if j in (1, 2) and i % 3 != 2:
                return "Leaf" if i % 2 else "Green"
            if j in (3, 4):
                return "Path" if i % 2 else "Wood"
        # dark diamond glass clusters near both ends and small ones at the tips
        if (abs(tm) < 0.64 and ((-116.0 < am < -82.0) or (82.0 < am < 122.0))) or (abs(am) > 126.0 and abs(tm) < 0.5):
            if (i + j) % 2 == 0:
                return "GlassDk" if (i // 2 + j) % 2 else "ShopCool"
        return "Frame" if (i + j) % 2 == 0 else "Net"

    for i in range(NA):
        for j in range(NT):
            mat = cell_mat(i, j)
            q = [sp(aas[i], ts[j]), sp(aas[i + 1], ts[j]), sp(aas[i + 1], ts[j + 1]), sp(aas[i], ts[j + 1])]
            face2(h, mat, q)
    # diagrid ribs: cell edges and diagonals
    for i in range(NA + 1):
        for j in range(NT + 1):
            if j < NT:
                face2(h, "Metal", [sp(aas[i], ts[j], 0.05), sp(aas[i], ts[j + 1], 0.05), sp(aas[i], ts[j + 1], 0.14), sp(aas[i], ts[j], 0.14)])
            if i < NA:
                face2(h, "Metal", [sp(aas[i], ts[j], 0.05), sp(aas[i + 1], ts[j], 0.05), sp(aas[i + 1], ts[j], 0.14), sp(aas[i], ts[j], 0.14)])
    for i in range(NA):
        for j in range(NT):
            face2(h, "Frame", [sp(aas[i], ts[j], 0.06), sp(aas[i + 1], ts[j + 1], 0.06), sp(aas[i + 1], ts[j + 1], 0.13), sp(aas[i], ts[j], 0.13)])
            face2(h, "Frame", [sp(aas[i], ts[j + 1], 0.06), sp(aas[i + 1], ts[j], 0.06), sp(aas[i + 1], ts[j], 0.13), sp(aas[i], ts[j + 1], 0.13)])
    # trees and shrubs on the planted cells
    for i in range(NA):
        am = (aas[i] + aas[i + 1]) / 2
        if not (-88.0 < am < 94.0):
            continue
        for j in (1, 2, 5, 6):
            if cell_mat(i, j) not in ("Leaf", "Green"):
                continue
            tm = (ts[j] + ts[j + 1]) / 2
            if (i + j) % 2 == 0:
                q = sp(am, tm, 0.1)
                tree(h, q[0], q[1], q[2], high=3.4, r=1.5)
            elif (i * 3 + j) % 4 == 0:
                q = sp(am, tm, 0.1)
                bush(h, q[0], q[1], q[2], r=1.2, mat="Leaf" if (i + j) % 3 else "LeafLt")
    # open timber fan rising over the west end: arched lattice of curved ribs and rails
    a_f0, a_f1 = -A + 8.0, -A + 34.0
    for k in range(9):
        t0 = -0.92 + 1.84 * k / 8.0
        for seg in range(8):
            s0, s1 = seg / 8.0, (seg + 1) / 8.0
            a0_, a1_ = a_f0 + (a_f1 - a_f0) * s0, a_f0 + (a_f1 - a_f0) * s1
            lift0 = 9.5 * (max(0.0, 1.0 - (2.0 * s0 - 0.55) ** 2) ** 0.8) * (1.0 - 0.3 * abs(t0))
            lift1 = 9.5 * (max(0.0, 1.0 - (2.0 * s1 - 0.55) ** 2) ** 0.8) * (1.0 - 0.3 * abs(t0))
            q = [sp(a0_, t0 - 0.022, lift0), sp(a1_, t0 - 0.022, lift1), sp(a1_, t0 + 0.022, lift1), sp(a0_, t0 + 0.022, lift0)]
            face2(h, "Wood", q)
    for seg in range(0, 8, 2):
        s_ = (seg + 1) / 8.0
        aa = a_f0 + (a_f1 - a_f0) * s_
        for k in range(8):
            t0 = -0.92 + 1.84 * k / 8.0
            t1 = -0.92 + 1.84 * (k + 1) / 8.0
            lift = 9.5 * (max(0.0, 1.0 - (2.0 * s_ - 0.55) ** 2) ** 0.8)
            face2(h, "WoodDk", [sp(aa, t0, lift * (1.0 - 0.3 * abs(t0))), sp(aa, t1, lift * (1.0 - 0.3 * abs(t1))),
                                sp(aa, t1, lift * (1.0 - 0.3 * abs(t1)) + 0.22), sp(aa, t0, lift * (1.0 - 0.3 * abs(t0)) + 0.22)])
    for k in range(8):
        t0 = -0.92 + 1.84 * k / 8.0
        t1 = -0.92 + 1.84 * (k + 1) / 8.0
        for sgn in (-1, 1):
            tm, s_ = (t0 + t1) / 2, 0.42 if sgn < 0 else 0.72
            face2(h, "WoodDk", [sp(a_f0 + (a_f1 - a_f0) * s_, t0, 9.0), sp(a_f0 + (a_f1 - a_f0) * (s_ + 0.18), t1, 8.0),
                                 sp(a_f0 + (a_f1 - a_f0) * (s_ + 0.18), t1, 8.2), sp(a_f0 + (a_f1 - a_f0) * s_, t0, 9.2)])


def wall_facing(h, f, a, b0, b1, tx, ty):
    """A wall in frame f at constant a from b0 to b1, turned so its outside faces (tx, ty)."""
    p1, p2 = f.p(a, b0)[:2], f.p(a, b1)[:2]
    w = h.wall(p1, p2)
    if w.n.x * tx + w.n.y * ty < 0:
        w = h.wall(p2, p1)
    return w


def dlr(h, s):
    """Canary Wharf DLR station (1991): a long capsule of a glazed barrel vault with wide pale
    arch bands alternating with glazed bays, a white ridge light, fine white glazing bars,
    red-brown arch rims, rounded glazed end screens, over an island platform, side platforms and
    two tracks, with benches, totems and blue DLR roundels (aerial view, January 2027)."""
    p0 = plan(s, least=0.2)
    c0, u0, _v0, L0, W0 = rect_of(p0)
    f = Frame(c0, u0, L0, W0)
    A, B = 50.8, 15.8
    ze, zr = 7.1, 14.3
    rise = zr - ze

    def hw(a):
        q = max(0.0, 1.0 - min(1.0, abs(a) / A) ** 6.0)
        return B * (q ** (1.0 / 6.0))

    from shapely.geometry import Polygon
    NS = 28
    ring = [f.p(-A + 2 * A * i / NS, hw(-A + 2 * A * i / NS) * 0.985, 0)[:2] for i in range(NS + 1)]
    ring2 = [f.p(-A + 2 * A * i / NS, -hw(-A + 2 * A * i / NS) * 0.985, 0)[:2] for i in range(NS, -1, -1)]
    deck = Polygon(ring + ring2[1:])
    h.shell("StoneDk", deck, 6.25, 6.95)
    h.lid("Trim", deck, 6.95)
    h.ring("White", deck.exterior.coords[:], 0, 0.18, 6.95, 7.12)
    for k in range(9):
        aa = -42.0 + k * 10.5
        for sb in (-1, 1):
            bb = sb * (hw(aa) - 3.4)
            x, y, _ = f.p(aa, bb, 0)
            h.box("Vent", x - 0.5, x + 0.5, y - 0.5, y + 0.5, 0.0, 6.3)
            h.box("StoneDk", x - 0.8, x + 0.8, y - 0.8, y + 0.8, 0.0, 0.6)
    # two tracks and sleepers
    for tb in (-6.8, 6.8):
        for db in (-0.72, 0.72):
            f.prism(h, "Steel", -47.0, 47.0, tb + db - 0.06, tb + db + 0.06, 6.95, 7.14)
        for k in range(24):
            aa = -45.0 + 90.0 * k / 23.0
            f.prism(h, "WoodDk", aa - 0.16, aa + 0.16, tb - 1.05, tb + 1.05, 6.96, 7.04)
    # island platform and side platforms with yellow tactile edges
    plats = [(-4.9, 4.9, -45.5, 45.5), (-hw(0) + 0.9, -8.8, -39.0, 39.0), (8.8, hw(0) - 0.9, -39.0, 39.0)]
    for (b0, b1, a0_, a1_) in plats:
        f.prism(h, "Stone", a0_, a1_, b0, b1, 6.75, 7.9)
        f.prism(h, "Path", a0_, a1_, b0, b1, 7.9, 7.96)
        for edge in (b0, b1):
            nb = edge + (0.2 if abs(edge) == abs(b0) else -0.2)
            f.prism(h, "Yellow", a0_, a1_, nb - 0.16, nb + 0.16, 7.96, 7.99)
        midb = (b0 + b1) / 2
        for aa in (-28.0, 0.0, 28.0):
            f.prism(h, "Wood", aa - 1.6, aa + 1.6, midb - 0.34, midb + 0.34, 8.22, 8.32)
            for db in (-1.3, 1.3):
                f.prism(h, "Steel", aa + db - 0.07, aa + db + 0.07, midb - 0.3, midb + 0.3, 7.96, 8.22)
            f.prism(h, "Steel", aa - 1.55, aa + 1.55, midb + 0.28, midb + 0.34, 8.32, 8.75)
        for aa in (-13.0, 15.0):
            f.prism(h, "Steel", aa - 0.1, aa + 0.1, midb - 0.1, midb + 0.1, 7.96, 9.4)
            f.prism(h, "DarkBlue", aa - 0.7, aa + 0.7, midb - 0.1, midb + 0.1, 9.3, 10.0)
            f.prism(h, "ShopCool", aa - 0.62, aa + 0.62, midb - 0.13, midb + 0.13, 9.37, 9.93)
            wb = wall_facing(h, f, aa, midb - 0.14, midb - 0.14 + 0.01, 0, 0) if False else None
    # glazed vault with wide pale arch bands, glazed bays, sub-ribs and ridge light
    NA, NT = 30, 8
    aas = [-A + 2 * A * i / NA for i in range(NA + 1)]
    ts = [-1.0 + 2.0 * j / NT for j in range(NT + 1)]
    band = [i % 3 == 1 for i in range(NA)]

    def sp(a, t, lift=0.0):
        return f.p(a, t * hw(a) * 0.985, ze + rise * (max(0.0, 1.0 - t * t) ** 0.55) + lift)

    for i in range(NA):
        for j in range(NT):
            q = [sp(aas[i], ts[j]), sp(aas[i + 1], ts[j]), sp(aas[i + 1], ts[j + 1]), sp(aas[i], ts[j + 1])]
            if band[i]:
                face2(h, "Trim" if (i // 3) % 2 else "Stone", q)
            else:
                face2(h, "ShopCool" if j % 3 else "GlassBlue", q)
    # white ribs: longitudinal glazing bars and bay ribs, plus heavy band edges
    for j in range(NT + 1):
        for i in range(NA):
            if band[i]:
                continue
            q = [sp(aas[i], ts[j], 0.05), sp(aas[i + 1], ts[j], 0.05), sp(aas[i + 1], ts[j], 0.15), sp(aas[i], ts[j], 0.15)]
            face2(h, "Frame", q)
    for i in range(NA + 1):
        for j in range(NT):
            if i == 0 or i == NA:
                continue
            w0 = 0.4 if (i % 3 == 0 or i % 3 == 1) else 0.14
            q = [sp(aas[i], ts[j], 0.05), sp(aas[i], ts[j + 1], 0.05), sp(aas[i], ts[j + 1], 0.05 + w0), sp(aas[i], ts[j], 0.05 + w0)]
            face2(h, "Trim" if (i % 3 == 1) else "Frame", q)
    # central white ridge light and eaves gutters
    for i in range(NA):
        a0_, a1_ = aas[i], aas[i + 1]
        if band[i]:
            face2(h, "White", [sp(a0_, -0.09, 0.06), sp(a1_, -0.09, 0.06), sp(a1_, 0.09, 0.06), sp(a0_, 0.09, 0.06)])
        else:
            face2(h, "White", [sp(a0_, -0.08, 0.06), sp(a1_, -0.08, 0.06), sp(a1_, -0.08, 0.42), sp(a0_, -0.08, 0.42)])
            face2(h, "White", [sp(a0_, 0.08, 0.06), sp(a1_, 0.08, 0.06), sp(a1_, 0.08, 0.42), sp(a0_, 0.08, 0.42)])
            face2(h, "White", [sp(a0_, 0.08, 0.42), sp(a1_, 0.08, 0.42), sp(a1_, -0.08, 0.42), sp(a0_, -0.08, 0.42)])
    for sgn in (-1, 1):
        for i in range(NA):
            if aas[i] < -A + 1.5 and sgn < 0 or aas[i + 1] > A - 1.5 and sgn > 0:
                continue
            q = [sp(aas[i], sgn * 1.0, 0.03), sp(aas[i + 1], sgn * 1.0, 0.03), sp(aas[i + 1], sgn * 1.0, 0.24), sp(aas[i], sgn * 1.0, 0.24)]
            face2(h, "White", q)
    # glazed end screens with red-brown arch rims, name boards and DLR roundels
    for sgn in (-1, 1):
        ae = sgn * (A - 0.25)
        w0 = hw(ae) * 0.985
        screen = [f.p(ae, -w0, ze - 0.7)] + [sp(ae, ts[j]) for j in range(NT + 1)] + [f.p(ae, w0, ze - 0.7)]
        outv = (u0[0] * sgn, u0[1] * sgn, 0.0)
        face2(h, "GlassBlue", screen, outv)
        for j in range(1, NT):
            if j == NT // 2:
                continue
            qa, qb = sp(ae, ts[j]), f.p(ae, ts[j] * w0, ze - 0.7)
            face2(h, "Frame", [qa, qb, (qb[0], qb[1], qb[2] + 0.14), (qa[0], qa[1], qa[2] + 0.14)])
        for j in range(NT):
            face2(h, "Red", [sp(ae, ts[j], 0.14), sp(ae, ts[j + 1], 0.14), sp(ae, ts[j + 1], 0.46), sp(ae, ts[j], 0.46)], outv)
        we = f.end_wall(h, ae + sgn * 0.35, -w0 * 0.48, w0 * 0.48)
        if we.len > 4.0:
            zc = ze + rise * 0.42
            h.pane("Board", we, we.len / 2 - 3.8, we.len / 2 + 3.8, zc + 0.7, zc + 1.9, 0.22)
            h.text(we, we.len / 2, zc + 0.88, 0.92, "CANARY WHARF", "DarkBlue", 0.3, most=7.0)
            rr = 1.35
            cxp, czp = 3.0, zc - 2.3
            disc = [we.p(cxp + rr * math.cos(t * math.pi / 8), czp + rr * math.sin(t * math.pi / 8), 0.16) for t in range(16)]
            h.face("Blue", disc, (we.n.x, we.n.y, 0))
            bar = [we.p(cxp - rr, czp - 0.36, 0.2), we.p(cxp + rr, czp - 0.36, 0.2), we.p(cxp + rr, czp + 0.36, 0.2), we.p(cxp - rr, czp + 0.36, 0.2)]
            h.face("Board", bar, (we.n.x, we.n.y, 0))
            h.text(we, cxp, czp - 0.3, 0.46, "DLR", "Blue", 0.24, most=2.0)


def tube(h, s):
    """Canary Wharf Jubilee line station (1999, Foster + Partners): from the aerial view and
    Commons photo (January 2027) the canopy is a D-shaped quarter-ellipsoid glass shell: a tall
    glazed arch opening onto the plaza along its straight side, the curved glass roof sloping
    down into the park at the curved edge, with white steel ribs, a grid of glazing bars, stone
    plinths, and the station entrance with its blue CANARY WHARF STATION fascia under the arch."""
    p0 = plan(s, least=0.2)
    c0, u0, _v0, L0, W0 = rect_of(p0)
    f = Frame(c0, u0, L0, W0)   # a = east, b = north
    a0, A, B, Z = -13.5, 27.8, 13.3, 10.6
    h.shell("StoneDk", p0, 0, 0.32)
    h.ring("Stone", p0.exterior.coords[:], 0.0, 0.4, 0.25, 0.5)

    def puv(v, t, lift=0.0):
        s = math.sqrt(max(0.0, 1.0 - v * v))
        a = a0 + A * s * t
        b = v * B * 0.985
        z = Z * s * math.sqrt(max(0.0, 1.0 - t * t)) + 0.35 + lift
        return f.p(a, b, z)

    NV, NT = 18, 7
    vs = [-1.0 + 2.0 * i / NV for i in range(NV + 1)]
    ts = [i / NT for i in range(NT + 1)]
    for i in range(NV):
        for j in range(NT):
            q = [puv(vs[i], ts[j]), puv(vs[i + 1], ts[j]), puv(vs[i + 1], ts[j + 1]), puv(vs[i], ts[j + 1])]
            face2(h, "ShopCool" if (i + j) % 3 else "GlassBlue", q)
    # radial and concentric white glazing bars
    for i in range(NV + 1):
        for j in range(NT):
            q = [puv(vs[i], ts[j], 0.05), puv(vs[i], ts[j + 1], 0.05), puv(vs[i] + 0.012, ts[j + 1], 0.09), puv(vs[i] + 0.012, ts[j], 0.09)]
            face2(h, "Frame", q)
    for j in range(NT + 1):
        for i in range(NV):
            q = [puv(vs[i], ts[j], 0.05), puv(vs[i + 1], ts[j], 0.05), puv(vs[i + 1], min(1.0, ts[j] + 0.03), 0.09), puv(vs[i], min(1.0, ts[j] + 0.03), 0.09)]
            face2(h, "Frame", q)
    # white steel arch rim along the straight (plaza) edge and the low curved base rim
    for i in range(NV):
        face2(h, "White", [puv(vs[i], 0.0, 0.2), puv(vs[i + 1], 0.0, 0.2), puv(vs[i + 1], 0.055, 0.2), puv(vs[i], 0.055, 0.2)])
        a1, a2 = puv(vs[i], 0.0, 0.2), puv(vs[i + 1], 0.0, 0.2)
        face2(h, "White", [(a1[0], a1[1], a1[2]), (a2[0], a2[1], a2[2]), (a2[0], a2[1], a2[2] - 0.55), (a1[0], a1[1], a1[2] - 0.55)])
    for i in range(NV):
        face2(h, "Metal", [puv(vs[i], 1.0, 0.02), puv(vs[i + 1], 1.0, 0.02), puv(vs[i + 1], 1.0, 0.3), puv(vs[i], 1.0, 0.3)])
    # entrance wall beneath the arch: dark glazing, doors, blue name band and roundel
    w = wall_facing(h, f, a0 + 2.4, -9.2, 9.2, -u0[0], -u0[1])
    h.pane("Stone", w, 0, w.len, 0, 5.6, 0.05)
    h.pane("Dark", w, 0.45, w.len - 0.45, 0.1, 5.0, 0.12)
    nb = 8
    for i in range(nb + 1):
        ss = 0.45 + (w.len - 0.9) * i / nb
        h.pane("Frame", w, max(0.2, ss - 0.11), min(w.len - 0.2, ss + 0.11), 0.1, 5.0, 0.2)
    for i in range(nb):
        a = 0.45 + (w.len - 0.9) * i / nb + 0.16
        b = 0.45 + (w.len - 0.9) * (i + 1) / nb - 0.16
        h.pane("ShopCool" if i % 2 else "GlassBlue", w, a, b, 1.5, 4.45, 0.16)
        h.pane("GlassDk", w, a, b, 0.2, 1.4, 0.16)
    # central double doors with white frames
    mid = w.len / 2
    h.pane("Frame", w, mid - 2.0, mid + 2.0, 0.1, 3.0, 0.24)
    h.pane("ShopCool", w, mid - 1.85, mid - 0.08, 0.3, 2.85, 0.27)
    h.pane("ShopCool", w, mid + 0.08, mid + 1.85, 0.3, 2.85, 0.27)
    h.pane("Frame", w, mid - 0.08, mid + 0.08, 0.3, 2.85, 0.3)
    # blue CANARY WHARF STATION band and Underground roundel
    h.pane("DarkBlue", w, 0.2, w.len - 0.2, 4.6, 5.75, 0.3)
    h.text(w, mid + 0.8, 4.82, 0.62, "CANARY WHARF STATION", "White", 0.36, most=12.5)
    rr, cx = 0.72, 1.7
    outer_pts = [w.p(cx + rr * math.cos(t * math.pi / 8), 5.17 + rr * math.sin(t * math.pi / 8), 0.36) for t in range(16)]
    inner_pts = [w.p(cx + rr * 0.56 * math.cos(t * math.pi / 8), 5.17 + rr * 0.56 * math.sin(t * math.pi / 8), 0.4) for t in range(16)]
    h.face("SignRed", outer_pts, (w.n.x, w.n.y, 0))
    h.face("Board", inner_pts, (w.n.x, w.n.y, 0))
    bar = [w.p(cx - rr * 1.2, 5.17 - 0.24, 0.44), w.p(cx + rr * 1.2, 5.17 - 0.24, 0.44), w.p(cx + rr * 1.2, 5.17 + 0.24, 0.44), w.p(cx - rr * 1.2, 5.17 + 0.24, 0.44)]
    h.face("Blue", bar, (w.n.x, w.n.y, 0))
    h.text(w, cx, 5.02, 0.3, "UNDERGROUND", "White", 0.48, most=1.65)
    # white stone cheek walls flanking the arch feet
    for sb in (-1, 1):
        cw = clip(p0, f, a0, a0 + 3.0, sb * 10.0, sb * 16.0)
        for q in cw:
            h.shell("Stone", q, 0.3, 4.6)
            h.lid("White", q, 4.6)


def museum(h, s):
    """Museum of London Docklands (opened 2003 in the 1802 Georgian sugar warehouses at West
    India Quay): three joined stock-brick warehouse ranges with stone bands and quoins, sash and
    arched windows, loading doors with black hoist beams; each range has three hipped slate roof
    bays with flat lead tops and rooftop hatches (aerial view, January 2027), plus the pedimented
    entrance, bracketed canopy and name."""
    H = float(s.get("h") or 12.8)
    p = plan(s, least=0.2)
    c0, u0, _v0, L0, W0 = rect_of(p, 0)
    f = Frame(c0, u0, L0, W0)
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
                h.pane("Dark", w, ss - 1.0, ss + 1.0, 1.2, 4.6, 0.12)
                h.pane("WoodDk", w, ss - 0.06, ss + 0.06, 1.2, 4.6, 0.16)
                h.pane("Iron", w, ss - 1.2, ss + 1.2, 4.6, 4.95, 0.22)
                h.pane("Iron", w, ss - 0.12, ss + 0.12, 4.95, 7.5, 0.4)
                continue
            for fz, (z0, z1) in enumerate(((1.9, 4.3), (5.5, 7.9), (8.8, 10.8))):
                if z1 > H - 1.4:
                    continue
                window(h, w, ss, 0.6, z0, z1, frame="Frame", glass="GlassDk", trim="Stone")
                h.pane("Trim", w, ss - 0.9, ss + 0.9, z1 + 0.22, z1 + 0.42, 0.14)
        for ss in (0.55, w.len - 0.55):
            for k in range(0, int(H / 1.1)):
                mat = "Stone" if k % 2 == 0 else "StoneDk"
                h.pane(mat, w, max(0.0, ss - (0.62 if k % 2 == 0 else 0.42)), min(w.len, ss + (0.62 if k % 2 == 0 else 0.42)), k * 1.1, k * 1.1 + 0.52, 0.2)
        h.pane("Trim", w, 0, w.len, H - 0.75, H - 0.1, 0.34)
    # three warehouse roofs, each three hipped slate bays with flat lead tops and hatches
    ranges = [(-35.0, -12.0), (-12.0, 12.0), (12.0, 35.0)]
    bays = [(-21.0, -6.8), (-6.8, 6.8), (6.8, 21.0)]
    for (ra0, ra1) in ranges:
        for bi, (ba0, ba1) in enumerate(bays):
            q = clip(p, f, ra0 + 0.1, ra1 - 0.1, ba0 + 0.05, ba1 - 0.05)
            for part in q:
                try:
                    top = h.roof("Slate", part.buffer(0.35), H + 0.3, slope=0.62, eaves=0.25, most=2.2, wall="Brick", top="Lead")
                except Exception:
                    top = H + 1.5
                    h.lid("Slate", part, H + 0.3)
                cc = part.centroid
                # lead hatch and small vent on the flat top
                fh_a, fh_b = 1.0, 1.4
                h.prism("Lead", [(cc.x - fh_a, cc.y - fh_b), (cc.x + fh_a, cc.y - fh_b), (cc.x + fh_a, cc.y + fh_b), (cc.x - fh_a, cc.y + fh_b)], top - 0.1, top + 0.55)
                h.prism("Vent", [(cc.x - 0.4, cc.y + 2.2), (cc.x + 0.4, cc.y + 2.2), (cc.x + 0.4, cc.y + 3.0), (cc.x - 0.4, cc.y + 3.0)], top - 0.1, top + 0.35)
    # pedimented entrance bay on the longest front, with name, canopy and doorway
    w = max(walls, key=lambda q: q.len)
    mid = w.len / 2
    h.pane("Stone", w, mid - 10.0, mid + 10.0, H - 3.2, H - 1.1, 0.4)
    h.text(w, mid, H - 2.85, 1.05, "MUSEUM OF LONDON DOCKLANDS", "DarkBlue", 0.5, most=18.6)
    h.face("Stone", [w.p(mid - 10.6, H - 1.1, 0.42), w.p(mid + 10.6, H - 1.1, 0.42), w.p(mid, H + 2.9, 0.42)], (w.n.x, w.n.y, 0))
    h.face("Brick", [w.p(mid - 9.2, H - 1.3, 0.36), w.p(mid + 9.2, H - 1.3, 0.36), w.p(mid, H + 2.2, 0.36)], (w.n.x, w.n.y, 0))
    h.pane("Stone", w, mid - 0.4, mid + 0.4, H - 0.9, H + 1.9, 0.46)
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
    """Billingsgate Fish Market (1982, the UK's largest inland fish market): from the aerial view
    (January 2027) the long brick hall has a dark low hipped slate roof over the northern half
    with gold ridge rolls, hip and cross seams and white roof lights, and a pale flat roof over
    the southern half, with clerestory windows, brick piers with stone caps, roller-shutter
    loading bays, the market name and the blue FISH MARKET panel."""
    H = float(s.get("h") or 10.9)
    p = plan(s, least=0.2)
    c0, u0, _v0, L0, W0 = rect_of(p, 0)
    f = Frame(c0, u0, L0, W0)   # a = west, b = south
    Hb = 9.4
    h.shell("Brick", p, 0, Hb)
    walls = outer(h, p)
    for wi, w in enumerate(walls):
        if w.len < 1.2:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.1, 0.1)
        h.pane("Stone", w, 0, w.len, 5.0, 5.45, 0.16)
        h.pane("Stone", w, 0, w.len, Hb - 1.3, Hb - 0.75, 0.22)
        h.pane("Trim", w, 0, w.len, Hb - 0.35, Hb + 0.12, 0.32)
        n = max(1, round(w.len / 10.5))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("BrickDk", w, max(0.1, ss - 0.6), min(w.len - 0.1, ss + 0.6), 0.4, Hb - 0.35, 0.28)
            h.pane("Stone", w, max(0.05, ss - 0.74), min(w.len - 0.05, ss + 0.74), Hb - 0.5, Hb + 0.1, 0.36)
        if w.len > 22.0:
            nb = max(2, round(w.len / 7.5))
            for i in range(nb):
                sc = w.len * (i + 0.5) / nb
                h.pane("Frame", w, sc - 1.5, sc + 1.5, 5.65, 8.25, 0.12)
                h.pane("ShopCool" if i % 3 else "GlassBlue", w, sc - 1.35, sc + 1.35, 5.8, 8.1, 0.16)
                h.pane("Frame", w, sc - 0.06, sc + 0.06, 5.8, 8.1, 0.2)
                h.pane("Frame", w, sc - 1.35, sc + 1.35, 6.9, 7.02, 0.2)
                if i % 2 == 0:
                    h.pane("Dark", w, sc - 2.3, sc + 2.3, 0.0, 4.4, 0.18)
                    for k in range(6):
                        h.pane("Metal", w, sc - 2.3, sc + 2.3, 0.08 + k * 0.68, 0.16 + k * 0.68, 0.22)
                    h.pane("Frame", w, sc - 0.06, sc + 0.06, 0.0, 4.4, 0.24)
                    h.pane("Stone", w, sc - 2.6, sc + 2.6, 4.4, 4.9, 0.3)
        else:
            for ss in (w.len * 0.3, w.len * 0.7):
                h.pane("Dark", w, ss - 0.8, ss + 0.8, 0.0, 2.6, 0.14)
                h.pane("Stone", w, ss - 1.0, ss + 1.0, 2.6, 2.95, 0.24)
    # north half: dark low hipped roof with gold ridge rolls, hips and cross seams
    ra0, ra1 = -119.0, 119.0
    rb0, rb1 = -26.6, -5.0
    from shapely.geometry import Polygon as _Poly
    rp = _Poly(f.rect(ra0, ra1, rb0, rb1))
    try:
        rz = h.roof("Slate", rp, Hb + 0.05, slope=0.62, eaves=0.1, most=3.6, wall="Brick", top="Slate")
    except Exception:
        rz = Hb + 3.4
        h.lid("Slate", rp, rz)

    def rib(A, B, w, mat="Gold", lift=0.08):
        dx, dy = B[0] - A[0], B[1] - A[1]
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d * w / 2, dx / d * w / 2
        q = [(A[0] + nx, A[1] + ny, A[2] + lift), (B[0] + nx, B[1] + ny, B[2] + lift),
             (B[0] - nx, B[1] - ny, B[2] + lift), (A[0] - nx, A[1] - ny, A[2] + lift)]
        face2(h, mat, [f.p(*q_) for q_ in q])

    bm = (rb0 + rb1) / 2
    half = (rb1 - rb0) / 2
    ridge_a = (ra1 - ra0) / 2 - half
    rib((ra0 + half, bm, rz), (ra1 - half, bm, rz), 0.55, "Gold", 0.1)
    for sa in (-1, 1):
        ea = ra0 if sa < 0 else ra1
        for eb in (rb0, rb1):
            rib((ea, eb, Hb + 0.05), (ea - sa * half, bm, rz), 0.42, "Gold", 0.1)
    for aa in (-78.0, -46.0, -14.0, 18.0, 50.0, 82.0):
        rib((aa, rb0, Hb + 0.05), (aa, bm, rz), 0.24, "Gold", 0.07)
        rib((aa, rb1, Hb + 0.05), (aa, bm, rz), 0.24, "Gold", 0.07)
    # white roof lights on the south slope
    for (ac, bc, ln) in ((-42.0, -10.6, 6.0), (-28.0, -10.6, 6.0), (14.0, -10.6, 6.0), (28.0, -10.6, 6.0), (62.0, -10.6, 6.0)):
        zb = Hb + 0.05 + 3.6 * max(0.0, min(1.0, (rb1 - bc) / half)) - 0.1
        louvre_unit(h, f, ac - ln / 2, ac + ln / 2, bc - 1.0, bc + 1.0, zb, hgt=0.6, mat="Frame", panel="ShopCool", slats=3)
    # south half: pale flat roof with vents, skylights and a tall white pipe
    sp_roof = _Poly(f.rect(-118.0, 118.0, -4.6, 25.6))
    zs = Hb + 0.2
    h.lid("Cream", sp_roof, zs)
    h.ring("Trim", list(sp_roof.exterior.coords)[:-1], 0, 0.4, zs - 0.05, zs + 0.45)
    for (aa, bb, ww, dd) in ((-92.0, 8.0, 3.2, 1.2), (-70.0, 18.0, 1.6, 1.6), (-58.0, 4.0, 2.4, 1.2), (-34.0, 14.0, 3.0, 1.2),
                              (-20.0, 20.0, 1.4, 1.4), (4.0, 12.0, 2.6, 1.2), (18.0, 22.0, 1.6, 1.6), (30.0, 6.0, 3.2, 1.2),
                              (48.0, 16.0, 2.2, 1.2), (66.0, 4.0, 2.6, 1.2), (82.0, 18.0, 1.6, 1.6), (96.0, 8.0, 2.4, 1.2),
                              (-8.0, 4.0, 1.4, 1.4), (40.0, 22.0, 1.4, 1.4)):
        f.prism(h, "White" if (int(aa) // 2) % 2 else "Vent", aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, zs, zs + 0.55)
        f.prism(h, "Metal", aa - ww / 2 - 0.08, aa + ww / 2 + 0.08, bb - dd / 2 - 0.08, bb + dd / 2 + 0.08, zs + 0.55, zs + 0.66)
    for (aa, bb, ww, dd) in ((-48.0, 8.0, 12.0, 1.4), (22.0, 16.0, 10.0, 1.4)):
        f.prism(h, "Frame", aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, zs, zs + 0.32)
        f.prism(h, "ShopCool", aa - ww / 2 + 0.2, aa + ww / 2 - 0.2, bb - dd / 2 + 0.2, bb + dd / 2 - 0.2, zs + 0.32, zs + 0.4)
    x, y, _ = f.p(-9.0, 7.5, 0)
    h.box("White", x - 0.5, x + 0.5, y - 0.5, y + 0.5, zs, zs + 2.1)
    # the market name on the north front and the blue FISH MARKET panel
    north = [q for q in walls if q.n.y > 0.5]
    w = max(north, key=lambda q: q.len) if north else max(walls, key=lambda q: q.len)
    mid = w.len / 2
    h.pane("Board", w, mid - 17.5, mid + 17.5, 5.7, 7.5, 0.34)
    h.text(w, mid, 6.1, 1.5, "BILLINGSGATE MARKET", "DarkBlue", 0.42, most=32.0)
    h.pane("Blue", w, mid - 3.4, mid + 3.4, 7.95, 8.75, 0.3)
    h.text(w, mid, 8.12, 0.6, "FISH MARKET", "White", 0.38, most=5.8)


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
