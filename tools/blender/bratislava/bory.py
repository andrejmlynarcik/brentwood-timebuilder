"""Bory: Bory Mall, Bory hospital and every non-park building within 400 m of either (50 plots).
The two big buildings are drawn in their own modern style; the retail boxes use the workshop
big-box builder, the apartment blocks the campus builder and tiny kiosks a small pavilion.
Usage: blender --background --python tools/blender/bratislava/bory.py -- <raw folder> [plot ids...]
Then compress raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/bory.md.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import west_schools as ws  # noqa: E402
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, export  # noqa: E402
from nearby_lists import BORY  # noqa: E402
from shops import COLOURS as SHOP_COLOURS, glazing_band, shed, sign_on  # noqa: E402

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

GLOW = {**ws.GLOW, "ShopCool": 0.25, "SignRed": 0.05, "Shop": 0.22, "WindowWarm": 0.4, "Letters": 0.18}

BORY_COL = {**ws.COLOURS, "Board": "f4f2ec", "SignRed": "d33a2c", "DarkBlue": "223b55", "ShopCool": "9fc1d0",
            "WhitePanel": "e8e7e3", "WallGrey": "dcdcd8", "Navy": "1d3557", "Shop": "4e788b"}
HOSP = {**ws.COLOURS, **ws.PALETTES["campus_white"], "Wall": "f2f1ed", "Wall2": "d7dde0", "Accent": "d15a45",
        "Accent2": "4f8197", "Trim": "f4f3ee", "Frame": "fbfaf6", "Glass": "3e6171", "GlassBlue": "6592a5",
        "Plinth": "8c9294", "Roof": "777f82", "Red": "be3a32"}
MALL = {**ws.COLOURS, **ws.PALETTES["campus_modern"], "Wall": "ebe7dc", "Wall2": "d4cdbc", "Accent": "d04432",
        "Accent2": "3e6783", "Trim": "f4f1e8", "Frame": "faf8f2", "Glass": "3c5e6f", "GlassBlue": "6e98aa",
        "Plinth": "8d8c85", "Shop": "4c788e", "ShopCool": "9fc1d0", "Board": "f4f2ec", "SignRed": "d33a2c",
        "DarkBlue": "223b55", "Panel": "31495a", "Vent": "a4a6a3", "Seam": "bcb8ad"}
RETAIL = {
    1062747: dict(sign="MOBELIX", wall="WhitePanel", fascia="SignRed", letters="Board", ground=4.2, vents=7, frac=0.45),
    1063226: dict(sign="T.O.P. AUTO", wall="WallGrey", fascia="DarkBlue", letters="Board", ground=4.0, vents=5, frac=0.45),
    1062752: dict(sign="AUTOPOLIS", wall="WhitePanel", fascia="Navy", letters="Board", ground=4.2, vents=3, frac=0.45),
    1063211: dict(sign="CALZEDONIA", wall="WhitePanel", fascia="Dark", letters="Board", ground=4.0, vents=2, frac=0.5),
    1062755: dict(sign="BORY 1", wall="WhitePanel", fascia="DarkBlue", letters="Board", ground=3.4, vents=5, frac=0.28),
    1063216: dict(sign="BORY", wall="WallGrey", fascia="Board", letters="SignRed", ground=4.0, vents=4, frac=0.3),
    1063223: dict(sign="BORY 2", wall="WhitePanel", fascia="Board", letters="SignRed", ground=3.2, vents=1, frac=0.5),
    1062741: dict(sign="BORY", wall="WallGrey", fascia="DarkBlue", letters="Board", ground=3.6, vents=4, frac=0.25),
    1062469: dict(sign="", wall="WhitePanel", fascia="WallGrey", letters="Board", ground=4.0, vents=4, frac=0.2),
    1047706: dict(sign="", wall="WallWarm", fascia="WallGray", letters="Board", ground=3.6, vents=1, frac=0.2),
}
# Apartments and larger homes: id -> (palette, kind, height, floors, vents)
APTS = {
    1062470: ("tower_white", "tower", 21.8, 7, 2), 1062474: ("tower_warm", "tower", 18.9, 6, 2),
    1062730: ("tower_white", "tower", 18.9, 6, 2), 1062731: ("campus_white", "campus", 18.9, 6, 4),
    1062732: ("campus_cream", "campus", 15.9, 5, 3), 1062734: ("tower_warm", "tower", 18.9, 6, 2),
    1062737: ("campus_white", "campus", 12.9, 4, 3), 1062738: ("campus_cream", "campus", 15.9, 5, 3),
    1062739: ("campus_white", "campus", 15.9, 5, 3), 1062740: ("campus_white", "campus", 18.9, 6, 4),
    1062742: ("campus_cream", "campus", 12.9, 4, 3), 1062744: ("tower_white", "tower", 18.9, 6, 2),
    1062746: ("campus_cream", "campus", 15.9, 5, 3), 1062750: ("school_village", "school", 8.5, 2, 2),
}
# Tiny unnamed shops and kiosks: id -> palette accent index; sign is optional.
KIOSKS = {
    1047688: 1, 1047699: None, 1047701: None, 1047720: 2, 1048955: None, 1048956: 3,
    1062751: None, 1062757: 1, 1062758: 2, 1063209: 3, 1063210: 0, 1063213: 1, 1063215: None, 1063217: 2,
    1063219: 3, 1063220: 0, 1063222: ("DEICHMANN", 0), 1063225: None, 1063227: 2,
    1062472: None, 1062735: None, 1062745: None,
}


def draw_mall(h, s):
    """Bory Mall: one long two-storey shopping centre on the real 40,000 m2 outline, with cream
    cladding, a dark base and shopfront glazing, a red fascia name board, glazed entrance porches,
    a flat roof with plant, and the service ramps left simple."""
    p = plan(s)
    top = 7.0
    h.shell("Wall", p, 0, top)
    walls = outer(h, p)
    for k, w in enumerate(walls):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.85, 0.06)
        h.pane("Wall2", w, 0, w.len, 0.85, 1.05, 0.06)
        h.pane("Trim", w, 0, w.len, 5.55, 5.95, 0.08)
        h.pane("SignRed", w, 0, w.len, 5.95, 6.85, 0.10)
        # vertical seams every few metres on the upper wall
        n = max(1, round(w.len / 3.0))
        for i in range(1, n):
            ss = w.len * i / n
            h.pane("Wall2", w, ss - 0.035, ss + 0.035, 1.05, 5.55, 0.055)
        # strip windows above the shops on the long sides
        if w.len > 18:
            for i in range(max(1, round(w.len / 9.0))):
                a, b = w.len * i / max(1, round(w.len / 9.0)), w.len * (i + 1) / max(1, round(w.len / 9.0))
                h.pane("Frame", w, a + 0.7, b - 0.7, 4.15, 5.2, 0.08)
                h.pane("GlassBlue", w, a + 0.85, b - 0.85, 4.28, 5.08, 0.10)
        if w.len > 24:
            glazing_band(h, w, 1.15, 3.65, 1.0, 7.0, mat="ShopCool")
    # three entrance porches with glazed screens and canopies at spread positions on the longest walls
    longest = sorted(walls, key=lambda q: -q.len)[:4]
    for w in longest[:2]:
        for frac in (0.3, 0.72):
            ss = w.len * frac
            half = 3.8
            h.pane("Frame", w, ss - half - 0.2, ss + half + 0.2, 0.0, 4.4, 0.10)
            h.pane("ShopCool", w, ss - half, ss + half, 0.1, 3.9, 0.13)
            for q in range(1, 4):
                h.pane("Frame", w, ss - half + 2 * half * q / 4 - 0.07, ss - half + 2 * half * q / 4 + 0.07, 0.1, 3.9, 0.15)
            h.pane("Trim", w, ss - half - 0.5, ss + half + 0.5, 4.45, 4.78, 0.35)
            h.pane("GlassBlue", w, ss - half, ss + half, 4.78, 4.86, 0.32)
    # red fascia panels carrying the name on two long walls
    for w in longest[:2]:
        if w.len < 16:
            continue
        wide = min(w.len * 0.3, 15.0)
        s0, s1 = w.len / 2 - wide / 2, w.len / 2 + wide / 2
        h.pane("Board", w, s0, s1, 5.98, 6.82, 0.13)
        h.text(w, w.len / 2, 6.12, 0.58, "BORY MALL", "SignRed", 0.17, most=wide - 1.0)
    roof(h, p, top, rim=0.85)
    plant(h, p, top, 139, vents=7, lights=0, solar=2)


def draw_hospital(h, s):
    """Nemocnica Bory: five-storey white hospital campus block with orange-red and blue accents,
    ribbon glazing, a main entrance canopy and a red helipad circle on the flat roof."""
    cfg = dict(name="NEMOCNICA BORY", kind="campus", palette="bory_hospital", mode="ribbon", height=15.8,
               floors=5, vents=7, solar=2)
    ws.build_school(h, s, cfg)
    # A simple helipad mark on a raised roof pad near the middle of the outline.
    p = plan(s)
    spot = p.representative_point()
    # lift the pad above the roof deck and the plant boxes
    h.prism("Trim", h.ngon(12, 4.8, spot.x, spot.y), 16.05, 16.35)
    h.prism("Red", h.ngon(12, 4.15, spot.x, spot.y), 16.35, 16.42)
    h.prism("Trim", h.ngon(12, 3.95, spot.x, spot.y), 16.42, 16.47)
    h.block("Trim", (spot.x, spot.y), Vector((1, 0)), 0.55, 2.3, 16.47, 16.52)
    h.block("Trim", (spot.x, spot.y), Vector((0, 1)), 2.3, 0.55, 16.47, 16.52)


def draw_kiosk(h, s, spec):
    """A tiny shop, kiosk or utility hut on its real outline: flat roof, glazed shopfront or
    door, and an optional fascia name."""
    p = plan(s, least=0.08)
    top = max(2.4, s["h"] - 0.55)
    wall_mat, fascia, letters = ("WhitePanel", "DarkBlue", "Board")
    sign = ""
    if spec is not None and isinstance(spec, tuple):
        sign, _ = spec
    elif isinstance(spec, int):
        fascia = ("DarkBlue", "SignRed", "Accent2", "Navy")[spec % 4]
    h.shell("Wall", p, 0, top)
    walls = outer(h, p)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.4, 0.05)
        h.pane(fascia, w, 0, w.len, top - 0.75, top - 0.1, 0.08)
    w = max(walls, key=lambda q: q.len)
    if w.len > 2.2:
        if sign:
            wide = min(w.len - 1.0, 8.0)
            s0, s1 = w.len / 2 - wide / 2, w.len / 2 + wide / 2
            h.pane(letters, w, s0, s1, top - 0.68, top - 0.18, 0.095)
            h.text(w, w.len / 2, top - 0.64, 0.36, sign, fascia, 0.12, most=wide - 0.6)
        a, b = w.len * 0.18, w.len * 0.82
        h.pane("Frame", w, a - 0.12, b + 0.12, 0.25, min(top - 0.9, 2.5), 0.07)
        h.pane("ShopCool", w, a, b, 0.35, min(top - 1.0, 2.38), 0.10)
        mid = (a + b) / 2
        h.pane("Frame", w, mid - 0.06, mid + 0.06, 0.35, min(top - 1.0, 2.38), 0.12)
    h.lid("Flat", p, top)
    h.ring("Trim", p.exterior.coords[:], 0, 0.2, top - 0.02, top + 0.28)


def build_one(pid):
    s = ws.plot_shape(pid)
    s["id"] = pid
    c = s["c"]
    if pid == 1062756:
        h = House(**MALL)
        draw_mall(h, s)
        return h, c
    if pid == 1062753:
        h = House(**HOSP)
        draw_hospital(h, s)
        return h, c
    if pid in RETAIL:
        cfg = RETAIL[pid]
        if s["a"] < 800:
            h = House(**{**SHOP_COLOURS, **BORY_COL})
            draw_kiosk(h, s, (cfg["sign"], 0) if cfg["sign"] else None)
            return h, c
        h = House(**{**SHOP_COLOURS, **BORY_COL})
        ground = min(cfg["ground"], max(2.4, s["h"] - 1.2))
        shed(h, s, wall=cfg["wall"], fascia=cfg["fascia"], letters=cfg["letters"], sign=cfg["sign"],
             ground=ground, seed=pid % 97, vents=cfg["vents"], glazed="long", sign_frac=cfg["frac"])
        return h, c
    if pid in APTS:
        pal, kind, height, floors, vents = APTS[pid]
        h = ws.West(**ws.colours(pal))
        cfg = dict(name="", kind=kind, palette=pal, mode="ribbon" if kind in ("campus", "tower") else "windows",
                   height=height, floors=floors, vents=vents)
        ws.build_school(h, s, cfg)
        return h, c
    if pid in KIOSKS:
        h = House(**{**SHOP_COLOURS, **BORY_COL})
        draw_kiosk(h, s, KIOSKS[pid])
        return h, c
    # small village houses and residual outbuildings
    if s["a"] < 20:
        h = House(**{**SHOP_COLOURS, **BORY_COL})
        draw_kiosk(h, s, None)
        return h, c
    h = ws.West(**ws.colours("school_village"))
    top = max(3.0, min(7.0, s["h"] - 0.5))
    cfg = dict(name="", kind="school", palette="school_village", mode="windows", height=top, floors=1 if top < 5.8 else 2,
               vents=1, roof="pitched", roof_mat="Tile", roof_slope=0.62)
    ws.build_school(h, s, cfg)
    return h, c


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in BORY:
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
