"""Royal Mail Delivery Office, St Thomas Road, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation),
built from the game's OSM plot outline (OSM way 1144103086, name "Royal Mail").
Origin = footprint centre at ground level.

The plot is a long, deep red-brick postal depot behind the High Street sorting
office (the separate "Royal Mail Brentwood HQ" model): a tall single-storey
brick hall about 31.7 m long by 17.4 m deep with a flat roof behind a brick
parapet and concrete coping. Its short east frontage faces St Thomas Road and
the churchyard: two projecting end bays with tall white multi-pane windows
flank a slightly recessed central entrance bay under a projecting concrete
band, with a red door (blue Delivery Office roundel and vent above), steel
access ramps, and three white-framed windows with top lights. Small square
louvre vents sit beside the south tall window, and a black downpipe runs near
the north corner.

The long south, west and north sides are service elevations facing the yard:
red-brick bays between shallow pilasters, a high row of small multi-pane
windows, roller-shutter loading doors, service doors and blank notice boards.

Reference: current Google Street View imagery (copyright 2026, accessed
December 2026 via the Street View thumbnail service: panos at 22 St Thomas
Rd, 13 St Thomas Rd, 26 St Thomas Rd and 55 Alfred Rd) used as a modelling
reference only and not redistributed; no photo credit is registered. All
lettering and logos are omitted (blank fascia/boards and a plain roundel) for
a later signage pass. See royalmaildelivery-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.619884, 0.303907)  # lat, lon of the plot centre (OSM way centroid)

MATS = {  # linear base colour, roughness, metallic
    "Brick":       ((0.232, 0.064, 0.037), .95, 0),
    "BrickDark":   ((0.140, 0.038, 0.022), .95, 0),
    "BrickArch":   ((0.305, 0.092, 0.048), .95, 0),
    "Concrete":    ((0.430, 0.405, 0.355), .90, 0),
    "ConcreteDk":  ((0.300, 0.285, 0.250), .90, 0),
    "Coping":      ((0.330, 0.315, 0.280), .88, 0),
    "White":       ((0.780, 0.770, 0.725), .55, 0),
    "Cream":       ((0.690, 0.660, 0.580), .60, 0),
    "Glass":       ((0.028, 0.036, 0.045), .20, 0),
    "GlassLite":   ((0.075, 0.100, 0.120), .20, 0),
    "RedDoor":     ((0.500, 0.045, 0.035), .50, 0.05),
    "RedDark":     ((0.330, 0.030, 0.022), .55, 0.05),
    "SignBlue":    ((0.020, 0.075, 0.260), .50, 0),
    "SignWhite":   ((0.820, 0.820, 0.800), .55, 0),
    "SignRed":     ((0.480, 0.040, 0.035), .55, 0),
    "NoticePale":  ((0.760, 0.760, 0.720), .60, 0),
    "Steel":       ((0.500, 0.520, 0.530), .38, 0.60),
    "Shutter":     ((0.165, 0.175, 0.185), .60, 0.25),
    "DoorDark":    ((0.040, 0.045, 0.050), .60, 0),
    "DoorGrey":    ((0.115, 0.125, 0.135), .60, 0.15),
    "PipeDark":    ((0.028, 0.030, 0.034), .50, 0.20),
    "RoofDark":    ((0.060, 0.062, 0.066), .85, 0),
    "PlantGrey":   ((0.330, 0.345, 0.355), .60, 0.30),
    "Shadow":      ((0.030, 0.028, 0.026), .85, 0),
}

# OSM way 1144103086 / game plot 634, anticlockwise in (x east, y north):
#   A north-east corner, D north-west, C south-west, B south-east.
# Edge 0 (A-D): north side, faces NNW, 31.72 m.
# Edge 1 (D-C): west side, faces WSW, 17.43 m.
# Edge 2 (C-B): south side, faces SSE, 31.72 m.
# Edge 3 (B-A): east frontage (St Thomas Road), faces ENE, 17.43 m.
RAW = [(10.89, 14.35), (-18.07, 1.38), (-10.97, -14.48), (17.98, -1.51)]

m = Model(MATS)


def edge_wall(i):
    """Wall for RAW edge i with outward normal (RAW order is counter-clockwise)."""
    return m.wall(RAW[i], RAW[(i + 1) % len(RAW)])


aw = edge_wall(0)   # north side, s=0 at A (east) -> D (west)
ww = edge_wall(1)   # west side, s=0 at D (north) -> C (south)
sw = edge_wall(2)   # south side, s=0 at C (west) -> B (east)
ew = edge_wall(3)   # east frontage, s=0 at B (south) -> A (north)

BASE_H = 5.86       # top of brick parapet
COP_H = 6.02        # top of coping
FL = ew.len         # ~17.43 m

# ------------------------------------------------------------------ main mass, roof and parapet
m.prism("Brick", RAW, 0.0, BASE_H)
m.ring("Coping", RAW, -0.07, 0.36, BASE_H, COP_H)
m.prism("RoofDark", m.inset(RAW, 0.30), 5.80, 5.89)

# low rooftop plant units and vent pipes (seen only in the aerial game view)
m.box("PlantGrey", -8.6, -7.0, 0.9, 2.0, 5.89, 6.52)
m.box("PipeDark", -8.5, -7.1, 1.0, 1.5, 6.50, 6.56)
m.box("PlantGrey", -4.1, -2.7, 0.1, 1.1, 5.89, 6.42)
m.box("PipeDark", -4.0, -2.8, 0.2, 0.6, 6.40, 6.46)
m.prism("Steel", Model.ngon(10, 0.13, -10.6, 2.6), 5.89, 6.72)
m.prism("Steel", Model.ngon(10, 0.13, -0.4, 3.4), 5.89, 6.60)


# ------------------------------------------------------------------ wall helpers
def wbox(w_, mat, s0, s1, z0, z1, d0, d1):
    """Box in wall-local coordinates (for rails and feet projecting out from a wall)."""
    lo = [w_.p(s0, z0, d0), w_.p(s1, z0, d0), w_.p(s1, z0, d1), w_.p(s0, z0, d1)]
    hi = [w_.p(s0, z1, d0), w_.p(s1, z1, d0), w_.p(s1, z1, d1), w_.p(s0, z1, d1)]
    m.loft(mat, lo, hi)


def disc(w_, mat, sc, zc, r, d0, d1, n=20):
    pts = [(sc + r * math.cos(2 * math.pi * i / n), zc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    w_.poly(mat, pts, d0, d1)


def lintel_arch(w_, sc, wd, z1, mat="BrickArch"):
    a, b = sc - wd / 2 - 0.13, sc + wd / 2 + 0.13
    pts = [(a, z1 + 0.02), (b, z1 + 0.02), (b, z1 + 0.17), (sc + wd * 0.28, z1 + 0.24),
           (sc, z1 + 0.26), (sc - wd * 0.28, z1 + 0.24), (a, z1 + 0.17)]
    w_.poly(mat, pts, 0.0, 0.035)


def sash(w_, sc, wd, z0, z1, cols=2, rows=5, frame="White", glass="GlassLite", depth=0.085, t=0.075):
    """White-framed multi-pane window with a cream stone sill and shallow brick arch."""
    a, b = sc - wd / 2, sc + wd / 2
    w_.rect(glass, a + t, b - t, z0 + t, z1 - t, 0.0, 0.030)
    w_.rect(frame, a, a + t, z0, z1, 0.0, depth)
    w_.rect(frame, b - t, b, z0, z1, 0.0, depth)
    w_.rect(frame, a, b, z0, z0 + t, 0.0, depth)
    w_.rect(frame, a, b, z1 - t, z1, 0.0, depth)
    for i in range(1, cols):
        c = a + wd * i / cols
        w_.rect(frame, c - 0.028, c + 0.028, z0 + t, z1 - t, 0.0, depth - 0.010)
    for j in range(1, rows):
        c = z0 + (z1 - z0) * j / rows
        w_.rect(frame, a + t, b - t, c - 0.028, c + 0.028, 0.0, depth - 0.010)
    zmid = (z0 + z1) / 2
    w_.rect(frame, a + t, b - t, zmid - 0.045, zmid + 0.045, 0.0, depth + 0.018)
    w_.rect("Cream", a - 0.11, b + 0.11, z0 - 0.10, z0, 0.0, 0.135)
    lintel_arch(w_, sc, wd, z1)


def tall_window(w_, sc, wd=1.22, z0=0.60, z1=3.52):
    sash(w_, sc, wd, z0, z1, cols=2, rows=6)


def office_window(w_, sc, wd=1.30, z0=0.84, z1=2.52):
    """White-framed window with a glazed top-light row over a two-light sash."""
    a, b = sc - wd / 2, sc + wd / 2
    t = 0.070
    depth = 0.085
    zt = z1 - 0.30  # transom between the sash and the top light
    w_.rect("GlassLite", a + t, b - t, z0 + t, zt - 0.03, 0.0, 0.030)
    w_.rect("Glass", a + t, b - t, zt + 0.03, z1 - t, 0.0, 0.030)
    w_.rect("White", a, a + t, z0, z1, 0.0, depth)
    w_.rect("White", b - t, b, z0, z1, 0.0, depth)
    w_.rect("White", a, b, z0, z0 + t, 0.0, depth)
    w_.rect("White", a, b, z1 - t, z1, 0.0, depth)
    w_.rect("White", a, b, zt - 0.040, zt + 0.040, 0.0, depth + 0.035)
    w_.rect("White", a - 0.02, b + 0.02, zt + 0.02, zt + 0.09, 0.0, 0.150)
    c = (a + b) / 2
    w_.rect("White", c - 0.026, c + 0.026, z0 + t, zt - 0.04, 0.0, depth - 0.012)
    w_.rect("White", c - 0.026, c + 0.026, zt + 0.04, z1 - t, 0.0, depth - 0.012)
    zm = z0 + (zt - z0) * 0.55
    w_.rect("White", a + t, b - t, zm - 0.026, zm + 0.026, 0.0, depth - 0.012)
    w_.rect("Cream", a - 0.11, b + 0.11, z0 - 0.10, z0, 0.0, 0.135)
    lintel_arch(w_, sc, wd, z1)


def high_window(w_, sc, wd=1.55, z0=3.92, z1=4.66, cols=3, frame="White"):
    """Small high-level multi-pane window on the service elevations."""
    a, b = sc - wd / 2, sc + wd / 2
    t = 0.060
    w_.rect("GlassLite", a + t, b - t, z0 + t, z1 - t, 0.0, 0.028)
    w_.rect(frame, a, a + t, z0, z1, 0.0, 0.070)
    w_.rect(frame, b - t, b, z0, z1, 0.0, 0.070)
    w_.rect(frame, a, b, z0, z0 + t, 0.0, 0.070)
    w_.rect(frame, a, b, z1 - t, z1, 0.0, 0.070)
    for i in range(1, cols):
        c = a + wd * i / cols
        w_.rect(frame, c - 0.022, c + 0.022, z0 + t, z1 - t, 0.0, 0.060)
    w_.rect("Cream", a - 0.09, b + 0.09, z0 - 0.08, z0, 0.0, 0.110)
    w_.poly("BrickArch", [(a - 0.10, z1 + 0.02), (b + 0.10, z1 + 0.02), (b + 0.10, z1 + 0.11),
                          (sc, z1 + 0.16), (a - 0.10, z1 + 0.11)], 0.0, 0.030)


def louvre(w_, sc, zc, wd=0.36, ht=0.36, frame="Cream"):
    a, b = sc - wd / 2, sc + wd / 2
    z0, z1 = zc - ht / 2, zc + ht / 2
    t = 0.050
    w_.rect("Shadow", a, b, z0, z1, 0.0, 0.025)
    w_.rect(frame, a, a + t, z0, z1, 0.0, 0.055)
    w_.rect(frame, b - t, b, z0, z1, 0.0, 0.055)
    w_.rect(frame, a, b, z0, z0 + t, 0.0, 0.055)
    w_.rect(frame, a, b, z1 - t, z1, 0.0, 0.055)
    n = 4
    for k in range(n):
        z = z0 + t + (ht - 2 * t) * (k + 0.5) / n
        w_.rect("Steel", a + t, b - t, z - 0.012, z + 0.012, 0.0, 0.045)


def roller_door(w_, sc, wd=3.3, zh=3.02):
    a, b = sc - wd / 2, sc + wd / 2
    w_.rect("DoorDark", a, b, 0.0, zh, 0.0, 0.060)
    w_.rect("Concrete", a - 0.11, a, 0.0, zh + 0.17, 0.0, 0.115)
    w_.rect("Concrete", b, b + 0.11, 0.0, zh + 0.17, 0.0, 0.115)
    w_.rect("Concrete", a - 0.11, b + 0.11, zh, zh + 0.17, 0.0, 0.115)
    ns = 11
    for k in range(ns):
        z0 = 0.04 + (zh - 0.11) * k / ns
        z1 = 0.04 + (zh - 0.11) * (k + 1) / ns - 0.024
        w_.rect("Shutter", a + 0.03, b - 0.03, z0, z1, 0.055, 0.095)
    w_.rect("DoorDark", a + 0.03, b - 0.03, 0.0, 0.10, 0.090, 0.120)


def service_door(w_, sc, wd=0.95, zh=2.10, mat="DoorGrey", hood=True, sign=None):
    a, b = sc - wd / 2, sc + wd / 2
    w_.rect("Concrete", a - 0.12, b + 0.12, 0.0, 0.045, 0.0, 0.16)
    w_.rect("White", a - 0.07, a, 0.045, zh + 0.07, 0.0, 0.070)
    w_.rect("White", b, b + 0.07, 0.045, zh + 0.07, 0.0, 0.070)
    w_.rect("White", a - 0.07, b + 0.07, zh, zh + 0.09, 0.0, 0.070)
    w_.rect(mat, a, b, 0.045, zh, 0.0, 0.055)
    w_.rect("Shadow", a + 0.11, b - 0.11, 1.30, 1.72, 0.055, 0.063)
    w_.rect("Steel", b - 0.19, b - 0.13, 0.95, 1.18, 0.055, 0.090)
    if hood:
        w_.rect("Coping", a - 0.17, b + 0.17, zh + 0.16, zh + 0.23, 0.0, 0.30)
    if sign:
        w_.rect("SignBlue", a + wd * 0.18, b - wd * 0.18, 1.86, 2.02, 0.055, 0.066)


def blank_sign(w_, sc, z0, z1, wd, mat="SignWhite"):
    a, b = sc - wd / 2, sc + wd / 2
    w_.rect("DoorDark", a - 0.045, b + 0.045, z0 - 0.045, z1 + 0.045, 0.0, 0.045)
    w_.rect(mat, a, b, z0, z1, 0.045, 0.060)


def downpipe(w_, sc, z0=0.14, z1=BASE_H - 0.04, wd=0.085):
    w_.rect("PipeDark", sc - wd / 2, sc + wd / 2, z0, z1, 0.0, 0.085)
    for z in (0.9, 3.2, 5.2):
        w_.rect("PipeDark", sc - wd / 2 - 0.025, sc + wd / 2 + 0.025, z - 0.025, z + 0.025, 0.0, 0.102)


def pilaster(w_, sc, wd=0.56, d=0.15):
    w_.rect("Brick", sc - wd / 2, sc + wd / 2, 0.0, BASE_H, 0.0, d)
    w_.rect("Concrete", sc - wd / 2 - 0.02, sc + wd / 2 + 0.02, 0.0, 0.26, 0.0, d + 0.025)


# ------------------------------------------------------------------ east frontage (St Thomas Road)
# Tall end-bay windows, new red-brick soffit band, red door and three top-light windows.
ew.rect("Concrete", 0.0, FL, 0.0, 0.14, 0.0, 0.045)  # stone plinth

# south end bay (s = 0 .. 4.30)
tall_window(ew, 2.30)
louvre(ew, 1.02, 2.52)
louvre(ew, 1.02, 1.10)

# central bay under the projecting concrete band (s = 4.30 .. 13.05)
ew.rect("Concrete", 4.25, 13.15, 3.06, 3.38, 0.0, 0.260)
ew.rect("ConcreteDk", 4.32, 13.08, 3.02, 3.06, 0.0, 0.120)
ew.rect("ConcreteDk", 4.25, 13.15, 3.36, 3.40, 0.0, 0.275)
# shallow brick pier returns at the ends of the recessed-looking bay
ew.rect("Brick", 4.16, 4.42, 0.0, 3.06, 0.0, 0.095)
ew.rect("Brick", 12.96, 13.24, 0.0, 3.06, 0.0, 0.095)

# red door with cream surround, blank notice and steel push plate
ew.rect("Cream", 4.76, 5.82, 0.06, 2.22, 0.0, 0.055)
ew.rect("RedDark", 4.80, 5.78, 0.06, 2.14, 0.0, 0.070)
ew.rect("RedDoor", 4.84, 5.74, 0.08, 2.12, 0.0, 0.090)
ew.rect("RedDark", 5.26, 5.30, 0.16, 2.04, 0.090, 0.096)      # centre mullion of the door leaf
ew.rect("NoticePale", 5.08, 5.52, 1.34, 1.80, 0.090, 0.100)   # blank notice sheet
ew.rect("SignBlue", 5.14, 5.46, 1.88, 2.02, 0.090, 0.098)     # blank door plate
ew.rect("Steel", 4.92, 5.06, 1.02, 1.08, 0.090, 0.115)        # push plate
# air grille and blank blue Delivery Office roundel above the door
louvre(ew, 5.12, 2.53, wd=0.34, ht=0.30)
disc(ew, "SignWhite", 6.22, 2.48, 0.215, 0.0, 0.030)
disc(ew, "SignBlue", 6.22, 2.48, 0.190, 0.030, 0.047)
disc(ew, "SignWhite", 6.22, 2.48, 0.118, 0.047, 0.054)
disc(ew, "SignBlue", 6.22, 2.48, 0.098, 0.054, 0.060)
disc(ew, "SignWhite", 6.22, 2.48, 0.036, 0.060, 0.066)

# three white-framed windows with top lights
for sc in (7.32, 9.42, 11.52):
    office_window(ew, sc)

# steel access rails flanking the red door (disabled ramp)
for sc in (4.60, 5.98):
    wbox(ew, "Steel", sc - 0.028, sc + 0.028, 0.88, 0.95, 0.30, 1.72)
    wbox(ew, "Steel", sc - 0.028, sc + 0.028, 0.48, 0.54, 0.30, 1.72)
    wbox(ew, "Steel", sc - 0.028, sc + 0.028, 0.04, 0.90, 0.30, 0.36)
    wbox(ew, "Steel", sc - 0.028, sc + 0.028, 0.04, 0.90, 1.66, 1.72)
    wbox(ew, "Concrete", sc - 0.07, sc + 0.07, 0.0, 0.045, 0.30, 1.78)

# north end bay (s = 13.05 .. FL)
tall_window(ew, 15.15)
louvre(ew, 16.42, 2.55)
downpipe(ew, 17.17)
downpipe(ew, 0.22)

# ------------------------------------------------------------------ south elevation (yard side)
SW_LEN = sw.len
BAY = SW_LEN / 5.0
for k in range(1, 5):
    pilaster(sw, BAY * k)
for k in range(5):
    sc = BAY * (k + 0.5)
    high_window(sw, sc)
# roller shutter loading doors in bays 2 and 4
roller_door(sw, BAY * 1.5)
roller_door(sw, BAY * 3.5)
# personnel doors in bays 1 and 3
service_door(sw, BAY * 0.5, wd=0.95, sign=True)
service_door(sw, BAY * 2.5, wd=1.70, hood=True)
# blank notice boards in bay 5
blank_sign(sw, BAY * 4.5, 2.45, 3.55, 2.10, "SignWhite")
blank_sign(sw, BAY * 4.5, 1.10, 2.00, 1.45, "SignRed")
louvre(sw, BAY * 2.5 + 1.60, 1.80, wd=0.40, ht=0.40)
downpipe(sw, BAY + 0.52)
downpipe(sw, BAY * 4 - 0.52)

# ------------------------------------------------------------------ north elevation (High Street yard side)
for k in range(1, 5):
    pilaster(aw, BAY * k)
for k in range(5):
    sc = BAY * (k + 0.5)
    high_window(aw, sc)
roller_door(aw, BAY * 1.5)
roller_door(aw, BAY * 3.5)
service_door(aw, BAY * 2.5, wd=1.70, sign=True)
service_door(aw, BAY * 4.5, wd=0.95)
louvre(aw, BAY * 0.5 + 1.55, 3.30, wd=0.55, ht=0.55)
louvre(aw, BAY * 4.5, 2.75, wd=0.42, ht=0.42)
downpipe(aw, BAY + 0.52)
downpipe(aw, BAY * 4 - 0.52)

# ------------------------------------------------------------------ west elevation (Alfred Road yards)
WW_LEN = ww.len
for sc in (6.60, 12.00):
    pilaster(ww, sc, wd=0.50, d=0.12)
for sc in (3.40, 9.30, 14.70):
    high_window(ww, sc, wd=1.50)
roller_door(ww, 3.40, wd=3.00, zh=3.00)
service_door(ww, 8.10, wd=0.95, sign=False)
blank_sign(ww, 14.70, 2.25, 3.20, 1.90, "SignWhite")
blank_sign(ww, 16.30, 1.15, 2.00, 1.25, "SignRed")
louvre(ww, 10.60, 2.60, wd=0.42, ht=0.42)
downpipe(ww, 0.35)
downpipe(ww, WW_LEN - 0.35)

m.finish("RoyalMailDeliveryOffice", "RMD_", ANCHOR)
