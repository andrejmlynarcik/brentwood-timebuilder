"""Námestie slobody, the square in Staré Mesto around Fontána Družba: modelled on the park plot
1011309 (37,539 m²) in public/data/bratislava/tiles. A paved base, a pale round plaza round the
fountain (whose own model sits on plot 1042530, landmark druzba), four lawns with flower beds,
avenues of trees, benches and lamp posts. docs/build/square.md says what is guessed.

Usage:
    blender --background --python tools/blender/bratislava/square.py -- <out folder>
Then compress raw ba_1011309.glb with gltf-transform and run register.py.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from mlynske import GLOW, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
try:
    OUT
except NameError:
    OUT = os.path.join(REPO, "public", "models")
os.makedirs(OUT, exist_ok=True)

COLOURS = {
    "Pave": "cfc8b8", "PaveLt": "ddd7c9", "StoneDk": "a9a39a", "Lawn": "5f8f4a", "Lawn2": "6fa055", "Leaf": "3f7a3c",
    "Leaf2": "4c8a44", "Leaf3": "5a9a4c", "Trunk": "6b4e36", "Bench": "7a5a3e", "Iron": "3a3d40", "Lamp": "f4f0e0",
    "FlowerRed": "c8453a", "FlowerYellow": "e2c33e", "FlowerPink": "d77a9a", "Trim": "e9e6de", "Wall": "eceae4",
}
# fountain centre in metres from the middle of the park plot (plot 1042530 sits at [17.11172, 48.152116])
FC = (23.8, -15.9)


def box(h, mat, cx, cy, ax, ay, hl, hd, z0, z1):
    """A box centred at (cx, cy) with its long axis along (ax, ay)."""
    q = [
        (cx + ax * hl + ay * hd, cy + ay * hl - ax * hd),
        (cx + ax * hl - ay * hd, cy + ay * hl + ax * hd),
        (cx - ax * hl - ay * hd, cy - ay * hl + ax * hd),
        (cx - ax * hl + ay * hd, cy - ay * hl - ax * hd),
    ]
    h.prism(mat, q, z0, z1)


def tree(h, x, y, size=1.0, mat="Leaf"):
    h.prism("Trunk", h.ngon(6, 0.24 * size, x, y), 0.1, 3.3 * size)
    h.loft(mat, [(a, b, 3.1 * size) for a, b in h.ngon(7, 2.1 * size, x, y)], [(a, b, 5.7 * size) for a, b in h.ngon(7, 2.9 * size, x, y)])
    h.loft(mat, [(a, b, 5.7 * size) for a, b in h.ngon(7, 2.9 * size, x, y)], [(a, b, 8.4 * size) for a, b in h.ngon(7, 0.9 * size, x, y)])


def lamp(h, x, y):
    h.prism("Iron", h.ngon(6, 0.09, x, y), 0.1, 4.1)
    h.prism("Iron", h.ngon(6, 0.22, x, y), 4.1, 4.2)
    h.prism("Lamp", h.ngon(6, 0.24, x, y), 4.2, 4.7)


def square(h, s):
    p = plan(s)
    fx, fy = FC
    h.solid_block("Pave", p, 0.0, 0.08)
    # plaza round the fountain: dark kerb ring and pale paving
    h.prism("StoneDk", h.ngon(28, 34.0, fx, fy), 0.08, 0.11)
    h.prism("PaveLt", h.ngon(28, 30.6, fx, fy), 0.08, 0.14)

    def bed(x0, x1, y0, y1, mat, z0=0.08, z1=0.26):
        h.prism(mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    # four lawns, the walks between them left as paving, each with flowers along the walks
    for x0, x1 in ((44.0, 114.0), (-92.0, -22.0)):
        for y0, y1 in ((24.0, 124.0), (-134.0, -56.0)):
            bed(x0, x1, y0, y1, "Lawn")
            bed(x0, x0 + 2.4 if x0 < 0 else x1 - 2.4, y0, y1, "FlowerYellow" if y0 > 0 else "FlowerRed")
            ya, yb = (y0, y0 + 2.2) if y0 > 0 else (y1 - 2.2, y1)
            bed(x0, x1, ya, yb, "Lawn2", 0.08, 0.30)
    # round flower beds on the plaza corners
    for k, (dx, dy) in enumerate(((31, 27), (31, -27), (-29, 27), (-29, -27))):
        h.prism("Lawn2", h.ngon(10, 4.2, fx + dx, fy + dy), 0.08, 0.30)
        h.prism("FlowerPink" if k % 2 else "FlowerRed", h.ngon(10, 2.4, fx + dx, fy + dy), 0.30, 0.42)
    # avenues of trees along the two main walks and round the plaza
    leafs = ("Leaf", "Leaf", "Leaf2", "Leaf3")
    k = 0
    for y in (-126, -108, -90, -70, 46, 66, 86, 106, 126):
        for dx in (-7.2, 7.2):
            tree(h, fx + dx, y, 0.9 + 0.08 * (k % 3), leafs[k % 4])
            k += 1
    for x in (-86, -66, 66, 88, 108):
        for dy in (-7.2, 7.2):
            tree(h, x, fy + dy, 0.9 + 0.08 * (k % 3), leafs[k % 4])
            k += 1
    for a in (35, 145, 215, 325):
        tree(h, fx + 38.5 * math.cos(math.radians(a)), fy + 36.5 * math.sin(math.radians(a)), 1.0, leafs[k % 4])
        k += 1
    # benches round the plaza, facing the fountain, and lamps just outside the kerb ring
    for a in range(20, 360, 45):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        bx, by = fx + 28.0 * ca, fy + 28.0 * sa
        box(h, "Bench", bx, by, -sa, ca, 0.95, 0.26, 0.14, 0.55)
        box(h, "Bench", bx + 0.3 * ca, by + 0.3 * sa, -sa, ca, 0.95, 0.06, 0.55, 1.02)
    for a in range(0, 360, 45):
        ca, sa = math.cos(math.radians(a + 22.5)), math.sin(math.radians(a + 22.5))
        lamp(h, fx + 35.6 * ca, fy + 35.4 * sa)
    for y in (-96, 24, 96):
        for dx in (-10.0, 10.0):
            lamp(h, fx + dx, y)
    for x in (-76, 78):
        for dy in (-10.0, 10.0):
            lamp(h, x, fy + dy)


def main():
    global OUT
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT = args[0]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(1011309)
    print("# slobody", s["c"], s["h"], s["k"], s.get("n"))
    h = House(**COLOURS)
    square(h, s)
    export(h, "ba_1011309", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
