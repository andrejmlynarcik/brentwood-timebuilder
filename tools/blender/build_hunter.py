"""William Hunter Memorial, Shenfield Road, Brentwood. Run inside Blender.

Frame: metres, +X east, +Y north, +Z up, origin = centre of the OSM plot at ground level.
Source: John Winfield's 2005 Geograph photo (CC BY-SA 2.0) shows a pink granite obelisk
on three grey granite steps, with a square inscribed pedestal and a cornice under the
tapering shaft. The plot is the square in public/data/brentwood.json (OSM way, ODbL).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.62138, 0.30611)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Step":     ((0.34, 0.34, 0.33), .9, 0),
    "StepDark": ((0.25, 0.25, 0.25), .9, 0),
    "Granite":  ((0.55, 0.41, 0.35), .8, 0),
    "GraniteL": ((0.66, 0.52, 0.45), .8, 0),
    "Plaque":   ((0.42, 0.30, 0.26), .75, 0),
    "Letter":   ((0.24, 0.18, 0.15), .8, 0),
}

m = Model(MATS)


def square(half, z, cx=0.0, cy=0.0):
    return [(cx - half, cy - half, z), (cx + half, cy - half, z),
            (cx + half, cy + half, z), (cx - half, cy + half, z)]


# three broad steps, slightly narrower each time
m.box("StepDark", -1.95, 1.95, -1.95, 1.95, 0.0, 0.28)
m.box("Step", -1.68, 1.68, -1.68, 1.68, 0.28, 0.56)
m.box("Step", -1.42, 1.42, -1.42, 1.42, 0.56, 0.84)

# pedestal with a projecting base, shaft and cornice
m.box("Granite", -1.00, 1.00, -1.00, 1.00, 0.84, 2.60)
m.box("GraniteL", -1.10, 1.10, -1.10, 1.10, 2.60, 2.82)
m.box("Granite", -0.96, 0.96, -0.96, 0.96, 2.82, 2.96)

# tapering obelisk shaft and pyramidion
z0, z1, zt = 2.96, 8.05, 9.00
m.loft("Granite", square(0.64, z0), square(0.32, z1))
m.cone("Granite", square(0.32, z1), (0.0, 0.0, zt))

# inscription panel on the south face (seen from Shenfield Road / the High Street)
m.box("Plaque", -0.64, 0.64, -1.035, -1.00, 1.12, 2.38)
lines = [(1.32, 0.88), (1.47, 1.04), (1.62, 0.92), (1.84, 1.02), (1.99, 0.86), (2.14, 0.96), (2.25, 0.62)]
for z, w in lines:
    m.box("Letter", -w / 2, w / 2, -1.052, -1.035, z - 0.022, z + 0.022)

# a short inscription on the east face too
m.box("Plaque", 1.00, 1.035, -0.55, 0.55, 1.35, 2.25)
for z, w in ((1.56, 0.62), (1.72, 0.78), (1.88, 0.58), (2.06, 0.70)):
    m.box("Letter", 1.035, 1.052, -w / 2, w / 2, z - 0.022, z + 0.022)

m.finish("BrentwoodHunter", "HM_", ANCHOR)
