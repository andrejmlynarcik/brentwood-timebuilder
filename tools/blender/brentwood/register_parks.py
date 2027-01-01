"""Register the built Brentwood-area park GLBs (public/models/park_<plot id>.glb) in
src/game/glbModels.ts, anchored at each park plot's centre. Run after compressing the park models:

    python tools/blender/brentwood/register_parks.py
"""
import glob
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MODELS = os.path.join(REPO, "public", "models")
TILES = os.path.join(REPO, "public", "data", "tiles")
REG = os.path.join(REPO, "src", "game", "glbModels.ts")

START = "  // ---- Brentwood-area parks, drawn from Street View and the mapped park features"
END = "  // ---- end Brentwood-area parks"


def main():
    ids = sorted(int(m.group(1)) for f in os.listdir(MODELS) if (m := re.fullmatch(r"park_(\d+)\.glb", f)))
    want = set(ids)
    centres = {}
    index = json.load(open(os.path.join(TILES, "index.json"), encoding="utf8"))
    for t in index["tiles"]:
        d = json.load(open(os.path.join(TILES, f"{t['id']}.json"), encoding="utf8"))
        for p in d.get("plots", []):
            if p.get("id") in want and p.get("k") == "park":
                centres[p["id"]] = (p["c"], p.get("n") or "park")
    missing = [i for i in ids if i not in centres]
    if missing:
        raise SystemExit(f"no park plot for models: {missing}")
    lines = [START + " (tools/blender/brentwood/parks.py) ----"]
    for i in ids:
        (lon, lat), name = centres[i]
        lines.append(f'  // {name}')
        lines.append(f'  "#{i}": {{ url: "/models/park_{i}.glb", at: [{lon:.6f}, {lat:.6f}], rotation: 0 }},')
    lines.append(END)
    block = "\n".join(lines) + "\n"
    t = open(REG, encoding="utf8").read()
    if START in t:
        t = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n", lambda m: block, t, count=1, flags=re.S)
    else:
        anchor = "\n};\nexport const GLB_MODELS"
        if anchor not in t:
            raise SystemExit("cannot find the end of the BRENTWOOD registry")
        t = t.replace(anchor, "\n" + block + "};\nexport const GLB_MODELS", 1)
    # Named multi-plot parks (other councils and London) are one GLB at their main plot; alias every
    # other plot of the park to it so the park model shows when any part of the park is built.
    here = os.path.join(REPO, "tools", "blender", "brentwood")
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        from parks_groups import GROUPS
    except Exception:
        GROUPS = {}
    aliases = {2158520: 2158518}
    for g in GROUPS.values():
        for pid in g["plots"]:
            if pid != g["main"]:
                aliases[pid] = g["main"]
    block_a = "export const GLB_PLOT_ALIASES: Record<number, number> = {\n"
    block_a += "".join(f"  {k}: {v},\n" for k, v in sorted(aliases.items()))
    block_a += "};"
    if block_a.split("{", 1)[0] in t:
        t = re.sub(r"export const GLB_PLOT_ALIASES: Record<number, number> = \{.*?\};", lambda m: block_a, t, count=1, flags=re.S)
        open(REG, "w", encoding="utf8", newline="\n").write(t)
    print(f"registered {len(ids)} park models: {', '.join(map(str, ids))}; {len(aliases)} plot aliases")


if __name__ == "__main__":
    main()
