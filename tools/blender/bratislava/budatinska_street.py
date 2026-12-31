"""The rest of Budatínska street in Petržalka (besides the panel blocks, which are drawn as
concrete slabs by sustekova.py, and Café Baluarte / the NBU / the bakery in budatinska.py): the
bars and restaurants along the street (Mister Sushi & Vietnamské bistro at Budatínska 10/12,
Matchball, Billiard Club Predator, McDonald's, Moet at Budatínska 16), the larger houses and
offices (Unipharma, Bytové družstvo Petržalka, the school-size block at 1005254, the tower at
1005232, 1005236/1005249), and the small technical buildings and garages beside the road.
Usage: blender --background --python tools/blender/bratislava/budatinska_street.py -- <raw folder> [plot ids...]
Then compress raw ba_<plot>.glb with gltf-transform optimize --compress meshopt into public/models
and run register.py. Sources and guesses: docs/build/petrzalka.md (latest Street View pictures,
OSM names).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from sustekova import COLOURS as SCOLS, GLOW, plot_shape  # noqa: E402
from sustekova import sign  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None
COLS = {**SCOLS, "GreenPub": "2c4a3d", "RedPub": "8a2b26", "ClubDk": "26292d", "Neon": "ff5a4e", "Warm": "ffe2a8",
        "BrandRed": "d6202f", "BrandYel": "ffc72c", "ShopBlue": "1f5f8f", "SignBlue": "173a5e", "Letters": "f4f1e9",
        "Board": "f4f1e9", "Shop": "4d7588", "ShopCool": "a9cbd8"}
GLOW_ON = {**GLOW, "Letters": 0.14, "Warm": 1.0, "Neon": 0.9, "SignRed": 0.08, "BrandRed": 0.06}

# plot -> (kind, style, name, height)
JOBS = {
    # bars, restaurants and fast food along the street
    1005228: ("bar", "modern", "MISTER SUSHI · VIETNAMSKÉ BISTRO", 3.0),
    1005327: ("bar", "club", "MATCHBALL", 3.4),
    1005314: ("bar", "club", "BILIARDOVÝ KLUB PREDATOR", 4.6),
    1005311: ("bar", "fast", "McDONALD'S", 6.3),
    # The tall blocks along the street (1005249 at 22.1 m, 1005254 at 17.4 m, 1005236 at 26.0 m and
    # 1005232 at 28.7 m) are multimodal panel blocks (y = "p") just like the 28.4 m and 40.4 m
    # slabs: they keep the game's default concrete panel-block look and have no custom model.
    # Low commercial and service buildings that are not panel blocks:
    1005242: ("mid", "shop", "UNIPHARMA", 7.9),
    1005373: ("mid", "office", "BYTOVÉ DRUŽSTVO PETRŽALKA", 7.2),
    1005264: ("mid", "tech", "TS-1792", 7.4),
    # small technical buildings, garages and kiosks
    1005258: ("low", "", "", 4.4), 1005257: ("low", "", "TS-667", 4.4), 1005234: ("low", "", "TS 695", 5.2),
    1005230: ("low", "", "", 4.4), 1005312: ("low", "", "TS-668", 4.4), 1007779: ("low", "", "", 4.9),
    1005325: ("low", "", "", 4.4),
}


def bar_palette(style):
    if style == "fast":
        return dict(Wall="Wall", Fascia="BrandRed", Letters="Board", Dark="Dark")
    if style == "club":
        return dict(Wall="ClubDk", Fascia="Dark", Letters="Neon", Dark="Dark")
    if style == "bar":
        return dict(Wall="Wall", Fascia="GreenPub", Letters="Board", Dark="Dark")
    return dict(Wall="Wall", Fascia="GreenPub", Letters="Board", Dark="Dark")


def windows_on(h, w, z0, floors, F, half=0.7, frame="Frame", glass="GlassDk", trim="Trim"):
    for f in range(floors):
        zz = z0 + f * F
        n = max(1, int((w.len - 0.8) / 2.9))
        for i in range(n):
            sc = w.len * (i + 0.5) / n
            h.pane(trim, w, sc - half - 0.12, sc + half + 0.12, zz - 0.14, zz + 1.9, 0.055)
            h.pane(frame, w, sc - half, sc + half, zz, zz + 1.76, 0.085)
            h.pane(glass if (i + f) % 3 else "Glass", w, sc - half + 0.09, sc + half - 0.09, zz + 0.08, zz + 1.68, 0.11)
            h.pane(frame, w, sc - 0.04, sc + 0.04, zz + 0.08, zz + 1.68, 0.14)
            h.pane(trim, w, sc - half - 0.24, sc + half + 0.24, zz - 0.26, zz - 0.14, 0.14)


def draw_bar(h, s, style, name, H):
    p = plan(s, least=0.2)
    pal = bar_palette(style)
    h.shell(pal["Wall"], p, 0, H)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    sc = main.len / 2
    Z = H - 0.25
    for w in walls:
        if w.len < 0.9:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.3, 0.07)
        # dark fascia band all round the ground floor with the lit letters on the street side
        h.pane(pal["Fascia"], w, 0, w.len, Z - 0.72, Z, 0.16)
        h.pane("Trim", w, 0, w.len, Z + 0.0, Z + 0.14, 0.34)
        h.pane(pal["Dark"], w, 0, w.len, 0.3, Z - 0.72, 0.07)
        # big shop windows with a warm glow and a mullion every 1.6 m
        n = max(1, int((w.len - 0.7) / 2.0))
        for i in range(n):
            a, b = 0.35 + (w.len - 0.7) * i / n, 0.35 + (w.len - 0.7) * (i + 1) / n
            mid = (a + b) / 2
            if w is main and abs(mid - sc) < min(1.05, w.len * 0.14):
                continue
            h.pane("Frame", w, a + 0.08, b - 0.08, 0.42, Z - 0.82, 0.1)
            h.pane("ShopCool" if (i + s["id"]) % 3 else "Warm", w, a + 0.18, b - 0.18, 0.52, Z - 0.92, 0.13)
            h.pane("Frame", w, mid - 0.04, mid + 0.04, 0.52, Z - 0.92, 0.16)
    # entrance: glazed door, a slim canopy and two warm wall lamps
    hw = min(0.95, main.len * 0.12)
    h.pane("Frame", main, sc - hw - 0.14, sc + hw + 0.14, 0.0, 2.55, 0.12)
    h.pane("GlassDk", main, sc - hw, sc + hw, 0.08, 2.42, 0.16)
    h.pane("Frame", main, sc - 0.05, sc + 0.05, 0.08, 2.42, 0.2)
    h.pane(pal["Dark"], main, sc - hw - 0.3, sc + hw + 0.3, 2.55, 2.7, 0.36)
    if style == "fast":
        # red band across the top of the front and the golden arches' colours on the canopy
        h.pane("BrandRed", main, 0, main.len, Z - 1.5, Z - 1.3, 0.2)
        h.pane("BrandYel", main, sc - 0.9, sc + 0.9, 2.7, 2.9, 0.38)
        h.pane("BrandRed", main, sc - 1.1, sc + 1.1, 2.86, 3.06, 0.34)
    for dx in (-(hw + 0.55), hw + 0.55):
        if 0.2 < sc + dx < main.len - 0.2:
            h.pane("Dark", main, sc + dx - 0.16, sc + dx + 0.16, 2.0, 2.42, 0.2)
            h.pane("Warm", main, sc + dx - 0.12, sc + dx + 0.12, 2.06, 2.36, 0.24)
    # the name in lit letters on the fascia, and a box sign on the roof above the door
    if name:
        wide = min(main.len - 0.5, max(2.4, len(name) * 0.3 + 1.2))
        sign(h, main, sc, Z - 0.62, 0.42 if wide > 4 else 0.52, name, pal["Fascia"], pal["Letters"], wide=wide, d=0.22)
        if main.len > 6.0:
            h.pane(pal["Fascia"], main, sc - min(2.0, main.len * 0.3), sc + min(2.0, main.len * 0.3), Z + 0.2, Z + 1.25, 0.3)
            h.pane(pal["Letters"], main, sc - min(2.0, main.len * 0.3) + 0.08, sc + min(2.0, main.len * 0.3) - 0.08, Z + 1.22, Z + 1.32, 0.32)
            sign(h, main, sc, Z + 0.38, 0.62, name, pal["Fascia"], pal["Letters"], wide=min(3.8, main.len * 0.56), d=0.34)
    # flat roof with a parapet and a small plant box
    h.lid("Roof", p, H)
    h.ring("Trim", p.exterior.coords[:], 0, 0.3, H - 0.1, H + 0.42)
    c, u, long, wide = axes(p)
    if long > 9 and wide > 6:
        h.block("Vent", (c.x, c.y), u, min(3.2, long * 0.3), min(1.8, wide * 0.3), H, H + 0.6)


def draw_mid(h, s, style, name, H):
    p = plan(s, least=0.2)
    h.shell("Wall", p, 0, H)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    sc = main.len / 2
    G = 3.6 if H > 9 else min(3.2, H * 0.46)
    floors = max(1, round((H - G - 0.4) / 3.05))
    F = (H - G - 0.4) / floors
    shop = style in ("shop", "office", "bar")
    for w in walls:
        if w.len < 0.9:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.07)
        if shop:
            h.pane("GreenPub" if style == "bar" else ("ShopBlue" if style == "shop" else "Fascia" if "Fascia" in h.names else "Wall2"),
                   w, 0, w.len, G - 0.75, G, 0.16)
            h.pane("ShopCool", w, 0.4, w.len - 0.4, 0.75, G - 0.95, 0.1)
            n = max(1, round(w.len / 2.6))
            for i in range(1, n):
                ss = 0.4 + (w.len - 0.8) * i / n
                h.pane("Frame", w, ss - 0.07, ss + 0.07, 0.75, G - 0.95, 0.14)
        else:
            h.pane("Wall2", w, 0, w.len, 0.55, 0.95, 0.06)
            # ground floor: entrance door and ordinary windows
            n = max(1, int((w.len - 1.0) / 3.2))
            for i in range(n):
                ss = (i + 0.5) * w.len / n
                h.pane("Frame", w, ss - 0.7, ss + 0.7, 0.9, 2.5, 0.07)
                h.pane("GlassDk", w, ss - 0.6, ss + 0.6, 1.0, 2.4, 0.1)
                h.pane("Frame", w, ss - 0.04, ss + 0.04, 1.0, 2.4, 0.13)
        windows_on(h, w, G + 0.35, floors, F)
        h.pane("Trim", w, 0, w.len, H - 0.42, H, 0.16)
    # entrance and sign on the main front
    hw = min(1.1, main.len * 0.1)
    h.pane("Frame", main, sc - hw - 0.2, sc + hw + 0.2, 0.0, 2.7, 0.12)
    h.pane("Dark", main, sc - hw, sc + hw, 0.06, 2.55, 0.16)
    h.pane("ShopCool", main, sc - hw + 0.16, sc + hw - 0.16, 0.16, 2.42, 0.2)
    h.pane("Frame", main, sc - 0.05, sc + 0.05, 0.16, 2.42, 0.23)
    h.pane("Trim", main, sc - hw - 0.45, sc + hw + 0.45, 2.62, 2.82, 0.42)
    if name:
        if style == "bar":
            sign(h, main, sc, G - 0.68, 0.44, name, "GreenPub", "Letters", wide=min(main.len - 0.6, max(2.6, len(name) * 0.32 + 1.0)), d=0.22)
        else:
            mat, let = ("ShopBlue", "Board") if style == "shop" else ("Board", "SignBlue")
            sign(h, main, sc, G + 0.14, 0.62, name, mat, let, wide=min(main.len - 0.8, max(3.0, len(name) * 0.36 + 1.2)), d=0.2)
    h.lid("Roof", p, H)
    h.ring("Trim", p.exterior.coords[:], 0, 0.32, H - 0.1, H + 0.55)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k, (i, j, l, wd, hh) in enumerate(((0.16, 0.1, 3.6, 2.2, 1.0), (-0.18, -0.12, 2.6, 1.8, 0.8))):
        if long > 12 and wide > 8:
            q = c + u * (long * i) + v * (wide * j)
            h.block("Vent", (q.x, q.y), u, l, wd, H, H + hh)


def draw_low(h, s, name, H):
    p = plan(s, least=0.2)
    Z = max(2.6, H - 0.25)
    h.shell("Wall", p, 0, Z)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.3, 0.07)
        if w.len > 4.5 and w is main:
            # garage / roller doors
            n = max(1, int((w.len - 0.8) / 3.2))
            for i in range(n):
                a, b = 0.4 + (w.len - 0.8) * i / n, 0.4 + (w.len - 0.8) * (i + 1) / n
                if b - a < 2.2:
                    continue
                h.pane("Frame", w, a + 0.1, b - 0.1, 0.05, Z - 0.45, 0.08)
                h.pane("Door", w, a + 0.2, b - 0.2, 0.15, Z - 0.55, 0.11)
                for k in range(1, 4):
                    zz = 0.15 + k * (Z - 0.7) / 4
                    h.pane("DoorDk", w, a + 0.2, b - 0.2, zz - 0.03, zz + 0.03, 0.14)
        else:
            # small windows and a service door
            n = max(1, int((w.len - 0.8) / 2.8))
            for i in range(n):
                sc = w.len * (i + 0.5) / n
                if i == 0 and w is main and w.len > 2.4:
                    h.pane("Frame", w, sc - 0.55, sc + 0.55, 0.0, 2.1, 0.1)
                    h.pane("DoorDk", w, sc - 0.45, sc + 0.45, 0.05, 2.0, 0.14)
                elif w.len > 2.0:
                    h.pane("Frame", w, sc - 0.7, sc + 0.7, 1.0, 1.9, 0.07)
                    h.pane("GlassDk", w, sc - 0.6, sc + 0.6, 1.08, 1.82, 0.1)
        h.pane("Trim", w, 0, w.len, Z - 0.2, Z, 0.12)
    if name:
        sign(h, main, main.len / 2, Z - 0.1, 0.42, name, "Board", "SignBlue", wide=min(main.len - 0.6, max(1.8, len(name) * 0.28 + 0.9)), d=0.16)
        if main.len > 4.4:
            h.pane("SignBlue", main, main.len / 2 - 0.65, main.len / 2 + 0.65, Z - 0.02, Z + 0.62, 0.5)
            h.pane("Board", main, main.len / 2 - 0.57, main.len / 2 + 0.57, Z + 0.04, Z + 0.56, 0.53)
    h.lid("Roof", p, Z)
    h.ring("Trim", p.exterior.coords[:], 0, 0.28, Z - 0.06, Z + 0.38)
    c, u, long, wide = axes(p)
    if long > 8 and wide > 5:
        h.block("Vent", (c.x, c.y), u, min(2.2, long * 0.25), min(1.4, wide * 0.3), Z, Z + 0.55)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for pid, (kind, style, name, H) in JOBS.items():
        if ONLY and str(pid) not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        h = House(**COLS)
        print("#", pid, kind, style, name)
        try:
            if kind == "bar":
                draw_bar(h, s, style, name, H)
            elif kind == "mid":
                draw_mid(h, s, style, name, H)
            else:
                draw_low(h, s, name, H)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
            continue
        export(h, f"ba_{pid}", s["c"], OUT, GLOW_ON)


if __name__ == "__main__":
    main()
