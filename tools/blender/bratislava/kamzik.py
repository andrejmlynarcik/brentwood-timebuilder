"""The Kamzik television tower (plot 1054591, landmark kamzik) and every building around it:
the technical, visitor and catering buildings of the Kamzik complex (plots within 350 m of the tower).
Tower height 194 m, after the real tower of 1975; nearby buildings follow their tile outlines and
heights. Usage: blender --background --python tools/blender/bratislava/kamzik.py -- <out folder> [tower|ids...]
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
from kit import export  # noqa: E402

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

TOWER_PID = 1054591
GLOW = {**ws.GLOW, "GlassBlue": 0.07, "WindowWarm": 0.35, "Letters": 0.2}

EXTRA_COL = dict(
    Tile="8a5b45", TileDk="6b4737", RoofDark="4e5659", RoofRed="9f5b43", RoofGrey="737a7d",
    KWall="e6e4de", KWall2="c8cdce", KAccent="547b8f", KGlass="3d5d6c", KGlassBlue="6f95a8",
    KFrame="f1f0eb", KTrim="d7d5ce", KDark="566166", KPlaster="e8e0cd", KWood="8a6b4e",
    KWoodDk="554134", KRed="a94739", KRoofRed="9e5a45", KRoofGrey="626c70", KConcrete="bbb7aa",
)
BASE_COLOURS = {**ws.COLOURS, **EXTRA_COL}
WS_PALS = {k: {**ws.COLOURS, **v} for k, v in ws.PALETTES.items()}
WS_PALS.update({
    "kamzik_white": {**BASE_COLOURS, "Wall": "e8e6df", "Wall2": "cbd0d1", "Accent": "557d92", "Accent2": "c3b8a4",
                     "Trim": "ecebe5", "Frame": "f6f5f0", "Glass": "456573", "GlassBlue": "7197a9", "Plinth": "8e918f", "Roof": "6b7376"},
    "kamzik_grey": {**BASE_COLOURS, "Wall": "d9dbd8", "Wall2": "bfc5c6", "Accent": "5c7f8e", "Accent2": "a89982",
                    "Trim": "e4e3de", "Frame": "f1f0ea", "Glass": "425f6b", "GlassBlue": "6c8e9c", "Plinth": "898d8e", "Roof": "626a6e"},
    "kamzik_wood": {**BASE_COLOURS, "Wall": "e9e0cb", "Wall2": "cdbb98", "Accent": "8a6147", "Accent2": "5f7e78",
                    "Trim": "e7e0d2", "Frame": "f4f1e7", "Glass": "4a636d", "GlassBlue": "7394a2", "Plinth": "8d8375",
                    "Roof": "6b5a50", "Tile": "8a5b45"},
    "kamzik_dark": {**BASE_COLOURS, "Wall": "8b8c87", "Wall2": "6c7272", "Accent": "b2744f", "Accent2": "8ea0a5",
                    "Trim": "bdbab1", "Frame": "dedbd3", "Glass": "334953", "GlassBlue": "5e8191", "Plinth": "6e6e69", "Roof": "4c5356"},
})


def tower_colours():
    return {**BASE_COLOURS, "Wall": "e8e8e3", "Wall2": "bcc6c9", "Trim": "f4f3ee", "Accent": "5c849a",
            "Glass": "3f6172", "GlassBlue": "6f98aa", "WindowWarm": "f6dfa6", "Frame": "faf9f4",
            "Plinth": "a9aaa4", "Metal": "9da4a6", "Red": "b2382f", "White": "f7f6f0", "Dark": "39434a",
            "Iron": "39464d"}


def put(h, mat, p, q, w=0.4, t=0.4):
    """A square beam from p to q in 3D."""
    p, q = Vector(p), Vector(q)
    d = q - p
    if d.length < 0.01:
        return
    ax = d.normalized()
    ref = Vector((0, 0, 1)) if abs(ax.z) < 0.92 else Vector((1, 0, 0))
    a = ax.cross(ref).normalized() * (w / 2)
    b = ax.cross(a).normalized() * (t / 2)
    vs = [p - a - b, p + a - b, p + a + b, p - a + b, q - a - b, q + a - b, q + a + b, q - a + b]
    fs = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    h.solid(mat, [tuple(v) for v in vs], fs)


def tower(h, s):
    """The 194 m Kamzik television tower: four pale steel legs outside a shaft fully enclosed in
    dark glass and iron ribs, a glazed restaurant / observation pod around 62-84 m, an upper iron
    and glass shaft, and the red-and-white mast and beacon."""
    c = Vector((0.0, 0.0))
    # ---- base: pale concrete podium with a glazed lobby and glazed strip under the legs
    h.prism("Plinth", h.ngon(12, 8.6, 0, 0), 0.0, 1.1)
    h.prism("Glass", h.ngon(12, 7.9, 0, 0), 1.1, 5.4)
    h.prism("Wall", h.ngon(12, 8.2, 0, 0), 5.4, 7.2)
    h.prism("Trim", h.ngon(12, 8.7, 0, 0), 7.0, 7.7)
    for k in range(12):
        a0 = 2 * math.pi * k / 12
        a1 = 2 * math.pi * (k + 1) / 12
        x0, y0 = 7.95 * math.cos(a0), 7.95 * math.sin(a0)
        x1, y1 = 7.95 * math.cos(a1), 7.95 * math.sin(a1)
        put(h, "Trim", (x0, y0, 1.0), (x1, y1, 1.0), 0.36, 0.36)
        put(h, "Trim", (x0, y0, 5.35), (x1, y1, 5.35), 0.36, 0.36)
        put(h, "Trim", (x0, y0, 1.0), (x0, y0, 5.35), 0.34, 0.34)
    # glazed window strips and a glowing entrance facing south
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.26
        h.block("GlassBlue", (5.0 * math.cos(a), 5.0 * math.sin(a)), Vector((math.cos(a), math.sin(a))), 0.2, 2.6, 1.2, 5.2)
    h.block("WindowWarm", (0.0, -7.96), Vector((1, 0)), 3.4, 0.1, 1.15, 3.55)
    h.block("Trim", (0.0, -8.08), Vector((1, 0)), 4.2, 0.35, 3.5, 3.78)
    h.block("Wall", (0.0, -8.08), Vector((1, 0)), 4.5, 0.42, 3.78, 4.12)

    # ---- the three legs: profile (z, radius, leg width)
    prof = [(7.2, 6.3, 0.9), (24.0, 4.7, 0.78), (44.0, 5.0, 0.72), (61.5, 7.8, 0.7), (70.0, 8.9, 0.7),
            (78.0, 8.8, 0.62), (84.0, 6.4, 0.55), (96.0, 4.0, 0.48), (112.0, 2.75, 0.42),
            (134.0, 2.0, 0.36), (152.0, 1.5, 0.32)]
    angles = [math.radians(a) for a in (45, 135, 225, 315)]
    pts = [[Vector((r * math.cos(a), r * math.sin(a), z)) for a in angles] for z, r, _ in prof]
    for i in range(len(prof) - 1):
        z0, r0, w0 = prof[i]
        z1, r1, w1 = prof[i + 1]
        for k, a in enumerate(angles):
            put(h, "Wall", pts[i][k], pts[i + 1][k], (w0 + w1) / 2, (w0 + w1) / 2)
        # horizontal ring beams and crossed diagonal braces on the three faces
        for k in range(len(angles)):
            j = (k + 1) % len(angles)
            put(h, "Wall", pts[i][k], pts[i][j], 0.46, 0.44)
            put(h, "Trim", pts[i][k] + Vector((0, 0, 0.28)), pts[i + 1][j] + Vector((0, 0, 0.28)), 0.22, 0.20)
            put(h, "Wall2", pts[i][j], pts[i + 1][k], 0.22, 0.20)
    # top ring of the cage
    for k in range(len(angles)):
        put(h, "Trim", pts[-1][k], pts[-1][(k + 1) % len(angles)], 0.5, 0.5)

    # ---- enclosed shaft: glass panels between dark iron ribs, inside the four outer legs.
    # The old open lattice read as hollow; the real tower is a glazed, iron-clad column.
    def ring_at(r, zz):
        return [(r * math.cos(2 * math.pi * k / 8), r * math.sin(2 * math.pi * k / 8), zz) for k in range(8)]

    for i in range(len(prof) - 1):
        z0, r0, _ = prof[i]
        z1, r1, _ = prof[i + 1]
        rr0, rr1 = r0 * 0.74, r1 * 0.74
        h.loft("GlassBlue" if i % 2 else "Glass", ring_at(rr0, z0), ring_at(rr1, z1))
        # horizontal iron collar at each floor
        h.prism("Iron", h.ngon(8, rr0 + 0.22, 0, 0), z0 - 0.20, z0 + 0.22)
        # vertical iron ribs at every facet of the glass drum
        for k in range(8):
            a = 2 * math.pi * k / 8
            q0 = ((rr0 + 0.10) * math.cos(a), (rr0 + 0.10) * math.sin(a), z0)
            q1 = ((rr1 + 0.10) * math.cos(a), (rr1 + 0.10) * math.sin(a), z1)
            put(h, "Iron", q0, q1, 0.24, 0.20)
        # a thin warm glazing strip at the bottom of some panels (stair/landing lights)
        if i in (1, 4, 7):
            h.loft("WindowWarm", ring_at(rr0 + 0.04, z0 + 0.55), ring_at(rr0 + 0.02, z0 + 1.15))
    # iron collars at the widest pod shoulders and the upper platform
    for zz, rr in ((61.5, 7.8), (84.0, 6.4), (96.0, 4.0), (112.0, 2.75), (134.0, 2.0)):
        h.prism("Iron", h.ngon(8, rr * 0.74 + 0.28, 0, 0), zz - 0.26, zz + 0.28)

    # ---- restaurant and observation pod: stacked glass tiers between white slabs, widest in the middle
    pod_prof = [(61.2, 8.2), (63.0, 9.4), (68.5, 9.9), (74.5, 9.8), (79.5, 9.0), (84.0, 6.8)]
    for i in range(len(pod_prof) - 1):
        z0, r0 = pod_prof[i]
        z1, r1 = pod_prof[i + 1]
        # glass drum between the slabs (taper from r0 to r1)
        h.prism("Glass", h.ngon(14, r0, 0, 0), z0, z0 + 0.45)
        h.prism("GlassBlue" if i in (1, 3) else "Glass", h.ngon(14, (r0 * 0.65 + r1 * 0.35), 0, 0), z0 + 0.45, z1 - 0.45)
        h.prism("Trim", h.ngon(14, r1 + 0.35, 0, 0), z1 - 0.45, z1 + 0.25)
        # vertical white mullions and a dark band of windows
        for k in range(12):
            a = 2 * math.pi * k / 12
            x0, y0 = (r0 + 0.08) * math.cos(a), (r0 + 0.08) * math.sin(a)
            x1, y1 = (r1 + 0.08) * math.cos(a), (r1 + 0.08) * math.sin(a)
            put(h, "Trim", (x0, y0, z0 + 0.2), (x1, y1, z1 - 0.2), 0.26, 0.26)
    # middle floor band and warm glazing strip of the restaurant
    h.prism("Trim", h.ngon(14, 9.95, 0, 0), 69.2, 69.65)
    h.prism("WindowWarm", h.ngon(14, 9.55, 0, 0), 69.65, 70.55)
    h.prism("Trim", h.ngon(14, 9.95, 0, 0), 70.55, 71.0)
    h.prism("Trim", h.ngon(14, 9.3, 0, 0), 79.6, 80.05)
    h.prism("WindowWarm", h.ngon(14, 8.85, 0, 0), 80.05, 80.85)
    # roof canopy above the pod
    h.prism("Trim", h.ngon(14, 7.3, 0, 0), 84.0, 84.7)
    h.prism("Wall2", h.ngon(14, 5.8, 0, 0), 84.7, 86.2)

    # ---- upper maintenance platforms and mast
    for zz, rr in ((96.0, 4.5), (112.0, 3.2), (134.0, 2.45), (152.0, 1.95)):
        h.prism("Trim", h.ngon(10, rr, 0, 0), zz - 0.25, zz + 0.25)
    h.prism("Metal", h.ngon(10, 1.55, 0, 0), 152.0, 154.0)
    z = 154.0
    for hh, rr, mat in ((14.0, 1.15, "White"), (6.0, 1.0, "Red"), (6.0, 0.85, "White"), (5.0, 0.62, "Red"), (4.0, 0.36, "Metal")):
        h.prism(mat, h.ngon(10, rr, 0, 0), z, z + hh)
        z += hh
    # antenna panels around the mast, then the thin top spike to 194 m
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        x, y = 1.25 * math.cos(a), 1.25 * math.sin(a)
        put(h, "White", (x, y, 155.0), (x, y, 166.0), 0.24, 0.12)
    for hh, rr, mat in ((2.0, 0.30, "White"), (1.2, 0.20, "Red"), (0.8, 0.10, "White")):
        h.prism(mat, h.ngon(8, rr, 0, 0), z, z + hh)
        z += hh
    h.prism("Red", h.ngon(8, 0.18, 0, 0), z, z + 1.0)


# Buildings around the tower: (plot id, name, kind, palette, extra config)
NEAR = [
    (1054590, "", "campus", "kamzik_white", dict(mode="modern", vents=4)),
    (1054536, "", "campus", "kamzik_grey", dict(vents=3)),
    (1054537, "", "campus", "kamzik_white", dict(vents=2)),
    (1054534, "", "campus", "kamzik_grey", dict(vents=2)),
    (1054592, "", "school", "kamzik_white", dict(roof="pitched", roof_mat="RoofDark", roof_slope=0.55, floors=2)),
    (1054589, "", "school", "kamzik_grey", dict(roof="pitched", roof_mat="RoofDark", roof_slope=0.5, floors=2)),
    (1054593, "", "school", "kamzik_white", dict(roof="pitched", roof_mat="RoofDark", roof_slope=0.5, floors=1)),
    (1054594, "", "school", "kamzik_white", dict(roof="pitched", roof_mat="RoofDark", roof_slope=0.5, floors=1)),
    (1054595, "", "school", "kamzik_grey", dict(roof="pitched", roof_mat="RoofDark", roof_slope=0.5, floors=1)),
    (1054597, "", "school", "kamzik_grey", dict(roof="pitched", roof_mat="RoofDark", roof_slope=0.5, floors=1)),
    (1054596, "", "school", "kamzik_dark", dict(roof="flat", floors=1, height=3.2)),
    (1054535, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.62, floors=1)),
    (1054538, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.62, floors=1)),
    (1054598, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.62, floors=2)),
    (1054600, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofGrey", roof_slope=0.55, floors=2)),
    (1054601, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.6, floors=1)),
    (1054603, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.6, floors=1)),
    (1054599, "", "campus", "kamzik_grey", dict(vents=4)),
    (1054605, "CENTRUM EKOVYCHOVY", "school", "kamzik_white", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.5, floors=1, height=4.6)),
    (1054606, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.58, floors=1)),
    (1054607, "", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.58, floors=1)),
    (1054610, "BUFET U KRKA", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.55, floors=1, height=4.2)),
    (1054611, "BUFET KAMZIK", "school", "kamzik_wood", dict(roof="pitched", roof_mat="KRoofRed", roof_slope=0.55, floors=1, height=4.0)),
]


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], args[1:] or None
    os.makedirs(OUT, exist_ok=True)
    if not ONLY or "tower" in ONLY:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = ws.plot_shape(TOWER_PID)
        h = ws.West(**tower_colours())
        tower(h, s)
        print("# tower", TOWER_PID)
        export(h, "ba_kamzik", s["c"], OUT, GLOW)
    for pid, name, kind, pal, extra in NEAR:
        if ONLY and str(pid) not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = ws.plot_shape(pid)
        s["id"] = pid
        cfg = dict(name=name, kind=kind, palette=pal, **extra)
        cfg.setdefault("mode", "windows" if kind == "school" else "ribbon")
        h = ws.West(**WS_PALS[pal])
        ws.build_school(h, s, cfg)
        print("#", pid, name)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
