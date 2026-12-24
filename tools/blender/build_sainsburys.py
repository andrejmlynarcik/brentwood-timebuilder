"""Sainsbury's superstore, 51 William Hunter Way, Brentwood (plot 192). Run inside Blender.

Frame: metres in (s, t), rotated 30 degrees anticlockwise from east/north so +s runs
ENE along the long axis of the store and +t runs NNW into the depth. Origin = plot
centre (OSM way 147247984, name "Sainsbury's") at ground level. Plot 192 fills the
whole footprint: the store, its car-park deck, service yard and forecourt.

Exterior ("Sainsburys"): low red-brick range with a grey mono-pitch roof along the
William Hunter Way frontage; the tall main sales hall behind it with two long pale
roof lights, roof plant and a domed lantern; the long east hall under white
north-light ridges; the white-clad first-floor block at the south-east corner (cafe,
lobby, toilets and storage) with its ribbon glazing and blank orange fascia panels;
the brick ground floor beneath with the glazed entrance under a ribbed white canopy;
the blue store-entrance canopy and fenced trolley bay to its left; the long brick
east elevation with small high windows; the grey-roofed car-park deck block at the
north-east; the white bulk-store wing with loading canopy at the north-west; and the
blue-roofed glass bus shelter in front.

Interior ("SainsburysInterior"): a cutaway of the inside: cream-tiled sales floor
with grocery aisles of colourful stock, fresh produce islands, bakery counter, chilled
wall, checkouts and self-service tills, customer service desk, a teal Argos concession
under a red fascia, the tiled lobby with orange gradient welcome wall, rows of orange
and blue trolleys and hanging tube lights, and the raised first-floor cafe concourse
(wood floor, wood-slat wall, blank cafe poster, orange gradient panels, grey glazing,
red booths, yellow and red chairs, blue lockers, pool and foosball tables, stainless
counter and an oval duct). Materials named SAI_Enter* and SAI_Exit* are the clickable
entrance/exit geometry.

Reference: Portakabin case-study photos of the first-floor extension, Essex Live's
Argos store preview, and Google satellite / Street View imagery were used as
modelling reference only and are not redistributed; no photo credit is registered.
All lettering and logos are omitted for a later signage pass. See sainsburys-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.622266, 0.302556)  # lat, lon of the plot centre (OSM way centroid)
FRAME = (0.0, 0.0, math.cos(math.radians(30)), math.sin(math.radians(30)))

MATS = {  # linear base colour, roughness, metallic
    "Brick":       ((0.245, 0.070, 0.040), .92, 0),
    "BrickDark":   ((0.150, 0.042, 0.026), .92, 0),
    "Concrete":    ((0.430, 0.420, 0.400), .90, 0),
    "ConcreteDk":  ((0.250, 0.245, 0.235), .90, 0),
    "Coping":      ((0.520, 0.510, 0.490), .85, 0),
    "White":       ((0.800, 0.790, 0.760), .55, 0),
    "Cream":       ((0.720, 0.680, 0.600), .60, 0),
    "RoofWhite":   ((0.780, 0.790, 0.780), .55, 0),
    "RoofGrey":    ((0.360, 0.380, 0.400), .70, 0.05),
    "RoofDark":    ((0.090, 0.095, 0.100), .80, 0.05),
    "SkyGlass":    ((0.520, 0.600, 0.640), .25, 0.10),
    "Glass":       ((0.035, 0.050, 0.070), .15, 0),
    "GlassLite":   ((0.110, 0.160, 0.200), .15, 0.05),
    "Frame":       ((0.150, 0.160, 0.170), .50, 0.30),
    "Steel":       ((0.500, 0.520, 0.540), .38, 0.60),
    "Chrome":      ((0.620, 0.640, 0.660), .25, 0.80),
    "PlantGrey":   ((0.330, 0.345, 0.355), .60, 0.30),
    "DoorDark":    ((0.050, 0.055, 0.060), .55, 0.10),
    "Shutter":     ((0.170, 0.180, 0.190), .60, 0.25),
    "Blue":        ((0.025, 0.105, 0.380), .50, 0.05),
    "BlueLite":    ((0.090, 0.240, 0.580), .45, 0.05),
    "Orange":      ((0.760, 0.200, 0.030), .55, 0),
    "OrangeLite":  ((0.860, 0.420, 0.080), .55, 0),
    "Yellow":      ((0.800, 0.560, 0.050), .55, 0),
    "Red":         ((0.520, 0.050, 0.035), .55, 0),
    "RedBright":   ((0.680, 0.060, 0.040), .50, 0),
    "Green":       ((0.100, 0.360, 0.080), .70, 0),
    "Teal":        ((0.030, 0.160, 0.180), .70, 0),
    "TealLite":    ((0.060, 0.240, 0.260), .70, 0),
    "Wood":        ((0.450, 0.270, 0.120), .65, 0),
    "WoodDk":      ((0.250, 0.145, 0.065), .70, 0),
    "Black":       ((0.025, 0.025, 0.028), .60, 0),
    # interior surfaces and stock
    "ShopWhite":   ((0.840, 0.840, 0.820), .55, 0),
    "ShopGrey":    ((0.520, 0.540, 0.570), .55, 0.10),
    "FloorTile":   ((0.760, 0.730, 0.660), .35, 0),
    "FloorGrey":   ((0.430, 0.440, 0.460), .40, 0),
    "FloorWood":   ((0.550, 0.360, 0.170), .45, 0),
    "Carpet":      ((0.210, 0.220, 0.240), .95, 0),
    "Lamp":        ((0.980, 0.950, 0.850), .35, 0),
    "ProdRed":     ((0.620, 0.070, 0.050), .55, 0),
    "ProdOrange":  ((0.820, 0.350, 0.050), .55, 0),
    "ProdYellow":  ((0.850, 0.690, 0.120), .55, 0),
    "ProdGreen":   ((0.130, 0.450, 0.130), .55, 0),
    "ProdBlue":    ((0.080, 0.250, 0.620), .55, 0),
    "ProdPurple":  ((0.350, 0.130, 0.480), .55, 0),
    "ProdCyan":    ((0.080, 0.520, 0.560), .55, 0),
    "ProdPink":    ((0.820, 0.380, 0.480), .55, 0),
    "ProdBrown":   ((0.380, 0.220, 0.110), .65, 0),
    "Bread":       ((0.620, 0.400, 0.180), .75, 0),
    "Felt":        ((0.060, 0.320, 0.170), .85, 0),
    "Grad1":       ((0.580, 0.080, 0.040), .55, 0),
    "Grad2":       ((0.760, 0.180, 0.040), .55, 0),
    "Grad3":       ((0.860, 0.340, 0.060), .55, 0),
    "Grad4":       ((0.900, 0.520, 0.100), .55, 0),
    "Grad5":       ((0.930, 0.680, 0.220), .55, 0),
    # clickable interaction geometry (picked by material name in glbLayer.ts)
    "EnterGlow":   ((0.950, 0.420, 0.040), .35, 0.10),
    "EnterGlass":  ((0.080, 0.300, 0.620), .15, 0.10),
    "ExitGlow":    ((0.985, 0.560, 0.080), .35, 0.10),
    "ExitGlass":   ((0.055, 0.360, 0.580), .15, 0.10),
}

PRODUCTS = ("ProdRed", "ProdOrange", "ProdYellow", "ProdGreen", "ProdBlue", "ProdPurple", "ProdCyan", "ProdPink", "ProdBrown")


def rnd(i):
    """Deterministic small integer hash in [0, 1000)."""
    return ((i * 1103515245 + 12345) >> 7) & 0x3FF


def box(m, mat, s0, s1, t0, t1, z0, z1):
    return m.box(mat, s0, s1, t0, t1, z0, z1)


def octa(m, mat, cs, ct, r, z0, z1, phase=math.pi / 8):
    return m.prism(mat, m.ngon(8, r, cs, ct, phase), z0, z1)


def ridge(m, mat, s0, s1, tc, hw, z0, z1, shift=0.0):
    """Triangular roof ridge running along s, peak offset by `shift` in t."""
    a = [(s0, tc - hw, z0), (s0, tc + hw, z0), (s0, tc + shift, z1)]
    b = [(s1, tc - hw, z0), (s1, tc + hw, z0), (s1, tc + shift, z1)]
    m.loft(mat, a, b)


# ====================================================================== EXTERIOR
m = Model(MATS)

# ---- forecourt pavement inside the plot edge along the south frontage
box(m, "Concrete", -49.6, 53.0, -44.2, -42.9, 0.0, 0.10)
box(m, "ConcreteDk", -49.6, 53.0, -44.45, -44.2, 0.0, 0.12)  # kerb

# ---- main sales hall (west-centre) -------------------------------------------------
box(m, "Brick", -47.2, 14.0, -34.0, 27.0, 0.0, 10.6)
box(m, "Coping", -47.4, 14.2, -34.2, 27.2, 10.6, 11.0)
box(m, "RoofGrey", -47.0, 14.0, -33.8, 26.8, 11.0, 11.12)
# two long pale roof-light strips with steel glazing bars
for tc in (-12.0, 14.0):
    box(m, "SkyGlass", -42.0, 10.0, tc - 2.2, tc + 2.2, 11.12, 11.34)
    for k in range(14):
        s = -41.6 + k * 3.86
        box(m, "Steel", s, s + 0.14, tc - 2.3, tc + 2.3, 11.34, 11.44)
    for dt in (-2.25, 0.0, 2.25):
        box(m, "Steel", -42.1, 10.1, tc + dt - 0.06, tc + dt + 0.06, 11.34, 11.42)
# rooftop plant, AHUs, vents and a long pipe run
for s0, s1, t0, t1, h, mat in (
    (-18.0, -9.0, 3.0, 8.0, 2.2, "PlantGrey"),
    (-6.0, 0.5, 2.5, 7.0, 1.9, "PlantGrey"),
    (2.5, 9.5, -2.5, 2.5, 1.6, "PlantGrey"),
    (-30.0, -21.0, -22.0, -17.0, 1.5, "PlantGrey"),
    (-42.0, -35.0, 20.0, 25.0, 1.7, "PlantGrey"),
    (-38.0, -30.0, -30.0, -25.5, 1.2, "RoofWhite"),
):
    box(m, mat, s0, s1, t0, t1, 11.12, 11.12 + h)
    box(m, "RoofDark", s0 + 0.25, s1 - 0.25, t0 + 0.25, t1 - 0.25, 11.12 + h, 11.12 + h + 0.18)
for k in range(5):
    box(m, "RoofDark", -17.0, -10.0, 3.6 + k * 0.8, 3.9 + k * 0.8, 13.25, 13.42)  # louvres on big AHU
box(m, "Steel", -34.0, 8.0, 18.5, 18.9, 11.25, 11.55)  # pipe run
box(m, "Steel", -34.0, 8.0, -26.5, -26.1, 11.25, 11.55)
# roof vents along the ridge
for s in (-40.0, -28.0, -14.0, 2.0):
    box(m, "RoofDark", s, s + 1.2, -19.4, -18.6, 11.12, 11.7)
# high windows on the exposed south face of the hall above the strip range
for k in range(8):
    s = -43.0 + k * 7.0
    box(m, "GlassLite", s, s + 3.4, -34.08, -33.96, 6.4, 8.4)
    box(m, "Frame", s - 0.12, s + 3.52, -34.12, -33.94, 6.28, 6.42)
    box(m, "Frame", s - 0.12, s + 3.52, -34.12, -33.94, 8.38, 8.52)
# north wall service doors / high windows (facing the service yard)
for s in (-38.0, -24.0, -10.0, 4.0):
    box(m, "Shutter", s, s + 3.6, 26.98, 27.08, 0.05, 3.8)
    box(m, "RoofDark", s - 0.15, s + 3.75, 26.96, 27.14, 3.8, 4.0)
    box(m, "GlassLite", s + 1.1, s + 2.5, 26.97, 27.07, 7.2, 8.6)

# ---- low red-brick strip range along the William Hunter Way frontage ----------------
box(m, "Brick", -50.2, 14.0, -42.9, -34.0, 0.0, 4.3)
box(m, "Coping", -50.25, 14.05, -43.08, -42.86, 4.3, 4.62)
# mono-pitch grey roof rising from front to back
m.loft(
    "RoofGrey",
    [(-50.2, -43.05, 4.48), (-50.2, -43.05, 4.66), (-50.2, -34.0, 5.86), (-50.2, -34.0, 5.66)],
    [(14.0, -43.05, 4.48), (14.0, -43.05, 4.66), (14.0, -34.0, 5.86), (14.0, -34.0, 5.66)],
)
FT = -43.02  # front face reference (outside is lower t)
# blank white fascia band
box(m, "White", -48.4, 12.2, FT - 0.10, FT + 0.05, 3.62, 4.16)
box(m, "Frame", -48.55, 12.35, FT - 0.08, FT + 0.05, 3.50, 3.62)
box(m, "Frame", -48.55, 12.35, FT - 0.08, FT + 0.05, 4.16, 4.26)
# shop-window bays with grey frames, dark glazing and brick piers between
for i in range(10):
    a = -46.6 + i * 5.8
    b = a + 4.5
    box(m, "Glass", a, b, FT - 0.05, FT + 0.10, 0.66, 3.14)
    box(m, "GlassLite", a + 0.12, a + 1.5, FT - 0.055, FT + 0.10, 1.9, 3.05)  # sky reflection panel
    for x0, x1, z0, z1 in (
        (a - 0.10, a + 0.06, 0.62, 3.30),
        (b - 0.06, b + 0.10, 0.62, 3.30),
        (a, b, 0.54, 0.68),
        (a, b, 3.12, 3.30),
    ):
        box(m, "Frame", x0, x1, FT - 0.10, FT + 0.10, z0, z1)
    for k in (1, 2, 3):
        c = a + (b - a) * k / 4.0
        box(m, "Frame", c - 0.045, c + 0.045, FT - 0.085, FT + 0.10, 0.68, 3.12)
    box(m, "Coping", a - 0.18, b + 0.18, FT - 0.20, FT + 0.02, 0.50, 0.62)  # sill
    # brick pier to the next bay
    p = b + 0.15
    box(m, "BrickDark", p, p + 1.05, FT - 0.09, FT + 0.04, 0.10, 4.3)
# a pair of glazed customer doors in the fifth bay
a = -46.6 + 4 * 5.8 + 1.55
box(m, "DoorDark", a, a + 1.4, FT - 0.09, FT + 0.02, 0.12, 3.05)
box(m, "GlassLite", a + 0.12, a + 0.62, FT - 0.095, FT + 0.01, 1.0, 2.7)
box(m, "GlassLite", a + 0.78, a + 1.28, FT - 0.095, FT + 0.01, 1.0, 2.7)
box(m, "Steel", a + 0.62, a + 0.66, FT - 0.13, FT + 0.0, 0.9, 1.5)
box(m, "Steel", a + 0.74, a + 0.78, FT - 0.13, FT + 0.0, 0.9, 1.5)
# blank notice / poster panels at the west end and downpipes
box(m, "Frame", -49.9, -47.2, FT - 0.08, FT + 0.04, 0.85, 2.15)
box(m, "White", -49.8, -47.3, FT - 0.095, FT + 0.04, 0.95, 2.05)
for s in (-49.0, -28.9, -11.55, 12.9):
    box(m, "Black", s, s + 0.12, FT - 0.13, FT + 0.02, 0.10, 4.32)
# blank high sign panel on the hall wall behind the strip roof (west end)
box(m, "Frame", -44.5, -37.5, -34.14, -34.0, 8.9, 10.2)
box(m, "Blue", -44.3, -37.7, -34.17, -34.0, 9.05, 10.05)

# ---- east hall south range (left of the corner block, behind blue canopy) ----------
box(m, "Brick", 14.0, 30.0, -42.7, -30.0, 0.0, 5.3)
box(m, "Coping", 14.0, 30.2, -42.88, -29.8, 5.3, 5.55)
box(m, "RoofGrey", 14.0, 30.0, -42.6, -30.0, 5.55, 5.68)
RT = -42.72
# service doors, glazing and blank panels along this frontage section
for s in (15.2, 19.4):
    box(m, "Glass", s - 1.6, s + 1.6, RT - 0.06, RT + 0.05, 0.7, 3.3)
    for x0, x1, z0, z1 in ((s - 1.72, s - 1.56, 0.6, 3.42), (s + 1.56, s + 1.72, 0.6, 3.42),
                           (s - 1.6, s + 1.6, 0.58, 0.72), (s - 1.6, s + 1.6, 3.28, 3.42),
                           (s - 0.05, s + 0.05, 0.72, 3.28)):
        box(m, "Frame", x0, x1, RT - 0.09, RT + 0.05, z0, z1)
    box(m, "Coping", s - 1.8, s + 1.8, RT - 0.16, RT + 0.02, 0.50, 0.64)
box(m, "DoorDark", 24.1, 25.3, RT - 0.08, RT + 0.02, 0.12, 2.4)
box(m, "Steel", 24.28, 24.34, RT - 0.12, RT, 0.9, 1.4)
box(m, "White", 26.4, 29.2, RT - 0.07, RT + 0.03, 1.15, 2.35)
box(m, "Frame", 26.3, 29.3, RT - 0.06, RT + 0.03, 1.05, 1.15)
box(m, "Frame", 26.3, 29.3, RT - 0.06, RT + 0.03, 2.35, 2.45)

# ---- first-floor white corner block (cafe / lobby / toilets over the entrance) -----
box(m, "Brick", 30.0, 53.3, -43.3, -30.0, 0.0, 4.55)          # brick ground floor
box(m, "White", 29.8, 53.45, -43.55, -29.9, 4.55, 8.8)        # white-clad upper floor
box(m, "Coping", 29.68, 53.57, -43.68, -29.78, 8.8, 9.1)      # parapet coping
box(m, "RoofGrey", 30.0, 53.3, -43.3, -30.0, 9.1, 9.22)
# panel seams on the white cladding
for s in range(31, 53, 3):
    box(m, "Concrete", s, s + 0.04, -43.565, -43.54, 4.6, 8.78)
for k in range(7):
    t = -42.4 + k * 1.9
    box(m, "Concrete", 53.45, 53.46, t, t + 0.04, 4.6, 8.78)
# south face: ribbon glazing, blank orange fascia panel, clerestory band
ST = -43.56
box(m, "Glass", 31.2, 52.6, ST - 0.10, ST + 0.06, 6.20, 7.62)
box(m, "GlassLite", 31.4, 36.8, ST - 0.105, ST + 0.06, 6.24, 6.9)   # reflected sky in panes
for s in [31.1 + k * 2.15 for k in range(11)]:
    box(m, "Frame", s, s + 0.08, ST - 0.13, ST + 0.06, 6.18, 7.64)
for z0, z1 in ((6.10, 6.20), (7.62, 7.74)):
    box(m, "Frame", 31.1, 52.7, ST - 0.13, ST + 0.06, z0, z1)
# blank orange fascia panel (former lettering band, no text)
box(m, "Orange", 34.2, 51.0, ST - 0.09, ST + 0.04, 5.05, 5.95)
# east face: ribbon glazing, blank orange cafe panel
ET = 53.46
box(m, "Glass", ET - 0.06, ET + 0.10, -42.4, -31.4, 6.20, 7.62)
for t in [-42.5 + k * 2.1 for k in range(7)]:
    box(m, "Frame", ET - 0.06, ET + 0.14, t, t + 0.08, 6.18, 7.64)
for z0, z1 in ((6.10, 6.20), (7.62, 7.74)):
    box(m, "Frame", ET - 0.06, ET + 0.14, -42.5, -31.3, z0, z1)
box(m, "Orange", ET - 0.04, ET + 0.09, -41.6, -32.4, 5.05, 5.95)
# ground-floor brick details on the east face: small windows and a service door
for t in (-39.5, -36.0, -32.5):
    box(m, "Glass", 53.30, 53.42, t - 1.0, t + 1.0, 1.6, 3.0)
    box(m, "Frame", 53.30, 53.44, t - 1.1, t + 1.1, 1.48, 1.62)
    box(m, "Frame", 53.30, 53.44, t - 1.1, t + 1.1, 2.98, 3.12)
    box(m, "Frame", 53.30, 53.44, t - 0.05, t + 0.05, 1.6, 3.0)
# corner rainwater pipe
box(m, "Black", 53.50, 53.62, -43.62, -43.50, 0.3, 9.05)

# ---- main entrance zone on the south frontage --------------------------------------
# dark glazed opening in the brick ground floor
box(m, "DoorDark", 34.6, 42.8, -43.42, -43.28, 0.05, 3.25)
box(m, "Glass", 35.3, 42.2, -43.44, -43.30, 0.15, 3.05)
for s in (35.3, 36.65, 38.0, 39.35, 40.7, 42.05):
    box(m, "Frame", s, s + 0.10, -43.48, -43.28, 0.1, 3.1)
box(m, "Frame", 35.2, 42.3, -43.48, -43.28, 3.02, 3.14)
# CLICKABLE ENTRANCE: glowing portal frame and bright blue glass doors (SAI_Enter*)
box(m, "EnterGlow", 34.3, 42.95, -43.85, -43.25, 3.14, 3.62)     # header beam
box(m, "EnterGlow", 34.3, 34.95, -43.85, -43.25, 0.10, 3.14)     # left pier
box(m, "EnterGlow", 42.3, 42.95, -43.85, -43.25, 0.10, 3.14)     # right pier
box(m, "EnterGlow", 34.3, 42.95, -44.05, -43.25, 0.0, 0.16)      # threshold plinth
box(m, "EnterGlow", 34.95, 42.3, -43.86, -43.78, 3.08, 3.18)     # transom glow strip
box(m, "EnterGlass", 35.05, 38.55, -43.62, -43.48, 0.16, 3.06)   # left door leaf
box(m, "EnterGlass", 38.70, 42.2, -43.62, -43.48, 0.16, 3.06)    # right door leaf
box(m, "EnterGlow", 38.56, 38.69, -43.66, -43.46, 0.16, 3.06)    # meeting stile
box(m, "EnterGlass", 35.25, 38.35, -43.64, -43.60, 1.05, 2.15)   # glass sheen
box(m, "EnterGlass", 38.9, 42.0, -43.64, -43.60, 1.05, 2.15)
# ventilated lobby roof edge over the doors, below the white block
box(m, "Concrete", 30.2, 53.2, -43.62, -43.2, 4.36, 4.55)

# ---- ribbed white entrance canopy projecting over the doors ------------------------
box(m, "RoofWhite", 30.6, 46.4, -45.4, -43.3, 3.94, 4.16)
box(m, "White", 30.6, 46.4, -45.44, -45.34, 3.94, 4.26)
box(m, "White", 30.54, 30.66, -45.4, -43.3, 3.94, 4.26)
box(m, "White", 46.34, 46.46, -45.4, -43.3, 3.94, 4.26)
for k in range(9):
    s = 31.5 + k * 1.75
    box(m, "Concrete", s, s + 0.12, -45.3, -43.3, 3.84, 3.96)   # underside ribs
for s in (31.2, 46.0):
    box(m, "Steel", s, s + 0.14, -45.15, -45.01, 0.1, 3.95)
box(m, "SkyGlass", 33.0, 44.0, -44.9, -43.7, 4.16, 4.20)         # glazed strip in canopy top

# ---- blue store-entrance canopy and trolley bay to the left ------------------------
box(m, "Blue", 22.8, 34.4, -47.1, -42.7, 3.32, 3.66)
box(m, "Blue", 22.8, 34.4, -47.1, -46.94, 3.20, 3.78)            # deep front fascia
box(m, "White", 24.4, 32.8, -47.13, -47.08, 3.32, 3.62)           # blank sign panel
box(m, "BlueLite", 22.8, 34.4, -47.1, -42.7, 3.24, 3.33)         # underside soffit
for s, t in ((23.15, -46.75), (34.05, -46.75), (23.15, -43.1), (34.05, -43.1)):
    box(m, "Steel", s - 0.06, s + 0.06, t - 0.06, t + 0.06, 0.10, 3.32)
for s in (23.15, 34.05):
    box(m, "Steel", s - 0.04, s + 0.04, -46.75, -43.1, 3.12, 3.20)  # tie rails
    box(m, "Steel", s - 0.04, s + 0.04, -46.75, -43.1, 2.90, 3.00)
box(m, "Lamp", 26.0, 26.9, -45.2, -44.9, 3.19, 3.24)
box(m, "Lamp", 30.2, 31.1, -45.2, -44.9, 3.19, 3.24)
# fenced trolley bay: steel rails and nested rows of orange/blue trolleys
for t in (-46.3, -45.2, -44.1):
    box(m, "Steel", 23.8, 33.8, t - 0.05, t + 0.05, 0.12, 0.42)
    box(m, "Steel", 23.8, 33.8, t - 0.05, t + 0.05, 0.88, 0.96)
    for s in (23.85, 28.75, 33.75):
        box(m, "Steel", s - 0.04, s + 0.04, t - 0.04, t + 0.04, 0.10, 0.96)
    for k in range(10):
        s = 24.2 + k * 0.92
        mat = ("Orange", "OrangeLite", "Blue", "BlueLite")[(k + int(abs(t) * 10)) % 4]
        box(m, mat, s, s + 0.62, t - 0.24, t + 0.24, 0.44, 0.92)
        box(m, "Steel", s - 0.03, s + 0.65, t - 0.26, t + 0.26, 0.92, 0.99)
        box(m, "Black", s + 0.05, s + 0.55, t - 0.20, t + 0.20, 0.12, 0.20)  # wheels
    box(m, "ShopWhite", 23.5, 23.8, t - 0.55, t + 0.55, 0.10, 1.15)          # bay end board

# ---- white north-light ridges over the east hall -----------------------------------
# south-east hall range (ridge axes run along s)
box(m, "Brick", 14.0, 51.3, -30.0, 10.0, 0.0, 10.2)
box(m, "Coping", 14.0, 51.5, -30.0, 10.0, 10.2, 10.5)
box(m, "RoofGrey", 14.0, 51.2, -30.0, 10.0, 10.5, 10.62)
for k in range(6):
    tc = -26.4 + k * 6.2
    ridge(m, "RoofWhite", 14.0, 51.2, tc, 3.05, 10.6, 12.35, shift=0.95)
    box(m, "Steel", 14.0, 51.2, tc + 0.86, tc + 1.04, 12.35, 12.44)
    # pale north-light strip on the gentle slope
    m.solid(
        "SkyGlass",
        [(15.0, tc - 2.45, 10.78), (50.6, tc - 2.45, 10.78), (50.6, tc + 0.55, 12.32), (15.0, tc + 0.55, 12.32)],
        [(0, 1, 2, 3)],
        recalc=False,
    )
# north-central hall range
box(m, "Brick", 14.0, 30.0, 10.0, 44.0, 0.0, 10.2)
box(m, "Coping", 14.0, 30.2, 10.0, 44.15, 10.2, 10.5)
box(m, "RoofGrey", 14.0, 30.0, 10.0, 44.0, 10.5, 10.62)
for k in range(6):
    tc = 12.7 + k * 5.55
    ridge(m, "RoofWhite", 14.0, 30.0, tc, 2.78, 10.6, 12.1, shift=0.85)
    box(m, "Steel", 14.0, 30.0, tc + 0.77, tc + 0.93, 12.1, 12.18)
    m.solid(
        "SkyGlass",
        [(14.6, tc - 2.25, 10.77), (29.4, tc - 2.25, 10.77), (29.4, tc + 0.5, 12.07), (14.6, tc + 0.5, 12.07)],
        [(0, 1, 2, 3)],
        recalc=False,
    )

# ---- domed octagonal lantern over the lobby / atrium roof --------------------------
octa(m, "RoofWhite", 33.0, -17.0, 5.0, 10.62, 11.35)
octa(m, "Glass", 33.0, -17.0, 4.6, 11.35, 12.15)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    s, t = 33.0 + 4.65 * math.cos(a), -17.0 + 4.65 * math.sin(a)
    box(m, "Steel", s - 0.09, s + 0.09, t - 0.09, t + 0.09, 11.35, 12.15)
octa(m, "RoofWhite", 33.0, -17.0, 5.0, 12.15, 12.45)
m.cone("RoofGrey", [(33.0 + 4.6 * math.cos(math.pi / 8 + k * math.pi / 4), -17.0 + 4.6 * math.sin(math.pi / 8 + k * math.pi / 4), 12.45) for k in range(8)], (33.0, -17.0, 13.85))
box(m, "Steel", 32.86, 33.14, -17.14, -16.86, 13.8, 14.35)

# ---- long brick east elevation along s = 51.3 with small high square windows -------
for k in range(12):
    t = -26.5 + k * 5.6
    box(m, "Glass", 51.30, 51.44, t, t + 1.7, 7.3, 8.5)
    box(m, "Concrete", 51.30, 51.46, t - 0.16, t + 1.86, 7.14, 7.3)
    box(m, "Concrete", 51.30, 51.46, t - 0.16, t + 1.86, 8.5, 8.66)
    box(m, "Concrete", 51.30, 51.46, t - 0.16, t, 7.3, 8.5)
    box(m, "Concrete", 51.30, 51.46, t + 1.7, t + 1.86, 7.3, 8.5)
    box(m, "Frame", 51.30, 51.43, t + 0.82, t + 0.88, 7.3, 8.5)
box(m, "Concrete", 51.28, 51.42, -30.0, 44.0, 9.35, 10.25)   # concrete band under eaves
# blank blue sign panel on the east wall near the corner
box(m, "Frame", 51.30, 51.44, -28.8, -21.8, 5.1, 6.25)
box(m, "Blue", 51.30, 51.47, -28.6, -22.0, 5.24, 6.11)
for t in (-28.0, -14.0, 0.0, 14.0, 28.0, 42.0):
    box(m, "Black", 51.30, 51.45, t, t + 0.13, 0.2, 10.2)   # downpipes
# service ramp door on east elevation
box(m, "Shutter", 51.30, 51.42, 22.0, 26.2, 0.05, 3.9)
box(m, "RoofDark", 51.28, 51.46, 21.85, 26.35, 3.9, 4.12)

# ---- north-east car-park deck block (grey roof, concrete parapet) ------------------
box(m, "Concrete", 30.0, 51.4, 10.0, 44.0, 0.0, 9.4)
box(m, "Coping", 29.8, 51.6, 9.8, 44.2, 9.4, 10.05)
box(m, "RoofGrey", 30.0, 51.4, 10.0, 44.0, 10.0, 10.15)
# open parking decks: dark horizontal slots with concrete columns and parapet bands
for z0, z1 in ((2.6, 3.5), (5.4, 6.3), (7.9, 8.6)):
    box(m, "RoofDark", 51.4, 51.46, 11.5, 42.5, z0, z1)          # east face openings
    box(m, "RoofDark", 31.5, 50.5, 9.94, 10.0, z0, z1)           # south face openings
    for k in range(8):
        t = 11.0 + k * 4.4
        box(m, "Concrete", 51.40, 51.52, t, t + 0.55, z0 - 0.1, z1 + 0.1)
    for k in range(5):
        s = 31.0 + k * 4.6
        box(m, "Concrete", s, s + 0.6, 9.90, 10.02, z0 - 0.1, z1 + 0.1)
# low grey ridges on the deck roof
for tc in (16.0, 23.0, 30.0, 37.0):
    ridge(m, "Concrete", 31.6, 50.0, tc, 2.6, 10.15, 11.15)
    box(m, "RoofGrey", 31.6, 50.0, tc - 2.65, tc + 2.65, 11.15, 11.24)
# stair / lift tower at the south-east corner of the deck
box(m, "Coping", 43.8, 49.2, 8.4, 12.0, 0.0, 11.6)
box(m, "RoofGrey", 43.6, 49.4, 8.2, 12.2, 11.6, 11.85)
box(m, "GlassLite", 45.0, 48.0, 8.36, 8.44, 5.0, 10.4)

# ---- north-west bulk store wing and loading canopy ---------------------------------
box(m, "Brick", -49.4, -32.0, 31.0, 49.0, 0.0, 3.2)
box(m, "White", -49.4, -32.0, 31.0, 49.0, 3.2, 5.7)
box(m, "Coping", -49.6, -31.8, 30.8, 49.2, 5.7, 5.95)
box(m, "RoofGrey", -49.4, -32.0, 31.0, 49.0, 5.95, 6.08)
# loading canopy roof with steel posts over the service yard (south of the wing)
box(m, "RoofWhite", -49.6, -30.0, 27.0, 33.0, 4.15, 4.42)
box(m, "White", -49.6, -30.0, 26.9, 27.05, 4.15, 4.50)
for s in (-49.3, -42.5, -35.8, -30.2):
    for t in (27.2, 32.7):
        box(m, "Steel", s - 0.08, s + 0.08, t - 0.08, t + 0.08, 0.1, 4.15)
for s in (-45.5, -38.5, -34.0):
    box(m, "Steel", s - 0.06, s + 0.06, 27.05, 32.9, 4.02, 4.10)
for k in range(4):
    s = -46.8 + k * 3.6
    box(m, "Shutter", s, s + 2.8, 30.94, 31.02, 0.05, 3.1)       # roller doors on south face
    box(m, "RoofDark", s - 0.12, s + 2.92, 30.92, 31.06, 3.1, 3.24)
# roof vents and a white stack on the wing
box(m, "RoofWhite", -44.0, -40.5, 38.0, 41.5, 6.08, 7.0)
box(m, "RoofWhite", -38.0, -35.0, 43.0, 46.0, 6.08, 6.7)
# service yard bins, cages and a gas tank
for s, t in ((-46.0, 28.4), (-40.0, 28.4), (-36.5, 28.4)):
    box(m, "RoofDark", s, s + 1.8, t - 0.7, t + 0.7, 0.1, 1.35)
box(m, "Steel", -48.8, -47.6, 34.0, 36.4, 0.1, 1.5)

# ---- blue-roofed glass bus shelter in front of the store ---------------------------
m.loft(
    "Blue",
    [(3.5, -47.65, 2.32), (3.5, -47.0, 2.78), (3.5, -46.2, 2.92), (3.5, -45.4, 2.78), (3.5, -44.75, 2.32)],
    [(16.5, -47.65, 2.32), (16.5, -47.0, 2.78), (16.5, -46.2, 2.92), (16.5, -45.4, 2.78), (16.5, -44.75, 2.32)],
)
box(m, "Glass", 4.2, 15.8, -46.98, -46.92, 0.30, 2.30)            # back glass screen
box(m, "Glass", 4.2, 4.26, -46.92, -45.0, 0.30, 2.30)             # west end glass
box(m, "Glass", 15.74, 15.8, -46.92, -45.0, 0.30, 2.30)           # east end glass
for s, t in ((4.0, -47.0), (15.95, -47.0), (4.0, -45.1), (15.95, -45.1), (10.0, -47.0), (10.0, -45.1)):
    box(m, "Steel", s - 0.06, s + 0.06, t - 0.06, t + 0.06, 0.05, 2.34 if t < -46 else 2.60)
box(m, "Steel", 4.05, 15.9, -47.05, -46.95, 2.28, 2.36)
box(m, "Steel", 4.05, 15.9, -45.15, -45.05, 2.28, 2.36)
box(m, "Steel", 5.0, 14.0, -46.5, -45.95, 0.42, 0.50)             # bench
for s in (5.6, 13.4):
    box(m, "Steel", s - 0.06, s + 0.06, -46.3, -46.1, 0.05, 0.42)
box(m, "Blue", 3.5, 16.5, -47.68, -47.6, 2.20, 2.38)              # front fascia lip
box(m, "White", 7.5, 12.5, -47.70, -47.66, 2.24, 2.36)            # blank name board
# low steel bollards along the footway
for k in range(22):
    s = -46.0 + k * 4.5
    if 22.5 < s < 34.5 or 3.2 < s < 16.8:
        continue
    box(m, "Black", s - 0.07, s + 0.07, -44.05, -43.91, 0.10, 0.92)
    box(m, "Steel", s - 0.075, s + 0.075, -44.055, -43.905, 0.92, 0.99)
# two cycle stands / bench near the east end
box(m, "Steel", 48.0, 48.08, -44.0, -42.9, 0.10, 0.85)
box(m, "Steel", 50.0, 50.08, -44.0, -42.9, 0.10, 0.85)
box(m, "Steel", 48.0, 50.08, -43.55, -43.47, 0.62, 0.70)

# ====================================================================== INTERIOR
st = Model(MATS)

# ---- cutaway base slab and floor finishes -----------------------------------------
box(st, "ConcreteDk", -46.2, 51.3, -43.2, 44.2, -0.35, 0.0)
# sales floors (cream tile)
box(st, "FloorTile", -45.6, 13.5, -33.2, 25.6, 0.0, 0.08)          # main hall
box(st, "FloorTile", 13.5, 31.9, -29.7, 44.0, 0.0, 0.08)           # west strip of east hall
box(st, "FloorTile", 31.9, 50.9, -9.3, 10.0, 0.0, 0.08)            # east of cafe base
box(st, "FloorTile", 13.5, 29.9, -9.3, 10.0, 0.0, 0.08)
# pale grey circulation band along the front of the sales floor
box(st, "ShopGrey", -45.6, 13.5, -32.2, -30.4, 0.08, 0.086)
box(st, "ShopGrey", 13.5, 31.9, -29.7, -28.0, 0.08, 0.086)
# lobby floor
box(st, "FloorGrey", 27.0, 45.0, -43.0, -29.7, 0.0, 0.085)
for k in range(8):
    s = 27.6 + k * 2.2
    box(st, "FloorTile", s, s + 0.12, -42.9, -29.8, 0.085, 0.092)   # pale tile inlay lines
box(st, "FloorTile", 27.0, 45.0, -43.0, -42.7, 0.085, 0.095)       # door mat strip
# escalator / stair footprint pad and landing
box(st, "FloorGrey", 34.6, 35.6, -33.4, -29.8, 0.085, 0.10)

# ---- cutaway perimeter: tall walls at the back, low walls nearest the camera ------
box(st, "ShopWhite", -45.95, -45.55, -33.6, 25.9, 0.0, 5.2)
box(st, "Coping", -46.05, -45.45, -33.7, 26.0, 5.2, 5.35)
box(st, "ShopWhite", -45.95, 14.3, 25.55, 25.95, 0.0, 5.2)
box(st, "Coping", -46.05, 14.4, 25.45, 26.05, 5.2, 5.35)
box(st, "Blue", -45.6, 14.0, 25.50, 25.56, 4.35, 4.75)              # blank wall band
box(st, "Orange", -45.6, 14.0, 25.49, 25.56, 3.92, 4.25)
box(st, "ShopWhite", 14.0, 30.25, 43.55, 43.95, 0.0, 5.2)
box(st, "Coping", 13.9, 30.35, 43.45, 44.05, 5.2, 5.35)
box(st, "ShopWhite", 29.95, 30.30, 25.95, 43.6, 0.0, 5.2)
# low white cutaway walls with grey cap
box(st, "ShopWhite", -45.8, 27.2, -33.5, -33.15, 0.0, 0.88)
box(st, "ShopGrey", -45.85, 27.25, -33.55, -33.10, 0.88, 0.98)
box(st, "ShopWhite", 45.0, 51.0, -29.9, -29.55, 0.0, 0.88)
box(st, "ShopGrey", 44.95, 51.05, -29.95, -29.50, 0.88, 0.98)
box(st, "ShopWhite", 44.85, 45.15, -42.8, -29.9, 0.0, 0.88)
box(st, "ShopGrey", 44.80, 45.20, -42.85, -29.85, 0.88, 0.98)
box(st, "ShopWhite", 50.8, 51.1, -9.2, 10.0, 0.0, 0.88)
box(st, "ShopGrey", 50.75, 51.15, -9.25, 10.05, 0.88, 0.98)
# low front wall either side of the exit portal in the lobby
box(st, "ShopWhite", 27.0, 34.85, -43.05, -42.75, 0.0, 0.88)
box(st, "ShopGrey", 26.95, 34.90, -43.10, -42.70, 0.88, 0.98)
box(st, "ShopWhite", 42.85, 45.0, -43.05, -42.75, 0.0, 0.88)
box(st, "ShopGrey", 42.80, 45.05, -43.10, -42.70, 0.88, 0.98)

# ---- grocery aisles of colourful stock --------------------------------------------
AISLE_ROWS = (-25.0, -20.0, -15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0)
AISLE_SPLITS = ((-43.0, -28.0), (-27.0, -12.0), (-7.0, 8.0))
for ri, tc in enumerate(AISLE_ROWS):
    for si, (s0, s1) in enumerate(AISLE_SPLITS):
        box(st, "ShopGrey", s0, s1, tc - 0.48, tc + 0.48, 0.10, 0.24)
        box(st, "ShopWhite", s0, s1, tc - 0.07, tc + 0.07, 0.24, 1.86)
        nb = max(1, int((s1 - s0 - 0.2) / 1.9))
        bw = (s1 - s0 - 0.24) / nb
        for li, zs in enumerate((0.44, 0.88, 1.32, 1.76)):
            box(st, "ShopWhite", s0, s1, tc - 0.50, tc + 0.50, zs - 0.05, zs + 0.02)
            for b in range(nb):
                a = s0 + 0.12 + b * bw
                w = bw - 0.10
                h = 0.19 + (rnd(ri * 53 + b * 7 + li * 3 + si * 19) % 15) * 0.01
                if li < 3:
                    m1 = PRODUCTS[rnd(ri * 997 + si * 131 + li * 37 + b * 11) % len(PRODUCTS)]
                    box(st, m1, a, a + w, tc - 0.45, tc - 0.09, zs + 0.02, zs + 0.02 + h)
                    m2 = PRODUCTS[rnd(ri * 911 + si * 113 + li * 41 + b * 17 + 3) % len(PRODUCTS)]
                    box(st, m2, a + 0.04, a + w - 0.04, tc + 0.09, tc + 0.45, zs + 0.02, zs + 0.02 + h)
                else:
                    m1 = PRODUCTS[rnd(ri * 733 + si * 71 + b * 23 + 5) % len(PRODUCTS)]
                    box(st, m1, a, a + w, tc - 0.42, tc + 0.42, zs + 0.02, zs + 0.24)
        # blank orange end-cap promo boards
        for sx in (s0 - 0.05, s1):
            box(st, "Orange", sx, sx + 0.05, tc - 0.40, tc + 0.40, 1.05, 1.58)
            box(st, "ShopWhite", sx - 0.01, sx + 0.06, tc - 0.44, tc + 0.44, 1.58, 1.64)

# ---- fresh produce: tiered wooden stands along the west wall and islands ----------
for k in range(4):
    t0 = -29.0 + k * 3.6
    box(st, "Wood", -43.6, -42.4, t0, t0 + 3.0, 0.08, 0.72)
    box(st, "WoodDk", -43.7, -42.3, t0 + 0.1, t0 + 2.9, 0.72, 0.80)
    for j in range(4):
        mat = ("ProdGreen", "ProdOrange", "ProdRed", "ProdYellow")[(k + j) % 4]
        box(st, mat, -43.35, -42.65, t0 + 0.15 + j * 0.68, t0 + 0.72 + j * 0.68, 0.80, 1.02)
for k in range(3):
    tc = -27.4 + k * 3.2
    box(st, "Wood", -39.5, -33.0, tc - 0.95, tc + 0.95, 0.08, 0.68)
    box(st, "WoodDk", -39.6, -32.9, tc - 1.05, tc + 1.05, 0.68, 0.76)
    for j in range(6):
        mat = ("ProdGreen", "ProdOrange", "ProdYellow", "ProdRed", "ProdGreen", "ProdPink")[(j + k) % 6]
        box(st, mat, -39.25 + j * 1.0, -38.75 + j * 1.0, tc - 0.82, tc + 0.82, 0.76, 0.94)
# promo display in the front cross aisle
box(st, "Orange", -38.5, -35.5, -31.9, -30.9, 0.08, 0.55)
box(st, "ProdRed", -38.2, -36.8, -31.75, -31.05, 0.55, 0.90)
box(st, "ProdYellow", -36.6, -35.8, -31.75, -31.05, 0.55, 0.85)

# ---- bakery counter and blank menu board against the west wall --------------------
box(st, "ShopWhite", -45.5, -43.7, -12.0, -3.0, 0.08, 0.92)        # counter base
box(st, "Wood", -45.55, -43.65, -12.05, -2.95, 0.92, 1.00)         # counter top
box(st, "GlassLite", -44.6, -44.52, -11.6, -3.4, 1.0, 1.55)        # sneeze guard glass
box(st, "Steel", -44.62, -44.50, -11.6, -3.4, 1.52, 1.58)
for k in range(4):
    box(st, "Bread", -44.45, -44.0, -11.2 + k * 2.0, -9.8 + k * 2.0, 1.0, 1.22)
    box(st, "Bread", -44.1, -43.7, -10.9 + k * 2.0, -10.0 + k * 2.0, 1.0, 1.28)
box(st, "WoodDk", -45.52, -45.42, -12.6, -2.4, 2.05, 3.30)        # blank menu board frame
box(st, "Black", -45.44, -45.38, -12.45, -2.55, 2.20, 3.15)
for k in range(4):
    box(st, "Cream", -45.41, -45.37, -12.15 + k * 2.35, -10.75 + k * 2.35, 2.38, 2.95)
box(st, "Steel", -45.5, -43.8, -12.2, -3.1, 3.45, 3.55)            # hanging gantry strip

# ---- chilled wall along the north wall --------------------------------------------
box(st, "ShopWhite", -43.5, 12.0, 24.25, 25.5, 0.08, 2.35)
box(st, "Blue", -43.5, 12.0, 24.15, 24.26, 2.35, 2.80)             # blue fascia
box(st, "White", -42.0, 10.5, 24.10, 24.15, 2.46, 2.68)            # blank white strip
for k in range(18):
    s = -43.0 + k * 3.05
    box(st, "GlassLite", s, s + 2.7, 24.05, 24.16, 0.25, 2.25)
    for dx in (0.0, 2.64):
        box(st, "Steel", s + dx - 0.03, s + dx + 0.03, 24.09, 24.20, 0.25, 2.25)
    box(st, "Lamp", s + 0.1, s + 2.6, 24.06, 24.12, 2.22, 2.28)     # door header light
    pm = PRODUCTS[(k * 5 + 1) % len(PRODUCTS)]
    box(st, pm, s + 0.18, s + 2.52, 24.10, 24.14, 0.45, 0.95)
    pm2 = PRODUCTS[(k * 3 + 4) % len(PRODUCTS)]
    box(st, pm2, s + 0.18, s + 2.52, 24.10, 24.14, 1.15, 1.70)
# low freezer chests in front of the chilled wall
for k in range(5):
    s = -41.0 + k * 4.2
    box(st, "ShopWhite", s, s + 3.0, 22.5, 23.6, 0.08, 0.86)
    box(st, "GlassLite", s + 0.1, s + 2.9, 22.58, 23.52, 0.86, 0.94)
    box(st, "BlueLite", s + 0.15, s + 1.45, 22.7, 23.4, 0.70, 0.88)
    box(st, "ProdCyan", s + 1.55, s + 2.85, 22.7, 23.4, 0.70, 0.88)

# ---- checkouts and self-service tills at the front-east of the main hall ----------
for k in range(4):
    s = 0.6 + k * 3.0
    box(st, "ShopGrey", s, s + 1.35, -31.0, -23.8, 0.08, 0.86)      # checkout counter along t
    box(st, "Blue", s, s + 0.14, -31.0, -23.8, 0.08, 0.92)          # blue end panel
    box(st, "Black", s + 0.15, s + 1.25, -30.6, -27.6, 0.86, 0.92)  # belt
    box(st, "Steel", s + 0.30, s + 1.10, -25.2, -24.3, 0.86, 0.96)  # packing shelf
    box(st, "ShopGrey", s + 0.55, s + 0.85, -24.5, -24.2, 0.96, 1.42)  # till pillar
    box(st, "Lamp", s + 0.42, s + 0.98, -24.46, -24.18, 1.42, 1.74)    # till screen
    box(st, "Orange", s + 0.1, s + 1.25, -23.82, -23.76, 0.60, 0.86)   # blank lane sign
    box(st, "ShopWhite", s + 1.35, s + 1.45, -31.0, -29.8, 0.08, 1.05) # lane divider
# self-service till pods (four small units)
for k in range(4):
    s = 11.6
    t = -22.4 + k * 2.0
    box(st, "ShopGrey", s - 0.85, s + 0.55, t, t + 1.25, 0.08, 0.90)
    box(st, "BlueLite", s - 0.85, s - 0.72, t, t + 1.25, 0.08, 0.95)
    box(st, "Lamp", s - 0.25, s + 0.25, t + 0.42, t + 0.52, 0.90, 1.46)
    box(st, "Black", s - 0.60, s + 0.30, t + 0.15, t + 1.0, 0.90, 0.94)
    box(st, "Orange", s - 0.85, s + 0.55, t - 0.06, t, 1.55, 1.85)   # small blank sign above
    box(st, "Steel", s + 0.35, s + 0.45, t + 0.3, t + 0.36, 0.08, 1.7)

# ---- customer service desk ---------------------------------------------------------
box(st, "ShopWhite", 14.4, 20.2, -31.0, -30.2, 0.08, 1.02)
box(st, "Wood", 14.3, 20.3, -31.05, -30.15, 1.02, 1.10)
box(st, "Blue", 14.4, 20.2, -30.22, -30.16, 0.35, 0.98)
box(st, "GlassLite", 17.4, 20.0, -30.6, -30.5, 1.10, 1.72)          # screen
box(st, "Steel", 17.35, 20.05, -30.62, -30.48, 1.72, 1.78)
box(st, "ShopWhite", 14.4, 20.2, -29.0, -28.4, 0.08, 2.5)           # back wall / doorway surround
box(st, "Blue", 14.4, 20.2, -29.02, -28.95, 1.9, 2.42)              # blank blue sign band
box(st, "DoorDark", 16.2, 18.0, -29.05, -28.95, 0.08, 2.15)         # door behind desk
box(st, "ShopWhite", 13.4, 13.7, -30.2, -28.4, 0.08, 0.95)          # low side return

# ---- fashion / homeware tables under the dome and east ----sales floor -----------
for k in range(3):
    s = 34.0 + k * 5.0
    box(st, "ShopWhite", s, s + 2.8, -25.0, -22.6, 0.08, 0.82)
    box(st, "Wood", s + 0.05, s + 2.75, -24.95, -22.65, 0.82, 0.87)
    for j in range(3):
        mat = PRODUCTS[(k * 3 + j * 2) % len(PRODUCTS)]
        box(st, mat, s + 0.2 + j * 0.85, s + 0.85 + j * 0.85, -24.7, -23.0, 0.87, 1.06)
for k in range(3):
    s = 35.0 + k * 4.8
    box(st, "ShopGrey", s, s + 2.2, -4.2, -2.2, 0.08, 1.55)          # low gondola units
    for j in range(3):
        mat = PRODUCTS[(k * 4 + j * 3) % len(PRODUCTS)]
        box(st, mat, s + 0.08, s + 0.72 + j * 0.48, -4.12 + (j % 2) * 0.9, -3.6 + (j % 2) * 0.9, 1.55, 1.85)

# ---- shorter aisles filling the east sales floor between service desk and Argos ---
for ri, tc in enumerate((-26.0, -21.2, -16.4, -11.6)):
    for si, (s0, s1) in enumerate(((16.2, 20.0), (22.0, 29.4))):
        box(st, "ShopGrey", s0, s1, tc - 0.48, tc + 0.48, 0.08, 0.24)
        box(st, "ShopWhite", s0, s1, tc - 0.07, tc + 0.07, 0.24, 1.86)
        box(st, "ShopWhite", s0, s1, tc - 0.50, tc + 0.50, 1.79, 1.86)
        nb = 3 if si == 0 else 5
        bw = (s1 - s0 - 0.18) / nb
        for li, zs in enumerate((0.44, 0.88, 1.32)):
            box(st, "ShopWhite", s0, s1, tc - 0.50, tc + 0.50, zs - 0.05, zs + 0.02)
            for b in range(nb):
                a = s0 + 0.09 + b * bw
                w = bw - 0.09
                h = 0.20 + (rnd(ri * 47 + b * 13 + li * 5 + si * 23) % 13) * 0.01
                m1 = PRODUCTS[rnd(ri * 877 + si * 101 + li * 43 + b * 19 + 7) % len(PRODUCTS)]
                box(st, m1, a, a + w, tc - 0.45, tc - 0.09, zs + 0.02, zs + 0.02 + h)
                m2 = PRODUCTS[rnd(ri * 613 + si * 97 + li * 31 + b * 29 + 11) % len(PRODUCTS)]
                box(st, m2, a + 0.04, a + w - 0.04, tc + 0.09, tc + 0.45, zs + 0.02, zs + 0.02 + h)
        for sx in (s0 - 0.05, s1):
            box(st, "Orange", sx, sx + 0.05, tc - 0.40, tc + 0.40, 1.05, 1.58)
# promo pallet stacks near the entrance side of the east sales floor
for k, (cs, ct, mat) in enumerate(((24.6, 4.0, "ProdRed"), (26.8, 4.2, "ProdBlue"), (25.6, 2.2, "ProdYellow"), (20.5, 6.5, "ProdGreen"), (22.6, 6.8, "ProdOrange"))):
    box(st, "Wood", cs - 0.55, cs + 0.55, ct - 0.45, ct + 0.45, 0.08, 0.24)
    box(st, mat, cs - 0.50, cs + 0.50, ct - 0.40, ct + 0.40, 0.24, 0.76)
    box(st, mat, cs - 0.42, cs + 0.42, ct - 0.34, ct + 0.34, 0.76, 1.16)
    box(st, "ShopWhite", cs - 0.30, cs + 0.30, ct - 0.02, ct + 0.02, 1.16, 1.42)

# ---- Argos concession: teal walls, red fascia panel, white tables, glass partition ----
box(st, "Carpet", 16.0, 28.6, 12.8, 27.0, 0.08, 0.105)
box(st, "Teal", 16.15, 16.45, 13.0, 27.0, 0.10, 3.05)              # west wall
box(st, "Teal", 16.0, 28.6, 26.7, 27.0, 0.10, 3.05)                # north back wall
box(st, "TealLite", 16.0, 28.6, 26.68, 26.72, 0.12, 1.10)          # wall lining
box(st, "ShopWhite", 16.15, 28.6, 26.65, 27.0, 3.05, 3.35)         # wall head
# south glass partition with framed opening and red fascia band
box(st, "GlassLite", 16.45, 28.4, 13.0, 13.07, 0.10, 2.65)
for s in (16.45, 19.2, 22.0, 24.8, 27.6, 28.4):
    box(st, "Frame", s - 0.06, s + 0.06, 12.94, 13.10, 0.10, 2.65)
box(st, "Frame", 16.45, 28.4, 12.94, 13.10, 2.58, 2.72)
box(st, "DoorDark", 20.0, 22.0, 13.01, 13.08, 0.10, 2.55)          # entrance gap trim
box(st, "Frame", 20.0, 20.08, 12.94, 13.12, 0.10, 2.6)
box(st, "Frame", 21.92, 22.0, 12.94, 13.12, 0.10, 2.6)
box(st, "ShopWhite", 16.2, 28.6, 12.90, 13.05, 2.72, 3.30)         # white fascia backing
box(st, "RedBright", 17.2, 27.8, 12.82, 12.95, 2.80, 3.26)         # blank red fascia panel
box(st, "ShopWhite", 16.4, 28.5, 12.76, 12.86, 3.26, 3.40)
# white square columns with bright light panels
for cs, ct in ((18.2, 15.6), (26.0, 15.6), (18.2, 24.6), (26.0, 24.6)):
    box(st, "ShopWhite", cs - 0.28, cs + 0.28, ct - 0.28, ct + 0.28, 0.10, 3.05)
    box(st, "Lamp", cs - 0.42, cs + 0.42, ct - 0.42, ct + 0.42, 3.02, 3.10)
# white display tables with small product boxes
for k, (cs, ct) in enumerate(((19.8, 17.8), (22.6, 17.8), (25.2, 17.8), (19.8, 21.6), (22.6, 21.6), (25.2, 21.6), (20.4, 24.4), (24.4, 24.4))):
    box(st, "ShopWhite", cs - 1.0, cs + 1.0, ct - 0.65, ct + 0.65, 0.10, 0.78)
    box(st, "ShopGrey", cs - 0.95, cs + 0.95, ct - 0.60, ct + 0.60, 0.78, 0.82)
    for j in range(4):
        mat = ("ProdBlue", "ProdOrange", "ShopWhite", "ProdRed", "ProdGreen", "ProdCyan")[(k + j * 2) % 6]
        box(st, mat, cs - 0.85 + j * 0.44, cs - 0.55 + j * 0.44, ct - 0.45 + (j % 2) * 0.1, ct + 0.15 + (j % 2) * 0.1, 0.82, 0.82 + 0.12 + (j % 3) * 0.07)
# shelving bays on the teal back wall with stock
for k in range(5):
    s = 17.2 + k * 2.2
    box(st, "ShopWhite", s, s + 1.9, 26.35, 26.7, 0.10, 2.45)
    for li, zs in enumerate((0.55, 1.05, 1.55, 2.05)):
        box(st, "ShopGrey", s + 0.04, s + 1.86, 26.30, 26.36, zs, zs + 0.05)
        for j in range(3):
            mat = PRODUCTS[(k * 7 + li * 5 + j * 3) % len(PRODUCTS)]
            box(st, mat, s + 0.12 + j * 0.58, s + 0.56 + j * 0.58, 26.20, 26.32, zs + 0.05, zs + 0.32)
# service counter / collection desk by the entrance
box(st, "ShopWhite", 23.2, 25.6, 14.2, 15.2, 0.10, 0.95)
box(st, "Wood", 23.15, 25.65, 14.15, 15.25, 0.95, 1.02)
box(st, "Blue", 23.2, 25.6, 14.14, 15.2, 0.35, 0.92)
box(st, "Lamp", 23.9, 24.2, 14.75, 14.8, 1.02, 1.38)
box(st, "Black", 24.75, 25.15, 14.74, 14.8, 1.02, 1.42)

# ---- entrance lobby: orange gradient welcome wall and glazed partition ------------
GRAD = ("Grad1", "Grad2", "Grad2", "Grad3", "Grad3", "Grad4", "Grad4", "Grad5")
for k, mat in enumerate(GRAD):
    t = -41.6 + k * 1.32
    box(st, mat, 27.05, 27.28, t, t + 1.35, 0.12, 3.12)
box(st, "Frame", 27.00, 27.30, -42.3, -42.0, 0.08, 3.30)             # west wall frame ends
box(st, "Frame", 27.00, 27.30, -31.0, -30.7, 0.08, 3.30)
box(st, "ShopWhite", 26.95, 27.30, -42.3, -30.7, 3.12, 3.60)         # west wall header
box(st, "Orange", 27.26, 27.31, -42.15, -30.85, 3.20, 3.50)          # blank orange header band
box(st, "Frame", 27.27, 27.34, -38.8, -36.4, 1.25, 2.65)             # poster on the gradient wall
box(st, "White", 27.32, 27.37, -38.68, -36.52, 1.37, 2.53)
box(st, "Orange", 27.36, 27.39, -38.5, -36.7, 1.95, 2.15)            # blank poster band
# white and glazed partition between the lobby and sales floor (under the stairs)
box(st, "ShopWhite", 27.30, 35.8, -30.08, -29.82, 0.08, 1.0)
box(st, "GlassLite", 27.60, 35.8, -30.00, -29.90, 1.0, 2.85)
box(st, "ShopWhite", 27.30, 35.8, -30.08, -29.82, 2.85, 3.35)
for s in (27.6, 29.8, 32.0, 34.2, 35.74):
    box(st, "Frame", s - 0.06, s + 0.06, -30.06, -29.84, 0.9, 2.92)
box(st, "Orange", 27.45, 35.7, -30.12, -30.06, 2.95, 3.24)           # blank orange band
# glazed partition between lobby and sales floor (with a wide opening)
for a, b in ((35.8, 38.4), (41.6, 45.0)):
    box(st, "GlassLite", a, b, -29.98, -29.90, 0.08, 2.85)
    for s in (a, b):
        box(st, "Frame", s - 0.06, s + 0.06, -30.05, -29.84, 0.08, 2.95)
    box(st, "Frame", a, b, -30.05, -29.84, 2.85, 2.97)
    nm = max(1, int((b - a) / 1.4))
    for k in range(1, nm):
        s = a + (b - a) * k / nm
        box(st, "Frame", s - 0.04, s + 0.04, -30.00, -29.87, 0.08, 2.86)
box(st, "Steel", 38.4, 38.5, -30.04, -29.86, 0.08, 2.95)
box(st, "Steel", 41.5, 41.6, -30.04, -29.86, 0.08, 2.95)

# rows of nested orange and blue trolleys in the lobby
for ri, tr in enumerate((-41.5, -40.5, -39.5)):
    for k in range(12):
        s = 28.4 + k * 0.62
        mat = ("Orange", "OrangeLite", "Blue", "BlueLite")[(k + ri) % 4]
        box(st, mat, s, s + 0.56, tr - 0.30, tr + 0.30, 0.30, 0.80)
        box(st, "ShopWhite", s + 0.06, s + 0.50, tr - 0.26, tr + 0.26, 0.80, 0.92)   # child seat / basket top
        box(st, "Steel", s + 0.03, s + 0.59, tr - 0.33, tr + 0.33, 0.96, 1.02)        # handle
        box(st, "Steel", s + 0.07, s + 0.53, tr - 0.27, tr + 0.27, 0.22, 0.31)        # underframe
    box(st, "Steel", 28.25, 36.25, tr - 0.42, tr - 0.34, 0.10, 0.34)   # low front rail
    box(st, "Steel", 28.25, 36.25, tr - 0.42, tr - 0.34, 0.92, 0.98)   # top rail
    box(st, "Steel", 28.25, 28.33, tr - 0.42, tr + 0.42, 0.10, 1.08)
    box(st, "Steel", 36.17, 36.25, tr - 0.42, tr + 0.42, 0.10, 1.08)
    box(st, "ShopWhite", 28.15, 28.25, tr - 0.50, tr + 0.50, 0.10, 1.28)              # bay end board
    box(st, "Orange", 28.10, 28.16, tr - 0.40, tr + 0.40, 0.90, 1.22)

# suspended tube lights over the lobby
for t in (-39.0, -36.2, -33.4):
    for s in (28.6, 31.8, 35.0, 38.4, 41.4):
        box(st, "Lamp", s, s + 1.5, t - 0.055, t + 0.055, 3.52, 3.60)
        box(st, "Steel", s + 0.10, s + 0.14, t - 0.02, t + 0.02, 3.60, 4.30)
        box(st, "Steel", s + 1.36, s + 1.40, t - 0.02, t + 0.02, 3.60, 4.30)

# CLICKABLE EXIT: framed doorway at the lobby's south edge (SAI_Exit*)
box(st, "ExitGlow", 34.8, 42.8, -43.08, -42.45, 3.05, 3.55)           # header beam
box(st, "ExitGlow", 34.8, 35.45, -43.08, -42.45, 0.08, 3.05)          # left pier
box(st, "ExitGlow", 42.15, 42.8, -43.08, -42.45, 0.08, 3.05)          # right pier
box(st, "ExitGlow", 34.8, 42.8, -43.45, -42.45, 0.0, 0.14)            # threshold
box(st, "ExitGlow", 35.45, 42.15, -43.04, -42.92, 3.0, 3.10)          # transom strip
box(st, "ExitGlass", 35.5, 38.55, -42.78, -42.62, 0.14, 3.02)         # left glass leaf
box(st, "ExitGlass", 38.75, 42.1, -42.78, -42.62, 0.14, 3.02)         # right glass leaf
box(st, "ExitGlow", 38.55, 38.75, -42.84, -42.56, 0.14, 3.02)         # meeting stile
box(st, "ExitGlass", 35.75, 38.3, -42.63, -42.58, 1.05, 2.15)         # glass sheen
box(st, "ExitGlass", 38.95, 41.85, -42.63, -42.58, 1.05, 2.15)
box(st, "ExitGlow", 30.0, 34.2, -42.86, -42.78, 0.085, 0.10)          # floor guides

# ---- staircase up to the cafe concourse -------------------------------------------
for i in range(10):
    s0 = 31.0 + i * 0.45
    zt = 0.08 + (i + 1) * 0.392
    box(st, "FloorGrey", s0, s0 + 0.45, -33.2, -30.0, 0.08, zt)
    box(st, "Steel", s0, s0 + 0.05, -33.22, -29.98, zt, zt + 0.05)
for t in (-33.22, -30.16):
    for i in range(10):
        s0 = 31.0 + i * 0.45
        zt = 0.08 + (i + 1) * 0.392
        box(st, "GlassLite", s0, s0 + 0.45, t - 0.03, t + 0.03, zt, zt + 0.95)
    box(st, "Steel", 31.0, 35.5, t - 0.045, t + 0.045, 4.86, 4.96)
for s, z0, z1 in ((31.0, 0.08, 1.0), (33.25, 2.0, 3.05), (35.45, 4.0, 5.05)):
    for t in (-33.22, -30.16):
        box(st, "Steel", s - 0.05, s + 0.05, t - 0.05, t + 0.05, z0, z1)

# ---- raised cafe / first-floor concourse ------------------------------------------
# supporting block under the cafe with a glazed shopfront and blank fascia band
box(st, "ShopWhite", 32.0, 51.0, -29.8, -9.2, 0.0, 4.0)
box(st, "GlassLite", 33.0, 50.2, -29.86, -29.79, 0.50, 3.20)
for s in (32.0, 36.7, 41.0, 45.2, 49.3):
    box(st, "ShopWhite", s, s + 0.62, -29.90, -29.79, 0.08, 3.25)
box(st, "ShopGrey", 32.0, 51.0, -29.88, -29.79, 0.08, 0.50)
box(st, "Orange", 33.4, 50.2, -29.90, -29.79, 3.30, 3.80)
box(st, "ShopWhite", 32.0, 51.0, -29.94, -29.79, 3.80, 4.0)
box(st, "GlassLite", 51.0, 51.06, -28.6, -10.0, 0.50, 3.20)
for t in (-29.2, -22.0, -15.2, -9.8):
    box(st, "ShopWhite", 50.94, 51.10, t, t + 0.66, 0.08, 3.25)
box(st, "ShopGrey", 50.94, 51.06, -29.8, -9.2, 0.08, 0.50)
box(st, "Orange", 50.94, 51.10, -28.6, -10.0, 3.30, 3.80)
# floors: wood in the cafe, tile on the concourse strip and landing
box(st, "FloorWood", 32.0, 51.15, -29.8, -9.2, 4.0, 4.12)
box(st, "FloorTile", 35.5, 51.15, -33.4, -29.8, 4.0, 4.14)
box(st, "ShopWhite", 35.5, 51.15, -33.40, -33.32, 4.0, 4.16)
box(st, "FloorTile", 35.0, 35.5, -33.4, -30.0, 3.95, 4.10)
# east balustrade overlooking the car park side
box(st, "GlassLite", 51.0, 51.06, -29.8, -9.2, 4.12, 5.15)
for t in (-29.6, -26.5, -23.4, -20.3, -17.2, -14.1, -11.0, -9.4):
    box(st, "Frame", 50.96, 51.10, t - 0.05, t + 0.05, 4.12, 5.22)
box(st, "Steel", 50.96, 51.10, -29.8, -9.2, 5.15, 5.24)
# tall white service wall at the cafe's south-east corner with blank menu boards
box(st, "ShopWhite", 50.75, 51.15, -29.8, -23.2, 4.12, 7.9)
box(st, "WoodDk", 50.68, 50.76, -28.2, -24.4, 5.5, 7.35)
for k in range(4):
    z = 5.68 + k * 0.40
    box(st, "Cream", 50.66, 50.69, -28.0 + (k % 2) * 0.5, -24.6 - (k % 2) * 0.4, z, z + 0.14)
# wood-slat north wall with blank cafe posters and warm accent panels
box(st, "Cream", 31.0, 51.35, -9.2, -8.85, 4.0, 8.45)
for k in range(15):
    z = 4.30 + k * 0.275
    box(st, "WoodDk" if k % 2 == 0 else "Wood", 31.0, 51.3, -9.28, -9.18, z, z + 0.18)
box(st, "Coping", 30.9, 51.45, -9.36, -8.75, 8.45, 8.62)
box(st, "Frame", 39.6, 43.4, -9.36, -9.22, 4.95, 6.85)
box(st, "Cream", 39.75, 43.25, -9.38, -9.30, 5.10, 6.70)
box(st, "OrangeLite", 39.95, 43.05, -9.39, -9.35, 5.75, 5.98)
box(st, "OrangeLite", 39.95, 41.1, -9.39, -9.35, 5.30, 5.62)
box(st, "Frame", 34.6, 37.4, -9.36, -9.22, 5.10, 6.55)
box(st, "Cream", 34.75, 37.25, -9.38, -9.30, 5.25, 6.40)
box(st, "Grad3", 34.95, 37.05, -9.39, -9.35, 5.85, 6.10)
# orange gradient feature wall at the west end of the concourse (faces the camera)
for k, mat in enumerate(("Grad1", "Grad2", "Grad2", "Grad3", "Grad4", "Grad5")):
    t = -33.3 + k * 0.62
    box(st, mat, 35.45, 35.68, t, t + 0.65, 4.14, 7.25)
box(st, "ShopWhite", 35.40, 35.72, -33.36, -29.60, 7.25, 7.48)

# red booths along the cafe's east side
for bi, t0 in enumerate((-27.2, -24.2, -21.2, -18.2)):
    box(st, "Red", 49.9, 50.9, t0, t0 + 2.5, 4.12, 4.66)               # bench seat
    box(st, "RedBright", 50.1, 50.9, t0, t0 + 2.5, 4.66, 4.74)
    box(st, "Red", 50.3, 50.9, t0, t0 + 2.5, 4.66, 5.72)               # back
    box(st, "RedBright", 50.24, 50.32, t0, t0 + 2.5, 4.90, 5.70)
    box(st, "Red", 46.9, 47.75, t0, t0 + 2.5, 4.12, 4.66)              # facing bench
    box(st, "RedBright", 46.95, 47.75, t0, t0 + 2.5, 4.66, 4.74)
    box(st, "Red", 46.9, 47.35, t0, t0 + 2.5, 4.66, 5.62)
    box(st, "RedBright", 47.35, 47.43, t0, t0 + 2.5, 4.90, 5.60)
    box(st, "ShopWhite", 47.9, 49.75, t0 + 0.35, t0 + 2.15, 4.88, 4.95)  # booth table
    box(st, "Steel", 48.75, 48.90, t0 + 1.15, t0 + 1.35, 4.12, 4.88)
    box(st, "Lamp", 48.1, 48.9, t0 + 1.0, t0 + 1.6, 6.4, 6.5)            # pendant
    box(st, "Steel", 48.46, 48.52, t0 + 1.26, t0 + 1.34, 4.95, 6.5)

# yellow and red chairs around square cafe tables
def chair(s, t, facing, mat):
    """Small cafe chair, back on the side given by `facing` (unit ds, dt)."""
    ds, dt = facing
    box(st, mat, s - 0.21, s + 0.21, t - 0.21, t + 0.21, 4.52, 4.59)
    box(st, "Steel", s - 0.17, s - 0.13, t - 0.17, t - 0.13, 4.12, 4.52)
    box(st, "Steel", s + 0.13, s + 0.17, t - 0.17, t - 0.13, 4.12, 4.52)
    box(st, "Steel", s - 0.17, s - 0.13, t + 0.13, t + 0.17, 4.12, 4.52)
    box(st, "Steel", s + 0.13, s + 0.17, t + 0.13, t + 0.17, 4.12, 4.52)
    if ds:
        bx = s + ds * 0.20
        box(st, mat, bx - 0.04, bx + 0.04, t - 0.21, t + 0.21, 4.59, 5.05)
    else:
        bt = t + dt * 0.20
        box(st, mat, s - 0.21, s + 0.21, bt - 0.04, bt + 0.04, 4.59, 5.05)

for ti, (cs, ct) in enumerate(((38.2, -25.6), (41.8, -25.6), (38.2, -13.4), (41.8, -13.4))):
    box(st, "ShopWhite", cs - 0.68, cs + 0.68, ct - 0.68, ct + 0.68, 4.84, 4.92)
    box(st, "Steel", cs - 0.06, cs + 0.06, ct - 0.06, ct + 0.06, 4.12, 4.84)
    box(st, "Steel", cs - 0.4, cs + 0.4, ct - 0.4, ct + 0.4, 4.12, 4.18)
    for j, (ox, oy) in enumerate(((0, -1.05), (0, 1.05), (-1.05, 0), (1.05, 0))):
        mat = "Yellow" if (j + ti) % 2 == 0 else "RedBright"
        chair(cs + ox, ct + oy, (0, 1) if oy < 0 else ((0, -1) if oy > 0 else ((1, 0) if ox < 0 else (-1, 0))), mat)
    box(st, "Lamp", cs - 0.25, cs + 0.25, ct - 0.25, ct + 0.25, 6.15, 6.28)
    box(st, "Steel", cs - 0.02, cs + 0.02, ct - 0.02, ct + 0.02, 4.92, 6.15)

# blue lockers on the cafe's west side (near the wall)
for row in range(3):
    for col in range(4):
        s = 32.3 + col * 0.68
        z0 = 4.14 + row * 0.70
        mat = "Blue" if (row + col) % 2 == 0 else "BlueLite"
        box(st, mat, s, s + 0.64, -9.78, -9.24, z0, z0 + 0.66)
        box(st, "ShopWhite", s + 0.02, s + 0.62, -9.80, -9.76, z0 + 0.60, z0 + 0.64)
        box(st, "Steel", s + 0.50, s + 0.56, -9.83, -9.77, z0 + 0.28, z0 + 0.40)
box(st, "ShopWhite", 32.2, 35.1, -9.80, -9.24, 6.24, 6.34)

# pool table with green baize, wooden rails, pockets and balls
box(st, "WoodDk", 37.1, 40.5, -17.8, -14.8, 4.62, 4.86)
for s in (37.3, 39.3):
    for t in (-17.6, -15.0):
        box(st, "WoodDk", s, s + 0.22, t, t + 0.22, 4.12, 4.62)
box(st, "Felt", 37.25, 40.35, -17.65, -14.95, 4.86, 4.90)
box(st, "Wood", 37.1, 40.5, -17.8, -17.6, 4.86, 4.94)
box(st, "Wood", 37.1, 40.5, -15.0, -14.8, 4.86, 4.94)
box(st, "Wood", 37.1, 37.3, -17.6, -15.0, 4.86, 4.94)
box(st, "Wood", 40.3, 40.5, -17.6, -15.0, 4.86, 4.94)
for s, t in ((37.2, -17.7), (40.4, -17.7), (37.2, -14.9), (40.4, -14.9), (38.8, -17.7), (38.8, -14.9)):
    box(st, "Black", s - 0.11, s + 0.11, t - 0.11, t + 0.11, 4.90, 4.955)
for k, mat in enumerate(("ShopWhite", "ProdYellow", "ProdRed", "ProdBlue", "ProdBlue", "ProdOrange", "ProdPurple")):
    box(st, mat, 38.15 + k * 0.12, 38.32 + k * 0.12, -16.55 + (k % 3) * 0.14, -16.40 + (k % 3) * 0.14, 4.90, 4.99)
box(st, "Steel", 38.4, 38.46, -17.95, -17.72, 4.80, 4.86)                # cue on the rail
# foosball table
box(st, "BlueLite", 43.0, 43.9, -17.2, -14.8, 4.55, 4.90)
box(st, "Felt", 43.12, 43.78, -17.05, -14.95, 4.90, 4.91)
for s in (43.15, 43.75):
    for t in (-17.05, -15.02):
        box(st, "Steel", s - 0.06, s + 0.06, t - 0.06, t + 0.06, 4.12, 4.55)
for k in range(5):
    t = -16.8 + k * 0.42
    box(st, "Steel", 42.55, 44.35, t - 0.025, t + 0.025, 4.95, 5.0)
    box(st, "Black", 42.48, 42.62, t - 0.04, t + 0.04, 4.94, 5.02)
    for j in range(3):
        box(st, "ProdYellow" if k % 2 == 0 else "ProdRed", 43.22 + j * 0.22, 43.34 + j * 0.22, t - 0.04, t + 0.04, 4.80, 4.95)
# cafe servery counter with display case, coffee machine and cake stand
box(st, "ShopGrey", 48.7, 50.6, -29.5, -22.6, 4.12, 4.95)
box(st, "Steel", 48.65, 50.7, -29.55, -22.55, 4.95, 5.03)
box(st, "RedBright", 48.62, 48.70, -29.4, -22.7, 4.42, 4.92)
box(st, "GlassLite", 49.0, 50.3, -27.9, -25.0, 5.03, 5.75)
box(st, "Steel", 48.95, 49.05, -27.95, -24.95, 5.03, 5.80)
box(st, "Steel", 50.25, 50.35, -27.95, -24.95, 5.03, 5.80)
box(st, "Steel", 48.95, 50.35, -27.95, -27.85, 5.75, 5.82)
box(st, "Steel", 48.95, 50.35, -25.05, -24.95, 5.75, 5.82)
for k, mat in enumerate(("Cream", "ProdBrown", "ShopWhite", "ProdBrown")):
    box(st, mat, 49.2 + k * 0.24, 49.42 + k * 0.24, -27.3, -26.3, 5.03, 5.22)
box(st, "Steel", 49.1, 49.9, -24.4, -23.3, 5.03, 5.95)                   # coffee machine
box(st, "Black", 49.2, 49.8, -24.38, -24.25, 5.35, 5.65)
box(st, "ShopWhite", 49.15, 49.85, -23.9, -23.6, 5.03, 5.12)
box(st, "Lamp", 49.3, 49.7, -25.6, -25.2, 5.03, 5.28)                    # cake stand
box(st, "ProdPink", 49.36, 49.64, -25.54, -25.26, 5.28, 5.44)

# exposed oval galvanised duct across the cafe ceiling zone with hangers
N_DUCT = 10
duct_a, duct_b = [], []
for i in range(N_DUCT):
    a = 2 * math.pi * i / N_DUCT
    duct_a.append((32.6, -13.0 + 0.62 * math.cos(a), 7.55 + 0.42 * math.sin(a)))
    duct_b.append((49.4, -13.0 + 0.62 * math.cos(a), 7.55 + 0.42 * math.sin(a)))
st.loft("Chrome", duct_a, duct_b)
for s in (34.0, 37.2, 40.4, 43.6, 46.8):
    for t in (-13.6, -12.4):
        box(st, "Steel", s - 0.03, s + 0.03, t - 0.03, t + 0.03, 7.9, 8.75)
    box(st, "Steel", s - 0.05, s + 0.05, -13.68, -12.32, 8.75, 8.85)
box(st, "Chrome", 49.3, 49.8, -13.3, -12.7, 7.4, 8.75)                   # riser to roof
box(st, "Chrome", 49.3, 50.2, -13.4, -12.6, 8.65, 8.85)

# ====================================================================== FINISH / EXPORT
shell_ob = m.finish("Sainsburys", "SAI_", ANCHOR, frame=FRAME)
interior_ob = st.finish("SainsburysInterior", "SAI_", ANCHOR, frame=FRAME)

import bpy  # noqa: E402

RAW_DIR = os.path.join(os.environ.get("TEMP", "/tmp"), "opencode", "sainsburys_raw")
os.makedirs(RAW_DIR, exist_ok=True)
OUT = os.path.join(RAW_DIR, "sainsburys_raw.glb")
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
