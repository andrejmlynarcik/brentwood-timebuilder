"""Shared helpers and parametric builders for the outlying settlement places models.

One model per Overture tile plot: origin at the plot centroid on the ground, +X east, +Y north,
metres. Used by tools/blender/{ingatestone,ingrave,herongate,basildon,ongar}-places/, whose
build_<settlement>.py scripts hold the per-site layouts and call the builders here.
"""
import json
import math
import os
import sys

_BTP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "billericay-places")
if _BTP not in sys.path:
    sys.path.insert(0, _BTP)

from btp_core import *  # noqa: F401,F403
from btp_core import rf, rw2, G, MATS, KX, KY, Site as _Site
from btp_core import _seg_dist
from btp_groceries import shopfront
from btp_parks import water_rings, scatter_trees, bench_path, gazebo, stone_cross, wild_patch

# btp_core's star import brings its own HERE/BLD; restore this folder's paths.
HERE = os.path.dirname(os.path.abspath(__file__))
BLD = os.path.dirname(HERE)

MATS.update({
    # shop fascias and pub colours
    "LondisRed": G(.60, .055, .05, .55), "LondisGreen": G(.03, .30, .12, .55), "LondisYellow": G(.88, .66, .05, .55),
    "PcGreen": G(.035, .33, .16, .55), "PcYellow": G(.88, .70, .08, .55), "PcOrange": G(.82, .30, .04, .55),
    "CycleBlue": G(.05, .22, .44, .55), "CycleYellow": G(.88, .66, .06, .55), "CycleDark": G(.03, .045, .06, .6),
    "BoarsRed": G(.42, .045, .045, .65), "InnCream": G(.74, .68, .55, .9), "PubGreen": G(.045, .17, .10, .55),
    "PubGold": G(.72, .52, .13, .5), "PubBlue": G(.04, .10, .26, .55), "PubBlack": G(.025, .027, .03, .6),
    "PubWhite": G(.80, .79, .74, .8),
    # walls and roofs
    "WallBuff": G(.58, .45, .31, .9), "WallGrey": G(.50, .51, .50, .9), "WallWhite": G(.80, .79, .74, .9),
    "WallPeach": G(.69, .51, .37, .9), "WallRed": G(.36, .11, .075, .9), "WallCream": G(.72, .66, .52, .9),
    "WallBlue": G(.42, .50, .58, .9), "WallMint": G(.58, .68, .62, .9), "WallPink": G(.72, .56, .50, .9),
    "RoofRed": G(.33, .11, .07, .62), "RoofGrey": G(.17, .18, .19, .62), "RoofBrown": G(.17, .105, .07, .85),
    "Felt": G(.085, .09, .095, .85), "RoofGreen": G(.14, .22, .17, .7),
    # church
    "ChurchStone": G(.56, .53, .46, .95), "ChurchStoneWarm": G(.62, .56, .44, .95), "ChurchStoneDark": G(.40, .38, .33, .95),
    "ChurchRoof": G(.105, .115, .13, .85), "StainedGlass": G(.10, .14, .28, .35), "StainedWarm": G(.44, .17, .08, .4),
    "StainedBlue": G(.07, .13, .42, .4), "Lead": G(.22, .24, .26, .8), "ClockFace": G(.82, .80, .68, .8),
    "ClockGold": G(.72, .55, .16, .5), "GraveLight": G(.56, .55, .50, .95), "GraveDark": G(.36, .36, .34, .95),
    "LychGate": G(.13, .08, .045, .9),
    # allotments, track, play
    "Dirt": G(.25, .17, .10, .95), "DirtDark": G(.17, .11, .06, .95), "CropGreen": G(.10, .28, .06, .9),
    "CropLight": G(.26, .42, .09, .9), "CropBlue": G(.14, .28, .20, .9), "CropGold": G(.62, .52, .10, .9),
    "CropPurple": G(.28, .16, .32, .9), "CropStraw": G(.55, .44, .18, .9), "CropRed": G(.42, .10, .08, .9),
    "ClearPlastic": G(.33, .42, .42, .35), "PolyGreen": G(.10, .26, .12, .55), "Tank": G(.06, .18, .34, .5),
    "Compost": G(.12, .075, .045, .95), "Track": G(.36, .25, .14, .95), "TrackLight": G(.45, .33, .20, .95),
    "TrackDark": G(.27, .18, .10, .95), "TrackWhite": G(.84, .84, .80, .85), "BowlsGreen": G(.10, .33, .09, .95),
    "BowlsLight": G(.16, .42, .12, .95), "Ditch": G(.20, .24, .17, .95), "RubberBlue": G(.07, .20, .38, .9),
    "PlaySurface": G(.24, .19, .15, .92), "SwingRed": G(.62, .08, .06, .6), "SwingBlue": G(.05, .20, .52, .6),
})


class OplSite(_Site):
    """Plot site for an outlying settlement; finish() prunes and prefixes materials."""

    def finish(self, name=None, prefix="OPL_"):
        self.prune()
        return Model.finish(self, name or ("opl_%d" % self.pid), prefix, self.anchor, cleanup=())


# --------------------------------------------------------------------------- geometry helpers
def lpt(cx, cy, deg, lx, ly):
    """World point of local (lx, ly) in a frame at (cx, cy) rotated deg CCW."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return cx + lx * c - ly * s, cy + lx * s + ly * c


def ldeg(deg, off=0.0):
    return deg + off


def rect_local(cx, cy, deg, lx, ly, w, d, ldeg_=0.0):
    """(cx, cy, deg) of a w x d rect centred at local (lx, ly) in the (cx, cy, deg) frame."""
    x, y = lpt(cx, cy, deg, lx, ly)
    return x, y, deg + ldeg_


def safe_inset(poly, margin):
    """Inset a polygon by margin; falls back to the original outline for awkward concave plots."""
    if abs(area(poly)) < 1:
        return poly[:]
    try:
        parts = clip_inset(poly, margin)
    except Exception:
        return poly[:]
    # btp_core.clip_inset returns the list of clipped parts (a concave inset can split).
    if not parts:
        return poly[:]
    q = max(parts, key=lambda r: abs(area(r)))
    if len(q) < 3:
        return poly[:]
    if len(parts) > 1 and abs(area(q)) < abs(area(poly)) * 0.55:
        return poly[:]
    a0, a1 = abs(area(poly)), abs(area(q))
    if a1 < a0 * 0.35 or a1 > a0 * 1.02:
        return poly[:]
    if any(not inpoly(p[0], p[1], poly) for p in q):
        return poly[:]
    return q if area(q) > 0 else q[::-1]


def poly_rings(poly, step=1.0):
    return poly


def flat_roof(b, cx, cy, w, d, deg, z, mat="Felt", par="Frame", ph=0.32, ov=0.08, inset=0.18, wall=None):
    """Flat roof at wall-head height z with a parapet ring; mat is the membrane."""
    q = rect_pts(cx, cy, w, d, deg)
    b.plane(mat, rect_pts(cx, cy, w - 0.02, d - 0.02, deg), z + 0.035, 0.02)
    if par:
        b.ring(par, q, -ov, inset, z - 0.05, z + ph)


def add_roof(b, kind, cx, cy, w, d, deg, z, rise, mat="Slate", wall="Red", ov=0.3, flat=None, hl=None, hr=None):
    """Pitched or flat roof over a w x d building whose walls are up to z."""
    if not kind:
        return
    if kind == "flat":
        flat_roof(b, cx, cy, w, d, deg, z, mat=mat, wall=wall)
        return
    if rise <= 0.01:
        return
    long_x = w >= d
    if kind == "gable":
        if long_x:
            b.roof_x(cx, cy, w, d, deg, z, rise, mat, wall, 0, 0, ov)
        else:
            b.roof_y(cx, cy, w, d, deg, z, rise, mat, wall, 0, 0, ov)
    elif kind == "gablex":
        b.roof_x(cx, cy, w, d, deg, z, rise, mat, wall, 0, 0, ov)
    elif kind == "gabley":
        b.roof_y(cx, cy, w, d, deg, z, rise, mat, wall, 0, 0, ov)
    elif kind == "hip":
        if flat:
            key = "S" if long_x else "W"
            f = b.faces(cx, cy, w, d, deg)[key]
            L, K = (w, d) if long_x else (d, w)
            f.hip(0, L, 0, K, z, z + rise, mat, wall, over=ov, inset=flat)
        elif long_x:
            b.roof_x(cx, cy, w, d, deg, z, rise, mat, wall, 1, 1, ov)
        else:
            b.roof_y(cx, cy, w, d, deg, z, rise, mat, wall, 1, 1, ov)
    elif kind == "hipx":
        b.roof_x(cx, cy, w, d, deg, z, rise, mat, wall, 1 if hl is None else hl, 1 if hr is None else hr, ov)
    elif kind == "hipy":
        b.roof_y(cx, cy, w, d, deg, z, rise, mat, wall, 1 if hl is None else hl, 1 if hr is None else hr, ov)


def chimney(b, x, y, z0, z1, deg=0.0, mat="Red", w=0.8, l=1.3, pots=2):
    b.obox(mat, x, y, w, l, deg, z0, z1, "Stone")
    b.obox("Stone", x, y, w + 0.14, l + 0.14, deg, z1, z1 + 0.12, "Stone")
    for i in range(pots):
        o = (i - (pots - 1) / 2.0) * (l * 0.46)
        px, py = lpt(x, y, deg, 0.0, o)
        ring = lambda r, z: [(px + r * math.cos(a), py + r * math.sin(a), z) for a in (k * math.pi / 3 for k in range(6))]
        b.loft("Pot", ring(0.115, z1 + 0.12), ring(0.085, z1 + 0.55))


def roof_chimney(b, cx, cy, w, d, deg, z, rise, kind="hip", frac=0.28, side=0.0, mat="Red", extra=0.8, pot=2):
    """Chimney near the ridge of a roof over a w x d building; frac runs along the ridge, side across."""
    long_x = w >= d
    if kind in ("gablex", "hipx") or (kind in ("gable", "hip") and long_x):
        lx, ly = (frac - 0.5) * w, side * d * 0.12
    else:
        lx, ly = side * w * 0.12, (frac - 0.5) * d
    x, y = lpt(cx, cy, deg, lx, ly)
    chimney(b, x, y, z + rise * 0.35, z + rise + extra, deg, mat, pots=pot)


def glazed_bay(F, s0, s1, z0, z1, n=3, rows=1, frame="DarkFrame", glass="ShopGlass", d=0.10, surround=None,
               sill=None, mullion=0.045):
    """Rectangular multi-pane window or glazed shop bay on a Front."""
    if surround:
        F.rect(surround, s0 - 0.14, s1 + 0.14, z0 - 0.14, z1 + 0.14, 0, d * 0.75)
    F.rect(frame, s0, s1, z0, z1, 0, d * 0.8)
    F.rect(glass, s0 + 0.07, s1 - 0.07, z0 + 0.07, z1 - 0.07, 0, d)
    for i in range(1, n):
        x = s0 + (s1 - s0) * i / n
        F.rect(frame, x - mullion, x + mullion, z0, z1, 0, d + 0.02)
    for j in range(1, rows):
        zz = z0 + (z1 - z0) * j / rows
        F.rect(frame, s0, s1, zz - mullion, zz + mullion, 0, d + 0.02)
    if sill:
        F.rect(sill, s0 - 0.12, s1 + 0.12, z0 - 0.12, z0, 0, d + 0.09)


def arch_door(F, s, w=1.3, h=2.45, mat="Navy", frame="Frame", glazed=True, d=0.08):
    """Round-headed door with surround, optional glazed fanlight and step."""
    r = w / 2.0
    F.rect(frame, s - r - 0.14, s + r + 0.14, 0, h, 0, d * 0.8)
    pts = [(s - r, 0.05), (s + r, 0.05), (s + r, h)] + [(s + r * math.cos(math.pi * i / 8), h + r * math.sin(math.pi * i / 8)) for i in range(1, 8)]
    F.poly(mat, pts, 0, d)
    F.rect(frame, s - 0.035, s + 0.035, 0.05, h + r - 0.05, 0, d + 0.025)
    if glazed:
        F.rect("Glass", s - r + 0.14, s - 0.07, h * 0.42, h * 0.95, 0, d + 0.025)
        F.rect("Glass", s + 0.07, s + r - 0.14, h * 0.42, h * 0.95, 0, d + 0.025)
    F.rect("Stone", s - r - 0.35, s + r + 0.35, 0.03, 0.14, 0, 0.55)


def glass(name="Glass"):
    return name


def arched_window(g, s, w, z0, z1, glass="StainedGlass", frame="ChurchStoneDark", seg=8, sill=None, mull=True, d=0.10, band=0.26):
    """Round-headed window: z1 is the springing line, the head rises w/2 above it."""
    r = w / 2.0
    if band:
        g.arch_band(s, r + band * 0.55, z1, r + band * 0.55, band, frame, 0, d * 0.75, seg)
    g.round(s, w, z0, z1, frame=frame, glass=glass, seg=seg)
    if mull:
        g.rect(frame, s - 0.04, s + 0.04, z0, z1 + r - 0.08, 0, d + 0.03)
        for t in (0.36, 0.7):
            zz = z0 + (z1 - z0) * t
            g.rect(frame, s - r, s + r, zz - 0.04, zz + 0.04, 0, d + 0.03)
    if sill:
        g.rect(sill, s - r - 0.14, s + r + 0.14, z0 - 0.14, z0, 0, d + 0.12)


def clock_face(F, s, z, r=0.6, face="ClockFace", ring="ClockGold", d=0.09):
    F.poly(ring, [(s + (r + 0.11) * math.cos(a), z + (r + 0.11) * math.sin(a)) for a in (i * math.pi / 8 for i in range(16))], 0, d)
    F.poly(face, [(s + r * math.cos(a), z + r * math.sin(a)) for a in (i * math.pi / 8 for i in range(16))], 0, d + 0.02)
    F.rect("PubBlack", s - 0.03, s + 0.03, z - 0.08, z + r * 0.74, 0, d + 0.04)
    F.rect("PubBlack", s - 0.08, s + r * 0.55, z - 0.03, z + 0.03, 0, d + 0.04)


def battlements(b, cx, cy, w, d, deg, z, mat="ChurchStone", mh=0.62, mw=0.62, gap=0.5, t=0.36):
    """Merlons round a parapet of a w x d tower at height z (top of the parapet ring)."""
    for side in range(4):
        L = w if side in (0, 2) else d
        off = (d if side in (0, 2) else w) / 2.0 - t / 2.0
        n = max(2, int(round((L + gap) / (mw + gap))))
        if n < 2:
            n = 2
        for i in range(n):
            a = (-(L - mw) / 2.0) + (L - mw) * i / (n - 1) if n > 1 else 0.0
            if side == 0:
                lx, ly = a, -off
            elif side == 2:
                lx, ly = a, off
            elif side == 1:
                lx, ly = off, a
            else:
                lx, ly = -off, a
            px, py = lpt(cx, cy, deg, lx, ly)
            b.obox(mat, px, py, mw if side in (0, 2) else t, t if side in (0, 2) else mw, deg, z, z + mh, mat)


def car_park(b, cx, cy, w, d, deg=0.0, rows=1, cols=None, deep=4.8, aisle=5.6, bay=2.5, mat="Tarmac", z=0.045,
             bays=True, cars=(), seed=0, line="Line"):
    """Tarmac car park with marked bays; cars lists bay indexes (row by row) to fill."""
    if mat:
        b.plane(mat, rect_pts(cx, cy, w, d, deg), z, 0.03)
    if not bays:
        return None
    cols = cols or max(2, int((w - 0.8) / bay))
    total = rows * deep + (rows - 1) * aisle
    fr = b.faces(cx, cy, w, total, deg)["S"]
    m = (w - cols * bay) / 2.0
    park_bays(fr, m, m + cols * bay, 0.0, rows=rows, deep=deep, aisle=aisle, bay=bay, mat=None, z=z + 0.035, mark=line)
    ci = 0
    for r in range(rows):
        for i in range(cols):
            if ci in cars:
                s_ = m + bay * (i + 0.5)
                k_ = r * (deep + aisle) + deep * 0.52
                px, py = fr.q(s_, k_)
                car(b, px, py, deg + (180 if r % 2 == 0 else 0), seed=int(seed * 17 + ci))
            ci += 1
    return fr


def tree_line(b, pts, every=9.0, kind="round", h=(8.0, 11.0), r=(2.6, 3.4), seed=0, rng=None, off=0.0, jitter=0.5):
    """Trees at intervals along a polyline, optionally offset to one side."""
    rg = rng or Rng(seed * 71 + 3)
    pat = []
    acc = 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.1:
            continue
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy, ux
        d = every - acc if acc > 0 else every * 0.5
        while d <= L:
            p = (ax + ux * d + nx * off + rg.u(-jitter, jitter), ay + uy * d + ny * off + rg.u(-jitter, jitter))
            kd = kind if isinstance(kind, str) else rg.pick(kind)
            b.tree(p[0], p[1], rg.u(*h), rg.u(*r), kd, tree_colour(rg, kd), seed + len(pat) + 1)
            pat.append(p)
            d += every
        acc = L - (d - every)
    return pat


def tree_ring(b, cx, cy, w, d, deg, n, inset=1.6, kinds=("round", "tall"), h=(7.5, 11.0), r=(2.4, 3.3), seed=0, rng=None,
              jitter=0.6, skip=()):
    """n trees round the inside perimeter of a w x d rect (rotated deg), skipping fractions in skip."""
    rg = rng or Rng(seed * 59 + 5)
    out = []
    W, D = w - 2 * inset, d - 2 * inset
    for i in range(n):
        t = (i + 0.5) / n * 4.0
        side = int(t) % 4
        u = t - int(t) - 0.5
        if any(side == sk[0] and sk[1] <= (t - int(t)) <= sk[2] for sk in skip):
            continue
        if side == 0:
            lx, ly = u * W, -D / 2
        elif side == 1:
            lx, ly = W / 2, u * D
        elif side == 2:
            lx, ly = -u * W, D / 2
        else:
            lx, ly = -W / 2, -u * D
        px, py = lpt(cx, cy, deg, lx + rg.u(-jitter, jitter), ly + rg.u(-jitter, jitter))
        kind = rg.pick(kinds)
        b.tree(px, py, rg.u(*h), rg.u(*r), kind, tree_colour(rg, kind), seed + i + 1)
        out.append((px, py))
    return out


def play_tower2(b, x, y, deg=0.0, col="PlayRed", col2="PlayYellow", deck=1.25, post_h=2.6, slide=True, roof=True):
    """Play tower: rubber pad, four posts, deck, roof, slide and climbing panel."""
    b.plane("Rubber", rect_pts(x, y, 7.4, 6.2, deg), 0.062, 0.02)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for lx in (-1.2, 1.2):
        for ly in (-1.05, 1.05):
            px, py = lpt(x, y, deg, lx, ly)
            b.obox("Timber", px, py, 0.17, 0.17, deg, 0.05, post_h, "Timber")
    b.obox(col, x, y, 2.7, 2.4, deg, deck - 0.14, deck, col)
    b.obox(col2, x, y, 2.9, 2.6, deg, deck, deck + 0.06, col2)
    if roof:
        b.obox(col, x, y, 3.0, 2.7, deg, post_h, post_h + 0.1, col)
        b.obox(col2, x, y, 3.3, 3.0, deg, post_h + 0.1, post_h + 0.28, col2)
        px, py = lpt(x, y, deg, 0, 0)
        b.cone(col, [(px + 2.0 * math.cos(a), py + 2.0 * math.sin(a), post_h + 0.28) for a in (i * math.pi / 2 + math.pi / 4 + math.radians(deg) for i in range(4))], (px, py, post_h + 1.25))
    # guard rails
    for (lx, ly, w_, d_) in ((0, 1.15, 2.7, 0.07), (-1.3, 0, 0.07, 2.3), (1.3, 0, 0.07, 2.3)):
        px, py = lpt(x, y, deg, lx, ly)
        b.obox(col2, px, py, w_, d_, deg, deck + 0.55, deck + 0.62, col2)
        if w_ > d_:
            for ox in (-1.1, 0, 1.1):
                qx, qy = lpt(x, y, deg, lx + ox, ly)
                b.obox(col, qx, qy, 0.07, 0.07, deg, deck, deck + 0.6)
        else:
            for oy in (-0.95, 0, 0.95):
                qx, qy = lpt(x, y, deg, lx, ly + oy)
                b.obox(col, qx, qy, 0.07, 0.07, deg, deck, deck + 0.6)
    if slide:
        for i in range(5):
            t0, t1 = i / 5.0, (i + 0.9) / 5.0
            lx0, lx1 = 1.25, 4.3 * t1 + 1.25 * (1 - t1)
            z0 = deck - (deck - 0.38) * t0
            z1 = deck - (deck - 0.38) * t1
            slope = math.degrees(math.atan2(z1 - z0, abs(lx1 - lx0)))
            px, py = lpt(x, y, deg, (lx0 + lx1) / 2, 0.25)
            b.obox("PlayBlue" if i % 2 == 0 else col2, px, py, abs(lx1 - lx0) + 0.12, 0.72, deg, min(z0, z1) - 0.06, max(z0, z1) + 0.04, "PlayBlue")
        for oy in (-0.4, 0.4):
            px, py = lpt(x, y, deg, 3.0, 0.25 + oy)
            b.obox("Frame", px, py, 1.7, 0.06, deg + 14, deck - 0.55, deck + 0.42)
    # climbing wall
    px, py = lpt(x, y, deg, -1.27, 0)
    b.obox("PlayGreen", px, py, 0.08, 1.7, deg, 0.05, deck, "PlayGreen")
    for i, (oy, oz) in enumerate(((-0.45, 0.45), (0.35, 0.85), (-0.2, 1.2), (0.4, 1.6), (-0.35, 1.95))):
        qx, qy = lpt(x, y, deg, -1.33, oy)
        b.obox(("PlayRed", "PlayYellow", "PlayBlue")[i % 3], qx, qy, 0.1, 0.26, deg, oz, oz + 0.1, "PlayRed")


def swing_set(b, x, y, deg=0.0, n=2, frame="SwingBlue", seat="PlayYellow", span=3.0, h=2.45):
    """Swing frame with n seats, long axis local X."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for lx in (-span / 2, span / 2):
        for lz in (-0.85, 0.85):
            px, py = lpt(x, y, deg, lx, lz)
            b.obox(frame, px, py, 0.11, 0.11, deg, 0.04, h + 0.05, frame)
        px, py = lpt(x, y, deg, lx, 0)
        b.obox(frame, px, py, 0.07, 1.5, deg, h - 0.36, h - 0.28, frame)
    px, py = lpt(x, y, deg, 0, 0)
    b.obox(frame, px, py, span + 0.3, 0.12, deg, h, h + 0.12, frame)
    for i in range(n):
        lx = -span / 2 + span * (i + 0.5) / n
        for ox in (-0.24, 0.24):
            qx, qy = lpt(x, y, deg, lx + ox, 0)
            b.obox("DarkFrame", qx, qy, 0.035, 0.035, deg, 0.62, h, "DarkFrame")
        for ly in (-0.2, 0.2):
            qx, qy = lpt(x, y, deg, lx, ly)
            b.obox("DarkFrame", qx, qy, 0.56, 0.035, deg, 0.58, 0.64, "DarkFrame")
        qx, qy = lpt(x, y, deg, lx, -0.04)
        b.obox(seat, qx, qy, 0.56, 0.24, deg, 0.48, 0.56, seat)


def roundabout(b, x, y, col="PlayYellow", col2="PlayBlue", r=1.7, h=0.55):
    ring = lambda rr, z: [(x + rr * math.cos(a), y + rr * math.sin(a), z) for a in (i * math.pi / 6 for i in range(12))]
    b.loft(col, ring(r, 0.05), ring(r, h))
    b.loft(col2, ring(r * 0.92, h), ring(r * 0.2, h + 0.04))
    b.loft("Frame", ring(r * 0.45, h + 0.04), ring(r * 0.45, h + 0.1))
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        px, py = x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a)
        b.obox("DarkFrame", px, py, 0.08, 0.08, 0, h, h + 0.62)
    b.obox("DarkFrame", x, y, 1.9, 0.08, 30, h + 0.62, h + 0.7)


def springer(b, x, y, deg=0.0, col="PlayRed"):
    b.plane("RubberGreen", rect_pts(x, y, 1.7, 1.7, deg), 0.064, 0.02)
    b.loft("DarkFrame", [(x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), 0.05) for a in (i * math.pi / 3 for i in range(6))],
           [(x + 0.08 * math.cos(a), y + 0.08 * math.sin(a), 0.5) for a in (i * math.pi / 3 for i in range(6))])
    b.obox(col, x, y, 0.44, 1.0, deg, 0.45, 0.85, col)
    px, py = lpt(x, y, deg, 0, 0.42)
    b.obox(col, px, py, 0.36, 0.24, deg, 0.72, 1.12, col)
    px, py = lpt(x, y, deg, 0, -0.36)
    b.obox(col, px, py, 0.36, 0.2, deg, 0.7, 0.92, col)


def seesaw(b, x, y, deg=0.0, col="PlayYellow"):
    b.plane("RubberBlue", rect_pts(x, y, 4.6, 2.6, deg), 0.064, 0.02)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    b.obox("DarkFrame", x, y, 0.36, 0.5, deg, 0.05, 0.62, "DarkFrame")
    px, py = lpt(x, y, deg, -1.6, 0)
    b.obox(col, px, py, 1.7, 0.28, deg + 0, 0.32, 0.42, col)
    b.obox(col, x, y, 3.9, 0.3, deg + 0, 0.62, 0.72, col)
    px, py = lpt(x, y, deg, 1.6, 0)
    b.obox("PlayRed", px, py, 1.7, 0.28, deg + 0, 0.92, 1.02, "PlayRed")
    for sg in (-1, 1):
        qx, qy = lpt(x, y, deg, sg * 1.15, 0)
        b.obox("DarkFrame", qx, qy, 0.07, 0.07, deg, 0.68 + sg * 0.17, 1.02 + sg * 0.17)
        qx, qy = lpt(x, y, deg, sg * 1.15, 0)
        b.obox("DarkFrame", qx, qy, 0.46, 0.06, deg, 1.0 + sg * 0.17, 1.06 + sg * 0.17)


def playground_kit(b, cx, cy, w, d, deg=0.0, towers=1, swings=1, roundabout_=False, seesaw_=False, springers=2,
                   sandpit=False, rubber="Rubber", cols=(("PlayRed", "PlayYellow"), ("PlayBlue", "PlayYellow"), ("PlayGreen", "PlayRed")),
                   seed=1, pad=True, extra_pad=None):
    """Lays out a play area inside a w x d rubber pad at (cx, cy, deg)."""
    if pad:
        b.plane(rubber, rect_pts(cx, cy, w, d, deg), 0.062, 0.025)
        if extra_pad:
            b.plane(extra_pad, rect_pts(cx, cy, w * 0.86, d * 0.86, deg), 0.066, 0.02)
    rg = Rng(int(seed) * 31 + 7)
    # towers
    if towers >= 1:
        x, y = lpt(cx, cy, deg, -w * 0.24, d * 0.10)
        play_tower2(b, x, y, deg + (rg.pick((0, 90, 180, -90)) if towers == 1 else 0), cols[0][0], cols[0][1], slide=True)
    if towers >= 2:
        x, y = lpt(cx, cy, deg, w * 0.20, -d * 0.16)
        play_tower2(b, x, y, deg + 90, cols[1 % len(cols)][0], cols[1 % len(cols)][1], deck=1.05, post_h=2.2, slide=True)
    if swings >= 1:
        x, y = lpt(cx, cy, deg, w * 0.24 if towers < 2 else -w * 0.26, d * 0.26 if towers < 2 else d * 0.26)
        swing_set(b, x, y, deg, n=2 if w > 14 else 1, frame="SwingBlue", seat="PlayYellow", span=3.0 if w > 12 else 2.2)
    if roundabout_:
        x, y = lpt(cx, cy, deg, w * 0.28, -d * 0.02)
        roundabout(b, x, y, "PlayYellow", "PlayBlue", r=min(1.6, w * 0.075))
    if seesaw_:
        x, y = lpt(cx, cy, deg, -w * 0.02, -d * 0.30)
        seesaw(b, x, y, deg, "PlayYellow")
    for i in range(springers):
        fx = (-w * 0.30 + i * w * 0.17) if not roundabout_ else (-w * 0.32 + i * w * 0.12)
        fy = -d * 0.34 if not seesaw_ else -d * 0.12
        x, y = lpt(cx, cy, deg, fx, fy)
        springer(b, x, y, deg + rg.pick((0, 60, -40)), rg.pick(("PlayRed", "PlayBlue", "PlayYellow", "PlayGreen")))
    if sandpit:
        x, y = lpt(cx, cy, deg, -w * 0.02 if towers < 2 else w * 0.04, -d * 0.02)
        b.plane("SandPit", rect_pts(x, y, min(4.4, w * 0.22), min(3.2, d * 0.2), deg), 0.07, 0.03)
        b.ring("Timber", rect_pts(x, y, min(4.4, w * 0.22) + 0.3, min(3.2, d * 0.2) + 0.3, deg), -0.16, 0.0, 0.05, 0.24)


# --------------------------------------------------------------------------- buildings
def convenience_store(b, cx=0.0, cy=0.0, w=12.0, d=9.5, deg=0.0, h=3.55, h2=0.0, wall="Red", wall2=None,
                      roof="flat", rise=1.9, roofmat=None, fascia="LondisRed", z=None, top=None,
                      riser=None, door_frac=0.55, signs=(), posters=3, seed=1, side_wins=True,
                      rear_wins=True, flat=None, ov=0.28, frame="DarkFrame", glass="ShopGlass",
                      bands=(), upper_wins=3, upper_bands=(), cornice="Stone", door_mat=None, chimney=False,
                      end_band=None, sign_h=0.42, sign_d=0.19, gable_trim=None, shop=True, shop_s0=0.28,
                      shop_s1=None, front_bands=()):
    """Single- or two-storey shop / community building with a front (local S) shopfront.

    signs: list of (text, colour, centre fraction 0..1, letter height m, max width m).
    bands: list of (material, frac0, frac1, z0, z1) overlays on the fascia.
    front_bands: list of (material, z0, z1, d) plain bands across the whole front.
    """
    wall2 = wall2 or wall
    if roofmat is None:
        roofmat = "Felt" if roof == "flat" else "Slate"
    z = (2.45 if h < 4.0 else 2.55) if z is None else z
    top = min(h - 0.10, 3.35) if top is None else top
    riser = wall if riser is None else riser
    q = rect_pts(cx, cy, w, d, deg)
    if h2:
        b.mass(wall, q, 0, h, roof=roofmat)
        b.mass(wall2, q, h, h2, roof=roofmat)
        eh = h2
    else:
        b.mass(wall, q, 0, h, roof=roofmat)
        eh = h
    add_roof(b, roof, cx, cy, w, d, deg, eh, rise, roofmat, wall2, ov=ov, flat=flat)
    fs = b.faces(cx, cy, w, d, deg)
    F = fs["S"]
    s1 = (w - 0.28) if shop_s1 is None else shop_s1
    if shop:
        shopfront(F, shop_s0, s1, fascia, z=z, top=top, door_frac=door_frac, frame=frame, glass=glass,
                  riser=riser, seed=seed, posters=posters, mull=2.2)
        zmid = (z + top) / 2.0
        for (word, col, fr, hh, ww) in signs:
            sign_fit(F, shop_s0 + (s1 - shop_s0) * fr, zmid, hh, word, col, sign_d, w=ww)
        for (mat, a, bb, zz0, zz1) in bands:
            F.rect(mat, shop_s0 + (s1 - shop_s0) * a, shop_s0 + (s1 - shop_s0) * bb, zz0, zz1, 0, 0.24)
    else:
        F.rect("Stone", 0, w, 0, 0.5, 0, 0.06)
        F.rect(fascia, 0.4, w - 0.4, z, top, 0, 0.14)
        F.rect(cornice, 0.35, w - 0.35, top, top + 0.09, 0, 0.19)
        for (word, col, fr, hh, ww) in signs:
            sign_fit(F, w * fr, (z + top) / 2.0, hh, word, col, 0.21, w=ww)
    for (mat, zz0, zz1, dd) in front_bands:
        F.rect(mat, 0, w, zz0, zz1, 0, dd)
    # upper storey front
    if h2:
        F.rect("Stone", 0, w, h - 0.02, h + 0.12, 0, 0.10)
        n = upper_wins
        for i in range(n):
            xx = w * (i + 0.5) / n
            F.win(xx, min(1.25, w / n * 0.52), h + 0.55, h2 - 0.5, frame="Frame", glass="Glass", v=1, h=1, sill="Stone")
        for (mat, zz0, zz1) in upper_bands:
            for key in ("S", "E", "W", "N"):
                g = fs[key]
                g.rect(mat, 0, g.len, zz0, zz1, 0, 0.06)
    # side and rear walls
    for key in ("E", "W"):
        g = fs[key]
        L = g.len
        if side_wins:
            for i in range(2 if L > 6 else 1):
                s_ = L * ((i + 0.5) / 2.0 if L > 6 else 0.5)
                glazed_bay(g, s_ - min(1.1, L * 0.18), s_ + min(1.1, L * 0.18), 1.05, z - 0.05, n=2, frame=frame, glass=glass, d=0.08, surround="Stone" if wall in ("Red", "WallRed", "Brindle", "Buff") else None, sill="Stone")
        if h2:
            nn = max(1, int(round(L / 2.8)))
            for i in range(nn):
                g.win(L * (i + 0.5) / nn, 1.0, h + 0.55, h2 - 0.5, frame="Frame", glass="Glass", v=1, h=1, sill="Stone")
        g.rect("Stone", 0, L, min(eh, top + 0.04), min(eh, top + 0.14), 0, 0.07)
        if end_band:
            g.rect(end_band, 0, L, z - 0.05, top, 0, 0.06)
        if h2:
            g.rect("Stone", 0, L, h - 0.02, h + 0.12, 0, 0.08)
        if chimney and not h2 and roof != "flat":
            roof_chimney(b, cx, cy, w, d, deg, eh, rise, roof, frac=0.25, side=1.0, mat="Red" if wall in ("Red", "WallRed") else "Brown")
    g = fs["N"]
    if rear_wins:
        if g.len > 7:
            g.win(g.len * 0.30, min(1.6, g.len * 0.2), 1.1, 2.05, frame=frame, glass=glass, v=2, sill="Stone")
            g.win(g.len * 0.72, 1.05, 1.25, 2.25, frame=frame, glass=glass, v=1, h=1, sill="Stone")
        else:
            g.win(g.len * 0.5, min(1.5, g.len * 0.3), 1.1, 2.05, frame=frame, glass=glass, v=2, sill="Stone")
        if h2:
            nn = max(1, int(round(g.len / 3.0)))
            for i in range(nn):
                g.win(g.len * (i + 0.5) / nn, 1.0, h + 0.55, h2 - 0.5, frame="Frame", glass="Glass", v=1, h=1, sill="Stone")
    g.rect("Stone", 0, g.len, min(eh, top + 0.04), min(eh, top + 0.14), 0, 0.07)
    return fs


def school_block(b, cx, cy, w, d, deg=0.0, h=3.5, wall="Red", roof="gable", rise=1.9, roofmat="Slate", flat=None,
                 wall2=None, h2=0.0, bays=None, win_kind="tall", frame="Frame", glass="Glass", band=None,
                 seed=1, ends=True, entrance=None, ov=0.3, trim="Stone", door_mat="Navy", extend_y=0.0):
    """School teaching block with rows of classroom windows on every face.

    bays: number of window bays along the long frontage (default w / 3.4).
    entrance: optional (face key, frac, text, fascia) to give that face a canopy and sign.
    """
    wall2 = wall2 or wall
    q = rect_pts(cx, cy, w, d + extend_y, deg)
    if h2:
        b.mass(wall, q, 0, h, roof=roofmat)
        b.mass(wall2, q, h, h2, roof=roofmat)
        eh = h2
    else:
        b.mass(wall, q, 0, h, roof=roofmat)
        eh = h
    add_roof(b, roof, cx, cy, w, d + extend_y, deg, eh, rise, roofmat, wall2, ov=ov, flat=flat)
    fs = b.faces(cx, cy, w, d + extend_y, deg)
    rg = Rng(seed * 29 + 3)
    nb = bays or max(2, int(round(w / 3.4)))

    def windows(g, n, z0, z1, short=False):
        L = g.len
        for i in range(n):
            s_ = L * (i + 0.5) / n
            if win_kind == "tall":
                ww = min(2.1, L / n * 0.62)
                glazed_bay(g, s_ - ww / 2, s_ + ww / 2, z0, z1, n=3, rows=1, frame=frame, glass=glass, d=0.09, surround=trim if frame == "Frame" else None, sill=trim if win_kind == "tall" else None)
            else:
                ww = min(1.25, L / n * 0.5)
                g.win(s_, ww, z0, z1, frame=frame, glass=glass, v=2, h=1, sill=trim)

    for key, n in (("S", nb), ("N", nb), ("E", max(1, int(round((d + extend_y) / 3.6)))), ("W", max(1, int(round((d + extend_y) / 3.6))))):
        g = fs[key]
        L = g.len
        if band:
            g.rect(band, 0, L, 0, 0.85, 0, 0.05)
        if h2:
            g.rect(trim, 0, L, h - 0.06, h + 0.10, 0, 0.08)
            windows(g, n, 1.05, h - 0.55, True)
            windows(g, n, h + 0.65, h2 - 0.5, True)
        else:
            windows(g, n, 1.0, min(h - 0.4, 2.75), True)
        g.rect(trim, 0, L, eh - 0.10, eh + 0.04, 0, 0.07)
    if entrance:
        key, fr, text, fascia = entrance
        g = fs[key]
        L = g.len
        s_ = L * fr
        dw = 2.6
        g.rect("Stone", s_ - dw / 2 - 0.6, s_ + dw / 2 + 0.6, 0.03, 0.16, 0, 1.25)
        g.rect("Stone", s_ - dw / 2 - 0.5, s_ + dw / 2 + 0.5, 2.45, 2.72, 0, 1.5)
        for ox in (-dw / 2 - 0.42, dw / 2 + 0.42):
            g.rect("Frame", s_ + ox - 0.07, s_ + ox + 0.07, 0.1, 2.45, 1.25, 1.39)
        g.rect(fascia, s_ - dw / 2 - 0.5, s_ + dw / 2 + 0.5, 2.72, 3.2, 0.9, 1.5)
        if text:
            sign_fit(g, s_, 2.96, 0.30, text, "White", 0.08, w=dw + 0.7)
        glazed_bay(g, s_ - dw / 2, s_ - 0.06, 0.15, 2.3, n=1, frame=frame, glass="ShopGlass", d=0.10)
        g.rect(door_mat, s_ + 0.06, s_ + dw / 2, 0.12, 2.25, 0, 0.12)
        g.rect("ShopGlass", s_ + 0.2, s_ + dw / 2 - 0.14, 1.0, 2.1, 0, 0.15)
    return fs


def pub(b, cx=0.0, cy=0.0, w=18.0, d=11.0, deg=0.0, h=6.2, floor=3.55, wall="Red", upper=None, roof="hip", rise=2.8,
        roofmat="Slate", fascia="Navy", name="", name_col="PubGold", z=2.65, top=3.45, door_frac=0.5,
        seed=1, upper_rows=None, chimneys=((0.22, -1), (0.8, 1)), ground_wins=None, side_wins=True, flat=None,
        hanging=None, plinth="Stone", bands=(), ov=0.3, door_mat="Navy", win_frame="Frame", glass="Glass",
        end_wins=True, sign_size=None, render=None, wing=None, bay_windows=False):
    """Two-storey inn / pub: plinth, ground-floor pub windows and door, fascia with name,
    upper sashes, side windows, chimneys, optional hanging sign (short text).

    chimneys: list of (frac along ridge, side -1/1). wing: optional (frac, off, w2, d2, deg2, mat2, ext).
    """
    rg = Rng(int(seed) * 43 + 9)
    upper = upper or wall
    q = rect_pts(cx, cy, w, d, deg)
    b.mass(wall, q, 0, floor, roof=roofmat)
    b.mass(upper, q, floor, h, roof=roofmat)
    add_roof(b, roof, cx, cy, w, d, deg, h, rise, roofmat, upper, ov=ov, flat=flat)
    fs = b.faces(cx, cy, w, d, deg)
    F = fs["S"]
    W = w
    if render and upper == wall:
        # render the upper storey on every face
        for key in ("S", "E", "W", "N"):
            g = fs[key]
            g.rect(render, 0, g.len, floor, floor + 0.05, 0, 0.05)
    if plinth:
        F.rect(plinth, 0, W, 0, 0.45, 0, 0.05)
    F.rect("Stone", 0, W, floor - 0.12, floor + 0.05, 0, 0.085)
    c = W * door_frac
    if ground_wins is None:
        n = max(2, int(round(W / 3.3)))
        ground_wins = [((i + 0.5) / n, 1.6 if W > 10 else 1.3) for i in range(n)]
    for fr, ww in ground_wins:
        s_ = W * fr
        if abs(s_ - c) < ww * 0.5 + 0.75:
            continue
        a, b_ = s_ - ww / 2, s_ + ww / 2
        glazed_bay(F, a, b_, 0.95, 2.42, n=2, rows=1, frame="DarkFrame", glass="ShopGlass", d=0.10, surround=win_frame, sill="Stone")
        F.rect("DarkFrame", a, b_, 2.34, 2.42, 0, 0.13)
        if rg.ch(0.55):
            F.rect(rg.pick(("CreamWall", "BottleGreen", "Maroon", "Navy")), a + 0.12, a + 0.27, 0.95, 2.42, 0, 0.15)
    arch_door(F, c, 1.3, 2.45, mat=door_mat, frame="Frame", glazed=True)
    F.rect(fascia, 0.45, W - 0.45, z, top, 0, 0.16)
    F.rect("Stone", 0.4, W - 0.4, top, top + 0.09, 0, 0.21)
    if name:
        hs = sign_size or min(0.60, (top - z) * 0.72)
        sign_fit(F, W * 0.5, (z + top) / 2.0, hs, name, name_col, 0.22, w=min(W - 2.0, len(name) * hs * 0.78))
    n = upper_rows or max(2, int(round(W / 2.9)))
    for i in range(n):
        s_ = W * (i + 0.5) / n
        F.win(s_, 1.05, floor + 0.62, h - 0.65, frame=win_frame, glass=glass, v=1, h=1, sill="Stone")
    if bay_windows:
        for fr in (0.02, 0.98):
            s_ = W * fr
            F.win(s_, 0.75, floor + 0.62, h - 0.65, frame=win_frame, glass=glass, v=1, h=1, sill="Stone")
    for key in ("E", "W", "N"):
        g = fs[key]
        L = g.len
        if plinth:
            g.rect(plinth, 0, L, 0, 0.45, 0, 0.05)
        g.rect("Stone", 0, L, floor - 0.12, floor + 0.05, 0, 0.085)
        nn = max(2, int(round(L / 3.0)))
        for i in range(nn):
            s_ = L * (i + 0.5) / nn
            g.win(s_, 1.0, floor + 0.62, h - 0.65, frame=win_frame, glass=glass, v=1, h=1, sill="Stone")
            if side_wins and (end_wins or key != "N"):
                g.win(s_, 1.35, 1.05, 2.38, frame="DarkFrame", glass="ShopGlass", v=2, h=0, sill="Stone")
    for mat, zz0, zz1 in bands:
        for key in ("S", "E", "W", "N"):
            g = fs[key]
            g.rect(mat, 0, g.len, zz0, zz1, 0, 0.06)
    for fr, side in (chimneys or ()):
        roof_chimney(b, cx, cy, w, d, deg, h, rise, roof, frac=fr, side=side, mat="Red" if wall in ("Red", "WallRed") else "Brown")
    if wing:
        fx, off, w2, d2, deg2, mat2, ext = wing
        wx, wy = lpt(cx, cy, deg, (fx - 0.5) * w + off, side_y(ext, d, d2))
        b.mass(mat2, rect_pts(wx, wy, w2, d2, deg + deg2), 0, floor, roof=roofmat)
        b.mass(mat2, rect_pts(wx, wy, w2, d2, deg + deg2), floor, h - 0.4, roof=roofmat)
        add_roof(b, "gable" if abs(w2 - d2) > 0.1 else "hip", wx, wy, w2, d2, deg + deg2, h - 0.4, rise * 0.8, roofmat, mat2, ov=0.25)
        wf = b.faces(wx, wy, w2, d2, deg + deg2)
        for key in ("S", "E", "W", "N"):
            g = wf[key]
            for i in range(max(1, int(round(g.len / 3.0)))):
                g.win(g.len * (i + 0.5) / max(1, int(round(g.len / 3.0))), 1.0, 1.05, 2.3, frame="DarkFrame", glass="ShopGlass", v=2, sill="Stone")
                g.win(g.len * (i + 0.5) / max(1, int(round(g.len / 3.0))), 1.0, floor + 0.62, h - 1.05, frame=win_frame, glass=glass, v=1, h=1, sill="Stone")
    if hanging:
        s_, text = hanging
        hanging_sign(b, F, s_, top + 0.55, text, mat="BrownSign", col=name_col, size=1.25)
    return fs


def side_y(ext, d, d2):
    """Local y offset for a wing: +1 north end, -1 south end, 0 centred."""
    if ext == "n":
        return d / 2 + d2 / 2 - 0.2
    if ext == "s":
        return -d / 2 - d2 / 2 + 0.2
    return 0.0


def hanging_sign(b, F, s, z, text, mat="BrownSign", col="PubGold", size=1.2, reach=1.05):
    """Projecting sign on a bracket from facade F at s."""
    x0, y0 = F.q(s, 0)
    nx, ny = F.n.x, F.n.y
    ang = math.degrees(math.atan2(ny, nx))
    px, py = x0 + nx * reach * 0.5, y0 + ny * reach * 0.5
    b.obox("DarkFrame", px, py, reach + 0.1, 0.055, ang, z + 0.60, z + 0.66, "DarkFrame")
    b.obox("DarkFrame", px, py, reach + 0.1, 0.055, ang, z - 0.05, z + 0.01, "DarkFrame")
    for sgn in (0, 1):
        a = (x0 + nx * 0.24, y0 + ny * 0.24)
        c_ = (x0 + nx * (reach - 0.03), y0 + ny * (reach - 0.03))
        f = b.front(a, c_) if sgn == 0 else b.front(c_, a)
        f.rect(mat, 0, f.len, z - size * 0.36, z + size * 0.36, 0, 0.07)
        f.rect("Frame", 0, f.len, z - size * 0.36, z - size * 0.36 + 0.05, 0, 0.085)
        if text:
            sign_fit(f, f.len * 0.5, z, size * 0.30, text, col, 0.10, w=f.len - 0.14)


def church(b, cx=0.0, cy=0.0, deg=0.0, w=10.0, d=19.0, h=6.2, rise=4.0, wall="ChurchStone", roofmat="ChurchRoof",
           tower=None, chancel=True, windows=4, porch=True, seed=1, aisle=False, buttress=True, clock=True,
           string_courses=True, bell=True, lychgate=None, path=False, cross=False):
    """Parish church with nave (ridge along local Y, entrance at the S end), chancel, and a tower.

    tower: dict(size, h, side -1|1, spire (m, 0 = battlements), pos "front"|"nw"|"ne", clock, bell).
    """
    rg = Rng(seed * 61 + 13)
    q = rect_pts(cx, cy, w, d, deg)
    b.mass(wall, q, 0, h, roof=roofmat)
    b.ring("ChurchStoneDark", q, -0.14, 0.06, 0.03, 0.62)
    b.gable(roofmat, wall, cx, cy, w, d, deg, h, rise, ov=0.30)
    # ridge lead cap
    b.obox("Lead", cx, cy, 0.24, d - 0.7, deg, h + rise - 0.05, h + rise + 0.07, "Lead")
    fs = b.faces(cx, cy, w, d, deg)
    # nave side windows and buttresses
    for key, sgn in (("E", 1.0), ("W", -1.0)):
        g = fs[key]
        L = g.len
        n = windows
        for i in range(n):
            s_ = L * (i + 0.5) / n
            arched_window(g, s_, min(1.35, L / n * 0.42), h * 0.36, h * 0.70, glass=rg.pick(("StainedGlass", "StainedBlue", "StainedWarm")), frame="ChurchStoneDark", sill="ChurchStoneDark")
        if buttress:
            for i in range(n + 1):
                s_ = min(max(L * i / n, 0.3), L - 0.3)
                g.rect("ChurchStoneDark", s_ - 0.28, s_ + 0.28, 0, h * 0.78, 0, 0.34)
                g.rect("ChurchStoneDark", s_ - 0.36, s_ + 0.36, h * 0.78, h * 0.86, 0, 0.22)
    if string_courses:
        for key in ("E", "W"):
            g = fs[key]
            g.rect("ChurchStoneDark", 0, g.len, h * 0.27, h * 0.31, 0, 0.05)
    # south gable front and door (when a front tower stands at one corner, use the free part)
    F = fs["S"]
    t_front = bool(tower) and tower.get("pos", "front") == "front"
    ds = w * 0.5
    if t_front:
        ds = w * 0.5 - tower.get("side", -1) * (tower.get("size", 5.4) + 0.55) / 2.0
    if porch:
        rw2.porch(F, ds, "gable", mat=roofmat, w=2.7, z=3.05, d=1.35, arch="Frame")
    arch_door(F, ds, 1.45, 2.6, mat="LychGate", frame="ChurchStoneDark", glazed=False, d=0.10)
    if porch:
        F.rect("ChurchStoneDark", ds - 1.55, ds + 1.55, 3.12, 3.34, 1.3, 1.5)
    if not tower:
        arched_window(F, ds, w * 0.28, h * 0.46, h * 0.76, glass="StainedGlass", frame="ChurchStoneDark", sill="ChurchStoneDark")
    else:
        # small lancet in the gable
        arched_window(F, ds, w * 0.16, h * 0.52, h * 0.80, glass="StainedGlass", frame="ChurchStoneDark", mull=False, band=0.2)
    # north gable end
    fn = fs["N"]
    if not chancel:
        arched_window(fn, w * 0.5, w * 0.42, h * 0.36, h * 0.72, glass="StainedGlass", frame="ChurchStoneDark", sill="ChurchStoneDark")
    if cross:
        b.obox("ChurchStoneDark", cx, cy, 0.22, 0.22, deg, h + rise, h + rise + 1.0, "ChurchStoneDark")
        b.obox("ChurchStoneDark", cx, cy, 0.72, 0.18, deg, h + rise + 0.62, h + rise + 0.82, "ChurchStoneDark")
    # chancel at the north end
    if chancel:
        cw, cd = w * 0.62, d * 0.30
        ch = h * 0.86
        ccy = d / 2 + cd / 2 - 0.12
        ccx, ccyw = lpt(cx, cy, deg, 0.0, ccy)
        b.mass(wall, rect_pts(ccx, ccyw, cw, cd, deg), 0, ch, roof=roofmat)
        b.gable(roofmat, wall, ccx, ccyw, cw, cd, deg, ch, rise * 0.72, ov=0.28)
        cf = b.faces(ccx, ccyw, cw, cd, deg)
        for key in ("E", "W"):
            g = cf[key]
            for i in range(2):
                arched_window(g, g.len * (i + 0.5) / 2, min(1.0, g.len * 0.3), ch * 0.36, ch * 0.68, glass="StainedGlass", frame="ChurchStoneDark", sill="ChurchStoneDark", band=0.2)
        arched_window(cf["N"], cw * 0.5, cw * 0.44, ch * 0.34, ch * 0.72, glass="StainedGlass", frame="ChurchStoneDark", sill="ChurchStoneDark", seg=10)
        if buttress:
            for s_ in (0.25 * cw, 0.75 * cw):
                for key in ("E", "W"):
                    cf[key].rect("ChurchStoneDark", s_ - 0.28, s_ + 0.28, 0, ch * 0.72, 0, 0.30)
    # tower
    if tower:
        tw = tower.get("size", 5.4)
        th = tower.get("h", 13.5)
        side = tower.get("side", -1)
        pos = tower.get("pos", "front")
        if pos == "front":
            lx = side * (w / 2 - tw / 2 - 0.55)
            ly = -d / 2 - tw / 2 + 0.22
        elif pos == "nw":
            lx = -w / 2 - tw / 2 + 0.5
            ly = d / 2 - tw / 2 - 0.4
        else:
            lx = w / 2 + tw / 2 - 0.5
            ly = d / 2 - tw / 2 - 0.4
        tx, ty = lpt(cx, cy, deg, lx, ly)
        q = rect_pts(tx, ty, tw, tw, deg)
        b.mass(wall, q, 0, th, roof=roofmat)
        b.ring("ChurchStoneDark", q, -0.14, 0.06, 0.03, 0.7)
        # string courses and parapet
        for zz in (th * 0.34, th * 0.58, th * 0.82):
            b.ring("ChurchStoneDark", q, -0.10, 0.10, zz, zz + 0.26)
        b.ring(wall, q, -0.18, 0.42, th, th + 0.42)
        spire_h = tower.get("spire", 0.0)
        tf = b.faces(tx, ty, tw, tw, deg)
        if spire_h:
            # corner pinnacles + octagonal spire
            for ox in (-1, 1):
                for oy in (-1, 1):
                    px, py = lpt(tx, ty, deg, ox * (tw / 2 - 0.28), oy * (tw / 2 - 0.28))
                    b.obox(wall, px, py, 0.56, 0.56, deg, th + 0.42, th + 1.35, "ChurchStoneDark")
                    ringp = [(px + 0.42 * math.cos(a), py + 0.42 * math.sin(a), th + 1.35) for a in (i * math.pi / 4 + math.radians(deg) for i in range(8))]
                    b.cone("ChurchStoneDark", ringp, (px, py, th + 2.25))
            rr = tw * 0.50
            ring = [(tx + rr * math.cos(a), ty + rr * math.sin(a), th + 0.42) for a in (i * math.pi / 4 + math.radians(deg) + math.pi / 8 for i in range(8))]
            b.loft("Lead", ring, [(tx + (px - tx) * 0.86, ty + (py - ty) * 0.86, th + 0.95) for px, py, _ in ring])
            b.cone(roofmat, [(tx + (px - tx) * 0.84, ty + (py - ty) * 0.84, th + 0.95) for px, py, _ in ring], (tx, ty, th + 0.95 + spire_h))
            b.obox("ClockGold", tx, ty, 0.12, 0.12, deg, th + 0.95 + spire_h - 0.2, th + 0.95 + spire_h + 0.75, "ClockGold")
            b.obox("ClockGold", tx, ty, 0.55, 0.10, deg, th + 0.95 + spire_h + 0.38, th + 0.95 + spire_h + 0.50, "ClockGold")
        else:
            battlements(b, tx, ty, tw, tw, deg, th + 0.42, mat=wall)
            # low pyramid roof behind the battlements
            ringp = [(tx + (tw * 0.36) * math.cos(a), ty + (tw * 0.36) * math.sin(a), th + 0.42) for a in (i * math.pi / 4 + math.radians(deg) for i in range(8))]
            b.cone(roofmat, ringp, (tx, ty, th + 1.7))
            if tower.get("pinnacles", True):
                for ox in (-1, 1):
                    for oy in (-1, 1):
                        px, py = lpt(tx, ty, deg, ox * (tw / 2 - 0.26), oy * (tw / 2 - 0.26))
                        b.obox(wall, px, py, 0.52, 0.52, deg, th + 0.42, th + 1.25, "ChurchStoneDark")
                        ringp = [(px + 0.36 * math.cos(a), py + 0.36 * math.sin(a), th + 1.25) for a in (i * math.pi / 4 + math.radians(deg) for i in range(8))]
                        b.cone("ChurchStoneDark", ringp, (px, py, th + 2.1))
        # belfry openings and clock on each face
        for key in ("S", "E", "W", "N"):
            g = tf[key]
            L = tw
            if bell:
                for xx in (L * 0.5,):
                    g.round(xx, 1.05, th - 3.5, th - 2.2, frame="ChurchStoneDark", glass="PubBlack", seg=6)
                    for k in range(4):
                        zz = th - 3.45 + k * 0.28
                        g.rect("ChurchStoneDark", xx - 0.5, xx + 0.5, zz, zz + 0.09, 0, 0.15)
            if clock and key in ("S", "E", "W") and tower.get("clock", True):
                clock_face(g, L * 0.5, th - 1.35, r=min(0.72, tw * 0.15))
            # corner buttresses
            for xx in (0.34, L - 0.34):
                g.rect("ChurchStoneDark", xx - 0.26, xx + 0.26, 0, th * 0.48, 0, 0.26)
                g.rect("ChurchStoneDark", xx - 0.26, xx + 0.26, th * 0.48, th * 0.50, 0, 0.14)
        # west / main door on the tower S face
        ts = tf["S"]
        arch_door(ts, tw * 0.5, 1.35, 2.55, mat="LychGate", frame="ChurchStoneDark", glazed=False, d=0.10)
        if tw >= 5.0:
            arched_window(ts, tw * 0.5, 0.95, th * 0.36, th * 0.50, glass="StainedGlass", frame="ChurchStoneDark", sill="ChurchStoneDark", band=0.18, d=0.09)
        b.ring("ChurchStoneDark", rect_pts(tx, ty, tw, tw, deg), -0.22, 0.10, 0.03, 0.65)
    if path:
        p0 = lpt(cx, cy, deg, 0.0, -d / 2 - 2.0) if not tower else lpt(cx, cy, deg, (tower.get("side", -1)) * (w / 2 - tower.get("size", 5.4) / 2 - 0.55), -d / 2 - tower.get("size", 5.4) - 1.2)
        p1 = lpt(cx, cy, deg, 0.0, -d / 2 - 11.0) if not tower else lpt(cx, cy, deg, (tower.get("side", -1)) * (w / 2 - tower.get("size", 5.4) / 2 - 0.55), -d / 2 - 9.0)
        b.path([p0, p1], 1.8, "Path", 0.065, 0.03)
    return fs


def headstone(b, x, y, deg, rg):
    mat = rg.pick(("GraveLight", "GraveLight", "GraveDark", "ChurchStone"))
    ww = rg.u(0.55, 0.82)
    hh = rg.u(0.72, 1.15)
    b.obox(mat, x, y, ww, 0.16, deg, 0.04, 0.16 + hh, mat)
    b.obox(mat, x, y, ww + 0.06, 0.22, deg, 0.04, 0.19, mat)
    if rg.ch(0.4):
        b.obox(mat, x, y, ww * 0.72, 0.18, deg, 0.16 + hh, 0.24 + hh, mat)
    return (x, y)


def graveyard(b, rg, x0, x1, y0, y1, n=20, exclude=(), deg=0.0, seed=0, spacing=1.9):
    """Scatter n headstones (in loose rows) inside a rect, avoiding excluded polygons and water."""
    out, tries = [], 0
    rows = max(2, int((y1 - y0) / (spacing * 1.45)))
    while len(out) < n and tries < n * 30:
        tries += 1
        x, y = rg.u(x0, x1), rg.u(y0, y1)
        if any(inpoly(x, y, q) for q in exclude):
            continue
        if any((x - ax) ** 2 + (y - ay) ** 2 < spacing ** 2 for ax, ay in out):
            continue
        if any(inpoly(px, py, b.o) is False for px, py in ((x, y),)):
            continue
        # keep off water
        if any(inpoly(x, y, wq) for wq in b.waters(minw=0.6, inside=False)):
            continue
        dg = deg + (rg.u(-8, 8) + 90 if (int(x * 7 + y * 13) % 3 == 0) else rg.u(-8, 8))
        headstone(b, x, y, dg, rg)
        out.append((x, y))
    return out


def hall_vent(b, x, y, w=0.9, d=0.6, h=0.6, deg=0.0, mat="ZincLight"):
    b.obox(mat, x, y, w, d, deg, 0, h, mat)


# --------------------------------------------------------------------------- allotments, bowling, bmx, playgrounds
CROPS = ("CropGreen", "CropLight", "CropBlue", "CropGold", "CropPurple", "CropStraw", "CropRed", "CropGreen", "CropLight")


def allotment_shed(b, x, y, deg, rg, mat="Timber", roofmat="Felt", w=1.9, d=1.3, h=2.05):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    b.obox(mat, x, y, w, d, deg, 0.05, h, mat)
    b.gable(roofmat, mat, x, y, w + 0.3, d + 0.3, deg, h, 0.55, ov=0.12)
    f = b.faces(x, y, w, d, deg)["S"] if rg.ch(0.5) else b.faces(x, y, w, d, deg)["N"]
    f.rect("ShedDoor" if "ShedDoor" in MATS else "BrownSign", f.len * 0.5 - 0.34, f.len * 0.5 + 0.34, 0.06, 1.75, 0, 0.05)
    f.rect("Frame", f.len * 0.5 - 0.4, f.len * 0.5 + 0.4, 1.75, 1.83, 0, 0.07)


def greenhouse(b, x, y, deg, w=2.6, d=1.7, h=1.95, frame="Frame", glass="ClearPlastic"):
    b.obox(glass, x, y, w, d, deg, 0.05, h, glass)
    # frame ribs
    for lx in (-w / 2, 0, w / 2):
        for ly in (-d / 2, d / 2):
            px, py = lpt(x, y, deg, lx, ly)
            b.obox(frame, px, py, 0.07, 0.07, deg, 0.04, h + 0.03)
    b.gable("ClearPlastic", None, x, y, w, d, deg, h, 0.55, ov=0.06)
    b.obox(frame, x, y, w + 0.12, 0.08, deg, h - 0.04, h + 0.04, frame)


def water_butt(b, x, y, deg=0.0, mat="Tank", r=0.42, h=0.95):
    ring = lambda rr, z: [(x + rr * math.cos(a), y + rr * math.sin(a), z) for a in (i * math.pi / 4 for i in range(8))]
    b.loft(mat, ring(r, 0.05), ring(r, h))
    b.loft("DarkFrame", ring(r * 1.04, h), ring(r * 0.3, h + 0.12))


def allotments(b, deg=0.0, cell=(5.8, 3.0), path_w=1.6, seed=1, hedge_border=True, sheds=0.34, greens=0.10, butts=0.16,
               crops=CROPS, compost=0.18, fence_h=0.0, trees=10, skip=(), beds_only=False, strip=0.55):
    """Allotment site laid out on a grid aligned to deg; returns the list of planted plot cells."""
    rg = Rng(int(seed) * 53 + 19)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    bx0, bx1, by0, by1 = b.bbox(0.0)
    corners = [lpt(bx0, by0, -deg, x, y) for x in [0] for y in [0]]
    # local extents of the plot outline
    lp = [lpt(0, 0, -deg, x, y) for x, y in b.o]
    lx0, lx1 = min(p[0] for p in lp), max(p[0] for p in lp)
    ly0, ly1 = min(p[1] for p in lp), max(p[1] for p in lp)
    cw, ch = cell
    spine_w = 2.0
    cols = int((lx1 - lx0 - 2.4 + path_w) // (cw + path_w))
    rows = int((ly1 - ly0 - 2.4 + path_w) // (ch + path_w))
    ox = (lx0 + lx1) / 2 - (cols * cw + (cols - 1) * path_w) / 2
    oy = (ly0 + ly1) / 2 - (rows * ch + (rows - 1) * path_w) / 2
    # boundary hedge
    if hedge_border:
        ins = safe_inset(b.o, 1.3)
        pts = ins + [ins[0]]
        hedge(b, pts, 1.0, 1.65, "Hedge", seed=seed)
    if fence_h:
        ins = safe_inset(b.o, 0.6)
        fence(b, ins + [ins[0]], h=fence_h, mat="DarkFrame", post_every=2.4)
    # spine paths
    cx_l, cy_l = (lx0 + lx1) / 2, (ly0 + ly1) / 2
    paths = []
    if cols >= 2:
        px_l = ox + (cols - 1) * (cw + path_w) + cw / 2 + path_w / 2
        a, c2 = lpt(0, 0, deg, (lx0 + lx1) / 2, ly0 + 1.0), lpt(0, 0, deg, (lx0 + lx1) / 2, ly1 - 1.0)
    if cols >= 2 and rows >= 1:
        # paths between columns
        for ci in range(cols - 1):
            x = ox + (ci + 1) * cw + ci * path_w + path_w / 2
            p0 = lpt(0, 0, deg, x, max(ly0 + 0.8, oy - 0.3))
            p1 = lpt(0, 0, deg, x, min(ly1 - 0.8, oy + rows * ch + (rows - 1) * path_w + 0.3))
            # clip ends to inside plot
            paths.append((p0, p1))
    for ri in range(rows - 1):
        y = oy + (ri + 1) * ch + ri * path_w + path_w / 2
        p0 = lpt(0, 0, deg, max(lx0 + 0.8, ox - 0.3), y)
        p1 = lpt(0, 0, deg, min(lx1 - 0.8, ox + cols * cw + (cols - 1) * path_w + 0.3), y)
        paths.append((p0, p1))
    for p0, p1 in paths:
        if all(inpoly(q[0], q[1], safe_inset(b.o, 0.3)) for q in (p0, p1)):
            b.path([p0, p1], path_w, "Path", 0.06, 0.025)
    cells = []
    for ri in range(rows):
        for ci in range(cols):
            if (ci, ri) in skip:
                continue
            lx = ox + ci * (cw + path_w) + cw / 2
            ly = oy + ri * (ch + path_w) + ch / 2
            # all four corners of the cell inside the plot with a small margin
            ok = True
            for oxx in (-cw / 2, cw / 2):
                for oyy in (-ch / 2, ch / 2):
                    wx, wy = lpt(0, 0, deg, lx + oxx * 0.94, ly + oyy * 0.94)
                    if not inpoly(wx, wy, b.o) or not inpoly(wx, wy, safe_inset(b.o, 0.7)):
                        ok = False
            if not ok:
                continue
            wx, wy = lpt(0, 0, deg, lx, ly)
            cells.append((wx, wy, ci, ri))
            # soil bed
            b.plane("Dirt" if rg.ch(0.5) else "Soil", rect_pts(wx, wy, cw, ch, deg), 0.056, 0.02)
            along_x = rg.ch(0.35)
            if along_x:
                nrow = max(2, int(cw / strip))
                for k in range(nrow):
                    oxx = -cw / 2 + 0.25 + (cw - 0.5) * (k + 0.5) / nrow
                    col = rg.pick(crops)
                    px, py = lpt(wx, wy, deg, oxx, 0)
                    b.obox(col if rg.ch(0.86) else "Soil", px, py, (cw - 0.5) / nrow * 0.74, ch - 0.34, deg, 0.056, rg.u(0.16, 0.32), col)
            else:
                nrow = max(1, int(ch / strip))
                for k in range(nrow):
                    oyy = -ch / 2 + 0.22 + (ch - 0.44) * (k + 0.5) / nrow
                    col = rg.pick(crops)
                    px, py = lpt(wx, wy, deg, 0, oyy)
                    b.obox(col if rg.ch(0.86) else "Soil", px, py, cw - 0.34, (ch - 0.44) / nrow * 0.74, deg, 0.056, rg.u(0.16, 0.32), col)
            # shed / greenhouse / butt / compost / water tank
            r = rg.r()
            corner = rg.choice_idx4() if hasattr(rg, "choice_idx4") else rg.i(0, 3)
            cxx = (-1 if corner in (0, 3) else 1) * (cw / 2 - 0.95)
            cyy = (-1 if corner in (0, 1) else 1) * (ch / 2 - 0.75)
            sx, sy = lpt(wx, wy, deg, cxx, cyy)
            if r < greens:
                greenhouse(b, sx, sy, deg + (90 if abs(cxx) < abs(cyy) else 0), w=min(2.5, cw - 1.3), d=1.55)
            elif r < greens + sheds:
                allotment_shed(b, sx, sy, deg + rg.pick((0, 90, 180, -90)), rg, mat=rg.pick(("Timber", "PaleRender", "BottleGreen", "Brown", "Grey")))
            elif r < greens + sheds + butts:
                water_butt(b, sx, sy, deg, "Tank")
            elif r < greens + sheds + butts + compost:
                px, py = lpt(wx, wy, deg, -cxx, cyy)
                for k in range(2):
                    qx, qy = lpt(px, py, deg, 0, (k - 0.5) * 0.95)
                    b.obox("Timber", qx, qy, 1.05, 0.9, deg, 0.05, 0.72, "Compost")
                    b.obox("Compost", qx, qy, 0.9, 0.76, deg, 0.72, 0.78, "Compost")
    # a few trees and water trough
    if trees:
        ex = [rect_pts(wx, wy, cw, ch, deg) for wx, wy, _, _ in cells]
        b.scatter_safe(trees, rg, kinds=("round", "birch", "tall"), h=(5.5, 8.5), r=(1.9, 2.7), margin=1.6, exclude=ex, seed=seed + 5)
    return cells


def bowling_club(b, cx=0.0, cy=0.0, deg=0.0, size=28.0, club=None, seed=1, rinks=6):
    """Bowling green in a ditch and timber surround with a clubhouse, flag and benches."""
    rg = Rng(int(seed) * 47 + 11)
    # surround paving / bank
    b.plane("Path", rect_pts(cx, cy, size + 3.6, size + 3.6, deg), 0.045, 0.025)
    b.plane("Ditch", rect_pts(cx, cy, size + 1.5, size + 1.5, deg), 0.056, 0.02)
    b.plane("BowlsGreen", rect_pts(cx, cy, size, size, deg), 0.064, 0.025)
    # rink dividers and boundary lines
    for i in range(1, rinks):
        o = -size / 2 + size * i / rinks
        a = lpt(cx, cy, deg, o, -size / 2 + 0.25)
        c_ = lpt(cx, cy, deg, o, size / 2 - 0.25)
        b.line(a[0], a[1], c_[0], c_[1], 0.09, 0.088, "Line")
    for sgn in (-1, 1):
        o = sgn * (size / 2 + 0.75)
        a = lpt(cx, cy, deg, -size / 2, o)
        c_ = lpt(cx, cy, deg, size / 2, o)
        b.line(a[0], a[1], c_[0], c_[1], 0.16, 0.075, "Timber")
    # timber edging boards at the ditch outer edge
    b.ring("Timber", rect_pts(cx, cy, size + 1.5, size + 1.5, deg), -0.12, 0.02, 0.05, 0.2)
    # flag pole
    fx, fy = lpt(cx, cy, deg, size / 2 - 1.5, size / 2 - 1.5)
    b.loft("Frame", [(fx + 0.05 * math.cos(i * 1.2566), fy + 0.05 * math.sin(i * 1.2566), 0.05) for i in range(5)],
           [(fx + 0.035 * math.cos(i * 1.2566), fy + 0.035 * math.sin(i * 1.2566), 5.4) for i in range(5)])
    b.obox("White", fx + 0.36, fy, 0.72, 0.03, deg, 4.65, 5.3, "White")
    # benches under the trees on two sides
    for s_ in (0.2, 0.5, 0.8):
        px, py = lpt(cx, cy, deg, (s_ - 0.5) * (size + 3.0), -size / 2 - 2.4)
        bench(b, px, py, deg + 180)
    for s_ in (0.3, 0.7):
        px, py = lpt(cx, cy, deg, -size / 2 - 2.4, (s_ - 0.5) * (size + 2.0))
        bench(b, px, py, deg + 90)
    for px, py in (lpt(cx, cy, deg, -size / 2 - 2.0, -size / 2 - 1.2), lpt(cx, cy, deg, size / 2 + 2.0, -size / 2 - 1.2)):
        bin_(b, px, py)
    for px, py in (lpt(cx, cy, deg, -size / 2 - 2.2, 0), lpt(cx, cy, deg, size / 2 + 2.2, 0), lpt(cx, cy, deg, 0, size / 2 + 2.2)):
        lamp(b, px, py, 4.0)
    # hedge round the outside
    ins = safe_inset(b.o, 0.9)
    hedge(b, ins + [ins[0]], 0.9, 1.5, "Hedge", seed=seed)
    for px, py in ((lpt(cx, cy, deg, -size / 2 - 4.4, size / 2 + 2), 8.5), (lpt(cx, cy, deg, size / 2 + 4.4, size / 2 - 3), 9.0),
                   (lpt(cx, cy, deg, -size / 2 - 4.2, -size / 2 + 4), 8.0)):
        if inpoly(px[0], px[1], b.o):
            tree(b, px[0], px[1], py, 2.5, rg.pick(("round", "tall", "birch")), seed=int(px[0] * 3 + px[1]))
    # clubhouse at a corner
    if club:
        ccx, ccy, cw, cd, cdeg = club
        convenience_store(b, ccx, ccy, cw, cd, cdeg, h=2.95, wall="CreamWall", roof="hip", rise=1.5, roofmat="Slate",
                          fascia="BottleGreen", z=2.15, top=2.85, door_frac=0.5, sign_h=0.34,
                          signs=[("BOWLING CLUB", "White", 0.5, 0.30, cw - 1.6)], posters=1, seed=seed + 3,
                          side_wins=True, flat=None, cornice="Stone")
        return None
    return None


def bmx_start_gate(b, x, y, deg, w=3.4, text="BMX"):
    """Start mound, gate with two posts and a lettered banner across the track; deg = travel direction."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    # mound
    ring = [(x + 2.3 * math.cos(a), y + 2.3 * math.sin(a), 0.06) for a in (i * math.pi / 6 for i in range(12))]
    b.cone("TrackDark", ring, (x, y, 1.25))
    # gate posts either side of the track
    for sg in (-1, 1):
        px, py = lpt(x, y, deg, sg * (w / 2 + 0.35), -2.2)
        b.obox("Frame", px, py, 0.16, 0.16, deg, 0.06, 2.75, "Frame")
    # banner (double sided)
    a = lpt(x, y, deg, -w / 2, -2.2)
    c_ = lpt(x, y, deg, w / 2, -2.2)
    for sgn in (0, 1):
        f = b.front(a, c_) if sgn == 0 else b.front(c_, a)
        f.rect("TrackWhite", 0, f.len, 2.1, 2.72, 0, 0.07)
        f.rect("PlayRed", 0, f.len, 2.1, 2.2, 0, 0.09)
        if text:
            sign_fit(f, f.len * 0.5, 2.41, 0.30, text, "PlayRed", 0.10, w=f.len - 0.4)


def bmx_bump(b, x, y, deg, length=2.8, width=1.5, h=0.55, mat="TrackLight"):
    """Tabletop / roller mound elongated along deg."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    ring = lambda rx, ry, z: [(x + rx * math.cos(a) * c - ry * math.sin(a) * s, y + rx * math.cos(a) * s + ry * math.sin(a) * c, z) for a in (i * math.pi / 5 for i in range(10))]
    b.loft(mat, ring(length / 2, width / 2, 0.06), ring(length / 2 * 0.62, width / 2 * 0.62, h))
    b.loft(mat, ring(length / 2 * 0.62, width / 2 * 0.62, h), ring(length / 2 * 0.42, width / 2 * 0.42, h + 0.02))


def bmx_berm(b, x, y, deg, r=2.2, h=0.85, mat="TrackLight"):
    ring = [(x + r * math.cos(a), y + r * math.sin(a), 0.06) for a in (i * math.pi / 6 for i in range(12))]
    b.cone(mat, ring, (x, y, h))


def bmx_track(b, loop, w=3.2, seed=1, bumps=(), gate=True, fence_plot=True, gate_idx=0):
    """Dirt BMX track along a closed loop of points with berms at the corners and tabletop bumps."""
    rg = Rng(int(seed) * 37 + 5)
    pts = loop + [loop[0]]
    b.path(pts, w, "Track", 0.06, 0.025)
    # darker worn centre line
    b.path(pts, w * 0.5, "TrackDark", 0.068, 0.012)
    n = len(loop)
    for i in range(n):
        a, p1, p2 = loop[i - 1], loop[i], loop[(i + 1) % n]
        v1 = (p1[0] - a[0], p1[1] - a[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*v1), math.hypot(*v2)
        if l1 < 0.1 or l2 < 0.1:
            continue
        cosang = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
        turn = math.degrees(math.acos(cosang))
        if turn > 28:
            # berm on the outside of the turn
            cross = v1[0] * v2[1] - v1[1] * v2[0]
            nx, ny = (v2[1] / l2, -v2[0] / l2)
            # outside of a left turn is to the right
            side = -1 if cross > 0 else 1
            bx, by = p1[0] + nx * side * (w * 0.42), p1[1] + ny * side * (w * 0.42)
            bmx_berm(b, bx, by, 0, r=w * 0.62 + turn * 0.008, h=min(1.15, 0.55 + turn * 0.008), mat=rg.pick(("TrackLight", "Track")))
    for (t, hh, ll) in bumps:
        # t: index of segment, fractional position along loop by cumulative length
        tot = sum(math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]) for q in zip(loop, loop[1:] + loop[:1]))
        d = t * tot
        for a, p1 in zip(loop, loop[1:] + loop[:1]):
            L = math.hypot(p1[0] - a[0], p1[1] - a[1])
            if d <= L:
                f = d / max(L, 1e-6)
                px, py = a[0] + (p1[0] - a[0]) * f, a[1] + (p1[1] - a[1]) * f
                bmx_bump(b, px, py, math.degrees(math.atan2(p1[1] - a[1], p1[0] - a[0])), length=ll, width=w * 0.76, h=hh)
                break
            d -= L
    if gate:
        px, py = loop[gate_idx]
        nx, ny = loop[(gate_idx + 1) % n]
        bmx_start_gate(b, px, py, math.degrees(math.atan2(ny - py, nx - px)), w=w)
    if fence_plot:
        ins = safe_inset(b.o, 0.7)
        fence(b, ins + [ins[0]], h=1.1, mat="DarkFrame", post_every=2.4)


# --------------------------------------------------------------------------- woodland, meadows, parks
def path_boxes(pts, pad):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.1:
            continue
        ang = math.atan2(by - ay, bx - ax)
        out.append(rect_pts((ax + bx) / 2, (ay + by) / 2, L + pad * 2, pad * 2.2, math.degrees(ang)))
    return out


def woodland(b, seed=1, n=95, kinds=("round", "tall", "birch", "round", "conifer", "tall"), h=(8.0, 13.0), r=(2.6, 4.0),
             rides=(), glades=(), shrubs=None, base="GrassDark", margin=2.0, region=None, mown_rides=True,
             ride_w=2.0, benches=3, lamps=2, extra_exclude=(), attempt=45, glade_flower=True, trees_on_rides=False):
    """Dense woodland with light rides, glades and understorey; rides and glades are excluded from scatter."""
    rg = Rng(int(seed) * 89 + 23)
    poly = region or b.o
    b.plane(base, poly, 0.035, 0.025)
    ex = list(extra_exclude)
    for rd in rides:
        if mown_rides:
            b.path(rd, ride_w, "Path", 0.06, 0.025)
        ex += path_boxes(rd, ride_w * 0.55 + 0.7)
    the_glades = []
    for g in glades:
        gx, gy, gw, gd, gdeg = g[:5]
        cols = g[5] if len(g) > 5 else ("FlowerBlue", "FlowerPurple", "FlowerWhite", "FlowerYellow")
        b.plane("GrassLight", rect_pts(gx, gy, gw, gd, gdeg), 0.052, 0.02)
        the_glades.append(rect_pts(gx, gy, gw, gd, gdeg))
        if glade_flower:
            flowerbed(b, gx, gy, gw * 0.72, gd * 0.72, gdeg, cols=cols, z=0.06, rng=rg, edge="GrassLight", n=max(14, int(gw * gd * 0.9)))
        ex.append(rect_pts(gx, gy, gw + 2.4, gd + 2.4, gdeg))
    n_con = sum(1 for k in kinds if k == "conifer")
    got = b.scatter_safe(n, rg, kinds=kinds, h=h, r=r, margin=margin, region=region, exclude=ex, seed=seed + 1, attempt=attempt)
    # canopy fill: a second pass of smaller trees between the big ones keeps the wood dense
    b.scatter_safe(max(4, n // 3), rg, kinds=("round", "birch", "shrub", "tall"), h=(4.0, 7.5), r=(1.8, 2.8), margin=margin, region=region,
                   exclude=ex + [rect_pts(x, y, 2.8, 2.8, 0) for x, y, _ in got], seed=seed + 77, attempt=25)
    if shrubs is None:
        shrubs = max(8, n // 3)
    if shrubs:
        b.scatter_safe(shrubs, rg, kinds=("shrub",), h=(1.5, 2.8), r=(1.3, 2.2), margin=1.6, region=region, exclude=ex, seed=seed + 333, attempt=25)
    # benches and lamps along the rides
    if rides:
        for i, rd in enumerate(rides[:max(1, benches)]):
            if len(rd) < 2:
                continue
            for j in range(max(1, benches // max(1, len(rides)))):
                t = (j + 0.5) / max(1, benches // max(1, len(rides)))
                k = min(len(rd) - 2, int(t * (len(rd) - 1)))
                a, c_ = rd[k], rd[k + 1]
                tt = t * (len(rd) - 1) - k
                px, py = a[0] + (c_[0] - a[0]) * tt, a[1] + (c_[1] - a[1]) * tt
                L = math.hypot(c_[0] - a[0], c_[1] - a[1])
                nx, ny = -(c_[1] - a[1]) / L, (c_[0] - a[0]) / L
                off = ride_w * 0.5 + 0.9
                bench(b, px + nx * off, py + ny * off, math.degrees(math.atan2(-nx, ny)))
                if j < lamps and len(rd) > 2:
                    lamp(b, px - nx * off, py - ny * off, 4.2)
                    if j == 0:
                        bin_(b, px - nx * (off + 0.9), py - ny * (off + 0.9))
    return got


def meadow(b, seed=1, base="Meadow", n_trees=16, kinds=("round", "tall", "birch"), h=(7.0, 10.5), r=(2.3, 3.2),
           paths=(), mown=(), patches=(), tree_margin=3.0, edge_trees=0, shrubs=6, flower_patches=True, region=None):
    """Wildflower meadow with mown paths, flower patches and sparse trees; edges can carry a tree belt."""
    rg = Rng(int(seed) * 73 + 31)
    poly = region or b.o
    b.plane(base, poly, 0.036, 0.025)
    for mw in mown:
        # mown strip: tuple (cx, cy, w, d, deg, mat)
        b.plane(mw[5] if len(mw) > 5 else "GrassLight", rect_pts(*mw[:5]), 0.05, 0.015)
    for pt_ in paths:
        b.path(pt_, 2.0, "Path", 0.064, 0.025)
    ex = []
    for (px, py, pw, pd, pdeg, cols) in patches:
        flowerbed(b, px, py, pw, pd, pdeg, cols=cols or ("FlowerYellow", "FlowerRed", "FlowerWhite", "FlowerPurple", "FlowerPink"), z=0.062, rng=rg, edge="Meadow", n=max(12, int(pw * pd * 1.1)))
        ex.append(rect_pts(px, py, pw + 0.8, pd + 0.8, pdeg))
    t = b.scatter_safe(n_trees, rg, kinds=kinds, h=h, r=r, margin=tree_margin, exclude=ex, seed=seed + 2, attempt=50)
    if edge_trees:
        # trees near the boundary of the plot, spaced along the inset outline
        ins = safe_inset(poly, 2.6)
        step = edge_trees if edge_trees > 3 else 7.0
        acc = 0.0
        for i in range(len(ins)):
            a, c_ = ins[i], ins[(i + 1) % len(ins)]
            L = math.hypot(c_[0] - a[0], c_[1] - a[1])
            d = max(0.0, step * rg.u(0.35, 0.6) - acc) if i == 0 else max(0.0, step - acc)
            while d < L:
                f = d / max(L, 1e-6)
                px, py = a[0] + (c_[0] - a[0]) * f + rg.u(-0.7, 0.7), a[1] + (c_[1] - a[1]) * f + rg.u(-0.7, 0.7)
                kd = rg.pick(kinds)
                if not any(inpoly(px, py, q) for q in ex):
                    b.tree(px, py, rg.u(*h) * 0.9, rg.u(*r) * 0.9, kd, tree_colour(rg, kd), seed + 500 + int(acc + d))
                d += step * rg.u(0.8, 1.25)
            acc = max(0.0, L - (d - step))
    if shrubs:
        b.scatter_safe(shrubs, rg, kinds=("shrub",), h=(1.4, 2.4), r=(1.2, 2.0), margin=1.8, exclude=ex, seed=seed + 9, attempt=25)
    return t


def scatter_furniture(b, rg, poly, n, margin=2.0, seed=0, exclude=(), clear=3.0):
    """n random points inside poly at least margin from its edges and clear of excluded polys."""
    if len(poly) < 3:
        return []
    bx0, bx1, by0, by1 = b.bbox(0, poly)
    edges = list(zip(poly, poly[1:] + poly[:1]))
    out, tries = [], 0
    while len(out) < n and tries < n * 50:
        tries += 1
        x, y = rg.u(bx0, bx1), rg.u(by0, by1)
        if not inpoly(x, y, poly):
            continue
        if any(_seg_dist(x, y, a, c_) < margin for a, c_ in edges):
            continue
        if any(inpoly(x, y, q) for q in exclude):
            continue
        if any((x - ax) ** 2 + (y - ay) ** 2 < clear ** 2 for ax, ay in out):
            continue
        out.append((x, y))
    return out


def pitch_pair(b, cx, cy, w=60.0, d=42.0, deg=0.0, mat="Pitch", margin=1.8, surround=None, line="Line"):
    """Football / rugby pitch with a darker surround apron and markings."""
    if surround:
        b.plane(surround, rect_pts(cx, cy, w + 4.0, d + 4.0, deg), 0.048, 0.03)
    sports_pitch(b, cx, cy, w, d, deg, mat=mat, line=line, z=0.062, margin=margin)


def tennis_courts(b, cx, cy, w=36.0, d=17.5, deg=0.0, cols=("CourtBlue", "CourtBlue"), fence_h=2.6, z=0.062):
    """Pair of tennis courts end to end in a fenced tarmac pad."""
    b.plane("CourtGrey", rect_pts(cx, cy, w + 5.0, d + 5.0, deg), z - 0.02, 0.03)
    n = len(cols)
    for i, col in enumerate(cols):
        ox = (i - (n - 1) / 2.0) * (w / n)
        px, py = lpt(cx, cy, deg, ox, 0)
        tennis_court(b, px, py, w / n - 1.2, d, deg, mat=col, z=z)
    if fence_h:
        q = rect_pts(cx, cy, w + 4.6, d + 4.6, deg)
        fence(b, q + [q[0]], h=fence_h, mat="DarkFrame", post_every=3.0, rails=(0.12, 0.5, 0.9))
