"""Supermarkets and market halls of Bratislava that had no model of their own: the Lidl and Billa
stores, the two remaining Kauflands (Kramáre, Dvory) and the market halls (Tržnica Blumentál,
Petržalská tržnica, Trhovisko Mlynarovičova). The same big-box builder as tools/blender/bratislava/
shops.py with each chain's fascia and name. Outlines and heights from public/data/bratislava/tiles;
docs/build/groceries.md says what is guessed.

Usage:
    blender --background --python tools/blender/bratislava/groceries.py -- <out folder> [names...]
Then compress each raw ba_<plot>.glb and run register.py.
"""
import os
import sys

import bpy

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import House, export  # noqa: E402
from mlynske import GLOW, plot_shape  # noqa: E402
from shops import COLOURS as SHOP_COLOURS, mall, shed  # noqa: E402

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

COLOURS = {**SHOP_COLOURS, "LidlNavy": "0053a0", "LidlYellow": "ffd500", "BillaYellow": "f9d616"}

# key: (plot id, chain, sign)
AREA = {
    "lidl_ovsiste": (1014072, "lidl", "LIDL"), "lidl_ruzova": (1026961, "lidl", "LIDL"),
    "lidl_posen": (1037654, "lidl", "LIDL"), "lidl_ostredky": (1038406, "lidl", "LIDL"),
    "lidl_trnavka": (1041987, "lidl", "LIDL"), "lidl_slovany": (1023858, "lidl", "LIDL"),
    "lidl_kopcany": (1005393, "lidl", "LIDL"), "lidl_luky": (1010131, "lidl", "LIDL"),
    "billa_lido": (1012456, "billa", "BILLA"), "billa_slnocnice": (1011877, "billa", "BILLA"),
    "billa_ruzino": (1024986, "billa", "BILLA"), "billa_strkovec": (1027448, "billa", "BILLA"),
    "billa_luky": (1007737, "billa", "BILLA"), "billa_haje": (1012221, "billa", "BILLA"),
    "kaufland_kramare": (1000894, "kaufland", "Kaufland"), "kaufland_dvory": (1008058, "kaufland", "Kaufland"),
    "trznica_blumental": (1020386, "market", "TRŽNICA"), "trznica_petrzalka": (1005377, "market", "PETRŽALSKÁ TRŽNICA"),
    "trhovisko_mlynarovicova": (1014067, "market", "TRHOVISKO"),
    # West districts: Karlova Ves, Dúbravka and Devín
    "lidl_dubravka": (1048434, "lidl", "LIDL"), "billa_dubravka": (1048567, "billa", "BILLA"),
    "kaufland_dubravka": (1051742, "kaufland", "Kaufland"),
    "lidl_kv": (1052988, "lidl", "LIDL"), "billa_kv_kresankova": (1050767, "billa", "BILLA"),
    "billa_kv": (1052239, "billa", "BILLA"), "viva_billa_kv": (1053535, "billa", "VIVA BILLA"),
    "terno_kv": (1050760, "terno", "TERNO"), "terno_kv_majernikova": (1050934, "terno", "TERNO"),
    "saratov": (1048666, "mall", "OD SARATOV"), "saratov2": (1048669, "mall", "OD SARATOV II"),
    "dubrawa": (1048836, "mall", "OC DUBRAWA"), "od_centrum": (1051197, "mall", "OD CENTRUM"),
    "galeria_kv": (1053594, "mall", "GALÉRIA"),
}


def draw(h, s, key, chain, sign):
    pid = s["id"]
    if chain == "lidl":  # blue fascia, yellow name, white panelled sheds
        shed(h, s, wall="WhitePanel", fascia="LidlNavy", letters="LidlYellow", sign=sign, ground=4.2, seed=pid % 97,
             vents=3, glazed="long", sign_frac=0.4)
    elif chain == "billa":  # white board with the red name and a yellow band under it
        shed(h, s, wall="WallGrey", fascia="Board", letters="SignRed", sign=sign, ground=4.0, seed=pid % 97,
             vents=3, glazed="long", sign_frac=0.45)
    elif chain == "kaufland":
        shed(h, s, wall="WallGrey", fascia="SignRed", sign=sign, ground=4.4, seed=pid % 97, vents=5, glazed="long", sign_frac=0.5)
    elif chain == "terno":  # red fascia and white name
        shed(h, s, wall="WallGrey", fascia="SignRed", sign=sign, ground=4.2, seed=pid % 97, vents=3, glazed="long", sign_frac=0.45)
    elif chain == "mall":  # department stores and small shopping centres
        mall(h, s, wall="WallWarm", trim="Trim", glassc="GlassBlue", sign=sign, board="Board", letters="SignRed", storey=3.3, ground=4.7, bay=3.0, seed=pid % 97, vents=4)
    else:  # market halls: grey walls, green fascia, orange name
        shed(h, s, wall="Panel2", fascia="Green", letters="Orange", sign=sign, ground=4.2, seed=pid % 97,
             vents=3, glazed="long", sign_frac=0.8)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for key, (pid, chain, sign) in AREA.items():
        if ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        print("#", key, pid, s["h"], s["k"], s.get("n"))
        h = House(**COLOURS)
        draw(h, s, key, chain, sign)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
