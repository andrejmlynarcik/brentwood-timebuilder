"""All buildings in Regent Way / Ongar Road, Brentwood. Run inside Blender headless:

    blender --background --factory-startup --python build_regentway.py

Builds one hand-made house GLB per game plot in the Regent Way cluster (40 plots:
Ongar Road 2-storey semis, Regent Way flats blocks, bungalows and the two
surgeries), exported to %TEMP%/opencode/regent_raw/regentway_<plotid>.glb.
Preview renders of one of each type go to %TEMP%/opencode/buildings/regent_preview_*.png.

Frame per plot: metres in world east/north offsets from the plot centre (no
rotation), built from the game's OSM plot outline in public/data/brentwood.json
(plot names were completed from OSM addr:housenumber for this street).

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from Regent Way) used as a modelling reference
only and not redistributed; no photo credit is registered. It shows red-brick
two-storey semis with pitched slate roofs and white sash windows, red-brick
flats blocks with a round gable window, and single-storey bungalows. See
regentway-sources.md.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lowpoly import Model  # noqa: E402

DATA = os.path.join(HERE, "..", "..", "public", "data", "brentwood.json")
OUT_DIR = r"C:\Users\andre\AppData\Local\Temp\opencode\regent_raw"
PREV_DIR = r"C:\Users\andre\AppData\Local\Temp\opencode\buildings"
os.makedirs(OUT_DIR, exist_ok=True)

SEMI2 = [435, 1603, 1607, 1608, 1609, 1610, 1615, 1616, 1617, 1618, 1619,
         1633, 1634, 1635, 1636, 1637, 1638, 1639, 1640, 1641, 1642, 1643,
         1644, 1650, 1651, 1652, 1653, 1654]
FLATS = [875, 876, 877]
BUNGALOW = [1599, 1600, 1601, 1620, 1621, 1622, 1623]
CLINIC = [285, 434]
TABLE = {}
for _pid in SEMI2:
    TABLE[_pid] = "semi"
for _pid in FLATS:
    TABLE[_pid] = "flats"
for _pid in BUNGALOW:
    TABLE[_pid] = "bungalow"
for _pid in CLINIC:
    TABLE[_pid] = "clinic"
REPS = {1640: "semi", 877: "flats", 1621: "bungalow", 285: "clinic"}

ROAD_PTS = [  # Regent Way loop + Ongar Road centreline (OSM), lon/lat
    (0.29522, 51.62736), (0.29551, 51.62727), (0.29539, 51.62712), (0.29520, 51.62690),
    (0.29548, 51.62673), (0.29598, 51.62657), (0.29635, 51.62645), (0.29648, 51.62661),
    (0.29635, 51.62681), (0.29615, 51.62684), (0.29581, 51.62695),
    (0.29440, 51.62820), (0.29540, 51.62815), (0.29640, 51.62810), (0.29740, 51.62805),
]

MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickFlat":  ((0.310, 0.105, 0.058), .95, 0),
    "BrickBung":  ((0.200, 0.062, 0.042), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.82, 0.82, 0.80), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.120, 0.150, 0.170), .30, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "TileDark":   ((0.095, 0.085, 0.080), .85, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "SignBlue":   ((0.020, 0.140, 0.360), .50, 0),
}

plots = json.load(open(DATA, encoding="utf-8"))["plots"]


def raw_of(p):
    lat0, lon0 = p["c"][1], p["c"][0]
    kx = 111320 * math.cos(math.radians(lat0))
    ky = 110540
    raw = [((x - lon0) * kx, (y - lat0) * ky) for x, y in p["g"]]
    if raw[0] == raw[-1]:
        raw = raw[:-1]
    area = 0.5 * sum(raw[i][0] * raw[(i + 1) % len(raw)][1] -
                     raw[(i + 1) % len(raw)][0] * raw[i][1] for i in range(len(raw)))
    if area < 0:
        raw = raw[::-1]
    return raw, (lat0, lon0), (lon0, lat0)


def front_edge(raw, lon0, lat0):
    kx = 111320 * math.cos(math.radians(lat0))
    road = [((a - lon0) * kx, (b - lat0) * 110540) for a, b in ROAD_PTS]
    lens = []
    for i in range(len(raw)):
        ax, ay = raw[i]
        bx, by = raw[(i + 1) % len(raw)]
        lens.append(math.hypot(bx - ax, by - ay))
    maxlen = max(lens)
    best, bestd = 0, 1e18
    for i in range(len(raw)):
        if lens[i] < 0.72 * maxlen:
            continue
        ax, ay = raw[i]
        bx, by = raw[(i + 1) % len(raw)]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        d = min(math.hypot(mx - rx, my - ry) for rx, ry in road)
        if d < bestd:
            best, bestd = i, d
    return best


def build_one(pid, typ):
    p = plots[pid]
    raw, anchor, lonlat = raw_of(p)
    fe = front_edge(raw, lonlat[0], lonlat[1])
    m = Model(MATS)
    prefix = f"RW{pid}_"
    brick = {"semi": "Brick", "flats": "BrickFlat", "bungalow": "BrickBung",
             "clinic": "Brick"}[typ]
    roofmat = "TileDark" if typ == "bungalow" else "Slate"
    if typ == "semi":
        eaves, ridge = 5.5, 7.4
    elif typ == "flats":
        eaves, ridge = 5.8, 7.6
    elif typ == "bungalow":
        eaves, ridge = 2.9, 4.6
    else:
        eaves, ridge = 6.2, 8.8
    xs = [q[0] for q in raw]
    ys = [q[1] for q in raw]
    mind = min(max(xs) - min(xs), max(ys) - min(ys))
    m.prism(brick, raw, 0.0, eaves)
    m.prism(roofmat, m.inset(raw, -0.30), eaves - 0.05, eaves + (ridge - eaves) * 0.42)
    m.prism(roofmat, m.inset(raw, min(1.3, mind * 0.22)),
            eaves + (ridge - eaves) * 0.42, eaves + (ridge - eaves) * 0.74)
    m.prism(roofmat, m.inset(raw, min(2.4, mind * 0.38)),
            eaves + (ridge - eaves) * 0.74, ridge)
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    m.box(brick, cx - 0.45, cx + 0.45, cy - 0.28, cy + 0.28, ridge - 1.4, ridge + 1.0)
    m.box("Stone", cx - 0.52, cx + 0.52, cy - 0.35, cy + 0.35, ridge + 1.0, ridge + 1.16)

    def wall(i):
        return m.wall(raw[i], raw[(i + 1) % len(raw)])

    def sash(w_, s, wd, z0, z1, rows=3):
        w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="White",
                  cols=2, rows=rows, t=0.06, depth=0.08, sill=True)

    for i in range(len(raw)):
        w_ = wall(i)
        w_.rect("BrickDark", 0.0, w_.len, 0.0, 0.45, 0, 0.05)
        if i == fe:
            continue
        if w_.len > 3.2:
            if typ == "bungalow":
                sash(w_, w_.len / 2, 1.4, 1.05, 2.15, rows=2)
            elif typ in ("semi", "flats", "clinic"):
                sash(w_, w_.len / 2, 1.2, 1.25, 2.95)
                sash(w_, w_.len / 2, 1.2, 3.95, 5.25, rows=3 if typ != "clinic" else 2)
    fw = wall(fe)
    if typ == "semi":
        fw.rect("DoorDark", fw.len * 0.24, fw.len * 0.24 + 1.0, 0.05, 2.35, 0, 0.08)
        sash(fw, fw.len * 0.62, 1.7, 1.25, 2.95)
        for sf in (0.30, 0.62):
            sash(fw, fw.len * sf, 1.2, 3.95, 5.25)
    elif typ == "flats":
        for sf in (0.22, 0.50, 0.78):
            sash(fw, fw.len * sf, 1.5, 3.95, 5.25)
        for sf in (0.22, 0.78):
            sash(fw, fw.len * sf, 1.5, 1.15, 2.95)
        fw.rect("DoorDark", fw.len * 0.46, fw.len * 0.46 + 1.1, 0.05, 2.35, 0, 0.08)
    elif typ == "bungalow":
        fw.rect("DoorDark", fw.len * 0.30, fw.len * 0.30 + 0.95, 0.05, 2.15, 0, 0.08)
        sash(fw, fw.len * 0.66, 2.0, 1.05, 2.15, rows=2)
    else:  # clinic
        fw.rect("DoorDark", fw.len / 2 - 0.55, fw.len / 2 + 0.55, 0.05, 2.40, 0, 0.08)
        fw.rect("SignBlue", fw.len / 2 - 1.5, fw.len / 2 + 1.5, 2.70, 3.30, 0, 0.08)
        for sf in (0.20, 0.80):
            sash(fw, fw.len * sf, 1.5, 1.25, 2.95)
            sash(fw, fw.len * sf, 1.5, 4.10, 5.50, rows=2)

    name = f"RegentWay{pid}"
    ob = m.finish(name, prefix, anchor)
    return ob, (lonlat, fe, raw)


def export_ob(ob, path):
    for o in list(bpy.data.objects):
        if o is not None:
            o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    props = [pr.identifier for pr in bpy.ops.export_scene.gltf.get_rna_type().properties]
    kw = dict(filepath=path, export_format="GLB", use_selection=True,
              export_apply=True, export_yup=True)
    for k, v in (("export_cameras", False), ("export_lights", False),
                 ("export_extras", True)):
        if k in props:
            kw[k] = v
    bpy.ops.export_scene.gltf(**kw)


bpy.ops.wm.read_factory_settings(use_empty=True)
kept = {}
for pid in sorted(TABLE):
    ob, info = build_one(pid, TABLE[pid])
    out = os.path.join(OUT_DIR, f"regentway_{pid}.glb")
    export_ob(ob, out)
    print("EXPORTED", pid, TABLE[pid], os.path.getsize(out))
    if pid in REPS:
        kept[pid] = (ob, info)
    else:
        bpy.data.objects.remove(ob, do_unlink=True)

# preview renders of the representatives
world = bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.72, 0.72, 0.72, 1.0)
bg.inputs[1].default_value = 0.9
sun_data = bpy.data.lights.new("PreviewSun", "SUN")
sun_data.energy = 3.0
sun = bpy.data.objects.new("PreviewSun", sun_data)
bpy.context.scene.collection.objects.link(sun)
sun.location = (35.0, -25.0, 45.0)
sun.rotation_euler = (Vector((0.0, 0.0, 0.0)) - sun.location).to_track_quat("-Z", "Y").to_euler()
cam_data = bpy.data.cameras.new("PreviewCam")
cam = bpy.data.objects.new("PreviewCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
sc = bpy.context.scene
sc.camera = cam
try:
    sc.render.engine = "BLENDER_EEVEE"
except TypeError:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
for pid, (ob, (lonlat, fe, raw)) in kept.items():
    for o in list(bpy.data.objects):
        if o is not None and o.type == "MESH":
            o.hide_render = o is not ob
    a = Vector(raw[fe])
    b = Vector(raw[(fe + 1) % len(raw)])
    mid = (a + b) / 2
    d = (b - a).normalized()
    nrm = Vector((d.y, -d.x, 0))
    target = Vector((mid.x, mid.y, 3.0))
    cam.location = target + nrm * 17.0 + Vector((0, 0, 4.0))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = 35
    sc.render.resolution_x = 900
    sc.render.resolution_y = 650
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(PREV_DIR, f"regent_preview_{TABLE[pid]}.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", pid, TABLE[pid])
print("DONE regentway", len(TABLE))
