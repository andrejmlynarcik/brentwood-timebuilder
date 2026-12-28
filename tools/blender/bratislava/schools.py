"""The schools of Petržalka, all in the look of the Pan-European University (1010288, drawn by lake.py),
which Andrej picked as the standard. Most stand on the same plan as the university, turned or mirrored:
the university's plan is laid over each outline to find which part is which, and that part is then drawn
as it is there. Schools on other plans get the same walls, windows, roofs and red panel on their own outline.
Usage: python schools.py <out folder> [ids…] [--render] [--turn=<degrees>]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from centres import looks, outer, plan, plant  # noqa: E402
from kit import House, axes, export, render, tidy  # noqa: E402
from lake import COLOURS, GLOW, PAINT, UNI, entrance, louvres, metal, part, red_wing  # noqa: E402
from landmarks import SHAPES  # noqa: E402
from landmarks_list import LAKE, SCHOOLS  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import split, unary_union  # noqa: E402

STANDARD = SHAPES[str(LAKE["university"])]
MODEL = plan(STANDARD)
ROLES = {name: part(STANDARD, i) for name, i in UNI.items()}
SAME_PLAN = 0.62  # how much of the outlines has to overlap


def overlap(a, b):
    both = a.intersection(b).area
    return both / (a.area + b.area - both)


def lay_over(p):
    """The university's plan laid over an outline as well as it goes: (overlap, move, turn a direction)."""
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
    """Which role each part of a school has. A part that covers two of the university's is cut in two along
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


def standard(h, s, name, over):
    _, move, turn = over
    to = lambda x, y: (turn[0] * x + turn[1] * y, turn[2] * x + turn[3] * y)
    roles = {n: affinity.affine_transform(r, move) for n, r in ROLES.items()}
    whole = plan(s)
    found = []
    for i in range(len(s["parts"])):
        for role, p in pieces(part(s, i), roles):
            floors = s["parts"][i].get("floors", 3)
            if role is None or (role != "link" and p.area < 45):
                role = "link" if floors < 2 and p.area < 120 else "low" if floors < 3 else "tall"
            if role == "link" and p.area > 120:
                role = "low" if floors < 3 else "tall"
            # without slivers, which the roof's edge would turn into spikes
            found.append((role, tidy(p.buffer(-0.6, join_style="mitre", mitre_limit=2).buffer(0.6, join_style="mitre", mitre_limit=2), 0.3)))
    if not any(r == "gate" for r, _ in found):
        print("no gate", s["c"])
    draw(h, whole, found, to, name)


def fill(h, whole, drawn):
    """A plain ground floor wherever nothing else stands. Courtyards too: the plot's base, which glows at
    night, would show in them."""
    rest = Polygon(whole.exterior).difference(unary_union([p.buffer(0.02) for p in drawn]))
    rest = rest.buffer(-0.3, join_style="mitre").buffer(0.3, join_style="mitre")
    for p in getattr(rest, "geoms", [rest]):
        if p.area > 4:
            h.solid_block("Vent", tidy(p), 0, 3.2)


def draw(h, whole, found, to, name):
    east, west, front = to(1, 0), to(-1, 0), to(0, 1)
    of = lambda *names: [p for r, p in found if r in names]
    fill(h, whole, of("tower", "middle", "low", "hall", "tall", "wing"))  # under the entrance, and the links
    for i, p in enumerate(of("low", "hall")):
        louvres(h, p, 8.4 - 0.05 * i)
    for i, p in enumerate(of("tower", "tall")):
        metal(h, p, 0, 14.4 - 0.05 * i, (east, west))
        plant(h, p, 14.4 - 0.05 * i, 2 + i, 8)
    for i, p in enumerate(of("middle")):
        metal(h, p, 0, 14 - 0.05 * i, (west,))
    for i, p in enumerate(of("gate")):
        entrance(h, p, west, front, "" if i else name)
    for i, p in enumerate(of("wing")):
        red_wing(h, p, west, front)
    for i, p in enumerate(of("low", "hall")):
        plant(h, p, 8.4 - 0.05 * i, 8 + i, 6, 0, 4)


def own_plan(h, s, name):
    """A school of another shape: each part as white panels with bands of windows, single storeys as glass
    behind slats, and a red panel leaning on an end wall."""
    parts = [(part(s, i), q.get("floors", 2)) for i, q in enumerate(s.get("parts", []))]
    parts = parts or [(plan(s), s.get("floors") or max(1, round((s["h"] - 1.4) / 3)))]
    whole = plan(s)
    fill(h, whole, [p for p, _ in parts])
    walls = []
    for i, (p, floors) in enumerate(sorted(parts, key=lambda q: -q[0].area)):
        _, u, long, wide = axes(p)
        v = (-u.y, u.x)
        z = max(4.4, floors * 3.6) - 0.05 * i
        if floors < 2 and len(parts) > 1:
            louvres(h, p, z)
        else:
            ways = [v, (-v[0], -v[1])]
            if p.area < 0.8 * long * wide:  # wings in both directions
                ways += [tuple(u), tuple(-u)]
            metal(h, p, 0, z, ways)
        plant(h, p, z, i, 5)
        walls += [(w, z, any(looks(w, *k) for k in ((u.x, u.y), (-u.x, -u.y)))) for w in outer(h, p)
                  if whole.exterior.distance(Point(w.p(w.len / 2, 0, 0)[:2])) < 0.6]
    middle = lambda w: Point(w.p(w.len / 2, 0, 0)[:2])
    walls = [q for q in walls if whole.convex_hull.exterior.distance(middle(q[0])) < 2] or walls  # not in a recess
    ends = [q for q in walls if q[2] and 5 < q[0].len < 22] or walls
    w, z, _ = max(ends, key=lambda q: (round(q[1]), q[0].len))
    w.slab("Red", [(0.4, 0), (w.len * 0.55, 0), (w.len * 0.5, z + 1.2), (1.4, z + 0.4)], 0.15, 0.7)
    if name:
        w, z, _ = max((q for q in walls if q[0] is not w), key=lambda q: q[0].len)
        m = w.len / 2
        w.rect("Trim", m - 3.4, m + 3.4, 2.9, 3.4, 0, 2.2)
        h.pane("Shop", w, m - 2.6, m + 2.6, 0.1, 2.9, 0.12)
        h.text(w, m, z - 0.78, 0.62, name, "Dark", 0.16, w.len - 1.6)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for i in map(int, args[1:] or SCHOOLS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = SHAPES[str(i)]
        over = lay_over(plan(s)) if s.get("parts") else (0,)
        print("#", i, SCHOOLS[i], round(over[0], 2))
        h = House(**{**COLOURS, **PAINT["university"]})
        if over[0] > SAME_PLAN:
            standard(h, s, SCHOOLS[i], over)
        else:
            own_plan(h, s, SCHOOLS[i])
        ob = export(h, f"ba_{i}", s["c"], args[0], GLOW)
        if "--render" in sys.argv:
            turn = next((float(a[7:]) for a in sys.argv if a.startswith("--turn=")), 0)
            render(ob, f"{args[0]}/{i}.png", max(ob.dimensions.x, ob.dimensions.y) * 0.8 + ob.dimensions.z * 0.5, ob.dimensions.z * 0.5, turn)


if __name__ == "__main__":
    main()
