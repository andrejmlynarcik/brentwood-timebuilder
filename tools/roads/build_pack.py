"""Cuts what the game uses out of the road pack Andrej chose, "Road Modular" by mortalityrexotable
(CC BY 4.0, https://sketchfab.com/3d-models/road-modular-74f74f8569ac410f80266d3f1603bffd).

    python3 tools/roads/build_pack.py road_modular.glb      (needs numpy and Pillow)

Real streets bend and meet at every angle, so the pack's pieces can't be laid end to end. The game
wraps their surfaces along the real roads instead (src/components/game/roadModel.ts):
  public/textures/roads/road.webp     its straight pieces in a row: pavement, road, pavement across
  public/textures/roads/asphalt.webp  the middle of its crossroads, for junctions and small lanes
  src/components/game/lampPost.json   its lamp post: triangles in metres, foot at 0, arm along +x
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
blob = Path(sys.argv[1]).read_bytes()
size = struct.unpack("<I", blob[12:16])[0]
gltf = json.loads(blob[20 : 20 + size])
data = blob[28 + size :]


def view(i):
    v = gltf["bufferViews"][i]
    return v, data[v.get("byteOffset", 0) :][: v["byteLength"]]


# --- Surfaces ------------------------------------------------------------------------------------
atlas = Image.open(io.BytesIO(view(gltf["images"][0]["bufferView"])[1])).convert("RGB")
ACROSS, LONG = 256, 256
PAVE = 28  # 0.11 of the width, as PAVEMENT_U in roadModel.ts


def straight(x0, x1):
    """One straight piece, turned so that it runs down the picture."""
    rows = [(4, 29, PAVE), (29, 192, ACROSS - 2 * PAVE), (192, 215, PAVE)]
    out = Image.new("RGB", (LONG, ACROSS))
    y = 0
    for a, b, h in rows:
        out.paste(atlas.crop((x0, a, x1, b)).resize((LONG, h), Image.LANCZOS), (0, y))
        y += h
    # The pack's double middle line is orange; Andrej wants it white, as in Britain and Slovakia.
    # Lifting green and blue to red turns orange into white and leaves the grey asphalt alone.
    px = np.array(out)
    mid = px[ACROSS // 2 - 16 : ACROSS // 2 + 16]
    np.maximum(mid, mid[:, :, :1], out=mid)
    return Image.fromarray(px).transpose(Image.ROTATE_90)


plain, manhole, old = straight(439, 650), straight(4, 217), straight(222, 433)
row = [plain] * 16  # as long as pictureLength() in roadModel.ts says
row[3], row[9], row[12] = manhole, old, manhole
road = Image.new("RGB", (ACROSS, LONG * len(row)))
for i, piece in enumerate(row):
    road.paste(piece, (0, i * LONG))
textures = ROOT / "public/textures/roads"
textures.mkdir(parents=True, exist_ok=True)
road.save(textures / "road.webp", quality=82, method=6)
asphalt = atlas.crop((34, 474, 186, 626)).resize((256, 256), Image.LANCZOS)
asphalt.save(textures / "asphalt.webp", quality=82, method=6)
for name, part in (("roadEdge", plain.crop((2, 0, PAVE - 4, LONG))), ("road", asphalt)):
    print(name, "#%02x%02x%02x" % tuple(int(c) for c in np.asarray(part).mean((0, 1))))

# --- Lamp post -----------------------------------------------------------------------------------
parent = {c: i for i, n in enumerate(gltf["nodes"]) for c in n.get("children", [])}


def matrix(i):
    n = gltf["nodes"][i]
    if "matrix" in n:
        m = np.array(n["matrix"], float).reshape(4, 4).T
    else:
        x, y, z, w = n.get("rotation", [0, 0, 0, 1])
        r = np.array(
            [
                [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
            ]
        )
        m = np.eye(4)
        m[:3, :3] = r * np.array(n.get("scale", [1, 1, 1]))
        m[:3, 3] = n.get("translation", [0, 0, 0])
    return matrix(parent[i]) @ m if i in parent else m


def accessor(i):
    a = gltf["accessors"][i]
    v, raw = view(a["bufferView"])
    kind = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
    wide = {"SCALAR": 1, "VEC3": 3}[a["type"]]
    step = v.get("byteStride") or wide * int(kind[2])
    off = a.get("byteOffset", 0)
    return np.array([np.frombuffer(raw, kind, wide, off + k * step) for k in range(a["count"])])


top = next(i for i, n in enumerate(gltf["nodes"]) if n.get("name", "").startswith("Light pole_"))
mesh = top
while "mesh" not in gltf["nodes"][mesh]:
    mesh = gltf["nodes"][mesh]["children"][0]
prim = gltf["meshes"][gltf["nodes"][mesh]["mesh"]]["primitives"][0]
p = accessor(prim["attributes"]["POSITION"])
p = (matrix(mesh) @ np.c_[p, np.ones(len(p))].T).T[:, :3]
tri = p[accessor(prim["indices"]).reshape(-1, 3).astype(int)]

foot = p[p[:, 1] < p[:, 1].min() + 0.4]
foot = (foot.min(0) + foot.max(0)) / 2
foot[1] = p[:, 1].min()
tri = (tri - foot) * [-1, 1, -1]  # the arm reaches the other way in the pack: half a turn
area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
mid = tri.mean(1)
# The glass under the head is a fine-meshed bowl. Eight triangles look the same from the street.
bowl = (mid[:, 0] > 2.05) & (area < 0.0013 / 2 + 0.0003) & (mid[:, 1] < 7.66)
b = tri[bowl].reshape(-1, 3)
c, r = (b.min(0) + b.max(0)) / 2, (b.max(0) - b.min(0)) / 2
ring = [
    [c[0] + r[0] * np.cos(a), c[1], c[2] + r[2] * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 9)
]
tip = [c[0], b[:, 1].min(), c[2]]
glass = np.array([[ring[i], ring[i + 1], tip] for i in range(8)])
out = {
    "post": [round(float(x), 3) for x in tri[~bowl].ravel()],
    "glass": [round(float(x), 3) for x in glass.ravel()],
}
(ROOT / "src/components/game/lampPost.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
print("lamp post:", len(tri[~bowl]), "triangles, glass from", int(bowl.sum()), "at", c.round(2))
