"""Nuffield Health Brentwood Hospital, Warley Hill, Brentwood. Run inside Blender.

Frame: metres in world east/north offsets from the plot centre (no rotation), built
from the game's OSM plot outline. Origin = footprint centre at ground level. The
entrance pavilion faces east toward the Crescent Drive car park.

Reference: the hospital's own website photograph (nuffieldhealth.com/hospitals/
brentwood) used as a modelling reference only and not redistributed; no photo
credit is registered. It shows a white entrance pavilion with a steep slate pitched
roof, a tall glazed gable window, a flat canopy on white columns over glass doors
with green "Nuffield Health" lettering, and the pale panel-clad main hospital block
with horizontal strip windows and a flat roof with railings behind. The photograph
is current (post-2015), so the signage is modelled. See nuffield-sources.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly import Model  # noqa: E402

ANCHOR = (51.623282, 0.312881)  # lat, lon of the footprint centre

MATS = {  # linear base colour, roughness, metallic
    "Render":     ((0.760, 0.750, 0.710), .90, 0),
    "RenderDk":   ((0.580, 0.570, 0.530), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "RoofFlat":   ((0.075, 0.082, 0.092), .75, 0.08),
    "Clad":       ((0.320, 0.330, 0.335), .55, 0.35),
    "CladRib":    ((0.210, 0.220, 0.230), .55, 0.35),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "Silver":     ((0.55, 0.56, 0.57), .35, 0.70),
    "SignGreen":  ((0.050, 0.450, 0.120), .50, 0),
    "Path":       ((0.380, 0.360, 0.320), .95, 0),
    "Grass":      ((0.090, 0.180, 0.060), .95, 0),
}

RAW = [(-16.0, 41.9), (-10.8, 41.7), (-10.6, 44.9), (-2.8, 44.5), (-3.0, 41.2),
       (-1.4, 41.1), (-1.8, 32.8), (-2.7, 11.9), (1.0, 11.7), (1.9, 32.6),
       (9.1, 32.3), (9.0, 30.1), (12.3, 30.0), (12.0, 24.5), (15.1, 24.3),
       (15.1, 23.4), (18.3, 23.2), (17.8, 12.0), (20.9, 11.8), (21.1, 13.8),
       (24.9, 13.6), (24.8, 11.5), (32.6, 11.2), (31.0, -23.0), (39.1, -23.4),
       (39.0, -25.6), (38.8, -30.8), (-19.6, -27.9), (-19.2, -20.3),
       (-29.4, -19.9), (-35.4, 18.6), (-27.2, 18.5), (-27.1, 21.3),
       (-21.7, 21.1), (-19.1, 21.0), (-19.3, 17.9), (-17.1, 17.9)]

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
    """Wall for RAW edge i with outward normal (RAW order is clockwise)."""
    a = RAW[i]
    b = RAW[(i + 1) % len(RAW)]
    return m.wall(b, a)


def sash(wall, s, w, z0, z1, cols=3, rows=2):
    wall.window(s, w, z0, z1, glass="Glass", frame="White", trim="White", cols=cols,
                rows=rows, t=0.07, depth=0.09, sill=True)


def pt(c, ax, perp, along, side):
    return (c[0] + ax[0] * along + perp[0] * side, c[1] + ax[1] * along + perp[1] * side)


def block_rot(mat, c, L, W, ax, perp, z0, z1):
    corners = [pt(c, ax, perp, -L / 2, -W / 2), pt(c, ax, perp, L / 2, -W / 2),
               pt(c, ax, perp, L / 2, W / 2), pt(c, ax, perp, -L / 2, W / 2)]
    vs = [(x, y, z0) for x, y in corners] + [(x, y, z1) for x, y in corners]
    return m.solid(mat, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2),
                             (2, 6, 7, 3), (3, 7, 4, 0)])


def pitched_rot(c, L, W, ax, perp, ze, zr, mat="Slate"):
    ov = 0.35
    corners = [pt(c, ax, perp, -L / 2 - ov, -W / 2 - ov), pt(c, ax, perp, L / 2 + ov, -W / 2 - ov),
               pt(c, ax, perp, L / 2 + ov, W / 2 + ov), pt(c, ax, perp, -L / 2 - ov, W / 2 + ov)]
    R0 = pt(c, ax, perp, -L / 2 - ov, 0)
    R1 = pt(c, ax, perp, L / 2 + ov, 0)
    vs = [(x, y, ze) for x, y in corners] + [(R0[0], R0[1], zr), (R1[0], R1[1], zr)]
    m.solid(mat, vs, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])


LETTERS = {
    "N": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .36, .40, .80), (.32, .53, .20, .60)],
    "u": [(0, .15, 0, .62), (.45, .60, 0, .62), (.15, .45, 0, .16)],
    "f": [(.28, .42, 0, 1), (.28, .62, .72, 1), (.28, .55, .42, .58)],
    "i": [(.30, .46, 0, .62), (.28, .48, .72, .88)],
    "e": [(0, .15, 0, .62), (.15, .55, .46, .62), (.15, .50, .24, .36)],
    "l": [(.30, .46, 0, 1)],
    "d": [(0, .15, 0, .62), (.15, .45, .46, .62), (.15, .45, 0, .16), (.45, .60, 0, 1)],
    "H": [(0, .15, 0, 1), (.53, .68, 0, 1), (.15, .53, .42, .58)],
    "a": [(0, .14, 0, .62), (.44, .58, 0, .62), (.14, .44, .46, .62), (.14, .44, 0, .14)],
    "t": [(0, .15, 0, .85), (0, .50, .68, .85)],
    "h": [(0, .15, 0, 1), (.45, .60, 0, .62), (.15, .45, .46, .62)],
}
LWIDE = {"N": 0.68, "u": 0.60, "f": 0.62, "i": 0.48, "e": 0.55, "l": 0.46, "d": 0.60,
         "H": 0.68, "a": 0.58, "t": 0.44, "h": 0.60}


def text_width(text, h, gap=0.08):
    return sum(LWIDE[c] * h + gap for c in text) - gap


def wall_text(wall, text, s0, z0, h, mat, d0, d1):
    s = s0
    for ch in text:
        w = LWIDE[ch] * h
        for x0, x1, y0, y1 in LETTERS[ch]:
            wall.rect(mat, s + x0 * w, s + x1 * w, z0 + y0 * h, z0 + y1 * h, d0, d1)
        s += w + 0.08
    return s


# ------------------------------------------------------------------ main hospital block
CCW = RAW[::-1]
m.prism("Grass", CCW, 0.0, 0.05)
m.prism("Render", CCW, 0.0, 7.20)
m.prism("RoofFlat", m.inset(CCW, -0.15), 7.20, 7.45)
m.ring("CladRib", CCW, 0.75, 0.95, 7.45, 8.05)
m.ring("RenderDk", CCW, -0.05, 0.38, 7.45, 7.85)
for bx, by, bw_, bd in ((0.0, 20.0, 4.0, 2.5), (15.0, 5.0, 3.5, 2.2), (-15.0, -10.0, 3.5, 2.2)):
    m.box("CladRib", bx - bw_ / 2, bx + bw_ / 2, by - bd / 2, by + bd / 2, 7.45, 8.15)
    m.box("Clad", bx - bw_ / 2 - 0.08, bx + bw_ / 2 + 0.08, by - bd / 2 - 0.08,
          by + bd / 2 + 0.08, 8.15, 8.23)


# ------------------------------------------------------------------ entrance pavilion (east frontage)
PAX = (-0.047, -0.999)
PERP = (0.999, -0.047)
PV_C = (35.0, -18.0)
block_rot("Render", PV_C, 12.0, 9.0, PAX, PERP, 0.0, 7.80)
pitched_rot(PV_C, 12.0, 9.0, PAX, PERP, 7.75, 10.40)
pf = m.wall(pt(PV_C, PAX, PERP, 6.0, 4.5), pt(PV_C, PAX, PERP, -6.0, 4.5))
pf.rect("GlassLite", 3.4, 8.6, 3.35, 7.00, 0, 0.07)
pf.poly("GlassLite", [(3.4, 7.00), (8.6, 7.00), (6.0, 9.55)], 0, 0.07)
for ms in (4.3, 5.6, 6.9, 7.7):
    top = 9.55 - abs(ms - 6.0) / 2.6 * 2.55
    pf.rect("White", ms - 0.06, ms + 0.06, 3.35, top, 0.07, 0.12)
pf.rect("White", 3.4, 8.6, 5.15, 5.32, 0.07, 0.12)
pf.rect("GlassLite", 4.3, 5.1, 0.30, 3.25, 0, 0.06)
pf.rect("GlassLite", 6.9, 7.7, 0.30, 3.25, 0, 0.06)
pf.rect("DoorDark", 5.1, 6.9, 0.15, 3.25, 0.06, 0.11)
pf.rect("Silver", 5.85, 5.91, 1.25, 1.90, 0.11, 0.16)
pf.rect("Silver", 6.09, 6.15, 1.25, 1.90, 0.11, 0.16)
wall_text(pf, "Nuffield", 7.6, 2.55, 0.42, "SignGreen", 0.02, 0.07)
wall_text(pf, "Health", 7.6, 2.05, 0.42, "SignGreen", 0.02, 0.07)
block_rot("White", pt(PV_C, PAX, PERP, 0, 5.6), 8.5, 2.6, PAX, PERP, 3.30, 3.55)
for al in (-3.6, 3.6):
    cp = pt(PV_C, PAX, PERP, al, 6.6)
    m.prism("White", m.ngon(8, 0.11, cp[0], cp[1], 0), 0.0, 3.30)
block_rot("Path", pt(PV_C, PAX, PERP, 0, 10.5), 16.0, 7.0, PAX, PERP, 0.05, 0.09)
for sgn in (-1, 1):
    pw_ = m.wall(pt(PV_C, PAX, PERP, sgn * 6.0, -sgn * 4.5), pt(PV_C, PAX, PERP, sgn * 6.0, sgn * 4.5))
    sash(pw_, pw_.len / 2, 1.8, 4.60, 6.80, cols=2, rows=2)

# ------------------------------------------------------------------ main block windows
for ei, ss in ((22, (3.0, 6.0, 28.0, 32.0)), (26, (8.0, 20.0, 32.0, 44.0)),
               (29, (6.0, 16.0, 26.0)), (9, (3.0,)), (6, (5.0, 12.0))):
    w_ = edge_wall(ei)
    w_.rect("RenderDk", 0.0, w_.len, 0.0, 0.60, 0, 0.05)
    for s in ss:
        if s < w_.len - 1.2:
            sash(w_, s, 2.2, 4.30, 6.60)
            sash(w_, s, 2.0, 1.20, 3.00)

m.finish("NuffieldHospital", "NU_", ANCHOR)
