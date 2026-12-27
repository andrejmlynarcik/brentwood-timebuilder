"""The streets of the Old Town, house by house: real outlines, courtyards and storeys, party walls
where houses touch, and shop fronts with the names of the shops that are there. Window mouldings,
colours and dormers follow the kinds of house seen in these streets; they are not copies of
photographs. Usage: python core.py <out folder> [plot ids…] [--render]
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import HERE, House, axes, export, lonlat, parts_of, render, tidy  # noqa: E402
from landmarks_list import BOATS, LANDMARKS  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely import STRtree  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
import bpy  # noqa: E402

SHAPES = json.load(open(f"{HERE}/shapes.json"))
IDS = list(SHAPES)
OUTLINES = [Polygon(SHAPES[i]["g"][0], SHAPES[i]["g"][1:]).buffer(0) for i in IDS]
TREE = STRtree(OUTLINES)
# Plaster and its mouldings, as in the Old Town: creams, ochres, pinks, pale greens and greys.
PLASTER = [
    ("ecd9a6", "f6efdc"), ("e3c078", "f5ecd6"), ("e8c9b0", "f6ebe0"), ("d9a58a", "f3e6da"), ("d6d9c0", "f3f2e6"), ("b9c9ae", "eff1e4"),
    ("dcd6c8", "f4f1ea"), ("c9ccd0", "f1f1ee"), ("f0e6cf", "fbf7ec"), ("cfae83", "f1e6d2"), ("e6b98c", "f7ecdd"), ("b8c6d2", "eef2f4"),
    ("d8b3b0", "f5e9e6"), ("efdcb9", "d9c49c"),
]
ROOFS = ["a8543b", "9c4f3a", "b06246", "8f4a38", "a35a44", "6b6460"]
BOARDS = ["2f3b34", "3a2a24", "26323f", "5b1f24", "1f1f22", "6a4a2c", "2f4f4a", "40304a"]
AWNINGS = ["8c2f2f", "2f5a46", "d9c9a4", "2f4468", "b5702f"]
# The map gives some houses a colour, but only by its plain name. These are the plasters and roofs meant.
NAMED = {
    "#FFFFFF": "f1eee6", "#C0C0C0": "c9ccd0", "#FFC0CB": "e2b9b0", "#FFFF00": "e6c57c", "#008000": "a9bf9a", "#B03060": "96503f",
    "#808000": "bdb079", "#000000": "4d4b4a", "#8B4513": "7a4d38",
}
MODERN = [(17.1095, 48.1455, 17.1130, 48.1490), (17.1115, 48.1420, 17.1135, 48.1462)]


def party_walls(i, poly, c):
    """For each wall, whether another house stands against it."""
    k = IDS.index(i)
    others = [lonlat(SHAPES[IDS[j]]["g"], c).buffer(0) for j in TREE.query(OUTLINES[k].buffer(0.00003)) if j != k]

    def is_party(w):
        hits = 0
        for t in (0.2, 0.5, 0.8):
            p = Point(*w.p(w.len * t, 0, 0.9)[:2])
            hits += any(o.contains(p) for o in others)
        return hits >= 2

    return is_party


def spaced(length, step, edge=0.9):
    n = max(1, int((length - edge) / step))
    gap = length / n
    return [gap * (j + 0.5) for j in range(n)] if length > 1.8 else []


def build(i):
    b = SHAPES[i]
    r = random.Random(int(i))
    poly = tidy(lonlat(b["g"], b["c"]), 0.18)
    west, south, east, north = 17.1055, 48.1412, 17.1115, 48.1462
    old = west < b["c"][0] < east and south < b["c"][1] < north
    modern = not old and any(q[0] < b["c"][0] < q[2] and q[1] < b["c"][1] < q[3] for q in MODERN) and b["h"] > 15.5
    modern = modern or (b.get("y") in ("p", "m", "t", "f") and not old and b["h"] > 13)
    ground = r.choice((3.7, 3.9, 4.2))
    storey = 3.1 if modern else r.choice((3.4, 3.6, 3.8))
    floors = b.get("floors") or max(1, round((b["h"] - 0.4) / 3.3))
    if poly.area < 90:
        floors = min(floors, 2)
    eaves = ground + storey * (floors - 1) + (0.5 if floors > 1 else 0)
    wall, trim = r.choice(PLASTER)
    wall = NAMED.get(b.get("facade_color"), wall)
    h = House(Wall=wall, Trim=trim, Plinth=r.choice(("b8afa0", "a79d8e", "c4bcae")), Board=r.choice(BOARDS), Awning=r.choice(AWNINGS),
              Tile=NAMED.get(b.get("roof_color"), r.choice(ROOFS)), Back=wall)
    is_party = party_walls(i, poly, b["c"])
    walls = h.walls(poly)
    outer = len(tidy_outer(poly))
    heads = r.choice((None, "ledge", "ledge", "gable", "bow", "mix"))
    kind2 = "round" if r.random() < 0.12 else "flat"
    step = r.choice((2.5, 2.7, 2.9, 3.1))
    wide = r.choice((1.05, 1.15, 1.25))
    rustic, corner = r.random() < 0.4, r.random() < 0.5
    pilasters = r.random() < 0.25 and floors > 2
    h.shell("Wall", poly, 0, eaves)
    party = []
    info = []
    for k, w in enumerate(walls):
        p = is_party(w)
        court = k >= outer
        if p and w.len > 2.5:
            party.append((w.p(0, 0, 0)[:2], w.p(w.len, 0, 0)[:2]))
        info.append((w, p, court))
    # Which shops go on which wall.
    fronts = {}
    for name, kind, lo, la in b.get("shops", []):
        q = Point((lo - b["c"][0]) * 74280, (la - b["c"][1]) * 110540)
        best = None
        for k, (w, p, court) in enumerate(info):
            if (p and kind != "pub") or w.len < 3.2:
                continue
            line = LineString([w.p(0, 0, 0)[:2], w.p(w.len, 0, 0)[:2]])
            d = line.distance(q) + (14 if court else 0) + (30 if p else 0) - min(3, w.len / 8)
            if best is None or d < best[0]:
                best = (d, k, line.project(q))
        if best:
            fronts.setdefault(best[1], []).append((best[2], name, kind))
    longest = max((w.len for w, p, court in info if not p and not court), default=0)
    for k, (w, p, court) in enumerate(info):
        if p or w.len < 1.2:
            continue
        street = not court
        if street:
            w.rect("Plinth", 0, w.len, 0, 0.55, 0, 0.08)
            h.cornice(w, eaves, 0.55, 0.42)
            if floors > 1:
                w.rect("Trim", 0, w.len, ground - 0.1, ground + 0.16, 0, 0.14)
        bays = spaced(w.len, step)
        shops = sorted(fronts.get(k, []), key=lambda q: (q[2] != "pub", q[0]))[: max(1, int(w.len / 3.6)) if fronts.get(k) else 0]
        shops.sort()
        used = []
        if shops:
            door_w = 2.4 if w.len > 9 and floors > 1 else 0
            room = (w.len - 0.6 - door_w) / len(shops)
            each = min(room, 7.5)
            left = 0.3 + (room - each) / 2
            for n, (_, name, kind) in enumerate(shops):
                s0 = left + n * room + (door_w if n >= (len(shops) + 1) // 2 else 0)
                s1 = s0 + each - 0.2
                arch = old and not modern and kind in ("pub", "bar", "food", "cafe") and rustic
                h.shopfront(w, s0, s1, name, high=min(3.0, ground - 1.0), arch=arch,
                            awning="Awning" if kind in ("cafe", "food") and r.random() < 0.45 else None)
                if kind in ("pub", "bar"):  # a sign on a bracket, to be seen along the street
                    q = s0 + 0.12
                    w.rect("Iron", q - 0.03, q + 0.03, ground + 0.55, ground + 0.62, 0, 1.15)
                    w.rect("Board", q - 0.05, q + 0.05, ground - 0.35, ground + 0.5, 0.3, 1.1)
                    side = [h.wall(w.p(q - 0.06, 0, 1.1)[:2], w.p(q - 0.06, 0, 0.3)[:2]), h.wall(w.p(q + 0.06, 0, 0.3)[:2], w.p(q + 0.06, 0, 1.1)[:2])]
                    for t in side:  # a glass of beer
                        h.pane("Gold", t, 0.26, 0.54, ground - 0.22, ground + 0.16, 0.01)
                        h.pane("White", t, 0.24, 0.56, ground + 0.16, ground + 0.3, 0.012)
                used.append((s0, s1))
            if door_w:
                n = (len(shops) + 1) // 2
                s = 0.3 + n * room + door_w / 2
                h.door(w, s, 1.7, min(3.2, ground - 0.5), arch=not modern)
                used.append((s - 1.3, s + 1.3))
        elif street and w.len > 5 and w.len > longest * 0.45:
            s = bays[len(bays) // 2]
            gate = w.len > 12 and floors > 1
            h.door(w, s, 2.6 if gate else 1.5, min(3.4, ground - 0.45), arch=not modern)
            used.append((s - 1.7, s + 1.7) if gate else (s - 1.2, s + 1.2))
        for s in bays:
            if not any(a - wide / 2 < s < e + wide / 2 for a, e in used):
                if court:
                    h.opening(w, s, 1.1, 1.0, 1.6, None, sill=False)
                else:
                    h.opening(w, s, 1.15, wide, 1.75, "Trim", "round" if rustic and old else "flat")
            for f in range(1, floors):
                z = ground + (f - 1) * storey + 0.95
                top = f == floors - 1 and floors > 2
                high = min(storey - 1.35, 1.5 if top else 2.05)
                if court:
                    h.opening(w, s, z, 1.0, high, None, sill=False)
                elif modern:
                    h.opening(w, s, z, 1.7, 1.55, "Trim")
                else:
                    head = heads if f == 1 else ("ledge" if heads and f == 2 and not top else None)
                    if head == "mix":
                        head = "gable" if bays.index(s) % 2 else "bow"
                    h.opening(w, s, z, wide, high, "Trim", kind2 if f == 1 else "flat", head)
        if street and rustic and floors > 1:
            for z in (1.5, 2.3, 3.1):
                if z < ground - 0.4 and not shops:
                    pass
        if street and corner and w.len > 4:
            for s in (0.22, w.len - 0.22):
                h.pane("Trim", w, s - 0.22, s + 0.22, 0.55, eaves - 0.5, 0.06)
        if street and pilasters and len(bays) > 2:
            gap = w.len / len(bays)
            for n in range(len(bays) + 1):
                s = min(max(n * gap, 0.3), w.len - 0.3)
                h.pilaster(w, s, ground + 0.16, eaves - 0.55, 0.42)
        # A balcony or an oriel over the door of a grander house.
        if street and not modern and w.len == longest and w.len > 11 and floors > 2 and r.random() < 0.4:
            s = bays[len(bays) // 2]
            z = ground + 0.35
            w.rect("Trim", s - 1.5, s + 1.5, z, z + 0.2, 0, 1.0)
            for n in range(11):
                x = s - 1.45 + n * 0.29
                h.pane("Iron", w, x - 0.025, x + 0.025, z + 0.2, z + 1.15, 0.95)
            w.rect("Iron", s - 1.5, s + 1.5, z + 1.12, z + 1.2, 0.9, 1.0)
    # The roof.
    slope = r.choice((0.72, 0.8, 0.88))
    flat = modern and r.random() < 0.7
    if flat:
        h.lid("Flat", poly, eaves)
        ring = [q for q in tidy_outer(poly)]
        h.ring("Trim", ring, 0, 0.3, eaves - 0.02, eaves + 0.7)
        c0, u, long, wide_ = axes(poly)
        spot = poly.representative_point()
        h.block("Wall", (spot.x, spot.y), u, 4, 3, eaves, eaves + 2.6)
    else:
        try:
            top = h.roof("Tile", poly, eaves, slope, 0.42, party, most=6.0)
        except Exception as e:  # an outline the skeleton can't take
            print("plain roof", i, type(e).__name__, str(e)[:80])
            top = eaves + 0.3
            h.lid("Tile", poly, eaves + 0.05)
            party = None
        if party is not None and top - eaves > 3:
            for w, p, court in info:
                if p or court or w.len < 5.5:
                    continue
                mids = spaced(w.len, step * (1 if r.random() < 0.3 else 2), 3)
                mids = [s for s in mids if 1.6 < s < w.len - 1.6]
                for s in mids:
                    back = 1.0
                    inside = Point(*w.p(s, 0, -4.2)[:2])
                    if poly.buffer(-1.4).contains(inside):
                        h.dormer(w, s, eaves + slope * back - 0.15, 1.25, 1.15, back, 1.15 / slope + 0.4)
            inner = parts_of(poly.buffer(-2.2))
            for g in inner[:2]:
                for t in ((0.2, 0.75) if g.area > 60 else (0.4,)):
                    q = g.exterior.interpolate(t, normalized=True)
                    h.chimney(q.x, q.y, eaves + 0.5, eaves + min(top - eaves, 2.2 * slope) + 1.7)
    return h, eaves


def tidy_outer(poly):
    from kit import tidy_ring

    return tidy_ring(poly.exterior.coords, 0.001)


def todo():
    """Not the landmarks, nor the big office and shopping blocks, which the game draws itself."""
    big = lambda b: Polygon(*b["g"][:1]).area * 74280 * 110540 > 2300 and b["h"] > 17
    return [i for i, b in SHAPES.items() if int(i) not in (*LANDMARKS.values(), *BOATS) and "trade" not in b and (not big(b) or any(q[1] == "pub" for q in b.get("shops", [])))]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out, wanted = args[0], args[1:]
    if wanted and ":" in wanted[0]:
        n, of = map(int, wanted[0].split(":"))
        wanted = todo()[n::of]
    for i in wanted or todo():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", i, SHAPES[i].get("n", ""))
        try:
            h, eaves = build(i)
        except Exception as e:
            print("FAILED", i, repr(e)[:200])
            if "--render" in sys.argv:
                raise
            continue
        ob = export(h, f"ba_{i}", SHAPES[i]["c"], out)
        if "--render" in sys.argv:
            render(ob, f"{out}/{i}.png", max(ob.dimensions.x, ob.dimensions.y), eaves + 6, turn=0)


if __name__ == "__main__":
    main()
