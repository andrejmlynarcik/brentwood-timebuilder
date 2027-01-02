"""Turns the "Citizen NPC Pack 1" download into public/models/people.glb: 14 people standing in
their rest pose, in metres, feet on the ground and facing +X, sharing one picture.

    python3 tools/people/build_people.py <citizen pack .glb> /tmp/people.glb
    npx --yes @gltf-transform/cli webp /tmp/people.glb /tmp/people2.glb --quality 85
    npx --yes @gltf-transform/cli weld /tmp/people2.glb /tmp/people3.glb
    npx --yes @gltf-transform/cli simplify /tmp/people3.glb /tmp/people4.glb --ratio 0.5 --error 0.01
    npx --yes @gltf-transform/cli meshopt /tmp/people4.glb public/models/people.glb

Half the triangles are left out because hundreds of people can be in view on a phone.

The walk is worked out in the game (src/components/game/walkers.ts). Needs numpy and pillow.
Source: https://sketchfab.com/3d-models/citizen-npc-pack-1-character-lowpoly-mobile-711ee48bcf80426bbf98ad01e1b9da1c
by 00amza, CC BY 4.0.
"""

import io
import json
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TILE = 256  # pixels for each body and each head; 8 x 4 of them make the picture
COLS, ROWS = 8, 4
SCALE = 0.0093  # the pack is in centimetres, with men of 1.90 m and women of 1.80 m

src = open(sys.argv[1], "rb").read()
size = struct.unpack("<I", src[12:16])[0]
gltf = json.loads(src[20 : 20 + size])
blob = src[28 + size :]
TYPES = {5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}


def read(i):
    a = gltf["accessors"][i]
    v = gltf["bufferViews"][a["bufferView"]]
    w, t = WIDTH[a["type"]], np.dtype(TYPES[a["componentType"]])
    at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    step = v.get("byteStride", w * t.itemsize)
    rows = np.ndarray((a["count"], w), t, blob, at, (step, t.itemsize))
    return rows.copy()


def picture(material):
    tex = gltf["materials"][material]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    v = gltf["bufferViews"][gltf["images"][gltf["textures"][tex]["source"]]["bufferView"]]
    at = v.get("byteOffset", 0)
    return Image.open(io.BytesIO(blob[at : at + v["byteLength"]])).convert("RGB")


def used_only(img, uv, tris):
    """Blurs away what no triangle shows, so the file is smaller and colours don't bleed in."""
    w, h = img.size
    mask = Image.new("L", img.size)
    draw = ImageDraw.Draw(mask)
    for t in tris:
        draw.polygon([(uv[i][0] * w, uv[i][1] * h) for i in t], fill=255)
    mask = mask.filter(ImageFilter.MaxFilter(5))
    a = np.asarray(img, float)
    m = np.asarray(mask, float)[..., None] / 255
    out = np.broadcast_to((a * m).sum((0, 1)) / m.sum(), a.shape).copy()
    for r in (64, 24, 8):  # the nearest shown colours win
        blur = lambda x: np.asarray(
            Image.fromarray(x.astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float
        )
        k = blur(m[..., 0] * 255)[..., None] / 255
        near = blur(a * m) / np.maximum(k, 1e-3)
        out = np.where(k > 0.05, np.clip(near, 0, 255), out)
    return Image.fromarray((a * m + out * (1 - m)).astype("uint8"))


atlas = Image.new("RGB", (COLS * TILE, ROWS * TILE))
out_bin, views, accessors, meshes, nodes = b"", [], [], [], []


def write(data, kind, target):
    global out_bin
    out_bin += b"\0" * (-len(out_bin) % 4)
    views.append({"buffer": 0, "byteOffset": len(out_bin), "byteLength": data.nbytes, "target": target})
    code = next(k for k, v in TYPES.items() if np.dtype(v) == data.dtype)
    a = {"bufferView": len(views) - 1, "componentType": code, "count": len(data), "type": kind}
    if kind == "VEC3":
        a |= {"min": data.min(0).tolist(), "max": data.max(0).tolist()}
    out_bin += data.tobytes()
    accessors.append(a)
    return len(accessors) - 1


tile = 0
people = [n for n in gltf["nodes"] if n.get("name", "").startswith("Citizen") and "children" in n]
for who, person in enumerate(people):
    pos, nor, uvs, idx, n = [], [], [], [], 0
    for child in person["children"]:
        for p in gltf["meshes"][gltf["nodes"][child]["mesh"]]["primitives"]:
            at = p["attributes"]
            xyz, nrm, uv = (read(at[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
            tris = read(p["indices"]).reshape(-1, 3)
            assert uv.min() > -0.01 and uv.max() < 1.01, "a repeating picture cannot share one"
            col, row = tile % COLS, tile // COLS
            tile += 1
            img = used_only(picture(p["material"]), uv, tris).resize((TILE, TILE), Image.LANCZOS)
            atlas.paste(img, (col * TILE, row * TILE))
            inner = np.clip(uv, 1 / TILE, 1 - 1 / TILE)
            pos.append(xyz[:, [2, 1, 0]] * [SCALE, SCALE, -SCALE])  # facing +Z becomes facing +X
            nor.append(nrm[:, [2, 1, 0]] * [1, 1, -1])
            uvs.append((inner + [col, row]) / [COLS, ROWS])
            idx.append(tris + n)
            n += len(xyz)
    pos = np.concatenate(pos)
    pos[:, 1] -= pos[:, 1].min()
    attributes = {
        "POSITION": write(pos.astype("<f4"), "VEC3", 34962),
        "NORMAL": write(np.concatenate(nor).astype("<f4"), "VEC3", 34962),
        "TEXCOORD_0": write(np.concatenate(uvs).astype("<f4"), "VEC2", 34962),
    }
    faces = write(np.concatenate(idx).astype("<u2").reshape(-1, 1), "SCALAR", 34963)
    meshes.append({"primitives": [{"attributes": attributes, "indices": faces, "material": 0}]})
    nodes.append({"mesh": who, "name": f"person{who}"})
    print(nodes[-1]["name"], person["name"], n, "points,", f"{pos[:, 1].max():.2f} m")

png = io.BytesIO()
atlas.save(png, "PNG")
out_bin += b"\0" * (-len(out_bin) % 4)
views.append({"buffer": 0, "byteOffset": len(out_bin), "byteLength": len(png.getvalue())})
out_bin += png.getvalue()
out_bin += b"\0" * (-len(out_bin) % 4)
doc = {
    "asset": {"version": "2.0", "extras": gltf["asset"]["extras"]},
    "scene": 0,
    "scenes": [{"nodes": list(range(len(nodes)))}],
    "nodes": nodes,
    "meshes": meshes,
    "materials": [
        {
            "name": "People",
            "doubleSided": True,
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 0},
                "metallicFactor": 0,
                "roughnessFactor": 0.85,
            },
        }
    ],
    "textures": [{"source": 0, "sampler": 0}],
    "samplers": [{"wrapS": 33071, "wrapT": 33071}],
    "images": [{"bufferView": len(views) - 1, "mimeType": "image/png"}],
    "accessors": accessors,
    "bufferViews": views,
    "buffers": [{"byteLength": len(out_bin)}],
}
head = json.dumps(doc).encode()
head += b" " * (-len(head) % 4)
with open(sys.argv[2], "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(out_bin)))
    f.write(struct.pack("<I4s", len(head), b"JSON") + head)
    f.write(struct.pack("<I4s", len(out_bin), b"BIN\0") + out_bin)
