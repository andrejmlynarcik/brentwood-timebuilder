"""Shared helpers for London's Blender models: London tile plots (KX=69300, KY=110540),
shapes, House export and the paper/stone/glass palettes used by landmarks and batches.
London tile plots live in public/data/london/tiles; ids start at 2,000,000."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BRAT = os.path.abspath(os.path.join(HERE, "..", "bratislava"))
if BRAT not in sys.path:
    sys.path.insert(0, BRAT)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kit  # noqa: E402

# London's metres per degree, as in src/game/city.ts and tools/osm/cities.py
kit.KX, kit.KY = 69300, 110540
KX, KY = kit.KX, kit.KY
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export, lonlat, render, rgb, tidy  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
GLOW = {"Glass": 0.05, "GlassBlue": 0.05, "GlassDk": 0.04, "Shop": 0.2, "ShopCool": 0.22, "Letters": 0.16,
        "WindowWarm": 0.3, "Board": 0.04, "SignRed": 0.04, "DarkBlue": 0.04}

PLOTS = {}


def load_plots():
    if PLOTS:
        return PLOTS
    for f in glob.glob(os.path.join(REPO, "public", "data", "london", "tiles", "*_*.json")):
        if f.endswith("index.json"):
            continue
        d = json.load(open(f, encoding="utf8"))
        for p in d["plots"]:
            PLOTS[p["id"]] = p
    return PLOTS


def plot_shape(pid):
    p = load_plots()[pid]
    return {"c": p["c"], "h": p["h"], "a": p["a"], "k": p["k"], "y": p.get("y"), "n": p.get("n"), "g": [p["g"]], "id": pid}


def poly_of(s, least=0.25):
    return tidy(lonlat(s["g"], s["c"]), least)


# Shared London architecture palette: pale Portland stone, stock brick, slate, lead, glass and teal.
COLOURS = dict(
    Wall="e7dfcf", Wall2="cfc5b2", Trim="f4efe4", Frame="fbf8f0", Stone="d6ccb8", StoneDk="b9ad96",
    Plinth="948b7b", Glass="3e5a67", GlassBlue="6f96a7", GlassDk="2e4956", Shop="4d778a", ShopCool="9fc2d0",
    White="f6f4ee", Cream="ece2cb", Brick="a85d46", BrickDk="824737", Terracotta="bf7656", Tile="9a543f",
    Slate="5d6468", Lead="6d777b", Roof="7a8284", Copper="6f9f8b", Gold="d5aa42", Iron="3b4145", Dark="2d3236",
    DarkBlue="203b54", Navy="1d3557", Board="f4f2ec", SignRed="c8102e", Green="4c8151", Leaf="4f7c49",
    LeafLt="679a58", Trunk="5a4333", Wood="8e6e4f", WoodDk="5d4632", Red="b53a32", Yellow="e0b33c",
    Orange="d2763c", Flat="7f8586", Vent="a7aaa8", Metal="9aa1a3", Solar="34495e", Awning="b13a32",
    Thatch="bf9555", Panel="31495a", Duct="9ea5a5", Bronze="6c5a45", GreenBlue="3f7a6d",
    Blue="3f6e8a", Steel="8d979b", Flood="fff4cc", Net="e8ebe8", Pub="6b4f3d", Tarmac="6f7475", Path="bcb6a7", Line="f1eee6",
)


def base(**extra):
    return House(**{**COLOURS, **extra})


def window(h, w, s, half, z0, z1, frame="Frame", glass="Glass", d=0.07, trim=None):
    """A plain sash window: stone/trim surround, frame, glass and a centre rail (all single faces)."""
    if trim:
        h.pane(trim, w, s - half - 0.15, s + half + 0.15, z0 - 0.14, z1 + 0.2, d - 0.02)
    h.pane(frame, w, s - half, s + half, z0, z1, d)
    h.pane(glass, w, s - half + 0.09, s + half - 0.09, z0 + 0.1, z1 - 0.1, d + 0.02)
    h.pane(frame, w, s - 0.045, s + 0.045, z0 + 0.1, z1 - 0.1, d + 0.04)
    h.pane(frame, w, s - half + 0.09, s + half - 0.09, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, d + 0.04)
    h.pane(trim or "Trim", w, s - half - 0.22, s + half + 0.22, z0 - 0.2, z0 - 0.06, d + 0.05)


def banded_windows(h, walls, floors, step=3.4, half=0.62, trim="Trim", frame="Frame", glass="Glass", edge=1.0):
    """Rows of sash windows on every wall; floors is [(z0, z1), ...]."""
    for w in walls:
        if w.len < 1.8:
            continue
        n = max(1, int((w.len - 2 * edge) / step))
        for i in range(n):
            s = edge + (w.len - 2 * edge) * (i + 0.5) / n
            for z0, z1 in floors:
                if z1 < 3.9 and z0 < 3.0:
                    continue
                window(h, w, s, half, z0, z1, frame=frame, glass=glass, trim=trim)


def sign(h, w, s, z, high, word, mat="Board", letters="DarkBlue", wide=None, d=0.12):
    if not word or w.len < len(word) * high * 0.42 + 2.0:
        return
    wide = wide or min(w.len - 2.0, max(len(word) * high * 0.55 + 1.6, high * 3.2))
    h.pane(mat, w, s - wide / 2, s + wide / 2, z, z + high, d)
    h.text(w, s, z + high * 0.18, high * 0.68, word, letters, d + 0.04, most=wide - 0.9)


def flat_roof(h, p, z, rim=0.65, material="Roof"):
    from shapely.geometry import Polygon as _Poly
    h.lid(material, p, z)
    h.ring("Trim", p.exterior.coords[:], 0, 0.32, z - 0.02, z + rim)
    if len(p.interiors):
        for r in p.interiors:
            h.ring("Trim", list(r.coords), 0, 0.32, z - 0.02, z + rim)


def plant_units(h, p, z, seed=1, n=4, solar=0):
    plant(h, p, z, seed, vents=n, lights=0, solar=solar)
