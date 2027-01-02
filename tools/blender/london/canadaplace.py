"""Canada Place, 16-19 Canada Square, Canary Wharf (plot 2224797, 25 m).

The Waitrose/Third Space building east of Canada Square Park: a long teal-glass block on a
shallow curved east frontage, with a grille band, external stainless fins, a roof-edge lattice
truss, a glazed west entrance canopy (Waitrose), a high arched slatted glass wall on the east,
and a roof of sawtooth skylights, green meadow beds and the big circular drum with its white
ribbed half, glazed half and white lantern.

Reference: Google Street View photo spheres around the building, viewed January 2027
(reference only); Google satellite roof view, January 2027 (reference only); Wikimedia Commons
photos by Fred Romero (CC BY 2.0) and the 2006 Panoramio view (CC BY 3.0) for the facade.

Usage: blender --background --python tools/blender/london/canadaplace.py -- <raw folder>
Then compress lo_canadaplace.glb with gltf-transform optimize --compress meshopt into
public/models, run tools/blender/london/register.py, and update landmarks.ts/photos.ts.
"""
import math
import os
import sys

import bpy
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from london_kit import GLOW, axes, base, export, outer, plan, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
PID = 2224797
H = 24.0  # facade top (the roof plant rises above it)


def bar(h, mat, a, b, half=0.06):
    """A thin square bar between two 3D points."""
    ax, ay, az = a
    bx, by, bz = b
    dy, dz = by - ay, bz - az
    lyz = math.hypot(dy, dz) or 1.0
    py, pz = -dz / lyz * half, dy / lyz * half
    h.solid(mat, [
        (ax - half, ay - py, az - pz), (ax + half, ay - py, az - pz),
        (ax + half, ay + py, az + pz), (ax - half, ay + py, az + pz),
        (bx - half, by - py, bz - pz), (bx + half, by - py, bz - pz),
        (bx + half, by + py, bz + pz), (bx - half, by + py, bz + pz),
    ], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


class Frame:
    """Local frame of the building: a along the long facade (ESE), b across it (NNE)."""

    def __init__(self, th):
        self.ux, self.uy = math.cos(th), math.sin(th)
        self.vx, self.vy = -self.uy, self.ux

    def p(self, a, b, z=0.0):
        return (self.ux * a + self.vx * b, self.uy * a + self.vy * b, z)

    def rect(self, a0, a1, b0, b1):
        return [self.p(a0, b0)[:2], self.p(a1, b0)[:2], self.p(a1, b1)[:2], self.p(a0, b1)[:2]]

    def prism(self, h, mat, a0, a1, b0, b1, z0, z1):
        h.prism(mat, self.rect(a0, a1, b0, b1), z0, z1)

    def face(self, h, mat, pts, lift=0.0):
        h.face(mat, [self.p(a, b, z + lift) for a, b, z in pts], (0, 0, 1))

    def ngon(self, n, r, a, b, phase=0.0):
        pts = []
        for i in range(n):
            t = phase + 2 * math.pi * i / n
            q = self.p(a + r * math.cos(t), b + r * math.sin(t), 0)
            pts.append(q[:2])
        return pts


def geoms(k, w, z0, z1, d=0.10, mat="Frame", frame="Frame", cols=None):
    """Grid of glazing bars on one bay: horizontals and verticals over a glass pane."""
    n = cols or max(1, round(w / 2.3))
    for i in range(n + 1):
        s = w * i / n
        h.pane(frame, w, max(0.0, s - 0.055), min(w.len, s + 0.055), z0, z1, d + 0.05)
    for k in range(1, 4):
        zz = z0 + (z1 - z0) * k / 4
        h.pane("Frame", w, 0, w.len, zz - 0.05, zz + 0.05, d + 0.04)


def facade(h, p, f, walls):
    """Teal fritted glass curtain wall, dark plinth, grille band, steel fins, west canopy bay
    and the tall slatted arched glass wall on the curved east frontage."""
    h.shell("TealDk", p, 0, H)
    for wi, w in enumerate(walls):
        if w.len < 0.6:
            continue
        mx, my = w.p(w.len / 2, H / 2, 0)[:2]
        am, bm = mx * f.ux + my * f.uy, mx * f.vx + my * f.vy
        nu, nv = w.n.x * f.ux + w.n.y * f.uy, w.n.x * f.vx + w.n.y * f.vy
        is_west = nu < -0.6 and w.len > 35.0
        is_east = nu > 0.25 and am > 35.0
        # dark plinth and ground-floor glazing
        h.pane("Plinth", w, 0, w.len, 0, 0.85, 0.12)
        h.pane("DarkBlue", w, 0, w.len, 0.85, 1.05, 0.15)
        h.pane("TealDk", w, 0, w.len, 1.05, 4.5, 0.08)
        nb = max(1, round(w.len / 2.2))
        for i in range(nb + 1):
            s = w.len * i / nb
            h.pane("Frame", w, max(0.0, s - 0.07), min(w.len, s + 0.07), 1.05, 4.5, 0.18)
        h.pane("Frame", w, 0, w.len, 2.95, 3.08, 0.15)
        h.pane("ShopCool", w, 0.25, w.len - 0.25, 1.1, 1.65, 0.12) if not is_east else None
        # horizontal metal grille band (between ground floor and curtain wall)
        h.pane("Steel", w, 0, w.len, 4.5, 6.3, 0.14)
        ns = max(2, round(w.len / 0.55))
        for i in range(ns):
            s0 = w.len * i / ns
            h.pane("Metal", w, s0, min(w.len, s0 + w.len / ns * 0.55), 4.58, 6.22, 0.27)
        h.pane("Frame", w, 0, w.len, 4.5, 4.72, 0.34)
        h.pane("Frame", w, 0, w.len, 6.08, 6.3, 0.34)
        # upper curtain wall: three floors of teal glass panels, with lines and varied tones
        tiers = [(6.3, 12.2), (12.2, 18.1), (18.1, H - 0.55)]
        bay = max(2.0, min(2.5, w.len / max(2, round(w.len / 2.25))))
        nbay = max(1, round(w.len / bay))
        for ti, (z0, z1) in enumerate(tiers):
            h.pane("TealDk", w, 0, w.len, z0, z1, 0.06)
            h.pane("Frame", w, 0, w.len, z1 - 0.07, z1 + 0.07, 0.16)
            h.pane("Metal", w, 0, w.len, z0 + 0.02, z0 + 0.10, 0.12)
            for i in range(nbay):
                tone = "GlassTeal" if (i + ti) % 3 == 0 else ("TealLt" if (i + ti) % 5 == 1 else ("GlassBlue" if (i + ti) % 4 == 2 else "TealDk"))
                a0, a1 = w.len * i / nbay + 0.05, w.len * (i + 1) / nbay - 0.05
                h.pane(tone, w, a0, a1, z0 + 0.13, z1 - 0.13, 0.10)
                if (i * 7 + ti * 3) % 5 == 0:
                    # fritted panel: a few small pale dots
                    for r in range(3):
                        for c in range(2):
                            ss = a0 + (a1 - a0) * (0.22 + 0.5 * c)
                            zz = z0 + 0.55 + (z1 - z0 - 1.1) * (r / 2.0)
                            h.pane("TealLt", w, ss - 0.06, ss + 0.06, zz - 0.06, zz + 0.06, 0.125)
        for i in range(nbay + 1):
            s = w.len * i / nbay
            h.pane("Frame", w, max(0.0, s - 0.055), min(w.len, s + 0.055), 6.3, H - 0.5, 0.17)
        # stainless steel fin / bracket rods every third bay
        for i in range(0, nbay + 1, 3):
            s = min(w.len - 0.05, max(0.05, w.len * i / nbay))
            h.pane("Steel", w, s - 0.075, s + 0.075, 6.3, H + 0.25, 0.46)
            for zz in (7.8, 13.5, 19.4):
                h.pane("Steel", w, max(0.0, s - 0.3), min(w.len, s + 0.3), zz - 0.06, zz + 0.06, 0.58)
        # roof edge trim
        h.pane("Steel", w, 0, w.len, H - 0.55, H - 0.28, 0.24)
        h.pane("Frame", w, 0, w.len, H - 0.28, H + 0.12, 0.42)
        if is_west:
            # Waitrose entrance bay under the glazed canopy (b from -7.5 to +10.5)
            s0 = w.len * ((bm - 7.5 - (-29.3)) / 58.3) if w.len > 58 else w.len * 0.32
            s1 = w.len * ((bm + 10.5 - (-29.3)) / 58.3) if w.len > 58 else w.len * 0.66
            if s1 - s0 > 8:
                h.pane("Frame", w, s0 - 0.25, s1 + 0.25, 1.05, 4.35, 0.22)
                h.pane("ShopCool", w, s0, s1, 1.25, 4.1, 0.26)
                nd = max(2, round((s1 - s0) / 2.4))
                for i in range(1, nd):
                    s = s0 + (s1 - s0) * i / nd
                    h.pane("Frame", w, s - 0.08, s + 0.08, 1.2, 4.15, 0.32)
                for i in range(nd):
                    a = s0 + (s1 - s0) * i / nd + 0.2
                    b = s0 + (s1 - s0) * (i + 1) / nd - 0.2
                    h.pane("Frame", w, a, b, 2.2, 2.3, 0.3)
                    if i in (nd // 2 - 1, nd // 2):
                        h.pane("Dark", w, a + 0.15, b - 0.15, 1.3, 4.0, 0.31)
                        h.pane("GlassBlue", w, a + 0.22, b - 0.22, 1.38, 3.92, 0.33)
                h.pane("Board", w, s0 + (s1 - s0) * 0.24, s1 - (s1 - s0) * 0.24, 4.38, 4.95, 0.36)
                h.text(w, (s0 + s1) / 2, 4.5, 0.42, "WAITROSE & PARTNERS", "DarkBlue", 0.40, most=min(s1 - s0 - 2.0, 12.0))
        if is_east:
            # the tall arched glass wall with horizontal metal slats, following the curved bow
            halfw = 21.5
            if abs(bm) < halfw:
                ztop = 4.6 + 17.0 * math.sqrt(max(0.0, 1.0 - (bm / halfw) ** 2))
                ztop = max(7.0, ztop)
            else:
                ztop = 4.6
            if ztop > 5.2:
                # cover the ordinary grille band and curtain wall with the arch glazing
                h.pane("GlassBlue", w, 0, w.len, 4.6, ztop, 0.16)
                h.pane("ShopCool", w, 0, w.len, 4.6, min(ztop, 11.0), 0.19)
                # horizontal louvres
                zz = 5.0
                while zz < ztop - 0.2:
                    h.pane("Steel", w, 0, w.len, zz, zz + 0.13, 0.40)
                    h.pane("Frame", w, 0, w.len, zz + 0.13, zz + 0.17, 0.34)
                    zz += 0.68
                # vertical glass fins
                nf = max(1, round(w.len / 2.6))
                for i in range(nf + 1):
                    s = w.len * i / nf
                    h.pane("Steel", w, max(0.0, s - 0.08), min(w.len, s + 0.08), 4.6, ztop, 0.46)
                h.pane("Frame", w, 0, w.len, ztop - 0.12, ztop + 0.12, 0.44)
                # ground-level entrance doors in the middle of the arch
                if am > 43.0:
                    h.pane("Frame", w, w.len * 0.1, w.len * 0.9, 1.05, 4.25, 0.26)
                    h.pane("ShopCool", w, w.len * 0.14, w.len * 0.86, 1.2, 4.05, 0.3)
                    for i in range(1, 4):
                        s = w.len * (0.14 + 0.72 * i / 4)
                        h.pane("Frame", w, s - 0.07, s + 0.07, 1.15, 4.1, 0.36)
                    h.pane("Dark", w, w.len * 0.42, w.len * 0.58, 1.25, 3.95, 0.33)
                    h.pane("GlassBlue", w, w.len * 0.43, w.len * 0.57, 1.32, 3.88, 0.35)
            # name board over the east entrance
            if 44.0 < am <= 49.8 and abs(bm) < 6.5 and w.len > 2.2:
                h.pane("Board", w, 0.15, w.len - 0.15, 5.05, 6.05, 0.5)
                if w.len > 2.4:
                    h.text(w, w.len / 2, 5.2, 0.52, "CANADA PLACE", "DarkBlue", 0.46, most=w.len - 0.6)
        elif nv > 0.6 or nv < -0.6:
            # a pair of entrance doors on the long north and south sides
            if w.len > 40.0:
                for ctr in (0.28, 0.72):
                    s = w.len * ctr
                    h.pane("Frame", w, s - 1.45, s + 1.45, 1.05, 4.15, 0.24)
                    h.pane("ShopCool", w, s - 1.28, s + 1.28, 1.18, 4.02, 0.28)
                    h.pane("Frame", w, s - 0.06, s + 0.06, 1.18, 4.02, 0.32)
                    h.pane("Frame", w, s - 1.3, s + 1.3, 2.55, 2.66, 0.31)


def canopy(h, f):
    """The glazed west entrance canopy on slanted steel struts, with the Waitrose name."""
    a_wall, a_out = -45.6, -51.6
    b0, b1 = -7.5, 10.5
    zb, zf = 5.95, 5.15  # roof meets the wall higher than the outer edge
    # glass roof planes with frame grid
    h.face("ShopCool", [f.p(a_wall, b0, zb), f.p(a_out, b0, zf), f.p(a_out, b1, zf), f.p(a_wall, b1, zb)], (0, 0, 1))
    for i in range(9):
        b = b0 + (b1 - b0) * i / 8
        bar(h, "Frame", f.p(a_wall, b, zb + 0.08), f.p(a_out, b, zf + 0.08), 0.075)
    for k in range(3):
        a = a_wall + (a_out - a_wall) * k / 2
        z = zb + (zf - zb) * k / 2
        bar(h, "Frame", f.p(a, b0, z + 0.08), f.p(a, b1, z + 0.08), 0.075)
    # outer edge fascia and name board
    p0, p1 = f.p(a_out, b1, 0)[:2], f.p(a_out, b0, 0)[:2]
    w = h.wall(p0, p1)
    if w.n.x * f.ux + w.n.y * f.uy > 0:
        w = h.wall(p1, p0)
    h.pane("Board", w, 0, w.len, zf - 0.85, zf + 0.12, 0.14)
    h.pane("Frame", w, 0, w.len, zf + 0.12, zf + 0.25, 0.2)
    h.text(w, w.len / 2, zf - 0.66, 0.52, "WAITROSE & PARTNERS", "DarkBlue", 0.38, most=min(w.len - 1.2, 16.0))
    # slanted struts and posts
    for i in range(6):
        b = b0 + 0.8 + (b1 - b0 - 1.6) * i / 5
        bar(h, "Steel", f.p(a_wall + 0.1, b, 2.0), f.p(a_out + 0.25, b, zf), 0.09)
        bar(h, "Steel", f.p(a_out + 0.15, b, 0.0), f.p(a_out + 0.15, b, zf), 0.11)
        bar(h, "Steel", f.p(a_wall + 0.1, b, 4.0), f.p(a_out + 0.4, b, zf + 0.18), 0.06)
    # entrance mat and step
    f.face(h, "Path", [(a_wall, b0 + 0.4, 0.06), (a_out + 0.6, b0 + 0.4, 0.06), (a_out + 0.6, b1 - 0.4, 0.06), (a_wall, b1 - 0.4, 0.06)])


def sawtooth(h, f, sign):
    """A sawtooth glazed roof band along the north (sign=+1) or south (sign=-1) side."""
    b_in, b_ridge, b_out = 10.9 * sign, 18.8 * sign, 26.7 * sign
    a0, a1, n = -41.5, 39.8, 12
    zl, zr = H + 0.26, H + 2.75
    dw = (a1 - a0) / n
    for i in range(n):
        aa0, aa1 = a0 + i * dw, a0 + (i + 1) * dw
        gmat = "ShopCool" if i % 3 else "GlassBlue"
        # smooth glazed slope (inner/eave to ridge)
        h.face(gmat, [f.p(aa0, b_in, zl), f.p(aa1, b_in, zl), f.p(aa1, b_ridge, zr), f.p(aa0, b_ridge, zr)], (0, 0, 1))
        # grey metal slope falling away from the ridge to the outer edge
        h.face("Roof" if i % 2 == 0 else "Metal", [f.p(aa0, b_ridge, zr), f.p(aa1, b_ridge, zr), f.p(aa1, b_out, zl), f.p(aa0, b_out, zl)], (0, 0, 1))
        # glazing bars on the glass slope: two cross bars and a mid bar
        for t in (0.25, 0.5, 0.75):
            bb = b_in + (b_ridge - b_in) * t
            zz = zl + (zr - zl) * t + 0.10
            bar(h, "Frame", f.p(aa0, bb, zz), f.p(aa1, bb, zz), 0.055)
        bar(h, "Frame", f.p((aa0 + aa1) / 2, b_in, zl + 0.10), f.p((aa0 + aa1) / 2, b_ridge, zr + 0.10), 0.055)
        # sawtooth frame at each module edge
        bar(h, "Frame", f.p(aa0, b_in, zl + 0.06), f.p(aa0, b_ridge, zr + 0.06), 0.10)
        bar(h, "Frame", f.p(aa0, b_ridge, zr + 0.06), f.p(aa0, b_out, zl + 0.06), 0.10)
        bar(h, "Metal", f.p(aa0, b_out, zl + 0.03), f.p(aa1, b_out, zl + 0.03), 0.08)
    bar(h, "Frame", f.p(a0, b_ridge, zr + 0.08), f.p(a1, b_ridge, zr + 0.08), 0.12)
    bar(h, "Metal", f.p(a0, b_in, zl + 0.08), f.p(a1, b_in, zl + 0.08), 0.1)
    bar(h, "Metal", f.p(a0, b_out, zl + 0.08), f.p(a1, b_out, zl + 0.08), 0.1)


def roof(h, p, f):
    """Flat roof with a paved border, sawtooth skylights north and south, meadow beds, vents
    and the circular drum with its glazed/ribbed halves and white lantern."""
    h.lid("Roof", p, H)
    z = H + 0.04
    # perimeter walkway inside the parapet/truss
    f.face(h, "Path", [(-44.6, 25.2, z), (45.2, 25.2, z), (45.2, 21.5, z), (-44.6, 21.5, z)])
    f.face(h, "Path", [(-44.6, -21.5, z), (45.2, -21.5, z), (45.2, -25.2, z), (-44.6, -25.2, z)])
    f.face(h, "Path", [(-44.8, -21.5, z), (-41.8, -21.5, z), (-41.8, 21.5, z), (-44.8, 21.5, z)])
    f.face(h, "Path", [(40.4, -21.5, z), (43.4, -21.5, z), (43.4, 21.5, z), (40.4, 21.5, z)])
    # green roof / meadow across the middle (the drum sits over its centre)
    f.face(h, "Grass", [(-41.8, -10.9, z + 0.02), (40.4, -10.9, z + 0.02), (40.4, 10.9, z + 0.02), (-41.8, 10.9, z + 0.02)])
    for (aa, bb, ww, dd, mat) in ((-34.0, 5.5, 9.0, 3.2, "Leaf"), (-20.0, -6.0, 8.0, 3.0, "Meadow"),
                                  (-28.0, -2.0, 7.0, 2.4, "LeafLt"), (-12.5, 7.4, 5.0, 2.0, "Meadow"),
                                  (20.0, 6.0, 11.0, 3.2, "LeafLt"), (32.0, -4.8, 7.0, 3.4, "Leaf"),
                                  (24.0, -7.6, 9.0, 1.8, "Meadow"), (-32.0, 8.8, 8.0, 1.4, "LeafLt"),
                                  (16.0, 8.8, 7.0, 1.4, "Leaf"), (-18.0, -8.9, 8.0, 1.2, "LeafLt"),
                                  (27.0, 8.8, 6.0, 1.2, "Meadow")):
        f.face(h, mat, [(aa - ww / 2, bb - dd / 2, z + 0.05), (aa + ww / 2, bb - dd / 2, z + 0.05),
                        (aa + ww / 2, bb + dd / 2, z + 0.05), (aa - ww / 2, bb + dd / 2, z + 0.05)])
    # a few low flowering clumps on the beds
    for (aa, bb, cc) in ((-36.0, 7.0, "Flower"), (-28.5, 5.6, "LeafLt"), (-22.0, -7.4, "Flower"), (-14.0, -2.2, "Leaf"),
                         (19.5, 6.4, "Flower"), (25.0, -7.2, "LeafLt"), (35.0, 4.8, "Flower"), (14.5, 8.4, "Leaf"),
                         (-11.0, 7.9, "Flower"), (30.0, -3.6, "LeafLt")):
        q = f.p(aa, bb, z + 0.06)
        h.box(cc, q[0] - 0.5, q[0] + 0.5, q[1] - 0.5, q[1] + 0.5, z + 0.06, z + 0.34)
    # sawtooth skylight bands north and south
    sawtooth(h, f, 1)
    sawtooth(h, f, -1)
    # circular drum: centre (1.6, 1.0), radius 12.6 m
    ca, cb, R = 1.6, 1.0, 12.6
    # gravel ring under and around the drum
    for i in range(36):
        t0, t1 = 2 * math.pi * i / 36, 2 * math.pi * (i + 1) / 36
        h.face("Path", [f.p(ca + (R + 1.1) * math.cos(t0), cb + (R + 1.1) * math.sin(t0), z + 0.08),
                        f.p(ca + (R + 1.1) * math.cos(t1), cb + (R + 1.1) * math.sin(t1), z + 0.08),
                        f.p(ca + R * math.cos(t1), cb + R * math.sin(t1), z + 0.08),
                        f.p(ca + R * math.cos(t0), cb + R * math.sin(t0), z + 0.08)], (0, 0, 1))
    # drum kerb wall
    h.prism("Frame", f.ngon(36, R, ca, cb), H + 0.04, H + 1.0)
    h.prism("White", f.ngon(36, R + 0.18, ca, cb), H + 1.0, H + 1.28)
    # half-dome: west half glazed (blue), east half white ribbed metal
    rings = [(R, H + 1.28), (R * 0.86, H + 2.15), (R * 0.62, H + 3.25), (R * 0.32, H + 4.0), (0.25, H + 4.35)]
    nseg = 36
    for i in range(nseg):
        t0, t1 = 2 * math.pi * i / nseg, 2 * math.pi * (i + 1) / nseg
        tm = (t0 + t1) / 2
        west = math.cos(tm) < 0  # west = -a direction (angle near pi)
        for k in range(len(rings) - 1):
            r0, z0 = rings[k]
            r1, z1 = rings[k + 1]
            pts = [f.p(ca + r0 * math.cos(t0), cb + r0 * math.sin(t0), z0),
                   f.p(ca + r0 * math.cos(t1), cb + r0 * math.sin(t1), z0),
                   f.p(ca + r1 * math.cos(t1), cb + r1 * math.sin(t1), z1),
                   f.p(ca + r1 * math.cos(t0), cb + r1 * math.sin(t0), z1)]
            if west:
                mat = "GlassBlue" if (i + k) % 3 == 0 else ("ShopCool" if (i + k) % 3 == 1 else "GlassTeal")
            else:
                mat = "White" if (i + k) % 2 == 0 else "Trim"
            h.face(mat, pts, (0, 0, 1))
    # radial ribs on the dome
    for i in range(0, nseg, 3):
        t = 2 * math.pi * i / nseg
        west = math.cos(t) < 0
        for k in range(len(rings) - 1):
            r0, z0 = rings[k]
            r1, z1 = rings[k + 1]
            bar(h, "Metal" if west else "Frame",
                f.p(ca + r0 * math.cos(t), cb + r0 * math.sin(t), z0 + 0.06),
                f.p(ca + r1 * math.cos(t), cb + r1 * math.sin(t), z1 + 0.06), 0.075)
    # rim ribs between rings
    for (r, zz, mat) in ((R * 0.86, H + 2.18, "Frame"), (R * 0.62, H + 3.28, "Frame"), (R * 0.32, H + 4.03, "Frame")):
        for i in range(nseg):
            t0, t1 = 2 * math.pi * i / nseg, 2 * math.pi * (i + 1) / nseg
            bar(h, mat, f.p(ca + r * math.cos(t0), cb + r * math.sin(t0), zz),
                f.p(ca + r * math.cos(t1), cb + r * math.sin(t1), zz), 0.06)
    # white rectangular lantern on the east side of the drum
    f.prism(h, "White", ca + 1.2, ca + 8.2, cb - 1.2, cb + 5.2, H + 3.25, H + 4.5)
    f.prism(h, "Frame", ca + 1.1, ca + 8.3, cb - 1.3, cb + 5.3, H + 4.5, H + 4.66)
    f.face(h, "ShopCool", [(ca + 1.8, cb + 3.7, H + 4.71), (ca + 7.6, cb + 3.7, H + 4.71),
                           (ca + 7.6, cb - 0.3, H + 4.71), (ca + 1.8, cb - 0.3, H + 4.71)])
    for aa in (ca + 3.2, ca + 4.7, ca + 6.2):
        bar(h, "Frame", f.p(aa, cb - 0.3, H + 4.74), f.p(aa, cb + 3.7, H + 4.74), 0.055)
    # small red service box at the south edge of the drum
    f.prism(h, "Red", ca + 3.6, ca + 4.8, cb - R - 0.9, cb - R - 0.1, H + 0.1, H + 1.25)
    f.prism(h, "White", ca + 3.5, ca + 4.9, cb - R - 1.0, cb - R, H + 1.25, H + 1.42)
    # roof vents, hatches, louvres and pipe run in the corners and along the walks
    for (aa, bb, ww, dd, hh, mat) in ((-43.0, 21.0, 2.2, 1.8, 1.0, "Vent"), (-43.0, -22.0, 1.8, 1.4, 0.8, "Vent"),
                                      (41.5, 22.0, 1.6, 2.4, 0.9, "Vent"), (42.0, -22.0, 2.2, 1.6, 1.1, "Duct"),
                                      (-36.0, 22.8, 3.4, 1.0, 0.5, "Frame"), (28.0, 23.0, 3.0, 0.9, 0.5, "Frame"),
                                      (-30.0, -22.8, 3.0, 1.0, 0.5, "Frame"), (34.0, -23.0, 3.2, 1.0, 0.5, "Frame")):
        f.prism(h, mat, aa - ww / 2, aa + ww / 2, bb - dd / 2, bb + dd / 2, z + 0.02, z + hh)
        f.prism(h, "Metal", aa - ww / 2 - 0.08, aa + ww / 2 + 0.08, bb - dd / 2 - 0.08, bb + dd / 2 + 0.08, z + hh, z + hh + 0.10)
    for aa in (-43.0, 42.2):
        q0, q1 = f.p(aa, -19.0, z + 0.25), f.p(aa, 19.0, z + 0.25)
        bar(h, "Metal", q0, q1, 0.11)
    # two slim masts
    for aa in (-42.8, 42.4):
        bar(h, "Steel", f.p(aa, 23.0, z), f.p(aa, 23.0, H + 4.2), 0.075)


def truss(h, p, f):
    """The external lattice truss run round the roof edge, standing above the facade."""
    ring = list(p.exterior.coords)[:-1]
    z0, z1 = H + 0.15, H + 2.55
    # subdivide each edge
    stations = []
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        L = math.dist((x0, y0), (x1, y1))
        n = max(1, round(L / 5.2))
        for k in range(n):
            t = k / n
            stations.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    for i, (x, y) in enumerate(stations):
        nx, ny = stations[(i + 1) % len(stations)]
        # outward offset 0.25 m
        ox, oy = x * f.ux + y * f.uy, x * f.vx + y * f.vy
        # vertical post at station
        bar(h, "Steel", (x, y, z0), (x, y, z1 + 0.2), 0.09)
        # top chord
        bar(h, "Steel", (x, y, z1), (nx, ny, z1), 0.085)
        # diagonal braces
        bar(h, "Steel", (x, y, z0), (nx, ny, z1), 0.055)
        bar(h, "Steel", (x, y, z1), (nx, ny, z0), 0.055)
        bar(h, "Steel", (x, y, z1 + 0.2), (nx, ny, z1 + 0.2), 0.07)


def build(h, s):
    p = orient(plan(s, least=0.2), 1.0)
    _c, u, _L, _W = axes(p)
    th = math.atan2(u.y, u.x)
    # make sure the long axis points east/south-east (a positive to the east)
    if math.cos(th) < 0:
        th += math.pi
    f = Frame(th)
    walls = outer(h, p)
    facade(h, p, f, walls)
    truss(h, p, f)
    roof(h, p, f)
    canopy(h, f)
    # small name at the south-west corner
    west = [w for w in walls if w.n.x * f.ux + w.n.y * f.uy < -0.8]
    if west:
        w = max(west, key=lambda q: q.len)
        h.pane("Board", w, 1.2, 7.6, 6.55, 7.35, 0.34)
        h.text(w, 4.4, 6.68, 0.5, "CANADA PLACE", "DarkBlue", 0.4, most=5.8)
    label(h, walls, "16-19 CANADA SQUARE", 0.35, 0.34, frac=0.28)


def label(h, walls, word, z, high, mat="Board", letters="DarkBlue", frac=0.42):
    w = max(walls, key=lambda q: q.len)
    if w.len < len(word) * high * 0.35 + 2.0:
        return
    from london_kit import sign
    wide = min(w.len - 1.5, len(word) * high * 0.6 + 1.6)
    sign(h, w, w.len * frac, z, high, word, mat, letters, wide=wide)


def main():
    global OUT
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT = args[0]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PID)
    s["id"] = PID
    extras = dict(TealDk="2c5f66", GlassTeal="3f7f86", TealLt="5d9ca1", Grass="5f8a4e",
                  Meadow="7a9b58", Flower="d8c45a")
    h = base(**extras)
    print("# canadaplace", PID)
    build(h, s)
    export(h, "lo_canadaplace", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
