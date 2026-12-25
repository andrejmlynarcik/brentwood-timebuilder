"""Street-line helpers and the standard shop-unit builder for Billericay High Street (build_billericayhs.py)."""
import math
from rw2_core import *
from rw2_core import roof as _roof

MATS.update({
    "YellowBrick": G(.52, .39, .14, .9), "PaleRender": G(.60, .60, .58, .9), "CreamRender": G(.72, .68, .58, .9),
    "Sand": G(.55, .49, .39, .9), "Teal": G(.03, .24, .23, .55), "TealLight": G(.22, .48, .46, .5),
    "BottleGreen": G(.03, .19, .11, .5), "SkyBlue": G(.10, .30, .62, .6), "AwningRed": G(.45, .02, .02, .7),
    "Zinc": G(.42, .46, .48, .5, .4), "SlateGrey": G(.17, .19, .22, .8), "BrownSign": G(.11, .06, .04, .5),
    "Lilac": G(.42, .30, .52, .5), "Rose": G(.62, .16, .34, .6), "Gold": G(.62, .42, .10, .4, .5),
    "ShopRed": G(.52, .03, .04, .5), "Timber": G(.15, .075, .035), "Leaf": G(.05, .20, .045), "Flower": G(.58, .10, .16),
    "Lamp": G(.93, .80, .48, .35), "BrownBrick": G(.22, .12, .075), "CreamBrick": G(.60, .50, .34), "Lead": G(.27, .30, .32, .55),
    "Dress": G(.82, .80, .76, .85), "Denim": G(.06, .12, .22, .8), "DarkGreen": G(.02, .09, .05, .6), "PaleYellow": G(.72, .64, .40, .85),
    "Aqua": G(.20, .49, .55, .5), "Blush": G(.72, .45, .47, .8),
})

# OSM "High Street" centreline, metres east / north of (0.4170, 51.6245).
LINE = [[-68.9, -259.4], [-60.5, -238.9], [-58.7, -228.2], [-58.2, -222.5], [-54.6, -185.1], [-53.7, -172.2], [-53.2, -155.6], [-53.2, -96.8],
        [-52.1, -68.1], [-50.8, -58.6], [-48.6, -47.7], [-39.9, -24], [-32.8, -9.6], [-23.4, 5.8], [4.2, 51.1], [27.9, 86.3], [41.4, 107.4],
        [46.9, 115.8], [61.2, 144.7], [86.3, 192.9], [90.4, 201.9], [125.9, 274.9], [127.4, 278.1], [151.5, 329.5], [154.4, 346.7],
        [154.8, 350.5], [158.3, 365.6], [164.2, 396.5], [168.5, 412.8]]
_LON0, _LAT0, _KX, _KY = .4170, 51.6245, 69200, 111250
_SEG, _acc = [], 0.0
for _a, _b in zip(LINE, LINE[1:]):
    _L = math.hypot(_b[0] - _a[0], _b[1] - _a[1])
    _SEG.append((_a[0], _a[1], (_b[0] - _a[0]) / _L, (_b[1] - _a[1]) / _L, _L, _acc))
    _acc += _L
STREET_LEN = _acc


def seg_dist(x, y):
    """(distance, s along the street, side, street ux, uy) of the nearest centreline point."""
    best = None
    for ax, ay, ux, uy, L, s0 in _SEG:
        t = max(0.0, min(L, (x - ax) * ux + (y - ay) * uy))
        px, py = ax + ux * t, ay + uy * t
        d = math.hypot(x - px, y - py)
        if best is None or d < best[0]:
            best = (d, s0 + t, 1 if (ux * (y - py) - uy * (x - px)) > 0 else -1, ux, uy)
    return best


def plot_s(pid):
    """Approximate street station (m) and side (L / R) of a plot centroid."""
    from rf_core import PLOTS
    lon, lat = PLOTS[pid]["c"]
    d, s, side, ux, uy = seg_dist((lon - _LON0) * _KX, (lat - _LAT0) * _KY)
    return s, side


def fpick(b):
    """Outline edge whose midpoint faces the street: long, parallel to the road and near it."""
    lon, lat = b.anchor[1], b.anchor[0]
    ox, oy = (lon - _LON0) * _KX, (lat - _LAT0) * _KY
    q, m, best = b.o, len(b.o), None
    for i in range(m):
        a, c = q[i], q[(i + 1) % m]
        L = math.hypot(c[0] - a[0], c[1] - a[1])
        if L < 1.2:
            continue
        d, s, side, ux, uy = seg_dist((a[0] + c[0]) / 2 + ox, (a[1] + c[1]) / 2 + oy)
        par = abs(((c[0] - a[0]) * ux + (c[1] - a[1]) * uy) / L)
        if par < 0.75:
            continue
        score = d - 0.5 * L
        if best is None or score < best[0]:
            best = (score, i)
    if best is None:
        return max(range(m), key=lambda i: math.hypot(q[(i + 1) % m][0] - q[i][0], q[(i + 1) % m][1] - q[i][1]))
    return best[1]


def F(b, edge=None):
    """Street-facing facade Front of plot b (optionally on a given outline edge index)."""
    f = E(b, fpick(b) if edge is None else edge)
    f.i = fpick(b) if edge is None else edge
    return f


def _words(words, tcol, th):
    if not words:
        return []
    if isinstance(words, str):
        words = [(words, tcol, th, .5)]
    return [(w[0], w[1], w[2], w[3], w[4] if len(w) > 4 else None) for w in words]


def sign_words(f, words, W, z, top, tcol="White", th=.34, tw=None, d=.235):
    """Lettering on a fascia band between heights z and top; words: [(text, colour, height, centre fraction[, material])]."""
    for wd, col, hh, cx, mt in _words(words, tcol, th):
        text(f, cx * W, (z + top) / 2 - hh * .48, hh, wd, mt or col, d, tw)


def std(b, mat="Red", h=7.2, up=None, k=None, roof="flat", rmat="Slate", rise=2.6, hl=0, hr=0, par=.45, cope="Stone", zup=3.05,
        n=2, w=1.2, fl=((4.5, 6.0),), fr="Frame", sill="Stone", head=None, glass="Glass", fr2=None, sn=None, v=1, hb=0, t=.09,
        sign="DarkFrame", words=None, tcol="White", th=.34, tw=None, z=2.9, top=3.6, awn=None, pil=None, door=.5, sfr=None,
        shop=True, s0m=.1, s1m=.1, d=.2, edge=None, ring=True, bands=(), rear=True, rmat_rear=None, shopd=None,
        dormers=(), _f=None, _part=None, **wk):
    """Standard shop unit on the street edge of plot b (or a slice of it).

    roof: "flat" (parapet + coping), "gable" (ridge along the street), "hip", "mansard".  fl: (z0, z1) window rows.
    words: lettering on the fascia (see sign_words).  awn: awning material.  sfr: shopfront frame material.
    dormers: (centre fraction, width, z base, height, wall material, window width) on a pitched roof.
    """
    f = _f if _f is not None else F(b, edge)
    fw = f.len
    s0, s1 = _part if _part is not None else (0.0, fw)
    W = s1 - s0
    g = f if (s0 <= .01 and s1 >= fw - .01) else Front(f.m, f.q(s0, 0), f.q(s1, 0))
    D = depth(f, b)
    K = D if k is None else min(k, D)
    hi = up or mat
    c0 = None if s0 <= .01 else s0
    c1 = None if s1 >= fw - .01 else s1
    topz = zup if up else h
    if roof == "flat":
        f.mass(mat, c0, c1, None, K, topz, 0, "Roof")
        if up:
            f.mass(up, c0, c1, None, K, h, zup, "Roof")
        if ring:
            for p in f.cut(c0, c1, None, K):
                f.m.ring(cope, p, -.05, .27, h, h + par)
                f.m.ring(cope, p, -.07, .31, h + par, h + par + .1)
        if rear and D - K >= 1.5:
            f.mass(rmat_rear or mat, c0, c1, K, None, 3.4, 0, "Roof")
    else:
        if up:
            f.mass(mat, c0, c1, None, K, zup, 0, "Roof")
            f.mass(up, c0, c1, None, K, h, zup, "Roof")
        else:
            f.mass(mat, c0, c1, None, K, h, 0, "Roof")
        if roof == "hip":
            g.hip(0, W, 0, K, h, h + rise, rmat, over=.25)
        elif roof == "mansard":
            g.hip(0, W, 0, K, h, h + rise, rmat, over=.2, inset=K * .3)
        else:
            _roof(g, 0, W, 0, K, h, h + rise, rmat, hi, hl, hr)
        if rear and D - K >= 1.5:
            f.mass(rmat_rear or hi, c0, c1, K, None, 3.2, 0, "Roof")
    for a, bb in fl:
        if W - s0m - s1m - .8 > 0.5:
            g.row(s0m + .4, W - s1m - .4, n, w, a, bb, frame=fr2 or fr, glass=glass, sill=sill, head=head, v=v, h=hb, t=t)
    for z0, z1, bm in bands:
        g.rect(bm, 0, W, z0, z1, 0, .07)
    if shop:
        sfr = sfr or "DarkFrame"
        nns = sn or max(2, int(round((W - s0m - s1m) / 2.3)))
        g.shop(s0m, W - s1m, sign, sfr, z=z, top=top, n=nns, door=door, pil=pil, awn=awn, d=d if shopd is None else shopd)
        sign_words(g, words, W, z, top, tcol, th, tw, (d if shopd is None else shopd) + .035)
    for (cx, dw, dz, dh, dm, dwin) in dormers:
        if roof != "flat":
            dormer(g, cx * W, dw, K * .18, h + dz, dh, dm, rmat, "Frame", "Glass", .9, dwin)
    return g


def dormer(f, s, w, k0, zb, h=1.0, mat="PaleRender", rmat="Slate", fr="Frame", glass="Glass", d=.9, ww=None, v=1):
    """Small gabled dormer on a roof, front at depth k0."""
    f.gable(s - w / 2, s + w / 2, k0, k0 + d, zb, zb + h, rmat, mat, .07)
    g = Front(f.m, f.q(s - w / 2 + .03, k0 - .04), f.q(s + w / 2 - .03, k0 - .04))
    g.win(w * .5, ww or w * .5, zb + .16, zb + h - .1, frame=fr, glass=glass, v=v, sill="Frame")
    return g


def gfront(f, s0, s1, k1, z0, z1, rmat="Slate", wall="White", ov=.25, trim="Timber", d=0.0, k0=None):
    """Gable facing the street (ridge running back), returning the gable face Front."""
    g = cross(f, s0, s1, 0 if k0 is None else k0, k1, z0, z1, rmat, wall, ov, trim, d)
    return g


def timber_face(g, h, mat="Timber", n=3, mid=.42, d=.055, t=.14, z0=0):
    """Black-and-white framing on a wall or gable face g: rails, studs and diagonal braces."""
    L = g.len
    g.rect(mat, 0, L, z0, z0 + t, 0, d)
    g.rect(mat, 0, L, z0 + h * mid - t / 2, z0 + h * mid + t / 2, 0, d)
    g.rect(mat, 0, L, z0 + h - t, z0 + h, 0, d)
    for i in range(n + 1):
        x = min(max(i * L / n, t / 2), L - t / 2)
        g.rect(mat, x - t / 2, x + t / 2, z0, z0 + h, 0, d)
    k = (L / n - t) * .5
    for i in range(n):
        xa = i * L / n + t / 2
        if i % 2 == 0:
            g.poly(mat, [(xa, z0 + t), (xa + k, z0 + t), (xa + k, z0 + t + k), (xa, z0 + t + k)], 0, d)
            g.poly(mat, [(xa + k, z0 + t + k), (xa + 2 * k, z0 + t + k), (xa + 2 * k, z0 + t), (xa + k + k, z0 + t)], 0, d / 2)
        else:
            g.poly(mat, [(xa, z0 + t + k), (xa + k, z0 + t + k), (xa + k, z0 + t), (xa, z0 + t)], 0, d)


def gable_timber(g, z0, z1, mat="Timber", n=4, d=.06, t=.15, mid=.36):
    """Black-and-white framing on a street-facing gable triangle spanning z0 (eaves) to z1 (apex)."""
    L = g.len; h = z1 - z0; hm = z0 + h * mid
    g.rect(mat, 0, L, z0, z0 + t, 0, d)
    g.rect(mat, 0, L, hm - t / 2, hm + t / 2, 0, d)
    for i in range(1, n):
        x = L * i / n
        g.rect(mat, x - t / 2, x + t / 2, z0, hm, 0, d)
    for i in range(1, n, 2):
        xc = L * i / n
        zt = z1 - (z1 - hm) * abs(xc - L / 2) / (L / 2) - t
        if zt > hm + .15:
            g.rect(mat, xc - t / 2, xc + t / 2, hm, zt, 0, d)
    for x0, x1, sgn in ((0, L / 2, 1), (L, L / 2, -1)):
        g.poly(mat, [(x0, z0), (x0 + sgn * t, z0), (x1 + sgn * t / 2, z1), (x1, z1)], 0, d)
    g.rect(mat, L / 2 - t / 2, L / 2 + t / 2, hm, z1, 0, d)


def pointy(f, s, w, z0, spring, mat="Glass", frame="Stone", d=.07, seg=5, sill=None):
    """Pointed Gothic window: rectangular lights below a simple equilateral-ish head."""
    half = w / 2
    rise = half * 1.45
    pts = [(s - half, z0), (s + half, z0), (s + half, spring)]
    for i in range(1, seg + 1):
        a = math.pi * i / (2 * seg)
        pts.append((s + half * math.cos(a), spring + rise * math.sin(a)))
    for i in range(seg, 0, -1):
        a = math.pi * i / (2 * seg)
        pts.append((s - half * math.cos(a), spring + rise * math.sin(a)))
    f.poly(frame, [(x, y) for x, y in pts], 0, d * .7)
    m = .13
    inner = [(s - half + m, z0 + m), (s + half - m, z0 + m), (s + half - m, spring)]
    for i in range(1, seg):
        a = math.pi * i / (2 * seg)
        inner.append((s + (half - m) * math.cos(a), spring + (rise - m * 1.25) * math.sin(a)))
    for i in range(seg - 1, 0, -1):
        a = math.pi * i / (2 * seg)
        inner.append((s - (half - m) * math.cos(a), spring + (rise - m * 1.25) * math.sin(a)))
    f.poly(mat, inner, 0, d)
    f.rect(frame, s - .035, s + .035, z0 + m, spring + rise * .55, 0, d + .025)
    f.rect(frame, s - half + m, s + half - m, spring - .04, spring + .04, 0, d + .025)
    if sill:
        f.rect(sill, s - half - .1, s + half + .1, z0 - .12, z0, 0, .16)


def hanging_basket(f, s, z=3.4, d=1.1, side=1, mat="Leaf", flower="Flower"):
    """Bracket and flower ball on a bracket projecting from the wall."""
    f.rect("DarkFrame", s - .035, s + .035, z, z + .07, 0, d)
    f.rect("DarkFrame", s - .035, s + .035, z - .5, z, .04, .08)
    c = f.p(s, z - .34, d - .16)
    for i, (ox, oy, oz) in enumerate(((0, 0, 0), (.18, 0, .1), (-.12, .1, .12), (.04, -.12, .18))):
        r = .26 if i == 0 else .18
        f.m.mass(flower if i == 3 else mat, [(c[0] + ox + r * math.cos(a), c[1] + oy + r * math.sin(a)) for a in (0.4, 1.8, 3.2, 4.7, 5.8)], c[2] + oz, c[2] + oz + r * 1.4, flower if i == 3 else mat)


def lantern(f, s, z, d=.45, arm=True):
    f.rect("DarkFrame", s - .03, s + .03, z + .2, z + .24, 0, d)
    f.rect("Lamp", s - .11, s + .11, z, z + .26, d - .14, d + .08)
    f.rect("DarkFrame", s - .14, s + .14, z + .26, z + .32, d - .17, d + .11)


def planter(f, s, w=1.2, z=0, d=.55, mat="DarkFrame", leaf="Leaf"):
    f.rect(mat, s - w / 2, s + w / 2, z, z + .5, .2, d)
    for i in range(4):
        x = s - w / 2 + w * (i + .5) / 4
        c = f.p(x, z + .78, d - .16)
        f.m.mass(leaf, [(c[0] + .18 * math.cos(a), c[1] + .18 * math.sin(a)) for a in (0, 1.6, 3.1, 4.7)], c[2] - .15, c[2] + .3, leaf)


def bench(f, s, z=0, d=1.25, w=1.5):
    f.rect("Timber", s - w / 2, s + w / 2, z + .42, z + .47, .2, d)
    f.rect("Timber", s - w / 2, s + w / 2, z + .55, z + .85, .16, .2)
    for x in (s - w / 2 + .12, s + w / 2 - .12):
        f.rect("DarkFrame", x - .04, x + .04, z, z + .45, d - .16, d - .08)


def bin_(f, s, z=0, d=.8):
    f.m.mass("DarkFrame", [(f.q(s - .2, d - .2)[0] + .18 * math.cos(a), f.q(s - .2, d - .2)[1] + .18 * math.sin(a)) for a in (0, 1.6, 3.1, 4.7)], z, z + .9, "DarkFrame")


def table(f, s, z=0, d=1.9, mat="DarkFrame", w=1.3):
    """Pub table and two chairs projecting from the wall."""
    f.rect(mat, s - .04, s + .04, z + .68, z + .74, .25, d)
    f.rect(mat, s - .04, s + .04, z, z + .74, d - .4, d - .32)
    f.rect(mat, s - w / 2, s + w / 2, z, z + .05, d - .45, d - .35)
    for x in (s - w / 2 - .42, s + w / 2 + .42):
        f.rect("Timber", x - .2, x + .2, z + .42, z + .47, .6, d)
        f.rect("Timber", x - .2, x + .2, z + .47, z + .9, .55, .62)
        f.rect(mat, x - .19, x + .19, z, z + .42, .66, .74)


def umbrella(f, s, z=0, d=1.9, mat="Cream", w=1.8, h=2.25):
    c = f.p(s, z, d)
    f.m.mass("DarkFrame", [(c[0] + .035 * math.cos(a), c[1] + .035 * math.sin(a)) for a in (0, 1.6, 3.1, 4.7)], z, z + h, "DarkFrame")
    f.m.cone(mat, [(c[0] + w / 2 * math.cos(a), c[1] + w / 2 * math.sin(a), z + h - .4) for a in (i * 2 * math.pi / 8 for i in range(8))], (c[0], c[1], z + h + .12))


def sign_hang(f, s, z, w=.75, h=.55, mat="Navy", tmat="White", word="", d=1.0):
    """Hanging sign board on an iron bracket."""
    f.rect("DarkFrame", s - .03, s + .03, z + h + .08, z + h + .14, 0, d)
    f.rect("DarkFrame", s - .03, s + .03, z + h - .25, z + h + .14, .04, .08)
    for x in (s - .02, s + .02):
        f.rect("DarkFrame", x - .015, x + .015, z + h, z + h + .12, d - .2, d - .16)
    f.rect(mat, s - w / 2, s + w / 2, z, z + h, d - .25, d - .18)


def disc(f, s, z, r, mat, d=.15, seg=20):
    """Round disc (clock face, plaque, window) on a wall."""
    f.poly(mat, [(s + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)], 0, d)


def clock(f, s, z, r=.42, mat="Black", face="Cream", d=.3):
    def circ(rad):
        return [(s + rad * math.cos(2 * math.pi * i / 20), z + rad * math.sin(2 * math.pi * i / 20)) for i in range(20)]
    f.poly(mat, circ(r), 0, d)
    f.poly(face, circ(r * .82), 0, d + .04)
    f.rect(mat, s - .035, s + .035, z, z + r * .62, 0, d + .08)
    f.rect(mat, s, s + r * .5, z - .035, z + .035, 0, d + .08)


def house_roof(f, W, D, m, h, rise, mat="Slate", wall="Red", hl=0, hr=0):
    roof(f, 0, W, 0, m, h, h + rise, mat, wall, hl, hr)


def std_part(b, part, **kw):
    """Standard unit on a slice (s0, s1) of the street edge of b (see std)."""
    f = F(b, kw.pop("edge", None))
    return std(b, _f=f, _part=part, **kw)


def split_widths(W, widths, gap=0.0):
    """Turn widths (metres, or fractions when they sum to about 1) into cumulative cuts along W."""
    if abs(sum(widths) - 1.0) < .02 and all(w < 1.01 for w in widths):
        xs = [0.0]
        for w in widths:
            xs.append(xs[-1] + w * W)
        return xs
    tot = sum(widths) + gap * (len(widths) - 1)
    k = W / tot
    xs, a = [0.0], 0.0
    for w in widths:
        a += w * k
        xs.append(a)
        a += gap * k
    xs[-1] = W
    return xs


def units(b, specs, edge=None):
    """Row of standard units on one plot. Each spec is (width_m, kwargs_for_std)."""
    f = F(b, edge)
    W = f.len
    xs = split_widths(W, [s[0] for s in specs])
    out = []
    for i, (wid, kw) in enumerate(specs):
        kw = dict(kw)
        kw.setdefault("edge", edge)
        out.append(std(b, _f=f, _part=(xs[i], xs[i + 1]), **kw))
    return out, xs


def oriel(f, s, w, z0, z1, mat="White", d=.55, frame="Frame", glass="Glass", n=2, trim="Slate", sill=True, v=1, hb=1):
    """Projecting upper-storey bay window box."""
    f.block(mat, s - w / 2, s + w / 2, -d, 0, z0, z1)
    f.block(trim, s - w / 2 - .08, s + w / 2 + .08, -d - .08, 0, z1, z1 + .12)
    f.block(trim, s - w / 2 - .05, s + w / 2 + .05, -d - .05, 0, z0 - .1, z0)
    g = Front(f.m, f.q(s - w / 2, -d - .02), f.q(s + w / 2, -d - .02))
    u = w / n
    for i in range(n):
        g.win(u * (i + .5), u * .68, z0 + .15, z1 - .15, frame=frame, glass=glass, sill=None, v=v, h=hb)
    return g


def weatherboard(f, z0, z1, s0=None, s1=None, mat="Clad", step=.32, d=.025, t=.035):
    """Thin horizontal lines suggesting painted boards on a rendered wall."""
    a = 0 if s0 is None else s0
    b = f.len if s1 is None else s1
    z = z0 + step * .5
    while z < z1:
        f.rect(mat, a, b, z, z + t, 0, d)
        z += step


def railings(f, s0, s1, z=0.0, h=.95, k=-.35, mat="DarkFrame", sp=.16):
    """Iron railings standing off the facade."""
    n = max(2, int((s1 - s0) / sp))
    for i in range(n + 1):
        x = s0 + (s1 - s0) * i / n
        f.rect(mat, x - .022, x + .022, z, z + h, -k, -k + .045)
    for zz in (z + .12, z + h - .06):
        f.rect(mat, s0, s1, zz, zz + .045, -k - .02, -k + .065)


def roof_rail(f, s0, s1, k, z, h=.95, mat="Glass", post="DarkFrame"):
    """Glass balustrade of a roof terrace."""
    f.block(mat, s0, s1, k, k + .06, z, z + h)
    f.block(post, s0, s1, k - .03, k + .09, z + h, z + h + .06)
    for x in (s0, s1):
        f.block(post, x - .04, x + .04, k - .03, k + .09, z, z + h + .06)


def pillarbox(f, s, k=-.9, z=0.0, mat="RedSign"):
    """Red pillar box in front of the facade."""
    cx, cy = f.q(s, k)
    ring = [(cx + .27 * math.cos(a), cy + .27 * math.sin(a)) for a in (i * 2 * math.pi / 12 for i in range(12))]
    f.m.mass(mat, ring, z, z + 1.25, mat)
    f.m.mass("Black", ring, z + 1.25, z + 1.35, "Black")
    f.m.mass(mat, ring, z + 1.35, z + 1.42, mat)


def phonebox(f, s, k=-1.3, z=0.0, mat="RedSign"):
    """Classic red telephone box."""
    cx, cy = f.q(s, k)
    w = .48
    pts = [(cx + dx, cy + dy) for dx, dy in ((-w, -w), (w, -w), (w, w), (-w, w))]
    f.m.mass(mat, pts, z, z + 2.25, mat)
    f.m.mass("Glass", [(cx + dx, cy + dy) for dx, dy in ((-w - .01, -w - .01), (w + .01, -w - .01), (w + .01, w + .01), (-w - .01, w + .01))], z + .4, z + 1.9, "Glass")
    for zz in (z + .35, z + 1.9, z + 2.05):
        f.m.mass(mat, [(cx + dx, cy + dy) for dx, dy in ((-w - .03, -w - .03), (w + .03, -w - .03), (w + .03, w + .03), (-w - .03, w + .03))], zz, zz + .12, mat)
    f.m.mass(mat, Model.ngon(8, .56, cx, cy), z + 2.38, z + 2.52, mat)
    f.m.mass(mat, Model.ngon(8, .42, cx, cy), z + 2.52, z + 2.66, mat)


def wheelie(f, s, k=-.8, z=0.0, mat="DarkGreen"):
    cx, cy = f.q(s, k)
    pts = [(cx + dx, cy + dy) for dx, dy in ((-.28, -.34), (.28, -.34), (.32, .34), (-.32, .34))]
    f.m.mass(mat, pts, z + .08, z + 1.05, "DarkFrame")
    f.m.mass("DarkFrame", [(cx - .3, cy - .36), (cx + .3, cy - .36), (cx + .3, cy - .28), (cx - .3, cy - .28)], z + 1.02, z + 1.1, "DarkFrame")


def gable_shop(f, s0, s1, h, rise, mat="Red", wall="White", rmat="Slate", K=9, shop=True, sign="Black", sfr="DarkFrame",
               words=None, tcol="White", th=.34, tw=None, z=2.85, top=3.5, door=.5, pil=None, win=(3.35, 4.75), ww=1.1,
               fr="Frame", glass="Glass", v=1, hb=1, timber=False, bands=(), nwin=1, d=.2):
    """Street-facing gable unit on slice s0..s1 of f: base mass, gable roof back, shop and gable window."""
    W = s1 - s0
    f.mass(mat, None if s0 <= .01 else s0, None if s1 >= f.len - .01 else s1, None, K, h, 0, "Roof")
    g = cross(f, s0, s1, 0, K, h, h + rise, rmat, wall, .2, "Timber" if timber else "Frame")
    gs = Front(f.m, f.q(s0, 0), f.q(s1, 0))
    if bands:
        for z0, z1, bm in bands:
            gs.rect(bm, 0, W, z0, z1, 0, .07)
    if nwin:
        gs.row(.2, W - .2, nwin, ww, win[0], win[1], frame=fr, glass=glass, sill="Stone", v=v, h=hb)
    if shop:
        gs.shop(.08, W - .08, sign, sfr, z=z, top=top, n=max(2, int(round(W / 2.4))), door=door, pil=pil, d=d)
        sign_words(gs, words, W, z, top, tcol, th, tw, d + .035)
    if timber:
        timber_face(gs, win[1] - top + .2, "Timber", n=max(2, 2 if W < 7 else 3), mid=.5, d=.032, t=.13, z0=top + .14)
    return gs, g
