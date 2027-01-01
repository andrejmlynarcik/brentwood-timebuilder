"""Špep likvidácia odpadu (plot 1071421, Bratislava), from the January 2027 satellite view and
Street View (reference only): a long single-storey grey corrugated-steel workshop shed with a
shallow gable roof, pale roof-light strips and roller shutter doors, standing in the company's
yard of skips and scrap. The shed fills its own plot outline.
Usage: blender --background --python tools/blender/bratislava/spep.py -- <raw folder>
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from sustekova import GLOW, plot_shape  # noqa: E402

PLOT = 1071421
COLS = {
    "Wall": "5d6670", "Wall2": "4a525a", "WallLt": "77818a", "Trim": "e6e4de", "Frame": "f3f1eb",
    "Roof": "6b7075", "RoofDk": "555a5e", "RoofLt": "8a9094", "Glass": "3a5362", "GlassDk": "2a3f4b",
    "GlassLt": "b6c8cf", "ShopCool": "9fc0cc", "Plinth": "77736c", "Dark": "262a2d", "Door": "8a9195",
    "Steel": "8d9599", "Board": "254b38", "Letters": "f7f5ef", "Rust": "875b3d", "Yellow": "d9aa2f",
    "Blue": "2f5f95", "Green": "3b7a4f", "Vent": "a9adaa", "Metal": "9aa1a3",
}
GLOW_ON = {**GLOW, "Glass": 0.04, "GlassDk": 0.03, "ShopCool": 0.12, "Letters": 0.12, "GlassLt": 0.05}


class Frame:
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


def face2(h, mat, pts, out=(0.0, 0.0, 1.0)):
    h.face(mat, list(pts), out)
    h.face(mat, list(reversed(pts)), (-out[0], -out[1], -out[2]))


def side_facing(h, f, b, a0, a1, tx, ty):
    p1, p2 = f.p(a0, b)[:2], f.p(a1, b)[:2]
    w = h.wall(p1, p2)
    if w.n.x * tx + w.n.y * ty < 0:
        w = h.wall(p2, p1)
    return w


def wall_facing(h, f, a, b0, b1, tx, ty):
    p1, p2 = f.p(a, b0)[:2], f.p(a, b1)[:2]
    w = h.wall(p1, p2)
    if w.n.x * tx + w.n.y * ty < 0:
        w = h.wall(p2, p1)
    return w


def build(h, s):
    p = plan(s, least=0.1)
    c, u, L, W = axes(p)
    f = Frame(c, u, L, W)
    A0, A1 = -L / 2 + 0.25, L / 2 - 0.25
    B0, B1 = -W / 2 + 0.2, W / 2 - 0.2
    Hw, Hr, Bm = 5.4, 7.3, (B0 + B1) / 2
    h.prism("Plinth", f.rect(A0, A1, B0, B1), 0, 0.25)
    h.shell("Wall", Polygon(f.rect(A0, A1, B0, B1)), 0, Hw)
    walls = [
        (side_facing(h, f, B0, A0, A1, -f.vx, -f.vy), A1 - A0),
        (side_facing(h, f, B1, A0, A1, f.vx, f.vy), A1 - A0),
        (wall_facing(h, f, A0, B0, B1, -f.ux, -f.uy), B1 - B0),
        (wall_facing(h, f, A1, B0, B1, f.ux, f.uy), B1 - B0),
    ]
    for wi, (w, span) in enumerate(walls):
        n = max(3, round(span / 0.75))
        for i in range(n + 1):
            ss = span * i / n
            h.pane("WallLt" if i % 3 else "Wall2", w, max(0, ss - 0.05), min(span, ss + 0.05), 0.2, Hw, 0.06)
        h.pane("Trim", w, 0, span, Hw - 0.32, Hw - 0.08, 0.14)
        h.pane("Rust", w, span * 0.14, span * 0.17, 0.3, Hw - 0.4, 0.075)
        h.pane("Rust", w, span * 0.71, span * 0.73, 0.3, Hw - 0.4, 0.075)
    # gables and shallow gable roof with pale lights
    for sa, sgn in ((A0, -1), (A1, 1)):
        face2(h, "Wall2", [f.p(sa, B0, Hw), f.p(sa, B1, Hw), f.p(sa, Bm, Hr)], (f.ux * sgn, f.uy * sgn, 0))
    for sb in (-1, 1):
        be = B0 if sb < 0 else B1
        face2(h, "Roof", [f.p(A0 - 0.3, be - sb * 0.2, Hw - 0.1), f.p(A1 + 0.3, be - sb * 0.2, Hw - 0.1),
                          f.p(A1 + 0.3, Bm, Hr + 0.08), f.p(A0 - 0.3, Bm, Hr + 0.08)], (0, sb, 1))
        nr = max(6, round((A1 - A0 + 0.6) / 0.75))
        for i in range(nr + 1):
            aa = A0 - 0.3 + (A1 - A0 + 0.6) * i / nr
            face2(h, "RoofDk", [f.p(aa - 0.035, be - sb * 0.15, Hw - 0.05), f.p(aa + 0.035, be - sb * 0.15, Hw - 0.05),
                                f.p(aa + 0.035, Bm, Hr + 0.12), f.p(aa - 0.035, Bm, Hr + 0.12)])
        for k in range(3):
            ac = A0 + (A1 - A0) * (0.25 + 0.25 * k)
            t0, t1 = 0.25, 0.55
            aa0, aa1 = ac - 1.8, ac + 1.8
            face2(h, "GlassLt", [f.p(aa0, be + (Bm - be) * t0, Hw + (Hr - Hw) * t0 + 0.08),
                                 f.p(aa1, be + (Bm - be) * t0, Hw + (Hr - Hw) * t0 + 0.08),
                                 f.p(aa1, be + (Bm - be) * t1, Hw + (Hr - Hw) * t1 + 0.08),
                                 f.p(aa0, be + (Bm - be) * t1, Hw + (Hr - Hw) * t1 + 0.08)])
    face2(h, "RoofDk", [f.p(A0 - 0.35, Bm - 0.25, Hr + 0.14), f.p(A1 + 0.35, Bm - 0.25, Hr + 0.14),
                        f.p(A1 + 0.35, Bm + 0.25, Hr + 0.14), f.p(A0 - 0.35, Bm + 0.25, Hr + 0.14)])
    # front wall (yard side): two roller shutter doors, side door, sign
    fw, span = walls[0]
    for sc in (5.0, 12.0, 19.0, 25.5):
        h.pane("Dark", fw, sc - 1.7, sc + 1.7, 0.0, 3.5, 0.1)
        for k in range(8):
            zz = 0.14 + k * 0.41
            h.pane("Door" if k % 2 else "WallLt", fw, sc - 1.7, sc + 1.7, zz, zz + 0.26, 0.14)
        h.pane("Trim", fw, sc - 1.85, sc + 1.85, 3.45, 3.68, 0.2)
        h.pane("Yellow", fw, sc - 1.85, sc - 1.68, 0.0, 3.45, 0.17)
        h.pane("Yellow", fw, sc + 1.68, sc + 1.85, 0.0, 3.45, 0.17)
    h.pane("Board", fw, 8.3, 16.2, 4.15, 4.8, 0.18)
    h.text(fw, 12.25, 4.28, 0.44, "ŠPEP LIKVIDÁCIA ODPADU", "Letters", 0.26, most=7.4)
    bw, _bspan = walls[1]
    h.pane("Frame", bw, 9.5, 10.6, 0.05, 2.3, 0.1)
    h.pane("Door", bw, 9.6, 10.5, 0.08, 2.2, 0.14)
    for sc in (4.0, 16.0, 22.0):
        h.pane("Frame", bw, sc - 0.8, sc + 0.8, 1.35, 2.45, 0.08)
        h.pane("Glass", bw, sc - 0.66, sc + 0.66, 1.48, 2.32, 0.12)
    # roof vents and a small external bin store sign by the side
    for aa in (-8.0, 2.0, 11.0):
        x, y, _ = f.p(aa, Bm, 0)
        h.box("Vent", x - 0.6, x + 0.6, y - 0.5, y + 0.5, Hr + 0.1, Hr + 0.65)
        h.box("Metal", x - 0.7, x + 0.7, y - 0.6, y + 0.6, Hr + 0.65, Hr + 0.78)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(HERE, "..", "..", "..", "public", "models")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PLOT)
    h = House(**COLS)
    build(h, s)
    export(h, f"ba_{PLOT}", s["c"], out, GLOW_ON)
    print("OK", f"ba_{PLOT}")


if __name__ == "__main__":
    main()
