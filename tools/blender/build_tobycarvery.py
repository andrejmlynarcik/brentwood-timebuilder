"""Toby Carvery (The Artichoke), Shenfield Common / Ingrave Road, Brentwood (plot 270).

Frame: metres in (s, t), rotated 22.34 degrees anticlockwise from east/north so +s runs
ENE along the long axis of the building and +t runs NNW, from the Ingrave Road frontage
(t = -8.9) to the car park behind (t = +8.85). Origin = plot centre (OSM way 199417991,
name "Toby Carvery Brentwood") at ground level. Plot 270 is 33.6 m x 17.8 m.

Exterior ("TobyCarvery"): the long single-storey cream-rendered dining wing facing the
road with a grey hipped slate roof, grey plinth and projecting bay windows with
olive-taupe surrounds; the taller dark-roofed rear range with a pale rooflight; the low
white flat-roofed kitchen block with roof plant; the two-storey mock-Tudor block at the
east end (cream roughcast, brown timber studs and braces, dark brown hipped tile roof,
cream chimney stack, white uPVC windows) with its projecting gabled entrance porch,
lantern, red "TOBY CARVERY" box sign and clickable EnterGlow / EnterGlass doors; the
flagged terrace with dark grey picket fence, dark wood picnic tables, parasols, hanging
baskets and a red banner; and the rear yard with brown fence, wheelie bins, metal-clad
plant store with roof railings, CCTV/lamp pole and the red "TOBY CARVERY" totem sign
with its white roundel. Lettering is built from simple block strokes.

Interior ("TobyCarveryInterior"): a cutaway of the ground floor seen from an elevated
camera on the road side: oak plank floor, red patterned carpet in the east dining room,
burgundy walls with cream dado panelling, cornice, pilasters, wall lights and framed
pictures; the carvery servery along the back wall (red-brown panelled counter, brass
gantry with copper conical heat lamps, glass sneeze guard, stacks of plates, roast
joints and trays of vegetables on the hot deck, cream-tiled back wall with plate
dresser and blank chalk menu boards); the brick fireplace with a black stove; the bar
along the west wall (dark wood counter, brass foot rail, beer taps, back-bar shelves of
bottles, hanging glasses and stools); dining tables with red upholstered chairs, flower
vases, burgundy banquette, three brass chandeliers; and the tiled entrance lobby with
host desk, cream doorcase and the clickable ExitGlow / ExitGlass doorway.

Reference: current Google Street View imagery of Ingrave Road, the side lane and the
car park, Google satellite imagery of the roof plan, and interior photographs of Toby
Carvery Brentwood / The Artichoke (TripAdvisor, Alamy) and Toby Carvery press photos
were used as modelling reference only and are not redistributed; no photo credit is
registered. See tobycarvery-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.618882, 0.308739)  # lat, lon of the plot centre (OSM way centroid)
YAW = 22.34
FRAME = (0.0, 0.0, math.cos(math.radians(YAW)), math.sin(math.radians(YAW)))
S0, S1, T0, T1 = -16.80, 16.78, -8.90, 8.82  # plot rectangle in the local frame

MATS = {  # linear base colour, roughness, metallic
    # exterior walls, roofs and joinery
    "Render":      ((0.640, 0.545, 0.380), .88, 0),
    "RenderLt":    ((0.760, 0.680, 0.520), .88, 0),
    "Plinth":      ((0.230, 0.235, 0.240), .85, 0),
    "PlinthDk":    ((0.120, 0.125, 0.130), .85, 0),
    "Taupe":       ((0.300, 0.285, 0.235), .80, 0),
    "TaupeDk":     ((0.170, 0.165, 0.140), .80, 0),
    "RoofSlate":   ((0.215, 0.235, 0.265), .70, 0.05),
    "RoofSlateR":  ((0.160, 0.175, 0.200), .70, 0.05),
    "RoofDark":    ((0.130, 0.140, 0.160), .72, 0.05),
    "RoofBrown":   ((0.150, 0.100, 0.075), .74, 0.04),
    "RoofBrownR":  ((0.235, 0.160, 0.115), .74, 0.04),
    "RoofWhite":   ((0.730, 0.745, 0.730), .60, 0.05),
    "Coping":      ((0.520, 0.510, 0.490), .80, 0),
    "White":       ((0.860, 0.860, 0.830), .50, 0),
    "CurtainLt":   ((0.800, 0.760, 0.650), .80, 0),
    "Glazing":     ((0.240, 0.330, 0.400), .18, 0.10),
    "Glass":       ((0.050, 0.075, 0.100), .15, 0.05),
    "GlassLite":   ((0.140, 0.200, 0.240), .15, 0.08),
    "Timber":      ((0.260, 0.180, 0.115), .82, 0),
    "TimberDk":    ((0.120, 0.085, 0.060), .82, 0),
    "OakDark":     ((0.180, 0.110, 0.060), .75, 0),
    "ChimCream":   ((0.700, 0.660, 0.540), .85, 0),
    "ChimPot":     ((0.430, 0.210, 0.100), .80, 0),
    "SignRed":     ((0.560, 0.045, 0.035), .55, 0),
    "SignRedDk":   ((0.330, 0.030, 0.025), .55, 0),
    "SignWhite":   ((0.920, 0.900, 0.860), .55, 0),
    "FenceGrey":   ((0.155, 0.185, 0.215), .80, 0),
    "FenceGreyD":  ((0.095, 0.115, 0.135), .80, 0),
    "FenceBrown":  ((0.215, 0.130, 0.075), .85, 0),
    "FenceBrownD": ((0.130, 0.080, 0.045), .85, 0),
    "StoreBrown":  ((0.175, 0.115, 0.080), .60, 0.25),
    "StoreDark":   ((0.095, 0.065, 0.045), .60, 0.25),
    "BinRed":      ((0.640, 0.055, 0.035), .55, 0),
    "BinLid":      ((0.480, 0.045, 0.030), .55, 0),
    "BinGreen":    ((0.070, 0.260, 0.080), .55, 0),
    "TableWood":   ((0.150, 0.095, 0.055), .75, 0),
    "ParasolWhite": ((0.880, 0.870, 0.830), .75, 0),
    "ParasolRed":  ((0.600, 0.070, 0.050), .75, 0),
    "Paving":      ((0.330, 0.315, 0.290), .90, 0),
    "PavingLt":    ((0.430, 0.415, 0.385), .90, 0),
    "Tarmac":      ((0.110, 0.110, 0.120), .95, 0),
    "LineWhite":   ((0.800, 0.800, 0.780), .85, 0),
    "Steel":       ((0.480, 0.500, 0.520), .40, 0.60),
    "SteelDk":     ((0.180, 0.190, 0.205), .55, 0.45),
    "Chrome":      ((0.640, 0.660, 0.680), .25, 0.80),
    "Brass":       ((0.720, 0.500, 0.190), .35, 0.70),
    "Copper":      ((0.640, 0.300, 0.150), .40, 0.70),
    "Iron":        ((0.045, 0.045, 0.050), .60, 0.35),
    "Shutter":     ((0.270, 0.285, 0.305), .60, 0.30),
    "PlantGrey":   ((0.340, 0.355, 0.370), .60, 0.30),
    "PoleGrey":    ((0.390, 0.405, 0.420), .60, 0.35),
    "Lamp":        ((0.980, 0.950, 0.840), .35, 0),
    "LampWarm":    ((0.985, 0.760, 0.400), .40, 0),
    "Leaf":        ((0.085, 0.210, 0.065), .85, 0),
    "Flower":      ((0.700, 0.180, 0.300), .80, 0),
    "FlowerYel":   ((0.850, 0.650, 0.120), .80, 0),
    "Frame":       ((0.120, 0.130, 0.140), .50, 0.30),
    # interior surfaces, fittings and food
    "Wine":        ((0.235, 0.035, 0.045), .82, 0),
    "WineDk":      ((0.110, 0.018, 0.025), .82, 0),
    "WineLt":      ((0.420, 0.070, 0.080), .70, 0),
    "CreamPaint":  ((0.800, 0.775, 0.690), .60, 0),
    "Dado":        ((0.690, 0.650, 0.560), .65, 0),
    "FloorWood":   ((0.420, 0.265, 0.115), .55, 0),
    "FloorWoodDk": ((0.285, 0.170, 0.070), .60, 0),
    "FloorTile":   ((0.560, 0.470, 0.350), .55, 0),
    "FloorTileDk": ((0.300, 0.240, 0.180), .60, 0),
    "TileCream":   ((0.760, 0.680, 0.500), .45, 0),
    "TileBrown":   ((0.360, 0.210, 0.110), .50, 0),
    "CarpetRed":   ((0.250, 0.045, 0.045), .95, 0),
    "CarpetGold":  ((0.560, 0.400, 0.110), .95, 0),
    "TableDark":   ((0.120, 0.075, 0.040), .45, 0),
    "ChairRed":    ((0.480, 0.055, 0.045), .65, 0),
    "ChairRedLt":  ((0.600, 0.090, 0.070), .65, 0),
    "BarWood":     ((0.215, 0.100, 0.055), .55, 0),
    "BarWoodDk":   ((0.120, 0.055, 0.030), .60, 0),
    "CounterRed":  ((0.320, 0.070, 0.055), .60, 0),
    "CounterTop":  ((0.780, 0.760, 0.700), .35, 0),
    "BrickInt":    ((0.420, 0.175, 0.105), .90, 0),
    "BrickIntDk":  ((0.260, 0.100, 0.060), .90, 0),
    "Ember":       ((0.980, 0.380, 0.060), .45, 0),
    "Mirror":      ((0.520, 0.600, 0.640), .12, 0.40),
    "Plate":       ((0.900, 0.900, 0.880), .35, 0),
    "Chalk":       ((0.055, 0.060, 0.065), .85, 0),
    "ChalkLt":     ((0.760, 0.740, 0.650), .85, 0),
    "York":        ((0.740, 0.500, 0.200), .80, 0),
    "RoastPot":    ((0.640, 0.400, 0.130), .80, 0),
    "Beef":        ((0.400, 0.195, 0.105), .70, 0),
    "Ham":         ((0.720, 0.420, 0.360), .70, 0),
    "Carrot":      ((0.800, 0.360, 0.060), .80, 0),
    "Peas":        ((0.190, 0.420, 0.095), .80, 0),
    "Cabbage":     ((0.460, 0.580, 0.240), .80, 0),
    "Stuffing":    ((0.560, 0.400, 0.180), .85, 0),
    "Cauli":       ((0.860, 0.800, 0.620), .80, 0),
    "RedCabbage":  ((0.320, 0.080, 0.220), .80, 0),
    "Gravy":       ((0.130, 0.075, 0.035), .35, 0),
    "BottleGreen": ((0.045, 0.150, 0.065), .20, 0),
    "BottleBrown": ((0.200, 0.095, 0.040), .20, 0),
    "BottleClear": ((0.520, 0.600, 0.580), .18, 0.10),
    "Label":       ((0.860, 0.820, 0.700), .70, 0),
    "Vase":        ((0.740, 0.760, 0.730), .30, 0),
    "PicSky":      ((0.360, 0.470, 0.520), .80, 0),
    "PicLand":     ((0.230, 0.330, 0.160), .80, 0),
    "PicDark":     ((0.120, 0.110, 0.090), .80, 0),
    "PicWarm":     ((0.560, 0.330, 0.160), .80, 0),
    # clickable interaction geometry (picked by material name in glbLayer.ts)
    "EnterGlow":   ((0.960, 0.300, 0.070), .35, 0.10),
    "EnterGlass":  ((0.090, 0.260, 0.520), .15, 0.10),
    "ExitGlow":    ((0.990, 0.520, 0.080), .35, 0.10),
    "ExitGlass":   ((0.055, 0.340, 0.560), .15, 0.10),
}

def rnd(i):
    """Deterministic small integer hash in [0, 1000)."""
    return ((i * 1103515245 + 12345) >> 7) & 0x3FF


def box(m, mat, s0, s1, t0, t1, z0, z1):
    return m.box(mat, s0, s1, t0, t1, z0, z1)


def hip_roof(m, mat, s0, s1, t0, t1, rs0, rs1, rt, z0, z1):
    """Hipped roof: eave rectangle (s0..s1, t0..t1) at z0, ridge (rs0..rs1, rt) at z1."""
    verts = [(s0, t0, z0), (s1, t0, z0), (s1, t1, z0), (s0, t1, z0),
             (rs0, rt, z1), (rs1, rt, z1)]
    faces = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]
    m.solid(mat, verts, faces)


def gable_roof(m, mat, s0, s1, t0, t1, sc, z0, z1):
    """Gable roof with ridge along t at s = sc between eave rectangle at z0 and z1."""
    verts = [(s0, t0, z0), (s1, t0, z0), (s1, t1, z0), (s0, t1, z0),
             (sc, t0, z1), (sc, t1, z1)]
    faces = [(0, 3, 2, 1), (0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2)]
    m.solid(mat, verts, faces)


def tri_prism(m, mat, pts, d0, d1):
    """Extrude a 2D (s, z) triangle between t = d0 and t = d1."""
    a = [(p[0], d0, p[1]) for p in pts]
    b = [(p[0], d1, p[1]) for p in pts]
    n = len(pts)
    m.solid(mat, a + b, [tuple(range(n)), tuple(range(n, 2 * n))] +
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def brace_t(m, mat, sA, zA, sB, zB, t0, t1, w=0.14):
    """Flat bar in the s-z plane (thickness in t) between two points."""
    ds, dz = sB - sA, zB - zA
    L = math.hypot(ds, dz) or 1.0
    ns, nz = -dz / L * w / 2, ds / L * w / 2
    quad = [(sA - ns, zA - nz), (sB - ns, zB - nz), (sB + ns, zB + nz), (sA + ns, zA + nz)]
    tri_prism(m, mat, quad, t0, t1)


def brace_s(m, mat, tA, zA, tB, zB, s0, s1, w=0.14):
    """Flat bar in the t-z plane (thickness in s) between two points."""
    dt, dz = tB - tA, zB - zA
    L = math.hypot(dt, dz) or 1.0
    nt, nz = -dz / L * w / 2, dt / L * w / 2
    quad = [(tA - nt, zA - nz), (tB - nt, zB - nz), (tB + nt, zB + nz), (tA + nt, zA + nz)]
    a = [(s0, p[0], p[1]) for p in quad]
    b = [(s1, p[0], p[1]) for p in quad]
    m.solid(mat, a + b, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                         (2, 3, 7, 6), (3, 0, 4, 7)])


def window_t(m, sc, w, z0, z1, t, face, cols=2, rows=3, glass="Glazing", frame="White",
             sill="Taupe", depth=0.06, ft=0.08, sill_w=0.12, extra=0.12):
    """uPVC-style framed window on a wall plane t = const facing face (-1 = toward -t)."""
    g0, g1 = (t - 0.02, t + 0.03) if face < 0 else (t - 0.03, t + 0.02)
    box(m, glass, sc - w / 2, sc + w / 2, g0, g1, z0, z1)
    f0, f1 = (t - depth - 0.025, t + 0.02) if face < 0 else (t - 0.02, t + depth + 0.025)
    for x0, x1, a, b in ((sc - w / 2, sc - w / 2 + ft, z0, z1), (sc + w / 2 - ft, sc + w / 2, z0, z1),
                         (sc - w / 2 + ft, sc + w / 2 - ft, z0, z0 + ft),
                         (sc - w / 2 + ft, sc + w / 2 - ft, z1 - ft, z1)):
        box(m, frame, x0, x1, f0, f1, a, b)
    for i in range(1, cols):
        c = sc - w / 2 + ft + (w - 2 * ft) * i / cols
        box(m, frame, c - 0.032, c + 0.032, f0, f1, z0 + ft, z1 - ft)
    for j in range(1, rows):
        c = z0 + ft + (z1 - z0 - 2 * ft) * j / rows
        box(m, frame, sc - w / 2 + ft, sc + w / 2 - ft, f0, f1, c - 0.032, c + 0.032)
    if sill:
        if face < 0:
            box(m, sill, sc - w / 2 - extra, sc + w / 2 + extra, t - sill_w, t + 0.02, z0 - 0.10, z0)
        else:
            box(m, sill, sc - w / 2 - extra, sc + w / 2 + extra, t - 0.02, t + sill_w, z0 - 0.10, z0)


def window_s(m, tc, w, z0, z1, s, face, cols=2, rows=3, glass="Glazing", frame="White",
             sill="Taupe", depth=0.06, ft=0.08, sill_w=0.12, extra=0.12):
    """Framed window on a wall plane s = const facing face (-1 = toward -s)."""
    g0, g1 = (s - 0.02, s + 0.03) if face < 0 else (s - 0.03, s + 0.02)
    box(m, glass, g0, g1, tc - w / 2, tc + w / 2, z0, z1)
    f0, f1 = (s - depth - 0.025, s + 0.02) if face < 0 else (s - 0.02, s + depth + 0.025)
    for y0, y1, a, b in ((tc - w / 2, tc - w / 2 + ft, z0, z1), (tc + w / 2 - ft, tc + w / 2, z0, z1),
                         (tc - w / 2 + ft, tc + w / 2 - ft, z0, z0 + ft),
                         (tc - w / 2 + ft, tc + w / 2 - ft, z1 - ft, z1)):
        box(m, frame, f0, f1, y0, y1, a, b)
    for i in range(1, cols):
        c = tc - w / 2 + ft + (w - 2 * ft) * i / cols
        box(m, frame, f0, f1, c - 0.032, c + 0.032, z0 + ft, z1 - ft)
    for j in range(1, rows):
        c = z0 + ft + (z1 - z0 - 2 * ft) * j / rows
        box(m, frame, f0, f1, tc - w / 2 + ft, tc + w / 2 - ft, c - 0.032, c + 0.032)
    if sill:
        if face < 0:
            box(m, sill, s - sill_w, s + 0.02, tc - w / 2 - extra, tc + w / 2 + extra, z0 - 0.10, z0)
        else:
            box(m, sill, s - 0.02, s + sill_w, tc - w / 2 - extra, tc + w / 2 + extra, z0 - 0.10, z0)


# Block stroke font on a 0.60 (M: 0.85) x 1.0 cell: glyph -> (x0, x1, y0, y1) bars.
GLYPHS = {
    "T": [(0, .60, .83, 1), (.215, .385, 0, .83)],
    "O": [(0, .16, 0, 1), (.44, .60, 0, 1), (.16, .44, .84, 1), (.16, .44, 0, .16)],
    "B": [(0, .16, 0, 1), (.16, .50, .84, 1), (.50, .60, .58, .84), (.16, .50, .42, .58),
          (.50, .60, .16, .42), (.16, .50, 0, .16)],
    "Y": [(0, .16, .66, 1), (.12, .28, .48, .66), (.215, .385, 0, .50), (.32, .48, .48, .66),
          (.44, .60, .66, 1)],
    "C": [(.16, .60, .84, 1), (0, .16, .16, .84), (.16, .60, 0, .16)],
    "A": [(0, .16, 0, .84), (.44, .60, 0, .84), (.16, .44, .84, 1), (.16, .44, .40, .56)],
    "R": [(0, .16, 0, 1), (.16, .50, .84, 1), (.50, .60, .44, .84), (.16, .50, .42, .56),
          (.44, .60, 0, .42)],
    "V": [(0, .16, .22, 1), (.44, .60, .22, 1), (.16, .44, 0, .24)],
    "E": [(0, .16, 0, 1), (.16, .60, .84, 1), (.16, .48, .42, .56), (.16, .60, 0, .16)],
    "H": [(0, .16, 0, 1), (.44, .60, 0, 1), (.16, .44, .42, .58)],
    "M": [(0, .16, 0, 1), (.69, .85, 0, 1), (.16, .30, .74, 1), (.30, .44, .44, .74),
          (.41, .55, .44, .74), (.55, .69, .74, 1)],
    "F": [(0, .16, 0, 1), (.16, .60, .84, 1), (.16, .48, .42, .56)],
    "S": [(.16, .60, .84, 1), (0, .16, .58, .84), (.16, .44, .42, .58), (.44, .60, .16, .42),
          (.16, .60, 0, .16)],
    "N": [(0, .16, 0, 1), (.44, .60, 0, 1), (.16, .28, .50, 1), (.32, .44, .16, .66)],
    "U": [(0, .16, 0, .72), (.44, .60, 0, .72), (.16, .44, 0, .16)],
    "I": [(.22, .38, 0, 1), (.08, .52, .84, 1), (.08, .52, 0, .16)],
    "K": [(0, .16, 0, 1), (.44, .60, .62, 1), (.16, .30, .42, .62), (.30, .46, .42, .62),
          (.46, .60, 0, .42)],
    "G": [(.16, .60, .84, 1), (0, .16, .16, .84), (.16, .44, 0, .16), (.44, .60, .16, .52),
          (.30, .44, .42, .52)],
    "P": [(0, .16, 0, 1), (.16, .50, .84, 1), (.50, .60, .52, .84), (.16, .50, .50, .66)],
    "D": [(0, .16, 0, 1), (.16, .46, .84, 1), (.46, .60, .66, .84), (.46, .60, .18, .66),
          (.16, .46, 0, .16)],
    "W": [(0, .16, .28, 1), (.44, .60, .28, 1), (.19, .41, 0, .36)],
    "L": [(0, .16, 0, 1), (.16, .60, 0, .16)],
    " ": [],
}


def t_width(text, h):
    wsum = 0.0
    for ch in text:
        wsum += (0.85 if ch == "M" else 0.35 if ch == " " else 0.60) * h
    return wsum + 0.20 * h * max(0, len(text) - 1)


def t_text_t(m, mat, text, sc, zc, h, t0, t1):
    """Centre block-stroke text at s = sc, z = zc on a plane facing +-t (thin t slab)."""
    s = sc - t_width(text, h) / 2
    for ch in text:
        w = (0.85 if ch == "M" else 0.35 if ch == " " else 0.60) * h
        for x0, x1, y0, y1 in GLYPHS[ch]:
            box(m, mat, s + x0 * w, s + x1 * w, t0, t1, zc - h / 2 + y0 * h, zc - h / 2 + y1 * h)
        s += w + 0.20 * h


# ====================================================================== EXTERIOR
m = Model(MATS)

# ---- ground inside the plot: front terrace, lane-side strip, rear yard -------------
box(m, "Tarmac", -16.60, 16.70, 5.40, 8.82, 0.0, 0.04)
box(m, "Paving", -16.60, 16.72, -8.92, -6.96, 0.0, 0.085)
box(m, "PavingLt", -16.60, 16.72, -8.92, -8.78, 0.0, 0.10)       # kerb edge strip
box(m, "Paving", -16.80, -16.20, -6.96, 8.82, 0.0, 0.07)         # lane-side strip
# rear parking bay lines on the tarmac
for s in (12.9, 14.6, 16.3):
    box(m, "LineWhite", s - 0.05, s + 0.05, 3.9, 7.6, 0.04, 0.052)

# ---- front wing: single-storey cream dining range with grey hipped slate roof -----
FW0, FW1 = -16.20, 4.40
FT0, FT1 = -7.00, 0.60
box(m, "Plinth", FW0, FW1, FT0 - 0.05, FT1, 0.0, 0.55)
box(m, "PlinthDk", FW0 - 0.06, FW1 + 0.06, FT0 - 0.08, FT1, 0.0, 0.12)
box(m, "Render", FW0, FW1, FT0, FT1, 0.55, 3.42)
box(m, "Taupe", FW0 - 0.03, FW1 + 0.03, FT0 - 0.07, FT1 + 0.03, 3.10, 3.30)
box(m, "TaupeDk", FW0 - 0.06, FW1 + 0.06, FT0 - 0.11, FT1 + 0.04, 3.30, 3.46)
# roof: eave rectangle, hipped both ends, ridge along s at t = -3.20
hip_roof(m, "RoofSlate", FW0 - 0.42, FW1 + 0.24, FT0 - 0.42, FT1 + 0.42, -12.2, -1.0, -3.20, 3.46, 6.75)
box(m, "RoofSlateR", -12.24, -0.96, -3.31, -3.09, 6.70, 6.83)
# front bay windows: olive-taupe surrounds, pilasters, panelled base, white casements
def bay(m, sc, w=2.90):
    tp = FT0 - 0.42                              # projecting face of the bay
    box(m, "Taupe", sc - w / 2, sc + w / 2, tp, FT0 + 0.02, 0.10, 0.82)          # base
    box(m, "TaupeDk", sc - w / 2 + 0.18, sc + w / 2 - 0.18, tp - 0.025, tp + 0.02, 0.24, 0.68)
    box(m, "Coping", sc - w / 2 - 0.06, sc + w / 2 + 0.06, tp - 0.09, FT0 + 0.02, 0.80, 0.90)  # sill
    for a, b in ((sc - w / 2, sc - w / 2 + 0.26), (sc + w / 2 - 0.26, sc + w / 2)):  # pilasters
        box(m, "Taupe", a, b, tp - 0.03, FT0 + 0.02, 0.90, 3.12)
        box(m, "TaupeDk", a - 0.03, b + 0.03, tp - 0.05, FT0 + 0.02, 3.00, 3.12)
    box(m, "Taupe", sc - w / 2 + 0.26, sc + w / 2 - 0.26, tp, FT0 + 0.02, 2.96, 3.10)   # head
    box(m, "TaupeDk", sc - w / 2 - 0.04, sc + w / 2 + 0.04, tp - 0.06, FT0 + 0.02, 3.08, 3.20)
    window_t(m, sc, w - 0.64, 0.92, 2.98, tp + 0.02, -1, cols=2, rows=3, glass="Glazing",
             frame="White", sill=None, depth=0.05, ft=0.085)
    # pale curtains glimpsed behind the glass at either side
    box(m, "CurtainLt", sc - (w - 0.64) / 2 + 0.09, sc - (w - 0.64) / 2 + 0.38, tp + 0.015, tp + 0.03, 1.02, 2.86)
    box(m, "CurtainLt", sc + (w - 0.64) / 2 - 0.38, sc + (w - 0.64) / 2 - 0.09, tp + 0.015, tp + 0.03, 1.02, 2.86)


for sc in (-13.4, -9.2, -5.0, -0.8):
    bay(m, sc)
for sc in (-15.7, -11.3, -7.1, -3.3, 1.35, 3.7):          # wall pilasters between bays
    box(m, "Taupe", sc - 0.11, sc + 0.11, FT0 - 0.06, FT0 + 0.02, 0.55, 3.10)
# one smaller window on the wall east of the last bay
window_t(m, 2.35, 1.55, 1.15, 2.80, FT0, -1, cols=2, rows=2, glass="Glazing", frame="White",
         sill="Coping", depth=0.06, ft=0.08, extra=0.10)

# west gable wall of the wing (faces the side lane)
window_s(m, -4.30, 1.55, 1.15, 2.85, FW0, -1, cols=2, rows=3, glass="Glazing", frame="White",
         sill="Coping", depth=0.06, ft=0.08, extra=0.10)
window_s(m, -1.10, 1.20, 1.30, 2.85, FW0, -1, cols=2, rows=2, glass="Glazing", frame="White",
         sill="Coping", depth=0.06, ft=0.08, extra=0.10)
box(m, "PoleGrey", FW0 - 0.09, FW0 - 0.02, -5.9, -5.78, 0.12, 3.42)   # downpipe

# ---- rear range: taller cream block behind the wing with a dark hipped roof -------
RR0, RR1 = -15.20, 0.60
RT0, RT1 = 0.60, 7.30
box(m, "Plinth", RR0, RR1, RT0, RT1 + 0.05, 0.0, 0.55)
box(m, "Render", RR0, RR1, RT0, RT1, 0.55, 5.86)
box(m, "Taupe", RR0 - 0.03, RR1 + 0.03, RT0, RT1 + 0.04, 5.55, 5.74)
box(m, "TaupeDk", RR0 - 0.06, RR1 + 0.06, RT0, RT1 + 0.10, 5.74, 5.92)
hip_roof(m, "RoofDark", RR0 - 0.40, RR1 + 0.40, RT0 - 0.34, RT1 + 0.40, -11.6, -2.6, 3.96, 5.92, 8.85)
box(m, "RoofSlateR", -11.64, -2.56, 3.85, 4.07, 8.80, 8.93)
# pale flat roof light / lantern rising from the front slope of the rear roof
box(m, "RoofWhite", -8.40, -3.80, 1.05, 3.35, 7.75, 8.52)
box(m, "Coping", -8.48, -3.72, 0.97, 3.43, 8.52, 8.64)
box(m, "Frame", -7.55, -7.47, 0.95, 3.45, 8.54, 8.68)
box(m, "Frame", -6.10, -6.02, 0.95, 3.45, 8.54, 8.68)
box(m, "Frame", -4.65, -4.57, 0.95, 3.45, 8.54, 8.68)
# rear elevation (faces the car park): shutter door, louvre, small high windows
box(m, "Shutter", -13.6, -11.4, RT1 - 0.02, RT1 + 0.07, 0.08, 2.72)
for z in (0.95, 1.80, 2.50):
    box(m, "SteelDk", -13.62, -11.38, RT1 + 0.07, RT1 + 0.09, z, z + 0.05)
for a, b, c, d in ((-13.72, -11.28, 2.72, 2.86), (-13.72, -13.62, 0.08, 2.72), (-11.38, -11.28, 0.08, 2.72)):
    box(m, "SteelDk", a, b, RT1 + 0.02, RT1 + 0.10, c, d)
box(m, "SteelDk", -10.7, -9.7, RT1 - 0.02, RT1 + 0.06, 1.55, 2.45)          # louvre grille
for k in range(5):
    z = 1.65 + k * 0.17
    box(m, "PoleGrey", -10.62, -9.78, RT1 + 0.06, RT1 + 0.10, z, z + 0.05)
for sc in (-8.3, -5.6, -2.9, -0.3):
    window_t(m, sc, 1.05, 1.75, 2.80, RT1, 1, cols=2, rows=2, glass="Glazing", frame="White",
             sill="Coping", depth=0.05, ft=0.07, sill_w=0.10, extra=0.08)
# west elevation of the rear range (faces the side lane)
window_s(m, 2.3, 1.25, 1.55, 3.05, RR0, -1, cols=2, rows=3, glass="Glazing", frame="White",
         sill="Coping", depth=0.06, ft=0.08, extra=0.08)
window_s(m, 5.4, 1.25, 1.55, 3.05, RR0, -1, cols=2, rows=3, glass="Glazing", frame="White",
         sill="Coping", depth=0.06, ft=0.08, extra=0.08)
window_s(m, 5.4, 1.25, 4.15, 5.15, RR0, -1, cols=2, rows=2, glass="Glazing", frame="White",
         sill="Coping", depth=0.06, ft=0.08, extra=0.08)
box(m, "PoleGrey", RR0 - 0.09, RR0 - 0.02, 0.75, 0.87, 0.12, 5.86)          # downpipe

# ---- low flat-roofed kitchen block between rear range and tower block -----------
KB0, KB1 = 0.60, 4.40
KT1 = 7.50
box(m, "Plinth", KB0, KB1, RT0, KT1 + 0.05, 0.0, 0.55)
box(m, "Render", KB0, KB1, RT0, KT1, 0.55, 4.12)
box(m, "Coping", KB0 - 0.05, KB1 + 0.05, RT0, KT1 + 0.05, 4.12, 4.34)
box(m, "RoofWhite", KB0, KB1, RT0, KT1, 4.10, 4.24)
# roof plant: condensers, flue and duct runs
for a, b, c, d, h in ((1.05, 2.35, 1.9, 3.3, 0.82), (2.65, 3.95, 1.6, 2.9, 0.70),
                      (2.55, 3.95, 5.2, 6.7, 0.85)):
    box(m, "PlantGrey", a, b, c, d, 4.24, 4.24 + h)
    box(m, "RoofDark", a + 0.08, b - 0.08, c + 0.08, d - 0.08, 4.24 + h, 4.24 + h + 0.06)
    for k in range(3):
        box(m, "RoofDark", a + 0.16, b - 0.16, c - 0.02, c + 0.01, 4.38 + k * 0.16, 4.47 + k * 0.16)
box(m, "Steel", 1.5, 3.4, 4.25, 4.78, 4.76, 4.86)                           # duct
box(m, "Steel", 3.34, 3.46, 4.20, 4.83, 4.70, 4.92)
box(m, "Steel", 1.55, 1.70, 3.9, 4.0, 4.24, 5.55)                           # flue stack
box(m, "SteelDk", 1.50, 1.75, 3.85, 4.05, 5.55, 5.65)
# rear wall of the kitchen block: service door and a small window
box(m, "SteelDk", 2.1, 3.0, KT1 - 0.02, KT1 + 0.07, 0.08, 2.20)
box(m, "LampWarm", 2.42, 2.68, KT1 + 0.05, KT1 + 0.09, 2.30, 2.42)
window_t(m, 3.55, 0.75, 1.75, 2.65, KT1, 1, cols=1, rows=2, glass="Glazing", frame="White",
         sill="Coping", depth=0.05, ft=0.06, sill_w=0.08, extra=0.06)

# ---- single-storey rear annex behind the two-storey block (plant / stores) ------
AR0, AR1 = 4.40, 12.60
AT0, AT1 = 3.60, 7.40
box(m, "Plinth", AR0, AR1, AT0, AT1 + 0.05, 0.0, 0.55)
box(m, "Render", AR0, AR1, AT0, AT1, 0.55, 3.78)
box(m, "Coping", AR0 - 0.05, AR1 + 0.05, AT0, AT1 + 0.05, 3.78, 4.00)
box(m, "RoofWhite", AR0, AR1, AT0, AT1, 3.74, 3.90)
for a, b, c, d, h in ((5.2, 6.6, 4.6, 6.1, 0.72), (8.4, 9.6, 4.9, 6.2, 0.65), (10.4, 11.6, 4.3, 5.5, 0.75)):
    box(m, "PlantGrey", a, b, c, d, 3.90, 3.90 + h)
    box(m, "RoofDark", a + 0.08, b - 0.08, c + 0.08, d - 0.08, 3.90 + h, 3.90 + h + 0.05)
box(m, "Steel", 5.6, 11.2, 6.75, 6.95, 4.0, 4.12)                           # pipe run
box(m, "SteelDk", 7.0, 7.9, AT1 - 0.02, AT1 + 0.07, 0.08, 2.15)              # rear door
box(m, "SteelDk", 9.6, 11.0, AT1 - 0.02, AT1 + 0.06, 1.55, 2.50)             # louvre bank
for k in range(5):
    z = 1.65 + k * 0.17
    box(m, "PoleGrey", 9.68, 10.92, AT1 + 0.06, AT1 + 0.10, z, z + 0.05)
window_t(m, 5.6, 0.8, 1.8, 2.65, AT1, 1, cols=1, rows=2, glass="Glazing", frame="White",
         sill="Coping", depth=0.05, ft=0.06, sill_w=0.08, extra=0.06)

# ---- two-storey mock-Tudor block at the east end ----------------------------------
TB0, TB1 = 4.40, 16.30
TT0, TT1 = -7.00, 3.60
box(m, "Plinth", TB0, TB1, TT0 - 0.05, TT1, 0.0, 0.55)
box(m, "Render", TB0, TB1, TT0, TT1, 0.55, 3.10)
box(m, "RenderLt", TB0, TB1, TT0, TT1, 3.10, 6.20)
box(m, "Timber", TB0 - 0.04, TB1 + 0.04, TT0 - 0.06, TT0 + 0.06, 3.00, 3.22)   # bressummer rail
box(m, "Timber", TB0 - 0.04, TB1 + 0.04, TT0 - 0.06, TT0 + 0.06, 6.00, 6.20)   # wall plate
box(m, "Timber", TB0 - 0.06, TB0 + 0.04, TT0 - 0.04, TT1 + 0.04, 3.00, 3.22)
box(m, "Timber", TB1 - 0.04, TB1 + 0.06, TT0 - 0.04, TT1 + 0.04, 3.00, 3.22)
box(m, "Timber", TB0 - 0.06, TB0 + 0.04, TT0 - 0.04, TT1 + 0.04, 6.00, 6.20)
box(m, "Timber", TB1 - 0.04, TB1 + 0.06, TT0 - 0.04, TT1 + 0.04, 6.00, 6.20)
box(m, "TaupeDk", TB0 - 0.10, TB1 + 0.10, TT0 - 0.12, TT1 + 0.10, 6.18, 6.42)  # eaves fascia
# front timber studs (upper floor) and corner braces
for sc, z0, z1 in ((4.62, 3.22, 6.02), (8.30, 3.22, 6.02), (8.64, 3.22, 5.95), (10.36, 3.22, 5.95),
                   (11.42, 3.22, 5.95), (13.18, 3.22, 5.95), (13.70, 3.22, 6.02), (14.00, 3.22, 5.95),
                   (15.74, 3.22, 5.95), (16.08, 3.22, 6.02)):
    box(m, "Timber", sc - 0.075, sc + 0.075, TT0 - 0.075, TT0 + 0.02, z0, z1)
brace_t(m, "Timber", 4.74, 3.26, 5.55, 5.98, TT0 - 0.075, TT0 + 0.01, w=0.13)
brace_t(m, "Timber", 15.96, 3.26, 15.15, 5.98, TT0 - 0.075, TT0 + 0.01, w=0.13)
# upper windows (white uPVC, two-light)
for sc in (9.50, 12.30, 14.87):
    window_t(m, sc, 1.50, 3.80, 5.15, TT0, -1, cols=2, rows=2, glass="CurtainLt", frame="White",
             sill="Taupe", depth=0.06, ft=0.08, extra=0.10)
    box(m, "Glazing", sc - 0.70, sc + 0.70, TT0 - 0.035, TT0 - 0.02, 5.42, 5.86)   # transom light
# ground-floor windows with taupe surrounds
for sc, w, z0, z1 in ((9.55, 2.00, 1.05, 2.80), (12.35, 2.00, 1.05, 2.80), (14.90, 1.65, 1.05, 2.80)):
    box(m, "Taupe", sc - w / 2 - 0.16, sc - w / 2, TT0 - 0.05, TT0 + 0.02, 0.55, 2.96)
    box(m, "Taupe", sc + w / 2, sc + w / 2 + 0.16, TT0 - 0.05, TT0 + 0.02, 0.55, 2.96)
    box(m, "Taupe", sc - w / 2, sc + w / 2, TT0 - 0.05, TT0 + 0.02, 2.82, 2.96)
    box(m, "TaupeDk", sc - w / 2 - 0.02, sc + w / 2 + 0.02, TT0 - 0.07, TT0 + 0.02, 0.55, 1.00)
    window_t(m, sc, w, z0, z1, TT0, -1, cols=2, rows=3, glass="CurtainLt", frame="White",
             sill="Coping", depth=0.055, ft=0.085, extra=0.08)
# east elevation timber studs and windows
for tc, z0, z1 in ((-6.62, 3.22, 6.02), (-5.86, 3.22, 5.95), (-3.94, 3.22, 5.95), (-2.42, 3.22, 6.02),
                   (-0.58, 3.22, 5.95), (1.34, 3.22, 5.95), (3.24, 3.22, 6.02)):
    box(m, "Timber", TB1 - 0.02, TB1 + 0.075, tc - 0.075, tc + 0.075, z0, z1)
for tc in (-4.90, -1.30):
    window_s(m, tc, 1.45, 3.80, 5.15, TB1, 1, cols=2, rows=2, glass="CurtainLt", frame="White",
             sill="Taupe", depth=0.06, ft=0.08, extra=0.10)
for tc, w in ((-4.60, 1.80), (-1.20, 1.50)):
    box(m, "Taupe", TB1 - 0.02, TB1 + 0.05, tc - w / 2 - 0.15, tc - w / 2, 0.55, 2.96)
    box(m, "Taupe", TB1 - 0.02, TB1 + 0.05, tc + w / 2, tc + w / 2 + 0.15, 0.55, 2.96)
    box(m, "Taupe", TB1 - 0.02, TB1 + 0.05, tc - w / 2, tc + w / 2, 2.82, 2.96)
    window_s(m, tc, w, 1.05, 2.80, TB1, 1, cols=2, rows=3, glass="CurtainLt", frame="White",
             sill="Coping", depth=0.055, ft=0.085, extra=0.08)
box(m, "PoleGrey", TB1 + 0.02, TB1 + 0.10, 3.30, 3.42, 0.12, 6.2)               # downpipe
# rear studs of the timber upper storey above the annex roof
for sc in [4.75 + 0.78 * k for k in range(11)]:
    box(m, "Timber", sc - 0.07, sc + 0.07, TT1 - 0.02, TT1 + 0.06, 4.03, 6.02)
# hipped dark brown tile roof, ridge along s, with ridge cap
hip_roof(m, "RoofBrown", TB0 - 0.42, TB1 + 0.42, TT0 - 0.42, TT1 + 0.28, 8.10, 13.20, -1.90, 6.42, 9.05)
box(m, "RoofBrownR", 8.06, 13.24, -2.01, -1.79, 9.00, 9.13)
box(m, "TaupeDk", TB0 - 0.46, TB0 - 0.36, TT0 - 0.46, TT1 + 0.30, 6.22, 6.42)
box(m, "TaupeDk", TB1 + 0.36, TB1 + 0.46, TT0 - 0.46, TT1 + 0.30, 6.22, 6.42)
# tall cream chimney stack at the west end of the ridge with two pots
box(m, "ChimCream", 7.85, 8.95, -2.55, -1.75, 7.80, 10.40)
box(m, "Coping", 7.77, 9.03, -2.63, -1.67, 10.40, 10.58)
for s in (8.12, 8.42):
    box(m, "ChimPot", s, s + 0.26, -2.28, -2.02, 10.58, 10.98)
    box(m, "ChimPot", s - 0.03, s + 0.29, -2.31, -1.99, 10.95, 11.03)

# ---- projecting gabled entrance porch, sign, lantern and clickable doors ----------
box(m, "Paving", 5.40, 7.80, -8.20, -7.00, 0.0, 0.10)
box(m, "PavingLt", 5.22, 7.98, -8.56, -8.20, 0.0, 0.055)
for a, b in ((5.40, 5.58), (7.62, 7.80)):
    box(m, "Render", a, b, -8.12, -7.00, 0.10, 3.05)
    box(m, "Taupe", a - 0.02, b + 0.02, -8.14, -7.00, 0.55, 0.98)
    box(m, "Timber", a, b, -8.20, -8.02, 0.10, 3.05)
# gable roof of the porch (ridge along t) with cream and timber gable front
gable_roof(m, "RoofBrown", 5.06, 8.14, -8.52, -6.90, 6.60, 3.00, 4.72)
tri_prism(m, "RenderLt", [(5.55, 3.06), (7.65, 3.06), (6.60, 4.42)], -8.57, -8.51)
box(m, "Timber", 6.53, 6.67, -8.605, -8.555, 3.06, 4.42)
brace_t(m, "Timber", 5.98, 3.14, 6.53, 4.08, -8.605, -8.555, w=0.12)
brace_t(m, "Timber", 7.22, 3.14, 6.67, 4.08, -8.605, -8.555, w=0.12)
brace_t(m, "TimberDk", 5.02, 2.96, 6.68, 4.84, -8.62, -8.52, w=0.18)   # bargeboards
brace_t(m, "TimberDk", 8.18, 2.96, 6.52, 4.84, -8.62, -8.52, w=0.18)
box(m, "TaupeDk", 5.04, 5.14, -8.52, -6.90, 2.92, 3.04)
box(m, "TaupeDk", 8.06, 8.16, -8.52, -6.90, 2.92, 3.04)
# small "HOME OF THE ROAST" board on the porch gable
box(m, "SignWhite", 5.74, 7.46, -8.645, -8.595, 3.38, 3.72)
t_text_t(m, "SignRed", "HOME OF THE ROAST", 6.60, 3.55, 0.118, -8.66, -8.645)
# hanging lantern
box(m, "Iron", 6.57, 6.63, -8.52, -8.20, 2.60, 2.66)
box(m, "Iron", 6.46, 6.74, -8.42, -8.14, 2.52, 2.58)
box(m, "Iron", 6.47, 6.73, -8.41, -8.15, 2.20, 2.26)
box(m, "LampWarm", 6.50, 6.70, -8.38, -8.18, 2.26, 2.52)
for a, b in ((6.47, 6.51), (6.69, 6.73)):
    for c, d in ((-8.41, -8.37), (-8.19, -8.15)):
        box(m, "Iron", a, b, c, d, 2.26, 2.52)
# red "TOBY CARVERY" box sign above the porch (white border, white block lettering)
box(m, "SignRedDk", 5.28, 7.92, -7.10, -7.00, 4.52, 6.08)
box(m, "SignRed", 5.32, 7.88, -7.15, -7.06, 4.56, 6.04)
for a, b, c, d in ((5.32, 7.88, 5.98, 6.04), (5.32, 7.88, 4.56, 4.62), (5.32, 5.38, 4.62, 5.98),
                   (7.82, 7.88, 4.62, 5.98)):
    box(m, "SignWhite", a, b, -7.16, -7.14, c, d)
t_text_t(m, "SignWhite", "TOBY", 6.60, 5.52, 0.50, -7.165, -7.14)
t_text_t(m, "SignWhite", "CARVERY", 6.60, 4.88, 0.26, -7.165, -7.14)

# CLICKABLE ENTRANCE: glowing portal frame and bright blue glass doors (TBY_Enter*)
box(m, "EnterGlow", 5.52, 7.68, -8.33, -8.04, 2.56, 2.86)            # header beam
box(m, "EnterGlow", 5.52, 5.80, -8.33, -8.04, 0.10, 2.56)            # left pier
box(m, "EnterGlow", 7.40, 7.68, -8.33, -8.04, 0.10, 2.56)            # right pier
box(m, "EnterGlow", 5.52, 7.68, -8.42, -8.04, 0.08, 0.18)            # threshold plinth
box(m, "EnterGlow", 5.80, 7.40, -8.30, -8.20, 2.44, 2.56)            # transom strip
box(m, "EnterGlass", 5.82, 6.58, -8.26, -8.13, 0.18, 2.44)           # left door leaf
box(m, "EnterGlass", 6.62, 7.38, -8.26, -8.13, 0.18, 2.44)           # right door leaf
box(m, "EnterGlow", 6.58, 6.62, -8.29, -8.11, 0.18, 2.44)            # meeting stile
box(m, "EnterGlass", 5.96, 6.48, -8.285, -8.26, 0.95, 2.10)          # glass sheen
box(m, "EnterGlass", 6.72, 7.24, -8.285, -8.26, 0.95, 2.10)
box(m, "EnterGlow", 5.88, 6.52, -8.29, -8.26, 1.10, 1.16)            # push bars
box(m, "EnterGlow", 6.68, 7.32, -8.29, -8.26, 1.10, 1.16)

# ---- terrace: dark grey picket fence with a gap at the porch, red banner --------
FT = -8.80
def fence_run(sa, sb, t=FT, h=1.02):
    n = max(1, int(round((sb - sa) / 0.19)))
    for k in range(n + 1):
        s = sa + (sb - sa) * k / n
        box(m, "FenceGrey", s - 0.045, s + 0.045, t - 0.025, t + 0.025, 0.075, h - 0.11)
        top = [(s - 0.045, t - 0.025, h - 0.11), (s + 0.045, t - 0.025, h - 0.11),
               (s + 0.045, t + 0.025, h - 0.11), (s - 0.045, t + 0.025, h - 0.11),
               (s, t - 0.025, h), (s, t + 0.025, h)]
        m.solid("FenceGrey", top, [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
    for z in (0.26, 0.72):
        box(m, "FenceGreyD", sa, sb, t + 0.025, t + 0.06, z, z + 0.075)
        box(m, "FenceGreyD", sa, sb, t - 0.06, t - 0.025, z, z + 0.075)
    for s in (sa, sb):
        box(m, "FenceGreyD", s - 0.07, s + 0.07, t - 0.07, t + 0.07, 0.08, h + 0.10)
        box(m, "FenceGreyD", s - 0.09, s + 0.09, t - 0.09, t + 0.09, h + 0.10, h + 0.15)

fence_run(-16.55, 4.95)
fence_run(8.25, 10.95)
fence_run(15.55, 16.65)
# red banner tied to the fence in front of the west wing
box(m, "SignRed", -12.0, -8.1, FT - 0.085, FT - 0.055, 0.30, 0.98)
for s in (-12.0, -8.1):
    box(m, "SignRedDk", s - 0.04, s + 0.04, FT - 0.095, FT - 0.04, 0.24, 1.04)
t_text_t(m, "SignWhite", "HOME OF THE ROAST", -10.05, 0.76, 0.19, FT - 0.10, FT - 0.085)
t_text_t(m, "SignWhite", "TOBY CARVERY", -10.05, 0.48, 0.15, FT - 0.10, FT - 0.085)

# ---- picnic tables and parasols on the terrace in front of the east block -------
def picnic(s, t, a=0.0, parasol=None):
    c, sn = math.cos(a), math.sin(a)
    def P(u, v):
        return s + u * c - v * sn, t + u * sn + v * c
    def rotbox(mat, u0, u1, v0, v1, z0, z1):
        pts = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
        m.prism(mat, pts, z0, z1)
    for v in (-0.62, -0.12, 0.12, 0.62):
        rotbox("TableWood", -0.46, 0.46, v - 0.085, v + 0.085, 0.42, 0.47)
    rotbox("TableWood", -0.52, 0.52, -0.36, 0.36, 0.70, 0.745)
    for u in (-0.36, 0.36):
        rotbox("TableWood", u - 0.05, u + 0.05, -0.55, 0.55, 0.0, 0.70)
        rotbox("TableWood", u - 0.06, u + 0.06, -0.30, 0.30, 0.47, 0.70)
    rotbox("TableWood", -0.42, 0.42, -0.035, 0.035, 0.12, 0.70)
    if parasol:
        rotbox("Iron", -0.03, 0.03, -0.03, 0.03, 0.745, 2.42)
        rotbox("Iron", -0.20, 0.20, -0.20, 0.20, 0.745, 0.80)
        ring = [(P(1.10 * math.cos(k * math.pi / 4), 1.10 * math.sin(k * math.pi / 4))[0],
                 P(1.10 * math.cos(k * math.pi / 4), 1.10 * math.sin(k * math.pi / 4))[1], 2.06)
                for k in range(8)]
        m.cone(parasol, ring, (s, t, 2.46))
        ring2 = [(P(0.30 * math.cos(k * math.pi / 4 + 0.4), 0.30 * math.sin(k * math.pi / 4 + 0.4))[0],
                  P(0.30 * math.cos(k * math.pi / 4 + 0.4), 0.30 * math.sin(k * math.pi / 4 + 0.4))[1], 2.46)
                 for k in range(8)]
        m.cone(parasol, ring2, (s, t, 2.50))

picnic(11.9, -8.02, 0.0, parasol=None)
picnic(14.8, -8.00, 0.06, parasol="ParasolRed")
picnic(9.95, -7.62, -0.25, parasol="ParasolWhite")

# hanging baskets on brackets along the mock-Tudor front
for s in (9.55, 12.35, 14.90):
    box(m, "Iron", s - 0.02, s + 0.02, -7.48, -7.0, 3.02, 3.06)
    box(m, "Iron", s - 0.015, s + 0.015, -7.47, -7.43, 2.80, 3.05)
    m.loft("Iron", [(s + 0.20 * math.cos(k * math.pi / 2), -7.44 + 0.20 * math.sin(k * math.pi / 2), 2.86)
                    for k in range(4)],
           [(s + 0.14 * math.cos(k * math.pi / 2), -7.44 + 0.14 * math.sin(k * math.pi / 2), 2.60)
            for k in range(4)])
    m.solid("Leaf", [(s + 0.21 * math.cos(k * math.pi / 3), -7.44 + 0.21 * math.sin(k * math.pi / 3), 2.68)
                     for k in range(6)] + [(s, -7.44, 2.40)],
            [(k, (k + 1) % 6, 6) for k in range(6)] + [tuple(range(5, -1, -1))])
    for k in range(5):
        a = k * 1.26
        box(m, "Flower" if k % 2 else "FlowerYel", s + 0.19 * math.cos(a) - 0.045, s + 0.19 * math.cos(a) + 0.045,
            -7.44 + 0.19 * math.sin(a) - 0.045, -7.44 + 0.19 * math.sin(a) + 0.045, 2.60, 2.74)

# ---- totem sign on the east corner, facing the road --------------------------------
TS, TT = 16.20, -8.12
for ds in (-0.42, 0.42):
    box(m, "SteelDk", TS + ds - 0.07, TS + ds + 0.07, TT - 0.07, TT + 0.07, 0.085, 1.55)
box(m, "SignWhite", TS - 0.86, TS + 0.86, TT - 0.10, TT + 0.10, 1.48, 4.42)
box(m, "Steel", TS - 0.90, TS + 0.90, TT - 0.125, TT - 0.10, 4.38, 4.50)
box(m, "Steel", TS - 0.90, TS + 0.90, TT - 0.125, TT - 0.10, 1.42, 1.54)
box(m, "SignRed", TS - 0.80, TS + 0.80, TT - 0.155, TT - 0.10, 3.12, 4.30)
t_text_t(m, "SignWhite", "TOBY", TS, 4.00, 0.46, TT - 0.175, TT - 0.155)
t_text_t(m, "SignWhite", "CARVERY", TS, 3.38, 0.225, TT - 0.175, TT - 0.155)
# round logo disc in the s-z plane (white disc with red ring) centred at z = 2.55
for r, mat, d in ((0.50, "SignRedDk", 0.035), (0.44, "SignWhite", 0.05), (0.29, "SignRed", 0.06)):
    ring_lo = [(TS + r * math.cos(k * math.pi / 12), TT - d, 2.55 + r * math.sin(k * math.pi / 12)) for k in range(24)]
    ring_hi = [(p[0], TT - 0.10, p[2]) for p in ring_lo]
    m.loft(mat, ring_lo, ring_hi)
# lower panel: "Thank you for visiting"
box(m, "CreamPaint", TS - 0.74, TS + 0.74, TT - 0.14, TT - 0.10, 1.58, 2.04)
t_text_t(m, "SignRedDk", "THANK YOU", TS, 1.90, 0.165, TT - 0.16, TT - 0.14)
t_text_t(m, "SignRedDk", "FOR VISITING", TS, 1.70, 0.14, TT - 0.16, TT - 0.14)
# small post-mounted car-park direction sign beside the lane entrance
box(m, "SteelDk", -16.55, -16.45, 2.30, 2.40, 0.05, 2.10)
box(m, "SignRed", -16.95, -16.05, 2.33, 2.37, 1.70, 2.06)
t_text_t(m, "SignWhite", "CAR PARK", -16.50, 1.88, 0.14, 2.315, 2.33)

# ---- rear yard: brown fence, bin store, wheelie bins, pole, plant ------------------
def rear_fence(sa, sb, t, h=1.85):
    n = max(1, int(round((sb - sa) / 0.17)))
    for k in range(n + 1):
        s = sa + (sb - sa) * k / n
        box(m, "FenceBrown", s - 0.075, s + 0.075, t - 0.02, t + 0.02, 0.05, h - 0.07)
        box(m, "FenceBrownD", s - 0.075, s + 0.075, t + 0.02, t + 0.04, 0.05, h - 0.07)
        box(m, "FenceBrown", s - 0.075, s + 0.075, t - 0.02, t + 0.02, h - 0.07, h)
    for z in (0.42, 1.42):
        box(m, "FenceBrownD", sa, sb, t - 0.055, t - 0.02, z, z + 0.09)
        box(m, "FenceBrownD", sa, sb, t + 0.02, t + 0.055, z, z + 0.09)

rear_fence(-16.55, -2.0, 8.70)
rear_fence(4.4, 16.6, 8.70)
# rear gate posts and slatted gate between -2.0 and 4.4 (closed)
for s in (-2.0, 4.4):
    box(m, "FenceBrownD", s - 0.10, s + 0.10, 8.62, 8.80, 0.05, 2.02)
    box(m, "FenceBrownD", s - 0.13, s + 0.13, 8.60, 8.82, 2.02, 2.12)
for k in range(20):
    s = -1.8 + k * 0.305
    box(m, "FenceBrown", s, s + 0.24, 8.69, 8.74, 0.12, 1.72)
for z in (0.32, 1.52):
    box(m, "FenceBrownD", -1.86, 4.26, 8.74, 8.78, z, z + 0.11)

# wheelie bins against the rear wall of the west range
def wheelie(s, t, mat="BinRed", lid="BinLid"):
    box(m, mat, s - 0.29, s + 0.29, t - 0.32, t + 0.32, 0.14, 0.98)
    box(m, mat, s - 0.31, s + 0.31, t - 0.36, t + 0.36, 0.98, 1.06)
    box(m, lid, s - 0.27, s + 0.27, t - 0.34, t + 0.36, 1.06, 1.12)
    box(m, "BinLid", s - 0.05, s + 0.05, t + 0.34, t + 0.39, 1.00, 1.10)
    for ds in (-0.24, 0.24):
        m.loft("Iron", [(s + ds - 0.04, t - 0.34, 0.13), (s + ds + 0.04, t - 0.34, 0.13),
                        (s + ds + 0.04, t - 0.26, 0.13), (s + ds - 0.04, t - 0.26, 0.13)],
               [(s + ds - 0.04, t - 0.34, 0.07), (s + ds + 0.04, t - 0.34, 0.07),
                (s + ds + 0.04, t - 0.26, 0.07), (s + ds - 0.04, t - 0.26, 0.07)])

for s, mt, ld in ((6.65, "BinGreen", "BinGreen"), (7.45, "BinRed", "BinLid"), (-0.95, "BinRed", "BinLid"),
                  (0.35, "BinRed", "BinLid"), (1.55, "BinRed", "BinLid")):
    wheelie(s, 7.85, mt, ld)

# dark brown metal-clad bin / plant store with roof railings, north-east of the yard
SB0, SB1, ST0, ST1 = 9.6, 13.6, 7.65, 8.78
box(m, "StoreBrown", SB0, SB1, ST0, ST1, 0.05, 2.30)
box(m, "StoreDark", SB0 - 0.05, SB1 + 0.05, ST0 - 0.05, ST1 + 0.05, 2.30, 2.40)
for s in [SB0 + 0.62 * k for k in range(7)]:
    box(m, "StoreDark", s - 0.025, s + 0.025, ST0 - 0.03, ST0 + 0.005, 0.08, 2.30)
for z in (0.65, 1.45):
    box(m, "StoreDark", SB0, SB1, ST0 - 0.035, ST0, z, z + 0.05)
# roof railing
box(m, "StoreDark", SB0, SB1, ST0, ST0 + 0.06, 2.86, 2.94)
for s in [SB0 + 0.5 * k for k in range(9)]:
    box(m, "StoreDark", s - 0.025, s + 0.025, ST0 + 0.005, ST0 + 0.05, 2.40, 2.86)
for s in (SB0, SB1 - 0.05):
    box(m, "StoreDark", s, s + 0.05, ST0, ST1, 2.86, 2.94)
    box(m, "StoreDark", s, s + 0.05, ST0, ST0 + 0.05, 2.40, 2.86)
    box(m, "StoreDark", s, s + 0.05, ST1 - 0.05, ST1, 2.40, 2.86)
box(m, "StoreDark", SB0, SB1, ST1 - 0.05, ST1, 2.86, 2.94)
for s in (SB0 + 2.05,):
    box(m, "StoreDark", s - 0.025, s + 0.025, ST1 - 0.05, ST1, 2.40, 2.86)
# two red bins tucked beside the store
wheelie(14.5, 8.38)

# tall grey lamp / CCTV pole in the middle of the rear yard, with lamp head and camera
PS, PT = -3.35, 8.20
m.loft("PoleGrey", [(PS + 0.09 * math.cos(k * math.pi / 3), PT + 0.09 * math.sin(k * math.pi / 3), 0.04) for k in range(6)],
       [(PS + 0.065 * math.cos(k * math.pi / 3), PT + 0.065 * math.sin(k * math.pi / 3), 7.60) for k in range(6)])
box(m, "PoleGrey", PS - 0.16, PS + 0.16, PT - 0.16, PT + 0.16, 0.04, 0.36)
brace_s(m, "PoleGrey", PT, 7.50, PT - 0.85, 7.72, PS - 0.04, PS + 0.04, w=0.08)
box(m, "SteelDk", PS - 0.15, PS + 0.15, PT - 1.05, PT - 0.62, 7.64, 7.78)
box(m, "Lamp", PS - 0.12, PS + 0.12, PT - 1.01, PT - 0.66, 7.60, 7.645)
box(m, "White", PS - 0.07, PS + 0.07, PT + 0.07, PT + 0.28, 4.15, 4.27)
box(m, "Iron", PS - 0.05, PS + 0.05, PT + 0.26, PT + 0.36, 4.10, 4.24)

# ====================================================================== INTERIOR
st = Model(MATS)
FZ = 0.15            # finished floor level
WZ = 3.35            # top of the tall cutaway walls


def tiles(md, s0, s1, t0, t1, ns, nt, m1, m2, z0, z1):
    ds, dt = (s1 - s0) / ns, (t1 - t0) / nt
    for i in range(ns):
        for j in range(nt):
            md.box(m1 if (i + j) % 2 == 0 else m2, s0 + i * ds, s0 + (i + 1) * ds,
                   t0 + j * dt, t0 + (j + 1) * dt, z0, z1)


# ---- cut base slab and finished floors (L-shaped ground floor) ---------------------
foot = [(-15.72, -7.36), (16.12, -7.36), (16.12, 3.52), (4.32, 3.52), (4.32, 7.34), (-15.72, 7.34)]
st.prism("WineDk", foot, 0.0, 0.12)
# oak plank floor in the west wing (planks run along s, random tone variation)
st.box("FloorWoodDk", -15.72, 4.32, -7.36, 7.34, 0.12, FZ)
nt = 46
for j in range(46):
    t0 = -7.34 + j * (7.30 + 7.34) / nt
    t1 = t0 + (7.30 + 7.34) / nt + 0.004
    h = rnd(j * 7 + 3) % 4
    k2 = rnd(j * 13 + 5) % 5
    tone = "FloorWood" if h else "TableDark"
    if k2 == 0:
        tone = "FloorWoodDk"
    # planks stop at the servery tile apron and the east carpet
    if t1 < 4.50:
        st.box(tone, -15.70, 4.20, t0, t1, FZ, FZ + 0.008)
    else:
        st.box(tone, -15.70, -9.60, t0, t1, FZ, FZ + 0.008)
        st.box(tone, 2.50, 4.20, t0, t1, FZ, FZ + 0.008)
# stone tiles in the carvery queue apron
tiles(st, -9.60, 2.50, 4.50, 7.10, 16, 7, "FloorTile", "FloorTileDk", FZ, FZ + 0.008)
st.box("Brass", -9.64, 2.54, 4.46, 4.50, FZ - 0.01, FZ + 0.016)
st.box("Brass", -9.60, -9.56, 4.50, 7.10, FZ - 0.01, FZ + 0.016)
st.box("Brass", 2.46, 2.50, 4.50, 7.10, FZ - 0.01, FZ + 0.016)

# red patterned carpet in the east dining room
st.box("CarpetRed", 4.32, 16.10, -7.34, 3.30, 0.12, FZ)
st.box("Brass", 4.22, 4.34, -7.34, 3.30, 0.12, FZ + 0.018)
# gold border lines and diamond motifs on the carpet
for tt in (-6.72, 2.72):
    st.box("CarpetGold", 8.55, 15.72, tt - 0.045, tt + 0.045, FZ, FZ + 0.004)
for ss in (8.55, 15.72):
    st.box("CarpetGold", ss - 0.045, ss + 0.045, -6.72, 2.72, FZ, FZ + 0.004)
for i, ss in enumerate((10.0, 11.7, 13.4, 15.1)):
    for tt in (-5.4, -3.7, -2.1, -0.5, 1.1):
        k = 0.42
        st.prism("CarpetGold", [(ss - k, tt), (ss, tt - k), (ss + k, tt), (ss, tt + k)], FZ, FZ + 0.0035)
        st.prism("CarpetRed", [(ss - k * 0.55, tt), (ss, tt - k * 0.55), (ss + k * 0.55, tt), (ss, tt + k * 0.55)],
                 FZ + 0.003, FZ + 0.005)
        st.prism("CarpetGold", [(ss - 0.07, tt), (ss, tt - 0.07), (ss + 0.07, tt), (ss, tt + 0.07)], FZ + 0.004, FZ + 0.006)

# tiled entrance lobby
tiles(st, 5.58, 8.28, -7.22, -4.98, 9, 7, "FloorTile", "FloorTileDk", FZ, FZ + 0.006)
st.box("Brass", 5.58, 8.28, -5.04, -4.96, FZ, FZ + 0.018)
st.box("Brass", 5.54, 5.60, -7.22, -4.98, FZ, FZ + 0.018)
st.box("Brass", 8.26, 8.32, -7.22, -4.98, FZ, FZ + 0.018)
# coir mat just inside the exit doors
st.box("OakDark", 6.25, 7.65, -7.06, -6.42, FZ + 0.004, FZ + 0.024)
st.box("SignRedDk", 6.36, 7.54, -6.96, -6.52, FZ + 0.02, FZ + 0.03)


# ---- low cutaway walls on the camera side (front, bay hints, east end) -----------
def low_wall(s0, s1, t0, t1, h=0.88, cap="TaupeDk", body="Wine"):
    st.box(body, s0, s1, t0, t1, 0.08, h - 0.07)
    st.box(cap, s0 - 0.02, s1 + 0.02, t0 - 0.02, t1 + 0.02, h - 0.07, h)


low_wall(-15.78, 4.36, -7.38, -7.12)
low_wall(4.36, 5.86, -7.38, -7.12)
low_wall(8.04, 16.16, -7.38, -7.12)
low_wall(15.90, 16.16, -7.38, 3.56)                      # east side, cut low
# projecting bay fronts on the cut wall (echo the four front bays)
for sc in (-13.4, -9.2, -5.0, -0.8):
    st.box("Taupe", sc - 1.28, sc + 1.28, -7.74, -7.36, 0.08, 0.70)
    st.box("Plinth", sc - 1.34, sc + 1.34, -7.80, -7.36, 0.08, 0.20)
    st.box("Coping", sc - 1.36, sc + 1.36, -7.82, -7.34, 0.70, 0.80)
    st.box("TaupeDk", sc - 1.20, sc + 1.20, -7.77, -7.74, 0.24, 0.66)
    # taupe pilaster stubs rising above the cut line
    for a in (sc - 1.36, sc + 1.22):
        st.box("Taupe", a, a + 0.14, -7.80, -7.44, 0.70, 1.02)
for sc in (9.55, 12.35):
    st.box("Taupe", sc - 0.95, sc + 0.95, -7.72, -7.36, 0.08, 0.70)
    st.box("Coping", sc - 1.03, sc + 1.03, -7.80, -7.34, 0.70, 0.80)
    st.box("Plinth", sc - 1.0, sc + 1.0, -7.76, -7.36, 0.08, 0.20)
# tall brick pier stubs framing the lobby portal in the cut frontage
for a in (5.42, 8.18):
    st.box("Taupe", a, a + 0.30, -7.66, -7.36, 0.08, 0.88)
    st.box("TaupeDk", a - 0.03, a + 0.33, -7.70, -7.34, 0.80, 0.90)

# ---- clickable exit portal at the lobby doorway (TBY_ExitGlow / TBY_ExitGlass) ----
PX0, PX1 = 5.86, 8.04
PT0, PT1 = -7.36, -7.10
st.box("ExitGlow", PX0, PX0 + 0.22, PT0 - 0.03, PT1, FZ - 0.05, 2.48)          # left pier
st.box("ExitGlow", PX1 - 0.22, PX1, PT0 - 0.03, PT1, FZ - 0.05, 2.48)          # right pier
st.box("ExitGlow", PX0, PX1, PT0 - 0.03, PT1, 2.48, 2.78)                      # header
st.box("ExitGlow", PX0 + 0.22, PX1 - 0.22, PT0 - 0.01, PT1, 2.34, 2.48)        # transom
st.box("ExitGlow", PX0 - 0.02, PX1 + 0.02, PT0 - 0.06, PT1 + 0.02, 0.06, 0.20) # threshold
st.box("ExitGlow", PX0 + 0.22, PX1 - 0.22, PT0 - 0.04, PT1, 0.20, 0.28)        # kick plate
st.box("ExitGlass", PX0 + 0.28, 6.93, -7.29, -7.17, 0.28, 2.34)                # left leaf
st.box("ExitGlass", 6.97, PX1 - 0.28, -7.29, -7.17, 0.28, 2.34)                # right leaf
st.box("ExitGlow", 6.93, 6.97, -7.31, -7.15, 0.20, 2.34)                       # meeting stile
st.box("ExitGlow", 6.62, 6.64, -7.325, -7.295, 0.92, 1.44)                     # pull handles
st.box("ExitGlow", 7.26, 7.28, -7.325, -7.295, 0.92, 1.44)
st.box("ExitGlass", PX0 + 0.42, 6.86, -7.30, -7.29, 0.95, 2.10)                # glass sheen
st.box("ExitGlass", 7.04, PX1 - 0.42, -7.30, -7.29, 0.95, 2.10)
st.box("ExitGlow", 6.55, 7.35, -7.33, -7.285, 1.08, 1.15)                      # push bar
# lobby name board above the header on the cut face
st.box("OakDark", 6.10, 7.80, -7.42, -7.40, 2.86, 3.16)
t_text_t(st, "ChalkLt", "TOBY CARVERY", 6.95, 3.01, 0.135, -7.44, -7.42)

# ---- tall cutaway walls with burgundy walls, cream dado panelling and cornice -------
def wall_caps():
    for a, b, c, d in ((-15.98, 4.36, 7.10, 7.36), (-15.98, -15.72, -7.36, 7.36),
                       (4.08, 4.34, 3.28, 7.36), (4.08, 16.14, 3.28, 3.54)):
        st.box("TaupeDk", a - 0.01, b + 0.01, c - 0.01, d + 0.01, WZ, WZ + 0.05)


# rear wall of the west wing (t = 7.10 face, inward = -t)
st.box("Wine", -15.72, 4.32, 7.10, 7.34, 0.08, WZ)
for s0, s1 in ((-15.72, -9.42), (2.62, 4.32)):
    st.box("Dado", s0, s1, 7.055, 7.10, FZ, 0.95)
    st.box("CreamPaint", s0, s1, 7.03, 7.10, FZ, 0.30)
    st.box("CreamPaint", s0, s1, 6.995, 7.10, 0.285, 0.325)
    st.box("CreamPaint", s0, s1, 7.015, 7.10, 0.95, 1.035)
    st.box("CreamPaint", s0, s1, 6.99, 7.10, WZ - 0.16, WZ)
    st.box("CreamPaint", s0, s1, 7.025, 7.10, WZ - 0.22, WZ - 0.16)
    n = max(1, int(round((s1 - s0) / 0.82)))
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        if s0 + 0.05 < s < s1 - 0.05:
            st.box("CreamPaint", s - 0.028, s + 0.028, 7.04, 7.055, 0.33, 0.94)
# rear wall of the east room (t = 3.28 face, inward = -t)
st.box("Wine", 4.08, 16.12, 3.28, 3.52, 0.08, WZ)
st.box("Dado", 4.34, 16.10, 3.235, 3.28, FZ, 0.95)
st.box("CreamPaint", 4.32, 16.10, 3.21, 3.28, FZ, 0.30)
st.box("CreamPaint", 4.32, 16.10, 3.175, 3.28, 0.285, 0.325)
st.box("CreamPaint", 4.32, 16.10, 3.195, 3.28, 0.95, 1.035)
st.box("CreamPaint", 4.32, 16.10, 3.17, 3.28, WZ - 0.16, WZ)
st.box("CreamPaint", 4.32, 16.10, 3.205, 3.28, WZ - 0.22, WZ - 0.16)
for k in range(15):
    s = 4.34 + k * 0.82
    if s < 16.02:
        st.box("CreamPaint", s - 0.028, s + 0.028, 3.22, 3.235, 0.33, 0.94)
# step wall facing the west wing (s = 4.08 face, inward = -s)
st.box("Wine", 4.08, 4.32, 3.28, 7.34, 0.08, WZ)
st.box("Dado", 4.035, 4.08, 3.52, 7.10, FZ, 0.95)
st.box("CreamPaint", 4.01, 4.08, 3.52, 7.10, FZ, 0.30)
st.box("CreamPaint", 4.01, 4.08, 3.52, 7.10, 0.285, 0.325)
st.box("CreamPaint", 3.995, 4.08, 3.52, 7.10, 0.95, 1.035)
st.box("CreamPaint", 3.97, 4.08, 3.52, 7.10, WZ - 0.16, WZ)
st.box("CreamPaint", 4.005, 4.08, 3.52, 7.10, WZ - 0.22, WZ - 0.16)
for tc in (3.56, 4.40, 5.28, 6.14, 7.06):
    st.box("CreamPaint", 4.02, 4.035, tc - 0.028, tc + 0.028, 0.33, 0.94)
# west wall (s = -15.72 face, inward = +s)
st.box("Wine", -15.96, -15.72, -7.36, 7.34, 0.08, WZ)
st.box("Dado", -15.72, -15.675, -7.34, 7.32, FZ, 0.95)
st.box("CreamPaint", -15.72, -15.65, -7.34, 7.32, FZ, 0.30)
st.box("CreamPaint", -15.72, -15.615, -7.34, 7.32, 0.285, 0.325)
st.box("CreamPaint", -15.72, -15.635, -7.34, 7.32, 0.95, 1.035)
st.box("CreamPaint", -15.72, -15.61, -7.34, 7.32, WZ - 0.16, WZ)
st.box("CreamPaint", -15.72, -15.645, -7.34, 7.32, WZ - 0.22, WZ - 0.16)
for k in range(18):
    t = -7.30 + k * 0.84
    st.box("CreamPaint", -15.69, -15.675, t - 0.028, t + 0.028, 0.33, 0.94)
wall_caps()
# high windows on the west wall with white frames, glazing and pale curtains
for tc, w in ((-4.55, 1.35), (-1.35, 1.35)):
    st.box("Glazing", -15.72, -15.685, tc - w / 2, tc + w / 2, 1.22, 2.72)
    for a, b, c, d in ((tc - w / 2, tc - w / 2 + 0.09, 1.22, 2.72), (tc + w / 2 - 0.09, tc + w / 2, 1.22, 2.72),
                       (tc - w / 2 + 0.09, tc + w / 2 - 0.09, 2.63, 2.72), (tc - w / 2 + 0.09, tc + w / 2 - 0.09, 1.22, 1.31)):
        st.box("White", -15.72, -15.655, a, b, c, d)
    st.box("White", -15.72, -15.655, tc - 0.035, tc + 0.035, 1.31, 2.63)
    st.box("White", -15.72, -15.655, tc - w / 2 + 0.09, tc + w / 2 - 0.09, 1.94, 2.0)
    st.box("CurtainLt", -15.70, -15.675, tc - w / 2 + 0.10, tc - w / 2 + 0.32, 1.32, 2.62)
    st.box("CurtainLt", -15.70, -15.675, tc + w / 2 - 0.32, tc + w / 2 - 0.10, 1.32, 2.62)
    st.box("CreamPaint", -15.72, -15.60, tc - w / 2 - 0.14, tc + w / 2 + 0.14, 1.14, 1.22)
    st.box("WineDk", -15.72, -15.61, tc - w / 2 - 0.14, tc + w / 2 + 0.14, 2.72, 2.84)

# door to the kitchen / toilets in the step wall
st.box("BarWoodDk", 4.02, 4.08, 4.86, 5.86, FZ, 2.30)
st.box("CreamPaint", 4.00, 4.08, 4.92, 5.80, FZ, 2.24)
st.box("Dado", 3.985, 4.00, 4.98, 5.74, FZ, 1.22)
st.box("CreamPaint", 3.98, 4.00, 4.98, 5.74, 0.92, 0.99)
st.box("CreamPaint", 3.98, 4.00, 5.32, 5.40, 0.30, 0.92)
st.box("Brass", 3.955, 3.98, 4.96, 5.03, 1.04, 1.10)
st.box("OakDark", 3.995, 4.08, 4.78, 4.86, FZ, 2.38)
st.box("OakDark", 3.995, 4.08, 5.86, 5.94, FZ, 2.38)
st.box("OakDark", 3.995, 4.08, 4.86, 5.86, 2.30, 2.38)
# blank sign plates on the step wall beside the door
st.box("PlinthDk", 4.055, 4.08, 4.70, 4.82, 2.54, 2.72)
st.box("PlinthDk", 4.055, 4.08, 4.86, 4.98, 2.54, 2.72)

# ---- CARVERY SERVERY along the rear wall of the west wing -------------------------
SA0, SC0, SC1 = -9.42, -8.95, 2.15
# cream tiled splashback with brown borders and a cornice trim
st.box("TileCream", -9.42, 2.62, 7.05, 7.10, FZ, 2.42)
for z0, z1, mt in ((0.95, 1.09, "TileBrown"), (2.26, 2.40, "TileBrown")):
    st.box(mt, -9.42, 2.62, 7.035, 7.05, z0, z1)
for k in range(13):
    s = -9.26 + k * 0.98
    if s < 2.60:
        st.box("TileBrown", s - 0.03, s + 0.03, 7.04, 7.05, 0.95, 1.09)
st.box("CounterTop", -9.46, 2.66, 7.025, 7.10, 2.40, 2.48)
st.box("BarWoodDk", -9.46, 2.66, 7.02, 7.10, 2.48, 2.53)

# back counter (hot cupboard / plate station) against the tiled wall
st.box("CounterRed", SC0, SC1, 6.50, 7.06, 0.10, 0.92)
st.box("Steel", SC0 - 0.05, SC1 + 0.05, 6.44, 7.07, 0.92, 0.985)
st.box("BarWoodDk", SC0, SC1, 6.47, 6.50, 0.86, 0.92)
st.box("BarWoodDk", SC0, SC1, 6.47, 6.50, 0.14, 0.21)
for k in range(12):
    s = SC0 + k * (SC1 - SC0) / 11.0
    st.box("BarWoodDk", s - 0.03, s + 0.03, 6.465, 6.50, 0.21, 0.86)
    if k < 11:
        sc = SC0 + (k + 0.5) * (SC1 - SC0) / 11.0
        st.box("Brass", sc - 0.16, sc + 0.16, 6.445, 6.47, 0.52, 0.56)

# customer-side carvery counter
CA0, CA1 = -8.85, 2.05
st.box("CounterRed", CA0, CA1, 5.86, 6.50, 0.10, 0.90)
st.box("CounterTop", CA0 - 0.07, CA1 + 0.07, 5.78, 6.52, 0.90, 0.975)
st.box("CreamPaint", CA0 - 0.07, CA1 + 0.07, 5.76, 5.78, 0.875, 0.905)
# panelled front facing the guests (t = 5.86 face)
st.box("CounterTop", CA0, CA1, 5.82, 5.86, 0.20, 0.26)
st.box("CreamPaint", CA0, CA1, 5.75, 5.86, 0.10, 0.20)
n = 9
for k in range(n + 1):
    s = CA0 + k * (CA1 - CA0) / n
    st.box("TableDark", s - 0.045, s + 0.045, 5.815, 5.86, 0.26, 0.82)
    st.box("Brass", s - 0.06, s + 0.06, 5.80, 5.815, 0.50, 0.56)
for k in range(n):
    sc = CA0 + (k + 0.5) * (CA1 - CA0) / n
    st.box("TableDark", sc - 0.10, sc + 0.10, 5.823, 5.86, 0.38, 0.42)
    st.box("TableDark", sc - 0.10, sc + 0.10, 5.823, 5.86, 0.66, 0.70)
st.box("TableDark", CA0 - 0.03, CA0, 5.82, 5.86, 0.20, 0.90)
st.box("TableDark", CA1, CA1 + 0.03, 5.82, 5.86, 0.20, 0.90)
# raised hot deck on the back half of the counter
st.box("SteelDk", CA0 + 0.05, CA1 - 0.05, 6.04, 6.50, 0.975, 1.045)
st.box("Steel", CA0 + 0.05, CA1 - 0.05, 6.02, 6.04, 0.975, 1.055)


def ngon_prism(md, mat, sc, tc, r, z0, z1, n=10):
    return md.prism(mat, md.ngon(n, r, sc, tc), z0, z1)


def cone_ring(mat, sc, tc, r, z_ring, z_tip, n=10, phase=0.0, tx=None, ty=None):
    ring = [(q[0], q[1], z_ring) for q in st.ngon(n, r, sc, tc, phase=phase)]
    return st.cone(mat, ring, (sc if tx is None else tx, tc if ty is None else ty, z_tip))


def taper(mat, sc, tc, r0, r1, z0, z1, n=12):
    return st.loft(mat, [(p[0], p[1], z0) for p in st.ngon(n, r0, sc, tc)],
                   [(p[0], p[1], z1) for p in st.ngon(n, r1, sc, tc)])


def plate_stack(sc, tc, z0, n, r=0.135):
    for k in range(n):
        ngon_prism(st, "Plate", sc, tc, r, z0 + k * 0.034, z0 + k * 0.034 + 0.030, 10)


def heap(mat, sc, tc, z0, w, d, n, r, seed=0):
    for k in range(n):
        h = rnd(seed + k * 5 + 1)
        h2 = rnd(seed + k * 11 + 7)
        u = (h % 100) / 100.0 - 0.5
        v = (h2 % 100) / 100.0 - 0.5
        u2 = ((h // 100) % 10) / 10.0
        st.prism(mat, st.ngon(6, r * (0.8 + 0.4 * u2), sc + u * w, tc + v * d, phase=k * 0.7),
                 z0, z0 + 0.055 + 0.03 * u2)


# stacks of plates on the back counter and the east end of the deck
plate_stack(-8.50, 6.78, 0.985, 7)
plate_stack(-2.05, 6.80, 0.985, 9)
plate_stack(-1.62, 6.80, 0.985, 6)
plate_stack(1.75, 6.78, 0.985, 8)
plate_stack(0.95, 6.30, 1.045, 5)
plate_stack(1.42, 6.30, 1.045, 7)

# gravy urn on the back counter
ngon_prism(st, "SteelDk", 1.02, 6.76, 0.20, 0.985, 1.03, 12)
ngon_prism(st, "Steel", 1.02, 6.76, 0.17, 1.03, 1.38, 12)
ngon_prism(st, "Brass", 1.02, 6.76, 0.175, 1.38, 1.41, 12)
taper("Steel", 1.02, 6.76, 0.17, 0.07, 1.41, 1.50, 12)
ngon_prism(st, "Steel", 1.02, 6.76, 0.035, 1.41, 1.50, 6)
ngon_prism(st, "Brass", 1.02, 6.76, 0.05, 1.50, 1.54, 6)
st.box("Brass", 0.97, 1.07, 6.565, 6.60, 1.10, 1.14)                 # tap
st.box("Brass", 1.0, 1.04, 6.56, 6.60, 1.02, 1.12)
# a steel jug of gravy and a ladle rest on the deck
taper("Steel", 0.45, 6.30, 0.13, 0.15, 0.975, 1.045, 10)
ngon_prism(st, "Steel", 0.45, 6.30, 0.075, 1.045, 1.26, 10)
ngon_prism(st, "Gravy", 0.45, 6.30, 0.062, 1.24, 1.262, 10)
st.box("SteelDk", 0.50, 0.65, 6.28, 6.31, 1.26, 1.30)

# three roast joints on carving boards at the west end of the hot deck
def board(sc, mt="TableDark"):
    st.box(mt, sc - 0.34, sc + 0.34, 6.10, 6.44, 1.045, 1.075)
    st.box("SteelDk", sc - 0.03, sc + 0.03, 6.44, 6.47, 1.045, 1.075)


board(-7.85)
st.box("Beef", -8.12, -7.58, 6.14, 6.40, 1.075, 1.20)
st.box("Beef", -8.08, -7.62, 6.17, 6.37, 1.20, 1.27)
st.box("CreamPaint", -7.88, -7.86, 6.135, 6.405, 1.09, 1.265)        # butcher's string
# carving knife and fork
st.box("Steel", -7.72, -7.42, 6.33, 6.36, 1.075, 1.095)
st.box("Steel", -7.70, -7.42, 6.19, 6.22, 1.075, 1.095)
board(-6.65)
st.box("Cauli", -6.93, -6.39, 6.14, 6.39, 1.075, 1.18)                # roast turkey breast
st.box("Cauli", -6.90, -6.42, 6.17, 6.36, 1.18, 1.26)
st.box("York", -6.92, -6.40, 6.135, 6.395, 1.22, 1.275)              # golden skin
st.box("Cauli", -6.28, -6.20, 6.12, 6.40, 1.075, 1.20)               # slices fanned
st.box("Cauli", -6.19, -6.11, 6.12, 6.40, 1.075, 1.17)
st.box("Cauli", -6.10, -6.03, 6.12, 6.40, 1.075, 1.13)
board(-5.45)
st.box("Ham", -5.72, -5.18, 6.14, 6.40, 1.075, 1.19)                 # glazed gammon
st.box("Ham", -5.68, -5.22, 6.17, 6.37, 1.19, 1.26)
st.box("York", -5.70, -5.20, 6.135, 6.395, 1.235, 1.28)
for k in range(4):
    st.box("Ham", -5.10 + k * 0.075, -5.045 + k * 0.075, 6.13, 6.41, 1.075, 1.19 - k * 0.015)
    st.box("York", -5.10 + k * 0.075, -5.045 + k * 0.075, 6.135, 6.41, 1.185 - k * 0.015, 1.20 - k * 0.015)

# trays of vegetables, potatoes, Yorkshire puddings along the deck
TRAYS = [
    (-4.58, "Carrot", "Carrot"), (-4.05, "Peas", "Peas"), (-3.52, "Cabbage", "Cabbage"),
    (-2.99, "Stuffing", "Stuffing"), (-2.46, "Cauli", "York"), (-1.93, "RoastPot", "RoastPot"),
    (-1.40, "RedCabbage", "RedCabbage"), (-0.87, "Cauli", "CreamPaint"),
]
for sc, mt, top in TRAYS:
    st.box("SteelDk", sc - 0.225, sc + 0.225, 6.06, 6.42, 1.045, 1.085)
    st.box("Steel", sc - 0.205, sc + 0.205, 6.075, 6.40, 1.06, 1.088)
    heap(mt, sc, 6.24, 1.085, 0.30, 0.22, 9, 0.058, seed=int((sc + 5) * 37))
    heap(top, sc, 6.24, 1.10, 0.26, 0.18, 5, 0.040, seed=int((sc + 9) * 53))
# mashed potato dome
taper("Cauli", -0.87, 6.24, 0.17, 0.09, 1.10, 1.19, 12)
# Yorkshire puddings in a tray at the east end
st.box("SteelDk", -0.50, -0.06, 6.06, 6.42, 1.045, 1.085)
for k in range(4):
    sc, tc = -0.40 + (k % 2) * 0.22, 6.15 + (k // 2) * 0.18
    taper("York", sc, tc, 0.085, 0.055, 1.085, 1.145, 8)
    ngon_prism(st, "RoastPot", sc, tc, 0.040, 1.145, 1.152, 8)

# sneeze guard: narrow glass band with brass posts and rails
st.box("GlassLite", CA0 + 0.10, CA1 - 0.10, 5.80, 5.83, 1.60, 1.80)
for sc in (CA0 + 0.10, -6.40, -3.90, -1.40, CA1 - 0.12):
    st.box("Brass", sc - 0.025, sc + 0.025, 5.79, 5.84, 0.975, 1.84)
st.box("Brass", CA0 + 0.08, CA1 - 0.08, 5.785, 5.84, 1.78, 1.84)
st.box("Brass", CA0 + 0.08, CA1 - 0.08, 5.79, 5.84, 1.58, 1.615)

# brass gantry over the deck with copper heat-lamp shades
for sc in (-8.72, -6.42, -4.12, -1.82, 0.48, 2.02):
    st.box("Brass", sc - 0.03, sc + 0.03, 6.24, 6.30, 0.975, 2.10)
    st.box("Brass", sc - 0.06, sc + 0.06, 6.22, 6.32, 0.975, 1.02)
st.box("Brass", -8.78, 2.08, 6.22, 6.32, 2.04, 2.10)
for k in range(18):
    sc = -8.38 + k * 0.60
    st.box("Brass", sc - 0.02, sc + 0.02, 6.255, 6.295, 1.94, 2.04)
    cone_ring("Copper", sc, 6.265, 0.155, 1.86, 2.00, 10, 0.2)
    ngon_prism(st, "LampWarm", sc, 6.265, 0.065, 1.88, 1.92, 8)
    ngon_prism(st, "Brass", sc, 6.265, 0.075, 1.90, 1.93, 8)

# blank chalk menu boards on the burgundy above the tiles
def menu_board(sc, w, title, nlines):
    st.box("OakDark", sc - w / 2, sc + w / 2, 7.045, 7.10, 2.58, 3.18)
    st.box("Chalk", sc - w / 2 + 0.06, sc + w / 2 - 0.06, 7.035, 7.045, 2.62, 3.14)
    t_text_t(st, "ChalkLt", title, sc, 3.01, 0.135, 7.02, 7.035)
    st.box("ChalkLt", sc - 0.16, sc + 0.16, 7.02, 7.035, 2.885, 2.905)
    for k in range(nlines):
        s0 = sc - w / 2 + 0.24
        ln = (rnd(k * 17 + int(sc * 10)) % 55) / 100.0 + 0.30
        st.box("ChalkLt", s0 + 0.04, s0 + 0.10, 7.02, 7.035, 2.79 - k * 0.075, 2.81 - k * 0.075)
        st.box("ChalkLt", s0 + 0.16, s0 + 0.16 + ln * (w - 0.6), 7.02, 7.035, 2.79 - k * 0.075, 2.81 - k * 0.075)
        st.box("ChalkLt", sc + w / 2 - 0.34, sc + w / 2 - 0.22, 7.02, 7.035, 2.78 - k * 0.075, 2.82 - k * 0.075)


menu_board(-5.15, 2.55, "ROASTS", 4)
menu_board(-2.35, 2.55, "VEGETABLES", 4)
menu_board(0.45, 2.55, "PUDDINGS", 4)

# plate dresser: upright plates on two rails at the east end of the tiled wall
for z in (1.55, 1.95):
    st.box("BarWoodDk", 1.15, 2.45, 7.00, 7.05, z - 0.03, z + 0.03)
    for k in range(5):
        sc = 1.28 + k * 0.25
        st.loft("Plate", [(sc + 0.115 * math.cos(a * math.pi / 6), 7.030 + 0.012 * math.cos(a * 0), z + 0.14 + 0.115 * math.sin(a * math.pi / 6)) for a in range(12)],
                [(sc + 0.115 * math.cos(a * math.pi / 6), 7.032 + 0.018, z + 0.14 + 0.115 * math.sin(a * math.pi / 6)) for a in range(12)])
        st.loft("TileBrown", [(sc + 0.06 * math.cos(a * math.pi / 6), 7.028, z + 0.14 + 0.06 * math.sin(a * math.pi / 6)) for a in range(12)],
                [(sc + 0.06 * math.cos(a * math.pi / 6), 7.030, z + 0.14 + 0.06 * math.sin(a * math.pi / 6)) for a in range(12)])
# three brass pans hanging from a rail on the far west of the tiles
st.box("Brass", -9.05, -7.55, 6.98, 7.03, 2.14, 2.18)
for sc, r in ((-8.82, 0.14), (-8.42, 0.17), (-7.96, 0.13), (-7.62, 0.10)):
    st.box("Brass", sc - 0.02, sc + 0.02, 6.99, 7.02, 2.02, 2.14)
    st.loft("Copper", [(sc + r * math.cos(a * math.pi / 6), 6.975, 2.02 - r + r * math.sin(a * math.pi / 6)) for a in range(12)],
            [(sc + r * 0.86 * math.cos(a * math.pi / 6), 6.99, 2.02 - r + r * 0.86 * math.sin(a * math.pi / 6)) for a in range(12)])
    st.loft("Brass", [(sc + 0.04 * math.cos(a * math.pi / 4), 6.97, 2.02 - r + 0.04 * math.sin(a * math.pi / 4)) for a in range(8)],
            [(sc + 0.05 * math.cos(a * math.pi / 4), 6.975, 2.02 - r + 0.05 * math.sin(a * math.pi / 4)) for a in range(8)])

# ---- BAR along the rear wall at the west end --------------------------------------
B0, B1 = -15.25, -11.55
# back-bar with mirror, shelves, bottles
st.box("BarWoodDk", B0, B1, 6.62, 7.06, 0.10, 0.95)
st.box("TableDark", B0 - 0.05, B1 + 0.05, 6.58, 7.08, 0.95, 1.00)
st.box("Mirror", B0 + 0.12, B1 - 0.12, 6.99, 7.06, 1.08, 2.18)
st.box("BarWoodDk", B0 + 0.06, B1 - 0.06, 6.97, 7.06, 1.00, 1.08)
for a, b in ((B0 - 0.04, B0 + 0.12), (B1 - 0.12, B1 + 0.04)):
    st.box("BarWood", a, b, 6.68, 7.08, 0.95, 2.30)
st.box("BarWood", B0 - 0.10, B1 + 0.10, 6.64, 7.10, 2.22, 2.38)
st.box("BarWoodDk", B0 - 0.14, B1 + 0.14, 6.60, 7.10, 2.34, 2.45)
st.box("BarWood", (B0 + B1) / 2 - 0.42, (B0 + B1) / 2 + 0.42, 6.62, 6.72, 2.45, 2.70)
st.box("BarWoodDk", (B0 + B1) / 2 - 0.46, (B0 + B1) / 2 + 0.46, 6.60, 6.74, 2.70, 2.78)
mid = (B0 + B1) / 2
st.loft("Brass", [(mid + 0.13 * math.cos(k * math.pi / 8), 6.60, 2.58 + 0.13 * math.sin(k * math.pi / 8)) for k in range(16)],
        [(mid + 0.13 * math.cos(k * math.pi / 8), 6.58, 2.58 + 0.13 * math.sin(k * math.pi / 8)) for k in range(16)])
for z in (1.36, 1.68, 1.98):
    st.box("TableDark", B0 + 0.12, B1 - 0.12, 6.86, 7.06, z - 0.028, z + 0.028)


def bottle(sc, tc, z0, mat, h=0.27):
    st.box(mat, sc - 0.032, sc + 0.032, tc - 0.032, tc + 0.032, z0, z0 + h * 0.64)
    st.box(mat, sc - 0.014, sc + 0.014, tc - 0.014, tc + 0.014, z0 + h * 0.64, z0 + h)
    st.box("Label", sc - 0.034, sc + 0.034, tc - 0.036, tc - 0.030, z0 + h * 0.20, z0 + h * 0.50)
    st.box("Label", sc - 0.036, sc - 0.030, tc - 0.030, tc + 0.030, z0 + h * 0.20, z0 + h * 0.50)


BOT = ("BottleGreen", "BottleBrown", "BottleClear", "BottleGreen", "BottleBrown", "BottleGreen",
       "BottleClear", "BottleBrown", "BottleGreen", "BottleClear", "BottleBrown")
for row, z in enumerate((1.39, 1.71, 2.01)):
    for k in range(11):
        bottle(B0 + 0.30 + k * 0.285, 6.94, z, BOT[(k + row * 3) % len(BOT)], 0.24 + 0.03 * ((k + row) % 2))
for k, (sc, mt) in enumerate(((-15.02, "BottleBrown"), (-14.80, "BottleClear"), (-12.02, "BottleGreen"), (-11.78, "BottleClear"))):
    bottle(sc, 6.86, 1.00, mt, 0.30)
# two little brass lamps on the back-bar
for sc in (-14.25, -12.55):
    ngon_prism(st, "Brass", sc, 6.78, 0.07, 1.00, 1.04, 8)
    ngon_prism(st, "Brass", sc, 6.78, 0.022, 1.04, 1.26, 6)
    cone_ring("CreamPaint", sc, 6.78, 0.11, 1.30, 1.44, 10)
    ngon_prism(st, "LampWarm", sc, 6.78, 0.045, 1.22, 1.30, 8)

# front bar counter (dark wood, panelled front, brass foot rail)
F0, F1 = -15.25, -11.45
st.box("BarWoodDk", F0, F1, 4.97, 5.58, 0.10, 0.22)
st.box("BarWood", F0, F1, 4.95, 5.58, 0.22, 1.02)
nb = 6
for k in range(nb + 1):
    s = F0 + k * (F1 - F0) / nb
    st.box("BarWoodDk", s - 0.045, s + 0.045, 4.915, 4.95, 0.22, 1.02)
    st.box("Brass", s - 0.03, s + 0.03, 4.905, 4.915, 0.58, 0.62)
for k in range(nb):
    sc = F0 + (k + 0.5) * (F1 - F0) / nb
    bw = (F1 - F0) / nb - 0.20
    st.box("TableDark", sc - bw / 2, sc + bw / 2, 4.925, 4.95, 0.34, 0.56)
    st.box("TableDark", sc - bw / 2, sc + bw / 2, 4.925, 4.95, 0.66, 0.90)
st.box("BarWoodDk", F0, F1, 4.93, 4.95, 0.22, 0.32)
st.box("BarWoodDk", F0, F1, 4.93, 4.95, 0.92, 1.02)
st.box("TableDark", F0 - 0.09, F1 + 0.09, 4.86, 5.62, 1.02, 1.085)
st.box("Brass", F0 - 0.09, F1 + 0.09, 4.855, 4.875, 1.045, 1.07)
# brass foot rail on brackets
st.loft("Brass", [(F0 + 0.05, 4.72 + 0.032 * math.cos(k * math.pi / 4), 0.26 + 0.032 * math.sin(k * math.pi / 4)) for k in range(8)],
        [(F1 - 0.05, 4.72 + 0.032 * math.cos(k * math.pi / 4), 0.26 + 0.032 * math.sin(k * math.pi / 4)) for k in range(8)])
for sc in (F0 + 0.15, (F0 + F1) / 2, F1 - 0.15):
    st.box("Brass", sc - 0.025, sc + 0.025, 4.72, 4.95, 0.24, 0.285)
# beer tap fonts on the counter
for sc in (-13.60, -12.55):
    ngon_prism(st, "Brass", sc, 5.28, 0.09, 1.085, 1.12, 8)
    st.box("Brass", sc - 0.06, sc + 0.06, 5.22, 5.34, 1.12, 1.40)
    st.box("Brass", sc - 0.09, sc + 0.09, 5.19, 5.37, 1.40, 1.47)
    for ds in (-0.05, 0.05):
        st.box("Chrome", sc + ds - 0.022, sc + ds + 0.022, 5.06, 5.22, 1.27, 1.31)
        st.box("SignRed" if ds < 0 else "SignWhite", sc + ds - 0.022, sc + ds + 0.022, 5.01, 5.07, 1.30, 1.42)
# bar mats, glasses and a couple of pump clips
for a, b in ((-14.90, -14.05), (-13.85, -13.05), (-12.25, -11.55)):
    st.box("PlinthDk", a, b, 4.98, 5.30, 1.085, 1.097)
for sc, tc, mt in ((-14.55, 5.14, "GlassLite"), (-14.28, 5.20, "BottleClear"), (-13.40, 5.12, "GlassLite"),
                   (-11.95, 5.16, "GlassLite"), (-11.72, 5.10, "BottleClear")):
    ngon_prism(st, mt, sc, tc, 0.04, 1.097, 1.25, 8)
# overhead stem-glass rack and pendant lamps
st.box("BarWoodDk", F0 + 0.05, F1 - 0.05, 5.02, 5.55, 2.02, 2.12)
for sc in (F0 + 0.10, (F0 + F1) / 2, F1 - 0.10):
    st.box("Brass", sc - 0.02, sc + 0.02, 5.08, 5.12, 2.12, WZ + 0.02)
    st.box("Brass", sc - 0.02, sc + 0.02, 5.45, 5.49, 2.12, WZ + 0.02)
for k in range(9):
    sc = F0 + 0.35 + k * 0.38
    st.box("Brass", sc - 0.012, sc + 0.012, 5.28, 5.304, 1.90, 2.02)
    cone_ring("GlassLite", sc, 5.28, 0.058, 1.90, 2.00, 8, 0.3)
# three pendant lamps over the bar front
for sc in (-14.65, -13.45, -12.25):
    st.box("Brass", sc - 0.015, sc + 0.015, 5.195, 5.225, 1.86, 2.40)
    cone_ring("Copper", sc, 5.21, 0.15, 1.94, 2.08, 10)
    ngon_prism(st, "LampWarm", sc, 5.21, 0.06, 1.84, 1.88, 8)

# bar stools
for sc in (-15.00, -14.15, -13.30, -12.45, -11.60):
    tc = 4.48
    ngon_prism(st, "Brass", sc, tc, 0.19, 0.10, 0.14, 10)
    ngon_prism(st, "Brass", sc, tc, 0.04, 0.14, 0.74, 8)
    ngon_prism(st, "TableDark", sc, tc, 0.195, 0.74, 0.80, 12)
    ngon_prism(st, "ChairRed", sc, tc, 0.175, 0.80, 0.845, 12)

# ---- brick fireplace with black stove in the gap between bar and servery ----------
FX0, FX1 = -11.42, -9.32
FC = (FX0 + FX1) / 2
st.box("BrickInt", FX0, FX1, 6.70, 7.10, 0.10, WZ)
st.box("TaupeDk", FX0 - 0.02, FX1 + 0.02, 6.68, 7.10, WZ, WZ + 0.05)
# brick courses picked out in a darker tone on the breast face
for k in range(9):
    z = 1.34 + k * 0.22
    if z < WZ - 0.05:
        st.box("BrickIntDk", FX0 + 0.02, FX1 - 0.02, 6.685, 6.70, z, z + 0.022)
st.box("Coping", FC - 1.32, FC + 1.32, 6.36, 6.72, 0.09, 0.19)
# firebox surround and dark opening
st.box("WineDk", FC - 0.58, FC + 0.58, 6.675, 6.70, 0.19, 1.16)
st.box("BrickIntDk", FC - 0.68, FC + 0.68, 6.655, 6.70, 1.16, 1.30)
for a, b in ((FC - 0.68, FC - 0.58), (FC + 0.58, FC + 0.68)):
    st.box("BrickIntDk", a, b, 6.655, 6.70, 0.19, 1.16)
st.box("WineDk", FC - 0.58, FC + 0.58, 6.66, 6.70, 0.19, 0.27)
# black cast-iron stove with glowing door glass, log basket and flue
st.box("Iron", FC - 0.33, FC + 0.33, 6.50, 6.66, 0.34, 0.74)
st.box("Iron", FC - 0.35, FC + 0.35, 6.48, 6.68, 0.74, 0.80)
for ds in (-0.28, 0.28):
    st.box("Iron", FC + ds - 0.035, FC + ds + 0.035, 6.50, 6.57, 0.19, 0.34)
st.box("Iron", FC - 0.27, FC + 0.27, 6.475, 6.50, 0.38, 0.72)
st.box("Ember", FC - 0.19, FC + 0.19, 6.468, 6.478, 0.44, 0.60)
st.box("LampWarm", FC - 0.15, FC + 0.15, 6.466, 6.470, 0.47, 0.57)
for ds in (-0.10, 0.0, 0.10):
    st.box("Iron", FC + ds - 0.012, FC + ds + 0.012, 6.462, 6.470, 0.42, 0.62)
st.box("Brass", FC + 0.23, FC + 0.29, 6.46, 6.48, 0.54, 0.57)
ngon_prism(st, "Iron", FC, 6.58, 0.075, 0.80, 1.90, 10)
ngon_prism(st, "Iron", FC, 6.58, 0.10, 1.84, 1.90, 10)
# log basket beside the stove with embers and flame cones
ngon_prism(st, "Iron", FC + 0.86, 6.58, 0.20, 0.19, 0.42, 10)
for k, (ds, dt, mt) in enumerate(((0.78, 6.53, "TimberDk"), (0.93, 6.56, "Timber"), (0.84, 6.63, "TimberDk"),
                                  (0.90, 6.51, "Timber"), (0.80, 6.60, "TimberDk"))):
    ngon_prism(st, mt, FC + ds, dt, 0.055, 0.40 + 0.04 * (k % 2), 0.56 + 0.04 * (k % 2), 6)
cone_ring("Ember", FC + 0.86, 6.58, 0.10, 0.58, 0.80, 8)
cone_ring("LampWarm", FC + 0.86, 6.58, 0.055, 0.58, 0.74, 6, 0.0, FC + 0.87, 6.58)
# mantel beam with brackets, candlesticks and a small clock
st.box("TableDark", FC - 1.22, FC + 1.22, 6.44, 6.72, 1.42, 1.56)
st.box("TableDark", FC - 1.28, FC + 1.28, 6.40, 6.46, 1.50, 1.60)
for ds in (-1.0, 1.0):
    brace_s(st, "TableDark", 6.70, 1.20, 6.46, 1.43, FC + ds - 0.04, FC + ds + 0.04, w=0.12)
for ds in (-0.86, 0.86):
    ngon_prism(st, "Brass", FC + ds, 6.56, 0.065, 1.56, 1.60, 8)
    ngon_prism(st, "Brass", FC + ds, 6.56, 0.022, 1.60, 1.80, 6)
    ngon_prism(st, "CreamPaint", FC + ds, 6.56, 0.022, 1.80, 1.94, 6)
    ngon_prism(st, "Lamp", FC + ds, 6.56, 0.018, 1.94, 2.02, 6)
# mantel clock
st.box("TableDark", FC - 0.22, FC + 0.22, 6.50, 6.62, 1.56, 1.62)
st.box("TableDark", FC - 0.17, FC + 0.17, 6.48, 6.60, 1.62, 1.88)
st.loft("Plate", [(FC + 0.13 * math.cos(k * math.pi / 8), 6.48, 1.75 + 0.13 * math.sin(k * math.pi / 8)) for k in range(16)],
        [(FC + 0.13 * math.cos(k * math.pi / 8), 6.468, 1.75 + 0.13 * math.sin(k * math.pi / 8)) for k in range(16)])
st.box("Chalk", FC - 0.015, FC + 0.015, 6.462, 6.470, 1.75, 1.85)
st.box("Chalk", FC, FC + 0.08, 6.462, 6.470, 1.74, 1.765)
# framed landscape above the mantel
st.box("Brass", FC - 0.72, FC + 0.72, 6.65, 6.70, 1.92, 2.66)
st.box("OakDark", FC - 0.66, FC + 0.66, 6.64, 6.65, 1.98, 2.60)
st.box("PicSky", FC - 0.60, FC + 0.60, 6.635, 6.64, 2.26, 2.54)
st.box("PicLand", FC - 0.60, FC + 0.60, 6.635, 6.64, 2.04, 2.26)
st.box("PicDark", FC - 0.52, FC - 0.42, 6.632, 6.635, 2.10, 2.40)
st.box("PicDark", FC - 0.45, FC - 0.36, 6.632, 6.635, 2.15, 2.44)
st.box("PicWarm", FC + 0.18, FC + 0.44, 6.632, 6.635, 2.10, 2.24)
st.box("CreamPaint", FC + 0.36, FC + 0.42, 6.632, 6.635, 2.42, 2.48)

# ---- framed pictures and brass wall lights -----------------------------------------
def pic_t(sc, zc, w, h, t, style=0, frame="Brass", dirn=-1):
    """Framed picture on a wall whose inner face is t = const and looks toward -t (dirn=-1)."""
    d = -0.05 if dirn < 0 else 0.05
    a, b = (t + d, t) if dirn < 0 else (t, t + d)
    st.box(frame, sc - w / 2 - 0.06, sc + w / 2 + 0.06, a, b, zc - h / 2 - 0.06, zc + h / 2 + 0.06)
    c0, c1 = (t + d * 0.9, t + d * 0.1)
    st.box("OakDark", sc - w / 2, sc + w / 2, min(c0, c1), max(c0, c1), zc - h / 2, zc + h / 2)
    f = t + d * 1.15
    fa, fb = (f, f + 0.012) if dirn < 0 else (f - 0.012, f)
    x0, x1, z0, z1 = sc - w / 2 + 0.07, sc + w / 2 - 0.07, zc - h / 2 + 0.07, zc + h / 2 - 0.07
    if style == 0:      # landscape: sky, hills, trees
        st.box("PicSky", x0, x1, fa, fb, z0 + (z1 - z0) * 0.46, z1)
        st.box("PicLand", x0, x1, fa, fb, z0, z0 + (z1 - z0) * 0.46)
        st.box("Coping", x0 + (x1 - x0) * 0.55, x0 + (x1 - x0) * 0.86, fa - 0.008, fb + 0.008, z1 - (z1 - z0) * 0.22, z1 - (z1 - z0) * 0.13)
        st.box("PicDark", x0 + (x1 - x0) * 0.16, x0 + (x1 - x0) * 0.24, fa - 0.006, fb + 0.006, z0 + (z1 - z0) * 0.30, z0 + (z1 - z0) * 0.72)
        st.box("PicDark", x0 + (x1 - x0) * 0.21, x0 + (x1 - x0) * 0.34, fa - 0.006, fb + 0.006, z0 + (z1 - z0) * 0.42, z0 + (z1 - z0) * 0.62)
        st.box("PicWarm", x0, x0 + (x1 - x0) * 0.9, fa - 0.004, fb + 0.004, z0, z0 + (z1 - z0) * 0.07)
    elif style == 1:    # warm still life / hunting portrait
        st.box("PicWarm", x0, x1, fa, fb, z0, z1)
        st.box("PicDark", x0 + (x1 - x0) * 0.12, x1 - (x1 - x0) * 0.12, fa - 0.006, fb + 0.006, z0, z0 + (z1 - z0) * 0.16)
        st.box("PicDark", x0 + (x1 - x0) * 0.30, x0 + (x1 - x0) * 0.52, fa - 0.006, fb + 0.006, z0 + (z1 - z0) * 0.20, z0 + (z1 - z0) * 0.62)
        st.box("PicWarm", x0 + (x1 - x0) * 0.36, x0 + (x1 - x0) * 0.46, fa - 0.010, fb + 0.010, z0 + (z1 - z0) * 0.64, z0 + (z1 - z0) * 0.78)
        st.box("PicLand", x0 + (x1 - x0) * 0.60, x0 + (x1 - x0) * 0.84, fa - 0.006, fb + 0.006, z0 + (z1 - z0) * 0.18, z0 + (z1 - z0) * 0.44)
    else:               # dark portrait
        st.box("PicDark", x0, x1, fa, fb, z0, z1)
        st.box("PicSky", x0 + (x1 - x0) * 0.20, x1 - (x1 - x0) * 0.20, fa - 0.006, fb + 0.006, z0 + (z1 - z0) * 0.16, z1 - (z1 - z0) * 0.14)
        st.box("PicWarm", x0 + (x1 - x0) * 0.36, x1 - (x1 - x0) * 0.36, fa - 0.010, fb + 0.010, z0 + (z1 - z0) * 0.46, z0 + (z1 - z0) * 0.80)
        st.box("PicDark", x0 + (x1 - x0) * 0.42, x1 - (x1 - x0) * 0.42, fa - 0.013, fb + 0.013, z0 + (z1 - z0) * 0.66, z0 + (z1 - z0) * 0.78)


def pic_s(tc, zc, w, h, s, style=0, frame="OakDark"):
    """Framed picture on a wall whose inner face is s = const and looks toward -s."""
    st.box(frame, s - 0.05, s, tc - w / 2 - 0.06, tc + w / 2 + 0.06, zc - h / 2 - 0.06, zc + h / 2 + 0.06)
    st.box("OakDark", s - 0.045, s - 0.005, tc - w / 2, tc + w / 2, zc - h / 2, zc + h / 2)
    x0, x1, z0, z1 = tc - w / 2 + 0.07, tc + w / 2 - 0.07, zc - h / 2 + 0.07, zc + h / 2 - 0.07
    fa, fb = s - 0.06, s - 0.048
    if style == 0:
        st.box("PicSky", fa, fb, x0, x1, z0 + (z1 - z0) * 0.46, z1)
        st.box("PicLand", fa, fb, x0, x1, z0, z0 + (z1 - z0) * 0.46)
        st.box("PicDark", fa - 0.006, fb + 0.006, x0 + (x1 - x0) * 0.2, x0 + (x1 - x0) * 0.3, z0 + (z1 - z0) * 0.3, z0 + (z1 - z0) * 0.7)
        st.box("Coping", fa - 0.008, fb + 0.008, x0 + (x1 - x0) * 0.55, x0 + (x1 - x0) * 0.85, z1 - (z1 - z0) * 0.2, z1 - (z1 - z0) * 0.12)
    else:
        st.box("PicWarm", fa, fb, x0, x1, z0, z1)
        st.box("PicDark", fa - 0.006, fb + 0.006, x0 + (x1 - x0) * 0.28, x0 + (x1 - x0) * 0.6, z0 + (z1 - z0) * 0.18, z0 + (z1 - z0) * 0.64)
        st.box("PicLand", fa - 0.008, fb + 0.008, x0 + (x1 - x0) * 0.66, x0 + (x1 - x0) * 0.9, z0 + (z1 - z0) * 0.18, z0 + (z1 - z0) * 0.42)


def sconce_t(sc, t, z=2.02):
    """Brass wall light on a wall facing -t at t."""
    st.box("Brass", sc - 0.07, sc + 0.07, t - 0.035, t, z - 0.16, z + 0.14)
    st.box("Brass", sc - 0.022, sc + 0.022, t - 0.24, t - 0.035, z - 0.025, z + 0.02)
    st.box("Brass", sc - 0.075, sc + 0.075, t - 0.27, t - 0.19, z - 0.07, z + 0.0)
    cone_ring("CreamPaint", sc, t - 0.23, 0.115, z + 0.10, z + 0.25, 10)
    ngon_prism(st, "LampWarm", sc, t - 0.23, 0.045, z + 0.0, z + 0.16, 8)


# east rear wall (t = 3.28): pictures and sconces over the banquette
for sc, zc, w, h, stl, fr in ((5.30, 2.02, 0.95, 1.05, 2, "OakDark"), (7.25, 2.06, 1.25, 0.82, 0, "Brass"),
                              (9.75, 2.08, 1.05, 0.80, 1, "OakDark"), (11.72, 2.08, 1.15, 0.86, 0, "Brass"),
                              (13.68, 2.08, 1.05, 0.80, 2, "OakDark")):
    pic_t(sc, zc, w, h, 3.28, stl, fr)
for sc in (6.30, 8.55, 10.75, 12.70, 14.72, 15.55):
    sconce_t(sc, 3.28, 2.00)
# step wall (s = 4.08): clock above the door and a picture beside it
for r, mt, d in ((0.26, "TableDark", 0.058), (0.21, "CreamPaint", 0.04)):
    st.loft(mt, [(4.08 - d, 5.36 + r * math.cos(k * math.pi / 10), 2.88 + r * math.sin(k * math.pi / 10)) for k in range(20)],
            [(4.08 - d - 0.02, 5.36 + r * math.cos(k * math.pi / 10), 2.88 + r * math.sin(k * math.pi / 10)) for k in range(20)])
st.box("Chalk", 4.078 - 0.055, 4.078 - 0.035, 5.36 - 0.018, 5.36 + 0.018, 2.88, 3.05)
st.box("Chalk", 4.078 - 0.055, 4.078 - 0.035, 5.36, 5.50, 2.865, 2.90)
pic_s(6.42, 2.05, 0.95, 0.86, 4.08, 0, "Brass")
# rear wall west wing: picture in the east corner beside the step wall
pic_t(3.36, 2.06, 0.80, 0.86, 7.10, 0, "Brass")
# west wall pictures: one either side of the bar
for tc, zc, w, h, stl in ((1.9, 2.02, 0.90, 0.80, 0), (5.7, 2.04, 0.90, 0.84, 1)):
    s0 = -15.72
    st.box("Brass", s0, s0 + 0.05, tc - w / 2 - 0.06, tc + w / 2 + 0.06, zc - h / 2 - 0.06, zc + h / 2 + 0.06)
    st.box("OakDark", s0 + 0.045, s0 + 0.06, tc - w / 2, tc + w / 2, zc - h / 2, zc + h / 2)
    x0, x1, z0, z1 = tc - w / 2 + 0.07, tc + w / 2 - 0.07, zc - h / 2 + 0.07, zc + h / 2 - 0.07
    st.box("PicSky", s0 + 0.066, s0 + 0.076, x0, x1, z0 + (z1 - z0) * 0.46, z1)
    st.box("PicLand", s0 + 0.066, s0 + 0.076, x0, x1, z0, z0 + (z1 - z0) * 0.46)
    st.box("PicDark", s0 + 0.078, s0 + 0.088, x0 + (x1 - x0) * 0.2, x0 + (x1 - x0) * 0.3, z0 + (z1 - z0) * 0.3, z0 + (z1 - z0) * 0.7)

# ---- entrance lobby: host desk, low screen and newel posts -------------------------
st.box("BarWood", 5.28, 5.72, -6.62, -5.36, 0.10, 1.04)
st.box("TableDark", 5.22, 5.78, -6.68, -5.30, 1.04, 1.10)
st.box("CreamPaint", 5.26, 5.28, -6.54, -5.44, 0.30, 0.94)
st.box("Dado", 5.25, 5.28, -6.44, -5.54, 0.36, 0.88)
st.box("Dado", 5.27, 5.30, -6.06, -5.28, 0.14, 0.24)
# little host lamp and a reservation book on the desk
ngon_prism(st, "Brass", 5.50, -6.36, 0.06, 1.10, 1.14, 8)
ngon_prism(st, "Brass", 5.50, -6.36, 0.02, 1.14, 1.34, 6)
cone_ring("CreamPaint", 5.50, -6.36, 0.10, 1.38, 1.52, 10)
ngon_prism(st, "LampWarm", 5.50, -6.36, 0.04, 1.30, 1.38, 8)
st.box("CounterRed", 5.36, 5.64, -5.92, -5.66, 1.10, 1.14)
st.box("SignWhite", 5.38, 5.62, -5.90, -5.68, 1.14, 1.155)
# low screen between lobby and dining (gap at s 6.35..7.65 for the walkway)
for a, b in ((5.10, 6.30), (7.70, 8.30)):
    st.box("Wine", a, b, -5.07, -4.93, 0.10, 1.00)
    st.box("CreamPaint", a, b, -5.10, -5.07, 0.15, 0.86)
    st.box("CreamPaint", a, b, -4.93, -4.90, 0.15, 0.86)
    st.box("TableDark", a - 0.02, b + 0.02, -5.12, -4.88, 1.00, 1.07)
    for s in (a + 0.05, b - 0.05):
        st.box("CreamPaint", s - 0.035, s + 0.035, -5.085, -5.07, 0.30, 0.86)
        st.box("CreamPaint", s - 0.035, s + 0.035, -4.90, -4.885, 0.30, 0.86)
for s in (6.30, 7.70):
    st.box("TableDark", s - 0.075, s + 0.075, -5.13, -4.87, 0.10, 1.22)
    st.box("TableDark", s - 0.095, s + 0.095, -5.15, -4.85, 1.22, 1.28)
    ngon_prism(st, "Brass", s, -5.0, 0.07, 1.28, 1.42, 10)
# low partition between the lobby and the east dining room (s = 8.30)
st.box("Wine", 8.24, 8.38, -7.24, -5.10, 0.10, 1.00)
st.box("CreamPaint", 8.21, 8.24, -7.20, -5.14, 0.15, 0.86)
st.box("CreamPaint", 8.38, 8.41, -7.20, -5.14, 0.15, 0.86)
st.box("TableDark", 8.19, 8.43, -7.26, -5.08, 1.00, 1.07)
for tc in (-7.08, -6.22, -5.36):
    st.box("TableDark", 8.19, 8.43, tc - 0.07, tc + 0.07, 0.10, 1.08)

# ---- banquette seating ------------------------------------------------------------
# long buttoned banquette along the east room's rear wall
st.box("TableDark", 9.25, 15.72, 2.72, 3.28, 0.10, 0.38)
st.box("ChairRed", 9.25, 15.72, 2.72, 3.27, 0.38, 0.55)
st.box("ChairRed", 9.25, 15.72, 3.13, 3.28, 0.55, 1.36)
st.box("TableDark", 9.25, 15.72, 3.19, 3.30, 1.36, 1.43)
st.box("ChairRedLt", 9.25, 15.72, 2.725, 2.74, 0.42, 0.53)
for s in (9.25, 11.40, 13.56, 15.72):
    st.box("TableDark", s - 0.05, s + 0.05, 2.68, 3.30, 0.10, 1.43)
for s in (10.3, 11.95, 12.9, 14.5, 15.15):
    ngon_prism(st, "CounterRed", s, 3.125, 0.035, 0.80, 1.30, 6)           # buttoned back tufts (shallow)
# window bay banquettes in the four front bays
for sc in (-13.4, -9.2, -5.0, -0.8):
    st.box("TableDark", sc - 1.12, sc + 1.12, -7.10, -6.56, 0.10, 0.38)
    st.box("ChairRed", sc - 1.10, sc + 1.10, -7.10, -6.56, 0.38, 0.54)
    st.box("ChairRed", sc - 1.10, sc + 1.10, -7.11, -6.98, 0.54, 1.08)
    st.box("TableDark", sc - 1.14, sc + 1.14, -7.14, -6.96, 1.08, 1.14)
    st.box("ChairRedLt", sc - 1.10, sc + 1.10, -6.99, -6.975, 0.42, 0.62)
    st.box("ChairRedLt", sc - 1.06, sc + 1.06, -7.13, -7.11, 0.66, 1.04)
# squab cushions
for sc in (-13.9, -12.9, -9.7, -8.7, -5.5, -4.5, -1.3, -0.3):
    st.box("WineLt", sc - 0.38, sc + 0.38, -7.04, -6.62, 0.54, 0.62)


# ---- dining tables and chairs ------------------------------------------------------
def chair(sc, tc, face, h=0.98):
    fx, fy = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[face]
    lx, ly = -fy, fx

    def bx(mat, a0, a1, b0, b1, z0, z1):
        pts = [(sc + a * fx + b * lx, tc + a * fy + b * ly) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
        st.prism(mat, pts, z0, z1)

    bx("TableDark", -0.23, 0.23, -0.23, 0.23, 0.355, 0.40)
    bx("ChairRed", -0.215, 0.215, -0.215, 0.215, 0.40, 0.475)
    for a in (0.17, -0.21):
        for b in (-0.205, 0.165):
            bx("TableDark", a, a + 0.04, b, b + 0.04, 0.14, 0.36)
    for b in (-0.225, 0.18):
        bx("TableDark", -0.25, -0.185, b, b + 0.045, 0.14, h)
    bx("TableDark", -0.24, -0.19, -0.19, 0.19, 0.50, 0.58)
    bx("ChairRedLt", -0.228, -0.18, -0.185, 0.185, 0.58, 0.93)
    bx("TableDark", -0.25, -0.185, -0.215, 0.215, 0.93, h)


def table(sc, tc, w=0.94, plates=1, vase=True, seed=0):
    st.box("TableDark", sc - 0.30, sc + 0.30, tc - 0.30, tc + 0.30, 0.14, 0.185)
    st.box("TableDark", sc - 0.085, sc + 0.085, tc - 0.085, tc + 0.085, 0.185, 0.72)
    st.box("TableDark", sc - w / 2, sc + w / 2, tc - w / 2, tc + w / 2, 0.72, 0.775)
    st.box("BarWood", sc - w / 2 + 0.025, sc + w / 2 - 0.025, tc - w / 2 + 0.025, tc + w / 2 - 0.025, 0.775, 0.781)
    if vase:
        taper("Vase", sc, tc, 0.045, 0.058, 0.781, 0.92, 6)
        h = rnd(seed * 3 + 11)
        for k in range(3):
            a = k * 2 * math.pi / 3 + (h % 10) * 0.1
            fs, ft = sc + 0.065 * math.cos(a), tc + 0.065 * math.sin(a)
            st.prism("Leaf" if k == 0 else ("Flower" if k == 1 else "FlowerYel"), st.ngon(5, 0.05, fs, ft, phase=a), 0.94, 1.03)
        st.prism("Flower", st.ngon(5, 0.05, sc, tc, phase=0.3), 1.01, 1.07)
    if plates:
        a = rnd(seed * 5 + 2) % 4 * (math.pi / 2) + math.pi * 0.25
        ngon_prism(st, "Plate", sc + 0.27 * math.cos(a), tc + 0.27 * math.sin(a), 0.105, 0.781, 0.795, 8)
        ngon_prism(st, "BottleClear", sc + 0.34 * math.cos(a + 0.7), tc + 0.34 * math.sin(a + 0.7), 0.035, 0.781, 0.93, 6)


def table_set(sc, tc, faces=("N", "S", "E", "W"), seed=0):
    table(sc, tc, seed=seed)
    for f in faces:
        if f == "N":
            chair(sc, tc - 0.70, "N")
        elif f == "S":
            chair(sc, tc + 0.70, "S")
        elif f == "W":
            chair(sc - 0.70, tc, "E")
        elif f == "E":
            chair(sc + 0.70, tc, "W")


# west wing: four rows of tables either side of a central run
COLS_W = (-14.0, -11.5, -9.0, -6.5, -4.0, -1.5, 1.35)
n = 0
for tc, faces in ((-5.25, ("N", "S", "E", "W")), (-2.75, ("N", "S", "E", "W")),
                  (-0.25, ("N", "S", "E", "W")), (2.25, ("N", "S", "E", "W"))):
    for sc in COLS_W:
        table_set(sc, tc, faces, seed=n)
        n += 1
# east room: two rows plus the banquette row (no north chair on the banquette side)
COLS_E = (10.15, 12.50, 14.80)
for tc, faces in ((-4.45, ("N", "S", "E", "W")), (-1.90, ("N", "S", "E", "W")), (2.12, ("S", "E", "W"))):
    for sc in COLS_E:
        table_set(sc, tc, faces, seed=n)
        n += 1

# ---- chandeliers: brass arms with candle bulbs on a long rod ------------------------
def chandelier(sc, tc, z=2.74):
    st.box("Brass", sc - 0.022, sc + 0.022, tc - 0.022, tc + 0.022, z - 0.12, WZ + 0.06)
    ngon_prism(st, "Brass", sc, tc, 0.11, z - 0.20, z - 0.08, 10)
    ngon_prism(st, "Brass", sc, tc, 0.055, z - 0.40, z - 0.20, 8)
    cone_ring("TableDark", sc, tc, 0.085, z - 0.36, z - 0.22, 10)
    ngon_prism(st, "LampWarm", sc, tc, 0.04, z - 0.36, z - 0.24, 8)
    for ring_r, na, dz, ph in ((0.66, 8, 0.0, 0.0), (0.38, 6, -0.12, 0.5)):
        for k in range(na):
            a = 2 * math.pi * k / na + ph
            cs, ct = sc + ring_r * math.cos(a), tc + ring_r * math.sin(a)
            # arm from the hub to the cup
            st.loft("Brass", [(sc + 0.10 * math.cos(a) + 0.022 * math.sin(a) * 0 + 0.018 * math.cos(a + 1.57), tc + 0.10 * math.sin(a) + 0.018 * math.sin(a + 1.57), z + dz + 0.02),
                              (sc + 0.10 * math.cos(a) - 0.018 * math.cos(a + 1.57), tc + 0.10 * math.sin(a) - 0.018 * math.sin(a + 1.57), z + dz + 0.02),
                              (sc + 0.10 * math.cos(a) - 0.018 * math.cos(a + 1.57), tc + 0.10 * math.sin(a) - 0.018 * math.sin(a + 1.57), z + dz - 0.02),
                              (sc + 0.10 * math.cos(a) + 0.018 * math.cos(a + 1.57), tc + 0.10 * math.sin(a) + 0.018 * math.sin(a + 1.57), z + dz - 0.02)],
                     [(cs + 0.018 * math.cos(a + 1.57), ct + 0.018 * math.sin(a + 1.57), z + dz + 0.02),
                      (cs - 0.018 * math.cos(a + 1.57), ct - 0.018 * math.sin(a + 1.57), z + dz + 0.02),
                      (cs - 0.018 * math.cos(a + 1.57), ct - 0.018 * math.sin(a + 1.57), z + dz - 0.02),
                      (cs + 0.018 * math.cos(a + 1.57), ct + 0.018 * math.sin(a + 1.57), z + dz - 0.02)])
            cone_ring("Brass", cs, ct, 0.062, z + dz - 0.02, z + dz + 0.03, 6)
            ngon_prism(st, "Lamp", cs, ct, 0.034, z + dz + 0.03, z + dz + 0.19, 6)
            ngon_prism(st, "LampWarm", cs, ct, 0.024, z + dz + 0.15, z + dz + 0.185, 6)


for sc, tc in ((-11.9, -2.5), (-6.3, -2.5), (-0.7, -2.5), (10.2, -2.6), (13.4, -2.6)):
    chandelier(sc, tc)

# ====================================================================== FINISH / EXPORT
shell_ob = m.finish("TobyCarvery", "TBY_", ANCHOR, frame=FRAME)
interior_ob = st.finish("TobyCarveryInterior", "TBY_", ANCHOR, frame=FRAME)

import bpy  # noqa: E402

RAW_DIR = os.path.join(os.environ.get("TEMP", "/tmp"), "opencode", "tobycarvery_raw")
os.makedirs(RAW_DIR, exist_ok=True)
OUT = os.path.join(RAW_DIR, "tobycarvery_raw.glb")
bpy.ops.object.select_all(action="DESELECT")
for ob in (shell_ob, interior_ob):
    ob.select_set(True)
bpy.context.view_layer.objects.active = shell_ob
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
