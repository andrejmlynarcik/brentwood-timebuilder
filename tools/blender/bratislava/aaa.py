"""AAA AUTO on Panonska cesta, Bratislava (plot 1005222): the white-and-blue glazed two-storey
showroom pavilion from the January 2027 Google Street View (reference only): glazed ground floor,
white upper fascia with blue AAA AUTO lettering, deep blue roof fascia/canopy on slim posts, red
door panel, blue AAA AUTO flag banners on poles and a dark metal fence along the forecourt.
Usage: blender --background --python tools/blender/bratislava/aaa.py -- <raw folder>
Then compress raw ba_1005222.glb with gltf-transform optimize --compress meshopt into public/models.
"""
import math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from sustekova import GLOW, plot_shape  # noqa: E402

PLOT = 1005222
COLS = {
    "Wall": "f2f2ee", "Wall2": "d9dde0", "Trim": "ffffff", "Frame": "1c2b3a", "Glass": "365a70",
    "GlassDk": "223d4e", "GlassBlue": "7ba7c0", "ShopCool": "a8c9d8", "Dark": "1e252c", "Steel": "9aa3a8",
    "AaaBlue": "1f52a8", "AaaBlueDk": "143a7a", "AaaYellow": "f2c11a", "Red": "c92f2f", "Plinth": "8a8f92",
    "Roof": "7b8387", "Board": "f5f5f1", "Letters": "ffffff", "Vent": "a7aaa8", "Pave": "b9b6ad",
}

def build(h, s):
    p = plan(s, least=0.2)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    Z0, Z1 = 3.4, 7.2
    h.shell("Wall", p, 0, Z1)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.07)
        h.pane("Frame", w, 0.3, w.len - 0.3, 0.35, Z0 - 0.15, 0.08)
        h.pane("ShopCool", w, 0.42, w.len - 0.42, 0.5, Z0 - 0.35, 0.11)
        n = max(2, round(w.len / 2.1))
        for i in range(n + 1):
            ss = 0.42 + (w.len - 0.84) * i / n
            h.pane("Frame", w, max(0.3, ss - 0.06), min(w.len - 0.3, ss + 0.06), 0.5, Z0 - 0.35, 0.14)
        h.pane("Frame", w, 0.3, w.len - 0.3, Z0 - 0.3, Z0, 0.13)
        # white upper storey with a row of small dark windows
        h.pane("Trim", w, 0, w.len, Z0, Z1 - 0.5, 0.08)
        nw = max(1, round(w.len / 3.0))
        for i in range(nw):
            ss = (i + 0.5) * w.len / nw
            h.pane("Frame", w, ss - 0.8, ss + 0.8, Z0 + 0.55, Z0 + 1.75, 0.11)
            h.pane("GlassDk", w, ss - 0.7, ss + 0.7, Z0 + 0.65, Z0 + 1.65, 0.14)
        h.pane("AaaBlue", w, 0, w.len, Z1 - 0.55, Z1 + 0.02, 0.2)
    # main front: blue fascia sign, glazed entrance and red door panel
    w = main
    sc = w.len / 2
    h.pane("Board", w, 0.3, w.len - 0.3, Z1 - 2.15, Z1 - 0.72, 0.22)
    h.text(w, sc, Z1 - 1.95, 1.05, "AAA AUTO", "AaaBlue", 0.3, most=min(w.len * 0.6, 6.5))
    # entrance door in the middle and red panel on the left
    h.pane("Frame", w, sc - 1.2, sc + 1.2, 0.0, 2.75, 0.2)
    h.pane("GlassDk" if "GlassDk" in COLS else "Glass", w, sc - 1.05, sc + 1.05, 0.1, 2.6, 0.24)
    h.pane("Frame", w, sc - 0.05, sc + 0.05, 0.1, 2.6, 0.28)
    h.pane("Red", w, 0.7, 1.75, 0.75, 2.9, 0.2)
    # deep blue roof fascia / cantilevered canopy over the forecourt side
    h.pane("AaaBlue", w, 0, w.len, Z1 - 0.1, Z1 + 0.45, 1.6)
    h.pane("AaaBlueDk", w, 0, w.len, Z1 - 0.38, Z1 - 0.1, 1.55)
    for k in range(4):
        s_ = w.len * (0.08 + 0.28 * k)
        h.pane("AaaBlue", w, s_ - 0.22, s_ + 0.22, 0.0, Z1 - 0.2, 1.45)
    # flat roof and plant
    h.lid("Roof", p, Z1)
    h.ring("Trim", p.exterior.coords[:], 0, 0.26, Z1 - 0.06, Z1 + 0.45)
    # three tall blue AAA AUTO flag banners on poles in front of the building
    for k, off in enumerate((-0.28, 0.0, 0.28)):
        x = c.x + u.x * (long * off) - v.x * (wide * 0.5 + 2.4)
        y = c.y + u.y * (long * off) - v.y * (wide * 0.5 + 2.4)
        h.prism("Steel", h.ngon(6, 0.06, x, y), 0.05, 8.0)
        h.face("AaaBlue", [(x, y, 3.4), (x + 1.35, y + 0.15, 3.3), (x + 1.35, y + 0.15, 6.5), (x, y, 6.6)], (0.2, -1, 0))
    # dark metal fence along the front boundary
    fb = -wide * 0.5 - 3.4
    for k in range(10):
        aa = -long * 0.44 + k * long * 0.88 / 9
        q = c + u * aa + v * fb
        h.prism("Steel", h.ngon(4, 0.045, q.x, q.y), 0.04, 1.55)
    for zz in (0.35, 1.0, 1.5):
        p0 = c - u * (long * 0.44) + v * fb
        p1 = c + u * (long * 0.44) + v * fb
        wf = h.wall((p0.x, p0.y), (p1.x, p1.y))
        h.pane("Steel", wf, 0, wf.len, zz - 0.025, zz + 0.025, 0.03)
    flat = h.lid("Roof", p, Z1)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(os.path.dirname(HERE), "..", "..", "..", "public", "models")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PLOT)
    h = House(**COLS)
    build(h, s)
    export(h, f"ba_{PLOT}", s["c"], out, {**GLOW, "Letters": 0.16, "AaaBlue": 0.05, "Red": 0.03})

if __name__ == "__main__":
    main()
