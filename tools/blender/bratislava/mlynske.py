"""The Mlynské nivy quarter between Most Apollo and BBC V: the office and residential buildings that
stand from Košická and Landererova street up to Bratislava Business Center V. Outlines and heights
are the real plots from public/data/bratislava/tiles; looks come from Mapillary and Street View photos
(see docs/build/mlynske-nivy.md, which also says what is a guess).

Usage (inside Blender, or with blender --background --python):
    OUT = r"<folder for raw glbs>"   # optional; defaults to public/models
    ONLY = ["klingerka", ...]        # optional; defaults to all
    exec(open("tools/blender/bratislava/mlynske.py", encoding="utf8").read())
or: blender --background --python tools/blender/bratislava/mlynske.py -- <out folder> [names...]

Then compress each raw file and register it:
    bun x @gltf-transform/cli optimize RAW/ba_<plot>.glb public/models/ba_<plot>.glb --compress meshopt
    python tools/blender/bratislava/register.py
"""
import glob
import json
import os
import sys

import bpy
from mathutils import Vector

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export  # noqa: E402
from landmarks import lonlat, spots  # noqa: E402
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

# key -> plot id in the map data (the model file is ba_<plot id>.glb)
AREA = {
    # by Most Apollo, Košická and Landererova
    "klingerka": 1015576, "landererova12": 1015547,
    "dyards_a": 1015564, "dyards_b": 1015565, "dyards_c": 1015568, "dyards_low": 1015566, "dyards_5": 1015567,
    # by Plynárenská, Mlynské nivy and Prievozská, up to BBC V
    "bcb": 1024104, "themill": 1026399, "discovery": 1024098, "mlyn44": 1024101,
    "bbci": 1026773, "bbciplus": 1026778, "bbciii": 1024622, "bbciv": 1024607, "bbcv": 1026419, "seps": 1026450,
    "apollo2_a": 1024428, "apollo2_b": 1024452, "apollo2_c": 1024501, "apollo2_d": 1024545,
    "apollo2_e": 1024516, "apollo2_f": 1024427, "apollo2_g": 1024079, "apollo2_h": 1024089,
    "foodgarden": 1024325,
}

COLOURS = dict(
    Wall="efede6", Trim="f1efe8", Panel="d7d4cc", Panel2="aeaca4", Band="c9c7bf", Dark="3a3d40", Frame="e4e2da",
    Glass="4f6877", GlassDk="2f434d", GlassBlue="7896a9", GlassPale="93a9b4", Shop="6f8d9b", ShopWarm="c9a36a",
    Vent="9ea4a6", Flat="b3b1a8", Plinth="8b8d8e", Seam="c2c7c8", White="f3f1ea", Letters="fbf6e6",
    Orange="d9713a", Terra="b55a3e", Red="a8322b", Brick="9a5a41", Brown="7c5a45", Green="2f5a3f", Yellow="e2ae3e",
    Navy="1f3f74", Blue="4a6f8f",
)
GLOW = {"Glass": 0.05, "Shop": 0.3, "Letters": 0.3, "White": 0.04, "ShopWarm": 0.25}


def plot_shape(pid):
    """The plot's outline and height from the map tiles, as the shape dict the builders use."""
    for f in glob.glob(os.path.join(REPO, "public", "data", "bratislava", "tiles", "*_*.json")):
        for p in json.load(open(f, encoding="utf8"))["plots"]:
            if p["id"] == pid:
                return {"c": p["c"], "h": p["h"], "k": p["k"], "y": p.get("y"), "n": p.get("n"), "g": [p["g"]]}
    raise KeyError(pid)


def storeys(s, storey=3.5, ground=4.5):
    """Floors above the ground floor, the ground floor height, the floor height and the roof deck."""
    top = s["h"] - 0.9
    n = max(1, round((top - ground) / storey))
    return n, ground, (top - ground) / n, top


def top_of(h, w, a, b, z, d):
    """The top face of a ledge or balcony slab sticking out by d."""
    h.face("Trim", [w.p(a, z, 0), w.p(b, z, 0), w.p(b, z, d), w.p(a, z, d)], (0, 0, 1))


def base_band(h, w, ground, mat="Dark", shop="Shop", edge=0.8, bay=5.6, top=3.1):
    """Ground floor: a dark plinth with glazed shop bays and their piers."""
    h.pane(mat, w, 0, w.len, 0, ground, 0.045)
    h.pane(mat, w, 0, w.len, ground - 0.22, ground, 0.13)
    if w.len < 2 * edge + 1.2:
        return
    n = max(1, round((w.len - 2 * edge) / bay))
    bw = (w.len - 2 * edge) / n
    z1 = min(top, ground - 0.5)
    for i in range(n):
        a = edge + i * bw + 0.32
        b = edge + (i + 1) * bw - 0.32
        h.pane(shop, w, a, b, 0.35, z1, 0.085)
        k = max(1, round((b - a) / 3.2))
        for j in range(1, k):
            s_ = a + (b - a) * j / k
            h.pane(mat, w, s_ - 0.07, s_ + 0.07, 0.35, z1, 0.10)
    # wide door-like bays at the two ends read as entrances
    h.pane(mat, w, 0, edge, 0, ground, 0.06)


def grid(h, s, wall="White", trim=None, glass="Glass", base="Dark", shop="Shop", storey=3.5, ground=4.5,
         edge=0.9, bay=2.1, pier=0.42, spandrel=1.0, seed=0, vents=2, accent=None, accent_every=0):
    """Office with a pale concrete frame: deep-set windows in rows between piers and spandrels."""
    p = plan(s)
    n, ground, fy, top = storeys(s, storey, ground)
    trim = trim or wall
    h.shell(wall, p, 0, top)
    for k, w in enumerate(outer(h, p)):
        if w.len < 1.6:
            continue
        base_band(h, w, ground, mat=base, shop=shop, bay=6.4 if bay < 2.4 else bay * 2.6)
        nb = max(1, round((w.len - 2 * edge) / bay))
        bw = (w.len - 2 * edge) / nb
        for f in range(n):
            z0 = ground + f * fy
            zg0 = z0 + spandrel
            zg1 = z0 + fy - 0.28
            if zg1 - zg0 > 0.7:
                for i in range(nb):
                    a = edge + i * bw
                    h.pane(glass, w, a + 0.06, a + bw - 0.06, zg0, zg1, 0.035)
            h.pane(trim, w, 0, w.len, z0 + spandrel - 0.12, z0 + spandrel + 0.05, 0.10)
            if accent and accent_every:
                for i in range(nb):
                    if (i * 3 + k + f) % accent_every == 0:
                        a = edge + i * bw
                        h.pane(accent, w, a + 0.06, a + 0.30, zg0, zg1, 0.055)
        for i in range(nb + 1):
            a = min(max(edge + i * bw, 0), w.len)
            h.pane(trim, w, max(0, a - pier / 2), min(w.len, a + pier / 2), ground, top, 0.095)
        for a, b in ((0, min(0.55, w.len / 4)), (max(w.len - 0.55, w.len * 0.75), w.len)):
            h.pane(trim, w, a, b, ground, top, 0.105)
    roof(h, p, top, rim=0.9)
    if vents:
        plant(h, p, top, seed, vents=vents, lights=0, solar=0)


def glass(h, s, glazing="GlassBlue", band="Trim", mull=None, accent=None, accent_every=0, base="Dark", shop="Shop",
          storey=3.6, ground=4.8, seed=0, vents=3, band_w=0.34, every=3.0, crown=1.1):
    """Glass office block or tower: a glass skin with a pale band at each floor, mullions and a crown band."""
    p = plan(s)
    n, ground, fy, top = storeys(s, storey, ground)
    mull = mull or band
    h.shell(glazing, p, 0, top)
    for k, w in enumerate(outer(h, p)):
        if w.len < 1.6:
            continue
        base_band(h, w, ground, mat=base, shop=shop)
        for f in range(1, n + 1):
            z = min(top - crown, ground + f * fy)
            h.pane(band, w, 0, w.len, z - band_w / 2, z + band_w / 2, 0.075)
        h.pane(band, w, 0, w.len, top - crown, top, 0.085)
        k_ = max(1, round(w.len / every))
        for j in range(k_ + 1):
            ss = w.len * j / k_
            h.pane(mull, w, max(0, ss - 0.055), min(w.len, ss + 0.055), ground, top - crown, 0.045)
            if accent and accent_every and j % accent_every == 0:
                h.pane(accent, w, max(0, ss - 0.24), min(w.len, ss + 0.24), ground, top - crown, 0.065)
        for a, b in ((0, min(0.5, w.len / 4)), (max(w.len - 0.5, w.len * 0.75), w.len)):
            h.pane(band, w, a, b, ground, top, 0.09)
    roof(h, p, top, rim=0.9)
    if vents:
        plant(h, p, top, seed, vents=vents, lights=0, solar=0)


def balcony(h, w, a, b, z0, trim="Trim", rail="Glass", out=1.1):
    """A shallow balcony: slab edge and top, a glass rail in a pale frame."""
    h.pane(trim, w, a, b, z0 - 0.14, z0 + 0.02, out)  # slab edge
    h.face(trim, [w.p(a, z0 + 0.02, 0), w.p(b, z0 + 0.02, 0), w.p(b, z0 + 0.02, out), w.p(a, z0 + 0.02, out)], (0, 0, 1))
    h.pane(rail, w, a, b, z0 + 0.06, z0 + 0.95, out - 0.04)  # glass rail
    h.pane(trim, w, a, a + 0.07, z0 + 0.06, z0 + 0.97, out)
    h.pane(trim, w, b - 0.07, b, z0 + 0.06, z0 + 0.97, out)
    h.pane(trim, w, a, b, z0 + 0.93, z0 + 0.99, out)


def homes(h, s, wall="Wall", trim=None, glass="Glass", rail="GlassPale", storey=3.3, ground=4.0, edge=1.0, bay=2.4,
          seed=0, vents=2, every=2, slab=True):
    """Flats: pale render, rows of windows, floor slabs and balconies with glass rails on every other bay."""
    p = plan(s)
    n, ground, fy, top = storeys(s, storey, ground)
    trim = trim or wall
    h.shell(wall, p, 0, top)
    for k, w in enumerate(outer(h, p)):
        if w.len < 2.0:
            continue
        base_band(h, w, ground, mat="Dark", shop="Shop", edge=0.8)
        nb = max(1, round((w.len - 2 * edge) / bay))
        bw = (w.len - 2 * edge) / nb
        for f in range(n):
            z0 = ground + f * fy
            if slab:
                h.pane(trim, w, 0, w.len, z0 - 0.16, z0 + 0.02, 0.10)
            for i in range(nb):
                a = edge + i * bw + bw * 0.15
                b = edge + (i + 1) * bw - bw * 0.15
                gl0, gl1 = z0 + 0.8, z0 + fy - 0.45
                h.pane(glass, w, a, b, gl0, gl1, 0.07)
                if every and (i + k + f) % every == 0:
                    balcony(h, w, a - 0.14, b + 0.14, z0, trim, rail)
        h.pane(trim, w, 0, 0.45, ground, top, 0.105)
        h.pane(trim, w, w.len - 0.45, w.len, ground, top, 0.105)
    roof(h, p, top, rim=0.9)
    if vents:
        plant(h, p, top, seed, vents=vents, lights=0, solar=0)


# ------------------------------------------------------------------------------ individual buildings
def klingerka(h, s):
    """Klingerka: slender orange-and-white tower on a broad grey podium with terracotta columns."""
    p = plan(s)
    pod = 15.0
    h.solid_block("Panel", p, 0, pod)
    for k, w in enumerate(outer(h, p)):
        if w.len < 2:
            continue
        base_band(h, w, 5.0, mat="Dark", shop="Shop", bay=6.4)
        nc = max(1, round(w.len / 7.5))
        for i in range(nc + 1):
            a = min(max(w.len * i / nc, 0.3), w.len - 0.3)
            h.pane("Terra", w, a - 0.3, a + 0.3, 0, 5.0, 0.16)
        for f in range(3):
            z = 5.0 + f * 3.35
            for i in spots(w.len, 5.0, 1.2):
                h.pane("Trim", w, i - 1.5, i + 1.5, z + 0.7, z + 0.86, 0.06)
                h.pane("Glass", w, i - 1.3, i + 1.3, z + 0.86, z + 2.45, 0.075)
        h.pane("Trim", w, 0, w.len, pod - 0.5, pod, 0.14)
        h.pane("Panel2", w, 0, 0.4, 5.0, pod, 0.11)
        h.pane("Panel2", w, w.len - 0.4, w.len, 5.0, pod, 0.11)
    roof(h, p, pod, rim=0.8)
    plant(h, p, pod, 17, vents=3, lights=0, solar=0)

    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    tl, tw = long * 0.40, wide * 0.56
    q = [tuple(c + u * (i * tl / 2) + v * (j * tw / 2)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    z0, crown = pod, 5.6
    top = s["h"] - crown
    n = max(1, round((top - z0) / 3.35))
    fy = (top - z0) / n
    h.solid_block("GlassDk", Polygon(q), z0, top + crown)
    for w in outer(h, Polygon(q)):
        nb = max(2, round(w.len / 4.0) // 2 * 2)  # an even number of bays: terracotta and loggia alternate
        bw = w.len / nb
        for i in range(0, nb, 2):  # terracotta piers run the whole height
            a = i * bw
            h.pane("Terra", w, a - 0.05, a + 0.42, z0, top, 0.14)
            h.pane("GlassBlue", w, a + 0.7, a + bw - 0.14, z0 + 0.8, top, 0.045)
        for f in range(n):
            z = z0 + f * fy
            if f:
                h.pane("Trim", w, 0, w.len, z - 0.16, z + 0.04, 0.12)
            for i in range(1, nb, 2):  # white loggia parapets on the odd bays
                a = i * bw
                h.pane("Trim", w, a + 0.25, a + bw - 0.25, z + 0.04, z + 0.98, 1.18)
                h.pane("Glass", w, a + 0.25, a + bw - 0.25, z + 0.98, z + fy - 0.2, 0.5)
            h.face("Trim", [w.p(0, z + 0.04, 0), w.p(w.len, z + 0.04, 0), w.p(w.len, z + 0.04, 1.18), w.p(0, z + 0.04, 1.18)], (0, 0, 1))
        h.pane("Trim", w, 0, w.len, top, top + crown, 0.05)
        h.pane("GlassPale", w, 0.2, w.len - 0.2, top + 0.5, top + crown - 0.5, 0.085)
    roof(h, Polygon(q), top + crown, rim=0.7)
    plant(h, Polygon(q), top + crown, 19, vents=3, lights=0, solar=0)


def landererova(h, s):
    """Landererova 12: terracotta office with a dense white window grid and a double-height base."""
    grid(h, s, wall="Terra", trim="Trim", glass="GlassDk", base="Brown", shop="ShopWarm", storey=3.5, ground=6.2,
         edge=1.0, bay=2.3, pier=0.5, spandrel=1.15, seed=23, vents=4)


def foodgarden(h, s):
    """Food Garden Apollo: grey clad block with a glazed food hall, green fascia and orange lettering."""
    grid(h, s, wall="Panel2", trim="Panel", glass="Glass", base="Dark", shop="ShopWarm", storey=3.8, ground=5.4,
         edge=1.0, bay=2.6, pier=0.5, spandrel=1.3, seed=31, vents=6)
    p = plan(s)
    w = max(outer(h, p), key=lambda q: q.len)
    if w.len > 16:
        a, b = w.len * 0.18, w.len * 0.82
        w.rect("Green", a, b, 3.9, 5.15, 0, 0.16)
        h.text(w, (a + b) / 2, 4.12, 0.78, "FOOD GARDEN", "Orange", 0.20, most=b - a - 2.0)


def draw(h, s, key):
    if key == "klingerka":
        klingerka(h, s)
    elif key == "landererova12":
        landererova(h, s)
    elif key == "foodgarden":
        foodgarden(h, s)
    elif key in ("dyards_a", "dyards_b", "dyards_c"):
        homes(h, s, wall="Wall", trim="Trim", glass="Glass", rail="GlassPale", storey=3.3, ground=4.2, bay=3.0, seed=s["id"], vents=2, every=3)
    elif key == "dyards_5":
        homes(h, s, wall="Panel", trim="Trim", glass="Glass", rail="GlassPale", storey=3.2, ground=4.0, bay=2.4, seed=s["id"], vents=2)
    elif key == "dyards_low":
        homes(h, s, wall="Wall", trim="Trim", glass="Glass", storey=3.4, ground=3.9, bay=2.3, seed=s["id"], vents=0, every=0, slab=False)
    elif key == "themill":
        glass(h, s, glazing="GlassBlue", band="Trim", mull="Trim", accent="Trim", accent_every=1, storey=3.6, ground=5.2,
              seed=41, vents=5, band_w=0.30, every=4.4, crown=1.4)
    elif key == "bcb":
        glass(h, s, glazing="GlassBlue", band="Trim", mull="Trim", accent="Orange", accent_every=4, storey=3.5, ground=4.8,
              seed=43, vents=3, band_w=0.55, every=2.8, crown=1.2)
    elif key == "discovery":
        homes(h, s, wall="Trim", trim="White", glass="GlassBlue", rail="GlassPale", storey=3.25, ground=4.6, bay=3.2, seed=47,
              vents=2, every=3)
    elif key == "mlyn44":
        grid(h, s, wall="White", trim="White", glass="Glass", base="Dark", shop="Shop", storey=3.4, ground=4.6, edge=0.9,
             bay=2.0, pier=0.46, spandrel=0.95, seed=49, vents=4)
    elif key == "bbcv":
        grid(h, s, wall="Panel", trim="Trim", glass="Glass", base="Dark", shop="Shop", storey=3.6, ground=4.9, edge=1.0,
             bay=2.9, pier=0.5, spandrel=1.05, seed=51, vents=2)
    elif key in ("bbci", "bbciplus", "bbciii", "bbciv", "seps"):
        grid(h, s, wall="Wall", trim="Trim", glass="Glass", base="Dark", shop="Shop", storey=3.6, ground=4.6, edge=0.9,
             bay=2.1, pier=0.44, spandrel=1.05, seed=s["id"] % 97, vents=4)
    elif key in ("apollo2_e", "apollo2_h"):
        glass(h, s, glazing="GlassBlue", band="Trim", mull="GlassPale", accent="Trim", accent_every=3, storey=3.65, ground=5.6,
              seed=s["id"] % 89, vents=5, band_w=0.28, every=3.2, crown=1.5)
    elif key.startswith("apollo2_"):
        grid(h, s, wall="Trim", trim="Trim", glass="GlassBlue", base="Dark", shop="Shop", storey=3.65, ground=5.4, edge=1.0,
             bay=2.3, pier=0.5, spandrel=1.1, seed=s["id"] % 83, vents=4, accent="Panel2", accent_every=6)
    else:
        raise KeyError(key)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:  # blender --background --python mlynske.py -- <out folder> [names...]
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    for key, pid in AREA.items():
        if ONLY and key not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        print("#", key, pid, s["h"], s["k"], s.get("y"), s.get("n"))
        h = House(**COLOURS)
        draw(h, s, key)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
