"""Slnecnice (Petrzalka's new district around Humenske namestie): its public services and objects,
which the tiles either left generic or missed. The apartment towers keep their ordinary panel look;
this batch draws the retail park, the podium arcades under the new towers, the car showrooms,
the car wash, the multi-storey parking house, the day-surgery hall, the half-built plot on
Jana Lajciaka, the service kiosks, and the playgrounds, fitness ground, Park Josepha Poppera and
the P+R Jasovska car park.

Design follows the latest street-level pictures (Mapillary coverage of Slnecnice, December 2026,
viewed December 2026, reference only), OpenStreetMap names and tags (levels, building types) and
the Overture plot outlines/heights. Sources and guesses: docs/build/slnecnice.md.

Usage: blender --background --python tools/blender/bratislava/slnecnice.py -- <raw folder> [keys/plot ids...]
Then compress raw ba_<plot>.glb with gltf-transform optimize --compress meshopt into public/models
and run register.py.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import outer, plan, plant, roof  # noqa: E402
from kit import BASE, House, axes, export  # noqa: E402
from sustekova import GLOW, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

COLS = {
    **BASE,
    "Wall": "e7e4dc", "Wall2": "d2cfc6", "Panel": "d9d7d1", "Panel2": "b7b5ae", "Trim": "f2f0e9", "Frame": "3b4145",
    "Glass": "35566a", "GlassDk": "243d4b", "GlassBlue": "78a0b4", "GlassPale": "a3bcc8", "Shop": "5f8395",
    "ShopCool": "9cc1d2", "Seam": "c0c4c4", "Plinth": "87898a", "Dark": "2b3034", "Vent": "9ea4a6", "Flat": "b3b1a8",
    "White": "f6f4ee", "Letters": "fbf6e6", "Warm": "ffe2a8", "Lamp": "ffe9b8", "RoofGreen": "628c58", "RoofGreen2": "75a066",
    "SinsayPink": "e6007e", "PepcoBlue": "0a4a94", "PepcoRed": "e2231a", "FrangoRed": "c8242b", "FrangoYellow": "f5c33b",
    "SubwayGreen": "1f8a4c", "SubwayYellow": "ffc72c", "PharmaGreen": "009a5b", "ZooGreen": "3f8d3d",
    "BavariaBlue": "1c69d4", "BavariaNavy": "16325c", "FranceRed": "c8202f", "FranceNavy": "1b3a6b",
    "BestRed": "d62828", "BestYellow": "ffc72c", "ClinicBlue": "2f7fb8", "ClinicGreen": "2ea36b",
    "Concrete": "cbc8be", "ConcreteDk": "a7a498", "Hoarding": "2f6da3", "HoardingLt": "d8e2ea", "CraneYellow": "efb323",
    "Rubber": "3d4a52", "RubberRed": "a8423a", "RubberBlue": "3f6f92", "Sand": "dcc99a", "WoodPlay": "b07a45",
    "WoodPlayDk": "7a5530", "Water": "5c97b8", "WaterLt": "a8d8e8", "Steel": "9aa3a8", "Gold": "d5aa42",
    "LockerOrange": "e87722", "LockerYellow": "f2c230", "Bike": "2d6a8a", "Gravel": "b9b1a1", "Asphalt": "6f7477",
    "BayLine": "eceae2", "RoofRed": "b14c3a", "SlideYellow": "f0b323", "ClimbBlue": "2f6fa8", "Flower": "c84a6a",
    "FlowerY": "e2c24a", "Hedge": "4d7a4d", "Tree": "4a7a46", "TreeLt": "679a58", "Trunk": "5d4631",
    "Solar": "2c4a63", "Blue": "2f6fa8", "Red": "b33a32", "Green": "2f5a3f", "Grey": "8a8f92", "P": "1f5fa8",
    "Board": "f0eadf", "Band": "e6e3da", "Roof": "8c9295", "ShopWarm": "c9a36a", "Path": "c9c1b0",
}
GLOW_ON = {**GLOW, "Letters": 0.3, "Shop": 0.3, "ShopCool": 0.28, "Warm": 0.95, "Lamp": 0.95, "WaterLt": 0.15,
           "GlassBlue": 0.06}

# plot -> (key, name) - what this batch draws
JOBS = {
    1011873: "sinsay", 1011874: "pepco", 1011879: "frango", 1011875: "pharma", 1011876: "subway",
    1011883: "zoo", 1010032: "podium_west", 1011851: "podium_mid", 1011863: "podium_east",
    1011869: "france", 1010028: "bavaria", 1011847: "best4cars", 1011867: "parking",
    1010015: "clinic", 1011812: "construction", 1011880: "service2", 1011859: "service1",
    1011885: "kiosk", 1011887: "service1", 1011892: "service2", 1011871: "kiosk", 1011844: "kiosk",
    1011855: "bakery", 1011868: "kiosk", 1010034: "kiosk", 1011866: "kiosk",
    1011840: "play_small", 1011807: "workout", 1011822: "play_water", 1011820: "play_vdi",
    1011815: "park", 1009994: "pr",
}


def sign(h, w, sc, z0, high, word, board="Dark", letters="White", d=0.16, wide=None, most=None):
    if not word:
        return
    wide = wide or min(w.len - 0.6, max(2.4, len(word) * high * 0.56 + 1.2))
    wide = max(0.9, min(wide, w.len - 0.35))
    a, b = sc - wide / 2, sc + wide / 2
    h.pane(board, w, a - 0.06, b + 0.06, z0 - 0.05, z0 + high + 0.05, d)
    h.text(w, sc, z0 + high * 0.2, high * 0.6, word, letters, d + 0.04, most=most or wide - 0.55)


def glass_bay(h, w, a, b, z0=0.5, z1=2.65, frame="Frame", glass="ShopCool", d=0.1):
    h.pane(frame, w, a - 0.08, b + 0.08, z0 - 0.1, z1 + 0.1, d)
    h.pane(glass, w, a, b, z0, z1, d + 0.03)
    k = max(1, round((b - a) / 2.4))
    for j in range(1, k):
        s = a + (b - a) * j / k
        h.pane(frame, w, s - 0.055, s + 0.055, z0, z1, d + 0.06)
    if b - a > 1.8:
        h.pane(frame, w, a, b, z0 + (z1 - z0) * 0.68, z0 + (z1 - z0) * 0.68 + 0.07, d + 0.06)


def flat_roof(h, p, top, seed=0, vents=2, solar=0, green=False, rim=0.7):
    roof(h, p, top, rim=rim)
    z = top
    if green:
        inner = p.buffer(-1.6)
        if not inner.is_empty and inner.geom_type == "Polygon" and inner.area > 20:
            h.lid("RoofGreen", inner, top + 0.06)
            z = top + 0.06
            second = inner.buffer(-3.0)
            if not second.is_empty and second.geom_type == "Polygon":
                h.lid("RoofGreen2", second, top + 0.1)
                z = top + 0.1
    if vents or solar:
        plant(h, p, z, seed, vents=vents, lights=0, solar=solar)


# --------------------------------------------------------------------------------------------- retail park
def retail(h, s, units, wall="Wall", seed=0):
    """Low retail park shed: panelled walls, dark plinth, glazed shop bays, a fascia band per unit
    on the main front with the tenant's colours and name, green roof with units."""
    p = plan(s, least=0.25)
    top = max(3.7, s["h"] - 0.35)
    h.shell(wall, p, 0, top)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.62, 0.08)
        h.pane("Trim", w, 0, w.len, top - 0.3, top + 0.03, 0.14)
        kk = max(1, round(w.len / 2.8))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("Seam", w, ss - 0.03, ss + 0.03, 0.62, top - 0.35, 0.05)
        if w is main:
            continue
        # secondary fronts: a band of shop windows under the fascia
        if w.len > 5.0:
            n = max(1, round((w.len - 1.2) / 5.2))
            bw = (w.len - 1.2) / n
            for i in range(n):
                glass_bay(h, w, 0.6 + i * bw + 0.25, 0.6 + (i + 1) * bw - 0.25, 0.55, 2.75, glass="ShopCool" if i % 2 == 0 else "GlassDk")
            h.pane("Band", w, 0, w.len, 2.85, 3.45, 0.1)
    # main front: one glazed unit and one coloured fascia per tenant
    n = len(units)
    if main.len > 2.0:
        a0, a1 = 0.45, main.len - 0.45
        bw = (a1 - a0) / n
        for i, (word, board, letters) in enumerate(units):
            a, b = a0 + i * bw, a0 + (i + 1) * bw
            glass_bay(h, main, a + 0.22, b - 0.22, 0.55, 2.65, glass=("ShopCool" if word != "SUBWAY" else "Warm"), d=0.1)
            if word == "SINSay":
                h.pane(board, main, a + 0.1, b - 0.1, 2.72, 3.7, 0.14)
                h.text(main, (a + b) / 2, 2.94, 0.46, word, letters, 0.18, most=b - a - 0.5)
                h.pane(letters, main, a + 0.1, b - 0.1, 2.72, 2.8, 0.17)
            else:
                sign(h, main, (a + b) / 2, 2.78, 0.78, word, board=board, letters=letters, d=0.14, wide=b - a - 0.35)
            if i > 0:
                h.pane("Wall2", main, a - 0.16, a + 0.16, 0.0, top, 0.16)
    # door at the middle of the main front
    sc = main.len / 2
    h.pane("Frame", main, sc - 0.9, sc + 0.9, 0.0, 2.62, 0.2)
    h.pane("Glass", main, sc - 0.76, sc + 0.76, 0.08, 2.5, 0.24)
    h.pane("Frame", main, sc - 0.04, sc + 0.04, 0.08, 2.5, 0.27)
    flat_roof(h, p, top, seed=seed, vents=3, solar=1, green=True, rim=0.65)


def retail_terrace(h, s, c, u, v, a0, a1, b0, b1, tables=3, parasols=2):
    """A small cafe terrace: round tables, chairs and two red parasols in front of the food court."""
    for k in range(tables):
        a = a0 + (a1 - a0) * (k + 0.5) / tables
        x, y = c.x + u.x * a + v.x * b0, c.y + u.y * a + v.y * b0
        h.prism("White", h.ngon(8, 0.42, x, y), 0.72, 0.78)
        h.prism("Dark", h.ngon(5, 0.07, x, y), 0.05, 0.72)
        for da, db in ((0.62, 0), (-0.62, 0), (0, 0.62), (0, -0.62)):
            qx, qy = x + u.x * da + v.x * db, y + u.y * da + v.y * db
            h.prism("WoodPlayDk", h.ngon(4, 0.2, qx, qy), 0.05, 0.45)
    for k in range(parasols):
        a = a0 + (a1 - a0) * (k + 0.5) / parasols
        x, y = c.x + u.x * a + v.x * b0, c.y + u.y * a + v.y * b0
        h.prism("Dark", h.ngon(6, 0.05, x, y), 0.05, 2.4)
        h.cone("FrangoRed", [(x + 1.55 * math.cos(2 * math.pi * i / 8), y + 1.55 * math.sin(2 * math.pi * i / 8), 2.25) for i in range(8)], (x, y, 2.75))


def market_stalls(h, s):
    """Trznica market: a row of three small timber stalls with striped awnings in front of the hall."""
    p = plan(s, least=0.25)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k in range(3):
        a = long * (-0.24 + 0.24 * k)
        b = -wide * 0.5 - 1.4
        x, y = c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b
        h.prism("WoodPlay", h.ngon(4, 0.1, x - 0.8, y), 0.0, 2.1)
        h.prism("WoodPlay", h.ngon(4, 0.1, x + 0.8, y), 0.0, 2.1)
        h.prism("WoodPlayDk", h.ngon(4, 0.1, x - 0.8, y + 1.0), 0.0, 2.1)
        h.prism("WoodPlayDk", h.ngon(4, 0.1, x + 0.8, y + 1.0), 0.0, 2.1)
        h.prism("WoodPlay", [(x - 1.0, y - 0.25), (x + 1.0, y - 0.25), (x + 1.0, y + 1.1), (x - 1.0, y + 1.1)], 0.82, 0.92)
        h.face("Board", [(x - 1.0, y - 0.26, 1.95), (x + 1.0, y - 0.26, 1.95), (x + 1.0, y + 0.1, 2.75), (x - 1.0, y + 0.1, 2.75)], (0, -1, 0.6))
        if k % 2:
            for i in range(3):
                h.face("FrangoRed", [(x - 0.9 + i * 0.6, y - 0.27, 1.96), (x - 0.6 + i * 0.6, y - 0.27, 1.96), (x - 0.5 + i * 0.6, y + 0.11, 2.73), (x - 0.8 + i * 0.6, y + 0.11, 2.73)], (0, -1, 0.6))
        else:
            for i in range(3):
                h.face("SubwayGreen", [(x - 0.9 + i * 0.6, y - 0.27, 1.96), (x - 0.6 + i * 0.6, y - 0.27, 1.96), (x - 0.5 + i * 0.6, y + 0.11, 2.73), (x - 0.8 + i * 0.6, y + 0.11, 2.73)], (0, -1, 0.6))
        # crates of produce
        h.prism("WoodPlayDk", [(x - 0.7, y - 0.2), (x + 0.1, y - 0.2), (x + 0.1, y + 0.2), (x - 0.7, y + 0.2)], 0.92, 1.12)
        h.prism("FlowerY", [(x + 0.15, y - 0.2), (x + 0.75, y - 0.2), (x + 0.75, y + 0.2), (x + 0.15, y + 0.2)], 0.92, 1.08)


def draw_sinsay(h, s):
    retail(h, s, [("SINSay", "SinsayPink", "White"), ("KUKKONIA", "Board", "Green"), ("TRŽNICA", "Dark", "Gold")], wall="Wall", seed=1873)
    market_stalls(h, s)


def draw_pepco(h, s):
    retail(h, s, [("PEPCO", "PepcoBlue", "White"), ("101 DROGERIE", "White", "PepcoRed"), ("TABAK PRESS", "FrangoYellow", "Dark")], wall="Wall", seed=1874)


def draw_frango(h, s):
    units = [("FRANGO", "FrangoRed", "FrangoYellow"), ("BISTRO", "Dark", "White"), ("PIZZA", "SubwayGreen", "White"),
             ("KEBAB", "FrangoRed", "White"), ("TRCH. GASTRO", "FrangoYellow", "Dark")]
    retail(h, s, units, wall="Wall2", seed=1879)
    p = plan(s, least=0.25)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    retail_terrace(h, s, c, u, v, -long * 0.3, long * 0.3, -wide * 0.5 - 2.2, -wide * 0.5 - 0.6, tables=4, parasols=2)


def draw_pharma(h, s):
    p = plan(s, least=0.25)
    top = max(3.7, s["h"] - 0.35)
    h.shell("White", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    for w in outer(h, p):
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.08)
        h.pane("PharmaGreen", w, 0, w.len, 2.75, 3.65, 0.14)
        h.pane("Trim", w, 0, w.len, top - 0.3, top + 0.03, 0.14)
        if w is main:
            continue
        glass_bay(h, w, 0.8, w.len - 0.8, 0.55, 2.62, glass="ShopCool")
    sc = main.len / 2
    glass_bay(h, main, 0.6, sc - 1.1, 0.55, 2.62, glass="ShopCool")
    glass_bay(h, main, sc + 1.1, main.len - 0.6, 0.55, 2.62, glass="ShopCool")
    h.pane("Frame", main, sc - 0.95, sc + 0.95, 0.0, 2.65, 0.2)
    h.pane("GlassBlue", main, sc - 0.8, sc + 0.8, 0.08, 2.5, 0.24)
    h.pane("Frame", main, sc - 0.04, sc + 0.04, 0.08, 2.5, 0.27)
    sign(h, main, sc, 2.9, 0.6, "GREEN PHARMA", board="PharmaGreen", letters="White", d=0.18, wide=min(main.len - 1.0, 5.2))
    # green cross and bike stands with three bikes
    h.pane("White", main, sc - 0.27, main.len * 0 + sc + 0.27 if False else sc + 0.27, 2.96, 3.44, 0.2) if False else None
    h.pane("White", main, sc - 0.27 + 0.0, sc + 0.27, 3.06, 3.18, 0.2) if False else None
    # pharmacy cross sign on a pole beside the door
    xx, yy = main.p(0, 2.55, 1.1)[0], main.p(0, 2.55, 1.1)[1]
    h.prism("PharmaGreen", h.ngon(4, 0.36, xx, yy), 3.35, 4.05)
    h.prism("White", h.ngon(4, 0.2, xx, yy), 3.42, 3.98)
    h.prism("PharmaGreen", h.ngon(4, 0.1, xx, yy), 3.48, 3.92)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k in range(3):
        a = -1.2 + k * 1.2
        bx, by = c.x + u.x * a + v.x * (-wide * 0.5 - 1.0), c.y + u.y * a + v.y * (-wide * 0.5 - 1.0)
        h.prism("Steel", h.ngon(6, 0.04, bx - 0.5, by), 0.0, 0.85)
        h.prism("Steel", h.ngon(6, 0.04, bx + 0.5, by), 0.0, 0.85)
        h.face("Steel", [(bx - 0.56, by - 0.22, 0.66), (bx + 0.56, by - 0.22, 0.66), (bx + 0.56, by - 0.18, 0.72), (bx - 0.56, by - 0.18, 0.72)], (0, 0, 1))
        h.prism("Bike", [(bx - 0.55, by - 0.02), (bx - 0.55, by + 0.02), (bx - 0.2, by + 0.02), (bx - 0.2, by - 0.02)], 0.35, 0.45)
        h.prism("Bike", [(bx + 0.15, by - 0.02), (bx + 0.15, by + 0.02), (bx + 0.52, by + 0.02), (bx + 0.52, by - 0.02)], 0.35, 0.45)
        h.prism("Dark", [(bx - 0.42, by - 0.03), (bx - 0.42, by + 0.03), (bx - 0.36, by + 0.03), (bx - 0.36, by - 0.03)], 0.45, 0.95)
        h.prism("Dark", [(bx + 0.34, by - 0.03), (bx + 0.34, by + 0.03), (bx + 0.40, by + 0.03), (bx + 0.40, by - 0.03)], 0.45, 0.95)
    flat_roof(h, p, top, seed=1875, vents=2, solar=1, green=True, rim=0.6)


def draw_subway(h, s):
    retail(h, s, [("SUBWAY", "SubwayGreen", "SubwayYellow"), ("KAFE HAUS", "Board", "Warm")], wall="Wall", seed=1876)
    p = plan(s, least=0.25)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # two parcel lockers in front of the shops
    for k, mat in enumerate(("LockerOrange", "LockerYellow")):
        a = -long * 0.2 + k * 1.5
        b = -wide * 0.5 - 0.7
        x, y = c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b
        h.prism(mat, h.ngon(4, 0.55, x, y), 0.05, 2.0)
        h.prism("White", h.ngon(4, 0.45, x, y), 2.0, 2.08)
        h.prism("Dark", h.ngon(4, 0.25, x, y), 1.25, 1.68)
        h.prism("White", h.ngon(4, 0.12, x, y), 1.36, 1.58)


def draw_zoo(h, s):
    p = plan(s, least=0.25)
    h.shell("ZooGreen", p, 0, 3.2)
    main = max(outer(h, p), key=lambda q: q.len)
    sc = main.len / 2
    sign(h, main, sc, 2.45, 0.55, "SUPER ZOO", board="ZooGreen", letters="White", d=0.14, wide=min(main.len - 0.4, 2.6))
    h.pane("GlassDk", main, 0.3, main.len - 0.3, 0.55, 2.2, 0.14)
    h.pane("Frame", main, sc - 0.04, sc + 0.04, 0.55, 2.2, 0.18)
    flat_roof(h, p, 3.2, seed=1883, vents=0, rim=0.4)


# --------------------------------------------------------------------------------------------- podium arcades
def podium(h, s, units, seed):
    """One-storey commercial podium under a new tower: glazed arcade bays, coloured fascias with
    the cafes and services of Humenske namestie, awnings, green roof with solar panels."""
    p = plan(s, least=0.3)
    top = max(3.9, s["h"] - 0.42)
    h.shell("Wall", p, 0, top)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.09)
        h.pane("Trim", w, 0, w.len, top - 0.34, top + 0.04, 0.16)
        h.pane("Wall2", w, 0, w.len, 2.82, 3.1, 0.1)
        if w is main:
            continue
        if w.len > 5:
            n = max(1, round((w.len - 1.0) / 4.6))
            bw = (w.len - 1.0) / n
            for i in range(n):
                glass_bay(h, w, 0.5 + i * bw + 0.25, 0.5 + (i + 1) * bw - 0.25, 0.55, 2.72, glass="ShopCool" if (i + seed) % 2 else "Glass")
            h.pane("Wall", w, 0, 0.5, 0, top, 0.1)
            h.pane("Wall", w, w.len - 0.5, w.len, 0, top, 0.1)
    # main front: a row of shop/cafe bays with awnings and names
    n = len(units)
    a0, a1 = 0.5, main.len - 0.5
    bw = (a1 - a0) / n
    for i, (word, board, letters, awn) in enumerate(units):
        a, b = a0 + i * bw, a0 + (i + 1) * bw
        glass_bay(h, main, a + 0.25, b - 0.25, 0.55, 2.68, glass="ShopCool" if i % 2 == 0 else "Warm", d=0.1)
        h.pane(board, main, a + 0.12, b - 0.12, 2.86, 3.6, 0.16)
        h.text(main, (a + b) / 2, 3.0, 0.42, word, letters, 0.2, most=b - a - 0.5)
        if awn:
            h.face(awn, [main.p(a + 0.15, 2.86, 0.14), main.p(b - 0.15, 2.86, 0.14), main.p(b - 0.15, 2.52, 1.35), main.p(a + 0.15, 2.52, 1.35)], (0, 0, 1))
            h.pane(awn, main, a + 0.15, b - 0.15, 2.38, 2.54, 1.35)
        if i > 0:
            h.pane("Trim", main, a - 0.18, a + 0.18, 0.0, top, 0.18)
    # corner door/entrance to the flats above
    sc = main.len / 2
    h.pane("Trim", main, sc - 0.95, sc + 0.95, 0.0, 2.85, 0.24)
    h.pane("GlassBlue", main, sc - 0.8, sc + 0.8, 0.1, 2.7, 0.28)
    h.pane("Frame", main, sc - 0.04, sc + 0.04, 0.1, 2.7, 0.31)
    flat_roof(h, p, top, seed=seed, vents=2, solar=4, green=True, rim=0.6)


def draw_podium_west(h, s):
    podium(h, s, [("AM COFFEE", "Board", "Warm", "FrangoRed"), ("GYNEKACARE", "White", "ClinicBlue", None),
                  ("LOTUS", "SubwayGreen", "White", "SubwayGreen")], 32)


def draw_podium_mid(h, s):
    podium(h, s, [("DR. MARTINko", "White", "ClinicBlue", None), ("UROKLINIKA", "ClinicBlue", "White", None),
                  ("VRABČEK", "Board", "Warm", "FrangoRed")], 1851)


def draw_podium_east(h, s):
    podium(h, s, [("ALEX", "Dark", "Warm", "Dark"), ("KONN COFFEE", "Board", "White", "FrangoRed"),
                  ("FEELHOME", "White", "PepcoBlue", None)], 1863)


# --------------------------------------------------------------------------------------------- showrooms
def draw_france(h, s):
    p = plan(s, least=0.25)
    top = max(5.0, s["h"] - 0.3)
    h.shell("White", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    for w in outer(h, p):
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.45, 0.09)
        h.pane("FranceNavy", w, 0, w.len, top - 1.55, top - 0.9, 0.14)
        h.pane("Trim", w, 0, w.len, top - 0.35, top + 0.03, 0.14)
        h.pane("FranceRed", w, 0, w.len, top - 0.9, top - 0.82, 0.16)
        if w is main:
            continue
        # showroom glazing on the ground floor, office ribbon above
        if w.len > 3.0:
            glass_bay(h, w, 0.5, w.len - 0.5, 0.5, 2.95, glass="ShopCool", d=0.12)
            if top > 4.6 and min(top - 1.7, 4.6) - 3.55 > 0.5:
                glass_bay(h, w, 0.6, w.len - 0.6, 3.55, min(top - 1.7, 4.6), glass="GlassBlue", d=0.1)
    sc = main.len / 2
    h.pane("Frame", main, sc - 1.6, sc + 1.6, 0.0, 3.1, 0.22)
    h.pane("GlassBlue", main, sc - 1.42, sc + 1.42, 0.1, 2.95, 0.26)
    h.pane("Frame", main, sc - 0.05, sc + 0.05, 0.1, 2.95, 0.3)
    h.pane("Frame", main, sc - 1.42, sc + 1.42, 2.02, 2.12, 0.3)
    sign(h, main, sc, top - 1.48, 0.58, "FRANCE-TECH", board="FranceNavy", letters="White", d=0.2, wide=min(main.len - 1.2, 5.4))
    h.pane("Trim", main, 0.0, main.len, 3.25, 3.55, 0.5)
    flat_roof(h, p, top, seed=1869, vents=3, solar=2, rim=0.65)


def draw_bavaria(h, s):
    p = plan(s, least=0.25)
    top = max(13.5, s["h"] - 0.4)
    h.shell("White", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    for w in outer(h, p):
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.45, 0.09)
        h.pane("BavariaNavy", w, 0, w.len, 4.35, 4.95, 0.16)
        h.pane("Trim", w, 0, w.len, top - 0.4, top + 0.04, 0.18)
        # large glazed showroom at ground and first floor with white mullions
        if w is main:
            continue
        for z0, z1, mat in ((0.5, 4.1, "ShopCool" if w.len > 5 else "GlassBlue"), (5.35, 8.3, "Glass"), (9.2, 12.2, "Glass"), (13.0, min(top - 0.8, 14.6), "GlassBlue")):
            if z1 - z0 > 0.7 and z1 < top:
                n = max(1, round(w.len / 3.2))
                bw = (w.len - 0.8) / n
                for i in range(n):
                    glass_bay(h, w, 0.4 + i * bw + 0.18, 0.4 + (i + 1) * bw - 0.18, z0, z1, glass=mat, d=0.12)
                h.pane("Wall2", w, 0, w.len, z1 + 0.1, min(top, z1 + 0.34), 0.1)
        h.pane("BavariaBlue", w, 0.0, 0.35, 0, top, 0.12)
        h.pane("BavariaBlue", w, w.len - 0.35, w.len, 0, top, 0.12)
    # main front: big glazed showroom, blue base band, vertical Bavaria board
    sc = main.len / 2
    h.pane("BavariaNavy", main, 0, main.len, 4.4, 5.0, 0.2)
    for z0, z1, mat in ((0.55, 4.1, "ShopCool"), (5.4, 8.3, "Glass"), (9.2, 12.2, "Glass")):
        glass_bay(h, main, 0.75, main.len - 0.75, z0, z1, glass=mat, d=0.16)
        h.pane("Wall2", main, 0, main.len, z1 + 0.1, z1 + 0.38, 0.12)
    h.pane("BavariaBlue", main, 0, main.len, 12.75, 13.55, 0.22)
    sign(h, main, sc, 12.88, 0.56, "BAVARIA", board="BavariaBlue", letters="White", d=0.26, wide=min(main.len - 1.0, 5.6))
    # tall vertical sign blade on the corner
    xx, yy = main.p(0.55, 0, 0.9)[0], main.p(0.55, 0, 0.9)[1]
    h.prism("BavariaBlue", [(xx - 0.1, yy - 0.1), (xx + 0.1, yy - 0.1), (xx + 0.1, yy + 0.1), (xx - 0.1, yy + 0.1)], 5.2, 14.8)
    h.prism("White", [(xx - 0.16, yy - 0.14), (xx + 0.16, yy - 0.14), (xx + 0.16, yy + 0.14), (xx - 0.16, yy + 0.14)], 13.4, 14.6)
    flat_roof(h, p, top, seed=28, vents=3, solar=2, rim=0.75)


# --------------------------------------------------------------------------------------------- car wash
def draw_best4cars(h, s):
    p = plan(s, least=0.25)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    L, W = long * 0.9, wide * 0.86
    z1 = max(3.6, s["h"] - 0.5)
    # paved bay
    h.prism("Asphalt", [(q.x, q.y) for q in [c - u * L / 2 - v * W / 2, c + u * L / 2 - v * W / 2, c + u * L / 2 + v * W / 2, c - u * L / 2 + v * W / 2]], 0.02, 0.12)
    # low canopy on steel posts, red edge and BEST4CARS board
    h.prism("Asphalt", [], 0, 0) if False else None
    for su in (-1, 1):
        for sv in (-1, 0, 1):
            q = c + u * (su * (L / 2 - 0.8)) + v * (sv * (W / 2 - 0.7))
            h.prism("Steel", h.ngon(6, 0.16, q.x, q.y), 0.12, z1 - 0.45)
    h.prism("White", [(c.x + u.x * (a) + v.x * (b), c.y + u.y * a + v.y * b) for a, b in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))], z1 - 0.4, z1, )
    h.prism("BestRed", [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ((-L / 2 - 0.15, -W / 2 - 0.15), (L / 2 + 0.15, -W / 2 - 0.15), (L / 2 + 0.15, -W / 2 + 0.5), (-L / 2 - 0.15, -W / 2 + 0.5))], z1 - 0.42, z1 + 0.4)
    # front wall for the sign: a wall along u at the -v side
    x0, y0 = c.x - u.x * L / 2 - v.x * (W / 2 + 0.1), c.y - u.y * L / 2 - v.y * (W / 2 + 0.1)
    x1, y1 = c.x + u.x * L / 2 - v.x * (W / 2 + 0.1), c.y + u.y * L / 2 - v.y * (W / 2 + 0.1)
    w = h.wall((x0, y0), (x1, y1))
    if w.n.y > 0:  # make sure the face looks outward from the plot
        w = h.wall((x1, y1), (x0, y0))
    sign(h, w, w.len / 2, z1 - 0.3, 0.62, "BEST4CARS", board="BestRed", letters="White", d=0.2, wide=min(w.len - 0.8, 4.8))
    # wash equipment: two gantry arches with brushes, a water tank and a vacuum
    for su in (-0.22, 0.22):
        q = c + u * (su * L)
        for sv in (-0.55, 0.55):
            q2 = c + u * (su * L) + v * (sv * W)
            h.prism("ClimbBlue", h.ngon(6, 0.1, q2.x, q2.y), 0.12, 2.8)
        h.prism("ClimbBlue", [(q.x - u.x * 0.08 + v.x * 0.55 * W, q.y - u.y * 0.08 + v.y * 0.55 * W), (q.x + u.x * 0.08 + v.x * 0.55 * W, q.y + u.y * 0.08 + v.y * 0.55 * W),
                              (q.x + u.x * 0.08 - v.x * 0.55 * W, q.y + u.y * 0.08 - v.y * 0.55 * W), (q.x - u.x * 0.08 - v.x * 0.55 * W, q.y - u.y * 0.08 - v.y * 0.55 * W)], 2.65, 2.95)
        for sv in (-0.3, 0.3):
            q2 = c + u * (su * L) + v * (sv * W)
            h.prism("PepcoBlue", h.ngon(10, 0.32, q2.x, q2.y), 0.7, 2.1)
    qt = c - u * (L * 0.38) + v * (W * 0.3)
    h.prism("White", h.ngon(12, 0.55, qt.x, qt.y), 0.12, 2.1)
    h.prism("PepcoBlue", h.ngon(12, 0.56, qt.x, qt.y), 1.95, 2.15)


# --------------------------------------------------------------------------------------------- parking house
def draw_parking(h, s):
    p = plan(s, least=0.3)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    top = max(7.6, s["h"] - 0.35)
    levels = (0.0, 2.7, 5.4)
    # ground slab
    h.prism("Asphalt", [(q.x, q.y) for q in [c - u * long / 2 - v * wide / 2, c + u * long / 2 - v * wide / 2, c + u * long / 2 + v * wide / 2, c - u * long / 2 + v * wide / 2]], 0.02, 0.12)
    # deck slabs on three levels with an open concrete frame, spandrel bands and steel rails
    for li, z in enumerate(levels):
        zt = z + 0.32 if li else 0.42
        h.prism("Concrete", [(q.x, q.y) for q in [c - u * long / 2 - v * wide / 2, c + u * long / 2 - v * wide / 2, c + u * long / 2 + v * wide / 2, c - u * long / 2 + v * wide / 2]], zt - 0.3, zt)
        # perimeter columns
        nc = max(4, round(long / 8.0))
        for k in range(nc + 1):
            a = -long / 2 + long * k / nc
            for sv in (-1, 1):
                q = c + u * a + v * (sv * (wide / 2 - 0.3))
                h.prism("Concrete", h.ngon(4, 0.32, q.x, q.y, math.pi / 4), z, z + (2.7 if li < 2 else 1.3))
        # spandrel band + rail
        for sv in (-1, 1):
            h.prism("Concrete", [(c.x + u.x * (-long / 2) + v.x * (sv * (wide / 2)) - v.x * 0.12, c.y + u.y * (-long / 2) + v.y * (sv * (wide / 2)) - v.y * 0.12),
                                 (c.x + u.x * (long / 2) + v.x * (sv * (wide / 2)) - v.x * 0.12, c.y + u.y * (long / 2) + v.y * (sv * (wide / 2)) - v.y * 0.12),
                                 (c.x + u.x * (long / 2) + v.x * (sv * (wide / 2)) + v.x * 0.12, c.y + u.y * (long / 2) + v.y * (sv * (wide / 2)) + v.y * 0.12),
                                 (c.x + u.x * (-long / 2) + v.x * (sv * (wide / 2)) + v.x * 0.12, c.y + u.y * (-long / 2) + v.y * (sv * (wide / 2)) + v.y * 0.12)], zt + 0.95, zt + 1.4)
            h.prism("Steel", [(c.x + u.x * (-long / 2) + v.x * (sv * (wide / 2)), c.y + u.y * (-long / 2) + v.y * (sv * (wide / 2))),
                               (c.x + u.x * (long / 2) + v.x * (sv * (wide / 2)), c.y + u.y * (long / 2) + v.y * (sv * (wide / 2)))], 0, 0) if False else None
    # stair and lift core with glazing at the east end
    qc = c + u * (long * 0.36)
    h.prism("Wall", [(qc.x + u.x * a + v.x * b, qc.y + u.y * a + v.y * b) for a, b in ((-3.2, -4.2), (3.2, -4.2), (3.2, 4.2), (-3.2, 4.2))], 0.1, top)
    h.prism("Trim", [(qc.x + u.x * a + v.x * b, qc.y + u.y * a + v.y * b) for a, b in ((-3.45, -4.45), (3.45, -4.45), (3.45, 4.45), (-3.45, 4.45))], top, top + 0.35)
    for sv in (-1, 1):
        w = h.wall((qc.x - v.x * sv * 4.2 - u.x * 2.2, qc.y - v.y * sv * 4.2 - u.y * 2.2), (qc.x - v.x * sv * 4.2 + u.x * 2.2, qc.y - v.y * sv * 4.2 + u.y * 2.2))
        if w.n.dot(Vector((v.x * sv, v.y * sv))) < 0:
            w = h.wall((qc.x - v.x * sv * 4.2 + u.x * 2.2, qc.y - v.y * sv * 4.2 + u.y * 2.2), (qc.x - v.x * sv * 4.2 - u.x * 2.2, qc.y - v.y * sv * 4.2 - u.y * 2.2))
        for f, zz in enumerate((0.5, 3.2, 5.9)):
            glass_bay(h, w, 0.7, w.len - 0.7, zz, zz + 1.9, glass="GlassBlue", d=0.15)
    # green roof with solar panels and a giant P sign
    inner = p.buffer(-1.8)
    if not inner.is_empty and inner.geom_type == "Polygon":
        h.lid("RoofGreen", inner, top + 0.04)
        h.lid("RoofGreen2", inner.buffer(-4.0), top + 0.08)
    h.ring("Trim", [tuple(q) for q in list(p.exterior.coords)[:-1]], 0, 0.35, top - 0.1, top + 0.55)
    plant(h, p, top + 0.08, 1867, vents=2, lights=0, solar=6)
    # P totem at the entrance and a barrier gate
    q0 = c - u * (long * 0.44) - v * (wide * 0.42)
    h.prism("P", h.ngon(4, 0.75, q0.x, q0.y, math.pi / 4), 0.05, 3.2)
    h.prism("White", h.ngon(4, 0.14, q0.x, q0.y, math.pi / 4), 0.05, 0.8)
    wsign = h.wall((q0.x, q0.y - 0.3), (q0.x, q0.y + 0.3))
    if wsign.n.y > 0:
        wsign = h.wall((q0.x, q0.y + 0.3), (q0.x, q0.y - 0.3))
    h.text(wsign, 0.3, 1.5, 0.72, "P", "White", 0.08, most=0.5)
    qg = c - u * (long * 0.36) - v * (wide * 0.2)
    h.prism("Steel", h.ngon(6, 0.1, qg.x, qg.y), 0.05, 1.05)
    h.prism("BestRed", [(qg.x - 0.06, qg.y - 0.06), (qg.x + 2.8, qg.y - 0.06), (qg.x + 2.8, qg.y + 0.06), (qg.x - 0.06, qg.y + 0.06)], 0.92, 1.02)
    # two cars on the decks (simple boxes)
    for (aa, bb, zz, mat) in ((-long * 0.2, -wide * 0.28, 0.42, "Blue"), (long * 0.08, wide * 0.28, 3.12, "White"), (-long * 0.1, wide * 0.27, 5.82, "Red")):
        q = c + u * aa + v * bb
        h.prism(mat, [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-2.1, -0.85), (2.1, -0.85), (2.1, 0.85), (-2.1, 0.85))], zz + 0.12, zz + 0.72)
        h.prism("GlassDk", [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-1.0, -0.72), (0.8, -0.72), (0.8, 0.72), (-1.0, 0.72))], zz + 0.72, zz + 1.12)


# --------------------------------------------------------------------------------------------- clinic
def draw_clinic(h, s):
    p = plan(s, least=0.3)
    top = max(7.0, s["h"] - 0.3)
    h.shell("White", p, 0, top)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.7, 0.09)
        h.pane("ClinicBlue", w, 0, w.len, 3.35, 3.85, 0.16)
        h.pane("ClinicGreen", w, 0, w.len, 3.85, 4.05, 0.18)
        h.pane("Trim", w, 0, w.len, top - 0.38, top + 0.03, 0.16)
        # ribbon windows on two floors
        for z0, z1, mat in ((1.15, 2.85, "ShopCool" if w is main else "Glass"), (4.55, 6.05, "Glass")):
            if z1 > top - 0.7:
                z1 = top - 0.75
            if z1 - z0 < 0.6:
                continue
            n = max(1, round((w.len - 1.2) / 3.4))
            bw = (w.len - 1.2) / n
            for i in range(n):
                glass_bay(h, w, 0.6 + i * bw + 0.16, 0.6 + (i + 1) * bw - 0.16, z0, z1, glass=mat, d=0.1)
    # main entrance: glazed porch under a canopy with the clinic's name
    sc = main.len / 2
    h.pane("Frame", main, sc - 2.3, sc + 2.3, 0.0, 3.05, 0.18)
    h.pane("GlassBlue", main, sc - 2.1, sc + 2.1, 0.12, 2.9, 0.22)
    for dx in (-1.6, -0.8, 0.8, 1.6):
        h.pane("Frame", main, sc + dx - 0.05, sc + dx + 0.05, 0.12, 2.9, 0.26)
    h.pane("GlassDk", main, sc - 0.7, sc + 0.7, 0.12, 2.35, 0.27)
    main.slab("Trim", [(sc - 3.0, 3.05), (sc + 3.0, 3.05), (sc + 3.0, 3.32), (sc - 3.0, 3.32)], 0.1, 2.0)
    main.slab("ClinicBlue", [(sc - 3.0, 2.96), (sc + 3.0, 2.96), (sc + 3.0, 3.05), (sc - 3.0, 3.05)], 0.1, 2.02)
    sign(h, main, sc, 3.42, 0.56, "HALA DENNEJ KONTROLY A OŠETRENIA", board="ClinicBlue", letters="White", d=0.2, wide=min(main.len - 2.0, 9.4))
    # red medical cross on the wall beside the door
    xx = sc - 3.1
    h.pane("White", main, xx - 0.05, xx + 0.8, 1.55, 2.75, 0.2)
    h.pane("PepcoRed", main, xx + 0.12, xx + 0.63, 1.7, 2.6, 0.24)
    h.pane("PepcoRed", main, xx - 0.06, xx + 0.8, 1.95, 2.36, 0.24)
    h.pane("White", main, xx + 0.25, xx + 0.5, 1.85, 2.45, 0.27)
    h.pane("White", main, xx + 0.1, xx + 0.65, 2.03, 2.28, 0.27)
    # canopy posts and low ambulance bay
    for dx in (-2.85, 2.85):
        h.pane("Steel", main, sc + dx - 0.07, sc + dx + 0.07, 0.0, 3.05, 1.9)
    flat_roof(h, p, top, seed=1015, vents=5, solar=6, green=True, rim=0.75)


# --------------------------------------------------------------------------------------------- construction site
def draw_construction(h, s):
    """The plot on Jana Lajciaka that OSM marks as a building under construction (the cadastre
    gives 53.9 m, but nothing is built yet). A fenced site with a concrete frame at ground-floor
    height, hoarding, site cabins, stored pallets and a yellow tower crane."""
    p = plan(s, least=0.3)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    top = 4.2
    h.prism("Gravel", [(q[0], q[1]) for q in list(p.exterior.coords)[:-1]], 0.02, 0.16)
    # hoarding fence round the plot with blue panels and white rails
    outer_pts = list(p.exterior.coords)[:-1]
    for i in range(len(outer_pts)):
        a = Vector(outer_pts[i])
        b = Vector(outer_pts[(i + 1) % len(outer_pts)])
        if (b - a).length < 2.2:
            continue
        w = h.wall((a.x + (b.x - a.x) * 0.01, a.y + (b.y - a.y) * 0.01), (b.x - (b.x - a.x) * 0.01, b.y - (b.y - a.y) * 0.01))
        h.pane("HoardingLt", w, 0, w.len, 0.25, 2.15, 0.07)
        h.pane("Hoarding", w, 0, w.len, 0.95, 1.45, 0.1)
        h.pane("HoardingLt", w, 0, w.len, 2.1, 2.3, 0.1)
        n = max(1, round(w.len / 2.5))
        for k in range(n + 1):
            s_ = min(w.len, max(0, w.len * k / n))
            h.pane("Steel", w, max(0, s_ - 0.06), min(w.len, s_ + 0.06), 0.0, 2.3, 0.13)
    # partly built concrete frame: columns, first-floor slab, block walls and scaffolding
    fl, fw = long * 0.62, wide * 0.55
    for su in (-1, 0, 1):
        for sv in (-1, 0, 1):
            q = c + u * (su * fl * 0.5) + v * (sv * fw * 0.5)
            h.prism("Concrete", h.ngon(4, 0.26, q.x, q.y, math.pi / 4), 0.16, top + 0.3)
    h.prism("Concrete", [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ((-fl / 2 - 0.3, -fw / 2 - 0.3), (fl / 2 + 0.3, -fw / 2 - 0.3), (fl / 2 + 0.3, fw / 2 + 0.3), (-fl / 2 - 0.3, fw / 2 + 0.3))], top + 0.3, top + 0.62)
    # a few blockwork panels and window openings started on the slab
    q0 = c - u * (fl * 0.3) - v * (fw * 0.2)
    h.prism("Wall2", [(q0.x + u.x * a + v.x * b, q0.y + u.y * a + v.y * b) for a, b in ((-0.2, -2.0), (0.2, -2.0), (0.2, 2.0), (-0.2, 2.0))], top + 0.62, top + 2.5)
    q1 = c - u * (fl * 0.3) + v * (fw * 0.2)
    h.prism("Wall2", [(q1.x + u.x * a + v.x * b, q1.y + u.y * a + v.y * b) for a, b in ((-0.2, -1.6), (0.2, -1.6), (0.2, 1.6), (-0.2, 1.6))], top + 0.62, top + 2.1)
    # scaffolding along the front of the frame
    for k in range(4):
        a = -fl * 0.45 + fl * 0.3 * k
        q = c + u * a - v * (fw * 0.5 + 0.7)
        h.prism("Steel", h.ngon(4, 0.06, q.x, q.y), 0.16, top + 2.6)
        for zz in (1.4, 2.9, top + 2.3):
            h.prism("Steel", [(q.x - 0.03, q.y - 0.03), (q.x + 0.03, q.y - 0.03), (q.x + 0.03, q.y + 0.03), (q.x - 0.03, q.y + 0.03)], zz - 0.05, zz + 0.05) if False else None
    for zz in (1.5, 3.0, top + 2.2):
        h.prism("Steel", [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ((-fl * 0.5, -fw * 0.5 - 0.7), (fl * 0.5, -fw * 0.5 - 0.7), (fl * 0.5, -fw * 0.5 - 0.62), (-fl * 0.5, -fw * 0.5 - 0.62))], zz - 0.05, zz + 0.05)
    # yellow tower crane beside the frame
    qc = c + u * (fl * 0.62) + v * (fw * 0.1)
    h.prism("CraneYellow", h.ngon(4, 1.0, qc.x, qc.y, math.pi / 4), 0.16, 0.9)
    h.prism("CraneYellow", h.ngon(4, 0.55, qc.x, qc.y, math.pi / 4), 0.9, 24.0)
    h.prism("CraneYellow", [(qc.x + u.x * a + v.x * b, qc.y + u.y * a + v.y * b) for a, b in ((-14.0, -0.45), (4.0, -0.45), (4.0, 0.45), (-14.0, 0.45))], 23.6, 24.5)
    h.prism("ConcreteDk", [(qc.x + u.x * a + v.x * b, qc.y + u.y * a + v.y * b) for a, b in ((4.0, -0.6), (7.5, -0.5), (7.5, 0.5), (4.0, 0.6))], 23.5, 25.6)
    h.prism("Concrete", [(qc.x + u.x * a + v.x * b, qc.y + u.y * a + v.y * b) for a, b in ((-6.5, -0.35), (-6.0, -0.35), (-6.0, 0.35), (-6.5, 0.35))], 21.6, 23.6)
    h.prism("Dark", [(qc.x + u.x * a + v.x * b, qc.y + u.y * a + v.y * b) for a, b in ((3.6, -0.45), (4.6, -0.45), (4.6, 0.45), (3.6, 0.45))], 23.1, 23.6)
    # site cabins, pallets and a skip near the gate
    qcab = c - u * (fl * 0.5) - v * (fw * 0.6)
    for k in range(2):
        q = c + u * (-fl * 0.25 + k * 3.4) + v * (-fw * 0.62)
        h.prism("White" if k % 2 == 0 else "ClinicBlue", [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-1.5, -1.1), (1.5, -1.1), (1.5, 1.1), (-1.5, 1.1))], 0.16, 2.55)
        h.prism("Trim", [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-1.6, -1.2), (1.6, -1.2), (1.6, 1.2), (-1.6, 1.2))], 2.55, 2.68)
        w = h.wall((q.x - u.x * 1.5 - v.x * 1.11, q.y - u.y * 1.5 - v.y * 1.11), (q.x + u.x * 1.5 - v.x * 1.11, q.y + u.y * 1.5 - v.y * 1.11))
        if w.n.dot(Vector((-v.x, -v.y))) < 0:
            w = h.wall((q.x + u.x * 1.5 - v.x * 1.11, q.y + u.y * 1.5 - v.y * 1.11), (q.x - u.x * 1.5 - v.x * 1.11, q.y - u.y * 1.5 - v.y * 1.11))
        h.pane("Glass", w, w.len / 2 - 0.6, w.len / 2 + 0.6, 1.25, 2.0, 0.03)
        h.pane("Dark", w, 0.5, 1.2, 0.16, 2.05, 0.03)
    for k in range(4):
        q = c + u * (-fl * 0.42 + k * 1.3) + v * (fw * 0.25)
        h.prism("WoodPlay" if k % 2 else "White", [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-0.55, -0.45), (0.55, -0.45), (0.55, 0.45), (-0.55, 0.45))], 0.16, 0.16 + 0.5 + 0.12 * (k % 2))
    qs = c + u * (fl * 0.2) + v * (-fw * 0.62)
    h.prism("BestYellow", [(qs.x + u.x * a + v.x * b, qs.y + u.y * a + v.y * b) for a, b in ((-1.8, -0.8), (1.8, -0.8), (1.8, 0.8), (-1.8, 0.8))], 0.16, 1.25)


# --------------------------------------------------------------------------------------------- services & kiosks
def draw_service1(h, s, name=""):
    p = plan(s, least=0.2)
    top = max(2.9, s["h"] - 0.35)
    h.shell("Wall2", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    for w in outer(h, p):
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.07)
        h.pane("Seam", w, 0, w.len, top - 0.28, top + 0.02, 0.12)
        kk = max(1, round(w.len / 2.6))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("Seam", w, ss - 0.03, ss + 0.03, 0.35, top - 0.3, 0.05)
        if w is main:
            continue
        if w.len > 3.0:
            h.pane("Dark", w, 0.8, min(w.len - 0.6, w.len / 2), 0.05, 2.25, 0.1)
            h.pane("Seam", w, 0.7, min(w.len - 0.5, w.len / 2 + 0.1), 2.25, 2.42, 0.12)
            if w.len > 6:
                h.pane("Dark", w, w.len * 0.6, w.len - 0.9, 0.05, 2.25, 0.1)
        else:
            h.pane("Frame", w, 0.35, w.len - 0.35, 0.9, 2.1, 0.1)
            h.pane("GlassDk", w, 0.42, w.len - 0.42, 0.97, 2.03, 0.13)
    sc = main.len / 2
    h.pane("Dark", main, sc - 0.75, sc + 0.75, 0.03, 2.2, 0.12)
    h.pane("Seam", main, sc - 0.85, sc + 0.85, 2.2, 2.38, 0.14)
    if name:
        sign(h, main, sc, top - 0.72, 0.34, name, board="Board", letters="Dark", d=0.15, wide=min(main.len - 0.5, len(name) * 0.5 + 0.6))
    flat_roof(h, p, top, seed=s["id"], vents=1, rim=0.45)


def draw_kiosk(h, s, name=""):
    p = plan(s, least=0.15)
    top = max(2.7, s["h"] - 0.35)
    h.shell("Wall2", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    for w in outer(h, p):
        if w.len < 0.7:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.28, 0.06)
        h.pane("Trim", w, 0, w.len, top - 0.26, top + 0.03, 0.14)
        if w is main:
            continue
    sc = main.len / 2
    h.pane("Frame", main, 0.25, main.len - 0.25, 0.32, 2.05, 0.09)
    h.pane("GlassDk", main, 0.32, main.len - 0.32, 0.38, 1.98, 0.12)
    if main.len > 2.6:
        h.pane("Frame", main, sc - 0.04, sc + 0.04, 0.38, 1.98, 0.15)
    if name:
        h.pane("Board", main, 0.1, main.len - 0.1, 2.1, top - 0.35, 0.15)
        h.text(main, sc, 2.16, 0.26, name, "Dark", 0.19, most=main.len - 0.35)
    elif main.len > 1.6:
        h.pane("Seam", main, 0.2, main.len - 0.2, 2.1, top - 0.4, 0.1)
    flat_roof(h, p, top, seed=s["id"], vents=0, rim=0.35)


# --------------------------------------------------------------------------------------------- park objects
def local(p):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    return c, u, v, long, wide


def lbox(h, mat, c, u, v, a0, a1, b0, b1, z0, z1):
    pts = [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    h.prism(mat, pts, z0, z1)


def lcyl(h, mat, c, u, v, a, b, r, z0, z1, n=10, r1=None):
    x, y = c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b
    if r1 is None:
        h.prism(mat, h.ngon(n, r, x, y), z0, z1)
    else:
        lo = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        hi = [(x + r1 * math.cos(2 * math.pi * i / n), y + r1 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        h.loft(mat, [(px, py, z0) for px, py in lo], [(px, py, z1) for px, py in hi])


def ltree(h, c, u, v, a, b, z=0.05, sc=1.0, leaf="Tree"):
    x, y = c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b
    h.prism("Trunk", h.ngon(6, 0.16 * sc, x, y), z, z + 2.4 * sc)
    h.prism(leaf, h.ngon(7, 1.35 * sc, x, y), z + 2.2 * sc, z + 4.3 * sc)
    h.prism("TreeLt" if leaf == "Tree" else leaf, h.ngon(7, 0.95 * sc, x + 0.25 * sc, y), z + 4.3 * sc, z + 5.4 * sc)
    h.prism("Trunk", h.ngon(6, 0.16 * sc, x + 0.1, y - 0.1), z, z + 0.3 * sc) if False else None


def lbench(h, c, u, v, a, b, z=0.05, along="u", mat="WoodPlay", frame="Dark"):
    if along == "u":
        lbox(h, mat, c, u, v, a - 0.9, a + 0.9, b - 0.24, b + 0.24, z + 0.42, z + 0.5)
        lbox(h, mat, c, u, v, a - 0.9, a + 0.9, b + 0.18, b + 0.26, z + 0.5, z + 0.92)
        for aa in (a - 0.72, a + 0.72):
            lbox(h, frame, c, u, v, aa - 0.06, aa + 0.06, b - 0.22, b + 0.22, z, z + 0.42)
    else:
        lbox(h, mat, c, u, v, a - 0.24, a + 0.24, b - 0.9, b + 0.9, z + 0.42, z + 0.5)
        lbox(h, mat, c, u, v, a + 0.18, a + 0.26, b - 0.9, b + 0.9, z + 0.5, z + 0.92)
        for bb in (b - 0.72, b + 0.72):
            lbox(h, frame, c, u, v, a - 0.22, a + 0.22, bb - 0.06, bb + 0.06, z, z + 0.42)


def lbin(h, c, u, v, a, b, z=0.05):
    lcyl(h, "Dark", c, u, v, a, b, 0.26, z, z + 0.85, n=8)
    lcyl(h, "Steel", c, u, v, a, b, 0.3, z + 0.85, z + 0.95, n=8)


def llamp(h, c, u, v, a, b, z=0.05, high=4.2):
    lbox(h, "Dark", c, u, v, a - 0.07, a + 0.07, b - 0.07, b + 0.07, z, z + high)
    lbox(h, "Dark", c, u, v, a - 0.06, a + 0.7, b - 0.06, b + 0.06, z + high - 0.08, z + high + 0.02)
    lbox(h, "Lamp", c, u, v, a + 0.35, a + 0.82, b - 0.14, b + 0.14, z + high - 0.16, z + high - 0.04)


def info_board(h, c, u, v, a, b, text, z=0.05, board="Hoarding", letters="White"):
    lbox(h, "Dark", c, u, v, a - 0.06, a + 0.06, b - 0.06, b + 0.06, z, z + 1.9)
    lbox(h, "Dark", c, u, v, a - 0.9, a + 0.9, b - 0.05, b + 0.05, z + 1.55, z + 2.5)
    w = h.wall((c.x + u.x * (a + 0.86) + v.x * b, c.y + u.y * (a + 0.86) + v.y * b), (c.x + u.x * (a - 0.86) + v.x * b, c.y + u.y * (a - 0.86) + v.y * b))
    h.pane(board, w, 0.08, w.len - 0.08, z + 1.62, z + 2.43, 0.06)
    h.text(w, w.len / 2, z + 1.66, 0.34, text, letters, 0.1, most=w.len - 0.3)


def rand_off(x):
    return x


def slide(h, c, u, v, a0, b0, z0, a1, b1, mat="SlideYellow"):
    """A straight playground slide as a sloped sheet with side rails."""
    p0 = c + u * a0 + v * b0
    p1 = c + u * a1 + v * b1
    def q(a, b, z):
        q_ = c + u * a + v * b
        return (q_.x, q_.y, z)
    w = 0.36
    h.face(mat, [q(a0, b0 - w, z0), q(a1, b1 - w, 0.12), q(a1, b1 + w, 0.12), q(a0, b0 + w, z0)], (0.3, 0, 1))
    for sgn in (-1, 1):
        h.face("ClimbBlue", [q(a0, b0 + sgn * w, z0), q(a1, b1 + sgn * w, 0.12), q(a1, b1 + sgn * w, 0.3), q(a0, b0 + sgn * w, z0 + 0.18)], (0, sgn, 0.3))


def play_tower(h, c, u, v, a, b, z=0.12, high=2.1, roof="RoofRed"):
    for da in (-0.85, 0.85):
        for db in (-0.85, 0.85):
            lbox(h, "WoodPlayDk", c, u, v, a + da - 0.09, a + da + 0.09, b + db - 0.09, b + db + 0.09, z, z + high)
    lbox(h, "WoodPlay", c, u, v, a - 0.92, a + 0.92, b - 0.92, b + 0.92, z + high - 0.18, z + high - 0.02)
    # low walls and arched openings, roof pyramid
    for (a0, a1, b0, b1) in ((a - 0.9, a + 0.9, b - 0.9, b - 0.82), (a - 0.9, a + 0.9, b + 0.82, b + 0.9)):
        lbox(h, "WoodPlay", c, u, v, a0, a1, b0, b1, z + high - 0.02, z + high + 0.7)
    for (a0, a1, b0, b1) in ((a - 0.9, a - 0.82, b - 0.9, b + 0.9), (a + 0.82, a + 0.9, b - 0.9, b + 0.9)):
        lbox(h, "WoodPlay", c, u, v, a0, a1, b0, b1, z + high - 0.02, z + high + 0.7)
    x, y = c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b
    h.cone(roof, [(x + 1.2 * math.cos(2 * math.pi * i / 4 + math.pi / 4), y + 1.2 * math.sin(2 * math.pi * i / 4 + math.pi / 4), z + high + 0.75) for i in range(4)], (x, y, z + high + 1.75))
    # ladder on one side
    for db in (-0.32, 0.32):
        lbox(h, "Steel", c, u, v, a - 0.98, a - 0.93, b + db - 0.04, b + db + 0.04, z, z + high)
    for k in range(4):
        lbox(h, "Steel", c, u, v, a - 0.97, a - 0.94, b - 0.32, b + 0.32, z + 0.4 + k * 0.4, z + 0.45 + k * 0.4)


def swings(h, c, u, v, a, b, z=0.12, frame="Steel"):
    for sgn in (-1, 1):
        for db in (-1.7, 1.7):
            lbox(h, frame, c, u, v, a + sgn * 0.22 - 0.06, a + sgn * 0.22 + 0.06, b + db - 0.06, b + db + 0.06, z, z + 2.3)
        # A-frame legs
    lbox(h, frame, c, u, v, a - 0.07, a + 0.07, b - 1.85, b + 1.85, z + 2.25, z + 2.4)
    for db in (-0.75, 0.75):
        for da in (-0.28, 0.28):
            lbox(h, frame, c, u, v, a + da - 0.03, a + da + 0.03, b + db - 0.04, b + db + 0.04, z + 0.55, z + 2.25)
        lbox(h, "Dark" if db < 0 else "FrangoRed", c, u, v, a - 0.3, a + 0.3, b + db - 0.16, b + db + 0.16, z + 0.45, z + 0.52)
        lbox(h, "Dark" if db < 0 else "FrangoRed", c, u, v, a - 0.3, a + 0.3, b + db + 0.12, b + db + 0.18, z + 0.52, z + 0.95)


def spring_rider(h, c, u, v, a, b, z=0.12, mat="FrangoYellow"):
    lcyl(h, "Steel", c, u, v, a, b, 0.12, z, z + 0.55, n=6)
    lbox(h, mat, c, u, v, a - 0.45, a + 0.45, b - 0.18, b + 0.18, z + 0.5, z + 0.72)
    lcyl(h, "Dark", c, u, v, a + 0.5, b, 0.14, z + 0.56, z + 0.95, n=6)


def draw_play_small(h, s):
    p = plan(s, least=0.2)
    c, u, v, long, wide = local(p)
    L, W = min(long, 22), min(wide, 13)
    lbox(h, "Rubber", c, u, v, -L * 0.42, L * 0.42, -W * 0.4, W * 0.4, 0.02, 0.1)
    play_tower(h, c, u, v, -L * 0.2, 0.0)
    slide(h, c, u, v, -L * 0.2 + 0.9, 0.0, 1.45, -L * 0.2 + 3.4, 0.0)
    swings(h, c, u, v, L * 0.2, 0.0)
    spring_rider(h, c, u, v, -L * 0.02, W * 0.26, mat="FrangoRed")
    lbench(h, c, u, v, L * 0.3, -W * 0.34)
    lbin(h, c, u, v, -L * 0.36, -W * 0.34)
    ltree(h, c, u, v, L * 0.4, W * 0.32, 0.02, 0.8)
    ltree(h, c, u, v, -L * 0.4, W * 0.3, 0.02, 0.75)


def draw_play_water(h, s):
    p = plan(s, least=0.2)
    c, u, v, long, wide = local(p)
    L, W = min(long, 30), min(wide, 18)
    lbox(h, "RubberBlue", c, u, v, -L * 0.42, L * 0.42, -W * 0.38, W * 0.38, 0.02, 0.1)
    play_tower(h, c, u, v, -L * 0.2, 0.15, high=2.2, roof="ClimbBlue")
    slide(h, c, u, v, -L * 0.2 + 0.9, 0.15, 1.55, -L * 0.2 + 3.5, 0.15, mat="FrangoYellow")
    swings(h, c, u, v, L * 0.16, -W * 0.1)
    spring_rider(h, c, u, v, -L * 0.02, W * 0.26, mat="FrangoYellow")
    spring_rider(h, c, u, v, L * 0.04, W * 0.28, mat="ClimbBlue")
    # drinking water fountain: steel pillar, basin and a small water jet
    fa, fb = L * 0.36, -W * 0.24
    lbox(h, "Steel", c, u, v, fa - 0.28, fa + 0.28, fb - 0.28, fb + 0.28, 0.1, 0.95)
    lcyl(h, "Concrete", c, u, v, fa, fb, 0.5, 0.1, 0.32, n=10)
    lcyl(h, "Water", c, u, v, fa, fb, 0.4, 0.32, 0.36, n=10)
    lcyl(h, "WaterLt", c, u, v, fa, fb, 0.05, 0.36, 0.72, n=6)
    lcyl(h, "Steel", c, u, v, fa, fb, 0.09, 0.95, 1.02, n=6)
    lbench(h, c, u, v, L * 0.26, W * 0.3, z=0.1)
    lbin(h, c, u, v, L * 0.1, W * 0.32, z=0.1)
    ltree(h, c, u, v, -L * 0.4, -W * 0.3, 0.02, 0.9)
    ltree(h, c, u, v, -L * 0.32, W * 0.32, 0.02, 0.8)
    ltree(h, c, u, v, L * 0.42, W * 0.08, 0.02, 0.85)


def draw_play_vdi(h, s):
    p = plan(s, least=0.2)
    c, u, v, long, wide = local(p)
    L, W = min(long, 40), min(wide, 22)
    lbox(h, "Sand", c, u, v, -L * 0.38, L * 0.38, -W * 0.34, W * 0.34, 0.02, 0.1)
    lbox(h, "RubberRed", c, u, v, L * 0.08, L * 0.4, -W * 0.3, W * 0.3, 0.02, 0.1)
    play_tower(h, c, u, v, -L * 0.22, 0.2, high=2.3, roof="RoofRed")
    slide(h, c, u, v, -L * 0.22 + 0.9, 0.2, 1.55, -L * 0.22 + 3.6, 0.2)
    swings(h, c, u, v, L * 0.2, -W * 0.12)
    # climbing dome
    da, db = L * 0.2, W * 0.18
    for i in range(3):
        for j in range(3):
            aa, bb = da - 0.6 + i * 0.6, db - 0.6 + j * 0.6
            lbox(h, "Steel", c, u, v, aa - 0.035, aa + 0.035, bb - 0.035, bb + 0.035, 0.1, 1.35 + 0.25 * (1 - abs(i - 1) - abs(j - 1)))
    for hz in (0.55, 1.0, 1.35):
        lbox(h, "Steel", c, u, v, da - 0.65, da + 0.65, db - 0.65, db - 0.59, hz, hz + 0.05)
        lbox(h, "Steel", c, u, v, da - 0.65, da + 0.65, db + 0.59, db + 0.65, hz, hz + 0.05)
    spring_rider(h, c, u, v, -L * 0.02, 0.0, mat="FrangoYellow")
    spring_rider(h, c, u, v, L * 0.02, -W * 0.24, mat="ClimbBlue")
    lbench(h, c, u, v, -L * 0.36, -W * 0.3)
    lbench(h, c, u, v, -L * 0.36, W * 0.3)
    lbin(h, c, u, v, L * 0.38, -W * 0.3)
    for aa, bb, sc in ((-L * 0.42, W * 0.38, 0.9), (-L * 0.15, W * 0.38, 0.85), (L * 0.12, W * 0.38, 0.9), (L * 0.42, W * 0.36, 0.8), (L * 0.42, -W * 0.38, 0.85)):
        ltree(h, c, u, v, aa, bb, 0.02, sc)


def draw_workout(h, s):
    p = plan(s, least=0.2)
    c, u, v, long, wide = local(p)
    L, W = min(long, 42), min(wide, 20)
    lbox(h, "Rubber", c, u, v, -L * 0.4, L * 0.4, -W * 0.32, W * 0.32, 0.02, 0.1)
    lbox(h, "RubberBlue", c, u, v, -L * 0.12, L * 0.12, -W * 0.28, W * 0.28, 0.1, 0.12)
    # pull-up station: two tall posts with a ladder and horizontal bars at three heights
    for da in (-L * 0.28, -L * 0.18):
        for db in (-1.5, 1.5):
            lbox(h, "Steel", c, u, v, da - 0.07, da + 0.07, db - 0.07, db + 0.07, 0.1, 2.7)
        for db in (-1.5, 1.5):
            lbox(h, "Steel", c, u, v, da - 0.05, da + 0.05, db - 0.05, db + 0.05, 0.1, 2.9)
    for zz in (2.05, 2.38, 2.7):
        lbox(h, "Steel", c, u, v, -L * 0.28 - 0.05, -L * 0.28 + 0.05, -1.5, 1.5, zz - 0.04, zz + 0.04)
        lbox(h, "Steel", c, u, v, -L * 0.18 - 0.05, -L * 0.18 + 0.05, -1.5, 1.5, zz - 0.04, zz + 0.04)
    for zz in (0.7, 1.1, 1.5):
        lbox(h, "Steel", c, u, v, -L * 0.28 - 0.04, -L * 0.28 + 0.04, -1.5, 1.5, zz - 0.035, zz + 0.035)
    # parallel bars
    for db in (-0.35, 0.35):
        lbox(h, "Steel", c, u, v, -L * 0.08, L * 0.06, db - 0.05, db + 0.05, 1.15, 1.25)
        for da in (-L * 0.06, L * 0.04):
            lbox(h, "Steel", c, u, v, da - 0.05, da + 0.05, db - 0.05, db + 0.05, 0.12, 1.15)
    # monkey bars overhead
    for da in (L * 0.12, L * 0.36):
        for db in (-1.1, 1.1):
            lbox(h, "Steel", c, u, v, da - 0.06, da + 0.06, db - 0.06, db + 0.06, 0.1, 2.5)
    lbox(h, "Steel", c, u, v, L * 0.12 - 0.05, L * 0.12 + 0.05, -1.1, 1.1, 2.46, 2.56)
    lbox(h, "Steel", c, u, v, L * 0.36 - 0.05, L * 0.36 + 0.05, -1.1, 1.1, 2.46, 2.56)
    for k in range(7):
        da = L * 0.12 + (L * 0.24) * (k + 0.5) / 7
        lbox(h, "Steel", c, u, v, da - 0.04, da + 0.04, -1.1, 1.1, 2.52, 2.6)
    # exercise bench and dip station
    lbox(h, "WoodPlay", c, u, v, -L * 0.02, L * 0.02, -2.4, -1.8, 0.5, 0.58)
    lbox(h, "Steel", c, u, v, -L * 0.03, -L * 0.02, -2.38, -1.82, 0.12, 0.5)
    lbox(h, "Steel", c, u, v, L * 0.02, L * 0.03, -2.38, -1.82, 0.12, 0.5)
    lbox(h, "Steel", c, u, v, -L * 0.3, -L * 0.3 + 0.05, 2.2, 2.25, 0.1, 1.35)
    lbox(h, "Steel", c, u, v, -L * 0.3 + 0.6, -L * 0.3 + 0.65, 2.2, 2.25, 0.1, 1.35)
    lbox(h, "Steel", c, u, v, -L * 0.3, -L * 0.3 + 0.65, 2.2, 2.25, 1.3, 1.38)
    info_board(h, c, u, v, -L * 0.38, -W * 0.3, "STREETWORKOUT", z=0.1, board="ClimbBlue")
    lbench(h, c, u, v, L * 0.3, -W * 0.32, z=0.1)
    lbench(h, c, u, v, L * 0.3, W * 0.32, z=0.1)
    lbin(h, c, u, v, L * 0.14, W * 0.32, z=0.1)
    for aa, bb, sc in ((-L * 0.44, W * 0.34, 1.0), (L * 0.44, W * 0.34, 0.95), (L * 0.44, -W * 0.34, 0.9)):
        ltree(h, c, u, v, aa, bb, 0.02, sc)


def draw_park(h, s):
    """Park Josepha Poppera: paved circular plaza with a fountain, benches, lamps, trees, flower
    beds, crossing paths and a small playground corner."""
    p = plan(s, least=0.2)
    c, u, v, long, wide = local(p)
    L, W = min(long, 110), min(wide, 95)
    # lawns, crossing paths and plaza
    lbox(h, "RoofGreen", c, u, v, -L * 0.46, L * 0.46, -W * 0.46, W * 0.46, 0.02, 0.08)
    lbox(h, "Path" if "Path" in h.names else "Stone", c, u, v, -L * 0.46, L * 0.46, -1.8, 1.8, 0.08, 0.12)
    lbox(h, "Path" if "Path" in h.names else "Stone", c, u, v, -1.8, 1.8, -W * 0.46, W * 0.46, 0.08, 0.12)
    ring_pts = [(4.2 * math.cos(2 * math.pi * i / 20), 4.2 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
    # plaza disc and fountain basin
    h.prism("Stone", [(c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b) for a, b in ring_pts], 0.12, 0.22)
    h.prism("Concrete", h.ngon(20, 2.6, c.x, c.y), 0.22, 0.62)
    h.prism("Water", h.ngon(20, 2.25, c.x, c.y), 0.5, 0.64)
    h.prism("Concrete", h.ngon(12, 0.7, c.x, c.y), 0.5, 0.95)
    h.prism("WaterLt", h.ngon(8, 0.16, c.x, c.y), 0.95, 1.9)
    for k in range(6):
        ang = 2 * math.pi * k / 6
        jx, jy = c.x + 1.8 * math.cos(ang), c.y + 1.8 * math.sin(ang)
        h.prism("WaterLt", h.ngon(5, 0.05, jx, jy), 0.64, 1.05 + 0.25 * (k % 2))
    # benches round the plaza facing the fountain
    for k in range(8):
        ang = 2 * math.pi * k / 8 + math.pi / 8
        aa, bb = 5.6 * math.cos(ang), 5.6 * math.sin(ang)
        lbench(h, c, u, v, aa, bb, z=0.12, along=("u" if k % 2 else "v"))
    for k in range(4):
        ang = 2 * math.pi * k / 4 + math.pi / 4
        llamp(h, c, u, v, 7.2 * math.cos(ang), 7.2 * math.sin(ang), z=0.12, high=4.4)
    # flower beds and trees in the four quarters
    for sx in (-1, 1):
        for sy in (-1, 1):
            a0, a1 = (L * 0.2, L * 0.38) if sx > 0 else (-L * 0.38, -L * 0.2)
            b0, b1 = (W * 0.16, W * 0.34) if sy > 0 else (-W * 0.34, -W * 0.16)
            lbox(h, "Flower" if (sx + sy) % 2 else "FlowerY", c, u, v, a0, a1, b0, b1, 0.12, 0.3)
            for k in range(4):
                aa = a0 + (a1 - a0) * (k + 0.5) / 4
                bb = b0 + (b1 - b0) * (0.35 + 0.2 * (k % 2))
                ltree(h, c, u, v, aa + sx * L * 0.05, bb + sy * W * 0.05, 0.1, 1.25 if k % 2 else 1.05, leaf="Tree" if k % 2 else "TreeLt")
    for k in range(6):
        aa = -L * 0.42 + L * 0.84 * k / 5
        ltree(h, c, u, v, aa, W * 0.41, 0.1, 1.15, leaf="Tree" if k % 2 else "TreeLt")
        ltree(h, c, u, v, aa, -W * 0.41, 0.1, 1.1, leaf="TreeLt" if k % 2 else "Tree")
    for k in range(4):
        bb = -W * 0.3 + W * 0.6 * k / 3
        llamp(h, c, u, v, L * 0.41, bb, z=0.12, high=4.2)
        llamp(h, c, u, v, -L * 0.41, bb, z=0.12, high=4.2)
    # small playground corner with tower, slide and swings on a rubber pad
    pa, pb = L * 0.27, -W * 0.3
    lbox(h, "Rubber", c, u, v, pa - 5.0, pa + 5.0, pb - 3.6, pb + 3.6, 0.1, 0.16)
    play_tower(h, c, u, v, pa - 2.2, pb + 0.4, z=0.16, high=2.0)
    slide(h, c, u, v, pa - 1.3, pb + 0.4, 1.45, pa + 1.1, pb + 0.4)
    swings(h, c, u, v, pa + 2.4, pb - 1.2, z=0.16)
    lbin(h, c, u, v, pa + 4.2, pb + 2.8, z=0.16)


def draw_pr(h, s):
    """P+R Jasovska: solar carports with parking bays, a tall P+R totem, ticket machine, bike
    shelter and hedges round the park-and-ride edge."""
    p = plan(s, least=0.3)
    c, u, v, long, wide = local(p)
    L, W = min(long, 110), min(wide, 90)
    lbox(h, "Asphalt", c, u, v, -L * 0.46, L * 0.46, -W * 0.36, W * 0.36, 0.02, 0.14)
    # two rows of solar carports, each a steel frame with a long tilted solar roof
    rows = (-W * 0.2, W * 0.14)
    for bb in rows:
        nb = 7
        for k in range(nb + 1):
            aa = -L * 0.36 + L * 0.72 * k / nb
            for db in (-2.2, 2.2):
                lbox(h, "Steel", c, u, v, aa - 0.08, aa + 0.08, bb + db - 0.08, bb + db + 0.08, 0.14, 2.65 + (0.35 if db > 0 else 0))
                lbox(h, "Steel", c, u, v, aa - 0.06, aa + 0.06, bb + db - 0.06, bb + db + 0.06, 2.65, 3.05)
        for k in range(nb):
            a0, a1 = -L * 0.36 + L * 0.72 * k / nb + 0.1, -L * 0.36 + L * 0.72 * (k + 1) / nb - 0.1
            pts = [(c.x + u.x * a0 + v.x * (bb - 2.5), c.y + u.y * a0 + v.y * (bb - 2.5), 2.72),
                   (c.x + u.x * a1 + v.x * (bb - 2.5), c.y + u.y * a1 + v.y * (bb - 2.5), 2.72),
                   (c.x + u.x * a1 + v.x * (bb + 2.5), c.y + u.y * a1 + v.y * (bb + 2.5), 3.35),
                   (c.x + u.x * a0 + v.x * (bb + 2.5), c.y + u.y * a0 + v.y * (bb + 2.5), 3.35)]
            h.face("Solar", pts, (0, 0, 1))
            h.face("Steel", [pts[3], pts[2], pts[1], pts[0]], (0, 0, -1))
            # bay lines and wheel stops
            lbox(h, "BayLine", c, u, v, a0 + 0.02, a0 + 0.12, bb - 2.2, bb + 2.2, 0.14, 0.16)
            lbox(h, "ConcreteDk", c, u, v, (a0 + a1) / 2 - 0.1, (a0 + a1) / 2 + 0.1, bb - 1.6, bb - 1.3, 0.14, 0.3)
        lbox(h, "BayLine", c, u, v, -L * 0.36 + L * 0.72, -L * 0.36 + L * 0.72 + 0.12, bb - 2.2, bb + 2.2, 0.14, 0.16)
    for k in range(3):
        lbox(h, "BayLine", c, u, v, -L * 0.3, L * 0.3, -W * 0.31 + k * 2.5 - 0.06, -W * 0.31 + k * 2.5 + 0.06, 0.14, 0.16)
    # P+R totem with lettering, on the corner by the road
    ta, tb = L * 0.4, W * 0.32
    lbox(h, "P", c, u, v, ta - 1.25, ta + 1.25, tb - 0.16, tb + 0.16, 0.14, 5.4)
    lbox(h, "Trim", c, u, v, ta - 1.4, ta + 1.4, tb - 0.2, tb + 0.2, 5.4, 5.62)
    x0, y0 = c.x + u.x * (ta - 1.15) + v.x * (tb + 0.18), c.y + u.y * (ta - 1.15) + v.y * (tb + 0.18)
    x1, y1 = c.x + u.x * (ta + 1.15) + v.x * (tb + 0.18), c.y + u.y * (ta + 1.15) + v.y * (tb + 0.18)
    w = h.wall((x0, y0), (x1, y1))
    if w.n.dot(Vector((v.x, v.y))) < 0:
        w = h.wall((x1, y1), (x0, y0))
    h.text(w, w.len / 2, 4.15, 1.0, "P+R", "White", 0.12, most=1.9)
    h.text(w, w.len / 2, 2.55, 0.62, "JASOVSKÁ", "White", 0.12, most=1.95)
    h.pane("SubwayGreen", w, 0.3, w.len - 0.3, 1.6, 2.25, 0.1)
    # ticket machine, bike shelter and two benches by the totem
    qm = c + u * (ta - 2.4) + v * (tb - 0.4)
    lbox(h, "Steel", c, u, v, ta - 2.7, ta - 2.1, tb - 0.75, tb - 0.45, 0.14, 1.55)
    lbox(h, "Dark", c, u, v, ta - 2.65, ta - 2.15, tb - 0.78, tb - 0.46, 1.1, 1.45)
    # bike shelter: posts, glass roof and racks
    sa, sb0, sb1 = -L * 0.3, W * 0.24, W * 0.31
    for da in (-2.4, 0, 2.4, 4.8):
        lbox(h, "Steel", c, u, v, sa + da - 0.06, sa + da + 0.06, sb0 - 0.06, sb0 + 0.06, 0.14, 2.35)
        lbox(h, "Steel", c, u, v, sa + da - 0.06, sa + da + 0.06, sb1 - 0.06, sb1 + 0.06, 0.14, 2.35)
    h.face("GlassBlue", [(c.x + u.x * (sa - 2.6) + v.x * sb0, c.y + u.y * (sa - 2.6) + v.y * sb0, 2.35), (c.x + u.x * (sa + 5.0) + v.x * sb0, c.y + u.y * (sa + 5.0) + v.y * sb0, 2.35),
                         (c.x + u.x * (sa + 5.0) + v.x * sb1, c.y + u.y * (sa + 5.0) + v.y * sb1, 2.55), (c.x + u.x * (sa - 2.6) + v.x * sb1, c.y + u.y * (sa - 2.6) + v.y * sb1, 2.55)], (0, 0, 1))
    for k in range(6):
        aa = sa - 1.6 + k * 1.2
        lbox(h, "Steel", c, u, v, aa - 0.04, aa + 0.04, sb0 + 0.7, sb0 + 0.76, 0.14, 1.0)
        lbox(h, "Steel", c, u, v, aa - 0.04, aa + 0.04, sb1 - 0.76, sb1 - 0.7, 0.14, 1.0)
        lbox(h, "Steel", c, u, v, aa - 0.03, aa + 0.03, sb0 + 0.7, sb1 - 0.7, 0.96, 1.02)
    lbench(h, c, u, v, ta - 4.6, tb - 0.6, z=0.14)
    lbin(h, c, u, v, ta - 5.8, tb - 0.6, z=0.14)
    # hedges along the back edge and a row of young trees
    lbox(h, "Hedge", c, u, v, -L * 0.42, L * 0.34, -W * 0.37, -W * 0.345, 0.14, 1.25)
    for k in range(5):
        ltree(h, c, u, v, -L * 0.34 + k * L * 0.17, -W * 0.31, 0.14, 0.85, leaf="Tree" if k % 2 else "TreeLt")
    for k in range(3):
        llamp(h, c, u, v, -L * 0.24 + k * L * 0.22, W * 0.02, z=0.14, high=4.6)


# --------------------------------------------------------------------------------------------- dispatch
DRAW = {
    "sinsay": draw_sinsay, "pepco": draw_pepco, "frango": draw_frango, "pharma": draw_pharma, "subway": draw_subway,
    "zoo": draw_zoo, "podium_west": draw_podium_west, "podium_mid": draw_podium_mid, "podium_east": draw_podium_east,
    "france": draw_france, "bavaria": draw_bavaria, "best4cars": draw_best4cars, "parking": draw_parking,
    "clinic": draw_clinic, "construction": draw_construction, "service2": lambda h, s: draw_service2(h, s),
    "service1": lambda h, s: draw_service1(h, s), "kiosk": lambda h, s: draw_kiosk(h, s),
    "bakery": lambda h, s: draw_kiosk(h, s, "CUKRÁREŇ RÍM"),
    "play_small": draw_play_small, "workout": draw_workout, "play_water": draw_play_water, "play_vdi": draw_play_vdi,
    "park": draw_park, "pr": draw_pr,
}
NAMES = {1011871: "Ts-1931", 1011855: "Ts-1951", 1011868: "Ts-1916"}


def draw_service2(h, s):
    p = plan(s, least=0.2)
    top = max(5.2, s["h"] - 0.4)
    h.shell("Wall", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    for w in outer(h, p):
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.08)
        h.pane("Trim", w, 0, w.len, top - 0.36, top + 0.03, 0.16)
        h.pane("Wall2", w, 0, w.len, 2.65, 2.95, 0.15)
        for z0, z1, mat in ((0.9, 2.35, "ShopCool" if w is main else "Glass"), (3.25, min(top - 0.7, 4.5), "Glass")):
            if z1 - z0 < 0.5 or z1 > top - 0.5:
                continue
            n = max(1, round((w.len - 0.8) / 3.2))
            bw = (w.len - 0.8) / n
            for i in range(n):
                glass_bay(h, w, 0.4 + i * bw + 0.2, 0.4 + (i + 1) * bw - 0.2, z0, z1, glass=mat, d=0.1)
    sc = main.len / 2
    h.pane("Frame", main, sc - 0.85, sc + 0.85, 0.0, 2.35, 0.16)
    h.pane("Glass", main, sc - 0.72, sc + 0.72, 0.08, 2.22, 0.2)
    flat_roof(h, p, top, seed=s["id"], vents=2, solar=1, rim=0.55)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    made = 0
    for pid, key in JOBS.items():
        if ONLY and str(pid) not in ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            s = plot_shape(pid)
            s["id"] = pid
            h = House(**COLS)
            print("#", pid, key, s["k"], s.get("h"), s["a"])
            if key in ("service1", "service2", "kiosk", "bakery"):
                if key == "service1":
                    draw_service1(h, s, NAMES.get(pid, ""))
                elif key == "service2":
                    draw_service2(h, s)
                elif key == "bakery":
                    draw_kiosk(h, s, "CUKRÁREŇ RÍM")
                else:
                    draw_kiosk(h, s, NAMES.get(pid, ""))
            else:
                DRAW[key](h, s)
            export(h, f"ba_{pid}", s["c"], OUT, GLOW_ON)
            made += 1
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid, key)
            continue
    print("built", made, "Slnecnice services/objects")


if __name__ == "__main__":
    main()
