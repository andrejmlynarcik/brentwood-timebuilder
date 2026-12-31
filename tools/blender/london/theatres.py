"""London's theatre buildings beyond the landmark playhouses: one model for each distinct tile plot
with a theatre, concert hall or theatre room of its own (tools/blender/london/theatres_list.py).

The styles come from the latest street-level pictures (Mapillary street view coverage of London,
viewed December 2026, reference only) and the OpenStreetMap names, checked against each plot's
outline and height:
  westend  Portland-stone West End playhouse: rusticated ground floor, giant arched first-floor
           windows with balconettes, pilasters, sash windows, deep cornice, balustraded parapet,
           a projecting lit marquee with bulbs and the name, roof plant.
  brick    Victorian/Edwardian brick-and-terracotta theatre or hall: stucco ground floor with
           arched openings, terracotta bands, round-arched and sash windows, a shaped gable over
           the front, lit marquee, hipped slate roof.
  modern   post-war / contemporary producing theatre or arts centre: glazed foyer, concrete
           upper floors with ribbon windows, cantilevered entrance canopy, lit name board.
  hall     concert hall or converted church/hall: stone walls with pilasters and tall arched
           windows, classical portico with pediment, hipped slate roof.
  small    studio, community or fringe theatre: modest rendered/ brick front, glazed entrance,
           lit sign band, upper windows, small fly tower.
  openair  open-air stage in a park: timber stage, canopy on posts, stepped seating bank.

Usage: blender --background --python tools/blender/london/theatres.py -- <raw folder> [plot ids/styles...]
Then compress each raw lo_th_<plot>.glb with gltf-transform optimize --compress meshopt into
public/models, and run register.py. Sources and guesses: docs/build/theatres.md.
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
from london_kit import COLOURS as BASE, GLOW, House, axes, load_plots, plot_shape, poly_of, sign, window  # noqa: E402
from theatres_list import THEATRES  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# --------------------------------------------------------------------------------------------- palettes
PORTLAND = {**BASE, "Wall": "e9e1d0", "Wall2": "d3c8b3", "Trim": "f7f2e6", "Frame": "fbf8f0", "Stone": "d8cebb",
            "StoneDk": "b8ac95", "Plinth": "857f73", "Gold": "d0a544", "Marquee": "8f1f24", "Warm": "ffe0a6",
            "Letters": "f6d88a", "Bronze": "5a4a36", "GlassDk": "263e4c", "Glass": "38596b", "GlassBlue": "7097aa",
            "Red": "a5282d", "Iron": "2f3437"}
BATHS = {**PORTLAND, "Wall": "ece4d2", "Wall2": "d9ceb9", "Trim": "faf5e9", "Stone": "dcd2bd", "StoneDk": "b3a78f"}
BRICK = {**BASE, "Wall": "9b5540", "Wall2": "7d4032", "Trim": "e9dec9", "Stone": "d8cbb4", "StoneDk": "b3a48a",
         "Terracotta": "bf7150", "Slate": "545c61", "Lead": "687177", "Plinth": "6b5c52", "Marquee": "7a1c22",
         "Warm": "ffdca0", "Gold": "d2a544", "Letters": "f5d689", "Board": "f4efe2", "Red": "9e2b2b", "Iron": "2f3437"}
BRICK2 = {**BRICK, "Wall": "8a4a3c", "Wall2": "6e3a2f", "Terracotta": "c98363", "Stone": "ddd0b8"}
DECO = {**PORTLAND, "Wall": "d6c9b4", "Wall2": "b9ab94", "Trim": "f0e8d8", "Stone": "c8bca6", "StoneDk": "9f927d",
        "Frame": "5d4a35", "Bronze": "6f5436", "Glass": "2f4d5c", "GlassDk": "213743", "GlassBlue": "7397a8",
        "Marquee": "5b1d22", "Gold": "c9a24a", "Warm": "ffe0a6", "Letters": "f3d789", "Plinth": "6d6359"}
MODERN = {**BASE, "Wall": "d9d5cc", "Wall2": "bdb8ad", "Trim": "f0ede6", "Stone": "cdc7ba", "StoneDk": "a5a096",
          "Plinth": "7e7a72", "Glass": "2f4f62", "GlassDk": "223a49", "GlassBlue": "7399ad", "Frame": "34393d",
          "Marquee": "1f2a30", "Warm": "ffe2a8", "Letters": "ffffff", "Accent": "b33a32", "Board": "f2efe8",
          "Steel": "90999d", "Slate": "4f585e", "Metal": "9aa1a3"}
MODERN2 = {**MODERN, "Wall": "cfd2d0", "Wall2": "b4b9b8", "Marquee": "233746", "Accent": "c2542f"}
HALL_ST = {**BASE, "Wall": "d9cfb9", "Wall2": "c1b59c", "Trim": "f3eee0", "Frame": "f9f5ea", "Stone": "d5cab3",
           "StoneDk": "b4a88f", "Plinth": "878071", "Marquee": "243d33", "Warm": "ffe0a6", "Letters": "f1d27a",
           "Gold": "cfa345", "Slate": "566066", "Lead": "6a7479", "Roof": "6c7579"}
HALL_BR = {**HALL_ST, "Wall": "a6a093", "Wall2": "8c877c", "Stone": "c9c2b3", "StoneDk": "a39c8d", "Plinth": "716c63",
           "Marquee": "243b34"}
STUDIO = {**BASE, "Wall": "cfc6b4", "Wall2": "b3a997", "Trim": "f0ece0", "Frame": "f8f5ed", "Plinth": "817b70",
          "Glass": "315061", "GlassDk": "223946", "GlassBlue": "7096a9", "Marquee": "24323c", "Warm": "ffe2a8",
          "Letters": "ffffff", "Accent": "b23c33", "Steel": "939ca0", "Slate": "555c61", "Board": "f2efe8"}
STUDIO_BR = {**STUDIO, "Wall": "aa6850", "Wall2": "8b5240", "Trim": "efe5d3", "Marquee": "2a2320"}
STUDIO_GR = {**STUDIO, "Wall": "b6b8b1", "Wall2": "999c96", "Frame": "3c4145", "Marquee": "2f3f45", "Accent": "d0a544"}
OUTDOOR = {**BASE, "Wood": "9a7650", "WoodDk": "5f4832", "Slate": "596066", "Wall": "d8cfbd", "Stone": "c9bfab",
           "Marquee": "27474d", "Warm": "ffe0a6", "Letters": "f4e6b0", "Grass": "6f8f56", "Hedge": "486b42",
           "Frame": "3d4347", "Plinth": "857e70"}
GLOW_ON = {**GLOW, "Marquee": 0.22, "Warm": 0.9, "Letters": 0.3, "GlassBlue": 0.06, "Gold": 0.05, "Accent": 0.03}


# --------------------------------------------------------------------------------------------- helpers
def arched(h, w, s, half, z0, z1, trim="Stone", glass="GlassDk", d=0.08, sur=0.2):
    """A round-headed window: stone surround, frame, glass, glazing bars, keystone and sill."""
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


def marquee(h, w, sc, hw, name, z0=4.35, high=1.0, depth=1.5, mat="Marquee", letters="Letters", wide_extra=1.15):
    """A projecting lit canopy box with bulbs round its face and the name in glowing letters."""
    ma, mb = max(0.3, sc - hw - wide_extra), min(w.len - 0.3, sc + hw + wide_extra)
    if mb - ma < 1.6:
        return
    w.slab(mat, [(ma, z0), (mb, z0), (mb, z0 + high), (ma, z0 + high)], 0.15, depth)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, z0 + high, z0 + high + 0.13, depth)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, z0 - 0.12, z0, depth)
    nb = max(4, min(12, int((mb - ma) / 0.85)))
    for i in range(nb):
        xs = ma + 0.24 + (mb - ma - 0.48) * i / (nb - 1)
        h.pane("Warm", w, xs - 0.075, xs + 0.075, z0 + 0.06, z0 + 0.2, depth + 0.03)
        h.pane("Warm", w, xs - 0.075, xs + 0.075, z0 + high - 0.2, z0 + high - 0.06, depth + 0.03)
    h.text(w, sc, z0 + high * 0.27, high * 0.5, name, letters, depth + 0.06, most=mb - ma - 0.6)


def scaled_poly(p, k):
    c = axes(p)[0]
    return Polygon([(c.x + (x - c.x) * k, c.y + (y - c.y) * k) for x, y in list(p.exterior.coords)[:-1]])


def roof_plant(h, p, z, seed, n=3, solar=0):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    mats = (("Vent", "Dark"), ("Metal", "Vent"), ("Duct", "Dark"))
    for k, (i, j, l, wd, hh) in enumerate(((0.2, 0.1, 4.0, 2.4, 1.15), (-0.17, -0.12, 3.0, 2.0, 0.9), (0.0, 0.06, 2.2, 1.6, 0.72))):
        if k >= n or long < 12 or wide < 8:
            continue
        q = c + u * (long * i) + v * (wide * j)
        a, b = mats[(k + seed) % len(mats)]
        h.block(a, (q.x, q.y), u, l, wd, z, z + hh)
        h.block(b, (q.x, q.y), u, l * 0.72, wd * 0.6, z + hh, z + hh + 0.1)
    if solar and long > 16 and wide > 10:
        q = c - u * (long * 0.22) + v * (wide * 0.2)
        h.block("Solar", (q.x, q.y), u, min(6.0, long * 0.25), 2.4, z + 0.35, z + 0.5)


def roof_flat(h, p, z, rim=0.7, mat="Roof"):
    h.lid(mat, p, z)
    h.ring("Trim", list(p.exterior.coords)[:-1], 0, 0.3, z - 0.02, z + rim)


# --------------------------------------------------------------------------------------------- west end
def westend(h, p, name, height, seed):
    z = height - 0.5
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.75, 0.09)
        for zb in (1.35, 2.2, 3.05, 3.9):
            if w.len > 1.8:
                h.pane("StoneDk", w, 0, w.len, zb, zb + 0.065, 0.055)
        sc = w.len / 2
        n = max(1, int((w.len - 1.0) / 3.4))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 1.25 or s > w.len - 1.25:
                continue
            if w is main and abs(s - sc) < 2.0:
                continue
            h.pane("StoneDk", w, s - 0.9, s + 0.9, 0.85, 3.7, 0.065)
            h.pane("Bronze", w, s - 0.78, s + 0.78, 0.95, 3.58, 0.1)
            h.pane("GlassDk" if (i + seed) % 3 == 0 else "Glass", w, s - 0.7, s + 0.7, 1.05, 3.46, 0.13)
            h.pane("Bronze", w, s - 0.045, s + 0.045, 1.05, 3.46, 0.16)
            h.pane("Bronze", w, s - 0.7, s + 0.7, 2.28, 2.36, 0.16)
        h.pane("Stone", w, 0, w.len, 4.65, 5.25, 0.2)
        h.pane("Trim", w, 0, w.len, 5.25, 5.45, 0.3)
        # giant arched first-floor windows with stone surrounds and iron balconettes
        if w.len > 5.6:
            nb = max(1, min(4, round((w.len - 2.0) / 4.6)))
            for i in range(nb):
                s = (i + 0.5) * w.len / nb
                if s < 1.6 or s > w.len - 1.6:
                    continue
                half = min(1.15, (w.len / nb) * 0.27)
                z0, z1 = 5.95, 9.55
                if w is main and abs(s - sc) < 2.2:
                    z0, z1 = 5.95, 8.9
                arched(h, w, s, half, z0, z1, trim="Stone", glass="GlassDk" if (i + seed) % 2 else "Glass")
                h.pane("Iron", w, s - half - 0.15, s + half + 0.15, z0 - 0.8, z0 - 0.66, 0.36)
                for k in range(5):
                    xs = s - half - 0.1 + (2 * half + 0.2) * k / 4
                    h.pane("Iron", w, xs - 0.035, xs + 0.035, z0 - 0.66, z0 - 0.12, 0.37)
                h.pane("Iron", w, s - half - 0.15, s + half + 0.15, z0 - 0.14, z0 - 0.05, 0.36)
        # giant pilasters rising to the cornice
        npil = max(2, round(w.len / 4.2))
        for i in range(npil + 1):
            s = min(max(0.35, w.len * i / npil), w.len - 0.35)
            if w is main and abs(s - sc) < 0.6:
                continue
            h.pane("Trim", w, s - 0.22, s + 0.22, 5.45, z - 1.5, 0.15)
            h.pane("Stone", w, s - 0.31, s + 0.31, z - 1.78, z - 1.45, 0.21)
            h.pane("Stone", w, s - 0.3, s + 0.3, 5.45, 5.72, 0.2)
        # upper sash windows
        for z0 in (10.3, 13.9, 17.4):
            if z0 + 2.35 > z - 1.55:
                continue
            nw = max(1, int((w.len - 1.2) / 2.85))
            for i in range(nw):
                s = (i + 0.5) * w.len / nw
                if s < 0.95 or s > w.len - 0.95:
                    continue
                window(h, w, s, 0.58, z0, z0 + 2.2, trim="Stone", frame="Frame",
                       glass=("GlassDk" if (i + z0) % 5 < 1 else "Glass"))
        # cornice and balustraded parapet
        h.pane("Stone", w, 0, w.len, z - 1.35, z - 0.92, 0.32)
        h.pane("Trim", w, 0, w.len, z - 0.92, z - 0.64, 0.48)
        h.pane("StoneDk", w, 0, w.len, z - 0.64, z - 0.44, 0.26)
        if w.len > 4.5:
            nb_ = max(3, int(w.len / 1.25))
            for i in range(nb_):
                s = 0.45 + (w.len - 0.9) * i / max(1, nb_ - 1)
                h.pane("Trim", w, s - 0.11, s + 0.11, z - 0.44, z + 0.12, 0.24)
            h.pane("Stone", w, 0.25, w.len - 0.25, z + 0.08, z + 0.3, 0.26)
    # ---- the main front: stone portal, marquee with name and bulbs, carved panel
    w, sc = main, main.len / 2
    hw = min(1.9, w.len * 0.16)
    h.pane("StoneDk", w, sc - hw - 0.65, sc + hw + 0.65, 0.0, 4.6, 0.14)
    h.pane("Stone", w, sc - hw - 0.45, sc + hw + 0.45, 0.1, 4.35, 0.22)
    h.pane("Bronze", w, sc - hw, sc + hw, 0.2, 4.0, 0.28)
    h.pane("Dark", w, sc - hw + 0.18, sc + hw - 0.18, 0.28, 3.85, 0.32)
    h.pane("GlassDk", w, sc - hw + 0.3, sc + hw - 0.3, 0.35, 3.4, 0.35)
    h.pane("Warm", w, sc - hw + 0.3, sc + hw - 0.3, 3.5, 3.78, 0.35)
    for dx in (-hw * 0.55, -0.04, hw * 0.55):
        if abs(dx) < hw - 0.2:
            h.pane("Bronze", w, sc + dx - 0.05, sc + dx + 0.05, 0.35, 3.8, 0.39)
    marquee(h, w, sc, hw, name, z0=4.35, high=1.02, depth=1.55, wide_extra=1.2)
    if w.len > 8.0:
        pw = min(4.0, w.len * 0.32)
        h.pane("Stone", w, sc - pw, sc + pw, 9.95, 10.85, 0.24)
        h.pane("Trim", w, sc - pw - 0.22, sc + pw + 0.22, 9.82, 9.95, 0.3)
        h.pane("Gold", w, sc - pw * 0.5, sc + pw * 0.5, 10.22, 10.58, 0.3)
    roof_flat(h, p, z, rim=0.7, mat="Roof")
    roof_plant(h, p, z, seed, n=3)


# --------------------------------------------------------------------------------------------- brick
def brick(h, p, name, height, seed):
    z = height - 0.5
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.9, 0.09)
        h.pane("Trim", w, 0, w.len, 0.9, 4.45, 0.06)
        h.pane("Terracotta", w, 0, w.len, 4.4, 4.72, 0.16)
        h.pane("Stone", w, 0, w.len, 4.9, 5.1, 0.22)
        sc = w.len / 2
        n = max(1, int((w.len - 1.0) / 3.0))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 1.0 or s > w.len - 1.0:
                continue
            if w is main and abs(s - sc) < 1.85:
                continue
            arched(h, w, s, 0.82, 0.78, 3.62, trim="Stone", glass=("GlassDk" if (i + seed) % 3 == 0 else "Glass"), d=0.08, sur=0.17)
        zf = 5.55
        f = 0
        while zf + 2.3 < z - 1.0:
            nw = max(1, int((w.len - 1.3) / 2.75))
            for i in range(nw):
                s = (i + 0.5) * w.len / nw
                if s < 1.0 or s > w.len - 1.0:
                    continue
                if f == 0 and (i + seed) % 2 == 0:
                    arched(h, w, s, 0.6, zf, zf + 2.2, trim="Terracotta", glass=("Glass" if (i + seed) % 4 else "GlassDk"), d=0.07, sur=0.17)
                else:
                    window(h, w, s, 0.56, zf, zf + 2.02, trim="Stone", frame="Frame",
                           glass=("GlassDk" if (i + f + seed) % 5 == 0 else "Glass"))
                    h.pane("Terracotta", w, s - 0.76, s + 0.76, zf + 2.02, zf + 2.2, 0.14)
            zf += 3.25 if height < 18.5 else 3.4
            f += 1
        for ss in (0.34, w.len - 0.34):
            h.pane("Terracotta", w, max(0.0, ss - 0.3), min(w.len, ss + 0.3), 5.1, z - 0.85, 0.12)
        h.pane("Terracotta", w, 0, w.len, z - 0.85, z - 0.62, 0.22)
        h.pane("Stone", w, 0, w.len, z - 0.62, z - 0.42, 0.3)
    w, sc = main, main.len / 2
    hw = min(1.7, w.len * 0.15)
    h.pane("StoneDk", w, sc - hw - 0.55, sc + hw + 0.55, 0.0, 4.2, 0.14)
    h.pane("Terracotta", w, sc - hw - 0.35, sc + hw + 0.35, 0.12, 4.05, 0.2)
    h.pane("Dark", w, sc - hw, sc + hw, 0.2, 3.7, 0.26)
    h.pane("GlassDk", w, sc - hw + 0.2, sc + hw - 0.2, 0.3, 3.3, 0.3)
    h.pane("Warm", w, sc - hw + 0.2, sc + hw - 0.2, 3.4, 3.62, 0.3)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("Terracotta", w, sc + dx - 0.045, sc + dx + 0.045, 0.3, 3.65, 0.34)
    marquee(h, w, sc, hw, name, z0=4.25, high=0.98, depth=1.45, wide_extra=1.05)
    if w.len > 6.2:
        pw = min(w.len * 0.3, 3.4)
        zt = z - 0.55
        h.shape("Trim", w, [(sc - pw - 0.4, zt), (sc + pw + 0.4, zt), (sc + pw * 0.55, zt + 2.2), (sc, zt + 3.1), (sc - pw * 0.55, zt + 2.2)], 0.25)
        h.shape("Terracotta", w, [(sc - pw - 0.1, zt + 0.25), (sc + pw + 0.1, zt + 0.25), (sc + pw * 0.48, zt + 2.1), (sc, zt + 2.85), (sc - pw * 0.48, zt + 2.1)], 0.32)
        h.pane("Stone", w, sc - pw * 0.45, sc + pw * 0.45, zt + 0.82, zt + 1.55, 0.36)
        h.pane("Gold", w, sc - 0.45, sc + 0.45, zt + 1.02, zt + 1.38, 0.39)
        for sx in (sc - pw - 0.4, sc + pw + 0.4):
            h.pane("Stone", w, sx - 0.24, sx + 0.24, zt, zt + 1.5, 0.34)
            h.pane("Stone", w, sx - 0.34, sx + 0.34, zt + 1.5, zt + 1.72, 0.36)
    # hipped slate roof and roof detail
    pts = list(p.exterior.coords)[:-1]
    top = list(scaled_poly(p, 0.32).exterior.coords)[:-1]
    rise = 2.6
    h.loft("Slate", [(x, y, z) for x, y in pts], [(x, y, z + rise) for x, y in top])
    h.lid("Lead", scaled_poly(p, 0.32), z + rise)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    for k, (i, j) in enumerate(((0.18, 0.0), (-0.2, 0.05))):
        if long > 13 and wide > 8:
            q = c + u * (long * i) + v * (wide * j)
            h.block("Wall", (q.x, q.y), u, 0.9, 0.9, z + 1.0, z + rise + 1.4)
            h.block("Stone", (q.x, q.y), u, 1.1, 1.1, z + rise + 1.4, z + rise + 1.6)
            h.block("Terracotta", (q.x, q.y), u, 0.8, 0.8, z + rise + 1.6, z + rise + 2.7)


# --------------------------------------------------------------------------------------------- modern
def modern(h, p, name, height, seed):
    z = height - 0.5
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    band = min(5.4, max(3.6, z * 0.42))
    for w in walls:
        if w.len < 1.1:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.6, 0.09)
        n = max(2, int(w.len / 2.6))
        for i in range(n):
            a, b = 0.35 + (w.len - 0.7) * i / n, 0.35 + (w.len - 0.7) * (i + 1) / n
            h.pane("Frame", w, a, b, 0.6, band, 0.08)
            h.pane("GlassBlue" if (i + seed) % 3 == 0 else "Glass", w, a + 0.08, b - 0.08, 0.7, band - 0.12, 0.12)
            if b - a > 1.7:
                h.pane("Frame", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, 0.7, band - 0.12, 0.16)
            if b - a > 2.6:
                h.pane("Frame", w, a + 0.08, b - 0.08, band * 0.62, band * 0.62 + 0.07, 0.16)
        # canopy band over the foyer
        h.pane("Trim", w, 0, w.len, band, band + 0.34, 0.38)
        h.pane("StoneDk", w, 0, w.len, band + 0.34, band + 0.44, 0.22)
        # concrete upper floors with ribbon windows
        zf = band + 1.5
        while zf + 1.9 < z - 0.7:
            h.pane("Frame", w, 0.6, w.len - 0.6, zf - 0.1, zf + 1.92, 0.06)
            h.pane("GlassDk" if (seed % 3 == 0) else "Glass", w, 0.75, w.len - 0.75, zf, zf + 1.74, 0.1)
            m = max(2, round(w.len / 2.4))
            for i in range(m + 1):
                xs = 0.75 + (w.len - 1.5) * i / m
                h.pane("Frame", w, max(0.6, xs - 0.045), min(w.len - 0.6, xs + 0.045), zf, zf + 1.74, 0.14)
            zf += 3.05
        h.pane("Trim", w, 0, w.len, z - 0.5, z, 0.25)
        if w.len > 9.0:
            for i in range(1, max(2, round(w.len / 7.5))):
                s = w.len * i / max(2, round(w.len / 7.5))
                h.pane("Wall2", w, s - 0.3, s + 0.3, band + 0.44, z - 0.5, 0.12)
    w, sc = main, main.len / 2
    hw = min(1.9, w.len * 0.16)
    h.pane("Frame", w, sc - hw - 0.3, sc + hw + 0.3, 0.0, 3.9, 0.12)
    h.pane("Dark", w, sc - hw, sc + hw, 0.1, 3.75, 0.16)
    h.pane("GlassBlue", w, sc - hw + 0.18, sc + hw - 0.18, 0.2, 3.25, 0.2)
    h.pane("Warm", w, sc - hw + 0.18, sc + hw - 0.18, 3.35, 3.62, 0.2)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("Frame", w, sc + dx - 0.05, sc + dx + 0.05, 0.2, 3.65, 0.24)
    # cantilevered entrance canopy with slim steel posts
    ma, mb = max(0.3, sc - min(w.len * 0.4, hw + 2.9)), min(w.len - 0.3, sc + min(w.len * 0.4, hw + 2.9))
    if mb - ma > 2.0:
        w.slab("Steel", [(ma, 4.05), (mb, 4.05), (mb, 4.5), (ma, 4.5)], 0.15, 2.1)
        w.slab("Marquee", [(ma + 0.25, 5.05), (mb - 0.25, 5.05), (mb - 0.25, 5.95), (ma + 0.25, 5.95)], 0.12, 0.38)
        h.pane("Gold", w, ma + 0.25, mb - 0.25, 5.95, 6.04, 0.38)
        h.text(w, sc, 5.25, 0.56, name, "Letters", 0.44, most=mb - ma - 1.0)
        h.pane("Accent", w, ma, mb, 4.02, 4.1, 2.08)
    else:
        sign(h, w, sc, z - 2.5, 0.9, name, mat="Marquee", letters="Letters", wide=min(w.len - 2, max(3.4, len(name) * 0.58 + 1.4)))
    roof_flat(h, p, z, rim=0.8, mat="Roof")
    roof_plant(h, p, z, seed, n=3, solar=1 if height > 14 else 0)
    if height > 15 and w.len > 7:
        # a sculptural fly tower / rooflight box over the stage
        c, u, long, wide = axes(p)
        q = c + u * (long * 0.16)
        h.block("Wall2", (q.x, q.y), u, min(6.0, long * 0.3), min(5.0, wide * 0.45), z, z + 2.4)
        h.block("GlassDk", (q.x, q.y), u, min(6.0, long * 0.3) - 0.5, min(5.0, wide * 0.45) - 0.5, z + 2.4, z + 2.56)


# --------------------------------------------------------------------------------------------- hall
# --------------------------------------------------------------------------------------------- art deco
def deco(h, p, name, height, seed):
    """Streamlined 1920s-30s West End picture house / theatre: cream stone or brick-clad block,
    strong horizontal speed lines, vertical fins, ribbon windows between bands, stepped parapet,
    bronze-framed glazed entrances and a lit marquee."""
    z = height - 0.5
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.65, 0.09)
        # ground-floor shopfront / foyer glazing in bronze frames
        if w.len > 2.6:
            h.pane("Frame", w, 0.4, w.len - 0.4, 0.8, 3.65, 0.1)
            n = max(1, round((w.len - 0.8) / 3.8))
            bw = (w.len - 0.8) / n
            for i in range(n):
                a, b = 0.4 + i * bw, 0.4 + (i + 1) * bw
                h.pane("GlassDk" if (i + seed) % 3 == 0 else "Glass", w, a + 0.14, b - 0.14, 0.95, 3.55, 0.14)
                h.pane("Frame", w, a + 0.05, a + 0.14, 0.8, 3.65, 0.17)
                h.pane("Frame", w, b - 0.14, b - 0.05, 0.8, 3.65, 0.17)
                h.pane("Bronze", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, 0.95, 3.55, 0.18)
                h.pane("Warm", w, a + 0.2, b - 0.2, 3.05, 3.45, 0.18) if (i + seed) % 4 == 0 else None
        # horizontal speed lines and bands
        for zb in (3.8, 4.45, 7.55, 10.95, 14.35, 17.75):
            if zb < z - 1.4:
                if zb in (3.8, 4.45):
                    h.pane("Trim", w, 0, w.len, zb, zb + 0.2, 0.14)
                else:
                    h.pane("StoneDk", w, 0, w.len, zb, zb + 0.08, 0.06)
        # vertical stone fins
        nf = max(2, round(w.len / 4.6))
        for i in range(nf + 1):
            s = min(max(0.3, w.len * i / nf), w.len - 0.3)
            h.pane("Trim", w, s - 0.2, s + 0.2, 4.45, z - 0.85, 0.16)
        # ribbon windows between the bands
        for z0 in (4.95, 8.3, 11.7, 15.1, 18.5):
            if z0 + 2.25 > z - 1.25:
                continue
            nwin = max(1, round(w.len / 6.5))
            seg = (w.len - 0.8) / nwin
            for i in range(nwin):
                a, b = 0.4 + i * seg, 0.4 + (i + 1) * seg
                h.pane("Frame", w, a + 0.2, b - 0.2, z0, z0 + 2.15, 0.09)
                h.pane("GlassDk" if (i + int(z0)) % 4 == 0 else "Glass", w, a + 0.3, b - 0.3, z0 + 0.1, z0 + 2.05, 0.12)
                h.pane("Frame", w, (a + b) / 2 - 0.035, (a + b) / 2 + 0.035, z0 + 0.1, z0 + 2.05, 0.15)
        # stepped parapet
        h.pane("Stone", w, 0, w.len, z - 1.2, z - 0.78, 0.3)
        h.pane("Trim", w, 0, w.len, z - 0.78, z - 0.46, 0.42)
        h.pane("StoneDk", w, 0, w.len, z - 0.46, z - 0.22, 0.24)
        if w.len > 4.5:
            h.pane("Stone", w, w.len * 0.14, w.len * 0.86, z - 0.05, z + 0.55, 0.16)
            h.pane("Trim", w, w.len * 0.25, w.len * 0.75, z + 0.55, z + 0.88, 0.2)
    # ---- main front: bronze-framed glazed entrance, marquee and a tall fin sign
    w, sc = main, main.len / 2
    hw = min(2.2, w.len * 0.16)
    h.pane("Bronze", w, sc - hw - 0.5, sc + hw + 0.5, 0.0, 4.0, 0.2)
    h.pane("Dark", w, sc - hw, sc + hw, 0.12, 3.55, 0.26)
    h.pane("GlassDk", w, sc - hw + 0.12, sc + hw - 0.12, 0.22, 3.35, 0.3)
    h.pane("Warm", w, sc - hw + 0.12, sc + hw - 0.12, 3.45, 3.75, 0.3)
    for dx in (-hw * 0.55, -0.04, hw * 0.55):
        if abs(dx) < hw - 0.2:
            h.pane("Bronze", w, sc + dx - 0.05, sc + dx + 0.05, 0.22, 3.75, 0.34)
    marquee(h, w, sc, min(2.0, hw + 0.15), name, z0=4.15, high=0.95, depth=1.65, wide_extra=1.45, mat="Marquee", letters="Letters")
    if w.len > 8.0:
        # tall projecting fin over the entrance with the house name in gold letters
        fw = min(2.6, w.len * 0.18)
        f0, f1 = max(4.6, z - 9.0), min(z - 1.1, 14.5)
        h.pane("Stone", w, sc - fw, sc + fw, 5.3, f1, 0.34)
        h.pane("Trim", w, sc - fw - 0.18, sc + fw + 0.18, f1, f1 + 0.35, 0.4)
        h.pane("Gold", w, sc - fw * 0.55, sc + fw * 0.55, f0 + 1.0, f0 + 1.6, 0.4)
    roof_flat(h, p, z, rim=0.75, mat="Roof")
    roof_plant(h, p, z, seed, n=2)


def hall(h, p, name, height, seed):
    eave = max(8.6, height - 4.2)
    ztop = height
    h.shell("Wall", p, 0, eave)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 1.1:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 1.0, 0.1)
        h.pane("Wall2", w, 0, w.len, 1.0, 1.18, 0.07)
        h.pane("Stone", w, 0, w.len, eave - 0.95, eave - 0.5, 0.22)
        h.pane("Trim", w, 0, w.len, eave - 0.5, eave, 0.34)
        n = max(1, int((w.len - 1.2) / 3.1))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 1.0 or s > w.len - 1.0:
                continue
            if w is main and abs(s - w.len / 2) < 1.8:
                continue
            arched(h, w, s, 0.62, 1.65, min(eave - 1.7, 6.7), trim="StoneDk",
                   glass=("GlassDk" if (i + seed) % 3 == 0 else "Glass"), d=0.07, sur=0.18)
            h.pane("Stone", w, s - 0.9, s + 0.9, 1.25, 1.47, 0.2)
        npil = max(2, round(w.len / 3.9))
        for i in range(npil + 1):
            s = min(max(0.35, w.len * i / npil), w.len - 0.35)
            if w is main and abs(s - w.len / 2) < 1.35:
                continue
            h.pane("Stone", w, s - 0.24, s + 0.24, 1.0, eave - 0.95, 0.15)
            h.pane("Trim", w, s - 0.32, s + 0.32, eave - 1.2, eave - 0.95, 0.2)
    # main front: classical portico with columns, entablature, pediment with oculus, doors and sign
    w, sc = main, main.len / 2
    hw = min(1.6, w.len * 0.14)
    h.pane("StoneDk", w, sc - hw - 0.5, sc + hw + 0.5, 0.0, 3.9, 0.13)
    h.pane("Dark", w, sc - hw, sc + hw, 0.15, 3.55, 0.2)
    h.pane("GlassDk", w, sc - hw + 0.18, sc + hw - 0.18, 0.25, 3.2, 0.24)
    h.pane("Warm", w, sc - hw + 0.18, sc + hw - 0.18, 3.28, 3.5, 0.24)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("StoneDk", w, sc + dx - 0.05, sc + dx + 0.05, 0.25, 3.55, 0.28)
    pw = min(w.len * 0.56, 7.2)
    ncol = 6 if pw > 5.6 else 4
    for k in range(ncol):
        xs = sc - pw / 2 + pw * k / (ncol - 1)
        h.pane("Trim", w, xs - 0.24, xs + 0.24, 1.15, 5.35, 0.95)
        h.pane("Stone", w, xs - 0.32, xs + 0.32, 0.85, 1.15, 1.02)
        h.pane("Trim", w, xs - 0.33, xs + 0.33, 5.35, 5.62, 1.04)
    h.pane("Stone", w, sc - pw / 2 - 0.55, sc + pw / 2 + 0.55, 0.42, 0.85, 1.05)
    h.pane("Stone", w, sc - pw / 2 - 0.45, sc + pw / 2 + 0.45, 5.62, 6.25, 0.98)
    h.pane("Trim", w, sc - pw / 2 - 0.3, sc + pw / 2 + 0.3, 5.82, 6.08, 1.04)
    h.shape("Stone", w, [(sc - pw / 2 - 0.6, 6.25), (sc + pw / 2 + 0.6, 6.25), (sc, 8.35)], 0.92)
    h.shape("Wall2", w, [(sc - pw / 2 + 0.25, 6.47), (sc + pw / 2 - 0.25, 6.47), (sc, 7.98)], 1.0)
    # round oculus in the pediment
    ox = [sc + 0.52 * math.cos(2 * math.pi * k / 12) for k in range(12)]
    oz = [7.05 + 0.52 * math.sin(2 * math.pi * k / 12) for k in range(12)]
    h.shape("GlassDk", w, list(zip(ox, oz)), 1.05)
    # glowing name board on the entablature
    if w.len > 5.5:
        h.pane("Marquee", w, sc - pw / 2, sc + pw / 2, 5.68, 6.2, 1.1)
        h.text(w, sc, 5.76, 0.38, name, "Letters", 1.15, most=pw - 0.8)
    # hipped slate roof, lead ridges, roof vents
    pts = list(p.exterior.coords)[:-1]
    top = list(scaled_poly(p, 0.26).exterior.coords)[:-1]
    h.loft("Slate", [(x, y, eave) for x, y in pts], [(x, y, ztop) for x, y in top])
    h.lid("Lead", scaled_poly(p, 0.26), ztop)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # copper fleche / roof lantern on the ridge
    q = c + u * (long * 0.18)
    h.block("Wall", (q.x, q.y), u, 1.7, 1.7, ztop - 0.3, ztop + 2.0)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        px, py = q.x + (u.x * sx + v.x * sy) * 0.85, q.y + (u.y * sx + v.y * sy) * 0.85
        h.block("Dark", (px, py), u, 0.32, 0.32, ztop + 0.2, ztop + 1.7)
        h.block("GlassBlue", (px, py), u, 0.42, 0.42, ztop + 1.7, ztop + 1.94)
    h.cone("Copper", [(q.x - 1.05, q.y - 1.05, ztop + 2.55), (q.x + 1.05, q.y - 1.05, ztop + 2.55),
                      (q.x + 1.05, q.y + 1.05, ztop + 2.55), (q.x - 1.05, q.y + 1.05, ztop + 2.55)], (q.x, q.y, ztop + 4.0))
    h.block("Gold", (q.x, q.y), u, 0.1, 0.1, ztop + 4.0, ztop + 4.7)


# --------------------------------------------------------------------------------------------- small
def small(h, p, name, height, seed):
    z = height - 0.45
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    main = max(walls, key=lambda w: w.len)
    for w in walls:
        if w.len < 0.9:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.65, 0.08)
        h.pane("Wall2", w, 0, w.len, 0.65, 0.8, 0.05)
        h.pane("Trim", w, 0, w.len, z - 0.42, z, 0.18)
        h.pane("StoneDk", w, 0, w.len, 3.5, 3.72, 0.14)
        sc = w.len / 2
        n = max(1, int((w.len - 0.9) / 2.7))
        for i in range(n):
            s = (i + 0.5) * w.len / n
            if s < 0.9 or s > w.len - 0.9:
                continue
            if w is main and abs(s - sc) < 1.55:
                continue
            h.pane("Frame", w, s - 0.85, s + 0.85, 0.85, 3.2, 0.07)
            h.pane("GlassDk" if (i + seed) % 3 == 0 else "Glass", w, s - 0.75, s + 0.75, 0.95, 3.1, 0.1)
            h.pane("Frame", w, s - 0.045, s + 0.045, 0.95, 3.1, 0.14)
            h.pane("Trim", w, s - 0.95, s + 0.95, 0.72, 0.85, 0.16)
        # upper floors
        zf = 4.35
        while zf + 1.9 < z - 0.6:
            nw = max(1, int((w.len - 1.0) / 2.8))
            for i in range(nw):
                s = (i + 0.5) * w.len / nw
                if s < 0.9 or s > w.len - 0.9:
                    continue
                window(h, w, s, 0.52, zf, zf + 1.75, trim="Wall2", frame="Frame",
                       glass=("GlassDk" if (i + zf) % 4 < 1 else "Glass"))
            zf += 2.85
    w, sc = main, main.len / 2
    hw = min(1.5, w.len * 0.15)
    h.pane("Dark", w, sc - hw - 0.25, sc + hw + 0.25, 0.05, 3.25, 0.12)
    h.pane("GlassBlue", w, sc - hw, sc + hw, 0.15, 3.05, 0.16)
    h.pane("Warm", w, sc - hw, sc + hw, 2.35, 2.95, 0.16)
    for dx in (-hw * 0.5, -0.04, hw * 0.5):
        if abs(dx) < hw - 0.2:
            h.pane("Frame", w, sc + dx - 0.045, sc + dx + 0.045, 0.15, 3.05, 0.2)
    ma, mb = max(0.3, sc - hw - 1.0), min(w.len - 0.3, sc + hw + 1.0)
    w.slab("Marquee", [(ma, 3.5), (mb, 3.5), (mb, 4.35), (ma, 4.35)], 0.15, 1.1)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, 4.35, 4.46, 1.1)
    h.pane("Gold", w, ma - 0.05, mb + 0.05, 3.39, 3.5, 1.1)
    h.text(w, sc, 3.67, 0.5, name, "Letters", 1.15, most=mb - ma - 0.6)
    if w.len > 5.0:
        sign(h, w, sc, z - 1.2, 0.55, name, mat="Marquee", letters="Letters", wide=min(w.len - 1.6, max(3.0, len(name) * 0.36 + 1.0)))
    roof_flat(h, p, z, rim=0.55, mat="Slate" if seed % 2 else "Roof")
    c, u, long, wide = axes(p)
    if long > 9 and wide > 5.5 and z > 8:
        v = Vector((-u.y, u.x))
        q = c + u * (long * 0.18)
        h.block("Wall2", (q.x, q.y), u, min(4.4, long * 0.3), min(4.0, wide * 0.5), z, z + 2.1)
        h.block("Slate", (q.x, q.y), u, min(4.8, long * 0.3 + 0.4), min(4.4, wide * 0.5 + 0.4), z + 2.1, z + 2.35)


# --------------------------------------------------------------------------------------------- open air
def openair(h, p, name, height, seed):
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    L, W = max(8.0, long), max(6.0, wide)
    stage = c + u * (L * 0.27)
    # timber stage deck and back wall / screen
    h.block("WoodDk", (stage.x, stage.y), u, 1.9, 3.3, 0.0, 1.05)
    h.block("Stone", (stage.x - u.x * 1.25, stage.y - u.y * 1.25), u, 0.9, 0.45, 0.0, 0.5)
    bw = stage + u * 1.25
    h.block("Wall", (bw.x, bw.y), v, W * 0.78, 0.5, 0.0, 4.9)
    h.block("WoodDk", (bw.x - u.x * 0.3, bw.y - u.y * 0.3), v, W * 0.8, 0.22, 4.9, 5.25)
    # stage canopy on four posts
    cw = W * 0.84
    cc = stage + u * 0.1
    h.block("Slate", (cc.x, cc.y), u, 3.6, cw, 5.0, 5.35)
    for su in (-1.35, 1.35):
        for sv in (-cw / 2 + 0.25, cw / 2 - 0.25):
            q = cc + u * su + v * sv
            h.block("WoodDk", (q.x, q.y), u, 0.2, 0.2, 0.0, 5.0)
    # name board on the canopy front
    fl, fr = cc - u * 1.82 + v * (cw / 2), cc - u * 1.82 - v * (cw / 2)
    w = h.wall((fl.x, fl.y), (fr.x, fr.y))
    h.pane("Marquee", w, 0.4, cw - 0.4, 5.0, 5.85, 0.06)
    h.text(w, cw / 2, 5.16, 0.5, name, "Letters", 0.1, most=cw - 1.2)
    # stepped seating bank facing the stage
    for k in range(4):
        q = c + u * (L * 0.02 - k * 1.5)
        h.block("Wood" if k % 2 else "Stone", (q.x, q.y), v, W * 0.66, 1.3, 0.0, 0.35 + k * 0.42)
    # timber balustrade posts along the sides, planted beds
    for sgn in (-1, 1):
        for k in range(3):
            q = c + u * (L * (0.12 - k * 0.15)) + v * (sgn * W * 0.36)
            h.block("Hedge", (q.x, q.y), u, 1.1, 0.7, 0.0, 0.75)
            h.block("WoodDk", (q.x + u.x * 1.0, q.y + u.y * 1.0), u, 0.12, 0.12, 0.0, 1.6)


DRAW = {"westend": westend, "brick": brick, "modern": modern, "deco": deco, "hall": hall, "small": small, "openair": openair}


def palette(style, pid):
    if style == "westend":
        return BATHS if pid % 3 == 0 else PORTLAND
    if style == "brick":
        return BRICK2 if pid % 2 else BRICK
    if style == "modern":
        return MODERN2 if pid % 3 == 0 else MODERN
    if style == "deco":
        return DECO
    if style == "hall":
        return HALL_BR if pid % 2 else HALL_ST
    if style == "small":
        return (STUDIO_BR, STUDIO_GR, STUDIO)[pid % 3]
    return OUTDOOR


def export(h, name, at, out, glow=GLOW_ON):
    for f in [f for f in h.bm.faces if f.calc_area() < 1e-6]:
        h.bm.faces.remove(f)
    used = {f.material_index for f in h.bm.faces}
    ob = h.finish(name, "LO_", (at[1], at[0]))
    for i, mat in enumerate(ob.data.materials):
        k = glow.get(mat.name[3:].split(".")[0])
        if k and i in used:
            b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
            b.inputs["Emission Strength"].default_value = k
    for o in bpy.context.scene.objects:
        o.select_set(o is ob)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + ".glb"), export_format="GLB", use_selection=True)
    return ob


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
            if pid not in load_plots():
                print("MISSING", pid, name)
                continue
            s = plot_shape(pid)
            poly = poly_of(s, 0.18)
            if poly.is_empty or poly.area < 12:
                print("EMPTY", pid, name, round(poly.area if not poly.is_empty else 0, 1))
                continue
            h = House(**palette(style, pid))
            DRAW[style](h, poly, name, height, pid)
            export(h, f"lo_th_{pid}", s["c"], OUT)
            made += 1
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid, name)
            continue
    print("built", made, "theatres")


if __name__ == "__main__":
    main()
