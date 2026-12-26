"""Puts the names of shops on finished GLB models as flat letters just in front of the wall.

Usage: python tools/signs/signs.py tools/signs/shenfield.json   (plain Python, nothing to install)

Running it again replaces the signs it made before, so edit the JSON and rerun. The model itself is
not touched: the letters are added at the end of the file as one mesh, "Signs", so a model costs one
more draw call. Do not run `gltf-transform optimize` on a file afterwards.

The JSON maps a model file to its signs. Metres in the model's own space (x east, y up, z south):
  text    what the sign says; \\n starts a second line, for a long name on a narrow front
  from    [x, z] of the left end of the front, as seen from the street
  to      [x, z] of the right end
  y       [bottom, top] of the band the text is centred in
  color   colour of the letters
  board   optional: colour of a new board over the whole band, for a shop that changed its colours
  out     optional: metres to bring board and letters forward, for a front under a deep canopy that
          would hide the name from above (give a board too, or the letters float)
  size    optional: height of a capital letter (default CAP, or less if the band or front is small)
fronts.py prints from, to and y for every coloured band of a model.
"""
import json
import math
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
MODELS = HERE.parents[1] / "public" / "models"
GLYPHS = json.loads((HERE / "glyphs.json").read_text())
CAP = 0.5
SPACING = 0.05  # extra gap between letters, in letter heights
LEADING = 0.3  # gap between two lines, in letter heights
BOARD_OUT, TEXT_OUT = 0.03, 0.07  # metres in front of the wall
STRIDE = 16


def linear(hex_color):
    """glTF wants vertex colours in linear light."""
    out = []
    for i in (1, 3, 5):
        c = int(hex_color[i : i + 2], 16) / 255
        out.append(round(255 * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)))
    return (*out, 255)


def build(signs):
    """Returns (points, normals, colours, indices) of all signs of one model."""
    pts, nrm, col, idx = [], [], [], []
    for s in signs:
        (x0, z0), (x1, z1), (y0, y1) = s["from"], s["to"], s["y"]
        span = math.hypot(x1 - x0, z1 - z0)
        rx, rz = (x1 - x0) / span, (z1 - z0) / span
        nx, nz = -rz, rx
        out = s.get("out", 0)

        def add(shape, tris, off, color):
            base = len(pts)
            for u, y in shape:
                pts.append((x0 + rx * u + nx * off, y, z0 + rz * u + nz * off))
                nrm.append((round(nx * 127), 0, round(nz * 127), 0))
                col.append(linear(color))
            idx.extend(base + i for i in tris)

        if "board" in s:
            add([(0, y0), (span, y0), (span, y1), (0, y1)], (0, 1, 2, 0, 2, 3), out + BOARD_OUT, s["board"])
        if not s.get("text"):
            continue
        lines = s["text"].split("\n")
        widths = [sum(GLYPHS[c]["w"] + SPACING for c in line) - SPACING for line in lines]
        room = (y1 - y0) * (0.62 if len(lines) == 1 else 0.84 / (len(lines) + LEADING * (len(lines) - 1)))
        size = min(s.get("size", CAP), room, 0.9 * span / max(widths))
        y = (y0 + y1 - size * (len(lines) + LEADING * (len(lines) - 1))) / 2
        for line, width in reversed(list(zip(lines, widths))):
            u = (span - width * size) / 2
            for c in line:
                g = GLYPHS[c]
                add([(u + px * size, y + py * size) for px, py in g["v"]], g["t"], out + TEXT_OUT, s["color"])
                u += (g["w"] + SPACING) * size
            y += size * (1 + LEADING)
    return pts, nrm, col, idx


def write(path, signs):
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    gltf, blob = json.loads(data[20 : 20 + size]), data[28 + size :]

    # Take off the signs of an earlier run: they are always the last items of each list.
    old = next((n["extras"]["signs"] for n in gltf["nodes"] if n.get("name") == "Signs"), None)
    if old:
        blob = blob[: old["bytes"]]
        for key, count in old["counts"].items():
            del gltf[key][count:]
        gltf["scenes"][0]["nodes"].pop()
    blob = blob[: gltf["buffers"][0]["byteLength"]] if not old else blob
    keys = ("accessors", "bufferViews", "materials", "meshes", "nodes")
    mark = {"bytes": len(blob), "counts": {k: len(gltf[k]) for k in keys}}

    pts, nrm, col, idx = build(signs)
    assert len(pts) < 65536
    lo, hi = ([f(p[i] for p in pts) for i in range(3)] for f in (min, max))
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    scale = max(b - a for a, b in zip(lo, hi)) / 2
    q = [[round((c - m) / scale * 32767) for c, m in zip(p, mid)] for p in pts]
    verts = b"".join(struct.pack("<3hh4b4B", *p, 0, *n, *c) for p, n, c in zip(q, nrm, col))
    faces = struct.pack(f"<{len(idx)}H", *idx)

    blob += bytes(-len(blob) % 4)
    view, acc = len(gltf["bufferViews"]), len(gltf["accessors"])
    gltf["bufferViews"] += [
        {"buffer": 0, "byteOffset": len(blob), "byteLength": len(verts), "byteStride": STRIDE, "target": 34962},
        {"buffer": 0, "byteOffset": len(blob) + len(verts), "byteLength": len(faces), "target": 34963},
    ]
    blob += verts + faces
    blob += bytes(-len(blob) % 4)
    n = len(pts)
    bounds = {"min": [min(p[i] for p in q) for i in range(3)], "max": [max(p[i] for p in q) for i in range(3)]}
    gltf["accessors"] += [
        {"bufferView": view, "componentType": 5122, "normalized": True, "count": n, "type": "VEC3", **bounds},
        {"bufferView": view, "byteOffset": 8, "componentType": 5120, "normalized": True, "count": n, "type": "VEC3"},
        {"bufferView": view, "byteOffset": 12, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
        {"bufferView": view + 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"},
    ]
    gltf["materials"].append({"name": "Signs", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.8}})
    attributes = {"POSITION": acc, "NORMAL": acc + 1, "COLOR_0": acc + 2}
    primitive = {"attributes": attributes, "indices": acc + 3, "material": len(gltf["materials"]) - 1}
    gltf["meshes"].append({"name": "Signs", "primitives": [primitive]})
    node = {"name": "Signs", "mesh": len(gltf["meshes"]) - 1, "translation": mid, "scale": [scale] * 3}
    gltf["nodes"].append({**node, "extras": {"signs": mark}})
    gltf["scenes"][0]["nodes"].append(len(gltf["nodes"]) - 1)
    gltf["buffers"][0]["byteLength"] = len(blob)

    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(
        struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob))
        + struct.pack("<I4s", len(text), b"JSON") + text
        + struct.pack("<I4s", len(blob), b"BIN\0") + blob
    )
    print(f"{path.name}: {len(signs)} signs, {len(idx) // 3} triangles, {len(data)} -> {path.stat().st_size} bytes")


for name, signs in json.loads(Path(sys.argv[1]).read_text()).items():
    write(MODELS / name, signs)
