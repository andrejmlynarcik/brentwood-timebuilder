"""Writes src/game/london/models.ts: every lo_*.glb in public/models, keyed by landmark id, with
the place of its plot centre (or bridge centre) and its rotation clockwise from north.
Usage: python tools/blender/london/register.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from landmark_specs import SPECS  # noqa: E402
import glob  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
plots = {}
for f in glob.glob(os.path.join(REPO, "public", "data", "london", "tiles", "*_*.json")):
    if not f.endswith("index.json"):
        for p in json.load(open(f, encoding="utf8"))["plots"]:
            plots[p["id"]] = p
rows = []
for lid, spec in SPECS.items():
    f = os.path.join(REPO, "public", "models", f"lo_{lid}.glb")
    if not os.path.exists(f):
        raise SystemExit(f"missing {f}")
    x, y = spec["at"] if "at" in spec else plots[spec["plot"]]["c"]
    rot = spec.get("rotation", 0)
    rows.append(f'  {json.dumps(lid)}: at({json.dumps(lid)}, {x}, {y}, {rot}),\n')

text = (
    "// The hand-made models of London, by landmark or by plot. Written by\n"
    "// tools/blender/london/register.py, so don't edit it by hand. Pure data: no React, no map imports.\n"
    'import type { GlbModel } from "../glbModels";\n\n'
    "const at = (name: string, lng: number, lat: number, rotation = 0): GlbModel => ({\n"
    "  url: `/models/lo_${name}.glb`,\n"
    "  at: [lng, lat],\n"
    "  rotation,\n"
    "});\n\n"
    "export const LONDON_MODELS: Record<string, GlbModel> = {\n" + "".join(rows) + "};\n"
)
open(os.path.join(REPO, "src", "game", "london", "models.ts"), "w", encoding="utf8", newline="\n").write(text)
print(len(rows), "models")
