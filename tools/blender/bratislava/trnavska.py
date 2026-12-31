"""Račianske mýto, Trnavské mýto and OC Central: the 99 remaining buildings within 150 m of the
three junctions/landmark (the six already modelled, including OC Central by shops.py, are left
alone). Old town houses use core.py; the modern apartment blocks, Lindner Hotel, towers, hospital
and offices use the west_schools campus/tower builder; tiny kiosks get a small flat-roofed model.
Usage: blender --background --python tools/blender/bratislava/trnavska.py -- <raw folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/trnavska.md.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import west_schools as ws  # noqa: E402
from centres import outer, plan  # noqa: E402
from kit import House, export  # noqa: E402
from trnavska_list import TRNAVSKA  # noqa: E402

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
GLOW = {**ws.GLOW, "Tile": 0.0, "SignRed": 0.05, "Shop": 0.2}
# These two are built by hospitals.py (merged with the hospital batch); keep its models, do not overwrite.
SKIP = {1020372, 1022160}

# id -> (palette, kind, height, floors, vents, name)
MODERN = {
    1022106: ("tower_blue", "tower", 82.6, 14, 0, "CENTRAL TOWER"),
    1022096: ("tower_blue", "tower", 45.8, 10, 0, "LINDNER HOTEL"),
    1022175: ("tower_white", "tower", 37.8, 12, 2, "APOLLO"),
    1022131: ("tower_white", "tower", 27.8, 9, 2, ""),
    1022147: ("tower_white", "tower", 27.8, 9, 2, ""),
    1020344: ("tower_white", "tower", 24.8, 8, 2, ""),
    1022152: ("tower_warm", "tower", 21.8, 7, 2, ""),
    1022159: ("tower_white", "tower", 21.8, 7, 2, ""),
    1022165: ("tower_warm", "tower", 21.8, 7, 2, ""),
    1022173: ("tower_white", "tower", 21.8, 7, 2, ""),
    1022177: ("tower_warm", "tower", 21.8, 7, 2, ""),
    1022188: ("tower_white", "tower", 21.8, 7, 2, ""),
    1019619: ("tower_white", "tower", 21.8, 7, 2, ""),
    1020297: ("tower_white", "tower", 15.9, 5, 2, ""),
    1020323: ("tower_warm", "tower", 18.9, 6, 2, ""),
    1022081: ("tower_white", "tower", 18.9, 6, 2, ""),
    1020292: ("campus_white", "campus", 18.9, 6, 3, ""),
    1020295: ("campus_white", "campus", 19.5, 6, 4, ""),
    1020310: ("campus_cream", "campus", 19.5, 6, 4, ""),
    1020311: ("campus_white", "campus", 18.9, 6, 3, ""),
    1020314: ("campus_cream", "campus", 15.9, 5, 3, ""),
    1020317: ("campus_white", "campus", 15.9, 5, 3, ""),
    1020337: ("campus_white", "campus", 19.5, 6, 4, ""),
    1020343: ("campus_cream", "campus", 15.9, 5, 3, ""),
    1020365: ("campus_white", "campus", 15.9, 5, 3, ""),
    1020366: ("campus_cream", "campus", 19.5, 6, 4, ""),
    1020442: ("campus_white", "campus", 18.9, 6, 4, ""),
    1020443: ("campus_cream", "campus", 12.9, 4, 3, ""),
    1020440: ("campus_white", "campus", 12.9, 4, 3, ""),
    1022102: ("campus_white", "campus", 18.9, 6, 3, ""),
    1022085: ("campus_white", "campus", 12.9, 4, 3, ""),
    1013416: ("campus_cream", "campus", 9.9, 3, 3, ""),
    1020548: ("campus_modern", "campus", 18.8, 6, 4, "DOPRAVOPROJEKT"),
    1020560: ("tower_white", "tower", 21.8, 7, 2, ""),
    1020360: ("campus_grey", "campus", 9.8, 3, 3, "ZELEZNICNE TELEKOMUNIKACIE"),
    1020372: ("campus_white", "campus", 16.0, 5, 4, "ZELEZNICNA NEMOCNICA"),
    1022088: ("campus_white", "campus", 16.6, 5, 3, "DR. MAX"),
    1022160: ("campus_white", "campus", 13.8, 4, 3, "PROCARE CENTRAL"),
    1019428: ("school_modern", "school", 9.8, 3, 3, ""),
}
KIOSK_IDS = {1013410, 1020370, 1020381, 1020551, 1019417, 1019400, 1013443, 1013451}


def draw_kiosk(h, s):
    p = plan(s, least=0.08)
    top = max(2.2, s["h"] - 0.45)
    h.shell("Wall", p, 0, top)
    walls = outer(h, p)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.4, 0.05)
        h.pane("Wall2", w, 0, w.len, top - 0.6, top - 0.1, 0.07)
    w = max(walls, key=lambda q: q.len)
    if w.len > 2.0:
        a, b = w.len * 0.2, w.len * 0.8
        h.pane("Frame", w, a - 0.1, b + 0.1, 0.3, min(top - 0.8, 2.4), 0.06)
        h.pane("Shop", w, a, b, 0.45, min(top - 0.9, 2.25), 0.09)
        h.pane("Frame", w, (a + b) / 2 - 0.05, (a + b) / 2 + 0.05, 0.45, min(top - 0.9, 2.25), 0.11)
    h.lid("Flat", p, top)
    h.ring("Trim", [tuple(q) for q in p.exterior.coords], 0, 0.2, top - 0.02, top + 0.28)


def build_one(pid):
    s = ws.plot_shape(pid)
    s["id"] = pid
    c = s["c"]
    if pid in MODERN:
        pal, kind, height, floors, vents, name = MODERN[pid]
        h = ws.West(**ws.colours(pal))
        cfg = dict(name=name, kind=kind, palette=pal, mode="ribbon" if kind in ("campus", "tower") else "windows",
                   height=height, floors=floors, vents=vents)
        ws.build_school(h, s, cfg)
        return h, c
    if pid in KIOSK_IDS or s["a"] < 25:
        from shops import COLOURS as SC
        h = House(**{**ws.COLOURS, **SC})
        draw_kiosk(h, s)
        return h, c
    # ordinary Old Town / Nové Mesto house from core.py (shapes.json has its Overture shape)
    h, eaves = core.build(str(pid))
    return h, c


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in TRNAVSKA:
        if pid in SKIP or (ONLY and pid not in ONLY):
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
