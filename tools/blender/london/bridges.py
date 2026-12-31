"""The central London bridges: eleven Thames crossings modelled at their real bridge centres.
The deck sits almost on the map's road level (so cars and buses stay visible on it); parapets,
piers, lamp standards, arches/cables, and Tower Bridge's towers and walkways rise above it.
Usage: blender --background --python tools/blender/london/bridges.py -- <raw folder> [ids...]
Then compress lo_<id>.glb with gltf-transform optimize --compress meshopt and write models.ts.
Sources and guesses: docs/build/london.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from landmark_specs import SPECS  # noqa: E402
from london_kit import GLOW, base, export  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# id -> (length m, width m, style extras)
BRIDGES = {
    "towerbridge": dict(L=252, W=24, side="Stone", rail="Iron", lamp="Gold"),
    "londonbridge": dict(L=262, W=30, side="Stone", rail="Metal"),
    "westminsterbridge": dict(L=250, W=26, side="Green", rail="Green", arches=7),
    "millenniumbridge": dict(L=330, W=4.6, side="Metal", rail="Metal", foot=True),
    "waterloobridge": dict(L=330, W=24, side="Stone", rail="Metal", arches=5),
    "blackfriarsbridge": dict(L=285, W=28, side="Brick", rail="Dark", arches=5, railbridge=True),
    "southwarkbridge": dict(L=270, W=26, side="Green", rail="Green", arches=3),
    "lambethbridge": dict(L=250, W=25, side="Red", rail="Red", arches=5),
    "vauxhallbridge": dict(L=245, W=27, side="Stone", rail="Metal", arches=5),
    "chelseabridge": dict(L=220, W=22, side="White", rail="Metal", suspension=True),
    "albertbridge": dict(L=216, W=14, side="Cream", rail="Green", suspension=True, ornate=True),
}


def deck(h, L, W, foot=False):
    w = W / 2
    h.box("Tarmac" if not foot else "Path", -w, w, -L / 2, L / 2, 0.0, 0.10)
    if foot:
        h.box("Path", -w + 0.9, w - 0.9, -L / 2, L / 2, 0.1, 0.14)
    else:
        h.box("Tarmac", -w + 2.0, w - 2.0, -L / 2, L / 2, 0.1, 0.13)
        for x in (-w + 1.7, w - 1.7):
            h.box("Line", x - 0.12, x + 0.12, -L / 2, L / 2, 0.13, 0.16)
        for y in range(int(-L / 2) + 4, int(L / 2) - 3, 10):
            h.box("Board", -0.12, 0.12, y, y + 4.0, 0.13, 0.165)


def parapets(h, L, W, side="Stone", rail="Metal", ornate=False, foot=False):
    w = W / 2
    for sx in (-1, 1):
        x = sx * w
        h.box(side, x - 0.32, x + 0.32, -L / 2, L / 2, 0.08, 1.25)
        h.box("Trim" if side != "Metal" else "Vent", x - 0.42, x + 0.42, -L / 2, L / 2, 1.18, 1.38)
        if foot:
            # slim steel rails and transparent-looking mesh posts
            for y in range(int(-L / 2), int(L / 2) + 1, 12):
                h.box("Metal", x - 0.11, x + 0.11, y - 0.11, y + 0.11, 0.1, 1.4)
            h.box("Metal", x - 0.07, x + 0.07, -L / 2, L / 2, 1.25, 1.35)
        else:
            for y in range(int(-L / 2) + 8, int(L / 2) - 4, 16):
                h.box(rail, x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0.1, 1.05)
                h.box("Dark", x - 0.18, x + 0.18, y - 0.18, y + 0.18, 0.0, 1.57)
                h.box("Flood" if "Flood" in h.names else "WindowWarm", x - 0.2, x + 0.2, y - 0.2, y + 0.2, 1.55, 1.9)
            if ornate:
                for y in range(int(-L / 2) + 12, int(L / 2) - 6, 24):
                    h.box(rail, x - 0.16, x + 0.16, y - 0.16, y + 0.16, 1.38, 2.25)
                    h.box("Gold", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 2.25, 2.42)


def piers(h, L, W, n, style="Stone", width=3.0):
    """Stone or steel piers at the sides, with pointed cutwaters and shallow arch ribs above deck."""
    w = W / 2
    step = L / (n + 1)
    for k in range(1, n + 1):
        y = -L / 2 + k * step
        for sx in (-1, 1):
            x = sx * (w + 0.9)
            h.box(style, x - 1.7, x + 1.7, y - width / 2, y + width / 2, 0.0, 2.2)
            h.box("Trim", x - 1.9, x + 1.9, y - width / 2 - 0.2, y + width / 2 + 0.2, 2.1, 2.45)
            h.prism(style, [(x + sx * 1.7, y - width / 2), (x + sx * 3.6, y), (x + sx * 1.7, y + width / 2)], 0.0, 2.1)
        # arch rib rising above the parapet line between piers (a shallow side arch)
        if k < n:
            y2 = y + step
            for sx in (-1, 1):
                x = sx * (w + 0.65)
                segs = 6
                for i in range(segs):
                    t0, t1 = i / segs, (i + 1) / segs
                    z0 = 2.15 + math.sin(math.pi * t0) * 1.5
                    z1 = 2.15 + math.sin(math.pi * t1) * 1.5
                    h.solid(style, [(x - 0.3, y + step * t0, z0 - 0.28), (x + 0.3, y + step * t0, z0 - 0.28),
                                    (x + 0.3, y + step * t0, z0 + 0.28), (x - 0.3, y + step * t0, z0 + 0.28),
                                    (x - 0.3, y + step * t1, z1 - 0.28), (x + 0.3, y + step * t1, z1 - 0.28),
                                    (x + 0.3, y + step * t1, z1 + 0.28), (x - 0.3, y + step * t1, z1 + 0.28)],
                            [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def suspension(h, L, W, side="White", rail="Metal", ornate=False):
    w = W / 2
    tower_y = (-L * 0.27, L * 0.27)
    for ty in tower_y:
        for sx in (-1, 1):
            x = sx * (w + 1.0)
            h.prism(side, [(x - 1.3, ty - 1.8), (x + 1.3, ty - 1.8), (x + 1.3, ty + 1.8), (x - 1.3, ty + 1.8)], 0, 25.0 if not ornate else 18.0)
            h.box("Trim", x - 1.5, x + 1.5, ty - 2.0, ty + 2.0, 0.0, 2.4)
            h.prism("Trim", [(x - 1.5, ty - 2.0), (x + 1.5, ty - 2.0), (x + 1.5, ty + 2.0), (x - 1.5, ty + 2.0)], 24.0 if not ornate else 17.2, 25.3 if not ornate else 18.3)
            h.prism("Lead" if not ornate else "Green", [(x - 1.2, ty - 1.5), (x + 1.2, ty - 1.5), (x + 1.2, ty + 1.5), (x - 1.2, ty + 1.5)], 25.3, 29.0)
        h.box(side, -(w + 1.0), w + 1.0, ty - 0.5, ty + 0.5, 11.0, 12.0)
    # main cables from tower tops down to deck ends and midspan, with vertical hangers
    zt = 24.2 if not ornate else 17.4
    for sx in (-1, 1):
        x = sx * (w + 0.2)
        segs = 26
        for i in range(segs):
            y0 = -L / 2 + L * i / segs
            y1 = -L / 2 + L * (i + 1) / segs
            def zc(y):
                d = min(abs(y - tower_y[0]), abs(y - tower_y[1]))
                if abs(y) < abs(tower_y[0]):
                    return 1.8 + (zt - 1.8) * abs(y) / abs(tower_y[0])
                return 1.8 + (zt - 1.8) * max(0.0, 1 - d / (L * 0.23))
            h.solid(rail, [(x - 0.16, y0, zc(y0) - 0.16), (x + 0.16, y0, zc(y0) - 0.16), (x + 0.16, y0, zc(y0) + 0.16), (x - 0.16, y0, zc(y0) + 0.16),
                           (x - 0.16, y1, zc(y1) - 0.16), (x + 0.16, y1, zc(y1) - 0.16), (x + 0.16, y1, zc(y1) + 0.16), (x - 0.16, y1, zc(y1) + 0.16)],
                    [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        for k in range(-int(L / 2) + 12, int(L / 2) - 8, 14):
            d = min(abs(k - tower_y[0]), abs(k - tower_y[1]))
            z = (1.8 + (zt - 1.8) * max(0.0, 1 - d / (L * 0.23))) if abs(k) > abs(tower_y[0]) else 1.8 + (zt - 1.8) * abs(k) / abs(tower_y[0])
            h.box(rail, x - 0.05, x + 0.05, k - 0.05, k + 0.05, 1.35, z)


def tower_bridge(h, L, W):
    w = W / 2
    deck(h, L, W, foot=False)
    # pale stone parapets with blue iron rails
    parapets(h, L, W, side="Stone", rail="Blue" if "Blue" in h.names else "DarkBlue")
    ty = 30.0
    # two great stone towers with pointed roofs, corner turrets and arch openings
    for sy in (-1, 1):
        y = sy * ty
        for sx in (-1, 1):
            x = sx * (w + 2.7)
            h.prism("Stone", [(x - 3.6, y - 5.0), (x + 3.6, y - 5.0), (x + 3.6, y + 5.0), (x - 3.6, y + 5.0)], 0, 44.0)
            h.prism("Trim", [(x - 3.9, y - 5.3), (x + 3.9, y - 5.3), (x + 3.9, y + 5.3), (x - 3.9, y + 5.3)], 42.6, 44.8)
            for dy in (-4.0, -1.35, 1.35, 4.0):
                tx, tyy = x + (1.9 if sx > 0 else -1.9), y + dy
                h.prism("Stone", h.ngon(8, 0.8, tx, tyy), 44.0, 48.2)
                h.cone("Slate", [(px, py, 48.2) for px, py in h.ngon(8, 1.0, tx, tyy)], (tx, tyy, 51.0))
            h.cone("Slate", [(x - 3.3, y - 4.7, 44.8), (x + 3.3, y - 4.7, 44.8), (x + 3.3, y + 4.7, 44.8), (x - 3.3, y + 4.7, 44.8)], (x, y, 54.5))
        # tower centre pier over the deck ends? keep the roadway open between the side towers
        h.box("Stone", -w - 1.2, w + 1.2, y - 2.2, y + 2.2, 38.0, 39.2)
        h.box("Steel" if "Steel" in h.names else "DarkBlue", -w - 1.3, w + 1.3, y - 2.5, y + 2.5, 39.2, 40.2)
        for k in (-w - 0.8, w + 0.8):
            h.box("DarkBlue", k - 0.25, k + 0.25, y - 2.3, y + 2.3, 38.8, 43.0)
    # high walkways between the towers
    for dy in (-1.1, 1.1):
        h.box("White" if "White" in h.names else "Trim", -w - 1.1, w + 1.1, -ty + dy - 0.35, ty + dy + 0.35, 40.5, 41.4)
    for xx in range(int(-w), int(w) + 1, 3):
        h.box("GlassBlue", xx, xx + 2.1, -ty, ty, 41.4, 42.9)
    h.box("Iron", -w - 0.6, w + 0.6, -ty, ty, 42.9, 43.3)
    # blue suspension chains from the towers to the shore ends and the bascule centre
    for sx in (-1, 1):
        x = sx * (w + 0.5)
        for end_y, top_y in ((-L / 2, -ty), (L / 2, ty)):
            segs = 12
            for i in range(segs):
                y0 = top_y + (end_y - top_y) * i / segs
                y1 = top_y + (end_y - top_y) * (i + 1) / segs
                z0 = 34.0 + (2.0 - 34.0) * (i / segs) ** 1.4
                z1 = 34.0 + (2.0 - 34.0) * ((i + 1) / segs) ** 1.4
                h.solid("DarkBlue", [(x - 0.24, y0, z0 - 0.24), (x + 0.24, y0, z0 - 0.24), (x + 0.24, y0, z0 + 0.24), (x - 0.24, y0, z0 + 0.24),
                                     (x - 0.24, y1, z1 - 0.24), (x + 0.24, y1, z1 - 0.24), (x + 0.24, y1, z1 + 0.24), (x - 0.24, y1, z1 + 0.24)],
                        [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
                if i % 2 == 0:
                    h.box("DarkBlue", x - 0.1, x + 0.1, y0 - 0.1, y0 + 0.1, 1.4, z0)
        # central bascule chains over the middle span
        for i in range(8):
            y0 = -ty + (2 * ty) * i / 8
            y1 = -ty + (2 * ty) * (i + 1) / 8
            z0 = 34.0 - 28.0 * math.sin(math.pi * i / 8) * 0.8
            z1 = 34.0 - 28.0 * math.sin(math.pi * (i + 1) / 8) * 0.8
            h.solid("DarkBlue", [(x - 0.2, y0, z0 - 0.2), (x + 0.2, y0, z0 - 0.2), (x + 0.2, y0, z0 + 0.2), (x - 0.2, y0, z0 + 0.2),
                                 (x - 0.2, y1, z1 - 0.2), (x + 0.2, y1, z1 - 0.2), (x + 0.2, y1, z1 + 0.2), (x - 0.2, y1, z1 + 0.2)],
                    [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    # low stone piers at the banks and central bascule division
    for sy in (-1, 1):
        y = sy * (ty + 0.0)
        h.box("Stone", -w - 0.4, w + 0.4, y - 1.2, y + 1.2, 0.0, 0.25)
    for yy in (-L / 2 + 12, L / 2 - 12):
        h.box("Stone", -w - 1.0, w + 1.0, yy - 2.0, yy + 2.0, 0.0, 1.8)


def draw_bridge(h, lid, o):
    L, W = o["L"], o["W"]
    style = lid
    if lid == "towerbridge":
        tower_bridge(h, L, W)
        return
    foot = o.get("foot", False)
    deck(h, L, W, foot=foot)
    parapets(h, L, W, side=o.get("side", "Stone"), rail=o.get("rail", "Metal"), ornate=o.get("ornate", False), foot=foot)
    if o.get("suspension"):
        suspension(h, L, W, side=o.get("side", "White"), rail=o.get("rail", "Metal"), ornate=o.get("ornate", False))
    elif o.get("arches"):
        piers(h, L, W, o["arches"], o.get("side", "Stone"))
    else:
        # simple stone piers at both ends and two mid-river piers
        piers(h, L, W, 3, "Stone")
    if o.get("railbridge"):
        # Blackfriars railway side: a second, narrower dark bridge beside the road bridge
        for sx in (-1, 1):
            x = sx * (W / 2 + 4.0)
            h.box("Brick", x - 2.6, x + 2.6, -L / 2, L / 2, 0.15, 2.8)
            h.box("Slate", x - 2.9, x + 2.9, -L / 2, L / 2, 2.8, 3.25)
            for y in range(int(-L / 2) + 8, int(L / 2) - 4, 22):
                h.box("GlassBlue" if "GlassBlue" in h.names else "Metal", x - 2.2, x + 2.2, y, y + 9, 3.25, 4.9)
                h.box("Brick", x - 2.5, x + 2.5, y - 1.0, y, 3.25, 4.9)
    # small pier caps / lamp standards at both banks
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 + 1.2), sy * (L / 2 - 7)
            h.box(o.get("side", "Stone") if o.get("side") not in ("Red", "Green", "Metal") else "Stone", x - 1.5, x + 1.5, y - 1.5, y + 1.5, 0, 1.5)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for lid, o in BRIDGES.items():
        if ONLY and lid not in ONLY:
            continue
        spec = SPECS[lid]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        h = base()
        print("#", lid, spec["at"])
        try:
            draw_bridge(h, lid, o)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", lid)
            continue
        export(h, f"lo_{lid}", spec["at"], OUT, GLOW)


if __name__ == "__main__":
    main()
