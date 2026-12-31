"""Hospital and health-centre buildings of the UK towns on the Brentwood map that had no model:
Hartswood Hospital, St Francis Hospice, the Queen's Hospital annex, Orsett Hospital and the
remaining health centres/medical centres. Brentwood Community Hospital, Nuffield Health,
Queen's Hospital main block and the Harold Wood/Ongar/Harold Hill medical centres already exist.
Usage: blender --background --python tools/blender/uk_hospitals.py -- <raw folder> [plot ids...]
Then compress raw ukmed_<plot>.glb with gltf-transform optimize --compress meshopt and add the entries
to src/game/glbModels.ts under "#<plot id>". Sources and guesses: docs/build/hospitals.md.
"""
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "bratislava"))
from kit import House, export, lonlat, tidy  # noqa: E402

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


def all_plots():
    out = {}
    for f in glob.glob(os.path.join(REPO, "public", "data", "tiles", "*_*.json")):
        for p in json.load(open(f, encoding="utf8"))["plots"]:
            if p["k"] != "park":
                out[p["id"]] = p
    return out


PLOTS = all_plots()
COLOURS = dict(
    Wall="e6ddcb", Wall2="cfc5b3", Trim="f4f0e7", Frame="fbfaf5", Glass="3b5866", GlassBlue="6e96a6",
    Plinth="928c80", Roof="7c8283", Vent="a7aaa8", Dark="354046", Board="f4f2ec", DarkBlue="23445c",
    SignRed="c7433a", White="f6f4ee", Flat="7b8080", Accent="315f7a", Red="b63832",
)
UK = {**COLOURS, "Wall": "e8dfcc", "Wall2": "d1c4ae", "Accent": "2f6d8c", "Glass": "3d5a68",
      "Plinth": "928b7e", "Vent": "a7aaa8", "DarkBlue": "1f4560"}
UK_BRICK = {**UK, "Wall": "c98768", "Wall2": "b07056", "Accent": "2f6d8c", "Trim": "efe8dc"}
UK_WHITE = {**UK, "Wall": "efede7", "Wall2": "d6d5d0", "Accent": "2f6d8c", "Trim": "f6f4ee"}

# plot id -> (name, palette, kind, optional height)
HOSPITALS = {
    25805: ("HARTSWOOD HOSPITAL", "brick", "hospital", 9.2),
    69773: ("ST FRANCIS HOSPICE", "white", "hospice", 8.2),
    67421: ("QUEENS HOSPITAL", "white", "annex", 8.0),
    121171: ("ORSETT HOSPITAL", "brick", "hospital", 7.4),
    121172: ("", "brick", "annex", 7.0),
    112982: ("DEAL TREE HEALTH CENTRE", "white", "clinic", 6.4),
    106325: ("CRANHAM HEALTH CENTRE", "brick", "clinic", 7.2),
    79674: ("ROSEWOOD MEDICAL CENTRE", "white", "clinic", 7.0),
    91316: ("WESTLAND MEDICAL CENTRE", "brick", "clinic", 7.6),
    81458: ("ELM PARK CLINIC", "white", "clinic", 7.2),
    126869: ("LANGDON HILLS MEDICAL CENTRE", "white", "clinic", 7.0),
    73067: ("ROMFORD HEALTH CLINIC", "brick", "clinic", 7.0),
    142003: ("WOOD LANE MEDICAL CENTRE", "white", "clinic", 7.0),
    138960: ("NOAKBRIDGE MEDICAL CENTRE", "brick", "clinic", 7.2),
}


def draw_uk_hospital(h, p, name, height, kind, seed=0):
    z = max(3.4, height - 0.55)
    floors = max(1, round((z - 0.6) / 3.0))
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        w.rect("Plinth", 0, w.len, 0, 0.7, 0, 0.08)
        w.rect("Trim", 0, w.len, z - 0.32, z, 0, 0.10)
        w.rect("Wall2", 0, w.len, 0.7, 0.85, 0, 0.05)
        n = max(1, int(w.len / 3.4))
        for f in range(floors):
            zb = 1.15 + f * (z - 1.4) / floors
            zt = zb + min(1.7, (z - 1.4) / floors * 0.62)
            for i in range(n):
                ss = (i + 0.5) * w.len / n
                if 0.8 < ss < w.len - 0.8:
                    w.rect("Frame", ss - 0.64, ss + 0.64, zb - 0.08, zt + 0.08, 0.05, 0.10)
                    w.rect("Glass" if (i + f) % 3 else "GlassBlue", ss - 0.52, ss + 0.52, zb, zt, 0.10, 0.13)
                    w.rect("Frame", ss - 0.04, ss + 0.04, zb, zt, 0.13, 0.15)
                    if ss - 0.52 < w.len / 2 < ss + 0.52 and f == floors - 1 and False:
                        pass
        if w.len > 4:
            # a blue accent strip and a small entrance plaque on the long walls
            pass
    w = max(walls, key=lambda q: q.len)
    if w.len > 4.0:
        sc = w.len / 2
        hw = min(2.0, w.len * 0.14)
        w.rect("Frame", sc - hw - 0.2, sc + hw + 0.2, 0.0, 2.9, 0.08, 0.15)
        w.rect("Dark", sc - hw, sc + hw, 0.1, 2.7, 0.15, 0.19)
        w.rect("GlassBlue", sc - hw + 0.2, sc + hw - 0.2, 0.3, 2.5, 0.19, 0.22)
        w.rect("Frame", sc - 0.06, sc + 0.06, 0.3, 2.5, 0.22, 0.24)
        w.rect("Trim", sc - hw - 0.55, sc + hw + 0.55, 2.85, 3.0, 0.15, 1.1)
        if name and w.len >= len(name) * 0.45 + 3.0 and z >= 4.2:
            wide = min(w.len - 2.4, max(4.0, len(name) * 0.62 + 1.6))
            w.rect("Board", sc - wide / 2, sc + wide / 2, z - 1.35, z - 0.52, 0.11, 0.18)
            h.text(w, sc, z - 1.28, 0.58, name, "Accent", 0.21, most=wide - 0.7)
    h.lid("Roof", p, z)
    h.ring("Trim", p.exterior.coords[:], 0, 0.28, z - 0.02, z + 0.55)
    # roof plant, a couple of units away from the edges
    c, u, long, wide = [None] * 4
    from kit import axes
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k, (i, j, l, wd, hh) in enumerate(((0.18, 0.12, 4.0, 2.4, 1.1), (-0.16, -0.1, 3.0, 2.0, 0.9),
                                          (0.05, -0.18, 2.4, 1.7, 0.8))):
        if long > 14 and wide > 9:
            q = c + u * (long * i) + v * (wide * j)
            h.block("Vent", (q.x, q.y), u, l, wd, z, z + hh)
            h.block("Dark", (q.x, q.y), u, l * 0.75, wd * 0.6, z + hh, z + hh + 0.1)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid, (name, pal, kind, height) in HOSPITALS.items():
        if ONLY and pid not in ONLY:
            continue
        if pid not in PLOTS:
            print("MISSING", pid)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        p = PLOTS[pid]
        poly = tidy(lonlat([p["g"]], p["c"]), 0.18)
        if poly.is_empty or poly.area < 15:
            print("EMPTY", pid)
            continue
        h = House(**(UK_BRICK if pal == "brick" else UK_WHITE))
        print("#", pid, name)
        try:
            draw_uk_hospital(h, poly, name, height, kind, seed=pid)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
            continue
        export(h, f"ukmed_{pid}", p["c"], OUT, {"Glass": 0.05, "GlassBlue": 0.05, "Letters": 0.16})


if __name__ == "__main__":
    main()
