"""The Passenger Port (Osobny pristav) on Fajnorovo nabrezie by the Danube, plot 1010812:
a two-storey pale modernist terminal with blue glazing, a long canopy and its name on the front.
Usage: blender --background --python tools/blender/bratislava/pristav.py -- <out folder>
Then compress with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/tv-complex.md.
"""
import os
import sys

import bpy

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
PID = 1010812
GLOW = {**ws.GLOW, "GlassBlue": 0.06, "Letters": 0.22}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    if ONLY and str(PID) not in ONLY and "pristav" not in ONLY:
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = ws.plot_shape(PID)
    s["id"] = PID
    pal = {**ws.COLOURS, **ws.PALETTES["campus_modern"], "Wall": "ecebe5", "Wall2": "c9d6db",
           "Accent": "4f819a", "Accent2": "b59a78", "Glass": "3b5f70", "GlassBlue": "73a3b7",
           "Trim": "f0efea", "Frame": "f8f8f4", "Plinth": "8b9293", "Roof": "8c9090"}
    h = ws.West(**pal)
    cfg = dict(name="OSOBNY PRISTAV", kind="campus", palette="campus_modern", mode="modern", height=7.4, floors=2, vents=2)
    ws.build_school(h, s, cfg)
    print("# pristav", PID)
    export(h, f"ba_{PID}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
