"""Cuts "Traffic Sign Boards collection" by Grapxly (Sketchfab, CC BY 4.0) down to the signs the game
puts beside its roads: one object per sign, standing on the ground with its face towards -X, all
sharing one picture. The pack is 41 MB, so it isn't in the repo; Andrej has it.

    python build_roadsigns.py traffic_sign_boards_collection.glb /tmp/roadsigns.glb
    npx --yes @gltf-transform/cli meshopt /tmp/roadsigns.glb public/models/roadsigns.glb

To add a sign, give it a name here and say where it stands in src/game/roadSignPlanner.ts.
"""
import io
import json
import struct
import sys

import bpy
import numpy as np
from PIL import Image

# Name in the game: (material in the pack, mirrored)
SIGNS = {
    "stop": ("stop.001", False),
    "noEntry": ("no_entry.001", False),
    "roundaboutRight": ("roundabout.001", False),
    "roundaboutLeft": ("roundabout.001", True),  # where traffic keeps left, it goes round clockwise
    "buses": ("bus_lane.001", False),
    "speed30": ("30.003", False),
    "speed50": ("50.001", False),
    "speed60": ("60.001", False),
    "speed70": ("70.001", False),
    "speed90": ("90.001", False),
    "turnLeft": ("turn_left.001", False),
    "turnRight": ("turn_right.001", False),
    "ahead": ("straigth.001", False),
    "noWaiting": ("no_parking.001", False),
}
CELLS = 4  # the picture is a grid of 4 by 4, and the last cell is plain metal
CELL_PX = 256
PAD_PX = 8
METAL = "#8d9296"
POLE_KEEPS = 0.02  # of its 14,724 triangles
PLATE_KEEPS = 0.2

source, target = sys.argv[1:3]
with open(source, "rb") as f:
    f.read(12)
    size, _ = struct.unpack("<II", f.read(8))
    gltf = json.loads(f.read(size))
    f.read(8)
    binary = f.read()
materials = {m["name"]: m for m in gltf["materials"]}


def picture(name):
    """The picture of a sign, and whether its coordinates are moved."""
    info = materials[name]["pbrMetallicRoughness"]["baseColorTexture"]
    view = gltf["bufferViews"][gltf["images"][gltf["textures"][info["index"]]["source"]]["bufferView"]]
    start = view.get("byteOffset", 0)
    image = Image.open(io.BytesIO(binary[start : start + view["byteLength"]])).convert("RGB")
    return image, "extensions" in info


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source, merge_vertices=True)
faces = {}
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.materials:
        faces.setdefault(o.data.materials[0].name, o)

atlas = Image.new("RGB", (CELLS * CELL_PX,) * 2, METAL)
paint = bpy.data.materials.new("RoadSigns")
made = []


def copy_of(o, keep):
    """The object as a mesh of its own, where it stands in the pack, with fewer triangles."""
    c = bpy.data.objects.new("part", o.data.copy())
    bpy.context.collection.objects.link(c)
    c.matrix_world = o.matrix_world.copy()
    if keep < 1:
        bpy.context.view_layer.objects.active = c
        c.modifiers.new("less", "DECIMATE").ratio = keep
        bpy.ops.object.modifier_apply(modifier="less")
    return c


def coords(o):
    layers = o.data.uv_layers
    while len(layers) > 1:
        layers.remove(layers[-1])
    layer = layers.active or layers.new()
    uv = np.empty(len(layer.data) * 2, dtype=np.float32)
    layer.data.foreach_get("uv", uv)
    return layer, uv.reshape(-1, 2)


for i, (name, (material, mirrored)) in enumerate(SIGNS.items()):
    face = faces[material]
    board = face.parent
    pole = next(c for c in board.parent.children if c.type == "MESH")
    back = next(c for c in board.children if c.type == "MESH" and c is not face)
    foot = board.parent.matrix_world.translation.copy()

    image, moved = picture(material)
    inner = CELL_PX - 2 * PAD_PX
    col, row = i % CELLS, i // CELLS
    # Its own edge fills the padding, so that neighbours don't shine through from far away.
    small = np.asarray(image.resize((inner, inner), Image.LANCZOS))
    padded = np.pad(small, ((PAD_PX, PAD_PX), (PAD_PX, PAD_PX), (0, 0)), mode="edge")
    atlas.paste(Image.fromarray(padded), (col * CELL_PX, row * CELL_PX))

    parts = [copy_of(face, PLATE_KEEPS), copy_of(back, PLATE_KEEPS), copy_of(pole, POLE_KEEPS)]
    for k, part in enumerate(parts):
        layer, uv = coords(part)
        if k:
            uv[:] = (CELLS - 0.5) / CELLS, 0.5 / CELLS
        else:
            u, v = uv[:, 0].copy(), 1 - uv[:, 1]  # glTF counts from the top
            if moved:  # the STOP sign: its picture is turned and scaled, so lay it on afresh
                at = [part.matrix_world @ part.data.vertices[c.vertex_index].co for c in part.data.loops]
                u, v = np.array([p.x for p in at]), np.array([p.z for p in at])
                u, v = (u - u.min()) / np.ptp(u), (v - v.min()) / np.ptp(v)
            u, v = np.clip(1 - u if mirrored else u, 0, 1), np.clip(v, 0, 1)
            uv[:, 0] = (col + (PAD_PX + u * inner) / CELL_PX) / CELLS
            uv[:, 1] = 1 - (row + (PAD_PX + v * inner) / CELL_PX) / CELLS
        layer.data.foreach_set("uv", uv.ravel())
        layer.name = "UVMap"
        part.data.materials.clear()
        part.data.materials.append(paint)
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    sign = bpy.context.view_layer.objects.active
    sign.data.transform(sign.matrix_world)
    sign.matrix_world.identity()
    low = min(v.co.z for v in sign.data.vertices)
    for v in sign.data.vertices:
        x, y = v.co.x - foot.x, v.co.y - foot.y
        v.co = (y, -x, v.co.z - low)  # the face looked along -Y
    sign.name = sign.data.name = name
    made.append(sign)

atlas.save("/tmp/roadsigns.png")
image = bpy.data.images.load("/tmp/roadsigns.png")
paint.use_nodes = True
nodes = paint.node_tree.nodes
texture = nodes.new("ShaderNodeTexImage")
texture.image = image
shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
shader.inputs["Roughness"].default_value = 0.6
paint.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])

bpy.ops.object.select_all(action="DESELECT")
for o in made:
    o.select_set(True)
    xs, ys, zs = zip(*(v.co for v in o.data.vertices))
    print(o.name, len(o.data.polygons), "faces", [(round(min(a), 2), round(max(a), 2)) for a in (xs, ys, zs)])
bpy.ops.export_scene.gltf(
    filepath=target, use_selection=True, export_image_format="WEBP", export_image_quality=85
)
