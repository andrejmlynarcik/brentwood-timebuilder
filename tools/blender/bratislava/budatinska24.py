"""Budatinska 24 / Malina potraviny (plot 1005254), the long bent slab next to Moet on
Budatinska, from the January 2027 Google Street View (reference only): grey ground-floor band with
glazed shopfronts, salmon-orange panelled first-floor band with a white joint grid and tall
white-framed windows topped by a cream fascia, and a white/light-grey panel block above with rows
of windows and recessed loggias, flat roof. At the south-east corner the Malina grocery store:
dark charcoal fascia with white "malina" lettering and berry logo, glazed shopfront with red kick
panels and promo posters, a big white "malina" sign board on the orange band above, and a blue
parking "P" sign on a pole by the corner.
Usage: blender --background --python tools/blender/bratislava/budatinska24.py -- <raw folder>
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
from kit import KX, KY, House, export  # noqa: E402
from sustekova import COLOURS, GLOW, hsh, plot_shape  # noqa: E402

PLOT = 1005254
# Malina shop node (OSM 4670219564) in metres east/north of the plot centre (17.099701, 48.101657)
MALINA = ((17.10008 - 17.099701) * KX, (48.10151 - 48.101657) * KY)

COLS = {**COLOURS,
        "Wall": "e7e4dc", "Wall2": "d3d0c8", "Trim": "f6f3ec", "Panel": "cfccc4", "PanelDk": "4a4f52",
        "Band": "93948f", "BandDk": "7e7f7a", "Orange": "de9068", "OrangeDk": "c97c56", "Cream": "efe9d8",
        "Fascia": "2c3033", "Red": "c5392f", "RedDk": "9e2a23", "Berry": "e0525c", "Pink": "ec9aa3",
        "LeafGreen": "6f9a4a", "Board": "f5f3ed", "Letters": "f7f5ef", "RedLetters": "c5392f",
        "Frame": "f4f2ed", "Glass": "3a586b", "GlassDk": "2a4150", "GlassLt": "8fb0c0", "ShopCool": "a9c9d6",
        "SignBlue": "1f56a6", "White": "f7f5ef", "Yellow": "e5c25a", "CreamP": "f1e6c8", "Roof": "74797c",
        "Vent": "a8aaa8"}
GLOW_ON = {**GLOW, "Letters": 0.14, "RedLetters": 0.06, "SignBlue": 0.05, "Board": 0.05, "ShopCool": 0.16}


def disc(h, w, mat, sc, zc, r, d, n=14):
    h.face(mat, [w.p(sc + r * math.cos(2 * math.pi * i / n), zc + r * math.sin(2 * math.pi * i / n), d) for i in range(n)], (w.n.x, w.n.y, 0))


def berry_logo(h, w, sc, zc, r, d, bowl="Pink"):
    """The Malina mark: a pink bowl with red berries and a green leaf."""
    disc(h, w, bowl, sc, zc - r * 0.18, r, d)
    disc(h, w, "Board", sc, zc - r * 0.05, r * 0.78, d + 0.008)
    disc(h, w, bowl, sc, zc - r * 0.28, r * 0.78, d + 0.016)
    for dx, dz, rr in ((-0.32, 0.14, 0.2), (0.0, 0.3, 0.22), (0.32, 0.14, 0.2), (-0.14, -0.02, 0.18), (0.16, -0.02, 0.18)):
        disc(h, w, "Berry", sc + dx * r, zc - r * 0.16 + dz * r, rr * r, d + 0.024)
    h.face("LeafGreen", [w.p(sc + r * 0.1, zc + r * 0.62, d + 0.02), w.p(sc + r * 0.62, zc + r * 0.95, d + 0.02),
                         w.p(sc + r * 0.78, zc + r * 0.48, d + 0.02)], (w.n.x, w.n.y, 0))


def sign_wall(h, p_left, p_right, normal):
    w = h.wall(p_left, p_right)
    if w.n.x * normal.x + w.n.y * normal.y < 0:
        w = h.wall(p_right, p_left)
    return w


def build(h, s):
    p = plan(s, least=0.2)
    H = float(s.get("h") or 17.4)
    G1, G2 = 3.35, 6.7   # top of the grey ground-floor band / top of the orange band
    walls = h.walls(p)
    # find the two commercial frontage walls (the 55 m SE wing and the 37 m ESE wing where Malina sits)
    def find_wall(mx, my, length):
        return min(walls, key=lambda w: abs(w.len - length) + 0.02 * math.hypot(w.a.x + w.n.x * 0 - mx, w.a.y - my))
    w_mal = None
    best = 1e9
    for w in walls:
        # the wall of the 37 m east wing: midpoint about (23.7, -4.3)
        mx, my = w.o.x + w.a.x * w.len / 2, w.o.y + w.a.y * w.len / 2
        d = math.hypot(mx - 23.7, my + 4.3) + abs(w.len - 37.6)
        if d < best:
            best, w_mal = d, w
    best = 1e9
    w_se = None
    for w in walls:
        mx, my = w.o.x + w.a.x * w.len / 2, w.o.y + w.a.y * w.len / 2
        d = math.hypot(mx - 2.15, my + 38.8) + abs(w.len - 58.2)
        if d < best:
            best, w_se = d, w
    # Malina along w_mal: parameter of the shop node projected on the wall
    rel = Vector((MALINA[0] - w_mal.a.x, MALINA[1] - w_mal.a.y))
    s_mal = max(0.0, min(w_mal.len, rel.dot(w_mal.a)))
    s_m0, s_m1 = max(0.7, s_mal - 5.4), min(w_mal.len - 0.7, s_mal + 6.2)

    # shells: grey ground band, orange first-floor band, white block above
    h.shell("Band", p, 0, G1)
    h.shell("Orange", p, G1, G2)
    h.shell("Wall", p, G2, H)

    for wi, w in enumerate(walls):
        if w.len < 1.2:
            continue
        front = w is w_se or w is w_mal
        # ------------------------------------------------------------ ground floor band
        h.pane("Plinth", w, 0, w.len, 0, 0.22, 0.05)
        h.pane("BandDk", w, 0, w.len, G1 - 0.14, G1, 0.06)
        if w is w_mal:
            # Malina store: charcoal fascia, red kick panels, glazed front, door, posters
            h.pane("Fascia", w, s_m0 - 0.1, s_m1 + 0.1, 2.36, 3.08, 0.16)
            h.pane("Frame", w, s_m0 + 0.55, s_m1 - 0.55, 2.28, 2.4, 0.12)
            # signs on the dark fascia
            h.text(w, s_m0 + 2.1, 2.55, 0.42, "malina", "Letters", 0.2, most=3.4)
            berry_logo(h, w, s_m0 + 4.45, 2.73, 0.27, 0.2)
            h.text(w, s_m0 + 2.15, 2.44, 0.13, "potraviny", "Pink", 0.2, most=1.7)
            # shopfront bays: glass over red kick panels, white mullions
            bays = [(s_m0 + 0.15, s_mal - 0.85), (s_mal + 0.85, s_m1 - 0.15)]
            for a, b in bays:
                h.pane("Frame", w, a, b, 0.1, 2.32, 0.09)
                n = max(2, round((b - a) / 1.45))
                for i in range(n):
                    p0 = a + (b - a) * i / n + 0.07
                    p1 = a + (b - a) * (i + 1) / n - 0.07
                    h.pane("ShopCool" if i % 2 == 0 else "GlassLt", w, p0, p1, 0.62, 2.22, 0.13)
                    h.pane("Red", w, p0 - 0.05, p1 + 0.05, 0.18, 0.62, 0.15)
                    h.pane("Frame", w, p0 - 0.055, p0 + 0.02, 0.18, 2.22, 0.16)
                h.pane("Frame", w, a, b, 2.2, 2.32, 0.15)
            # glazed double entrance door in the middle
            h.pane("Frame", w, s_mal - 0.82, s_mal + 0.82, 0.08, 2.32, 0.13)
            h.pane("ShopCool", w, s_mal - 0.7, s_mal - 0.05, 0.16, 2.22, 0.17)
            h.pane("ShopCool", w, s_mal + 0.05, s_mal + 0.7, 0.16, 2.22, 0.17)
            h.pane("Frame", w, s_mal - 0.05, s_mal + 0.05, 0.16, 2.22, 0.19)
            h.pane("Red", w, s_mal - 0.7, s_mal - 0.05, 0.16, 0.52, 0.19)
            h.pane("Red", w, s_mal + 0.05, s_mal + 0.7, 0.16, 0.52, 0.19)
            # promo posters on the glass beside the door
            for ps, pw in ((s_mal - 2.1, 0.62), (s_mal + 1.95, 0.55)):
                h.pane("CreamP", w, ps, ps + pw, 1.05, 2.05, 0.21)
                h.pane("Red", w, ps, ps + pw, 1.86, 2.05, 0.23)
                h.pane("Yellow", w, ps + 0.07, ps + pw * 0.55, 1.15, 1.55, 0.23)
                h.pane("Berry", w, ps + 0.07, ps + pw - 0.07, 1.62, 1.8, 0.23)
            # small blue parking plate beside the shop door and a grey downpipe
            h.pane("SignBlue", w, s_m0 - 0.42, s_m0 - 0.08, 1.15, 1.5, 0.1)
            h.pane("White", w, s_m0 - 0.35, s_m0 - 0.15, 1.22, 1.42, 0.13)
            h.pane("BandDk", w, s_m1 + 0.55, s_m1 + 0.67, 0.1, G1 - 0.1, 0.1)
            # rest of the east wing beyond the store: glazed shopfront bays with dark fascias
            x = s_m1 + 1.2
            while x + 4.4 < w.len - 1.0:
                a, b = x, x + 4.0
                h.pane("Fascia", w, a - 0.15, b + 0.15, 2.45, 3.05, 0.12)
                h.pane("Frame", w, a, b, 0.3, 2.42, 0.09)
                nb = 3
                for i in range(nb):
                    p0 = a + (b - a) * i / nb + 0.08
                    p1 = a + (b - a) * (i + 1) / nb - 0.08
                    h.pane("ShopCool" if i % 2 else "Glass", w, p0, p1, 0.45, 2.3, 0.13)
                    h.pane("Frame", w, p0 - 0.05, p0 + 0.01, 0.45, 2.3, 0.15)
                x = b + 1.3
        elif w is w_se:
            # long south-east wing: glazed shopfronts with dark fascias and white frames
            x = 1.0
            k = 0
            while x + 4.6 < w.len - 1.0:
                a, b = x, x + 4.2
                h.pane("Fascia", w, a - 0.15, b + 0.15, 2.45, 3.05, 0.12)
                h.pane("Frame", w, a, b, 0.3, 2.42, 0.09)
                nb = 3
                for i in range(nb):
                    p0 = a + (b - a) * i / nb + 0.08
                    p1 = a + (b - a) * (i + 1) / nb - 0.08
                    h.pane("ShopCool" if (i + k) % 2 else "Glass", w, p0, p1, 0.45, 2.3, 0.13)
                    h.pane("Frame", w, p0 - 0.05, p0 + 0.01, 0.45, 2.3, 0.15)
                    if i == 0 and k % 3 == 1:
                        h.pane("Red", w, p0, p1, 1.15, 1.45, 0.16)
                x = b + 1.35
                k += 1
        else:
            # back and side walls: small ground-floor windows and a few doors
            n = max(1, int((w.len - 1.4) / 4.2))
            for i in range(n):
                sc = (i + 0.5) * w.len / n
                if hsh(PLOT, wi, i) % 4 == 0:
                    h.pane("Door", w, sc - 0.55, sc + 0.55, 0.1, 2.25, 0.1)
                    h.pane("Frame", w, sc - 0.65, sc + 0.65, 2.25, 2.4, 0.12)
                else:
                    h.pane("Frame", w, sc - 0.6, sc + 0.6, 1.05, 2.15, 0.08)
                    h.pane("GlassDk", w, sc - 0.5, sc + 0.5, 1.15, 2.05, 0.11)

        # ------------------------------------------------------------ orange first-floor band
        # white joint grid over the salmon panels
        k = max(2, round(w.len / 1.35))
        for i in range(k + 1):
            ss = min(w.len - 0.03, max(0.03, w.len * i / k))
            h.pane("Trim", w, ss - 0.028, ss + 0.028, G1 + 0.02, G2 - 0.02, 0.075)
        h.pane("Trim", w, 0, w.len, G1 + 0.02, G1 + 0.1, 0.08)
        h.pane("Trim", w, 0, w.len, (G1 + G2) / 2 - 0.035, (G1 + G2) / 2 + 0.035, 0.08)
        h.pane("Trim", w, 0, w.len, G2 - 0.1, G2 - 0.02, 0.085)
        # tall white-framed windows, single or paired in an irregular rhythm
        cw, gap = 0.92, 0.34
        x = 0.7
        j = 0
        while x + cw < w.len - 0.6:
            if w is w_mal and s_m0 - 0.3 < x < s_m0 + 5.0:
                # the white Malina sign board sits here on the orange band
                x = s_m0 + 5.0
                continue
            pair = hsh(PLOT, wi, 7, j) % 3 == 0 and x + 2 * cw + gap < w.len - 0.6
            cnt = 2 if pair else 1
            for q in range(cnt):
                a = x + q * (cw + gap)
                h.pane("Trim", w, a - 0.07, a + cw + 0.07, 4.02, 6.02, 0.1)
                h.pane("Glass" if (j + q) % 3 else "GlassDk", w, a, a + cw, 4.12, 5.92, 0.13)
                h.pane("Frame", w, a + cw / 2 - 0.035, a + cw / 2 + 0.035, 4.12, 5.92, 0.16)
                h.pane("Trim", w, a - 0.12, a + cw + 0.12, 3.95, 4.05, 0.16)
            x += cnt * cw + (cnt - 1) * gap + 0.85 + (hsh(PLOT, wi, j, 3) % 4) * 0.28
            j += 1
        # cream fascia cap projecting over the orange band
        h.pane("Cream", w, 0, w.len, G2 - 0.06, G2 + 0.3, 0.32)
        h.pane("Cream", w, 0, w.len, G2 - 0.2, G2 - 0.06, 0.5)

        # ------------------------------------------------------------ white block above
        top = H - 0.45
        nf = 4
        fh = (top - (G2 + 0.3)) / nf
        for f in range(nf):
            z0 = G2 + 0.3 + f * fh
            z1 = z0 + fh - 0.35
            h.pane("Wall2", w, 0, w.len, z0 - 0.05, z0 + 0.03, 0.06)
            bw = 3.35
            nb = max(1, round(w.len / bw))
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                kind = hsh(PLOT, wi, f, i, 11) % 5
                if kind in (1, 4) and (w.len / nb) > 2.6:
                    # recessed loggia with a white parapet
                    a, b = sc - 1.12, sc + 1.12
                    h.pane("PanelDk", w, a, b, z0 + 0.25, z1 + 0.3, 0.08)
                    h.pane("Trim", w, a - 0.08, b + 0.08, z0 + 0.3, z0 + 1.02, 0.24)
                    h.pane("Wall2", w, a, b, z0 + 1.02, z0 + 1.12, 0.28)
                    h.pane("Frame", w, a - 0.1, a, z0 + 0.25, z1 + 0.33, 0.13)
                    h.pane("Frame", w, b, b + 0.1, z0 + 0.25, z1 + 0.33, 0.13)
                else:
                    # pair of white-framed windows
                    ww = min(0.82, w.len / nb * 0.3)
                    for q in (-1, 1):
                        a = sc + q * (ww / 2 + 0.13) - ww / 2
                        h.pane("Frame", w, a - 0.06, a + ww + 0.06, z0 + 0.55, z1 - 0.05, 0.1)
                        h.pane("Glass" if (f + i) % 4 else "GlassDk", w, a, a + ww, z0 + 0.63, z1 - 0.13, 0.13)
                        h.pane("Frame", w, a + ww / 2 - 0.03, a + ww / 2 + 0.03, z0 + 0.63, z1 - 0.13, 0.15)
                        h.pane("Trim", w, a - 0.1, a + ww + 0.1, z0 + 0.47, z0 + 0.56, 0.16)
        # roof parapet band
        h.pane("Trim", w, 0, w.len, H - 0.45, H + 0.05, 0.22)
        h.pane("Wall2", w, 0, w.len, H - 0.55, H - 0.45, 0.1)

    # big white "malina" sign board on the orange band above the shop
    bs0, bs1 = s_m0 + 0.15, s_m0 + 4.95
    h.pane("Board", w_mal, bs0, bs1, 4.06, 5.02, 0.14)
    h.pane("Trim", w_mal, bs0 + 0.06, bs1 - 0.06, 5.02, 5.08, 0.17)
    h.text(w_mal, bs0 + 2.15, 4.34, 0.42, "malina", "RedLetters", 0.19, most=3.3)
    berry_logo(h, w_mal, bs0 + 4.35, 4.56, 0.25, 0.2)

    # cream canopy soffit over the shop fronts and white column at the Malina corner
    for w in (w_mal, w_se):
        h.pane("Cream", w, 0.3, w.len - 0.3, G1 - 0.02, G1 + 0.06, 0.42)
    corner = w_mal.p(0.55, 0, 0.72)
    h.prism("Trim", [(corner[0] + 0.24 * math.cos(a), corner[1] + 0.24 * math.sin(a)) for a in [i * math.pi / 6 for i in range(12)]], 0, G1)
    corner2 = w_se.p(w_se.len - 0.8, 0, 0.72)
    h.prism("Trim", [(corner2[0] + 0.24 * math.cos(a), corner2[1] + 0.24 * math.sin(a)) for a in [i * math.pi / 6 for i in range(12)]], 0, G1)

    # blue parking "P" sign on a pole by the Malina corner
    sx, sy, _ = w_mal.p(max(0.4, s_m0 - 1.4), 0, 2.3)
    h.prism("Steel", [(sx + 0.045 * math.cos(a), sy + 0.045 * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]], 0, 2.75)
    a_dir = Vector((w_mal.a.x, w_mal.a.y))
    s_left = Vector((sx + a_dir.x * 0.33 - w_mal.n.x * 0.03, sy + a_dir.y * 0.33 - w_mal.n.y * 0.03, 0))
    s_right = Vector((sx - a_dir.x * 0.33 - w_mal.n.x * 0.03, sy - a_dir.y * 0.33 - w_mal.n.y * 0.03, 0))
    sw = sign_wall(h, (s_left.x, s_left.y), (s_right.x, s_right.y), w_mal.n)
    h.pane("SignBlue", sw, 0.02, 0.64, 2.08, 2.72, 0.0)
    h.text(sw, 0.33, 2.3, 0.42, "P", "White", 0.02, most=0.4)
    h.pane("White", sw, 0.14, 0.28, 2.13, 2.2, 0.02)
    h.pane("White", sw, 0.19, 0.23, 2.13, 2.34, 0.02)
    h.pane("White", sw, 0.14, 0.28, 2.31, 2.38, 0.02)

    # flat roof: lid, parapet, lift overrun and vents
    h.lid("Roof", p, H)
    h.ring("Trim", p.exterior.coords[:], 0, 0.3, H - 0.05, H + 0.42)
    c0 = p.representative_point()
    for k, (dx, dy, lx, ly, hh) in enumerate(((0.0, 0.0, 4.2, 3.0, 2.2), (9.0, -2.0, 2.2, 1.8, 1.2), (-9.0, 4.0, 2.0, 1.6, 1.1))):
        x, y = c0.x + dx, c0.y + dy
        h.box("Vent" if k else "Wall2", x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2, H, H + hh)
        h.box("Roof", x - lx / 2 - 0.15, x + lx / 2 + 0.15, y - ly / 2 - 0.15, y + ly / 2 + 0.15, H + hh, H + hh + 0.12)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = args[0] if args else os.path.join(HERE, "..", "..", "..", "public", "models")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = plot_shape(PLOT)
    h = House(**COLS)
    build(h, s)
    export(h, f"ba_{PLOT}", s["c"], out, GLOW_ON)
    print("OK", f"ba_{PLOT}")


if __name__ == "__main__":
    main()
