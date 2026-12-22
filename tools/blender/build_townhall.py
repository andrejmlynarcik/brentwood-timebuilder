"""Brentwood Town Hall, Ingrave Road, Brentwood. Run inside Blender.

Frame: metres, built in a local (u, v) frame with u along the north-east frontage
(from the south-east end toward the north-west) and v back into the plot toward the
south-west, then rotated onto the game's OSM plot outline. Origin = footprint centre
at ground level. The photographer's GPS position in the 2023 photo puts the camera
12 m north-east of the north-west head, so the long north-east side is the front.

Source: Richard Kelly's 2023 Commons photo (CC BY-SA 4.0) shows the 1957 red-brick
civic building from its forecourt: a four-storey north-west head with deep green
double doors in a buff stone surround, a balcony with the borough coat of arms above
them, a three-storey wing behind a glazed entrance canopy on white columns, regular
white-framed windows, brick chimney stacks and roof plant; older photos (Geograph
927657 and the Wikipedia image) show the south-east block with a pitched tiled roof,
dormer, sash windows and an arched door up steps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.6183565, 0.307860)   # lat, lon of the footprint centre
A = (13.6163, -16.3046)           # south-east end of the NE frontage, metres from origin
UX, UY = -0.486692, 0.873574      # unit vector along the frontage (north-west)

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.155, 0.044, 0.026), .95, 0),
    "BrickBand":  ((0.19, 0.055, 0.032), .95, 0),
    "Stone":      ((0.74, 0.68, 0.54), .90, 0),
    "StoneLight": ((0.80, 0.75, 0.62), .88, 0),
    "Buff":       ((0.58, 0.44, 0.24), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "CanopyWh":   ((0.78, 0.78, 0.75), .60, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.13, 0.16, 0.18), .30, 0),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "RoofTile":   ((0.145, 0.062, 0.036), .92, 0),
    "GreenDoor":  ((0.015, 0.20, 0.145), .55, 0),
    "GreenDark":  ((0.008, 0.115, 0.082), .60, 0),
    "Gold":       ((0.58, 0.42, 0.10), .40, 0.60),
    "Iron":       ((0.020, 0.022, 0.026), .55, 0.25),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "CladRib":    ((0.22, 0.23, 0.24), .55, 0.35),
    "Clad":       ((0.32, 0.33, 0.335), .55, 0.35),
    "Paving":     ((0.235, 0.112, 0.085), .95, 0),
    "PavingLite": ((0.34, 0.31, 0.27), .95, 0),
    "Concrete":   ((0.42, 0.41, 0.39), .90, 0),
    "LeafDark":   ((0.040, 0.125, 0.035), .95, 0),
    "Leaf":       ((0.070, 0.19, 0.050), .95, 0),
    "LeafLight":  ((0.115, 0.26, 0.070), .95, 0),
    "Trunk":      ((0.10, 0.07, 0.045), .95, 0),
    "Pot":        ((0.48, 0.20, 0.10), .90, 0),
    "CrestCream": ((0.82, 0.76, 0.58), .80, 0),
    "CrestRed":   ((0.55, 0.06, 0.05), .70, 0),
    "CrestDark":  ((0.10, 0.10, 0.16), .70, 0),
    "FlagRed":    ((0.50, 0.07, 0.08), .85, 0),
    "BlueSign":   ((0.030, 0.060, 0.280), .60, 0),
    "Poster":     ((0.82, 0.30, 0.34), .80, 0),
}

m = Model(MATS)

# blocks in (u, v): spine wing, taller NW head (green doors), SE foot block (pitched roof)
WING_H = 9.70        # parapet base of the three-storey wing
HEAD_H = 12.55       # parapet base of the four-storey NW head
SE_H = 9.30          # eaves of the SE foot block
m.box("Brick", 0.0, 46.44, 0.0, 19.40, 0.0, WING_H)
m.box("Brick", 46.00, 60.20, -5.28, 15.75, 0.0, HEAD_H)
m.box("Brick", -15.00, 0.50, -10.26, 19.74, 0.0, SE_H)
# projecting clock bay at the SE end of the wing front
m.box("Brick", 0.50, 3.40, -1.10, 0.0, 0.0, WING_H)


def bar2d(wall, p0, p1, w, mat, d0, d1):
    """Thin bar in the wall plane between (s, z) points p0 and p1."""
    ds, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ds, dz)
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    pts = [(p0[0] + ns, p0[1] + nz), (p0[0] - ns, p0[1] - nz),
           (p1[0] - ns, p1[1] - nz), (p1[0] + ns, p1[1] + nz)]
    wall.poly(mat, pts, d0, d1)


def sash(wall, s, w, z0, z1, cols=2, rows=3, surround=True, d=0.10):
    """White-framed sash window with pale stone sill and lintel."""
    a, b = s - w / 2, s + w / 2
    if surround:
        wall.rect("Stone", a - 0.13, b + 0.13, z1 + 0.02, z1 + 0.16, 0, 0.07)
        wall.rect("Stone", a - 0.15, b + 0.15, z0 - 0.15, z0, 0, 0.17)
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="Stone", cols=cols,
                rows=rows, t=0.085, depth=d, sill=not surround)


def band(wall, z0, z1, mat="Stone", d=0.09, s0=None, s1=None):
    wall.rect(mat, 0.0 if s0 is None else s0, wall.len if s1 is None else s1, z0, z1, 0, d)


def downpipe(wall, s, z0, z1):
    wall.rect("BrickDark", s - 0.055, s + 0.055, z0, z1, 0.02, 0.13)
    wall.rect("Iron", s - 0.07, s + 0.07, z1 - 0.18, z1 + 0.02, 0.01, 0.16)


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


def tree(cu, cv, h, spread):
    m.prism("Trunk", m.ngon(7, 0.28, cu, cv, 0.3), 0.05, h * 0.52)
    blob("LeafDark", cu, cv, h * 0.70, spread * 0.95, spread * 0.90, spread * 0.78, 8, 4)
    blob("Leaf", cu - spread * 0.45, cv + 0.15, h * 0.60, spread * 0.68, spread * 0.62, spread * 0.55, 8, 3)
    blob("LeafLight", cu + spread * 0.42, cv - 0.10, h * 0.66, spread * 0.65, spread * 0.60, spread * 0.55, 8, 3)
    blob("Leaf", cu + 0.1, cv + 0.2, h * 0.86, spread * 0.60, spread * 0.55, spread * 0.50, 7, 3)


def shrub(cu, cv, r=0.55, h=0.5):
    blob("Leaf", cu, cv, h, r, r * 0.9, h * 0.8, 7, 3)
    blob("LeafLight", cu + r * 0.4, cv + 0.1, h + 0.12, r * 0.6, r * 0.55, h * 0.5, 7, 3)


# ------------------------------------------------------------------ parapets and roofs
def parapet(u0, u1, v0, v1, z0, top):
    m.box("Brick", u0 - 0.18, u1 + 0.18, v0 - 0.18, v0 + 0.28, z0, top)
    m.box("Brick", u0 - 0.18, u1 + 0.18, v1 - 0.28, v1 + 0.18, z0, top)
    m.box("Brick", u0 - 0.18, u0 + 0.28, v0, v1, z0, top)
    m.box("Brick", u1 - 0.28, u1 + 0.18, v0, v1, z0, top)
    m.box("RoofFlat", u0, u1, v0, v1, z0 - 0.02, z0 + 0.10)


parapet(0.0, 46.44, 0.0, 19.40, WING_H, 10.22)
m.box("Stone", -0.26, 46.70, -0.26, 0.34, 10.22, 10.32)          # front coping, wing
parapet(46.00, 60.20, -5.28, 15.75, HEAD_H, 13.05)
m.box("Stone", 45.92, 60.28, -5.46, -4.86, 13.05, 13.15)         # front coping, head

# wing roof plant: chimney stacks, rooflights, duct box and vent pipes
for cu, cv in ((14.0, 10.0), (28.0, 12.0), (40.0, 9.0)):
    m.box("Brick", cu - 0.60, cu + 0.60, cv - 0.45, cv + 0.45, 9.80, 11.35)
    m.box("Stone", cu - 0.66, cu + 0.66, cv - 0.51, cv + 0.51, 11.05, 11.28)
    for dv in (-0.22, 0.22):
        m.prism("BrickDark", m.ngon(8, 0.13, cu, cv + dv, math.pi / 8), 11.28, 11.85)
for cu, cv in ((19.0, 7.5), (33.0, 14.5)):
    m.box("CladRib", cu - 1.6, cu + 1.6, cv - 1.1, cv + 1.1, 9.80, 10.30)
    m.box("Glass", cu - 1.35, cu + 1.35, cv - 0.85, cv + 0.85, 10.30, 10.42)
m.box("CladRib", 24.0, 27.5, 15.5, 18.0, 9.80, 10.55)
m.box("Clad", 23.9, 27.6, 15.4, 18.1, 10.55, 10.63)
for cu, cv in ((8.0, 15.0), (36.0, 16.5)):
    m.prism("CladRib", m.ngon(10, 0.14, cu, cv, 0), 9.80, 10.90)
    m.prism("Clad", m.ngon(10, 0.20, cu, cv, 0), 10.90, 11.00)

# head roof plant: chimney at the NW corner, duct box, vent
m.box("Brick", 57.6, 58.9, 12.4, 13.5, 12.62, 14.15)
m.box("Stone", 57.5, 59.0, 12.3, 13.6, 13.88, 14.10)
for dv in (-0.24, 0.24):
    m.prism("BrickDark", m.ngon(8, 0.14, 58.25, 12.95 + dv, math.pi / 8), 14.10, 14.68)
m.box("CladRib", 49.5, 52.5, 8.0, 11.0, 12.62, 13.25)
m.box("Clad", 49.4, 52.6, 7.9, 11.1, 13.25, 13.33)
m.prism("CladRib", m.ngon(10, 0.15, 55.0, 3.0, 0), 12.62, 13.70)
m.prism("Clad", m.ngon(10, 0.21, 55.0, 3.0, 0), 13.70, 13.80)

# SE foot block: brown tiled hipped roof, ridge running front-to-back (along v)
SEU0, SEU1, SEV0, SEV1 = -15.00, 0.50, -10.26, 19.74
OV = 0.35
EC = [(SEU0 - OV, SEV0 - OV, SE_H - 0.12), (SEU1 + OV, SEV0 - OV, SE_H - 0.12),
      (SEU1 + OV, SEV1 + OV, SE_H - 0.12), (SEU0 - OV, SEV1 + OV, SE_H - 0.12)]
UC = (SEU0 + SEU1) / 2
HS = (SEU1 - SEU0) / 2 + OV      # half span across u
RZ = SE_H - 0.12 + HS * 0.62     # ridge height, about 32 degrees
R0 = (UC, SEV0 - OV + HS, RZ)
R1 = (UC, SEV1 + OV - HS, RZ)
m.solid("RoofTile", EC + [R0, R1],
        [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


def dormer(cu, cv, facing):
    """Small dormer with brick cheeks, tiled cap and a white window on the front."""
    zt = SE_H + 1.75
    if facing == "SE":   # front face towards -u (SE end slope); cap extruded along v
        m.box("Brick", cu - 1.15, cu + 0.75, cv - 0.70, cv + 0.70, SE_H + 0.55, zt)
        vs = [(cu - 1.30, cv - 0.85, zt), (cu + 0.90, cv - 0.85, zt), (cu - 0.20, cv - 0.85, zt + 0.50),
              (cu - 1.30, cv + 0.85, zt), (cu + 0.90, cv + 0.85, zt), (cu - 0.20, cv + 0.85, zt + 0.50)]
        m.solid("RoofTile", vs, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
        dw = m.wall((cu - 1.15, cv + 0.45), (cu - 1.15, cv - 0.45))
        sash(dw, 0.45, 0.62, SE_H + 0.95, SE_H + 1.60, cols=1, rows=2, surround=False, d=0.07)
    else:                # front face towards -v (NE hip slope); cap extruded along u
        m.box("Brick", cu - 0.70, cu + 0.70, cv - 0.75, cv + 1.15, SE_H + 0.55, zt)
        vs = [(cu - 0.85, cv - 0.90, zt), (cu - 0.85, cv + 1.30, zt), (cu - 0.85, cv + 0.20, zt + 0.50),
              (cu + 0.85, cv - 0.90, zt), (cu + 0.85, cv + 1.30, zt), (cu + 0.85, cv + 0.20, zt + 0.50)]
        m.solid("RoofTile", vs, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
        dw = m.wall((cu - 0.45, cv - 0.75), (cu + 0.45, cv - 0.75))
        sash(dw, 0.45, 0.62, SE_H + 0.95, SE_H + 1.60, cols=1, rows=2, surround=False, d=0.07)


dormer(SEU0 + 1.6, 4.7, "SE")
dormer(UC, SEV0 + 1.7, "NE")
m.box("BrickDark", SEU0 - 0.22, SEU1 + 0.22, SEV0 - 0.22, SEV1 + 0.22, SE_H - 0.28, SE_H - 0.02)


# ------------------------------------------------------------------ NW head front (green doors)
hf = m.wall((46.00, -5.28), (60.20, -5.28))
HW = hf.len
band(hf, 0.0, 0.95, "BrickBand", 0.05)
hf.rect("Stone", 0.0, HW, 0.92, 1.02, 0, 0.10)
band(hf, 3.30, 3.48, "Stone", 0.10)
band(hf, 6.55, 6.68, "Stone", 0.07)
band(hf, 9.25, 9.38, "Stone", 0.07)
band(hf, 12.05, 12.32, "Stone", 0.14)

# tall ground-floor windows flanking the doors
for s in (3.0, 11.2):
    sash(hf, s, 1.60, 1.15, 2.95, cols=2, rows=3)
    hf.rect("Stone", s - 0.95, s + 0.95, 0.95, 1.12, 0, 0.16)

# deep green double doors in a buff stone surround, raised on steps
DS = 7.10
hf.rect("Buff", DS - 1.42, DS - 1.08, 0.42, 2.62, 0, 0.13)
hf.rect("Buff", DS + 1.08, DS + 1.42, 0.42, 2.62, 0, 0.13)
hf.arch_band(DS, 1.08, 2.62, 0.62, 0.34, "Buff", 0, 0.13, 10)
dpts = [(DS - 1.08, 0.42), (DS + 1.08, 0.42)]
dpts += [(DS + 1.08 * math.cos(math.pi * i / 10), 2.62 + 0.62 * math.sin(math.pi * i / 10))
         for i in range(11)]
hf.slab("GreenDoor", dpts, 0, 0.05)
hf.rect("GreenDark", DS - 0.045, DS + 0.045, 0.42, 3.05, 0.05, 0.075)
for sx in (-0.62, 0.62):
    hf.rect("GreenDark", DS + sx - 0.34, DS + sx + 0.34, 2.05, 2.72, 0.05, 0.065)
    hf.rect("GreenDark", DS + sx - 0.34, DS + sx + 0.34, 0.62, 1.55, 0.05, 0.065)
    hf.rect("GreenDark", DS + sx - 0.30, DS + sx + 0.30, 1.62, 1.98, 0.05, 0.065)
for sx in (-0.17, 0.17):
    hf.rect("Gold", DS + sx - 0.028, DS + sx + 0.028, 1.28, 1.72, 0.065, 0.115)
hf.rect("Buff", DS - 1.52, DS + 1.52, 0.30, 0.43, 0, 0.20)
m.box("Brick", 51.35, 54.85, -7.05, -5.28, 0.0, 0.14)
m.box("Brick", 51.50, 54.70, -6.60, -5.28, 0.14, 0.28)
m.box("Stone", 51.62, 54.58, -6.15, -5.28, 0.28, 0.42)
# low brick cheek walls with stone caps either side of the steps, pots of plants
for cu0, cu1 in ((50.50, 51.35), (54.85, 55.70)):
    m.box("Brick", cu0, cu1, -6.95, -5.28, 0.0, 0.85)
    m.box("Stone", cu0 - 0.06, cu1 + 0.06, -7.01, -5.22, 0.85, 0.95)
for cu in (50.95, 55.25):
    m.prism("Pot", m.ngon(8, 0.30, cu, -5.95, math.pi / 8), 0.42, 0.80)
    blob("Leaf", cu, -5.95, 1.12, 0.42, 0.40, 0.38, 7, 3)
    blob("LeafLight", cu + 0.12, -6.05, 1.30, 0.30, 0.28, 0.26, 7, 3)

# balcony over the doors: stone slab on corbels, iron railing, coat of arms
m.box("Stone", 48.30, 57.95, -6.35, -5.28, 3.28, 3.46)
for cu in (49.3, 51.4, 53.1, 54.8, 56.9):
    m.box("Stone", cu - 0.14, cu + 0.14, -6.20, -5.28, 2.95, 3.28)
for i in range(42):
    su = 48.50 + i * (57.75 - 48.50) / 41
    m.box("Iron", su - 0.018, su + 0.018, -6.28, -6.22, 3.46, 4.28)
for cv in (-6.35, -5.28):
    m.box("Iron", 48.30, 57.95, cv - 0.035, cv + 0.035, 4.24, 4.32)
for cu in (48.30, 57.90):
    for i in range(8):
        cv = -6.28 + i * (1.0 / 7)
        m.box("Iron", cu - 0.018, cu + 0.018, cv - 0.018, cv + 0.018, 3.46, 4.28)
# crest panel on the railing, centre: shield with red flowers above
bw = m.wall((52.55, -6.34), (53.65, -6.34))
bw.rect("CrestCream", 0.0, 1.10, 3.52, 4.42, 0, 0.05)
bw.rect("CrestRed", 0.30, 0.80, 4.16, 4.42, 0.05, 0.065)
bw.rect("CrestDark", 0.42, 0.68, 3.85, 4.10, 0.05, 0.065)
bw.rect("CrestDark", 0.48, 0.62, 3.62, 3.85, 0.05, 0.065)
for fx in (0.12, 0.34, 0.55, 0.76, 0.98):
    bw.rect("CrestRed", fx - 0.07, fx + 0.07, 4.42, 4.62, 0, 0.05)
    bw.rect("Leaf", fx - 0.05, fx + 0.05, 4.38, 4.48, 0.02, 0.055)

# upper windows of the head: tall French windows at balcony level, then two sash floors
for s in (3.0, 7.1, 11.2):
    sash(hf, s, 1.60, 3.85, 6.25, cols=2, rows=3)
for s in (3.0, 7.1, 11.2):
    sash(hf, s, 1.45, 7.05, 8.85, cols=2, rows=3)
    sash(hf, s, 1.35, 9.80, 11.45, cols=2, rows=3)
downpipe(hf, 0.35, 0.0, HEAD_H - 0.02)


# ------------------------------------------------------------------ wing front and canopy
wf = m.wall((0.0, 0.0), (46.44, 0.0))
wf.rect("StoneLight", 6.5, 46.30, 3.50, 6.10, 0, 0.030)
band(wf, 3.38, 3.52, "Stone", 0.07, 6.0, 46.44)
band(wf, 9.42, 9.68, "Stone", 0.13)
for k in range(12):
    cs = 8.0 + 3.36 * k
    sash(wf, cs, 1.50, 3.85, 5.85, cols=2, rows=3, surround=False)
    sash(wf, cs, 1.20, 6.75, 8.35, cols=2, rows=3)
    wf.rect("Stone", cs - 0.72, cs + 0.72, 3.66, 3.82, 0, 0.12)
sash(wf, 4.9, 1.40, 1.30, 2.70, cols=2, rows=2)
wf.rect("Glass", 44.75, 45.85, 0.30, 2.65, 0, 0.05)
wf.rect("Iron", 45.24, 45.36, 1.05, 1.90, 0.05, 0.10)
downpipe(wf, 18.2, 0.0, WING_H - 0.02)
downpipe(wf, 44.9, 0.0, WING_H - 0.02)

# clock bay front at the SE end of the wing
cb = m.wall((0.50, -1.10), (3.40, -1.10))
cb.rect("StoneLight", 0.10, 2.80, 3.50, 6.10, 0, 0.030)
sash(cb, 1.45, 1.30, 1.30, 2.70, cols=2, rows=2, surround=False)
sash(cb, 1.45, 1.30, 3.85, 5.85, cols=2, rows=3, surround=False)
sash(cb, 1.45, 1.10, 6.75, 8.00, cols=2, rows=2, surround=False)
cb.slab("Iron", m.ngon(16, 0.62, 1.45, 8.55), 0, 0.05)
cb.slab("White", m.ngon(16, 0.54, 1.45, 8.55), 0, 0.085)
bar2d(cb, (1.45, 8.55), (1.45 - 0.30, 8.55 + 0.24), 0.075, "Iron", 0.085, 0.115)
bar2d(cb, (1.45, 8.55), (1.45 + 0.36, 8.55 + 0.30), 0.055, "Iron", 0.085, 0.115)
cb.slab("Iron", m.ngon(10, 0.07, 1.45, 8.55), 0.085, 0.12)

# glazed entrance canopy on white columns, with the glass wall behind it
m.box("CanopyWh", 6.0, 44.2, -3.05, 0.25, 2.92, 3.16)
m.box("RoofFlat", 6.1, 44.1, -2.95, 0.15, 3.16, 3.21)
m.box("BrickBand", 6.0, 44.2, -3.10, -3.02, 2.78, 2.92)
for cu in (6.6, 11.8, 17.0, 22.2, 27.4, 32.6, 37.8, 43.2):
    m.box("CanopyWh", cu - 0.17, cu + 0.17, -3.02, -2.68, 0.12, 2.92)
    m.box("Iron", cu - 0.21, cu + 0.21, -3.06, -2.64, 0.0, 0.14)
    m.box("CanopyWh", cu - 0.22, cu + 0.22, -3.07, -2.63, 2.74, 2.92)
wf.rect("Glass", 6.2, 44.0, 0.25, 2.80, 0, 0.04)
wf.rect("CladRib", 6.2, 44.0, 2.68, 2.80, 0.04, 0.09)
wf.rect("CladRib", 6.2, 44.0, 0.25, 0.37, 0.04, 0.09)
mu = 8.1
while mu < 43.9:
    wf.rect("CladRib", mu - 0.045, mu + 0.045, 0.37, 2.68, 0.04, 0.09)
    mu += 1.9
wf.rect("GlassLite", 23.3, 24.8, 0.37, 2.68, 0.04, 0.080)
wf.rect("GlassLite", 24.9, 26.3, 0.37, 2.68, 0.04, 0.080)
wf.rect("Silver", 24.72, 24.80, 1.05, 1.85, 0.08, 0.13)
wf.rect("Silver", 24.90, 24.98, 1.05, 1.85, 0.08, 0.13)
wf.rect("White", 20.4, 21.2, 1.45, 2.20, 0.085, 0.105)
wf.rect("Poster", 20.48, 21.12, 1.85, 2.12, 0.105, 0.115)
wf.rect("Poster", 28.0, 28.7, 1.55, 2.30, 0.085, 0.105)
m.box("Iron", 25.2, 26.0, -1.40, -1.18, 0.45, 1.30)
m.box("White", 25.2, 26.0, -1.40, -1.18, 1.30, 1.38)
# steps and railings at the SE end of the canopy
for i, (uu0, uu1, zz) in enumerate(((6.0, 6.9, 0.15), (5.1, 6.0, 0.30), (4.2, 5.1, 0.45))):
    m.box("Stone", uu0, uu1, -3.0, -2.2, 0.0, zz)
for i in range(13):
    su = 3.9 + i * (6.6 - 3.9) / 12
    m.box("Iron", su - 0.02, su + 0.02, -3.02, -2.98, 0.0, 1.02)
m.box("Iron", 3.85, 6.65, -3.04, -2.96, 0.98, 1.05)


# ------------------------------------------------------------------ SE foot block front
sef = m.wall((-15.00, -10.26), (-0.91, -10.26))
band(sef, 3.82, 3.98, "Stone", 0.06)
band(sef, 8.72, 8.92, "Stone", 0.12)
for s in (3.4, 7.05):
    sash(sef, s, 1.40, 1.15, 2.75, cols=2, rows=3)
sash(sef, 3.4, 1.00, 0.35, 0.95, cols=1, rows=1, surround=False)
for s in (3.4, 7.05, 10.7):
    sash(sef, s, 1.40, 4.00, 5.60, cols=2, rows=3)
    sash(sef, s, 1.35, 6.50, 8.05, cols=2, rows=3)
# arched doorway at the NW bay, up brick steps, blue notice board beside it
DS2 = 10.7
sef.rect("BrickDark", DS2 - 1.07, DS2 - 0.85, 0.85, 2.55, 0, 0.10)
sef.rect("BrickDark", DS2 + 0.85, DS2 + 1.07, 0.85, 2.55, 0, 0.10)
sef.arch_band(DS2, 0.85, 2.55, 0.45, 0.22, "BrickDark", 0, 0.10, 9)
dpts2 = [(DS2 - 0.85, 0.85), (DS2 + 0.85, 0.85)]
dpts2 += [(DS2 + 0.85 * math.cos(math.pi * i / 9), 2.55 + 0.45 * math.sin(math.pi * i / 9))
          for i in range(10)]
sef.slab("Glass", dpts2, 0, 0.05)
sef.rect("BrickDark", DS2 - 0.04, DS2 + 0.04, 0.85, 2.85, 0.05, 0.08)
sef.rect("Silver", DS2 - 0.20, DS2 - 0.13, 1.45, 1.95, 0.05, 0.10)
for vv0, vv1, zz in ((-12.35, -11.65, 0.22), (-11.65, -11.05, 0.42), (-11.05, -10.50, 0.64)):
    m.box("Brick", -5.40, -3.20, vv0, vv1, 0.0, zz)
    m.box("Stone", -5.40, -3.20, vv0, vv1, zz, zz + 0.045)
sef.rect("BlueSign", 8.55, 9.45, 1.05, 2.15, 0, 0.07)
sef.rect("White", 8.65, 9.35, 1.85, 2.05, 0.07, 0.085)
sef.rect("White", 8.65, 9.35, 1.15, 1.75, 0.07, 0.085)
downpipe(sef, 0.30, 0.0, SE_H - 0.05)


# ------------------------------------------------------------------ remaining elevations
# NW head: end face (facing NW) and back face (facing SW)
hn = m.wall((60.20, -5.28), (60.20, 15.75))
for z0, z1 in ((3.30, 3.48), (6.55, 6.68), (9.25, 9.38), (12.05, 12.32)):
    band(hn, z0, z1, "Stone", 0.08)
for s in (3.4, 8.4, 13.4, 18.4):
    sash(hn, s, 1.40, 1.15, 2.95, cols=2, rows=3, surround=False)
    sash(hn, s, 1.40, 3.85, 6.25, cols=2, rows=3, surround=False)
    sash(hn, s, 1.35, 7.05, 8.85, cols=2, rows=3, surround=False)
    sash(hn, s, 1.30, 9.80, 11.45, cols=2, rows=3, surround=False)
downpipe(hn, 0.35, 0.0, HEAD_H - 0.02)

hb = m.wall((60.20, 15.75), (46.00, 15.75))
for z0, z1 in ((3.30, 3.48), (6.55, 6.68), (9.25, 9.38)):
    band(hb, z0, z1, "Stone", 0.07)
for s in (2.6, 6.2, 9.8, 13.2):
    sash(hb, s, 1.40, 1.15, 2.85, cols=2, rows=3, surround=False)
    sash(hb, s, 1.40, 3.85, 6.15, cols=2, rows=3, surround=False)
    sash(hb, s, 1.35, 7.05, 8.80, cols=2, rows=2, surround=False)
    sash(hb, s, 1.30, 9.80, 11.40, cols=2, rows=2, surround=False)

# short SE face of the head where it steps back to the wing front
hs = m.wall((46.00, 0.0), (46.00, -5.28))
sash(hs, 2.65, 1.20, 3.90, 5.70, cols=2, rows=2, surround=False)
sash(hs, 2.65, 1.15, 7.10, 8.70, cols=2, rows=2, surround=False)

# wing back (SW) elevation
wb = m.wall((46.44, 19.40), (0.0, 19.40))
band(wb, 3.38, 3.52, "Stone", 0.06)
band(wb, 9.42, 9.68, "Stone", 0.10)
for k in range(12):
    cs = 4.0 + 3.4 * k
    sash(wb, cs, 1.35, 1.30, 2.70, cols=2, rows=2, surround=False)
    sash(wb, cs, 1.35, 3.85, 5.85, cols=2, rows=3, surround=False)
    sash(wb, cs, 1.20, 6.75, 8.35, cols=2, rows=3, surround=False)
wb.rect("GreenDark", 20.0, 21.05, 0.05, 2.25, 0, 0.06)
wb.rect("Stone", 19.9, 21.15, 0.0, 0.16, 0, 0.22)
downpipe(wb, 1.0, 0.0, WING_H - 0.02)
downpipe(wb, 22.5, 0.0, WING_H - 0.02)
downpipe(wb, 44.0, 0.0, WING_H - 0.02)

# SE foot block: back (SW) and end (SE) elevations
sb = m.wall((0.50, 19.74), (-15.00, 19.74))
band(sb, 3.82, 3.98, "Stone", 0.06)
for s in (3.4, 7.05, 10.7):
    sash(sb, s, 1.35, 1.15, 2.75, cols=2, rows=3, surround=False)
    sash(sb, s, 1.35, 4.00, 5.60, cols=2, rows=3, surround=False)
    sash(sb, s, 1.30, 6.50, 8.05, cols=2, rows=3, surround=False)

se_end = m.wall((-15.00, 19.74), (-15.00, -10.26))
band(se_end, 3.82, 3.98, "Stone", 0.06)
band(se_end, 8.72, 8.92, "Stone", 0.10)
for s in (3.5, 8.5, 13.5, 18.5, 23.5, 27.6):
    sash(se_end, s, 1.35, 1.15, 2.75, cols=2, rows=3, surround=False)
    sash(se_end, s, 1.35, 4.00, 5.60, cols=2, rows=3, surround=False)
    sash(se_end, s, 1.30, 6.50, 8.05, cols=2, rows=3, surround=False)
downpipe(se_end, 0.30, 0.0, SE_H - 0.05)
downpipe(se_end, 29.6, 0.0, SE_H - 0.05)

# ------------------------------------------------------------------ forecourt plaza
m.box("Paving", -16.5, 62.5, -21.5, 0.35, 0.0, 0.05)
m.box("PavingLite", -16.5, 62.5, -13.2, -12.6, 0.05, 0.065)
m.box("PavingLite", 51.4, 54.8, -9.6, -7.05, 0.05, 0.06)
# concrete benches and a litter bin
for bu, bv in ((27.2, -13.6), (49.2, -12.0)):
    m.box("Concrete", bu - 1.1, bu + 1.1, bv - 0.32, bv + 0.32, 0.05, 0.30)
    m.box("Concrete", bu - 1.3, bu + 1.3, bv - 0.42, bv + 0.42, 0.30, 0.47)
m.box("Iron", 24.6, 25.05, -11.3, -10.85, 0.05, 0.80)
m.box("BrickDark", 24.55, 25.10, -11.35, -10.80, 0.80, 0.88)
# flagpoles with flags in front of the wing
for fu, fmat in ((14.0, "White"), (26.0, "FlagRed"), (38.0, "White")):
    m.prism("Silver", m.ngon(8, 0.055, fu, -9.5, 0), 0.05, 8.6)
    m.prism("Gold", m.ngon(8, 0.09, fu, -9.5, 0), 8.6, 8.78)
    m.box(fmat, fu, fu + 1.35, -9.53, -9.47, 7.70, 8.45)
    m.prism("Iron", m.ngon(10, 0.16, fu, -9.5, 0), 0.05, 0.30)
# low brick planters with shrubs flanking the doors and at the canopy end
for pu0, pu1, pv in ((0.2, 5.8, -1.65), (47.0, 50.4, -5.95), (55.8, 59.2, -5.95)):
    m.box("Brick", pu0, pu1, pv - 0.45, pv + 0.45, 0.0, 0.55)
    m.box("Stone", pu0 - 0.05, pu1 + 0.05, pv - 0.50, pv + 0.50, 0.55, 0.62)
for cu in (1.2, 2.8, 4.4):
    shrub(cu, -1.65, 0.62, 0.62)
shrub(48.6, -5.95, 0.7, 0.65)
shrub(57.6, -5.95, 0.7, 0.65)
for cu in (9.0, 13.5, 20.0, 33.0, 41.0):
    shrub(cu, -7.6, 0.85, 0.55)
# trees around the forecourt
tree(58.5, -15.5, 9.5, 2.7)
tree(-13.5, -16.5, 8.5, 2.4)
tree(6.0, -18.5, 8.0, 2.2)
tree(38.0, -18.0, 7.5, 2.0)
tree(-19.5, -6.0, 7.0, 1.9)

m.finish("BrentwoodTownHall", "TH_", ANCHOR, frame=(A[0], A[1], UX, UY))
