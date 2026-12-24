"""Class 345 "Aventra", the Elizabeth line train, as three carriages the game strings together.

Run with Blender's Python (``blender --background --python tools/blender/build_class345.py``,
or a ``bpy`` install: ``python tools/blender/build_class345.py out.glb``). Writes one GLB
holding three meshes, each centred on its own middle at rail level and facing +X:
  cab    driving car (DMS), 23.615 m, cab at the +X end
  mid    intermediate car (MS/TS), 22.5 m
  panto  intermediate car with a raised pantograph (PMS), 22.5 m
Metres, +X forward, +Y left, +Z up. The materials "Glass", "Lamp" and "Display" are lit by
the game after dark (src/components/game/trainLayer.ts), so keep their names.

Dimensions come from TfL's Class 345 data sheet; shape and livery follow the photos listed
in class345-sources.md.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

CAB_LEN, CAR_LEN = 23.615, 22.5
HALF_W = 1.386
GAP = 0.32  # half the gap between car bodies, filled by the gangway bellows

MATS = {  # linear base colour, roughness, metallic
    "White": ((0.80, 0.80, 0.77), 0.45, 0),
    "Black": ((0.012, 0.012, 0.016), 0.35, 0),
    "Blue": ((0.075, 0.085, 0.30), 0.45, 0),
    "Violet": ((0.19, 0.045, 0.50), 0.45, 0),
    "Orange": ((0.75, 0.17, 0.03), 0.5, 0),
    "Glass": ((0.030, 0.038, 0.050), 0.15, 0),
    "Screen": ((0.035, 0.050, 0.065), 0.12, 0),
    "Under": ((0.022, 0.022, 0.024), 0.8, 0),
    "Roof": ((0.42, 0.42, 0.41), 0.8, 0),
    "Metal": ((0.20, 0.20, 0.21), 0.5, 0.4),
    "Lamp": ((0.85, 0.83, 0.75), 0.3, 0),
    "Display": ((0.80, 0.32, 0.03), 0.5, 0),
}

# Half cross-section from the sill to the crown of the roof: (half width, height). Each
# strip between two points carries one colour of the livery.
PROFILE = [
    (1.28, 0.92), (HALF_W, 1.15), (HALF_W, 1.92), (HALF_W, 2.86),
    (1.35, 3.06), (1.20, 3.32), (0.88, 3.56), (0.45, 3.71), (0.0, 3.76),
]
STRIPS = ["Under", "Blue", "Black", "White", "White", "White", "Roof", "Roof"]


def body(m, x0, x1, strips):
    """The car shell between two cross-sections."""
    for k, mat in enumerate(strips):
        (ya, za), (yb, zb) = PROFILE[k], PROFILE[k + 1]
        for s in (1, -1):
            m.solid(mat, [(x0, s * ya, za), (x1, s * ya, za), (x1, s * yb, zb), (x0, s * yb, zb)],
                    [(0, 1, 2, 3)], recalc=False)


def end_wall(m, x):
    ring = [(x, y, z) for y, z in PROFILE] + [(x, -y, z) for y, z in PROFILE[-2::-1]]
    m.solid("Under", ring, [tuple(range(len(ring)))], recalc=False)


def side_panel(m, mat, pts, s, d=0.03):
    """A flat panel standing d proud of the car side s (1 left, -1 right); pts are (x, z)."""
    m.loft(mat, [(x, s * (HALF_W - 0.02), z) for x, z in pts], [(x, s * (HALF_W + d), z) for x, z in pts])


def rounded(x, z, w, h, r=0.13):
    return [(x - w / 2 + r, z), (x + w / 2 - r, z), (x + w / 2, z + r), (x + w / 2, z + h - r),
            (x + w / 2 - r, z + h), (x - w / 2 + r, z + h), (x - w / 2, z + h - r), (x - w / 2, z + r)]


def doors_and_windows(m, x0, x1, doors):
    for s in (1, -1):
        for x in doors:
            # Two white leaves in a white surround, each with a tall rounded window.
            side_panel(m, "White", [(x - 0.95, 1.12), (x + 0.95, 1.12), (x + 0.95, 2.98), (x - 0.95, 2.98)], s, 0.035)
            side_panel(m, "Black", [(x - 0.02, 1.15), (x + 0.02, 1.15), (x + 0.02, 2.92), (x - 0.02, 2.92)], s, 0.05)
            for q in (-0.38, 0.38):
                side_panel(m, "Glass", rounded(x + q, 1.72, 0.36, 1.12), s, 0.06)
        edges = [x0] + [e for x in doors for e in (x - 0.95, x + 0.95)] + [x1]
        for a, b in zip(edges[::2], edges[1::2]):
            n = max(1, round((b - a) / 1.75))
            w = (b - a) / n
            if w < 0.8:
                continue
            for i in range(n):
                side_panel(m, "Glass", rounded(a + w * (i + 0.5), 2.02, w - 0.2, 0.74, 0.08), s, 0.03)
        side_panel(m, "Orange", [(x0, 3.0), (x1, 3.0), (x1, 3.05), (x0, 3.05)], s, 0.0)


def underframe(m, x0, x1, bogies):
    m.box("Under", x0 + 0.4, x1 - 0.4, -1.05, 1.05, 0.72, 0.95)
    for a, b in ((-3.6, -1.2), (-0.7, 1.6), (2.1, 3.8)):
        m.box("Under", a, b, -1.22, 1.22, 0.38, 0.94)
    for c in bogies:
        m.box("Under", c - 1.75, c + 1.75, -1.18, 1.18, 0.42, 0.78)
        for ax in (c - 1.25, c + 1.25):
            for s in (1, -1):
                ring = Model.ngon(10, 0.42, ax, 0.42)
                m.loft("Metal", [(x, s * 0.70, z) for x, z in ring], [(x, s * 0.84, z) for x, z in ring])


def roof_kit(m, panto=False):
    for c in ((-6.2, 5.6) if panto else (0.0,)):
        m.box("Roof", c - 1.9, c + 1.9, -0.72, 0.72, 3.6, 3.86)
    if not panto:
        return
    m.box("Metal", -1.3, 1.3, -0.62, 0.62, 3.70, 3.86)
    # Single-arm pantograph: lower arm back, upper arm forward, contact strip across.
    for (xa, za), (xb, zb), h in (((0.9, 3.86), (-0.9, 4.55), 0.07), ((-0.9, 4.55), (0.75, 5.25), 0.05)):
        m.loft("Metal", [(xa, -h, za), (xa, h, za), (xa, h, za + 0.1), (xa, -h, za + 0.1)],
               [(xb, -h, zb), (xb, h, zb), (xb, h, zb + 0.1), (xb, -h, zb + 0.1)])
    m.box("Metal", 0.60, 0.72, -0.8, 0.8, 5.25, 5.33)
    m.box("Metal", 0.86, 0.98, -0.8, 0.8, 5.25, 5.33)


def bellows(m, x0, x1):
    m.box("Under", x0, x1, -0.95, 0.95, 0.95, 3.35)


def mid(panto):
    m = Model(MATS)
    e = CAR_LEN / 2 - GAP
    body(m, -e, e, STRIPS)
    end_wall(m, -e)
    end_wall(m, e)
    bellows(m, e, e + GAP)
    bellows(m, -e - GAP, -e)
    doors_and_windows(m, -e, e, (-7.3, 0.0, 7.3))
    underframe(m, -e, e, (-7.9, 7.9))
    roof_kit(m, panto)
    return m


def cab():
    m = Model(MATS)
    tip = CAB_LEN / 2
    back = -tip + GAP
    split = tip - 4.35  # passenger saloon ends, cab begins
    neck = tip - 2.35  # straight body ends, nose begins
    body(m, back, split, STRIPS)
    body(m, split, neck, ["Under"] + ["White"] * 5 + ["Roof"] * 2)
    end_wall(m, back)
    bellows(m, back - GAP, back)
    doors_and_windows(m, back, split, (-7.2, -0.35, split - 0.95))
    underframe(m, back, neck, (-8.1, 7.3))
    roof_kit(m)

    # Nose: a raked, bowed front whose edge meets the flat car side.
    rake = [0.30, 0.0, 0.16, 0.72, 0.90, 1.18, 1.52, 1.85, 2.10]

    def front(k, f):
        """Point on the front at profile level k, f from -1 (right) to 1 (left)."""
        w, z = PROFILE[k]
        y = f * w
        return (tip - rake[k] - 0.72 * abs(y / HALF_W) ** 2.4, y, z)

    side = ["Black", "White", "White", "White", "White", "White", "Black", "Black"]
    for k, mat in enumerate(side):
        (ya, za), (yb, zb) = PROFILE[k], PROFILE[k + 1]
        for s in (1, -1):
            m.solid(mat, [(neck, s * ya, za), front(k, s), front(k + 1, s), (neck, s * yb, zb)],
                    [(0, 1, 2, 3)], recalc=False)
    cuts = [-1, -0.86, -0.6, -0.3, 0, 0.3, 0.6, 0.86, 1]
    for k in range(len(PROFILE) - 1):
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            edge = i in (0, len(cuts) - 2)
            if k in (2, 3) and not edge:
                mat = "Screen"
            elif k in (1, 2, 3, 4) and edge:
                mat = "White"
            else:
                mat = "Black"
            m.solid(mat, [front(k, a), front(k, b), front(k + 1, b), front(k + 1, a)], [(0, 1, 2, 3)], recalc=False)
    # Destination display behind the top of the windscreen.
    a, b = front(4, 0.3), front(5, 0.3)
    q = [tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) for t in (0.1, 0.65)]
    face = [(q[0][0], -0.42, q[0][2]), (q[0][0], 0.42, q[0][2]), (q[1][0], 0.42, q[1][2]), (q[1][0], -0.42, q[1][2])]
    m.loft("Display", face, [(x + 0.07, y, z + 0.03) for x, y, z in face])
    # Head and tail lamps, coupler, lower valance.
    def skin(y, z):
        return tip - 0.16 * max(0.0, (z - 1.15) / 0.77) - 0.72 * abs(y / HALF_W) ** 2.4

    for s in (1, -1):
        for z, r in ((1.42, 0.13), (1.70, 0.09)):
            ring = Model.ngon(8, r, s * 0.88, z)
            m.loft("Lamp", [(skin(y, zz) - 0.1, y, zz) for y, zz in ring], [(skin(y, zz) + 0.035, y, zz) for y, zz in ring])
    m.box("Black", neck - 0.3, tip - 0.85, -1.24, 1.24, 0.34, 0.95)
    m.box("Black", tip - 0.9, tip - 0.4, -0.85, 0.85, 0.34, 0.95)
    m.box("Metal", tip - 0.5, tip - 0.1, -0.17, 0.17, 0.62, 0.90)

    for s in (1, -1):
        # Cab side window, cab door window and the violet flash that ends the blue band.
        side_panel(m, "Screen", [(neck + 0.05, 2.02), (tip - 1.02, 2.02), (tip - 1.24, 2.45), (tip - 1.62, 2.82),
                                 (neck + 0.25, 2.82), (neck + 0.05, 2.6)], s)
        side_panel(m, "Screen", rounded(neck - 0.62, 1.95, 0.42, 0.88, 0.06), s)
        side_panel(m, "Violet", [(split - 0.02, 1.15), (split + 1.35, 1.15), (split + 0.85, 1.92), (split - 0.02, 1.92)], s)
        side_panel(m, "Orange", [(split, 3.0), (tip - 1.75, 3.0), (tip - 1.75, 3.05), (split, 3.05)], s, 0.0)
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
for name, model in (("cab", cab()), ("mid", mid(False)), ("panto", mid(True))):
    model.finish(name, "", (0, 0))

out = next((a for a in sys.argv[1:] if a.endswith(".glb")), None)
if out:
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True)
