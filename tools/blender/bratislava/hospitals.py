"""Bratislava's hospital and polyclinic buildings: all 63 plots that Overture classes as hospital
or medical (plus the service pavilions of the Kramare and NOU campus), minus Bory hospital which
is drawn by bory.py. Pavilions use the campus builder with hospital palettes, tall blocks become
towers, and the main sites carry their names. Usage:
    blender --background --python tools/blender/bratislava/hospitals.py -- <raw folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/hospitals.md.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import west_schools as ws  # noqa: E402
from kit import House, export  # noqa: E402
from nearby_lists import HOSPITALS  # noqa: E402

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

GLOW = {**ws.GLOW, "Red": 0.05, "Letters": 0.18, "Shop": 0.22, "White": 0.04}

PALS = {
    "hospital_white": {**ws.COLOURS, **ws.PALETTES["campus_white"], "Wall": "f1f0ec", "Wall2": "d6dde0",
                       "Accent": "cb6048", "Accent2": "4f8197", "Trim": "f5f3ee", "Frame": "fbfaf6",
                       "Glass": "3e6171", "GlassBlue": "6592a5", "Plinth": "8c9294", "Red": "be3a32"},
    "hospital_cream": {**ws.COLOURS, **ws.PALETTES["campus_cream"], "Wall": "ece2cf", "Wall2": "d2c3a7",
                       "Accent": "c16042", "Accent2": "5a8292", "Trim": "f1eadb", "Frame": "fbf8f0",
                       "Glass": "425f6c", "GlassBlue": "6c92a2", "Plinth": "928a7e", "Red": "be3a32"},
    "hospital_grey": {**ws.COLOURS, **ws.PALETTES["campus_grey"], "Wall": "e2e4e1", "Wall2": "c5cbcc",
                      "Accent": "c5664f", "Accent2": "54798c", "Trim": "ecede9", "Frame": "f7f6f2",
                      "Glass": "41606e", "GlassBlue": "6994a6", "Plinth": "8b9090", "Red": "be3a32"},
    "hospital_pink": {**ws.COLOURS, **ws.PALETTES["campus_cream"], "Wall": "efd9d2", "Wall2": "d8b9ae",
                      "Accent": "b9503e", "Accent2": "5a7f8f", "Trim": "f6e8e2", "Frame": "fcf7f2",
                      "Glass": "405c68", "GlassBlue": "7095a4", "Plinth": "998c84", "Red": "b33a32"},
}

# Names over the main entrance; annexes stay blank. ASCII uppercase for Blender's font.
NAMES = {
    1001322: "NEMOCNICA AGEL",
    1002955: "BLOK D",
    1006231: "NEMOCNICA KOCH",
    1007838: "POLIKLINIKA STRECNIANSKA",
    1008708: "UNB NEMOCNICA STARE MESTO",
    1008754: "CHIRURGICKE CENTRUM",
    1010417: "ZDRAVOTNE STREDISKO ROVNIAKOVA",
    1011287: "ONKOLOGICKY USTAV SV. ALZBETY",
    1012756: "BEZRUCOVA OFFICES",
    1013020: "INTERNA KLINIKA",
    1013169: "UNIVERZITNA NEMOCNICA BRATISLAVA",
    1013351: "POLIKLINIKA MYTNA",
    1013673: "PROCARE BETLIARSKA",
    1014168: "POLIKLINIKA SUSTEKOVA",
    1016046: "NUSCH",
    1016050: "DIAGNOSTICKE CENTRUM",
    1016082: "BLOK A",
    1016088: "NEMOCNICNA LEKAREN",
    1016098: "PARKING KRAMARE",
    1016143: "NEMOCNICA KRAMARE",
    1016366: "NARODNY ONKOLOGICKY USTAV",
    1016373: "PAVILON RADIACNEJ ONKOLOGIE",
    1016558: "PAVILON M",
    1020372: "ZELEZNICNA NEMOCNICA",
    1021834: "ORTOPEDICKA NEMOCNICA",
    1022097: "AGEL CLINIC",
    1022160: "PROCARE CENTRAL",
    1022700: "POLIKLINIKA TEHELNA",
    1028481: "PAVILON D",
    1028802: "FAKULTNA NEMOCNICA RUZINOV",
    1034047: "ZDRAVOTNE STREDISKO DRIENOVA",
    1042947: "OCNE CENTRUM DR. BOHM",
    1048686: "ZDRAVOTNE STREDISKO ASKLEPIOS",
    1053913: "POLIKLINIKA MLYNSKA DOLINA",
    1054260: "PAVILON",
    1062753: "NEMOCNICA BORY",
    1064974: "ZDRAVOTNE STREDISKO LAMAC",
    1011994: "BLOK B",
    1011992: "BLOK D",
    1011996: "BLOK E",
    1011998: "BLOK A",
    1012000: "BLOK H",
    1011999: "NEMOCNICA SV. CYRILA A METODA",
    1027471: "MEDICINSKE CENTRUM",
    1024827: "PRO BIOS",
    1027319: "M.K.U. MED",
}


def classify(pid, s):
    lon, lat = s["c"]
    if 17.0840 < lon < 17.0925 and 48.1650 < lat < 48.1745:
        return "hospital_cream" if pid not in (1016082, 1016083) else "tower_white"
    if 17.1470 < lon < 17.1580 and 48.1525 < lat < 48.1570:
        return "hospital_pink"
    if 17.1060 < lon < 17.1220 and 48.0995 < lat < 48.1035:
        return "hospital_white"
    if 17.0990 < lon < 17.11950 and 48.1435 < lat < 48.1510:
        return "hospital_white" if pid % 2 else "hospital_cream"
    return ("hospital_white", "hospital_cream", "hospital_grey")[pid % 3]


def build_one(pid):
    s = ws.plot_shape(pid)
    s["id"] = pid
    pal = classify(pid, s)
    kind = "tower" if (s["h"] >= 24.0 or s["a"] < 260 and s["h"] >= 15.0) else "campus"
    if pal == "tower_white":
        kind = "tower"
    floor_n = max(1, min(16, round((s["h"] - 1.2) / 3.0)))
    height = max(4.2, s["h"] - 0.5)
    name = NAMES.get(pid, "")
    cfg = dict(name=name, kind=kind, palette=pal, mode="ribbon", height=height, floors=floor_n,
               vents=2 if kind == "tower" else (3 if s["a"] < 800 else 5),
               seed=pid % 97)
    h = ws.West(**ws.colours(pal) if pal in ws.PALETTES else PALS[pal])
    ws.build_school(h, s, cfg)
    return h, s["c"]


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in HOSPITALS:
        if ONLY and pid not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", pid)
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
