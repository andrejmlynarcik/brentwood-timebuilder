"""The pubs round 8-10 Moorgate in the City of London (within about 500 m): The Tokenhouse,
Goldwood, Old Doctor Butler's Head, The Globe, Phoenix, Forge, The Cock and Woolpack, The
Counting House, The Golden Fleece and Williamson's Tavern, each drawn on its own tile plot.
Usage: blender --background --python tools/blender/london/moorgate_pubs.py -- <raw folder> [plot ids...]
Then compress raw lo_tavern_<plot>.glb with gltf-transform optimize --compress meshopt into
public/models and run register.py. Styles and colours from the latest Street View pictures
(reference only); sources and guesses: docs/build/london.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from london_kit import COLOURS as BASE, GLOW, House, axes, export, load_plots, plot_shape, poly_of  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

BANK_STONE = {**BASE, **dict(Wall="e3dccb", Wall2="cbc0aa", Trim="f2ecdf", Frame="f8f4ea", Stone="d9d0bc", StoneDk="b6ab95",
                  Plinth="8a8272", Glass="34566a", GlassDk="27414f", GlassBlue="6f97ab", Slate="586268", Lead="69757a",
                  Roof="7b8285", Vent="a6aaa8", Dark="262b2e", Wood="5c422c", WoodDk="3c2c1d", Brass="c49a52",
                  Gold="e8c56a", Letters="f1d27a", Board="f0eadc", PubGreen="264338", PubRed="7a2f2a", PubDk="2a3033",
                  PubTimber="3d3027", PubBlue="23384a", Warm="ffe2a8", Flower="b5433c", Leaf="4c7a4a")}
GLOW_ON = {**GLOW, "Warm": 1.0, "Flood": 0.8, "Letters": 0.16, "WindowWarm": 0.35, "Brass": 0.0}

BRICK = {**BANK_STONE, "Wall": "9d5c47", "Wall2": "824939", "Trim": "e9dfcc", "Stone": "d6cbb7", "StoneDk": "b1a58f",
         "Plinth": "6c5a50", "Glass": "30495a", "GlassDk": "243b48", "GlassBlue": "6c92a6"}

MODERN = {**BANK_STONE, "Wall": "dcd5c6", "Wall2": "c5bcab", "Stone": "d2c8b4", "Plinth": "7f7a70",
          "Frame": "3a3d40", "Glass": "2f5266", "GlassDk": "213847", "GlassBlue": "7399ac", "Slate": "4f575c"}

# plot -> (name on the fascia, style, height m)
PUBS = {
    2158516: ("THE TOKENHOUSE", "modern", 12.6),
    2158477: ("GOLDWOOD", "modern", 11.6),
    2158614: ("PHOENIX", "brick", 11.2),
    2158566: ("FORGE", "modern", 13.2),
    2158491: ("OLD DOCTOR BUTLER'S HEAD", "brick", 9.8),
    2158602: ("THE COCK AND WOOLPACK", "brick", 10.8),
    2158632: ("THE COUNTING HOUSE", "bank", 14.6),
    2158731: ("THE GLOBE", "brick", 12.8),
    2152015: ("THE GOLDEN FLEECE", "brick", 12.6),
    2151937: ("WILLIAMSON'S TAVERN", "brick", 10.4),
}
PALETTES = {"brick": BRICK, "modern": MODERN, "bank": BANK_STONE}


def board(h, w, sc, z0, high, name, mat="PubDk", letters="Letters", wide=None, d=0.16):
    wide = wide or min(w.len - 1.2, max(2.6, len(name) * high * 0.56 + 1.2))
    if wide > w.len - 0.5:
        wide = w.len - 0.5
    h.pane(mat, w, sc - wide / 2, sc + wide / 2, z0, z0 + high, d)
    h.pane("Brass", w, sc - wide / 2 - 0.06, sc + wide / 2 + 0.06, z0 - 0.07, z0, d + 0.02)
    h.pane("Brass", w, sc - wide / 2 - 0.06, sc + wide / 2 + 0.06, z0 + high, z0 + high + 0.07, d + 0.02)
    h.text(w, sc, z0 + high * 0.24, high * 0.6, name, letters, d + 0.05, most=wide - 0.55)


def draw_pub(h, p, name, height, style, seed=0):
    z = max(6.4, height - 0.35)
    wall, trim = "Wall", "Trim"
    h.shell(wall, p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    pubcol = ("PubGreen", "PubDk", "PubTimber", "PubBlue", "PubRed")[seed % 5] if style != "modern" else "PubDk"
    if style == "bank":
        pubcol = "PubTimber"
    floors = max(2, round((z - 4.2) / 3.3))
    F = (z - 4.15) / floors
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.08)
        # pub front: dark panelled dado, big windows between slim painted mullions, fascia over
        h.pane(pubcol, w, 0, w.len, 0.55, 3.05, 0.07)
        n = max(1, int((w.len - 0.8) / 2.3))
        reserve = w is main and w.len > 4.6
        for i in range(n):
            a, b = 0.5 + (w.len - 1.0) * i / n, 0.5 + (w.len - 1.0) * (i + 1) / n
            mid = (a + b) / 2
            if reserve and abs(mid - w.len / 2) < min(1.15, w.len * 0.13):
                continue
            h.pane("Frame", w, a + 0.12, b - 0.12, 0.82, 2.86, 0.09)
            h.pane("GlassDk" if (i + seed) % 3 == 0 else "Glass", w, a + 0.24, b - 0.24, 0.92, 2.74, 0.12)
            h.pane("Frame", w, mid - 0.045, mid + 0.045, 0.92, 2.74, 0.15)
            h.pane("Frame", w, a + 0.24, b - 0.24, 2.12, 2.2, 0.15)
            # transom light with the pub's name or etched glass
            h.pane("Warm" if (i + seed) % 2 == 0 else "GlassBlue", w, a + 0.3, b - 0.3, 2.22, 2.7, 0.15)
        # fascia band with the name
        h.pane(pubcol, w, 0, w.len, 3.05, 3.75, 0.16)
        h.pane("Brass", w, 0, w.len, 3.72, 3.8, 0.19)
        # upper storeys: sash windows in stone surrounds (bank: tall arched windows)
        nb = max(1, int((w.len - 0.8) / 2.9))
        for f in range(floors):
            z0 = 4.3 + f * F
            z1 = z0 + min(2.15, F * 0.64)
            for i in range(nb):
                mid = (i + 0.5) * w.len / nb
                if mid < 0.9 or mid > w.len - 0.9:
                    continue
                h.pane(trim, w, mid - 0.8, mid + 0.8, z0 - 0.2, z1 + 0.22, 0.06)
                h.pane("StoneDk" if style == "brick" else trim, w, mid - 0.92, mid + 0.92, z1 + 0.2, z1 + 0.38, 0.13)
                h.pane("StoneDk", w, mid - 0.9, mid + 0.9, z0 - 0.32, z0 - 0.2, 0.14)
                h.pane("Frame", w, mid - 0.62, mid + 0.62, z0, z1, 0.09)
                h.pane("GlassDk" if (i + f) % 3 == 0 else "Glass", w, mid - 0.54, mid + 0.54, z0 + 0.07, z1 - 0.07, 0.12)
                h.pane("Frame", w, mid - 0.04, mid + 0.04, z0 + 0.07, z1 - 0.07, 0.15)
                h.pane("Frame", w, mid - 0.54, mid + 0.54, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, 0.15)
                if style == "bank" and f == 0:
                    h.shape(trim, w, [(mid - 0.8, z1 + 0.22), (mid - 0.7, z1 + 0.52), (mid, z1 + 0.72), (mid + 0.7, z1 + 0.52), (mid + 0.8, z1 + 0.22)], 0.06)
        # quoins / stone bands
        if style in ("bank", "modern") and w.len > 5:
            for zz in (4.15, z - 1.1):
                h.pane(trim if style == "bank" else "StoneDk", w, 0, w.len, zz - 0.14, zz + 0.14, 0.12)
        if style == "brick":
            h.pane("Stone", w, 0, w.len, 4.08, 4.24, 0.11)
        for s in (0.22, w.len - 0.22):
            h.pane(trim if style == "bank" else wall, w, max(0, s - 0.26), min(w.len, s + 0.26), 0.55, z - 0.3, 0.1)
        h.pane(trim, w, 0, w.len, z - 0.4, z, 0.16)
        if style == "bank":
            # pilasters between the bays on the bank front
            np_ = max(2, round(w.len / 3.6))
            for i in range(np_ + 1):
                ss = min(w.len - 0.2, max(0.2, w.len * i / np_))
                h.pane(trim, w, ss - 0.22, ss + 0.22, 4.2, z - 0.4, 0.2)
    # ---- main front: fascia name, door, hanging sign, lantern
    w = main
    sc = w.len / 2
    hw = min(0.95, w.len * 0.11)
    h.pane("PubDk" if style == "modern" else pubcol, w, sc - hw - 0.22, sc + hw + 0.22, 0.0, 2.95, 0.12)
    h.pane("WoodDk", w, sc - hw, sc - 0.03, 0.0, 2.62, 0.17)
    h.pane("WoodDk", w, sc + 0.03, sc + hw, 0.0, 2.62, 0.17)
    h.pane("GlassDk", w, sc - 0.72, sc - 0.12, 1.25, 2.35, 0.2)
    h.pane("GlassDk", w, sc + 0.12, sc + 0.72, 1.25, 2.35, 0.2)
    h.pane("Brass", w, sc - hw, sc + hw, 0.0, 0.14, 0.2)
    h.pane("Frame", w, sc - hw - 0.28, sc + hw + 0.28, 2.95, 3.1, 0.3)
    board(h, w, sc, 3.12, 0.56 if w.len < 9 else 0.66, name, mat=pubcol, letters="Letters", wide=min(w.len - 0.6, max(3.0, len(name) * 0.38 + 1.2)), d=0.2)
    # lantern beside the door and a hanging sign at the corner on a bracket
    lx = sc + hw + 0.7 if w.len > 2 * (hw + 1.2) else sc - hw - 0.7
    h.pane("Dark", w, lx - 0.04, lx + 0.04, 2.2, 2.9, 0.22)
    h.pane("Dark", w, lx - 0.2, lx + 0.2, 2.5, 2.56, 0.36)
    h.pane("Warm", w, lx - 0.16, lx + 0.16, 2.56, 2.92, 0.34)
    h.pane("Dark", w, lx - 0.22, lx + 0.22, 2.92, 2.98, 0.36)
    sx = 0.75 if w.len > 3.4 else w.len - 0.75
    h.pane("Brass", w, sx - 0.04, sx + 0.04, 3.6, 3.68, 0.75)
    h.pane("Brass", w, sx - 0.03, sx + 0.03, 3.55, 3.62, 0.42)
    h.pane("PubDk", w, sx - 0.36, sx + 0.36, 2.62, 3.5, 0.6)
    h.pane("Letters", w, sx - 0.3, sx + 0.3, 3.34, 3.42, 0.63)
    h.pane("Letters", w, sx - 0.26, sx + 0.26, 2.72, 2.8, 0.63)
    h.pane("PubDk", w, sx - 0.08, sx + 0.08, 2.9, 3.22, 0.63)
    # window boxes with flowers on the first-floor sills of brick pubs
    if style == "brick" and w.len > 6.5:
        for k in range(3):
            bx = w.len * (k + 0.5) / 3
            h.pane("PubDk", w, bx - 0.62, bx + 0.62, 6.35, 6.55, 0.26)
            h.pane("Flower" if (k + seed) % 2 else "Leaf", w, bx - 0.58, bx + 0.58, 6.55, 6.8, 0.28)
    # ---- roof: parapet with cornice, chimney stack and a rooftop plant box
    h.lid("Roof", p, z)
    h.ring(trim, p.exterior.coords[:], 0.0, 0.32, z - 0.05, z + 0.62)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    if style == "brick":
        q = c + u * (long * 0.24)
        h.block("Brick", (q.x, q.y), u, 1.1, 0.7, z, z + 1.6)
        h.block("StoneDk", (q.x, q.y), u, 1.24, 0.84, z + 1.6, z + 1.82)
        for di in (-0.3, 0.3):
            qq = q + u * di
            h.block("Terracotta" if "Terracotta" in h.names else "Brick", (qq.x, qq.y), u, 0.34, 0.34, z + 1.82, z + 2.3)
        q2 = c - u * (long * 0.22) - v * (wide * 0.08)
        if long > 11:
            h.block("Vent", (q2.x, q2.y), u, 2.2, 1.4, z, z + 0.9)
    else:
        for k, (i, j, l, wd, hh) in enumerate(((0.16, 0.1, 3.2, 2.0, 0.95), (-0.18, -0.1, 2.2, 1.6, 0.8))):
            if long > 10 and wide > 7:
                q = c + u * (long * i) + v * (wide * j)
                h.block("Vent", (q.x, q.y), u, l, wd, z, z + hh)
                h.block("Duct", (q.x, q.y), u, l * 0.7, wd * 0.6, z + hh, z + hh + 0.12)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    made = 0
    for pid, (name, style, height) in PUBS.items():
        if ONLY and str(pid) not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", pid, style, name)
        try:
            s = plot_shape(pid)
            poly = poly_of(s, 0.18)
            if poly.is_empty or poly.area < 15:
                print("EMPTY", pid)
                continue
            h = House(**PALETTES[style])
            draw_pub(h, poly, name, height, style, seed=pid)
            export(h, f"lo_tavern_{pid}", s["c"], OUT, GLOW_ON)
            made += 1
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
    print("built", made, "Moorgate pubs")


if __name__ == "__main__":
    main()
