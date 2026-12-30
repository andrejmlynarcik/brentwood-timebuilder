"""The remaining buildings along Plynárenská street in Ružinov that had no model of their own: the
three tall residential towers and the single tower of the block (1026769, 1026781, 1026812,
1026408), the mid-rise block 1026758, the row houses 1026767, 1026764, 1026760, the small office
"3pollis" 1026763, the Parkovací dom Plynárenská (1026759), the low hall 1026776 and the old small
buildings 1026397, 1026403, 1026396. Outlines and heights from public/data/bratislava/tiles;
looks follow the game's residential and big-box builders. docs/build/plynarenska.md says what is
guessed.

Usage:
    blender --background --python tools/blender/bratislava/plynarenska.py -- <out folder> [names...]
Then compress each raw ba_<plot>.glb with gltf-transform and run register.py.
"""
import os
import sys

import bpy

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, export  # noqa: E402
from mlynske import GLOW, grid, homes, plot_shape, storeys  # noqa: E402
from shops import COLOURS as BASE, shed  # noqa: E402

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

AREA = {
    "tower_a": 1026769, "tower_b": 1026781, "tower_c": 1026812, "tower_d": 1026408, "block_a": 1026758,
    "house_a": 1026767, "house_b": 1026764, "house_c": 1026760, "office_3pollis": 1026763,
    "parking": 1026759, "hall": 1026776, "shop_old": 1026397, "shed_a": 1026403, "shed_b": 1026396,
}


def parkdeck(h, s):
    """Parkovací dom Plynárenská: a pale parking house with three open parking bands, slab edges
    and columns, a glazed stair core and a navy 'P' board."""
    p = plan(s)
    n, ground, fy, top = storeys(s, 3.4, 3.4)
    h.shell("Panel", p, 0, top)
    lv = 3.0
    for k, w in enumerate(outer(h, p)):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.8, 0.06)
        nb = max(1, round((w.len - 1.6) / 6.0))
        bw = (w.len - 1.6) / nb
        for f in range(3):
            z0 = 0.8 + f * lv
            h.pane("Dark", w, 0.6, w.len - 0.6, z0, z0 + 2.25, 0.05)
            h.pane("Trim", w, 0, w.len, z0 + 2.25, z0 + lv, 0.10)
            for i in range(nb + 1):
                a = min(max(0.6 + i * bw, 0), w.len)
                h.pane("Trim", w, max(0, a - 0.28), min(w.len, a + 0.28), z0, z0 + lv, 0.12)
        if w.len > 18:
            h.pane("GlassBlue", w, w.len * 0.42, w.len * 0.58, 0.9, top - 0.4, 0.13)
        h.pane("Seam", w, 0, w.len, top - 0.4, top, 0.12)
    roof(h, p, top, rim=0.9)
    plant(h, p, top, 17, vents=2, lights=0, solar=0)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 10:
        wide = min(w.len - 2.0, 3.2)
        a, b = w.len / 2 - wide / 2, w.len / 2 + wide / 2
        h.pane("Navy", w, a, b, 2.2, 4.4, 0.2)
        h.text(w, w.len / 2, 2.6, 1.45, "P", "Letters", 0.24, most=wide - 1.0)


def draw(h, s, key):
    pid = s["id"]
    if key in ("tower_a", "tower_b", "tower_c"):
        homes(h, s, wall="Wall", trim="Trim", glass="GlassBlue", rail="GlassPale", storey=3.2, ground=4.2, bay=2.9, seed=pid % 97, vents=2, every=3)
    elif key == "tower_d":
        homes(h, s, wall="Wall", trim="Trim", glass="GlassBlue", rail="GlassPale", storey=3.2, ground=4.0, bay=2.5, seed=pid % 97, vents=2, every=2)
    elif key == "block_a":
        homes(h, s, wall="Panel", trim="Trim", glass="Glass", rail="GlassPale", storey=3.2, ground=4.2, bay=2.6, seed=pid % 97, vents=2, every=2)
    elif key in ("house_a", "house_b", "house_c"):
        homes(h, s, wall="Wall", trim="Trim", glass="Glass", rail="GlassPale", storey=3.2, ground=3.6, bay=2.4, seed=pid % 97, vents=1, every=3)
    elif key == "office_3pollis":
        grid(h, s, wall="Trim", glass="GlassBlue", storey=3.4, ground=3.8, bay=2.4, seed=pid % 97, vents=1, edge=0.6, pier=0.35, spandrel=0.9)
    elif key == "parking":
        parkdeck(h, s)
    elif key == "hall":
        shed(h, s, wall="Panel2", seam="Seam", fascia="Seam", sign="", ground=3.4, seed=pid % 97, vents=2, glazed="long", storey=3.2)
    elif key == "shop_old":
        homes(h, s, wall="Panel", trim="Trim", glass="Glass", storey=3.2, ground=3.4, bay=2.2, seed=pid % 97, vents=0, every=0, slab=False)
    elif key in ("shed_a", "shed_b"):
        homes(h, s, wall="Wall", trim="Trim", glass="Glass", storey=3.2, ground=3.4, bay=2.2, seed=pid % 97, vents=0, every=0, slab=False)
    else:
        raise KeyError(key)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for key, pid in AREA.items():
        if ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        print("#", key, pid, s["h"], s["k"], s.get("n"))
        h = House(**BASE)
        draw(h, s, key)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
