"""Caffe 4U on Obchodná 42 (plot 1011146): a long, narrow Old Town wing whose ground floor on the
courtyard side is the Caffe 4U cafe and roastery, with an enterable cutaway interior.

The exterior is a cream three-storey house on the plot's real outline, with a terracotta hipped roof,
chimneys and dormers, a pale blue-grey cafe front with wood-framed windows and the glowing entrance on
the courtyard (+v) side, a small terrace with bistro tables, and the CAFFE 4U sign on the street end.
The interior (node Caffe4UInterior) is a 35 x 7.4 m room: tiled floor, dark back wall and grey damask
wallpaper, a long wooden bar with espresso machine, grinder, pastry case, shelves of cups and coffee
bags and chalk menu boards, an electric drum roaster with hopper, cooling tray and exhaust pipe, a grey
banquette with red cushions under a large black-framed mirror, grey shell chairs at round wooden
tables, globe pendant lamps and the glowing exit door. Sources and guesses: docs/build/caffe4u.md.

Compress with `gltf-transform meshopt` ONLY (not optimize), because the interior node and the
Enter/Exit material names must survive. Then run register.py.
Usage: blender --background --python tools/blender/bratislava/caffe4u.py -- <out folder>
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "interiors"), os.path.join(HERE, "..")]
from centres import plan  # noqa: E402
from int_core import M  # noqa: E402
from kit import House, axes, rgb  # noqa: E402
from mlynske import plot_shape  # noqa: E402

PID = 1011146
# The street-side pin of the cafe on Obchodná (from the cafe's own contact page): used only to tell
# the courtyard (+v) side and the street (-u) end from the other two.
STREET_PIN = (17.1112891, 48.1473931)
KX, KY = 74280, 110540

COLOURS = dict(
    Wall="e2d3b3", Wall2="c2cdcc", Trim="f2ebdb", Sill="d6c8ab", Wood="6c4027", WoodDk="412b1b", WoodLt="b38b60",
    Glass="425a66", GlassDk="263a44", GlassBlue="7e9eb0", Frame="f2ebdb", Shop="4f6b78", Dark="2a2623", Tile="b05a3e",
    TileDk="8a4734", Brick="965a43", Iron="3a3d40", SignDk="22262a", Board="f3efe4", Letters="fbf6e6", Navy="1f3346",
    Red="b5232c", Terra="c56a44", Green="4c7a4a", Pot="c9bfa9", RoofTrim="8f8a7c", Terrace="bd6d4d", RoofTop="9a4c37",
    EnterGlow="ffd070", EnterGlass="4ab0ff", ExitGlow="ffd070", ExitGlass="4ab0ff",
)
CAFE_GLOW = {
    "Glass": 0.05, "Shop": 0.2, "Letters": 0.35, "Board": 0.05,
    "EnterGlow": 1.0, "EnterGlass": 0.8, "ExitGlow": 1.0, "ExitGlass": 0.8,
}

GLOWS = {
    "EnterGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
    "ExitGlow": ((1.0, 0.78, 0.30), 0.5, 0, 1), "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0, 0.8),
}


def mats(**colours):
    """name="rrggbb" or ("rrggbb", glow) or ("rrggbb", glow, roughness, metal)"""
    out = {}
    for k, v in colours.items():
        c, glow, rough, metal = (*((v,) if isinstance(v, str) else v), 0, 0.85, 0)[:4] if isinstance(v, str) or len(v) < 3 else v
        out[k] = (*rgb(c, rough, metal), glow)
    return {**out, **GLOWS}


def frame(s):
    """Plot outline, its centroid, long axis u (ADR: pointing to the courtyard's far end), v to the
    left (the courtyard, +v), length, width and the Blender yaw of u."""
    p = plan(s)
    c, u, long, wide = axes(p)
    toward = Vector(((STREET_PIN[0] - s["c"][0]) * KX, (STREET_PIN[1] - s["c"][1]) * KY))
    if u.dot(toward) < 0:
        u = -u
    v = Vector((-u.y, u.x))
    return p, c, u, v, long, wide, math.degrees(math.atan2(u.y, u.x))


# ============================================================================== exterior
def upper_window(h, w, s, z0, z1, wide=1.25, glass="Glass"):
    a, b = s - wide / 2, s + wide / 2
    h.pane("Trim", w, a - 0.2, b + 0.2, z0 - 0.18, z1 + 0.18, 0.055)
    w.rect("Trim", a - 0.3, b + 0.3, z1 + 0.16, z1 + 0.32, 0, 0.2)
    h.pane("Frame", w, a, b, z0, z1, 0.10)
    mid, zt = (a + b) / 2, z0 + (z1 - z0) * 0.62
    for x0, x1 in ((a + 0.08, mid - 0.035), (mid + 0.035, b - 0.08)):
        h.pane(glass, w, x0, x1, z0 + 0.08, zt - 0.035, 0.12)
        h.pane(glass, w, x0, x1, zt + 0.035, z1 - 0.08, 0.12)
    w.rect("Sill", a - 0.28, b + 0.28, z0 - 0.28, z0 - 0.08, 0, 0.26)


def floor_windows(h, w, n, glass="Glass"):
    bay = w.len / n
    for i in range(n):
        upper_window(h, w, (i + 0.5) * bay, 4.55, 6.42, min(1.25, bay - 1.0), glass)
        upper_window(h, w, (i + 0.5) * bay, 7.72, 9.58, min(1.25, bay - 1.0), glass)


def cafe_front(h, w):
    """Ground floor on the courtyard side: pale blue-grey plaster, wood-framed windows, hanging sign,
    glowing entrance door, terrace furniture."""
    k = 6
    bay = w.len / k
    h.pane("Wall2", w, 0, w.len, 0.62, 4.02, 0.035)
    for i in range(k + 1):
        s = i * bay
        h.pane("Trim", w, max(0, s - 0.24), min(w.len, s + 0.24), 0.62, 4.02, 0.08)
    door_bay = 4
    for i in range(k):
        a, b = i * bay + 0.62, (i + 1) * bay - 0.62
        m = (a + b) / 2
        if i == door_bay:
            h.pane("EnterGlow", w, m - 0.92, m + 0.92, 0.08, 3.06, 0.10)
            h.pane("EnterGlass", w, m - 0.62, m + 0.62, 0.14, 2.93, 0.125)
            h.pane("EnterGlow", w, m - 0.045, m + 0.045, 0.14, 2.93, 0.14)
            h.pane("WoodDk", w, m - 0.95, m + 0.95, 3.06, 3.24, 0.11)
            w.rect("Trim", m - 1.3, m + 1.3, 3.2, 3.38, 0.08, 0.95)  # small door canopy
        else:
            h.pane("Wood", w, a, b, 0.74, 3.2, 0.095)
            cols = 3
            cw = (b - a - 0.22) / cols
            for j in range(cols):
                x0 = a + 0.11 + j * cw + 0.05
                x1 = a + 0.11 + (j + 1) * cw - 0.05
                h.pane("GlassDk" if j != 1 else "Glass", w, x0, x1, 0.88, 2.52, 0.125)
                h.pane("GlassDk" if j != 1 else "Glass", w, x0, x1, 2.6, 3.06, 0.125)
            w.rect("Sill", a - 0.1, b + 0.1, 0.64, 0.78, 0, 0.2)
    # fascia sign over the whole front
    fa, fb = 0.55, w.len - 0.55
    h.pane("SignDk", w, fa, fb, 3.27, 4.0, 0.15)
    h.pane("Trim", w, fa, fb, 4.0, 4.08, 0.17)
    h.text(w, w.len / 2, 3.4, 0.54, "CAFFE 4U  ·  KAVIAREŇ A PRAŽIAREŇ", "Letters", 0.21, most=fb - fa - 1.6)

    # bistro terrace: three tables with two folding chairs each, a parasol and two planters
    def terrace(s, d, parasol=False):
        q = Vector(w.p(s, 0, d)[:2])
        h.prism("WoodLt", h.ngon(10, 0.36, q.x, q.y), 0.71, 0.76)
        h.prism("Iron", h.ngon(6, 0.04, q.x, q.y), 0.04, 0.71)
        h.prism("Iron", h.ngon(8, 0.23, q.x, q.y), 0.0, 0.045)
        for sg in (-1, 1):
            c2 = q + w.a * (sg * 0.74)
            h.block("Red", (c2.x, c2.y), w.a, 0.40, 0.40, 0.44, 0.50)
            for i in (-1, 1):
                for j in (-1, 1):
                    at = c2 + w.a * (i * 0.16) + w.n * (j * 0.16)
                    h.block("Iron", (at.x, at.y), w.a, 0.035, 0.035, 0.04, 0.44)
            at = c2 + w.a * (sg * 0.18)
            h.block("Red", (at.x, at.y), w.n, 0.40, 0.05, 0.72, 0.94)
            for i in (-1, 1):
                at2 = c2 + w.a * (sg * 0.18) + w.n * (i * 0.16)
                h.block("Iron", (at2.x, at2.y), w.a, 0.035, 0.035, 0.44, 0.86)
        if parasol:
            h.prism("Iron", h.ngon(6, 0.035, q.x, q.y), 0.0, 2.55)
            h.cone("Terra", [(q.x + 1.45 * math.cos(2 * math.pi * i / 8), q.y + 1.45 * math.sin(2 * math.pi * i / 8), 2.32) for i in range(8)], (q.x, q.y, 2.82))

    for s, d, par in ((4.6, 2.2, False), (10.6, 2.25, True), (16.6, 2.2, False)):
        terrace(s, d, par)
    for s in (1.1, 19.6):
        q = Vector(w.p(s, 0, 1.9)[:2])
        h.block("Wood", (q.x, q.y), w.a, 0.7, 0.7, 0.0, 0.55)
        h.prism("Green", h.ngon(7, 0.36, q.x, q.y), 0.55, 1.05)


def street_end(h, w):
    """Street end on Obchodná: shop window, a door and the CAFFE 4U sign."""
    h.pane("Wall", w, 0, w.len, 0.62, 4.02, 0.03)
    a, b = 0.8, w.len * 0.58
    h.pane("Wood", w, a, b, 0.78, 3.15, 0.09)
    cols = 3
    cw = (b - a - 0.22) / cols
    for j in range(cols):
        x0, x1 = a + 0.11 + j * cw + 0.05, a + 0.11 + (j + 1) * cw - 0.05
        h.pane("GlassBlue" if j == 1 else "GlassDk", w, x0, x1, 0.9, 2.48, 0.12)
        h.pane("GlassBlue" if j == 1 else "GlassDk", w, x0, x1, 2.56, 3.02, 0.12)
    d0, d1 = w.len * 0.66, w.len * 0.82
    h.pane("WoodDk", w, d0 - 0.14, d1 + 0.14, 0.06, 3.15, 0.08)
    h.pane("Dark", w, d0, d1, 0.1, 2.55, 0.11)
    h.pane("Glass", w, d0 + 0.12, d1 - 0.12, 0.75, 2.15, 0.125)
    h.pane("Glass", w, d0 + 0.12, d1 - 0.12, 2.25, 2.85, 0.125)
    h.pane("SignDk", w, 0.55, w.len - 0.55, 3.27, 4.0, 0.14)
    h.text(w, w.len / 2, 3.38, 0.6, "CAFFE 4U", "Letters", 0.2, most=w.len - 2.2)
    h.text(w, w.len / 2, 4.08, 0.3, "KÁVA · PRAŽIAREŇ · COFFEE TO GO", "Navy", 0.1, most=w.len - 2.4)


def side_wall(h, w):
    """Ground floor of the back and the SE end: plaster, one wood-framed window per bay."""
    h.pane("Wall", w, 0, w.len, 0.62, 4.02, 0.03)
    n = max(1, round(w.len / 4.4))
    bay = w.len / n
    for i in range(n):
        a, b = i * bay + 0.55, (i + 1) * bay - 0.55
        if b - a < 0.8:
            continue
        h.pane("Trim", w, a - 0.14, b + 0.14, 0.66, 3.22, 0.06)
        h.pane("WoodDk", w, a, b, 0.8, 3.1, 0.09)
        cols = max(1, round((b - a) / 0.7))
        cw = (b - a - 0.16) / cols
        for j in range(cols):
            x0, x1 = a + 0.08 + j * cw + 0.04, a + 0.08 + (j + 1) * cw - 0.04
            h.pane("GlassDk", w, x0, x1, 0.88, 2.3, 0.115)
            h.pane("GlassDk", w, x0, x1, 2.38, 3.02, 0.115)


def roof(h, p, c, u, v, eave, ridge):
    """Terracotta hipped roof following the wedge outline (straight skeleton, cut flat at the ridge
    height), with brick chimneys and three dormers on the courtyard slope."""
    h.roof("Tile", p, eave, slope=1.05, eaves=0.42, most=ridge - eave, wall="Wall", top="RoofTop")
    # brick chimneys with caps and pots along the ridge line
    for a in (-11.0, 0.4, 11.0):
        q = c + u * a - v * 0.6
        h.block("Brick", (q.x, q.y), u, 0.75, 0.75, eave + 1.0, ridge + 0.95)
        h.block("RoofTrim", (q.x, q.y), u, 1.0, 1.0, ridge + 0.95, ridge + 1.1)
        h.prism("TileDk", h.ngon(6, 0.14, q.x, q.y), ridge + 1.1, ridge + 1.5)
    # three dormers on the courtyard (+v) slope, each with a dark window and a little tiled gable
    for a in (-8.0, 0.0, 8.0):
        b0, b1 = 1.1, 2.4
        z0, z1 = 12.2, 13.15
        q0, q1 = c + u * a + v * b0, c + u * a + v * b1
        mid = (q0 + q1) / 2
        h.block("Wall2", (mid.x, mid.y), v, 1.25, b1 - b0, z0, z1)
        h.face("GlassDk", [(q1.x - u.x * 0.36, q1.y - u.y * 0.36, z0 + 0.3), (q1.x + u.x * 0.36, q1.y + u.y * 0.36, z0 + 0.3),
                           (q1.x + u.x * 0.36, q1.y + u.y * 0.36, z1 - 0.22), (q1.x - u.x * 0.36, q1.y - u.y * 0.36, z1 - 0.22)], (v.x, v.y, 0))
        r0, r1 = q0 - u * 0.78, q0 + u * 0.78
        f0, f1 = q1 - u * 0.78, q1 + u * 0.78
        apex = mid + v * 0.12
        h.solid("Tile", [(r0.x, r0.y, z1), (r1.x, r1.y, z1), (f0.x, f0.y, z1), (f1.x, f1.y, z1), (apex.x, apex.y, z1 + 0.4)],
                [(0, 1, 4), (2, 3, 4), (0, 4, 3, 2), (1, 2, 3, 4, 0)])


def build_exterior(s, h):
    p, c, u, v, long, wide, yaw = frame(s)
    EAVE, GF, RIDGE = 10.7, 3.55, 13.35
    h.shell("Wall", p, 0, EAVE)
    walls = h.walls(Polygon(p.exterior))
    for w in walls:
        if w.len < 1.2:
            continue
        if w.n.dot(v) > 0.55 and w.len > 12:
            h.pane("Sill", w, 0, w.len, 0, 0.64, 0.07)
            cafe_front(h, w)
            floor_windows(h, w, 6)
        elif w.n.dot(-u) > 0.55 and w.len > 4:
            h.pane("Sill", w, 0, w.len, 0, 0.64, 0.07)
            street_end(h, w)
            floor_windows(h, w, 2)
        else:
            h.pane("Sill", w, 0, w.len, 0, 0.64, 0.07)
            side_wall(h, w)
            n = max(1, round(w.len / (4.0 if w.n.dot(v) < -0.55 else 3.0)))
            floor_windows(h, w, n)
        # string courses and cornice
        h.pane("Trim", w, 0, w.len, GF - 0.12, GF + 0.12, 0.085)
        h.pane("Trim", w, 0, w.len, 7.15, 7.34, 0.08)
        h.pane("Trim", w, 0, w.len, EAVE - 0.36, EAVE - 0.04, 0.2)
        h.pane("Trim", w, 0, w.len, EAVE - 0.04, EAVE + 0.08, 0.32)
    roof(h, p, c, u, v, EAVE, RIDGE)
    return yaw


# ============================================================================== interior
def lathe(b, mat, x, y, profile, n=10):
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        if abs(z1 - z0) > 1e-6:
            b.cyl(mat, x, y, max(r0, 0.004), z0, z1, max(r1, 0.004), n, 0, True)


def tube_x(b, mat, x0, x1, y, z, r, n=10, caps=True):
    """Horizontal cylinder along x: drum roaster, foot rail."""
    ring = b.ngon(n, r, 0, 0)
    v = [(x, y + py, z + pz) for x in (x0, x1) for py, pz in ring]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if caps:
        fs += [tuple(range(n)), tuple(range(n, 2 * n))]
    b.solid(mat, v, fs, False)


def disc_y(b, mat, x, y, z, r, thick, n=10):
    """A round disc standing in the xz plane at y (facing +y), e.g. the front of the coffee drum."""
    ring = b.ngon(n, r, x, z)
    v = [(px, y, pz) for px, pz in ring] + [(px, y + thick, pz) for px, pz in ring]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]
    b.solid(mat, v, fs, False)


def person(b, x, y, z, robe, skin="Skin", high=1.7, n=6):
    lathe(b, robe, x, y, [(high * 0.17, z), (high * 0.12, z + high * 0.55), (high * 0.15, z + high * 0.78), (high * 0.05, z + high * 0.85)], n)
    lathe(b, skin, x, y, [(high * 0.05, z + high * 0.84), (high * 0.075, z + high * 0.92), (high * 0.03, z + high)], n)


def seated(b, x, y, z, robe, high=1.25, n=6):
    """Seated guest: torso from the seat up, arms and head; facing +y."""
    lathe(b, robe, x, y, [(high * 0.19, z), (high * 0.15, z + high * 0.45), (high * 0.17, z + high * 0.72), (high * 0.06, z + high * 0.8)], n)
    lathe(b, "Skin", x, y, [(high * 0.055, z + high * 0.79), (high * 0.085, z + high * 0.88), (high * 0.035, z + high * 0.98)], n)
    for sg in (-1, 1):
        b.cyl(robe, x + sg * 0.21, y + 0.1, 0.055, z + 0.34, z + 0.62, 0.045, 6)
        b.cyl("Skin", x + sg * 0.21, y + 0.25, 0.045, z + 0.6, z + 0.64, 0.04, 6)


def potted_plant(b, x, y, z, high=0.7, pot="White"):
    b.cyl(pot, x, y, 0.15, z, z + 0.28, 0.19, 8)
    for k in range(5):
        a = -0.9 + 0.45 * k
        dx, dz = math.sin(a) * 0.3, math.cos(a) * high
        b.solid("Leaf", [(x - 0.05, y, z + 0.28), (x + 0.05, y, z + 0.28), (x + dx * 0.7 + 0.07, y + 0.02, z + 0.28 + dz * 0.75), (x + dx + 0.04, y + 0.03, z + 0.28 + dz), (x + dx - 0.04, y + 0.03, z + 0.28 + dz), (x + dx * 0.7 - 0.07, y + 0.02, z + 0.28 + dz * 0.75)], [(0, 1, 2, 3, 4, 5)], False)


def shell_chair(b, x, y, face=-1, mat="Chair"):
    """Grey bucket chair with wooden legs; face=-1 looks toward the banquette (-y), +1 looks at it."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.cyl("LegWood", x + sx * 0.2, y + sy * 0.2 * face, 0.03, 0.0, 0.44, 0.022, 5)
    b.box(mat, x - 0.25, x + 0.25, y - 0.25, y + 0.25, 0.43, 0.51)
    by0, by1 = (y - 0.29, y - 0.2) if face < 0 else (y + 0.2, y + 0.29)
    b.box(mat, x - 0.24, x + 0.24, by0, by1, 0.54, 1.0)
    # side wings
    for sx in (-1, 1):
        b.box(mat, x + sx * 0.23, x + sx * 0.28, by0, y + face * 0.02, 0.58, 0.86)


def cafe_table(b, x, y, r=0.55, cup=True, menu=False):
    b.cyl("Iron", x, y, 0.04, 0.0, 0.69, 0.04, 6)
    b.cyl("Iron", x, y, 0.25, 0.0, 0.035, 0.25, 8)
    b.cyl("WoodTop", x, y, r, 0.69, 0.74, r, 12)
    if cup:
        b.cyl("White", x + 0.16, y + 0.08, 0.11, 0.745, 0.76, 0.11, 8)
        b.cyl("White", x + 0.16, y + 0.08, 0.052, 0.76, 0.825, 0.06, 8)
        b.cyl("Coffee", x + 0.16, y + 0.08, 0.048, 0.825, 0.83, 0.048, 8)
        b.box("White", x + 0.16, x + 0.235, y + 0.145, y + 0.17, 0.775, 0.795)
    if menu:
        b.box("MenuDk", x - 0.34, x - 0.2, y - 0.02, y + 0.01, 0.74, 0.99)
        for k in range(3):
            b.quad("Chalk", [(x - 0.315, y + 0.02, 0.94 - k * 0.055), (x - 0.225, y + 0.02, 0.94 - k * 0.055),
                             (x - 0.225, y + 0.02, 0.952 - k * 0.055), (x - 0.315, y + 0.02, 0.952 - k * 0.055)])


def wallpaper(b, x0, x1, at, z0, z1, axis="y", skip=()):
    """Damask-like motif grid on a wallpapered wall: at y for the back wall, at x for an end wall."""
    cols = max(1, int((x1 - x0) / 0.78))
    rows = 5
    for i in range(cols + 1):
        s = x0 + (x1 - x0) * (i + 0.5) / (cols + 1)
        for r in range(rows):
            z = z0 + 0.5 + (z1 - z0 - 1.0) * r / (rows - 1)
            if any(a < s < c and d < z < e for a, c, d, e in skip):
                continue
            if axis == "y":
                b.quad("Motif", [(s, at + 0.018, z + 0.19), (s + 0.11, at + 0.018, z), (s, at + 0.018, z - 0.19), (s - 0.11, at + 0.018, z)])
                b.quad("Paper", [(s, at + 0.022, z + 0.09), (s + 0.055, at + 0.022, z), (s, at + 0.022, z - 0.09), (s - 0.055, at + 0.022, z)])
            else:
                b.quad("Motif", [(at - 0.018, s, z + 0.19), (at - 0.018, s + 0.11, z), (at - 0.018, s, z - 0.19), (at - 0.018, s - 0.11, z)])
                b.quad("Paper", [(at - 0.022, s, z + 0.09), (at - 0.022, s + 0.055, z), (at - 0.022, s, z - 0.09), (at - 0.022, s - 0.055, z)])


def cafe_interior(b):
    """The Caffe 4U room, 23 m along x (the building's long axis) and 7.4 m across y (back wall at
    y = -3.7, courtyard side cut open at y = +3.7)."""
    X0, X1, Y0, Y1, H, CUT = -11.5, 11.5, -3.7, 3.7, 4.35, 0.8
    # ---- floor: large beige tiles and a dark border along the cut edge
    nx, ny = 18, 6
    for i in range(nx):
        for j in range(ny):
            a, c = X0 + (X1 - X0) * i / nx, X0 + (X1 - X0) * (i + 1) / nx
            e, g = Y0 + (Y1 - Y0) * j / ny, Y0 + (Y1 - Y0) * (j + 1) / ny
            b.quad("TileA" if (i + j) % 2 == 0 else "TileB", [(a, e, 0), (c, e, 0), (c, g, 0), (a, g, 0)])
    b.box("WoodDk", X0, X1, Y1 - 0.16, Y1, 0.0, 0.1)

    # ---- back wall: dark grey behind the bar, damask wallpaper behind the seating, big mirror
    for xa, xb, mat in ((X0, 1.8, "WallDk"), (1.8, 11.0, "Paper"), (11.0, X1, "WallDk")):
        b.quad(mat, [(xa, Y0, 0), (xb, Y0, 0), (xb, Y0, H), (xa, Y0, H)])
    b.box("TrimDk", X0, X1, Y0, Y0 + 0.06, 0.0, 0.16)
    mx0, mx1, mz0, mz1 = 3.6, 9.8, 2.2, 4.02
    wallpaper(b, 1.8, 11.0, Y0, 0.0, H, "y", skip=[(mx0 - 0.3, mx1 + 0.3, mz0 - 0.2, mz1 + 0.2)])
    b.quad("FrameDk", [(mx0, Y0 + 0.045, mz0), (mx1, Y0 + 0.045, mz0), (mx1, Y0 + 0.045, mz1), (mx0, Y0 + 0.045, mz1)])
    b.quad("Mirror", [(mx0 + 0.15, Y0 + 0.06, mz0 + 0.15), (mx1 - 0.15, Y0 + 0.06, mz0 + 0.15), (mx1 - 0.15, Y0 + 0.06, mz1 - 0.15), (mx0 + 0.15, Y0 + 0.06, mz1 - 0.15)])
    for xa, xb, za, zb in ((4.7, 5.8, 2.55, 3.72), (7.2, 8.3, 2.55, 3.72)):
        b.quad("MirrorLight", [(xa, Y0 + 0.065, za), (xb, Y0 + 0.065, za), (xb, Y0 + 0.065, zb), (xa, Y0 + 0.065, zb)])
    b.quad("MirrorGreen", [(5.8, Y0 + 0.065, 2.55), (7.2, Y0 + 0.065, 2.55), (7.2, Y0 + 0.065, 3.4), (5.8, Y0 + 0.065, 3.4)])

    # ---- end walls: left dark with exit door, right wallpapered with a big wood-framed window
    b.quad("WallDk", [(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, H), (X0, Y0, H)])
    b.quad("Paper", [(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, H), (X1, Y0, H)])
    wx0, wx1, wz0, wz1 = -0.35, 2.75, 1.1, 3.9
    wallpaper(b, Y0, Y1, X1, 0.0, H, "x", skip=[(wx0 - 0.25, wx1 + 0.25, wz0 - 0.3, wz1 + 0.25)])
    b.quad("WoodDk", [(X1 - 0.03, wx0 - 0.12, wz0 - 0.12), (X1 - 0.03, wx1 + 0.12, wz0 - 0.12), (X1 - 0.03, wx1 + 0.12, wz1 + 0.12), (X1 - 0.03, wx0 - 0.12, wz1 + 0.12)])
    b.quad("Window", [(X1 - 0.045, wx0, wz0), (X1 - 0.045, wx1, wz0), (X1 - 0.045, wx1, wz1), (X1 - 0.045, wx0, wz1)])
    b.box("WoodDk", X1 - 0.07, X1 - 0.045, (wx0 + wx1) / 2 - 0.035, (wx0 + wx1) / 2 + 0.035, wz0, wz1)
    b.box("WoodDk", X1 - 0.07, X1 - 0.045, wx0, wx1, wz0 + 1.72, wz0 + 1.79)
    b.box("WoodLt", X1 - 0.3, X1, wx0 - 0.35, wx1 + 0.35, wz0 - 0.18, wz0 - 0.06)
    potted_plant(b, X1 - 0.14, 0.45, wz0 - 0.06, 0.55)
    potted_plant(b, X1 - 0.14, 1.95, wz0 - 0.06, 0.65)
    b.doorway(X0 + 0.06, 0.9, "v", 1.05, 2.35, glow="ExitGlow", glass="ExitGlass", t=0.24, d=0.15)
    b.box("Dark", X0 + 0.01, X0 + 0.2, 0.3, 1.5, 0.0, 0.03)

    # ---- soffit over the back half (cut away in front) and hanging globe lamps
    b.box("Ceil", X0, X1, Y0, CUT, H - 0.06, H + 0.08)
    b.box("WoodDk", X0, X1, CUT - 0.06, CUT + 0.06, H - 0.22, H + 0.1)
    for x in (-8.0, -4.0, 0.0, 4.0, 8.0):
        y = 0.25
        b.cyl("Iron", x, y, 0.012, 3.42, H - 0.06, 0.012, 5)
        b.cyl("Brass", x, y, 0.05, 3.35, 3.45, 0.04, 8)
        lathe(b, "Globe", x, y, [(0.06, 3.05), (0.15, 3.1), (0.19, 3.2), (0.15, 3.3), (0.06, 3.34)], 10)

    # ---- bar along the back wall: back counter, shelves and menu boards, front counter with slats
    bx0, bx1 = -10.6, 1.4
    b.box("WoodBar", bx0, bx1, Y0 + 0.02, Y0 + 0.55, 0.0, 0.9)
    b.box("WoodTop", bx0 - 0.05, bx1 + 0.05, Y0 + 0.02, Y0 + 0.6, 0.9, 0.96)
    b.box("WoodBar", bx0, bx1, -2.45, -1.55, 0.0, 1.08)
    b.box("WoodTop", bx0 - 0.06, bx1 + 0.06, -2.53, -1.47, 1.08, 1.16)
    for z in (0.24, 0.54, 0.84):
        b.quad("WoodDk", [(bx0 + 0.08, -1.548, z), (bx1 - 0.08, -1.548, z), (bx1 - 0.08, -1.548, z + 0.04), (bx0 + 0.08, -1.548, z + 0.04)])
    tube_x(b, "Brass", bx0 + 0.2, bx1 - 0.2, -1.38, 0.24, 0.035, 6)
    for x in (bx0 + 0.9, -4.6, 0.4):
        b.box("Brass", x, x + 0.06, -1.55, -1.38, 0.2, 0.27)
    # shelves with coffee bags and cups
    for k, z in enumerate((1.72, 2.32, 2.92)):
        b.box("WoodTop", -10.3, 1.2, Y0 + 0.02, Y0 + 0.34, z, z + 0.05)
        for kk in range(16):
            x = -10.15 + kk * 0.75
            if k == 1:
                b.cyl(("Cup", "Cup", "White")[kk % 3], x, Y0 + 0.18, 0.055, z + 0.05, z + 0.17, 0.07, 7)
            else:
                mat = ("BagWhite", "BagBlack", "BagPaper", "BagRed")[kk % 4]
                b.box(mat, x - 0.1, x + 0.1, Y0 + 0.12, Y0 + 0.25, z + 0.05, z + 0.3)
                b.quad("BagBand", [(x - 0.1, Y0 + 0.255, z + 0.14), (x + 0.1, Y0 + 0.255, z + 0.14), (x + 0.1, Y0 + 0.255, z + 0.21), (x - 0.1, Y0 + 0.255, z + 0.21)])
    for x0, x1 in ((-10.15, -6.7), (-6.4, -2.95), (-2.65, 0.8)):
        b.box("MenuDk", x0, x1, Y0 + 0.02, Y0 + 0.07, 3.16, 4.2)
        for k in range(4):
            w = (x1 - x0) * (0.72 - 0.12 * k)
            b.quad("Chalk", [(x0 + 0.18, Y0 + 0.078, 3.95 - k * 0.2), (x0 + 0.18 + w, Y0 + 0.078, 3.95 - k * 0.2),
                             (x0 + 0.18 + w, Y0 + 0.078, 4.0 - k * 0.2), (x0 + 0.18, Y0 + 0.078, 4.0 - k * 0.2)])
    # pastry case on the counter
    cx0, cx1, cz = -8.15, -5.95, 1.16
    b.box("WoodBar", cx0, cx1, -2.36, -1.66, cz, cz + 0.1)
    for z in (cz + 0.1, cz + 0.5):
        b.box("GlassCase", cx0, cx1, -2.34, -1.68, z, z + 0.025)
    for x in (cx0, cx1 - 0.025):
        for y in (-2.34, -1.725):
            b.box("Brass", x, x + 0.025, y, y + 0.025, cz + 0.1, cz + 0.52)
    for k, mat in enumerate(("Cake1", "Cake2", "Cake3", "Cake1", "Cake2")):
        x = cx0 + 0.28 + k * 0.41
        b.cyl(mat, x, -2.0, 0.13, cz + 0.125, cz + 0.28, 0.14, 8)
        b.cyl("Cream", x, -2.0, 0.1, cz + 0.28, cz + 0.32, 0.075, 8)
    # till, espresso machine, grinder, siphon, coffee bags on the front counter
    tx0, tx1 = -5.5, -4.6
    b.box("Iron", tx0, tx1, -2.25, -1.75, 1.16, 1.36)
    b.solid("Screen", [(tx0 + 0.1, -2.12, 1.36), (tx0 + 0.8, -2.12, 1.36), (tx0 + 0.95, -1.9, 1.58), (tx0 + 0.25, -1.9, 1.58)], [(0, 1, 2, 3)], False)
    ex0, ex1 = -4.2, -2.65
    b.box("Steel", ex0, ex1, -2.3, -1.74, 1.16, 1.58)
    b.box("SteelDk", ex0 + 0.08, ex1 - 0.08, -1.75, -1.68, 1.2, 1.5)
    for k in range(3):
        x = ex0 + 0.3 + k * 0.42
        b.cyl("SteelDk", x, -1.66, 0.07, 1.3, 1.39, 0.07, 8)
        b.cyl("SteelDk", x, -1.64, 0.02, 1.22, 1.32, 0.02, 6)
        b.cyl("White", x, -2.0, 0.055, 1.58, 1.7, 0.065, 7)
    b.cyl("SteelDk", ex1 - 0.1, -1.62, 0.022, 1.25, 1.52, 0.018, 6)
    gx = -2.15
    b.box("Iron", gx - 0.2, gx + 0.2, -2.22, -1.8, 1.16, 1.55)
    b.cyl("GlassCase", gx, -2.0, 0.16, 1.55, 1.82, 0.05, 8)
    b.cyl("Coffee", gx, -2.0, 0.1, 1.6, 1.72, 0.1, 8)
    b.box("SteelDk", gx - 0.12, gx + 0.12, -1.8, -1.74, 1.3, 1.42)
    for k in range(2):
        x = -1.4 + k * 0.52
        b.cyl("Steel", x, -2.0, 0.12, 1.16, 1.24, 0.13, 8)
        b.cyl("GlassCase", x, -2.0, 0.045, 1.24, 1.55, 0.09, 8)
        b.cyl("Steel", x, -2.0, 0.035, 1.55, 1.8, 0.04, 6)
    for k, mat in enumerate(("BagWhite", "BagPaper", "BagBlack", "BagWhite", "BagRed", "BagPaper")):
        x = -10.35 + k * 0.32
        b.box(mat, x - 0.1, x + 0.1, -2.26, -1.85, 1.16, 1.46)
        b.quad("BagBand", [(x - 0.1, -1.845, 1.25), (x + 0.1, -1.845, 1.25), (x + 0.1, -1.845, 1.33), (x - 0.1, -1.845, 1.33)])
    person(b, -3.45, -2.86, 0.0, "ShirtDark", high=1.74)
    person(b, 0.5, -1.1, 0.0, "ShirtBlue", high=1.72)

    # ---- electric drum roaster in the front left corner, near the exit door
    rx, ry = -8.6, 1.35
    b.box("Roaster", rx - 0.85, rx + 0.85, ry - 0.85, ry + 0.85, 0.0, 1.02)
    b.box("Iron", rx - 0.95, rx + 0.95, ry - 0.95, ry + 0.95, 1.02, 1.1)
    tube_x(b, "SteelDk", rx - 0.62, rx + 0.62, ry - 0.1, 1.68, 0.46, 12)
    disc_y(b, "Brass", rx, ry + 0.36, 1.68, 0.39, 0.05, 12)
    disc_y(b, "DrumFace", rx, ry + 0.41, 1.68, 0.29, 0.02, 12)
    b.box("Brass", rx - 0.04, rx + 0.04, ry + 0.4, ry + 0.5, 1.66, 1.7)
    b.cone("Brass", [(rx + 0.45 * math.cos(2 * math.pi * i / 8), ry - 0.1 + 0.45 * math.sin(2 * math.pi * i / 8), 2.86) for i in range(8)], (rx, ry - 0.1, 2.2))
    b.cyl("Iron", rx, ry - 0.1, 0.09, 2.86, H - 0.04, 0.09, 8)
    b.cyl("Steel", rx, ry + 0.98, 0.52, 1.1, 1.3, 0.52, 12)
    b.cyl("Coffee", rx, ry + 0.98, 0.44, 1.27, 1.31, 0.44, 12)
    b.cyl("SteelDk", rx, ry + 0.98, 0.05, 1.3, 1.42, 0.05, 6)
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        b.box("SteelDk", rx + math.cos(a) * 0.18 - 0.025, rx + math.cos(a) * 0.42 + 0.025, ry + 0.98 + math.sin(a) * 0.18 - 0.025, ry + 0.98 + math.sin(a) * 0.42 + 0.025, 1.38, 1.41)
    b.box("PanelDk", rx - 0.5, rx + 0.5, ry + 0.85, ry + 0.88, 0.5, 0.86)
    for k, mat in enumerate(("LampGreen", "LampRed", "Brass")):
        b.box(mat, rx - 0.35 + k * 0.3, rx - 0.25 + k * 0.3, ry + 0.885, ry + 0.9, 0.68, 0.76)
    b.quad("Chalk", [(rx - 0.4, ry + 0.886, 0.56), (rx + 0.4, ry + 0.886, 0.56), (rx + 0.4, ry + 0.886, 0.62), (rx - 0.4, ry + 0.886, 0.62)])

    # ---- banquette along the wallpapered back wall under the mirror, with red and charcoal cushions
    sx0, sx1 = 2.0, 10.9
    b.box("WoodDk", sx0, sx1, Y0 + 0.03, Y0 + 0.78, 0.0, 0.4)
    b.box("Sofa", sx0, sx1, Y0 + 0.05, Y0 + 0.82, 0.4, 0.55)
    b.box("Sofa", sx0, sx1, Y0 + 0.05, Y0 + 0.23, 0.55, 1.12)
    for x in (sx0 + 2.2, sx0 + 4.4, sx0 + 6.6, sx0 + 8.8):
        b.quad("Seam", [(x, Y0 + 0.825, 0.41), (x + 0.025, Y0 + 0.825, 0.41), (x + 0.025, Y0 + 0.825, 0.55), (x, Y0 + 0.825, 0.55)])
    for k, (x, mat, lean) in enumerate(((2.7, "CushionRed", 0.24), (3.8, "CushionDk", 0.26), (5.25, "CushionRed", 0.25), (6.55, "CushionDk", 0.27),
                                        (7.75, "CushionRed", 0.24), (9.2, "CushionDk", 0.26), (10.15, "CushionRed", 0.12))):
        yb = Y0 + 0.28 + (k % 2) * 0.04
        b.box(mat, x, x + 0.6, yb, yb + 0.12, 0.55, 1.05)
        b.quad(mat, [(x, yb + 0.12, 0.55), (x + 0.6, yb + 0.12, 0.55), (x + 0.6 + lean, yb - 0.14, 1.1), (x + lean, yb - 0.14, 1.1)])
    seated(b, 4.7, Y0 + 0.62, 0.52, "ShirtBlue", 1.28)
    seated(b, 8.7, Y0 + 0.62, 0.52, "ShirtGreen", 1.22)

    # ---- round tables: three along the banquette and three in the middle, with grey shell chairs
    for x, y, menu in ((2.95, -2.2, True), (6.1, -2.15, False), (9.35, -2.2, True)):
        cafe_table(b, x, y, 0.55, True, menu)
        shell_chair(b, x, -0.95, -1)
    for x, y, menu in ((-3.75, -0.2, True), (0.3, 0.35, True), (4.15, 0.35, False)):
        cafe_table(b, x, y, 0.58, True, menu)
        shell_chair(b, x - 0.35, y - 1.05, 1)
        shell_chair(b, x + 0.35, y + 1.05, -1)
    # a big plant in the left corner and an A-frame chalkboard between the tables and the roaster
    b.cyl("Pot", -10.3, 2.8, 0.26, 0.0, 0.5, 0.32, 10)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        dx, dy = 0.55 * math.cos(a), 0.55 * math.sin(a)
        b.solid("Leaf", [(-10.3 - 0.05, 2.8, 0.48), (-10.3 + 0.05, 2.8, 0.48), (-10.3 + dx * 0.75, 2.8 + dy * 0.75, 1.25), (-10.3 + dx, 2.8 + dy, 1.75), (-10.3 + dx * 0.6, 2.8 + dy * 0.6, 1.3)], [(0, 1, 2, 4, 3)], False)
    cbx = -4.9
    for sgn in (-1, 1):
        bx = cbx + sgn * 0.25
        b.solid("MenuDk", [(bx - 0.02, 2.25, 0.04), (bx - 0.02, 3.07, 0.04), (bx + sgn * 0.2, 3.07, 1.22), (bx + sgn * 0.2, 2.25, 1.22)], [(0, 1, 2, 3)], False)
        for k in range(3):
            t = 0.32 + 0.22 * k
            z0 = 0.04 + t * 1.18
            b.solid("Chalk", [(bx + sgn * 0.2 * 0.82 - 0.01, 2.3 + t * 0.4, z0), (bx + sgn * 0.2 * 0.82 - 0.01, 3.02 - t * 0.25, z0), (bx + sgn * 0.2 * 0.82 - 0.01, 3.02 - t * 0.25, z0 + 0.045), (bx + sgn * 0.2 * 0.82 - 0.01, 2.3 + t * 0.4, z0 + 0.045)], [(0, 1, 2, 3)], False)


INTERIOR_MATS = mats(
    WallDk="3d4246", Paper="c8c3b4", Motif="595d5e", TileA="d8c7a7", TileB="c9b594", WoodDk="412b1b", FrameDk="1f1e1e", Dark="26292c",
    Mirror=("b7c9cd", 0.16, 0.15, 0.35), MirrorLight=("e3eef0", 0.5), MirrorGreen=("9bb59a", 0.28), TrimDk="2e2c29",
    WoodBar="7c4228", WoodTop="9c5e39", WoodLt="b38b60", Iron="35383a", Brass=("c29840", 0.1, 0.35, 0.6), Steel="c3c9cc",
    SteelDk="4e5559", Ceil="dedbd2", Globe=("fff0ce", 0.9, 0.4, 0), GlassCase=("b7d3da", 0.22), Window=("cfe2c4", 0.55),
    Leather="6b3b25", Sofa="8e9695", Seam="7d8584", CushionRed="a2242d", CushionDk="3d4144", Chair="999f9f", LegWood="b38b60",
    Cup="ecece8", White="f4f1e8", Coffee="4a2f20", Cream="f1e4c8", Cake1="d9a85a", Cake2="8a4a2c", Cake3="d47d8d",
    BagWhite="eeeae0", BagBlack="27292b", BagRed="a6282c", BagPaper="c8b28c", BagBand="e0c36b", MenuDk="202326", Chalk="e8e6dc",
    Screen=("7ba7c7", 0.65), Roaster="a12c25", DrumFace=("3b4e55", 0.15), PanelDk="26292c", LampGreen=("5ad37a", 0.8), LampRed=("e25640", 0.8),
    Skin="d8ad8a", ShirtDark="3a3f45", ShirtBlue="405b8a", ShirtGreen="456b4c", Pot="e8e2d4", Leaf="4c7a4a",
)


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PID)
    h = House(**COLOURS)
    yaw = build_exterior(s, h)
    ext = h.finish("ba_1011146", "BA_", (s["c"][1], s["c"][0]))
    for mat in ext.data.materials:
        k = CAFE_GLOW.get(mat.name[3:].split(".")[0])
        if k:
            p = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
            p.inputs["Emission Strength"].default_value = k
    b = M(INTERIOR_MATS)
    cafe_interior(b)
    inn = b.make("BAI_", "Caffe4UInterior", 0.0, yaw)
    for ob in (ext, inn):
        ob.data.calc_loop_triangles()
        print(ob.name, len(ob.data.loop_triangles), "triangles")
        ob.select_set(True)
    print("yaw", round(yaw, 3))
    bpy.ops.export_scene.gltf(filepath=f"{out}/ba_{PID}.glb", export_format="GLB", use_selection=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [sys.argv[1]]
    out = args[0]
    os.makedirs(out, exist_ok=True)
    build(out)


if __name__ == "__main__":
    main()
