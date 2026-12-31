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

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export, tidy  # noqa: E402
from sustekova import COLOURS as SCOLS, GLOW, hsh, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None
COLS = {**SCOLS, "Accent": "d98a4a", "Cafe": "6d4c3d", "Canvas": "e9e1d0", "GlassBlue": "9db8c6", "Board": "f4f1e9"}
GLOW_ON = {**GLOW, "Letters": 0.16}

# plot id -> (kind, name / extra)
JOBS = {
    # nine-storey panel blocks along Budatínska (Budatínska 65–81, three sections of 77 included)
    1007676: ("panel", "BUDATÍNSKA 77"), 1007679: ("panel", "BUDATÍNSKA 79"), 1007680: ("panel", "BUDATÍNSKA 81"),
    1007684: ("panel", "BUDATÍNSKA 83"), 1007673: ("panel", "BUDATÍNSKA 75"), 1007671: ("panel", "BUDATÍNSKA 73"),
    1007669: ("panel", "BUDATÍNSKA 71"), 1007670: ("panel", "BUDATÍNSKA 69"), 1005182: ("panel", "BUDATÍNSKA 67"),
    # taller 12-storey blocks behind the row
    1007672: ("panel", "BUDATÍNSKA 63"), 1007674: ("panel", "BUDATÍNSKA 65/A"),
    # lower blocks on Lietavská / behind
    1007567: ("panel", ""), 1007572: ("panel", ""), 1007575: ("panel", ""), 1007577: ("panel", ""), 1007583: ("panel", ""),
    # services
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
                    col = ("Wall", "Wall", "White", "Wall2", "PastelBlue", "PastelGreen", "PastelYellow", "Pink", "PastelPeach")[
                        hsh(s["id"], i if w.n.x > 0 else i + 40, f, 5) % 9
                    ]
                    if f == 0:
                        col = "Wall2"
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
    h.box(["Accent", "PastelPeach", "PastelYellow", "White"][s["id"] % 4], c.x - 2.6, c.x + 2.2, c.y - 2.0, c.y + 2.0, H, H + 2.7)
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
    """Café Baluarte at Budatínska 75: a low glazed café pavilion with a dark fascia and name, canvas
    awning, pavement terrace with tables, chairs and parasols under the panel blocks."""
    p = plan(s, least=0.2)
    Z = 3.6
    h.shell("Wall", p, 0, Z)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.3, 0.06)
        h.pane("Frame", w, 0.25, w.len - 0.25, 0.4, Z - 0.75, 0.06)
        h.pane("ShopCool", w, 0.4, w.len - 0.4, 0.55, Z - 0.9, 0.09)
        nm = max(2, round(w.len / 1.5))
        for i in range(nm + 1):
            s_ = 0.4 + (w.len - 0.8) * i / nm
            h.pane("Frame", w, s_ - 0.05, s_ + 0.05, 0.55, Z - 0.9, 0.12)
        h.pane("Cafe", w, 0, w.len, Z - 0.9, Z, 0.16)
    w = max(walls, key=lambda q: q.len)
    h.pane("Board", w, w.len * 0.15, w.len * 0.85, Z - 0.72, Z - 0.16, 0.2)
    h.text(w, w.len / 2, Z - 0.64, 0.42, "BALUARTE", "Cafe", 0.24, most=w.len * 0.62)
    # canvas awning over the front and the terrace
    c = p.representative_point()
    h.face("Canvas", [w.p(0.2, Z - 0.05, 0.15), w.p(w.len - 0.2, Z - 0.05, 0.15), w.p(w.len - 0.2, 2.55, 2.4), w.p(0.2, 2.55, 2.4)], (w.n.x, w.n.y, 0.5))
    mid = w.o + w.a * (w.len / 2) + w.n * 2.5
    h.box("Pave", mid.x - 3.4, mid.x + 3.4, mid.y - 1.3, mid.y + 1.3, 0.08, 0.13)
    for k, (ox, oy) in enumerate(((-2.2, -0.55), (0.0, 0.55), (2.2, -0.45), (2.5, 0.75))):
        tx, ty = mid.x + ox, mid.y + oy
        h.prism("Steel", h.ngon(6, 0.05, tx, ty), 0.13, 0.78)
        h.prism("WoodLt", h.ngon(12, 0.42, tx, ty), 0.78, 0.84)
        for a in (0.4, 2.2, 4.2):
            cxx, cyy = tx + 0.75 * math.cos(a), ty + 0.75 * math.sin(a)
            h.prism("Cafe", h.ngon(8, 0.2, cxx, cyy), 0.13, 0.56)
            h.prism("WoodDk", h.ngon(8, 0.24, cxx, cyy), 0.56, 0.62)
    for px, py, col in ((mid.x - 2.7, mid.y - 0.9, "Canvas"), (mid.x + 2.7, mid.y + 0.9, "Accent")):
        h.prism("Steel", h.ngon(6, 0.04, px, py), 0.13, 2.35)
        h.cone(col, [(px + 1.25 * math.cos(2 * math.pi * j / 10), py + 1.25 * math.sin(2 * math.pi * j / 10), 2.0) for j in range(10)], (px, py, 2.55))
    h.lid("Roof", p, Z)
    h.ring("Trim", p.exterior.coords[:], 0, 0.25, Z - 0.02, Z + 0.42)


def nbu(h, s):
    """Národný bezpečnostný úrad (Budatínska 30): a modern stone-and-glass office block with
    vertical fins, entrance canopy, flagpole and the office's name on the front."""
    p = plan(s, least=0.2)
    Z = float(s.get("h") or 25.2) - 0.4
    h.shell("Wall", p, 0, Z)
    walls = h.walls(p)
    G = 4.6
    NF = max(3, round((Z - G) / 3.2))
    F = (Z - G) / NF
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.6, 0.07)
        h.pane("ShopCool", w, 0.4, w.len - 0.4, 0.7, G - 0.7, 0.08)
        for i in range(1, max(2, round(w.len / 3.4))):
            s_ = w.len * i / max(2, round(w.len / 4.0))
            h.pane("Frame", w, s_ - 0.08, s_ + 0.08, 0.7, G - 0.7, 0.11)
        h.pane("Trim", w, 0, w.len, G - 0.7, G - 0.1, 0.26)
        for f in range(NF):
            z0 = G + f * F
            h.pane("Glass" if f % 2 else "GlassDk", w, 0.35, w.len - 0.35, z0 + 0.7, z0 + F - 0.55, 0.06)
            nm = max(2, round(w.len / 1.9))
            for i in range(nm + 1):
                s_ = 0.35 + (w.len - 0.7) * i / nm
                h.pane("Frame", w, s_ - 0.05, s_ + 0.05, z0 + 0.65, z0 + F - 0.5, 0.1)
            h.pane("Wall2", w, 0, w.len, z0, z0 + 0.7, 0.1)
        for i in range(max(2, round(w.len / 5.5)) + 1):
            s_ = min(w.len - 0.15, max(0.15, w.len * i / max(2, round(w.len / 5.5))))
            h.pane("Trim", w, s_ - 0.25, s_ + 0.25, G, Z - 0.4, 0.15)
        h.pane("Trim", w, 0, w.len, Z - 0.5, Z, 0.2)
    w = max(walls, key=lambda q: q.len)
    sc = w.len / 2
    hw = min(2.6, w.len * 0.16)
    h.pane("Dark", w, sc - hw, sc + hw, 0.1, 3.6, 0.2)
    h.pane("GlassBlue", w, sc - hw + 0.25, sc + hw - 0.25, 0.25, 3.45, 0.24)
    h.pane("Frame", w, sc - 0.07, sc + 0.07, 0.25, 3.45, 0.27)
    h.pane("Trim", w, sc - hw - 1.4, sc + hw + 1.4, 3.65, 4.1, 1.1)
    if w.len > 16:
        wide = min(w.len - 4, 20.0)
        h.pane("Board", w, sc - wide / 2, sc + wide / 2, Z - 2.3, Z - 1.25, 0.22)
        h.text(w, sc, Z - 2.16, 0.88, "NÁRODNÝ BEZPEČNOSTNÝ ÚRAD", "SignBlue", 0.28, most=wide - 1.0)
    h.ring("Trim", p.exterior.coords[:], 0, 0.35, Z - 0.05, Z + 0.6)
    h.lid("Roof", p, Z)
    c, u, long, wide = axes(p)
    for k, (i, j) in enumerate(((0.2, 0.1), (-0.2, -0.12), (0.0, 0.2))):
        q = c + u * (long * i) + Vector((-u.y, u.x)) * (wide * j)
        h.block("Vent", (q.x, q.y), u, 4.0, 2.4, Z, Z + 1.2)
    fp = c - u * (long * 0.34) + Vector((-u.y, u.x)) * (wide * 0.2)
    h.box("Metal", fp.x - 0.06, fp.x + 0.06, fp.y - 0.06, fp.y + 0.06, Z, Z + 5.5)
    h.box("Board", fp.x, fp.x + 1.5, fp.y - 0.02, fp.y + 0.02, Z + 4.5, Z + 5.4)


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
