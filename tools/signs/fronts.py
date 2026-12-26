"""Finds the coloured bands above shop windows on a model, to write signs for in a signs JSON.

Needs numpy and pillow, and a copy of the model without compression:
  bunx --bun @gltf-transform/cli dequantize public/models/sh_135718377.glb /tmp/model.glb
Usage: python tools/signs/fronts.py /tmp/model.glb <facing> [height] [picture.png]
  facing  compass direction the front faces, so the direction you'd look back from (152 = south-south-east)
  height  metres above ground at which to look for bands (default 3.4)

Prints each band from left to right as seen from the street, with from, to and y ready for signs.py.
The picture shows the front straight on, up to 7 m high.
"""
import io
import json
import math
import struct
import sys

import numpy as np
from PIL import Image

SCALE = 20  # pixels per metre
TOP = 7.0
TYPES = {5120: ("i1", 127), 5121: ("u1", 255), 5122: ("<i2", 32767), 5123: ("<u2", 65535), 5125: ("<u4", 1), 5126: ("<f4", 1)}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def triangles(path):
    """Corner points (n, 3, 3) and base colours (n, 3) of every triangle."""
    data = open(path, "rb").read()
    size = struct.unpack_from("<I", data, 12)[0]
    gltf, blob = json.loads(data[20 : 20 + size]), data[28 + size :]

    def read(i):
        a = gltf["accessors"][i]
        v = gltf["bufferViews"][a["bufferView"]]
        kind, top = TYPES[a["componentType"]]
        k = WIDTH[a["type"]]
        item = np.dtype(kind).itemsize * k
        step = v.get("byteStride", item)
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = np.frombuffer(blob, "u1", count=step * (a["count"] - 1) + item, offset=start)
        rows = np.lib.stride_tricks.as_strided(raw, (a["count"], item), (step, 1)).copy().view(kind).astype(float)
        return rows / top if a.get("normalized") else rows

    points, colours = [], []
    for node in gltf["nodes"]:
        if "mesh" not in node or node.get("name") == "Signs":
            continue
        for prim in gltf["meshes"][node["mesh"]]["primitives"]:
            pos = read(prim["attributes"]["POSITION"]) * node.get("scale", [1, 1, 1]) + node.get("translation", [0, 0, 0])
            idx = read(prim["indices"]).astype(int).reshape(-1, 3)
            pbr = gltf["materials"][prim["material"]]["pbrMetallicRoughness"]
            if "baseColorTexture" in pbr:
                image = gltf["images"][gltf["textures"][pbr["baseColorTexture"]["index"]]["source"]]
                v = gltf["bufferViews"][image["bufferView"]]
                start = v.get("byteOffset", 0)
                pic = np.array(Image.open(io.BytesIO(blob[start : start + v["byteLength"]])).convert("RGB"))
                uv = read(prim["attributes"]["TEXCOORD_0"])[idx].mean(1)
                px = (np.clip(uv, 0, 0.9999) * [pic.shape[1], pic.shape[0]]).astype(int)
                col = pic[px[:, 1], px[:, 0]]
            else:
                rgb = [int(255 * c**0.45) for c in pbr.get("baseColorFactor", [1, 1, 1])[:3]]
                col = np.repeat([rgb], len(idx), 0)
            points.append(pos[idx])
            colours.append(col)
    return np.concatenate(points), np.concatenate(colours).astype("u1")


def draw(tri, col, facing):
    """The front straight on: picture, depth towards the viewer, and the left edge in metres."""
    a = math.radians(facing)
    out, right = np.array([math.sin(a), 0, -math.cos(a)]), np.array([-math.cos(a), 0, -math.sin(a)])
    u, d, y = tri @ right, tri @ out, tri[:, :, 1]
    left = u.min()
    w, h = int((u.max() - left) * SCALE) + 1, int(TOP * SCALE)
    depth, pic = np.full((h, w), -1e9), np.full((h, w, 3), 255, "u1")
    for k in range(len(tri)):
        x, v = (u[k] - left) * SCALE, (TOP - y[k]) * SCALE
        x0, x1, y0, y1 = max(0, int(x.min())), min(w - 1, int(x.max()) + 1), max(0, int(v.min())), min(h - 1, int(v.max()) + 1)
        area = (v[1] - v[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (v[0] - v[2])
        if x1 < x0 or y1 < y0 or abs(area) < 1e-6:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        p = ((v[1] - v[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - v[2])) / area
        q = ((v[2] - v[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - v[2])) / area
        z = p * d[k][0] + q * d[k][1] + (1 - p - q) * d[k][2]
        part = depth[y0 : y1 + 1, x0 : x1 + 1]
        hit = (p >= -1e-6) & (q >= -1e-6) & (p + q <= 1 + 1e-6) & (z > part)
        part[hit] = z[hit]
        pic[y0 : y1 + 1, x0 : x1 + 1][hit] = col[k]
    return pic, depth, left, out, right


def main():
    facing = float(sys.argv[2])
    height = float(sys.argv[3]) if len(sys.argv) > 3 else 3.4
    pic, depth, left, out, right = draw(*triangles(sys.argv[1]), facing)
    if len(sys.argv) > 4:
        Image.fromarray(pic).save(sys.argv[4])
    row, start = int((TOP - height) * SCALE), 0
    tint = pic.astype(int)

    def same(r, c, r2, c2):
        return abs(tint[r, c] - tint[r2, c2]).max() <= 4 and abs(depth[r, c] - depth[r2, c2]) < 0.05

    def point(px):
        p = right * (left + px / SCALE) + out * depth[row, px]
        return [round(float(p[0]), 2), round(float(p[2]), 2)]

    for x in range(1, pic.shape[1] + 1):
        if x < pic.shape[1] and same(row, x, row, x - 1):
            continue
        if x - start > 1.2 * SCALE and depth[row, start + 2] > -1e8:
            c = (start + x) // 2
            hi = lo = row
            while hi > 0 and same(hi - 1, c, row, c):
                hi -= 1
            while lo < pic.shape[0] - 1 and same(lo + 1, c, row, c):
                lo += 1
            band = [round(TOP - (lo + 1) / SCALE, 2), round(TOP - hi / SCALE, 2)]
            print(json.dumps({"from": point(start + 1), "to": point(x - 2), "y": band}), "#%02x%02x%02x" % tuple(pic[row, c]))
        start = x


main()
