"""London's river and canal boat stops: 27 piers and landing stages inside the map, modelled
at their real positions from OpenStreetMap pier outlines and Google satellite/Street View
references (viewed January 2027, reference only). Each has a pontoon deck on the water with
railings, life rings and lamps; covered gangways or passenger canopies appropriate to the
pier; name boards; and a moored River Bus catamaran, river cruiser or canal narrowboat.

Usage: blender --background --python tools/blender/london/piers.py -- <raw folder> [ids...]
Then compress each lo_<id>.glb with gltf-transform optimize --compress meshopt into
public/models, run tools/blender/london/register.py, and add the landmarks/photos.
"""
import json
import math
import os
import sys

import bpy
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from london_kit import GLOW, axes, base, export  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None
SHAPES = json.load(open(os.path.join(HERE, "pier_shapes.json"), encoding="utf8"))

# id -> name on the board, canopy style, boat type and optional colours
STOPS = {
    "putneypier": dict(name="PUTNEY PIER", style="arch", boat="clipper"),
    "wandsworthrq": dict(name="WANDSWORTH RIVERSIDE QUARTER", style="arch", boat="clipper"),
    "stmaryswandsworth": dict(name="ST MARY'S WANDSWORTH PIER", style="tent", boat="clipper"),
    "chelseaharbour": dict(name="CHELSEA HARBOUR PIER", style="flat", boat="clipper"),
    "cadoganpier": dict(name="CADOGAN PIER", style="shelter", boat="cruiser"),
    "batterseapowerpier": dict(name="BATTERSEA POWER STATION PIER", style="tent", boat="clipper"),
    "vauxhallpier": dict(name="VAUXHALL ST GEORGE WHARF PIER", style="arch", boat="clipper"),
    "millbankpier": dict(name="MILLBANK MILLENNIUM PIER", style="arch", boat="clipper"),
    "londoneyepier": dict(name="LONDON EYE WATERLOO PIER", style="cruise", boat="clipper"),
    "westminsterpier": dict(name="WESTMINSTER PIER", style="cruise", boat="cruiser"),
    "embankmentpier": dict(name="EMBANKMENT PIER", style="arch", boat="clipper"),
    "blackfriarspier": dict(name="BLACKFRIARS PIER", style="arch", boat="clipper"),
    "banksidepier": dict(name="BANKSIDE PIER", style="arch", boat="clipper"),
    "londonbridgecitypier": dict(name="LONDON BRIDGE CITY PIER", style="tent", boat="clipper"),
    "towerpier": dict(name="TOWER MILLENNIUM PIER", style="tower", boat="cruiser"),
    "canarywharfpier": dict(name="CANARY WHARF PIER", style="arch", boat="clipper"),
    "rotherhithepier": dict(name="ROTHERHITHE PIER", style="flat", boat=None),
    "greenlandpier": dict(name="GREENLAND PIER", style="flat", boat="clipper"),
    "masthouseterracepier": dict(name="MASTHOUSE TERRACE PIER", style="arch", boat="clipper"),
    "greenwichpier": dict(name="GREENWICH PIER", style="cruise", boat="cruiser"),
    "festivalpier": dict(name="FESTIVAL PIER", style="tent", boat="cruiser"),
    "stkatharinespier": dict(name="ST KATHARINE'S PIER", style="arch", boat="clipper"),
    "wappingpier": dict(name="WAPPING PIER", style="flat", boat=None),
    "jasonstrip": dict(name="JASON'S TRIP", style="canal", boat="narrow", hull="Red", roof="Cream"),
    "londonwaterbuss": dict(name="LONDON WATERBUS LITTLE VENICE", style="canal", boat="narrow", hull="Green", roof="Trim"),
    "londonwaterbusc": dict(name="LONDON WATERBUS CAMDEN", style="canal", boat="narrow", hull="Navy", roof="ShopCool"),
    "jennywren": dict(name="JENNY WREN CANAL CRUISES", style="canal", boat="narrow", hull="Brick", roof="Awning"),
}


def bar(h, mat, a, b, half=0.05):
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
    def __init__(self, c, u):
        self.cx, self.cy = c[0], c[1]
        self.ux, self.uy = u
        self.vx, self.vy = -u[1], u[0]

    def p(self, a, b, z=0.0):
        return (self.cx + self.ux * a + self.vx * b, self.cy + self.uy * a + self.vy * b, z)

    def rect(self, a0, a1, b0, b1):
        return [self.p(a0, b0)[:2], self.p(a1, b0)[:2], self.p(a1, b1)[:2], self.p(a0, b1)[:2]]

    def poly(self, a0, a1, b0, b1):
        return orient(Polygon(self.rect(a0, a1, b0, b1)), 1.0)

    def prism(self, h, mat, a0, a1, b0, b1, z0, z1):
        h.prism(mat, self.rect(a0, a1, b0, b1), z0, z1)

    def face(self, h, mat, pts, out=(0, 0, 1)):
        h.face(mat, [self.p(a, b, z) for a, b, z in pts], out)


def add_sign(h, f, side, half, z0, z1, text, board="Board", letters="DarkBlue", d=0.12):
    """A name board on the long side (side=+1 for +v, -1 for -v) of a canopy."""
    p1, p2 = f.p(-half, side * 0, 0)[:2], f.p(half, side * 0, 0)[:2]
    # wall along the side offset outward
    y = side * 1.0
    a0, a1 = (-half, half)
    b = y
    p1 = f.p(a0, b, 0)[:2]
    p2 = f.p(a1, b, 0)[:2]
    w = h.wall(p1, p2)
    out = (f.vx * side, f.vy * side)
    if w.n.x * out[0] + w.n.y * out[1] < 0:
        w = h.wall(p2, p1)
    # shift the wall out to the canopy edge: wall is already at side*1 m, caller passes b
    h.pane(board, w, 0, w.len, z0, z1, d)
    if w.len > len(text) * (z1 - z0) * 0.26 + 1.2:
        h.text(w, w.len / 2, z0 + (z1 - z0) * 0.22, (z1 - z0) * 0.62, text, letters, d + 0.05, most=w.len - 1.0)


def side_sign(h, f, b, z0, z1, text, side, board="Board", letters="DarkBlue", half=None, d=0.12):
    """A board along the long side at offset b, facing +v (side=1) or -v (side=-1)."""
    half = half if half is not None else 6.0
    p1, p2 = f.p(-half, b, 0)[:2], f.p(half, b, 0)[:2]
    w = h.wall(p1, p2)
    out = (f.vx * side, f.vy * side)
    if w.n.x * out[0] + w.n.y * out[1] < 0:
        w = h.wall(p2, p1)
    h.pane(board, w, 0, w.len, z0, z1, d)
    hh = z1 - z0
    if w.len > len(text) * hh * 0.25 + 1.2:
        h.text(w, w.len / 2, z0 + hh * 0.22, hh * 0.62, text, letters, d + 0.05, most=w.len - 1.0)


def railings(h, poly, z, gap=2.5, high=1.05, skip=None):
    ring = list(poly.exterior.coords)[:-1]
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 0.4:
            continue
        n = max(1, round(L / gap))
        prev = None
        for k in range(n + 1):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            bar(h, "Metal", (x, y, z), (x, y, z + high), 0.035)
            if prev is not None:
                bar(h, "Metal", (prev[0], prev[1], z + high), (x, y, z + high), 0.045)
                bar(h, "Metal", (prev[0], prev[1], z + high * 0.5), (x, y, z + high * 0.5), 0.025)
            prev = (x, y)


def lamp_post(h, x, y, z=0.55, high=4.2):
    bar(h, "Steel", (x, y, z), (x, y, z + high), 0.055)
    h.box("Flood", x - 0.14, x + 0.14, y - 0.14, y + 0.14, z + high, z + high + 0.22)
    h.box("Dark", x - 0.17, x + 0.17, y - 0.17, y + 0.17, z + high - 0.10, z + high)


def life_ring(h, x, y, z, along_u, size=0.34, mat="Red"):
    h.box(mat, x - size / 2, x + size / 2, y - size / 2, y + size / 2, z - size / 2, z + size / 2)
    h.box("White", x - size * 0.18, x + size * 0.18, y - size * 0.18, y + size * 0.18, z - size * 0.22, z + size * 0.22)


def arch_roof(h, f, a0, a1, halfw, z_eave, rise, mat="White", rib="White", bay=3.2, glass_alt="ShopCool"):
    """A translucent barrel roof along the a axis: curved ribs and faceted glazed panels."""
    n = max(2, round((a1 - a0) / bay))
    # cross-section points (b, z)
    sec = [(-halfw, z_eave), (-halfw * 0.55, z_eave + rise * 0.62), (0.0, z_eave + rise),
           (halfw * 0.55, z_eave + rise * 0.62), (halfw, z_eave)]
    for i in range(n + 1):
        aa = a0 + (a1 - a0) * i / n
        for (b, z) in sec:
            bar(h, rib, f.p(aa, b, 0.55), f.p(aa, b, z), 0.045)
        for k in range(len(sec) - 1):
            bar(h, rib, f.p(aa, sec[k][0], sec[k][1]), f.p(aa, sec[k + 1][0], sec[k + 1][1]), 0.04)
        if i < n:
            aa1 = a0 + (a1 - a0) * (i + 1) / n
            for k in range(len(sec) - 1):
                b0, zb0 = sec[k]
                b1, zb1 = sec[k + 1]
                m = mat if (i + k) % 3 else glass_alt
                h.face(m, [f.p(aa, b0, zb0), f.p(aa1, b0, zb0), f.p(aa1, b1, zb1), f.p(aa, b1, zb1)], (0, 0, 1))
    for k in range(len(sec)):
        b, z = sec[k]
        bar(h, rib, f.p(a0, b, z), f.p(a1, b, z), 0.035)


def pitched_roof(h, f, a0, a1, halfw, z_eave, rise, mat="White", rib="Frame", bay=3.0, alt="Trim"):
    n = max(2, round((a1 - a0) / bay))
    zr = z_eave + rise
    for i in range(n + 1):
        aa = a0 + (a1 - a0) * i / n
        bar(h, rib, f.p(aa, -halfw, 0.55), f.p(aa, -halfw, z_eave), 0.045)
        bar(h, rib, f.p(aa, halfw, 0.55), f.p(aa, halfw, z_eave), 0.045)
        bar(h, rib, f.p(aa, -halfw, z_eave), f.p(aa, 0, zr), 0.04)
        bar(h, rib, f.p(aa, 0, zr), f.p(aa, halfw, z_eave), 0.04)
        if i < n:
            aa1 = a0 + (a1 - a0) * (i + 1) / n
            m = mat if i % 2 == 0 else alt
            h.face(m, [f.p(aa, -halfw, z_eave), f.p(aa1, -halfw, z_eave), f.p(aa1, 0, zr), f.p(aa, 0, zr)], (0, 0, 1))
            h.face(m, [f.p(aa, 0, zr), f.p(aa1, 0, zr), f.p(aa1, halfw, z_eave), f.p(aa, halfw, z_eave)], (0, 0, 1))
    for s in (-1, 1):
        bar(h, rib, f.p(a0, s * halfw, z_eave), f.p(a1, s * halfw, z_eave), 0.06)


def canopy_arch(h, f, L, W, name, long_text=True):
    cl = min(L - 4.0, max(12.0, L * 0.74))
    cw = min(W - 2.2, max(5.0, W * 0.66))
    halfw = cw / 2
    a0, a1 = -cl / 2, cl / 2
    arch_roof(h, f, a0, a1, halfw, 2.95, 1.25)
    # low side screens / balustrades and columns
    n = max(2, round(cl / 3.4))
    for i in range(n + 1):
        aa = a0 + cl * i / n
        for s in (-1, 1):
            bar(h, "White", f.p(aa, s * halfw, 0.55), f.p(aa, s * halfw, 3.0), 0.065)
        if i < n:
            for s in (-1, 1):
                aa1 = a0 + cl * (i + 1) / n
                bar(h, "White", f.p(aa, s * halfw, 2.85), f.p(aa1, s * halfw, 2.85), 0.055)
    # name boards on both sides of the canopy fascia
    for s in (1, -1):
        p1, p2 = f.p(a0, s * (halfw + 0.08), 0)[:2], f.p(a1, s * (halfw + 0.08), 0)[:2]
        w = h.wall(p1, p2)
        out = (f.vx * s, f.vy * s)
        if w.n.x * out[0] + w.n.y * out[1] < 0:
            w = h.wall(p2, p1)
        h.pane("Board", w, 0, w.len, 2.55, 3.22, 0.12)
        h.pane("Frame", w, 0, w.len, 3.22, 3.3, 0.15)
        txt = name if w.len > len(name) * 0.36 + 2 else name.split(" (")[0]
        if w.len > 5.0:
            h.text(w, w.len / 2, 2.70, 0.40, txt, "DarkBlue", 0.18, most=w.len - 0.9)


def canopy_tent(h, f, L, W, name):
    cl = min(L - 4.0, max(12.0, L * 0.76))
    cw = min(W - 2.2, max(5.0, W * 0.68))
    halfw = cw / 2
    a0, a1 = -cl / 2, cl / 2
    pitched_roof(h, f, a0, a1, halfw, 2.95, 1.15)
    n = max(2, round(cl / 3.8))
    for i in range(n + 1):
        aa = a0 + cl * i / n
        for s in (-1, 1):
            bar(h, "White", f.p(aa, s * halfw, 0.55), f.p(aa, s * halfw, 2.97), 0.065)
    for s in (1, -1):
        p1, p2 = f.p(a0, s * (halfw + 0.08), 0)[:2], f.p(a1, s * (halfw + 0.08), 0)[:2]
        w = h.wall(p1, p2)
        out = (f.vx * s, f.vy * s)
        if w.n.x * out[0] + w.n.y * out[1] < 0:
            w = h.wall(p2, p1)
        h.pane("Board", w, 0, w.len, 2.5, 3.15, 0.12)
        if w.len > 5.0:
            h.text(w, w.len / 2, 2.64, 0.40, name, "DarkBlue", 0.18, most=w.len - 0.9)


def canopy_cruise(h, f, L, W, name):
    cl = min(L - 5.0, max(16.0, L * 0.82))
    cw = min(W - 2.4, max(6.0, W * 0.72))
    halfw = cw / 2
    a0, a1 = -cl / 2, cl / 2
    poly = f.poly(a0, a1, -halfw, halfw)
    # glazed lower pavilion with white piers and windows
    h.solid_block("White", poly, 0.55, 3.15, top="Trim")
    for w in h.walls(poly):
        if w.len < 1.5:
            continue
        h.pane("ShopCool", w, 0.6, w.len - 0.6, 1.2, 2.65, 0.09)
        nb = max(2, round(w.len / 3.2))
        for i in range(nb + 1):
            s = 0.6 + (w.len - 1.2) * i / nb
            h.pane("White", w, max(0.4, s - 0.10), min(w.len - 0.4, s + 0.10), 1.15, 2.7, 0.16)
        h.pane("White", w, 0, w.len, 0.55, 1.12, 0.14)
        h.pane("White", w, 0, w.len, 2.68, 3.18, 0.18)
    # upper monitor roof with skylights and overhanging white eaves
    upper = f.poly(a0 + 2.2, a1 - 2.2, -halfw * 0.72, halfw * 0.72)
    h.solid_block("White", upper, 3.15, 3.95, top="ShopCool")
    for w in h.walls(upper):
        if w.len > 3:
            h.pane("ShopCool", w, 0.5, w.len - 0.5, 3.35, 3.82, 0.09)
    h.prism("White", f.rect(a0 - 0.5, a1 + 0.5, -halfw - 0.45, halfw + 0.45), 3.95, 4.17)
    h.prism("Frame", f.rect(a0 - 0.65, a1 + 0.65, -halfw - 0.62, halfw + 0.62), 4.17, 4.28)
    # roof ribs across the eaves
    for i in range(0, int(cl // 3.2) + 1):
        aa = a0 + i * 3.2
        if aa > a1:
            aa = a1
        bar(h, "Frame", f.p(aa, -halfw - 0.55, 4.28), f.p(aa, halfw + 0.55, 4.28), 0.055)
    for s in (1, -1):
        p1, p2 = f.p(a0, s * (halfw + 0.12), 0)[:2], f.p(a1, s * (halfw + 0.12), 0)[:2]
        w = h.wall(p1, p2)
        out = (f.vx * s, f.vy * s)
        if w.n.x * out[0] + w.n.y * out[1] < 0:
            w = h.wall(p2, p1)
        h.pane("Board", w, 0, w.len, 2.55, 3.35, 0.22)
        if w.len > 6.0:
            h.text(w, w.len / 2, 2.72, 0.48, name, "DarkBlue", 0.25, most=w.len - 1.2)


def canopy_flat(h, f, L, W, name):
    cl = min(L - 5.0, max(12.0, L * 0.6))
    cw = min(W - 2.4, max(5.0, W * 0.62))
    halfw = cw / 2
    a0, a1 = -cl / 2, cl / 2
    h.prism("Trim", f.rect(a0, a1, -halfw, halfw), 2.9, 3.12)
    h.prism("White", f.rect(a0 - 0.25, a1 + 0.25, -halfw - 0.25, halfw + 0.25), 3.12, 3.25)
    h.prism("ShopCool", f.rect(a0 + 1.5, a1 - 1.5, -halfw * 0.45, halfw * 0.45), 3.25, 3.32)
    n = max(2, round(cl / 3.6))
    for i in range(n + 1):
        aa = a0 + cl * i / n
        for s in (-1, 1):
            bar(h, "White", f.p(aa, s * halfw, 0.55), f.p(aa, s * halfw, 2.92), 0.06)
    for s in (1, -1):
        p1, p2 = f.p(a0, s * (halfw + 0.2), 0)[:2], f.p(a1, s * (halfw + 0.2), 0)[:2]
        w = h.wall(p1, p2)
        out = (f.vx * s, f.vy * s)
        if w.n.x * out[0] + w.n.y * out[1] < 0:
            w = h.wall(p2, p1)
        h.pane("Board", w, 0, w.len, 2.72, 3.22, 0.14)
        if w.len > 5.0:
            h.text(w, w.len / 2, 2.82, 0.33, name, "DarkBlue", 0.2, most=w.len - 0.9)


def shelters(h, f, L, W, name):
    """Cadogan-style pontoon with two small green-roofed waiting shelters."""
    for aa, ww in ((-L * 0.22, 8.0), (L * 0.16, 8.0)):
        d = min(W * 0.52, 3.4)
        poly = f.poly(aa - ww / 2, aa + ww / 2, -d / 2, d / 2)
        h.solid_block("White", poly, 0.55, 2.55, top="Trim")
        for w in h.walls(poly):
            if w.len < 1.2:
                continue
            h.pane("ShopCool", w, 0.5, w.len - 0.5, 1.15, 2.25, 0.08)
            h.pane("Frame", w, w.len / 2 - 0.06, w.len / 2 + 0.06, 1.1, 2.3, 0.13)
            h.pane("Frame", w, 0, w.len, 2.25, 2.6, 0.14)
        h.prism("Green", f.rect(aa - ww / 2 - 0.45, aa + ww / 2 + 0.45, -d / 2 - 0.45, d / 2 + 0.45), 2.6, 2.8)
        h.prism("Trim", f.rect(aa - ww / 2 - 0.55, aa + ww / 2 + 0.55, -d / 2 - 0.55, d / 2 + 0.55), 2.8, 2.9)
    for s in (1, -1):
        half = min(L * 0.5 - 2.0, 16.0)
        side_sign(h, f, s * (min(W * 0.5 - 0.3, 4.2)), 1.1, 1.9, name, s, half=half, d=0.1)


def tower_canopy(h, f, L, W, name):
    """Tower Millennium: long running canopy in segments plus two round white domed pavilions."""
    halfw = min(W * 0.38, 4.6)
    for Start in (-0.42, -0.12, 0.18):
        a0 = L * Start
        a1 = a0 + L * 0.25
        a0, a1 = max(-L / 2 + 4, a0), min(L / 2 - 4, a1)
        if a1 - a0 < 6:
            continue
        arch_roof(h, f, a0, a1, halfw, 2.6, 0.95, mat="White", rib="Frame", bay=2.8, glass_alt="Trim")
        n = max(2, round((a1 - a0) / 3.0))
        for i in range(n + 1):
            aa = a0 + (a1 - a0) * i / n
            for s in (-1, 1):
                bar(h, "White", f.p(aa, s * halfw, 0.55), f.p(aa, s * halfw, 2.62), 0.06)
    # two round glass/white domed pavilions
    for aa in (-L * 0.23, L * 0.10):
        r = min(W * 0.36, 4.2)
        h.prism("White", h.ngon(20, r, *f.p(aa, 0, 0)[:2]), 0.55, 3.0)
        # window band on the drum (approximate with panels around a regular 20-gon)
        ring = h.ngon(20, r + 0.05, *f.p(aa, 0, 0)[:2])
        for k in range(20):
            x0, y0 = ring[k]
            x1, y1 = ring[(k + 1) % 20]
            if k % 5 == 4:
                continue
            w = h.wall((x0, y0), (x1, y1))
            out = ((x0 + x1) / 2 - f.p(aa, 0, 0)[0], (y0 + y1) / 2 - f.p(aa, 0, 0)[1])
            if w.n.x * out[0] + w.n.y * out[1] < 0:
                w = h.wall((x1, y1), (x0, y0))
            h.pane("ShopCool", w, 0.05, w.len - 0.05, 1.2, 2.55, 0.07)
        # shallow ribbed white dome
        for k in range(3):
            rk0, z0 = r * (1 - k * 0.32), 3.0 + k * 0.38
            rk1, z1 = r * (1 - (k + 1) * 0.32), 3.0 + (k + 1) * 0.38
            for j in range(20):
                t0, t1 = 2 * math.pi * j / 20, 2 * math.pi * (j + 1) / 20
                h.face("White" if j % 2 == 0 else "Trim", [
                    (f.p(aa + rk0 * math.cos(t0), rk0 * math.sin(t0), z0)[0], f.p(aa + rk0 * math.cos(t0), rk0 * math.sin(t0), z0)[1], z0),
                    (f.p(aa + rk0 * math.cos(t1), rk0 * math.sin(t1), z0)[0], f.p(aa + rk0 * math.cos(t1), rk0 * math.sin(t1), z0)[1], z0),
                    (f.p(aa + rk1 * math.cos(t1), rk1 * math.sin(t1), z1)[0], f.p(aa + rk1 * math.cos(t1), rk1 * math.sin(t1), z1)[1], z1),
                    (f.p(aa + rk1 * math.cos(t0), rk1 * math.sin(t0), z1)[0], f.p(aa + rk1 * math.cos(t0), rk1 * math.sin(t0), z1)[1], z1),
                ], (0, 0, 1))
        h.prism("White", h.ngon(20, r * 0.06, *f.p(aa, 0, 0)[:2]), 5.0, 5.35)
    for s in (1, -1):
        side_sign(h, f, s * (min(W * 0.5 - 0.2, 4.6)), 1.0, 1.8, name, s, half=min(L * 0.35, 24.0), d=0.1)


def gangway_cover(h, f, L, W, style):
    """A low white/glass arched cover over a long gangway."""
    if L < 14 or W < 3.6:
        return
    halfw = W * 0.38
    a0, a1 = -L / 2 + 1.5, L / 2 - 1.5
    arch_roof(h, f, a0, a1, halfw, 2.05, 0.75, mat="White",
              rib="White", bay=3.2, glass_alt="ShopCool")
    n = max(2, round((a1 - a0) / 3.4))
    for i in range(n + 1):
        aa = a0 + (a1 - a0) * i / n
        for s in (-1, 1):
            bar(h, "White", f.p(aa, s * halfw, 0.55), f.p(aa, s * halfw, 2.08), 0.05)


def clipper(h, c, u, L=27.0, W=6.8):
    """A River Bus catamaran (white hull, navy stripe, glazed saloon, radar mast, flag)."""
    f = Frame(c, u)
    hw = W / 2
    def outline(sc=1.0):
        a0, a1 = -L / 2 * sc, L / 2 * sc
        b0 = hw * sc
        pts = [(a0, -b0 * 0.72), (a0 + 1.8 * sc, -b0), (a1 - 6.0 * sc, -b0), (a1 - 2.0 * sc, -b0 * 0.55),
               (a1, 0.0), (a1 - 2.0 * sc, b0 * 0.55), (a1 - 6.0 * sc, b0), (a0 + 1.8 * sc, b0), (a0, b0 * 0.72)]
        return orient(Polygon([f.p(a, b, 0)[:2] for a, b in pts]), 1.0)
    hull = outline()
    h.prism("Navy", list(outline(0.985).exterior.coords)[:-1], 0.02, 0.28)
    h.prism("White", list(hull.exterior.coords)[:-1], 0.28, 0.95)
    for w in h.walls(hull):
        if w.len > 1.5:
            h.pane("Blue", w, 0.3, w.len - 0.3, 0.52, 0.72, 0.05)
            h.pane("GlassDk", w, 0.8, w.len - 0.8, 0.80, 0.90, 0.06)
    h.lid("Path", hull, 0.96)
    cab = outline(0.80)
    # shrink cabin inward by scaling only: rebuild a bit smaller
    cabpts = []
    for a, b in [(-L / 2 * 0.78 + 2.0, -hw * 0.74), (L / 2 * 0.78 - 5.0, -hw * 0.74), (L / 2 * 0.78 - 2.5, -hw * 0.38),
                 (L / 2 * 0.78 - 0.5, 0.0), (L / 2 * 0.78 - 2.5, hw * 0.38), (L / 2 * 0.78 - 5.0, hw * 0.74),
                 (-L / 2 * 0.78 + 2.0, hw * 0.74), (-L / 2 * 0.78 + 0.5, hw * 0.40), (-L / 2 * 0.78 + 0.5, -hw * 0.40)]:
        cabpts.append(f.p(a, b, 0)[:2])
    cab = orient(Polygon(cabpts), 1.0)
    h.solid_block("White", cab, 0.96, 2.05, top="Trim")
    for w in h.walls(cab):
        if w.len < 1.3:
            continue
        h.pane("GlassDk", w, 0.25, w.len - 0.25, 1.28, 1.88, 0.07)
        nm = max(1, round(w.len / 2.2))
        for i in range(nm + 1):
            s = w.len * i / nm
            h.pane("White", w, max(0.0, s - 0.06), min(w.len, s + 0.06), 1.25, 1.9, 0.11)
    h.prism("Trim", list(orient(Polygon(cabpts), 1.0).exterior.coords)[:-1], 2.05, 2.16)
    # upper awning/roof box and radar mast
    f.prism(h, "White", -L * 0.16, L * 0.14, -hw * 0.32, hw * 0.32, 2.16, 2.48)
    q = f.p(-L * 0.05, 0, 2.48)
    bar(h, "Steel", q, (q[0], q[1], 4.0), 0.055)
    h.box("Flood", q[0] - 0.12, q[0] + 0.12, q[1] - 0.12, q[1] + 0.12, 4.0, 4.2)
    # flag staff at stern
    q = f.p(-L / 2 + 1.5, 0, 0.95)
    bar(h, "Steel", q, (q[0], q[1], 0.95 + 2.2), 0.035)
    h.box("Blue", q[0] - 0.02, q[0] + 0.02, q[1] + 0.02, q[1] + 0.9, 2.5, 2.95)
    # bow fender and life rings
    for a in (-L * 0.2, 0.0, L * 0.2):
        q = f.p(a, hw * 0.86, 1.05)
        life_ring(h, q[0], q[1], 1.12, u, size=0.26)


def river_cruiser(h, c, u, L=34.0, W=8.0):
    """A larger white river cruiser with two enclosed decks and a sun canopy."""
    f = Frame(c, u)
    hw = W / 2
    pts = [(-L / 2, -hw * 0.68), (-L / 2 + 2.2, -hw), (L / 2 - 7.0, -hw), (L / 2 - 2.0, -hw * 0.5), (L / 2, 0.0),
           (L / 2 - 2.0, hw * 0.5), (L / 2 - 7.0, hw), (-L / 2 + 2.2, hw), (-L / 2, hw * 0.68)]
    hull = orient(Polygon([f.p(a, b, 0)[:2] for a, b in pts]), 1.0)
    h.prism("SignRed", list(hull.exterior.coords)[:-1], 0.02, 0.26)
    h.prism("White", list(hull.exterior.coords)[:-1], 0.26, 1.15)
    for w in h.walls(hull):
        if w.len > 1.5:
            h.pane("Navy", w, 0.2, w.len - 0.2, 0.42, 0.58, 0.05)
    h.lid("Path", hull, 1.16)
    # lower saloon
    lp = orient(Polygon([f.p(a, b, 0)[:2] for a, b in [
        (-L / 2 + 2.0, -hw * 0.82), (L / 2 - 8.0, -hw * 0.82), (L / 2 - 5.0, -hw * 0.42), (L / 2 - 4.5, 0.0),
        (L / 2 - 5.0, hw * 0.42), (L / 2 - 8.0, hw * 0.82), (-L / 2 + 2.0, hw * 0.82), (-L / 2 + 1.4, 0.0)]]), 1.0)
    h.solid_block("White", lp, 1.16, 3.05, top="Trim")
    for w in h.walls(lp):
        if w.len < 1.4:
            continue
        h.pane("GlassDk", w, 0.25, w.len - 0.25, 1.8, 2.72, 0.06)
        nm = max(1, round(w.len / 2.4))
        for i in range(nm + 1):
            s = w.len * i / nm
            h.pane("White", w, max(0.0, s - 0.09), min(w.len, s + 0.09), 1.75, 2.78, 0.11)
        h.pane("Navy", w, 0, w.len, 1.45, 1.62, 0.08)
    # upper deck railing and canopy roof
    h.prism("Trim", list(lp.exterior.coords)[:-1], 3.05, 3.17)
    ring = list(lp.exterior.coords)[:-1]
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        Ln = math.hypot(x1 - x0, y1 - y0)
        if Ln < 0.5:
            continue
        for k in range(max(1, int(Ln / 2.6))):
            t = k / max(1, int(Ln / 2.6))
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            bar(h, "White", (x, y, 3.17), (x, y, 4.1), 0.04)
        bar(h, "White", (x0, y0, 4.1), (x1, y1, 4.1), 0.05)
    # upper cabin/monitor with roof
    up = orient(Polygon([f.p(a, b, 0)[:2] for a, b in [
        (-L * 0.22, -hw * 0.52), (L * 0.26, -hw * 0.52), (L * 0.34, -hw * 0.2), (L * 0.34, hw * 0.2),
        (L * 0.26, hw * 0.52), (-L * 0.22, hw * 0.52)]]), 1.0)
    h.solid_block("White", up, 3.17, 4.25, top="Trim")
    for w in h.walls(up):
        if w.len > 1.2:
            h.pane("ShopCool", w, 0.2, w.len - 0.2, 3.55, 4.02, 0.06)
    h.prism("Trim", list(up.exterior.coords)[:-1], 4.25, 4.4)
    # radar arch and mast
    for s in (-1, 1):
        q0 = f.p(L * 0.18, s * hw * 0.5, 4.4)
        q1 = f.p(L * 0.12, s * hw * 0.36, 5.2)
        bar(h, "Steel", q0, q1, 0.05)
    q0, q1 = f.p(L * 0.12, -hw * 0.36, 5.2), f.p(L * 0.12, hw * 0.36, 5.2)
    bar(h, "Steel", q0, q1, 0.055)
    bar(h, "Steel", f.p(L * 0.12, 0, 5.2), f.p(L * 0.12, 0, 6.4), 0.045)
    h.box("Flood", f.p(L * 0.12, 0, 6.4)[0] - 0.12, f.p(L * 0.12, 0, 6.4)[0] + 0.12,
          f.p(L * 0.12, 0, 6.4)[1] - 0.12, f.p(L * 0.12, 0, 6.4)[1] + 0.12, 6.4, 6.58)
    # red/white life rings
    for a in (-L * 0.25, 0.0, L * 0.25):
        q = f.p(a, hw * 0.9, 1.25)
        life_ring(h, q[0], q[1], 1.3, u, size=0.26)


def narrowboat(h, c, u, L=17.0, W=2.45, hull="Green", roof="Cream"):
    """A traditional narrowboat: long dark hull, low cabin with small windows, roof and tiller."""
    f = Frame(c, u)
    hw = W / 2
    pts = [(-L / 2, -hw * 0.82), (-L / 2 + 1.4, -hw), (L / 2 - 2.6, -hw), (L / 2 - 1.0, -hw * 0.58), (L / 2, 0.0),
           (L / 2 - 1.0, hw * 0.58), (L / 2 - 2.6, hw), (-L / 2 + 1.4, hw), (-L / 2, hw * 0.82)]
    hullp = orient(Polygon([f.p(a, b, 0)[:2] for a, b in pts]), 1.0)
    h.prism("Dark", list(hullp.exterior.coords)[:-1], 0.02, 0.18)
    h.prism(hull, list(hullp.exterior.coords)[:-1], 0.18, 0.85)
    for w in h.walls(hullp):
        if w.len > 1.0:
            h.pane("Gold", w, 0.25, w.len - 0.25, 0.62, 0.70, 0.045)
            h.pane("Trim", w, 0.25, w.len - 0.25, 0.82, 0.86, 0.05)
    h.lid("Path", hullp, 0.86)
    cab = orient(Polygon([f.p(a, b, 0)[:2] for a, b in [
        (-L / 2 + 2.0, -hw * 0.76), (L / 2 - 3.2, -hw * 0.76), (L / 2 - 2.4, -hw * 0.5), (L / 2 - 2.4, hw * 0.5),
        (L / 2 - 3.2, hw * 0.76), (-L / 2 + 2.0, hw * 0.76)]]), 1.0)
    h.solid_block(hull, cab, 0.86, 1.95, top="Trim")
    for w in h.walls(cab):
        if w.len < 0.9:
            continue
        n = max(1, round(w.len / 1.9))
        for i in range(n):
            s0 = w.len * (i + 0.28) / n
            s1 = w.len * (i + 0.72) / n
            h.pane("Frame", w, s0 - 0.06, s1 + 0.06, 1.18, 1.68, 0.05)
            h.pane("ShopCool", w, s0, s1, 1.24, 1.62, 0.08)
        h.pane("Trim", w, 0, w.len, 1.90, 1.98, 0.07)
    h.prism(roof, [f.p(a, b, 0)[:2] for a, b in [
        (-L / 2 + 2.6, -hw * 0.60), (L / 2 - 4.2, -hw * 0.60), (L / 2 - 4.2, hw * 0.60), (-L / 2 + 2.6, hw * 0.60)]], 1.95, 2.06)
    # roof boxes, cratch and chimney
    f.prism(h, "Trim", -L * 0.26, -L * 0.12, -hw * 0.36, hw * 0.36, 2.06, 2.45)
    f.prism(h, "Wood", L * 0.18, L * 0.32, -hw * 0.32, hw * 0.32, 2.06, 2.28)
    q = f.p(L * 0.30, 0.45, 2.06)
    h.box("Dark", q[0] - 0.11, q[0] + 0.11, q[1] - 0.11, q[1] + 0.11, 2.06, 2.62)
    # bow cratch cover and stern tiller
    f.prism(h, roof, L / 2 - 4.2, L / 2 - 3.1, -hw * 0.66, hw * 0.66, 1.05, 1.85)
    q0 = f.p(-L / 2 + 1.2, 0, 0.9)
    q1 = f.p(-L / 2 - 0.3, 0.5, 1.7)
    bar(h, "Steel", q0, q1, 0.045)
    q = f.p(-L / 2 + 1.5, 0, 0.9)
    h.box("Wood", q[0] - 0.45, q[0] + 0.45, q[1] - 0.35, q[1] + 0.35, 0.86, 1.02)


def build_stop(h, lid, s):
    meta = STOPS[lid]
    shapes = SHAPES[lid]["polys"]
    name, style = meta["name"], meta["style"]
    polys = []
    for sp in shapes:
        p = orient(Polygon(sp["pts"]).buffer(0), 1.0)
        if p.is_empty:
            continue
        if p.geom_type == "MultiPolygon":
            p = max(p.geoms, key=lambda g: g.area)
        if p.area < 2:
            continue
        polys.append((p, sp["area"]))
    if not polys:
        return
    polys.sort(key=lambda q: -q[0].area)
    main_frame = None
    for idx, (poly, _area) in enumerate(polys):
        c, u_vec, L, W = axes(poly)
        u = (u_vec.x, u_vec.y)
        f = Frame((c.x, c.y), u)
        is_main = idx == 0
        # flotation hull, deck and pale side band
        h.prism("Plinth", list(poly.exterior.coords)[:-1], 0.0, 0.16)
        h.solid_block("Trim", poly, 0.16, 0.5, top="Path")
        
        # deck edge kerb and railings
        h.ring("White", list(poly.exterior.coords)[:-1], 0, 0.14, 0.45, 0.62)
        railings(h, poly, 0.55)
        # style canopy
        if style == "canal":
            # small landing board and ticket post only
            if L > 8:
                side_sign(h, f, min(W * 0.5 - 0.15, 1.5), 1.0, 1.8, name, 1, half=min(L * 0.42, 6.0), d=0.08)
        elif is_main and W >= 6.8 and L >= 14:
            if style == "arch":
                canopy_arch(h, f, L, W, name)
            elif style == "tent":
                canopy_tent(h, f, L, W, name)
            elif style == "cruise":
                canopy_cruise(h, f, L, W, name)
            elif style == "flat":
                canopy_flat(h, f, L, W, name)
            elif style == "shelter":
                shelters(h, f, L, W, name)
            elif style == "tower":
                tower_canopy(h, f, L, W, name)
        elif style != "canal" and L >= 14 and W >= 3.2:
            gangway_cover(h, f, L, W, style)
            if W < 6.8 and L > 20:
                side_sign(h, f, W * 0.5 + 0.15, 1.0, 1.7, name, 1, half=min(L * 0.3, 10.0), d=0.08)
        # lamps and life rings on the main deck
        if is_main:
            for aa in (-L * 0.42, L * 0.42):
                q = f.p(aa, (W * 0.5 - 0.55), 0.55)
                lamp_post(h, q[0], q[1], 0.55)
            for aa in (-L * 0.22, L * 0.22):
                q = f.p(aa, W * 0.5 - 0.18, 1.05)
                life_ring(h, q[0], q[1], 1.08, u, size=0.32)
            # a bench or two on open decks
            for aa in (-L * 0.12, L * 0.12):
                q = f.p(aa, -W * 0.5 + 1.0, 0.55)
                h.box("Wood", q[0] - 0.9, q[0] + 0.9, q[1] - 0.35, q[1] + 0.35, 0.55, 0.95)
                h.box("Wood", q[0] - 0.9, q[0] + 0.9, q[1] + 0.28, q[1] + 0.36, 0.95, 1.45)
            main_frame = f
        else:
            # gangway deck: low white handrails already, plus centre line
            bar(h, "Frame", f.p(-L * 0.42, 0, 0.62), f.p(L * 0.42, 0, 0.62), 0.04)
    if main_frame is None:
        return
    # moored boat alongside the main pontoon
    boat = meta.get("boat")
    if boat and style != "tower":
        c, u_vec, L, W = axes(polys[0][0])
        f = main_frame
        if boat == "clipper":
            pos = f.p(0.0, W * 0.5 + 5.0, 0)
            clipper(h, pos, (f.ux, f.uy), L=min(27.0, max(20.0, L * 0.42)), W=6.6)
        elif boat == "cruiser":
            pos = f.p(0.0, W * 0.5 + 6.2, 0)
            river_cruiser(h, pos, (f.ux, f.uy), L=min(34.0, max(24.0, L * 0.48)), W=7.8)
        elif boat == "narrow":
            pos = f.p(-1.5, W * 0.5 + 2.2, 0)
            narrowboat(h, pos, (f.ux, f.uy), L=17.0, W=2.45,
                       hull=meta.get("hull", "Green"), roof=meta.get("roof", "Cream"))
    elif boat == "cruiser":
        # Tower pier: a cruiser alongside
        c, u_vec, L, W = axes(polys[0][0])
        pos = main_frame.p(L * 0.05, W * 0.5 + 6.2, 0)
        river_cruiser(h, pos, (main_frame.ux, main_frame.uy), L=32.0, W=7.8)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for lid in STOPS:
        if ONLY and lid not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        h = base()
        print("#", lid)
        try:
            build_stop(h, lid, SHAPES[lid])
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", lid)
            continue
        export(h, f"lo_{lid}", SHAPES[lid]["at"], OUT, GLOW)


if __name__ == "__main__":
    main()
