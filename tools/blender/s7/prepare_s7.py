"""Turns the S7 Stock model by GrimPhoenix (one driving car, 590,000 triangles) into the two cars
trainLayer.ts strings into seven-car Underground trains: "cab" and "mid", and "cabFar" and "midFar" for
looking at from far away. See README.md.
Usage: python tools/blender/s7/prepare_s7.py <source.glb> <raw.glb>   (Blender 5.1+ or `pip install bpy`)
"""
import math, sys
import bpy
import bmesh  # only there once bpy is
from mathutils import Matrix

SRC, OUT = sys.argv[-2:]
HALF = 8.02  # half a middle car with its share of the gangways: they stand 16.04 m apart
NOSE = 9.725  # the driving car is 17.745 m long
WHEEL = 0.14  # how far the source stands above the rails

# What can be seen from outside, by the start of its name, and the share of its triangles to keep.
# What hangs below the floor is a tangle that does not survive this, so running_gear() draws it.
KEEP = {
    "Main Body_2": 0.3, "Main Body Windows": 0.1, "Doors.00": 0.12, "Doors_6": 0.12, "Driver Doors": 0.15,
    "Front End": 0.05, "Front Door": 0.3, "Front Sign": 0.15, "Headlight_": 0.1, "Headlights": 0.3,
    "Windscreen_": 1, "Windscreen Wiper": 0.05, "Rear Connector": 0.15, "Bumpers": 0.06, "Foot Plate": 0.05,
    "Underground Sign": 1,
}
# Inside walls, and door buttons and bolts too small to see.
DROP = {("Doors", "Button_Silver"), ("Foot Plate", "Button_Silver"), ("Doors", "Cream"), ("Driver Doors", "Cream"),
        ("Front Door", "Cream"), ("Main Body_2", "Cream")}
COLOUR = {  # linear
    "White": (0.80, 0.79, 0.74), "material": (0.72, 0.022, 0.014), "Blue": (0.0, 0.012, 0.30), "Grey": (0.085, 0.09, 0.10),
    "Grey.001": (0.10, 0.10, 0.10), "Button_Silver": (0.35, 0.35, 0.35), "Silver_Refletor": (0.5, 0.5, 0.5),
    "Front_Yellow": (0.75, 0.34, 0.06), "Silver_Gold": (0.16, 0.12, 0.06),
}
DARK = (0.012, 0.012, 0.014)


def material(name, colour=(1, 1, 1), rough=0.5, glow=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = (*glow, 1)
        b.inputs["Emission Strength"].default_value = 1
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for m in bpy.data.materials:
    if m.name == "Glass":
        m.name = "Window"  # leaves the name to ours
body = material("Body", rough=0.45)
paint = body.node_tree.nodes.new("ShaderNodeVertexColor")
paint.layer_name = "Col"
body.node_tree.links.new(paint.outputs["Color"], body.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
glass = material("Glass", (0.05, 0.065, 0.08), 0.12)
# No light behind it at night. Not quite the same colour, or the two are merged when compressed.
cab_glass = material("Cab glass", (0.045, 0.06, 0.075), 0.12)
lamp = material("Lamp", (1, 0.92, 0.62), 0.3, (1, 0.92, 0.62))
display = material("Display", (0.02, 0.02, 0.02), 0.4, (1, 0.35, 0.02))


def group(o):
    """The name of the part an object belongs to, such as "Front End_3_101"."""
    while o:
        if any(o.name.startswith(k) for k in KEEP):
            return o.name
        o = o.parent
    return ""


parts = []
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    name, mat = group(o), o.data.materials[0].name
    keep = next((v for k, v in KEEP.items() if name.startswith(k)), 0)
    if not keep or any(name.startswith(k) and mat == m for k, m in DROP):
        continue
    if name.startswith("Main Body_2") and mat == "Grey":
        keep = 1  # the roof, which has holes for its vents
    me = o.data.copy()
    me.transform(o.matrix_world)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.001)
    bm.to_mesh(me)
    bm.free()
    new = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(new)
    if keep < 1 and len(me.polygons) > 60:
        d = new.modifiers.new("d", "DECIMATE")
        d.ratio = max(keep, 40 / len(me.polygons))
    deps = bpy.context.evaluated_depsgraph_get()
    done = bpy.data.meshes.new_from_object(new.evaluated_get(deps))
    logo = mat.startswith("Underground_Logo")
    while len(done.uv_layers) > 1:
        done.uv_layers.remove(done.uv_layers[-1])
    if logo:  # clear of the side, which is flatter now
        for v in done.vertices:
            v.co.x += math.copysign(0.015, v.co.x)
    if not logo:
        done.materials.clear()
        done.materials.append(
            lamp if mat == "Light" or mat == "Window" and name.startswith("Headlights")
            else cab_glass if mat == "Window" and name.startswith(("Front", "Windscreen_"))
            else glass if mat == "Window" else body
        )
    c = COLOUR.get(mat, DARK)
    col = done.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for x in col.data:
        x.color = (*(c if done.materials[0] == body else (1, 1, 1)), 1)
    parts.append((name, mat, done))
    bpy.data.objects.remove(new)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def solid(name, colour, mat, draw):
    bm = bmesh.new()
    draw(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for x in me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data:
        x.color = (*colour, 1)
    parts.append((name, "", me))


def box(bm, lo, hi):
    size = [b - a for a, b in zip(lo, hi)]
    at = Matrix.Translation([(a + b) / 2 for a, b in zip(lo, hi)])
    bmesh.ops.create_cube(bm, size=1, matrix=at @ Matrix.Diagonal((*size, 1)))


def drum(bm, at, r, length, axis, sides=20):
    turn = Matrix.Rotation(math.pi / 2, 4, "Y") if axis == "X" else Matrix()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r, depth=length, matrix=Matrix.Translation(at) @ turn)


def running_gear(name, y):
    """A bogie in the middle of this place along the car: wheels, frames and the current collectors."""
    def frames(bm):
        for x in (-1, 1):
            box(bm, (x * 1.06 - 0.09, y - 1.3, 0.5), (x * 1.06 + 0.09, y + 1.3, 0.74))
            box(bm, (x * 1.06 - 0.12, y - 0.35, 0.36), (x * 1.06 + 0.12, y + 0.35, 1.0))
            for end in (-0.95, 0.95):
                box(bm, (x * 1.06 - 0.12, y + end - 0.16, 0.42), (x * 1.06 + 0.12, y + end + 0.16, 0.68))
            box(bm, (x * 1.24 - 0.08, y - 0.25, 0.2), (x * 1.24 + 0.08, y + 0.25, 0.3))

    def wheels(bm):
        for end in (-0.95, 0.95):
            for x in (-0.76, 0.76):
                drum(bm, (x, y + end, WHEEL + 0.385), 0.385, 0.13, "X")

    solid(name, DARK, body, frames)
    solid(name, (0.09, 0.085, 0.08), body, wheels)


def equipment(bm):
    for y0, y1, x0, x1 in ((-3.0, -1.5, -1.2, 1.2), (-1.0, 0.9, -1.1, 1.1), (1.3, 2.5, -1.2, 1.2)):
        box(bm, (x0, y0, 0.46), (x1, y1, 1.0))


running_gear("Bogies front", -6.25)
running_gear("Rear bogie", 4.34)
solid("Equipment", (0.06, 0.065, 0.07), body, equipment)
solid("Floor", DARK, body, lambda bm: box(bm, (-1.25, -8.5, 0.9), (1.25, 7.5, 1.04)))


def vent_cover(bm):
    """Fills the holes the roof has for its vents, a few millimetres below its surface."""
    roof = next(me for name, mat, me in parts if name.startswith("Main Body_2") and mat == "Grey")
    top = []
    for i in range(-11, 12):
        x = i / 10
        # Chords of the roof's own outline at its back end.
        z = max(a.z + (b.z - a.z) * (x - a.x) / (b.x - a.x)
                for a, b in ((roof.vertices[e.vertices[0]].co, roof.vertices[e.vertices[1]].co) for e in roof.edges)
                if abs(a.x - b.x) > 1e-4 and min(a.x, b.x) <= x <= max(a.x, b.x) and min(a.y, b.y) > 7)
        top.append((x, z - 0.006))
    rows = [[bm.verts.new((x, y, z)) for x, z in top] for y in (-7.0, 2.3)]
    for k in range(len(top) - 1):
        bm.faces.new((rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]))


solid("Vent cover", COLOUR["Grey"], body, vent_cover)
solid("Fans", DARK, body, lambda bm: [drum(bm, (0, y, 3.742), 0.42, 0.03, "Z", 24) for y in (-5.3, 0)])
solid("Front coupler", (0.2, 0.2, 0.2), body, lambda bm: box(bm, (-0.2, -9.7, 0.48), (0.2, -9.1, 0.74)))
solid("Display", (1, 1, 1), display, lambda bm: box(bm, (-0.27, -9.5, 3.27), (0.27, -9.44, 3.44)))


def car(name, middle):
    bm = bmesh.new()
    mats = []
    for part, mat, me in parts:
        if middle and part.startswith(("Front", "Headl", "Windscreen", "Bumpers", "Driver", "Bogies", "Display")):
            continue
        for m in me.materials:
            if m not in mats:
                mats.append(m)
        index = mats.index(me.materials[0])
        n = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]:
            f.material_index = index
    for v in bm.verts:  # the gangway between two cars is as long as the gap
        if v.co.y > 7.6:
            v.co.y = 7.6 + (v.co.y - 7.6) * (HALF - 7.6) / 0.27 if v.co.y < 7.88 else HALF
    if middle:
        # The half without the cab, and the same half turned round.
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True)
        half = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.pi, 3, "Z"), verts=[v for v in half if isinstance(v, bmesh.types.BMVert)])
    finish(name, bm, mats, middle)


SIDE = [(1.40, 1.0), (1.44, 1.4), (1.47, 1.95), (1.43, 2.85), (1.33, 3.22)]  # half the outline, from the floor up
ROOF = [(1.33, 3.22), (1.05, 3.5), (0.55, 3.7), (0, 3.75)]


def far_car(name, middle):
    """The same car in some 200 triangles, for looking at from far away."""
    bm = bmesh.new()
    paint = bm.loops.layers.float_color.new("Col")
    mats = [body, glass, lamp, cab_glass]

    def face(pts, mat, colour=DARK):
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        f.material_index = mats.index(mat)
        for l in f.loops:
            l[paint] = (*(colour if mat == body else (1, 1, 1)), 1)

    def strip(line, y0, y1, out, mat, colour):
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            for k in (1, -1):
                face([(k * (x0 + out), y0, z0), (k * (x0 + out), y1, z0), (k * (x1 + out), y1, z1), (k * (x1 + out), y0, z1)], mat, colour)

    back, front = 7.6, -7.6 if middle else -9.45
    strip(SIDE[:2], front, back, 0, body, COLOUR["Blue"])
    strip(SIDE[1:], front, back, 0, body, COLOUR["White"])
    strip(ROOF, front, back, 0, body, COLOUR["Grey"])
    for y in (-5.1, 0, 5.1):
        strip(SIDE, y - 0.88, y + 0.88, 0.012, body, COLOUR["material"])
    panes = [(y + k - 0.3, y + k + 0.3) for y in (-5.1, 0, 5.1) for k in (-0.5, 0.5)]
    panes += [(1.1, 2.45), (2.75, 4.05), (-2.45, -1.1), (-4.05, -2.75), (6.3, 7.1), (-7.1, -6.3)] + [(-8.45, -7.85)] * (not middle)
    for a, b in panes:
        strip([(1.47, 1.98), (1.43, 2.82)], a, b, 0.024, glass, DARK)
    for y, colour in ((back, DARK), (front, DARK if middle else COLOUR["material"])):
        outline = [(x, y, z) for x, z in SIDE + ROOF[1:]]
        face(outline + [(-x, y, z) for x, _, z in reversed(outline[:-1])], body, colour)
    if not middle:
        strip(SIDE, front, front + 0.75, 0.012, body, COLOUR["material"])
        strip(ROOF, front, front + 0.75, 0.012, body, COLOUR["material"])
        for a, b in ((-1.2, -0.45), (-0.3, 0.3), (0.45, 1.2)):
            face([(a, front - 0.02, 1.85), (b, front - 0.02, 1.85), (b, front - 0.02, 3.15), (a, front - 0.02, 3.15)], cab_glass)
        for x in (-0.95, 0.95):
            face([(x - 0.13, front - 0.03, 1.5), (x + 0.13, front - 0.03, 1.5), (x + 0.13, front - 0.03, 1.7), (x - 0.13, front - 0.03, 1.7)], lamp)
    for lo, hi in (((-1.3, front, 0.78), (1.3, back, 1.0)), ((-1.1, -3, 0.45), (1.1, 2.6, 0.78)),
                   ((-1.1, 3.1, 0.2), (1.1, 5.6, 0.78)), ((-1.1, -7.5 if not middle else -5.6, 0.2), (1.1, -5 if not middle else -3.1, 0.78))):
        box(bm, lo, hi)
    for f in bm.faces:
        for l in f.loops:
            if not l[paint][3]:
                l[paint] = (*DARK, 1)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    finish(name, bm, mats, middle)


def finish(name, bm, mats, middle):
    centre = 0 if middle else (HALF - NOSE) / 2
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    # The front looks along +X, the wheels stand on zero.
    me.transform(Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((0, -centre, -WHEEL)))
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(32))
    me.color_attributes.active_color_name = "Col"
    me.color_attributes.render_color_index = me.color_attributes.find("Col")
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.calc_loop_triangles()
    lo, hi = ([f(v.co[i] for v in me.vertices) for i in range(3)] for f in (min, max))
    print("CAR", name, len(me.loop_triangles), "triangles", [round(x, 2) for x in lo], [round(x, 2) for x in hi])
    import collections
    n = collections.Counter(me.materials[t.material_index].name for t in me.loop_triangles)
    print("   ", dict(n))


count = {}
for name, mat, me in parts:
    me.calc_loop_triangles()
    count[name] = count.get(name, 0) + len(me.loop_triangles)
print("PARTS", sorted(count.items(), key=lambda t: -t[1]))
car("cab", False)
car("mid", True)
far_car("cabFar", False)
far_car("midFar", True)
for i in bpy.data.images:
    if i.size[0] > 128:
        i.scale(128, 128)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
