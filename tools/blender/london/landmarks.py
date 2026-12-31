"""London's landmark models, drawn from their real tile outlines (buildings) or at their bridge
centres (bridges are in bridges.py; Sky Garden's exterior and interior are in skygarden.py).
Usage: blender --background --python tools/blender/london/landmarks.py -- <raw folder> [ids...]
Then compress raw lo_<id>.glb with gltf-transform optimize --compress meshopt. Sources and
guesses: docs/build/london.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from landmark_specs import SPECS  # noqa: E402
from london_kit import (  # noqa: E402
    COLOURS, GLOW, House, axes, base, banded_windows, export, flat_roof, outer, plan, plant,
    plot_shape, poly_of, roof, sign, tidy, window,
)

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None


def add_house(seed=1):
    return base()


def cone2(h, mat, ring2d, tip, zbase):
    """A cone whose base ring is a 2D ngon at z=zbase and apex is tip."""
    h.cone(mat, [(x, y, zbase) for x, y in ring2d], tip)


def cornice(h, walls, z, mat="Trim", out=0.45):
    for w in walls:
        if w.len > 1:
            h.cornice(w, z, 0.55, out, mat)


def gothic_window(h, w, s, half, z0, z1, trim="Stone", glass="Glass", d=0.07):
    h.pane(trim, w, s - half - 0.16, s + half + 0.16, z0 - 0.12, z1 + half * 0.85, d - 0.02)
    h.pane(glass, w, s - half, s + half, z0, z1, d + 0.02)
    top = [(s - half, z1), (s, z1 + half * 0.78), (s + half, z1)]
    h.shape("Glass", w, top, d + 0.025)
    h.pane(trim, w, s - 0.06, s + 0.06, z0, z1 + half * 0.6, d + 0.055)


def gothic_rows(h, walls, rows, step=4.0, half=0.62, trim="Stone"):
    for w in walls:
        if w.len < 2.2:
            continue
        n = max(1, int(w.len / step))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            for z0, z1 in rows:
                if z1 < 6.0 and z0 < 2.5:
                    continue
                gothic_window(h, w, s, half, z0, z1, trim=trim)


# ============================================================ Westminster and the river
def bigben(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    x, y = c.x, c.y
    # Elizabeth Tower: 12 x 12 m Gothic stone shaft with four clock faces, belfry and spire.
    ring = [(x + dx, y + dy) for dx, dy in ((-7, -7), (7, -7), (7, 7), (-7, 7))]
    h.prism("Stone", ring, 0, 58)
    h.prism("Trim", ring, 0, 2.0)
    for z0 in (8, 20, 32, 44):
        h.prism("StoneDk", [(x + sx * 7.08, y + sy * 7.08) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z0, z0 + 0.45)
    walls = h.walls(Polygon(ring))
    for w in walls:
        w_ = w
        # vertical Gothic panes and corner buttresses
        for zz in (6, 18, 30, 42):
            gothic_window(h, w_, w_.len / 2, 1.2, zz, zz + 7.5, trim="StoneDk", glass="GlassDk")
        for ss in (1.0, w_.len - 1.0):
            h.pane("Stone", w_, ss - 0.55, ss + 0.55, 0, 58, 0.35)
    # Clock stage 58-67 m: pale stone, four large dials, dark hands and gilded frames
    h.prism("Stone", ring, 58, 68)
    for w in walls:
        sc, rr = w.len / 2, 2.65
        pts = [(sc + rr * math.cos(2 * math.pi * i / 20), 63.0 + rr * math.sin(2 * math.pi * i / 20)) for i in range(20)]
        h.shape("Gold", w, [(sc + (rr + 0.3) * math.cos(2 * math.pi * i / 20), 63.0 + (rr + 0.3) * math.sin(2 * math.pi * i / 20)) for i in range(20)], 0.14)
        h.shape("Board", w, pts, 0.17)
        h.pane("Dark", w, sc - 0.11, sc + 0.11, 63.0, 65.2, 0.21)
        h.pane("Dark", w, sc - 0.11, sc + 1.9, 62.9, 63.12, 0.21)
        h.pane("Trim", w, sc - 3.3, sc + 3.3, 59.0, 59.25, 0.2)
        h.pane("Trim", w, sc - 3.3, sc + 3.3, 66.75, 67.0, 0.2)
    # Belfry 68-80 m with dark louvred openings, pinnacles, then the slate spire to 96 m.
    h.prism("Stone", [(x + dx * 0.86, y + dy * 0.86) for dx, dy in ((-7, -7), (7, -7), (7, 7), (-7, 7))], 68, 79)
    for w in h.walls(Polygon([(x + dx * 0.86, y + dy * 0.86) for dx, dy in ((-7, -7), (7, -7), (7, 7), (-7, 7))])):
        for k in (-1.2, 1.2):
            h.pane("Dark", w, w.len / 2 + k - 0.8, w.len / 2 + k + 0.8, 70, 77, 0.12)
        h.pane("Trim", w, 0, w.len, 68.4, 68.9, 0.22)
    for sx in (-1, 1):
        for sy in (-1, 1):
            h.prism("Stone", h.ngon(6, 0.75, x + sx * 6.1, y + sy * 6.1), 79, 86)
            h.cone("Slate", h.ngon(6, 0.95, x + sx * 6.1, y + sy * 6.1, 86)[0:6], (x + sx * 6.1, y + sy * 6.1, 89)) if False else None
    base_ring = [(x + dx * 4.6, y + dy * 4.6, 79.0) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    # pyramidal slate spire built as a lofted cone from the belfry
    h.cone("Slate", base_ring, (x, y, 94.6))
    h.box("Gold", x - 0.25, x + 0.25, y - 0.25, y + 0.25, 94.4, 96.0)
    for w in walls:
        h.pane("StoneDk", w, 0, w.len, 0, 2.0, 0.42)


def parliament(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 12.0
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    rows = [(2.0, 5.0), (6.2, 9.6)]
    gothic_rows(h, walls, rows, step=4.6, half=0.75)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.2, 0.10)
        h.pane("Trim", w, 0, w.len, e - 0.5, e, 0.20)
        n = max(2, round(w.len / 5.5))
        for i in range(n + 1):
            ss = min(w.len, max(0, i * w.len / n))
            h.pane("StoneDk", w, max(0, ss - 0.25), min(w.len, ss + 0.25), 1.2, e, 0.18)
            if i % 2 == 0 and 0.5 < ss < w.len - 0.5:
                h.pane("Stone", w, ss - 0.18, ss + 0.18, e, e + 1.9, 0.20)
                h.pane("StoneDk", w, ss - 0.24, ss + 0.24, e + 1.9, e + 2.25, 0.24)
    h.lid("Slate", p, e + 0.35)
    # low roof ridges
    try:
        h.roof("Slate", p, e + 0.2, slope=0.55, eaves=0.5, most=4.0)
    except Exception:
        pass
    # Central Tower (Victoria Tower is suggested by the tall square tower at the west end)
    cx, cy = c.x, c.y
    tw = [(cx - 8.5, cy - 8.5), (cx + 8.5, cy - 8.5), (cx + 8.5, cy + 8.5), (cx - 8.5, cy + 8.5)]
    h.prism("Stone", tw, 0, 68)
    h.prism("Trim", tw, 66, 68.8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            h.prism("Stone", h.ngon(4, 1.5, cx + sx * 7.4, cy + sy * 7.4), 68.8, 78)
            cone2(h, "Slate", h.ngon(4, 1.8, cx + sx * 7.4, cy + sy * 7.4), (cx + sx * 7.4, cy + sy * 7.4, 86), 78)
    h.cone("Slate", [(cx - 7, cy - 7, 68.8), (cx + 7, cy - 7, 68.8), (cx + 7, cy + 7, 68.8), (cx - 7, cy + 7, 68.8)], (cx, cy, 91))
    # a second tall tower at the west end (the Victoria Tower silhouette)
    vx, vy = p.bounds[0] + 13, p.bounds[1] + 16
    vw = [(vx - 9.5, vy - 9.5), (vx + 9.5, vy - 9.5), (vx + 9.5, vy + 9.5), (vx - 9.5, vy + 9.5)]
    h.prism("Stone", vw, 0, 80)
    h.prism("Trim", vw, 78.5, 81)
    for sx in (-1, 1):
        for sy in (-1, 1):
            h.prism("Stone", h.ngon(4, 1.4, vx + sx * 8.3, vy + sy * 8.3), 81, 89)
            cone2(h, "Slate", h.ngon(4, 1.7, vx + sx * 8.3, vy + sy * 8.3), (vx + sx * 8.3, vy + sy * 8.3, 96), 89)
    h.box("Gold", vx - 0.18, vx + 0.18, vy - 0.18, vy + 0.18, 86, 99)
    w0 = max(walls, key=lambda w: w.len)
    sign(h, w0, w0.len / 2, 6.2, 1.1, "PARLIAMENT", mat="Stone", letters="Gold", wide=min(w0.len - 4, 14))


def abbey(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 18.5
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    gothic_rows(h, walls, [(2.5, 7.5), (9.8, 15.5)], step=4.6, half=0.8, trim="Stone")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.3, 0.1)
        h.pane("Trim", w, 0, w.len, e - 0.45, e, 0.22)
        n = max(2, int(w.len / 6.0))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("StoneDk", w, max(0, ss - 0.22), min(w.len, ss + 0.22), 1.3, e, 0.22)
            if 1 < ss < w.len - 1:
                h.pane("Stone", w, ss - 0.14, ss + 0.14, e, e + 1.8, 0.22)
    h.roof("Lead", p, e, slope=0.75, eaves=0.45, most=5.0)
    # twin west towers at the left end
    bx = p.bounds[0] + 8.0
    by = c.y + (p.bounds[3] - p.bounds[1]) * 0.28
    for sy in (-1, 1):
        tx, ty = bx, by + sy * 8.5
        t = [(tx - 6.2, ty - 6.2), (tx + 6.2, ty - 6.2), (tx + 6.2, ty + 6.2), (tx - 6.2, ty + 6.2)]
        h.prism("Stone", t, 0, 31)
        h.prism("Trim", t, 29.5, 31)
        tw = h.walls(Polygon(t))
        for w in tw:
            for k in (-2.0, 2.0):
                gothic_window(h, w, w.len / 2 + k, 1.05, 18, 26, trim="StoneDk")
            for k in (-2.0, 0.0, 2.0):
                h.pane("Stone", w, w.len / 2 + k - 0.14, w.len / 2 + k + 0.14, 31, 34.5, 0.2)
        h.prism("Trim", [(tx + sx * 6.5, ty + sy2 * 6.5) for sx, sy2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 31, 32.2)
    h.box("Gold", bx - 0.15, bx + 0.15, by - 0.15, by + 0.15, 31, 33.5)
    w0 = max(walls, key=lambda w: w.len)
    sign(h, w0, w0.len / 2, 1.4, 1.0, "WESTMINSTER ABBEY", mat="Board", letters="DarkBlue", wide=17)


def palace(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    name = SPECS_BY_NAME.get(s.get("id"))
    if s.get("id") == 2101116:  # Buckingham Palace
        e = 21.0
        h.shell("Stone", p, 0, e)
        walls = outer(h, p)
        banded_windows(h, walls, [(2.0, 4.8), (6.2, 8.8), (10.2, 12.8), (14.2, 16.8)], step=3.6, half=0.65, trim="Trim")
        cornice(h, walls, e, out=0.55)
        for w in walls:
            if w.len < 1.5:
                continue
            h.pane("Plinth", w, 0, w.len, 0, 1.4, 0.12)
            h.pane("Trim", w, 0, w.len, e - 0.9, e, 0.24)
            n = max(2, int(w.len / 4.2))
            for i in range(n + 1):
                ss = w.len * i / n
                h.pane("Stone", w, max(0, ss - 0.25), min(w.len, ss + 0.25), 1.4, e - 0.9, 0.25)
        flat_roof(h, p, e + 0.1, rim=0.8, material="Slate")
        w = max(walls, key=lambda q: q.len)
        sc = w.len / 2
        # east front portico: columns, entablature and pediment
        h.pane("Trim", w, sc - 8, sc + 8, 14.0, 14.6, 0.55)
        for k in range(8):
            xx = sc - 7.2 + k * 14.4 / 7
            h.pane("Trim", w, xx - 0.38, xx + 0.38, 1.4, 14.0, 0.55)
            h.pane("StoneDk", w, xx - 0.5, xx + 0.5, 13.7, 14.0, 0.62)
        h.shape("Stone", w, [(sc - 8, 14.6), (sc + 8, 14.6), (sc, 18.2)], 0.5)
        h.pane("Gold", w, sc - 3, sc + 3, 20.0, 20.15, 0.35)
        # roof flag mast
        h.box("Metal", c.x - 0.12, c.x + 0.12, c.y - 0.12, c.y + 0.12, e + 0.5, e + 9.0)
        h.pane("Red", w, sc - 1.6, sc + 1.6, e + 5.2, e + 6.9, 0.25)
        return
    # Fulham / Kensington: Tudor red-brick palace with stone mullioned windows and gables
    e = 12.5
    h.shell("Brick", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(1.8, 4.2), (5.8, 8.2), (9.2, 11.2)], step=3.4, half=0.62, trim="Stone", frame="Stone", glass="Glass")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.9, 0.1)
        h.pane("Stone", w, 0, w.len, e - 0.45, e, 0.18)
    h.roof("Slate", p, e, slope=0.72, eaves=0.45, most=4.2)
    w = max(walls, key=lambda q: q.len)
    if SPECS_BY_NAME.get(s.get("id")):
        sign(h, w, w.len / 2, e - 2.0, 0.95, SPECS_BY_NAME[s["id"]], wide=min(w.len - 3, 16))


def cathedral(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 20.0
    h.shell("Brick", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        for zz in (0.0, 4.0, 8.0, 12.0, 16.0):
            h.pane("Stone", w, 0, w.len, zz, zz + 0.55, 0.12)
        n = max(1, int(w.len / 5.0))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            h.shape("Stone", w, [(ss - 1.3, 3.8), (ss + 1.3, 3.8), *h.arc(ss, 1.3, 3.8 + 1.0, 2.4, "round")], 0.14)
            h.shape("GlassDk", w, [(ss - 1.0, 4.1), (ss + 1.0, 4.1), *h.arc(ss, 1.0, 4.1 + 0.9, 2.0, "round")], 0.17)
            h.shape("Stone", w, [(ss - 1.2, 9.5), (ss + 1.2, 9.5), *h.arc(ss, 1.2, 9.5 + 0.9, 2.0, "round")], 0.14)
            h.shape("Glass", w, [(ss - 0.9, 9.8), (ss + 0.9, 9.8), *h.arc(ss, 0.9, 9.8 + 0.8, 1.6, "round")], 0.17)
    h.roof("Lead", p, e, slope=0.6, eaves=0.45, most=4.5)
    # campanile: striped brick tower beside the nave (Westminster Cathedral silhouette)
    tx, ty = p.bounds[2] - 8.0, c.y + 6.0
    t = [(tx - 5.5, ty - 5.5), (tx + 5.5, ty - 5.5), (tx + 5.5, ty + 5.5), (tx - 5.5, ty + 5.5)]
    h.prism("Brick", t, 0, 48)
    for zz in range(0, 48, 6):
        h.prism("Stone", [(tx + sx * 5.65, ty + sy * 5.65) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], zz + 4.4, zz + 5.1)
    h.prism("Stone", t, 48, 52)
    h.prism("Brick", [(tx + sx * 4.7, ty + sy * 4.7) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 52, 59)
    for w in h.walls(Polygon([(tx + sx * 5.5, ty + sy * 5.5) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])):
        for k in (-2.2, 2.2):
            h.shape("Dark", w, [(w.len / 2 + k - 0.8, 42), (w.len / 2 + k + 0.8, 42), *h.arc(w.len / 2 + k, 0.8, 42 + 1.0, 1.6, "round")], 0.17)
    cone2(h, "Lead", h.ngon(4, 5.0, tx, ty), (tx, ty, 66), 59)


def white_tower(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    z = max(22.0, s["h"] - 1.0)
    h.shell("Stone", p, 0, z)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 2.0, 0.12)
        h.pane("Trim", w, 0, w.len, z - 0.7, z, 0.25)
        n = max(1, int(w.len / 4.6))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            for zz in (5.0, 11.4, 17.2):
                if zz + 1.5 < z:
                    window(h, w, ss, 0.55, zz, zz + 1.6, trim="StoneDk", glass="Dark", d=0.11)
        h.pane("Trim", w, 0, w.len, z - 2.2, z - 1.8, 0.2)
    h.roof("Lead", p, z, slope=0.62, eaves=0.5, most=4.5)
    # four corner turrets with cupolas
    bx0, by0, bx1, by1 = p.bounds
    for bx in (bx0 + 1.7, bx1 - 1.7):
        for by in (by0 + 1.7, by1 - 1.7):
            t = h.ngon(8, 2.1, bx, by)
            h.prism("Stone", t, 0, z + 3.0)
            h.prism("Trim", t, z + 2.7, z + 3.3)
            cone2(h, "Lead", h.ngon(8, 2.4, bx, by), (bx, by, z + 6.4), z + 3.0)
        h.box("Gold", c.x - 0.12, c.x + 0.12, c.y - 0.12, c.y + 0.12, z + 4.0, z + 8.0)


# ============================================================ The City towers
def shard(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    H = 310.0
    # eight glass shards tapering from the footprint to a slender broken crown
    n = 8
    levels = [(0, 0.95), (55, 0.86), (120, 0.72), (190, 0.55), (250, 0.37), (292, 0.18), (306, 0.06)]
    for i in range(len(levels) - 1):
        z0, k0 = levels[i]
        z1, k1 = levels[i + 1]
        r0, r1 = 28 * k0, 28 * k1
        a = h.ngon(n, r0, cx, cy, 0.2)
        b = h.ngon(n, r1, cx, cy, 0.2)
        h.loft("GlassBlue" if i % 2 else "Glass", [(x, y, z0) for x, y in a], [(x, y, z1) for x, y in b])
    # vertical shard fins and pale floor bands
    for k in range(n):
        ang = 2 * math.pi * k / n + 0.2
        for i in range(len(levels) - 1):
            z0, k0 = levels[i]
            z1, k1 = levels[i + 1]
            h.block("Frame" if k % 2 else "GlassDk", (cx + 28 * k0 * math.cos(ang) * 0.99, cy + 28 * k0 * math.sin(ang) * 0.99),
                    Vector((math.cos(ang), math.sin(ang))), 0.55, 0.8, z0, z1)
    for zz in range(18, 292, 22):
        kk = next(k1 for z1, k1 in levels if zz <= z1) if zz <= 292 else 0.15
        h.prism("Frame", h.ngon(n, 28 * kk + 0.35, cx, cy, 0.2), zz, zz + 0.45)
    for dx, dy, top in ((0, 0, H), (2.4, -1.6, H - 10), (-2.2, 1.8, H - 16)):
        cone2(h, "GlassBlue", h.ngon(6, 2.2, cx + dx, cy + dy), (cx + dx, cy + dy, top), 292)


def gherkin(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    H = 180.0
    prof = [(0, 15.0), (10, 16.5), (40, 18.5), (80, 18.8), (120, 16.2), (150, 11.8), (170, 6.2), (178, 2.4), (180, 0.4)]
    h.turned("GlassDk", cx, cy, [(r, z) for z, r in prof], 16, 0.2)
    h.prism("Glass", h.ngon(16, 16.6, cx, cy, 0.2), 0, 6)
    # dark diagrid and lighter spirals wrapping the bullet
    for z0, r0 in prof[:-2]:
        z1, r1 = min(H - 2, z0 + 15), r0 + 1.5
        for k in range(16):
            a0 = 2 * math.pi * k / 16 + z0 * 0.018
            a1 = a0 + 2 * math.pi / 16
            p0 = (cx + r0 * math.cos(a0), cy + r0 * math.sin(a0), z0)
            p1 = (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z1)
            h.face("GlassBlue", [(p0[0] - 0.35, p0[1], p0[2]), (p1[0] + 0.35, p1[1], p1[2]),
                                 (p1[0] - 0.35, p1[1], p1[2]), (p0[0] + 0.35, p0[1], p0[2])], (math.cos(a0), math.sin(a0), 0))
    for zz, rr in ((30, 18.6), (60, 19.0), (90, 18.7), (120, 16.5), (146, 12.8)):
        h.prism("Frame", h.ngon(16, rr * 0.99, cx, cy, 0.2), zz, zz + 0.22)


def leadenhall(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    H = 224.5
    # wedge-shaped glass tower, sloping from the front to the tall back
    w0 = max(14.0, long * 0.78)
    d0 = max(12.0, wide * 0.78)
    ax = u.x * w0 / 2
    ay = u.y * w0 / 2
    vx, vy = -u.y * d0 / 2, u.x * d0 / 2
    base_ring = [(cx - ax - vx, cy - ay - vy), (cx + ax - vx, cy + ay - vy), (cx + ax + vx, cy + ay + vy), (cx - ax + vx, cy - ay + vy)]
    top_ring = [(cx - ax * 0.75 - vx * 0.65, cy - ay * 0.75 - vy * 0.65), (cx + ax * 0.75 - vx * 0.65, cy + ay * 0.75 - vy * 0.65),
                (cx + ax * 0.75 + vx * 0.5, cy + ay * 0.75 + vy * 0.5), (cx - ax * 0.75 + vx * 0.5, cy - ay * 0.75 + vy * 0.5)]
    # sloping roof by lofting an intermediate frame and clipping visually with a sloped prism
    h.shell("GlassBlue", Polygon(base_ring), 0, H - 46)
    h.shell("Glass", Polygon([(x + u.x * 0, y + u.y * 0) for x, y in base_ring]), 0, H)
    # The wedge: front half stops at ~150m, rear reaches 224m, built with several stepped sections along u.
    for j in range(5):
        t0, t1 = j / 5, (j + 1) / 5
        ztop = 150 + (H - 150) * (t1 ** 1.2)
        x0, y0 = cx - ax + 2 * ax * t0, cy - ay + 2 * ay * t0
        x1, y1 = cx - ax + 2 * ax * t1, cy - ay + 2 * ay * t1
        quad = [(x0 - vx, y0 - vy), (x1 - vx, y1 - vy), (x1 + vx, y1 + vy), (x0 + vx, y0 + vy)]
        h.prism("GlassBlue" if j % 2 else "Glass", quad, 0, ztop)
    # pale diagrid and floor bands on the broad faces
    for zz in range(12, int(H) - 8, 9):
        h.prism("Frame", h.ngon(4, 1.0, cx, cy), zz, zz + 0.25) if False else None
    for side in (-1, 1):
        for t in (0.12, 0.32, 0.52, 0.72, 0.9):
            xx = cx - ax + 2 * ax * t + side * vx
            yy = cy - ay + 2 * ay * t + side * vy
            h.block("Frame", (xx, yy), u, 0.5, 0.7, 0, 150 + (H - 150) * (t ** 1.2))
    h.block("Frame", (cx + u.x * (ax * 0.72) + vx * 0.2, cy + u.y * (ax * 0.72) + vy * 0.2), u, 0.45, 0.8, 0, H + 6)


def glass_tower(h, s, H):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = H
    h.shell("GlassBlue", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 6.0, 0.12)
        n = max(2, round(w.len / 4.4))
        for i in range(1, n):
            ss = w.len * i / n
            h.pane("Frame", w, ss - 0.22, ss + 0.22, 6, e, 0.13)
        for zz in range(18, int(e), 18):
            h.pane("GlassDk" if (zz // 18) % 2 else "Glass", w, 0, w.len, zz, zz + 4.2, 0.09)
            h.pane("Frame", w, 0, w.len, zz - 0.2, zz + 0.25, 0.15)
        h.pane("ShopCool", w, 0.8, w.len - 0.8, 1.0, 5.2, 0.14)
        h.pane("Frame", w, 0, w.len, e - 1.2, e, 0.2)
    flat_roof(h, p, e, rim=1.0)
    cx, cy = c.x, c.y
    h.prism("Vent", h.ngon(8, max(3.0, min(7.0, long * 0.16)), cx, cy), e, e + 3.2)
    h.box("Metal", cx - 0.18, cx + 0.18, cy - 0.18, cy + 0.18, e + 3, e + 12)


# ============================================================ St Paul's, eye, column, globe, ship
def st_pauls(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 22.0
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(2.2, 5.2), (7.0, 10.0), (11.8, 14.8), (16.2, 18.4)], step=4.0, half=0.68, trim="Trim")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.4, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.9, e, 0.24)
        n = max(2, int(w.len / 4.6))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("Stone", w, max(0, ss - 0.28), min(w.len, ss + 0.28), 1.4, e - 0.9, 0.28)
    flat_roof(h, p, e, rim=0.85, material="Lead")
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    # west front: two-tier Corinthian portico and pediment
    h.pane("Trim", w, sc - 7.0, sc + 7.0, 19.0, 19.8, 0.65)
    for k in range(8):
        xx = sc - 6.2 + k * 12.4 / 7
        h.pane("Trim", w, xx - 0.36, xx + 0.36, 1.5, 19.0, 0.65)
        h.pane("StoneDk", w, xx - 0.48, xx + 0.48, 18.6, 19.0, 0.7)
        h.pane("Trim", w, xx - 0.32, xx + 0.32, 23.0, 31.0, 0.55)
    h.pane("Trim", w, sc - 7.0, sc + 7.0, 30.3, 31.2, 0.62)
    h.shape("Stone", w, [(sc - 7.2, 31.2), (sc + 7.2, 31.2), (sc, 36.2)], 0.6)
    h.pane("Trim", w, sc - 2.2, sc + 2.2, 2.4, 2.7, 0.5)
    # the dome: drum, peristyle, lead dome, lantern and cross
    cx, cy = c.x, c.y
    h.prism("Stone", h.ngon(20, 15.8, cx, cy), e, 44.0)
    for k in range(20):
        a = 2 * math.pi * k / 20
        xx, yy = cx + 16.4 * math.cos(a), cy + 16.4 * math.sin(a)
        h.prism("Trim", h.ngon(6, 0.75, xx, yy), e + 1.2, 42.6)
    h.prism("Trim", h.ngon(20, 17.0, cx, cy), 43.2, 44.8)
    h.turned("Stone", cx, cy, [(14.2, 44.8), (13.6, 49.0), (12.0, 53.0), (9.4, 58.0), (6.0, 62.0), (3.0, 64.5), (2.4, 65.2)], 20)
    h.prism("Lead", h.ngon(16, 6.0, cx, cy), 64.5, 70.5)
    h.prism("Trim", h.ngon(16, 5.2, cx, cy), 68.8, 69.6)
    cone2(h, "Lead", h.ngon(12, 4.4, cx, cy), (cx, cy, 80.5), 70.5)
    h.box("Gold", cx - 0.2, cx + 0.2, cy - 0.2, cy + 0.2, 79.5, 111.0)
    h.box("Gold", cx - 1.7, cx + 1.7, cy - 0.2, cy + 0.2, 104.0, 104.5)
    # west towers
    for sy in (-1, 1):
        tx, ty = p.bounds[0] + 4.8, c.y + sy * 9.5
        t = [(tx - 2.7, ty - 2.7), (tx + 2.7, ty - 2.7), (tx + 2.7, ty + 2.7), (tx - 2.7, ty + 2.7)]
        h.prism("Stone", t, 0, 30.0)
        h.prism("Trim", t, 28.8, 30.6)
        cone2(h, "Lead", h.ngon(8, 2.9, tx, ty), (tx, ty, 36.5), 30)
    sign(h, w, sc, 11.6, 1.1, "ST PAULS CATHEDRAL", wide=13)


def eye(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    R = 58.0
    zc = 72.0
    # Wheel plane roughly across the river bank: local x-z plane, hub at (cx, cy, zc)
    n = 32
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        x0, z0 = cx + R * math.cos(a0), zc + R * math.sin(a0)
        x1, z1 = cx + R * math.cos(a1), zc + R * math.sin(a1)
        h.solid("White", [(x0 - 0.45, cy - 0.35, z0), (x0 + 0.45, cy - 0.35, z0), (x0 + 0.45, cy + 0.35, z0), (x0 - 0.45, cy + 0.35, z0),
                          (x1 - 0.45, cy - 0.35, z1), (x1 + 0.45, cy - 0.35, z1), (x1 + 0.45, cy + 0.35, z1), (x1 - 0.45, cy + 0.35, z1)],
                [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        # spoke and observation capsule
        h.prism("White", h.ngon(4, 0.11, (cx + x0) / 2, cy), (zc + z0) / 2, (zc + z0) / 2 + 0.1) if False else None
        if i % 2 == 0:
            x2, z2 = cx + (R + 2.2) * math.cos(a0), zc + (R + 2.2) * math.sin(a0)
            h.prism("GlassBlue", h.ngon(8, 2.2, x2, cy), z2 - 1.6, z2 + 1.6)
            h.prism("White", h.ngon(8, 2.4, x2, cy), z2 + 1.6, z2 + 2.0)
    # spokes from hub
    for i in range(16):
        a = 2 * math.pi * i / 16
        x1, z1 = cx + R * math.cos(a), zc + R * math.sin(a)
        h.solid("Metal", [(cx - 0.1, cy - 0.1, zc), (cx + 0.1, cy - 0.1, zc), (cx + 0.1, cy + 0.1, zc), (cx - 0.1, cy + 0.1, zc),
                          (x1 - 0.08, cy - 0.25, z1), (x1 + 0.08, cy - 0.25, z1), (x1 + 0.08, cy + 0.25, z1), (x1 - 0.08, cy + 0.25, z1)],
                [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    h.prism("White", h.ngon(16, 3.6, cx, cy), zc - 1.2, zc + 1.2)
    # A-frame supports to the ground and hub
    for sy in (-1, 1):
        for dx in (-15, 15):
            h.prism("White", h.ngon(6, 0.65, cx + dx, cy + sy * 7.5), 0, zc)
        h.solid("White", [(cx - 15, cy + sy * 7.5 - 0.5, 10), (cx + 15, cy + sy * 7.5 - 0.5, 10), (cx + 15, cy + sy * 7.5 + 0.5, 10), (cx - 15, cy + sy * 7.5 + 0.5, 10),
                          (cx - 1, cy + sy * 2 - 0.5, zc), (cx + 1, cy + sy * 2 - 0.5, zc), (cx + 1, cy + sy * 2 + 0.5, zc), (cx - 1, cy + sy * 2 + 0.5, zc)],
                [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    h.prism("Pave", h.ngon(24, 15, cx, cy), 0, 0.4)


def column(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    H = 52.0 if s.get("id") == 2118740 else 62.0
    if s.get("id") == 2158400:  # The Monument: Doric column with a flaming urn
        h.prism("Stone", h.ngon(3, 3.2, cx, cy), 0, 1.2)
        h.prism("Stone", h.ngon(8, 3.0, cx, cy), 1.2, 4.5)
        h.turned("Stone", cx, cy, [(2.3, 4.5), (2.0, 8.0), (1.75, H - 7), (1.9, H - 5.8), (2.5, H - 4.6)], 16)
        h.prism("Gold", h.ngon(8, 1.9, cx, cy), H - 4.6, H - 3.8)
        h.turned("Gold", cx, cy, [(1.2, H - 3.8), (1.8, H - 2.5), (1.0, H - 1.0), (0.2, H)], 8)
        return
    # Nelson's Column: square pedestal, four lions, fluted stone column and Nelson statue
    h.prism("Stone", h.ngon(4, 4.2, cx, cy, 0.785), 0, 2.0)
    h.prism("Stone", h.ngon(4, 3.2, cx, cy, 0.785), 2.0, 8.0)
    h.prism("Stone", h.ngon(4, 3.7, cx, cy, 0.785), 8.0, 9.0)
    h.turned("Stone", cx, cy, [(2.35, 9.0), (2.1, 12.0), (1.85, H - 8.0), (2.15, H - 6.2), (2.8, H - 5.4)], 16)
    h.prism("Stone", h.ngon(4, 3.0, cx, cy, 0.785), H - 5.4, H - 4.3)
    # Nelson: dark torso, pale head, hat
    h.prism("Dark", h.ngon(6, 0.75, cx, cy), H - 4.3, H - 2.6)
    h.prism("Trim", h.ngon(6, 0.42, cx, cy), H - 2.6, H - 1.9)
    h.prism("Dark", h.ngon(4, 0.55, cx, cy, 0.785), H - 1.9, H - 1.45)
    for sx in (-1, 1):
        for sy in (-1, 1):
            h.box("Bronze" if "Bronze" in h.names else "Dark", cx + sx * 4.6 - 1.1, cx + sx * 4.6 + 1.1, cy + sy * 4.6 - 0.55, cy + sy * 4.6 + 0.55, 0, 1.0)


def globe(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    R = max(10.5, min(15.0, min(long, wide) * 0.42))
    h.prism("Plinth", h.ngon(16, R + 1.6, cx, cy), 0, 0.6)
    h.prism("Wall", h.ngon(16, R, cx, cy), 0.6, 10.5)
    for k in range(16):
        a = 2 * math.pi * k / 16
        x0, y0 = cx + R * math.cos(a), cy + R * math.sin(a)
        h.prism("WoodDk", h.ngon(6, 0.32, x0, y0), 0.6, 12.0)
    # open yard: dark ground
    h.prism("Dark", h.ngon(16, R - 1.1, cx, cy), 0.6, 0.68)
    # thatched ring roof, outer and inner slopes
    outer_ring = [(x, y, 12.0) for x, y in h.ngon(16, R + 2.8, cx, cy)]
    inner_ring = [(x, y, 12.0) for x, y in h.ngon(16, R - 2.6, cx, cy)]
    top_outer = [(x, y, 14.0) for x, y in h.ngon(16, R + 0.8, cx, cy)]
    top_inner = [(x, y, 14.0) for x, y in h.ngon(16, R - 1.7, cx, cy)]
    for a, b, col in ((outer_ring, top_outer, "Thatch"), (top_inner, inner_ring, "Thatch")):
        for i in range(16):
            j = (i + 1) % 16
            h.face(col, [a[i], a[j], b[j], b[i]], (cx - a[i][0], cy - a[i][1], 0.5))
    sign(h, max(outer(h, Polygon([(x, y) for x, y in h.ngon(16, R + 0.1, cx, cy)])), key=lambda w: w.len), 4.0, 3.0, 0.8, "GLOBE", wide=5.0)


def ship(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    # HMS Belfast: long grey cruiser hull, upper decks, two tripod masts, funnels and guns
    def hull_section(z, k, L=104.0, W=13.5):
        pts = [(-L * k / 2, -W * k * 0.28), (-L * k * 0.38, -W * k / 2), (L * k * 0.38, -W * k / 2),
               (L * k / 2, -W * k * 0.2), (L * k / 2, W * k * 0.2), (L * k * 0.38, W * k / 2),
               (-L * k * 0.38, W * k / 2), (-L * k / 2, W * k * 0.28)]
        return [(cx + u.x * x - u.y * y, cy + u.y * x + u.x * y, z) for x, y in pts]
    h.loft("Slate", hull_section(1.5, 0.92), hull_section(8.0, 1.0))
    h.loft("Slate", hull_section(8.0, 1.0), hull_section(11.0, 0.96))
    h.face("Slate", hull_section(11.0, 0.96), (0, 0, 1))
    # deck houses and funnels
    for t in (-14, 2, 18, 32):
        h.block("Metal", (cx + u.x * t, cy + u.y * t), u, 12.0, 8.0, 11.0, 17.0)
    for t in (-6, 10):
        h.block("Slate", (cx + u.x * t, cy + u.y * t), u, 5.0, 3.2, 17.0, 29.0)
        h.block("Dark", (cx + u.x * (t - 2.3), cy + u.y * (t - 2.3)), u, 0.5, 3.4, 17.0, 29.5)
    for t in (-22, 24):
        h.prism("White", h.ngon(6, 0.5, cx + u.x * t, cy + u.y * t), 11.0, 43.0)
        h.box("Metal", cx + u.x * t - 0.7, cx + u.x * t + 0.7, cy + u.y * t - 0.7, cy + u.y * t + 0.7, 27.0, 28.0)
        for sgn in (-1, 1):
            h.block("White", (cx + u.x * (t + sgn * 0.6), cy + u.y * (t + sgn * 0.6)), u, 14.0, 4.0, 31.0, 31.4)
    for t in (-36, 36):
        h.block("Dark", (cx + u.x * t, cy + u.y * t), u, 3.2, 3.0, 11.0, 14.0)
        h.prism("Slate", h.ngon(6, 0.28, cx + u.x * (t + 1.6), cy + u.y * (t + 1.6)), 14.0, 16.0)
    # bow and stern guns
    for t in (-44, 40):
        for sgn in (-1, 1):
            h.block("Slate", (cx + u.x * t, cy + u.y * (t + sgn * 3.0)), u, 4.0, 1.4, 12.0, 13.5)


# ============================================================ Custom buildings
def tate_modern(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 19.0
    h.shell("Brick", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("BrickDk", w, 0, w.len, 0, 1.3, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.5, e, 0.2)
        n = max(1, int(w.len / 8.0))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            h.pane("GlassDk", w, ss - 2.2, ss + 2.2, 3.0, 9.5, 0.14)
    h.loft("GlassBlue", [(x, y, e) for x, y in p.exterior.coords[:-1]], [(c.x + (x - c.x) * 0.18, c.y + (y - c.y) * 0.18, e + 4.5) for x, y in p.exterior.coords[:-1]])
    # central brick chimney tower (Tate Modern's tall switch house chimney)
    cx, cy = c.x + u.x * long * 0.14, c.y + u.y * long * 0.14
    t = [(cx - 5.5, cy - 5.5), (cx + 5.5, cy - 5.5), (cx + 5.5, cy + 5.5), (cx - 5.5, cy + 5.5)]
    h.prism("Brick", t, 0, 62)
    h.prism("BrickDk", t, 62, 65.5)
    h.prism("GlassBlue", [(cx - 4.5, cy - 4.5), (cx + 4.5, cy - 4.5), (cx + 4.5, cy + 4.5), (cx - 4.5, cy + 4.5)], 40, 61)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, e - 2.5, 1.15, "TATE MODERN", wide=15)


def british_museum(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 15.5
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(2.0, 4.4), (5.6, 7.6), (8.6, 10.6), (11.4, 13.2)], step=3.8, half=0.62, trim="Trim")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.4, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.9, e, 0.28)
    flat_roof(h, p, e, rim=0.7, material="Roof")
    cx, cy = c.x, c.y
    # Great Court glass dome in the middle of the quadrangle
    h.prism("GlassBlue", h.ngon(20, 16, cx, cy), e - 0.2, e + 2.0)
    h.turned("Frame", cx, cy, [(16.0, e + 2.0), (14.0, e + 6.5), (9.5, e + 10.0), (4.5, e + 11.8), (0.8, e + 12.4)], 20)
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    # Greek Revival colonnade and pediment on the south front (longest wall)
    h.pane("Trim", w, sc - 17, sc + 17, 14.6, 15.5, 0.55)
    for k in range(16):
        xx = sc - 16 + k * 32 / 15
        h.pane("Trim", w, xx - 0.36, xx + 0.36, 1.5, 14.6, 0.55)
        h.pane("StoneDk", w, xx - 0.48, xx + 0.48, 14.2, 14.6, 0.6)
    h.shape("Stone", w, [(sc - 17.5, 15.5), (sc + 17.5, 15.5), (sc, 20.2)], 0.5)
    sign(h, w, sc, 10.6, 1.2, "BRITISH MUSEUM", wide=15)


def station_gothic(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 25.0
    h.shell("Brick", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Stone", w, 0, w.len, 0, 2.2, 0.14)
        h.pane("Trim", w, 0, w.len, e - 1.2, e, 0.28)
        n = max(2, int(w.len / 4.6))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            for zz in (4.2, 10.8, 17.2):
                gothic_window(h, w, ss, 0.65, zz, zz + 4.4, trim="Stone", glass="Glass")
        for zz in (8.5, 15.0, 21.5):
            h.pane("Stone", w, 0, w.len, zz, zz + 0.28, 0.12)
    h.roof("Slate", p, e, slope=0.85, eaves=0.45, most=6.0)
    # St Pancras clock tower at the front (right end)
    tx, ty = p.bounds[2] - 8, c.y + wide * 0.12
    t = [(tx - 4.8, ty - 4.8), (tx + 4.8, ty - 4.8), (tx + 4.8, ty + 4.8), (tx - 4.8, ty + 4.8)]
    h.prism("Brick", t, 0, 48)
    h.prism("Stone", t, 48, 50.2)
    h.cone("Lead", [(tx - 4.4, ty - 4.4, 50.2), (tx + 4.4, ty - 4.4, 50.2), (tx + 4.4, ty + 4.4, 50.2), (tx - 4.4, ty + 4.4, 50.2)], (tx, ty, 57))
    for w in h.walls(Polygon(t)):
        pts = [(w.len / 2 + 2.4 * math.cos(2 * math.pi * i / 16), 44.0 + 2.4 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
        h.shape("Board", w, pts, 0.2)
        h.pane("Dark", w, w.len / 2 - 0.08, w.len / 2 + 0.08, 44.0, 45.8, 0.24)
    # great arched train shed behind the hotel
    cx, cy = c.x, c.y - wide * 0.1
    R = max(13.0, min(22.0, wide * 0.32))
    L = long * 0.72
    start = (cx - u.x * L / 2, cy - u.y * L / 2)
    for k in range(5):
        t0 = k / 5
        ring = []
        for i in range(9):
            a = math.pi * i / 8
            px, py = start[0] + u.x * L * t0 - u.y * R * math.cos(a), start[1] + u.y * L * t0 + u.x * R * math.cos(a)
            ring.append((px, py, 16 + R * math.sin(a)))
        # ribs and glass
        if k < 4:
            t1 = (k + 1) / 5
            for i in range(8):
                a0, a1 = math.pi * i / 8, math.pi * (i + 1) / 8
                q0 = (start[0] + u.x * L * t0 - u.y * R * math.cos(a0), start[1] + u.y * L * t0 + u.x * R * math.cos(a0), 16 + R * math.sin(a0))
                q1 = (start[0] + u.x * L * t0 - u.y * R * math.cos(a1), start[1] + u.y * L * t0 + u.x * R * math.cos(a1), 16 + R * math.sin(a1))
                q2 = (start[0] + u.x * L * t1 - u.y * R * math.cos(a1), start[1] + u.y * L * t1 + u.x * R * math.cos(a1), 16 + R * math.sin(a1))
                q3 = (start[0] + u.x * L * t1 - u.y * R * math.cos(a0), start[1] + u.y * L * t1 + u.x * R * math.cos(a0), 16 + R * math.sin(a0))
                h.face("GlassBlue", [q0, q1, q2, q3], (0, 0, 1))
        if k in (0, 2, 4):
            for i in range(8):
                q0 = (start[0] + u.x * L * t0 - u.y * R * math.cos(math.pi * i / 8), start[1] + u.y * L * t0 + u.x * R * math.cos(math.pi * i / 8), 16 + R * math.sin(math.pi * i / 8))
                q1 = (start[0] + u.x * L * t0 - u.y * R * math.cos(math.pi * (i + 1) / 8), start[1] + u.y * L * t0 + u.x * R * math.cos(math.pi * (i + 1) / 8), 16 + R * math.sin(math.pi * (i + 1) / 8))
                h.solid("Iron", [q0, q1, (q1[0], q1[1], q1[2] - 0.4), (q0[0], q0[1], q0[2] - 0.4)], [(0, 1, 2, 3)])
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, 18.0, 1.35, "ST PANCRAS INTERNATIONAL", wide=min(w.len - 4, 28))


def station(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 11.0
    h.shell("Wall", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(1.8, 4.4), (5.8, 8.6)], step=4.0, half=0.72, trim="Trim")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.2, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.65, e, 0.25)
    flat_roof(h, p, e, rim=0.7, material="Slate")
    # arched glass train shed along the long axis
    cx, cy = c.x, c.y
    L = long * 0.66
    R = max(9.0, min(16.0, wide * 0.3))
    x0, y0 = cx - u.x * L / 2, cy - u.y * L / 2
    for k in range(4):
        t0, t1 = k / 4, (k + 1) / 4
        for i in range(8):
            a0, a1 = math.pi * i / 8, math.pi * (i + 1) / 8
            q0 = (x0 + u.x * L * t0 - u.y * R * math.cos(a0), y0 + u.y * L * t0 + u.x * R * math.cos(a0), e + 1 + R * math.sin(a0))
            q1 = (x0 + u.x * L * t0 - u.y * R * math.cos(a1), y0 + u.y * L * t0 + u.x * R * math.cos(a1), e + 1 + R * math.sin(a1))
            q2 = (x0 + u.x * L * t1 - u.y * R * math.cos(a1), y0 + u.y * L * t1 + u.x * R * math.cos(a1), e + 1 + R * math.sin(a1))
            q3 = (x0 + u.x * L * t1 - u.y * R * math.cos(a0), y0 + u.y * L * t1 + u.x * R * math.cos(a0), e + 1 + R * math.sin(a0))
            h.face("GlassBlue", [q0, q1, q2, q3], (0, 0, 1))
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    h.pane("Trim", w, sc - 4.5, sc + 4.5, 0.1, 4.8, 0.35)
    h.pane("GlassBlue", w, sc - 4.0, sc + 4.0, 0.4, 4.3, 0.39)
    h.pane("Frame", w, sc - 0.07, sc + 0.07, 0.4, 4.3, 0.42)
    h.pane("DarkBlue", w, sc - 4.8, sc + 4.8, 5.2, 6.6, 0.32)
    nm = SPECS_BY_NAME.get(s.get("id"), "STATION")
    if w.len > len(nm) * 0.5 + 10:
        h.text(w, sc, 5.35, 0.95, nm, "White", 0.36, most=9.2)


def store(h, s, name, style="stone"):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = max(9.5, min(28.0, s["h"])) if s["h"] > 9 else 12.0
    wall, trim, acc = ("Terracotta", "Cream", "Green") if style == "harrods" else (
        ("Wall", "Trim", "Gold") if style == "selfridges" else (("Brick", "Stone", "Trim") if style == "brick" else ("Wall", "Trim", "StoneDk")))
    h.shell(wall, p, 0, e)
    walls = outer(h, p)
    floors = [(z, z + 2.4) for z in (2.4, 5.2, 8.0, 10.8, 13.6, 16.4, 19.2, 22.0) if z + 2.4 < e - 0.5]
    banded_windows(h, walls, floors, step=3.2, half=0.66, trim=trim, glass="Glass")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.3, 0.14)
        h.pane(acc, w, 0, w.len, e - 0.9, e, 0.26)
        # ground-floor shop windows and awnings
        n = max(2, int(w.len / 4.5))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            h.pane("Frame", w, ss - 1.5, ss + 1.5, 1.3, 4.5, 0.15)
            h.pane("ShopCool", w, ss - 1.3, ss + 1.3, 1.5, 4.3, 0.18)
            if style == "harrods":
                h.pane("Green", w, ss - 1.8, ss + 1.8, 4.6, 5.1, 0.42)
    flat_roof(h, p, e, rim=0.8, material="Roof")
    plant(h, p, e, s["id"] % 97, vents=4, lights=0, solar=1)
    if style in ("harrods", "selfridges"):
        cx, cy = c.x, c.y
        # corner turrets and a small central dome
        for bx in (p.bounds[0] + 4, p.bounds[2] - 4):
            for by in (p.bounds[1] + 4, p.bounds[3] - 4):
                h.prism(wall, h.ngon(8, 2.6, bx, by), e, e + 4.0)
                h.prism(acc, h.ngon(8, 2.8, bx, by), e + 3.8, e + 4.4)
                cone2(h, "Copper" if style == "harrods" else "Lead", h.ngon(8, 2.9, bx, by), (bx, by, e + 8.2), e + 4.4)
        h.turned("Copper" if style == "harrods" else "Lead", cx, cy, [(7.0, e), (6.2, e + 3.0), (4.0, e + 5.8), (1.5, e + 7.2)], 16)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, e - 2.7, 1.15, name, mat="Board" if style != "selfridges" else "DarkBlue", letters="Green" if style == "harrods" else "Gold" if style == "selfridges" else "DarkBlue", wide=min(w.len - 4, max(7.0, len(name) * 0.85)))


def mall(h, s, name):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 12.0
    h.shell("Wall", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.0, 0.12)
        h.pane("GlassBlue", w, 0.5, w.len - 0.5, 1.2, 4.2, 0.12)
        h.pane("Frame", w, 0, w.len, 4.2, 4.5, 0.16)
        h.pane("Board", w, 0, w.len, e - 1.8, e, 0.16)
        n = max(2, int(w.len / 4.4))
        for i in range(1, n):
            ss = w.len * i / n
            h.pane("Frame", w, ss - 0.1, ss + 0.1, 1.2, 4.2, 0.18)
        for i in range(max(2, int(w.len / 6.2))):
            ss = w.len * (i + 0.5) / max(2, int(w.len / 6.2))
            h.pane("Frame", w, ss - 0.05, ss + 0.05, 4.5, e - 1.8, 0.12)
    flat_roof(h, p, e, rim=0.8)
    plant(h, p, e, s["id"] % 97, vents=6, lights=0, solar=2)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, e - 1.6, 1.0, name, mat="SignRed", letters="White", wide=min(w.len - 5, 14))


def british_library(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 15.0
    h.shell("Brick", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(1.8, 4.0), (5.4, 7.6), (8.8, 11.0)], step=4.5, half=0.75, trim="Stone", frame="Stone", glass="Glass")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.2, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.7, e, 0.24)
    flat_roof(h, p, e, rim=0.7, material="Stone")
    # white wave roof over the reading room
    cx, cy = c.x, c.y
    R = max(22.0, min(long, wide) * 0.32)
    h.loft("White", [(x, y, e + 0.5) for x, y in h.ngon(16, R, cx, cy)], [(x, y, e + 3.2) for x, y in h.ngon(16, R * 0.96, cx, cy)])
    h.prism("White", h.ngon(16, R * 0.85, cx, cy), e + 3.0, e + 4.2)
    h.prism("Brick", h.ngon(8, R * 0.28, cx, cy), e + 4.0, e + 8.5)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, e - 2.4, 1.0, "BRITISH LIBRARY", wide=14)


def classical_big(h, s, name, dome=False):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 17.0 if name != "COUNTY HALL" else 24.0
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    floors = [(2.0, 4.4), (5.8, 8.0), (9.4, 11.6), (13.0, 15.2), (16.8, 19.0), (20.4, 22.2)]
    banded_windows(h, walls, [f for f in floors if f[1] < e - 0.8], step=4.0, half=0.64, trim="Trim")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.4, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.9, e, 0.28)
        n = max(2, int(w.len / 5.0))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("Stone", w, max(0, ss - 0.25), min(w.len, ss + 0.25), 1.4, e - 0.9, 0.24)
    if dome:
        flat_roof(h, p, e, rim=0.7, material="Slate")
    else:
        flat_roof(h, p, e, rim=0.8, material="Slate")
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    # central portico
    h.pane("Trim", w, sc - 7, sc + 7, 12.0, 12.8, 0.55)
    for k in range(8):
        xx = sc - 6.2 + k * 12.4 / 7
        h.pane("Trim", w, xx - 0.34, xx + 0.34, 1.4, 12.0, 0.55)
        h.pane("StoneDk", w, xx - 0.46, xx + 0.46, 11.6, 12.0, 0.6)
    h.shape("Stone", w, [(sc - 7.4, 12.8), (sc + 7.4, 12.8), (sc, 16.4)], 0.5)
    h.pane("DarkBlue", w, sc - 5.0, sc + 5.0, e - 2.5, e - 1.4, 0.25)
    if w.len > len(name) * 0.48 + 11:
        h.text(w, sc, e - 2.35, 0.9, name, "White", 0.31, most=9.5)
    if dome:
        cx, cy = c.x, c.y
        h.prism("Stone", h.ngon(16, 9.0, cx, cy), e, e + 5.0)
        h.turned("Lead", cx, cy, [(8.5, e + 5.0), (7.6, e + 8.0), (5.4, e + 10.5), (2.2, e + 12.2)], 16)


def portico(h, s, name):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 15.0 if name != "NATIONAL GALLERY" else 17.5
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(2.0, 4.6), (6.0, 8.6), (9.8, 12.2), (13.0, 15.0)], step=4.2, half=0.68, trim="Trim")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.4, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.9, e, 0.28)
    flat_roof(h, p, e, rim=0.7, material="Slate")
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    h.pane("Trim", w, sc - 8.5, sc + 8.5, 12.6, 13.5, 0.62)
    for k in range(9):
        xx = sc - 7.7 + k * 15.4 / 8
        h.pane("Trim", w, xx - 0.38, xx + 0.38, 1.4, 12.6, 0.62)
        h.pane("StoneDk", w, xx - 0.5, xx + 0.5, 12.1, 12.6, 0.68)
    h.shape("Stone", w, [(sc - 8.9, 13.5), (sc + 8.9, 13.5), (sc, 17.4)], 0.55)
    h.pane("DarkBlue", w, sc - 5.5, sc + 5.5, e - 2.2, e - 1.25, 0.25)
    if w.len > len(name) * 0.48 + 11:
        h.text(w, sc, e - 2.05, 0.85, name, "White", 0.31, most=10.2)
    if name == "NATIONAL GALLERY":
        cx, cy = c.x, c.y
        h.turned("Lead", cx, cy, [(6.2, e), (5.6, e + 3.0), (3.4, e + 5.2), (1.0, e + 6.5)], 16)


def gothic_hall(h, s, name, height=None):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = max(10.0, min(22.0, (height or 17.0) - 2.0))
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    gothic_rows(h, walls, [(1.8, 5.0), (6.2, 9.6), (10.6, 13.6)], step=4.2, half=0.68, trim="Stone")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.2, 0.12)
        h.pane("Trim", w, 0, w.len, e - 0.5, e, 0.24)
        n = max(2, int(w.len / 5.0))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("StoneDk", w, max(0, ss - 0.2), min(w.len, ss + 0.2), 1.2, e, 0.28)
            if i % 2 == 0 and 0.5 < ss < w.len - 0.5:
                h.pane("Stone", w, ss - 0.15, ss + 0.15, e, e + 2.4, 0.26)
    h.roof("Slate", p, e, slope=0.8, eaves=0.45, most=5.0)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, 2.0, 1.0, name, mat="Stone", letters="DarkBlue", wide=min(w.len - 4, max(7.0, len(name) * 0.72)))


def museum_classical(h, s, name):
    portico(h, s, name)


def museum_romanesque(h, s, name):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 21.0
    h.shell("Terracotta", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Stone", w, 0, w.len, 0, 1.3, 0.12)
        h.pane("Stone", w, 0, w.len, e - 0.8, e, 0.24)
        n = max(2, int(w.len / 5.0))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            for zz in (3.0, 9.2, 14.8):
                h.shape("Stone", w, [(ss - 1.2, zz), (ss + 1.2, zz), *h.arc(ss, 1.2, zz + 1.4, 2.2, "round")], 0.14)
                h.shape("GlassDk", w, [(ss - 0.9, zz + 0.2), (ss + 0.9, zz + 0.2), *h.arc(ss, 0.9, zz + 1.4, 1.8, "round")], 0.17)
    h.roof("Slate", p, e, slope=0.7, eaves=0.45, most=5.5)
    # two towers on the front and a central gable
    for tx in (p.bounds[0] + 9, p.bounds[2] - 9):
        ty = c.y
        t = [(tx - 4.5, ty - 4.5), (tx + 4.5, ty - 4.5), (tx + 4.5, ty + 4.5), (tx - 4.5, ty + 4.5)]
        h.prism("Terracotta", t, 0, e + 12)
        h.prism("Stone", t, e + 11.4, e + 12.4)
        cone2(h, "Slate", h.ngon(4, 4.8, tx, ty, 0.785), (tx, ty, e + 19.5), e + 12.4)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, 11.0, 1.25, name, mat="Stone", letters="DarkBlue", wide=min(w.len - 5, 17))


def albert_hall(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    R = max(21.0, min(long, wide) * 0.42)
    e = 21.3
    h.prism("Brick", h.ngon(24, R + 4.0, cx, cy), 0, 4.5)
    h.prism("Terracotta", h.ngon(24, R, cx, cy), 4.5, e)
    walls = h.walls(Polygon(h.ngon(24, R, cx, cy)))
    for w in walls:
        if w.len < 2.0:
            continue
        n = max(1, int(w.len / 3.4))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            for zz in (6.0, 11.0, 16.0):
                h.shape("Stone", w, [(ss - 0.85, zz), (ss + 0.85, zz), *h.arc(ss, 0.85, zz + 1.0, 1.8, "round")], 0.16)
                h.shape("GlassDk", w, [(ss - 0.62, zz + 0.2), (ss + 0.62, zz + 0.2), *h.arc(ss, 0.62, zz + 1.0, 1.4, "round")], 0.19)
    h.prism("Terracotta", h.ngon(24, R + 1.0, cx, cy), e - 0.7, e + 0.4)
    # glazed barrel/dome roof with a copper-rimmed crown and the Albert Memorial-like finial
    h.turned("GlassBlue", cx, cy, [(R * 0.95, e + 0.4), (R * 0.76, e + 5.5), (R * 0.45, e + 9.0), (R * 0.18, e + 11.0)], 24)
    h.prism("Copper", h.ngon(20, R * 0.22 + 1.0, cx, cy), e + 10.8, e + 11.8)
    h.turned("Copper", cx, cy, [(3.0, e + 11.8), (2.2, e + 14.0), (0.7, e + 16.0), (0.2, e + 17.5)], 12)
    h.prism("Gold", h.ngon(12, 0.5, cx, cy), e + 17.4, e + 19.6)
    sign(h, walls[0], walls[0].len / 2, 1.5, 1.25, "ROYAL ALBERT HALL", mat="Stone", letters="DarkBlue", wide=min(walls[0].len - 3, 16))


def battersea(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 24.0
    h.shell("BrickDk", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(3.0, 6.2), (8.5, 11.8), (14.0, 17.2), (19.4, 22.0)], step=5.0, half=0.85, trim="Stone", frame="Stone", glass="GlassDk")
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.6, 0.14)
        h.pane("Stone", w, 0, w.len, e - 1.0, e, 0.3)
    flat_roof(h, p, e, rim=1.0, material="Slate")
    # four white chimneys at the corners
    bx0, by0, bx1, by1 = p.bounds
    for bx in (bx0 + 8, bx1 - 8):
        for by in (by0 + 8, by1 - 8):
            h.turned("White", bx, by, [(3.6, 0), (3.6, 44.0), (4.4, 45.0), (4.4, 49.0), (3.7, 49.8), (3.7, 52.0)], 12)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, e - 2.4, 1.15, "BATTERSEA POWER STATION", mat="Board", letters="DarkBlue", wide=min(w.len - 6, 24))


def lloyds(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 52.0
    h.shell("GlassBlue", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("GlassDk", w, 0, w.len, 0, 6.0, 0.14)
        n = max(2, int(w.len / 3.4))
        for i in range(1, n):
            ss = w.len * i / n
            h.pane("Metal", w, ss - 0.22, ss + 0.22, 0, e, 0.15)
        for zz in range(8, int(e), 7):
            h.pane("Frame", w, 0, w.len, zz, zz + 0.28, 0.18)
    flat_roof(h, p, e, rim=0.9, material="Metal")
    cx, cy = c.x, c.y
    # external silver service towers and ducts on the sides
    for k in range(4):
        a = u * (long * (k / 3 - 0.5) * 0.7) + Vector((-u.y, u.x)) * (wide * 0.52)
        tx, ty = cx + a.x, cy + a.y
        h.prism("Metal", h.ngon(8, 2.6, tx, ty), 0, e + 5.0)
        h.prism("Vent", h.ngon(8, 2.0, tx, ty), e + 5.0, e + 7.0)
        h.prism("Metal", h.ngon(6, 0.9, tx, ty), 8, e + 3.0)
    h.prism("Metal", h.ngon(10, 5.8, cx, cy), e, e + 22.0)
    h.prism("GlassBlue", h.ngon(10, 4.6, cx, cy), e + 2, e + 21.0)
    sign(h, walls[0], walls[0].len / 2, 6.8, 1.6, "LLOYDS", mat="Metal", letters="DarkBlue", wide=10)


def bank(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 20.0
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.8, 0.15)
        # windowless garden-wall look: pilasters and niches, with a few small high windows
        n = max(2, int(w.len / 4.5))
        for i in range(n + 1):
            ss = w.len * i / n
            h.pane("Trim", w, max(0, ss - 0.32), min(w.len, ss + 0.32), 1.8, e - 1.0, 0.32)
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            h.pane("StoneDk", w, ss - 1.1, ss + 1.1, 5.0, 9.8, 0.1)
            h.pane("Trim", w, ss - 1.35, ss + 1.35, 9.8, 10.2, 0.18)
            h.pane("Frame", w, ss - 0.8, ss + 0.8, 14.0, 16.6, 0.1)
            h.pane("GlassDk", w, ss - 0.68, ss + 0.68, 14.1, 16.5, 0.13)
        h.pane("Trim", w, 0, w.len, e - 1.2, e, 0.34)
    flat_roof(h, p, e, rim=0.8, material="Lead")
    sign(h, max(walls, key=lambda q: q.len), max(walls, key=lambda q: q.len).len / 2, e - 2.8, 1.05, "BANK OF ENGLAND", wide=15)


def city_hall(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    e = 25.0
    # inclined glass oval (the former City Hall by Tower Bridge)
    R = max(13.0, min(long, wide) * 0.38)
    for i in range(10):
        z0, z1 = i * e / 10, (i + 1) * e / 10
        offx = (i / 10) * R * 0.55
        rr = R * (1 - 0.28 * (i / 10) ** 2)
        h.prism("GlassBlue" if i % 2 else "Glass", h.ngon(20, rr, cx + offx, cy), z0, z1)
    for zz in range(3, int(e), 3):
        offx = (zz / e) * R * 0.55
        rr = R * (1 - 0.28 * (zz / e) ** 2) + 0.25
        h.prism("Frame", h.ngon(20, rr, cx + offx, cy), zz, zz + 0.22)
    h.prism("Roof", h.ngon(20, R * 0.7, cx + R * 0.5, cy), e, e + 0.7)
    h.prism("GlassBlue", h.ngon(20, R * 0.55, cx + R * 0.5, cy), e + 0.7, e + 2.2)


def spire_church(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 15.0
    h.shell("Stone", p, 0, e)
    walls = outer(h, p)
    banded_windows(h, walls, [(2.0, 5.2), (6.4, 9.4), (10.2, 12.6)], step=4.0, half=0.66, trim="Trim")
    for w in walls:
        if w.len > 1.5:
            h.pane("Plinth", w, 0, w.len, 0, 1.2, 0.12)
            h.pane("Trim", w, 0, w.len, e - 0.5, e, 0.22)
    flat_roof(h, p, e, rim=0.6, material="Slate")
    cx, cy = c.x, c.y
    tw = [(cx - 3.2, cy - 3.2), (cx + 3.2, cy - 3.2), (cx + 3.2, cy + 3.2), (cx - 3.2, cy + 3.2)]
    h.prism("Stone", tw, 0, 44)
    h.prism("Trim", tw, 43.2, 44.2)
    for w in h.walls(Polygon(tw)):
        for k in (-1.3, 1.3):
            gothic_window(h, w, w.len / 2 + k, 0.65, 25, 36, trim="StoneDk")
    cone2(h, "Slate", h.ngon(8, 3.6, cx, cy), (cx, cy, 60), 44.2)
    h.box("Gold", cx - 0.12, cx + 0.12, cy - 0.12, cy + 0.12, 59, 63)


def round_church(h, s):
    p = plan(s)
    c, u, long, wide = axes(p)
    cx, cy = c.x, c.y
    R = max(8.0, min(long, wide) * 0.28)
    h.prism("Stone", h.ngon(16, R, cx - u.x * long * 0.15, cy - u.y * long * 0.15), 0, 12.0)
    h.prism("Trim", h.ngon(16, R + 0.5, cx - u.x * long * 0.15, cy - u.y * long * 0.15), 11.4, 12.4)
    h.turned("Lead", cx - u.x * long * 0.15, cy - u.y * long * 0.15, [(R * 0.9, 12.4), (R * 0.75, 15.5), (R * 0.4, 18.0), (1.0, 19.2)], 16)
    # chancel to the east
    h.shell("Stone", Polygon([(cx + u.x * 6 - u.y * 5, cy + u.y * 6 + u.x * 5), (cx + u.x * 24 - u.y * 5, cy + u.y * 24 + u.x * 5),
                              (cx + u.x * 24 + u.y * 5, cy + u.y * 24 - u.x * 5), (cx + u.x * 6 + u.y * 5, cy + u.y * 6 - u.x * 5)]), 0, 10.0)
    h.roof("Lead", Polygon([(cx + u.x * 6 - u.y * 5, cy + u.y * 6 + u.x * 5), (cx + u.x * 24 - u.y * 5, cy + u.y * 24 + u.x * 5),
                            (cx + u.x * 24 + u.y * 5, cy + u.y * 24 - u.x * 5), (cx + u.x * 6 + u.y * 5, cy + u.y * 6 - u.x * 5)]), 10.0, slope=0.6, eaves=0.35)


def modern_hall(h, s, name):
    p = plan(s)
    c, u, long, wide = axes(p)
    e = 19.0 if "FESTIVAL" in name else 21.0
    h.shell("Wall", p, 0, e)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.4, 0.12)
        h.pane("GlassBlue", w, 0.6, w.len - 0.6, 1.6, 5.4, 0.12)
        h.pane("Trim", w, 0, w.len, 5.4, 5.9, 0.18)
        for zz in (8.2, 11.6, 15.0, 18.4):
            if zz + 2.0 < e:
                h.pane("Glass", w, 0.6, w.len - 0.6, zz, zz + 2.0, 0.10)
                h.pane("Trim", w, 0, w.len, zz + 2.0, zz + 2.45, 0.16)
        for i in range(1, max(2, round(w.len / 4.2))):
            ss = w.len * i / max(2, round(w.len / 4.2))
            h.pane("Wall", w, ss - 0.24, ss + 0.24, 5.9, e - 0.6, 0.14)
        h.pane("Trim", w, 0, w.len, e - 0.6, e, 0.22)
    flat_roof(h, p, e, rim=0.8, material="Roof")
    plant(h, p, e, s["id"] % 97, vents=3, lights=0, solar=0)
    w = max(walls, key=lambda q: q.len)
    sign(h, w, w.len / 2, e - 2.4, 1.1, name, mat="Board", letters="DarkBlue", wide=min(w.len - 4, max(8.0, len(name) * 0.72)))


def station_generic(h, s, name):
    station(h, s)


def build_one(pid, spec):
    s = plot_shape(spec["plot"])
    s["id"] = spec["plot"]
    SPECS_BY_NAME[spec["plot"]] = spec.get("name", "")
    kind = spec["kind"]
    if kind.startswith("bridge_"):
        raise ValueError("bridges are drawn by bridges.py")
    if kind == "skygarden":
        raise ValueError("Sky Garden is drawn by skygarden.py")
    if kind.startswith("cw_"):
        raise ValueError("Canary Wharf is drawn by canarywharf.py")
    if spec["plot"] in (2126346, 2134123, 2151768, 2126479):
        raise ValueError("the great playhouses are drawn by great_theatres.py")
    p = plan(s)
    h = base()
    if kind == "bigben":
        bigben(h, s)
    elif kind == "parliament":
        parliament(h, s)
    elif kind == "abbey":
        abbey(h, s)
    elif kind == "palace":
        palace(h, s)
    elif kind == "cathedral":
        cathedral(h, s)
    elif kind == "white_tower":
        white_tower(h, s)
    elif kind == "shard":
        shard(h, s)
    elif kind == "gherkin":
        gherkin(h, s)
    elif kind == "leadenhall":
        leadenhall(h, s)
    elif kind == "glass_tower":
        glass_tower(h, s, spec.get("height", 180))
    elif kind == "st_pauls":
        st_pauls(h, s)
    elif kind == "eye":
        eye(h, s)
    elif kind == "column":
        column(h, s)
    elif kind == "globe":
        globe(h, s)
    elif kind == "ship":
        ship(h, s)
    elif kind == "tate_modern":
        tate_modern(h, s)
    elif kind == "british_museum":
        british_museum(h, s)
    elif kind == "modern_hall":
        modern_hall(h, s, spec.get("name", "HALL"))
    elif kind == "station_gothic":
        station_gothic(h, s)
    elif kind == "station":
        station_generic(h, s, spec.get("name", "STATION"))
    elif kind == "store":
        store(h, s, spec.get("name", "STORE"), spec.get("style", "stone"))
    elif kind == "mall":
        mall(h, s, spec.get("name", "MALL"))
    elif kind == "british_library":
        british_library(h, s)
    elif kind == "classical_big":
        classical_big(h, s, spec.get("name", "BUILDING"))
    elif kind == "portico":
        portico(h, s, spec.get("name", "BUILDING"))
    elif kind == "gothic_hall":
        gothic_hall(h, s, spec.get("name", "BUILDING"), spec.get("height"))
    elif kind == "museum_classical":
        museum_classical(h, s, spec.get("name", "MUSEUM"))
    elif kind == "museum_romanesque":
        museum_romanesque(h, s, spec.get("name", "MUSEUM"))
    elif kind == "albert_hall":
        albert_hall(h, s)
    elif kind == "battersea":
        battersea(h, s)
    elif kind == "lloyds":
        lloyds(h, s)
    elif kind == "bank":
        bank(h, s)
    elif kind == "city_hall":
        city_hall(h, s)
    elif kind == "spire_church":
        spire_church(h, s)
    elif kind == "round_church":
        round_church(h, s)
    else:
        raise KeyError(kind)
    return h, s["c"]


SPECS_BY_NAME = {}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for lid, spec in SPECS.items():
        if ONLY and lid not in ONLY:
            continue
        if spec["kind"].startswith("bridge_") or spec["kind"] == "skygarden" or spec["kind"].startswith("cw_"):
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", lid, spec["plot"], spec["kind"])
        try:
            h, c = build_one(lid, spec)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", lid)
            continue
        export(h, f"lo_{lid}", c, OUT, GLOW)


if __name__ == "__main__":
    main()
