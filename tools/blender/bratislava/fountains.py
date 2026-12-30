"""Fontána Družba on Námestie slobody, the largest fountain in Bratislava: a round basin 45 m across
with a 9 m steel sculpture of a linden flower, unveiled in 1980 and restored in 2023. The plot
1042530 was added to tools/osm/bratislava/extra_plots.json from OSM way 39993536 and the tiles were
rebuilt. Landmark id "druzba". docs/build/druzba.md lists what is guessed.

Usage:
    blender --background --python tools/blender/bratislava/fountains.py -- <out folder> [names...]
Then compress the raw ba_druzba.glb with gltf-transform and run register.py.
"""
import math
import os
import sys

import bpy
from shapely.geometry import Polygon

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, Model, export  # noqa: E402
from mlynske import GLOW, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
try:
    OUT
except NameError:
    OUT = os.path.join(REPO, "public", "models")
os.makedirs(OUT, exist_ok=True)

COLOURS = {
    "Stone": "c9c3b8", "StoneDk": "a9a39a", "Water": "3f93c0", "Jet": "dff3fb", "SteelLt": "c9ced3", "Steel": "b9c0c4",
    "Dark": "3a3d40", "Plinth": "8b8d8e", "Flat": "b3b1a8", "Vent": "9ea4a6", "Wall": "eceae4", "Trim": "e9e6de",
}


def bulb(h, mat, cx, cy, r, zc, squash=1.0, n=10, m=7):
    prof = [(math.sin(math.pi * j / m) * r, zc + math.cos(math.pi * j / m) * r * squash) for j in range(m + 1)]
    h.turned(mat, cx, cy, prof, n)


def druzba(h, s):
    p = plan(s)
    ring = list(p.exterior.coords)[:-1]
    h.solid_block("StoneDk", p, 0.0, 0.35)  # the paved surround
    h.ring("Stone", ring, 0.0, 1.05, 0.0, 0.85)  # basin rim, 1 m thick, 0.85 m high
    water = Model.inset(ring, 1.1)
    h.lid("Water", Polygon(water), 0.58)
    # central stone pedestal
    h.prism("Stone", h.ngon(20, 2.0), 0.3, 5.5)
    h.prism("StoneDk", h.ngon(20, 2.55), 5.5, 6.0)
    # the 9 m steel linden flower: a large centre bulb, four big petals and four smaller ones
    bulb(h, "SteelLt", 0.0, 0.0, 3.1, 9.9, 1.05)
    for a in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        bulb(h, "SteelLt", 4.9 * ca, 4.9 * sa, 2.4, 8.9, 1.5)
    for a in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        bulb(h, "SteelLt", 3.6 * ca, 3.6 * sa, 1.8, 8.5, 1.35)
    # ring of fountain jets in the basin
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        cx, cy = 8.2 * math.cos(a), 8.2 * math.sin(a)
        h.loft("Jet", [(x, y, 0.58) for x, y in h.ngon(6, 0.26, cx, cy)], [(x, y, 2.4 + (i % 2) * 0.5) for x, y in h.ngon(6, 0.07, cx, cy)])
    # four low lamp posts on the rim
    for a in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cx, cy = 20.6 * ca, 20.6 * sa
        h.prism("Steel", h.ngon(8, 0.09, cx, cy), 0.35, 3.1)
        bulb(h, "Jet", cx, cy, 0.28, 3.25, 1.0, 8, 5)


def main():
    global OUT
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT = args[0]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(1042530)
    print("# druzba", s["c"], s["h"], s["k"], s.get("n"))
    h = House(**COLOURS)
    druzba(h, s)
    export(h, "ba_druzba", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
