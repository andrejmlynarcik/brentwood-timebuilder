"""The boats moored on the Danube: hotels, clubs and bars that never sail, and the barge in the winter
harbour. The map draws each as a building in the river. Length, width and place are from the map
data; Botel Gracia, Tanker Boat and Pink Whale follow what is known of them, the others are guesses.
Usage: python boats.py <out folder> [plot ids…] [--render]
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import HERE, House, axes, export, lonlat, render, tidy  # noqa: E402
from landmarks_list import BOATS  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
import bpy  # noqa: E402

SHAPES = json.load(open(f"{HERE}/shapes.json"))
COLOURS = dict(Wall="f2f1ea", Hull="f4f3ee", Stripe="2f5d92", Boot="6b2f2a", Deck="b98f5f", Trim="d9dad6", Rail="e9ebea", Sail="d9583b", Glass="35505e")
STOREY = 2.6  # metres from one deck of a hotel boat to the next


class Boat:
    """Works along the boat: s from the middle towards the bow, t to the left of it."""

    def __init__(self, h, b, bow, **size):
        poly = tidy(lonlat(b["g"], b["c"]))
        self.c, self.u, self.long, self.wide = axes(poly)
        self.wide = size.get("wide", self.wide)
        self.long = size.get("long", self.long)
        self.c += Vector(size.get("shift", (0, 0)))
        if self.u.dot(Vector(bow)) < 0:
            self.u = -self.u
        self.v = Vector((-self.u.y, self.u.x))
        self.h = h

    def at(self, s, t):
        p = self.c + self.u * s + self.v * t
        return (p.x, p.y)

    def plan(self, back, front, half, bow=0.0, stern=0.0):
        """An outline from back to front, its ends drawn in to a point (bow) or a curve (stern)."""
        right = []
        for i in range(5):
            a = math.pi / 2 * i / 4
            right.append((back + stern * (1 - math.cos(a)), half * (0.6 + 0.4 * math.sin(a) if stern else 1)))
            if not stern:
                break
        for i in range(6 if bow else 1):
            k = i / 5 if bow else 0
            right.append((front - bow * (1 - k), half * (1 - k**1.8 * 0.93)))
        return [self.at(s, -t) for s, t in right] + [self.at(s, t) for s, t in reversed(right)]

    def hull(self, z=1.7, bow=9.0, stern=2.5, mat="Hull", stripe="Stripe"):
        half, end = self.wide / 2, self.long / 2
        bow, stern = min(bow, self.long * 0.3), min(stern, self.long * 0.1)
        low = self.plan(-end + 0.5, end - 1.4 if bow else end - 0.4, half - 0.35, max(0, bow - 0.5), stern)
        rows = [(0, "Boot", 0), (0.45, mat, 0.35), (z - 0.55, stripe or mat, 0.85), (z - 0.2, mat, 0.95), (z, mat, 1)]
        top = self.plan(-end, end, half, bow, stern)
        ring = lambda k: [tuple(Vector(a).lerp(Vector(b), k)) for a, b in zip(low, top)]
        for (z0, m, k0), (z1, _, k1) in zip(rows, rows[1:]):
            self.h.loft(m, [(*p, z0) for p in ring(k0)], [(*p, z1) for p in ring(k1)])
        self.h.prism("Deck", self.plan(-end + 0.25, end - 0.4, half - 0.2, bow, stern), z, z + 0.05)
        self.deck, self.bow, self.stern = z + 0.05, bow, stern
        return top

    def house(self, back, front, half, z, high, step=2.4, tall=1.15, mat="Wall", sill=0.95, roof="Trim", band=False):
        """A deckhouse with windows all round, and a roof that stands out a little as the next deck."""
        poly = Polygon(self.plan(back, front, half)).buffer(0)
        poly = tidy(poly)
        self.h.shell(mat, poly, z, z + high)
        for w in self.h.walls(poly):
            if band:
                self.h.pane("Glass", w, 0.3, w.len - 0.3, z + sill, z + sill + tall, 0.05)
                n = max(1, round(w.len / step))
                for i in range(1, n):
                    s = w.len * i / n
                    self.h.pane(mat, w, s - 0.07, s + 0.07, z + sill, z + sill + tall, 0.08)
                continue
            n = max(1, int((w.len - 0.6) / step))
            for i in range(n):
                s = w.len * (i + 0.5) / n
                wide = min(1.3, w.len / n - 0.7)
                self.h.pane("Trim", w, s - wide / 2 - 0.1, s + wide / 2 + 0.1, z + sill - 0.1, z + sill + tall + 0.1, 0.04)
                self.h.pane("Glass", w, s - wide / 2, s + wide / 2, z + sill, z + sill + tall, 0.07)
        self.h.prism(roof, self.plan(back - 0.45, front + 0.45, half + 0.4), z + high, z + high + 0.14)
        return z + high + 0.14

    def rail(self, outline, z, mat="Rail", gap=2.4, high=1.05):
        for a, b in zip(outline, outline[1:] + outline[:1]):
            a, b = Vector(a), Vector(b)
            long = (b - a).length
            if long < 0.3:
                continue
            u, m = (b - a) / long, (a + b) / 2
            for k in (0.55, 1.0):
                self.h.block(mat, m, u, long, 0.07, z + high * k - 0.05, z + high * k)
            for i in range(max(1, int(long / gap))):
                self.h.block(mat, a + u * (i * gap), u, 0.07, 0.07, z, z + high)

    def name(self, back, front, half, z, word, size=0.9, mat="Stripe", most=None, board=None):
        """The boat's name on both sides, on a board of its own where there is no wall behind it."""
        for k in (-1, 1):
            a, b = self.at(back, k * half), self.at(front, k * half)
            w = self.h.wall(a, b) if k < 0 else self.h.wall(b, a)
            if board:
                w.rect(board, w.len / 2 - most / 2 - 0.3, w.len / 2 + most / 2 + 0.3, z - 0.25, z + size + 0.25, 0, 0.1)
            self.h.text(w, w.len / 2, z, size, word, mat, d=0.12, most=most or w.len - 1)

    def gangway(self, s, to, wide=1.6):
        """A footbridge with rails from the side of the boat to the bank, at `to` metres past the side.
        With no s it leaves from the stern."""
        k, z = 1 if to > 0 else -1, self.deck
        if s is None:
            a, b, n = Vector(self.at(-self.long / 2 + 0.3, 0)), Vector(self.at(-self.long / 2 - abs(to), 0)), self.v
        else:
            a, b, n = Vector(self.at(s, k * (self.wide / 2 - 0.3))), Vector(self.at(s, k * (self.wide / 2 + abs(to)))), self.u
        for o, w, up, thick in ((0, wide, 0, 0.18), (wide / 2, 0.08, 1.0, 0.08), (-wide / 2, 0.08, 1.0, 0.08), (wide / 2, 0.08, 0.5, 0.06), (-wide / 2, 0.08, 0.5, 0.06)):
            side = lambda p, zz: [(*(p + n * (o + e * w / 2)), zz + up - d * thick) for e, d in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
            self.h.loft("Trim" if up == 0 else "Rail", side(a, z + 0.1), side(b, 0.45))
        for i in range(7):
            p, q = a.lerp(b, i / 6), (z + 0.1) * (1 - i / 6) + 0.45 * i / 6
            for e in (-1, 1):
                self.h.block("Rail", p + n * (e * wide / 2), n, 0.07, 0.07, q, q + 1)
        # The posts in the river bed that hold the boat in its place.
        for e in (-0.32, 0.32):
            self.h.turned("Iron", *self.at(self.long * e, k * (self.wide / 2 + 0.7)), [(0.35, 0), (0.35, 4.2), (0, 4.5)], 8)

    def bridge(self, s, z, half=2.4):
        """The wheelhouse, with a mast and lights behind it."""
        top = self.house(s - 2.2, s + 2.2, half, z, 2.3, 1.3, 1.05, band=True, sill=0.9)
        self.h.block("Trim", self.at(s - 1.4, 0), self.u, 0.16, 0.16, top, top + 4)
        self.h.block("Trim", self.at(s - 1.4, 0), self.v, 2, 0.1, top + 2.6, top + 2.7)
        return top

    def funnel(self, s, z, mat="Stripe"):
        self.h.turned(mat, *self.at(s, 0), [(0.85, z), (0.75, z + 1.7)], 12)
        self.h.turned("Dark", *self.at(s, 0), [(0.77, z + 1.7), (0.74, z + 2.1), (0, z + 2.1)], 12)

    def awning(self, back, front, half, z, high=2.4, mat="Sail"):
        for s in (back + 0.3, (back + front) / 2, front - 0.3):
            for t in (-half + 0.3, half - 0.3):
                self.h.block("Trim", self.at(s, t), self.u, 0.1, 0.1, z, z + high)
        ridge = lambda s: [(*self.at(s, -half), z + high), (*self.at(s, half), z + high), (*self.at(s, 0), z + high + 0.7)]
        self.h.loft(mat, ridge(back), ridge(front))

    def parasols(self, spots, z, mats=("Sail", "Wall")):
        for i, (s, t) in enumerate(spots):
            x, y = self.at(s, t)
            self.h.block("Trim", (x, y), self.u, 0.08, 0.08, z, z + 2.2)
            self.h.turned(mats[i % len(mats)], x, y, [(1.5, z + 2.05), (0, z + 2.7)], 8, math.pi / 8)
            self.h.turned("Deck", x, y, [(0.5, z + 0.72), (0, z + 0.76)], 8)


def hotel(h, b, name, bow, bank, floors, long=None, setback=0):
    """A hotel ship: rows of cabins the length of the hull, and a sun deck with the wheelhouse in front."""
    o = Boat(h, b, bow)
    o.hull(1.8, bow=o.wide * 0.9)
    front, back, half = o.long / 2 - o.bow - 1.2, -o.long / 2 + 1.6, o.wide / 2 - 0.9
    z = o.deck
    for i in range(floors):
        cut = i * setback
        z = o.house(back + cut * 0.6, front - cut, half - i * 0.12, z, STOREY, 2.5)
    o.rail(o.plan(back + (floors - 1) * setback * 0.6, front - (floors - 1) * setback, half), z)
    o.bridge(front - (floors - 1) * setback - 3.2, z)
    o.funnel(back + 5, z)
    if floors < 3:
        o.awning(-o.long * 0.18, o.long * 0.1, half - 0.4, z)
    o.rail(o.plan(o.long / 2 - o.bow - 1, o.long / 2 - 0.5, o.wide / 2 - 0.25, o.bow - 0.8), o.deck)
    h.turned("Iron", *o.at(o.long / 2 - 2.6, 0), [(0.35, o.deck), (0.35, o.deck + 0.7), (0, o.deck + 0.75)], 8)
    o.name(back, front, half + 0.1, z + 0.3, name, 0.95, "Letters", most=0.85 * len(name), board="Stripe")
    o.gangway(-o.long * 0.1, bank)
    return o


def club(h, b, name, bow, bank, glass=0.6, tent=True, pointed=True):
    """A low floating club or restaurant: a glazed room on a flat hull, and a terrace on the rest."""
    o = Boat(h, b, bow)
    o.hull(1.2, bow=5 if pointed else 0, stern=0.5)
    end, half = o.long / 2, o.wide / 2
    split = -end + o.long * glass
    z = o.house(-end + 1.2, split, half - 0.9, o.deck, 3.1, 2.2, 2.1, band=True, sill=0.5)
    o.rail(o.plan(-end + 0.3, end - 0.6, half - 0.25, o.bow, 0), o.deck)
    o.name(-end + 1.2, split, half - 0.5, z + 0.3, name, 1.0, "Letters", most=0.9 * len(name), board="Stripe")
    span = end - o.bow - split
    if tent:
        o.awning(split + 1, split + 1 + span * 0.55, half - 0.8, o.deck, mat="Wall")
    n = max(1, int(span / 3.6))
    o.parasols([(split + 2 + span * (0.62 if tent else 0.1) + i * 3.6 * (0.4 if tent else 0.9), t) for i in range(n) for t in (-half * 0.5, half * 0.5) if split + 2 + span * (0.62 if tent else 0.1) + i * 3.6 * (0.4 if tent else 0.9) < end - 2], o.deck)
    o.gangway(-o.long * 0.12, bank)
    return o


def whale(h, b, name, bow, bank):
    """The Pink Whale, a small bar in pink."""
    o = Boat(h, b, bow)
    o.hull(1.3, bow=3.5, stern=1, mat="Pink", stripe="Wall")
    end, half = o.long / 2, o.wide / 2
    z = o.house(-end + 0.9, end - 5, half - 0.7, o.deck, 2.6, 1.7, 1.3, mat="Pink", band=True)
    o.rail(o.plan(-end + 0.8, end - 5, half - 0.6), z)
    o.parasols([(-end + 2.4, 0), (-end + 5.6, 0)], z, ("Pink", "Wall"))
    o.rail(o.plan(end - 4.8, end - 0.5, half - 0.2, 3), o.deck)
    o.name(-end + 0.9, end - 5, half - 0.7, z - 0.55, name, 0.42, "Wall")
    o.gangway(None, bank, wide=1.2)


def tanker(h, b, name, bow, bank):
    """Tanker Boat, an old tanker with a bar and a big open deck."""
    o = Boat(h, b, bow)
    o.hull(1.5, bow=3.8, stern=1, mat="Rust", stripe="Dark")
    end, half = o.long / 2, o.wide / 2
    z = o.house(-end + 0.7, -end + 5, half - 0.8, o.deck, 2.5, 1.5, 1.2)
    o.bridge(-end + 2.8, z, 1.5)
    o.awning(-end + 5.6, end - 4.4, half - 0.4, o.deck)
    o.rail(o.plan(-end + 5.2, end - 0.5, half - 0.2, 3.4), o.deck)
    o.name(-end + 1.2, end - 3.6, half - 0.05, 0.62, name, 0.55, "Letters")
    o.gangway(0.5, bank, wide=1.2)


def barge(h, b, name, bow, bank):
    """A cargo barge at its berth in the harbour, with the small tug that pushes it."""
    # The outline is the barge's and a footbridge's together, so the long side is measured on its own.
    ring = [Vector(p) for p in lonlat(b["g"], b["c"]).exterior.coords]
    p, q = max(zip(ring, ring[1:]), key=lambda e: (e[1] - e[0]).length)
    o = Boat(h, b, bow)
    o.u = (q - p).normalized() * (1 if (q - p).dot(Vector(bow)) > 0 else -1)
    o.v = Vector((-o.u.y, o.u.x))
    whole, o.wide = (q - p).length, 7.5
    inward = o.v if o.v.dot(Vector((0, 0)) - (p + q) / 2) > 0 else -o.v
    berth = (p + q) / 2 + inward * 1.5
    tug = 13
    o.c, o.long = berth + o.u * (tug / 2), whole - tug - 1
    # The footbridge, where the outline has it: from the far corner on the bank to the barge.
    far = max(ring, key=lambda r: abs((r - p).dot(o.v)))
    near = far - inward * (abs((far - p).dot(o.v)) - 6)
    h.block("Deck", (far + near) / 2, o.v, (far - near).length, 2.4, 0.1, 0.5)
    o.hull(2.0, bow=5, stern=0.6, mat="Rust", stripe="Rust")
    end, half = o.long / 2, o.wide / 2
    n = 5
    span = (o.long - 9) / n
    for i in range(n):
        s = -end + 2.2 + span * (i + 0.5)
        h.block("Iron", o.at(s, 0), o.u, span - 0.5, o.wide - 1.8, 2, 2.9)
        for k in (-0.25, 0.25):
            h.block("Trim", o.at(s + span * k, 0), o.u, 0.25, o.wide - 1.6, 2.9, 3.02)
    o.rail(o.plan(-end + 0.2, end - 0.4, half - 0.15, 5), o.deck, gap=3)
    o.c, o.long, o.wide = berth - o.u * ((whole - tug) / 2), tug, 6
    o.hull(1.6, bow=0.6, stern=1.5, mat="Stripe", stripe="Wall")
    z = o.house(-3.4, 3.6, 2.1, o.deck, 2.4, 1.6, 1.0)
    o.bridge(1.4, z, 1.7)
    o.funnel(-2, z, "Sail")
    o.rail(o.plan(-6.2, 5.8, 2.8), o.deck)


WEST, EAST, SOUTH = (-1, 0), (1, 0), (0, -1)
STYLES = {
    # plot: how to draw it, its name on the side, which way the bow points (west is upstream), and metres
    # from its side to the bank (positive to the left of the bow).
    1005898: lambda h, b: hotel(h, b, "MARINA BOTEL", WEST, -20, 2, setback=1.5),
    1003845: lambda h, b: hotel(h, b, "BOTEL PRESSBURG", WEST, -13, 3, setback=3.0),
    1008375: lambda h, b: hotel(h, b, "BOTEL GRACIA", WEST, -14, 3),
    1008361: lambda h, b: club(h, b, "RIVA", WEST, -11, 0.62),
    1008377: lambda h, b: club(h, b, "RIVER'S CLUB", WEST, 15, 0.45),
    1010784: lambda h, b: club(h, b, "PONTON", WEST, 14, 0.5, tent=False, pointed=False),
    1005914: lambda h, b: whale(h, b, "PINK WHALE", SOUTH, 14),
    1005917: lambda h, b: tanker(h, b, "TANKER BOAT", WEST, -18),
    1015755: lambda h, b: barge(h, b, "", EAST, 0),
}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for i in map(int, args[1:] or BOATS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", i)
        h = House(**COLOURS, Pink="e58aa8", Rust="8a4a35")
        STYLES[i](h, SHAPES[str(i)])
        ob = export(h, f"ba_{i}", SHAPES[str(i)]["c"], args[0])
        if "--render" in sys.argv:
            render(ob, f"{args[0]}/{i}.png", max(ob.dimensions.x, ob.dimensions.y) * 0.72, 4)


if __name__ == "__main__":
    main()
