"""Ongar Road houses (Regent Way cluster), Brentwood — redo. Run inside Blender.

Rebuilds the 28 numbered Ongar Road semi-detached houses (plots 435, 1603-1654)
with proper north frontages to Ongar Road, brick gable triangles front and back,
stepped slate roofs behind them, entrance porches and varied brick/render
finishes. Exports raw GLBs to %TEMP%/opencode/regent_raw2/ and renders previews
of three representative houses. Optimise with gltf-transform afterwards.

Reference: current Google Street View imagery (©2026, accessed December 2026 via
the Street View thumbnail service, from Regent Way) used as a modelling reference
only and not redistributed; no photo credit is registered. See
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
OUT_DIR = r"C:\Users\andre\AppData\Local\Temp\opencode\regent_raw2"
PREV_DIR = r"C:\Users\andre\AppData\Local\Temp\opencode\buildings"
os.makedirs(OUT_DIR, exist_ok=True)

ONGAR = [435, 1603, 1607, 1608, 1609, 1610, 1615, 1616, 1617, 1618, 1619,
         1633, 1634, 1635, 1636, 1637, 1638, 1639, 1640, 1641, 1642, 1643,
         1644, 1650, 1651, 1652, 1653, 1654]
REPS = [1640, 1633, 1607]
ONGAR_PTS = [(0.29440 + 0.0004 * i, 51.62820 - 0.000012 * i) for i in range(9)]

BASE_MATS = {  # linear base colour, roughness, metallic
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "TileDark":   ((0.095, 0.085, 0.080), .85, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "PorchRoof":  ((0.200, 0.100, 0.060), .80, 0),
}
FINISHES = [((0.235, 0.068, 0.040), "Brick", "Slate"),
            ((0.290, 0.100, 0.055), "Brick", "Slate"),
            ((0.640, 0.580, 0.490), "Brick", "TileDark")]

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
    road = [((a - lon0) * kx, (b - lat0) * 110540) for a, b in ONGAR_PTS]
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


def build_one(pid):
    p = plots[pid]
    raw, anchor, lonlat = raw_of(p)
    fe = front_edge(raw, lonlat[0], lonlat[1])
    # back edge: the long edge farthest from the front midpoint
    fa = Vector(raw[fe])
    fb = Vector(raw[(fe + 1) % len(raw)])
    fmid = (fa + fb) / 2
    be, bd = None, -1
    for i in range(len(raw)):
        if i == fe:
            continue
        a = Vector(raw[i])
        b = Vector(raw[(i + 1) % len(raw)])
        ln = (b - a).length
        d = (((a + b) / 2) - fmid).length
        if ln > 0.72 * (fb - fa).length and d > bd:
            be, bd = i, d
    fin = FINISHES[pid % 3]
    mats = dict(BASE_MATS)
    mats["Brick"] = (fin[0], .95, 0)
    roofmat = fin[2]
    m = Model(mats)

    def wall(i):
        return m.wall(raw[i], raw[(i + 1) % len(raw)])

    def sash(w_, s, wd, z0, z1, rows=3):
        w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="Stone",
                  cols=2, rows=rows, t=0.06, depth=0.08, sill=True)

    eaves, ridge = 5.50, 7.35
    m.prism("Brick", raw, 0.0, eaves)
    # true gable roof: loft the front gable profile to the back gable profile
    C = Vector((sum(q[0] for q in raw) / len(raw), sum(q[1] for q in raw) / len(raw), 0.0))

    def gable_pts(ei):
        a = Vector((raw[ei][0], raw[ei][1], 0.0))
        b = Vector((raw[(ei + 1) % len(raw)][0], raw[(ei + 1) % len(raw)][1], 0.0))
        d = (b - a).normalized()
        nrm = Vector((d.y, -d.x, 0.0))
        mid = (a + b) / 2
        inward = -nrm
        apex_xy = mid + inward * (C - mid).dot(inward)
        p0 = a - d * 0.15 + nrm * 0.30
        p1 = b + d * 0.15 + nrm * 0.30
        return (Vector((p0.x, p0.y, eaves - 0.05)), Vector((p1.x, p1.y, eaves - 0.05)),
                Vector((apex_xy.x, apex_xy.y, ridge)))

    front_prof = gable_pts(fe)
    back_prof = gable_pts(be)
    # order the back profile to match the front (index 0 = corner nearest fa)
    if (back_prof[0] - front_prof[0]).length > (back_prof[1] - front_prof[0]).length:
        back_prof = (back_prof[1], back_prof[0], back_prof[2])
    m.loft(roofmat, list(front_prof), list(back_prof))
    # brick gable plates proud of the roof end faces, front and back
    for ei in (fe, be):
        if ei is None:
            continue
        w_ = wall(ei)
        gc = w_.len / 2
        w_.poly("Brick", [(0.15, eaves - 0.05), (w_.len - 0.15, eaves - 0.05),
                          (gc, ridge + 0.02)], 0.30, 0.38)
    # chimney on the ridge near the left gable end
    rp = front_prof[2].lerp(back_prof[2], 0.18)
    m.box("Brick", rp.x - 0.42, rp.x + 0.42, rp.y - 0.26, rp.y + 0.26, ridge - 0.8, ridge + 1.05)
    m.box("Stone", rp.x - 0.50, rp.x + 0.50, rp.y - 0.34, rp.y + 0.34, ridge + 1.05, ridge + 1.20)
    for ei in range(len(raw)):
        wall(ei).rect("BrickDark", 0.0, wall(ei).len, 0.0, 0.50, 0, 0.05)
    # frontage: porch + door right, picture window left, sash windows above
    fw = wall(fe)
    fw.rect("Brick", fw.len * 0.60, fw.len * 0.60 + 1.7, 0.0, 2.35, 0, 0.80)
    fw.rect("PorchRoof", fw.len * 0.60 - 0.08, fw.len * 0.60 + 1.78, 2.35, 2.52, 0, 0.92)
    fw.rect("DoorDark", fw.len * 0.60 + 0.35, fw.len * 0.60 + 1.35, 0.05, 2.30, 0.80, 0.88)
    sash(fw, fw.len * 0.28, 2.3, 1.15, 2.95, rows=2)
    sash(fw, fw.len * 0.28, 1.5, 3.90, 5.20)
    sash(fw, fw.len * 0.66, 1.4, 3.90, 5.20)
    # back windows
    if be is not None:
        bw = wall(be)
        for sf in (0.30, 0.65):
            sash(bw, bw.len * sf, 1.5, 1.15, 2.95, rows=2)
            sash(bw, bw.len * sf, 1.3, 3.90, 5.20)
    # side (gable-end) windows
    for ei in range(len(raw)):
        if ei in (fe, be):
            continue
        w_ = wall(ei)
        if w_.len > 4.0:
            sash(w_, w_.len / 2, 1.1, 3.90, 5.20)
            sash(w_, w_.len / 2, 1.1, 1.15, 2.95, rows=2)
    ob = m.finish(f"OngarHouse{pid}", f"OG{pid}_", anchor)
    return ob, (fe, be, raw)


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


kept = {}
for pid in ONGAR:
    ob, info = build_one(pid)
    out = os.path.join(OUT_DIR, f"regentway_{pid}.glb")
    export_ob(ob, out)
    print("EXPORTED", pid, os.path.getsize(out))
    if pid in REPS:
        kept[pid] = (ob, info)
    else:
        bpy.data.objects.remove(ob, do_unlink=True)

# preview renders of representatives (three-quarter front views)
world = bpy.data.worlds.new("World2")
bpy.context.scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.72, 0.72, 0.72, 1.0)
bg.inputs[1].default_value = 0.9
sun_data = bpy.data.lights.new("PreviewSun", "SUN")
sun_data.energy = 3.0
sun = bpy.data.objects.new("PreviewSun", sun_data)
bpy.context.scene.collection.objects.link(sun)
sun.location = (-25.0, 30.0, 40.0)
sun.rotation_euler = (Vector((0.0, 0.0, 0.0)) - sun.location).to_track_quat("-Z", "Y").to_euler()
cam_data = bpy.data.cameras.new("PreviewCam2")
cam = bpy.data.objects.new("PreviewCam2", cam_data)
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
for pid, (ob, (fe, be, raw)) in kept.items():
    for o in list(bpy.data.objects):
        if o is not None and o.type == "MESH":
            o.hide_render = o is not ob
    a = Vector((raw[fe][0], raw[fe][1], 0.0))
    b = Vector((raw[(fe + 1) % len(raw)][0], raw[(fe + 1) % len(raw)][1], 0.0))
    mid = (a + b) / 2
    d = (b - a).normalized()
    nrm = Vector((d.y, -d.x, 0))
    target = Vector((mid.x, mid.y, 3.2))
    cam.location = target + nrm * 13.0 + d * 7.0 + Vector((0, 0, 4.5))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = 38
    sc.render.resolution_x = 900
    sc.render.resolution_y = 650
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(PREV_DIR, f"ongar_preview_{pid}.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", pid)
print("DONE ongar", len(ONGAR))
