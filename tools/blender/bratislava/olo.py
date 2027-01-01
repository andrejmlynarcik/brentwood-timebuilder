"""OLO, Odvoz a likvidácia odpadu (plot 1042099, Ivánska cesta 22, Bratislava), from the
January 2027 Google Street View (reference only) and satellite view: a three-storey flat-roofed
head office and customer centre. The top floor is pale grey panel cladding with ribbon windows;
the lower two floors are warm OLO yellow with regular windows; a tall yellow tower element
stands proud of the south-west front with the dark letters O L O stacked vertically, above the
glazed entrance. The flat roof carries small hatches and vents.
Usage: blender --background --python tools/blender/bratislava/olo.py -- <raw folder>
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
from sustekova import GLOW, plot_shape  # noqa: E402

PLOT = 1042099

COLS = {
    "Wall": "d9dde2", "Wall2": "c6cbd0", "Trim": "f4f3ef", "Frame": "fbfaf7", "White": "f7f5ef",
    "Yellow": "f0b133", "Yellow2": "e4a22a", "YellowDk": "c98b22", "Plinth": "8d8a84",
    "Glass": "3a5768", "GlassDk": "29414f", "GlassBlue": "6f96aa", "ShopCool": "9fc4d2",
    "Dark": "26292c", "Letters": "25272a", "Roof": "8f9496", "Slab": "e9eaeb", "Vent": "a9adaa",
    "Duct": "9aa0a3", "Metal": "9aa1a3", "Green": "5d8a4a", "Board": "f4f1ea", "Blue": "1f56a6",
    "Red": "c5392f", "Door": "586266", "Steel": "9aa3a8",
}
GLOW_ON = {**GLOW, "Glass": 0.05, "GlassDk": 0.04, "ShopCool": 0.16, "Letters": 0.06, "Board": 0.04}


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


def window(h, w, sc, wide, z0, z1, frame="Frame", glass="Glass", d=0.07, trim="Trim", sill=True, mull=True):
    a, b = sc - wide / 2, sc + wide / 2
    h.pane(frame, w, a - 0.07, b + 0.07, z0 - 0.07, z1 + 0.07, d)
    h.pane(glass, w, a, b, z0, z1, d + 0.04)
    if mull:
        h.pane(frame, w, sc - 0.035, sc + 0.035, z0, z1, d + 0.07)
    if sill:
        h.pane(trim, w, a - 0.15, b + 0.15, z0 - 0.2, z0 - 0.08, d + 0.12)


def build(h, s):
    p = plan(s, least=0.1)
    H = float(s.get("h") or 10.4)
    c, u, L, W = axes(p)
    f = Frame(c, u, L, W)
    # v points north-west; the front (parking and Ivánska cesta side) is -v, at b = -W/2.
    Bf = -W / 2
    zb, zt = 6.45, 9.75   # top of the yellow two-storey band and of the grey upper floor
    # body shells by band
    h.shell("Yellow", p, 0.0, zb)
    h.shell("Wall", p, zb, zt)
    walls = h.walls(p)
    # find the front wall (long wall facing -v) and the tower bay from the outline notch (a -0.2..3.7)
    front = max(walls, key=lambda w: w.n.x * (-f.vx) + w.n.y * (-f.vy) + 0.002 * w.len)
    for w in walls:
        if w.len < 0.8:
            continue
        is_front = w is front
        # grounding plinth and string courses
        h.pane("Plinth", w, 0, w.len, 0, 0.45, 0.1)
        h.pane("Trim", w, 0, w.len, 3.25, 3.45, 0.12)
        h.pane("Trim", w, 0, w.len, zb - 0.16, zb + 0.1, 0.15)
        h.pane("Trim", w, 0, w.len, zt - 0.28, zt + 0.08, 0.22)
        # ---- yellow lower two floors: regular windows every ~2.9 m
        n = max(2, round(w.len / 2.9))
        bwid = w.len / n
        for i in range(n):
            sc = (i + 0.5) * bwid
            for z0, z1, g in ((0.95, 2.45, "Glass"), (4.05, 5.6, "Glass" if i % 3 else "GlassDk")):
                window(h, w, sc, bwid * 0.48, z0, z1, glass=g)
        # vertical panel joints on the yellow band
        for i in range(1, n):
            ss = i * bwid
            h.pane("YellowDk", w, ss - 0.035, ss + 0.035, 3.45, zb - 0.16, 0.09)
        # ---- pale grey top floor: continuous ribbon windows with white mullions and panel seams
        ins = 0.5 if w.len > 8 else 0.35
        h.pane("Frame", w, ins, w.len - ins, 7.05, 8.75, 0.08)
        h.pane("Glass" if not is_front else "GlassBlue", w, ins + 0.1, w.len - ins - 0.1, 7.17, 8.63, 0.12)
        nm = max(2, round((w.len - 2 * ins) / 1.35))
        for i in range(nm + 1):
            ss = ins + (w.len - 2 * ins) * i / nm
            h.pane("Frame", w, max(ins - 0.05, ss - 0.055), min(w.len - ins + 0.05, ss + 0.055), 7.05, 8.75, 0.18)
        for zz in (7.08, 8.72):
            h.pane("Frame", w, ins, w.len - ins, zz - 0.03, zz + 0.03, 0.17)
        np_ = max(3, round(w.len / 2.4))
        for i in range(np_ + 1):
            ss = w.len * i / np_
            h.pane("Wall2", w, max(0.0, ss - 0.04), min(w.len, ss + 0.04), zb + 0.1, 7.05, 0.075)
            h.pane("Wall2", w, max(0.0, ss - 0.04), min(w.len, ss + 0.04), 8.75, zt - 0.28, 0.075)
        # projecting cornice slab under the parapet
        h.pane("Wall", w, -0.1, w.len + 0.1, zt - 0.05, zt + 0.45, 0.36)
        h.pane("Trim", w, -0.16, w.len + 0.16, zt + 0.4, zt + 0.62, 0.42)
    # ---- the projecting OLO tower on the front, at the outline notch a -0.2..3.7
    a0, a1 = -0.2, 3.7
    am = (a0 + a1) / 2
    bt0, bt1 = Bf - 1.0, Bf + 0.1
    h.prism("Yellow", f.rect(a0, a1, bt0, bt1), 0.15, 11.15)
    h.prism("Yellow2", f.rect(a0 - 0.08, a1 + 0.08, bt0 - 0.08, Bf - 0.2), 11.15, 11.35)
    h.prism("Trim", f.rect(a0 - 0.14, a1 + 0.14, bt0 - 0.14, Bf - 0.1), 11.35, 11.55)
    tw = h.wall(f.p(a0, bt0)[:2], f.p(a1, bt0)[:2])
    if tw.n.x * (-f.vx) + tw.n.y * (-f.vy) < 0:
        tw = h.wall(f.p(a1, bt0)[:2], f.p(a0, bt0)[:2])
    for word, zc in (("O", 8.35), ("L", 6.65), ("O", 4.95)):
        h.text(tw, tw.len / 2, zc, 1.35, word, "Letters", 0.12)
    # entrance at the tower base: white frame, glazed double door, yellow canopy slab
    h.pane("Frame", tw, 0.55, tw.len - 0.55, 0.15, 2.95, 0.08)
    h.pane("GlassDk", tw, 0.7, tw.len / 2 - 0.06, 0.22, 2.8, 0.13)
    h.pane("GlassDk", tw, tw.len / 2 + 0.06, tw.len - 0.7, 0.22, 2.8, 0.13)
    h.pane("ShopCool", tw, 0.85, tw.len / 2 - 0.2, 1.45, 2.72, 0.17)
    h.pane("ShopCool", tw, tw.len / 2 + 0.2, tw.len - 0.85, 1.45, 2.72, 0.17)
    h.pane("Frame", tw, tw.len / 2 - 0.06, tw.len / 2 + 0.06, 0.22, 2.8, 0.2)
    h.pane("Yellow2", tw, -0.2, tw.len + 0.2, 3.0, 3.22, 0.55)
    h.pane("Trim", tw, -0.25, tw.len + 0.25, 3.22, 3.34, 0.6)
    # small white OLO fascia above the door
    h.pane("Dark", tw, 0.85, tw.len - 0.85, 3.55, 4.2, 0.1)
    h.text(tw, tw.len / 2, 3.7, 0.42, "OLO", "Letters", 0.16)
    # ---- roof: flat membrane, parapet, small plant and hatches
    h.lid("Roof", p, zt + 0.6)
    h.ring("Trim", p.exterior.coords[:], 0, 0.35, zt + 0.55, zt + 1.0)
    h.ring("Wall", p.exterior.coords[:], -0.16, 0.05, zt + 0.42, zt + 0.6)
    c0 = p.representative_point()
    for k, (dx, dy, lx, ly, hh, mat) in enumerate(((-5.0, 1.5, 3.2, 2.4, 0.9, "Vent"), (4.0, -0.5, 2.2, 1.8, 0.7, "Duct"),
                                                   (10.0, 2.0, 2.4, 1.6, 0.6, "Vent"), (-12.0, -0.5, 1.8, 1.6, 0.55, "Duct"))):
        x, y = c0.x + dx, c0.y + dy
        h.box(mat, x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2, zt + 0.6, zt + 0.6 + hh)
        h.box("Metal", x - lx / 2 - 0.08, x + lx / 2 + 0.08, y - ly / 2 - 0.08, y + ly / 2 + 0.08, zt + 0.6 + hh, zt + 0.72 + hh)
    # rear service door and wall boxes on the back wall
    back = max(walls, key=lambda w: w.n.x * f.vx + w.n.y * f.vy)
    if back.len > 6:
        h.pane("Dark", back, back.len * 0.5 - 0.7, back.len * 0.5 + 0.7, 0.1, 2.5, 0.12)
        h.pane("Frame", back, back.len * 0.5 - 0.82, back.len * 0.5 + 0.82, 0.1, 2.62, 0.16)
        h.pane("Vent", back, back.len * 0.25 - 0.5, back.len * 0.25 + 0.5, 1.2, 1.9, 0.25)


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
