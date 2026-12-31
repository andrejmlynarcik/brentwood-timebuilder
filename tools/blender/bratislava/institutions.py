"""The remaining government institutions of Bratislava: 93 plots with ministries, courts,
prosecutors, police and fire stations, tax and customs offices, social insurance, municipal
offices and state agencies (fixed list GOV_SK in gov_lists.py). The Safarikovo/Parliament/
Bory area buildings are drawn by safarikovo.py and earlier batches; this script fills the rest.
Palettes distinguish courts (cream historic), police (blue-grey), fire (red-grey), municipal
offices and ministries; names come from GOV_NAMES (short ASCII top lines).
Usage: blender --background --python tools/blender/bratislava/institutions.py -- <raw folder> [plot ids...]
Then compress raw ba_<plot>.glb and run register.py. Sources and guesses: docs/build/government.md.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import west_schools as ws  # noqa: E402
from gov_lists import GOV_NAMES, GOV_SK  # noqa: E402
from kit import House, export  # noqa: E402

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
GLOW = {**ws.GLOW, "SignRed": 0.05, "Shop": 0.2, "DarkBlue": 0.08, "Red": 0.08, "Tile": 0.0}

PALS = {
    "gov_min": {**ws.COLOURS, **ws.PALETTES["campus_white"], "Wall": "e9e7e1", "Wall2": "d0d0ca",
                "Accent": "4d738b", "Accent2": "b1906d", "Trim": "f1efea", "Frame": "faf9f5",
                "Glass": "3d5d6d", "GlassBlue": "6b95a7", "Plinth": "8d8f8d", "DarkBlue": "223b55",
                "Board": "f4f2ec", "SignRed": "c8102e", "Tile": "9c4f3a", "Red": "b33a32"},
    "gov_office": {**ws.COLOURS, **ws.PALETTES["campus_cream"], "Wall": "ebe2d1", "Wall2": "d2c4ad",
                   "Accent": "5a7f91", "Accent2": "b67a54", "Trim": "f4eee2", "Frame": "fbf8f1",
                   "Glass": "425e6b", "GlassBlue": "6c93a3", "Plinth": "938c80", "DarkBlue": "223b55",
                   "Board": "f4f2ec", "SignRed": "c8102e", "Tile": "9c4f3a", "Red": "b33a32"},
    "gov_court": {**ws.COLOURS, **ws.PALETTES["school_white"], "Wall": "f0e9d9", "Wall2": "d9d0bd",
                  "Accent": "b2734f", "Accent2": "557b8d", "Trim": "f8f3e8", "Frame": "fdfbf6",
                  "Glass": "3e5865", "GlassBlue": "6c93a3", "Plinth": "948c7d", "DarkBlue": "223b55",
                  "Board": "f4f2ec", "SignRed": "c8102e", "Tile": "99513c", "Red": "b33a32"},
    "gov_police": {**ws.COLOURS, **ws.PALETTES["campus_grey"], "Wall": "dde2e5", "Wall2": "bfc9cf",
                   "Accent": "2f5f83", "Accent2": "c08b56", "Trim": "edf0f1", "Frame": "f8faf8",
                   "Glass": "38566a", "GlassBlue": "6c98ad", "Plinth": "858f94", "DarkBlue": "1f3b55",
                   "Board": "f4f2ec", "SignRed": "c8102e", "Tile": "8f5140", "Red": "b33a32"},
    "gov_fire": {**ws.COLOURS, **ws.PALETTES["campus_grey"], "Wall": "e4ded5", "Wall2": "c9c0b4",
                 "Accent": "b23b32", "Accent2": "8f989c", "Trim": "f2eee6", "Frame": "fbf8f2",
                 "Glass": "3e5965", "GlassBlue": "6b93a4", "Plinth": "8b857c", "DarkBlue": "223b55",
                 "Board": "f4f2ec", "SignRed": "c8102e", "Tile": "99513c", "Red": "b33a32"},
}


def classify(name):
    u = name.upper()
    if any(k in u for k in ("SUD", "PROKURAT", "PALAC")):
        return "gov_court", True
    if any(k in u for k in ("POLIC", "PZ ", "OR PZ", "INSPEKTORAT", "VÄZEN", "VEZEN", "ZBORU")):
        return "gov_police", False
    if any(k in u for k in ("HASIC", "HASIČ", "HAZ", "DHZO", "POZIAR", "POŽIAR", "ZACHRAN")):
        return "gov_fire", False
    if any(k in u for k in ("MINISTERSTVO", "VLADA", "VLÁDA", "STATNY", "ŠTATNY", "NARODNY", "NÁRODNÝ", "URAD", "ÚRAD", "FOND", "AGENT", "POKLADN", "POISTOV", "FINANCN", "FINANČN", "COLN", "COLNÝ", "DANOV", "DAŇOV", "KATASTR", "GEODEZ", "REGULAC", "OBSTARAV", "KOMPETENC", "METROLOG", "ZMOS")):
        return "gov_min", False
    return "gov_office", False


def build_one(pid):
    s = ws.plot_shape(pid)
    s["id"] = pid
    name = GOV_NAMES.get(pid, "")
    pal, court = classify(name)
    h0 = s["h"]
    # modern towers for tall or slim high-rise offices
    kind = "tower" if (h0 >= 20.0 or (h0 >= 15.0 and s["a"] < 500)) else "campus"
    if kind == "tower":
        height = max(15.0, h0 - 0.8)
        floors = max(6, min(14, round(h0 / 3.3)))
        vents = 0 if floors > 8 else 2
        name = name if s["a"] >= 600 else ""
    else:
        height = max(4.2, h0 - 0.6)
        floors = max(1, min(9, round((height - 0.7) / 3.0)))
        vents = 2 if s["a"] < 500 else (4 if s["a"] < 1800 else 5)
    # municipal offices and ministries get the white/blue palette; police/fire/court their own
    if pal == "gov_min" and any(k in name for k in ("MIESTNY", "MAGISTRAT", "SAMOSPRAV", "KLIENTSKE", "SOCIALNA", "PRACE", "POKLADN")):
        pal = "gov_office"
    h = ws.West(**PALS[pal])
    cfg = dict(name=name, kind=kind, palette=pal, mode="ribbon" if kind in ("campus", "tower") else "windows",
               height=height, floors=floors, vents=vents)
    if pid == 1012763:
        cfg["lod"] = True
    if court and kind == "campus" and h0 <= 16.5:
        cfg.update(kind="school", mode="windows", roof="pitched", roof_mat="Tile", roof_slope=0.42,
                   height=max(4.2, h0 - 1.5))
    ws.build_school(h, s, cfg)
    return h, s["c"]


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in GOV_SK:
        if ONLY and pid not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", pid, GOV_NAMES.get(pid, ""))
        try:
            h, c = build_one(pid)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
            continue
        export(h, f"ba_{pid}", c, OUT, GLOW)


if __name__ == "__main__":
    main()
