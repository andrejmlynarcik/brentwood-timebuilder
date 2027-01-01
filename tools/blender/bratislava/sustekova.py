"""Petržalka's panel terrace blocks: the sample on Šustekova (south-east slab row 1014084,
1014085, 1014086, 1014087 with the long garage/shop podium and roof terrace 1014081).

This is the reusable generator for the 1970s–80s panel slabs that stand on a long low podium
with a terrace on its roof ("paneláky s veľkými terasami"). Each tall section is drawn on its
own real plot outline: 16 storeys, orange band at the first residential floor, loggias with
pastel parapet panels and glazing on both long sides, windows on the ends, lift rooms on the
roof. The podium is drawn on its (curved-ended) outline: garage doors, small shops, a paved
roof terrace with white parapet, planters, pergola and stair bulkheads. To replace another
block of this kind later, list its tall plot ids (with part index 0..n-1) in SLABS and its
podium plot ids in PODIUMS; nothing else changes.

Usage: blender --background --python tools/blender/bratislava/sustekova.py -- <raw folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt into
public/models and run register.py. Sources and guesses: docs/build/petrzalka.md.
"""
import glob
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import plan  # noqa: E402
from kit import House, axes, export  # noqa: E402
from mathutils import Vector  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# The terrace blocks found by scanning Petržalka: every long low podium (the "terasy" with garage/shop
# roofs under tall panel slab rows) and the tall slab sections standing on or beside it.
# part is the section's place along its row (0 = first), so colours vary randomly along the row.
SLABS = {}
for _row in (
    (1014084, 1014085, 1014086, 1014087),  # Šustekova, south-east row
    (1014074, 1014075, 1014076, 1014077),  # Šustekova, south-west row
    (1014177, 1014178, 1014179, 1014180),  # Šustekova, north-west row
    (1014188, 1014190, 1014192, 1014193),  # Šustekova, north-east row
    (1010704, 1010709, 1010715, 1010721),  # Osuského / Farského, west row
    (1010729, 1010735, 1010738, 1010742),  # Osuského / Farského, east row
    (1007727, 1007728, 1007729, 1007730),  # Macharova / Budatínska side, north row
    (1007732, 1007736, 1007741, 1007745),  # Macharova / Budatínska side, south row
    (1010073, 1010075, 1010078, 1010081),  # Lúky, north row
    (1010065, 1010072, 1010082, 1010079),  # Lúky, south row
    (1010070,),
):
    for _i, _pid in enumerate(_row):
        SLABS[_pid] = _i
    for _i, _pid in enumerate(_row):
        SLABS[_pid] = _i


# More Petr?alka terrace slabs requested by Andrej (January 2027), mapped from the OSM address
# points to their plot ids. Znievska 13/15/17/19 are already the 1007732/36/41/45 row above.
for _row in (
    (1005834, 1005832),              # Bohrova 3, 5
    (1015416, 1015424),              # Blagoevova 22, 24
    (1008040,),                      # Fedinova 2, 4 (one long slab)
    (1010497,),                      # Gessayova 43
    (1010416, 1010407, 1010396, 1010382, 1010381, 1010380, 1010388, 1010379, 1010387, 1010378, 1010389),  # Rovniankova 2-16
):
    for _i, _pid in enumerate(_row):
        SLABS.setdefault(_pid, _i)

PODIUMS = {
    1014081: "sustekova_se", 1014079: "sustekova_sw", 1014182: "sustekova_nw_a", 1014183: "sustekova_nw_b",
    1014186: "sustekova_ne",
    1010706: "osudskeho_w1", 1010717: "osudskeho_w2", 1010731: "osudskeho_e1", 1010740: "osudskeho_e2",
    1007733: "macharova_n", 1007742: "macharova_s",
    1010076: "luky_w", 1010085: "luky_m", 1010116: "luky_e",
}

COLOURS = dict(
    Wall="f0ebe0", Wall2="e2d9c9", Trim="f8f5ee", Frame="fcf9f2", Panel="d6d0c3", PanelDk="b1aa9d",
    White="f7f4ed", Plinth="8f897d", Accent="d98a4a", Orange="d98a4a", Glass="31526a", GlassDk="254052",
    GlassBlue="6f98b0", GlassLt="a6c7d8", Shop="4d7588", ShopCool="a9cbd8", Dark="252b2f", Iron="3a4145",
    Steel="9aa3a8", Metal="7d878c", Roof="767d80", Flat="8a8f8f", Vent="a9adaa", Door="586266", DoorDk="3d464a",
    Pink="e4b9c1", PastelBlue="b4c5d0", PastelGreen="bccbb6", PastelYellow="e6d7aa", PastelPeach="e2c2a9",
    Lilac="ccc1d2", Red="b93b33", Green="5c8a52", Yellow="e5c25a", Wood="95724f", WoodDk="5f4832",
    WoodLt="b99364", Leaf="4c7c49", LeafLt="6b9a58", LeafDk="3c6640", Board="f6f3ec", SignBlue="1f4d7a",
    SignRed="c8102e", SignGreen="2f7a4f", Deck="b8a98d", Lamp="f7e7b0", Trunk="5f4735",
)
GLOW = {
    "Glass": 0.04, "GlassDk": 0.03, "GlassBlue": 0.05, "GlassLt": 0.04, "Shop": 0.16, "ShopCool": 0.18,
    "White": 0.03, "Board": 0.03, "Letters": 0.18, "Lamp": 0.9, "Accent": 0.03, "Orange": 0.03,
}
# Muted parapet panels as on Petržalka's insulated slabs: mostly cream and white, with a little
# dusty blue, green, yellow, pink, peach or lilac, scattered at random by the hash in terrace_tower.
PARAPETS = ["Wall", "Wall", "Wall", "Wall", "Wall", "Wall", "White", "White", "White", "Wall2",
            "PastelBlue", "PastelBlue", "PastelGreen", "PastelYellow", "Pink", "PastelPeach", "Lilac", "Wall"]
SHOP_NAMES = ["POTRAVINY", "TABAK", "KVETINY", "NOVINY", "LEKÁREN", "KADERNÍCTVO", "PEKÁREŇ", "DROGÉRIA",
              "OVOCIE A ZELENINA", "REŠTAURÁCIA", "OPRAVA OBUVI", "MÄSIARSTVO"]
SHOP_COLS = ["SignRed", "SignBlue", "SignGreen", "Accent", "WoodDk"]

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
    x = 54321
    for v in a:
        x = (x * 1103515 + int(v) * 12347 + 1013904223) & 0x7FFFFFFF
    return x


def sign(h, w, s, z, high, word, mat="Board", letters="SignBlue", wide=None, d=0.14):
    if not word:
        return
    wide = wide or min(w.len - 0.6, max(len(word) * high * 0.58 + 0.9, high * 3.0))
    if w.len < wide + 0.2:
        wide = max(0.5, w.len - 0.25)
    h.pane(mat, w, s - wide / 2, s + wide / 2, z, z + high, d)
    h.text(w, s, z + high * 0.18, high * 0.68, word, letters, d + 0.04, most=wide - 0.6)


# ============================================================================ tall slab section
def terrace_tower(h, s, part=0):
    """One section of a 16-storey panel slab on a terrace podium: 43.4 m, 14 residential
    floors over a 4 m base, orange band at the first residential floor, loggias with glazing
    and pastel parapets on both long facades, windows on the ends, roof lift rooms."""
    p = plan(s, least=0.2)
    H = float(s.get("h") or 43.4)
    G = 4.0
    NF = max(12, round((H - G) / 2.8))
    F = (H - G) / NF
    NB = 5  # loggia bays on each long facade; the same across all four sections
    h.shell("Wall", p, 0, H)
    walls = h.walls(p)
    for w in walls:
        if w.len < 0.8:
            continue
        long_side = w.len > 15.0
        # ---- ground floor: panel plinth, service doors / small windows, orange band
        h.pane("Plinth", w, 0, w.len, 0, 0.5, 0.06)
        h.pane("Wall2", w, 0, w.len, 0.5, G - 0.9, 0.04)
        n = max(1, round(w.len / (5.6 if long_side else 5.0)))
        for i in range(n):
            a, b = w.len * i / n + 0.5, w.len * (i + 1) / n - 0.5
            mid = (a + b) / 2
            if (hsh(part, int(w.n.x * 10), int(w.n.y * 10), i) % 3) == 0:
                # metal entrance door with a slim canopy
                h.pane("Frame", w, mid - 0.72, mid + 0.72, 0.52, 2.5, 0.07)
                h.pane("Door", w, mid - 0.6, mid + 0.6, 0.62, 2.4, 0.1)
                h.pane("Frame", w, mid - 0.04, mid + 0.04, 0.62, 2.4, 0.125)
                h.pane("Steel", w, mid - 1.0, mid + 1.0, 2.52, 2.64, 0.45)
            else:
                # small barred cellar / stair window
                h.pane("Frame", w, mid - 0.95, mid + 0.95, 1.1, 2.35, 0.07)
                h.pane("GlassDk", w, mid - 0.82, mid + 0.82, 1.2, 2.25, 0.1)
                for k in (-1, 0, 1):
                    h.pane("Frame", w, mid + k * 0.4 - 0.035, mid + k * 0.4 + 0.035, 1.2, 2.25, 0.125)
        h.pane("Accent", w, 0, w.len, G - 0.92, G - 0.5, 0.1)
        h.pane("Accent", w, 0, w.len, G - 0.5, G + 0.08, 0.16)
        if long_side:
            # ---- long facade: loggia slabs, parapets and glazing
            for f in range(NF):
                z0 = G + f * F
                z1 = z0 + F
                # continuous projecting balcony slab
                mid = w.o + w.a * (w.len / 2) + w.n * 0.44
                h.block("White", (mid.x, mid.y), w.a, w.len - 0.15, 0.88, z0 - 0.12, z0 + 0.06)
                for i in range(NB):
                    s0, s1 = w.len * i / NB, w.len * (i + 1) / NB
                    sc = (s0 + s1) / 2
                    # parapet panel: orange on the first residential floor, pastel above
                    if f == 0:
                        col = "Accent"
                    else:
                        col = PARAPETS[hsh(part, i if w.n.x > 0 else i + 50, f, 7) % len(PARAPETS)]
                    h.pane(col, w, s0 + 0.2, s1 - 0.2, z0 + 0.06, z0 + 1.04, 0.84)
                    h.pane("White", w, s0 + 0.14, s1 - 0.14, z0 + 1.04, z0 + 1.12, 0.88)
                    # door / window behind the loggia
                    glazed = hsh(part, i, f, 11) % 6 == 0
                    gcol = "GlassBlue" if glazed else ("GlassDk" if hsh(part, i, f, 3) % 4 else "Glass")
                    zb = z0 + 0.12
                    zt = z1 - (0.42 if not glazed else 0.2)
                    h.pane("Frame", w, sc - 1.34, sc + 1.34, zb - 0.05, zt + 0.08, 0.06)
                    h.pane(gcol, w, sc - 1.22, sc + 1.22, zb + 0.05, zt - 0.04, 0.085)
                    h.pane("Frame", w, sc - 0.055, sc + 0.055, zb + 0.05, zt - 0.04, 0.11)
                # thin panel line under the next slab and vertical pilasters between bays
                h.pane("Panel", w, 0, w.len, z1 - 0.36, z1 - 0.30, 0.055)
            for i in range(NB + 1):
                s = min(w.len - 0.12, max(0.12, w.len * i / NB))
                h.pane("White", w, s - 0.17, s + 0.17, G + 0.08, H - 0.2, 0.16)
                h.pane("Wall2", w, s - 0.05, s + 0.05, G + 0.08, H - 0.2, 0.19)
        else:
            # ---- short end wall: white panels, two windows per floor, corner piers
            for f in range(NF):
                z0 = G + f * F
                z1 = z0 + F
                h.pane("Panel", w, 0, w.len, z0 - 0.05, z0 + 0.05, 0.055)
                for sc in (w.len * 0.3, w.len * 0.7):
                    h.pane("Frame", w, sc - 0.98, sc + 0.98, z0 + 0.78, z0 + 2.42, 0.06)
                    h.pane("GlassDk" if hsh(part, f, int(sc * 10)) % 3 else "GlassBlue", w, sc - 0.86, sc + 0.86, z0 + 0.9, z0 + 2.3, 0.085)
                    h.pane("Frame", w, sc - 0.05, sc + 0.05, z0 + 0.9, z0 + 2.3, 0.11)
                h.pane("Panel", w, 0, w.len, z1 - 0.36, z1 - 0.3, 0.055)
            for sc in (0.35, w.len - 0.35):
                h.pane("White", w, sc - 0.36, sc + 0.36, 0, H - 0.2, 0.12)
                h.pane("Accent", w, sc - 0.28, sc + 0.28, 0.5, G - 0.5, 0.15)
    # ---- roof: parapet, asphalt, coloured lift machine rooms and vents
    h.ring("White", p.exterior.coords[:], 0, 0.35, H - 0.25, H + 0.72)
    h.ring("Panel", p.exterior.coords[:], 0.35, 0.5, H - 0.6, H - 0.1)
    h.lid("Roof", p, H)
    c = p.representative_point()
    # one or two lift rooms per section; colours shift along the row as in photos (orange, cream, pink, yellow)
    tops = [("Accent", "Accent", "PastelPeach", "PastelYellow"), ("PastelPeach", "PastelYellow", "White", "Pink")]
    main = tops[0][part % 4]
    h.box(main, c.x - 3.0, c.x + 2.4, c.y - 2.3, c.y + 2.3, H, H + 2.9)
    h.box("Trim", c.x - 3.25, c.x + 2.65, c.y - 2.55, c.y + 2.55, H + 2.9, H + 3.18)
    h.box("Vent", c.x - 1.8, c.x - 0.2, c.y + 2.3, c.y + 2.5, H, H + 4.2)
    if part % 2 == 0:
        sec = tops[1][part % 4]
        h.box(sec, c.x + 2.5, c.x + 6.0, c.y - 6.0, c.y - 1.8, H, H + 2.5)
        h.box("Trim", c.x + 2.3, c.x + 6.2, c.y - 6.2, c.y - 1.6, H + 2.5, H + 2.75)
    for k in range(2):
        ox = (-3.4, 3.2)[k]
        oy = (-7.3, 6.8)[k]
        h.prism("Vent", h.ngon(6, 0.42, c.x + ox, c.y + oy), H, H + 1.1)
    h.box("Metal", c.x - 4.0, c.x - 3.86, c.y + 5.2, c.y + 5.34, H, H + 5.4)


# ============================================================================ terrace podium
def terrace_podium(h, s, key=""):
    """The long low podium of a panel terrace block: garage doors and small shops on both long
    sides under a white-trimmed slab, a paved roof terrace with a white parapet, planters,
    pergola, benches and the stair bulkheads rising to the slab behind."""
    p = plan(s, least=0.2)
    H = float(s.get("h") or 4.4)
    h.shell("Wall", p, 0, H)
    walls = h.walls(p)
    for w in walls:
        if w.len < 1.0:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.32, 0.06)
        long_side = w.len > 8.0
        bay_len = 5.3 if long_side else 3.6
        n = max(1, round(w.len / bay_len))
        for i in range(n):
            a, b = w.len * i / n + 0.35, w.len * (i + 1) / n - 0.35
            bw = b - a
            mid = (a + b) / 2
            k = hsh(int(w.n.x * 10), int(w.n.y * 10), i, len(key) * 7 + 3)
            garage = (k % 10) < 4 or bw < 3.0
            if garage:
                # garage door: dark roller shutter in a steel frame with horizontal slats
                h.pane("Frame", w, mid - bw * 0.42 - 0.08, mid + bw * 0.42 + 0.08, 0.3, 3.32, 0.07)
                h.pane("Door", w, mid - bw * 0.42, mid + bw * 0.42, 0.4, 3.2, 0.1)
                h.pane("DoorDk", w, mid - bw * 0.42, mid + bw * 0.42, 3.08, 3.22, 0.12)
                for j in range(1, 5):
                    zz = 0.4 + j * 0.56
                    h.pane("DoorDk", w, mid - bw * 0.42, mid + bw * 0.42, zz - 0.03, zz + 0.03, 0.12)
                h.pane("Steel", w, mid - 0.55, mid + 0.55, 3.34, 3.5, 0.32)
            else:
                # small shop: window and glazed door in a pale frame, sign and an awning
                h.pane("Frame", w, a - 0.05, b + 0.05, 0.32, 3.1, 0.06)
                h.pane("ShopCool" if k % 3 else "Shop", w, a + 0.1, b - 0.1, 0.55, 2.92, 0.085)
                h.pane("Frame", w, mid - 0.06, mid + 0.06, 0.55, 2.92, 0.11)
                h.pane("Frame", w, a + 0.1, b - 0.1, 2.16, 2.24, 0.11)
                # shop door leaf and handle on the right half
                h.pane("Frame", w, mid + 0.12, b - 0.12, 0.34, 2.52, 0.1)
                h.pane("GlassDk", w, mid + 0.24, b - 0.24, 0.5, 2.36, 0.125)
                # sign band and letters
                sgn = SHOP_NAMES[k % len(SHOP_NAMES)] if long_side else ""
                if sgn and bw > 3.4:
                    h.pane("Board" if k % 3 else SHOP_COLS[k % len(SHOP_COLS)], w, a - 0.15, b + 0.15, 3.14, 3.86, 0.14)
                    sign(h, w, mid, 3.26, 0.5, sgn, mat="Board" if k % 3 == 0 else SHOP_COLS[k % len(SHOP_COLS)],
                         letters="SignBlue" if k % 3 == 0 else "White", wide=min(bw - 0.6, len(sgn) * 0.4 + 0.5), d=0.19)
                else:
                    h.pane("Panel", w, a - 0.1, b + 0.1, 3.1, 3.86, 0.12)
                # striped or coloured awning over the shop
                acol = ("SignRed", "PastelBlue", "PastelGreen", "PastelYellow", "Accent")[k % 5]
                h.face(acol, [w.p(a, 3.95, 0.1), w.p(b, 3.95, 0.1), w.p(b, 3.55, 1.25), w.p(a, 3.55, 1.25)], (w.n.x, w.n.y, 0.6))
                h.pane("White" if k % 2 else acol, w, a, b, 3.46, 3.58, 1.28)
        h.pane("Panel", w, 0, w.len, 3.92, H - 0.25, 0.08)
        h.pane("Trim", w, 0, w.len, H - 0.3, H + 0.08, 0.2)
    # ---- roof terrace: everything is laid out in the podium's own long-axis frame so it stays
    # inside the real podium outline (the first draft used fixed north-south metre offsets, which
    # threw the pergola, planters, bulkheads and solar panels up to 47 m outside east-west podiums)
    h.lid("Deck", p, H)
    h.ring("White", p.exterior.coords[:], 0, 0.24, H, H + 0.72)
    h.ring("Trim", p.exterior.coords[:], 0.0, 0.3, H + 0.72, H + 0.84)
    h.ring("White", p.exterior.coords[:], -0.1, 0.3, H - 0.36, H - 0.04)
    c, u, L, W = axes(p)
    v = Vector((-u.y, u.x))

    def lp(a, b):
        q = c + u * a + v * b
        return (q.x, q.y)

    def tb(mat, a0, a1, b0, b1, z0, z1):
        h.prism(mat, [lp(a0, b0), lp(a1, b0), lp(a1, b1), lp(a0, b1)], z0, z1)

    # paving strips across the terrace
    nstrip = max(2, int(L / 7.5))
    for k in range(nstrip):
        aa = -L / 2 + L * (k + 0.5) / nstrip
        tb("Pave", aa - 0.1, aa + 0.1, -W / 2 + 1.3, W / 2 - 1.3, H, H + 0.03)
    # stair bulkheads rising to the slab behind, spaced along the long axis
    nb = max(1, min(3, round(L / 26.0)))
    for k in range(nb):
        aa = -L * 0.33 + L * 0.66 * k / max(1, nb - 1) if nb > 1 else 0.0
        bb = W * 0.16
        tb("White", aa - 2.0, aa + 2.0, bb - 2.6, bb + 2.6, H, H + 2.65)
        tb("Trim", aa - 2.25, aa + 2.25, bb - 2.85, bb + 2.85, H + 2.65, H + 2.9)
        tb("DoorDk", aa + 1.26, aa + 1.4, bb - 0.6, bb + 0.6, H + 0.05, H + 2.15)
        tb("Lamp", aa + 1.4, aa + 1.46, bb + 0.45, bb + 0.85, H + 2.2, H + 2.32)
    # planters along both long parapets, with low greenery and small trees
    np_ = max(2, round(L / 11.0))
    for k in range(np_):
        aa = -L * 0.4 + L * 0.8 * k / max(1, np_ - 1)
        bb = -W / 2 + 1.45 if k % 2 == 0 else W / 2 - 1.45
        p0, p1 = aa - min(3.3, L * 0.06), aa + min(3.3, L * 0.06)
        b0, b1 = bb - 1.1, bb + 1.1
        tb("White", p0 - 0.15, p1 + 0.15, b0 - 0.15, b1 + 0.15, H, H + 0.55)
        tb("LeafDk", p0, p1, b0, b1, H + 0.5, H + 0.95)
        tb("Leaf" if k % 2 else "LeafLt", p0 + 0.1, p1 - 0.1, b0 + 0.2, b1 - 0.2, H + 0.95, H + 1.35)
    nt = max(1, round(L / 17.0))
    for k in range(nt):
        aa = -L * 0.38 + L * 0.76 * (k + 0.5) / nt
        bb = W * 0.28 if k % 2 == 0 else -W * 0.28
        tx, ty = lp(aa, bb)
        h.prism("Trunk", h.ngon(6, 0.11, tx, ty), H, H + 1.5)
        h.turned("Leaf" if k % 2 else "LeafLt", tx, ty, [(0.25, H + 1.4), (1.15, H + 1.9), (1.3, H + 2.6), (0.7, H + 3.2), (0.05, H + 3.5)], 8, phase=k)
        tb("White", aa - 0.5, aa + 0.5, bb - 0.5, bb + 0.5, H, H + 0.5)
    # pergola over the middle of the terrace, scaled to the podium width
    pa, pb = -min(4.0, L * 0.1), 0.0
    hl, hw = min(3.0, L * 0.08), min(3.2, W * 0.3)
    for ia in (-hl * 0.86, hl * 0.86):
        for ib in (-hw, hw):
            tb("Wood", pa + ia - 0.11, pa + ia + 0.11, pb + ib - 0.11, pb + ib + 0.11, H, H + 2.5)
    for ib in (-hw, hw):
        tb("WoodDk", pa - hl, pa + hl, pb + ib - 0.09, pb + ib + 0.09, H + 2.5, H + 2.72)
    nr = max(3, int(hl * 2 / 0.85))
    for ix in range(nr + 1):
        aa = pa - hl + (2 * hl) * ix / nr
        tb("WoodDk", aa - 0.05, aa + 0.05, pb - hw - 0.15, pb + hw + 0.15, H + 2.72, H + 2.86)
    # table and benches under the pergola
    tb("WoodLt", pa - 1.5, pa + 1.5, pb - 0.45, pb + 0.45, H + 0.72, H + 0.8)
    for ia in (-1.2, 1.2):
        tb("Iron", pa + ia - 0.06, pa + ia + 0.06, pb - 0.35, pb + 0.35, H, H + 0.72)
    for ib in (-min(1.6, hw * 0.55), min(1.6, hw * 0.55)):
        tb("WoodLt", pa - min(1.3, hl * 0.6), pa + min(1.3, hl * 0.6), pb + ib - 0.26, pb + ib + 0.26, H + 0.42, H + 0.5)
        tb("Iron", pa - min(1.2, hl * 0.55), pa + min(1.2, hl * 0.55), pb + ib - 0.2, pb + ib + 0.2, H, H + 0.42)
    # clothes-drying racks near one end
    for k in range(2):
        aa = L * 0.34 - k * 3.6
        bb = W * 0.18
        if abs(aa) + 1.6 > L / 2 - 0.8:
            continue
        for ia in (-1.6, 1.6):
            tb("Steel", aa + ia - 0.035, aa + ia + 0.035, bb - 1.2, bb + 1.2, H + 1.75, H + 1.82)
            tb("Steel", aa + ia - 0.035, aa + ia + 0.035, bb - 1.2, bb + 1.2, H + 1.35, H + 1.4)
            for ib in (-1.2, 1.2):
                tb("Steel", aa + ia - 0.035, aa + ia + 0.035, bb + ib - 0.035, bb + ib + 0.035, H, H + 1.82)
    # a few solar panels on the roof near the opposite end
    ns = max(2, min(4, int(L * 0.22 / 4.2)))
    for k in range(ns):
        aa = -L * 0.42 + k * 4.2
        if aa + 2.3 > -L * 0.28:
            break
        bb = -W * 0.16
        pts = [(lp(aa, bb)[0], lp(aa, bb)[1], H + 0.45), (lp(aa + 3.8, bb)[0], lp(aa + 3.8, bb)[1], H + 0.45),
               (lp(aa + 3.8, bb + 2.2)[0], lp(aa + 3.8, bb + 2.2)[1], H + 1.25), (lp(aa, bb + 2.2)[0], lp(aa, bb + 2.2)[1], H + 1.25)]
        h.face("GlassDk", pts, (0, 0, 1))
        for ia in (aa + 0.1, aa + 3.7):
            tb("Steel", ia - 0.04, ia + 0.04, bb + 0.1, bb + 2.1, H, H + 0.5)


JOBS = [(str(pid), pid, (lambda h, s, part=part: terrace_tower(h, s, part))) for pid, part in SLABS.items()]
JOBS += [(str(pid), pid, (lambda h, s, key=key: terrace_podium(h, s, key))) for pid, key in PODIUMS.items()]


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    for name, pid, fn in JOBS:
        if ONLY and name not in ONLY:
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
