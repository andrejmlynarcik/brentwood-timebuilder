"""The Slovak Television (STV/RTVS) complex in Mlynska dolina, Karlova Ves: the low production
buildings on plots 1053950, 1053931, 1053921, 1053953 and 1053941, and the high-rise programme
building (BTP) on plot 1053932, 107.5 m and 28 floors, rising from its low base.
Usage: blender --background --python tools/blender/bratislava/stv.py -- <out folder> [plot ids...]
Then compress with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses: docs/build/tv-complex.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import west_schools as ws  # noqa: E402
from centres import plan  # noqa: E402
from kit import axes, export, rgb  # noqa: E402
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

GLOW = {**ws.GLOW, "GlassBlue": 0.06, "Letters": 0.18}

# The low buildings of the television areal: simpler campus slabs in the same concrete/glass family.
TV_LOW = {
    1053950: dict(name="SLOVENSKA TELEVIZIA", kind="campus", palette="campus_grey", mode="modern", vents=6, floors=4, height=14.0),
    1053931: dict(name="", kind="campus", palette="campus_grey", vents=4),
    1053921: dict(name="", kind="campus", palette="campus_cream", vents=4),
    1053953: dict(name="", kind="campus", palette="campus_grey", vents=3),
    1053941: dict(name="", kind="campus", palette="campus_grey", vents=2),
}
TOWER_PID = 1053932


def tower(h, s, base_z):
    """The 107.5 m, 28-storey programme tower: a pale concrete slab with blue glazing strips on
    the long faces, white corner piers, a recessed top plant floor and a slim mast."""
    p = plan(s)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # a long slab placed inside the low base footprint, along the plot's long axis
    length = min(44.0, long * 0.58)
    depth = min(18.0, wide * 0.38)
    top = 107.5
    base = max(10.0, base_z - 1.0)

    def Q(a, b, z=0.0):
        q = c + u * a + v * b
        return (q.x, q.y, z)

    # core and heavy floor bands
    h.prism("Wall", [Q(-length / 2, -depth / 2), Q(length / 2, -depth / 2), Q(length / 2, depth / 2), Q(-length / 2, depth / 2)], base, top)
    # white vertical corner piers
    for a in (-length / 2, length / 2):
        for b in (-depth / 2, depth / 2):
            q = c + u * (a - (0.55 if a > 0 else -0.55)) + v * (b - (0.55 if b > 0 else -0.55))
            h.block("Trim", (q.x, q.y), u, 1.1, 1.1, base, top + 0.6)
    # long faces: 28 floors of windows, blue glass strips with pale frames
    nfl = 28
    fh = (top - base) / nfl
    for side in (-1, 1):
        b = side * (depth / 2 + 0.05)
        # face is drawn from left to right as seen from outside; a runs along the slab
        if side < 0:
            w = h.wall(Q(-length / 2, b, 0)[:2], Q(length / 2, b, 0)[:2])
        else:
            w = h.wall(Q(length / 2, b, 0)[:2], Q(-length / 2, b, 0)[:2])
        # string courses
        for f in range(1, nfl):
            zz = base + f * fh
            h.pane("Wall2", w, 0.4, w.len - 0.4, zz - 0.09, zz + 0.09, 0.055)
        # vertical pale bands framing three strips
        nstrip = 4 if length > 38 else 3
        for i in range(nstrip + 1):
            ss = w.len * i / nstrip
            h.pane("Trim", w, max(0, ss - 0.28), min(w.len, ss + 0.28), base, top, 0.07)
        for f in range(nfl):
            z0 = base + f * fh + fh * 0.28
            z1 = base + f * fh + fh * 0.78
            for i in range(nstrip):
                a0 = w.len * i / nstrip + 0.55
                a1 = w.len * (i + 1) / nstrip - 0.55
                h.pane("Frame", w, a0 - 0.08, a1 + 0.08, z0 - 0.08, z1 + 0.08, 0.075)
                h.pane("GlassBlue" if (i + f) % 3 else "Glass", w, a0, a1, z0, z1, 0.095)
                h.pane("Frame", w, (a0 + a1) / 2 - 0.05, (a0 + a1) / 2 + 0.05, z0, z1, 0.11)
    # short end faces: narrow strip windows
    for side in (-1, 1):
        a = side * (length / 2 + 0.05)
        if side < 0:
            w = h.wall(Q(a, depth / 2, 0)[:2], Q(a, -depth / 2, 0)[:2])
        else:
            w = h.wall(Q(a, -depth / 2, 0)[:2], Q(a, depth / 2, 0)[:2])
        for f in range(nfl):
            z0 = base + f * fh + fh * 0.30
            z1 = base + f * fh + fh * 0.78
            h.pane("Frame", w, w.len * 0.18 - 0.1, w.len * 0.82 + 0.1, z0 - 0.08, z1 + 0.08, 0.075)
            h.pane("Glass", w, w.len * 0.18, w.len * 0.82, z0, z1, 0.095)
            h.pane("Frame", w, w.len * 0.50 - 0.15, w.len * 0.50 + 0.15, z0, z1, 0.11)
    # recessed top plant floor and mast
    h.block("Wall2", (c.x, c.y), u, length - 1.4, depth - 1.4, top, top + 3.0)
    h.block("Trim", (c.x, c.y), u, length - 0.8, depth - 0.8, top + 2.8, top + 3.3)
    # a short antenna mast above the roof plant (the building's 107.5 m is to the roof)
    z = top + 3.3
    for hh, rr, mat in ((6.0, 0.42, "Metal"), (4.0, 0.26, "Red"), (4.0, 0.18, "White"), (5.0, 0.09, "Metal")):
        h.prism(mat, h.ngon(8, rr, c.x, c.y), z, z + hh)
        z += hh
    # a red beacon on top
    h.prism("Red", h.ngon(8, 0.18, c.x, c.y), z, z + 0.8)
    # name on the upper slab front (letters read from the east side)
    wname = h.wall(Q(-length / 2 + 2, -depth / 2 - 0.16, 0)[:2], Q(length / 2 - 2, -depth / 2 - 0.16, 0)[:2])
    h.text(wname, wname.len / 2, base + 8 * fh, 5.4, "STV", "Letters", 0.35, most=13.0)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid, cfg in list(TV_LOW.items()) + [(TOWER_PID, None)]:
        if ONLY and pid not in ONLY:
            continue
        if pid not in ws.PLOTS:
            print("MISSING", pid)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = ws.plot_shape(pid)
        s["id"] = pid
        if pid == TOWER_PID:
            cfg = dict(name="", kind="campus", palette="campus_grey", vents=2, floors=4, height=15.0)
            h = ws.West(**ws.colours("campus_grey"))
            ws.build_school(h, s, cfg)
            tower(h, s, 15.0)
        else:
            h = ws.West(**ws.colours(cfg["palette"]))
            ws.build_school(h, s, cfg)
        print("#", pid, cfg["name"])
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
