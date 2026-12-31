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
H = 35.4  # parapet height of the nine-storey block (m)
TOP = 34.4
MANSARD = 38.6

# Exterior palette: Portland stone front, lighter new stone above, bronze frames, slate roof.
COLS = dict(Stone="e3dccd", Stone2="ebe5d8", StoneDk="c2b8a3", Trim="f2ede1", Frame="f7f3e9", Bronze="4a4033",
            Glass="31566b", GlassBlue="6f99b0", GlassDk="26414f", Slate="555f66", Lead="6c777d", Roof="7c8387",
            Vent="a6aaa8", Duct="9aa1a2", Dark="23282c", Board="f3efe4", Letters="2a2f36", EnterGlass="4ab0ff",
            EnterGlow="ffd070", ExitGlass="4ab0ff", ExitGlow="ffd070", Leaf="4c7a4a", LeafLt="6c9a5c", Wood="8e6e4f")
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
    walls = None
    # lower Portland-stone storeys (ground to 4th floor) and the newer stone above
    h.shell("Stone", poly, 0, 18.0)
    h.shell("Stone2", poly, 18.0, TOP)
    walls = h.walls(poly)
    wf = front_wall(walls)
    # string courses, plinth and cornices round the whole block
    h.ring("StoneDk", poly.exterior.coords[:], -0.35, 0.0, 0.0, 0.9)
    for z0, z1, out in ((5.7, 6.2, 0.22), (17.6, 18.3, 0.3), (TOP - 0.45, TOP + 0.35, 0.45), (TOP - 3.6, TOP - 3.2, 0.18)):
        h.ring("Trim", poly.exterior.coords[:], 0.0, 0.34, z0, z1)
        for w in walls:
            if w.len > 2.0:
                h.pane("Trim", w, 0, w.len, z0, z1, out)
    for w in walls:
        if w.len < 1.4:
            continue
        front = w is wf
        # ground floor: tall bronze-framed windows in stone piers, except the glazed reception on the front
        nb = max(1, round(w.len / 3.8))
        for i in range(nb):
            a, b = w.len * i / nb, w.len * (i + 1) / nb
            mid = (a + b) / 2
            h.pane("Stone2", w, a + 0.42, a + 0.62, 0.9, 5.7, 0.09)
            if front and abs(mid - w.len / 2) < min(w.len * 0.36, 8.5):
                continue  # the double-height glazed reception goes here (below)
            h.pane("Bronze", w, a + 0.75, b - 0.45, 0.95, 5.2, 0.07)
            h.pane("GlassDk" if i % 2 else "Glass", w, a + 0.9, b - 0.6, 1.15, 5.0, 0.1)
            h.pane("Bronze", w, mid - 0.05, mid + 0.05, 1.15, 5.0, 0.14)
        # floors 1-3 (z 6.2 to 17.6): classical sash windows with stone surrounds
        for f in range(3):
            z0 = 6.9 + f * 3.85
            z1 = z0 + 2.5
            for i in range(nb):
                a, b = w.len * i / nb, w.len * (i + 1) / nb
                mid = (a + b) / 2
                h.pane("Trim", w, mid - 1.12, mid + 1.12, z0 - 0.3, z1 + 0.35, 0.07)
                h.pane("StoneDk", w, mid - 1.24, mid + 1.24, z1 + 0.32, z1 + 0.52, 0.14)
                h.pane("Frame", w, mid - 0.86, mid + 0.86, z0, z1, 0.1)
                h.pane("GlassDk" if (i + f) % 3 == 0 else "Glass", w, mid - 0.76, mid + 0.76, z0 + 0.08, z1 - 0.08, 0.13)
                h.pane("Frame", w, mid - 0.05, mid + 0.05, z0 + 0.08, z1 - 0.08, 0.16)
                h.pane("Frame", w, mid - 0.76, mid + 0.76, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, 0.16)
        # floors 4-8 (18.0 to 34.4): larger modern windows between slim stone piers
        for f in range(4):
            z0 = 18.9 + f * 3.85
            z1 = z0 + 2.75
            for i in range(nb):
                a, b = w.len * i / nb, w.len * (i + 1) / nb
                h.pane("StoneDk", w, a + 0.45, a + 0.58, z0 - 0.2, z1 + 0.2, 0.08)
                h.pane("Frame", w, a + 1.0, b - 0.9, z0 - 0.05, z1 + 0.05, 0.07)
                h.pane("GlassBlue" if (i + f) % 3 == 0 else "Glass", w, a + 1.1, b - 1.0, z0 + 0.05, z1 - 0.05, 0.1)
                nm = max(1, round((b - a - 2.1) / 1.5))
                for k in range(1, nm + 1):
                    ss = a + 1.1 + (b - a - 2.1) * k / (nm + 1)
                    h.pane("Frame", w, ss - 0.045, ss + 0.045, z0 + 0.05, z1 - 0.05, 0.13)
        # vertical stone piers at the corners
        for ss in (0.32, w.len - 0.32):
            h.pane("Stone2", w, max(0.0, ss - 0.32), min(w.len, ss + 0.32), 0.9, TOP - 0.4, 0.11)
    # ---- the Moorgate front: double-height glazed reception, bronze mullions, canopy and name
    sc = wf.len / 2
    gw = min(wf.len * 0.36, 8.4)
    h.pane("Bronze", wf, sc - gw, sc + gw, 0.3, 5.65, 0.12)
    nm = max(4, round((2 * gw) / 1.9))
    for i in range(nm + 1):
        ss = sc - gw + 2 * gw * i / nm
        h.pane("Bronze", wf, ss - 0.09, ss + 0.09, 0.3, 5.65, 0.19)
    h.pane("GlassBlue", wf, sc - gw + 0.1, sc + gw - 0.1, 0.45, 4.75, 0.17)
    h.pane("Glass", wf, sc - gw + 0.1, sc + gw - 0.1, 4.75, 5.55, 0.17)
    h.pane("Bronze", wf, sc - gw + 0.1, sc + gw - 0.1, 4.72, 4.82, 0.2)
    # glowing revolving-door entrance (Enter materials: click to see the lobby)
    h.pane("EnterGlow", wf, sc - 1.9, sc + 1.9, 0.12, 3.9, 0.26)
    h.pane("EnterGlass", wf, sc - 1.72, sc + 1.72, 0.26, 3.76, 0.3)
    h.pane("Bronze", wf, sc - 0.07, sc + 0.07, 0.26, 3.76, 0.34)
    h.pane("Bronze", wf, sc - 0.55, sc - 0.41, 0.26, 3.76, 0.34)
    h.pane("Bronze", wf, sc + 0.41, sc + 0.55, 0.26, 3.76, 0.34)
    # flat bronze canopy over the entrance with the name on its fascia
    h.pane("Trim", wf, sc - gw - 0.5, sc + gw + 0.5, 5.72, 6.15, 0.95)
    h.pane("Bronze", wf, sc - gw - 0.5, sc + gw + 0.5, 6.15, 6.42, 1.02)
    h.pane("Board", wf, sc - gw + 0.4, sc + gw - 0.4, 15.1, 16.25, 0.16)
    h.text(wf, sc, 15.32, 0.82, "8-10 MOORGATE", "Letters", 0.2, most=min(2 * gw - 1.8, 11.0))
    # two bronze lanterns flanking the door
    for dx in (-(gw + 0.1), gw + 0.1):
        h.pane("Bronze", wf, sc + dx - 0.05, sc + dx + 0.05, 3.0, 4.6, 0.36)
        h.pane("EnterGlow", wf, sc + dx - 0.2, sc + dx + 0.2, 3.25, 3.85, 0.34)
    # ---- set-back terrace on the Moorgate side at the sixth floor, with glass balustrade and planting
    tw = gw + 1.6
    h.pane("Trim", wf, sc - tw, sc + tw, 26.35, 26.6, 3.2)
    h.pane("GlassBlue", wf, sc - tw, sc + tw, 26.6, 27.62, 3.14)
    h.pane("Steel" if "Steel" in h.names else "Bronze", wf, sc - tw, sc + tw, 27.6, 27.72, 3.16)
    for k in range(7):
        sx = sc - tw + 0.5 + (2 * tw - 1.0) * k / 6
        h.pane("Oak" if "Oak" in h.names else "Wood", wf, sx - 0.42, sx + 0.42, 26.6, 27.15, 2.75)
        h.pane("Leaf" if sx % 2 else "LeafLt", wf, sx - 0.55, sx + 0.55, 27.15, 27.65, 2.72)
    # ---- parapet and the slate mansard roof with dormers and roof plant
    h.ring("Trim", poly.exterior.coords[:], 0.0, 0.42, TOP - 0.15, TOP + 0.85)
    h.lid("Roof", poly, TOP + 0.5)
    inner = poly.buffer(-1.6)
    if not inner.is_empty and inner.geom_type == "Polygon":
        h.prism("Slate", list(inner.exterior.coords)[:-1], TOP + 0.55, MANSARD - 1.0)
        h.prism("Lead", list(inner.buffer(-0.5).exterior.coords)[:-1], MANSARD - 1.0, MANSARD - 0.35) if not inner.buffer(-0.5).is_empty else None
        h.ring("Lead", list(inner.exterior.coords), 0.0, 0.3, MANSARD - 1.15, MANSARD - 0.5)
    for i in range(nb_front := max(3, round(wf.len / 4.2))):
        sx = wf.len * (i + 0.5) / nb_front
        h.pane("Lead", wf, sx - 1.0, sx + 1.0, 35.2, 37.1, -1.25)
        h.pane("Frame", wf, sx - 0.78, sx + 0.78, 35.5, 36.8, -1.18)
        h.pane("GlassDk", wf, sx - 0.68, sx + 0.68, 35.6, 36.7, -1.12)
        h.pane("Frame", wf, sx - 0.04, sx + 0.04, 35.6, 36.7, -1.08)
    c, u, long, wide = axes(poly)
    v = Vector((-u.y, u.x))
    for k, (i, j, l, wd, hh) in enumerate(((0.16, 0.1, 5.0, 3.2, 2.0), (-0.2, -0.14, 3.8, 2.6, 1.6), (0.0, 0.26, 3.0, 2.2, 1.3))):
        q = c + u * (long * i) + v * (wide * j)
        h.block("Vent", (q.x, q.y), u, l, wd, MANSARD - 0.4, MANSARD - 0.4 + hh)
        h.block("Dark", (q.x, q.y), u, l * 0.72, wd * 0.6, MANSARD - 0.4 + hh, MANSARD - 0.4 + hh + 0.12)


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
