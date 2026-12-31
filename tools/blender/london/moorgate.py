"""8-10 Moorgate, EC2R 6DA (plots 2158518 and 2158520, City of London), with its double-height
reception lobby as an enterable cutaway. Completed in 2014 (Stanhope / Mitsui Fudosan, Allies &
Morrison): eight upper storeys of offices behind a retained Portland-stone street front, set-back
terraces and a new slate mansard roof; the lobby is modelled as a double-height stone-and-oak
reception with a lift bank, reception desk, speed gates, a mezzanine and a glazed front onto
Moorgate. Usage:
    blender --background --python tools/blender/london/moorgate.py -- <raw folder>
Exports <raw>/lo_moorgate.glb with nodes lo_moorgate and MoorgateLobbyInterior. Compress with
gltf-transform meshopt ONLY (not optimize) so the interior node and the Enter/Exit materials
survive, into public/models, then run register.py. Sources, Street View check and guesses:
docs/build/london.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
BRAT = os.path.abspath(os.path.join(HERE, "..", "bratislava"))
INT = os.path.abspath(os.path.join(HERE, "..", "interiors"))
for p in (HERE, BRAT, INT, os.path.abspath(os.path.join(HERE, ".."))):
    if p not in sys.path:
        sys.path.insert(0, p)
from int_core import M  # noqa: E402
from london_kit import KX, KY, axes, base, load_plots, rgb, sign  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PLOT = 2158518
PLOT2 = 2158520
MODEL = "lo_moorgate"
STONE_TOP = 22.0  # top of the retained Portland-stone storeys and their cornice
MANSARD_TOP = 27.6  # top of the slate mansard (the roof terrace deck)
GLASS_TOP = 36.6  # top of the set-back contemporary glass rooftop extension

# Exterior palette: Portland stone front, lighter new stone above, bronze frames, slate roof.
COLS = dict(Stone="e3dccd", Stone2="ebe5d8", StoneDk="c2b8a3", Trim="f2ede1", Frame="f7f3e9", Bronze="4a4033",
            Glass="31566b", GlassBlue="6f99b0", GlassDk="26414f", Slate="555f66", Lead="6c777d", Roof="7c8387",
            Vent="a6aaa8", Duct="9aa1a2", Dark="23282c", Board="f3efe4", Letters="2a2f36", EnterGlass="4ab0ff",
            EnterGlow="ffd070", ExitGlass="4ab0ff", ExitGlow="ffd070", Leaf="4c7a4a", LeafLt="6c9a5c", Wood="8e6e4f",
            Path="bcb6a7", Steel="8d979b", Solar="34495e")
WALK_GLOW = {"Glass": 0.05, "GlassBlue": 0.05, "GlassDk": 0.04, "EnterGlass": 0.8, "EnterGlow": 1.0,
             "ExitGlass": 0.8, "ExitGlow": 1.0, "Letters": 0.12, "Board": 0.03}

# Interior palette.
LOBBY_COLS = dict(
    Floor=("d8cdb8", 0.35, 0.05), FloorDk=("6f6c66", 0.3, 0.1), FloorIn=("c9b08a", 0.4, 0.05), Rug=("3f5560", 0.9, 0.0),
    Stone=("e2d8c4", 0.6, 0.0), StoneDk=("bfb39b", 0.55, 0.0), Marble=("ece6da", 0.2, 0.05), Ceil=("3a3631", 0.8, 0.0),
    Oak=("a67c52", 0.6, 0.0), OakDk=("7a5a3a", 0.65, 0.0), Brass=("b98d4c", 0.3, 0.85), Bronzed=("4b4034", 0.4, 0.6),
    Bronze=("6a5334", 0.4, 0.6),
    Lift=("c4c7c9", 0.25, 0.9), LiftDk=("34383c", 0.4, 0.5), Glass=("9dc3d3", 0.15, 0.05, 0.25), GlassDk=("3c5d6d", 0.2, 0.1),
    Steel=("b2b8ba", 0.3, 0.85), Dark=("23272b", 0.6, 0.0), Screen=("18242c", 0.3, 0.2), ScreenGlow=("8fd0e8", 0.3, 0.1, 0.55),
    LampGlow=("ffe0ae", 0.35, 0.0, 1.1), Lamp=("f4e2bc", 0.5, 0.0), Sofa=("3f5d52", 0.9, 0.0), Sofa2=("8a5a3e", 0.9, 0.0),
    Cushion=("d8c39c", 0.9, 0.0), Cushion2=("b5653f", 0.9, 0.0), Wood=("8a6440", 0.6, 0.0), Leaf=("3f7c4c", 0.8, 0.0),
    LeafLt=("5c9c5f", 0.8, 0.0), Trunk=("6b523b", 0.8, 0.0), Pot=("5d5f62", 0.5, 0.2), Soil=("46372a", 0.9, 0.0),
    Art=("b3563e", 0.7, 0.0), Art2=("2f5d72", 0.7, 0.0), Art3=("d9b24a", 0.7, 0.0),
)


def mats(cols):
    out = {}
    for k, v in cols.items():
        if isinstance(v, str):
            out[k] = (*rgb(v, 0.82, 0.0), 0)
        elif len(v) == 4:
            out[k] = (*rgb(v[0], v[1], v[2]), v[3])
        else:
            out[k] = (*rgb(v[0], v[1], v[2]), 0)
    out.update({"EnterGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "EnterGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0),
                "ExitGlass": ((0.10, 0.55, 1.0), 0.2, 0.1, 0.8), "ExitGlow": ((1.0, 0.78, 0.3), 0.5, 0.1, 1.0)})
    return out


def rings_of(g):
    out = []

    def walk(x):
        if isinstance(x, list) and x and isinstance(x[0], list) and x[0] and isinstance(x[0][0], (int, float)) and len(x[0]) == 2:
            out.append(x)
        elif isinstance(x, list):
            for y in x:
                walk(y)

    walk(g)
    return out


def site():
    """The two plots as one outline in metres around their common centroid (east = +x, north = +y)."""
    plots = load_plots()
    polys = []
    for pid in (PLOT, PLOT2):
        rs = rings_of(plots[pid]["g"])
        polys.append(Polygon(rs[0], rs[1:]).buffer(0))
    u = unary_union(polys)
    if u.geom_type != "Polygon":
        u = max(u.geoms, key=lambda q: q.area)
    c = u.centroid
    ext = [((x - c.x) * KX, (y - c.y) * KY) for x, y in u.exterior.coords]
    holes = [[((x - c.x) * KX, (y - c.y) * KY) for x, y in r.coords] for r in u.interiors]
    return orient(Polygon(ext, holes).buffer(0), 1.0), (c.x, c.y)


def front_wall(walls):
    """The wall facing Moorgate, the street on the east side of the block."""
    return max(walls, key=lambda w: w.n.x * w.len + 0.02 * w.len)


def exterior(h, poly):
    """8-10 Moorgate as built in 2014 (Allies & Morrison for Stanhope / Mitsui Fudosan): the
    retained classical Portland-stone facade with its cornice to 22 m and the tall stone entrance
    portal, a slate mansard with stone dormers above it, the open-air roof terrace on the
    mansard, and a contemporary set-back glass curtain-wall rooftop extension to 36.6 m."""
    # ---- retained Portland-stone block (ground to fourth floor, 22 m)
    h.shell("Stone", poly, 0, STONE_TOP)
    walls = h.walls(poly)
    wf = front_wall(walls)
    h.ring("StoneDk", poly.exterior.coords[:], -0.35, 0.0, 0.0, 1.1)
    for z0, z1, out in ((5.9, 6.5, 0.2), (20.6, 21.0, 0.22), (21.2, 22.3, 0.55)):
        for w in walls:
            if w.len > 1.6:
                h.pane("Trim", w, 0, w.len, z0, z1, out)
    for w in walls:
        if w.len < 1.4:
            continue
        front = w is wf
        nb = max(2, round(w.len / 3.6))
        for k in range(1, 4):
            h.pane("StoneDk", w, 0, w.len, 1.1 + k * 0.62, 1.16 + k * 0.62, 0.06)
        for i in range(nb):
            a, b = w.len * i / nb, w.len * (i + 1) / nb
            mid = (a + b) / 2
            # stone piers at the bay edges
            h.pane("Stone2", w, max(0.0, a - 0.3), a + 0.3, 1.1, 20.4, 0.16)
            if front and abs(mid - w.len / 2) < min(w.len * 0.2, 3.6):
                continue  # the double-height entrance portal and arched window go here
            # ground floor: tall bronze-framed stone openings
            h.pane("StoneDk", w, a + 0.8, b - 0.8, 1.15, 5.9, 0.07)
            h.pane("Bronze", w, a + 0.95, b - 0.95, 1.3, 5.75, 0.1)
            h.pane("GlassDk" if i % 2 else "Glass", w, a + 1.1, b - 1.1, 1.45, 5.6, 0.13)
            h.pane("Bronze", w, mid - 0.05, mid + 0.05, 1.45, 5.6, 0.16)
            h.pane("Stone", w, a + 0.55, a + 0.8, 1.2, 5.9, 0.14)
            h.pane("Stone", w, b - 0.8, b - 0.55, 1.2, 5.9, 0.14)
        # floors 1-4: classical sash windows in stone surrounds; on the front the first floor bay
        # over the portal is a tall arched stone window
        for f in range(4):
            z0 = 7.1 + f * 3.5
            z1 = z0 + 2.35
            for i in range(nb):
                a, b = w.len * i / nb, w.len * (i + 1) / nb
                mid = (a + b) / 2
                if front and f == 0 and abs(mid - w.len / 2) < min(w.len * 0.2, 3.6):
                    h.pane("Trim", w, mid - 1.55, mid + 1.55, z0 - 0.35, z1 + 0.7, 0.08)
                    h.shape("GlassDk", w, [(mid - 1.32, z0), (mid + 1.32, z0), (mid + 1.32, z1), (mid, z1 + 0.85), (mid - 1.32, z1)], 0.13)
                    h.pane("Frame", w, mid - 1.2, mid + 1.2, z0 + 0.1, z1, 0.16)
                    h.pane("Glass", w, mid - 1.08, mid + 1.08, z0 + 0.2, z1 - 0.1, 0.19)
                    h.pane("Frame", w, mid - 0.05, mid + 0.05, z0 + 0.2, z1 + 0.6, 0.23)
                    h.pane("Frame", w, mid - 1.08, mid + 1.08, (z0 + z1) / 2, (z0 + z1) / 2 + 0.08, 0.23)
                    h.pane("Trim", w, mid - 1.6, mid + 1.6, z0 - 0.5, z0 - 0.32, 0.22)
                    h.shape("Trim", w, [(mid - 1.6, z1 + 0.7), (mid + 1.6, z1 + 0.7), (mid, z1 + 1.6)], 0.24)
                    continue
                h.pane("Trim", w, mid - 1.1, mid + 1.1, z0 - 0.28, z1 + 0.32, 0.07)
                h.pane("StoneDk", w, mid - 1.24, mid + 1.24, z1 + 0.3, z1 + 0.5, 0.15)
                h.pane("Stone", w, mid - 1.2, mid + 1.2, z0 - 0.34, z0 - 0.26, 0.2)
                h.pane("Frame", w, mid - 0.85, mid + 0.85, z0, z1, 0.1)
                h.pane("GlassDk" if (i + f) % 3 == 0 else "Glass", w, mid - 0.75, mid + 0.75, z0 + 0.08, z1 - 0.08, 0.13)
                h.pane("Frame", w, mid - 0.05, mid + 0.05, z0 + 0.08, z1 - 0.08, 0.16)
                h.pane("Frame", w, mid - 0.75, mid + 0.75, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, 0.16)
        for ss in (0.35, w.len - 0.35):
            h.pane("Stone2", w, max(0.0, ss - 0.35), min(w.len, ss + 0.35), 1.1, 20.4, 0.18)
    # ---- the Moorgate front: stone entrance portal, glowing doors, canopy and the name
    sc = wf.len / 2
    pw = min(wf.len * 0.2, 3.4)
    h.pane("StoneDk", wf, sc - pw - 0.35, sc + pw + 0.35, 0.0, 8.0, 0.2)
    h.pane("Stone2", wf, sc - pw, sc + pw, 0.1, 7.6, 0.26)
    h.pane("Bronze", wf, sc - pw + 0.45, sc + pw - 0.45, 0.25, 7.3, 0.3)
    h.pane("EnterGlow", wf, sc - pw + 0.65, sc + pw - 0.65, 0.35, 7.1, 0.34)
    h.pane("EnterGlass", wf, sc - pw + 0.8, sc + pw - 0.8, 0.5, 6.95, 0.38)
    for dx in (-1.2, -0.4, 0.4, 1.2):
        if abs(dx) < pw - 1.0:
            h.pane("Bronze", wf, sc + dx - 0.05, sc + dx + 0.05, 0.5, 6.95, 0.42)
    h.pane("Bronze", wf, sc - pw + 0.8, sc + pw - 0.8, 3.72, 3.86, 0.42)
    h.pane("Trim", wf, sc - pw - 0.9, sc + pw + 0.9, 7.75, 8.3, 0.8)
    h.pane("Board", wf, sc - pw - 0.5, sc + pw + 0.5, 8.9, 10.1, 0.2)
    h.text(wf, sc, 9.12, 0.86, "8-10 MOORGATE", "Letters", 0.26, most=min(2 * pw, 6.8))
    for dx in (-(pw + 0.6), pw + 0.6):
        if 0.3 < sc + dx < wf.len - 0.3:
            h.pane("Bronze", wf, sc + dx - 0.05, sc + dx + 0.05, 3.2, 4.9, 0.4)
            h.pane("EnterGlow", wf, sc + dx - 0.2, sc + dx + 0.2, 3.45, 4.15, 0.38)
            h.pane("Bronze", wf, sc + dx - 0.24, sc + dx + 0.24, 4.15, 4.3, 0.42)
    # ---- the slate mansard above the cornice, with stone dormers on every side
    inner = poly.buffer(-0.8)
    if inner.is_empty or inner.geom_type != "Polygon":
        inner = poly
    h.prism("Slate", list(inner.exterior.coords)[:-1], STONE_TOP + 0.3, MANSARD_TOP - 0.5)
    h.ring("Lead", list(inner.exterior.coords), 0.0, 0.32, MANSARD_TOP - 0.7, MANSARD_TOP - 0.1)
    for w in h.walls(inner):
        if w.len < 2.4:
            continue
        nd = max(1, round(w.len / 5.2))
        for i in range(nd):
            sx = w.len * (i + 0.5) / nd
            h.pane("Slate", w, sx - 1.12, sx + 1.12, STONE_TOP + 0.7, MANSARD_TOP - 0.35, 0.12)
            h.pane("Stone", w, sx - 0.95, sx + 0.95, STONE_TOP + 1.0, MANSARD_TOP - 0.55, 0.3)
            h.pane("Lead", w, sx - 1.12, sx + 1.12, MANSARD_TOP - 0.55, MANSARD_TOP - 0.38, 0.48)
            h.pane("Frame", w, sx - 0.62, sx + 0.62, STONE_TOP + 1.25, MANSARD_TOP - 0.85, 0.38)
            h.pane("GlassDk", w, sx - 0.52, sx + 0.52, STONE_TOP + 1.35, MANSARD_TOP - 0.95, 0.44)
            h.pane("Frame", w, sx - 0.04, sx + 0.04, STONE_TOP + 1.35, MANSARD_TOP - 0.95, 0.47)
            h.pane("Frame", w, sx - 0.52, sx + 0.52, (STONE_TOP + 1.35 + MANSARD_TOP - 0.95) / 2 - 0.03, (STONE_TOP + 1.35 + MANSARD_TOP - 0.95) / 2 + 0.03, 0.47)
    # ---- open-air roof terrace on the mansard: timber deck, glass balustrade, planters
    deck = poly.buffer(-1.5)
    if not deck.is_empty and deck.geom_type == "Polygon":
        h.lid("Path", deck, MANSARD_TOP - 0.45)
        h.ring("Steel", list(deck.exterior.coords), 0.0, 0.16, MANSARD_TOP - 0.5, MANSARD_TOP + 0.62)
        h.ring("GlassBlue", list(deck.exterior.coords), 0.0, 0.08, MANSARD_TOP - 0.42, MANSARD_TOP + 0.6)
        c0, u0, L0, W0 = axes(poly)
        v0 = Vector((-u0.y, u0.x))
        for k in range(6):
            for side in (-1, 1):
                q = c0 + u0 * (L0 * (k - 2.5) / 7.0) + v0 * (side * (W0 / 2 - 2.7))
                h.box("Wood", q.x - 0.55, q.x + 0.55, q.y - 0.42, q.y + 0.42, MANSARD_TOP - 0.42, MANSARD_TOP + 0.05)
                h.box("Leaf" if k % 2 else "LeafLt", q.x - 0.5, q.x + 0.5, q.y - 0.38, q.y + 0.38, MANSARD_TOP + 0.05, MANSARD_TOP + 0.5)
    # ---- contemporary glass rooftop extension, set back behind the terrace
    ext = poly.buffer(-4.6)
    if ext.is_empty or ext.geom_type != "Polygon":
        ext = poly.buffer(-2.4)
    G0 = MANSARD_TOP - 0.45
    h.shell("Glass", ext, G0, GLASS_TOP - 0.6)
    NF = 3
    F = (GLASS_TOP - 0.6 - G0) / NF
    for w in h.walls(ext):
        if w.len < 1.2:
            continue
        for f in range(NF):
            z0 = G0 + f * F
            h.pane("GlassBlue" if f == 0 else ("GlassDk" if f % 2 else "Glass"), w, 0, w.len, z0 + 0.08, z0 + F - 0.5, 0.06)
            h.pane("Frame", w, 0, w.len, z0 + F - 0.5, z0 + F - 0.1, 0.11)
            h.pane("Frame", w, 0, w.len, z0 + F - 0.5, z0 + F - 0.1, 0.11)
        nm = max(2, round(w.len / 1.7))
        for i in range(nm + 1):
            ss = w.len * i / nm
            h.pane("White", w, max(0.0, ss - 0.07), min(w.len, ss + 0.07), G0, GLASS_TOP - 0.6, 0.14)
        h.pane("Trim", w, 0, w.len, GLASS_TOP - 1.0, GLASS_TOP - 0.3, 0.26)
    h.lid("Roof", ext, GLASS_TOP - 0.6)
    h.ring("Trim", list(ext.exterior.coords), 0.0, 0.3, GLASS_TOP - 0.7, GLASS_TOP + 0.1)
    c1, u1, L1, W1 = axes(ext)
    v1 = Vector((-u1.y, u1.x))
    for k, (i, j, l, wd, hh) in enumerate(((0.1, 0.05, 4.4, 2.6, 1.8), (-0.22, -0.08, 3.2, 2.0, 1.4))):
        if L1 > 12 and W1 > 8:
            q = c1 + u1 * (L1 * i) + v1 * (W1 * j)
            h.block("Vent", (q.x, q.y), u1, l, wd, GLASS_TOP - 0.6, GLASS_TOP - 0.6 + hh)
            h.block("Solar", (q.x, q.y), u1, l * 0.72, wd * 0.6, GLASS_TOP - 0.6 + hh, GLASS_TOP - 0.6 + hh + 0.12)
    for q in (c1 + u1 * (L1 / 2) + v1 * (W1 / 2), c1 + u1 * (L1 / 2) - v1 * (W1 / 2), c1 - u1 * (L1 / 2) + v1 * (W1 / 2), c1 - u1 * (L1 / 2) - v1 * (W1 / 2)):
        h.box("White", q.x - 0.3, q.x + 0.3, q.y - 0.3, q.y + 0.3, G0, GLASS_TOP + 1.2)


# ============================================================================== the lobby interior
def sofa(b, x0, x1, y, face, fabric="Sofa", cushions=("Cushion", "Cushion2")):
    """A two-seat lobby sofa; face 1 = looking +y, -1 = looking -y."""
    b.box(fabric, x0, x1, y - 0.42, y + 0.42, 0.12, 0.44)
    b.box(fabric, x0, x1, y + face * 0.32, y + face * 0.48, 0.12, 0.86)
    for xe in (x0, x1 - 0.16):
        b.box(fabric, xe, xe + 0.16, y - 0.46, y + 0.46, 0.12, 0.64)
    for k in range(2):
        cx = x0 + 0.2 + (x1 - x0 - 0.56) * k / 1
        b.box(cushions[k % 2], cx, cx + 0.36, y - 0.3 * face + face * 0.0, y + 0.18 * face, 0.44, 0.56)
    for xe in (x0 + 0.08, x1 - 0.14):
        b.box("Wood", xe, xe + 0.06, y - 0.36, y - 0.3, 0.0, 0.12)
        b.box("Wood", xe, xe + 0.06, y + 0.3, y + 0.36, 0.0, 0.12)


def armchair(b, x, y, face, fabric="Sofa2"):
    fx, fy = ((1, 0), (0, 1), (-1, 0), (0, -1))[face]
    def bx(mat, a0, a1, b0, b1, z0, z1):
        xs = sorted((x + fx * a0 - fy * b0, x + fx * a1 - fy * b1))
        ys = sorted((y + fy * a0 + fx * b0, y + fy * a1 + fx * b1))
        b.box(mat, xs[0], xs[1], ys[0], ys[1], z0, z1)
    bx(fabric, -0.38, 0.38, -0.38, 0.38, 0.22, 0.44)
    bx(fabric, -0.38, 0.38, -0.44, -0.28, 0.22, 0.82)
    bx(fabric, -0.46, -0.34, -0.38, 0.38, 0.22, 0.62)
    bx(fabric, 0.34, 0.46, -0.38, 0.38, 0.22, 0.62)
    bx("Wood", -0.38, -0.3, -0.34, -0.26, 0.0, 0.22)
    bx("Wood", 0.3, 0.38, 0.26, 0.34, 0.0, 0.22)


def tree(b, x, y, pot_r=0.55, h=3.2, seed=0):
    b.cyl("Pot", x, y, pot_r, 0.0, 0.72, n=10)
    b.cyl("Soil", x, y, pot_r - 0.08, 0.66, 0.72, n=10)
    b.cyl("Trunk", x, y, 0.1, 0.72, 0.72 + h * 0.62, 0.07, n=6)
    for k in range(4):
        a = seed + k * 1.6
        r = 0.62 + 0.14 * (k % 2)
        cx, cy, cz = x + 0.38 * math.cos(a), y + 0.38 * math.sin(a), 0.72 + h * (0.62 + 0.09 * k)
        b.cyl("Leaf" if k % 2 else "LeafLt", cx, cy, r, cz, cz + 0.72, r * 0.62, n=9)
    b.cyl("LeafLt", x, y, 0.55, 0.72 + h * 0.9, 0.72 + h * 0.9 + 0.6, 0.25, n=9)


def lobby(b):
    """Double-height reception lobby: 18.2 m along Moorgate (y), 17.6 m deep (x), 7.4 m high."""
    X0, X1, Y0, Y1, Z = -7.6, 10.0, -9.1, 9.1, 7.4
    # ---- floor: stone with a darker granite border, a brass inlay line and a rug in the lounge
    b.quad("Floor", [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)])
    for (a0, a1, c0, c1) in ((X0, X0 + 0.55, Y0, Y1), (X1 - 0.55, X1, Y0, Y1), (X0 + 0.55, X1 - 0.55, Y0, Y0 + 0.55), (X0 + 0.55, X1 - 0.55, Y1 - 0.55, Y1)):
        b.box("FloorDk", a0, a1, c0, c1, -0.01, 0.02)
    for (a0, a1, c0, c1) in ((X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y0 + 1.16), (X0 + 1.0, X1 - 1.0, Y1 - 1.16, Y1 - 1.0), (X0 + 1.0, X0 + 1.16, Y0 + 1.16, Y1 - 1.16)):
        b.box("FloorIn", a0, a1, c0, c1, 0.02, 0.035)
    b.box("FloorIn", X0 + 2.0, X0 + 2.16, Y0 + 1.16, Y1 - 1.16, 0.02, 0.035)
    b.box("Rug", 1.2, 7.6, -6.4, 0.4, 0.02, 0.05)
    b.box("FloorIn", 1.45, 7.35, -6.15, 0.15, 0.05, 0.06)
    # ---- walls: stone, with an oak-slat ceiling
    b.box("StoneDk", X0 - 0.5, X0, Y0 - 0.4, Y1 + 0.4, 0, Z + 0.4)          # lift wall (west)
    b.box("Stone", X0, X1 + 0.3, Y0 - 0.45, Y0, 0, Z + 0.4)                 # south wall
    b.box("Stone", X0, X1 + 0.3, Y1, Y1 + 0.45, 0, Z + 0.4)                 # north wall
    # A cutaway: no ceiling or front wall, so the camera looks into the double-height room.
    # A deep oak beam over the lift bank and three rows of suspended linear lights give the height.
    b.box("OakDk", X0, X0 + 1.1, Y0, Y1, Z - 0.45, Z)
    for yy in (-5.6, -2.8, 0.0, 2.8, 5.6):
        b.box("Oak", X0 + 1.1, X0 + 1.3, yy - 0.09, yy + 0.09, Z - 0.65, Z - 0.15)
    for yy in (-4.8, 0.0, 4.8):
        b.box("Dark", -3.6, 5.6, yy - 0.34, yy + 0.34, Z - 0.5, Z - 0.22)
        b.box("LampGlow", -3.5, 5.5, yy - 0.26, yy + 0.26, Z - 0.56, Z - 0.5)
        for xx in (-3.4, 1.0, 5.4):
            b.box("Steel", xx - 0.025, xx + 0.025, yy - 0.025, yy + 0.025, Z - 0.56, Z + 0.7)
    # ---- the lift bank on the back wall: four brushed-steel doors with dark reveals and indicators
    for k in range(4):
        ly = -6.3 + k * 2.9
        b.box("LiftDk", X0, X0 + 0.1, ly - 0.82, ly + 0.82, 0.0, 2.85)
        b.box("Bronzed", X0 + 0.1, X0 + 0.16, ly - 0.66, ly - 0.025, 0.04, 2.68)
        b.box("Bronzed", X0 + 0.1, X0 + 0.16, ly + 0.025, ly + 0.66, 0.04, 2.68)
        b.box("Lift", X0 + 0.16, X0 + 0.19, ly - 0.5, ly - 0.03, 0.1, 2.6)
        b.box("Lift", X0 + 0.16, X0 + 0.19, ly + 0.03, ly + 0.5, 0.1, 2.6)
        b.box("LiftDk", X0, X0 + 0.08, ly - 0.74, ly + 0.74, 2.9, 3.42)
        b.box("LampGlow", X0 + 0.08, X0 + 0.11, ly - 0.3, ly + 0.3, 3.02, 3.28)
        b.box("Bronzed", X0 + 0.0, X0 + 0.09, ly + 0.92, ly + 1.08, 1.05, 1.28)   # call button plate
        b.box("LampGlow", X0 + 0.09, X0 + 0.115, ly + 0.975, ly + 1.025, 1.13, 1.2)
    # ---- feature wall of oak and stone beside the lifts, with a digital building directory
    b.box("Oak", X0, X0 + 0.16, 6.4, 8.6, 0.0, 3.2)
    b.box("StoneDk", X0, X0 + 0.22, 6.4, 8.6, 3.2, Z)
    b.box("Dark", X0 + 0.16, X0 + 0.24, 6.75, 8.25, 1.0, 2.5)
    b.box("ScreenGlow", X0 + 0.24, X0 + 0.27, 6.9, 8.1, 1.15, 2.35)
    for k in range(5):
        b.box("Screen", X0 + 0.27, X0 + 0.285, 7.05, 8.0 if k % 2 else 7.7, 1.38 + k * 0.18, 1.44 + k * 0.18)
    # ---- reception desk in front of the lifts, with a stone front, marble top and a monitor
    b.box("Stone", -3.9, -3.5, -4.6, 2.6, 0.0, 1.08)
    b.box("Marble", -4.05, -3.3, -4.75, 2.75, 1.08, 1.17)
    b.box("Brass", -3.5, -3.46, -4.6, 2.6, 0.0, 0.11)
    b.box("StoneDk", -3.5, -2.7, -4.6, -4.35, 0.0, 1.08)
    b.box("Oak", -4.9, -4.35, 1.2, 2.4, 0.0, 1.1)
    b.box("Dark", -3.72, -3.6, -1.35, -0.55, 1.24, 1.72)
    b.box("Screen", -3.72, -3.66, -1.28, -0.62, 1.3, 1.66)
    b.box("Dark", -3.72, -3.6, -0.3, 0.2, 1.24, 1.5)
    b.box("LampGlow", -3.36, -3.3, -3.9, -3.5, 1.17, 1.5)
    b.box("Steel", -3.33, -3.3, -3.7, -3.7 + 0.001, 1.17, 1.3)
    # ---- speed gates: a row of brass pedestals with glass wings across the lobby
    for k in range(6):
        gy = -4.3 + k * 1.72
        b.box("Brass", 1.4, 1.86, gy - 0.11, gy + 0.11, 0.0, 1.02)
        b.box("Dark", 1.4, 1.86, gy - 0.12, gy + 0.12, 1.02, 1.07)
        b.box("LampGlow", 1.5, 1.76, gy - 0.045, gy + 0.045, 1.07, 1.085)
        if k < 5:
            b.box("Glass", 1.6, 1.66, gy + 0.12, gy + 0.86, 0.32, 1.0)
            b.box("Steel", 1.59, 1.67, gy + 0.12, gy + 0.86, 1.0, 1.04)
    # ---- the frontage onto Moorgate, cut away: bronze threshold, corner posts and the exit door
    b.box("Bronze", X1 - 0.16, X1 + 0.08, Y0, Y1, 0.0, 0.14)
    for gy in (Y0 + 0.18, Y1 - 0.18, -5.9, 5.9):
        b.box("Bronze", X1 - 0.12, X1 + 0.08, gy - 0.11, gy + 0.11, 0.0, Z)
    for gy in (Y0 + 0.18, Y1 - 0.18):
        b.box("Glass", X1 - 0.06, X1, gy + 0.11, gy + (0.6 if gy < 0 else -0.6), 0.4, 2.6)
    # the exit door back to the map, standing in the middle of the frontage
    b.doorway(X1 - 0.2, 0.0, "v", 1.2, 3.3, glow="ExitGlow", glass="ExitGlass", t=0.22, d=0.18, z=0.0)
    # ---- mezzanine along the north wall, steel columns, glass balustrade and a stair
    b.box("Marble", X0, 2.6, 6.3, Y1, 3.62, 3.86)
    b.box("Oak", X0, 2.6, 6.3, 6.5, 3.86, 4.06)
    b.box("Glass", X0 + 0.1, 2.5, 6.44, 6.5, 4.06, 5.18)
    b.box("Steel", X0 + 0.1, 2.6, 6.42, 6.52, 5.18, 5.26)
    for xx in (-5.2, -1.4, 2.4):
        b.box("Bronzed", xx - 0.07, xx + 0.07, 6.36, 6.5, 3.86, 5.18)
    for xx in (-4.6, 1.6):
        b.box("Bronzed", xx - 0.11, xx + 0.11, 6.7, 6.92, 0.0, 3.62)
    for k in range(10):
        sy = 3.2 + k * 0.31
        b.box("Marble", -7.2, -5.9, sy, sy + 0.32, 0.0, 0.19 + k * 0.365)
    b.box("Glass", -7.2, -5.9, 3.2, 3.24, 0.9, 2.4)
    # ---- lounge in front of the glazing: sofas, armchairs, coffee table, floor lamp and trees
    sofa(b, 2.2, 5.4, -3.6, -1, "Sofa", ("Cushion", "Cushion2"))
    sofa(b, 2.2, 5.4, -6.0, 1, "Sofa2", ("Cushion2", "Cushion"))
    armchair(b, 6.7, -5.6, 2, "Sofa2")
    armchair(b, 6.7, -4.0, 2, "Sofa")
    b.box("Wood", 3.6, 5.6, -5.25, -4.35, 0.34, 0.4)
    b.box("Wood", 3.75, 3.85, -5.15, -5.05, 0.0, 0.34)
    b.box("Wood", 5.35, 5.45, -5.15, -5.05, 0.0, 0.34)
    b.box("Wood", 3.75, 3.85, -4.55, -4.45, 0.0, 0.34)
    b.box("Wood", 5.35, 5.45, -4.55, -4.45, 0.0, 0.34)
    b.box("Marble", 4.1, 4.5, -4.95, -4.65, 0.4, 0.5)
    b.box("Art2", 4.15, 4.45, -4.9, -4.7, 0.5, 0.62)
    b.box("Steel", 7.0, 7.04, 1.4, 1.44, 0.0, 1.9)
    b.cyl("Lamp", 7.02, 1.42, 0.36, 1.86, 2.24, 0.24, n=10)
    b.cyl("LampGlow", 7.02, 1.42, 0.22, 2.24, 2.36, 0.14, n=10)
    tree(b, 8.2, -7.4, seed=0.4)
    tree(b, 8.2, 6.9, seed=2.1)
    tree(b, -0.4, 7.7, seed=3.3, h=2.6)
    # ---- north wall art: three big panels over the mezzanine, and sconces on both walls
    for k, (mat, x0) in enumerate((("Art", -4.8), ("Art2", -2.6), ("Art3", -0.4))):
        b.box("Dark", x0 - 0.08, x0 + 1.82, Y1 - 0.12, Y1 - 0.02, 4.6, 6.6)
        b.box(mat, x0, x0 + 1.74, Y1 - 0.14, Y1 - 0.09, 4.68, 6.52)
    for xx in (-3.2, 1.8):
        b.box("Brass", xx - 0.3, xx + 0.3, Y0 + 0.0, Y0 + 0.12, 2.4, 2.46)
        b.box("LampGlow", xx - 0.22, xx + 0.22, Y0 + 0.06, Y0 + 0.18, 2.52, 2.86)
    # visitors: two simple figures waiting by reception
    for (px, py, coat) in ((-1.6, 1.2, "Art2"), (0.4, 3.4, "Sofa2")):
        b.cyl(coat, px, py, 0.24, 0.82, 1.62, 0.2, n=8)
        b.cyl("Dark", px, py, 0.17, 0.0, 0.84, 0.14, n=8)
        b.cyl("Stone", px, py, 0.13, 1.68, 1.94, 0.12, n=8)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(REPO, "public", "models")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    poly, at = site()
    h = base(**COLS)
    exterior(h, poly)
    ext = h.finish(MODEL, "LO_", (at[1], at[0]))
    for mat in ext.data.materials:
        k = WALK_GLOW.get(mat.name[3:].split(".")[0])
        if k:
            node = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            node.inputs["Emission Color"].default_value = node.inputs["Base Color"].default_value
            node.inputs["Emission Strength"].default_value = k
    b = M(mats(LOBBY_COLS))
    lobby(b)
    inn = b.make("LOI_", "MoorgateLobbyInterior", 0.0, 0.0)
    for ob in (ext, inn):
        ob.data.calc_loop_triangles()
        print(ob.name, len(ob.data.loop_triangles), "triangles")
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, MODEL + ".glb"), export_format="GLB", use_selection=True)


if __name__ == "__main__":
    main()
