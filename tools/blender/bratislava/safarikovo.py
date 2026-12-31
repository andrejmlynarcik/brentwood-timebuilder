"""Safarikovo namestie, Comenius University, Ministry of Interior and the Palace of Justice
neighbourhood: the 57 remaining non-park buildings within 130 m of the university academic library
(plot 1012640), the Ministry of Interior (1012569) and the Palace of Justice (1014673, already
modelled by history.py). The University academic library/UK building and the Ministry get custom
classical and modern government models; old houses use core.py; modern blocks/towers use the
campus/tower builder; tiny kiosks get a small flat-roof model.
Usage: blender --background --python tools/blender/bratislava/safarikovo.py -- <raw folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/government.md.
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
from gov_lists import SAFARIKOVO  # noqa: E402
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
GLOW = {**ws.GLOW, "Tile": 0.0, "SignRed": 0.05, "Shop": 0.2, "DarkBlue": 0.08}

UNI = {**ws.COLOURS, **ws.PALETTES["school_warm"], "Wall": "e9dcc0", "Wall2": "d4bd91", "Accent": "b17a55",
       "Accent2": "5d7f8e", "Trim": "f3ecda", "Frame": "fbf7ee", "Glass": "3e5864", "Plinth": "958b78",
       "Tile": "99513c", "DarkBlue": "223b55", "Board": "f4f2ec", "SignRed": "c8102e"}
MINI = {**ws.COLOURS, **ws.PALETTES["campus_grey"], "Wall": "d8d5cb", "Wall2": "bdb8ab", "Accent": "4c7088",
        "Accent2": "b18a5e", "Trim": "edeae1", "Frame": "f7f5ef", "GlassBlue": "6d96a8", "Glass": "3d5d6d",
        "Plinth": "85827a", "DarkBlue": "223b55", "Board": "f4f2ec", "SignRed": "c8102e", "Metal": "929a9c"}


def university_uk(h, s):
    """Comenius University academic library / university building at Safarikovo namestie:
    a broad three-storey classical block on its real outline, cream/ochre plaster, rusticated
    plinth, floor bands, tall framed windows with sills and pediments, pilaster strips, deep
    cornice, hipped tile roof, and a columned central entrance with the university name."""
    p = plan(s)
    z = 14.6
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.15, 0.08)
        h.pane("Wall2", w, 0, w.len, 1.15, 1.38, 0.06)
        for zz in (5.25, 9.75):
            h.pane("Trim", w, 0, w.len, zz, zz + 0.24, 0.10)
        h.pane("Trim", w, 0, w.len, z - 0.52, z, 0.16)
        h.pane("Wall2", w, 0, w.len, z - 0.75, z - 0.52, 0.13)
        n = max(1, int(w.len / 4.2))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            if not (0.9 < ss < w.len - 0.9):
                continue
            # three floors of tall windows, with frames, sills and small pediments
            for zb, zt in ((1.95, 4.35), (6.0, 8.65), (10.45, 13.05)):
                if zt > z - 0.9:
                    continue
                h.pane("Trim", w, ss - 0.68, ss + 0.68, zb - 0.15, zt + 0.35, 0.07)
                h.pane("Frame", w, ss - 0.56, ss + 0.56, zb, zt, 0.095)
                h.pane("Glass", w, ss - 0.44, ss + 0.44, zb + 0.12, zt - 0.12, 0.115)
                h.pane("Frame", w, ss - 0.045, ss + 0.045, zb + 0.12, zt - 0.12, 0.13)
                h.pane("Frame", w, ss - 0.44, ss + 0.44, (zb + zt) / 2 - 0.04, (zb + zt) / 2 + 0.04, 0.13)
                h.pane("Trim", w, ss - 0.78, ss + 0.78, zb - 0.24, zb - 0.10, 0.16)
                h.pane("Trim", w, ss - 0.72, ss + 0.72, zt + 0.18, zt + 0.32, 0.14)
                if zb > 3.0:
                    h.pane("Wall2", w, ss - 0.6, ss + 0.6, zt + 0.42, zt + 0.55, 0.12)
            # pilaster strip between every second bay
            if i > 0:
                xx = i * w.len / n
                h.pane("Trim", w, xx - 0.12, xx + 0.12, 1.38, z - 0.75, 0.08)
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    hw = min(3.4, w.len * 0.16)
    # central entrance: stone portal, columns, glass doors and dark canopy
    h.pane("Wall", w, sc - hw - 1.1, sc + hw + 1.1, 0, 1.35, 0.18)
    h.pane("Trim", w, sc - hw - 0.8, sc - hw + 0.1, 0, 5.2, 0.28)
    h.pane("Trim", w, sc + hw - 0.1, sc + hw + 0.8, 0, 5.2, 0.28)
    h.pane("Trim", w, sc - hw - 0.8, sc + hw + 0.8, 4.75, 5.35, 0.32)
    h.pane("Wall2", w, sc - hw - 0.8, sc + hw + 0.8, 2.85, 3.2, 0.3)
    h.pane("Dark", w, sc - hw, sc + hw, 0.08, 3.15, 0.22)
    h.pane("Glass", w, sc - hw + 0.25, sc + hw - 0.25, 0.25, 3.0, 0.25)
    for k in range(1, 5):
        xx = sc - hw + 0.25 + (2 * hw - 0.5) * k / 5
        h.pane("Frame", w, xx - 0.06, xx + 0.06, 0.25, 3.0, 0.27)
    for sx in (-1, 1):
        cxx = sc + sx * (hw + 0.55)
        h.pane("Trim", w, cxx - 0.3, cxx + 0.3, 1.3, 4.75, 0.55)
        h.pane("Wall2", w, cxx - 0.42, cxx + 0.42, 4.55, 4.8, 0.62)
    h.pane("Trim", w, sc - hw - 1.3, sc + hw + 1.3, 5.35, 5.72, 0.38)
    if w.len > 16:
        wide = min(w.len - 6, 19.0)
        h.pane("Board", w, sc - wide / 2, sc + wide / 2, z - 2.55, z - 1.35, 0.22)
        h.text(w, sc, z - 2.42, 0.92, "UNIVERZITA KOMENSKEHO", "DarkBlue", 0.28, most=wide - 1.2)
    h.roof("Tile", p, z, slope=0.42, eaves=0.5, most=5.5)


def ministry_sk(h, s):
    """Ministry of Interior of the Slovak Republic: a modern stone-and-glass government office
    block on its real outline, pale stone piers and spandrels, blue ribbon glazing, recessed
    ground-floor entrance, flat roof with plant, and the ministry name on the front."""
    p = plan(s)
    z = 16.8
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.06)
        h.pane("Wall2", w, 0, w.len, 0.55, 0.85, 0.06)
        # ground floor: stone piers with glowing glass bays
        n = max(1, round(w.len / 4.6))
        for i in range(n):
            a, b = w.len * i / n, w.len * (i + 1) / n
            if i % 2 == 0 or w.len < 8:
                h.pane("Frame", w, a + 0.45, b - 0.45, 0.95, 3.95, 0.07)
                h.pane("GlassBlue", w, a + 0.65, b - 0.65, 1.10, 3.78, 0.10)
                mid = (a + b) / 2
                h.pane("Frame", w, mid - 0.06, mid + 0.06, 1.10, 3.78, 0.12)
        # upper ribbon glazing bands between stone spandrels and vertical fins
        for zb, zt in ((4.6, 6.55), (8.65, 10.6), (12.7, 14.65)):
            h.pane("Frame", w, 0, w.len, zb - 0.2, zt + 0.2, 0.07)
            h.pane("Glass", w, 0, w.len, zb, zt, 0.095)
            h.pane("Trim", w, 0, w.len, zb + (zt - zb) * 0.45 - 0.07, zb + (zt - zb) * 0.45 + 0.07, 0.11)
            nf = max(1, round(w.len / 3.2))
            for i in range(nf + 1):
                xx = w.len * i / nf
                h.pane("Wall", w, max(0, xx - 0.16), min(w.len, xx + 0.16), zb, zt, 0.15)
            h.pane("Trim", w, 0, w.len, zt, zt + 0.12, 0.13)
        h.pane("Trim", w, 0, w.len, z - 0.45, z, 0.14)
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    hw = min(3.6, w.len * 0.14)
    # projecting flat entrance canopy and glazed doors
    h.pane("Trim", w, sc - hw - 1.0, sc + hw + 1.0, 3.75, 4.15, 0.55)
    h.pane("Trim", w, sc - hw - 1.0, sc - hw + 0.1, 0, 3.75, 0.5)
    h.pane("Trim", w, sc + hw - 0.1, sc + hw + 1.0, 0, 3.75, 0.5)
    h.pane("Dark", w, sc - hw, sc + hw, 0.05, 3.35, 0.35)
    h.pane("GlassBlue", w, sc - hw + 0.25, sc + hw - 0.25, 0.2, 3.2, 0.38)
    for k in range(1, 4):
        xx = sc - hw + 0.25 + (2 * hw - 0.5) * k / 4
        h.pane("Frame", w, xx - 0.06, xx + 0.06, 0.2, 3.2, 0.4)
    if w.len > 14:
        wide = min(w.len - 4, 16.0)
        h.pane("Board", w, sc - wide / 2, sc + wide / 2, 6.75, 7.75, 0.18)
        h.text(w, sc, 6.86, 0.72, "MINISTERSTVO VNUTRA SR", "DarkBlue", 0.24, most=wide - 1.0)
    h.lid("Roof", p, z)
    h.ring("Trim", p.exterior.coords[:], 0, 0.35, z - 0.02, z + 0.6)
    spot = p.representative_point()
    h.block("Vent", (spot.x, spot.y), __import__("mathutils").Vector((1, 0)), 5.0, 3.0, z, z + 1.3)
    h.block("Trim", (spot.x, spot.y), __import__("mathutils").Vector((1, 0)), 5.2, 3.2, z + 1.3, z + 1.45)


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
    h.lid("Flat", p, top)
    h.ring("Trim", [tuple(q) for q in p.exterior.coords], 0, 0.2, top - 0.02, top + 0.28)


def build_one(pid):
    s = ws.plot_shape(pid)
    s["id"] = pid
    c = s["c"]
    if pid == 1012640:
        h = House(**UNI)
        university_uk(h, s)
        return h, c
    if pid == 1012569:
        h = House(**MINI)
        ministry_sk(h, s)
        return h, c
    # named modern/special neighbours
    special = {
        1012575: ("campus_modern", "campus", 20.6, 6, 4, "PEEK & CLOPPENBURG"),
        1012656: ("tower_warm", "tower", 17.4, 6, 2, "HOTEL KRYM"),
    }
    if pid in special:
        pal, kind, height, floors, vents, name = special[pid]
    elif s["k"] == "home" and s["h"] >= 13.3:
        if s["h"] >= 19.3 or s["a"] < 460:
            pal = ("tower_white", "tower_blue", "tower_warm")[pid % 3]
            kind = "tower"
            height = s["h"] - 0.7
            floors = max(5, min(13, round(s["h"] / 3.0)))
            vents = 0 if floors > 7 else 2
        else:
            pal = ("campus_white", "campus_cream")[pid % 2]
            kind = "campus"
            height = s["h"] - 0.5
            floors = max(4, min(10, round((s["h"] - 1) / 3.0)))
            vents = 3
        name = ""
    elif s["k"] in ("generic", "civic", "shop") and s["a"] >= 700 and s["h"] >= 9:
        pal = ("campus_white", "campus_grey", "campus_cream")[pid % 3]
        kind = "campus"
        height = s["h"] - 0.5
        floors = max(2, min(10, round((s["h"] - 1) / 3.0)))
        vents = 4
        name = ""
    elif s["a"] < 25:
        from shops import COLOURS as SC
        h = House(**{**ws.COLOURS, **SC})
        draw_kiosk(h, s)
        return h, c
    else:
        h, eaves = core.build(str(pid))
        return h, c
    h = ws.West(**ws.colours(pal))
    cfg = dict(name=name, kind=kind, palette=pal, mode="ribbon" if kind in ("campus", "tower") else "windows",
               height=height, floors=floors, vents=vents)
    ws.build_school(h, s, cfg)
    return h, c


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in SAFARIKOVO:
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
