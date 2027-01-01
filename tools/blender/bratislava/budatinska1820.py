"""Budatinska 18-20 / restaurant Moet / Yoga v dennom zivote (plot 1005249), from the January
2027 Google Street View (reference only): orange-brown timber-clad low commercial frontage with
glass shopfronts under a white/grey 8-storey residential slab on pilotis, with rows of windows,
recessed loggias and a flat roof.
Usage: blender --background --python tools/blender/bratislava/budatinska1820.py -- <raw folder>
"""
import math, os, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from sustekova import GLOW, plot_shape  # noqa: E402
from shapely.geometry.polygon import orient

PLOT = 1005249
COLS = {"Wall": "e4e2dc", "Wall2": "c9c7c0", "Trim": "f6f4ee", "Panel": "d8d5ce", "Frame": "3a3f44",
        "Glass": "35566a", "GlassDk": "233b49", "GlassBlue": "7ba1b5", "ShopCool": "9fc2d0", "Dark": "22272b",
        "Wood": "9a5d35", "WoodDk": "6f3f25", "Orange": "b96e3e", "Board": "f2efe8", "Letters": "2d2d2d",
        "Red": "b53b32", "Plinth": "807b73", "Roof": "7a8185", "Vent": "a9adaa", "Steel": "99a1a5", "Green": "3f7a4f"}

def build(h, s):
    p = plan(s, least=0.2)
    H = float(s.get("h") or 22.1)
    G = 3.8
    # upper residential slab on pilotis: white/grey panel block
    h.shell("Wall", p, G, H)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    nf = max(5, round((H - G - 0.6) / 2.45))
    fh = (H - G - 0.6) / nf
    for w in walls:
        if w.len < 1.0: continue
        # ground floor: dark recessed pilotis / parking with columns, no solid wall
        h.pane("Dark", w, 0, w.len, 0.0, G - 0.25, -0.5)
        ncol = max(2, round(w.len / 4.2))
        for i in range(ncol + 1):
            ss = min(w.len - 0.25, max(0.25, w.len * i / ncol))
            h.pane("Wall2", w, ss - 0.28, ss + 0.28, 0.0, G, 0.12)
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.1)
        # upper storeys: rows of windows/loggias with white spandrels
        for f in range(nf):
            z0 = G + 0.3 + f * fh; z1 = z0 + fh * 0.7
            nw = max(2, round(w.len / 4.0)); bw = (w.len - 1.0) / nw
            for i in range(nw):
                a = 0.5 + i * bw; b = a + bw
                h.pane("Frame", w, a + 0.28, b - 0.28, z0, z1, 0.1)
                h.pane("GlassDk" if (i + f) % 3 == 0 else "Glass", w, a + 0.38, b - 0.38, z0 + 0.1, z1 - 0.08, 0.13)
                h.pane("Frame", w, (a + b) / 2 - 0.035, (a + b) / 2 + 0.035, z0 + 0.1, z1 - 0.08, 0.16)
                # loggia parapet on alternating bays
                if (i + int(w.len)) % 2 == 0:
                    h.pane("Panel", w, a + 0.15, b - 0.15, z0 - 0.15, z0 + 0.55, 0.22)
                else:
                    h.pane("Trim", w, a + 0.15, b - 0.15, z0 - 0.05, z0 + 0.08, 0.17)
            h.pane("Panel", w, 0, w.len, z0 - 0.3, z0 - 0.12, 0.06)
        h.pane("Trim", w, 0, w.len, H - 0.45, H + 0.05, 0.24)
    # roof slab and plant
    h.lid("Roof", p, H); h.ring("Trim", p.exterior.coords[:], 0, 0.28, H - 0.05, H + 0.45)
    c0 = p.representative_point()
    for k in range(2):
        h.box("Vent", c0.x - 3 + k * 5, c0.x - 1.5 + k * 5, c0.y - 1.2, c0.y + 1.2, H, H + 1.2)
    # orange-brown timber-clad commercial frontage along the street side (Moet / Yoga v dennom zivote)
    w = main; sc = w.len / 2
    z0, z1 = 0.25, 3.35
    h.pane("Orange", w, 0.2, w.len - 0.2, z0, z1, 0.72)
    # vertical timber battens
    k = max(4, round(w.len / 0.55))
    for i in range(k + 1):
        ss = 0.2 + (w.len - 0.4) * i / k
        h.pane("WoodDk", w, max(0.2, ss - 0.035), min(w.len - 0.2, ss + 0.035), z0, z1, 0.77)
    # shopfront glazing bays
    nb = max(2, round(w.len / 5.2)); bw = (w.len - 0.8) / nb
    for i in range(nb):
        a = 0.4 + i * bw; b = a + bw
        h.pane("Frame", w, a + 0.35, b - 0.35, 0.55, 2.85, 0.82)
        h.pane("ShopCool" if i % 2 else "Glass", w, a + 0.47, b - 0.47, 0.68, 2.72, 0.86)
        h.pane("Frame", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, 0.68, 2.72, 0.9)
        h.pane("Board", w, a + 0.5, b - 0.5, 2.95, 3.3, 0.82)
        word = ("MOET", "YOGA V DENNOM ŽIVOTE", "MOET", "KAVIAREŇ")[i % 4]
        h.text(w, (a + b) / 2, 3.0, 0.28, word, "Letters", 0.88, most=b - a - 1.0)
    # a shallow canopy/roof over the frontage
    h.pane("Orange", w, 0, w.len, 3.4, 3.75, 0.95)
    # small illuminated Moet sign box near the middle entrance
    h.pane("Board", w, sc - 1.2, sc + 1.2, 2.3, 2.9, 1.0)
    h.text(w, sc, 2.45, 0.38, "RESTAURANT MOET", "Red", 1.04, most=2.2)
    # low planter strip beside the frontage
    h.pane("Green", w, 0.3, w.len * 0.35, 0.0, 0.45, 1.35)

def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(HERE, "..", "..", "..", "public", "models")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PLOT)
    h = House(**COLS)
    build(h, s)
    export(h, f"ba_{PLOT}", s["c"], out, {**GLOW, "Letters": 0.12, "Red": 0.1, "Board": 0.08})
if __name__ == "__main__": main()
