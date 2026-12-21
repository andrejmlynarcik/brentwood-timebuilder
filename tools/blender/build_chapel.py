"""Ruins of the Chapel of St Thomas a Becket, High Street, Brentwood. Run inside Blender.

Frame: metres, +X east, +Y north, +Z up, origin = centre of the plot at ground level.
High Street is to the north, so the iron railing, piers and plaque face +Y.
Source: John Salmon's Geograph photo 2657554 (CC BY-SA 2.0) shows the flint and rubble
wall with its broken gable, red brick patching and buttress, iron railings on a low
plinth with white lettering, a brick pier, and the yellow parking sign on a pole.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.62007, 0.30216)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Stone":     ((0.40, 0.38, 0.33), .95, 0),
    "StoneDark": ((0.27, 0.26, 0.23), .95, 0),
    "StoneLight": ((0.55, 0.52, 0.44), .95, 0),
    "Flint":     ((0.33, 0.32, 0.29), .95, 0),
    "Brick":     ((0.40, 0.15, 0.085), .95, 0),
    "BrickDark": ((0.29, 0.105, 0.060), .95, 0),
    "Mortar":    ((0.58, 0.55, 0.48), .95, 0),
    "Iron":      ((0.022, 0.023, 0.026), .55, 0.2),
    "Plaque":    ((0.03, 0.03, 0.035), .6, 0),
    "Letters":   ((0.82, 0.82, 0.78), .6, 0),
    "Grass":     ((0.12, 0.24, 0.08), .95, 0),
    "Post":      ((0.42, 0.44, 0.45), .6, 0.3),
    "Yellow":    ((0.82, 0.64, 0.06), .6, 0),
    "Red":       ((0.65, 0.06, 0.04), .6, 0),
    "White":     ((0.86, 0.85, 0.80), .7, 0),
    "Window":    ((0.025, 0.03, 0.035), .3, 0),
}

m = Model(MATS)
HALF = 5.97


def block(mat, x0, x1, y0, y1, z0, z1):
    m.box(mat, x0, x1, y0, y1, z0, z1)


# grass inside the railing
block("Grass", -5.3, 5.3, -5.4, 5.15, 0.0, 0.045)

# ------------------------------------------------------------------ ruined chapel walls
# main north wall facing the High Street: a run of stepped rubble panels
wall_y0, wall_y1 = 1.15, 2.65
sections = [(-3.45, -2.15, 4.55), (-2.15, -0.80, 5.05), (-0.80, 0.55, 4.70),
            (0.55, 1.85, 4.15), (1.85, 3.05, 3.75), (3.05, 4.55, 3.25)]
for i, (x0, x1, top) in enumerate(sections):
    mat = ("Stone", "Flint", "Stone", "StoneDark", "Flint", "Stone")[i]
    block(mat, x0, x1, wall_y0, wall_y1, 0.0, top)
    # a slightly wider, lighter weathered course at the broken top
    block("StoneLight" if i % 2 else "StoneDark", x0 + 0.04, x1 - 0.04, wall_y0 - 0.04, wall_y1 + 0.04,
          top - 0.18, top + 0.05)
# gable-like peak on the left-hand section
m.loft("Stone", [(-2.15, wall_y0, 5.05), (-0.80, wall_y0, 5.05), (-0.80, wall_y1, 5.05), (-2.15, wall_y1, 5.05)],
       [(-1.65, wall_y0, 5.45), (-1.30, wall_y0, 5.45), (-1.30, wall_y1, 5.45), (-1.65, wall_y1, 5.45)])
block("StoneDark", -2.18, -0.77, wall_y0 - 0.05, wall_y1 + 0.05, 5.05, 5.13)

# red brick patching and the tall brick buttress at the right end
block("Brick", 1.75, 4.55, wall_y0 - 0.07, wall_y0 + 0.02, 0.0, 2.65)
block("BrickDark", 1.75, 4.55, wall_y0 - 0.07, wall_y0 + 0.02, 2.65, 2.85)
for z in (0.65, 1.30, 1.95, 2.60):
    block("Mortar", 1.75, 4.55, wall_y0 - 0.08, wall_y0 - 0.07, z, z + 0.035)
block("Brick", 3.85, 4.62, wall_y0 - 0.32, wall_y1 + 0.22, 0.0, 3.55)
block("StoneLight", 3.80, 4.67, wall_y0 - 0.37, wall_y1 + 0.27, 3.55, 3.72)
# brick quoins on the left corner
for z in (0.0, 0.55, 1.10, 1.65, 2.20, 2.75, 3.30, 3.85, 4.40):
    block("Brick" if int(z * 10) % 2 else "BrickDark", -3.50, -3.28, wall_y0 - 0.05, wall_y0 + 0.14, z, z + 0.42)

# west return wall, with a small dark lancet window
block("Stone", -3.45, -2.05, -1.55, wall_y0, 0.0, 4.35)
block("StoneDark", -3.45, -2.05, -1.55, wall_y0, 4.35, 4.55)
block("StoneLight", -3.50, -2.00, -1.62, -1.45, 0.0, 0.55)
block("Window", -2.86, -2.48, -1.62, -1.50, 2.10, 3.20)
block("StoneLight", -2.98, -2.36, -1.66, -1.50, 3.20, 3.42)
# low fragment of the south wall
block("Stone", -2.05, 1.25, -1.55, -0.65, 0.0, 2.05)
block("StoneDark", -2.05, 1.25, -1.60, -0.60, 2.05, 2.22)
block("Flint", 0.45, 1.25, -1.55, -0.65, 2.22, 2.65)
# ivy creeping over the right-hand brick patch
for i, (x0, x1, z0, z1) in enumerate(((2.7, 3.5, 2.0, 3.3), (3.1, 3.85, 1.4, 2.8),
                                      (3.35, 4.15, 2.5, 3.6), (2.35, 2.95, 1.2, 2.3))):
    block("Grass", x0, x1, wall_y0 - 0.12, wall_y0 - 0.075, z0, z1)

# ------------------------------------------------------------------ railings and piers
rail_y = 5.38
block("BrickDark", -HALF + 0.55, HALF - 0.55, rail_y - 0.16, rail_y + 0.16, 0.0, 0.34)
block("StoneLight", -HALF + 0.55, HALF - 0.55, rail_y - 0.20, rail_y + 0.20, 0.34, 0.42)

for x in (-HALF + 0.28, HALF - 0.28):
    block("Brick", x - 0.36, x + 0.36, rail_y - 0.36, rail_y + 0.36, 0.0, 2.12)
    block("BrickDark", x - 0.36, x + 0.36, rail_y - 0.36, rail_y + 0.36, 0.0, 0.30)
    block("StoneLight", x - 0.43, x + 0.43, rail_y - 0.43, rail_y + 0.43, 2.12, 2.30)

# vertical iron bars, rails and three stouter standards
for i in range(35):
    x = -HALF + 0.78 + i * (2 * HALF - 1.56) / 34
    block("Iron", x - 0.022, x + 0.022, rail_y - 0.022, rail_y + 0.022, 0.42, 1.92)
    # small spear point
    m.cone("Iron", [(x - 0.04, rail_y - 0.025, 1.92), (x + 0.04, rail_y - 0.025, 1.92),
                    (x + 0.04, rail_y + 0.025, 1.92), (x - 0.04, rail_y + 0.025, 1.92)],
           (x, rail_y, 2.10))
for x in (-4.65, -2.35, 0.0, 2.35, 4.65):
    block("Iron", x - 0.045, x + 0.045, rail_y - 0.045, rail_y + 0.045, 0.42, 1.98)
    block("Iron", x - 0.07, x + 0.07, rail_y - 0.07, rail_y + 0.07, 1.98, 2.08)
block("Iron", -HALF + 0.62, HALF - 0.62, rail_y - 0.035, rail_y + 0.035, 1.78, 1.84)
block("Iron", -HALF + 0.62, HALF - 0.62, rail_y - 0.035, rail_y + 0.035, 0.82, 0.88)
block("Iron", -HALF + 0.62, HALF - 0.62, rail_y - 0.035, rail_y + 0.035, 0.46, 0.52)

# plaque strip on the railing: white lettering suggested by light dashes
block("Plaque", -3.55, 3.55, rail_y + 0.045, rail_y + 0.075, 1.60, 1.92)
x = -3.40
while x < 3.35:
    w = 0.075 + 0.03 * ((int(x * 37) + 5) % 3)
    block("Letters", x, x + w, rail_y + 0.075, rail_y + 0.088, 1.70, 1.83)
    x += w + 0.048

# yellow parking notice on a grey post in front of the ruin
px, py = 2.55, 4.72
block("Post", px - 0.045, px + 0.045, py - 0.045, py + 0.045, 0.0, 2.72)
block("Yellow", px - 0.30, px + 0.30, py - 0.025, py + 0.025, 1.92, 2.66)
# red badge and small dark text lines
block("Red", px - 0.085, px + 0.085, py - 0.04, py - 0.025, 2.42, 2.59)
block("White", px - 0.30, px + 0.30, py - 0.038, py - 0.026, 2.30, 2.38)
for z, w in ((2.22, 0.38), (2.13, 0.30), (2.04, 0.34)):
    block("Plaque", px - w / 2, px + w / 2, py - 0.04, py - 0.026, z, z + 0.045)

m.finish("BrentwoodChapel", "CP_", ANCHOR)
