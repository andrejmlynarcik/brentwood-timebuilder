"""Greenwich town centre: the University of Greenwich Stockwell Street library and architecture
school (plot 2228825), St Alfege Church (2228688), the Old Royal Naval College campus (King
William Court landmark 2229057, plus Queen Mary, Queen Anne/Faculty of Music and adjacent courts),
and custom high-street shop, pub, cinema, theatre, hotel and brewery buildings.

References: Heneghan Peng Architects project pages and Open House/RIBA articles for Stockwell
Street; ornc.org, Trinity Laban and University of Greenwich pages for the ORNC buildings;
Google Street View and satellite views, January 2027 (reference only); Wikimedia Commons photos.

Usage: blender --background --python tools/blender/london/greenwich.py -- <raw folder> [ids...]
Then compress each lo_*.glb with gltf-transform optimize --compress meshopt into public/models,
run tools/blender/london/register.py, and update landmarks/photos/models/docs.
"""
import math
import os
import sys

import bpy
from shapely.geometry.polygon import orient

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from london_kit import GLOW, axes, base, export, outer, plan, plot_shape  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# landmark id -> (plot id, builder style)
LANDMARKS = {
    "stockwellstreet": (2228825, "stockwell"),
    "stalfege": (2228688, "stalfege"),
    "oldroyalnavalcollege": (2229057, "ornc_kw"),
}
# Additional ORNC / university courts as public building models keyed "#plot"
UNIVERSITY = {
    2229059: ("QUEEN MARY COURT", "ornc_qm"),
    2229058: ("QUEEN ANNE COURT", "ornc_qa"),
    2229055: ("DREADNOUGHT BUILDING", "ornc_b"),
    2229056: ("FACULTY OF MUSIC", "ornc_music"),
}
# High street buildings as public building models keyed "#plot"
HIGH_STREET = {
    2228687: ("GREENWICH PICTUREHOUSE", "cinema"),
    2228684: ("THE MITRE HOTEL", "pub"),
    2229060: ("THE TRAFALGAR TAVERN", "tavern"),
    2229046: ("THE OLD BREWERY", "brewery"),
    2229044: ("THE SHIP", "pub"),
    2228564: ("MARKS & SPENCER", "brick"),
    2228585: ("SUPERDRUG", "stucco"),
    2228534: ("SAINSBURY'S LOCAL", "brick"),
    2228575: ("ALDI", "modern"),
    2228623: ("BOOTS", "stucco"),
    2228624: ("PRET A MANGER", "brick"),
    2228670: ("OXFAM BOOKSHOP", "brick"),
    2228736: ("THE ADMIRAL HARDY", "tavern"),
    2228741: ("COACH AND HORSES", "pub"),
    2228746: ("BILL'S GREENWICH", "stucco"),
    2228802: ("BAR DU MUSEE", "brick"),
    2228763: ("SCREWFIX", "modern"),
    2228729: ("IBIS LONDON GREENWICH", "hotel"),
    2228843: ("EL ALQUIMISTA", "stucco"),
}


def bar(h, mat, a, b, half=0.05):
    ax, ay, az = a
    bx, by, bz = b
    dy, dz = by - ay, bz - az
    lyz = math.hypot(dy, dz) or 1.0
    py, pz = -dz / lyz * half, dy / lyz * half
    h.solid(mat, [
        (ax - half, ay - py, az - pz), (ax + half, ay - py, az - pz),
        (ax + half, ay + py, az + pz), (ax - half, ay + py, az + pz),
        (bx - half, by - py, bz - pz), (bx + half, by - py, bz - pz),
        (bx + half, by + py, bz + pz), (bx - half, by + py, bz + pz),
    ], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def board(h, w, s, z, high, word, mat="Board", letters="DarkBlue", d=0.18, most=None):
    if not word or w.len < 1.4:
        return
    wide = min(w.len - 0.5, most or (len(word) * high * 0.56 + 1.2))
    if wide < high * 1.5:
        return
    h.pane(mat, w, s - wide / 2, s + wide / 2, z, z + high, d)
    h.text(w, s, z + high * 0.2, high * 0.62, word, letters, d + 0.05, most=wide - 0.6)


def sash(h, w, s, z0, z1, wide=1.25, frame="Frame", glass="GlassDk", trim="Stone", d=0.07):
    h.pane(trim, w, s - wide / 2 - 0.16, s + wide / 2 + 0.16, z0 - 0.12, z1 + 0.22, d - 0.01)
    h.pane(frame, w, s - wide / 2, s + wide / 2, z0, z1, d)
    h.pane(glass, w, s - wide / 2 + 0.09, s + wide / 2 - 0.09, z0 + 0.1, z1 - 0.1, d + 0.02)
    h.pane(frame, w, s - 0.045, s + 0.045, z0 + 0.1, z1 - 0.1, d + 0.035)
    h.pane(frame, w, s - wide / 2 + 0.09, s + wide / 2 - 0.09, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04, d + 0.035)
    h.pane(trim, w, s - wide / 2 - 0.24, s + wide / 2 + 0.24, z0 - 0.22, z0 - 0.08, d + 0.06)


def classical(h, s, label, style):
    """Old Royal Naval College Baroque stone court: giant pilasters, stone surrounds, sash and
    arched windows, deep cornice, balustrade, pediment, lead roof and a small stone cupola."""
    p = orient(plan(s, least=0.25), 1.0)
    H = float(s.get("h") or 12.0)
    wall, trim = "Stone", "Cream"
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.0, 0.14)
        h.pane(trim, w, 0, w.len, 1.0, 1.22, 0.22)
        bay = max(2.2, min(4.2, w.len / max(2, round(w.len / 4.0))))
        nb = max(1, round(w.len / bay))
        # ground floor: arched Venetian windows with stone surrounds and keystones
        for i in range(nb):
            sc = (i + 0.5) * w.len / nb
            hw = min(1.05, bay * 0.30)
            h.pane(trim, w, sc - hw - 0.2, sc + hw + 0.2, 1.35, 4.35, 0.16)
            h.pane("StoneDk", w, sc - hw - 0.05, sc + hw + 0.05, 1.5, 4.2, 0.2)
            h.pane("GlassDk", w, sc - hw, sc - 0.06, 1.62, 4.05, 0.24)
            h.pane("GlassDk", w, sc + 0.06, sc + hw, 1.62, 4.05, 0.24)
            h.pane(trim, w, sc - 0.07, sc + 0.07, 1.6, 4.08, 0.28)
            h.pane(trim, w, sc - hw - 0.3, sc + hw + 0.3, 4.28, 4.55, 0.32)
            h.pane(trim, w, sc - 0.2, sc + 0.2, 4.55, 4.95, 0.36)
            h.pane(trim, w, sc - hw - 0.26, sc + hw + 0.26, 1.2, 1.4, 0.34)
        # upper storeys: sash windows between giant pilasters
        for z0, z1 in ((6.0, 8.2), (9.1, H - 1.3)):
            for i in range(nb):
                sc = (i + 0.5) * w.len / nb
                if z1 - z0 > 1.2:
                    sash(h, w, sc, z0, z1, wide=min(1.35, bay * 0.38), trim=trim)
        for i in range(nb + 1):
            s = w.len * i / nb
            if i in (0, nb):
                continue
            h.pane(trim, w, s - 0.42, s + 0.42, 1.22, H - 1.15, 0.42)
            h.pane("White", w, s - 0.52, s + 0.52, 1.18, 1.42, 0.52)
            h.pane("White", w, s - 0.54, s + 0.54, H - 1.42, H - 1.1, 0.55)
            h.pane(trim, w, s - 0.3, s + 0.3, H - 1.1, H - 0.7, 0.44)
        # deep cornice and balustraded parapet
        h.pane(trim, w, -0.15, w.len + 0.15, H - 1.1, H - 0.78, 0.5)
        h.pane("White", w, -0.32, w.len + 0.32, H - 0.78, H - 0.5, 0.72)
        h.pane(trim, w, -0.18, w.len + 0.18, H - 0.5, H - 0.26, 0.55)
        nb2 = max(2, round(w.len / 1.5))
        for i in range(nb2 + 1):
            s = w.len * i / nb2
            q = w.p(s, 0, 0)
            h.box("White", q[0] - 0.11, q[0] + 0.11, q[1] - 0.11, q[1] + 0.11, H - 0.26, H + 0.35)
        h.pane("White", w, 0, w.len, H + 0.28, H + 0.44, 0.2)
        h.pane("Trim", w, 0, w.len, H + 0.52, H + 0.7, 0.32)
    # pediment on the longest wall
    wmax = max(walls, key=lambda q: q.len)
    s0, s1 = wmax.len * 0.32, wmax.len * 0.68
    sc = (s0 + s1) / 2
    pts = [wmax.p(s0, H - 0.25, 0.6), wmax.p(sc, H + 2.7, 0.6), wmax.p(s1, H - 0.25, 0.6)]
    h.solid("Trim", [wmax.p(s0, H - 0.3, 0.45), wmax.p(s1, H - 0.3, 0.45), wmax.p(sc, H + 2.8, 0.45),
                     wmax.p(s0, H - 0.3, 0.72), wmax.p(s1, H - 0.3, 0.72), wmax.p(sc, H + 2.8, 0.72)],
            [(0, 1, 2), (3, 5, 4), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
    h.pane("Trim", wmax, s0, s1, H - 0.3, H - 0.08, 0.76)
    board(h, wmax, sc, H + 0.18, 0.52, label, mat="Stone", letters="StoneDk", d=0.8, most=min(s1 - s0 - 1.0, 10.0))
    # lead roof and small stone cupola
    h.lid("Lead", p, H + 0.15)
    c, u, L, W = axes(p)
    q = (c.x, c.y)
    ring = h.ngon(16, 2.4, q[0], q[1])
    h.prism(trim, ring, H + 0.2, H + 2.2)
    h.prism("White", h.ngon(16, 2.65, q[0], q[1]), H + 2.2, H + 2.45)
    for k in range(14):
        t0, t1 = 2 * math.pi * k / 14, 2 * math.pi * (k + 1) / 14
        h.face("Lead", [(q[0] + 2.5 * math.cos(t0), q[1] + 2.5 * math.sin(t0), H + 2.45),
                        (q[0] + 2.5 * math.cos(t1), q[1] + 2.5 * math.sin(t1), H + 2.45),
                        (q[0] + 0.15 * math.cos(t1), q[1] + 0.15 * math.sin(t1), H + 4.0),
                        (q[0] + 0.15 * math.cos(t0), q[1] + 0.15 * math.sin(t0), H + 4.0)], (0, 0, 1))
    h.box("Gold", q[0] - 0.12, q[0] + 0.12, q[1] - 0.12, q[1] + 0.12, H + 4.0, H + 5.1)


def stockwell(h, s):
    """University of Greenwich Stockwell Street Library and architecture school (Heneghan Peng,
    2014): a 5-storey limestone block with wide and narrow vertical bands, alternating stone
    fins and recessed glass bays, a porous shopfront ground floor, stepped roof terraces with
    green roofs and glass balustrades."""
    p = orient(plan(s, least=0.25), 1.0)
    H = 12.0
    h.shell("Limestone", p, 0, H)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.5:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 0.55, 0.12)
        nb = max(3, round(w.len / 4.6))
        bw = w.len / nb
        for i in range(nb):
            s0, s1 = i * bw, (i + 1) * bw
            mid = (s0 + s1) / 2
            # ground floor: shopfronts, cafe and entrances
            h.pane("Frame", w, s0 + 0.22, s1 - 0.22, 0.55, 3.5, 0.14)
            h.pane("ShopCool", w, s0 + 0.38, s1 - 0.38, 0.7, 3.25, 0.18)
            h.pane("Frame", w, mid - 0.07, mid + 0.07, 0.7, 3.25, 0.24)
            h.pane("Frame", w, s0 + 0.38, s1 - 0.38, 2.45, 2.58, 0.22)
            # narrow band of stone above the shopfronts
            h.pane("Limestone", w, s0, s1, 3.5, 4.15, 0.22)
            if i % 2 == 0:  # wide band: recessed glass bay above
                h.pane("GlassDk", w, s0 + 0.35, s1 - 0.35, 4.15, H - 1.0, 0.08)
                for k in range(3):
                    z0 = 4.2 + (H - 5.25) * k / 3
                    z1 = 4.2 + (H - 5.25) * (k + 1) / 3
                    h.pane("GlassBlue" if (k + i) % 2 else "ShopCool", w, s0 + 0.55, s1 - 0.55, z0 + 0.12, z1 - 0.18, 0.12)
                    h.pane("Frame", w, s0 + 0.35, s1 - 0.35, z1 - 0.18, z1 + 0.02, 0.18)
                for k in range(1, 4):
                    ss = s0 + 0.35 + (bw - 0.7) * k / 4
                    h.pane("Frame", w, ss - 0.06, ss + 0.06, 4.15, H - 1.0, 0.16)
                # angled stone fin at one side of the wide bay
                h.pane("Limestone", w, s0, s0 + 0.38, 4.15, H + 0.5, 0.55)
                h.pane("Limestone", w, s1 - 0.38, s1, 4.15, H + 0.5, 0.45)
            else:  # narrow band: limestone fin with slit windows
                h.pane("Limestone", w, s0 + 0.25, s1 - 0.25, 4.15, H + 0.5, 0.5)
                for k in range(3):
                    z0 = 5.0 + k * 2.3
                    h.pane("GlassDk", w, mid - 0.35, mid + 0.35, z0, z0 + 1.15, 0.56)
        # canted fins projecting from the facade
        for i in range(0, nb + 1, 2):
            ss = min(w.len - 0.05, max(0.05, i * bw))
            q0 = w.p(ss, 2.2, 0.25)
            q1 = w.p(ss + 0.18, 2.2, 0)
            q0b = w.p(ss, H + 0.35, 0.25)
            q1b = w.p(ss + 0.18, H + 0.35, 0)
            h.solid("Limestone", [(q0[0], q0[1], q0[2]), (q1[0], q1[1], q1[2]), (q1[0], q1[1], q1b[2]), (q0[0], q0[1], q0b[2]),
                                  (q0[0] + w.n.x * 0.45, q0[1] + w.n.y * 0.45, q0[2]),
                                  (q1[0] + w.n.x * 0.45, q1[1] + w.n.y * 0.45, q1[2]),
                                  (q1[0] + w.n.x * 0.45, q1[1] + w.n.y * 0.45, q1b[2]),
                                  (q0[0] + w.n.x * 0.45, q0[1] + w.n.y * 0.45, q0b[2])],
                    [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        h.pane("Limestone", w, -0.18, w.len + 0.18, H - 0.35, H + 0.75, 0.48)
        h.pane("Trim", w, -0.26, w.len + 0.26, H + 0.75, H + 0.95, 0.56)
    # roof: stepped terraces stepping down towards the rear and green roofs
    h.lid("Roof", p, H + 0.2)
    c, u, L, W = axes(p)
    th = math.atan2(u.y, u.x)
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = -uy, ux

    def fp(a, b, z=0.0):
        return (c.x + ux * a + vx * b, c.y + uy * a + vy * b, z)

    for k, (a0, a1, zz) in enumerate(((-L * 0.34, L * 0.10, H + 1.9), (-L * 0.10, L * 0.34, H + 1.1))):
        pts = [fp(a0, -W * 0.34, zz)[:2], fp(a1, -W * 0.34, zz)[:2], fp(a1, W * 0.34, zz)[:2], fp(a0, W * 0.34, zz)[:2]]
        from shapely.geometry import Polygon
        q = orient(Polygon(pts), 1.0)
        h.shell("Limestone", q, H, zz)
        h.lid("Grass" if k == 0 else "Meadow", q, zz + 0.05)
        for w in outer(h, q):
            if w.len > 2:
                h.pane("Limestone", w, 0, w.len, zz - 0.35, zz + 0.25, 0.28)
                h.pane("ShopCool", w, w.len * 0.2, w.len * 0.8, zz - 1.55, zz - 0.75, 0.14)
        # green beds, planters and glass balustrade on the terrace
        for bb in (-W * 0.22, W * 0.22):
            aa0, aa1 = a0 + 2.0, a1 - 2.0
            h.box("Grass", *[fp(aa0, bb, zz + 0.4)[0] - abs(ux) * 2.2][:1], fp(aa1, bb, zz + 0.4)[0] + abs(ux) * 2.2,
                  min(fp(aa0, bb, zz + 0.4)[1], fp(aa1, bb, zz + 0.4)[1]) - 1.0,
                  max(fp(aa0, bb, zz + 0.4)[1], fp(aa1, bb, zz + 0.4)[1]) + 1.0, zz + 0.05, zz + 0.35)
            for j in range(4):
                t = (j + 0.5) / 4
                q0 = fp(aa0 + (aa1 - aa0) * t, bb, zz + 0.35)
                h.box("Leaf" if j % 2 else "LeafLt", q0[0] - 0.7, q0[0] + 0.7, q0[1] - 0.7, q0[1] + 0.7, zz + 0.35, zz + 0.75)
        n = max(3, round((a1 - a0) / 2.4))
        for i in range(n + 1):
            aa = a0 + (a1 - a0) * i / n
            for sb in (-1, 1):
                q0 = fp(aa, sb * W * 0.34, zz + 0.05)
                bar(h, "Metal", q0, (q0[0], q0[1], zz + 1.05), 0.03)
        for sb in (-1, 1):
            qa, qb = fp(a0, sb * W * 0.34, zz + 1.05), fp(a1, sb * W * 0.34, zz + 1.05)
            bar(h, "Metal", qa, qb, 0.035)
    # roof lights and vents on the upper roof
    for (aa, bb) in ((-L * 0.16, 0.0), (L * 0.2, 0.0), (L * 0.02, W * 0.12)):
        q = fp(aa, bb, H + 1.95 if abs(aa) < L * 0.38 else H + 1.15)
        h.box("Frame", q[0] - 1.4, q[0] + 1.4, q[1] - 2.0, q[1] + 2.0, q[2], q[2] + 0.55)
        h.box("ShopCool", q[0] - 1.2, q[0] + 1.2, q[1] - 1.8, q[1] + 1.8, q[2] + 0.55, q[2] + 0.62)
    w = max(walls, key=lambda q: q.len)
    board(h, w, w.len * 0.5, 3.62, 0.56, "UNIVERSITY OF GREENWICH", mat="Board", letters="DarkBlue", d=0.3, most=min(w.len * 0.5, 13.0))
    board(h, w, w.len * 0.38, 4.45, 0.5, "STOCKWELL STREET", mat="Stone", letters="DarkBlue", d=0.34, most=min(w.len * 0.3, 9.0))


def stalfege(h, s):
    """St Alfege Church, Greenwich (Hawksmoor, 1712-1718): Portland stone nave and aisles, tall
    round-headed windows, balustraded parapet, pitched slate roof, pedimented west portico and
    a square stone tower with clock, belfry, balustrade, pinnacles and spire."""
    p = orient(plan(s, least=0.3), 1.0)
    c, u_vec, L, W = axes(p)
    th = math.atan2(u_vec.y, u_vec.x)
    ux, uy = math.cos(th), math.sin(th)
    vx, vy = -uy, ux

    def fp(a, b, z=0.0):
        return (c.x + ux * a + vx * b, c.y + uy * a + vy * b, z)

    H = 13.5
    # main nave block (slightly inset from the churchyard plot)
    nave = orient(plan(s, least=0.3).buffer(-0.8), 1.0) if False else p
    h.solid_block("Stone", nave, 0, H, top="Roof")
    walls = outer(h, nave)
    for w in walls:
        if w.len < 2.0:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.1, 0.15)
        h.pane("Cream", w, 0, w.len, 1.1, 1.35, 0.24)
        nb = max(2, round(w.len / 5.0))
        for i in range(nb):
            sc = (i + 0.5) * w.len / nb
            hw = min(1.0, w.len / nb * 0.25)
            h.pane("Cream", w, sc - hw - 0.22, sc + hw + 0.22, 3.0, 10.1, 0.16)
            h.pane("StoneDk", w, sc - hw - 0.04, sc + hw + 0.04, 3.2, 9.9, 0.2)
            h.pane("GlassDk", w, sc - hw, sc + hw, 3.35, 9.7, 0.24)
            h.pane("Frame", w, sc - 0.05, sc + 0.05, 3.35, 9.7, 0.27)
            for zz in (5.4, 7.4):
                h.pane("Frame", w, sc - hw, sc + hw, zz - 0.045, zz + 0.045, 0.27)
            h.pane("Cream", w, sc - hw - 0.32, sc + hw + 0.32, 2.78, 3.02, 0.3)
            h.pane("Cream", w, sc - 0.26, sc + 0.26, 9.72, 10.2, 0.36)
        # giant pilasters, cornice and balustrade
        for i in range(nb + 1):
            s = w.len * i / nb
            h.pane("Cream", w, max(0.0, s - 0.3), min(w.len, s + 0.3), 1.35, 11.9, 0.34)
            h.pane("White", w, max(0.0, s - 0.38), min(w.len, s + 0.38), 1.3, 1.55, 0.42)
        h.pane("Cream", w, -0.2, w.len + 0.2, 11.7, 12.2, 0.55)
        h.pane("White", w, -0.36, w.len + 0.36, 12.2, 12.55, 0.78)
        h.pane("Cream", w, -0.2, w.len + 0.2, 12.55, 12.85, 0.55)
        for i in range(max(2, round(w.len / 1.4)) + 1):
            s = w.len * i / max(2, round(w.len / 1.4))
            q = w.p(s, 0, 0)
            h.box("White", q[0] - 0.1, q[0] + 0.1, q[1] - 0.1, q[1] + 0.1, 12.85, 13.55)
        h.pane("White", w, 0, w.len, 13.45, 13.62, 0.22)
    # pitched slate roof over the nave, built along u
    ridge_z = H + 4.2
    a0, a1 = -L * 0.48, L * 0.48
    bw = W * 0.47
    h.face("Slate", [fp(a0, -bw, H + 0.1), fp(a1, -bw, H + 0.1), fp(a1, 0, ridge_z), fp(a0, 0, ridge_z)], (0, 0, 1))
    h.face("Slate", [fp(a0, 0, ridge_z), fp(a1, 0, ridge_z), fp(a1, bw, H + 0.1), fp(a0, bw, H + 0.1)], (0, 0, 1))
    bar(h, "Lead", fp(a0, 0, ridge_z), fp(a1, 0, ridge_z), 0.1)
    # west tower at one end (a = -L*0.36), rising high above the roof
    ta = -L * 0.34
    tb = 0.0
    tw = min(6.2, W * 0.5)
    t0, t1 = ta - tw / 2, ta + tw / 2
    from shapely.geometry import Polygon
    tpoly = orient(Polygon([fp(t0, tb - tw / 2, 0)[:2], fp(t1, tb - tw / 2, 0)[:2], fp(t1, tb + tw / 2, 0)[:2], fp(t0, tb + tw / 2, 0)[:2]]), 1.0)
    TH = 19.0
    h.shell("Stone", tpoly, 0, TH)
    h.lid("Roof", tpoly, TH + 0.1)
    for w in outer(h, tpoly):
        if w.len < 2.0:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 1.2, 0.14)
        for zz, hh in ((2.0, 5.5), (9.0, 5.5)):
            h.pane("Cream", w, w.len / 2 - 0.9, w.len / 2 + 0.9, zz, zz + hh, 0.14)
            h.pane("StoneDk", w, w.len / 2 - 0.72, w.len / 2 + 0.72, zz + 0.15, zz + hh - 0.15, 0.18)
            h.pane("GlassDk", w, w.len / 2 - 0.64, w.len / 2 + 0.64, zz + 0.28, zz + hh - 0.28, 0.21)
            for k in range(1, 4):
                ss = w.len / 2 - 0.64 + 1.28 * k / 4
                h.pane("Frame", w, ss - 0.045, ss + 0.045, zz + 0.28, zz + hh - 0.28, 0.24)
        # clock stage
        q = w.p(w.len / 2, 0, 0)
        h.pane("Cream", w, w.len / 2 - 0.95, w.len / 2 + 0.95, 15.3, 17.2, 0.14)
        h.pane("Board", w, w.len / 2 - 0.72, w.len / 2 + 0.72, 15.55, 16.95, 0.18)
        h.pane("Navy", w, w.len / 2 - 0.55, w.len / 2 + 0.55, 15.72, 16.78, 0.22)
        h.pane("Gold", w, w.len / 2 - 0.05, w.len / 2 + 0.05, 15.72, 16.6, 0.24)
        h.pane("Gold", w, w.len / 2 - 0.05, w.len / 2 + 0.35, 16.05, 16.15, 0.24)
        # belfry louvres
        h.pane("Cream", w, w.len / 2 - 0.85, w.len / 2 + 0.85, 17.4, TH - 0.6, 0.16)
        h.pane("Dark", w, w.len / 2 - 0.65, w.len / 2 + 0.65, 17.55, TH - 0.75, 0.2)
        for k in range(5):
            zz = 17.65 + k * 0.75
            h.pane("Frame", w, w.len / 2 - 0.65, w.len / 2 + 0.65, zz, zz + 0.16, 0.26)
        h.pane("Cream", w, -0.18, w.len + 0.18, TH - 0.5, TH - 0.2, 0.42)
        h.pane("White", w, -0.32, w.len + 0.32, TH - 0.2, TH + 0.12, 0.62)
    # balustrade and corner pinnacles, then octagonal stone spire with weathervane
    for da in (t0 + 0.45, t1 - 0.45):
        for db in (tb - tw / 2 + 0.45, tb + tw / 2 - 0.45):
            q = fp(da, db, TH + 0.1)
            h.box("Stone", q[0] - 0.42, q[0] + 0.42, q[1] - 0.42, q[1] + 0.42, TH + 0.1, TH + 1.25)
            h.box("Trim", q[0] - 0.5, q[0] + 0.5, q[1] - 0.5, q[1] + 0.5, TH + 1.25, TH + 1.4)
            h.box("White", q[0] - 0.28, q[0] + 0.28, q[1] - 0.28, q[1] + 0.28, TH + 1.4, TH + 2.3)
        for k in range(6):
            q = fp(t0 + 0.2 + (t1 - t0 - 0.4) * k / 5, 0, TH + 0.1)
        # balusters along the two visible sides via short posts
    tc = fp(ta, tb, 0)
    base_ring = h.ngon(8, tw * 0.36, tc[0], tc[1])
    h.prism("Stone", base_ring, TH + 0.1, TH + 1.6)
    apex = fp(ta, tb, TH + 13.5)
    for k in range(8):
        x0, y0 = base_ring[k]
        x1, y1 = base_ring[(k + 1) % 8]
        h.face("Stone", [(x0, y0, TH + 1.6), (x1, y1, TH + 1.6), (apex[0], apex[1], apex[2])], (0, 0, 1))
        bar(h, "Cream", (x0, y0, TH + 1.6), apex, 0.1)
    bar(h, "Gold", apex, (apex[0], apex[1], apex[2] + 1.6), 0.05)
    bar(h, "Gold", (apex[0] - 0.55, apex[1], apex[2] + 1.1), (apex[0] + 0.55, apex[1], apex[2] + 1.1), 0.04)
    bar(h, "Gold", (apex[0], apex[1] - 0.55, apex[2] + 1.1), (apex[0], apex[1] + 0.55, apex[2] + 1.1), 0.04)
    # portico on the south long side (facing the churchyard): four columns and pediment
    wl = [w for w in walls if w.n.x * vx + w.n.y * vy < -0.7]
    if wl:
        w = max(wl, key=lambda q: q.len)
        sc = w.len * 0.5
        for k in range(4):
            s = sc - 3.0 + 2.0 * k
            p0 = w.p(s, 2.2, 2.2)
            h.box("White", p0[0] - 0.26, p0[0] + 0.26, p0[1] - 0.26, p0[1] + 0.26, 0, 8.2)
            h.box("Cream", p0[0] - 0.36, p0[0] + 0.36, p0[1] - 0.36, p0[1] + 0.36, 8.2, 8.55)
        h.pane("White", w, sc - 3.5, sc + 3.5, 8.55, 8.95, 0.9)
        h.pane("Cream", w, sc - 3.1, sc + 3.1, 0.0, 0.45, 0.9)


def highstreet(h, s, label, style):
    """Georgian/Victorian Greenwich high-street building: brick, stucco or modern frontage,
    detailed shopfront with fascia and sign, upper sash windows, cornice, pitched slate roof
    with chimneys. Special styles for the theatre, cinema, pubs, brewery and hotel."""
    p = orient(plan(s, least=0.25), 1.0)
    H = float(s.get("h") or 9.0)
    wall = {"brick": "Brick", "stucco": "Cream", "pub": "BrickDk", "tavern": "White", "theatre": "Brick",
            "cinema": "Cream", "brewery": "Yellow", "modern": "StoneDk", "hotel": "Brick"}.get(style, "Brick")
    trim = "Cream" if wall in ("Brick", "BrickDk", "Yellow") else "White"
    board_mat, letters = ("Board", "DarkBlue")
    if style in ("pub", "tavern"):
        board_mat, letters, wall = "DarkBlue", "Gold", ("White" if style == "tavern" else "BrickDk")
    if style == "theatre":
        board_mat, letters = "Navy", "White"
    if style == "modern":
        wall, trim = "StoneDk", "White"
    h.shell(wall, p, 0, H)
    walls = outer(h, p)
    for w in walls:
        if w.len < 1.6:
            continue
        h.pane("StoneDk", w, 0, w.len, 0, 0.5, 0.12)
        if style in ("cinema", "modern", "hotel"):
            # ground floor large glazed frontage
            h.pane("Frame", w, 0.2, w.len - 0.2, 0.5, 3.5, 0.14)
            h.pane("ShopCool", w, 0.36, w.len - 0.36, 0.62, 3.25, 0.18)
            nb = max(2, round(w.len / 2.6))
            for i in range(nb + 1):
                ss = 0.36 + (w.len - 0.72) * i / nb
                h.pane("Frame", w, max(0.2, ss - 0.07), min(w.len - 0.2, ss + 0.07), 0.6, 3.3, 0.23)
            h.pane("Frame", w, 0.36, w.len - 0.36, 2.35, 2.48, 0.22)
        else:
            # traditional shopfront: stall riser, big window, door, fascia
            n = max(1, round(w.len / 4.2))
            for i in range(n):
                a = w.len * i / n + 0.35
                b = w.len * (i + 1) / n - 0.35
                mid = (a + b) / 2
                h.pane("Frame", w, a - 0.1, b + 0.1, 0.5, 3.35, 0.15)
                h.pane("Plinth" if wall != "White" else "StoneDk", w, a, b, 0.55, 1.05, 0.18)
                h.pane("ShopCool", w, a + 0.12, b - 0.12, 1.05, 3.1, 0.2)
                h.pane("Frame", w, mid - 0.06, mid + 0.06, 1.05, 3.1, 0.25)
                h.pane("Frame", w, a + 0.12, b - 0.12, 2.55, 2.66, 0.23)
                # recessed door on one side of each bay
                dx = a + (b - a) * 0.22
                h.pane("Frame", w, dx - 0.55, dx + 0.55, 0.55, 3.1, 0.22)
                h.pane("Shop" if style not in ("tavern", "pub") else "WoodDk", w, dx - 0.43, dx + 0.43, 0.62, 2.95, 0.26)
                h.pane("Gold", w, dx + 0.28, dx + 0.36, 1.45, 1.6, 0.29)
            # fascia board and sign
            h.pane(board_mat, w, 0.3, w.len - 0.3, 3.35, 4.1, 0.26)
            h.pane("Frame", w, 0.22, w.len - 0.22, 4.08, 4.18, 0.3)
            if w.len > len(label) * 0.28 + 1.0:
                h.text(w, w.len / 2, 3.48, 0.46, label, letters, 0.31, most=w.len - 0.9)
            if style in ("pub", "tavern", "cinema", "theatre"):
                for i in range(n):
                    if i % 2 == 0:
                        a = w.len * i / n + 0.4
                        b = w.len * (i + 1) / n - 0.4
                        h.pane("Awning", w, a, b, 3.05, 3.3, 0.62)
        # upper floors
        floors = max(0, round((H - 4.3) / 3.0))
        nb = max(2, round(w.len / 2.8))
        if style in ("cinema",):
            # Picturehouse: vertical decorative fin and large glazed bays
            nb = max(2, round(w.len / 3.4))
        if style in ("modern", "hotel"):
            nf = max(2, round((H - 4.2) / 2.8))
            for f in range(nf):
                z0 = 4.3 + (H - 4.3) * f / nf + 0.25
                z1 = 4.3 + (H - 4.3) * (f + 1) / nf - 0.35
                for i in range(nb):
                    sc = (i + 0.5) * w.len / nb
                    h.pane("GlassDk", w, sc - w.len / nb * 0.36, sc + w.len / nb * 0.36, z0, z1, 0.1)
                    h.pane("ShopCool" if (f + i) % 3 == 0 else "GlassBlue", w, sc - w.len / nb * 0.32, sc + w.len / nb * 0.32, z0 + 0.08, z1 - 0.08, 0.13)
                    h.pane("Frame", w, sc - 0.05, sc + 0.05, z0, z1, 0.16)
                h.pane("Frame", w, 0, w.len, z0 - 0.16, z0 + 0.02, 0.16)
        else:
            for f in range(max(1, floors)):
                z0 = 4.45 + f * (H - 4.45) / max(1, floors) + 0.45
                z1 = 4.45 + (f + 1) * (H - 4.45) / max(1, floors) - 0.45
                if z1 - z0 < 0.7:
                    continue
                for i in range(nb):
                    sc = (i + 0.5) * w.len / nb
                    sash(h, w, sc, z0, z1, wide=min(1.25, w.len / nb * 0.46), trim=trim, glass="GlassDk")
            for i in range(nb + 1):
                ss = min(w.len - 0.04, max(0.04, w.len * i / nb))
                h.pane(trim, w, ss - 0.11, ss + 0.11, 4.18, H + 0.2, 0.2)
        # cornice, eaves and parapet
        h.pane(trim, w, -0.14, w.len + 0.14, H - 0.62, H - 0.3, 0.46)
        h.pane("White", w, -0.26, w.len + 0.26, H - 0.3, H - 0.08, 0.62)
        h.pane(trim, w, -0.12, w.len + 0.12, H - 0.08, H + 0.22, 0.4)
        if style == "cinema":
            # decorative vertical blade sign
            sc = w.len / 2
            h.pane("Navy", w, sc - 0.45, sc + 0.45, H - 0.5, H + 2.8, 0.75)
            h.pane("SignRed", w, sc - 0.33, sc + 0.33, H - 0.25, H + 2.6, 0.8)
    # roof: flat or pitched slate depending on style
    c, u, L, W = axes(p)
    if style in ("modern", "hotel"):
        h.lid("Roof", p, H + 0.2)
        h.ring(trim, list(p.exterior.coords)[:-1], 0, 0.25, H + 0.05, H + 0.65)
        for k in range(3):
            q = (c.x + (k - 1) * L * 0.26, c.y + (k - 1) * W * 0.1)
            h.box("Duct" if k % 2 else "Vent", q[0] - 1.4, q[0] + 1.4, q[1] - 1.0, q[1] + 1.0, H + 0.2, H + 1.15)
    else:
        h.roof("Slate", p, H + 0.2, slope=0.85, eaves=0.45, wall=wall, top="Slate")
        # chimneys on the ridge
        th = math.atan2(u.y, u.x)
        ux, uy = math.cos(th), math.sin(th)
        vx, vy = -uy, ux
        for (aa, bb) in ((-L * 0.28, W * 0.12), (L * 0.26, -W * 0.12)):
            q = (c.x + ux * aa + vx * bb, c.y + uy * aa + vy * bb)
            h.box(wall, q[0] - 0.55, q[0] + 0.55, q[1] - 0.55, q[1] + 0.55, H + 0.2, H + 3.0)
            h.box("Cream", q[0] - 0.65, q[0] + 0.65, q[1] - 0.65, q[1] + 0.65, H + 3.0, H + 3.2)
            for dx in (-0.3, 0.3):
                h.box("Terracotta", q[0] + dx - 0.16, q[0] + dx + 0.16, q[1] - 0.16, q[1] + 0.16, H + 3.2, H + 3.85)
    if style == "theatre":
        # glazed projecting foyer and canopy
        w = max(walls, key=lambda q: q.len)
        sc = w.len * 0.5
        h.pane("Navy", w, sc - 5.0, sc + 5.0, 0.4, 4.25, 1.8)
        h.pane("ShopCool", w, sc - 4.7, sc + 4.7, 0.6, 3.95, 1.86)
        for k in range(1, 6):
            ss = sc - 4.7 + 9.4 * k / 6
            h.pane("Frame", w, ss - 0.07, ss + 0.07, 0.6, 4.0, 1.92)
        h.pane("Board", w, sc - 5.1, sc + 5.1, 4.25, 5.0, 1.95)
        h.text(w, sc, 4.36, 0.52, label, "White", 2.02, most=9.2)
    if style == "brewery":
        # industrial arched windows overlay on ground floor
        for w in walls:
            if w.len < 4:
                continue
            n = max(2, round(w.len / 3.2))
            for i in range(n):
                sc = (i + 0.5) * w.len / n
                h.pane("Frame", w, sc - 0.9, sc + 0.9, 1.0, 3.55, 0.22)
                h.pane("GlassDk", w, sc - 0.76, sc + 0.76, 1.15, 3.4, 0.26)
                h.pane("Frame", w, sc - 0.05, sc + 0.05, 1.15, 3.4, 0.3)


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    extras = dict(Limestone="e5dece", Granite="b7ae9c", Grass="5f8a4e", Meadow="7a9b58")
    jobs = []
    for lid, (pid, style) in LANDMARKS.items():
        jobs.append((lid, pid, style, f"lo_{lid}"))
    for pid, (name, style) in UNIVERSITY.items():
        jobs.append((f"pub_{pid}", pid, style, f"lo_pub_{pid}"))
    for pid, (name, style) in HIGH_STREET.items():
        jobs.append((f"pub_{pid}", pid, style, f"lo_pub_{pid}"))
    for key, pid, style, basename in jobs:
        if ONLY and key not in ONLY and str(pid) not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        h = base(**extras)
        print("#", key, pid, style)
        try:
            if style == "stockwell":
                stockwell(h, s)
            elif style == "stalfege":
                stalfege(h, s)
            elif style.startswith("ornc"):
                classical(h, s, s.get("n") or (UNIVERSITY.get(pid, ("OLD ROYAL NAVAL COLLEGE",))[0]), style)
            else:
                highstreet(h, s, s.get("n") or HIGH_STREET.get(pid, ("SHOP",))[0], style)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", key)
            continue
        export(h, basename, s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
