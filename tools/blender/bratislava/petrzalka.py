"""Tyršovo námestie and the high-rise cluster along Einsteinova in Petržalka, Bratislava.

Landmarks with their own model and card: Tyršovo námestie (plot 1012486, the riverside square
with its parking, promenade, beach and bus stop), the Einsteinova Business Center tower
(1012506), Spectrum Tower (1012465), Fuxova Residences (1012474) and Vodotika (1014139).
Also drawn here as ordinary hand-made models (keyed by plot id, no card): the rest of the
Einsteinova Business Center block, the long white office slab (1012453), the low entrance
pavilion (1012507) and the Polyfunkčný dom Krasovského 13 (1012524).

Usage: blender --background --python tools/blender/bratislava/petrzalka.py -- <raw folder> [names...]
Then compress each raw ba_*.glb with gltf-transform optimize --compress meshopt into public/models
and run register.py. Sources and guesses: docs/build/petrzalka.md.
"""
import glob
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import outer, plan, plant  # noqa: E402
from kit import House, export  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# --------------------------------------------------------------------------------------------- palette
COLOURS = dict(
    White="f2efe8", Wall="ece6d9", Wall2="d7cdbb", Panel="dcd7cb", PanelDk="b3aea2", Trim="f6f3ec",
    Frame="fbf8f1", FrameDk="8a959b", Steel="9aa3a8", Metal="7c878c", Dark="262c30", Iron="394146",
    Glass="3a596d", GlassDk="233847", GlassBlue="6c96ad", GlassLt="a4c5d6", Shop="4e7588", ShopCool="a8cad7",
    Accent="df8a3d", Orange="e28b3d", Terracotta="b96a4b", Brick="a65d45", Roof="757c7f", Flat="898e8e",
    Vent="a9adaa", Solar="2f4457", Gold="d2a544", Red="b93b33", Yellow="e5c25a", Green="5c8a52",
    Leaf="4c7c49", LeafLt="6b9a58", LeafDk="3c6640", Trunk="5f4735", Grass="7d9d64", Grass2="8eac70",
    Pave="cdc6b6", Pave2="c0b7a4", PaveDk="9c9688", Asphalt="6f7476", Asphalt2="7a7f81", Line="f0ede4",
    Sand="d9caa5", Sand2="cbb98f", Wood="95724f", WoodDk="5f4832", WoodLt="b99364", Pink="e7a3b5",
    PastelBlue="a3c2d8", PastelGreen="aac9a3", PastelYellow="ebd58c", PastelPeach="edb48a", Lilac="c4b1d1",
    Lamp="f7e7b0", SignBlue="1f4d7a", SignRed="c8102e", SignGreen="2f7a4f", Board="f6f3ec", Door="596367",
    DoorDk="3e474b", Water="6ea3b8", Net="e9ebe7", Skin="e2b592", Cloth1="d05a4a", Cloth2="4f7d9e",
    Cloth3="e2b33c", Cloth4="5d8a55", Terra="c98563", Trousers="2c3440", Thatch="c8a164", Plinth="918b7e",
)
GLOW = {
    "Glass": 0.04, "GlassDk": 0.03, "GlassBlue": 0.05, "GlassLt": 0.04, "Shop": 0.16, "ShopCool": 0.18,
    "White": 0.03, "Lamp": 0.9, "SignRed": 0.07, "SignBlue": 0.05, "Letters": 0.18, "Board": 0.03,
    "Water": 0.08, "Accent": 0.03, "Orange": 0.03, "Yellow": 0.04,
}

PLOTS = {}


def load_plots():
    if PLOTS:
        return PLOTS
    for f in glob.glob(os.path.join(REPO, "public", "data", "bratislava", "tiles", "*_*.json")):
        if f.endswith("index.json"):
            continue
        for p in json.load(open(f, encoding="utf8"))["plots"]:
            PLOTS[p["id"]] = p
    return PLOTS


def plot_shape(pid):
    p = load_plots()[pid]
    return {"c": p["c"], "h": p["h"], "a": p["a"], "k": p["k"], "y": p.get("y"), "n": p.get("n"), "g": [p["g"]]}


def hsh(*a):
    """A small deterministic hash for choosing colours and patterns."""
    x = 12345
    for v in a:
        x = (x * 1103515 + int(v) * 12347 + 1013904223) & 0x7FFFFFFF
    return x


def sign(h, w, s, z, high, word, mat="Board", letters="SignBlue", wide=None, d=0.14):
    if not word:
        return
    wide = wide or min(w.len - 1.2, max(len(word) * high * 0.58 + 1.2, high * 3.0))
    if wide > w.len - 0.2:
        wide = max(0.5, w.len - 0.2)
    if w.len < wide + 0.2:
        return
    h.pane(mat, w, s - wide / 2, s + wide / 2, z, z + high, d)
    h.text(w, s, z + high * 0.18, high * 0.68, word, letters, d + 0.04, most=wide - 0.8)


def windows_row(h, w, z0, z1, step=3.2, ww=1.5, glass="GlassDk", frame="Frame", edge=1.0, d=0.06, divide=True):
    if w.len < 2 * edge + 0.7:
        return
    n = max(1, int((w.len - 2 * edge) / step))
    for i in range(n):
        s = edge + (w.len - 2 * edge) * (i + 0.5) / n
        h.pane(frame, w, s - ww / 2 - 0.12, s + ww / 2 + 0.12, z0 - 0.10, z1 + 0.12, d)
        h.pane(glass, w, s - ww / 2, s + ww / 2, z0, z1, d + 0.03)
        if divide and ww > 0.8:
            h.pane(frame, w, s - 0.045, s + 0.045, z0, z1, d + 0.055)


def glass_band(h, w, z0, z1, glass, mull=1.8, mull_mat="FrameDk", d=0.07, rail=0.09):
    """A ribbon of curtain-wall glazing with slim mullions."""
    h.pane(glass, w, 0.05, w.len - 0.05, z0, z1, d)
    n = max(1, int(w.len / mull))
    for i in range(n + 1):
        s = min(w.len - 0.03, max(0.03, w.len * i / n))
        h.pane(mull_mat, w, max(0, s - rail), min(w.len, s + rail), z0, z1, d + 0.03)
    mid = (z0 + z1) / 2
    h.pane(mull_mat, w, 0, w.len, mid - 0.04, mid + 0.04, d + 0.025)


def rounded_rect(x0, x1, y0, y1, r=1.5, n=4):
    """A rectangle with quarter-round corners (counter-clockwise)."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)):
        for i in range(n + 1):
            a = a0 + (math.pi / 2) * i / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ============================================================================ Einsteinova Business Center tower
def tower_ebc(h, s):
    """The dark glass office tower of the Einsteinova Business Center (Krasovského 14, 2018):
    18 floors of blue-grey curtain wall with pale floor bands, a recessed glazed lobby and a
    flat roof with plant."""
    p = plan(s)
    Z = 55.4
    h.shell("GlassDk", p, 0, Z)
    walls = h.walls(p)
    G = 4.8
    F = (Z - G) / 14.0
    for w in walls:
        if w.len < 1.0:
            continue
        # recessed double-height lobby with dark piers and a slim canopy
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.05)
        n = max(1, round(w.len / 4.4))
        for i in range(n):
            a, b = w.len * i / n + 0.35, w.len * (i + 1) / n - 0.35
            h.pane("Frame", w, a - 0.08, b + 0.08, 0.45, G - 0.35, 0.05)
            h.pane("ShopCool" if i % 2 == 0 else "Shop", w, a, b, 0.55, G - 0.45, 0.08)
            mid = (a + b) / 2
            h.pane("Dark", w, mid - 0.07, mid + 0.07, 0.55, G - 0.45, 0.11)
        h.pane("Dark", w, 0, w.len, G - 0.45, G, 0.12)
        h.pane("Steel", w, 0, w.len, G - 0.12, G + 0.06, 0.32)
        # curtain wall: each floor a band of glass, then slim mullions and a pale spandrel
        nb = max(2, int(w.len / 1.9))
        for f in range(14):
            z0 = G + f * F + 0.26
            z1 = G + (f + 1) * F - 0.02
            tone = ("GlassDk", "Glass", "GlassDk", "GlassBlue")[(f + int(w.len)) % 4]
            h.pane(tone, w, 0.06, w.len - 0.06, z0, z1, 0.055)
            for i in range(nb):
                s0, s1 = w.len * i / nb, w.len * (i + 1) / nb
                # a few lighter blinds or lit rooms, deterministic per bay
                k = hsh(int(w.len * 10), f, i) % 11
                if k == 0:
                    h.pane("Board", w, s0 + 0.12, s1 - 0.12, z0 + 0.25, z1 - 0.2, 0.075)
                elif k == 1:
                    h.pane("GlassLt", w, s0 + 0.1, s1 - 0.1, z0 + 0.05, z1 - 0.05, 0.075)
            for i in range(nb + 1):
                s = min(w.len, max(0.0, w.len * i / nb))
                h.pane("FrameDk", w, max(0, s - 0.045), min(w.len, s + 0.045), z0, z1, 0.08)
            h.pane("FrameDk", w, 0, w.len, G + f * F, G + f * F + 0.27, 0.11)
    # roof parapet, plant and a small name board high on the south-east side
    h.ring("Steel", p.exterior.coords[:], 0, 0.4, Z - 0.3, Z + 1.0)
    h.lid("Roof", p, Z + 0.05)
    c = p.representative_point()
    h.box("Vent", c.x - 4.0, c.x + 1.0, c.y - 2.5, c.y + 2.5, Z, Z + 2.4)
    h.box("Steel", c.x - 3.6, c.x + 0.6, c.y - 2.1, c.y + 2.1, Z + 2.4, Z + 2.8)
    h.box("Vent", c.x + 2.0, c.x + 4.6, c.y - 1.4, c.y + 1.6, Z, Z + 1.6)
    h.box("Metal", c.x - 0.1, c.x + 0.1, c.y + 4.0, c.y + 4.2, Z, Z + 5.0)
    tw = max(walls, key=lambda q: q.len)
    sign(h, tw, tw.len / 2, Z - 3.6, 1.0, "EINSTEINOVA BUSINESS CENTER", mat="GlassDk", letters="White", wide=min(tw.len - 3, 19.0), d=0.16)


# ============================================================================ EBC long white slab (plot 1012453)
def ebc_slab(h, s):
    """The long white-tiled office slab of the Einsteinova Business Center, 21.9 m high, with
    ribbon windows, a glazed arcade at street level, plant on the flat roof and the centre's
    name over the south front."""
    p = plan(s)
    Z = 21.9
    h.shell("Wall", p, 0, Z)
    walls = h.walls(p)
    G = 5.0
    F = (Z - G) / 4.0
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.45, 0.06)
        # ground floor arcade: glazed bays between white piers
        n = max(1, round(w.len / 6.2))
        for i in range(n):
            a, b = w.len * i / n + 0.45, w.len * (i + 1) / n - 0.45
            h.pane("Frame", w, a - 0.08, b + 0.08, 0.55, G - 0.55, 0.055)
            h.pane("ShopCool" if (i + int(w.len)) % 3 else "Shop", w, a, b, 0.65, G - 0.65, 0.085)
            mid = (a + b) / 2
            h.pane("Frame", w, mid - 0.06, mid + 0.06, 0.65, G - 0.65, 0.11)
            if i % 3 == 1:
                h.pane("Dark", w, a + 0.15, b - 0.15, G - 0.9, G - 0.55, 0.13)
        h.pane("Steel", w, 0, w.len, G - 0.5, G - 0.12, 0.12)
        h.pane("Trim", w, 0, w.len, G - 0.12, G + 0.1, 0.22)
        # four upper floors: continuous dark ribbon glazing between white spandrels
        for f in range(4):
            zb = G + f * F
            z0 = zb + 1.15
            z1 = zb + F - 0.75
            h.pane("GlassDk", w, 0.35, w.len - 0.35, z0, z1, 0.055)
            nm = max(2, int(w.len / 1.55))
            for i in range(nm + 1):
                s = min(w.len - 0.3, max(0.3, 0.35 + (w.len - 0.7) * i / nm))
                h.pane("Frame", w, s - 0.04, s + 0.04, z0, z1, 0.08)
            # deeper white piers every few bays
            nn = max(1, round(w.len / 8.5))
            for i in range(1, nn):
                s = w.len * i / nn
                h.pane("Wall", w, s - 0.35, s + 0.35, G, Z - 0.6, 0.12)
            # a few lighter panels for life
            for i in range(nm):
                if hsh(int(w.len * 10), f, i) % 9 == 0:
                    s = 0.35 + (w.len - 0.7) * (i + 0.5) / nm
                    h.pane("GlassBlue", w, s - 0.55, s + 0.55, z0 + 0.1, z1 - 0.1, 0.09)
            h.pane("PanelDk", w, 0, w.len, zb + F - 0.72, zb + F - 0.64, 0.07)
        # tile seams and cornice
        ns = max(2, int(w.len / 2.4))
        for i in range(1, ns):
            s = w.len * i / ns
            h.pane("Panel", w, s - 0.035, s + 0.035, G + 0.12, Z - 0.6, 0.045)
        h.pane("Trim", w, 0, w.len, Z - 0.6, Z, 0.16)
    h.ring("Trim", p.exterior.coords[:], 0, 0.35, Z - 0.05, Z + 0.55)
    h.lid("Roof", p, Z)
    plant(h, p, Z, 1012453, vents=7, solar=10)
    # name on the south front (the wall whose normal points most south)
    sw = min(walls, key=lambda q: q.n.y)
    sign(h, sw, sw.len / 2, Z - 3.0, 1.35, "EINSTEINOVA BUSINESS CENTER", mat="SignBlue", letters="White", wide=min(sw.len - 6, 30.0), d=0.2)
    # entrance portal in the middle of that front
    sc = sw.len / 2
    h.pane("Dark", sw, sc - 4.5, sc + 4.5, 0.1, 4.3, 0.17)
    h.pane("ShopCool", sw, sc - 4.1, sc + 4.1, 0.3, 4.1, 0.2)
    for k in range(1, 4):
        s = sc - 4.1 + 8.2 * k / 4
        h.pane("Frame", sw, s - 0.07, s + 0.07, 0.3, 4.1, 0.23)
    h.pane("Steel", sw, sc - 5.6, sc + 5.6, 4.3, 4.62, 0.75)


# ============================================================================ EBC entrance pavilion (plot 1012507)
def ebc_pavilion(h, s):
    """The low white pavilion by the tower: a glazed cafe/entrance room under a floating roof slab."""
    p = plan(s)
    Z = 4.2
    h.shell("White", p, 0, Z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.3, 0.06)
        h.pane("ShopCool", w, 0.3, w.len - 0.3, 0.6, Z - 0.55, 0.06)
        nm = max(2, int(w.len / 1.5))
        for i in range(nm + 1):
            s = 0.3 + (w.len - 0.6) * i / nm
            h.pane("Frame", w, s - 0.05, s + 0.05, 0.55, Z - 0.5, 0.085)
        h.pane("Frame", w, 0, w.len, 0.25, 0.6, 0.09)
        h.pane("Frame", w, 0, w.len, Z - 0.62, Z - 0.45, 0.09)
    h.ring("Steel", p.exterior.coords[:], -1.1, 0.5, Z - 0.28, Z + 0.06)
    h.ring("White", p.exterior.coords[:], -0.9, 0.3, Z - 0.5, Z - 0.28)
    h.lid("Roof", p, Z)
    h.ring("Steel", p.exterior.coords[:], 0.6, 0.85, Z, Z + 0.28)
    sw = max(walls, key=lambda q: q.len)
    sign(h, sw, sw.len * 0.38, Z - 1.25, 0.5, "TAKEOFF COFFEE", mat="SignBlue", letters="White", wide=min(sw.len * 0.42, 6.2), d=0.14)


# ============================================================================ Polyfunkcny dom Krasovskeho 13 (plot 1012524)
def krasovskeho(h, s):
    """The cream residential and office block east of the EBC tower: seven floors, shops and a
    glazed entrance at street level, recessed loggias with glass balustrades, terracotta
    accent strips, a flat roof terrace with plant and a small white penthouse."""
    p = plan(s)
    Z = 24.2
    h.shell("Wall", p, 0, Z)
    walls = h.walls(p)
    G = 4.2
    F = (Z - G) / 6.0
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.06)
        n = max(1, round(w.len / 5.6))
        for i in range(n):
            a, b = w.len * i / n + 0.4, w.len * (i + 1) / n - 0.4
            h.pane("Frame", w, a - 0.08, b + 0.08, 0.5, G - 0.45, 0.055)
            h.pane("ShopCool" if i % 2 else "Shop", w, a, b, 0.6, G - 0.55, 0.085)
            mid = (a + b) / 2
            h.pane("Frame", w, mid - 0.055, mid + 0.055, 0.6, G - 0.55, 0.11)
        h.pane("Trim", w, 0, w.len, G - 0.45, G, 0.16)
        # upper floors
        nb = max(1, int(w.len / 3.6))
        for f in range(6):
            z0 = G + f * F
            z1 = z0 + F
            for i in range(nb):
                s = (i + 0.5) * w.len / nb
                if w.len > 13 and (hsh(int(w.len), f, i) % 3 != 0):
                    # recessed loggia with a projecting slab and glass balustrade
                    h.pane("Wall2", w, s - 1.45, s + 1.45, z0 + 0.05, z1 - 0.35, 0.03)
                    h.pane("GlassDk", w, s - 1.25, s + 1.25, z0 + 0.4, z1 - 0.45, 0.06)
                    h.pane("Frame", w, s - 0.05, s + 0.05, z0 + 0.4, z1 - 0.45, 0.085)
                    h.pane("Trim", w, s - 1.5, s + 1.5, z0 + 0.04, z0 + 0.2, 0.42)
                    h.pane("GlassBlue", w, s - 1.4, s + 1.4, z0 + 0.2, z0 + 1.12, 0.38)
                    h.pane("Steel", w, s - 1.42, s + 1.42, z0 + 1.12, z0 + 1.2, 0.4)
                else:
                    h.pane("Frame", w, s - 0.95, s + 0.95, z0 + 0.95, z1 + 0.05, 0.06)
                    h.pane("GlassDk", w, s - 0.82, s + 0.82, z0 + 1.08, z1 - 0.35, 0.085)
                    h.pane("Frame", w, s - 0.045, s + 0.045, z0 + 1.08, z1 - 0.35, 0.11)
            h.pane("Panel", w, 0, w.len, z0 - 0.08, z0 + 0.06, 0.07)
        # terracotta accent strips
        for i in range(max(2, round(w.len / 7.5)) + 1):
            s = min(w.len - 0.2, max(0.2, w.len * i / max(2, round(w.len / 7.5))))
            h.pane("Terracotta", w, s - 0.24, s + 0.24, G + 0.1, Z - 0.7, 0.09)
        h.pane("Trim", w, 0, w.len, Z - 0.7, Z, 0.16)
    h.ring("Trim", p.exterior.coords[:], 0, 0.4, Z - 0.1, Z + 0.75)
    h.lid("Roof", p, Z)
    plant(h, p, Z, 1012524, vents=4, solar=3)
    c = p.representative_point()
    h.box("White", c.x - 5.5, c.x + 5.5, c.y - 3.5, c.y + 3.5, Z, Z + 2.9)
    h.box("GlassBlue", c.x - 5.0, c.x + 5.0, c.y - 3.0, c.y + 3.0, Z + 0.4, Z + 2.2)
    h.box("Trim", c.x - 5.8, c.x + 5.8, c.y - 3.8, c.y + 3.8, Z + 2.9, Z + 3.15)


# ============================================================================ Spectrum Tower (Tatra City, plot 1012465)
def spectrum(h, s):
    """Spectrum Tower, the former Tatra City office tower on Einsteinova (2009, 20 floors,
    67 m): a dark glass curtain-wall base of five floors carrying a white upper body whose dark
    window strips jump in an irregular barcode pattern, a projecting white cornice, a recessed
    roof terrace and a small glazed penthouse."""
    p = plan(s)
    H = 67.0
    GZ = 16.4
    NZ = 64.6
    h.shell("GlassDk", p, 0, H)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.0:
            continue
        # --- dark glass base 0..16.4
        h.pane("Plinth", w, 0, w.len, 0, 0.4, 0.06)
        h.pane("Dark", w, 0, w.len, 0.4, 4.6, 0.03)
        n = max(1, round(w.len / 4.2))
        for i in range(n):
            a, b = w.len * i / n + 0.35, w.len * (i + 1) / n - 0.35
            h.pane("Frame", w, a - 0.07, b + 0.07, 0.6, 4.05, 0.07)
            h.pane("ShopCool" if i % 2 else "Shop", w, a, b, 0.7, 3.95, 0.1)
            mid = (a + b) / 2
            h.pane("Dark", w, mid - 0.06, mid + 0.06, 0.7, 3.95, 0.13)
            # dark columns between the lobby bays
            h.pane("Dark", w, max(0, a - 0.42), a - 0.08, 0.4, 4.6, 0.28)
        h.pane("Steel", w, 0, w.len, 4.42, 4.7, 0.55)
        for f in range(3):
            z0 = 4.9 + f * 3.7
            z1 = z0 + 3.45
            glass = ("Glass", "GlassBlue", "GlassDk")[(f + int(w.len)) % 3]
            glass_band(h, w, z0, z1, glass, mull=1.55, mull_mat="FrameDk", d=0.06, rail=0.07)
            h.pane("FrameDk", w, 0, w.len, z0 - 0.32, z0 - 0.06, 0.09)
        # --- projecting white collar between base and body
        h.pane("White", w, 0, w.len, GZ - 0.55, GZ + 0.25, 0.26)
        h.pane("Panel", w, 0, w.len, GZ + 0.25, GZ + 0.45, 0.12)
        # --- white upper body 16.85..64.0: 14 floors of irregular dark window strips
        nf = 14
        F = (NZ - 0.8 - (GZ + 0.45)) / nf
        nb = max(2, int(w.len / 2.55))
        for f in range(nf):
            z0 = GZ + 0.45 + f * F
            zt = z0 + F * 0.7
            zb = z0 + F * 0.29
            h.pane("White", w, 0, w.len, z0, zb, 0.035)
            for i in range(nb):
                s0, s1 = w.len * i / nb, w.len * (i + 1) / nb
                k = hsh(int(w.len * 7), f, i) % 100
                # pieces of the dark strip: about two thirds filled, in runs
                if k < 57:
                    h.pane("Frame", w, s0 + 0.04, s1 - 0.04, zb - 0.07, zt + 0.07, 0.055)
                    tone = ("GlassDk", "Glass", "GlassBlue")[hsh(f, i, 3) % 3 if k > 8 else 0]
                    h.pane(tone, w, s0 + 0.1, s1 - 0.1, zb, zt, 0.08)
                    if (k + 2) % 13 == 0:
                        h.pane("GlassLt", w, s0 + 0.18, s1 - 0.18, zb + 0.12, zt - 0.12, 0.1)
            h.pane("Panel", w, 0, w.len, z0 + F * 0.02, z0 + F * 0.02 + 0.06, 0.05)
        # top floors up to the cornice stay white with a slim strip
        zt0 = GZ + 0.45 + nf * F
        h.pane("GlassDk", w, 0.5, w.len - 0.5, zt0 + 0.5, NZ - 1.5, 0.06)
        nm = max(2, int(w.len / 1.6))
        for i in range(nm + 1):
            s = 0.5 + (w.len - 1.0) * i / nm
            h.pane("Frame", w, s - 0.04, s + 0.04, zt0 + 0.5, NZ - 1.5, 0.085)
        # subtle vertical panel joints on the white body
        for i in range(0, nb + 1, 4):
            s = min(w.len - 0.05, max(0.05, w.len * i / nb))
            h.pane("Panel", w, s - 0.03, s + 0.03, GZ + 0.5, NZ - 0.2, 0.045)
    # projecting white cornice and roof
    h.pane  # noqa: B018
    h.ring("White", p.exterior.coords[:], -0.45, 0.9, NZ - 1.25, NZ - 0.45)
    h.ring("White", p.exterior.coords[:], 0.4, 0.95, NZ - 0.45, NZ + 0.25)
    h.lid("Roof", p, NZ - 0.4)
    # recessed glazed penthouse and mast
    c = p.representative_point()
    h.box("GlassBlue", c.x - 5.5, c.x + 5.5, c.y - 4.5, c.y + 4.5, NZ - 0.4, H - 0.6)
    h.box("Frame", c.x - 5.9, c.x + 5.9, c.y - 4.9, c.y + 4.9, H - 0.6, H)
    for k in range(-2, 3):
        xx = c.x + k * 2.2
        h.box("Frame", xx - 0.09, xx + 0.09, c.y - 4.55, c.y - 4.45, NZ - 0.4, H - 0.6)
    h.box("Metal", c.x + 1.2, c.x + 1.36, c.y + 2.0, c.y + 2.16, H, H + 5.5)
    # name on the short south end, high on the white body
    sw = min(walls, key=lambda q: q.n.y * 0.6 + abs(q.len - 13) * 0.02)
    sign(h, sw, sw.len / 2, NZ - 4.4, 1.05, "SPECTRUM TOWER", mat="White", letters="SignBlue", wide=min(sw.len - 1.2, 9.6), d=0.13)


# ============================================================================ Fuxova Residences (plot 1012474)
def fuxova(h, s):
    """Fuxova Residences (2018, 24 floors, 78 m): a slender white residential tower on a bent
    plan, with continuous balconies and blue glass balustrades on both long facades, white
    cladding with stacked windows on the ends, a glazed double-height entrance and a white
    penthouse/roof terrace with planters."""
    p = plan(s)
    H = 78.0
    h.shell("Wall", p, 0, H)
    walls = h.walls(p)
    G = 4.8
    NF = 23
    F = (H - G) / NF
    for w in walls:
        if w.len < 0.9:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.45, 0.06)
        if w.len > 10.0:
            # --- long residential facades: continuous balcony bands over a glazed lobby
            n = max(1, round(w.len / 5.5))
            for i in range(n):
                a, b = w.len * i / n + 0.35, w.len * (i + 1) / n - 0.35
                h.pane("Frame", w, a - 0.08, b + 0.08, 0.5, G - 0.55, 0.055)
                h.pane("ShopCool" if i % 2 == 0 else "Shop", w, a, b, 0.6, G - 0.65, 0.085)
                mid = (a + b) / 2
                h.pane("Frame", w, mid - 0.055, mid + 0.055, 0.6, G - 0.65, 0.11)
            h.pane("Trim", w, 0, w.len, G - 0.5, G + 0.05, 0.26)
            nb = max(3, round(w.len / 3.5))
            for f in range(NF):
                z0 = G + f * F
                # balcony slab, glass balustrade and handrail
                mid = w.o + w.a * (w.len / 2) + w.n * 0.62
                h.block("White", (mid.x, mid.y), w.a, w.len - 0.2, 1.24, z0 - 0.10, z0 + 0.08)
                h.pane("GlassBlue", w, 0.15, w.len - 0.15, z0 + 0.08, z0 + 1.08, 1.18)
                h.pane("Steel", w, 0.12, w.len - 0.12, z0 + 1.08, z0 + 1.16, 1.2)
                for i in range(nb):
                    s = (i + 0.5) * w.len / nb
                    if hsh(int(w.len * 5), f, i) % 6 == 0:
                        # enclosed loggia: glass from slab to ceiling
                        h.pane("Frame", w, s - 1.45, s + 1.45, z0 + 0.1, z0 + F - 0.35, 0.07)
                        h.pane("GlassBlue", w, s - 1.32, s + 1.32, z0 + 0.24, z0 + F - 0.5, 0.1)
                        h.pane("Frame", w, s - 0.04, s + 0.04, z0 + 0.24, z0 + F - 0.5, 0.13)
                    else:
                        # glazed door and window behind the balcony
                        h.pane("Frame", w, s - 1.15, s + 1.15, z0 + 0.12, z0 + 2.55, 0.07)
                        h.pane("GlassDk", w, s - 1.02, s + 1.02, z0 + 0.24, z0 + 2.43, 0.1)
                        h.pane("Frame", w, s - 0.05, s + 0.05, z0 + 0.24, z0 + 2.43, 0.125)
                        h.pane("Frame", w, s - 1.02, s + 1.02, z0 + 1.42, z0 + 1.52, 0.125)
                # white spandrel between balconies: slab edge of the next floor
                h.pane("Panel", w, 0, w.len, z0 + F - 0.42, z0 + F - 0.32, 0.06)
            # slim white fins at the ends
            for s in (0.18, w.len - 0.18):
                h.pane("White", w, s - 0.2, s + 0.2, 0, H - 0.3, 0.14)
        else:
            # --- short end walls: white cladding with two stacked windows per floor
            for f in range(NF):
                z0 = G + f * F
                h.pane("Panel", w, 0, w.len, z0 - 0.05, z0 + 0.05, 0.07)
                for s in (w.len * 0.3, w.len * 0.7):
                    h.pane("Frame", w, s - 0.95, s + 0.95, z0 + 0.72, z0 + 2.55, 0.07)
                    h.pane("GlassDk", w, s - 0.83, s + 0.83, z0 + 0.84, z0 + 2.43, 0.1)
                    h.pane("Frame", w, s - 0.045, s + 0.045, z0 + 0.84, z0 + 2.43, 0.125)
            # ground-floor windows / service doors
            for s in (w.len * 0.3, w.len * 0.7):
                h.pane("Frame", w, s - 1.1, s + 1.1, 0.5, G - 0.7, 0.06)
                h.pane("ShopCool", w, s - 0.98, s + 0.98, 0.62, G - 0.82, 0.09)
            for s in (0.2, w.len - 0.2):
                h.pane("White", w, s - 0.22, s + 0.22, 0, H - 0.3, 0.15)
    # main entrance on the longest wall: portal, canopy and name
    lw = max(walls, key=lambda q: q.len)
    sc = lw.len / 2
    h.pane("Dark", lw, sc - 3.6, sc + 3.6, 0.1, 4.35, 0.2)
    h.pane("ShopCool", lw, sc - 3.25, sc + 3.25, 0.25, 4.15, 0.23)
    for k in range(1, 4):
        s = sc - 3.25 + 6.5 * k / 4
        h.pane("Frame", lw, s - 0.07, s + 0.07, 0.25, 4.15, 0.26)
    h.pane("White", lw, sc - 5.0, sc + 5.0, 4.35, 4.7, 0.95)
    h.pane("Steel", lw, sc - 5.05, sc + 5.05, 4.7, 4.82, 1.0)
    sign(h, lw, sc, 3.05, 0.78, "FUXOVA RESIDENCES", mat="SignBlue", letters="White", wide=6.4, d=0.26)
    # roof: parapet, white penthouse, terrace planters and solar panels
    h.ring("White", p.exterior.coords[:], 0, 0.45, H - 0.3, H + 1.15)
    h.lid("Roof", p, H)
    plant(h, p, H, 1012474, vents=5, solar=4)
    c = p.representative_point()
    h.box("White", c.x - 5.0, c.x + 5.0, c.y - 4.0, c.y + 4.0, H, H + 3.2)
    h.box("GlassBlue", c.x - 4.4, c.x + 4.4, c.y - 3.4, c.y + 3.4, H + 0.5, H + 2.4)
    h.box("Trim", c.x - 5.3, c.x + 5.3, c.y - 4.3, c.y + 4.3, H + 3.2, H + 3.45)
    for k, (ox, oy) in enumerate(((-9, 8), (9, -8), (8, 9), (-8, -9))):
        h.box("White", c.x + ox - 1.8, c.x + ox + 1.8, c.y + oy - 0.9, c.y + oy + 0.9, H, H + 0.55)
        h.box("Leaf" if k % 2 else "LeafLt", c.x + ox - 1.6, c.x + ox + 1.6, c.y + oy - 0.7, c.y + oy + 0.7, H + 0.55, H + 1.25)
    h.box("Gold", c.x - 0.12, c.x + 0.12, c.y + 3.8, c.y + 4.0, H + 3.4, H + 6.0)


# ============================================================================ Vodotika (Bosakova 7, plot 1014139)
def vodotika(h, s):
    """Vodotika on Bosákova 7 (2010, 20 floors, 64.3 m): a cream residential tower on a
    two-storey shopping base, with stacked rounded glass balconies on its southern corners,
    white balcony bands, pastel infill panels, a dark glazed centre strip, a roof pergola and
    the VODOTIKA name high on the south front."""
    p = plan(s)
    H = 64.3
    B = 6.9
    h.shell("Wall", p, 0, H)
    walls = h.walls(p)
    NF = 18
    F = (H - B) / NF
    for w in walls:
        if w.len < 0.8:
            continue
        # two-storey base: shops below, ribbon glazing above, cornice
        h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.07)
        n = max(1, round(w.len / 5.6))
        for i in range(n):
            a, b = w.len * i / n + 0.4, w.len * (i + 1) / n - 0.4
            glass = ("ShopCool", "Shop", "ShopCool")[i % 3]
            h.pane("Frame", w, a - 0.08, b + 0.08, 0.55, 3.75, 0.065)
            h.pane(glass, w, a, b, 0.65, 3.65, 0.1)
            mid = (a + b) / 2
            h.pane("Frame", w, mid - 0.06, mid + 0.06, 0.65, 3.65, 0.13)
            if i % 2 == 1:
                h.pane("SignRed" if i % 4 == 1 else "SignBlue", w, mid - 1.25, mid + 1.25, 3.78, 4.28, 0.16)
            # white pier between shops
            h.pane("White", w, max(0, a - 0.42), a - 0.1, 0.5, 4.4, 0.16)
        h.pane("Accent", w, 0, w.len, 4.45, 5.1, 0.14)
        # second base level: ribbon windows
        glass_band(h, w, 5.25, 6.35, "GlassDk", mull=2.0, mull_mat="Frame", d=0.06, rail=0.08)
        h.pane("White", w, 0, w.len, 6.4, B + 0.2, 0.24)
        # residential floors
        long = w.len > 7.5
        if long:
            nb = max(2, round(w.len / 3.6))
            for f in range(NF):
                z0 = B + f * F
                mid = w.o + w.a * (w.len / 2) + w.n * 0.48
                h.block("White", (mid.x, mid.y), w.a, w.len - 0.3, 0.96, z0 - 0.1, z0 + 0.08)
                h.pane("GlassBlue", w, 0.2, w.len - 0.2, z0 + 0.08, z0 + 1.05, 0.92)
                h.pane("White", w, 0.15, w.len - 0.15, z0 + 1.05, z0 + 1.16, 0.94)
                for i in range(nb):
                    s = (i + 0.5) * w.len / nb
                    k = hsh(int(w.len * 9), f, i) % 10
                    if k < 2:
                        # pastel infill panel in front of the balcony
                        col = ("PastelPeach", "PastelGreen", "PastelYellow", "PastelBlue", "Pink")[hsh(f, i, 7) % 5]
                        h.pane(col, w, s - 1.55, s + 1.55, z0 + 0.15, z0 + 1.02, 0.9)
                    h.pane("Frame", w, s - 1.15, s + 1.15, z0 + 0.12, z0 + 2.6, 0.07)
                    h.pane("GlassDk" if k % 3 else "Glass", w, s - 1.02, s + 1.02, z0 + 0.24, z0 + 2.48, 0.1)
                    h.pane("Frame", w, s - 0.05, s + 0.05, z0 + 0.24, z0 + 2.48, 0.125)
                    h.pane("Frame", w, s - 1.02, s + 1.02, z0 + 1.45, z0 + 1.54, 0.125)
                if f % 2 == 0:
                    h.pane("Panel", w, 0, w.len, z0 + F - 0.36, z0 + F - 0.28, 0.06)
        else:
            # short/notched walls: plain stacks of windows with a slim balcony rail
            for f in range(NF):
                z0 = B + f * F
                h.pane("Panel", w, 0, w.len, z0 - 0.05, z0 + 0.05, 0.07)
                if w.len > 2.4:
                    for s in (w.len * 0.32, w.len * 0.68):
                        h.pane("Frame", w, s - 0.85, s + 0.85, z0 + 0.75, z0 + 2.55, 0.07)
                        h.pane("GlassDk", w, s - 0.73, s + 0.73, z0 + 0.87, z0 + 2.43, 0.1)
                        h.pane("Frame", w, s - 0.045, s + 0.045, z0 + 0.87, z0 + 2.43, 0.125)
                else:
                    s = w.len / 2
                    h.pane("Frame", w, s - 0.6, s + 0.6, z0 + 0.75, z0 + 2.55, 0.07)
                    h.pane("GlassDk", w, s - 0.5, s + 0.5, z0 + 0.87, z0 + 2.43, 0.1)
        # a dark glazed centre strip on the long walls
        if w.len > 18:
            s = w.len / 2
            h.pane("GlassDk", w, s - 1.0, s + 1.0, B + 0.3, H - 1.2, 0.05)
            for zz in (B + 0.3, H - 1.25):
                h.pane("White", w, s - 1.2, s + 1.2, zz, zz + 0.28, 0.09)
    # rounded glass balcony turrets at the two southern corners (closest to Bosákova)
    corners = sorted([Vector((x, y)) for x, y in p.exterior.coords[:-1]], key=lambda q: q.y)[:2]
    for k, q in enumerate(corners):
        # move the turret centre slightly inside the outline
        cen = Vector((0.0, 0.0))
        for pt in p.exterior.coords[:-1]:
            cen += Vector(pt)
        cen /= len(p.exterior.coords) - 1
        direc = (cen - q).normalized()
        cc = q + direc * 1.4
        R = 2.75
        h.turned("White", cc.x, cc.y, [(R, B - 0.2), (R, H - 0.4)], 12)
        for f in range(NF):
            z0 = B + f * F
            # white slab band and blue glass balustrade around the rounded balcony
            h.turned("White", cc.x, cc.y, [(R + 0.32, z0 - 0.12), (R + 0.32, z0 + 0.08)], 12)
            h.turned("GlassBlue", cc.x, cc.y, [(R + 0.22, z0 + 0.08), (R + 0.22, z0 + 1.08)], 12)
            h.turned("White", cc.x, cc.y, [(R + 0.3, z0 + 1.08), (R + 0.3, z0 + 1.18)], 12)
        h.turned("White", cc.x, cc.y, [(R + 0.5, H - 0.4), (R + 0.5, H + 0.9)], 12)
    # roof: parapet, pergola and plant
    h.ring("White", p.exterior.coords[:], 0, 0.45, H - 0.3, H + 1.05)
    h.lid("Roof", p, H)
    plant(h, p, H, 1014139, vents=5, solar=4)
    c = p.representative_point()
    h.box("White", c.x - 4.5, c.x + 4.5, c.y + 2.0, c.y + 8.0, H, H + 2.8)
    h.box("GlassBlue", c.x - 4.0, c.x + 4.0, c.y + 2.4, c.y + 7.6, H + 0.4, H + 2.2)
    h.box("Trim", c.x - 4.8, c.x + 4.8, c.y + 1.7, c.y + 8.3, H + 2.8, H + 3.05)
    # roof pergola on timber posts
    for k in range(5):
        xx = c.x - 10 + k * 2.4
        h.box("Wood", xx - 0.14, xx + 0.14, c.y - 9, c.y - 8.72, H, H + 2.7)
    h.box("Wood", c.x - 10.3, c.x + 0.1, c.y - 9.15, c.y - 8.57, H + 2.7, H + 2.95)
    sw = min(walls, key=lambda q: q.n.y)
    sign(h, sw, sw.len / 2, H - 4.6, 1.25, "VODOTIKA", mat="White", letters="SignBlue", wide=min(sw.len - 3, 8.4), d=0.15)


# ============================================================================ Tyršovo námestie (plot 1012486)
def tyrsovo(h, s):
    """Tyršovo námestie at the Petržalka end of Most SNP: the riverside square on its real
    park plot, with a paved plaza and fountain, the Danube promenade with its railing and
    plane trees, the Tyršák sand beach with parasols and a beach bar, a bus shelter, the
    Tyršák car park south of the square, benches, lamps and a few visitors."""
    p = plan(s)
    walls_poly = [tuple(q) for q in p.exterior.coords[:-1]]
    X0, X1, Y0, Y1 = p.bounds
    # ---- base: paved square on the real plot outline, asphalt car park apron to the south
    h.prism("Pave", walls_poly, 0.0, 0.11)
    h.prism("Asphalt", [(-14, Y0 + 2), (56, Y0 + 2), (56, Y0 - 68), (-14, Y0 - 68)], 0.0, 0.085)
    # ---- plaza paving pattern in the western half: long bands of two stone colours
    for i in range(9):
        xa = X0 + 6 + i * 7.0
        xb = xa + 7.0
        if xb > 13:
            break
        ya, yb = -19.5, Y1 - 8.0
        h.box("Pave2" if i % 2 == 0 else "Pave", xa, xb, ya, yb, 0.11, 0.125)
    # darker stone borders of the plaza and the rill leading to the fountain
    h.box("PaveDk", -42, 13, 2.2, 2.85, 0.11, 0.14)
    h.box("PaveDk", -42, 13, -22.0, -21.35, 0.11, 0.14)
    h.box("PaveDk", -42.65, -42.0, -22.0, 2.85, 0.11, 0.14)
    h.box("PaveDk", 12.65, 13.3, -22.0, 2.85, 0.11, 0.14)
    # ---- central fountain: stone basin, water disc, pedestal and ring of jets
    fx, fy = -14.0, -9.5
    h.prism("PaveDk", h.ngon(20, 7.6, fx, fy), 0.11, 0.22)
    h.ring("Pave", h.ngon(20, 7.3, fx, fy), -0.55, 0.0, 0.11, 0.72)
    h.prism("Water", h.ngon(20, 6.6, fx, fy), 0.11, 0.5)
    h.prism("PaveDk", h.ngon(8, 1.5, fx, fy), 0.5, 0.95)
    h.prism("Water", h.ngon(8, 1.15, fx, fy), 0.95, 1.02)
    h.prism("Pave", h.ngon(8, 0.42, fx, fy), 1.02, 2.25)
    h.prism("Water", h.ngon(8, 0.6, fx, fy), 2.25, 2.32)
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        jx, jy = fx + 4.4 * math.cos(a), fy + 4.4 * math.sin(a)
        h.prism("Water", h.ngon(5, 0.1, jx, jy), 0.5, 1.35)
        h.prism("White", h.ngon(5, 0.04, jx, jy), 1.35, 1.95)
    h.prism("Lamp", h.ngon(10, 0.42, fx, fy), 2.32, 2.5)
    # ---- promenade along the Danube (north edge): balustrade, lamps, benches, trees
    ya = Y1 - 0.7
    h.box("Pave", X0 - 0.5, X1 + 0.5, Y1 - 3.0, Y1 + 0.25, 0.11, 0.17)
    h.box("PaveDk", X0 - 0.5, X1 + 0.5, Y1 - 3.2, Y1 - 3.0, 0.11, 0.19)
    for k in range(27):
        xx = X0 + 1.0 + k * (X1 - X0 - 2.0) / 26
        h.box("Steel", xx - 0.06, xx + 0.06, ya - 0.06, ya + 0.06, 0.17, 1.28)
    h.box("Steel", X0 + 0.7, X1 - 0.7, ya - 0.045, ya + 0.045, 1.24, 1.34)
    h.box("GlassBlue", X0 + 0.9, X1 - 0.9, ya - 0.02, ya + 0.02, 0.32, 1.2)
    h.box("Steel", X0 + 0.7, X1 - 0.7, ya - 0.03, ya + 0.03, 0.26, 0.33)
    # lamps along the promenade and the car park
    def lamp(x, y, z=0.11, hi=6.4):
        h.prism("Steel", h.ngon(6, 0.09, x, y), z, z + hi, )
        h.box("Steel", x - 0.09, x + 0.5, y - 0.09, y + 0.09, z + hi - 0.35, z + hi - 0.25)
        h.box("Lamp", x + 0.25, x + 0.75, y - 0.16, y + 0.16, z + hi - 0.27, z + hi - 0.13)

    for k in range(6):
        lamp(X0 + 8 + k * 22.5, Y1 - 2.2)
    for k in range(3):
        lamp(-10.5, Y0 - 8 - k * 22, 0.085, 6.8)
    for k in range(3):
        lamp(52.5, Y0 - 8 - k * 22, 0.085, 6.8)
    # benches facing the river and round the fountain
    def bench(x, y, along="x", face=1, wood="WoodLt", z=0.16):
        if along == "x":
            h.box(wood, x - 1.1, x + 1.1, y - 0.28, y + 0.28, z + 0.42, z + 0.5)
            h.box("Iron", x - 1.05, x + 1.05, y - 0.22, y + 0.22, z, z + 0.42)
            by = y - face * 0.27
            h.box(wood, x - 1.1, x + 1.1, by - 0.04, by + 0.04, z + 0.52, z + 0.98)
        else:
            h.box(wood, x - 0.28, x + 0.28, y - 1.1, y + 1.1, z + 0.42, z + 0.5)
            h.box("Iron", x - 0.22, x + 0.22, y - 1.05, y + 1.05, z, z + 0.42)
            bx = x - face * 0.27
            h.box(wood, bx - 0.04, bx + 0.04, y - 1.1, y + 1.1, z + 0.52, z + 0.98)

    for k in range(6):
        bench(X0 + 14 + k * 19.5, Y1 - 4.6, "x", 1)
    for k, a in enumerate((0.5, 1.6, 2.7, 3.8, 4.9, 6.0)):
        bench(fx + 9.6 * math.cos(a), fy + 9.6 * math.sin(a), "x" if abs(math.cos(a)) > 0.7 else "y", 1 if math.sin(a) > 0 else -1)
    # trees: low-poly trunk with layered turned canopies (two or three greens)
    rng = random.Random(1012486)

    def tree(x, y, high=6.0, spread=2.2, z=0.11, col="Leaf"):
        h.prism("Trunk", h.ngon(6, 0.2, x, y), z, z + high * 0.55)
        h.prism("Trunk", h.ngon(6, 0.14, x, y), z + high * 0.55, z + high * 0.8)
        h.turned(col, x, y, [(0.32, z + high * 0.5), (spread * 0.85, z + high * 0.66), (spread, z + high * 0.8), (spread * 0.62, z + high * 0.98), (0.05, z + high * 1.1)], 8, phase=rng.random())

    # avenue of trees along the promenade, a row between plaza and car park, clumps in the square
    for k in range(9):
        tree(X0 + 8 + k * 14.2, Y1 - 6.8, 6.4 + (k % 3) * 0.5, 2.3, col=("Leaf", "LeafLt", "LeafDk")[k % 3])
    for k in range(5):
        tree(X0 + 5.6, -6.0 + k * 6.6, 5.6 + (k % 2) * 0.5, 2.0, col=("LeafLt", "Leaf", "LeafDk")[(k + 1) % 3])
    for k in range(3):
        tree(-39.0 + k * 5.8, -15.8, 5.4 + (k % 2) * 0.5, 1.9, col=("Leaf", "LeafDk", "LeafLt")[k % 3])
    for tx, ty, th in ((6.0, -17.5, 6.2), (9.5, 16.5, 5.8), (-36.0, 12.5, 6.6)):
        tree(tx, ty, th, 2.1, col="Leaf")
    # planter beds with low flowers round the plaza and on the promenade
    def bed(x0, x1, y0, y1, seed=1, z=0.12):
        h.box("PaveDk", x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, z, z + 0.34)
        h.box("Grass", x0, x1, y0, y1, z + 0.3, z + 0.38)
        n = max(2, int((x1 - x0) * (y1 - y0) * 0.7))
        for i in range(n):
            px = x0 + ((i * 37 + seed * 13) % 100) / 100 * (x1 - x0)
            py = y0 + ((i * 61 + seed * 17) % 100) / 100 * (y1 - y0)
            hh = 0.28 + ((i * 7) % 5) * 0.06
            h.prism("Leaf" if i % 3 else "LeafLt", h.ngon(5, 0.14, px, py), z + 0.36, z + 0.36 + hh)
            if i % 3 == 0:
                h.prism(("Yellow", "Red", "Pink", "White")[i % 4], h.ngon(5, 0.1, px, py), z + 0.36 + hh, z + 0.5 + hh)

    for k in range(4):
        bed(-38.5 + k * 13.2, -33.8 + k * 13.2, 3.35, 4.3, k + 1)
        bed(-38.5 + k * 13.2, -33.8 + k * 13.2, -23.9, -22.95, k + 5)
    bed(-41, -2.0, 24.2, 25.6, 3)
    bed(14.5, 20.5, 24.2, 25.6, 4)
    # info board near the promenade: two posts, a board with the name of the square
    bx, by = -30.0, 20.0
    h.box("Steel", bx - 1.6, bx - 1.48, by - 0.06, by + 0.06, 0.11, 2.55)
    h.box("Steel", bx + 1.48, bx + 1.6, by - 0.06, by + 0.06, 0.11, 2.55)
    h.box("Board", bx - 1.75, bx + 1.75, by - 0.08, by - 0.02, 1.7, 2.55)
    wb = h.wall((bx - 1.75, by - 0.085), (bx + 1.75, by - 0.085))
    sign(h, wb, wb.len / 2, 1.78, 0.62, "TYRŠOVO NÁMESTIE", mat="Board", letters="SignBlue", wide=3.2, d=0.012)
    # three flagpoles with Slovak tricolour flags
    for k in range(3):
        px, py = -44.0 + k * 2.6, 18.0
        h.prism("White", h.ngon(6, 0.06, px, py), 0.11, 7.6)
        for j, col in enumerate(("White", "SignBlue", "SignRed")):
            h.box(col, px, px + 1.5, py - 0.02, py + 0.02, 6.75 - j * 0.3, 7.05 - j * 0.3)
    # ---- petanque court in the western part of the square: gravel lanes with timber kerbs
    for k in range(3):
        ly = 3.6 + k * 3.2
        h.box("WoodDk", -52.0, -36.0, ly - 0.14, ly + 0.14, 0.11, 0.3)
        h.box("Sand2", -51.8, -36.2, ly + 0.14, ly + 3.06, 0.11, 0.19)
    h.box("WoodDk", -52.0, -36.0, 3.46, 13.66, 0.11, 0.3)
    for k, (bx0, by0) in enumerate(((-48.0, 5.2), (-46.8, 6.0), (-42.0, 8.3), (-40.5, 9.1), (-45.0, 11.4))):
        h.prism("Steel" if k % 2 else "WoodLt", h.ngon(8, 0.075, bx0, by0), 0.19, 0.3)
    h.box("Wood", -52.9, -51.9, 3.4, 4.0, 0.42, 0.5)
    h.box("Iron", -52.6, -52.2, 3.55, 3.85, 0.11, 0.42)
    h.box("Wood", -52.9, -51.9, 12.6, 13.2, 0.42, 0.5)
    h.box("Iron", -52.6, -52.2, 12.75, 13.05, 0.11, 0.42)
    # ---- bus stop shelter on the west side of the square
    bs_x, bs_y = -52.0, -2.0
    h.box("PaveDk", bs_x - 3.7, bs_x + 3.7, bs_y - 0.9, bs_y + 1.1, 0.11, 0.16)
    for sx in (-3.3, 3.3):
        h.prism("Steel", h.ngon(6, 0.07, bs_x + sx, bs_y - 0.5), 0.16, 2.75)
        h.prism("Steel", h.ngon(6, 0.07, bs_x + sx, bs_y + 0.6), 0.16, 2.6)
    h.box("Steel", bs_x - 3.6, bs_x + 3.6, bs_y - 0.9, bs_y + 0.95, 2.6, 2.78)
    h.box("GlassBlue", bs_x - 3.25, bs_x + 3.25, bs_y - 0.65, bs_y - 0.6, 0.35, 2.55)
    h.box("Steel", bs_x - 3.3, bs_x + 3.3, bs_y - 0.68, bs_y - 0.58, 2.42, 2.55)
    h.box("WoodLt", bs_x - 2.6, bs_x + 1.4, bs_y - 0.2, bs_y + 0.16, 0.59, 0.66)
    h.box("Iron", bs_x - 2.55, bs_x + 1.35, bs_y - 0.12, bs_y + 0.1, 0.16, 0.59)
    # bus stop pole with a round sign and timetable board
    px, py = bs_x + 4.6, bs_y + 0.3
    h.prism("Steel", h.ngon(6, 0.05, px, py), 0.11, 3.1)
    h.prism("SignBlue", h.ngon(14, 0.32, px, py), 2.55, 2.62) if False else None
    h.box("SignBlue", px - 0.3, px + 0.3, py - 0.04, py + 0.04, 2.5, 3.1)
    h.box("Board", px - 0.26, px + 0.26, py - 0.05, py - 0.04, 2.54, 3.06)
    h.box("Board", px - 0.25, px + 0.25, py - 0.06, py - 0.045, 1.25, 2.2)
    # bicycle stands and litter bins
    for k in range(5):
        xx = 6.0 + k * 1.4
        h.turned("Steel", xx, 15.6, [(0.045, 0.12), (0.045, 0.85)], 6)
        h.box("Steel", xx - 0.36, xx + 0.36, 15.56, 15.64, 0.83, 0.9)
        h.prism("Steel", h.ngon(6, 0.045, xx + 0.36, 15.6), 0.12, 0.85)
    for px, py in ((-36.0, 12.0), (-2.0, 16.5), (10.5, -20.5), (54.0, 14.0)):
        h.prism("Dark", h.ngon(8, 0.24, px, py), 0.11, 0.95)
        h.prism("Steel", h.ngon(8, 0.27, px, py), 0.95, 1.02)
    # ---- Tyršák beach: sand, parasols, loungers, two volleyball courts and a beach bar
    sandy = [(-2, 11.5), (8, 9.0), (58, 5.5), (60, 13.0), (56, 20.5), (10, 20.0), (1, 17.5)]
    # inset the sand a little south of the promenade trees
    sandy = [(-1.5, 7.5), (7.0, 5.0), (58.0, 2.5), (60.0, 11.5), (56.0, 19.5), (10.0, 19.5), (1.5, 14.0)]
    h.prism("Sand", sandy, 0.11, 0.16)
    h.prism("Sand2", [(6, 6.2), (30, 4.3), (31, 12.0), (7, 12.6)], 0.16, 0.175)
    # parasols and sun loungers (west part of the beach)
    for k, (ux, uy, col) in enumerate(((8.0, 12.0, "Yellow"), (14.2, 9.8, "Red"), (19.5, 13.6, "PastelBlue"), (25.0, 10.6, "PastelGreen"),
                                       (33.5, 14.6, "PastelYellow"), (39.8, 11.2, "PastelPeach"), (5.5, 16.6, "Lilac"))):
        h.prism("WoodLt", h.ngon(6, 0.05, ux, uy), 0.16, 2.75)
        h.cone(col, [(ux + 1.75 * math.cos(2 * math.pi * j / 10), uy + 1.75 * math.sin(2 * math.pi * j / 10), 2.25) for j in range(10)], (ux, uy, 3.0))
        for j in (-1, 1):
            lx, ly = ux + 0.55, uy + j * 1.25
            h.box("White" if (k + j) % 2 else "PastelBlue", lx - 0.32, lx + 0.32, ly - 0.95, ly + 0.95, 0.18, 0.42)
            h.box("White", lx - 0.32, lx + 0.32, ly + 0.55, ly + 0.95, 0.42, 0.62) if j > 0 else None
    # two beach volleyball courts with posts and nets
    for cx0, cy0 in ((34.0, 3.6), (48.5, 4.6)):
        h.prism("Sand", [(cx0, cy0), (cx0 + 11.0, cy0 + 0.4), (cx0 + 11.4, cy0 + 6.0), (cx0 + 0.4, cy0 + 5.6)], 0.16, 0.18)
        h.box("Line", cx0 + 0.1, cx0 + 11.1, cy0 + 0.1, cy0 + 3.08, 0.18, 0.19)
        for px in (cx0 + 0.1, cx0 + 11.1):
            h.box("Line", px - 0.05, px + 0.05, cy0 + 0.1, cy0 + 5.9, 0.18, 0.19)
        for px in (cx0 - 0.3, cx0 + 11.5):
            h.prism("Steel", h.ngon(6, 0.06, px, cy0 + 3.0), 0.16, 2.65)
        h.box("Net", cx0 - 0.3, cx0 + 11.5, cy0 + 2.98, cy0 + 3.02, 1.45, 2.55)
        h.box("White", cx0 - 0.3, cx0 + 11.5, cy0 + 2.97, cy0 + 3.03, 2.55, 2.63)
    # beach bar kiosk (wooden hut with a counter, thatch-coloured roof and Tyršák sign)
    kx, ky = 51.2, 15.4
    h.box("WoodDk", kx - 3.0, kx + 3.0, ky - 1.8, ky + 1.8, 0.16, 3.1)
    h.box("WoodLt", kx - 3.25, kx + 3.25, ky - 2.05, ky + 2.05, 3.1, 3.28)
    h.prism("Thatch" if "Thatch" in h.names else "Sand2", rounded_rect(kx - 3.8, kx + 3.8, ky - 2.6, ky + 2.6, 0.4, 2), 3.28, 3.95)
    h.box("Wood", kx - 2.4, kx + 2.4, ky - 2.25, ky - 1.78, 0.16, 1.15)
    h.box("WoodLt", kx - 2.55, kx + 2.55, ky - 2.38, ky - 1.72, 1.15, 1.24)
    h.box("ShopCool", kx - 2.3, kx + 2.3, ky - 1.83, ky - 1.78, 1.3, 2.5)
    for j in range(6):
        h.prism(("Green", "Gold", "Red", "White", "PastelBlue", "PastelPeach")[j], h.ngon(6, 0.07, kx - 2.0 + j * 0.8, ky - 1.98), 1.24, 1.56)
    wbar = h.wall((kx - 3.0, ky - 2.26), (kx + 3.0, ky - 2.26))
    sign(h, wbar, 3.0, 2.62, 0.55, "TYRŠÁK", mat="SignBlue", letters="White", wide=2.6, d=0.03)
    # string of pennants over the beach
    for j in range(17):
        t = j / 16.0
        px, py = 8.0 + t * 42.0, 18.6 + math.sin(t * math.pi) * 1.4
        h.box(("SignRed", "Yellow", "SignBlue", "PastelGreen", "White")[j % 5], px - 0.14, px + 0.14, py - 0.02, py + 0.02, 2.95 + math.sin(t * math.pi) * 0.9, 3.22 + math.sin(t * math.pi) * 0.9)
    # ---- Tyršák car park to the south: asphalt apron, rows of bays, kerb islands, hedge
    py0, py1 = y0c = Y0 - 62.0, Y0 - 3.0
    # the apron runs from Y1+6 down to Y0-68; bays sit from Y0-60 to Y0-6
    for row, (by0, by1) in enumerate(((Y0 - 58.0, Y0 - 53.0), (Y0 - 12.0, Y0 - 7.0))):
        h.box("Line", -8.0, 50.0, by1 - 0.12 if row == 0 else by0, by1 if row == 0 else by0 + 0.12, 0.085, 0.095)
        for k in range(25):
            xx = -8.0 + k * 2.45
            h.box("Line", xx - 0.06, xx + 0.06, by0, by1, 0.085, 0.095)
        # kerb and a planted island with young trees in the middle of each row
        h.box("Pave", 14.2, 23.8, by0 + 0.9, by1 - 0.9, 0.085, 0.24)
        h.box("Grass", 14.5, 23.5, by0 + 1.2, by1 - 1.2, 0.24, 0.29)
        tree(16.4, (by0 + by1) / 2, 4.8, 1.6, z=0.29, col="LeafLt")
        tree(21.6, (by0 + by1) / 2, 5.0, 1.7, z=0.29, col="Leaf")
        h.box("SignBlue", 16.8, 21.2, by0 + 0.2, by0 + 0.32, 0.9, 1.5) if False else None
    # middle drive aisle arrow stripes
    for k in range(5):
        h.box("Line", -6.0 + k * 3.0, -3.6 + k * 3.0, (Y0 - 31.0), (Y0 - 30.8), 0.085, 0.095) if False else None
    # parking payment machine and EV charger by the entrance
    h.box("Steel", 53.6, 54.3, Y0 - 8.5, Y0 - 7.8, 0.085, 1.65)
    h.box("SignBlue", 53.65, 54.25, Y0 - 8.56, Y0 - 8.5, 1.15, 1.55)
    h.box("White", 53.8, 54.75, Y0 - 21.0, Y0 - 20.2, 0.085, 1.45)
    h.box("SignGreen", 53.85, 54.7, Y0 - 21.06, Y0 - 21.0, 1.0, 1.38)
    # low hedge separating the car park from the square, with a gap for the path
    for xa, xb in ((-13.5, -0.5), (2.5, 55.0)):
        h.box("PaveDk", xa, xb, Y0 - 1.9, Y0 - 1.2, 0.085, 0.36)
        h.box("LeafDk", xa + 0.2, xb - 0.2, Y0 - 1.75, Y0 - 1.35, 0.36, 1.25)
        h.box("Leaf", xa + 0.2, xb - 0.2, Y0 - 1.8, Y0 - 1.3, 1.25, 1.5)
    # eight simple visitors strolling or sitting
    def person(x, y, z=0.12, shirt="Cloth1", high=1.7, child=False, face=0):
        if child:
            high *= 0.68
        h.prism("Trousers", h.ngon(7, high * 0.09, x, y), z, z + high * 0.45)
        h.prism(shirt, h.ngon(7, high * 0.125, x, y), z + high * 0.44, z + high * 0.84)
        h.prism("Skin", h.ngon(7, high * 0.06, x, y), z + high * 0.84, z + high * 0.92)
        h.prism("Skin", h.ngon(6, high * 0.07, x, y), z + high * 0.92, z + high)

    for px, py, col, ch in ((-24.0, -2.0, "Cloth1", 0), (-22.6, -1.2, "Cloth2", 0), (-22.9, -1.6, "Cloth3", 1), (-4.0, 20.0, "Cloth4", 0),
                            (2.0, 21.2, "Cloth2", 0), (11.0, 15.0, "Cloth3", 0), (12.0, 15.6, "Cloth1", 1), (30.0, 9.0, "Cloth4", 0), (44.0, 12.5, "Cloth2", 0)):
        person(px, py, 0.12, col, 1.66 if not ch else 1.7, child=bool(ch))


# ============================================================================ jobs
JOBS = [
    ("ebc", 1012506, tower_ebc),
    ("1012453", 1012453, ebc_slab),
    ("1012507", 1012507, ebc_pavilion),
    ("1012524", 1012524, krasovskeho),
    ("spectrum", 1012465, spectrum),
    ("fuxova", 1012474, fuxova),
    ("vodotika", 1014139, vodotika),
    ("tyrsovo", 1012486, tyrsovo),
]


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for name, pid, fn in JOBS:
        if ONLY and name not in ONLY and str(pid) not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        h = House(**COLOURS)
        print("#", name, pid)
        try:
            fn(h, s)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", name)
            continue
        ob = export(h, f"ba_{name}", s["c"], OUT, GLOW)
        if ob is not None:
            print("   ", name, "->", f"ba_{name}.glb")


if __name__ == "__main__":
    main()
