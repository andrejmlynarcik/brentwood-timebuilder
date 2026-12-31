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
    # colours from the 2026 Street View coverage (reference only)
    "CladGrey": "8d979d", "CladGreyDk": "707b82", "CladSeam": "b7bec2",
    "Navy": "1f2e4a", "NavyDk": "17243b", "NavySeam": "2f4268", "SignTeal": "1b8f8b", "SignCream": "f3e4a4",
    "Meadow": "7f9b57", "MeadowLt": "93ad66", "StripeBlue": "2e6db4", "StripeYellow": "f0c230", "StripeRed": "d0362e",
    "BandDark": "5c5750",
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
    """Low retail-park pavilion as seen in the 2026 Street View pictures: floor-to-ceiling glazed
    fronts between slim dark mullions, a dark anthracite fascia band under a pale roof coping, a
    shallow canopy carried on slim posts over the pavement, and a plain grey flat roof (the green
    roofs and solar panels of the first draft were not visible in any picture)."""
    p = plan(s, least=0.25)
    top = max(3.8, s["h"] - 0.35)
    h.shell(wall, p, 0, top)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.32, 0.08)
        h.pane("Dark", w, 0, w.len, 2.62, top - 0.2, 0.12)
        h.pane("Trim", w, 0, w.len, top - 0.2, top + 0.04, 0.16)
        if w is main or w.len < 3.0:
            continue
        n = max(1, round((w.len - 0.5) / 2.7))
        bw = (w.len - 0.5) / n
        for i in range(n):
            a, b = 0.25 + i * bw, 0.25 + (i + 1) * bw
            h.pane("Frame", w, a, b, 0.42, 2.6, 0.1)
            h.pane("ShopCool" if i % 2 == 0 else "Glass", w, a + 0.07, b - 0.07, 0.48, 2.54, 0.13)
            if b - a > 2.2:
                h.pane("Frame", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, 0.48, 2.54, 0.16)
                h.pane("Frame", w, a + 0.07, b - 0.07, 2.12, 2.19, 0.16)
    # main front: glazing and a modest fascia sign per tenant
    n = len(units)
    if main.len > 2.0:
        a0, a1 = 0.35, main.len - 0.35
        bw = (a1 - a0) / n
        for i, (word, board, letters) in enumerate(units):
            a, b = a0 + i * bw, a0 + (i + 1) * bw
            h.pane("Frame", main, a + 0.05, b - 0.05, 0.42, 2.6, 0.1)
            h.pane("ShopCool" if i % 2 == 0 else "Glass", main, a + 0.13, b - 0.13, 0.48, 2.54, 0.13)
            if b - a > 1.4:
                h.pane("Frame", main, a + 0.05, b - 0.05, 2.08, 2.16, 0.16)
                # a glazed door at one side of the bay
                h.pane("Frame", main, a + 0.18, a + 1.08, 0.42, 2.45, 0.18)
                h.pane("GlassDk", main, a + 0.24, a + 1.02, 0.5, 2.38, 0.21)
                h.pane("Steel", main, a + 0.88, a + 0.94, 1.05, 1.45, 0.25)
            sign(h, main, (a + b) / 2 + min(0.8, bw * 0.12), 2.74, 0.55, word, board=board, letters=letters, d=0.16,
                 wide=min(b - a - 0.55, max(1.4, len(word) * 0.4 + 0.9)))
            if i > 0:
                h.pane("Frame", main, a - 0.05, a + 0.05, 0.32, 2.62, 0.16)
        # canopy slab projecting over the pavement, carried on slim steel posts
        for d0, d1, mat, z0, z1 in ((0.05, 1.55, "Dark", 2.62, 2.78),):
            pts = [main.p(a0 - 0.1, 0, d0)[:2], main.p(a1 + 0.1, 0, d0)[:2], main.p(a1 + 0.1, 0, d1)[:2], main.p(a0 - 0.1, 0, d1)[:2]]
            h.prism(mat, pts, z0, z1)
        kposts = max(2, round(main.len / 6.5))
        for k in range(kposts + 1):
            a = a0 + (a1 - a0) * k / kposts
            px, py = main.p(a, 0, 1.42)[:2]
            h.prism("Steel", h.ngon(4, 0.07, px, py, math.pi / 4), 0.1, 2.62)
    # a glazed entrance door in the middle of the front
    sc = main.len / 2
    h.pane("Frame", main, sc - 0.9, sc + 0.9, 0.0, 2.62, 0.2)
    h.pane("Glass", main, sc - 0.76, sc + 0.76, 0.08, 2.5, 0.24)
    h.pane("Frame", main, sc - 0.04, sc + 0.04, 0.08, 2.5, 0.27)
    flat_roof(h, p, top, seed=seed, vents=3, solar=0, green=False, rim=0.55)




def draw_sinsay(h, s):
    retail(h, s, [("SINSay", "SinsayPink", "White"), ("KUKKONIA", "SubwayGreen", "White"), ("TRŽNICA", "Dark", "Gold")], wall="Wall", seed=1873)


def draw_pepco(h, s):
    retail(h, s, [("PEPCO", "PepcoBlue", "White"), ("101 DROGERIE", "SignTeal", "SignCream"), ("TABAK PRESS", "FrangoYellow", "Dark")], wall="Wall", seed=1874)


def draw_frango(h, s):
    # tenants named on the shops and seen in the 2026 street-level and indoor pictures
    units = [("FRANGO", "FrangoRed", "White"), ("LOS CACTUS", "Dark", "FrangoYellow"), ("TRATTORIA LA FAMIGLIA", "Board", "SubwayGreen"),
             ("I LOVE PASTA", "FrangoRed", "White"), ("MNÍCHOVSKÉ BISTRO", "Dark", "White"), ("TEL AVIV", "Board", "Warm"), ("U GAZDU", "SubwayGreen", "White")]
    retail(h, s, units, wall="Wall2", seed=1879)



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
    flat_roof(h, p, top, seed=1875, vents=2, solar=0, green=False, rim=0.55)


def draw_subway(h, s):
    retail(h, s, [("SUBWAY", "SubwayGreen", "SubwayYellow"), ("KAFE HAUS", "Board", "Warm")], wall="Wall", seed=1876)
    p = plan(s, least=0.25)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # parcel lockers at the corner of the pavilion: yellow BalíkoBOX, red Packeta, white GLS, orange AlzaBox
    lockers = [("LockerYellow", "BalíkoBOX", "Dark"), ("PepcoRed", "Packeta", "White"), ("White", "GLS", "Dark"), ("LockerOrange", "AlzaBox", "Dark")]
    for k, (mat, word, ink) in enumerate(lockers):
        a = -long * 0.34 + k * 1.35
        b = -wide * 0.5 - 0.9
        x, y = c.x + u.x * a + v.x * b, c.y + u.y * a + v.y * b
        h.prism("Dark", h.ngon(4, 0.62, x, y), 0.05, 0.16)
        h.prism(mat, h.ngon(4, 0.58, x, y), 0.16, 1.95)
        h.prism("Trim", h.ngon(4, 0.6, x, y), 1.95, 2.04)
        for zz in (0.45, 0.95, 1.45):
            h.prism("Dark" if mat in ("White", "LockerYellow") else "Trim", h.ngon(4, 0.46, x, y), zz, zz + 0.025)
        # front label facing the street
        p0 = c + u * (a - 0.5) + v * (b - 0.6)
        p1 = c + u * (a + 0.5) + v * (b - 0.6)
        w = h.wall((p0.x, p0.y), (p1.x, p1.y))
        if w.n.dot(Vector((v.x, v.y))) > 0:
            w = h.wall((p1.x, p1.y), (p0.x, p0.y))
        h.text(w, w.len / 2, 1.12, 0.26, word, ink, 0.08, most=0.86)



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
    """One-storey commercial podium under a new tower, as in the 2026 Street View pictures: grey
    vertical-panel cladding around glazed shop bays, a black fascia band with white lettering,
    no coloured awnings and a plain flat roof."""
    p = plan(s, least=0.3)
    top = max(3.9, s["h"] - 0.42)
    h.shell("CladGrey", p, 0, top)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.09)
        h.pane("Dark", w, 0, w.len, 2.78, top - 0.22, 0.14)
        h.pane("Trim", w, 0, w.len, top - 0.22, top + 0.04, 0.16)
        if w is main:
            continue
        # vertical standing panels between the glazed bays
        kk = max(1, round(w.len / 1.35))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("CladGreyDk", w, ss - 0.02, ss + 0.02, 0.35, 2.78, 0.05)
        if w.len > 4.5:
            n = max(1, round((w.len - 1.0) / 4.6))
            bw = (w.len - 1.0) / n
            for i in range(n):
                glass_bay(h, w, 0.5 + i * bw + 0.3, 0.5 + (i + 1) * bw - 0.3, 0.45, 2.62, frame="Dark", glass="ShopCool" if (i + seed) % 2 else "Glass")
    # main front: glazing bays with white signs on the black fascia band
    n = len(units)
    a0, a1 = 0.5, main.len - 0.5
    bw = (a1 - a0) / n
    for i, (word, board, letters, awn) in enumerate(units):
        a, b = a0 + i * bw, a0 + (i + 1) * bw
        glass_bay(h, main, a + 0.22, b - 0.22, 0.45, 2.62, frame="Dark", glass="ShopCool" if i % 2 == 0 else "Glass", d=0.1)
        # small coloured accent at the start of each fascia bay, then white lettering on black
        accent = board if board in ("SinsayPink", "SubwayGreen", "FrangoRed", "ClinicBlue", "PepcoBlue") else "Warm"
        h.pane(accent, main, a + 0.2, a + 0.52, 2.96, 3.22, 0.18)
        h.text(main, (a + b) / 2 + 0.15, 2.98, 0.4, word, "White", 0.2, most=b - a - 0.75)
        if i > 0:
            h.pane("CladGreyDk", main, a - 0.09, a + 0.09, 0.0, top, 0.18)
        # vertical seams on the grey panel sections
        for k in range(3):
            ss = a + 0.35 + (b - a - 0.7) * k / 2
            h.pane("CladGreyDk", main, ss - 0.02, ss + 0.02, 3.26, top - 0.25, 0.13)
    sc = main.len / 2
    h.pane("Dark", main, sc - 1.05, sc + 1.05, 0.0, 2.75, 0.22)
    h.pane("GlassBlue", main, sc - 0.88, sc + 0.88, 0.08, 2.64, 0.26)
    h.pane("Dark", main, sc - 0.04, sc + 0.04, 0.08, 2.64, 0.3)
    flat_roof(h, p, top, seed=seed, vents=1, solar=0, green=False, rim=0.5)


def draw_podium_west(h, s):
    podium(h, s, [("AM COFFEE", "Board", "White", None), ("GYNEKACARE", "White", "White", None),
                  ("LOTUS", "SubwayGreen", "White", None)], 32)


def draw_podium_mid(h, s):
    # the shopfronts read off the 2026 Street View picture of the middle podium on Zuzany Chalupovej
    podium(h, s, [("RELAX HAIR BARBER", "Warm", "White", None), ("SOLARIUM", "Warm", "White", None),
                  ("SUNGLASS", "Warm", "White", None), ("NOVUS OPTICA", "Warm", "White", None),
                  ("OPTIKA", "Warm", "White", None), ("OČNÉ CENTRUM", "Warm", "White", None)], 1851)


def draw_podium_east(h, s):
    podium(h, s, [("ALEX", "Dark", "White", None), ("KONN COFFEE", "Board", "White", None),
                  ("FEELHOME", "PepcoBlue", "White", None)], 1863)



# --------------------------------------------------------------------------------------------- showrooms
def draw_france(h, s):
    """FRANCE-TECH / Peugeot showroom on Panónska cesta, as seen in the 2026 Street View: a low
    dark-navy panelled box with white PEUGEOT letters, a glazed service entrance and no white
    glazed showroom or red fascia (the first draft invented those from the brand name)."""
    p = plan(s, least=0.25)
    top = max(5.0, s["h"] - 0.2)
    h.shell("Navy", p, 0, top)
    walls = outer(h, p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("NavyDk", w, 0, w.len, 0, 0.35, 0.08)
        h.pane("NavyDk", w, 0, w.len, top - 0.28, top + 0.02, 0.14)
        kk = max(1, round(w.len / 1.9))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("NavySeam", w, ss - 0.025, ss + 0.025, 0.35, top - 0.28, 0.05)
        if w is main:
            continue
        if w.len > 3.2:
            # service entrance with a small dark canopy and a strip of glazing
            a, b = w.len * 0.55, min(w.len - 0.4, w.len * 0.55 + 2.4)
            h.pane("Dark", w, a - 0.1, b + 0.1, 0.0, 2.55, 0.12)
            h.pane("GlassBlue", w, a, b, 0.12, 2.38, 0.16)
            h.pane("Dark", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, 0.12, 2.38, 0.2)
            h.pane("NavyDk", w, a - 0.4, b + 0.4, 2.55, 2.7, 0.75)
    sc = main.len / 2
    # white PEUGEOT letters on the navy front
    h.text(main, main.len * 0.68, top - 1.25, 0.5, "PEUGEOT", "White", 0.18, most=min(main.len * 0.38, 4.2))
    # glazed entrance at the east end of the main front
    a = main.len * 0.84
    h.pane("Dark", main, a - 0.1, min(main.len - 0.2, a + 2.2), 0.0, 2.5, 0.2)
    h.pane("GlassBlue", main, a, min(main.len - 0.35, a + 2.05), 0.1, 2.36, 0.24)
    h.pane("Dark", main, a + 1.0, a + 1.08, 0.1, 2.36, 0.28)
    flat_roof(h, p, top, seed=1869, vents=1, solar=0, green=False, rim=0.5)



def draw_bavaria(h, s):
    """The tall building on plot 1010028 (BAVARIA Bratislava in the map data), drawn as it stands
    in the 2026 Street View pictures: a monolithic grey metal-clad block with a grid of standing
    seams, a narrow dark glazed entrance, a few slit windows, a low hedge at its foot and a plain
    flat roof. The white glazed five-storey showroom of the first draft is not what is there."""
    p = plan(s, least=0.25)
    top = max(14.5, s["h"] - 0.4)
    h.shell("CladGrey", p, 0, top)
    walls = outer(h, p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("CladGreyDk", w, 0, w.len, 0, 0.35, 0.08)
        h.pane("CladSeam", w, 0, w.len, top - 0.2, top + 0.05, 0.16)
        # vertical standing seams and horizontal panel joints
        kk = max(1, round(w.len / 1.55))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("CladSeam", w, ss - 0.025, ss + 0.025, 0.35, top - 0.2, 0.055)
        hh = max(1, round((top - 0.6) / 2.9))
        for j in range(1, hh):
            zz = 0.35 + (top - 0.55) * j / hh
            h.pane("CladSeam", w, 0, w.len, zz - 0.03, zz + 0.03, 0.06)
        if w is main:
            continue
        # a few narrow dark window slits on the long side walls
        for k in range(2):
            a = w.len * (0.28 + 0.28 * k)
            h.pane("Frame", w, a - 0.55, a + 0.55, 7.0, 9.2, 0.12)
            h.pane("GlassDk", w, a - 0.45, a + 0.45, 7.1, 9.1, 0.15)
    # glazed entrance door on the main front, as in the street picture
    a = main.len * 0.64
    h.pane("Frame", main, a - 0.15, a + 2.05, 0.0, 3.15, 0.2)
    h.pane("GlassBlue", main, a, a + 1.9, 0.08, 3.0, 0.24)
    h.pane("Frame", main, a + 0.92, a + 1.0, 0.08, 3.0, 0.28)
    # low clipped hedge and grasses along the foot of the front
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k in range(8):
        aa = -long * 0.42 + k * long * 0.12
        lbox(h, "Hedge", c, u, v, aa - 1.7, aa + 1.7, -wide * 0.5 - 0.85, -wide * 0.5 - 0.35, 0.04, 0.62)
    flat_roof(h, p, top, seed=28, vents=2, solar=0, green=False, rim=0.55)



# --------------------------------------------------------------------------------------------- car wash
def draw_best4cars(h, s):
    """BEST4CARS on Panónska cesta, from the 2026 Street View picture: a broad flat grey canopy on
    steel posts over open wash bays, blue/yellow/red diagonal striped screens at the back, a small
    white kiosk and vacuum stands. No automatic brush gantries, water tank or red fascia board."""
    p = plan(s, least=0.25)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    L, W = long * 0.92, wide * 0.9
    z1 = max(3.6, s["h"] - 0.4)
    def lp(a, b):
        q = c + u * a + v * b
        return (q.x, q.y)
    # asphalt apron
    h.prism("Asphalt", [lp(-L / 2, -W / 2), lp(L / 2, -W / 2), lp(L / 2, W / 2), lp(-L / 2, W / 2)], 0.02, 0.12)
    # grey canopy slab with a slim trim
    h.prism("CladGrey", [lp(-L / 2, -W / 2), lp(L / 2, -W / 2), lp(L / 2, W / 2), lp(-L / 2, W / 2)], z1 - 0.32, z1)
    h.prism("Trim", [lp(-L / 2 - 0.1, -W / 2 - 0.1), lp(L / 2 + 0.1, -W / 2 - 0.1), lp(L / 2 + 0.1, W / 2 + 0.1), lp(-L / 2 - 0.1, W / 2 + 0.1)], z1 - 0.05, z1 + 0.08)
    for su in (-1, -0.33, 0.33, 1):
        for sv in (-1, 1):
            q = c + u * (su * (L / 2 - 0.5)) + v * (sv * (W / 2 - 0.45))
            h.prism("Steel", h.ngon(6, 0.11, q.x, q.y), 0.12, z1 - 0.32)
    # small white kiosk at the back-left corner
    kx0, kx1 = -L / 2 + 0.35, -L / 2 + 0.35 + min(3.0, L * 0.28)
    ky0, ky1 = W / 2 - min(2.4, W * 0.42), W / 2 - 0.25
    h.prism("White", [lp(kx0, ky0), lp(kx1, ky0), lp(kx1, ky1), lp(kx0, ky1)], 0.12, 2.55)
    h.prism("CladGrey", [lp(kx0 - 0.1, ky0 - 0.1), lp(kx1 + 0.1, ky0 - 0.1), lp(kx1 + 0.1, ky1 + 0.1), lp(kx0 - 0.1, ky1 + 0.1)], 2.55, 2.68)
    # striped screens for three open bays along the rear edge
    nb = 3
    bx0, bx1 = kx1 + 0.5, L / 2 - 0.35
    bw = (bx1 - bx0) / nb
    for k in range(nb):
        a0 = bx0 + k * bw + 0.15
        a1 = bx0 + (k + 1) * bw - 0.15
        b = W / 2 - 0.3
        h.prism("Navy", [lp(a0, b - 0.08), lp(a1, b - 0.08), lp(a1, b), lp(a0, b)], 0.12, 2.55)
        # diagonal blue, yellow and red bands, as on the real screens
        for j, mat in enumerate(("StripeBlue", "StripeYellow", "StripeRed")):
            ss = a0 + 0.25 + j * (a1 - a0 - 0.3) / 3.2
            ww = (a1 - a0) / 5.2
            pts = [lp(ss, b - 0.12), lp(ss + ww, b - 0.12), lp(ss + ww + 1.0, b - 0.12), lp(ss + 1.0, b - 0.12)]
            h.face(mat, [(pts[0][0], pts[0][1], 0.3), (pts[1][0], pts[1][1], 0.3), (pts[2][0], pts[2][1], 2.35), (pts[3][0], pts[3][1], 2.35)], (v.x, v.y, 0))
        h.prism("Steel", [lp(a0 - 0.12, b - 0.16), lp(a0 - 0.02, b - 0.16), lp(a0 - 0.02, b + 0.05), lp(a0 - 0.12, b + 0.05)], 0.12, 2.6)
    # two vacuum stands near the kiosk
    for k in range(2):
        q = c + u * (kx1 + 0.7 + k * 1.1) + v * (ky0 - 0.7)
        h.prism("Steel", h.ngon(4, 0.12, q.x, q.y), 0.12, 1.25)
        h.prism("ClimbBlue", h.ngon(4, 0.24, q.x, q.y), 1.05, 1.5)
    # modest lettering on the grey canopy edge
    p0 = c + u * (-L * 0.18) + v * (-W / 2 - 0.12)
    p1 = c + u * (L * 0.18) + v * (-W / 2 - 0.12)
    w = h.wall((p0.x, p0.y), (p1.x, p1.y))
    if w.n.dot(Vector((v.x, v.y))) > 0:
        w = h.wall((p1.x, p1.y), (p0.x, p0.y))
    h.text(w, w.len / 2, z1 - 0.28, 0.3, "BEST4CARS", "Dark", 0.05, most=min(w.len - 0.4, 3.4))



# --------------------------------------------------------------------------------------------- parking house
def draw_parking(h, s):
    """Plot 1011867 beside FRANCE-TECH on Panónska cesta, from the 2026 Street View pictures: a
    dark-navy panelled block with a large Peugeot / 'NOVÝ RAD ELEKTROMOBILOV' billboard on the
    street wall, wire fence, a clipped hedge and a blue P parking sign. The open concrete decks,
    solar/green roof, P totem and barrier of the first draft are not in any picture."""
    p = plan(s, least=0.3)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    top = max(7.6, s["h"] - 0.35)
    h.shell("Navy", p, 0, top)
    walls = outer(h, p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("NavyDk", w, 0, w.len, 0, 0.35, 0.08)
        h.pane("NavyDk", w, 0, w.len, top - 0.28, top + 0.02, 0.14)
        kk = max(1, round(w.len / 1.9))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("NavySeam", w, ss - 0.025, ss + 0.025, 0.35, top - 0.28, 0.05)
        # small high windows / vents along the panel wall
        if w is not main and w.len > 6:
            for k in range(max(1, round(w.len / 7))):
                a = (k + 0.5) * w.len / max(1, round(w.len / 7))
                h.pane("NavySeam", w, a - 0.22, a + 0.22, top - 1.35, top - 0.65, 0.1)
    # the big Peugeot billboard on the main street wall
    bw = min(main.len - 2.0, 11.0)
    z0 = 2.1
    bh = min(top - 1.2, 4.6)
    a0 = main.len / 2 - bw / 2
    a1 = main.len / 2 + bw / 2
    h.pane("NavyDk", main, a0 - 0.15, a1 + 0.15, z0 - 0.15, z0 + bh + 0.15, 0.16)
    h.pane("Board", main, a0, a1, z0, z0 + bh, 0.21)
    h.text(main, (a0 + a1) / 2, z0 + bh - 1.15, 0.62, "PEUGEOT", "Dark", 0.26, most=bw * 0.45)
    h.text(main, (a0 + a1) / 2, z0 + bh - 1.75, 0.34, "NOVÝ RAD ELEKTROMOBILOV", "Dark", 0.26, most=bw - 0.7)
    # three car silhouettes across the billboard
    for k, mat in enumerate(("StripeBlue", "CladGreyDk", "GlassDk")):
        ca = a0 + 0.5 + k * (bw - 1.0) / 3
        cw = (bw - 1.0) / 3 - 0.25
        h.pane(mat, main, ca, ca + cw, z0 + 0.55, z0 + 1.55, 0.26)
        h.pane("Frame", main, ca + 0.15, ca + cw - 0.15, z0 + 1.0, z0 + 1.42, 0.28)
        h.pane("Dark", main, ca + 0.22, ca + 0.42, z0 + 0.22, z0 + 0.58, 0.27)
        h.pane("Dark", main, ca + cw - 0.42, ca + cw - 0.22, z0 + 0.22, z0 + 0.58, 0.27)
    h.text(main, (a0 + a1) / 2, z0 + 0.1, 0.24, "www.francetech.sk", "Dark", 0.26, most=bw * 0.5)
    flat_roof(h, p, top, seed=1867, vents=2, solar=0, green=False, rim=0.55)
    # wire fence poles and hedge strip along the pavement side
    lbox(h, "Hedge", c, u, v, -long * 0.44, long * 0.44, -wide * 0.5 - 1.15, -wide * 0.5 - 0.7, 0.04, 1.0)
    for k in range(9):
        aa = -long * 0.44 + k * long * 0.88 / 8
        q = c + u * aa + v * (-wide * 0.5 - 1.45)
        h.prism("Steel", h.ngon(4, 0.045, q.x, q.y, math.pi / 4), 0.04, 1.55)
    for zz in (0.55, 1.05, 1.5):
        p0 = c + u * (-long * 0.44) + v * (-wide * 0.5 - 1.45)
        p1 = c + u * (long * 0.44) + v * (-wide * 0.5 - 1.45)
        wf = h.wall((p0.x, p0.y), (p1.x, p1.y))
        h.pane("Steel", wf, 0, wf.len, zz - 0.025, zz + 0.025, 0.03)
    # blue square P sign on a pole at the corner
    q = c + u * (long * 0.44) + v * (-wide * 0.5 - 1.4)
    h.prism("Steel", h.ngon(6, 0.05, q.x, q.y), 0.04, 2.9)
    h.prism("P", h.ngon(4, 0.36, q.x, q.y, math.pi / 4), 2.5, 3.25)
    h.prism("P", h.ngon(4, 0.1, q.x, q.y, math.pi / 4), 3.25, 3.32)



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
    """Plot 1011812 on Jana Lajciaka, marked as a building site in OSM. The 2026 Street View
    picture looking west along the street shows **two tall concrete-frame apartment towers under
    construction** with tower cranes, not the low single-storey frame of the first draft. The
    site hoarding, gravel yard, site cabins, pallets and skip are kept; the two towers rise to
    about 51 m and 41 m with open floor slabs, columns, concrete cores, safety netting and two
    yellow tower cranes."""
    p = plan(s, least=0.3)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))

    def lp(a, b):
        q = c + u * a + v * b
        return (q.x, q.y)

    def rect(a, b, L, W, z0, z1, mat):
        h.prism(mat, [lp(a - L / 2, b - W / 2), lp(a + L / 2, b - W / 2), lp(a + L / 2, b + W / 2), lp(a - L / 2, b + W / 2)], z0, z1)

    # gravel yard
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

    def frame_tower(ac, bc, L, W, floors, fh=3.0):
        """A concrete apartment tower under construction: floor slabs, perimeter columns, a
        concrete core, starter walls on the lower floors, safety netting near the working floor."""
        top = 0.16 + floors * fh
        # concrete core, slightly off the middle
        core_a, core_b = ac - L * 0.08, bc + W * 0.06
        rect(core_a, core_b, min(5.5, L * 0.28), min(4.8, W * 0.3), 0.16, top + 1.2, "Concrete")
        # perimeter columns, full height
        ncol_a = max(2, round(L / 6.5))
        ncol_b = max(2, round(W / 6.0))
        for i in range(ncol_a + 1):
            aa = ac - L / 2 + L * i / ncol_a
            for bb in (bc - W / 2, bc + W / 2):
                rect(aa, bb, 0.42, 0.42, 0.16, top, "Concrete")
        for j in range(1, ncol_b):
            bb = bc - W / 2 + W * j / ncol_b
            for aa in (ac - L / 2, ac + L / 2):
                rect(aa, bb, 0.42, 0.42, 0.16, top, "Concrete")
        # floor slabs with a 0.5 m edge overhang
        for f in range(floors):
            z = 0.16 + (f + 1) * fh
            rect(ac, bc, L + 0.9, W + 0.9, z - 0.26, z, "ConcreteDk" if f % 3 == 0 else "Concrete")
        # some blockwork / starter walls on the lower four floors, so it reads as a building site
        for f in range(min(4, floors)):
            z0 = 0.16 + f * fh + 0.2
            rect(ac - L * 0.28, bc, 0.18, W * 0.62, z0, z0 + fh - 0.6, "Wall2")
            rect(ac + L * 0.24, bc + W * 0.12, L * 0.34, 0.18, z0, z0 + fh - 0.6, "Wall2")
        # blue safety netting on the street-facing side of the top three floors
        for f in range(max(0, floors - 3), floors):
            z0 = 0.16 + f * fh
            rect(ac, bc - W / 2 - 0.55, L + 0.6, 0.05, z0 + 0.15, z0 + fh - 0.1, "RubberBlue")
        # a few concrete pump pipes / material stacks on the top slab
        rect(ac + L * 0.22, bc + W * 0.2, 2.4, 1.6, top, top + 0.65, "ConcreteDk")
        return top

    L1, W1 = min(26.0, long * 0.36), min(19.0, wide * 0.46)
    L2, W2 = min(22.0, long * 0.31), min(16.0, wide * 0.38)
    a1, b1 = -long * 0.16, wide * 0.06
    a2, b2 = long * 0.13, -wide * 0.12
    top1 = frame_tower(a1, b1, L1, W1, 17, 3.0)   # ~51 m
    top2 = frame_tower(a2, b2, L2, W2, 13, 3.0)   # ~39 m

    def crane(ac, bc, top, jib=22.0, back=7.0):
        # climbing tower crane attached beside the core
        ca, cb = ac + L1 * 0.30, bc + W1 * 0.22 if ac < 0 else bc + W2 * 0.22
        rect(ca, cb, 1.3, 1.3, 0.16, 0.8, "CraneYellow")
        rect(ca, cb, 0.75, 0.75, 0.8, top + 11.0, "CraneYellow")
        # slewing unit, cab, jib and counter-jib
        zc = top + 11.0
        rect(ca, cb, 1.5, 1.5, zc, zc + 1.1, "CraneYellow")
        h.prism("CraneYellow", [lp(ca - jib * 0.22, cb - 0.38), lp(ca + jib, cb - 0.38), lp(ca + jib, cb + 0.38), lp(ca - jib * 0.22, cb + 0.38)], zc + 0.6, zc + 1.35)
        h.prism("ConcreteDk", [lp(ca - back, cb - 0.55), lp(ca - back + 3.0, cb - 0.55), lp(ca - back + 3.0, cb + 0.55), lp(ca - back, cb + 0.55)], zc + 0.3, zc + 1.5)
        h.prism("Concrete", [lp(ca - back * 0.75, cb - 0.3), lp(ca - back * 0.55, cb - 0.3), lp(ca - back * 0.55, cb + 0.3), lp(ca - back * 0.75, cb + 0.3)], zc - 0.4, zc + 0.3)
        h.prism("Dark", [lp(ca + 0.7, cb - 0.45), lp(ca + 1.7, cb - 0.45), lp(ca + 1.7, cb + 0.45), lp(ca + 0.7, cb + 0.45)], zc - 0.6, zc + 0.5)
        # counterweight blocks and the tie bars from the tower top
        for k in range(3):
            h.prism("ConcreteDk", [lp(ca - back + 0.2 + k * 0.9, cb - 0.7), lp(ca - back + 0.85 + k * 0.9, cb - 0.7), lp(ca - back + 0.85 + k * 0.9, cb + 0.7), lp(ca - back + 0.2 + k * 0.9, cb + 0.7)], zc + 0.2, zc + 1.15)
        # tower ties to the core
        for zz in range(2, int(top), 6):
            h.prism("Steel", [lp(ca - 0.12, cb), lp(ca - 0.12, cb + 0.12), lp(core_edge(a1, a2, ac), cb + 0.12), lp(core_edge(a1, a2, ac), cb)], zz - 0.08, zz + 0.08)
        # hoist rope and hook from the jib
        h.prism("Steel", [lp(ca + jib * 0.62 - 0.04, cb - 0.04), lp(ca + jib * 0.62 + 0.04, cb - 0.04), lp(ca + jib * 0.62 + 0.04, cb + 0.04), lp(ca + jib * 0.62 - 0.04, cb + 0.04)], zc - 8.0, zc + 0.7)
        h.prism("Dark", [lp(ca + jib * 0.62 - 0.18, cb - 0.18), lp(ca + jib * 0.62 + 0.18, cb - 0.18), lp(ca + jib * 0.62 + 0.18, cb + 0.18), lp(ca + jib * 0.62 - 0.18, cb + 0.18)], zc - 8.6, zc - 8.0)

    def core_edge(a1_, a2_, ac):
        return (a1_ if ac < 0 else a2_) * 0.9

    crane(a1, b1, top1, 23.0, 8.0)
    crane(a2, b2, top2, 19.0, 7.0)

    # site cabins, pallets and a skip near the gate
    fl, fw = L1, W1
    for k in range(2):
        q = c + u * (-long * 0.05 + k * 3.4) - v * (wide * 0.40)
        h.prism("White" if k % 2 == 0 else "ClinicBlue", [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-1.5, -1.1), (1.5, -1.1), (1.5, 1.1), (-1.5, 1.1))], 0.16, 2.55)
        h.prism("Trim", [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-1.6, -1.2), (1.6, -1.2), (1.6, 1.2), (-1.6, 1.2))], 2.55, 2.68)
        w = h.wall((q.x - u.x * 1.5 - v.x * 1.11, q.y - u.y * 1.5 - v.y * 1.11), (q.x + u.x * 1.5 - v.x * 1.11, q.y + u.y * 1.5 - v.y * 1.11))
        if w.n.dot(Vector((-v.x, -v.y))) < 0:
            w = h.wall((q.x + u.x * 1.5 - v.x * 1.11, q.y + u.y * 1.5 - v.y * 1.11), (q.x - u.x * 1.5 - v.x * 1.11, q.y - u.y * 1.5 - v.y * 1.11))
        h.pane("Glass", w, w.len / 2 - 0.6, w.len / 2 + 0.6, 1.25, 2.0, 0.03)
        h.pane("Dark", w, 0.5, 1.2, 0.16, 2.05, 0.03)
    for k in range(4):
        q = c + u * (-long * 0.34 + k * 1.3) - v * (wide * 0.32)
        h.prism("WoodPlay" if k % 2 else "White", [(q.x + u.x * a + v.x * b, q.y + u.y * a + v.y * b) for a, b in ((-0.55, -0.45), (0.55, -0.45), (0.55, 0.45), (-0.55, 0.45))], 0.16, 0.16 + 0.5 + 0.12 * (k % 2))
    qs = c + u * (long * 0.28) - v * (wide * 0.38)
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
    """Plot 1009994 (P+R Jasovská on the map) is an open grassy meadow beside the railway in the
    2026 Street View coverage: rough grass with wildflower patches, a worn gravel footpath, a
    post-and-wire fence along the road and a few young trees and bushes. The solar carports,
    asphalt bays, P+R totem, ticket machine and bike shelter of the first draft are not built
    there and have been removed."""
    p = plan(s, least=0.3)
    c, u, v, long, wide = local(p)
    L, W = min(long, 150), min(wide, 110)
    # rough meadow surface with lighter mown patches
    h.prism("Meadow", [tuple(q) for q in list(p.exterior.coords)[:-1]], 0.02, 0.08)
    for k in range(10):
        aa = -L * 0.38 + (k * 0.76 / 9) * L
        bb = -W * 0.26 + (((k * 5) % 7) / 6) * W * 0.5
        la, lb = 2.5 + (k % 3) * 1.2, 1.6 + (k % 2) * 1.0
        pts = [(c.x + u.x * (aa + da) + v.x * (bb + db), c.y + u.y * (aa + da) + v.y * (bb + db)) for da, db in ((-la, -lb), (la, -lb * 0.8), (la * 0.9, lb), (-la * 0.8, lb * 0.9))]
        h.prism("MeadowLt" if k % 2 else "Tree", pts, 0.08, 0.095)
    # worn gravel footpath crossing the meadow towards the railway
    lbox(h, "Path", c, u, v, -L * 0.42, L * 0.42, -1.1, 1.1, 0.05, 0.12)
    lbox(h, "Gravel", c, u, v, -L * 0.42, L * 0.42, -1.0, 1.0, 0.12, 0.135)
    # post-and-wire fence along the road edge (the -v side)
    fb = -W * 0.44
    for k in range(12):
        aa = -L * 0.42 + k * L * 0.84 / 11
        q = c + u * aa + v * fb
        h.prism("WoodPlayDk", h.ngon(4, 0.055, q.x, q.y), 0.06, 1.15)
    for zz in (0.45, 0.78, 1.08):
        lbox(h, "Steel", c, u, v, -L * 0.42, L * 0.42, fb - 0.015, fb + 0.015, zz - 0.015, zz + 0.015)
    # a few trees and low bushes, mostly along the road edge and the ends
    for k, (aa, bb, sc) in enumerate(((-L * 0.34, fb + 2.0, 0.9), (-L * 0.24, fb + 1.4, 0.7), (-L * 0.12, fb + 2.2, 0.8),
                                      (L * 0.08, fb + 1.8, 0.75), (L * 0.22, fb + 2.0, 0.85), (L * 0.34, fb + 1.5, 0.7),
                                      (-L * 0.38, W * 0.2, 0.8), (L * 0.3, W * 0.24, 0.9))):
        ltree(h, c, u, v, aa, bb, 0.08, sc, leaf="Tree" if k % 2 else "TreeLt")
    for k in range(6):
        aa = -L * 0.36 + k * L * 0.13
        bb = fb + 1.0 + (k % 2) * 2.2
        lbox(h, "Hedge", c, u, v, aa - 0.6, aa + 0.6, bb - 0.4, bb + 0.4, 0.08, 0.55)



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
    """Service building 1011880 and the small service hut 1011892, from the 2026 Street View
    picture on Jasovska: plain cream/white rendered walls with a broad dark grey-brown band under
    the roof, sparse small high windows/vents, one roller/doors and a flat roof. The first draft's
    two rows of ribbon glazing and solar panels are not in the picture."""
    p = plan(s, least=0.2)
    top = max(5.2, s["h"] - 0.35)
    h.shell("Wall", p, 0, top)
    main = max(outer(h, p), key=lambda q: q.len)
    for w in outer(h, p):
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.45, 0.08)
        h.pane("BandDark", w, 0, w.len, top - 1.15, top - 0.1, 0.14)
        h.pane("Trim", w, 0, w.len, top - 0.1, top + 0.03, 0.18)
        if w is main:
            continue
        if w.len > 4.5:
            n = max(1, round(w.len / 6.0))
            for i in range(n):
                a = (i + 0.5) * w.len / n
                # small square high window / louvre under the band
                h.pane("Frame", w, a - 0.45, a + 0.45, top - 2.25, top - 1.45, 0.1)
                h.pane("GlassDk", w, a - 0.36, a + 0.36, top - 2.16, top - 1.54, 0.13)
                h.pane("Frame", w, a - 0.03, a + 0.03, top - 2.16, top - 1.54, 0.16)
        else:
            h.pane("Frame", w, 0.35, w.len - 0.35, 1.0, 2.2, 0.1)
            h.pane("GlassDk", w, 0.43, w.len - 0.43, 1.08, 2.12, 0.13)
    sc = main.len / 2
    # glazed entrance / door and one roller shutter on the main front
    h.pane("Frame", main, sc - 0.95, sc + 0.95, 0.0, 2.35, 0.16)
    h.pane("GlassDk", main, sc - 0.82, sc + 0.82, 0.08, 2.22, 0.2)
    h.pane("Frame", main, sc - 0.04, sc + 0.04, 0.08, 2.22, 0.23)
    if main.len > 8:
        a = sc + main.len * 0.22
        h.pane("Plinth", main, a - 0.05, a + min(3.0, main.len * 0.18), 0.0, 2.5, 0.16)
        h.pane("Seam", main, a, a + min(2.9, main.len * 0.18 - 0.1), 0.08, 2.4, 0.2)
    flat_roof(h, p, top, seed=s["id"], vents=1, solar=0, green=False, rim=0.5)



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
