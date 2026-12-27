"""The car repair garages, car dealers and petrol stations of Bratislava, on their own outlines, with
their names on them. The game draws the cars and flags of a dealer itself. Brands are shown as names in
the brand's colours, without logos. Usage: python trades.py <out folder> [plot ids…] [--render]
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import SHAPES, party_walls, spaced, tidy_outer  # noqa: E402
from kit import House, axes, export, lonlat, render, tidy  # noqa: E402
from landmarks import curtain, square  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
import bpy  # noqa: E402

BRANDS = {  # board, stripe, letters
    "Slovnaft": ("1d4f9e", "f2c230", "ffffff"), "OMV": ("0c2a5b", "4fa83d", "ffffff"), "Shell": ("f5c518", "c8202b", "c8202b"),
    "Lukoil": ("c8202b", "f4f4f4", "ffffff"), "Orlen": ("f4f4f4", "d6202c", "d6202c"), "AS 24": ("22314f", "e2a32a", "ffffff"),
}
BOARDS = ["1f3f7a", "8c2323", "23262b", "1f5a3c", "b5702f", "2d5f86"]


def flat_roof(h, poly, z, trim="Trim"):
    h.lid("Flat", poly, z)
    h.ring(trim, tidy_outer(poly), 0, 0.3, z - 0.02, z + 0.55)


def fronts(i, b, h, poly):
    is_party = party_walls(i, poly, b["c"])
    walls = [w for w in h.walls(Polygon(poly.exterior)) if not is_party(w)] or h.walls(Polygon(poly.exterior))
    walls.sort(key=lambda w: -w.len)
    first = walls[0]
    other = next((w for w in walls[1:] if w.len > 5 and w.n.dot(first.n) < 0.5), None)
    return first, other, walls


def garage(i, b, r):
    h = House(Wall=r.choice(("e6e2d8", "d9dcdd", "efe4c8", "cfd6d8")), Trim=r.choice(("8a8f92", "b9bcbd", "5b6166")), Board=r.choice(BOARDS), Door=r.choice(("9aa3a8", "b8493a", "3f6b96", "c9ccce")))
    poly = tidy(lonlat(b["g"], b["c"]), 0.25)
    e = min(9, max(4.6, b["h"]))
    h.shell("Wall", poly, 0, e)
    flat_roof(h, poly, e)
    first, other, walls = fronts(i, b, h, poly)
    for w in walls:
        w.rect("Trim", 0, w.len, 0, 0.4, 0, 0.06)
        if w is first:
            n = max(1, min(6, int((w.len - 3) / 4.4)))
            each = (w.len - (3 if w.len > 8 else 0)) / n
            for k in range(n):
                m = each * (k + 0.5)
                half = min(1.7, each / 2 - 0.3)
                w.rect("Trim", m - half - 0.15, m + half + 0.15, 0, 3.55, 0, 0.08)
                h.pane("Door", w, m - half, m + half, 0, 3.4, 0.1)
                for z in (0.7, 1.4, 2.1, 2.8):
                    h.pane("Trim", w, m - half, m + half, z, z + 0.05, 0.11)
                h.pane("Glass", w, m - half + 0.2, m + half - 0.2, 1.5, 2.05, 0.12)
            if w.len > 8:
                h.door(w, w.len - 1.6, 1.0, 2.3, arch=False)
        elif w.len > 4:
            for s in spaced(w.len, 3.6):
                h.opening(w, s, e - 2.0, 2.0, 0.9, "Trim", sill=False)
        if w in (first, other):
            half = min(w.len / 2 - 0.4, 0.42 * len(b["n"]) + 0.8)
            w.rect("Board", w.len / 2 - half, w.len / 2 + half, 3.7, 4.55, 0, 0.14)
            h.text(w, w.len / 2, 3.86, 0.55, b["n"], d=0.155, most=half * 2 - 0.4)
    return h


def dealer(i, b, r):
    h = House(Wall="e9ebec", Trim="c6cbce", Board=r.choice(BOARDS), Glass="4a6675")
    poly = tidy(lonlat(b["g"], b["c"]), 0.3)
    e = min(11, max(5.6, b["h"]))
    glass = 4.2 if e < 9 else 7.6
    curtain(h, poly, 0, glass, glass, "Shop", "Trim", 2.4, 0.35, 0.1)
    h.shell("Wall", poly, glass, e)
    flat_roof(h, poly, e)
    first, other, walls = fronts(i, b, h, poly)
    for w in walls:
        w.rect("Wall", -0.1, w.len + 0.1, glass, e + 0.3, 0, 0.35)
        w.rect("Board", -0.1, w.len + 0.1, glass, glass + 0.28, 0, 0.42)
        if w in (first, other):
            half = min(w.len / 2 - 0.4, 0.62 * len(b["n"]) + 1)
            h.text(w, w.len / 2, glass + 0.5, min(0.95, (e - glass) * 0.62), b["n"], "Board", 0.37, half * 2)
    return h


def fuel(i, b, r):
    board, stripe, letters = BRANDS[b["n"]]
    h = House(Wall="eceeee", Trim="c6cbce", Board=board, Stripe=stripe, Letters=letters, Pump="d9dcdd")
    poly = tidy(lonlat(b["g"], b["c"]), 0.3)
    c, u, long, wide = axes(poly)
    v = Vector((-u.y, u.x))
    z0, z1 = 5.0, 6.1
    h.solid_block("Wall", poly, z0, z1, "Flat")
    from shapely import constrained_delaunay_triangles

    for t in constrained_delaunay_triangles(poly).geoms:
        h.face("White", [(*p[:2], z0) for p in t.exterior.coords[:-1]], (0, 0, -1))
    walls = sorted(h.walls(Polygon(poly.exterior)), key=lambda w: -w.len)
    for w in walls:
        h.pane("Board", w, 0, w.len, z0, z1, 0.06)
        h.pane("Stripe", w, 0, w.len, z0 + 0.05, z0 + 0.25, 0.08)
    for w in walls[:4]:
        if w.len > 4:
            h.text(w, w.len / 2, z0 + 0.36, 0.55, b["n"], d=0.1, most=w.len - 0.8)
    # The shop under one end, and the pumps in rows under the rest.
    deep = min(long * 0.3, 9) if poly.area > 230 else 0
    if deep:
        q = Polygon([tuple(c + u * a + v * k) for a, k in ((long / 2 - deep, -wide / 2 + 0.6), (long / 2 - 0.4, -wide / 2 + 0.6), (long / 2 - 0.4, wide / 2 - 0.6), (long / 2 - deep, wide / 2 - 0.6))]).intersection(poly.buffer(-0.2))
        if q.geom_type == "Polygon" and q.area > 12:
            curtain(h, tidy(q), 0, z0, z0, "Shop", "Trim", 2.2, 0.4)
    span = long - deep
    n, rows = max(1, int(span / 6.5)), 2 if wide > 13 else 1
    for a in range(n):
        for k in range(rows):
            p = c + u * (-long / 2 + span * (a + 0.5) / n) + v * ((k - (rows - 1) / 2) * wide * 0.45)
            if not poly.buffer(-0.8).contains(Polygon(square(p.x, p.y, 0.3, u))):
                continue
            h.block("Trim", p, u, 4.2, 1.1, 0, 0.18)
            h.block("Wall", p, u, 0.35, 0.35, 0, z0)
            for e in (-1.2, 1.2):
                o = p + u * e
                h.block("Pump", o, u, 0.95, 0.55, 0.18, 1.9)
                h.block("Board", o, u, 1.0, 0.6, 1.9, 2.25)
                h.block("Dark", o, u, 0.6, 0.6, 1.2, 1.7)
    # The price board by the road.
    p = c - u * (long / 2 + 1.0)
    h.block("Board", p, v, 1.5, 0.35, 0, 6.4)
    for side in (h.wall(tuple(p - u * 0.18 + v * 0.75), tuple(p - u * 0.18 - v * 0.75)), h.wall(tuple(p + u * 0.18 - v * 0.75), tuple(p + u * 0.18 + v * 0.75))):
        h.text(side, 0.75, 5.5, 0.42, b["n"], d=0.03, most=1.3)
        for k in range(4):
            h.pane("Dark", side, 0.15, 1.35, 2.0 + k * 0.75, 2.6 + k * 0.75, 0.02)
            h.pane("Gold", side, 0.7, 1.2, 2.15 + k * 0.75, 2.45 + k * 0.75, 0.03)
    return h


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for i in args[1:] or [i for i, b in SHAPES.items() if "trade" in b]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        b = SHAPES[i]
        print("#", i, b["trade"], b["n"])
        h = globals()[b["trade"]](i, b, random.Random(int(i)))
        ob = export(h, f"ba_{i}", b["c"], args[0])
        if "--render" in sys.argv:
            render(ob, f"{args[0]}/{i}.png", max(ob.dimensions.x, ob.dimensions.y), 6)


if __name__ == "__main__":
    main()
