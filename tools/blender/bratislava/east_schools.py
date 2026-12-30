"""Schools, nurseries, art schools, colleges and university buildings of Centrum (Stare Mesto),
Nivy, Ruzinov and the east part of Bratislava (Nove Mesto), drawn on their real tile outlines with
the district look of each kind. The list of 188 plots is in east_schools_list.py.
Usage: blender --background --python tools/blender/bratislava/east_schools.py -- <out folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/east-schools.md.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import west_schools as ws  # noqa: E402
from east_schools_list import EAST  # noqa: E402
from kit import export  # noqa: E402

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

GLOW = {**ws.GLOW, "GlassBlue": 0.05, "GlassPale": 0.05, "Letters": 0.18}

HIST = [
    dict(Wall="efe3c7", Wall2="d9c39a", Accent="a85d42", Accent2="4f7a86", Trim="f2ead8", Frame="f7f4ea",
         Glass="4b6873", GlassBlue="6f93a0", Plinth="a39178", Roof="8a5744", ERoofRed="9c5a45", ERoofSlate="59636a"),
    dict(Wall="ecdfd0", Wall2="d7bca9", Accent="a24f3c", Accent2="52747d", Trim="f0e6d8", Frame="f6f2e8",
         Glass="496570", GlassBlue="6c8e9b", Plinth="9d8d7d", Roof="7f5243", ERoofRed="995641", ERoofSlate="58626a"),
    dict(Wall="e9dfca", Wall2="cec0a2", Accent="8e684d", Accent2="567886", Trim="eee7d8", Frame="f5f2e8",
         Glass="47636e", GlassBlue="6b8b97", Plinth="978a75", Roof="815744", ERoofRed="a05e47", ERoofSlate="5e666b"),
]
PALS = {k: {**ws.COLOURS, **v} for k, v in ws.PALETTES.items()}
for i, h in enumerate(HIST):
    PALS[f"east_historic_{i}"] = {**ws.COLOURS, **h}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid, (region, kind, pal, mode, roof, roof_mat, name) in sorted(EAST.items()):
        if ONLY and pid not in ONLY:
            continue
        if pid not in ws.PLOTS:
            print("MISSING", pid)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = ws.plot_shape(pid)
        s["id"] = pid
        if pal == "east_historic":
            i = pid % 3
            pal = f"east_historic_{i}"
            roof_mat = "ERoofRed" if i != 1 else "ERoofSlate"
        cfg = dict(name=name, kind=kind, palette=pal, mode=mode or None, roof=roof or None, roof_mat=roof_mat or None, lod=kind == "tower" or pid == 1026956)
        # nursery heights and simple floor rules are handled by west_schools.height_of
        h = ws.West(**PALS[pal])
        ws.build_school(h, s, cfg)
        print("#", pid, region, kind, pal, name)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
