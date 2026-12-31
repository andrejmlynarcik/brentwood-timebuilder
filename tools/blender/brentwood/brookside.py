"""Brookside Theatre, 21a Eastern Road, Romford (plot 67764, OSM way 60526375): the small
community theatre in a converted brick hall. Red-brick walls with stone dressings, stucco ground
floor with round-arched openings, sash windows above, a gabled brick gable with stone coping,
hipped slate roof, chimney and a lit projecting marquee carrying the name.

Usage: blender --background --python tools/blender/brentwood/brookside.py -- <raw folder>
Then compress raw brookside_theatre.glb with gltf-transform optimize --compress meshopt into
public/models and add the entry "#67764" to src/game/glbModels.ts.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
for _p in (BL, os.path.join(BL, "bratislava")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import kit  # noqa: E402
kit.KX, kit.KY = 69200, 110540  # Brentwood's metres per degree
from kit import BASE, House, axes, export, tidy  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
PLOT = 67764
COLS = {**BASE, "Wall": "a5624a", "Wall2": "844b39", "Trim": "efe4d0", "Stone": "d8ccb6", "StoneDk": "b3a58c",
        "Plinth": "6d5f55", "Marquee": "26343c", "Board": "26343c", "Letters": "f5e6b0", "Warm": "ffe2a8",
        "Glass": "2f4f60", "GlassDk": "203642", "Slate": "535c62", "Lead": "677177", "Roof": "747b7e", "Tile": "9c5a44",
        "Gold": "d5aa42", "White": "f4f1e8", "Frame": "faf6ec", "Bronze": "4f4334", "Terracotta": "bf7656", "Dark": "25292d"}
GLOW_ON = {**kit.GLOW, "Marquee": 0.2, "Letters": 0.28, "Warm": 0.95, "Gold": 0.05}


def plot():
    d = json.load(open(os.path.join(REPO, "public", "data", "tiles", "-3_-1.json"), encoding="utf8"))
    p = next(q for q in d["plots"] if q["id"] == PLOT)
    return p, tidy(kit.lonlat([p["g"]], p["c"]), 0.12)


def arched(h, w, s, half, z0, z1, trim="Stone", glass="Glass", d=0.08, sur=0.2):
    r = half
    spring = z1 - r
    a, b = s - half, s + half
    h.shape(trim, w, [(a - sur, z0 - sur), (b + sur, z0 - sur)] + House.arc(s, half + sur, spring, r + sur, "round", 8), d)
    h.shape("Frame", w, [(a - 0.03, z0), (b + 0.03, z0)] + House.arc(s, half, spring, r, "round", 8), d + 0.03)
    h.shape(glass, w, [(a + 0.09, z0 + 0.09), (b - 0.09, z0 + 0.09)] + House.arc(s, half - 0.09, spring, r - 0.09, "round", 8), d + 0.06)
    h.pane("Frame", w, s - 0.045, s + 0.045, z0 + 0.09, z1 - 0.09, d + 0.09)
    h.pane("Frame", w, a + 0.09, b - 0.09, spring - 0.04, spring + 0.04, d + 0.09)
    h.pane("Frame", w, a + 0.09, b - 0.09, (z0 + spring) / 2 - 0.035, (z0 + spring) / 2 + 0.035, d + 0.09)
    h.pane(trim, w, s - 0.17, s + 0.17, spring + r - 0.05, spring + r + 0.42, d + 0.12)
    h.pane(trim, w, a - sur - 0.06, b + sur + 0.06, z0 - sur - 0.15, z0 - sur, d + 0.14)


def draw(h, p, name):
    eave = 6.9
    ztop = 9.6
    h.shell("Wall", p, 0, eave)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.75, 0.09)
        h.pane("Trim", w, 0, w.len, 0.75, 3.45, 0.06)
        h.pane("Terracotta", w, 0, w.len, 3.4, 3.66, 0.16)
        h.pane("Stone", w, 0, w.len, 3.82, 4.0, 0.22)
        sc = w.len / 2
        n = max(1, int((w.len - 0.9) / 2.8))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 0.95 or s > w.len - 0.95:
                continue
            if w is main and abs(s - sc) < 1.55:
                continue
            arched(h, w, s, 0.66, 0.7, 3.15, trim="Stone", glass=("GlassDk" if i % 2 else "Glass"), d=0.08, sur=0.16)
        nb = max(1, int((w.len - 0.9) / 2.5))
        for i in range(nb):
            s = (i + 0.5) * w.len / nb
            if s < 0.9 or s > w.len - 0.9:
                continue
            h.pane("Stone", w, s - 0.7, s + 0.7, 4.3, 6.2, 0.07)
            h.pane("StoneDk", w, s - 0.82, s + 0.82, 6.18, 6.38, 0.14)
            h.pane("Frame", w, s - 0.52, s + 0.52, 4.55, 5.95, 0.1)
            h.pane("Glass" if (i + 1) % 3 else "GlassDk", w, s - 0.44, s + 0.44, 4.63, 5.87, 0.13)
            h.pane("Frame", w, s - 0.04, s + 0.04, 4.63, 5.87, 0.16)
            h.pane("Frame", w, s - 0.44, s + 0.44, 5.22, 5.29, 0.16)
        for ss in (0.3, w.len - 0.3):
            h.pane("Terracotta", w, max(0, ss - 0.26), min(w.len, ss + 0.26), 4.0, eave - 0.6, 0.12)
        h.pane("Terracotta", w, 0, w.len, eave - 0.6, eave - 0.4, 0.22)
        h.pane("Stone", w, 0, w.len, eave - 0.4, eave - 0.18, 0.28)
    w, sc = main, main.len / 2
    hw = min(1.45, w.len * 0.15)
    h.pane("StoneDk", w, sc - hw - 0.5, sc + hw + 0.5, 0.0, 3.2, 0.14)
    h.pane("Terracotta", w, sc - hw - 0.32, sc + hw + 0.32, 0.12, 3.05, 0.2)
    h.pane("Dark", w, sc - hw, sc + hw, 0.2, 2.8, 0.26)
    h.pane("GlassDk", w, sc - hw + 0.18, sc + hw - 0.18, 0.3, 2.45, 0.3)
    h.pane("Warm", w, sc - hw + 0.18, sc + hw - 0.18, 2.55, 2.72, 0.3)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("Terracotta", w, sc + dx - 0.045, sc + dx + 0.045, 0.3, 2.75, 0.34)
    # lit projecting marquee with bulbs and the name
    ma, mb = max(0.25, sc - hw - 1.0), min(w.len - 0.25, sc + hw + 1.0)
    w.slab("Marquee", [(ma, 3.35), (mb, 3.35), (mb, 4.22), (ma, 4.22)], 0.12, 1.25)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, 4.22, 4.34, 1.25)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, 3.26, 3.35, 1.25)
    for i in range(max(4, min(10, int((mb - ma) / 0.8)))):
        xs = ma + 0.2 + (mb - ma - 0.4) * i / max(1, (max(4, min(10, int((mb - ma) / 0.8))) - 1))
        h.pane("Warm", w, xs - 0.07, xs + 0.07, 3.3, 3.42, 1.28)
        h.pane("Warm", w, xs - 0.07, xs + 0.07, 4.15, 4.27, 1.28)
    h.text(w, sc, 3.55, 0.46, name, "Letters", 1.3, most=mb - ma - 0.6)
    # shaped brick gable with stone coping
    pw = min(w.len * 0.34, 2.9)
    zt = eave - 0.45
    h.shape("Stone", w, [(sc - pw - 0.35, zt), (sc + pw + 0.35, zt), (sc + pw * 0.55, zt + 1.8), (sc, zt + 2.6), (sc - pw * 0.55, zt + 1.8)], 0.24)
    h.shape("Wall2", w, [(sc - pw - 0.05, zt + 0.22), (sc + pw + 0.05, zt + 0.22), (sc + pw * 0.48, zt + 1.72), (sc, zt + 2.35), (sc - pw * 0.48, zt + 1.72)], 0.31)
    h.pane("Stone", w, sc - pw * 0.4, sc + pw * 0.4, zt + 0.7, zt + 1.3, 0.35)
    h.pane("Gold", w, sc - 0.38, sc + 0.38, zt + 0.84, zt + 1.16, 0.38)
    # hipped slate roof, ridge, chimney
    c, u, long, wide = axes(p)
    pts = list(p.exterior.coords)[:-1]
    top = [(c.x + (x - c.x) * 0.26, c.y + (y - c.y) * 0.26) for x, y in pts]
    h.loft("Slate", [(x, y, eave) for x, y in pts], [(x, y, ztop) for x, y in top])
    from shapely.geometry import Polygon
    h.lid("Lead", Polygon(top), ztop)
    v = type(u)((-u.y, u.x))
    q = c + u * (long * 0.2) + v * (wide * 0.08)
    h.prism("Brick" if "Brick" in h.names else "Wall", [tuple(q)], 0, 0) if False else None
    h.block("Wall", (q.x, q.y), u, 0.9, 0.9, ztop - 1.4, ztop + 1.3)
    h.block("StoneDk", (q.x, q.y), u, 1.08, 1.08, ztop + 1.3, ztop + 1.5)
    for dx in (-0.24, 0.24):
        px, py = q.x + u.x * dx, q.y + u.y * dx
        h.block("Terracotta", (px, py), u, 0.32, 0.32, ztop + 1.5, ztop + 2.05)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else OUT
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p, poly = plot()
    h = House(**COLS)
    draw(h, poly, "BROOKSIDE THEATRE")
    export(h, "brookside_theatre", p["c"], out, GLOW_ON)
    print("OK brookside_theatre")


if __name__ == "__main__":
    main()
