"""Sainsbury's customer car park, 51 William Hunter Way, Brentwood (plot 386). Run inside Blender.

Frame: the same rotated site frame as build_sainsburys.py, metres in (s, t) with +s
running ENE along the long axis of the store and +t running NNW. Local (0, 0) is the
Sainsbury's plot centre; the model anchor is the centroid of plot 386, "Sainsbury's
Customer Parking" (OSM way 1107018762), placed by FRAME. Ground is z = 0, tarmac top
z = 0.07.

Reference: current Google satellite imagery (z20 tiles, accessed December 2026) used
as a modelling reference only, not redistributed; no photo credit is registered. It
shows a surface car park wrapping the east and south sides of the superstore:
  * east lot: bay row along the store's east wall, a back-to-back central block with a
    cross-hatched spine, an angled bay row along the north-east boundary, a painted
    turning circle, two bays along the north fence and a glass-roofed trolley shelter;
  * south lot: a hatched band along the store frontage, a long row of bays against the
    frontage, a back-to-back central block with hatched bands and a zebra crossing, an
    aisle each side, a bottom row of bays behind a kerb and railings, and a small
    trolley shelter on the central block;
  * south-east lobe: the same central block running down to a hatched bottom band, an
    aisle, a bay row beside a raised pavement and a long glazed walkway on the east
    edge, a second group of bays at the west (south lot's east end), the entrance
    turning head at the north-east, and a perimeter road along the bottom;
  * cars, glass-roofed trolley shelters with nested trolleys, lamp columns, bollards,
    blank orange and blue sign totems, steel railings, hedges, grass verges and trees.

All lettering and logos are omitted: sign totems and shelters are blank brand-coloured
panels. See sainsburyscarpark-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.622127, 0.303666)  # lat, lon of the plot 386 centre
FRAME = (-76.715, 15.473, math.cos(math.radians(30)), math.sin(math.radians(30)))

MATS = {  # linear base colour, roughness, metallic
    "Tarmac":     ((0.062, 0.065, 0.072), .95, 0),
    "TarmacDk":   ((0.040, 0.042, 0.047), .95, 0),
    "Paving":     ((0.300, 0.292, 0.275), .90, 0),
    "PavingLt":   ((0.390, 0.380, 0.360), .90, 0),
    "Kerb":       ((0.460, 0.450, 0.430), .88, 0),
    "KerbDk":     ((0.230, 0.225, 0.215), .90, 0),
    "Concrete":   ((0.360, 0.352, 0.335), .90, 0),
    "Paint":      ((0.800, 0.800, 0.770), .62, 0),
    "PaintY":     ((0.780, 0.560, 0.070), .62, 0),
    "Grass":      ((0.095, 0.215, 0.055), .95, 0),
    "GrassDry":   ((0.170, 0.260, 0.075), .95, 0),
    "Hedge":      ((0.032, 0.105, 0.030), .95, 0),
    "Leaf":       ((0.060, 0.160, 0.045), .95, 0),
    "LeafLt":     ((0.120, 0.230, 0.060), .95, 0),
    "LeafDk":     ((0.030, 0.090, 0.032), .95, 0),
    "Trunk":      ((0.110, 0.075, 0.048), .90, 0),
    "Soil":       ((0.070, 0.052, 0.040), .95, 0),
    "Steel":      ((0.500, 0.520, 0.540), .38, 0.60),
    "SteelDk":    ((0.115, 0.125, 0.135), .50, 0.40),
    "Chrome":     ((0.620, 0.640, 0.660), .25, 0.80),
    "RoofWhite":  ((0.640, 0.660, 0.660), .50, 0.15),
    "Glass":      ((0.045, 0.065, 0.085), .18, 0.05),
    "GlassLt":    ((0.320, 0.400, 0.440), .18, 0.10),
    "GlassBlue":  ((0.180, 0.290, 0.390), .18, 0.10),
    "GlassGreen": ((0.230, 0.360, 0.330), .18, 0.08),
    "Frame":      ((0.140, 0.150, 0.160), .50, 0.30),
    "Orange":     ((0.760, 0.200, 0.030), .55, 0),
    "OrangeLt":   ((0.860, 0.420, 0.080), .55, 0),
    "Blue":       ((0.025, 0.105, 0.380), .50, 0.05),
    "BlueLt":     ((0.080, 0.220, 0.560), .45, 0.05),
    "White":      ((0.800, 0.790, 0.760), .55, 0),
    "Black":      ((0.025, 0.025, 0.028), .60, 0),
    "Rubber":     ((0.018, 0.018, 0.020), .88, 0),
    "LampHead":   ((0.900, 0.900, 0.860), .40, 0),
    "TrolleyBlue": ((0.060, 0.170, 0.430), .45, 0.15),
    "TrolleyDk":  ((0.060, 0.065, 0.070), .50, 0.30),
    "TrolleyRed": ((0.480, 0.060, 0.045), .50, 0.15),
    "CarGlass":   ((0.030, 0.042, 0.055), .10, 0.10),
    "Headlight":  ((0.820, 0.820, 0.760), .30, 0.10),
    "TailLight":  ((0.500, 0.025, 0.020), .35, 0),
    "CarRed":     ((0.520, 0.045, 0.030), .32, 0.25),
    "CarSilver":  ((0.430, 0.450, 0.470), .30, 0.55),
    "CarWhite":   ((0.680, 0.690, 0.680), .32, 0.15),
    "CarBlue":    ((0.035, 0.100, 0.330), .32, 0.30),
    "CarBlack":   ((0.028, 0.030, 0.034), .30, 0.35),
    "CarGrey":    ((0.170, 0.180, 0.195), .34, 0.40),
    "CarGreen":   ((0.050, 0.160, 0.120), .34, 0.30),
    "CarCream":   ((0.560, 0.500, 0.360), .34, 0.20),
    "CarTaxi":    ((0.050, 0.055, 0.060), .30, 0.30),
}

m = Model(MATS)

# ------------------------------------------------------------------ paint tiers
PA1 = (0.071, 0.080)   # tarmac lines and first hatch layer
PA2 = (0.0805, 0.089)  # second hatch layer / zebra / arrows
PA3 = (0.0895, 0.098)  # top accents


def box(mat, s0, s1, t0, t1, z0, z1):
    return m.box(mat, s0, s1, t0, t1, z0, z1)


def rnd(i, k=1):
    return ((i * 37 + k * 101 + i * k * 17) * 1103515245 + 12345) >> 9 & 0xFFFF


def ngon(cs, ct, r, n=8, phase=0.0, ry=None):
    ry = r if ry is None else ry
    return [(cs + r * math.cos(phase + 2 * math.pi * i / n), ct + ry * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


def strip(mat, a, b, w, z0, z1, ext=0.0):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy * w / 2, ux * w / 2
    a = (ax - ux * ext, ay - uy * ext)
    b = (bx + ux * ext, by + uy * ext)
    m.prism(mat, [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], z0, z1)


def pline(a, b, w=0.10, tier=PA1, mat="Paint", ext=0.0):
    strip(mat, a, b, w, tier[0], tier[1], ext)


def obox(mat, cs, ct, L, W, ang, z0, z1):
    c, s_ = math.cos(ang), math.sin(ang)

    def q(u, v):
        return (cs + u * c - v * s_, ct + u * s_ + v * c)
    m.prism(mat, [q(-L / 2, -W / 2), q(L / 2, -W / 2), q(L / 2, W / 2), q(-L / 2, W / 2)], z0, z1)


def hatch(poly, ang, spacing, width, tier=PA2, mat="Paint"):
    """Parallel paint stripes at angle ang clipped to the polygon."""
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    cs = [p[0] * dx + p[1] * dy for p in poly]
    po = [p[0] * px + p[1] * py for p in poly]
    o0, o1 = min(po), max(po)
    k0 = math.floor(o0 / spacing)
    o = k0 * spacing + spacing * 0.5
    n = len(poly)
    z0, z1 = tier
    while o < o1:
        us = []
        for i in range(n):
            j = (i + 1) % n
            a0, a1 = po[i], po[j]
            if (a0 <= o < a1) or (a1 <= o < a0):
                f = (o - a0) / (a1 - a0)
                us.append(cs[i] + f * (cs[j] - cs[i]))
        us.sort()
        for i in range(0, len(us) - 1, 2):
            u0, u1 = us[i], us[i + 1]
            if u1 - u0 < 0.06:
                continue
            pts = []
            for u in (u0, u1):
                for oo in (o - width / 2, o + width / 2):
                    pts.append((u * dx + oo * px, u * dy + oo * py))
            m.prism(mat, [pts[0], pts[1], pts[3], pts[2]], z0, z1)
        o += spacing


def cross(poly, spacing=0.95, width=0.13, ang=0.0):
    hatch(poly, ang + math.pi / 4, spacing, width, PA1)
    hatch(poly, ang - math.pi / 4, spacing, width, PA2)


def rect(s0, s1, t0, t1):
    return [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]


def zebra_s(s0, s1, t0, t1, bar=0.48, gap=0.52):
    """Stripes long along t, repeated along s (crossing an east-west road)."""
    s = s0
    while s + bar <= s1 + 1e-6:
        box("Paint", s, s + bar, t0, t1, PA2[0], PA2[1])
        s += bar + gap


def zebra_t(s0, s1, t0, t1, bar=0.46, gap=0.48):
    """Stripes long along s, repeated along t (crossing a north-south route)."""
    t = t0
    while t + bar <= t1 + 1e-6:
        box("Paint", s0, s1, t, t + bar, PA2[0], PA2[1])
        t += bar + gap


def arrow(cs, ct, ang, tier=PA2, L=2.9, w=0.17, hw=0.66, hl=1.25, mat="Paint"):
    c, s_ = math.cos(ang), math.sin(ang)
    z0, z1 = tier

    def q(u, v):
        return (cs + u * c - v * s_, ct + u * s_ + v * c)
    m.prism(mat, [q(-L / 2, -w / 2), q(L / 2 - hl, -w / 2), q(L / 2 - hl, w / 2), q(-L / 2, w / 2)], z0, z1)
    m.prism(mat, [q(L / 2 - hl, -hw / 2), q(L / 2, 0.0), q(L / 2 - hl, hw / 2)], z0, z1)


def dashed_circle(cs, ct, r, n_dash, frac, w=0.12, tier=PA2, mat="Paint"):
    z0, z1 = tier
    for i in range(n_dash):
        a0 = 2 * math.pi * i / n_dash
        a1 = a0 + 2 * math.pi * frac / n_dash
        prev = (cs + r * math.cos(a0), ct + r * math.sin(a0))
        for kk in range(1, 4):
            a = a0 + (a1 - a0) * kk / 3
            cur = (cs + r * math.cos(a), ct + r * math.sin(a))
            strip(mat, prev, cur, w, z0, z1, ext=w * 0.12)
            prev = cur


def dashed_line(a, b, dash=1.6, gap=1.6, w=0.10, tier=PA1, mat="Paint"):
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    d = 0.0
    while d < L:
        e = min(d + dash, L)
        strip(mat, (ax + ux * d, ay + uy * d), (ax + ux * e, ay + uy * e), w, tier[0], tier[1])
        d += dash + gap


# ====================================================================== GROUND
LOT = [(52.8, 10.3), (53.8, -47.7), (28.8, -47.7), (21.2, -47.7), (16.8, -48.1), (14.6, -48.1),
       (-1.7, -48.0), (-1.7, -52.8), (-2.0, -78.8), (12.0, -78.9), (25.1, -79.6), (28.7, -78.9),
       (38.4, -79.0), (47.2, -78.8), (47.1, -94.0), (53.9, -101.4), (92.8, -100.5), (97.9, -92.9),
       (94.9, -93.1), (94.7, -64.7), (94.3, -52.6), (94.1, -47.6), (93.0, -45.5), (92.9, -44.7),
       (79.4, 19.5), (53.9, 19.3)]

m.prism("Tarmac", LOT, 0.0, 0.07)

# footway strip under the long east walkway canopy (follows the physical lot edge)
B_TOP = (79.4, 19.5)
B_BOT = (92.9, -44.7)
BX, BY = B_BOT[0] - B_TOP[0], B_BOT[1] - B_TOP[1]
BL = math.hypot(BX, BY)
BU = (BX / BL, BY / BL)          # unit along boundary, top to bottom
BN = (-BU[1], BU[0])             # unit perpendicular, to the east


def on_b(d, off=0.0):
    return (B_TOP[0] + BU[0] * d + BN[0] * off, B_TOP[1] + BU[1] * d + BN[1] * off)


# raised walkway pavement along the east bay row + glazed canopy footway beyond
box("Kerb", 90.05, 90.25, -96.0, -45.0, 0.07, 0.20)
box("Paving", 90.2, 94.0, -45.0, -96.0, 0.07, 0.165)
box("PavingLt", 94.0, 101.3, -45.0, -96.0, 0.07, 0.115)
box("KerbDk", 94.0, 95.55, -46.0, -95.5, 0.10, 0.46)             # planter kerb under the hedge
box("Kerb", 90.05, 90.25, -45.0, 2.0, 0.07, 0.20)                 # kerb continuing along the bay row
# low retaining edge at the north end of the raised walkway
box("Concrete", 90.1, 101.3, -44.9, -44.55, 0.07, 0.34)

# planter hedge strip between walkway and canopy
box("Hedge", 94.2, 95.38, -46.3, -95.2, 0.46, 1.62)
box("LeafLt", 94.35, 95.25, -47.0, -94.5, 1.62, 1.68)
for i, tt in enumerate([-49.4, -53.8, -58.2, -62.6, -67.0, -71.4, -75.8, -80.2, -84.6, -89.0, -93.2]):
    r = 0.95 + 0.12 * (i % 3)
    cs = 94.8 + 0.12 * ((i * 5) % 3 - 1)
    zb = 1.55 if i % 2 == 0 else 1.30
    ring0 = ngon(cs, tt, r * 0.62, 7, phase=0.4 * i)
    ring1 = ngon(cs, tt, r, 7, phase=0.4 * i)
    ring2 = ngon(cs, tt, r * 0.66, 7, phase=0.4 * i)
    m.loft("Leaf" if i % 3 else "LeafDk", [(p[0], p[1], zb) for p in ring0], [(p[0], p[1], zb + r * 0.55) for p in ring1])
    m.loft("Leaf", [(p[0], p[1], zb + r * 0.55) for p in ring1], [(p[0], p[1], zb + r * 1.12) for p in ring2])
    m.cone("LeafLt" if i % 2 else "Leaf", [(p[0], p[1], zb + r * 1.12) for p in ring2], (cs, tt, zb + r * 1.42))

# NE grass verge beyond the boundary railing
m.prism("Grass", [B_TOP, on_b(0, 5.0) + (2.5, 0.0), on_b(BL, 5.4), on_b(BL, 0.9)], 0.0, 0.16)
# north grass strip behind the north fence
m.prism("Grass", [(53.9, 19.5), (84.0, 19.5), (86.0, 23.5), (53.9, 23.5)], 0.0, 0.16)
m.prism("GrassDry", [(57.0, 20.2), (75.0, 20.2), (76.5, 22.4), (56.0, 22.4)], 0.16, 0.175)

# south-east grass embankment with hedges below the bottom hatch band
m.prism("Grass", [(49.2, -96.2), (94.6, -96.2), (94.0, -97.6), (92.9, -100.3), (53.8, -101.0)], 0.0, 0.24)
m.prism("GrassDry", [(62.0, -98.4), (74.0, -98.7), (73.4, -99.9), (62.0, -99.6)], 0.24, 0.26)

# kerb and low railing along the south edge of the south lot
box("Kerb", -2.0, 47.2, -79.05, -78.7, 0.07, 0.17)
box("Soil", -2.0, 47.2, -80.0, -79.05, 0.07, 0.15)
box("Hedge", -2.0, 47.2, -80.25, -79.2, 0.15, 1.05)
box("Hedge", -2.0, 12.0, -79.4, -79.1, 1.05, 1.55)
box("LeafLt", -1.6, 46.8, -80.1, -79.35, 1.05, 1.11)
# west edge hedge along the flank of the south lot
box("KerbDk", -2.05, -1.55, -78.9, -53.0, 0.07, 0.19)
box("Hedge", -2.15, -1.45, -78.8, -53.2, 0.19, 1.35)
box("LeafLt", -1.9, -1.5, -78.4, -53.6, 1.35, 1.41)


# ====================================================================== GREEN
def blob(mat, cs, ct, r, z0, n=7, phase=0.0, tip=0.38):
    r0 = ngon(cs, ct, r * 0.60, n, phase=phase)
    r1 = ngon(cs, ct, r, n, phase=phase + 0.28)
    r2 = ngon(cs, ct, r * 0.62, n, phase=phase + 0.56)
    zm = z0 + r * 0.55
    zt = zm + r * 0.50
    m.loft(mat, [(p[0], p[1], z0) for p in r0], [(p[0], p[1], zm) for p in r1])
    m.loft(mat, [(p[0], p[1], zm) for p in r1], [(p[0], p[1], zt) for p in r2])
    m.cone(mat, [(p[0], p[1], zt) for p in r2], (cs + r * 0.12, ct - r * 0.08, zt + r * tip * 1.35))


def make_tree(s, t, h=6.2, r=2.0, seed=0, tone=0):
    p0 = [(s + 0.20 * math.cos(2 * math.pi * i / 6 + seed), t + 0.20 * math.sin(2 * math.pi * i / 6 + seed), 0.08) for i in range(6)]
    p1 = [(s + 0.05 + 0.12 * math.cos(2 * math.pi * i / 6 + seed), t - 0.04 + 0.12 * math.sin(2 * math.pi * i / 6 + seed), h * 0.46) for i in range(6)]
    m.loft("Trunk", p0, p1)
    leaves = ("Leaf", "LeafLt", "LeafDk")
    a = leaves[tone % 3]
    b = leaves[(tone + 1) % 3]
    blob(a, s + 0.1, t, r, h * 0.40, n=7, phase=seed * 0.7)
    blob(b, s - 0.35, t + 0.35, r * 0.78, h * 0.58, n=7, phase=seed * 0.7 + 0.5)
    blob(a, s + 0.55, t - 0.25, r * 0.62, h * 0.70, n=6, phase=seed * 0.7 + 1.1)


def bush(s, t, r=0.8, z=0.07, mat="Leaf"):
    blob(mat, s, t, r, z, n=6, phase=s * 0.31, tip=0.25)


def railing(a, b, h=1.12, every=2.4, mat="SteelDk"):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    if L < 0.1:
        return
    ux, uy = dx / L, dy / L
    n = max(1, int(round(L / every)))
    for i in range(n + 1):
        d = L * i / n
        x, y = a[0] + ux * d, a[1] + uy * d
        box(mat, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.07, h)
    for z in (h - 0.075, h * 0.52):
        strip(mat, a, b, 0.055, z, z + 0.055)


# ====================================================================== PAINT: EAST LOT
# bay row along the store's east wall (bays point +s, mouths at s = 56.2)
for k in range(22):
    tt = 9.1 - 2.4 * k
    pline((56.2, tt), (61.0, tt), 0.10, PA1)
pline((61.0, 9.1), (61.0, -41.3), 0.10, PA1)
cross([(54.35, -42.0), (55.95, -42.0), (55.95, 14.0), (54.35, 14.0)], spacing=1.25, width=0.13)
cross([(55.3, 11.8), (57.9, 11.8), (57.9, 19.1), (55.3, 19.1)], spacing=1.0, width=0.125)
# north row along the fence (bays point -t, mouths at t = 13.6)
for s in (64.0, 66.5, 69.0, 71.5, 74.0, 76.5):
    pline((s, 13.6), (s, 19.35), 0.10, PA1)
pline((64.0, 13.6), (76.5, 13.6), 0.10, PA1)
cross([(74.8, 17.9), (79.15, 19.0), (79.25, 19.42), (74.9, 19.42)], spacing=0.85, width=0.12)

# central back-to-back block (bays point +s in the west half, -s in the east half)
CB0, CB1, CBT, CBT_B = 67.9, 77.75, -4.35, -42.75
for k in range(17):
    tt = CBT - 2.4 * k
    pline((CB0, tt), (CB1, tt), 0.10, PA1)
pline((72.85, CBT), (72.85, CBT_B - 0.1), 0.10, PA1)
pline((CB0, CBT), (CB0, CBT_B), 0.075, PA1)
pline((CB1, CBT), (CB1, CBT_B), 0.075, PA1)
# cross-hatched spine widening down-right, and the kite/arrowhead at its top
cross([(77.75, CBT), (78.95, CBT), (80.55, -42.8), (79.25, -42.8)], spacing=0.92, width=0.13)
cross([(70.1, 1.6), (72.9, -1.0), (70.1, -3.6), (67.6, -1.0)], spacing=0.92, width=0.13)
# painted turning circle between the aisles
dashed_circle(69.3, 8.0, 6.0, 26, 0.55, 0.13, PA2)
dashed_circle(69.3, 8.0, 3.0, 14, 0.55, 0.13, PA2)
arrow(73.5, -1.35, -math.pi / 2)
arrow(75.9, -1.35, math.pi / 2)

# angled boundary row (bays point +s at about +17 degrees, heads on the boundary line B)
D_VEC = (0.9565, 0.2917)
D_ANG = math.atan2(D_VEC[1], D_VEC[0])
FOOT0 = (B_TOP[0] - 4.8 * D_VEC[0], B_TOP[1] - 4.8 * D_VEC[1])


def b_head(k):
    d = k * 2.4
    return (B_TOP[0] + BU[0] * d, B_TOP[1] + BU[1] * d)


for k in range(3, 27):
    hx, hy = b_head(k)
    fx, fy = hx - 4.8 * D_VEC[0], hy - 4.8 * D_VEC[1]
    if fy < -43.2:
        continue
    pline((fx, fy), (hx, hy), 0.095, PA1, ext=0.0)
# aisle lane arrows between the block and the angled row
arrow(80.55, -14.0, math.pi / 2)
arrow(81.35, -26.5, -math.pi / 2)

# east-west internal road band: hatch - zebra - hatch - zebra - hatch
ROAD_T0, ROAD_T1 = -45.25, -43.85
cross([(54.6, ROAD_T0), (61.3, ROAD_T0), (61.3, ROAD_T1), (54.6, ROAD_T1)], spacing=0.86, width=0.115)
zebra_s(61.8, 67.5, -45.3, -43.8, 0.5, 0.5)
cross([(67.7, ROAD_T0), (79.6, ROAD_T0), (79.6, ROAD_T1), (67.7, ROAD_T1)], spacing=0.86, width=0.115)
zebra_s(80.7, 85.25, -45.3, -43.8, 0.5, 0.5)
cross([(85.5, ROAD_T0), (92.1, ROAD_T0), (92.6, ROAD_T1), (85.5, ROAD_T1)], spacing=0.86, width=0.115)


# ====================================================================== PAINT: SOUTH LOT
# hatched band along the store frontage (open at the zebra crossing)
cross([(-1.7, -46.55), (26.0, -46.55), (26.0, -45.35), (-1.7, -45.35)], spacing=1.05, width=0.12)
cross([(29.2, -46.55), (53.8, -46.55), (53.8, -45.35), (29.2, -45.35)], spacing=1.05, width=0.12)
# row A against the store frontage (bays point -t)
for k in range(25):
    ss = -1.6 + 2.3 * k
    if 25.9 < ss < 29.3:
        continue
    pline((ss, -46.65), (ss, -51.4), 0.10, PA1)
pline((-1.6, -46.65), (25.95, -46.65), 0.10, PA1)
pline((29.25, -46.65), (53.6, -46.65), 0.10, PA1)
pline((-1.6, -51.4), (25.95, -51.4), 0.10, PA1)
pline((29.25, -51.4), (53.6, -51.4), 0.10, PA1)
# zebra from the store-side band, across row A and aisle 1, to the central block
zebra_t(26.15, 29.05, -56.3, -46.72, 0.42, 0.42)
# central block: top/bottom hatch bands, end caps and walk-through band
cross([(-3.4, -57.5), (26.0, -57.5), (26.0, -56.4), (-3.4, -56.4)], spacing=1.02, width=0.12)
cross([(29.2, -57.5), (58.6, -57.5), (58.6, -56.4), (29.2, -56.4)], spacing=1.02, width=0.12)
cross([(-3.4, -68.1), (26.0, -68.1), (26.0, -66.9), (-3.4, -66.9)], spacing=1.02, width=0.12)
cross([(29.2, -68.1), (58.6, -68.1), (58.6, -66.9), (29.2, -66.9)], spacing=1.02, width=0.12)
cross([(-3.4, -66.9), (-1.9, -66.9), (-1.9, -57.5), (-3.4, -57.5)], spacing=1.02, width=0.12)
cross([(58.6, -66.9), (60.25, -66.9), (60.25, -57.5), (58.6, -57.5)], spacing=1.02, width=0.12)
cross([(26.0, -68.1), (29.2, -68.1), (29.2, -56.3), (26.0, -56.3)], spacing=0.86, width=0.12)
# dividers and centre line of the two bay rows in the block
for k in range(13):
    ss = -1.9 + 2.325 * k
    pline((ss, -57.5), (ss, -62.15), 0.10, PA1)
for k in range(13):
    ss = 29.2 + 2.45 * k
    pline((ss, -57.5), (ss, -62.15), 0.10, PA1)
    pline((ss, -62.35), (ss, -66.9), 0.10, PA1)
for k in range(13):
    ss = -1.9 + 2.325 * k
    pline((ss, -62.35), (ss, -66.9), 0.10, PA1)
pline((-1.9, -57.5), (26.0, -57.5), 0.09, PA1)
pline((29.2, -57.5), (58.6, -57.5), 0.09, PA1)
pline((-1.9, -62.2), (26.0, -62.2), 0.13, PA1)
pline((29.2, -62.2), (58.6, -62.2), 0.13, PA1)
pline((-1.9, -62.4), (26.0, -62.4), 0.13, PA1)
pline((29.2, -62.4), (58.6, -62.4), 0.13, PA1)
pline((-1.9, -66.9), (26.0, -66.9), 0.09, PA1)
pline((29.2, -66.9), (58.6, -66.9), 0.09, PA1)
# aisle 1 arrows
arrow(1.5, -53.9, 0.0)
arrow(39.3, -53.7, 0.0)
# south row of bays along the bottom edge (bays point +t, mouths at t = -73.0)
for k in range(24):
    ss = -2.2 + 2.42 * k
    pline((ss, -73.0), (ss, -78.05), 0.10, PA1)
pline((-2.2, -73.0), (53.5, -73.0), 0.10, PA1)
pline((-2.2, -78.05), (53.5, -78.05), 0.10, PA1)
# aisle 2 arrows
arrow(10.0, -70.8, math.pi)
arrow(37.5, -70.8, math.pi)


# ====================================================================== PAINT: SOUTH-EAST LOBE
# block rows continue south from the long trolley shelter (bays point +/-s)
SB0, SB1, SBK = 67.4, 77.3, 72.35
for k in range(20):
    tt = -48.3 - 2.4 * k
    pline((SB0, tt), (SB1, tt), 0.10, PA1)
pline((SBK, -48.3), (SBK, -93.9), 0.10, PA1)
pline((SB0, -48.3), (SB0, -93.9), 0.075, PA1)
pline((SB1, -48.3), (SB1, -93.9), 0.075, PA1)
# spine along the east side of the block, resuming south of the road
cross([(77.4, -45.35), (79.25, -45.35), (79.25, -93.9), (77.4, -93.9)], spacing=0.92, width=0.13)
# east bay column beside the raised walkway (bays point -s, mouths at s = 85.15)
for k in range(20):
    tt = -48.3 - 2.4 * k
    pline((85.15, tt), (90.0, tt), 0.10, PA1)
pline((85.15, -48.3), (85.15, -93.9), 0.10, PA1)
# bottom hatch band closing the rows
cross([(77.5, -93.9), (90.15, -93.9), (90.15, -95.9), (88.8, -96.2), (77.5, -96.2)], spacing=0.94, width=0.13)
pline((67.4, -93.9), (77.5, -93.9), 0.10, PA1)
# aisle 2 lane markings and arrows
dashed_line((82.0, -50.0), (82.0, -93.6), 2.4, 2.2, 0.10, PA1)
arrow(80.5, -71.5, math.pi / 2)
arrow(83.6, -71.5, -math.pi / 2)
# aisle 1 lane markings and arrows (south-east part)
dashed_line((64.2, -55.5), (64.2, -93.5), 2.4, 2.2, 0.10, PA1)
arrow(62.7, -71.0, math.pi / 2)
arrow(65.7, -71.0, -math.pi / 2)

# west group of the lobe (south lot's east end): two double rows of bays pointing +/-t
WG_S = (47.5, 49.9, 52.3, 54.7, 57.1, 59.5)
for t0, t1 in ((-71.4, -81.0), (-81.0, -90.6)):
    for ss in WG_S:
        pline((ss, t0), (ss, t1), 0.10, PA1)
for tt in (-71.4, -76.2, -81.0, -85.8, -90.6):
    pline((47.5, tt), (59.5, tt), 0.10, PA1)
# top hatch band, east hatch band and mid hatch band of the west group
cross([(47.4, -71.4), (59.5, -71.4), (59.5, -70.2), (47.4, -70.2)], spacing=0.95, width=0.12)
cross([(59.5, -90.6), (60.9, -90.6), (60.9, -70.2), (59.5, -70.2)], spacing=0.95, width=0.12)
cross([(47.4, -91.9), (60.9, -91.9), (60.9, -90.6), (47.4, -90.6)], spacing=0.95, width=0.12)
# lower single row pointing +t
for ss in WG_S:
    pline((ss, -91.9), (ss, -96.3), 0.10, PA1)
pline((47.5, -91.9), (59.5, -91.9), 0.10, PA1)
pline((47.5, -96.3), (59.5, -96.3), 0.10, PA1)


# ====================================================================== BUILD HELPERS
def cyl(mat, cs, ct, r0, r1, z0, z1, n=8, phase=0.0):
    m.loft(mat, [(p[0], p[1], z0) for p in ngon(cs, ct, r0, n, phase)], [(p[0], p[1], z1) for p in ngon(cs, ct, r1, n, phase)])


def barrel_roof(cs, ct, ang, L, W, eave, rise, panel_mats, rib_mat="Steel", n_ribs=4, seg=6, ht=0.06, rib_w=0.07, gutter=True):
    cu, su = math.cos(ang), math.sin(ang)

    def q(u, v):
        return (cs + u * cu - v * su, ct + u * su + v * cu)

    def arc(i, dr=0.0):
        th = math.pi * i / seg
        r_v = (W / 2 + dr)
        return (-r_v * math.cos(th), eave + (rise + dr) * math.sin(th))

    for i in range(seg):
        v0, z0 = arc(i)
        v1, z1 = arc(i + 1)
        a0, a1 = q(-L / 2, v0), q(L / 2, v0)
        b0, b1 = q(-L / 2, v1), q(L / 2, v1)
        m.solid(panel_mats[i % len(panel_mats)],
                [(a0[0], a0[1], z0), (a1[0], a1[1], z0), (b1[0], b1[1], z1), (b0[0], b0[1], z1),
                 (a0[0], a0[1], z0 - ht), (a1[0], a1[1], z0 - ht), (b1[0], b1[1], z1 - ht), (b0[0], b0[1], z1 - ht)],
                [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    for k in range(n_ribs):
        u = -L / 2 + 0.06 + (L - 0.12) * k / (n_ribs - 1) if n_ribs > 1 else 0.0
        for i in range(seg):
            v0, z0 = arc(i, 0.055)
            v1, z1 = arc(i + 1, 0.055)
            w0, y0 = arc(i, -0.015)
            w1, y1 = arc(i + 1, -0.015)
            p = [q(u - rib_w / 2, v0) + (z0,), q(u - rib_w / 2, v1) + (z1,), q(u - rib_w / 2, w1) + (y1,), q(u - rib_w / 2, w0) + (y0,)]
            r = [q(u + rib_w / 2, v0) + (z0,), q(u + rib_w / 2, v1) + (z1,), q(u + rib_w / 2, w1) + (y1,), q(u + rib_w / 2, w0) + (y0,)]
            m.loft(rib_mat, p, r)
    if gutter:
        for v in (-W / 2 - 0.03, W / 2 + 0.03):
            strip(rib_mat, q(-L / 2 - 0.05, v), q(L / 2 + 0.05, v), 0.10, eave - 0.10, eave + 0.04)


def trolley_row(cs, ct, ang, u_list, v_list, mat, per_nest=3):
    cu, su = math.cos(ang), math.sin(ang)

    def q(u, v):
        return (cs + u * cu - v * su, ct + u * su + v * cu)
    for u0 in u_list:
        for v0 in v_list:
            for j in range(per_nest):
                uu = u0 + j * 0.27
                c = q(uu, v0)
                obox(mat, c[0], c[1], 0.92, 0.56, ang, 0.58, 1.01)
                obox("TrolleyDk", c[0], c[1], 0.88, 0.52, ang, 0.24, 0.31)
                h = q(uu - 0.50, v0)
                obox("Steel", h[0], h[1], 0.07, 0.60, ang, 0.96, 1.05)
                obox("TrolleyDk", h[0], h[1], 0.07, 0.54, ang, 0.28, 0.98)


def trolley_shelter(cs, ct, ang, L, W, eave=2.15, rise=0.72, rows=2, mat="TrolleyBlue", nests=4,
                    panels=("GlassLt", "GlassLt", "RoofWhite", "GlassLt", "GlassBlue", "GlassLt"), n_ribs=None):
    cu, su = math.cos(ang), math.sin(ang)

    def q(u, v):
        return (cs + u * cu - v * su, ct + u * su + v * cu)
    if n_ribs is None:
        n_ribs = max(2, int(round(L / 1.35)) + 1)
    nst = max(2, int(round(L / 2.6)) + 1)
    for k in range(nst):
        u = -L / 2 + 0.10 + (L - 0.20) * k / (nst - 1)
        for v in (-W / 2 + 0.10, W / 2 - 0.10):
            p = q(u, v)
            box("Steel", p[0] - 0.045, p[0] + 0.045, p[1] - 0.045, p[1] + 0.045, 0.09, eave)
    barrel_roof(cs, ct, ang, L, W, eave, rise, panels, "Steel", n_ribs=n_ribs, seg=6)
    if rows > 0:
        step = (L - 1.5) / max(1, nests - 1) if nests > 1 else 0.0
        us = [-L / 2 + 0.75 + step * i for i in range(nests)]
        vs = [(r - (rows - 1) / 2) * 0.86 for r in range(rows)]
        trolley_row(cs, ct, ang, us, vs, mat)


def car(cs, ct, ang_deg, col, suv=False):
    ang = math.radians(ang_deg)
    c, s_ = math.cos(ang), math.sin(ang)

    def q(u, v):
        return (cs + u * c - v * s_, ct + u * s_ + v * c)
    wb = (1.38, -1.38)
    for uu in wb:
        for vv in (-0.80, 0.80):
            p = q(uu, vv)
            obox("Rubber", p[0], p[1], 0.68, 0.22, ang, 0.06, 0.66)
    hw = 0.86 if not suv else 0.90
    m.prism(col, [q(-2.10, -hw), q(1.86, -hw), q(2.15, -hw + 0.16), q(2.15, hw - 0.16), q(1.86, hw), q(-2.10, hw)], 0.26, 0.86)
    zt = 1.62 if suv else 1.42
    b0 = [q(-1.52, -hw + 0.07), q(0.95, -hw + 0.07), q(0.95, hw - 0.07), q(-1.52, hw - 0.07)]
    b1 = [q(-1.24, -hw + 0.19), q(0.42, -hw + 0.19), q(0.42, hw - 0.19), q(-1.24, hw - 0.19)]
    m.loft("CarGlass", [(p[0], p[1], 0.86) for p in b0], [(p[0], p[1], zt) for p in b1])
    roof = [q(-1.26, -hw + 0.17), q(0.44, -hw + 0.17), q(0.44, hw - 0.17), q(-1.26, hw - 0.17)]
    m.prism(col, roof, zt - 0.02, zt + 0.055)
    for vv in (-hw + 0.44, hw - 0.44):
        p = q(2.145, vv)
        obox("Headlight", p[0], p[1], 0.06, 0.34, ang, 0.62, 0.77)
        p = q(-2.095, vv)
        obox("TailLight", p[0], p[1], 0.06, 0.30, ang, 0.66, 0.80)
    # mirrors
    for vv in (-hw - 0.05, hw + 0.05):
        p = q(0.78, vv)
        obox(col, p[0], p[1], 0.16, 0.12, ang, 0.92, 1.04)


def lamp(cs, ct, ang_deg, h=7.6, arm=1.5):
    ang = math.radians(ang_deg)
    c, s_ = math.cos(ang), math.sin(ang)
    cyl("Concrete", cs, ct, 0.22, 0.19, 0.07, 0.30, 8)
    cyl("Steel", cs, ct, 0.115, 0.065, 0.30, h, 8)
    ex, ey = cs + arm * c, ct + arm * s_
    strip("Steel", (cs, ct), (ex, ey), 0.075, h - 0.10, h - 0.02)
    obox("SteelDk", ex, ey, 0.66, 0.27, ang, h - 0.24, h - 0.11)
    obox("LampHead", ex, ey, 0.50, 0.21, ang, h - 0.265, h - 0.24)


def bollard(cs, ct):
    cyl("SteelDk", cs, ct, 0.085, 0.085, 0.07, 0.96, 8)
    cyl("White", cs, ct, 0.092, 0.092, 0.70, 0.82, 8)


def totem(cs, ct, ang_deg, main="Orange", accent="White", h=2.9, w=1.05, d=0.26):
    ang = math.radians(ang_deg)
    obox("Concrete", cs, ct, w + 0.16, d + 0.14, ang, 0.07, 0.24)
    obox(main, cs, ct, w, d, ang, 0.24, h)
    c, s_ = math.cos(ang), math.sin(ang)
    # blank accent panel near the top on both faces
    obox(accent, cs + s_ * 0.005, ct - c * 0.005, w - 0.18, d + 0.03, ang, h - 0.62, h - 0.26)
    obox(main, cs, ct, w + 0.04, d + 0.04, ang, h, h + 0.06)


def bay_sign(cs, ct, ang_deg, main="Blue", h=2.35):
    ang = math.radians(ang_deg)
    cyl("Steel", cs, ct, 0.038, 0.038, 0.07, h, 6)
    c, s_ = math.cos(ang), math.sin(ang)
    obox(main, cs, ct, 0.58, 0.06, ang, h - 0.56, h)
    obox("White", cs, ct, 0.58, 0.068, ang, h - 0.20, h - 0.10)


# ====================================================================== STRUCTURES
# glass-roofed trolley shelters
trolley_shelter(59.55, 16.70, math.pi / 2, 5.0, 2.7, eave=2.20, rise=0.70, rows=2, mat="TrolleyBlue", nests=4)
trolley_shelter(47.30, -64.60, math.pi / 2, 4.4, 2.6, eave=2.15, rise=0.68, rows=1, mat="TrolleyBlue", nests=4)
trolley_shelter(73.00, -47.30, 0.0, 9.4, 2.5, eave=2.20, rise=0.66, rows=2, mat="TrolleyBlue", nests=7)

# long glazed walkway canopy on the east edge, on paired steel columns
CANOPY = dict(cs=98.35, ct=-70.40, ang=math.pi / 2, L=50.8, W=5.7, eave=3.35, rise=0.85)
barrel_roof(98.35, -70.40, math.pi / 2, 50.8, 5.7, 3.35, 0.85,
            ("GlassLt", "RoofWhite", "GlassLt", "GlassBlue", "GlassLt", "GlassGreen"), "Steel", n_ribs=14, seg=6, ht=0.07, rib_w=0.085)
for k in range(13):
    tt = -46.7 - 4.0 * k
    for ss in (95.85, 100.85):
        cyl("Steel", ss, tt, 0.105, 0.095, 0.10, 3.28, 8)
        box("SteelDk", ss - 0.16, ss + 0.16, tt - 0.16, tt + 0.16, 0.10, 0.22)
    obox("SteelDk", 98.35, tt, 5.15, 0.11, 0.0, 3.14, 3.28)
    obox("Steel", 98.35, tt, 4.9, 0.05, 0.0, 3.36, 3.40)
# low rail along the east footway edge
railing((101.05, -46.0), (101.05, -95.4), 0.95, 3.2, "Steel")

# ---- parked and standing cars ------------------------------------------------
CARS = []
# angled row along the north-east boundary
for k, col in ((3, "CarBlue"), (4, "CarBlue"), (10, "CarGrey"), (16, "CarRed"), (17, "CarSilver"), (24, "CarGrey")):
    hx, hy = b_head(k + 0.5)
    CARS.append((hx - 2.30 * D_VEC[0], hy - 2.30 * D_VEC[1], 17.0, col))
# wall row (nose +s)
for k, col in ((2, "CarWhite"), (6, "CarBlue"), (11, "CarSilver"), (15, "CarRed"), (19, "CarGrey")):
    CARS.append((58.65, 7.9 - 2.4 * k, 90.0, col))
# north row (nose -t)
CARS += [(65.25, 16.45, -90.0, "CarBlack"), (70.25, 16.40, -90.0, "CarSilver")]
# east lot central block, west half nose +s, east half nose -s
for k, col in ((1, "CarSilver"), (6, "CarWhite"), (10, "CarBlue"), (14, "CarGrey")):
    CARS.append((70.35, -5.55 - 2.4 * k, 0.0, col))
for k, col in ((3, "CarBlack"), (8, "CarRed"), (12, "CarSilver")):
    CARS.append((75.30, -5.55 - 2.4 * k, 180.0, col))
# south-east lobe block rows
for k, col in ((2, "CarBlue"), (5, "CarBlack"), (7, "CarSilver"), (10, "CarGrey"), (12, "CarBlack"), (15, "CarGrey"), (17, "CarBlue")):
    CARS.append((69.85, -49.5 - 2.4 * k, 0.0, col))
for k, col in ((1, "CarGrey"), (4, "CarBlue"), (6, "CarBlack"), (9, "CarGrey"), (11, "CarWhite"), (14, "CarRed"), (16, "CarGrey")):
    CARS.append((74.85, -49.5 - 2.4 * k, 180.0, col))
# east bay column beside the raised walkway (nose -s)
for k, col in ((1, "CarGrey"), (4, "CarWhite"), (7, "CarBlack"), (10, "CarSilver"), (13, "CarGrey"), (16, "CarBlack")):
    CARS.append((87.58, -49.5 - 2.4 * k, 180.0, col))
# south lot row A against the store frontage (nose -t)
for k, col in ((4, "CarSilver"), (6, "CarBlack"), (8, "CarSilver"), (14, "CarRed"), (15, "CarGrey"), (16, "CarSilver"),
               (17, "CarBlack"), (18, "CarSilver"), (19, "CarBlack"), (20, "CarSilver"), (21, "CarGrey"), (22, "CarBlack"), (23, "CarWhite")):
    CARS.append((0.45 + 2.3 * k, -48.85, -90.0, col))
# south lot central block, top row nose +t (west and east areas)
for k, col in ((0, "CarGrey"), (1, "CarSilver"), (3, "CarBlue"), (5, "CarBlack"), (7, "CarSilver"), (8, "CarGrey"), (10, "CarCream"), (11, "CarBlue")):
    CARS.append((-1.9 + 2.325 * (k + 0.5), -59.80, 90.0, col))
for k, col in ((0, "CarWhite"), (1, "CarRed"), (2, "CarBlack"), (3, "CarGrey"), (4, "CarBlack"), (5, "CarGrey"), (6, "CarBlack"),
               (7, "CarGrey"), (8, "CarBlack"), (9, "CarGrey"), (10, "CarBlack")):
    CARS.append((29.2 + 2.45 * (k + 0.5), -59.80, 90.0, col))
# south lot central block, bottom row nose -t
for k, col in ((4, "CarSilver"), (5, "CarBlack"), (8, "CarGrey"), (10, "CarBlue")):
    CARS.append((-1.9 + 2.325 * (k + 0.5), -64.65, -90.0, col))
for k, col in ((0, "CarBlue"), (2, "CarGrey"), (4, "CarSilver"), (5, "CarGrey"), (8, "CarBlack"), (9, "CarGrey"), (10, "CarSilver")):
    CARS.append((29.2 + 2.45 * (k + 0.5), -64.65, -90.0, col))
# south row behind the railing (nose +t)
for k, col in ((0, "CarGrey"), (4, "CarBlack"), (11, "CarGrey"), (21, "CarWhite"), (22, "CarSilver")):
    CARS.append((-0.99 + 2.42 * k, -75.55, 90.0, col))
# west group of the lobe
CARS += [(51.1, -75.0, -90.0, "CarSilver"), (58.3, -75.0, -90.0, "CarWhite"),
         (51.1, -79.8, 90.0, "CarBlack"), (58.3, -79.8, 90.0, "CarBlack"),
         (51.1, -87.0, -90.0, "CarGrey"), (58.3, -87.0, -90.0, "CarBlack"),
         (51.1, -94.2, 90.0, "CarBlack"), (58.3, -94.2, 90.0, "CarGrey")]
# a few cars in the aisles
CARS += [(9.5, -54.0, 0.0, "CarTaxi"), (82.15, -84.6, -90.0, "CarRed"), (81.2, -62.5, 90.0, "CarSilver")]
for cs_, ct_, ang_, col in CARS:
    car(cs_, ct_, ang_, col, suv=(rnd(int(abs(cs_ * 7 + ct_ * 3)), 5) % 5 == 0))

# ---- lamps, bollards, signs --------------------------------------------------
LAMPS = [
    (64.3, 19.15, -90.0), (70.5, 19.15, -90.0), (77.0, 19.15, -90.0),
    (68.2, 1.9, 90.0),
    (4.0, -46.0, 90.0), (22.3, -46.0, 90.0), (37.0, -46.0, 90.0), (51.0, -46.0, 90.0),
    (14.0, -78.65, 90.0), (28.5, -78.65, 90.0), (42.0, -78.65, 90.0),
    (90.0, -54.2, 180.0), (90.0, -68.4, 180.0), (90.0, -82.6, 180.0),
    (58.0, -96.6, 90.0), (71.0, -96.6, 90.0), (83.0, -96.6, 90.0),
    (46.9, -95.9, 0.0),
]
for i, (ls, lt, la) in enumerate(LAMPS):
    lamp(ls, lt, la, h=7.6 if i not in (3, 17) else 6.4)
for d in (10.0, 30.0, 50.0):
    p = on_b(d, 0.9)
    lamp(p[0], p[1], 190.0, h=7.0)

for tt in (-52.0, -58.5, -65.0, -71.5, -78.0, -84.5, -91.0):
    bollard(89.95, tt)
for bs, bt in ((61.2, -43.6), (67.6, -43.6), (80.3, -43.6), (85.6, -43.6)):
    bollard(bs, bt)

totem(63.6, 13.0, 90.0, "Blue", "White", h=2.85, w=0.95)
totem(84.1, -46.6, 180.0, "Blue", "OrangeLt", h=2.85, w=0.95)
totem(24.5, -45.95, -90.0, "Orange", "White", h=2.55, w=0.9)
totem(30.7, -45.95, -90.0, "Orange", "White", h=2.55, w=0.9)
for bs, bt, ba in ((55.15, 5.2, 90.0), (55.15, -20.4, 90.0), (10.0, -45.95, -90.0), (44.0, -45.95, -90.0),
                   (59.9, -46.1, -90.0), (90.35, -65.0, 180.0)):
    bay_sign(bs, bt, ba, "Blue")

# ---- fences, trees, bushes ---------------------------------------------------
railing((54.0, 19.5), (79.4, 19.5), 1.12, 2.4, "SteelDk")
railing(on_b(0.3, 0.05), on_b(BL - 0.3, 0.05), 1.05, 2.6, "SteelDk")

TREES = [
    (57.5, 21.6, 6.0, 2.0, 1, 0), (63.0, 22.3, 7.2, 2.35, 2, 1), (69.0, 21.1, 6.3, 2.0, 3, 2),
    (74.8, 22.4, 7.4, 2.4, 4, 0), (81.2, 21.7, 6.6, 2.15, 5, 1),
    (54.0, -98.3, 5.6, 1.9, 6, 2), (59.2, -98.6, 6.4, 2.15, 7, 0), (64.4, -98.2, 5.8, 1.9, 8, 1),
    (69.6, -98.7, 6.6, 2.2, 9, 2), (75.0, -98.3, 5.9, 1.95, 10, 0), (80.3, -98.6, 6.5, 2.15, 11, 1),
    (85.4, -98.3, 5.7, 1.9, 12, 2), (90.2, -97.8, 6.1, 2.0, 13, 0), (93.9, -96.6, 5.2, 1.75, 14, 1),
]
for d, off, h, r, sd, tone in ((5.0, 3.3, 6.4, 2.1, 21, 0), (21.0, 3.1, 7.0, 2.3, 22, 1), (37.0, 3.2, 6.6, 2.2, 23, 2),
                               (52.0, 2.9, 7.2, 2.35, 24, 0), (63.0, 2.8, 6.2, 2.05, 25, 1)):
    p = on_b(d, off)
    TREES.append((p[0], p[1], h, r, sd, tone))
for ts, tt, h, r, sd, tone in TREES:
    make_tree(ts, tt, h, r, sd, tone)

for bs, bt in ((50.3, -96.9), (52.6, -97.5), (62.0, -96.9), (67.0, -96.8), (72.3, -96.9), (77.7, -96.8),
               (82.8, -96.9), (87.9, -96.8), (48.6, -93.9), (95.6, -94.2)):
    bush(bs, bt, 0.72 + 0.12 * (int(abs(bs)) % 3), 0.24, "Leaf" if int(abs(bs)) % 2 else "LeafDk")
for bs, bt in ((56.5, 20.6), (60.4, 20.5), (66.0, 20.7), (72.0, 20.5), (78.0, 20.7), (83.8, 14.5), (88.0, -2.0), (91.4, -19.0)):
    bush(bs, bt, 0.75, 0.16, "LeafDk")

# ====================================================================== FINISH / EXPORT
ob = m.finish("SainsburysCarpark", "SCP_", ANCHOR, frame=FRAME)

import bpy  # noqa: E402

RAW_DIR = os.path.join(os.environ.get("TEMP", "/tmp"), "opencode", "sainsburyscarpark_raw")
os.makedirs(RAW_DIR, exist_ok=True)
OUT = os.path.join(RAW_DIR, "sainsburyscarpark_raw.glb")
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.context.view_layer.update()
props = [pr.identifier for pr in bpy.ops.export_scene.gltf.get_rna_type().properties]
kw = dict(
    filepath=OUT,
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_cameras=False,
    export_lights=False,
    export_extras=True,
)
kw = {k: v for k, v in kw.items() if k == "filepath" or k in props}
res = bpy.ops.export_scene.gltf(**kw)
print("EXPORTED", OUT, os.path.getsize(OUT), res)
