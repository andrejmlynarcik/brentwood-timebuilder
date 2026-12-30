"""Big stores, department stores and shopping centres of Bratislava that had no model of their own:
OBI on Bajkalská, Hornbach and its garden centre, XXXLutz, Siko, Central on Metodova, Retro, the
Kaufland on Trnavská cesta and the Fresh Market hall. Outlines and heights are the real plots from
public/data/bratislava/tiles; looks follow the kinds of buildings (brand colours, big-box cladding,
ribbons of windows on the malls). docs/build/shops.md lists what is guessed.

Usage (inside Blender, or with blender --background --python):
    blender --background --python tools/blender/bratislava/shops.py -- <out folder> [names...]
Then:
    bun x @gltf-transform/cli optimize RAW/ba_<plot>.glb public/models/ba_<plot>.glb --compress meshopt
    python tools/blender/bratislava/register.py
"""
import os
import sys

import bpy
from mathutils import Vector

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, export  # noqa: E402
from mlynske import COLOURS as BASE, GLOW, homes, plot_shape, storeys  # noqa: E402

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

COLOURS = {
    **BASE,
    "Obi": "e8501e", "Hornbach": "e8611a", "SignRed": "c8102e", "Board": "f4f2ec", "Navy2": "1d3557",
    "WhitePanel": "e4e3df", "WallGrey": "d9d9d5", "WallWarm": "e9e5db", "ShopCool": "a9c8d6", "Roof": "8d9396",
}

AREA = {
    "obi": 1028333, "hornbach": 1041887, "hornbachgarden": 1041878, "xxxlutz": 1041921, "siko": 1042027,
    "central": 1022103, "retro": 1030883, "kauflandtrnavska": 1027649, "freshmarket": 1029384,
}


def glazing_band(h, w, z0, z1, edge=1.0, bay=6.0, mat="ShopCool", frame="Frame"):
    """A row of shop windows in frames along the foot of a big-box wall."""
    if w.len < 2 * edge + 2:
        return
    n = max(1, round((w.len - 2 * edge) / bay))
    bw = (w.len - 2 * edge) / n
    for i in range(n):
        a = edge + i * bw + 0.3
        b = edge + (i + 1) * bw - 0.3
        h.pane(frame, w, a - 0.1, b + 0.1, z0 - 0.12, z1 + 0.12, 0.10)
        h.pane(mat, w, a, b, z0, z1, 0.12)
        k = max(1, round((b - a) / 2.6))
        for j in range(1, k):
            s_ = a + (b - a) * j / k
            h.pane(frame, w, s_ - 0.06, s_ + 0.06, z0, z1, 0.13)


def sign_on(h, p, top, z0, z1, word, letters, board=None, frac=0.62, max_h=None):
    """Brand name on the longest wall, centred, on an optional board."""
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len < len(word) * 0.7 + 4:
        return
    wide = min(w.len - 4.0, max(len(word) * 1.15 + 3.0, w.len * 1.0 if frac >= 1 else 0))
    wide = min(wide, w.len * frac)
    s0, s1 = w.len / 2 - wide / 2, w.len / 2 + wide / 2
    if board:
        h.pane(board, w, s0, s1, z0 - 0.06, z1 + 0.06, 0.135)
    high = (max_h or (z1 - z0) * 0.62)
    h.text(w, w.len / 2, z0 + (z1 - z0 - high) / 2 - high * 0.12, high, word, letters, 0.16, most=wide - 1.4)


def shed(h, s, wall="WallGrey", seam="Seam", fascia="Obi", letters="Letters", board=None, sign="", ground=4.2,
         seed=0, vents=6, storey=4.4, glazed="long", solar=0, sign_frac=0.62, sign_h=None):
    """A big-box store: panelled walls with vertical seams, a coloured fascia band, glazed shop bays
    along the long walls, the name on the longest wall, a flat roof with air units."""
    p = plan(s)
    n, ground, fy, top = storeys(s, storey, ground)
    h.shell(wall, p, 0, top)
    for k, w in enumerate(outer(h, p)):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.7, 0.06)
        kk = max(1, round(w.len / 2.6))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane(seam, w, ss - 0.03, ss + 0.03, 0.7, top - 1.9, 0.05)
        h.pane(fascia, w, 0, w.len, top - 1.65, top - 0.15, 0.09)
        h.pane(wall, w, 0, min(0.55, w.len / 4), 0, top, 0.11)
        h.pane(wall, w, max(w.len - 0.55, w.len * 0.75), w.len, 0, top, 0.11)
        if glazed == "long" and w.len > 24 or (isinstance(glazed, tuple) and k in glazed):
            glazing_band(h, w, 1.05, min(3.35, ground - 0.5), 1.2, 6.5)
    roof(h, p, top, rim=0.9)
    if vents:
        plant(h, p, top, seed, vents=vents, lights=0, solar=solar)
    if sign:
        sign_on(h, p, top, top - 1.55, top - 0.22, sign, letters, board, sign_frac, sign_h)


def mall(h, s, wall="WallWarm", trim="Trim", glassc="GlassBlue", sign="CENTRAL", board="Board", letters="SignRed",
         storey=3.4, ground=4.8, bay=3.0, seed=0, vents=4):
    """A department store or small mall: rows of windows and floor bands, a shop base and a name board."""
    homes(h, s, wall=wall, trim=trim, glass=glassc, rail="GlassPale", storey=storey, ground=ground, bay=bay,
          seed=seed, vents=vents, every=0, slab=False)
    p = plan(s)
    sign_on(h, p, s["h"], s["h"] - 2.45, s["h"] - 1.05, sign, letters, board, 0.6, 1.05)


def draw(h, s, key):
    if key == "obi":
        shed(h, s, wall="WhitePanel", fascia="Obi", sign="OBI", ground=4.2, seed=101, vents=6, glazed="long", sign_frac=0.45)
    elif key == "hornbach":
        shed(h, s, wall="WallGrey", fascia="Hornbach", sign="HORNBACH", ground=4.4, seed=103, vents=8, glazed="long")
    elif key == "hornbachgarden":
        shed(h, s, wall="WhitePanel", fascia="Hornbach", sign="HORNBACH", ground=3.6, seed=107, vents=3, glazed="long", sign_frac=0.8)
    elif key == "xxxlutz":
        shed(h, s, wall="WhitePanel", fascia="Board", letters="SignRed", sign="XXXLUTZ", ground=4.6, seed=109, vents=5, glazed="long")
    elif key == "siko":
        shed(h, s, wall="Panel", fascia="Navy", sign="SIKO", ground=4.4, seed=113, vents=4, glazed="long", sign_frac=0.5)
    elif key == "kauflandtrnavska":
        shed(h, s, wall="WallGrey", fascia="SignRed", sign="Kaufland", ground=4.4, seed=127, vents=6, glazed="long", sign_frac=0.5)
    elif key == "freshmarket":
        shed(h, s, wall="Panel2", fascia="Green", letters="Orange", sign="FRESH MARKET", ground=4.4, seed=131, vents=5, glazed="long")
    elif key == "central":
        mall(h, s, wall="WallWarm", trim="Trim", glassc="GlassBlue", sign="CENTRAL", board="Board", letters="SignRed", storey=3.4, ground=5.0, bay=3.0, seed=137, vents=4)
    elif key == "retro":
        mall(h, s, wall="Panel", trim="Trim", glassc="Glass", sign="RETRO", board="SignRed", letters="Letters", storey=3.4, ground=4.6, bay=2.9, seed=139, vents=4)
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
        print("#", key, pid, s["h"], s["k"], s.get("n"))
        h = House(**COLOURS)
        draw(h, s, key)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
