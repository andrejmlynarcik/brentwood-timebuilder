"""Bratislava's main railway station and railway/tram depots on the map: the main station with its
restaurant and annex, the other stations (Petrzalka, Nove Mesto, Filialka, predmestie, Vinohrady,
Lamac, Zelezna studienka), and the tram/rail depots and workshops (Vozovna Krasnany, Ustredne
dielne elekriciek, Depo Bratislava vychod, Vozovna Petrzalka, Depo Kopcany, Rusnove depo).
Usage: blender --background --python tools/blender/bratislava/rail.py -- <raw folder> [plot ids...]
Then compress raw ba_<plot>.glb and run register.py. Sources and guesses: docs/build/rail.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import outer, plan  # noqa: E402
from kit import House, export  # noqa: E402
from mlynske import GLOW  # noqa: E402
from shops import COLOURS as SHOP_COLOURS, shed  # noqa: E402
import west_schools as ws  # noqa: E402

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

COLOURS = {**SHOP_COLOURS, "DarkBlue": "223b55", "Navy2": "1d3557", "SignRed": "c8102e", "Board": "f4f2ec",
           "WhitePanel": "e4e3df", "Brick": "9b5942", "BrickDk": "7a4635", "Tile": "9c4f3a",
           "Glass": "3b5866", "GlassBlue": "6a93a5", "Trim": "f3eee2", "Frame": "fbf8f1", "Plinth": "978d7d"}
STN_CREAM = {**COLOURS, "Wall": "ecdfc1", "Wall2": "d8c59b", "Accent": "b77b50", "Accent2": "5f7f8e",
             "Trim": "f5efe0", "Frame": "fcf9f0", "Glass": "405663", "Plinth": "988d7c", "Tile": "9c4f3a"}
STN_WHITE = {**COLOURS, "Wall": "eeebe3", "Wall2": "d5d2c8", "Accent": "5f7e8e", "Accent2": "c17d51",
             "Trim": "f5f3ec", "Frame": "fcfbf6", "Glass": "3c5664", "Plinth": "918f88", "Tile": "8f5140"}

# Stations: pid -> (name, palette, height override, clock)
STATIONS = {
    1009670: ("BRATISLAVA HLAVNA STANICA", "cream", 7.8, True),
    1009669: ("RESTAURACIA HLAVNA STANICA", "cream", 6.4, False),
    1009689: ("", "cream", 9.4, False),
    1005562: ("BRATISLAVA PETRZALKA", "white", 5.9, False),
    1027692: ("BRATISLAVA NOVE MESTO", "cream", 6.8, True),
    1020612: ("BRATISLAVA FILIALKA", "cream", 4.0, False),
    1055857: ("BRATISLAVA PREDMESTIE", "white", 9.6, True),
    1056001: ("BRATISLAVA VINOHRADY", "cream", 6.8, False),
    1064013: ("BRATISLAVA LAMAC", "white", 6.8, False),
    1054303: ("ZELEZNA STUDIENKA", "cream", 3.0, False),
    1054305: ("", "cream", 3.0, False),
}

# Depots and railway workshops: pid -> (name, wall, fascia, letters, ground, vents)
DEPOTS = {
    1032323: ("USTREDNE DIELNE ELEKTRICIEK", "WallGrey", "SignRed", "Board", 5.0, 8),
    1032320: ("", "WallGrey", "SignRed", "Board", 4.0, 2),
    1069111: ("VOZOVNA KRASNANY", "Brick", "DarkBlue", "Board", 5.0, 9),
    1069103: ("VYPRAVNA ELEKTRICIEK", "Brick", "DarkBlue", "Board", 3.6, 1),
    1074597: ("DEPO BRATISLAVA VYCHOD", "WallGrey", "DarkBlue", "Board", 2.4, 2),
    1074612: ("", "WallGrey", "DarkBlue", "Board", 2.2, 0),
    1074368: ("DEPO BRATISLAVA VYCHOD", "WallGrey", "DarkBlue", "Board", 5.0, 6),
    1074556: ("DEPO BRATISLAVA VYCHOD", "WallGrey", "DarkBlue", "Board", 5.0, 4),
    1074553: ("", "WallGrey", "DarkBlue", "Board", 5.0, 2),
    1013686: ("VOZOVNA PETRZALKA", "WallGrey", "SignRed", "Board", 4.0, 3),
    1013691: ("VOZOVNA PETRZALKA", "WallGrey", "SignRed", "Board", 5.0, 3),
    1003246: ("DEPO KOPCANY", "WallGrey", "DarkBlue", "Board", 5.0, 4),
    1003259: ("", "WallGrey", "DarkBlue", "Board", 4.0, 3),
    1003247: ("", "WallGrey", "DarkBlue", "Board", 4.0, 3),
    1003249: ("", "WallGrey", "DarkBlue", "Board", 3.8, 2),
    1003256: ("", "WallGrey", "DarkBlue", "Board", 3.2, 1),
    1003258: ("", "WallGrey", "DarkBlue", "Board", 4.0, 2),
    1003252: ("", "WallGrey", "DarkBlue", "Board", 4.2, 2),
    1019425: ("RUSNOVE DEPO", "WallGrey", "DarkBlue", "Board", 5.0, 4),
    1020036: ("RUSNOVE DEPO", "WallGrey", "DarkBlue", "Board", 5.0, 3),
    1007508: ("DEPO PETRZALSKEHO METRA", "WallGrey", "DarkBlue", "Board", 3.6, 2),
}


def disc(h, w, sc, zc, r, mat, d, n=16):
    pts = [(sc + r * math.cos(2 * math.pi * i / n), zc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    h.shape(mat, w, pts, d)


def station_house(h, s, name, height, clock=False):
    p = plan(s)
    z = max(3.2, min(s["h"] - 0.5, height))
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        w.rect("Plinth", 0, w.len, 0, 0.85, 0, 0.10)
        w.rect("Trim", 0, w.len, z - 0.4, z, 0, 0.12)
        for zz in (0.85,):
            w.rect("Wall2", 0, w.len, zz, zz + 0.18, 0, 0.06)
        n = max(1, int(w.len / 3.5))
        for i in range(n):
            ss = (i + 0.5) * w.len / n
            if 1.0 < ss < w.len - 1.0:
                if z > 5.4:
                    w.rect("Frame", ss - 0.62, ss + 0.62, 1.25, 3.3, 0.06, 0.12)
                    w.rect("Glass", ss - 0.48, ss + 0.48, 1.38, 3.17, 0.12, 0.15)
                    w.rect("Frame", ss - 0.05, ss + 0.05, 1.38, 3.17, 0.15, 0.17)
                if z > 6.0:
                    w.rect("Frame", ss - 0.55, ss + 0.55, 4.25, 5.55, 0.06, 0.12)
                    w.rect("GlassBlue", ss - 0.42, ss + 0.42, 4.38, 5.42, 0.12, 0.15)
    w = max(walls, key=lambda q: q.len)
    if w.len > 5:
        sc = w.len / 2
        hw = min(2.2, w.len * 0.16)
        w.rect("Frame", sc - hw - 0.25, sc + hw + 0.25, 0.0, 3.15, 0.08, 0.18)
        w.rect("Dark", sc - hw, sc + hw, 0.1, 2.92, 0.18, 0.23)
        w.rect("GlassBlue", sc - hw + 0.22, sc + hw - 0.22, 0.35, 2.7, 0.23, 0.26)
        w.rect("Frame", sc - 0.07, sc + 0.07, 0.35, 2.7, 0.26, 0.28)
        # canopy over the entrance
        from kit import export as _  # noqa: F401
        w.rect("Trim", sc - hw - 0.7, sc + hw + 0.7, 3.02, 3.18, 0.15, 1.35)
        if name and w.len >= len(name) * 0.45 + 3:
            wide = min(w.len - 3.0, len(name) * 0.72 + 2.0)
            w.rect("Board", sc - wide / 2, sc + wide / 2, z - 1.65, z - 0.72, 0.12, 0.2)
            h.text(w, sc, z - 1.55, 0.64, name, "DarkBlue", 0.24, most=wide - 0.8)
        if clock:
            zc = z - 0.88
            disc(h, w, sc, zc, 0.62, "Trim", 0.22)
            disc(h, w, sc, zc, 0.50, "Board", 0.25)
            w.rect("Dark", sc - 0.04, sc + 0.04, zc, zc + 0.4, 0.25, 0.29)
            w.rect("Dark", sc, sc + 0.33, zc - 0.03, zc + 0.03, 0.25, 0.29)
    h.roof("Tile", p, z, 0.62, 0.45)


def build_one(pid):
    s = ws.plot_shape(pid)
    s["id"] = pid
    if pid in STATIONS:
        name, pal, height, clock = STATIONS[pid]
        h = House(**(STN_CREAM if pal == "cream" else STN_WHITE))
        station_house(h, s, name, height, clock)
        return h, s["c"]
    if pid in DEPOTS:
        name, wall, fascia, letters, ground, vents = DEPOTS[pid]
        h = House(**COLOURS)
        if s["a"] < 120:
            # tiny platform shelter or outbuilding: flat-roofed painted hut
            p = plan(s, least=0.08)
            top = max(2.2, s["h"] - 0.4)
            h.shell(wall, p, 0, top)
            for w in outer(h, p):
                h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.05)
                h.pane(fascia, w, 0, w.len, top - 0.55, top - 0.1, 0.07)
            w = max(outer(h, p), key=lambda q: q.len)
            if w.len > 3:
                h.pane("Frame", w, w.len * 0.2 - 0.1, w.len * 0.8 + 0.1, 0.3, min(2.2, top - 0.6), 0.06)
                h.pane("GlassBlue", w, w.len * 0.2, w.len * 0.8, 0.4, min(2.1, top - 0.7), 0.09)
            h.lid("Flat", p, top)
            h.ring("Trim", [tuple(q) for q in p.exterior.coords], 0, 0.18, top - 0.02, top + 0.25)
        else:
            gr = min(ground, max(2.4, s["h"] - 1.2))
            shed(h, s, wall=wall, fascia=fascia, letters=letters, sign=name, ground=gr, seed=pid % 97,
                 vents=vents, glazed="long", sign_frac=0.5 if len(name) < 14 else 0.62)
        return h, s["c"]
    raise KeyError(pid)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid in list(STATIONS) + list(DEPOTS):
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
        export(h, "ba_station" if pid == 1009670 else f"ba_{pid}", c, OUT, GLOW)


if __name__ == "__main__":
    main()
