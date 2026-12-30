"""Bratislava's stadiums, halls and towers without a model of their own: the national football
stadium on Tehelné pole (plot 1025070), the old Štadión Pasienky (1027620), the indoor pool
Plaváreň Pasienky (1025200), the Malá hala (1025071), Športová hala Mladosť (1027634) and the
three residential towers Tri veže on their podium (1025098). Outlines and heights come from
public/data/bratislava/tiles; looks are those of their kinds (bowl with white ring roof and
floodlight masts, terraced old stadium with a covered stand, barrel-roofed halls, three balconied
towers on a shop podium). docs/build/sport.md says what is guessed.

Usage:
    blender --background --python tools/blender/bratislava/sport.py -- <out folder> [names...]
Then compress each raw ba_<plot>.glb with gltf-transform and run register.py.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export  # noqa: E402
from mlynske import GLOW, balcony, base_band, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
try:
    OUT
except NameError:
    OUT = os.path.join(REPO, "public", "models")
try:
    ONLY
except NameError:
    ONLY = None
os.makedirs(OUT, exist_ok=True)

COLOURS = {
    "Wall": "eceae4", "Trim": "e9e6de", "RoofWhite": "f1f1ec", "Steel": "b9c0c4", "SteelDk": "3e454a", "Glass": "4f6877",
    "GlassDk": "2c3c45", "GlassBlue": "7e9eb0", "GlassPale": "93a9b4", "Pitch": "4f8a3c", "Track": "b5533c", "Stand": "b3b0a4",
    "SeatBlue": "2f5a8a", "WallGrey": "d9d9d5", "White": "f3f1ea", "Panel": "d7d4cc", "WallWarm": "e6e1d6", "SignRed": "c8102e",
    "Board": "f4f2ec", "Letters": "fbf6e6", "Dark": "3a3d40", "Plinth": "8b8d8e", "Flat": "b3b1a8", "Vent": "9ea4a6",
    "Roof": "8d9396", "Green": "4f7a4a", "Terra": "c8673f", "Seam": "c2c7c8", "Shop": "6f8d9b", "ShopCool": "a9c8d6",
    "Frame": "e4e2da", "Navy": "1d3557", "Copper": "6fa08a",
}

AREA = {"nfs": 1025070, "pasienky": 1027620, "plavaren": 1025200, "mala_hala": 1025071, "mladost": 1027634, "triveze": 1025098}


def ring_of(p):
    return list(p.exterior.coords)[:-1]


def scaled(c, ring, k, z):
    return [(c.x + (x - c.x) * k, c.y + (y - c.y) * k, z) for x, y in ring]


def band(h, outer_pts, inner_pts, mat, up=True):
    n = len(outer_pts)
    for i in range(n):
        j = (i + 1) % n
        h.face(mat, [outer_pts[i], outer_pts[j], inner_pts[j], inner_pts[i]], (0, 0, 1) if up else None)



def pillar(h, x, y, z0, z1, w=0.5, mat="Steel"):
    """A square steel post standing at (x, y)."""
    h.prism(mat, [(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)], z0, z1)


# ------------------------------------------------------------------------------ Národný futbalový štadión
def nfs(h, s):
    """Tehelné pole (plot 1025070): a closed oval bowl with white fins, a white ring roof round an
    open pitch, blue and grey tiers and four corner floodlight masts."""
    p = plan(s)
    ring = ring_of(p)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    H = s["h"]  # 16.5 m to the outer wall head
    h.shell("Wall", p, 0, H)
    for w in outer(h, p):
        if w.len < 3:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.9, 0.07)
        h.pane("GlassDk", w, 0, w.len, 3.4, 4.5, 0.06)
        k = max(1, round(w.len / 3.4))
        for i in range(1, k):
            ss = w.len * i / k
            h.pane("Trim", w, ss - 0.09, ss + 0.09, 0.9, H - 0.5, 0.09)
        h.pane("Trim", w, 0, w.len, H - 0.55, H + 0.06, 0.14)
    outer_r = scaled(c, ring, 0.985, H + 0.55)
    roof_in = scaled(c, ring, 0.60, H - 1.2)
    mid = scaled(c, ring, 0.50, 4.2)
    low = scaled(c, ring, 0.445, 1.7)
    band(h, outer_r, roof_in, "RoofWhite")
    band(h, roof_in, mid, "SeatBlue")
    band(h, mid, low, "Stand")
    h.lid("Pitch", Polygon([(x, y) for x, y, _ in scaled(c, ring, 0.44, 0)]), 1.6)
    # white lines across the pitch (halfway line and centre circle hint)
    def P(a, b, z):
        q = c + u * a + v * b
        return (q.x, q.y, z)
    for off in (-0.02, 0.02):
        h.face("Trim", [P(off * long, -0.10 * wide, 1.65), P(off * long, 0.10 * wide, 1.65), P(off * long, 0.10 * wide, 1.66), P(off * long, -0.10 * wide, 1.66)], (0, 0, 1))
    for su in (-1, 1):
        for sv in (-1, 1):
            b = c + u * (su * 0.40 * long) + v * (sv * 0.37 * wide)
            pillar(h, b.x, b.y, H, H + 20.0, 0.9)
            h.block("SteelDk", (b.x, b.y), v, 6.0, 0.7, H + 18.2, H + 20.4)


# ------------------------------------------------------------------------------ Štadión Pasienky
def pasienky(h, s):
    """The old Štadión Pasienky (plot 1027620): open terraces and a track round the pitch, a covered
    main stand on one long side and four floodlight masts."""
    p = plan(s)
    ring = ring_of(p)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    H = s["h"]  # 9 m
    h.shell("Stand", p, 0, 6.0)
    for w in outer(h, p):
        if w.len < 3:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.7, 0.07)
        k = max(1, round(w.len / 5.6))
        for i in range(k):
            ss = w.len * (i + 0.5) / k
            h.pane("GlassDk", w, ss - 1.1, ss + 1.1, 2.2, 4.2, 0.07)
        for i in range(1, k):
            ss = w.len * i / k
            h.pane("SteelDk", w, ss - 0.2, ss + 0.2, 0.7, 6.0, 0.1)
        h.pane("SteelDk", w, 0, w.len, 5.6, 6.1, 0.13)
    tiers = [(1.0, 6.0), (0.90, 5.4), (0.76, 3.6), (0.70, 2.2)]
    for (ka, za), (kb, zb) in zip(tiers, tiers[1:]):
        band(h, scaled(c, ring, ka, za), scaled(c, ring, kb, zb), "SeatBlue" if kb in (5.4, 3.6) else "Stand")
    track = scaled(c, ring, 0.66, 2.0)
    pitch = scaled(c, ring, 0.52, 1.9)
    band(h, track, pitch, "Track")
    h.lid("Pitch", Polygon([(x, y) for x, y, _ in pitch]), 1.85)

    def R(a, b, z):
        q = c + u * (a * long) + v * (b * wide)
        return (q.x, q.y, z)
    # cantilevered grandstand roof on one long side, with its steel columns
    o0, o1 = R(-0.34, 0.48, H + 0.6), R(0.34, 0.48, H + 0.6)
    i0, i1 = R(-0.34, 0.25, H - 0.5), R(0.34, 0.25, H - 0.5)
    h.face("RoofWhite", [o0, o1, i1, i0], (0, 0, 1))
    h.face("Trim", [i0, i1, o1, o0], (0, 0, -1))
    h.face("SteelDk", [R(-0.34, 0.48, H + 0.25), R(0.34, 0.48, H + 0.25), o1, o0], (v.x, v.y, 0))
    for a in (-0.30, -0.10, 0.10, 0.30):
        q = R(a, 0.30, 0.0)
        pillar(h, q[0], q[1], 3.0, H - 0.4, 0.32)
    for su in (-1, 1):
        for sv in (-1, 1):
            b = c + u * (su * 0.42 * long) + v * (sv * 0.40 * wide)
            pillar(h, b.x, b.y, 5.0, H + 13.0, 0.7)
            h.block("White", (b.x, b.y), v, 4.6, 0.5, H + 12.2, H + 13.6)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 24:
        wide_b = min(w.len - 8, 13.0)
        a, b = w.len / 2 - wide_b / 2, w.len / 2 + wide_b / 2
        h.pane("SteelDk", w, a, b, 3.9, 5.2, 0.14)
        h.text(w, w.len / 2, 4.1, 0.82, "ŠTADIÓN PASIENKY", "Letters", 0.17, most=wide_b - 1.4)


# ------------------------------------------------------------------------------ barrel-roofed halls
def icy_gable(h, c, u, v, long, wide, z_eave, rise, mat, ends, n=8):
    """A barrel roof along the long axis, with glazed gable ends."""
    hl = long / 2 + 0.35
    arc = []
    for k in range(n + 1):
        a = math.radians(-78 + 156 * k / n)
        arc.append((math.sin(a) * (wide / 2 + 0.35), z_eave + rise * math.cos(a)))

    def P(sx, y, z):
        q = c + u * (sx * hl) + v * y
        return (q.x, q.y, z)
    for k in range(n):
        (ya, za), (yb, zb) = arc[k], arc[k + 1]
        h.face(mat, [P(-1, ya, za), P(1, ya, za), P(1, yb, zb), P(-1, yb, zb)], (0, 0, 1))
        for sx in (-1, 1):
            h.face(ends, [P(sx, ya, za), P(sx, yb, zb), P(sx, 0, z_eave + rise - 0.04)], (sx * u.x, sx * u.y, 0.2))


def hall(h, s, key, wall="Wall", roofmat="RoofWhite", endgl="GlassPale", sign="", letters="Letters", board="Board",
         glazed=True, plinth="Plinth"):
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    top = s["h"]
    rise = min(2.8, max(1.6, top * 0.26))
    z_eave = top - rise
    h.shell(wall, p, 0, z_eave)
    for k, w in enumerate(outer(h, p)):
        if w.len < 2:
            continue
        h.pane(plinth, w, 0, w.len, 0, 0.75, 0.06)
        kk = max(1, round(w.len / 2.6))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("Seam", w, ss - 0.03, ss + 0.03, 0.75, z_eave - 0.5, 0.05)
        h.pane("Steel", w, 0, w.len, z_eave - 0.4, z_eave, 0.1)
        if glazed and w.len > 24:
            n = max(1, round((w.len - 2.0) / 6.5))
            bw = (w.len - 2.0) / n
            for i in range(n):
                a = 1.0 + i * bw + 0.3
                b = 1.0 + (i + 1) * bw - 0.3
                h.pane("Frame", w, a - 0.1, b + 0.1, 1.05, 3.65, 0.09)
                h.pane("ShopCool", w, a, b, 1.15, 3.55, 0.11)
                for j in range(1, max(1, round((b - a) / 2.6))):
                    ss = a + (b - a) * j / max(1, round((b - a) / 2.6))
                    h.pane("Frame", w, ss - 0.06, ss + 0.06, 1.15, 3.55, 0.12)
    h.lid("Flat", p, z_eave)
    icy_gable(h, c, u, v, long, wide, z_eave, rise, roofmat, endgl)
    if sign:
        w = max(outer(h, p), key=lambda q: q.len)
        wide_b = min(w.len - 6.0, len(sign) * 1.05 + 3.0)
        a, b = w.len / 2 - wide_b / 2, w.len / 2 + wide_b / 2
        h.pane(board, w, a, b, z_eave - 1.5, z_eave - 0.55, 0.13)
        h.text(w, w.len / 2, z_eave - 1.38, 0.78, sign, letters, 0.16, most=wide_b - 1.4)


# ------------------------------------------------------------------------------ Tri veže
def triveze(h, s):
    """Tri veže (plot 1025098): the shop podium from the map outline with three slender 24-storey
    residential towers on it, pale walls, glass-railed balconies and terracotta corner piers."""
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    POD, TOP = 9.0, 74.0
    h.shell("Panel", p, 0, POD)
    for w in outer(h, p):
        if w.len < 2:
            continue
        base_band(h, w, 4.4, mat="Dark", shop="Shop", edge=1.0, bay=6.4)
        nb = max(1, round((w.len - 2.0) / 3.6))
        bw = (w.len - 2.0) / nb
        for i in range(nb):
            a = 1.0 + i * bw + 0.4
            b = 1.0 + (i + 1) * bw - 0.4
            h.pane("Trim", w, a - 0.1, b + 0.1, 4.65, 7.15, 0.05)
            h.pane("Glass", w, a, b, 4.8, 7.05, 0.08)
        h.pane("Trim", w, 0, w.len, POD - 0.4, POD, 0.14)
    roof(h, p, POD, rim=0.8)
    plant(h, p, POD, 7, vents=3, lights=0, solar=0)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 16:
        wide_b = min(w.len - 6.0, 11.0)
        a, b = w.len / 2 - wide_b / 2, w.len / 2 + wide_b / 2
        h.pane("Board", w, a, b, 7.25, 8.35, 0.13)
        h.text(w, w.len / 2, 7.4, 0.82, "TRI VEŽE", "SignRed", 0.16, most=wide_b - 1.6)
    tw, td = min(17.0, long * 0.22), min(22.0, wide * 0.42)
    floor_h, head = 3.35, 2.4
    n = int((TOP - POD - head) / floor_h)
    for k in (-1, 0, 1):
        qc = c + u * (k * long * 0.30)
        q = [tuple(qc + u * (i * tw / 2) + v * (j * td / 2)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        poly = Polygon(q)
        h.shell("WallWarm", poly, POD, POD + head)
        h.shell("Wall", poly, POD + head, TOP)
        for w in outer(h, poly):
            nb = max(2, round(w.len / 4.0))
            bw = w.len / nb
            for f in range(n + 1):
                z = POD + head + f * floor_h
                h.pane("Trim", w, 0, w.len, z - 0.16, z + 0.02, 0.10)
                if f == n:
                    break
                for i in range(nb):
                    a = i * bw + bw * 0.15
                    b = (i + 1) * bw - bw * 0.15
                    h.pane("GlassBlue" if (i + f) % 5 else "Glass", w, a, b, z + 0.75, z + floor_h - 0.35, 0.07)
                if f % 2 == 0:
                    for i in range(nb):
                        if (i + f + k) % 4 == 0:
                            balcony(h, w, i * bw + 0.2, (i + 1) * bw - 0.2, z, "Trim", "GlassPale")
            h.pane("Terra", w, 0, 0.7, POD + head, TOP, 0.11)
            h.pane("Terra", w, w.len - 0.7, w.len, POD + head, TOP, 0.11)
            h.pane("Trim", w, 0, w.len, TOP - 0.55, TOP, 0.14)
        roof(h, poly, TOP, rim=0.9)
        plant(h, poly, TOP, 11 + k, vents=2, lights=0, solar=0)


def draw(h, s, key):
    if key == "nfs":
        nfs(h, s)
    elif key == "pasienky":
        pasienky(h, s)
    elif key == "plavaren":
        hall(h, s, key, wall="White", roofmat="RoofWhite", endgl="GlassPale", sign="PLAVÁREŇ PASIENKY", letters="SignRed", board="Board")
    elif key == "mala_hala":
        hall(h, s, key, wall="Panel", roofmat="Roof", endgl="GlassPale", sign="MALÁ HALA", letters="Letters", board="Navy")
    elif key == "mladost":
        hall(h, s, key, wall="WallGrey", roofmat="RoofWhite", endgl="GlassPale", sign="MLADOSŤ", letters="Letters", board="Navy")
    elif key == "triveze":
        triveze(h, s)
    else:
        raise KeyError(key)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for key, pid in AREA.items():
        if ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        print("#", key, pid, s["h"], s["k"], s.get("n"))
        h = House(**COLOURS)
        draw(h, s, key)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
