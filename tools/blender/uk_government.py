"""Remaining UK-town government buildings on the Brentwood map: Laindon Traffic Police HQ,
Romford County Court, Romford Fire Station, the other fire station (plot 127495) and Crown
Buildings. Existing town halls, libraries, police and fire stations and magistrates' courts stay.
Uses the same civic block drawing as uk_hospitals.py with police/court/fire palettes.
Usage: blender --background --python tools/blender/uk_government.py -- <raw folder> [plot ids...]
Then compress raw ukgov_<plot>.glb and add the entries to src/game/glbModels.ts under "#<plot id>".
Sources and guesses: docs/build/government.md.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from uk_hospitals import (  # noqa: E402
    PLOTS, UK_BRICK, UK_WHITE, House, draw_uk_hospital, export, lonlat, tidy,
)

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

UK_POLICE = {**UK_WHITE, "Wall": "e2e8ec", "Wall2": "c4d0d7", "Accent": "23496f", "Trim": "eff2f3"}
UK_COURT = {**UK_WHITE, "Wall": "e9e1d0", "Wall2": "cfc4af", "Accent": "3d5f78", "Trim": "f6f1e6"}
UK_FIRE = {**UK_BRICK, "Wall": "b94a3f", "Wall2": "96372f", "Accent": "f2c84b", "Trim": "f4ece0"}
UK_CROWN = {**UK_WHITE, "Wall": "dedfdd", "Wall2": "c5c8c8", "Accent": "315d78", "Trim": "f0f1ee"}

# plot id -> (name, palette, height)
GOV = {
    137869: ("LAINDON TRAFFIC POLICE HQ", "police", 7.4),
    73470: ("ROMFORD COUNTY COURT", "court", 10.2),
    68796: ("ROMFORD FIRE STATION", "fire", 7.8),
    127495: ("FIRE STATION", "fire", 6.6),
    67951: ("CROWN BUILDINGS", "crown", 8.4),
}
PAL = {"police": UK_POLICE, "court": UK_COURT, "fire": UK_FIRE, "crown": UK_CROWN}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid, (name, pal, height) in GOV.items():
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
        h = House(**PAL[pal])
        print("#", pid, name)
        try:
            draw_uk_hospital(h, poly, name, height, "government", seed=pid)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
            continue
        export(h, f"ukgov_{pid}", p["c"], OUT, {"Glass": 0.05, "GlassBlue": 0.05, "Letters": 0.16})


if __name__ == "__main__":
    main()
