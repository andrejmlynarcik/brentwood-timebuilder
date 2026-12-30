"""Pubs, garages, car dealers and petrol stations of Bratislava's west districts (Karlova Ves,
Dúbravka and Devín), each on its real plot and with its name on the model.

Usage: blender --background --python tools/blender/bratislava/west_trades.py -- <out folder> [kinds...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses are in docs/build/west-trades.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    HERE
except NameError:
    pass
sys.path.insert(0, HERE)
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export  # noqa: E402
from mlynske import COLOURS as BASE, GLOW, homes, plot_shape  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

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
    **BASE,
    "Board": "f4f2ec", "SignRed": "c8102e", "Navy": "1d3557", "Gold": "d8aa3a", "FasciaRed": "b02a2a",
    "FasciaBlue": "1f4e8c", "FasciaYellow": "e8b93a", "FasciaGreen": "2f6b48", "PubGreen": "335c46",
    "PubRed": "8f2b2b", "PubWall": "e7dcc2", "PubCream": "eadfc9", "PubBlue": "33556b", "PubOchre": "d9b36a",
    "Wood": "6a4028", "WoodDk": "3b281b", "GlassWarm": "6b533a", "DoorDark": "2e3336", "WallGrey": "d9d9d5",
    "WhitePanel": "e4e3df", "WallWarm": "e9e5db", "ShopCool": "a9c8d6", "SlovnaftBlue": "1f4f9a",
    "OmvBlue": "1f5fa8", "OrlenRed": "c8202f", "ShellYellow": "f4c400", "PubTrim": "d8cdb8",
    "Steel": "7c858a", "SteelDk": "3f474b",
}
TRADE_GLOW = {**GLOW, "Gold": 0.15, "GlassWarm": 0.3, "Letters": 0.38}

# (plot id, name shown in places.ts and on the model, block of flats with the pub on its ground floor)
PUBS = [
    (1050808, "Bar Maják", False), (1049253, "Budvar bar", False), (1053780, "Coliba Pub", False),
    (1050216, "Duna Pub", False), (1051789, "Explorer Beer Pub", False), (1049336, "Hospoda Konečná", False),
    (1048108, "Jakšo Pub", False), (1053082, "Karloveská Klubovňa", False), (1047410, "Len tak", False),
    (1054427, "Mlyn Klepáč", False), (1053304, "Palmyra", False), (1051196, "U Aďa", False),
    (1048588, "U paviána", False), (1047481, "Dúbravská piváreň 1", False),
    (1053101, "Paleta Karloveská Vináreň", False), (1042834, "Devínsky ríbezlák", False),
    (1048605, "Caffe Bar Pohoda", False),
    (1050123, "Eagle's Pub & Restaurant", True), (1050731, "Long Pub", True), (1050721, "Na Jedno", True),
    (1045643, "Nakopci", True), (1050621, "Piváreň Lajko", True), (1053107, "Pilula Pub", True),
    (1047493, "Slonik PUB", True), (1047510, "Sódička.sk", True), (1051219, "Hostinec CORAL", True),
]

GARAGES = [
    (1052780, "365servis.sk"), (1052867, "AZ pneu"), (1048762, "Autoklinik"), (1050479, "Autoservis VR"),
    (1051731, "Autoslužby JZ"), (1043793, "Car repair Weigl"), (1050393, "Infinitydrive servis"),
    (1045823, "Opravy a renovacie motorov"), (1050387, "PAMM servis"), (1050715, "Skimex Europe"),
    (1052831, "Group M"), (1052864, "DEKRA Slovensko"),
]

# (plot id, name in places.ts, lettering on the showroom)
DEALERS = [
    (1052834, "Audi Centrum Bratislava", "AUDI CENTRUM"), (1048841, "Volkswagen Hílek", "VOLKSWAGEN HÍLEK"),
    (1048480, "Todos Bratislava", "TODOS"), (1053517, "LADA Slovakia", "LADA"),
    (1051833, "Optim Auto", "OPTIM AUTO"), (1048793, "VašeAuto", "VAŠEAUTO"),
    (1052838, "Fusicars, s.r.o.", "FUSICARS"),
]

# (plot id, name in places.ts, sign on canopy, fascia colour, lettering colour)
FUELS = [
    (1053029, "Slovnaft", "SLOVNAFT", "Board", "SlovnaftBlue"), (1048488, "Slovnaft", "SLOVNAFT", "Board", "SlovnaftBlue"),
    (1050097, "Slovnaft", "SLOVNAFT", "Board", "SlovnaftBlue"), (1052822, "OMV", "OMV", "OmvBlue", "Letters"),
    (1052826, "Orlen", "ORLEN", "OrlenRed", "Letters"), (1053150, "Shell", "SHELL", "ShellYellow", "SignRed"),
]

PUB_WALLS = ["PubWall", "PubCream", "PubOchre", "PubBlue", "PubGreen"]
PUB_BOARDS = ["Board", "PubRed", "PubGreen", "Navy"]
PUB_LETTERS = ["Letters", "Gold"]


def P(c, u, v, a, b, z=0.0):
    q = c + u * a + v * b
    return (q.x, q.y, z)


def abox(h, mat, c, u, v, a0, a1, b0, b1, z0, z1):
    at = c + u * ((a0 + a1) / 2) + v * ((b0 + b1) / 2)
    h.block(mat, (at.x, at.y), u, abs(a1 - a0), abs(b1 - b0), z0, z1)


def wall_ab(h, c, u, v, a0, b0, a1, b1):
    q0, q1 = P(c, u, v, a0, b0), P(c, u, v, a1, b1)
    return h.wall((q0[0], q0[1]), (q1[0], q1[1]))


def text_fit(h, w, z0, z1, word, mat, d, most=None, size=None):
    m = w.len / 2
    hh = size if size else min((z1 - z0) * 0.62, 0.62)
    h.text(w, m, z0 + ((z1 - z0) - hh) / 2, hh, word, mat, d, most=most if most else w.len - 1.4)


def hanging_sign(h, w, name, z, board="Board", letter="SignRed"):
    """A small sign on an iron bracket, square to the wall near one end."""
    s0 = min(1.4, w.len * 0.2)
    q0 = w.p(s0, z + 0.48, 0.06)
    at = Vector(w.p(s0, z + 0.48, 0.72)[:2])
    h.block("Iron", (q0[0] + w.n.x * 0.45, q0[1] + w.n.y * 0.45), w.n, 0.9, 0.07, z + 0.4, z + 0.48)
    h.block(board, (at.x, at.y), w.n, 1.25, 0.1, z - 0.38, z + 0.42)
    # a simple painted symbol strip rather than a logo
    for k in range(3):
        h.block(letter, (at.x + w.n.x * (0.66 + k * 0.1), at.y + w.n.y * (0.66 + k * 0.1)), w.n, 0.07, 0.07, z - 0.2 + k * 0.18, z - 0.08 + k * 0.18)


def pub(h, s, pid, name, block):
    p = plan(s)
    wall = PUB_WALLS[pid % len(PUB_WALLS)] if not block else ["WallWarm", "Panel", "PubCream"][pid % 3]
    if block:
        homes(h, s, wall=wall, trim="Trim", glass="Glass", rail="GlassPale", storey=3.2, ground=4.0, bay=3.1, seed=pid % 97, vents=3, every=2, slab=True)
        top = s["h"] - 0.9
    else:
        top = max(3.9, min(s["h"] - 0.5, 11.0))
        h.shell(wall, p, 0, top)
        for w in outer(h, p):
            if w.len < 2:
                continue
            h.pane("Plinth", w, 0, w.len, 0, 0.65, 0.06)
            h.pane("Trim", w, 0, w.len, top - 0.34, top, 0.12)
            # upper storeys
            f = 0
            while 4.45 + f * 2.85 + 1.5 < top - 0.5:
                z0 = 4.45 + f * 2.85
                n = max(1, round((w.len - 1.0) / 3.4))
                bw = (w.len - 1.0) / n
                for i in range(n):
                    a, b = 0.5 + i * bw + 0.55, 0.5 + (i + 1) * bw - 0.55
                    if b - a < 0.6:
                        continue
                    h.pane("Trim", w, a - 0.12, b + 0.12, z0 - 0.12, z0 + 1.62, 0.06)
                    h.pane("Frame", w, a, b, z0, z0 + 1.5, 0.09)
                    h.pane("Glass", w, a + 0.09, (a + b) / 2 - 0.04, z0 + 0.09, z0 + 1.41, 0.11)
                    h.pane("Glass", w, (a + b) / 2 + 0.04, b - 0.09, z0 + 0.09, z0 + 1.41, 0.11)
                f += 1
        roof(h, p, top, rim=0.55)
        plant(h, p, top, pid % 97, vents=2, lights=0, solar=0)
    # pub frontage on the longest wall
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len < 3.0:
        return
    zf1 = 3.7 if block else min(top - 0.32, 3.7)
    zf0 = zf1 - 0.82
    # dark timber ground-floor surround and windows/doors
    a0, a1 = 0.55, w.len - 0.55
    h.pane("WoodDk", w, a0, a1, 0.05, zf0 - 0.06, 0.09)
    nb = max(1, round((a1 - a0) / 3.2))
    bw = (a1 - a0) / nb
    door_bay = nb // 2
    for i in range(nb):
        a, b = a0 + i * bw + 0.22, a0 + (i + 1) * bw - 0.22
        if i == door_bay and nb > 1:
            h.pane("Wood", w, a, b, 0.08, zf0 - 0.2, 0.12)
            h.pane("GlassWarm", w, a + 0.15, b - 0.15, 1.0, zf0 - 0.35, 0.14)
            h.pane("Gold", w, b - 0.42, b - 0.35, 1.1, 1.35, 0.16)
        elif i == 0 and nb == 1:
            h.pane("Wood", w, a, a + 0.85, 0.08, zf0 - 0.2, 0.12)
            h.pane("Gold", w, a + 0.72, a + 0.79, 1.1, 1.35, 0.16)
            h.pane("Wood", w, a + 1.0, b, zf0 - 0.25, zf0 - 0.1, 0.12)
            h.pane("GlassWarm", w, a + 1.05, b - 0.1, 0.95, zf0 - 0.3, 0.14)
        else:
            h.pane("Wood", w, a, b, zf0 - 0.25, zf0 - 0.1, 0.12)
            h.pane("Wood", w, a, b, 0.1, 0.65, 0.11)
            h.pane("Wood", w, a, a + 0.1, 0.65, zf0 - 0.25, 0.12)
            h.pane("Wood", w, b - 0.1, b, 0.65, zf0 - 0.25, 0.12)
            h.pane("Wood", w, (a + b) / 2 - 0.045, (a + b) / 2 + 0.045, 0.65, zf0 - 0.25, 0.13)
            h.pane("GlassWarm", w, a + 0.1, (a + b) / 2 - 0.045, 0.65, zf0 - 0.25, 0.145)
            h.pane("GlassWarm", w, (a + b) / 2 + 0.045, b - 0.1, 0.65, zf0 - 0.25, 0.145)
    # fascia board with the pub's name
    board = PUB_BOARDS[pid % len(PUB_BOARDS)]
    letter = PUB_LETTERS[pid % len(PUB_LETTERS)]
    h.pane("PubTrim", w, 0.36, w.len - 0.36, zf0 - 0.08, zf1 + 0.1, 0.12)
    h.pane(board, w, 0.5, w.len - 0.5, zf0 + 0.02, zf1, 0.16)
    text_fit(h, w, zf0 + 0.02, zf1, name, letter, 0.22, most=w.len - 1.5)
    # small striped awning over the pub front
    h.face("PubRed" if pid % 2 else "PubGreen", [w.p(a0, zf0 - 0.06, 0.12), w.p(a1, zf0 - 0.06, 0.12), w.p(a1, zf0 - 0.4, 0.95), w.p(a0, zf0 - 0.4, 0.95)], (0, 0, 1))
    hanging_sign(h, w, name, zf1 + 0.45, board=board, letter=letter)


def garage(h, s, pid, name):
    p = plan(s)
    if s["h"] > 9.5:
        homes(h, s, wall="Panel", trim="Trim", glass="Glass", rail="GlassPale", storey=3.2, ground=4.1, bay=3.2, seed=pid % 97, vents=3, every=3, slab=True)
        top = s["h"] - 0.9
    else:
        top = max(3.9, min(s["h"] - 0.55, 7.5))
        wall = ["WallGrey", "Panel", "WhitePanel"][pid % 3]
        h.shell(wall, p, 0, top)
        for w in outer(h, p):
            if w.len < 2:
                continue
            h.pane("Plinth", w, 0, w.len, 0, 0.62, 0.06)
            h.pane("Seam", w, 0, w.len, top - 0.6, top - 0.35, 0.1)
            h.pane("Trim", w, 0, w.len, top - 0.3, top, 0.14)
        roof(h, p, top, rim=0.6)
        plant(h, p, top, pid % 97, vents=2, lights=0, solar=0)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len < 3:
        return
    zf1 = 3.75 if s["h"] > 9.5 else min(top - 0.3, 3.75)
    zf0 = zf1 - 0.8
    a0, a1 = 0.55, w.len - 0.55
    nb = max(1, min(2, round((a1 - a0) / 7.0)))
    bw = (a1 - a0) / nb
    for i in range(nb):
        a, b = a0 + i * bw + 0.25, a0 + (i + 1) * bw - 0.25
        if i == nb - 1 and b - a > 2.0 and nb > 1:
            b -= 1.4
            # office door and window at the side
            h.pane("Trim", w, b + 1.55, b + 1.75, 0.08, 2.5, 0.1)
            h.pane("DoorDark", w, b + 1.2, b + 2.2, 0.08, 2.35, 0.12)
            h.pane("Glass", w, b + 0.3, b + 1.0, 1.0, 2.35, 0.12)
        h.pane("Trim", w, a - 0.16, b + 0.16, 0.05, zf0 - 0.08, 0.1)
        h.pane("DoorDark", w, a, b, 0.06, zf0 - 0.22, 0.12)
        k = max(3, round((zf0 - 0.22) / 0.55))
        for j in range(1, k):
            z = 0.06 + (zf0 - 0.28) * j / k
            h.pane("SteelDk", w, a + 0.04, b - 0.04, z - 0.025, z + 0.025, 0.135)
    board = "Board" if pid % 3 else "FasciaBlue"
    letter = "SignRed" if board == "Board" else "Letters"
    h.pane("PubTrim", w, 0.4, w.len - 0.4, zf0 - 0.08, zf1 + 0.08, 0.14)
    h.pane(board, w, 0.55, w.len - 0.55, zf0 + 0.02, zf1, 0.18)
    text_fit(h, w, zf0 + 0.02, zf1, name, letter, 0.24, most=w.len - 1.6)
    # red and white workshop stripes at the edge of the fascia
    for s0 in (0.6, w.len - 1.3):
        h.pane("SignRed", w, s0, s0 + 0.7, zf0 + 0.02, zf1, 0.21)
        h.pane("Board", w, s0 + 0.35, s0 + 0.7, zf0 + 0.02, zf1, 0.23)


def dealer(h, s, pid, name, sign):
    p = plan(s)
    top = max(3.9, min(s["h"] - 0.5, 7.3))
    h.shell("GlassBlue", p, 0, top)
    for w in outer(h, p):
        if w.len < 2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.7, 0.07)
        h.pane("Trim", w, 0, w.len, top - 0.42, top + 0.06, 0.14)
        n = max(2, round(w.len / 4.6))
        for i in range(n + 1):
            ss = min(w.len, max(0.0, w.len * i / n))
            h.pane("Trim", w, max(0.0, ss - 0.15), min(w.len, ss + 0.15), 0.7, top - 0.42, 0.12)
        h.pane("Trim", w, 0, w.len, 2.78, 3.12, 0.11)
        # dark glass sill and a strip of showroom light
        h.pane("GlassDk", w, 0.25, w.len - 0.25, 0.8, 1.15, 0.1)
    roof(h, p, top, rim=0.7)
    plant(h, p, top, pid % 97, vents=2, lights=0, solar=0)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len < 3:
        return
    bw = min(w.len - 1.2, max(7.0, len(sign) * 0.8 + 2.2))
    s0, s1 = w.len / 2 - bw / 2, w.len / 2 + bw / 2
    z0, z1 = top - 1.42, top - 0.45
    h.pane("Navy", w, s0 - 0.12, s1 + 0.12, z0 - 0.1, z1 + 0.1, 0.18)
    h.pane("Board", w, s0, s1, z0, z1, 0.22)
    text_fit(h, w, z0, z1, sign, "SignRed" if pid % 2 else "Navy", 0.27, most=bw - 0.6)
    # a tall brand pylon at one end of the forecourt
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    q = c - u * (long * 0.40) - v * (wide * 0.30)
    h.block("Navy", (q.x, q.y), u, 0.35, 0.35, 0, 5.2)
    h.block("Board", (q.x, q.y), u, 1.6, 0.18, 4.2, 5.3)
    h.block("SignRed" if pid % 2 else "Navy", (q.x, q.y), u, 1.25, 0.2, 4.42, 5.08)


def fuel(h, s, pid, name, sign, fascia, letters):
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # canopy: brand fascia under a pale top, on the real plot outline
    h.shell(fascia, p, 4.12, 4.6)
    h.shell("Trim", p, 4.6, 5.02)
    h.lid("Trim", p, 5.02)
    for a, b in ((-0.37 * long, -0.32 * wide), (-0.37 * long, 0.32 * wide), (0.03 * long, -0.32 * wide), (0.03 * long, 0.32 * wide)):
        q = c + u * a + v * b
        h.block("Steel", (q.x, q.y), u, 0.38, 0.38, 0.02, 4.12)
    # shop at the back of the canopy (a = +0.12 .. +0.45 long)
    a0, a1, b0, b1 = 0.12 * long, 0.45 * long, -0.29 * wide, 0.29 * wide
    abox(h, "WhitePanel", c, u, v, a0, a1, b0, b1, 0.02, 3.05)
    abox(h, "Plinth", c, u, v, a0 - 0.06, a1 + 0.06, b0 - 0.06, b1 + 0.06, 0.02, 0.6)
    abox(h, "Trim", c, u, v, a0 - 0.08, a1 + 0.08, b0 - 0.08, b1 + 0.08, 2.95, 3.15)
    wf = wall_ab(h, c, u, v, a0 - 0.05, b1, a0 - 0.05, b0)
    h.pane("Frame", wf, 0.5, wf.len - 0.5, 0.95, 2.6, 0.08)
    h.pane("ShopCool", wf, 0.65, wf.len - 0.65, 1.05, 2.5, 0.11)
    k = max(2, round((wf.len - 1.3) / 1.7))
    for i in range(1, k):
        ss = 0.65 + (wf.len - 1.3) * i / k
        h.pane("Frame", wf, ss - 0.06, ss + 0.06, 1.05, 2.5, 0.13)
    # brand sign on the shop front and on the canopy fascia
    h.pane("Board", wf, wf.len / 2 - 2.3, wf.len / 2 + 2.3, 2.62, 3.05, 0.16)
    text_fit(h, wf, 2.62, 3.05, sign, "SignRed", 0.22, most=4.2, size=0.34)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 4.0:
        bw = min(w.len - 1.2, max(4.5, len(sign) * 0.72 + 1.8))
        s0, s1 = w.len / 2 - bw / 2, w.len / 2 + bw / 2
        h.pane("Board", w, s0, s1, 4.2, 4.93, 0.13)
        text_fit(h, w, 4.2, 4.93, sign, "SignRed" if fascia == "Board" else letters, 0.2, most=bw - 0.5, size=0.55)
    # two pump islands
    for sb in (-1, 1):
        b = sb * 0.17 * wide
        a = -0.18 * long
        abox(h, "Plinth", c, u, v, a - 0.75, a + 0.75, b - 1.15, b + 1.15, 0.02, 0.14)
        abox(h, fascia, c, u, v, a - 0.32, a + 0.32, b - 0.8, b - 0.28, 0.14, 1.95)
        abox(h, fascia, c, u, v, a - 0.32, a + 0.32, b + 0.28, b + 0.8, 0.14, 1.95)
        abox(h, "Board", c, u, v, a - 0.34, a + 0.34, b - 0.84, b + 0.84, 1.95, 2.17)
        abox(h, "Navy", c, u, v, a - 0.35, a + 0.35, b - 0.6, b + 0.6, 1.45, 1.78)
        abox(h, "SteelDk", c, u, v, a - 0.48, a - 0.32, b - 0.78, b - 0.66, 0.9, 1.4)
        abox(h, "SteelDk", c, u, v, a - 0.48, a - 0.32, b + 0.66, b + 0.78, 0.9, 1.4)
    # price totem near the entrance
    q = c - u * (0.44 * long) + v * (0.34 * wide)
    h.block("Steel", (q.x, q.y), u, 0.3, 0.3, 0.02, 4.6)
    h.block(fascia, (q.x, q.y), u, 1.55, 0.22, 3.7, 5.4)
    h.block("Board", (q.x, q.y), u, 1.2, 0.24, 4.0, 5.1)


BUILD = {"pub": (PUBS, pub), "garage": (GARAGES, garage), "dealer": (DEALERS, dealer), "fuel": (FUELS, fuel)}


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for kind in ("pub", "garage", "dealer", "fuel"):
        if ONLY and kind not in ONLY:
            continue
        rows, build = BUILD[kind]
        for row in rows:
            pid = row[0]
            bpy.ops.wm.read_factory_settings(use_empty=True)
            s = plot_shape(pid)
            print("#", kind, pid, row[1], s["h"], s["k"], s.get("n"))
            h = House(**COLOURS)
            build(h, s, *row)
            export(h, f"ba_{pid}", s["c"], OUT, TRADE_GLOW)


if __name__ == "__main__":
    main()
