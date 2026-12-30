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
    # stadium detail: membrane and aluminium shell, roof, seats and aisles, lights and track
    "Membrane": "eef1f0", "Alum": "c6ced3", "RoofSilver": "e3e8e9", "RoofUnder": "d9dddd", "Truss": "d7dbdc",
    "SeatLight": "4d86c4", "PitchLight": "5da244", "PitchDark": "3c6b31", "Walk": "d2d6d7", "Sky": "22333d",
    "Ribbon": "2f6fb2", "Led": "4a9be8", "Flood": "fff3c6", "Net": "dde3e4", "TrackLine": "efece4", "Sand": "d8c48d",
    "ScoreDk": "25292c", "RedLed": "e23b2e", "SignBlue": "2a5f9e", "Pylon": "dad8d0", "Hill": "6f9552", "Yellow": "f0c43c",
}
SPORT_GLOW = {**GLOW, "Led": 0.55, "Flood": 0.85, "Ribbon": 0.25, "RedLed": 0.6}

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


# ------------------------------------------------------------------------------ shared stadium shapes
def sring(c, u, v, A, B, z, n=64, power=4.0):
    """A rounded rectangle (superellipse) round `c` along the axes u, v, at height z."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        ct, st = math.cos(t), math.sin(t)
        x = A * math.copysign(abs(ct) ** (2.0 / power), ct)
        y = B * math.copysign(abs(st) ** (2.0 / power), st)
        out.append((c.x + u.x * x + v.x * y, c.y + u.y * x + v.y * y, z))
    return out


def rpt(c, u, v, A, B, t, z=0.0, power=4.0):
    ct, st = math.cos(t), math.sin(t)
    x = A * math.copysign(abs(ct) ** (2.0 / power), ct)
    y = B * math.copysign(abs(st) ** (2.0 / power), st)
    return (c.x + u.x * x + v.x * y, c.y + u.y * x + v.y * y, z)


def surf(h, a, b, mat, out=(0, 0, 1)):
    """Quads from ring a to ring b (same number of points), turned to face `out`."""
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        h.face(mat, [a[i], a[j], b[j], b[i]], out)


def side(h, bot, top, mat, c, inward=False):
    """Vertical or sloping band between two rings; faces the centre when `inward`, else outwards."""
    n = len(bot)
    for i in range(n):
        j = (i + 1) % n
        mx = (bot[i][0] + bot[j][0]) / 2 - c.x
        my = (bot[i][1] + bot[j][1]) / 2 - c.y
        face = (-mx, -my, 0.0) if inward else (mx, my, 0.0)
        h.face(mat, [bot[i], bot[j], top[j], top[i]], face)


def ubox(h, mat, c, u, v, a0, a1, b0, b1, z0, z1):
    """A box whose sides run along the stadium axes u and v, from a0..a1 and b0..b1."""
    at = c + u * ((a0 + a1) / 2) + v * ((b0 + b1) / 2)
    h.block(mat, (at.x, at.y), u, abs(a1 - a0), abs(b1 - b0), z0, z1)


def frustum(h, mat, q, tvec, w0, d0, w1, d1, z0, z1):
    """A tapered rectangular column: w wide along tvec, d deep across it."""
    rv = Vector((-tvec.y, tvec.x))
    vs = []
    for z, w, d in ((z0, w0, d0), (z1, w1, d1)):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = q + tvec * (i * w / 2) + rv * (j * d / 2)
            vs.append((p.x, p.y, z))
    h.solid(mat, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def push(pts, c, d):
    """Push the xy of ring points radially out from c by d metres."""
    out = []
    for x, y, z in pts:
        dx, dy = x - c.x, y - c.y
        k = math.hypot(dx, dy) or 1.0
        out.append((x + dx / k * d, y + dy / k * d, z))
    return out


def pitch(h, c, u, v, z=1.28, half_a=52.5, half_b=34.0):
    """A 105 x 68 m pitch: mown stripes, white markings, centre circle and corner arcs."""
    def P(a, b, zz):
        q = c + u * a + v * b
        return (q.x, q.y, zz)

    def strip(a0, a1, b0, b1, zz, mat="Trim"):
        h.face(mat, [P(a0, b0, zz), P(a1, b0, zz), P(a1, b1, zz), P(a0, b1, zz)], (0, 0, 1))

    n = 20
    sw = 2 * half_a / n
    for i in range(n):
        a0, a1 = -half_a + i * sw, -half_a + (i + 1) * sw
        strip(a0, a1, -half_b, half_b, z + (i % 2) * 0.012, "Pitch" if i % 2 == 0 else "PitchLight")
    m = z + 0.06
    t = 0.14
    # touchlines and goal lines
    for b in (-half_b, half_b - t):
        strip(-half_a, half_a, b, b + t, m)
    for a in (-half_a, half_a - t):
        strip(a, a + t, -half_b, half_b, m)
    # halfway line and centre circle
    strip(-t / 2, t / 2, -half_b, half_b, m)
    for k in range(24):
        a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        ro, ri = 9.15 + t / 2, 9.15 - t / 2
        h.face("Trim", [P(ro * math.cos(a0), ro * math.sin(a0), m), P(ro * math.cos(a1), ro * math.sin(a1), m),
                        P(ri * math.cos(a1), ri * math.sin(a1), m), P(ri * math.cos(a0), ri * math.sin(a0), m)], (0, 0, 1))
    strip(-0.3, 0.3, -0.3, 0.3, m)
    # penalty and goal areas, penalty spots
    for s in (-1, 1):
        e = s * half_a
        pa = s * (half_a - 16.5)
        ga = s * (half_a - 5.5)
        for b in (-20.16, 20.16 - t):
            strip(min(e, pa), max(e, pa), b, b + t, m)
        strip(min(pa, pa + s * t), max(pa, pa + s * t), -20.16, 20.16, m)
        for b in (-9.16, 9.16 - t):
            strip(min(e, ga), max(e, ga), b, b + t, m)
        strip(min(ga, ga + s * t), max(ga, ga + s * t), -9.16, 9.16, m)
        ps = s * (half_a - 11.0)
        strip(ps - 0.25, ps + 0.25, -0.25, 0.25, m)
        # corner arcs
        for sb in (-1, 1):
            ac, bc = e, sb * half_b
            for k in range(5):
                x0, x1 = k * math.pi / 10, (k + 1) * math.pi / 10
                p = []
                for r, ang in (((1.0 + t / 2), x0), ((1.0 + t / 2), x1), ((1.0 - t / 2), x1), ((1.0 - t / 2), x0)):
                    da = -s * r * math.cos(ang) * 1.0
                    db = -sb * r * math.sin(ang) * 1.0
                    p.append(P(ac + da, bc + db, m))
                h.face("Trim", p, (0, 0, 1))
    return m


def goals(h, c, u, v, z=1.28, half_a=52.5):
    """Two goals with posts, crossbars and nets, at the ends of the pitch."""
    for s in (-1, 1):
        e = s * half_a
        back = e + s * 1.75

        def P(a, b, zz):
            q = c + u * a + v * b
            return (q.x, q.y, zz)

        for b in (-3.66, 3.66):
            ubox(h, "Trim", c, u, v, e - 0.07, e + 0.07, b - 0.07, b + 0.07, z, z + 2.44)
            ubox(h, "Trim", c, u, v, back - 0.05, back + 0.05, b - 0.05, b + 0.05, z, z + 1.9)
        ubox(h, "Trim", c, u, v, e - 0.07, e + 0.07, -3.72, 3.72, z + 2.37, z + 2.5)
        ubox(h, "Trim", c, u, v, back - 0.05, back + 0.05, -3.66, 3.66, z + 1.84, z + 1.95)
        h.face("Net", [P(back, -3.66, z + 0.03), P(back, 3.66, z + 0.03), P(back, 3.66, z + 1.9), P(back, -3.66, z + 1.9)], (s * u.x, s * u.y, 0))
        for b in (-3.66, 3.66):
            h.face("Net", [P(e, b, z + 0.05), P(back, b, z + 0.05), P(back, b, z + 1.9), P(e, b, z + 2.36)], None)
        h.face("Net", [P(e, -3.66, z + 2.42), P(e, 3.66, z + 2.42), P(back, 3.66, z + 1.9), P(back, -3.66, z + 1.9)], (0, 0, 1))


def corner_flags(h, c, u, v, z=1.28, half_a=52.5, half_b=34.0):
    for a in (-half_a, half_a):
        for b in (-half_b, half_b):
            at = c + u * a + v * b
            h.block("Trim", (at.x, at.y), u, 0.07, 0.07, z, z + 1.5)
            sa, sb = (-1 if a > 0 else 1), (-1 if b > 0 else 1)
            q = at + u * 0.04
            p0 = (q.x, q.y, z + 1.48)
            p1 = (q.x + u.x * 0.55 * sa + v.x * 0.1 * sa, q.y + u.y * 0.55 * sa + v.y * 0.1 * sa, z + 1.4)
            p2 = (q.x, q.y, z + 1.24)
            h.face("Yellow", [p0, p1, p2], None)


# ------------------------------------------------------------------------------ Národný futbalový štadión
def nfs(h, s):
    """Tehelné pole (plot 1025070): the National Football Stadium, a rounded bowl whose silver membrane
    shell wraps the south, east and west sides and drops low over the north end, with a white ring roof
    open over the pitch, two blue tiers with pale stair aisles, a dark skybox band between them, and
    floodlights hanging under the roof edge. Long axis u points north-west; +v is the south-west main side."""
    p = plan(s)
    ring = ring_of(p)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    H = s["h"]  # 16.5 m: the base storey under the membrane
    n = len(ring)
    smooth = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t)))

    # ---- base storey on the real plot outline: glazed bays, fins, concourse ribbon, hero entrance
    walls = [w for w in outer(h, p) if w.len >= 2.5]
    hero = None
    best = -1.0
    for w in walls:
        mid = Vector(w.p(w.len / 2, 0, 0)[:2]) - Vector((c.x, c.y))
        score = w.n.dot(v) * min(w.len, 45.0) + mid.dot(v) * 0.15
        if w.len >= 16 and score > best:
            best, hero = score, w
    for w in walls:
        h.pane("Plinth", w, 0, w.len, 0, 0.95, 0.07)
        k = max(1, round(w.len / 4.2))
        bay = w.len / k
        for i in range(k):
            a, b = i * bay + 0.36, (i + 1) * bay - 0.36
            if b - a > 1.1:
                h.pane("GlassBlue" if (i * 3 + k) % 5 == 0 else "GlassDk", w, a, b, 1.1, 3.0, 0.055)
        for i in range(k + 1):
            s0 = min(w.len, max(0.0, i * bay))
            h.pane("Trim", w, max(0.0, s0 - 0.14), min(w.len, s0 + 0.14), 0.95, H - 0.5, 0.10)
        h.pane("GlassDk", w, 0, w.len, 3.95, 5.05, 0.065)
        h.pane("Trim", w, 0, w.len, 5.05, 5.16, 0.075)
        h.pane("Trim", w, 0, w.len, H - 0.55, H + 0.06, 0.14)
    if hero:
        m = hero.len / 2
        hw = min(13.5, hero.len / 2 - 2.0)
        h.pane("GlassBlue", hero, m - hw, m + hw, 1.0, 7.4, 0.20)
        for k in range(7):
            ss = m - hw + 2 * hw * k / 6
            h.pane("Trim", hero, ss - 0.17, ss + 0.17, 1.0, 7.4, 0.235)
        for zz in (4.1, 5.65):
            h.pane("Trim", hero, m - hw, m + hw, zz, zz + 0.28, 0.235)
        hero.rect("RoofWhite", m - hw - 1.4, m + hw + 1.4, 8.0, 8.55, 0.2, 3.3)
        h.pane("Navy", hero, m - hw - 0.4, m + hw + 0.4, 9.05, 11.35, 0.20)
        h.text(hero, m, 9.42, 1.22, "NÁRODNÝ FUTBALOVÝ ŠTADIÓN", "Letters", 0.24, most=2 * hw - 0.8)

    # ---- curved membrane shell above the base storey, lower at the north end (+u)
    TA, TB, TP = 103.5, 98.5, 3.6  # smooth rounded-rectangle shell and roof inside the plot outline
    bot_xy = [(x, y) for x, y in ring]
    ang = []
    for x, y in bot_xy:
        w = Vector((x - c.x, y - c.y))
        ang.append(math.atan2(w.dot(v), w.dot(u)))

    def superxy(A, B, t, power=TP):
        ct, st = math.cos(t), math.sin(t)
        px = A * math.copysign(abs(ct) ** (2.0 / power), ct)
        py = B * math.copysign(abs(st) ** (2.0 / power), st)
        return (c.x + u.x * px + v.x * py, c.y + u.y * px + v.y * py)

    top_xy = [superxy(TA, TB, ang[i]) for i in range(n)]
    zt = [20.6 + (26.0 - 20.6) * smooth((abs(ang[i]) - 0.36) / 0.54) for i in range(n)]
    botR = [(x, y, H) for x, y in bot_xy]
    topR = [(top_xy[i][0], top_xy[i][1], zt[i]) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        low = max(abs(ang[i]), abs(ang[j])) < 0.92
        mx, my = (botR[i][0] + botR[j][0]) / 2 - c.x, (botR[i][1] + botR[j][1]) / 2 - c.y
        h.face("Alum" if low else "Membrane", [botR[i], botR[j], topR[j], topR[i]], (mx, my, 0))
    def lerp_xy(i, f):
        return (bot_xy[i][0] + (top_xy[i][0] - bot_xy[i][0]) * f, bot_xy[i][1] + (top_xy[i][1] - bot_xy[i][1]) * f)
    # upright standing seams on the shell
    for i in range(0, n, 2):
        px, py = lerp_xy(i, 0.02)
        qx, qy = lerp_xy(i, 0.97)
        tx, ty = top_xy[(i + 1) % n][0] - top_xy[i - 1][0], top_xy[(i + 1) % n][1] - top_xy[i - 1][1]
        tl = math.hypot(tx, ty) or 1
        tx, ty = tx / tl * 0.17, ty / tl * 0.17
        dx, dy = px - c.x, py - c.y
        dl = math.hypot(dx, dy) or 1
        ox, oy = dx / dl * 0.14, dy / dl * 0.14
        z0, z1 = H + 0.55, zt[i] - 0.4
        h.face("Seam", [(px + ox - tx, py + oy - ty, z0), (px + ox + tx, py + oy + ty, z0), (qx + ox + tx, qy + oy + ty, z1), (qx + ox - tx, qy + oy - ty, z1)], (dx, dy, 0))
    # glowing blue line along the foot of the membrane
    f0, f1 = 0.10, 0.155
    for i in range(n):
        j = (i + 1) % n
        def lp(k, f):
            x, y = lerp_xy(k, f)
            dx, dy = x - c.x, y - c.y
            dl = math.hypot(dx, dy) or 1
            return (x + dx / dl * 0.17, y + dy / dl * 0.17, H + (zt[k] - H) * f)
        h.face("Led", [lp(i, f0), lp(j, f0), lp(j, f1), lp(i, f1)], ((lerp_xy(i, 0.12)[0] + lerp_xy(j, 0.12)[0]) / 2 - c.x, (lerp_xy(i, 0.12)[1] + lerp_xy(j, 0.12)[1]) / 2 - c.y, 0))

    # ---- roof: white ring open over the pitch, with silver roof_out band, standing ribs, fascia and inner rim
    roof_out = push(topR, c, 0.95)
    roof_out = [(x, y, z + 0.28) for x, y, z in roof_out]
    OA, OB, OZ = 80.5, 62.5, 24.8
    opening = [rpt(c, u, v, OA, OB, ang[i], OZ) for i in range(n)]
    mid = [tuple(roof_out[i][k] + (opening[i][k] - roof_out[i][k]) * 0.30 + (0.07 if k == 2 else 0) for k in range(3)) for i in range(n)]
    surf(h, roof_out, mid, "RoofSilver")
    surf(h, mid, opening, "RoofWhite")
    for i in range(0, n, 3):
        j = (i + 1) % n
        o, q = Vector(roof_out[i][:2]), Vector(opening[i][:2])
        d = q - o
        perp = Vector((-d.y, d.x)).normalized() * 0.24
        zo, zq = roof_out[i][2] + 0.15, opening[i][2] + 0.15
        h.face("Seam", [(o.x - perp.x, o.y - perp.y, zo), (o.x + perp.x, o.y + perp.y, zo), (q.x + perp.x, q.y + perp.y, zq), (q.x - perp.x, q.y - perp.y, zq)], (0, 0, 1))
        # white truss under the roof, seen through the opening
        zt0, zt1 = roof_out[i][2] - 0.35, opening[i][2] - 0.45
        p2 = Vector((-d.y, d.x)).normalized() * 0.16
        h.face("Truss", [(o.x - p2.x, o.y - p2.y, zt0), (o.x + p2.x, o.y + p2.y, zt0), (q.x + p2.x, q.y + p2.y, zt1), (q.x - p2.x, q.y - p2.y, zt1)], (0, 0, -1))
    # roof_out fascia
    fl = push([(x, y, 0) for x, y, z in roof_out], c, 1.1)
    fascia = [(fl[i][0], fl[i][1], roof_out[i][2] - 0.62) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        mx, my = (roof_out[i][0] + roof_out[j][0]) / 2 - c.x, (roof_out[i][1] + roof_out[j][1]) / 2 - c.y
        h.face("Trim", [roof_out[i], roof_out[j], fascia[j], fascia[i]], (mx, my, 0.25))
    # inner rim: white lip, LED ribbon board, dark lower edge, all facing the pitch
    lip = [(x, y, OZ - 0.62) for x, y, z in opening]
    rib = [(x, y, OZ - 1.58) for x, y, z in opening]
    low = [(x, y, OZ - 2.05) for x, y, z in opening]
    side(h, lip, opening, "Trim", c, inward=True)
    side(h, rib, lip, "Ribbon", c, inward=True)
    side(h, low, rib, "SteelDk", c, inward=True)
    # floodlight bars hung under the rim
    for k in range(12):
        t = 2 * math.pi * (k + 0.5) / 12
        q = rpt(c, u, v, 78.0, 60.2, t, 23.05)
        pa = Vector(rpt(c, u, v, 78.0, 60.2, t - 0.03)[:2])
        pb = Vector(rpt(c, u, v, 78.0, 60.2, t + 0.03)[:2])
        tan = (pb - pa).normalized()
        h.block("SteelDk", (q[0], q[1]), tan, 2.5, 1.0, 23.22, 23.36)
        h.block("Flood", (q[0], q[1]), tan, 2.2, 0.8, 22.9, 23.22)

    # ---- bowl inside: apron, two blue tiers, pale aisles, walkway, dark skybox band, back wall
    N = 64
    R = lambda A, B, z: sring(c, u, v, A, B, z, N)
    h.lid("PitchDark", Polygon([(x, y) for x, y, _ in R(60, 42, 0)]), 1.14)
    pitch(h, c, u, v, 1.22)
    goals(h, c, u, v, 1.22)
    corner_flags(h, c, u, v, 1.22)

    def aisles(A0, B0, z0, A1, B1, z1, count=16, half=0.011, lift=0.08):
        for k in range(count):
            t = 2 * math.pi * (k + 0.5) / count
            p = [rpt(c, u, v, A0, B0, t - half, z0 + lift), rpt(c, u, v, A0, B0, t + half, z0 + lift),
                 rpt(c, u, v, A1, B1, t + half, z1 + lift), rpt(c, u, v, A1, B1, t - half, z1 + lift)]
            h.face("Walk", p, (0, 0, 1))

    low_front, low_back = R(60, 42, 1.45), R(76, 58, 8.6)
    surf(h, low_front, low_back, "SeatBlue")
    aisles(60, 42, 1.45, 76, 58, 8.6)
    surf(h, low_back, R(78.5, 60.5, 9.2), "Walk")
    sx0, sx1 = R(78.5, 60.5, 9.2), R(80.5, 62.5, 12.4)
    side(h, sx0, sx1, "Sky", c, inward=True)
    side(h, R(80.45, 62.45, 11.85), [(x, y, 12.4) for x, y, _ in sx1], "Ribbon", c, inward=True)
    for k in range(16):
        t = 2 * math.pi * k / 16
        a = [rpt(c, u, v, 80.35, 62.35, t - 0.014, 9.2), rpt(c, u, v, 80.35, 62.35, t + 0.014, 9.2),
             rpt(c, u, v, 80.35, 62.35, t + 0.014, 12.25), rpt(c, u, v, 80.35, 62.35, t - 0.014, 12.25)]
        h.face("Trim", a, (c.x - sum(p[0] for p in a) / 4, c.y - sum(p[1] for p in a) / 4, 0))
    up_front, up_back = R(80.5, 62.5, 12.4), R(99, 86, 22.6)
    surf(h, up_front, up_back, "SeatBlue")
    aisles(80.5, 62.5, 12.4, 99, 86, 22.6)
    side(h, up_back, R(101.5, 88.5, 25.85), "Wall", c, inward=True)

    # ---- LED boards round the pitch (main side carries the club name)
    def board_wall(left, right, label=None):
        w = h.wall(left, right)
        cols = ["Board", "SignBlue", "SeatLight", "Board", "SignBlue", "Board"] if not label else ["Board", "SignBlue", "Board", "Board", "SignBlue", "Board"]
        k = 6
        seg = w.len / k
        for i in range(k):
            h.pane(cols[i], w, i * seg + 0.05, (i + 1) * seg - 0.05, 1.3, 2.25, 0.06)
        if label:
            h.text(w, w.len / 2, 1.44, 0.62, label, "Navy", 0.09, most=2 * seg - 0.3)

    def L(a, b):
        q = c + u * a + v * b
        return (q.x, q.y)
    BA, BB = 55.2, 36.8
    board_wall(L(-BA, BB), L(BA, BB), "SLOVAN BRATISLAVA")
    board_wall(L(BA, -BB), L(-BA, -BB))
    board_wall(L(BA, BB), L(BA, -BB))
    board_wall(L(-BA, -BB), L(-BA, BB))

    # ---- team benches on the main side and the players' tunnel
    for ac in (-17.0, 17.0):
        ubox(h, "RoofWhite", c, u, v, ac - 6, ac + 6, 39.4, 41.8, 3.62, 3.84)
        ubox(h, "GlassDk", c, u, v, ac - 5.8, ac + 5.8, 41.5, 41.64, 1.3, 3.62)
        for aa in (ac - 5.7, ac + 5.7):
            ubox(h, "Trim", c, u, v, aa - 0.08, aa + 0.08, 39.6, 39.76, 1.3, 3.62)
    q0 = c + u * (-2.4) + v * 41.7
    q1 = c + u * 2.4 + v * 41.7
    h.face("Dark", [(q0.x, q0.y, 1.3), (q1.x, q1.y, 1.3), (q1.x, q1.y, 3.95), (q0.x, q0.y, 3.95)], (-v.x, -v.y, 0))
    ubox(h, "RoofWhite", c, u, v, -3.0, 3.0, 40.2, 42.0, 3.98, 4.2)


# ------------------------------------------------------------------------------ Štadión Pasienky
def pasienky(h, s):
    """The old Štadión Pasienky (plot 1027620): an oval bowl on an earth bank, red running track with
    lane lines round the pitch, blue stepped terraces divided by pale aisles, a cantilevered white roof
    over the main stand on the +v (west) side with a press box and named facade, a dark scoreboard at the
    +u end, and four tapering concrete floodlight pylons with bright banks of lamps."""
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    N = 56
    R = lambda A, B, z, n=N: sring(c, u, v, A, B, z, n)
    OA, OB = 92.0, 71.0

    # ---- outer perimeter wall, admission gates, earth bank up to the back of the terraces
    side(h, R(OA, OB, 0.0), R(OA, OB, 2.25), "Wall", c)
    side(h, R(OA + 0.07, OB + 0.07, 0.0), R(OA + 0.07, OB + 0.07, 0.72), "Plinth", c)
    side(h, R(OA + 0.05, OB + 0.05, 1.55), R(OA + 0.05, OB + 0.05, 2.05), "SteelDk", c)
    for k in (2, 9, 16, 23, 30, 37, 44, 51):
        gate = [rpt(c, u, v, OA + 0.19, OB + 0.19, 2 * math.pi * (k + dt) / N, 0.76) for dt in (-0.055, 0.055)]
        gate_top = [(x, y, 2.2) for x, y, _ in gate]
        h.face("GlassDk", [gate[0], gate[1], gate_top[1], gate_top[0]], (gate[0][0] - c.x, gate[0][1] - c.y, 0))
    backA, backB, backZ = 87.0, 66.2, 9.8
    side(h, R(OA, OB, 2.25), R(backA, backB, backZ), "Hill", c)

    # ---- pitch, infield apron and running track with lane lines
    h.lid("PitchLight", Polygon([(x, y) for x, y, _ in R(60, 40, 0)]), 0.42)
    pitch(h, c, u, v, 0.58)
    goals(h, c, u, v, 0.58)
    corner_flags(h, c, u, v, 0.58)
    surf(h, R(60, 40, 0.5), R(70, 50, 0.5), "Track")
    side(h, R(59.75, 39.75, 0.5), R(59.75, 39.75, 0.68), "Trim", c, inward=True)
    for lane in range(1, 6):
        f = lane / 6.0
        A = 60 + 10 * f
        B = 40 + 10 * f
        surf(h, R(A - 0.06, B - 0.06, 0.56, 40), R(A + 0.06, B + 0.06, 0.56, 40), "TrackLine")
    q0, q1, q2, q3 = c - u * 0.35 + v * 40.2, c + u * 0.35 + v * 40.2, c + u * 0.35 + v * 49.8, c - u * 0.35 + v * 49.8
    h.face("TrackLine", [(q0.x, q0.y, 0.58), (q1.x, q1.y, 0.58), (q2.x, q2.y, 0.58), (q3.x, q3.y, 0.58)], (0, 0, 1))
    # long jump runway and sand pit in the near D
    ubox(h, "Track", c, u, v, 62.0, 80.0, -20.6, -18.8, 0.5, 0.56)
    ubox(h, "Sand", c, u, v, 74.5, 80.0, -21.2, -18.2, 0.52, 0.6)

    # ---- stepped terraces: five blue treads, pale concrete risers, pale radial aisles
    steps = [(71.0, 51.0, 1.3, 74.2, 54.2), (74.2, 54.2, 3.0, 77.4, 57.2), (77.4, 57.2, 4.7, 80.6, 60.2),
             (80.6, 60.2, 6.4, 83.8, 63.2), (83.8, 63.2, 8.1, 87.0, 66.2)]
    side(h, R(71.0, 51.0, 0.5), R(71.0, 51.0, 1.3), "Stand", c, inward=True)
    for i, (A0, B0, z, A1, B1) in enumerate(steps):
        surf(h, R(A0, B0, z), R(A1, B1, z), "SeatBlue")
        side(h, R(A1, B1, z), R(A1, B1, z + 1.7), "Stand", c, inward=True)
        for k in range(8):
            t = 2 * math.pi * (k + 0.5) / 8
            a = [rpt(c, u, v, A0, B0, t - 0.012, z + 0.07), rpt(c, u, v, A0, B0, t + 0.012, z + 0.07),
                 rpt(c, u, v, A1, B1, t + 0.012, z + 0.07), rpt(c, u, v, A1, B1, t - 0.012, z + 0.07)]
            h.face("Walk", a, (0, 0, 1))

    # ---- main stand on the +v side: back facade with sign, press box, cantilevered roof, columns
    FV, FA = 75.0, 58.0
    f_left, f_right = (c + u * FA + v * FV), (c - u * FA + v * FV)
    wf = h.wall((f_left.x, f_left.y), (f_right.x, f_right.y))
    h.pane("Wall", wf, 0, wf.len, 2.2, 20.2, 0.02)
    h.pane("Plinth", wf, 0, wf.len, 0, 1.05, 0.14)
    h.pane("GlassDk", wf, 0, wf.len, 1.15, 4.35, 0.09)
    k = 16
    bay = wf.len / k
    for i in range(k):
        h.pane("Trim", wf, max(0, i * bay - 0.22), min(wf.len, i * bay + 0.22), 1.05, 19.6, 0.18)
    for zz, hh in ((5.35, 0.7), (8.8, 0.55), (19.3, 0.9)):
        h.pane("Trim", wf, 0, wf.len, zz, zz + hh, 0.17)
    h.pane("GlassDk", wf, 0, wf.len, 9.55, 12.4, 0.10)
    for i in range(1, 24):
        ss = wf.len * i / 24
        h.pane("Trim", wf, ss - 0.06, ss + 0.06, 9.55, 12.4, 0.115)
    mw = wf.len / 2
    h.pane("Navy", wf, mw - 17.0, mw + 17.0, 6.25, 8.3, 0.21)
    h.text(wf, mw, 6.52, 1.32, "ŠTADIÓN PASIENKY", "Letters", 0.25, most=31.5)
    # glazed main entrance at the foot of the facade
    h.pane("GlassBlue", wf, mw - 11.0, mw + 11.0, 1.15, 4.35, 0.20)
    for i in range(9):
        ss = mw - 11.0 + 22.0 * i / 8
        h.pane("Trim", wf, max(0, ss - 0.16), min(wf.len, ss + 0.16), 1.15, 4.35, 0.22)
    # cantilever roof over the main stand
    RA, RF, RB = 62.0, 46.8, 74.2
    zf, zb = 16.7, 20.2
    def rp(a, b, z):
        q = c + u * a + v * b
        return (q.x, q.y, z)
    # the front edge sweeps back and rises towards the ends, like a wing
    rf = lambda a: RF + 2.8 * (a / RA) ** 2
    zff = lambda a: zf + 1.1 * (a / RA) ** 2
    seg = 8
    edges = [-RA + 2 * RA * i / seg for i in range(seg + 1)]
    for i in range(seg):
        a0, a1 = edges[i], edges[i + 1]
        h.face("RoofUnder", [rp(a0, rf(a0), zff(a0) - 0.42), rp(a1, rf(a1), zff(a1) - 0.42), rp(a1, RB, zb - 0.42), rp(a0, RB, zb - 0.42)], (0, 0, -1))
        h.face("RoofWhite", [rp(a0, rf(a0), zff(a0) + 0.55), rp(a1, rf(a1), zff(a1) + 0.55), rp(a1, RB, zb + 0.55), rp(a0, RB, zb + 0.55)], (0, 0, 1))
        h.face("White", [rp(a0, rf(a0), zff(a0) + 0.55), rp(a1, rf(a1), zff(a1) + 0.55), rp(a1, rf(a1), zff(a1) - 0.42), rp(a0, rf(a0), zff(a0) - 0.42)], (-v.x, -v.y, 0.35))
    # roof seams along the standing edges
    for i in range(1, seg):
        a = edges[i]
        h.face("Seam", [rp(a - 0.09, rf(a) + 0.2, zff(a) + 0.58), rp(a + 0.09, rf(a) + 0.2, zff(a) + 0.58), rp(a + 0.09, RB - 0.2, zb + 0.58), rp(a - 0.09, RB - 0.2, zb + 0.58)], (0, 0, 1))
    # fascia at the back and ends
    h.face("White", [rp(RA, RB, zb + 0.55), rp(-RA, RB, zb + 0.55), rp(-RA, RB, zb - 0.42), rp(RA, RB, zb - 0.42)], (v.x, v.y, 0))
    for sgn in (-1, 1):
        h.face("White", [rp(sgn * RA, rf(sgn * RA), zff(sgn * RA) + 0.55), rp(sgn * RA, RB, zb + 0.55), rp(sgn * RA, RB, zb - 0.42), rp(sgn * RA, rf(sgn * RA), zff(sgn * RA) - 0.42)], (sgn * u.x, sgn * u.y, 0))
    # roof ribs and steel columns at the back
    for a in (-53.0, -38.0, -22.0, -7.0, 8.0, 24.0, 40.0, 54.0):
        h.face("Truss", [rp(a - 0.18, rf(a) + 0.4, zff(a) - 0.48), rp(a + 0.18, rf(a) + 0.4, zff(a) - 0.48), rp(a + 0.18, RB, zb - 0.48), rp(a - 0.18, RB, zb - 0.48)], (0, 0, -1))
    for a in (-55.0, -33.0, -11.0, 11.0, 33.0, 55.0):
        at = c + u * a + v * 70.6
        h.block("Steel", (at.x, at.y), u, 0.62, 0.62, 9.8, zb - 0.35)
    # press box under the roof
    ubox(h, "Sky", c, u, v, -17.0, 17.0, 71.8, 74.2, 14.8, 18.2)
    ubox(h, "Trim", c, u, v, -17.8, 17.8, 71.0, 74.6, 14.42, 14.82)
    ubox(h, "RoofWhite", c, u, v, -18.5, 18.5, 70.6, 74.8, 18.22, 18.6)
    for i in range(9):
        aa = -16.4 + 4.1 * i
        q0 = c + u * (aa - 0.11) + v * 71.74
        q1 = c + u * (aa + 0.11) + v * 71.74
        h.face("Trim", [(q0.x, q0.y, 14.85), (q1.x, q1.y, 14.85), (q1.x, q1.y, 18.18), (q0.x, q0.y, 18.18)], (-v.x, -v.y, 0))
    # ticket booths outside the main entrance
    for a in (-33.0, -20.0, 20.0, 33.0):
        at = c + u * a + v * 79.2
        h.block("Wall", (at.x, at.y), u, 4.6, 3.2, 0.0, 3.0)
        h.block("GlassDk", (at.x, at.y), u, 3.0, 3.36, 1.1, 2.3)
        h.block("RoofWhite", (at.x, at.y), u, 5.4, 4.0, 3.0, 3.28)

    # ---- scoreboard at the +u end, with concrete legs, red border and club name
    SA, SB, SZ0, SZ1 = 91.8, 0.0, 10.9, 21.6
    qs = c + u * SA + v * SB
    h.block("ScoreDk", (qs.x, qs.y), v, 18.0, 4.4, SZ0, SZ1)
    for b in (-6.4, 6.4):
        leg = c + u * SA + v * b
        h.block("Plinth", (leg.x, leg.y), u, 2.2, 1.8, 0.0, SZ0)
    f_left_s, f_right_s = c + u * (SA - 2.32) + v * 9.0, c + u * (SA - 2.32) - v * 9.0
    ws = h.wall((f_left_s.x, f_left_s.y), (f_right_s.x, f_right_s.y))
    h.pane("ScoreDk", ws, 0, ws.len, 10.95, 21.55, 0.05)
    for z0, z1 in ((11.15, 11.45), (21.05, 21.35)):
        h.pane("RedLed", ws, 0.2, ws.len - 0.2, z0, z1, 0.08)
    for s0 in (0.2, ws.len - 0.45):
        h.pane("RedLed", ws, s0, s0 + 0.25, 11.15, 21.35, 0.08)
    h.text(ws, ws.len / 2, 15.2, 1.5, "INTER BRATISLAVA", "RedLed", 0.12, most=15.6)
    h.text(ws, ws.len / 2, 12.7, 1.05, "1962", "Letters", 0.12, most=4.2)

    # ---- four tapering concrete floodlight pylons with bright lamp banks ("toothbrushes")
    for sa in (-1, 1):
        for sb in (-1, 1):
            q = c + u * (sa * 79.0) + v * (sb * 60.5)
            er = Vector((q.x - c.x, q.y - c.y)).normalized()
            tv = Vector((-er.y, er.x))
            tv = tv if tv.dot(v) >= 0 else -tv
            base = c + u * (sa * 79.0) + v * (sb * 60.5)
            frustum(h, "Plinth", base, tv, 3.2, 2.4, 2.6, 1.9, 0.0, 2.0)
            frustum(h, "Pylon", base, tv, 2.5, 1.8, 1.9, 1.4, 2.0, 19.0)
            frustum(h, "Pylon", base, tv, 1.9, 1.4, 1.25, 1.05, 19.0, 35.2)
            head = q - er * 2.9
            h.block("SteelDk", (head.x, head.y), tv, 9.4, 1.0, 31.0, 35.8)
            h.block("Pylon", (head.x, head.y), tv, 6.4, 1.2, 29.9, 31.2)
            inward = -er
            for ci in range(4):
                off = -3.3 + 2.2 * ci
                for ri in range(3):
                    zc = 32.25 + 1.35 * ri
                    a0, a1 = head + tv * (off - 0.85) + inward * 0.56, head + tv * (off + 0.85) + inward * 0.56
                    p = [(a0.x, a0.y, zc - 0.48), (a1.x, a1.y, zc - 0.48), (a1.x, a1.y, zc + 0.48), (a0.x, a0.y, zc + 0.48)]
                    h.face("Flood", p, (inward.x, inward.y, 0))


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
        export(h, f"ba_{pid}", s["c"], OUT, SPORT_GLOW)


if __name__ == "__main__":
    main()
