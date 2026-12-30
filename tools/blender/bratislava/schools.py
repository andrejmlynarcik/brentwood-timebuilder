"""The schools and nurseries of Petržalka, all in the look of the school at Budatínska 61 (1007678), which
Andrej picked as the standard: pale green panels with bands of white windows, dark green blind ends,
brick-red feet and dark flat roofs. It was drawn from photos (Wikimedia Commons, imhd.sk, mapy.com,
skoly.sk). Many schools stand on its plan, turned or mirrored: the plan is laid over each outline to find
which part is which, and that part is then drawn as it is there. The others get the same walls and roofs
on their own outline.
Usage: python schools.py <out folder> [ids…] [--render] [--turn=<degrees>]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from centres import looks, outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export, parts_of, render, tidy  # noqa: E402
from lake import longest, part, strip  # noqa: E402
from landmarks import SHAPES  # noqa: E402
from landmarks_list import SCHOOLS  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import split, unary_union  # noqa: E402

COLOURS = dict(
    Mint="bfd6c0", Pier="7fb197", Green="378462", Seam="a9c9b5", Brick="8f3d32", Frame="f3f5f1", Glass="46606b", Shop="5f7d88",
    Trim="d3dbd2", Flat="6d716f", Vent="9aa1a4", Plinth="a7a59d", White="eceeea", Dark="33363a", Letters="24523f",
)
GLOW = {"Glass": 0.05, "Shop": 0.3}
STOREY, FOOT = 3.4, 0.7
STANDARD = SHAPES["1007678"]
MODEL = plan(STANDARD)
# Its parts in shapes.json: the classrooms in three blocks along one side, the gym, the canteen's wing.
ROLES = {n: part(STANDARD, i) for n, i in dict(south=0, wing=1, low=2, terrace=3, middle=4, hall=5, porch=6, tower=7).items()}
FLOORS = dict(tower=5, middle=3, south=3, wing=3, tall=3)
SAME_PLAN = 0.62  # how much of the outlines has to overlap
DEEP = 3.0  # panes stand this many times further out than in other models


class School(House):
    """A House whose window panes, plinths and bands stand well clear of the walls. The panes are
    only centimetres apart (3 to 13 cm in other models), which z-fights at a distance in the game;
    here 9 to 39 cm keeps every window, frame and pier apart from the wall behind it."""

    def pane(self, mat, w, s0, s1, z0, z1, d):
        return super().pane(mat, w, s0, s1, z0, z1, d * DEEP)


def joint(role, end):
    """The glazed stairs between two blocks, set back at both sides: the strip they take from the block,
    and the narrower strip they stand on."""
    r = ROLES[role]
    c, u, long, wide = axes(r)
    u = u if u.y > 0 else -u
    v = Vector((-u.y, u.x))
    m = c + u * end * (long / 2 - 2.1)
    strip4 = lambda half, deep: Polygon([tuple(m + u * i * deep + v * j * half) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return strip4(wide, 2.1), strip4(wide / 2 - 1.7, 2.3)


JOINTS = {"tower": joint("tower", -1), "south": joint("south", 1)}


def overlap(a, b):
    both = a.intersection(b).area
    return both / (a.area + b.area - both)


def lay_over(p):
    """The standard plan laid over an outline as well as it goes: (overlap, move, turn a direction)."""
    best = (0,)
    _, u, _, _ = axes(p)
    _, v, _, _ = axes(MODEL)
    for flip in (1, -1):
        for quarter in range(4):
            a = math.degrees(math.atan2(u.y, u.x) - flip * math.atan2(v.y, v.x)) + quarter * 90
            k, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            m4 = (k, -s * flip, s, k * flip)
            shape = affinity.affine_transform(MODEL, (*m4, 0, 0))
            c = shape.centroid
            x, y = p.centroid.x - c.x, p.centroid.y - c.y
            here = (0,)
            for step in (6, 2, 0.5):
                x0, y0 = (here[1:] if len(here) > 1 else (x, y))
                for i in range(-4, 5):
                    for j in range(-4, 5):
                        q = (x0 + i * step, y0 + j * step)
                        here = max(here, (overlap(affinity.translate(shape, *q), p), *q))
            if here[0] > best[0]:
                best = (here[0], (*m4, *here[1:]), m4)
    return best


def pieces(p, roles):
    """Which role each part of a school has. A part that covers two of the standard plan's is cut in two along
    the line through one of its corners that tells them apart best."""
    fit = lambda g: max(((g.intersection(r).area, n) for n, r in roles.items()), default=(0, None))
    area, name = fit(p)
    best = (area + max(60, p.area * 0.12), None)
    _, u, _, _ = axes(p)
    for x, y in p.exterior.coords[:-1]:
        for d in (u, Vector((-u.y, u.x))):
            cut = split(p, LineString([(x - d.x * 200, y - d.y * 200), (x + d.x * 200, y + d.y * 200)])).geoms
            if len(cut) == 2 and min(g.area for g in cut) > 90:
                fits = [fit(g) for g in cut]
                if fits[0][1] != fits[1][1] and sum(f[0] for f in fits) > best[0]:
                    best = (sum(f[0] for f in fits), cut)
    if best[1]:
        return [q for g in best[1] for q in pieces(tidy(g, 0.3), roles)]
    return [(name if area > 0.3 * p.area else None, p)]


def clean(p, r=0.6):
    """Without slivers, which the roof's edge would turn into spikes."""
    return tidy(p.buffer(-r, join_style="mitre", mitre_limit=2).buffer(r, join_style="mitre", mitre_limit=2), 0.3)


# ------------------------------------------------------------------------------ walls
def top(floors):
    return FOOT + floors * STOREY + 0.35


def bands(h, w, floors, foot="Brick"):
    """A long side: on every floor groups of white windows, four wide, between narrow green piers."""
    n = max(1, round(w.len / 6.2))
    bay = w.len / n
    h.pane(foot, w, 0, w.len, 0, FOOT, 0.04)
    for i in range(n):
        a, b = i * bay + 0.28, (i + 1) * bay - 0.28
        if i:
            h.pane("Seam", w, i * bay - 0.04, i * bay + 0.04, FOOT, top(floors), 0.03)
        if b - a < 0.8:
            continue
        k = max(1, round((b - a) / 1.45))
        one = (b - a - 0.08) / k
        for f in range(floors):
            z = FOOT + f * STOREY + 0.95
            for s in {i * bay, (i + 1) * bay}:
                h.pane("Pier", w, max(0, s - 0.28), min(w.len, s + 0.28), z, z + 1.95, 0.045)
            h.pane("Frame", w, a, b, z, z + 1.95, 0.05)
            for j in range(k):
                x0, x1 = a + 0.08 + j * one, a + (j + 1) * one
                h.pane("Glass", w, x0, x1, z + 0.08, z + 0.5, 0.07)
                h.pane("Glass", w, x0, x1, z + 0.6, z + 1.87, 0.07)


def blind(h, w, z, slot=False):
    """An end wall of dark green pebbled panels with pale joints, on some with a slot of landing windows."""
    h.pane("Green", w, 0, w.len, 0, z, 0.03)
    n = max(1, round(w.len / 1.6))
    for i in range(1, n):
        h.pane("Seam", w, w.len * i / n - 0.06, w.len * i / n + 0.06, 0, z, 0.045)
    for f in range(1, int(z / STOREY / 2) + 1):
        h.pane("Seam", w, 0, w.len, FOOT + f * 2 * STOREY - 0.04, FOOT + f * 2 * STOREY + 0.04, 0.045)
    if slot and w.len > 9:
        stairs(h, w, w.len / 2 - 1.2, w.len / 2 + 1.2, z)


def stairs(h, w, a, b, z):
    """White panels with rows of small windows, a turn of the stairs apart."""
    h.pane("White", w, a, b, 0, z, 0.06)
    n = max(1, round((b - a) / 1.2))
    one = (b - a - 0.2) / n
    for k in range(1, int((z - 1.2) / 1.7) + 1):
        for j in range(n):
            h.pane("Glass", w, a + 0.2 + j * one, a + (j + 1) * one, k * 1.7 - 0.4, k * 1.7 + 0.75, 0.08)


def block(h, p, floors, sides, drop=0.0, slot=False):
    """Classrooms: windows on the walls that look to one of `sides`, blind ends."""
    z = top(floors) - drop
    h.shell("Mint", p, 0, z)
    for w in outer(h, p):
        if any(looks(w, *d) for d in sides):
            bands(h, w, floors)
        else:
            blind(h, w, z, slot)
    roof(h, p, z, 0.35)
    plant(h, p, z, floors, 5)
    return z


def gym(h, p, sides, z=8.7):
    """The sports hall: two rows of small windows high up with a green strip between them."""
    h.shell("Mint", p, 0, z)
    for w in outer(h, p):
        if not any(looks(w, *d) for d in sides):
            blind(h, w, z)
            continue
        h.pane("Brick", w, 0, w.len, 0, 1.3, 0.04)
        a, b = min(3.0, w.len * 0.1), w.len - min(3.0, w.len * 0.1)
        h.pane("Green", w, a, b, 4.9, 5.7, 0.05)
        n = max(1, round((b - a) / 1.9))
        one = (b - a) / n
        for z0, z1 in ((3.4, 4.9), (5.7, 6.8)):
            h.pane("Frame", w, a, b, z0, z1, 0.05)
            for i in range(n):
                h.pane("Glass", w, a + i * one + 0.12, a + (i + 1) * one - 0.12, z0 + 0.12, z1 - 0.12, 0.07)
    roof(h, p, z, 0.35)


def ground(h, p, z=4.3):
    """A single storey: glass between white posts under a green edge, on a brick-red foot."""
    h.shell("Shop", p, 0, z)
    for w in outer(h, p):
        h.pane("Brick", w, 0, w.len, 0, 0.9, 0.05)
        n = max(1, round(w.len / 3))
        for i in range(n + 1):
            s = w.len * i / n
            h.pane("Frame", w, max(0, s - 0.14), min(w.len, s + 0.14), 0.9, z - 0.9, 0.06)
    strip(h, p, z - 1.1, z, "Mint", 0.12)
    roof(h, p, z, 0.25)


def stair_flight(h, w, a, b, high, d0, deep):
    for i in range(5):
        w.rect("Plinth", a, b, 0, high * (5 - i) / 5, d0, d0 + deep * (i + 1) / 5)


def entrance(h, w, name, wide=9.0, floor=1.4):
    """Wide steps up to white doors under a green canopy with the school's name on it."""
    m = w.len / 2
    a, b = m - min(wide, w.len - 0.6) / 2, m + min(wide, w.len - 0.6) / 2
    stair_flight(h, w, a, b, floor, 2.4, 2.6)
    w.rect("Plinth", a, b, 0, floor, 0, 2.4)
    w.rect("Mint", a - 0.2, b + 0.2, floor + 3.0, floor + 4.3, 0, 2.6)
    for s in (a, b):
        w.rect("White", s - 0.15, s + 0.15, 0, floor + 3.0, 2.0, 2.4)
    n = max(2, round((b - a) / 1.5))
    one = (b - a) / n
    h.pane("Frame", w, a, b, floor, floor + 3.0, 0.1)
    for i in range(n):
        h.pane("Shop", w, a + i * one + 0.1, a + (i + 1) * one - 0.1, floor + 0.12, floor + 2.2, 0.13)
        h.pane("Shop", w, a + i * one + 0.1, a + (i + 1) * one - 0.1, floor + 2.32, floor + 2.9, 0.13)
    if name:
        h.text(w, m, floor + 3.36, 0.62, name, "Letters", 2.65, b - a - 0.3)


def porch(h, w):
    """The brown glazed box on steps in front of the stairs between two blocks."""
    a, b = 0.1, w.len - 0.1
    w.rect("Plinth", a, b, 0, 1.7, 0, 3.0)
    w.rect("Shop", a + 0.1, b - 0.1, 1.7, 4.6, 0, 2.7)
    for i in range(4):
        s = a + 0.1 + (b - a - 0.4) * i / 3
        w.rect("Brick", s, s + 0.2, 1.7, 4.6, 2.6, 2.8)
    w.rect("Brick", a - 0.4, b + 0.4, 4.6, 5.1, 0, 3.6)
    stair_flight(h, w, a, b, 1.7, 3.0, 2.6)


# ------------------------------------------------------------------------------ whole schools
def fill(h, whole, drawn):
    """A plain ground floor wherever nothing else stands. Courtyards too: the plot's base, which glows at
    night, would show in them."""
    rest = Polygon(whole.exterior).difference(unary_union([p.buffer(0.02) for p in drawn]))
    rest = rest.buffer(-0.3, join_style="mitre").buffer(0.3, join_style="mitre")
    for p in parts_of(rest):
        if p.area > 4:
            h.solid_block("Mint", tidy(p), 0, 3.2)


def standard(h, s, name, over):
    _, move, turn = over
    to = lambda x, y: (turn[0] * x + turn[1] * y, turn[2] * x + turn[3] * y)
    lay = lambda g: affinity.affine_transform(g, move)
    roles = {n: lay(r) for n, r in ROLES.items()}
    found = []
    for i, q in enumerate(s["parts"]):
        for role, p in pieces(part(s, i), roles):
            if role is None:
                role = "terrace" if q.get("floors", 3) < 2 else "low" if q["floors"] < 3 else "tall"
            if role in JOINTS:
                taken, stands = map(lay, JOINTS[role])
                found += [("joint" if role == "tower" else "joint2", clean(g)) for g in parts_of(p.intersection(stands)) if g.area > 20]
                p = p.difference(taken)
            p = clean(p, 1.3 if role in FLOORS else 0.6)
            found.append((role if role == "porch" or p.area > 45 else "terrace", p))
    fill(h, plan(s), [p for r, p in found if r != "porch"])
    east, west, south = to(1, 0), to(-1, 0), to(0, -1)
    of = lambda *names: [p for r, p in found if r in names]
    for i, (role, p) in enumerate(found):
        drop = 0.04 * i
        if role in FLOORS:
            block(h, p, FLOORS[role], (east, west), drop, role == "tower")
        elif role == "hall":
            gym(h, p, (east, west), 8.7 - drop)
        elif role == "low":
            block(h, p, 2, (east, west, south), drop)
        elif role == "terrace":
            ground(h, p, 4.3 - drop)
        elif role.startswith("joint"):
            z = top(FLOORS["tower" if role == "joint" else "south"]) - 0.6 - drop
            h.shell("White", p, 0, z)
            for w in outer(h, p):
                stairs(h, w, 0, w.len, z)
            roof(h, p, z, 0.2)
            porch(h, longest(h, p, *east))
    doors = of("low") or of("middle", "tall")
    entrance(h, longest(h, max(doors, key=lambda p: p.area), *south), name)


def own_plan(h, s, name):
    """A school of another shape: the same walls on its own parts, blind ends where a part is a plain bar."""
    parts = [(part(s, i), q.get("floors", 2)) for i, q in enumerate(s.get("parts", []))]
    parts = parts or [(plan(s), s.get("floors") or max(1, round((s["h"] - 1.4) / 3)))]
    whole = plan(s)
    fill(h, whole, [p for p, _ in parts])
    walls = []
    for i, (p, floors) in enumerate(sorted(parts, key=lambda q: -q[0].area)):
        _, u, long, wide = axes(p)
        v = (-u.y, u.x)
        z = 4.3 - 0.04 * i
        if floors < 2 and len(parts) > 1:
            ground(h, p, z)
        else:
            sides = [v, (-v[0], -v[1])]
            if p.area < 0.8 * long * wide or long < 1.25 * wide:  # wings in both directions, or a square
                sides += [tuple(u), tuple(-u)]
            z = block(h, p, floors, sides, 0.04 * i)
        walls += [(w, z) for w in outer(h, p) if whole.exterior.distance(middle(w)) < 0.6]
    front = [q for q in walls if whole.convex_hull.exterior.distance(middle(q[0])) < 2] or walls  # not in a recess
    if name:
        w, z = max(front, key=lambda q: q[0].len)
        entrance(h, w, name, floor=min(1.4, max(0.3, z - 4.3)))  # low enough for the canopy to stay under the roof


def middle(w):
    return Point(w.p(w.len / 2, 0, 0)[:2])


def nursery(h, s, name):
    """A smaller Petržalka nursery: a low, flat-roofed courtyard kindergarten, with brick-red
    ground band, pale classroom walls, deep green end walls and a white entrance canopy."""
    from shapely import affinity
    whole = plan(s)
    h.shell("Mint", whole, 0.0, 4.8)
    for w in outer(h, whole):
        h.pane("Brick", w, 0, w.len, 0.0, 0.9, 0.04)
        h.pane("Mint", w, 0, w.len, 0.9, 4.35, 0.05)
        n = max(2, round(w.len / 2.8))
        bay = w.len / n
        for i in range(n):
            a = i * bay + 0.22
            b = (i + 1) * bay - 0.22
            h.pane("Frame", w, a, b, 1.25, 3.75, 0.07)
            h.pane("Glass", w, a + 0.14, b - 0.14, 1.38, 2.42, 0.09)
            h.pane("Glass", w, a + 0.14, b - 0.14, 2.52, 3.62, 0.09)
            h.pane("Pier", w, max(0, i * bay - 0.12), min(w.len, i * bay + 0.12), 1.18, 3.82, 0.075)
    roof(h, whole, 4.8, 0.25)
    plant(h, whole, 4.8, 2, 5)
    # Entrance facing the public street is drawn as a deep white canopy over child-height doors.
    front = max(h.walls(whole), key=lambda w: w.len)
    entrance(h, front, name, wide=6.8, floor=1.0)

NURSERIES = {
    1005822, 1010154, 1007602, 1010585, 1007911, 1008088, 1007798, 1007903,
    1010726, 1008293, 1007588, 1011953, 1008266, 1014201, 1012367, 1010504,
    1015389, 1013925, 1013968, 1012371, 1012050, 1010399, 1013607, 1011865,
}

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for i in map(int, args[1:] or SCHOOLS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = SHAPES[str(i)]
        over = lay_over(plan(s)) if s.get("parts") else (0,)
        print("#", i, SCHOOLS[i], round(over[0], 2))
        h = School(**COLOURS)
        if i in NURSERIES:
            nursery(h, s, SCHOOLS[i])
        elif over[0] > SAME_PLAN:
            standard(h, s, SCHOOLS[i], over)
        else:
            own_plan(h, s, SCHOOLS[i])
        ob = export(h, f"ba_{i}", s["c"], args[0], GLOW)
        if "--render" in sys.argv:
            turn = next((float(a[7:]) for a in sys.argv if a.startswith("--turn=")), 0)
            render(ob, f"{args[0]}/{i}.png", max(ob.dimensions.x, ob.dimensions.y) * 0.8 + ob.dimensions.z * 0.5, ob.dimensions.z * 0.5, turn)


if __name__ == "__main__":
    main()
