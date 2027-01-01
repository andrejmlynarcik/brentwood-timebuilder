"""Budatínska 77 and its neighbours in Petržalka (Lúky): the row of nine-storey panel blocks
along the south side of Budatínska (65 to 81), the taller blocks behind them, the small Café
Baluarte pavilion at Budatínska 75, the bakery shop, the Národný bezpečnostný úrad building and
the garages and kiosks round them, all built on their real tile plots.
Usage: blender --background --python tools/blender/bratislava/budatinska.py -- <raw folder> [plot ids...]
Then compress raw ba_<plot>.glb with gltf-transform optimize --compress meshopt into public/models
and run register.py. Sources and guesses: docs/build/petrzalka.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export, tidy  # noqa: E402
from sustekova import COLOURS as SCOLS, GLOW, hsh, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None
COLS = {**SCOLS, "Accent": "d98a4a", "Cafe": "6d4c3d", "Canvas": "e9e1d0", "GlassBlue": "9db8c6", "Board": "f4f1e9",
        "NbuBlue": "1f3d6b", "NbuBlueDk": "162d4d", "NbuBlueLt": "2e5a94"}
GLOW_ON = {**GLOW, "Letters": 0.16}

# plot id -> (kind, name / extra)
JOBS = {
    # The panel blocks of Budatínska (77 and its neighbours) are no longer drawn here: they use
    # the shared concrete panel-block builder in sustekova.py (terrace_tower), like every other
    # Petržalka slab. This script now only draws the services round them:
    1007675: ("baluarte", "BALUARTE"), 1005181: ("shop", "PRVÁ BRATISLAVSKÁ PEKÁRENSKÁ"),
    1005262: ("nbu", "NÁRODNÝ BEZPEČNOSTNÝ ÚRAD"), 1007549: ("low", "GARÁŽE"), 1005259: ("low", ""),
    1005252: ("low", ""), 1005260: ("low", ""), 1005263: ("low", ""), 1007551: ("low", ""), 1007677: ("low", "TS 665"),
}



def panel_block(h, s, name=""):
    p = plan(s, least=0.2)
    H = float(s.get("h") or 28.4)
    G = 3.1
    NF = max(3, round((H - G) / 2.82))
    F = (H - G) / NF
    h.shell("Wall", p, 0, H)
    walls = h.walls(p)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.55, 0.06)
        h.pane("Wall2", w, 0, w.len, 0.55, G - 0.75, 0.04)
        n = max(1, round(w.len / 5.2))
        for i in range(n):
            a, b = w.len * i / n + 0.5, w.len * (i + 1) / n - 0.5
            mid = (a + b) / 2
            if hsh(s["id"], int(w.n.x * 10), int(w.n.y * 10), i) % 3 == 0:
                h.pane("Frame", w, mid - 0.7, mid + 0.7, 0.56, 2.55, 0.07)
                h.pane("Door", w, mid - 0.58, mid + 0.58, 0.66, 2.45, 0.1)
            else:
                h.pane("Frame", w, mid - 0.95, mid + 0.95, 1.15, 2.45, 0.07)
                h.pane("GlassDk", w, mid - 0.83, mid + 0.83, 1.25, 2.35, 0.1)
        h.pane("Panel", w, 0, w.len, G - 0.75, G - 0.35, 0.09)
        long_side = w.len > 14.0
        if long_side:
            NB = max(3, round(w.len / 3.7))
            for f in range(NF):
                z0 = G + f * F
                z1 = z0 + F
                mid = w.o + w.a * (w.len / 2) + w.n * 0.42
                h.block("White", (mid.x, mid.y), w.a, w.len - 0.15, 0.84, z0 - 0.1, z0 + 0.06)
                for i in range(NB):
                    s0, s1 = w.len * i / NB, w.len * (i + 1) / NB
                    sc = (s0 + s1) / 2
                    # One calm colour for the whole block, as the renovated Budatínska panel blocks
                    # are clad in a single pale plaster: no scattered pastel panels per bay or floor.
                    col = "Wall" if f else "Wall2"
                    h.pane(col, w, s0 + 0.22, s1 - 0.22, z0 + 0.06, z0 + 1.02, 0.8)
                    h.pane("White", w, s0 + 0.16, s1 - 0.16, z0 + 1.02, z0 + 1.1, 0.84)
                    zb, zt = z0 + 0.12, z1 - 0.38
                    h.pane("Frame", w, sc - 1.28, sc + 1.28, zb - 0.05, zt + 0.08, 0.06)
                    h.pane("GlassDk" if hsh(s["id"], i, f, 3) % 4 else "Glass", w, sc - 1.16, sc + 1.16, zb + 0.05, zt - 0.04, 0.085)
                    h.pane("Frame", w, sc - 0.05, sc + 0.05, zb + 0.05, zt - 0.04, 0.11)
                h.pane("Panel", w, 0, w.len, z1 - 0.36, z1 - 0.3, 0.055)
            for i in range(NB + 1):
                sp = min(w.len - 0.12, max(0.12, w.len * i / NB))
                h.pane("White", w, sp - 0.16, sp + 0.16, G + 0.08, H - 0.2, 0.15)
        else:
            for f in range(NF):
                z0 = G + f * F
                h.pane("Panel", w, 0, w.len, z0 - 0.05, z0 + 0.05, 0.055)
                for sc in (w.len * 0.3, w.len * 0.7):
                    if w.len < 5.0:
                        break
                    h.pane("Frame", w, sc - 0.96, sc + 0.96, z0 + 0.72, z0 + 2.42, 0.06)
                    h.pane("GlassDk", w, sc - 0.84, sc + 0.84, z0 + 0.84, z0 + 2.3, 0.085)
                    h.pane("Frame", w, sc - 0.05, sc + 0.05, z0 + 0.84, z0 + 2.3, 0.11)
            for sc in (0.3, w.len - 0.3):
                h.pane("White", w, sc - 0.24, sc + 0.24, 0, H - 0.2, 0.12)
    h.ring("White", p.exterior.coords[:], 0, 0.35, H - 0.25, H + 0.72)
    h.lid("Roof", p, H)
    c = p.representative_point()
    h.box("Wall2", c.x - 2.6, c.x + 2.2, c.y - 2.0, c.y + 2.0, H, H + 2.7)
    h.box("Trim", c.x - 2.85, c.x + 2.45, c.y - 2.25, c.y + 2.25, H + 2.7, H + 2.96)
    for k in range(2):
        h.prism("Vent", h.ngon(6, 0.38, c.x + (-2.8, 2.8)[k], c.y + (4.5, -4.5)[k]), H, H + 1.0)


def low_block(h, s, name="", z=None):
    p = plan(s, least=0.2)
    Z = float(z or min(5.0, max(2.4, s.get("h") or 4.4) - 0.3))
    h.shell("Wall", p, 0, Z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.06)
        h.pane("Door" if w.len < 6 else "ShopCool", w, 0.4, w.len - 0.4, 0.45, Z - 0.45, 0.07)
        for i in range(1, max(2, round(w.len / 3.0))):
            s_ = w.len * i / max(2, round(w.len / 3.0))
            h.pane("Frame", w, s_ - 0.06, s_ + 0.06, 0.45, Z - 0.45, 0.1)
        h.pane("Trim", w, 0, w.len, Z - 0.4, Z, 0.14)
        if name and w is max(walls, key=lambda q: q.len) and w.len > len(name) * 0.55 + 1.2:
            h.pane("Board", w, w.len / 2 - min(w.len / 2 - 0.4, len(name) * 0.36 + 0.6), w.len / 2 + min(w.len / 2 - 0.4, len(name) * 0.36 + 0.6), Z + 0.1, Z + 0.62, 0.12)
            h.text(w, w.len / 2, Z + 0.19, 0.38, name, "SignBlue", 0.16, most=min(w.len - 1.0, len(name) * 0.36 + 0.2))
    h.lid("Roof", p, Z)
    h.ring("Trim", p.exterior.coords[:], 0, 0.22, Z - 0.02, Z + 0.35)


def baluarte(h, s):
    """Cafe Baluarte at Budatinska 75, from the 2026 Street View on Budatinska: a compact
    single-storey kiosk pavilion with a dark flat roof and overhang, a dark fascia band with green
    BALUARTE CAFE letters, a rust-brown vertical-slat side wall with a small notice board and a
    white-framed kiosk front with windows, service hatch and glass door. The cream awning and
    parasol terrace of the first draft are not there."""
    p = plan(s, least=0.2)
    Z = 3.25
    h.shell("Cafe", p, 0, Z)
    walls = h.walls(p)
    main = max(walls, key=lambda q: q.len)
    for w in walls:
        if w.len < 0.8:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.35, 0.07)
        h.pane("Dark", w, 0, w.len, Z - 0.74, Z, 0.14)
        if w is main:
            continue
        # dark brown vertical slats on the side/rear walls
        k = max(1, round(w.len / 0.4))
        for i in range(k):
            s0, s1 = w.len * i / k, w.len * (i + 1) / k
            h.pane("DoorDk" if i % 2 else "Cafe", w, s0 + 0.025, max(s0 + 0.05, s1 - 0.025), 0.35, Z - 0.76, 0.05 + 0.015 * (i % 2))
        if w.len > 4.2:
            h.pane("Trim", w, w.len * 0.32, w.len * 0.68, 1.15, 2.15, 0.12)
            h.pane("GlassDk", w, w.len * 0.32 + 0.08, w.len * 0.68 - 0.08, 1.23, 2.07, 0.15)
    # main front: rust-brown slat wall on the left, white kiosk front on the right
    w = main
    bw = w.len
    a0, b0 = 0.15, max(1.8, bw * 0.42)
    h.pane("Cafe", w, a0, b0, 0.35, Z - 0.76, 0.16)
    k = max(2, round((b0 - a0) / 0.34))
    for i in range(1, k):
        ss = a0 + (b0 - a0) * i / k
        h.pane("DoorDk", w, ss - 0.024, ss + 0.024, 0.35, Z - 0.76, 0.19)
    # white notice board / menu on the brown wall
    n0, n1 = a0 + (b0 - a0) * 0.18, a0 + (b0 - a0) * 0.48
    h.pane("Board", w, n0, n1, 1.1, 2.05, 0.22)
    h.pane("SignBlue", w, n0 + 0.12, n1 - 0.12, 1.3, 1.86, 0.25)
    # white kiosk front
    kb0, kb1 = b0 + 0.12, bw - 0.15
    h.pane("Canvas", w, kb0, kb1, 0.35, Z - 0.76, 0.16)
    if kb1 - kb0 > 3.0:
        # wide service window on the left and glazed door on the right
        dw = min(1.1, (kb1 - kb0) * 0.3)
        h.pane("Frame", w, kb0 + 0.25, kb1 - dw - 0.35, 0.75, 2.35, 0.22)
        h.pane("GlassDk", w, kb0 + 0.35, kb1 - dw - 0.45, 0.85, 2.25, 0.25)
        xm = (kb0 + 0.35 + kb1 - dw - 0.45) / 2
        h.pane("Frame", w, xm - 0.04, xm + 0.04, 0.85, 2.25, 0.28)
        # serving hatch at the left part
        h.pane("Dark", w, kb0 + 0.55, kb0 + (kb1 - dw - kb0) * 0.44, 1.3, 2.0, 0.28)
        # glass door
        h.pane("Frame", w, kb1 - dw, kb1 - 0.2, 0.35, 2.45, 0.22)
        h.pane("GlassDk", w, kb1 - dw + 0.1, kb1 - 0.3, 0.45, 2.35, 0.25)
        h.pane("Steel", w, kb1 - dw * 0.55, kb1 - dw * 0.55 + 0.08, 1.05, 1.45, 0.29)
    # dark fascia and green BALUARTE CAFE lettering
    h.pane("Dark", w, 0, bw, Z - 0.78, Z - 0.04, 0.22)
    h.text(w, bw / 2, Z - 0.69, 0.42, "BALUARTE CAFE", "SignGreen", 0.27, most=min(bw - 0.6, 5.2))
    # flat dark roof with a small overhang
    rp = p.buffer(0.55)
    if rp.is_empty or rp.geom_type != "Polygon":
        rp = p
    h.prism("Dark", [tuple(q) for q in list(rp.exterior.coords)[:-1]], Z - 0.22, Z + 0.08)
    h.ring("Trim", list(p.exterior.coords)[:-1], 0.0, 0.16, Z + 0.08, Z + 0.24)



def nbu(h, s):
    """National Security Authority (Budatinska 30), from the 2026 Street View: a dark-blue panelled
    three-storey podium with long white-framed ribbon windows, carrying a set-back white/grey
    apartment-style tower of about ten more storeys with rows of recessed loggias and blue vertical
    accent strips. The first draft's all-glass generic office with a huge roof sign was not this
    building."""
    p = plan(s, least=0.25)
    c, u, long, wide = axes(p)
    Zp = 10.6
    Zt = max(37.2, float(s.get("h") or 25.2) + 11.0)
    # dark blue podium
    h.shell("NbuBlue", p, 0, Zp)
    pw = h.walls(p)
    main = max(pw, key=lambda q: q.len)
    for w in pw:
        if w.len < 1.0:
            continue
        h.pane("NbuBlueDk", w, 0, w.len, 0, 0.5, 0.07)
        h.pane("NbuBlueDk", w, 0, w.len, Zp - 0.32, Zp, 0.12)
        kk = max(1, round(w.len / 2.4))
        for i in range(1, kk):
            ss = w.len * i / kk
            h.pane("NbuBlueDk", w, ss - 0.03, ss + 0.03, 0.5, Zp - 0.32, 0.05)
        for f, z0 in enumerate((2.0, 4.95, 7.9)):
            z1 = z0 + 1.55
            h.pane("Frame", w, 0.3, w.len - 0.3, z0 - 0.08, z1 + 0.08, 0.09)
            npan = max(2, round((w.len - 0.6) / 3.0))
            seg = (w.len - 0.6) / npan
            for i in range(npan):
                a = 0.3 + i * seg
                b = a + seg
                h.pane("ShopCool" if (i + f) % 3 else "GlassBlue", w, a + 0.06, b - 0.06, z0, z1, 0.12)
            for i in range(1, npan):
                ss = 0.3 + i * seg
                h.pane("NbuBlueDk", w, ss - 0.05, ss + 0.05, z0 - 0.05, z1 + 0.05, 0.15)
    h.lid("Roof", p, Zp)
    h.ring("Trim", p.exterior.coords[:], 0, 0.26, Zp - 0.05, Zp + 0.45)
    # set-back white tower on the podium
    tp = p.buffer(-5.5)
    if tp.is_empty or tp.geom_type != "Polygon":
        tp = p.buffer(-2.5)
    if tp.is_empty or tp.geom_type != "Polygon":
        tp = p
    tp = orient(tp, 1.0)
    h.shell("Wall", tp, Zp, Zt)
    tw = h.walls(tp)
    nf = max(7, round((Zt - Zp - 1.0) / 2.75))
    fh = (Zt - Zp - 0.9) / nf
    for w in tw:
        if w.len < 0.8:
            continue
        h.pane("Wall2", w, 0, w.len, Zp, Zp + 0.55, 0.07)
        # blue vertical accent strips near the corners / one side
        h.pane("NbuBlue", w, 0.0, min(1.5, w.len * 0.2), Zp, Zt - 0.55, 0.1)
        h.pane("NbuBlue", w, max(0.0, w.len - 1.0), w.len, Zp, Zt - 0.55, 0.1)
        for f in range(nf):
            z0 = Zp + 0.7 + f * fh
            z1 = z0 + fh * 0.62
            nb = max(2, round(w.len / 4.6))
            bw = (w.len - 1.2) / nb
            for i in range(nb):
                a = 0.6 + i * bw
                b = a + bw
                h.pane("Frame", w, a + 0.25, b - 0.25, z0, z1, 0.09)
                h.pane("GlassDk" if (i + f) % 3 else "Glass", w, a + 0.35, b - 0.35, z0 + 0.1, z1 - 0.08, 0.12)
                if (i + int(w.len)) % 2 == 0:
                    h.pane("Wall2", w, a + 0.18, b - 0.18, z0 - 0.08, z0 + 0.28, 0.18)
                h.pane("Frame", w, (a + b) / 2 - 0.04, (a + b) / 2 + 0.04, z0 + 0.1, z1 - 0.08, 0.15)
        for s_ in (0.22, w.len - 0.22):
            h.pane("Trim", w, s_ - 0.17, s_ + 0.17, Zp, Zt - 0.4, 0.2)
        h.pane("Trim", w, 0, w.len, Zt - 0.55, Zt + 0.05, 0.22)
    h.lid("Roof", tp, Zt)
    h.ring("Trim", tp.exterior.coords[:], 0, 0.28, Zt - 0.05, Zt + 0.5)
    # roof plant and antenna
    c0 = tp.representative_point()
    for k, (dx, dy) in enumerate(((-3.2, 2.0), (2.4, -2.0))):
        h.box("Vent", c0.x + dx - 2.0, c0.x + dx + 2.0, c0.y + dy - 1.3, c0.y + dy + 1.3, Zt, Zt + 1.5)
    h.box("Metal", c0.x - 0.07, c0.x + 0.07, c0.y - 0.07, c0.y + 0.07, Zt, Zt + 4.2)



def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for pid, (kind, name) in JOBS.items():
        if ONLY and str(pid) not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        h = House(**COLS)
        print("#", pid, kind, name)
        try:
            if kind == "panel":
                panel_block(h, s, name)
            elif kind == "low":
                low_block(h, s, name)
            elif kind == "baluarte":
                baluarte(h, s)
            elif kind == "shop":
                low_block(h, s, name, z=4.1)
            elif kind == "nbu":
                nbu(h, s)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
            continue
        export(h, f"ba_{pid}", s["c"], OUT, GLOW_ON)


if __name__ == "__main__":
    main()
