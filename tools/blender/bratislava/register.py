"""Writes src/game/bratislava/models.ts: every ba_*.glb in public/models with the place of its plot.
Usage: python tools/blender/bratislava/register.py
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landmarks_list import LANDMARKS  # noqa: E402

shapes = json.load(open("tools/blender/bratislava/shapes.json"))
for f in glob.glob("public/data/bratislava/tiles/*_*.json"):  # those of tools/blender/food/ have no shape there
    for p in json.load(open(f))["plots"]:
        shapes.setdefault(str(p["id"]), p)
rows = []
for f in sorted(glob.glob("public/models/ba_*.glb")):
    name = os.path.basename(f)[3:-4]
    plot = str(LANDMARKS.get(name, name))
    x, y = shapes[plot]["c"]
    rows.append(f'  {name if name in LANDMARKS else json.dumps("#" + name)}: at({json.dumps(name)}, {x}, {y}),\n')
open("src/game/bratislava/models.ts", "w").write(
    "// The hand-made models of Bratislava, by landmark or by plot. Written by\n"
    "// tools/blender/bratislava/register.py, so don't edit it by hand. Pure data: no React, no map imports.\n"
    'import type { GlbModel } from "../glbModels";\n\n'
    "const at = (name: string, lng: number, lat: number): GlbModel => ({\n  url: `/models/ba_${name}.glb`,\n  at: [lng, lat],\n  rotation: 0,\n});\n\n"
    "export const BRATISLAVA_MODELS: Record<string, GlbModel> = {\n" + "".join(rows) + "};\n"
)
print(len(rows), "models")
