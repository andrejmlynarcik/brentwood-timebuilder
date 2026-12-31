"""Every remaining building within 250 m of Bratislava Castle or Parliament (119 plots).
Ordinary Old Town houses use core.py's house-by-house builder; castle wings, gates and walls,
the Parliament offices, Zuckermandel blocks and the parking house get their own detailed models.
Usage: blender --background --python tools/blender/bratislava/castle_parliament.py -- <raw folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Docs and guesses: docs/build/castle-parliament.md.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import west_schools as ws  # noqa: E402
from kit import House, export  # noqa: E402
from nearby_lists import CASTLE  # noqa: E402
from shops import COLOURS as SHOP_COLOURS, shed  # noqa: E402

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

GLOW = {**ws.GLOW, "Tile": 0.0, "Stone": 0.0, "Dark": 0.0}
PARL = {**ws.COLOURS, **ws.PALETTES["campus_grey"], "Wall": "9da9b1", "Wall2": "7e8e9b", "Accent": "4e6e84",
        "Accent2": "8798a3", "Trim": "d7dee2", "Frame": "eef1f2", "Glass": "3b5968", "Plinth": "7b858a"}
STONE = {**ws.COLOURS, **ws.PALETTES["school_village"], "Wall": "d8ccb3", "Wall2": "c3b495", "Accent": "9c7e5c",
         "Accent2": "798b7d", "Trim": "eee6d1", "Frame": "f6f1e4", "Glass": "40535b", "Plinth": "958a76",
         "Tile": "9d513c"}
WING = {**ws.COLOURS, **ws.PALETTES["school_warm"], "Wall": "ebdfbf", "Wall2": "d9c18a", "Accent": "b57a4f",
        "Accent2": "6d8a93", "Trim": "f3ecd9", "Frame": "fbf7eb", "Glass": "435962", "Plinth": "9a8c75",
        "Tile": "9d513c"}

# Modern blocks drawn with the west_schools campus builder: id -> (palette name, colours, kind, cfg)
MODERN = {
    1003847: ("tower_warm", None, "tower", dict(name="", height=22.7, floors=10, vents=2)),
    1004039: ("tower_white", None, "tower", dict(name="", height=20.6, floors=9, vents=2)),
    1005895: ("campus_white", None, "campus", dict(name="", height=14.3, floors=7, vents=3)),
    1005896: ("tower_white", None, "tower", dict(name="", height=14.8, floors=8, vents=2)),
    1006022: ("tower_white", None, "tower", dict(name="", height=18.0, floors=6, vents=2)),
    1005894: ("campus_grey", None, "campus", dict(name="ZUCKERMANDEL", height=18.8, floors=6, vents=5)),
    1006133: ("parl", PARL, "campus", dict(name="NARODNA RADA SR", height=14.2, floors=5, vents=5)),
    1005913: ("campus_modern", None, "campus", dict(name="BISTRONOMY", height=8.4, floors=2, vents=4)),
    1005915: ("campus_white", None, "campus", dict(name="", height=12.8, floors=4, vents=3)),
    1005916: ("campus_white", None, "campus", dict(name="", height=15.8, floors=5, vents=3)),
    1008401: ("campus_cream", None, "school", dict(name="KANCELARIA NARODNEJ RADY", height=6.3, floors=2,
                                                  roof="pitched", roof_mat="Tile", roof_slope=0.72, vents=2)),
    1008408: ("school_warm", None, "school", dict(name="HRADNA RESTAURACIA", height=6.4, floors=1,
                                                  roof="pitched", roof_mat="Tile", roof_slope=0.65, vents=1)),
}


def castle_wall(h, s, height=6.2, roof=False, name="", crenels=True):
    """A stone curtain or wing on the real outline: plinth, coursed stone bands, slit windows,
    parapet with battlements, or a shallow tile roof for a roofed wing."""
    p = core.plan(s) if hasattr(core, "plan") else None
    from centres import plan
    p = plan(s)
    h.shell("Wall", p, 0, height)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        w.rect("Plinth", 0, w.len, 0, 0.8, 0, 0.10)
        w.rect("Trim", 0, w.len, height - 0.34, height, 0, 0.10)
        for z in (2.2, 4.1):
            if z + 0.22 < height - 0.4:
                w.rect("Wall2", 0, w.len, z, z + 0.18, 0, 0.07)
        n = max(1, int(w.len / 4.6))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            if 0.9 < ss < w.len - 0.9:
                w.rect("Frame", ss - 0.24, ss + 0.24, 2.5, 3.75, 0.06, 0.13)
                w.rect("Dark", ss - 0.13, ss + 0.13, 2.62, 3.62, 0.13, 0.16)
    if roof:
        h.roof("Tile", p, height, 0.62, 0.45)
        if name:
            w = max(walls, key=lambda q: q.len)
            h.text(w, w.len / 2, height - 1.45, 0.7, name, "Letters", 0.16, most=w.len - 5)
    else:
        h.lid("Stone", p, height + 0.04)
        if crenels:
            for w in walls:
                if w.len < 2:
                    continue
                n = max(1, round(w.len / 2.2))
                for i in range(n):
                    if i % 2 == 0:
                        a = i * w.len / n
                        b = (i + 1) * w.len / n
                        h.pane("Wall", w, a, b, height, height + 0.75, 0.28)
                        h.pane("Trim", w, a, b, height + 0.75, height + 0.92, 0.34)
        if name:
            w = max(walls, key=lambda q: q.len)
            h.text(w, w.len / 2, height - 1.15, 0.65, name, "Letters", 0.32, most=w.len - 5)


def castle_gate(h, s, height=8.0, roof="tile", name=""):
    """A stone gate tower on its real outline, with a dark arched gateway on the longest face,
    slit windows, battlements or a hipped tile cap."""
    from centres import plan
    p = plan(s)
    h.shell("Wall", p, 0, height)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        w.rect("Plinth", 0, w.len, 0, 0.9, 0, 0.11)
        w.rect("Trim", 0, w.len, height - 0.4, height, 0, 0.12)
        w.rect("Wall2", 0, w.len, 0.9, 1.12, 0, 0.07)
        for i in range(max(1, int(w.len / 5.0))):
            ss = (i + 0.5) * w.len / max(1, int(w.len / 5.0))
            if 1.0 < ss < w.len - 1.0 and w is not max(walls, key=lambda q: q.len):
                w.rect("Frame", ss - 0.25, ss + 0.25, height * 0.55, height * 0.55 + 1.1, 0.06, 0.13)
                w.rect("Dark", ss - 0.14, ss + 0.14, height * 0.55 + 0.1, height * 0.55 + 1.0, 0.13, 0.16)
    w = max(walls, key=lambda q: q.len)
    s0 = w.len / 2
    hw = min(2.25, w.len * 0.17, height * 0.34)
    spring = max(1.8, height * 0.4)
    arch_pts = [(s0 - hw, 0.0), (s0 + hw, 0.0), *h.arc(s0, hw, spring, hw * 0.95)]
    h.shape("Trim", w, [(s0 - hw - 0.35, 0.0), (s0 + hw + 0.35, 0.0), *h.arc(s0, hw + 0.35, spring, (hw + 0.35) * 0.95)], 0.08)
    h.shape("Dark", w, arch_pts, 0.15)
    for k in range(5):
        xx = s0 - hw + (k + 0.5) * 2 * hw / 5
        w.rect("Wall2", xx - 0.05, xx + 0.05, 0.15, spring + hw * 0.65, 0.15, 0.19)
    if roof == "tile":
        h.roof("Tile", p, height, 0.78, 0.42)
    else:
        h.lid("Stone", p, height + 0.04)
        for ww in walls:
            if ww.len < 2:
                continue
            n = max(1, round(ww.len / 2.0))
            for i in range(0, n, 2):
                a, b = i * ww.len / n, (i + 1) * ww.len / n
                h.pane("Wall", ww, a, b, height, height + 0.8, 0.28)
                h.pane("Trim", ww, a, b, height + 0.8, height + 0.98, 0.34)
    if name:
        h.text(w, w.len / 2, height - 1.55, 0.62, name, "Letters", 0.26, most=w.len - 5)


def guard_house(h, s, height=6.4):
    """Small stone gatehouse or ticket house with a hipped tile roof, door and little windows."""
    from centres import plan
    from kit import tidy
    p = plan(s)
    h.shell("Wall", p, 0, height)
    walls = h.walls(p)
    for i, w in enumerate(walls):
        if w.len < 1.0:
            continue
        w.rect("Plinth", 0, w.len, 0, 0.65, 0, 0.09)
        w.rect("Trim", 0, w.len, height - 0.3, height, 0, 0.10)
        if i == 0 and w.len > 2.0:
            ss = w.len / 2
            w.rect("Trim", ss - 0.7, ss + 0.7, 0, 2.35, 0.06, 0.12)
            w.rect("Wood", ss - 0.55, ss + 0.55, 0.05, 2.25, 0.12, 0.16)
        elif w.len > 1.8:
            w.rect("Frame", w.len / 2 - 0.45, w.len / 2 + 0.45, 2.1, 3.5, 0.06, 0.13)
            w.rect("Glass", w.len / 2 - 0.32, w.len / 2 + 0.32, 2.2, 3.38, 0.13, 0.16)
    h.roof("Tile", p, height, 0.72, 0.42)


def draw_house(h, s, pid):
    """Historic castle wing: arched-ish tall windows, pilasters and a hipped tile roof."""
    from centres import plan
    p = plan(s)
    z = max(4.5, s["h"] - 1.0)
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        w.rect("Plinth", 0, w.len, 0, 0.8, 0, 0.10)
        w.rect("Trim", 0, w.len, z - 0.42, z, 0, 0.13)
        n = max(1, int(w.len / 3.6))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            if 0.8 < ss < w.len - 0.8:
                w.rect("Trim", ss - 0.62, ss + 0.62, 1.05, 3.15, 0.06, 0.12)
                w.rect("Glass", ss - 0.48, ss + 0.48, 1.22, 3.0, 0.12, 0.15)
                w.rect("Frame", ss - 0.05, ss + 0.05, 1.22, 3.0, 0.15, 0.17)
                if z > 5.4:
                    w.rect("Trim", ss - 0.52, ss + 0.52, 3.95, 5.15, 0.06, 0.12)
                    w.rect("Glass", ss - 0.4, ss + 0.4, 4.08, 5.02, 0.12, 0.15)
    h.roof("Tile", p, z, 0.64, 0.46)


def build_modern(pid, cfg):
    palname, col, kind, extra = cfg
    s = ws.plot_shape(pid)
    s["id"] = pid
    h = ws.West(**(col or ws.colours(palname)))
    c = dict(extra)
    c.update(kind=kind, palette=palname, mode="ribbon" if kind in ("campus", "tower") else "windows")
    c.setdefault("vents", 4)
    ws.build_school(h, s, c)
    return h, s["c"]


def build_one(pid):
    s = ws.plot_shape(pid)
    s["id"] = pid
    c = s["c"]
    if pid in MODERN:
        h, c = build_modern(pid, MODERN[pid])
        return h, c
    if pid in (1005893,):  # parking house by the Parliament / Zuckermandel
        h = House(**SHOP_COLOURS)
        shed(h, s, wall="WallGrey", fascia="Navy2", letters="Board", sign="PARKING", ground=4.0, seed=14,
             vents=2, glazed="long", sign_frac=0.45)
        return h, c
    if pid == 1006167:
        h = House(**WING)
        # The long northern castle wing (winter riding hall and knights' hall).
        from centres import plan
        p = plan(s)
        h.shell("Wall", p, 0, 6.2)
        walls = h.walls(p)
        for w in walls:
            if w.len < 1.2:
                continue
            w.rect("Plinth", 0, w.len, 0, 0.85, 0, 0.10)
            w.rect("Trim", 0, w.len, 5.75, 6.2, 0, 0.14)
            n = max(1, int(w.len / 4.2))
            for i in range(n):
                ss = (i + 0.5) * w.len / n
                if 0.9 < ss < w.len - 0.9:
                    w.rect("Trim", ss - 0.7, ss + 0.7, 1.15, 4.9, 0.06, 0.12)
                    w.rect("Glass", ss - 0.55, ss + 0.55, 1.3, 4.75, 0.12, 0.15)
                    w.rect("Frame", ss - 0.05, ss + 0.05, 1.3, 4.75, 0.15, 0.17)
                    w.rect("Frame", ss - 0.55, ss + 0.55, 2.95, 3.05, 0.15, 0.17)
        h.roof("Tile", p, 6.2, 0.66, 0.5)
        w = max(walls, key=lambda q: q.len)
        h.text(w, w.len / 2, 5.0, 0.62, "ZIMNA JAZDIAREN", "Letters", 0.18, most=w.len - 6)
        return h, c
    if pid == 1006155:
        h = House(**WING)
        draw_house(h, s, pid)
        return h, c
    if pid == 1006164:
        h = House(**STONE)
        castle_gate(h, s, height=8.4, roof=None, name="LEOPOLDOVA BRANA")
        return h, c
    if pid == 1008396:
        h = House(**STONE)
        castle_wall(h, s, height=6.0, roof=False, name="SEVERNE HRADBY", crenels=True)
        return h, c
    if pid == 1008410:
        h = House(**STONE)
        castle_gate(h, s, height=6.2, roof="tile", name="MIKULASSKA BRANA")
        return h, c
    if pid == 1008411:
        h = House(**STONE)
        castle_gate(h, s, height=9.0, roof="tile", name="ZIGMUNDOVA BRANA")
        return h, c
    if pid in (1006160, 1006163, 1006166, 1006176):
        h = House(**STONE)
        guard_house(h, s, height=max(2.4, min(6.6, s["h"] - 0.6)))
        return h, c
    if pid in (1008408,):
        h, c = build_modern(pid, MODERN[pid])
        return h, c
    # ordinary Old Town house from core.py (shapes.json holds its extended outline and shops)
    h, eaves = core.build(str(pid))
    return h, c


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in CASTLE:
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
