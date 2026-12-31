"""Bratislava's theatre buildings beyond the landmarks (the historic and new Slovak National
Theatre, Reduta) and the plots that already have models: Divadlo Aréna, Dom kultúry Ružinov (Ívery),
Nová scéna, Bratislavské bábkové divadlo, Janart, Divadlo v stodole, Amfiteáter Železná studnička,
Gašparko, Funnylicious, Štúdio 12, Meteorit and Ticho. One ba_<plot>.glb per distinct plot, keyed
"#<plot>" by register.py.

Styles follow the latest street-level pictures (Mapillary street view coverage of Bratislava, viewed
December 2026, reference only) and the OpenStreetMap names, on each plot's real outline and height:
  historic  cream two-storey classical theatre with arched windows, pilasters, cornice, hipped
            tile roof and a name board over the entrance (Divadlo Aréna);
  culture   socialist-era culture house: stone facade, tall glazed foyer with columns, flat roof,
            fly tower and big lettering (Dom kultúry Ružinov);
  modern    post-war/contemporary theatre with glazed foyer, stone upper floor, entrance canopy and
            lit name board (Nová scéna, Bratislavské bábkové divadlo, Janart);
  small     studio/community theatre inside its own low building (Gašparko, Funnylicious, Štúdio 12,
            Meteorit, Ticho);
  barn      whitewashed barn with a red tile roof and timber doors (Divadlo v stodole);
  openair   forest amphitheatre: timber stage, canopy and stepped seating (Amfiteáter Železná studnička).

Usage: blender --background --python tools/blender/bratislava/theatres.py -- <raw folder> [plot ids/styles...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt into public/models
and run register.py. Sources and guesses: docs/build/theatres.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import BASE, House, axes, export  # noqa: E402
from sustekova import COLOURS as SCOLS, GLOW, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# plot -> (name on the board, style, height in metres)
THEATRES = {
    1010770: ("DIVADLO ARÉNA", "historic", 9.8),
    1033912: ("DOM KULTÚRY RUŽINOV", "culture", 11.4),
    1011165: ("NOVÁ SCÉNA", "modern", 19.0),
    1012766: ("BRATISLAVSKÉ BÁBKOVÉ DIVADLO", "modern", 13.4),
    1027621: ("JANART", "modern", 11.0),
    1010246: ("GAŠPARKO", "small", 5.2),
    1012918: ("FUNNYLICIOUS", "small", 9.2),
    1012827: ("ŠTÚDIO 12", "small", 12.6),
    1012794: ("METEORIT", "small", 12.6),
    1013160: ("TICHO", "small", 12.0),
    1065123: ("DIVADLO V STODOLE", "barn", 6.4),
    1015915: ("AMFITEÁTER ŽELEZNÁ STUDNIČKA", "openair", 4.4),
}

HIST = {**SCOLS, "Wall": "eadfc6", "Wall2": "d3c5a8", "Trim": "faf3e3", "Frame": "fbf6ea", "Stone": "d9cdb4",
        "StoneDk": "b6a98d", "Plinth": "8a8272", "Tile": "a65a42", "Slate": "5d6468", "Lead": "6d777b",
        "Roof": "7a8284", "Board": "2d3f36", "Letters": "f4e2a8", "Gold": "d5aa42", "Marquee": "2d3f36", "Warm": "ffe2a8",
        "GlassDk": "2a414d", "Bronze": "5a4a36"}
CULT = {**SCOLS, "Wall": "e3dccb", "Wall2": "c9c0ab", "Trim": "f6f1e4", "Frame": "3a3e42", "Stone": "d2c8b4",
        "StoneDk": "aca08a", "Plinth": "837c70", "Glass": "33566a", "GlassDk": "26414f", "GlassBlue": "6f97aa",
        "Slate": "555e63", "Roof": "757d80", "Marquee": "26333b", "Board": "26333b", "Letters": "f5e7b2",
        "Warm": "ffe2a8", "Gold": "d5aa42", "Accent": "b33a32", "Copper": "6f9a8a"}
MOD = {**CULT, "Wall": "d8d3c8", "Wall2": "bcb7ab", "Trim": "f1eee6", "Marquee": "1f2c34", "Accent": "2d6a7a"}
MOD2 = {**MOD, "Wall": "cfd3d1", "Wall2": "b2b8b7", "Marquee": "233746", "Accent": "c2542f"}
SMAL = {**SCOLS, "Wall": "d5cbb8", "Wall2": "b8ad98", "Trim": "f4efe2", "Frame": "faf6ec", "Plinth": "837c70",
        "Glass": "315061", "GlassDk": "223946", "GlassBlue": "7096a9", "Marquee": "24323c", "Letters": "ffffff",
        "Warm": "ffe2a8", "Accent": "b23c33", "Slate": "555c61", "Board": "f2efe8"}
SMAL_BR = {**SMAL, "Wall": "aa6850", "Wall2": "8b5240", "Trim": "efe5d3", "Marquee": "2a2320"}
BARN = {**BASE, "Wall": "e7e0d0", "Wall2": "cbc3b2", "Trim": "f6f2e8", "Frame": "5a4534", "WoodDk": "57402d",
        "Wood": "8a6645", "Tile": "a6523c", "Stone": "c9c0ad", "Frame2": "3c3430", "Marquee": "4a2f22",
        "Letters": "f4e6b0", "Slate": "5d6268", "GlassDk": "263d48", "Warm": "ffe0a6"}
OPEN = {**BASE, "Wall": "d8cfbd", "Wood": "9a7650", "WoodDk": "5f4832", "Slate": "596066", "Marquee": "27474d",
        "Warm": "ffe0a6", "Letters": "f4e6b0", "Hedge": "486b42", "Grass": "6f8f56", "Frame2": "3d4347",
        "Plinth": "857e70", "Stone": "c9bfab"}
GLOW_ON = {**GLOW, "Marquee": 0.2, "Letters": 0.24, "Warm": 0.95, "GlassBlue": 0.06, "Gold": 0.05, "Accent": 0.03}


# --------------------------------------------------------------------------------------------- helpers
def arched(h, w, s, half, z0, z1, trim="Stone", glass="GlassDk", d=0.08, sur=0.2):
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


def window(h, w, s, half, z0, z1, trim="Trim", frame="Frame", glass="Glass", d=0.07):
    h.pane(trim, w, s - half - 0.15, s + half + 0.15, z0 - 0.14, z1 + 0.2, d - 0.02)
    h.pane(frame, w, s - half, s + half, z0, z1, d)
    h.pane(glass, w, s - half + 0.09, s + half - 0.09, z0 + 0.1, z1 - 0.1, d + 0.02)
    h.pane(frame, w, s - 0.045, s + 0.045, z0 + 0.1, z1 - 0.1, d + 0.04)
    h.pane(frame, w, s - half + 0.09, s + half - 0.09, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, d + 0.04)
    h.pane(trim, w, s - half - 0.22, s + half + 0.22, z0 - 0.2, z0 - 0.06, d + 0.05)


def marquee(h, w, sc, hw, name, z0=3.1, high=0.85, depth=1.25, mat="Marquee", letters="Letters", extra=0.9):
    ma, mb = max(0.25, sc - hw - extra), min(w.len - 0.25, sc + hw + extra)
    if mb - ma < 1.5:
        return
    w.slab(mat, [(ma, z0), (mb, z0), (mb, z0 + high), (ma, z0 + high)], 0.14, depth)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, z0 + high, z0 + high + 0.11, depth)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, z0 - 0.1, z0, depth)
    nb = max(4, min(10, int((mb - ma) / 0.8)))
    for i in range(nb):
        xs = ma + 0.22 + (mb - ma - 0.44) * i / (nb - 1)
        h.pane("Warm", w, xs - 0.07, xs + 0.07, z0 + 0.05, z0 + 0.17, depth + 0.03)
        h.pane("Warm", w, xs - 0.07, xs + 0.07, z0 + high - 0.17, z0 + high - 0.05, depth + 0.03)
    h.text(w, sc, z0 + high * 0.26, high * 0.5, name, letters, depth + 0.06, most=mb - ma - 0.55)


def board(h, w, sc, z0, high, name, mat="Marquee", letters="Letters", wide=None, d=0.16):
    if not name:
        return
    wide = wide or min(w.len - 0.8, max(2.8, len(name) * high * 0.58 + 1.2))
    if wide > w.len - 0.5:
        wide = w.len - 0.5
    h.pane(mat, w, sc - wide / 2, sc + wide / 2, z0, z0 + high, d)
    h.text(w, sc, z0 + high * 0.2, high * 0.62, name, letters, d + 0.05, most=wide - 0.55)


def scaled_poly(p, k):
    c = axes(p)[0]
    return Polygon([(c.x + (x - c.x) * k, c.y + (y - c.y) * k) for x, y in list(p.exterior.coords)[:-1]])


def roof_flat(h, p, z, rim=0.65, mat="Slate"):
    h.lid(mat, p, z)
    h.ring("Trim", list(p.exterior.coords)[:-1], 0, 0.28, z - 0.02, z + rim)


def roof_plant(h, p, z, seed, n=3):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k, (i, j, l, wd, hh) in enumerate(((0.2, 0.1, 3.8, 2.3, 1.05), (-0.17, -0.12, 2.9, 1.9, 0.85), (0.0, 0.06, 2.1, 1.5, 0.7))):
        if k >= n or long < 11 or wide < 7:
            continue
        q = c + u * (long * i) + v * (wide * j)
        h.block("Vent" if "Vent" in h.names else "Metal", (q.x, q.y), u, l, wd, z, z + hh)
        h.block("Dark" if "Dark" in h.names else "Slate", (q.x, q.y), u, l * 0.72, wd * 0.6, z + hh, z + hh + 0.1)


# --------------------------------------------------------------------------------------------- historic
def historic(h, p, name, height, seed):
    eave = max(3.6, height - 3.4)
    h.shell("Wall", p, 0, eave)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.8, 0.09)
        h.pane("Wall2", w, 0, w.len, 0.8, 0.96, 0.06)
        h.pane("Stone", w, 0, w.len, eave - 0.8, eave - 0.42, 0.2)
        h.pane("Trim", w, 0, w.len, eave - 0.42, eave, 0.3)
        n = max(1, int((w.len - 1.2) / 3.1))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 1.0 or s > w.len - 1.0:
                continue
            if w is main and abs(s - w.len / 2) < 1.7:
                continue
            arched(h, w, s, 0.62, 1.05, min(eave - 1.0, 3.75), trim="StoneDk", glass=("GlassDk" if (i + seed) % 3 == 0 else "Glass"), d=0.07, sur=0.17)
            h.pane("Stone", w, s - 0.88, s + 0.88, 0.9, 1.1, 0.18)
        npil = max(2, round(w.len / 4.0))
        for i in range(npil + 1):
            s = min(max(0.32, w.len * i / npil), w.len - 0.32)
            if w is main and abs(s - w.len / 2) < 1.3:
                continue
            h.pane("Stone", w, s - 0.22, s + 0.22, 0.96, eave - 0.8, 0.14)
    w, sc = main, main.len / 2
    hw = min(1.45, w.len * 0.14)
    h.pane("StoneDk", w, sc - hw - 0.45, sc + hw + 0.45, 0.0, 3.25, 0.13)
    h.pane("Dark", w, sc - hw, sc + hw, 0.15, 2.95, 0.2)
    h.pane("GlassDk", w, sc - hw + 0.18, sc + hw - 0.18, 0.25, 2.65, 0.24)
    h.pane("Warm", w, sc - hw + 0.18, sc + hw - 0.18, 2.2, 2.55, 0.24)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("StoneDk", w, sc + dx - 0.045, sc + dx + 0.045, 0.25, 2.95, 0.28)
    marquee(h, w, sc, hw, name, z0=3.3, high=0.82, depth=1.15, extra=0.8)
    # hipped tile roof, ridge and roof vents
    pts = list(p.exterior.coords)[:-1]
    top = list(scaled_poly(p, 0.3).exterior.coords)[:-1]
    ztop = height
    h.loft("Tile", [(x, y, eave) for x, y in pts], [(x, y, ztop) for x, y in top])
    h.lid("Lead", scaled_poly(p, 0.3), ztop)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k, i in enumerate((0.18, -0.18)):
        if long > 12 and wide > 8:
            q = c + u * (long * i)
            h.block("Wall", (q.x, q.y), u, 0.85, 0.85, ztop - 0.9, ztop + 0.7)
            h.block("StoneDk", (q.x, q.y), u, 1.05, 1.05, ztop + 0.7, ztop + 0.86)
            h.block("Tile", (q.x, q.y), u, 0.75, 0.75, ztop + 0.86, ztop + 1.8)


# --------------------------------------------------------------------------------------------- culture house
def culture(h, p, name, height, seed):
    z = height - 0.4
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    band = min(4.8, max(3.4, z * 0.4))
    for w in walls:
        if w.len < 1.1:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.7, 0.09)
        h.pane("StoneDk", w, 0, w.len, 0.7, 0.86, 0.06)
        # tall glazed foyer below the stone band
        n = max(2, int(w.len / 2.5))
        for i in range(n):
            a, b = 0.4 + (w.len - 0.8) * i / n, 0.4 + (w.len - 0.8) * (i + 1) / n
            h.pane("Frame", w, a, b, 0.86, band, 0.08)
            h.pane("GlassBlue" if (i + seed) % 3 == 0 else "Glass", w, a + 0.08, b - 0.08, 0.96, band - 0.1, 0.12)
            if b - a > 1.6:
                h.pane("Frame", w, (a + b) / 2 - 0.045, (a + b) / 2 + 0.045, 0.96, band - 0.1, 0.16)
        h.pane("Trim", w, 0, w.len, band, band + 0.38, 0.42)
        h.pane("StoneDk", w, 0, w.len, band + 0.38, band + 0.48, 0.24)
        # stone upper storey with tall windows between piers
        z0 = band + 1.25
        z1 = z - 1.15
        nw = max(1, int((w.len - 1.2) / 3.4))
        for i in range(nw):
            s = (i + 0.5) * w.len / nw
            if s < 1.1 or s > w.len - 1.1:
                continue
            h.pane("StoneDk", w, s - 0.95, s + 0.95, z0 - 0.2, z1 + 0.2, 0.07)
            h.pane("Frame", w, s - 0.78, s + 0.78, z0, z1, 0.11)
            h.pane("GlassDk" if (i + seed) % 4 == 0 else "Glass", w, s - 0.68, s + 0.68, z0 + 0.1, z1 - 0.1, 0.14)
            h.pane("Frame", w, s - 0.045, s + 0.045, z0 + 0.1, z1 - 0.1, 0.17)
            h.pane("Frame", w, s - 0.68, s + 0.68, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, 0.17)
            h.pane("Trim", w, s - 1.0, s + 1.0, z0 - 0.35, z0 - 0.18, 0.2)
        npier = max(2, round(w.len / 5.5))
        for i in range(npier + 1):
            s = min(max(0.45, w.len * i / npier), w.len - 0.45)
            h.pane("Wall2", w, s - 0.34, s + 0.34, band + 0.48, z - 0.55, 0.17)
        h.pane("Trim", w, 0, w.len, z - 0.55, z, 0.3)
    w, sc = main, main.len / 2
    # projecting glazed entrance with two columns and a deep canopy
    hw = min(1.9, w.len * 0.15)
    h.pane("Dark", w, sc - hw - 0.3, sc + hw + 0.3, 0.05, 3.5, 0.14)
    h.pane("GlassBlue", w, sc - hw, sc + hw, 0.15, 3.25, 0.18)
    h.pane("Warm", w, sc - hw, sc + hw, 2.5, 3.15, 0.18)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("Frame", w, sc + dx - 0.05, sc + dx + 0.05, 0.15, 3.3, 0.22)
    ma, mb = max(0.3, sc - min(w.len * 0.4, hw + 2.6)), min(w.len - 0.3, sc + min(w.len * 0.4, hw + 2.6))
    w.slab("Trim", [(ma, 3.7), (mb, 3.7), (mb, 4.12), (ma, 4.12)], 0.15, 2.3)
    if mb - ma > 1.8:
        for sx in (ma + 0.5, mb - 0.5):
            h.pane("Stone", w, sx - 0.2, sx + 0.2, 0.0, 3.7, 2.1)
            h.pane("StoneDk", w, sx - 0.3, sx + 0.3, 0.0, 0.35, 2.15)
        board(h, w, sc, 4.65, 1.0, name, wide=mb - ma - 0.7, d=0.42)
    else:
        board(h, w, sc, z - 1.4, 0.7, name, d=0.2)
    roof_flat(h, p, z, rim=0.7, mat="Slate")
    roof_plant(h, p, z, seed, n=3)
    c, u, long, wide = axes(p)
    if long > 12 and wide > 9:
        q = c + u * (long * 0.18)
        h.block("Wall2", (q.x, q.y), u, min(6.5, long * 0.3), min(5.2, wide * 0.45), z, z + 2.6)
        h.block("Slate", (q.x, q.y), u, min(7.0, long * 0.3 + 0.5), min(5.7, wide * 0.45 + 0.5), z + 2.6, z + 2.86)
        h.block("Dark", (q.x, q.y), u, 3.6, 1.0, z + 2.86, z + 3.3)


# --------------------------------------------------------------------------------------------- modern
def modern(h, p, name, height, seed):
    z = height - 0.45
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    band = min(5.4, max(3.5, z * 0.38))
    for w in walls:
        if w.len < 1.1:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.65, 0.09)
        n = max(2, int(w.len / 2.6))
        for i in range(n):
            a, b = 0.35 + (w.len - 0.7) * i / n, 0.35 + (w.len - 0.7) * (i + 1) / n
            h.pane("Frame", w, a, b, 0.65, band, 0.08)
            h.pane("GlassBlue" if (i + seed) % 3 == 0 else "Glass", w, a + 0.08, b - 0.08, 0.75, band - 0.12, 0.12)
            if b - a > 1.7:
                h.pane("Frame", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, 0.75, band - 0.12, 0.16)
        h.pane("Trim", w, 0, w.len, band, band + 0.34, 0.38)
        h.pane("StoneDk", w, 0, w.len, band + 0.34, band + 0.44, 0.22)
        zf = band + 1.45
        while zf + 1.85 < z - 0.9:
            h.pane("StoneDk", w, 0.65, w.len - 0.65, zf - 0.12, zf + 1.9, 0.06)
            h.pane("GlassDk" if seed % 3 == 0 else "Glass", w, 0.8, w.len - 0.8, zf, zf + 1.7, 0.11)
            m = max(2, round(w.len / 2.5))
            for i in range(m + 1):
                xs = 0.8 + (w.len - 1.6) * i / m
                h.pane("Frame", w, max(0.65, xs - 0.045), min(w.len - 0.65, xs + 0.045), zf, zf + 1.7, 0.15)
            zf += 2.95
        h.pane("Trim", w, 0, w.len, z - 0.45, z, 0.24)
    w, sc = main, main.len / 2
    hw = min(1.8, w.len * 0.15)
    h.pane("Frame", w, sc - hw - 0.28, sc + hw + 0.28, 0.0, 3.6, 0.12)
    h.pane("Dark", w, sc - hw, sc + hw, 0.1, 3.45, 0.16)
    h.pane("GlassBlue", w, sc - hw + 0.18, sc + hw - 0.18, 0.2, 2.95, 0.2)
    h.pane("Warm", w, sc - hw + 0.18, sc + hw - 0.18, 3.05, 3.34, 0.2)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("Frame", w, sc + dx - 0.05, sc + dx + 0.05, 0.2, 3.35, 0.24)
    ma, mb = max(0.3, sc - min(w.len * 0.4, hw + 2.6)), min(w.len - 0.3, sc + min(w.len * 0.4, hw + 2.6))
    if mb - ma > 2.0:
        w.slab("StoneDk", [(ma, 3.75), (mb, 3.75), (mb, 4.15), (ma, 4.15)], 0.15, 2.0)
        board(h, w, sc, 4.75, 0.95, name, wide=mb - ma - 0.6, d=0.4)
    else:
        board(h, w, sc, z - 1.5, 0.75, name, d=0.2)
    roof_flat(h, p, z, rim=0.75, mat="Slate")
    roof_plant(h, p, z, seed, n=3)
    if height > 14 and w.len > 7:
        c, u, long, wide = axes(p)
        q = c + u * (long * 0.16)
        h.block("Wall2", (q.x, q.y), u, min(5.6, long * 0.3), min(4.6, wide * 0.45), z, z + 2.2)
        h.block("Slate", (q.x, q.y), u, min(6.0, long * 0.3 + 0.4), min(5.0, wide * 0.45 + 0.4), z + 2.2, z + 2.44)


# --------------------------------------------------------------------------------------------- small
def small(h, p, name, height, seed):
    z = height - 0.42
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    band = min(3.2, max(2.4, z * 0.5))
    for w in walls:
        if w.len < 0.9:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.6, 0.08)
        h.pane("Trim", w, 0, w.len, z - 0.4, z, 0.18)
        sc = w.len / 2
        n = max(1, int((w.len - 0.9) / 2.6))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 0.9 or s > w.len - 0.9:
                continue
            if w is main and abs(s - sc) < 1.45:
                continue
            h.pane("Frame", w, s - 0.85, s + 0.85, 0.8, band, 0.07)
            h.pane("GlassDk" if (i + seed) % 3 == 0 else "Glass", w, s - 0.75, s + 0.75, 0.9, band - 0.1, 0.1)
            if s - 0.75 + 0.15 < s + 0.75:
                h.pane("Frame", w, s - 0.045, s + 0.045, 0.9, band - 0.1, 0.14)
            h.pane("Trim", w, s - 0.95, s + 0.95, 0.68, 0.8, 0.16)
        zf = band + 0.95
        while zf + 1.7 < z - 0.55:
            nw = max(1, int((w.len - 1.0) / 2.7))
            for i in range(nw):
                s = (i + 0.5) * w.len / nw
                if s < 0.9 or s > w.len - 0.9:
                    continue
                window(h, w, s, 0.5, zf, zf + 1.55, trim="Wall2", frame="Frame",
                       glass=("GlassDk" if (i + zf) % 4 < 1 else "Glass"))
            zf += 2.6
    w, sc = main, main.len / 2
    hw = min(1.4, w.len * 0.15)
    h.pane("Dark", w, sc - hw - 0.22, sc + hw + 0.22, 0.05, 2.95, 0.12)
    h.pane("GlassBlue", w, sc - hw, sc + hw, 0.15, 2.75, 0.16)
    h.pane("Warm", w, sc - hw, sc + hw, 2.05, 2.65, 0.16)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("Frame", w, sc + dx - 0.045, sc + dx + 0.045, 0.15, 2.75, 0.2)
    marquee(h, w, sc, hw, name, z0=3.05, high=0.8, depth=1.0, extra=0.75)
    if w.len > 5.0:
        board(h, w, sc, z - 1.15, 0.52, name, wide=min(w.len - 1.6, max(2.8, len(name) * 0.34 + 1.0)), d=0.2)
    roof_flat(h, p, z, rim=0.5, mat="Slate" if seed % 2 else "Tile" if "Tile" in h.names else "Slate")
    if z > 8 and main.len > 8:
        c, u, long, wide = axes(p)
        q = c + u * (long * 0.16)
        if long > 8 and wide > 5:
            h.block("Wall2", (q.x, q.y), u, min(4.0, long * 0.3), min(3.8, wide * 0.45), z, z + 1.9)
            h.block("Slate", (q.x, q.y), u, min(4.4, long * 0.3 + 0.4), min(4.2, wide * 0.45 + 0.4), z + 1.9, z + 2.12)


# --------------------------------------------------------------------------------------------- barn
def barn(h, p, name, height, seed):
    eave = max(2.8, height - 2.6)
    h.shell("Wall", p, 0, eave)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 0.9:
            continue
        h.pane("Stone", w, 0, w.len, 0, 0.55, 0.09)
        h.pane("WoodDk", w, 0, w.len, eave - 0.28, eave, 0.14)
        # timber framing posts and rails on the whitewashed walls
        for ss in (0.3, w.len - 0.3):
            h.pane("WoodDk", w, max(0.0, ss - 0.12), min(w.len, ss + 0.12), 0.55, eave - 0.28, 0.1)
        h.pane("WoodDk", w, 0, w.len, 1.85, 2.0, 0.09)
        n = max(1, int((w.len - 1.0) / 2.5))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 0.9 or s > w.len - 0.9 or (w is main and abs(s - w.len / 2) < 1.2):
                continue
            if w.len > 5.0:
                h.pane("Frame", w, s - 0.5, s + 0.5, 2.35, 3.35, 0.07)
                h.pane("GlassDk" if (i + seed) % 2 else "Warm", w, s - 0.42, s + 0.42, 2.43, 3.27, 0.1)
                h.pane("Frame", w, s - 0.04, s + 0.04, 2.43, 3.27, 0.13)
    w, sc = main, main.len / 2
    hw = min(1.25, w.len * 0.14)
    # big timber double doors with stone lintel and glowing opening
    h.pane("Stone", w, sc - hw - 0.4, sc + hw + 0.4, 0.0, 2.75, 0.13)
    h.pane("WoodDk", w, sc - hw, sc + hw, 0.05, 2.5, 0.18)
    h.pane("Wood", w, sc - hw + 0.14, sc + hw - 0.14, 0.15, 2.4, 0.22)
    h.pane("Warm", w, sc - 0.22, sc + 0.22, 0.9, 2.1, 0.25)
    for dx in (-hw * 0.55, hw * 0.55):
        h.pane("WoodDk", w, sc + dx - 0.04, sc + dx + 0.04, 0.15, 2.4, 0.26)
        h.pane("Frame", w, sc + dx * 1.45 - 0.12, sc + dx * 1.45 + 0.12, 0.15, 2.4, 0.26)
    board(h, w, sc, 2.75, 0.62, name, mat="Marquee", wide=min(w.len - 0.8, max(2.6, len(name) * 0.36 + 1.0)), d=0.3)
    # red tile gable roof with eave overhang and little bell turret
    pts = list(p.exterior.coords)[:-1]
    top = list(scaled_poly(p, 0.2).exterior.coords)[:-1]
    h.loft("Tile", [(x, y, eave) for x, y in pts], [(x, y, height) for x, y in top])
    h.lid("Tile", scaled_poly(p, 0.2), height)
    h.ring("WoodDk", list(p.exterior.coords)[:-1], -0.25, 0.12, eave - 0.16, eave)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    q = c + u * (long * 0.2)
    h.block("Wall", (q.x, q.y), u, 1.1, 1.1, height - 0.7, height + 0.8)
    h.block("WoodDk", (q.x, q.y), u, 1.3, 1.3, height + 0.8, height + 0.95)
    h.cone("Tile", [(q.x - 0.8, q.y - 0.8, height + 0.95), (q.x + 0.8, q.y - 0.8, height + 0.95),
                    (q.x + 0.8, q.y + 0.8, height + 0.95), (q.x - 0.8, q.y + 0.8, height + 0.95)], (q.x, q.y, height + 2.0))


# --------------------------------------------------------------------------------------------- open air
def openair(h, p, name, height, seed):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    L, W = max(9.0, long), max(7.0, wide)
    stage = c + u * (L * 0.27)
    h.block("WoodDk", (stage.x, stage.y), u, 1.9, 3.4, 0.0, 1.0)
    h.block("Stone", (stage.x - u.x * 1.25, stage.y - u.y * 1.25), u, 0.9, 0.5, 0.0, 0.45)
    bw = stage + u * 1.25
    h.block("Wall", (bw.x, bw.y), v, W * 0.76, 0.5, 0.0, 4.6)
    h.block("WoodDk", (bw.x - u.x * 0.3, bw.y - u.y * 0.3), v, W * 0.8, 0.24, 4.6, 4.95)
    cw = W * 0.84
    cc = stage + u * 0.1
    h.block("Slate", (cc.x, cc.y), u, 3.6, cw, 4.7, 5.05)
    for su in (-1.35, 1.35):
        for sv in (-cw / 2 + 0.25, cw / 2 - 0.25):
            q = cc + u * su + v * sv
            h.block("WoodDk", (q.x, q.y), u, 0.2, 0.2, 0.0, 4.7)
    fl, fr = cc - u * 1.82 + v * (cw / 2), cc - u * 1.82 - v * (cw / 2)
    w = h.wall((fl.x, fl.y), (fr.x, fr.y))
    h.pane("Marquee", w, 0.4, cw - 0.4, 4.72, 5.55, 0.06)
    h.text(w, cw / 2, 4.88, 0.48, name, "Letters", 0.1, most=cw - 1.2)
    for k in range(4):
        q = c + u * (L * 0.02 - k * 1.45)
        h.block("Wood" if k % 2 else "Stone", (q.x, q.y), v, W * 0.66, 1.3, 0.0, 0.35 + k * 0.4)
    for sgn in (-1, 1):
        for k in range(3):
            q = c + u * (L * (0.12 - k * 0.15)) + v * (sgn * W * 0.37)
            h.block("Hedge", (q.x, q.y), u, 1.1, 0.7, 0.0, 0.72)
            h.block("WoodDk", (q.x + u.x * 1.0, q.y + u.y * 1.0), u, 0.12, 0.12, 0.0, 1.55)


DRAW = {"historic": historic, "culture": culture, "modern": modern, "small": small, "barn": barn, "openair": openair}


def palette(style, pid):
    if style == "historic":
        return HIST
    if style == "culture":
        return CULT
    if style == "modern":
        return MOD2 if pid % 2 else MOD
    if style == "small":
        return SMAL_BR if pid % 2 else SMAL
    if style == "barn":
        return BARN
    return OPEN


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    made = 0
    for pid, (name, style, height) in sorted(THEATRES.items()):
        if ONLY and str(pid) not in ONLY and style not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            s = plot_shape(pid)
            s["id"] = pid
            p = plan(s, least=0.2)
            if p.is_empty or p.area < 12:
                print("EMPTY", pid, name, round(p.area if not p.is_empty else 0, 1))
                continue
            h = House(**palette(style, pid))
            DRAW[style](h, p, name, height, pid)
            export(h, f"ba_{pid}", s["c"], OUT, GLOW_ON)
            made += 1
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid, name)
            continue
    print("built", made, "theatres")


if __name__ == "__main__":
    main()
