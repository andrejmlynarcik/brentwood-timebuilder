"""Writes src/game/london/models.ts: every landmark lo_<id>.glb, keyed by landmark id, with the
place of its plot centre (or bridge centre) and its rotation clockwise from north, and every
public building lo_pub_<plot>.glb, keyed "#<plot>" at its plot centre.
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

# Public buildings (hospitals, health centres, government offices, courts, town halls, stations),
# drawn by public_buildings.py as lo_pub_<plot>.glb and keyed "#<plot>" so they need no card.
landmark_plots = {spec["plot"] for spec in SPECS.values()}
for f in sorted(glob.glob(os.path.join(REPO, "public", "models", "lo_pub_*.glb"))):
    stem = os.path.basename(f)[len("lo_pub_") : -len(".glb")]
    if not stem.isdigit():
        raise SystemExit(f"bad public model name: {f}")
    pid = int(stem)
    if pid not in plots:
        raise SystemExit(f"public model {f} has no plot {pid}")
    if pid in landmark_plots:
        raise SystemExit(f"public model {f} stands on landmark plot {pid}")
    x, y = plots[pid]["c"]
    rows.append(f'  {json.dumps("#" + stem)}: at({json.dumps("pub_" + stem)}, {x}, {y}, 0),\n')

# Buildings along the main roads of the City of London (city_roads.py) as lo_city_<plot>.glb,
# keyed "#<plot>" at their plot centre.
for f in sorted(glob.glob(os.path.join(REPO, "public", "models", "lo_city_*.glb"))):
    stem = os.path.basename(f)[len("lo_city_") : -len(".glb")]
    if not stem.isdigit():
        raise SystemExit(f"bad city model name: {f}")
    pid = int(stem)
    if pid not in plots:
        raise SystemExit(f"city model {f} has no plot {pid}")
    if pid in landmark_plots:
        raise SystemExit(f"city model {f} stands on landmark plot {pid}")
    x, y = plots[pid]["c"]
    rows.append(f'  {json.dumps("#" + stem)}: at({json.dumps("city_" + stem)}, {x}, {y}, 0),\n')

# The pubs round 8-10 Moorgate, drawn by moorgate_pubs.py as lo_tavern_<plot>.glb, keyed "#<plot>".
for f in sorted(glob.glob(os.path.join(REPO, "public", "models", "lo_tavern_*.glb"))):
    stem = os.path.basename(f)[len("lo_tavern_") : -len(".glb")]
    if not stem.isdigit():
        raise SystemExit(f"bad tavern model name: {f}")
    pid = int(stem)
    if pid not in plots:
        raise SystemExit(f"tavern model {f} has no plot {pid}")
    if pid in landmark_plots:
        raise SystemExit(f"tavern model {f} stands on landmark plot {pid}")
    x, y = plots[pid]["c"]
    rows.append(f'  {json.dumps("#" + stem)}: at({json.dumps("tavern_" + stem)}, {x}, {y}, 0),\n')

# The theatre buildings (theatres.py) as lo_th_<plot>.glb, keyed "#<plot>".
for f in sorted(glob.glob(os.path.join(REPO, "public", "models", "lo_th_*.glb"))):
    stem = os.path.basename(f)[len("lo_th_") : -len(".glb")]
    if not stem.isdigit():
        raise SystemExit(f"bad theatre model name: {f}")
    pid = int(stem)
    if pid not in plots:
        raise SystemExit(f"theatre model {f} has no plot {pid}")
    if pid in landmark_plots:
        raise SystemExit(f"theatre model {f} stands on landmark plot {pid}")
    x, y = plots[pid]["c"]
    rows.append(f'  {json.dumps("#" + stem)}: at({json.dumps("th_" + stem)}, {x}, {y}, 0),\n')

# 8-10 Moorgate (moorgate.py): one building on plots 2158518 and 2158520 with its lobby interior,
# keyed "#2158518" at the centroid of the two plots' union; compressed with meshopt only.
MOORGATE = ("#2158518", "moorgate", -0.08917477734110858, 51.51549382670126)
if os.path.exists(os.path.join(REPO, "public", "models", "lo_moorgate.glb")):
    key, name, x, y = MOORGATE
    rows.append(f'  {json.dumps(key)}: at({json.dumps(name)}, {x}, {y}, 0),\n')

# The big named London parks (drawn by tools/blender/brentwood/parks.py) as lo_park_<plot>.glb,
# keyed "#<plot>" at the main park plot centre.
for f in sorted(glob.glob(os.path.join(REPO, "public", "models", "lo_park_*.glb"))):
    stem = os.path.basename(f)[len("lo_park_") : -len(".glb")]
    if not stem.isdigit():
        raise SystemExit(f"bad park model name: {f}")
    pid = int(stem)
    if pid not in plots:
        raise SystemExit(f"park model {f} has no plot {pid}")
    x, y = plots[pid]["c"]
    rows.append(f'  {json.dumps("#" + stem)}: at({json.dumps("park_" + stem)}, {x}, {y}, 0),\n')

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
