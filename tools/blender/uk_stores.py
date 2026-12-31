"""The remaining big stores and shopping centres in the UK towns of the Brentwood map: Tesco, Asda,
Lidl, Aldi, Iceland, B&M/Home Bargains, B&Q, Homebase, Wickes-type builders' merchants, Currys,
Halfords, Dunelm, SCS, DFS, Matalan, Pets at Home, furniture and carpet stores, garden centre and
the remaining trade counters. Outlines and heights are the real plots in public/data/tiles.
Usage: blender --background --python tools/blender/uk_stores.py -- <raw folder> [plot ids...]
Then compress raw ukshop_<plot>.glb with gltf-transform optimize --compress meshopt and add the
entries to src/game/glbModels.ts. Sources and guesses: docs/build/uk-stores.md.
"""
import glob
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "bratislava"))
from groceries import COLOURS as GROC_COLOURS  # noqa: E402
from kit import House, export  # noqa: E402
from mlynske import GLOW  # noqa: E402
from shops import mall, shed  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
try:
    OUT
except NameError:
    OUT = os.path.join(REPO, "public", "models")
try:
    ONLY
except NameError:
    ONLY = None
os.makedirs(OUT, exist_ok=True)

COLOURS = {**GROC_COLOURS, "DarkBlue": "223b55", "Navy2": "1d3557", "SignRed": "c8102e", "Board": "f4f2ec",
           "WhitePanel": "e4e3df", "Navy": "1d3557", "Green": "2e7d4f", "Grey": "9a9e9f", "Brick": "9b5942"}
PLOTS = {}
for f in glob.glob(os.path.join(REPO, "public", "data", "tiles", "*_*.json")):
    for p in json.load(open(f, encoding="utf8"))["plots"]:
        if p["k"] != "park":
            PLOTS[p["id"]] = p


def shape(pid):
    p = PLOTS[pid]
    return {"c": p["c"], "h": p["h"], "k": p["k"], "y": p.get("y"), "n": p.get("n"), "g": [p["g"]], "id": pid}


# pid -> (kind, sign, options); shed options: wall, fascia, letters, ground, vents, frac
# mall options are left to the shared mall builder (department-store look).
STORES = {
    127359: ("shed", "SCS", dict(wall="WallGrey", fascia="DarkBlue", letters="Board", ground=4.4, vents=5, frac=0.3)),
    16494: ("shed", "BESTWAY", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.2, vents=7, frac=0.35)),
    71666: ("shed", "TESCO EXTRA", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.4, vents=8, frac=0.4)),
    125512: ("shed", "TESCO", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.2, vents=6, frac=0.3)),
    80080: ("shed", "TESCO", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.2, vents=5, frac=0.3)),
    58055: ("shed", "TESCO SUPERSTORE", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.2, vents=4, frac=0.5)),
    67946: ("shed", "ASDA", dict(wall="WhitePanel", fascia="Green", letters="Board", ground=4.4, vents=7, frac=0.3)),
    137810: ("shed", "ASDA", dict(wall="WhitePanel", fascia="Green", letters="Board", ground=4.2, vents=6, frac=0.3)),
    137836: ("shed", "ASDA", dict(wall="WhitePanel", fascia="Green", letters="Board", ground=4.0, vents=4, frac=0.3)),
    137732: ("shed", "TK MAXX", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.0, vents=5, frac=0.35)),
    60424: ("shed", "HOWDENS", dict(wall="WhitePanel", fascia="Navy2", letters="Board", ground=4.0, vents=5, frac=0.4)),
    138863: ("shed", "HOWDENS", dict(wall="WhitePanel", fascia="Navy2", letters="Board", ground=4.0, vents=4, frac=0.4)),
    13605: ("shed", "HOWDENS", dict(wall="WhitePanel", fascia="Navy2", letters="Board", ground=4.0, vents=3, frac=0.4)),
    41429: ("shed", "HOWDENS", dict(wall="WhitePanel", fascia="Navy2", letters="Board", ground=4.0, vents=3, frac=0.4)),
    114019: ("shed", "HOWDENS", dict(wall="WhitePanel", fascia="Navy2", letters="Board", ground=4.0, vents=2, frac=0.4)),
    13937: ("shed", "SCREWFIX", dict(wall="WallGrey", fascia="Navy2", letters="Board", ground=4.0, vents=3, frac=0.42)),
    60476: ("shed", "DUNELM", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.2, vents=5, frac=0.35)),
    137737: ("shed", "B&Q", dict(wall="WhitePanel", fascia="SignRed", letters="Board", ground=4.3, vents=5, frac=0.25)),
    67462: ("shed", "HOMEBASE", dict(wall="WallGrey", fascia="Green", letters="Board", ground=4.2, vents=5, frac=0.4)),
    64160: ("shed", "MATALAN", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.2, vents=5, frac=0.35)),
    60395: ("shed", "SELCO", dict(wall="WallGrey", fascia="Navy2", letters="Board", ground=4.4, vents=5, frac=0.25)),
    144388: ("shed", "SELCO", dict(wall="WallGrey", fascia="Navy2", letters="Board", ground=4.4, vents=5, frac=0.25)),
    67666: ("grocery", "LIDL", None),
    137740: ("grocery", "LIDL", None),
    131110: ("grocery", "LIDL", None),
    60429: ("shed", "CURRYS", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.2, vents=5, frac=0.35)),
    67531: ("grocery", "ALDI", None),
    56516: ("grocery", "ALDI", None),
    55622: ("grocery", "ALDI", None),
    137811: ("shed", "DFS", dict(wall="WallGrey", fascia="DarkBlue", letters="Board", ground=4.2, vents=4, frac=0.22)),
    67469: ("shed", "PETS AT HOME", dict(wall="WallGrey", fascia="Green", letters="Board", ground=4.0, vents=4, frac=0.45)),
    137733: ("shed", "TAPI", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.0, vents=3, frac=0.22)),
    137812: ("shed", "HALFORDS", dict(wall="WhitePanel", fascia="Navy2", letters="Board", ground=4.0, vents=4, frac=0.35)),
    20026: ("shed", "FURNITURE BAY", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.0, vents=3, frac=0.45)),
    60394: ("shed", "HOME BARGAINS", dict(wall="WhitePanel", fascia="Navy2", letters="Board", ground=4.0, vents=4, frac=0.45)),
    63421: ("shed", "EVANS", dict(wall="WhitePanel", fascia="SignRed", letters="Board", ground=4.0, vents=4, frac=0.25)),
    56460: ("shed", "ICELAND", dict(wall="WhitePanel", fascia="SignRed", letters="Board", ground=4.0, vents=3, frac=0.3)),
    60396: ("shed", "WREN", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.0, vents=3, frac=0.25)),
    144375: ("shed", "MAGNET", dict(wall="WallGrey", fascia="DarkBlue", letters="Board", ground=4.0, vents=2, frac=0.3)),
    21865: ("shed", "GARDEN CENTRE", dict(wall="WallGrey", fascia="Green", letters="Board", ground=3.6, vents=2, frac=0.55)),
    67509: ("shed", "CARPETRIGHT", dict(wall="WhitePanel", fascia="SignRed", letters="Board", ground=4.0, vents=3, frac=0.45)),
    57981: ("shed", "CARD FACTORY", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=3.8, vents=2, frac=0.4)),
    89922: ("shed", "SAINSBURYS LOCAL", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=3.6, vents=2, frac=0.55)),
}


def draw_grocery(h, s, sign):
    """A British supermarket big-box: blue/red fascia, name in plain letters, glazed bays."""
    if sign == "LIDL":
        shed(h, s, wall="WhitePanel", fascia="LidlNavy", letters="LidlYellow", sign=sign, ground=4.2,
             seed=s["id"] % 97, vents=4, glazed="long", sign_frac=0.32)
    else:  # ALDI
        shed(h, s, wall="WhitePanel", fascia="Navy2", letters="Board", sign=sign, ground=4.2,
             seed=s["id"] % 97, vents=4, glazed="long", sign_frac=0.28)


def build_one(pid):
    kind, sign, o = STORES[pid]
    s = shape(pid)
    h = House(**COLOURS)
    if kind == "grocery":
        draw_grocery(h, s, sign)
    elif kind == "shed":
        ground = min(o["ground"], max(2.6, s["h"] - 1.2))
        shed(h, s, wall=o["wall"], fascia=o["fascia"], letters=o["letters"], sign=sign, ground=ground,
             seed=pid % 97, vents=o["vents"], glazed="long", sign_frac=o["frac"])
    else:
        mall(h, s, wall="WallWarm", trim="Trim", glassc="GlassBlue", sign=sign, board="Board", letters="SignRed",
             storey=3.3, ground=4.6, bay=3.0, seed=pid % 97, vents=3)
    return h, s["c"]


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in STORES:
        if ONLY and pid not in ONLY:
            continue
        if pid not in PLOTS:
            print("MISSING", pid)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", pid, STORES[pid][1])
        try:
            h, c = build_one(pid)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
            continue
        export(h, f"ukshop_{pid}", c, OUT, {**GLOW, "ShopCool": 0.25, "Shop": 0.22, "LidlYellow": 0.08})


if __name__ == "__main__":
    main()
