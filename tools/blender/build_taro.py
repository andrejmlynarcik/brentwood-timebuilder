"""Taro, High Street, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level.

The plot is a narrow three-storey infill building in the north-side parade, about
5.8 m wide on the High Street and 14.7 m deep, with a buff/yellow-brick upper
front above a pale blue-grey timber shopfront and a cream fascia board. It stands
east of the PetsCorner red-brick block (plot 1589, not modelled here) and west of
the red-brick arched-passage building (outside the game plots).

Reference: current Google Street View imagery (copyright 2026, accessed December
2026 via the Street View thumbnail service, from the High Street opposite both
front corners) used as a modelling reference only and not redistributed; no photo
credit is registered. Observed: buff brick upper storeys with two dark-framed
picture windows per floor, each with a black metal juliet balcony railing; a
blank cream fascia board (lettering omitted for a later signage pass); pale
blue-grey timber shopfront with a central glazed door, two large display
windows with transom lights over a panelled stall riser; a black wall lantern,
menu plaque and black downpipe on the east pier; a flat roof behind a brick
parapet with grey coping. See taro-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.620967, 0.30382)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "BuffBrick":    ((0.330, 0.215, 0.090), .95, 0),
    "BuffDark":     ((0.250, 0.160, 0.065), .95, 0),
    "FasciaCream":  ((0.680, 0.655, 0.570), .55, 0),
    "ShopBlue":     ((0.230, 0.330, 0.390), .55, 0),
    "ShopBlueDark": ((0.145, 0.215, 0.260), .60, 0),
    "FrameDark":    ((0.040, 0.045, 0.050), .45, 0.35),
    "RailDark":     ((0.012, 0.013, 0.015), .45, 0.25),
    "Glass":        ((0.030, 0.038, 0.046), .20, 0),
    "GlassLite":    ((0.090, 0.120, 0.150), .18, 0),
    "GlassWarm":    ((0.160, 0.105, 0.055), .20, 0),
    "CopingGrey":   ((0.310, 0.295, 0.265), .80, 0),
    "RoofDark":     ((0.060, 0.065, 0.070), .80, 0.05),
    "Brass":        ((0.450, 0.320, 0.080), .35, 0.80),
    "PlaqueWhite":  ((0.700, 0.690, 0.650), .50, 0),
    "Shadow":       ((0.050, 0.045, 0.040), .75, 0),
    "DoorDark":     ((0.035, 0.040, 0.045), .60, 0),
}

# Plot 1590, anticlockwise from the south-west corner.
# Edge 0 (SW-SE): High Street frontage, s = 0 at the west corner (right as seen
#   from the street) to ~5.76 m at the east corner (left as seen from the street).
# Edge 1 (SE-NE): east flank along the passage / next building, 14.75 m.
# Edge 2 (NE-NW): rear, 5.76 m.
# Edge 3 (NW-SW): west flank against the PetsCorner block (plot 1589), 14.75 m.
RAW = [(1.04, -7.90), (6.08, -5.12), (-1.04, 7.79), (-6.08, 5.01)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    return m.wall(RAW[i], RAW[(i + 1) % len(RAW)])


fw = edge_wall(0)   # front
ew = edge_wall(1)   # east flank
rw = edge_wall(2)   # rear
ww = edge_wall(3)   # west flank

FL = fw.len          # ~5.76 m
FD = ew.len          # ~14.75 m

# ------------------------------------------------------------------ main mass and roof
m.prism("BuffBrick", RAW, 0.0, 9.00)
m.ring("CopingGrey", RAW, -0.06, 0.22, 8.98, 9.12)
m.prism("RoofDark", m.inset(RAW, 0.20), 8.92, 8.99)


# ------------------------------------------------------------------ window helpers
def upper_window(w_, s, wd, z0, z1):
    """Dark-framed apartment picture window: two lights, upper transom light."""
    a, b = s - wd / 2, s + wd / 2
    t = 0.070
    zt = z0 + (z1 - z0) * 0.66      # horizontal transom
    w_.rect("Glass", a + 0.025, b - 0.025, z0 + 0.025, z1 - 0.025, 0.0, 0.030)
    # outer frame
    w_.rect("FrameDark", a, a + t, z0, z1, 0.0, 0.095)
    w_.rect("FrameDark", b - t, b, z0, z1, 0.0, 0.095)
    w_.rect("FrameDark", a, b, z0, z0 + t, 0.0, 0.095)
    w_.rect("FrameDark", a, b, z1 - t, z1, 0.0, 0.095)
    # central mullion and transom
    c = (a + b) / 2
    w_.rect("FrameDark", c - 0.032, c + 0.032, z0 + t, z1 - t, 0.0, 0.085)
    w_.rect("FrameDark", a + t, b - t, zt - 0.035, zt + 0.035, 0.0, 0.085)
    # slim grey metal sill
    w_.rect("CopingGrey", a - 0.045, b + 0.045, z0 - 0.045, z0, 0.0, 0.055)


def juliet(w_, s, wd, zb):
    """Black metal juliet balcony railing in front of a first/second-floor window."""
    a, b = s - wd / 2 - 0.07, s + wd / 2 + 0.07
    d0, d1 = 0.155, 0.190
    h = 0.80
    w_.rect("RailDark", a, b, zb + h - 0.035, zb + h, d0, d1)
    w_.rect("RailDark", a, b, zb + 0.02, zb + 0.05, d0, d1)
    n = max(4, int(round((b - a) / 0.105)))
    for k in range(n + 1):
        x = a + (b - a) * k / n
        w_.rect("RailDark", x - 0.012, x + 0.012, zb + 0.02, zb + h, d0, d1)
    for x in (a, b):
        w_.rect("RailDark", x - 0.022, x + 0.022, zb, zb + h, 0.0, d1 + 0.01)


# ------------------------------------------------------------------ front facade
# Upper storeys: two windows per floor on the buff brick.
UW = 1.56
US1, US2 = 1.52, FL - 1.52
for s in (US1, US2):
    upper_window(fw, s, UW, 3.74, 5.78)
    juliet(fw, s, UW, 3.74)
    upper_window(fw, s, UW, 6.64, 8.56)
    juliet(fw, s, UW, 6.64)

# Thin brick soldier band above each upper window head? No: plain buff brick,
# with a subtle darker soldier course just under the parapet coping.
fw.rect("BuffDark", 0.0, FL, 8.82, 8.98, 0.0, 0.012)

# --- ground floor shopfront, between buff brick piers (0..0.72 and 5.03..5.76)
BAY0, BAY1 = 0.72, FL - 0.72
# blank cream fascia board
fw.rect("FasciaCream", BAY0 - 0.02, BAY1 + 0.02, 2.64, 3.26, 0.0, 0.105)
fw.rect("Shadow", BAY0 - 0.02, BAY1 + 0.02, 3.26, 3.295, 0.0, 0.055)
fw.rect("Shadow", BAY0 - 0.02, BAY1 + 0.02, 2.605, 2.64, 0.0, 0.055)
fw.rect("CopingGrey", BAY0 - 0.03, BAY1 + 0.03, 3.295, 3.325, 0.0, 0.115)

# shopfront layout along s: jamb | left window | mullion | door | mullion | right window | jamb
J = 0.080          # frame post width
L0, L1 = BAY0, 2.36        # left window bay
D0, D1 = 2.36, 3.32        # door bay (door leaf 2.44..3.24)
R0, R1 = 3.32, BAY1        # right window bay
HEAD = 2.61                # top of shopfront frame under the fascia
TR0, TR1 = 2.10, 2.18      # transom bar
RS = 0.42                  # top of stall riser

# frame posts (jambs and mullions) and head
for s0, s1 in ((BAY0, BAY0 + J), (D0 - J / 2, D0 + J / 2), (D1 - J / 2, D1 + J / 2), (BAY1 - J, BAY1)):
    fw.rect("ShopBlue", s0, s1, 0.03, HEAD, 0.0, 0.115)
fw.rect("ShopBlue", BAY0, BAY1, HEAD - 0.055, HEAD, 0.0, 0.115)
fw.rect("ShopBlue", BAY0, BAY1, TR0, TR1, 0.0, 0.105)

# stall risers (panelled blue-grey base) under the two windows
for s0, s1 in ((L0 + J, D0 - J / 2), (D1 + J / 2, R1 - J)):
    fw.rect("ShopBlue", s0, s1, 0.03, RS, 0.0, 0.105)
    fw.rect("ShopBlueDark", s0 + 0.07, s1 - 0.07, 0.105, RS - 0.075, 0.105, 0.118)

# glazing: main lights and transom lights, divided by a central vertical bar
for s0, s1 in ((L0 + J, D0 - J / 2), (D1 + J / 2, R1 - J)):
    c = (s0 + s1) / 2
    fw.rect("GlassLite", s0, s1, RS, TR0, 0.0, 0.030)
    fw.rect("GlassLite", s0, s1, TR1, HEAD - 0.055, 0.0, 0.030)
    fw.rect("ShopBlue", c - 0.028, c + 0.028, RS, HEAD - 0.055, 0.0, 0.100)
    fw.rect("ShopBlue", s0, s0 + 0.035, RS, HEAD - 0.055, 0.0, 0.100)
    fw.rect("ShopBlue", s1 - 0.035, s1, RS, HEAD - 0.055, 0.0, 0.100)

# central glazed door
DL0, DL1 = D0 + J / 2, D1 - J / 2
# transom light above the door
fw.rect("GlassWarm", DL0 + 0.02, DL1 - 0.02, 2.26, HEAD - 0.055, 0.0, 0.030)
fw.rect("ShopBlue", DL0, DL1, 2.22, 2.29, 0.0, 0.105)
# door leaf
fw.rect("ShopBlue", DL0, DL1, 0.035, 2.22, 0.0, 0.095)
# lower recessed panels
fw.rect("ShopBlueDark", DL0 + 0.075, (DL0 + DL1) / 2 - 0.022, 0.13, 0.94, 0.095, 0.108)
fw.rect("ShopBlueDark", (DL0 + DL1) / 2 + 0.022, DL1 - 0.075, 0.13, 0.94, 0.095, 0.108)
fw.rect("ShopBlueDark", DL0 + 0.075, (DL0 + DL1) / 2 - 0.022, 0.99, 1.09, 0.095, 0.108)
fw.rect("ShopBlueDark", (DL0 + DL1) / 2 + 0.022, DL1 - 0.075, 0.99, 1.09, 0.095, 0.108)
# upper glazing: 2 columns x 4 rows of small panes
GZ0, GZ1 = 1.15, 2.100
fw.rect("GlassWarm", DL0 + 0.145, DL1 - 0.145, GZ0, GZ1, 0.095, 0.108)
gc = (DL0 + DL1) / 2
fw.rect("ShopBlue", gc - 0.022, gc + 0.022, GZ0, GZ1, 0.095, 0.118)
for j in range(1, 4):
    z = GZ0 + (GZ1 - GZ0) * j / 4
    fw.rect("ShopBlue", DL0 + 0.145, DL1 - 0.145, z - 0.020, z + 0.020, 0.095, 0.116)
# leaf edges around glazing
fw.rect("ShopBlue", DL0, DL0 + 0.075, 0.035, 2.22, 0.095, 0.110)
fw.rect("ShopBlue", DL1 - 0.075, DL1, 0.035, 2.22, 0.095, 0.110)
fw.rect("ShopBlue", DL0, DL1, 2.10, 2.165, 0.095, 0.110)
# brass pull handle and letterbox
fw.rect("Brass", DL1 - 0.115, DL1 - 0.085, 0.92, 1.20, 0.108, 0.135)
fw.rect("Brass", DL0 + 0.16, DL1 - 0.16, 0.70, 0.755, 0.108, 0.122)

# --- east brick pier: black wall lantern and blank menu plaque
fw.rect("Shadow", 5.24, 5.44, 2.60, 2.66, 0.0, 0.07)                  # lantern arm bracket
fw.rect("RailDark", 5.31, 5.37, 2.54, 2.66, 0.0, 0.17)
fw.rect("RailDark", 5.27, 5.41, 2.30, 2.54, 0.13, 0.25)              # lantern body
fw.rect("GlassWarm", 5.295, 5.385, 2.34, 2.50, 0.25, 0.262)
fw.slab("RailDark", [(5.24, 2.54), (5.44, 2.54), (5.34, 2.60)], 0.12, 0.26)
# menu plaque with dark frame
fw.rect("RailDark", 5.13, 5.49, 1.00, 1.64, 0.0, 0.035)
fw.rect("PlaqueWhite", 5.155, 5.465, 1.025, 1.615, 0.035, 0.048)

# --- black downpipe at the east corner
fw.rect("RailDark", FL - 0.10, FL - 0.035, 0.18, 8.95, 0.0, 0.085)

# ------------------------------------------------------------------ east flank (passage side)
# Party wall to the red-brick arched building for the front part; a few dark
# windows and a service door towards the rear where a yard is assumed.
for s in (9.10, 12.40):
    upper_window(ew, s, 1.25, 3.74, 5.78)
    upper_window(ew, s, 1.25, 6.64, 8.56)
ew.rect("DoorDark", 11.20, 12.10, 0.04, 2.20, 0.0, 0.07)
ew.rect("CopingGrey", 11.10, 12.20, 2.20, 2.32, 0.0, 0.08)
upper_window(ew, 8.90, 1.30, 1.10, 2.30)
ew.rect("RailDark", 2.60, 2.665, 0.15, 8.95, 0.0, 0.08)              # downpipe

# ------------------------------------------------------------------ west flank (against 1589)
ww.rect("RailDark", 0.40, 0.465, 0.15, 8.95, 0.0, 0.08)              # rear downpipe

# ------------------------------------------------------------------ rear elevation
upper_window(rw, 1.55, 1.35, 3.74, 5.78)
upper_window(rw, 4.20, 1.35, 3.74, 5.78)
upper_window(rw, 1.55, 1.35, 6.64, 8.56)
upper_window(rw, 4.20, 1.35, 6.64, 8.56)
rw.rect("DoorDark", 2.38, 3.30, 0.04, 2.20, 0.0, 0.07)
rw.rect("CopingGrey", 2.28, 3.40, 2.20, 2.32, 0.0, 0.08)
upper_window(rw, 4.45, 1.20, 1.10, 2.30)

m.finish("Taro", "TR_", ANCHOR)
