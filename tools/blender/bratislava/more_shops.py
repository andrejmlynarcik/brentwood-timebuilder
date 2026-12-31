"""The remaining big stores, supermarkets and shopping centres of Bratislava on the map:
Lidl, Billa, Tesco Expres/Supermarket, OBI and Hornbach big-boxes, furniture and building
supply stores, and the malls and department stores without a model yet (Styla, K1, Cubicon,
Glavica, Prior, My, OD Dunaj, Soravia and the smaller ones). Outlines and heights are the real
tile plots; fascias follow each chain's colours, with the name in plain letters, never a logo.
Usage: blender --background --python tools/blender/bratislava/more_shops.py -- <raw folder> [plot ids...]
Then compress raw ba_<plot>.glb and run register.py. Sources and guesses: docs/build/more-shops.md.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from groceries import COLOURS as GROC_COLOURS, draw as grocery_draw  # noqa: E402
from kit import House, export  # noqa: E402
from mlynske import GLOW, plot_shape  # noqa: E402
from shops import mall, shed  # noqa: E402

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
COLOURS = {**GROC_COLOURS, "DarkBlue": "223b55", "Navy2": "1d3557", "SignRed": "c8102e", "Board": "f4f2ec", "WhitePanel": "e4e3df"}

# key: (plot id, kind, sign, options)
# kind "mall": the windowed mall/department-store builder; "shed": the panelled big-box builder;
# "grocery": the chain helpers already used for the Lidl, Billa, Tesco, Kaufland and Terno look.
AREA = {
    # ---- supermarkets
    "lidl_bory_juh": (1062729, "grocery", "lidl", "LIDL"),
    "lidl_devinska": (1059851, "grocery", "lidl", "LIDL"),
    "lidl_lamac": (1063660, "grocery", "lidl", "LIDL"),
    "lidl_kitsee": (1063257, "grocery", "lidl", "LIDL"),
    "lidl_rusovce": (1069755, "grocery", "lidl", "LIDL"),
    "billa_plus_petrzalka": (1063792, "grocery", "billa", "BILLA PLUS"),
    "billa_race": (1021074, "grocery", "billa", "BILLA"),
    "billa_petrzalka_juh": (1065572, "grocery", "billa", "BILLA"),
    "billa_highrise": (1013489, "mall", "BILLA", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.2, ground=4.5, bay=3.0)),
    "tesco_zlate_piesky": (1058100, "shed", "TESCO", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.4, vents=8, frac=0.35)),
    "tesco_sevcenkova": (1008090, "grocery", "mall", "TESCO EXPRES"),
    "tesco_halova": (1008151, "grocery", "mall", "TESCO SUPERMARKET"),
    "tesco_lamac": (1064680, "grocery", "mall", "TESCO EXPRES"),
    "tesco_kresankova": (1050758, "grocery", "mall", "TESCO EXPRES"),
    "tesco_americke": (1013223, "grocery", "mall", "TESCO EXPRES"),
    "tesco_blagoevova": (1015428, "grocery", "mall", "TESCO EXPRES"),
    "tesco_mlynarovicova": (1028822, "grocery", "mall", "TESCO EXPRES"),
    "tesco_rusovce": (1048503, "grocery", "mall", "TESCO EXPRES"),
    "terno_rusovce": (1010343, "grocery", "terno", "TERNO"),
    "kaufland_lamac": (1062276, "grocery", "kaufland", "Kaufland"),
    # ---- DIY, furniture and big-box stores
    "obi_lamac": (1063235, "shed", "OBI", dict(wall="WhitePanel", fascia="Obi", letters="Letters", ground=4.2, vents=8, frac=0.35)),
    "hornbach_bory": (1062285, "shed", "HORNBACH", dict(wall="WallGrey", fascia="Hornbach", letters="Board", ground=4.4, vents=8, frac=0.4)),
    "asko": (1058116, "shed", "ASKO", dict(wall="WallGrey", fascia="Navy2", letters="Board", ground=4.2, vents=5, frac=0.35)),
    "merkury_bory": (1062444, "shed", "MERKURY MARKET", dict(wall="WallGrey", fascia="Green", letters="Board", ground=4.2, vents=6, frac=0.55)),
    "merkury_ruz": (1057628, "shed", "MERKURY MARKET", dict(wall="WallGrey", fascia="Green", letters="Board", ground=4.0, vents=5, frac=0.55)),
    "merkury_design": (1057709, "shed", "MERKURY DESIGN", dict(wall="WhitePanel", fascia="Green", letters="Board", ground=4.0, vents=4, frac=0.5)),
    "leier": (1072840, "shed", "LEIER", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.0, vents=5, frac=0.35)),
    "alza": (1007905, "shed", "ALZA", dict(wall="WhitePanel", fascia="Green", letters="Board", ground=4.2, vents=5, frac=0.3)),
    "hanak": (1031426, "shed", "HANAK CENTRUM", dict(wall="WallGrey", fascia="Navy2", letters="Board", ground=4.0, vents=5, frac=0.5)),
    "kusyn": (1057887, "shed", "KUSYN", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.0, vents=4, frac=0.35)),
    "ptacek": (1062458, "shed", "PTACEK", dict(wall="WhitePanel", fascia="SignRed", letters="Board", ground=4.0, vents=4, frac=0.35)),
    "shopando": (1057565, "shed", "SHOPANDO", dict(wall="WallGrey", fascia="DarkBlue", letters="Board", ground=4.0, vents=3, frac=0.4)),
    "laksmi": (1057550, "shed", "LAKSMI", dict(wall="WallGrey", fascia="Green", letters="Board", ground=4.0, vents=3, frac=0.35)),
    "mmtel": (1005302, "shed", "MMTEL", dict(wall="WallGrey", fascia="Navy2", letters="Board", ground=4.0, vents=4, frac=0.35)),
    "sportmall_bory": (1063228, "shed", "SPORT MALL", dict(wall="WhitePanel", fascia="SignRed", letters="Board", ground=4.2, vents=5, frac=0.45)),
    "lightpark": (1056498, "shed", "LIGHT PARK", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.0, vents=3, frac=0.4)),
    # ---- shopping centres, department stores and retail parks
    "styla_park": (1058018, "shed", "STYLA", dict(wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=4.2, vents=8, frac=0.25)),
    "oc_styla": (1058016, "shed", "OC STYLA", dict(wall="WallGrey", fascia="SignRed", letters="Board", ground=4.2, vents=8, frac=0.25)),
    "soravia": (1057727, "mall", "SORAVIA", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=3.1)),
    "k1": (1063802, "mall", "K1 SHOPPING", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=3.0)),
    "cubicon": (1053916, "mall", "GALERIA CUBICON", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=3.0)),
    "glavica": (1060592, "mall", "OC GLAVICA", dict(wall="Panel", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=2.9)),
    "ruz_park": (1033911, "mall", "OC RUZINOV", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=3.0)),
    "buducnost": (1034063, "mall", "OC BUDUCNOST", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.7, bay=3.0)),
    "helios": (1031222, "mall", "OC HELIOS", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.4, bay=3.0)),
    "prima_park": (1033916, "mall", "PRIMA PARK", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.7, bay=3.0)),
    "kramare_oc": (1016522, "mall", "OC KRAMARE", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.6, bay=3.0)),
    "prior": (1011031, "mall", "PRIOR", dict(wall="Panel", trim="Trim", glassc="GlassBlue", board="SignRed", letters="Board", storey=3.3, ground=4.8, bay=2.9)),
    "my_bratislava": (1012613, "mall", "MY BRATISLAVA", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=3.0)),
    "od_dunaj": (1010884, "mall", "OD DUNAJ", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=2.9)),
    "u_maxa": (1042230, "mall", "U MAXA", dict(wall="WallWarm", trim="Trim", glassc="GlassBlue", board="Board", letters="SignRed", storey=3.3, ground=4.8, bay=3.0)),
}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    # collect from all existing builders too, so a rebuild never overwrites a model twice
    from groceries import AREA as GROCERY_AREA
    known = set()
    for pid, *_ in AREA.values():
        known.add(pid)
    for key, (pid, kind, first, second) in AREA.items():
        if ONLY and pid not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        h = House(**COLOURS)
        sign = second if kind == "grocery" else first
        extra = None if kind == "grocery" else second
        print("#", key, pid, sign)
        if kind == "grocery":
            grocery_draw(h, s, key, first, second)
        elif kind == "shed":
            o = extra
            shed(h, s, wall=o["wall"], fascia=o["fascia"], letters=o["letters"], sign=sign, ground=o["ground"],
                 seed=pid % 97, vents=o["vents"], glazed="long", sign_frac=o["frac"])
        else:
            o = extra
            mall(h, s, wall=o["wall"], trim=o["trim"], glassc=o["glassc"], sign=sign, board=o["board"],
                 letters=o["letters"], storey=o["storey"], ground=o["ground"], bay=o["bay"], seed=pid % 97,
                 vents=3)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
