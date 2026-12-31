"""The Government Office of the Slovak Republic (Urad vlady SR), plot 1011373 on the edge of
Namestie slobody: a long three-storey administrative block on its real outline, pale stone and
glass, with its name over the entrance and the Slovak flag on a mast above the roof.
Usage: blender --background --python tools/blender/bratislava/government.py -- <out folder>
Then compress with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/tv-complex.md.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import west_schools as ws  # noqa: E402
from kit import export  # noqa: E402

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
PID = 1011373
GLOW = {**ws.GLOW, "GlassBlue": 0.06, "Glass": 0.06, "Letters": 0.22, "Flagw": 0.06, "Flagb": 0.04, "Flagr": 0.04}


def flag(h, x, y, z, L=4.2, sh=0.9):
    """Slovak flag on a roof mast, facing south."""
    # mast
    h.prism("Metal", h.ngon(8, 0.16, x, y), z, z + 13.5)
    h.prism("Gold", h.ngon(8, 0.24, x, y), z + 13.4, z + 13.75)
    # two faces looking north / south: wall runs along +x
    f = h.wall((x, y), (x + L, y))
    g = h.wall((x + L, y), (x, y))
    for w, rev in ((f, False), (g, True)):
        w.poly("Flagw", [(0, 0), (L, 0), (L, 3 * sh), (0, 3 * sh)], 0.0, 0.035) if False else None
        for k, col in enumerate(("Flagr", "Flagb", "Flagw")):
            w.rect(col, 0.0, L, z + 9.7 + k * sh, z + 9.7 + (k + 1) * sh, 0.04, 0.06)
        cx = (L - 0.64 * sh) if rev else 0.64 * sh
        cy = z + 9.7 + 1.5 * sh
        hh, ww = 1.7 * sh, 0.6 * sh

        def shield(k):
            a, b = ww * k, hh * k
            return [(cx - a, cy + b * 0.42), (cx - a, cy + b * 0.06), (cx - a * 0.64, cy - b * 0.32), (cx, cy - b * 0.5),
                    (cx + a * 0.64, cy - b * 0.32), (cx + a, cy + b * 0.06), (cx + a, cy + b * 0.42)]
        w.poly("Flagw", shield(1.0), 0.062, 0.076)
        w.poly("Flagr", shield(0.82), 0.077, 0.082)
        for a0, a1, b0, b1 in ((-0.09, 0.09, -0.23, 0.34), (-0.31, 0.31, 0.17, 0.30), (-0.25, 0.25, -0.02, 0.09)):
            w.rect("Flagw", cx + a0 * sh, cx + a1 * sh, cy + b0 * hh * 0.5, cy + b1 * hh * 0.5, 0.083, 0.088)
        hills = [(cx - 0.48 * sh, cy - 0.15 * hh), (cx - 0.34 * sh, cy - 0.085 * hh), (cx - 0.18 * sh, cy - 0.145 * hh),
                 (cx, cy - 0.045 * hh), (cx + 0.18 * sh, cy - 0.145 * hh), (cx + 0.34 * sh, cy - 0.085 * hh),
                 (cx + 0.48 * sh, cy - 0.15 * hh), (cx, cy - 0.215 * hh)]
        w.poly("Flagb", hills, 0.089, 0.094)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    if ONLY and str(PID) not in ONLY and "government" not in ONLY:
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = ws.plot_shape(PID)
    s["id"] = PID
    pal = {**ws.COLOURS, **ws.PALETTES["campus_grey"], "Wall": "e2dccf", "Wall2": "c9c3b4", "Accent": "566f7c",
           "Accent2": "9b8e78", "Trim": "f1eee5", "Frame": "f7f5ef", "Glass": "3d5966", "GlassBlue": "6f929f",
           "Plinth": "928d82", "Roof": "767c7e", "Metal": "9aa1a3", "Gold": "d4aa45",
           "Flagw": "f6f6f2", "Flagb": "2d529e", "Flagr": "c52d36", "Letters": "2d383b"}
    h = ws.West(**pal)
    cfg = dict(name="URAD VLADY SLOVENSKEJ REPUBLIKY", kind="campus", palette="campus_grey", mode="windows",
               height=11.2, floors=3, vents=5)
    ws.build_school(h, s, cfg)
    flag(h, -5.0, -25.0, 11.2)
    print("# government", PID)
    export(h, f"ba_{PID}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
