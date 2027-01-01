"""Grove Farm recycling centre and scrapyard, Brook Street, Brentwood (plot 22005), from the
January 2027 Google Street View (reference only, seen from the A127 / Brook Street) and satellite
view: a dark blue-grey corrugated steel shed with a shallow dark grey gable roof with pale roof
lights, roller shutter loading doors and a green sign, beside an open yard of skip and scrap
containers, crushed-car cubes, scrap heaps, a small blue office cabin, a weighbridge plate and an
orange material handler. The yard belongs to the licensed scrap-metal site and skip hire at Grove
Farm (South East Metals and RJ Waste).
Usage: blender --background --python tools/blender/waste/grovefarm.py -- <raw folder>
"""
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BRAT = os.path.abspath(os.path.join(HERE, "..", "bratislava"))
if BRAT not in sys.path:
    sys.path.insert(0, BRAT)
import kit  # noqa: E402

kit.KX, kit.KY = 69200, 110540  # Brentwood's metres per degree
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from sustekova import GLOW  # noqa: E402

PLOT = 22005
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

COLS = {
    "Wall": "55626c", "Wall2": "46525b", "WallLt": "6d7b84", "Trim": "eceae4", "Frame": "f4f2ec",
    "Roof": "4d5457", "RoofDk": "3d4446", "RoofLt": "737c7e", "Glass": "385363", "GlassDk": "263b47",
    "GlassLt": "b9cfd8", "ShopCool": "9fc4d2", "Plinth": "6e6b66", "Pave": "9b958c", "Yard": "8a8379",
    "Hero": "8f2f28", "Green": "2f6b45", "GreenLt": "3f8a56", "Yellow": "e2b234", "Blue": "2b5f9a",
    "BlueLt": "5b85b5", "Orange": "e07a26", "Dark": "23272a", "Steel": "8c9498", "Metal": "9aa1a3",
    "Rust": "8a5a3a", "CarRed": "b94034", "CarBlue": "4a6f96", "CarWhite": "d9d8d2", "CarSilver": "a9adb0",
    "Board": "1f4a33", "Letters": "f7f5ef", "Vent": "a9adaa", "Duct": "9aa0a3", "Leaf": "4e7a44",
    "Door": "7d8588", "Scrap": "6e6a64", "ScrapDk": "54504b", "Tyre": "2a2c2d",
}
GLOW_ON = {**GLOW, "Glass": 0.04, "GlassDk": 0.03, "ShopCool": 0.12, "Letters": 0.12, "Board": 0.02, "GlassLt": 0.06}


def plot_shape(pid):
    for f in glob.glob(os.path.join(REPO, "public", "data", "tiles", "*.json")):
        if f.endswith("index.json"):
            continue
        for i, p in enumerate(json.load(open(f, encoding="utf8"))["plots"]):
            if p.get("id", i) == pid:
                return {"c": p["c"], "h": p["h"], "a": p["a"], "g": [p["g"]], "id": pid}
    raise KeyError(pid)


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


def wall_facing(h, f, a, b0, b1, tx, ty):
    p1, p2 = f.p(a, b0)[:2], f.p(a, b1)[:2]
    w = h.wall(p1, p2)
    if w.n.x * tx + w.n.y * ty < 0:
        w = h.wall(p2, p1)
    return w


def side_facing(h, f, b, a0, a1, tx, ty):
    p1, p2 = f.p(a0, b)[:2], f.p(a1, b)[:2]
    w = h.wall(p1, p2)
    if w.n.x * tx + w.n.y * ty < 0:
        w = h.wall(p2, p1)
    return w


def skip(h, f, a, b, w, d, hgt, mat, z=0.04):
    """An open-topped skip or scrap container."""
    f.prism(h, mat, a - w / 2, a + w / 2, b - d / 2, b + d / 2, z, z + 0.22)
    f.prism(h, mat, a - w / 2, a - w / 2 + 0.14, b - d / 2, b + d / 2, z + 0.22, z + hgt)
    f.prism(h, mat, a + w / 2 - 0.14, a + w / 2, b - d / 2, b + d / 2, z + 0.22, z + hgt)
    f.prism(h, mat, a - w / 2, a + w / 2, b - d / 2, b - d / 2 + 0.14, z + 0.22, z + hgt)
    f.prism(h, mat, a - w / 2, a + w / 2, b + d / 2 - 0.14, b + d / 2, z + 0.22, z + hgt)
    # heaped contents, a little debris in the skip colour
    f.prism(h, "Scrap", a - w / 2 + 0.2, a + w / 2 - 0.2, b - d / 2 + 0.2, b + d / 2 - 0.2, z + 0.23, z + hgt * 0.82)
    face2(h, "Scrap", [f.p(a - w / 2 + 0.2, b - d / 2 + 0.2, z + hgt * 0.82), f.p(a + w / 2 - 0.2, b - d / 2 + 0.2, z + hgt * 0.82),
                       f.p(a + w / 2 - 0.3, b + d / 2 - 0.3, z + hgt * 0.98), f.p(a - w / 2 + 0.3, b + d / 2 - 0.3, z + hgt * 0.98)])


def face2(h, mat, pts, out=(0.0, 0.0, 1.0)):
    h.face(mat, list(pts), out)
    h.face(mat, list(reversed(pts)), (-out[0], -out[1], -out[2]))


def car_cube(h, f, a, b, z=0.05):
    """A crushed-car bale: a rough stack of flattened cars in mixed colours."""
    f.prism(h, "CarSilver", a - 1.1, a + 1.1, b - 0.75, b + 0.75, z, z + 1.0)
    f.prism(h, "ScrapDk", a - 1.2, a + 1.2, b - 0.85, b + 0.85, z + 0.02, z + 0.2)
    f.prism(h, "ScrapDk", a - 1.2, a + 1.2, b - 0.85, b + 0.85, z + 0.82, z + 1.05)
    f.prism(h, "ScrapDk", a - 0.06, a + 0.06, b - 0.9, b + 0.9, z + 0.2, z + 0.84)
    # roof panel / screen of a flattened car on top
    f.prism(h, "CarBlue" if int(abs(a) * 3) % 2 else "CarRed", a - 0.8, a + 0.7, b - 0.45, b + 0.45, z + 1.05, z + 1.22)
    f.prism(h, "Dark", a - 0.55, a + 0.45, b - 0.28, b + 0.28, z + 1.12, z + 1.3)


def scrap_heap(h, f, a, b, r, z=0.05):
    h.cone("Scrap", [(f.p(a + r * math.cos(t), b + r * math.sin(t), z)[:3]) for t in [i * math.pi / 5 for i in range(10)]],
           f.p(a + r * 0.15, b - r * 0.1, z + r * 0.75))
    h.cone("ScrapDk", [(f.p(a + r * 0.55 * math.cos(t), b + r * 0.55 * math.sin(t), z)[:3]) for t in [i * math.pi / 5 for i in range(10)]],
           f.p(a + r * 0.1, b - r * 0.05, z + r * 0.55))


def handler(h, f, a, b, z=0.05):
    """A tracked orange material handler beside the scrap heaps."""
    f.prism(h, "Dark", a - 1.5, a + 1.5, b - 0.75, b - 0.25, z, z + 0.75)
    f.prism(h, "Dark", a - 1.5, a + 1.5, b + 0.25, b + 0.75, z, z + 0.75)
    f.prism(h, "Orange", a - 1.2, a + 0.6, b - 0.95, b + 0.95, z + 0.75, z + 1.75)
    f.prism(h, "GlassDk", a - 0.25, a + 0.55, b - 0.85, b + 0.85, z + 1.5, z + 2.35)
    f.prism(h, "Orange", a - 0.35, a - 0.05, b - 0.5, b + 0.5, z + 1.8, z + 4.1)
    # raised boom and grab towards the heap
    for k in range(5):
        t0, t1 = k / 5, (k + 1) / 5
        aa0, aa1 = a - 0.25 - 5.6 * t0, a - 0.25 - 5.6 * t1
        zz0, zz1 = z + 3.4 + 1.9 * t0, z + 3.4 + 1.9 * t1
        f.prism(h, "Orange", aa0 - 0.28, aa1, b - 0.28, b + 0.28, min(zz0, zz1) - 0.0, max(zz0, zz1) + 0.3)
    f.prism(h, "Dark", a - 5.9, a - 5.2, b - 0.5, b + 0.5, z + 4.5, z + 5.2)
    f.prism(h, "Dark", a - 5.9, a - 5.6, b - 0.5, b - 0.2, z + 3.6, z + 4.7)
    f.prism(h, "Dark", a - 5.9, a - 5.6, b + 0.2, b + 0.5, z + 3.6, z + 4.7)


def build(h, s):
    p = plan(s, least=0.1)
    c, u, L, W = axes(p)
    f = Frame(c, u, L, W)
    # Shed occupies the back two-thirds of the plot; the front strip is the fenced yard.
    A0, A1 = -L / 2 + 0.5, L / 2 - 0.5
    B0, B1 = -W / 2 + 7.6, W / 2 - 0.4     # b negative = yard side
    Hw, Hr, Bm = 4.9, 6.8, (B0 + B1) / 2
    # yard ground slab (paved) under the whole plot
    h.face("Yard", [f.p(-L / 2, -W / 2, 0.03), f.p(L / 2, -W / 2, 0.03), f.p(L / 2, W / 2, 0.03), f.p(-L / 2, W / 2, 0.03)], (0, 0, 1))
    # ---- main shed: walls, gables, shallow corrugated gable roof
    shed = [f.p(A0, B0, 0)[:2], f.p(A1, B0, 0)[:2], f.p(A1, B1, 0)[:2], f.p(A0, B1, 0)[:2]]
    h.shell("Wall", __import__("shapely.geometry", fromlist=["Polygon"]).Polygon(shed), 0, Hw)
    # vertical corrugated ribs on the walls
    for w, span in ((side_facing(h, f, B0, A0, A1, -f.vx, -f.vy), A1 - A0),
                    (side_facing(h, f, B1, A0, A1, f.vx, f.vy), A1 - A0),
                    (wall_facing(h, f, A0, B0, B1, -f.ux, -f.uy), B1 - B0),
                    (wall_facing(h, f, A1, B0, B1, f.ux, f.uy), B1 - B0)):
        n = max(4, round(span / 0.75))
        for i in range(n + 1):
            ss = span * i / n
            h.pane("WallLt" if i % 3 else "Wall2", w, max(0, ss - 0.05), min(span, ss + 0.05), 0.15, Hw, 0.06)
        h.pane("Plinth", w, 0, span, 0, 0.28, 0.1)
        h.pane("Trim", w, 0, span, Hw - 0.35, Hw - 0.08, 0.14)
        h.pane("Rust", w, span * 0.08, span * 0.12, 0.3, Hw - 0.4, 0.075)
        h.pane("Rust", w, span * 0.78, span * 0.8, 0.3, Hw - 0.4, 0.075)
    # gable triangles on the two ends (ridge along a)
    for sa, mat in ((A0, "Wall2"), (A1, "Wall2")):
        pts = [f.p(sa, B0, Hw), f.p(sa, B1, Hw), f.p(sa, Bm, Hr)]
        face2(h, mat, pts, (f.ux if sa > 0 else -f.ux, f.uy if sa > 0 else -f.uy, 0))
    # roof slopes
    for sb in (-1, 1):
        be = B0 if sb < 0 else B1
        q = [f.p(A0 - 0.35, be - sb * 0.25, Hw - 0.12), f.p(A1 + 0.35, be - sb * 0.25, Hw - 0.12),

             f.p(A1 + 0.35, Bm, Hr + 0.12), f.p(A0 - 0.35, Bm, Hr + 0.12)]
        face2(h, "Roof", q, (0, sb, 1))
        # corrugation ribs down the slope
        nr = max(6, round((A1 - A0 + 0.7) / 0.7))
        for i in range(nr + 1):
            aa = A0 - 0.35 + (A1 - A0 + 0.7) * i / nr
            face2(h, "RoofDk", [f.p(aa - 0.035, be - sb * 0.2, Hw - 0.07), f.p(aa + 0.035, be - sb * 0.2, Hw - 0.07),
                                f.p(aa + 0.035, Bm, Hr + 0.16), f.p(aa - 0.035, Bm, Hr + 0.16)])
        # pale roof light strips half-way up the slope
        for k in range(3):
            ac = A0 + (A1 - A0) * (0.22 + 0.28 * k)
            t0, t1 = 0.28, 0.55
            aa0, bb0, zz0 = ac - 1.7, be + (Bm - be) * t0, Hw + (Hr - Hw) * t0
            aa1, bb1, zz1 = ac + 1.7, be + (Bm - be) * t1, Hw + (Hr - Hw) * t1
            face2(h, "GlassLt", [f.p(aa0, bb0, zz0 + 0.08), f.p(aa1, bb0, zz0 + 0.08), f.p(aa1, bb1, zz1 + 0.08), f.p(aa0, bb1, zz1 + 0.08)])
    # ridge cap and gutters
    face2(h, "RoofDk", [f.p(A0 - 0.4, Bm - 0.28, Hr + 0.16), f.p(A1 + 0.4, Bm - 0.28, Hr + 0.16),
                        f.p(A1 + 0.4, Bm + 0.28, Hr + 0.16), f.p(A0 - 0.4, Bm + 0.28, Hr + 0.16)])
    for be, sb in ((B0, -1), (B1, 1)):
        face2(h, "RoofLt", [f.p(A0 - 0.35, be - sb * 0.25, Hw - 0.2), f.p(A1 + 0.35, be - sb * 0.25, Hw - 0.2),
                            f.p(A1 + 0.35, be - sb * 0.25, Hw - 0.02), f.p(A0 - 0.35, be - sb * 0.25, Hw - 0.02)])
    # ---- shed front (yard side, b = B0): two roller shutters, a personnel door, windows and sign
    fw = side_facing(h, f, B0, A0, A1, -f.vx, -f.vy)
    for sc in (2.3, 9.0):
        h.pane("Dark", fw, sc - 1.9, sc + 1.9, 0.0, 3.6, 0.12)
        for k in range(9):
            zz = 0.12 + k * 0.38
            h.pane("Door" if k % 2 else "WallLt", fw, sc - 1.9, sc + 1.9, zz, zz + 0.24, 0.16)
        h.pane("Trim", fw, sc - 2.05, sc + 2.05, 3.55, 3.8, 0.22)
        h.pane("Yellow", fw, sc - 2.05, sc - 1.86, 0.0, 3.55, 0.2)
        h.pane("Yellow", fw, sc + 1.86, sc + 2.05, 0.0, 3.55, 0.2)
    # personnel door and office windows right of the doors
    h.pane("Frame", fw, 15.2, 16.3, 0.05, 2.3, 0.12)
    h.pane("Door", fw, 15.3, 16.2, 0.08, 2.2, 0.16)
    for sc in (13.2, 17.6):
        h.pane("Frame", fw, sc - 0.7, sc + 0.7, 1.35, 2.45, 0.1)
        h.pane("Glass", fw, sc - 0.55, sc + 0.55, 1.48, 2.32, 0.14)
    # dark green sign boards across the shed front
    h.pane("Board", fw, 3.5, 13.9, 4.05, 4.75, 0.2)
    h.text(fw, 8.7, 4.18, 0.46, "GROVE FARM RECYCLING", "Letters", 0.28, most=9.6)
    h.pane("Board", fw, 5.2, 12.2, 3.62, 3.98, 0.18)
    h.text(fw, 8.7, 3.68, 0.24, "SCRAP METAL  ·  SKIP HIRE", "Letters", 0.24, most=6.4)
    # ---- fenced yard (b between -W/2 and B0)
    Ay0, Ay1 = -L / 2 + 0.4, L / 2 - 0.4
    By0 = -W / 2 + 0.4
    # yellow painted parking / bay lines
    for i in range(5):
        aa = Ay0 + 2.2 + i * 3.7
        h.face("Yellow", [f.p(aa, By0 + 0.5, 0.05), f.p(aa + 0.08, By0 + 0.5, 0.05), f.p(aa + 0.08, B0 - 0.4, 0.05), f.p(aa, B0 - 0.4, 0.05)], (0, 0, 1))
    # palisade fence round the yard front and sides
    for b in (By0,):
        for i in range(int((Ay1 - Ay0) / 0.45) + 1):
            aa = Ay0 + i * 0.45
            if 3.6 < aa < 7.6:
                continue  # entrance gap
            x, y, _ = f.p(aa, b, 0)
            h.box("Steel", x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.05, 2.15)
        for zz in (0.35, 1.2, 2.05):
            x0, y0, _ = f.p(Ay0, b, 0); x1, y1, _ = f.p(3.6, b, 0)
            h.box("Steel", x0, x1, min(y0, y1) - 0.04, max(y0, y1) + 0.04, zz, zz + 0.07)
            x0, y0, _ = f.p(7.6, b, 0); x1, y1, _ = f.p(Ay1, b, 0)
            h.box("Steel", x0, x1, min(y0, y1) - 0.04, max(y0, y1) + 0.04, zz, zz + 0.07)
    for sa in (Ay0, Ay1):
        for i in range(int((B0 - By0) / 0.45) + 1):
            bb = By0 + i * 0.45
            x, y, _ = f.p(sa, bb, 0)
            h.box("Steel", x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.05, 2.15)
        for zz in (0.35, 1.2, 2.05):
            x0, y0, _ = f.p(sa, By0, 0); x1, y1, _ = f.p(sa, B0, 0)
            h.box("Steel", min(x0, x1) - 0.04, max(x0, x1) + 0.04, y0, y1, zz, zz + 0.07)
    # blue site office cabin by the gate
    f.prism(h, "Blue", 9.2, 12.4, By0 + 0.4, By0 + 3.0, 0.06, 2.75)
    f.prism(h, "BlueLt", 9.1, 12.5, By0 + 0.3, By0 + 3.1, 2.75, 2.95)
    cw = side_facing(h, f, By0 + 0.4, 9.2, 12.4, -f.vx, -f.vy)
    h.pane("Frame", cw, 0.5, 2.2, 1.05, 2.1, 0.06)
    h.pane("Glass", cw, 0.62, 2.08, 1.17, 1.98, 0.1)
    h.pane("Frame", cw, 2.5, 3.1, 0.1, 2.25, 0.06)
    h.pane("Door", cw, 2.58, 3.02, 0.12, 2.15, 0.1)
    # skips / waste containers in the yard
    skip(h, f, -8.0, By0 + 2.0, 3.2, 1.9, 1.45, "Green")
    skip(h, f, -4.2, By0 + 2.0, 3.2, 1.9, 1.45, "Yellow")
    skip(h, f, -0.4, By0 + 2.0, 3.2, 1.9, 1.45, "BlueLt")
    skip(h, f, 4.3, By0 + 2.1, 2.6, 1.8, 1.35, "Hero")
    skip(h, f, -8.1, By0 + 4.7, 2.8, 1.7, 1.3, "Blue")
    # crushed-car bales against the shed
    for i in range(5):
        car_cube(h, f, -7.6 + i * 1.05 + (0.0 if i % 2 else 0.1), B0 - 1.35, 0.06)
    car_cube(h, f, 3.2, B0 - 1.4, 0.06)
    car_cube(h, f, 3.1, B0 - 1.32, 1.3)
    # scrap heaps and the orange material handler
    scrap_heap(h, f, -2.6, By0 + 5.2, 1.7)
    scrap_heap(h, f, 1.4, B0 - 2.2, 1.35)
    handler(h, f, 6.1, By0 + 5.4)
    # weighbridge plate in the yard
    f.prism(h, "Steel", -2.0, 2.4, By0 + 0.55, By0 + 1.55, 0.04, 0.09)
    f.prism(h, "Dark", -1.3, 1.7, By0 + 0.72, By0 + 1.38, 0.09, 0.1)
    # road-side sign near the entrance gap
    sw = wall_facing(h, f, Ay0 + 3.3, By0, By0 + 0.06, 0, -1)
    h.pane("Board", sw, 0.35, 2.15, 1.35, 2.15, 0.04)
    h.text(sw, 1.25, 1.45, 0.3, "RECYCLING", "Letters", 0.12, most=1.65)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(HERE, "..", "..", "..", "public", "models")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PLOT)
    h = House(**COLS)
    build(h, s)
    export(h, f"wa_{PLOT}", s["c"], out, GLOW_ON)
    print("OK", f"wa_{PLOT}")


if __name__ == "__main__":
    main()
