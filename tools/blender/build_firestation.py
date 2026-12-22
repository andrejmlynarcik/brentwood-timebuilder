"""Brentwood Fire Station, North Road, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
appliance bays and admin entrance face south toward North Road.

Source: John Winfield's Geograph photo 32618 (CC BY-SA 2.0) shows the station from
across North Road: a grey concrete building with a flat dark fascia over three red
sectional appliance doors with gridded windows, a square tower with a vertical
strip of windows rising behind the bay block, and a projecting two-storey admin
block to the west with a glazed entrance under a dark canopy hood, tall windows
with open top vents, and brown spandrel panels. A concrete apron fronts the bays.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.622993, 0.300623)  # lat, lon of the plot centre

MATS = {  # linear base colour, roughness, metallic
    "Concrete":   ((0.360, 0.350, 0.330), .90, 0),
    "ConcreteDk": ((0.230, 0.225, 0.210), .90, 0),
    "CladRib":    ((0.150, 0.155, 0.165), .60, 0.20),
    "RedDoor":    ((0.420, 0.045, 0.030), .55, 0.10),
    "RedBox":     ((0.420, 0.030, 0.030), .50, 0),
    "BrownPanel": ((0.160, 0.070, 0.040), .70, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.190, 0.050), .95, 0),
    "LeafLight":  ((0.115, 0.260, 0.070), .95, 0),
    "Trunk":      ((0.100, 0.070, 0.045), .95, 0),
}

PLOT = [(16.66, 6.41), (17.14, -5.53), (2.90, -6.08), (2.97, -7.41),
        (-14.93, -7.96), (-15.48, 6.85), (2.76, 7.52), (2.83, 5.86)]

m = Model(MATS)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def edge_wall(i):
    """Wall for plot edge i with outward normal (plot order is clockwise)."""
    a = PLOT[i]
    b = PLOT[(i + 1) % len(PLOT)]
    return m.wall(b, a)


def sash(wall, s, w, z0, z1, rows=3, cols=2, vent=False):
    """White-framed window; vent=True adds a diagonal open top light."""
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="White", cols=cols,
                rows=rows, t=0.07, depth=0.08, sill=True)
    if vent:
        bar2d(wall, (s - w / 2 + 0.12, z1 - 0.55), (s + w / 2 - 0.12, z1 - 0.05),
              0.09, "White", 0.08, 0.14)


def blob(mat, cx, cy, cz, rx, ry, rz, n=8, rings=4):
    vs, fs = [], []
    top = len(vs)
    vs.append((cx, cy, cz + rz))
    ring_ids = []
    for j in range(1, rings):
        phi = math.pi * j / rings
        r, z = math.sin(phi), math.cos(phi)
        ids = []
        for i in range(n):
            a = 2 * math.pi * i / n + (j % 2) * math.pi / n
            ids.append(len(vs))
            vs.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a), cz + rz * z))
        ring_ids.append(ids)
    bot = len(vs)
    vs.append((cx, cy, cz - rz))
    for i in range(n):
        fs.append((top, ring_ids[0][i], ring_ids[0][(i + 1) % n]))
    for j in range(len(ring_ids) - 1):
        a, b = ring_ids[j], ring_ids[j + 1]
        for i in range(n):
            fs.append((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    last = ring_ids[-1]
    for i in range(n):
        fs.append((bot, last[(i + 1) % n], last[i]))
    m.solid(mat, vs, fs)


# ------------------------------------------------------------------ main masses
m.prism("Concrete", PLOT[::-1], 0.0, 6.60)
m.prism("RoofFlat", m.inset(PLOT[::-1], -0.15), 6.60, 6.85)
m.ring("CladRib", PLOT[::-1], -0.05, 0.38, 6.85, 7.30)
m.ring("ConcreteDk", PLOT[::-1], -0.12, 0.30, 7.30, 7.40)
# dark fascia band below the parapet on the south faces is added per wall below

# square tower behind the bay block
m.box("Concrete", 8.30, 12.50, 0.40, 4.60, 0.0, 13.20)
m.box("ConcreteDk", 8.15, 12.65, 0.25, 4.75, 13.20, 13.48)
tw_s = m.wall((8.30, 0.40), (12.50, 0.40))
for z0 in (7.60, 9.60, 11.50):
    tw_s.rect("Glass", tw_s.len / 2 - 0.48, tw_s.len / 2 + 0.48, z0, z0 + 1.10, 0, 0.06)
    tw_s.rect("ConcreteDk", tw_s.len / 2 - 0.62, tw_s.len / 2 + 0.62, z0 + 1.10, z0 + 1.28, 0, 0.05)
tw_e = m.wall((12.50, 0.40), (12.50, 4.60))
tw_e.rect("Glass", tw_e.len / 2 - 0.40, tw_e.len / 2 + 0.40, 11.50, 12.55, 0, 0.06)
tw_w = m.wall((8.30, 4.60), (8.30, 0.40))
tw_w.rect("Glass", tw_w.len / 2 - 0.40, tw_w.len / 2 + 0.40, 11.50, 12.55, 0, 0.06)
tw_n = m.wall((12.50, 4.60), (8.30, 4.60))
tw_n.rect("Glass", tw_n.len / 2 - 0.40, tw_n.len / 2 + 0.40, 11.50, 12.55, 0, 0.06)

# roof plant and aerial on the admin block
m.box("CladRib", -10.0, -7.5, 2.0, 4.0, 6.85, 7.55)
m.box("CladRib", -4.0, -2.2, 3.5, 5.0, 6.85, 7.45)
m.prism("Silver", m.ngon(6, 0.045, 0.5, 2.5, 0), 6.85, 11.0)
m.box("Silver", -0.05, 1.05, 2.46, 2.54, 9.9, 9.98)
m.box("Silver", 0.22, 0.78, 2.46, 2.54, 10.55, 10.63)


# ------------------------------------------------------------------ south frontage
af = edge_wall(3)
af.rect("CladRib", 0.0, af.len, 6.25, 6.60, 0, 0.08)
for s in (5.5, 8.0, 10.5, 13.0, 15.5, 17.4):
    af.rect("ConcreteDk", s - 0.28, s + 0.28, 0.0, 6.60, 0, 0.14)
# glazed entrance with canopy hood at the east end of the admin front
af.rect("ConcreteDk", 0.35, 5.25, 3.00, 3.32, 0, 1.15)
af.rect("GlassLite", 0.60, 5.00, 0.95, 2.95, 0, 0.06)
af.rect("BrownPanel", 0.70, 2.05, 0.25, 0.95, 0.06, 0.09)
af.rect("BrownPanel", 3.75, 4.90, 0.25, 0.95, 0.06, 0.09)
for s in (1.40, 2.30, 3.50, 4.30):
    af.rect("ConcreteDk", s - 0.06, s + 0.06, 0.25, 2.95, 0.06, 0.10)
af.rect("DoorDark", 2.30, 3.50, 0.15, 2.88, 0.06, 0.11)
af.rect("Silver", 2.82, 2.88, 1.25, 1.85, 0.11, 0.16)
af.rect("Silver", 2.98, 3.04, 1.25, 1.85, 0.11, 0.16)
af.rect("RedBox", 0.08, 0.42, 1.50, 1.95, 0, 0.10)
for s in (1.45, 2.90, 4.35):
    sash(af, s, 1.05, 4.30, 6.05, rows=3, cols=2)
for s in (8.60, 12.00, 15.40):
    sash(af, s, 1.30, 4.30, 6.10, rows=3, cols=2, vent=True)
    sash(af, s, 1.30, 1.20, 2.90, rows=3, cols=2)
for s in (6.90, 10.30, 13.70, 16.90):
    sash(af, s, 1.05, 1.20, 2.90, rows=3, cols=2)

bf = edge_wall(1)
bf.rect("CladRib", 0.0, bf.len, 5.05, 6.60, 0, 0.08)
for cs in (2.40, 7.35, 12.30):
    bf.rect("RedDoor", cs - 2.0, cs + 2.0, 0.12, 5.05, 0, 0.10)
    for lz in (1.35, 2.30, 3.25, 4.20):
        bf.rect("DoorDark", cs - 2.0, cs + 2.0, lz, lz + 0.07, 0.10, 0.12)
    for wx in (-1.5, -0.5, 0.5, 1.5):
        for wz in (1.55, 2.50, 3.45, 4.40):
            bf.rect("Glass", cs + wx - 0.31, cs + wx + 0.31, wz, wz + 0.45, 0.10, 0.13)
    bf.rect("Silver", cs - 0.06, cs + 0.06, 0.55, 0.95, 0.10, 0.16)

# ------------------------------------------------------------------ other elevations
ef = edge_wall(0)
ef.rect("CladRib", 0.0, ef.len, 6.25, 6.60, 0, 0.08)
ef.rect("DoorDark", 1.0, 2.1, 0.10, 2.45, 0, 0.07)
for s in (4.5, 8.0):
    sash(ef, s, 1.05, 4.20, 5.90, rows=2, cols=1)
    sash(ef, s, 1.05, 1.20, 2.90, rows=2, cols=1)
wf_ = edge_wall(4)
wf_.rect("CladRib", 0.0, wf_.len, 6.25, 6.60, 0, 0.08)
for s in (3.5, 8.0, 12.5):
    sash(wf_, s, 1.05, 1.20, 2.90, rows=3, cols=2)
    sash(wf_, s, 1.05, 4.20, 5.95, rows=3, cols=2)
nf1 = edge_wall(5)
nf1.rect("CladRib", 0.0, nf1.len, 6.25, 6.60, 0, 0.08)
for s in (4.0, 10.0, 15.5):
    sash(nf1, s, 1.05, 4.20, 5.90, rows=2, cols=2)
nf1.rect("DoorDark", 12.0, 13.1, 0.10, 2.40, 0, 0.07)
nf2 = edge_wall(7)
nf2.rect("CladRib", 0.0, nf2.len, 6.25, 6.60, 0, 0.08)
for s in (4.0, 9.0):
    sash(nf2, s, 1.05, 4.20, 5.90, rows=2, cols=2)
    sash(nf2, s, 1.05, 1.20, 2.90, rows=2, cols=2)

# ------------------------------------------------------------------ forecourt
m.box("Concrete", 1.5, 18.5, -17.5, -5.8, 0.0, 0.06)
m.box("Concrete", -16.0, 3.0, -13.5, -7.8, 0.0, 0.06)
m.box("Grass", -21.0, -15.6, -16.0, -7.0, 0.0, 0.05)
blob("LeafDark", 18.8, -7.0, 0.75, 1.6, 1.3, 0.85, 8, 3)
blob("Leaf", 20.4, -5.0, 0.70, 1.5, 1.2, 0.80, 8, 3)
blob("LeafDark", 17.9, -9.8, 0.60, 1.3, 1.1, 0.70, 8, 3)

m.finish("BrentwoodFireStation", "FS_", ANCHOR)
