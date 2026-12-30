"""Historical and civic buildings of Bratislava that had no model of their own: the palaces and
manor houses (Justičný palác, the historical Parliament, Poštový palác, Aspremont, Kaštieľ v
Prievoze, Letohrádok Vlčie hrdlo, Coburg, Pisztory, Habermayer, Georgievits), the churches outside
the Old Town, the Transport Museum halls and Petržalka railway station. Outlines and heights are
the real plots from public/data/bratislava/tiles; the looks are those of their kind of building
(rows of framed windows, cornices, hipped tiled roofs, towers with spires and crosses).
docs/build/history.md lists what is guessed.

Usage:
    blender --background --python tools/blender/bratislava/history.py -- <out folder> [names...]
Then:
    bun x @gltf-transform/cli optimize RAW/ba_<plot>.glb public/models/ba_<plot>.glb --compress meshopt
    python tools/blender/bratislava/register.py
"""
import os
import sys

import bpy
from mathutils import Vector

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from centres import outer, plan, plant  # noqa: E402
from kit import House, axes, export  # noqa: E402
from mlynske import GLOW, plot_shape  # noqa: E402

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

COLOURS = {
    "Wall": "e6dcc2", "Trim": "f3efe4", "Plinth": "8f8a80", "Glass": "34454f", "GlassDk": "27363f", "Frame": "e9e6dc",
    "Tile": "a8543b", "Slate": "5d6268", "Copper": "6fa08a", "Gold": "d8a93a", "White": "f2efe6", "Brick": "9a5541",
    "Stone": "d6cdbb", "Steel": "b9c0c4", "WhitePanel": "e4e3df", "Dark": "2e3236", "Shop": "6f8d9b", "Letters": "fbf6e6",
    "Flat": "b3b1a8", "Vent": "9ea4a6", "Roof": "7f868c", "Green": "4f7a4a", "WallWarm": "e9e5db", "Seam": "c2c7c8",
}

AREA = {
    # palaces, manor houses, station
    "justicny": 1014673, "nrsr": 1008914, "postovy": 1010849, "aspremont": 1013193, "kastiel": 1033156,
    "letohradok": 1032446, "pisztory": 1009342, "coburg": 1012734, "habermayer": 1008836, "georgievits": 1008778,
    "stanica_petrzalka": 1005562,
    # churches
    "vincent": 1033803, "rodina": 1007935, "trojica": 1007714, "rastislav": 1029382, "evanjelicky": 1037278,
    "nanebovzatie": 1013202, "srdce": 1016488, "svkriz": 1005845,
    # Transport Museum halls
    "dopravy_a": 1009668, "dopravy_b": 1009660,
}

STYLE = {
    "justicny": ("e6dcc2", "Slate", 4.0, 4.6, 3.2), "nrsr": ("e9e2d0", "Slate", 3.8, 4.2, 3.2),
    "postovy": ("d9c9a8", "Slate", 4.0, 4.6, 3.3), "aspremont": ("efe6cf", "Tile", 3.4, 3.8, 3.1),
    "kastiel": ("eadfc8", "Tile", 3.4, 3.6, 3.1), "letohradok": ("efe8d6", "Slate", 3.6, 3.8, 3.0),
    "pisztory": ("e3d3b6", "Slate", 3.4, 3.8, 3.0), "coburg": ("ddcfb4", "Slate", 3.8, 4.6, 3.4),
    "habermayer": ("e8dfc9", "Slate", 3.5, 3.8, 3.0), "georgievits": ("e5d9c0", "Slate", 3.6, 3.8, 3.0),
    "stanica_petrzalka": ("e7e7e2", "Slate", 4.2, 4.2, 3.4),
}
CHURCHES = {
    "vincent": ("e9e3d2", "Tile", "Slate", True), "rodina": ("efece2", "Slate", "Slate", False),
    "trojica": ("e9e3d2", "Tile", "Copper", True), "rastislav": ("e6dfd0", "Tile", "Slate", False),
    "evanjelicky": ("f0ece0", "Tile", "Slate", True), "nanebovzatie": ("ece4d0", "Tile", "Slate", True),
    "srdce": ("e6e0d2", "Tile", "Slate", True), "svkriz": ("e8e2d4", "Tile", "Slate", False),
}


def window(h, w, s, z0, wide, high, trim="Trim", glass="Glass", arch=False):
    """A window: pale frame, dark glass and a sill."""
    a, b = s - wide / 2, s + wide / 2
    h.pane(trim, w, a - 0.12, b + 0.12, z0 - 0.1, z0 + high + 0.14, 0.05)
    if arch:
        h.pane(trim, w, a - 0.02, b + 0.02, z0 + high - 0.05, z0 + high + 0.42, 0.06)
        h.pane(glass, w, a + 0.06, b - 0.06, z0 + 0.05, z0 + high + 0.26, 0.075)
    else:
        h.pane(glass, w, a, b, z0, z0 + high, 0.075)
        h.pane(trim, w, s - 0.05, s + 0.05, z0, z0 + high, 0.085)  # glazing bar
    h.pane(trim, w, a - 0.2, b + 0.2, z0 - 0.22, z0 - 0.08, 0.12)  # sill


def palace(h, s, key, wall, roofmat, storey, ground, bay):
    p = plan(s)
    top = s["h"]
    roof_rise = min(3.6, max(1.8, top * 0.33))
    z_eave = top - roof_rise
    h.shell(wall, p, 0, z_eave)
    modern = key == "stanica_petrzalka"
    for k, w in enumerate(outer(h, p)):
        if w.len < 2:
            continue
        h.pane("Plinth" if not modern else "Seam", w, 0, w.len, 0, 0.75, 0.07)
        n = max(1, round((z_eave - ground) / storey))
        fy = (z_eave - ground) / n
        nb = max(1, round((w.len - 2.0) / bay))
        bw = (w.len - 2.0) / nb
        for f in range(n):
            z0 = ground + f * fy + (fy - 2.0) * 0.45
            for i in range(nb):
                s_ = 1.0 + (i + 0.5) * bw
                if modern:
                    window(h, w, s_, z0, bw * 0.72, 1.7, trim="Steel", glass="GlassDk")
                else:
                    window(h, w, s_, z0, min(1.35, bw * 0.45), min(2.1, fy * 0.58), arch=False)
        if not modern:  # ground-floor shop or door bays, bands and a deep cornice
            h.pane("Trim", w, 0, w.len, ground - 0.32, ground - 0.12, 0.09)
            if w.len > 8:
                for i in range(nb):
                    s_ = 1.0 + (i + 0.5) * bw
                    h.pane("GlassDk", w, s_ - bw * 0.26, s_ + bw * 0.26, 0.95, min(3.4, ground - 0.45), 0.06)
            h.pane("Trim", w, 0, w.len, z_eave - 0.55, z_eave - 0.15, 0.16)
            if key in ("justicny", "nrsr", "postovy", "coburg"):
                for s_ in (0.35, w.len - 0.85):
                    h.pane("Trim", w, max(0, s_), min(w.len, s_ + 0.5), 0.75, z_eave - 0.55, 0.13)
        else:
            h.pane("Steel", w, 0, w.len, z_eave - 0.4, z_eave, 0.12)
    h.lid("Flat", p, z_eave)
    if modern:
        h.ring("Steel", [tuple(q) for q in p.exterior.coords][:-1], z_eave, top, 0.0, 0.45)
        plant(h, p, top - 0.4, 3, vents=2, lights=0, solar=0)
    else:
        h.roof(roofmat, p, z_eave, slope=0.85, eaves=0.45, wall=wall, top="Trim", most=roof_rise)
        c, u, long, wide = axes(p)
        for f in (-0.22, 0.22):
            q = c + u * (long * f)
            h.chimney(q.x, q.y, top - 1.4, top + 0.4, mat=wall, wide=0.6, long=1.0, u=u)
        if key in ("justicny", "coburg"):
            h.block("Copper", (c.x, c.y), u, 2.4, 2.4, top - 0.8, top + 1.3)


def church(h, s, key, wall, roofmat, spire, tower):
    p = plan(s)
    top = s["h"]
    roof_rise = min(3.8, max(2.2, top * 0.36))
    z_eave = top - roof_rise
    h.shell(wall, p, 0, z_eave)
    c, u, long, wide = axes(p)
    for k, w in enumerate(outer(h, p)):
        if w.len < 2.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.9, 0.07)
        n = max(1, round(w.len / 4.6))
        for i in range(n):
            s_ = w.len * (i + 0.5) / n
            window(h, w, s_, min(2.2, z_eave * 0.36), 0.95, min(2.7, z_eave * 0.5), arch=True)
        h.pane("Trim", w, 0, w.len, z_eave - 0.4, z_eave - 0.05, 0.14)
    h.lid("Flat", p, z_eave)
    h.roof(roofmat, p, z_eave, slope=0.95, eaves=0.4, wall=wall, top="Trim", most=roof_rise)
    if tower:
        tw = min(4.6, max(2.8, wide * 0.42))
        at = c + u * (long / 2 - tw * 0.55)
        h.block(wall, (at.x, at.y), u, tw, tw, 0, top)
        v = Vector((-u.y, u.x))
        for i, (du, dv) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            n = u * du + v * dv
            side = -v * du + u * dv if du else u * du
            a = at + n * (tw / 2) - side * (tw * 0.28)
            b = at + n * (tw / 2) + side * (tw * 0.28)
            w = h.wall(tuple(a), tuple(b))
            window(h, w, tw * 0.56, top - 3.0, tw * 0.32, 1.6, arch=True)
            h.pane("GlassDk", w, tw * 0.5 - 0.35, tw * 0.5 + 0.35, top - 1.3, top - 0.5, 0.08)  # clock
            h.pane("Trim", w, tw * 0.5 - 0.45, tw * 0.5 + 0.45, top - 1.4, top - 0.4, 0.1)
        ring = [(at.x + tw * 0.62 * su, at.y + tw * 0.62 * sv, top) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tip = (at.x, at.y, top + tw * 1.3 + 2.8)
        h.cone(spire, ring, tip)
        h.cross(at.x, at.y, tip[2], high=1.9, mat="Gold", u=u)
    else:
        ca = c + u * (long * 0.38)
        h.cross(ca.x, ca.y, top - 0.1, high=2.0, mat="Gold", u=u)


def museum_hall(h, s, key):
    p = plan(s)
    top = s["h"]
    roof_rise = 1.8
    z_eave = top - roof_rise
    h.shell("Brick", p, 0, z_eave)
    for k, w in enumerate(outer(h, p)):
        if w.len < 2.5:
            continue
        h.pane("Stone", w, 0, w.len, 0, 1.1, 0.07)
        h.pane("Stone", w, 0, w.len, 3.4, 3.65, 0.09)
        n = max(1, round(w.len / 5.2))
        for i in range(n + 1):
            s_ = w.len * i / n
            h.pane("Stone", w, max(0, s_ - 0.32), min(w.len, s_ + 0.32), 0, z_eave, 0.12)
        for i in range(n):
            s_ = w.len * (i + 0.5) / n
            window(h, w, s_, 1.45, 1.5, 1.7, trim="Stone", arch=True)
        h.pane("Stone", w, 0, w.len, z_eave - 0.35, z_eave, 0.15)
    h.lid("Flat", p, z_eave)
    h.roof("Slate", p, z_eave, slope=0.8, eaves=0.35, wall="Brick", top="Steel", most=roof_rise)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 20:
        h.text(w, w.len / 2, 2.2, 0.62, "MÚZEUM DOPRAVY", "Stone", 0.14, most=min(w.len - 8, 12.0))


# the wall colours get material names, as House takes material names and not colour codes
_WALL_HEX = sorted({v[0] for v in STYLE.values()} | {v[0] for v in CHURCHES.values()} | {"e7e7e2"})
WALLS = {hx: f"WallCol{i}" for i, hx in enumerate(_WALL_HEX)}
for _hx, _nm in WALLS.items():
    COLOURS[_nm] = _hx


def draw(h, s, key):
    if key in STYLE:
        wall, roofmat, storey, ground, bay = STYLE[key]
        palace(h, s, key, WALLS[wall], roofmat, storey, ground, bay)
    elif key in CHURCHES:
        wall, roofmat, spire, tower = CHURCHES[key]
        church(h, s, key, WALLS[wall], roofmat, spire, tower)
    elif key in ("dopravy_a", "dopravy_b"):
        museum_hall(h, s, key)
    else:
        raise KeyError(key)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for key, pid in AREA.items():
        if ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        print("#", key, pid, s["h"], s["k"], s.get("n"))
        h = House(**COLOURS)
        draw(h, s, key)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
