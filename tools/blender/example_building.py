"""A first building to learn from: a brick shop on the real outline of any plot. MODELLING_GUIDE.md
explains it step by step. Copy it for a new building, and never ship it as it is: its look is made up.

    pip install bpy                    (needs the Python version that bpy asks for)
    python tools/blender/example_building.py <plot id> <out folder>
    python tools/blender/example_building.py <lon,lat>       only lists the plots nearest to a place

Or with Blender itself: blender --background --python tools/blender/example_building.py -- <the same>
Writes example_<plot id>.glb and a picture of it. Units are metres, x east, y north, z up.
"""
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lowpoly import Model  # noqa: E402

DATA = os.path.join(HERE, "../../public/data")


def plots():
    """Every plot of both cities as id, plot. In the old town the id is the place in the list."""
    yield from enumerate(json.load(open(f"{DATA}/brentwood.json", encoding="utf8"))["plots"])
    for f in glob.glob(f"{DATA}/tiles/*_*.json") + glob.glob(f"{DATA}/bratislava/tiles/*_*.json"):
        for p in json.load(open(f, encoding="utf8"))["plots"]:
            if "id" in p:
                yield p["id"], p


def colour(hex_, rough=0.9):
    """'a5573f' from a colour picker, as the linear colour that Blender wants."""
    c = [int(hex_[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c), rough, 0


args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
if "," in args[0]:
    lon, lat = map(float, args[0].split(","))
    away = lambda p: math.hypot((p["c"][0] - lon) * math.cos(math.radians(lat)), p["c"][1] - lat) * 111000
    for i, p in sorted(((i, p) for i, p in plots() if p["k"] != "park"), key=lambda q: away(q[1]))[:5]:
        print(f"plot {i}: {p['k']}, {p.get('n', 'no name')}, {away(p):.0f} m away, height {p['h']} m on the map")
    sys.exit()
PLOT, OUT = int(args[0]), os.path.abspath(args[1])
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---- 1. The outline, in metres from the middle of the plot
plot = next(p for i, p in plots() if i == PLOT)
lon0, lat0 = plot["c"]
KX, KY = 111320 * math.cos(math.radians(lat0)), 110540  # metres in a degree
ring = [((x - lon0) * KX, (y - lat0) * KY) for x, y in plot["g"][:-1]]
if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) < 0:
    ring.reverse()  # lowpoly.py wants it anticlockwise

m = Model({
    "Brick": colour("a5573f"), "Roof": colour("5f666f"), "White": colour("f1eee6"),
    "Glass": colour("33424d", 0.25), "Board": colour("1f4e79"), "Door": colour("2b2f33"),
})
walls = [m.wall(a, b) for a, b in zip(ring, ring[1:] + ring[:1])]
for i, w in enumerate(walls):
    print(f"wall {i}: {w.len:.1f} m long, faces {math.degrees(math.atan2(w.n.x, w.n.y)) % 360:.0f} degrees")

# ---- 2. The big shapes
FRONT = 3  # the wall on the street, from the list just printed (0 = north, 90 = east, 180 = south)
EAVES, RIDGE = 5.6, 8.2  # heights of the top of the walls and the top of the roof
m.prism("Brick", ring, 0, EAVES)
if len(ring) == 4:  # a pitched roof with its ridge along the front
    a, b, c, d = (ring[(FRONT + k) % 4] for k in range(4))
    ends = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, RIDGE) for p, q in ((d, a), (b, c))]
    faces = m.solid(
        "Roof",
        [(*p, EAVES) for p in (a, b, c, d)] + ends,
        [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)],
    )
    for gable in faces[2:4]:  # the triangles at both ends are wall, not roof
        gable.material_index = m.names.index("Brick")
else:  # a flat roof behind a low wall fits any outline
    m.prism("Roof", m.inset(ring, 0.3), EAVES, EAVES + 0.1)
    m.ring("Brick", ring, 0, 0.3, EAVES, EAVES + 0.6)

# ---- 3. The shop front: from left to right as seen from the street, from bottom to top, and how
# far it starts and ends in front of the wall
f = walls[FRONT % len(walls)]
f.rect("Glass", 0.4, f.len - 1.6, 0.5, 2.6, 0, 0.05)
f.rect("Door", f.len - 1.4, f.len - 0.4, 0.05, 2.6, 0, 0.06)
f.rect("Board", 0.2, f.len - 0.2, 2.75, 3.4, 0, 0.15)

# ---- 4. Upstairs windows, one for every 3 metres of wall
for w in walls:
    n = int(w.len // 3)
    for k in range(n):
        w.window((k + 0.5) * w.len / n, 1.1, 3.85, 5.15, glass="Glass", frame="White", trim="White", rows=2)

# ---- 5. The file for the game
name = f"example_{PLOT}"
ob = m.finish(name, "EX_", (lat0, lon0))
ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True)

# ---- 6. A picture to check it by, from the street and a little to the right
scene = bpy.context.scene
size = max(math.dist(p, q) for p in ring for q in ring)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.location = Vector((f.n.x, f.n.y, 0)) * size * 1.6 + Vector((f.a.x, f.a.y, 0)) * size + Vector((0, 0, size))
cam.rotation_euler = (Vector((0, 0, 3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sun.data.energy = 3
sun.rotation_euler = (cam.location + Vector((f.a.x, f.a.y, 0)) * -size).to_track_quat("Z", "Y").to_euler()
for o in (sun, cam):
    scene.collection.objects.link(o)
scene.camera, scene.world = cam, bpy.data.worlds.new("sky")
scene.world.color = (0.5, 0.55, 0.6)
scene.render.engine, scene.cycles.samples = "CYCLES", 16
scene.render.resolution_x, scene.render.resolution_y = 900, 600
scene.render.filepath = f"{OUT}/{name}.png"
bpy.ops.render.render(write_still=True)
