"""Regent Way flats, bungalows and surgeries — redo. Run inside Blender.

Rebuilds the remaining first-pass Regent Way models (flats blocks 875-877,
bungalows 1599-1623, surgeries 285/434) with true lofted gable roofs, brick
gable plates, porches and varied finishes, matching the Ongar Road redo in
build_ongar.py. Exports raw GLBs to %TEMP%/opencode/regent_raw3/ and renders
preview representatives. Optimise with gltf-transform afterwards.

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
OUT_DIR = r"C:\Users\andre\AppData\Local\Temp\opencode\regent_raw3"
PREV_DIR = r"C:\Users\andre\AppData\Local\Temp\opencode\buildings"
os.makedirs(OUT_DIR, exist_ok=True)

FLATS = [875, 876, 877]
BUNGALOW = [1599, 1600, 1601, 1620, 1621, 1622, 1623]
CLINIC = [285, 434]
TABLE = {}
for _p in FLATS:
    TABLE[_p] = "flats"
for _p in BUNGALOW:
    TABLE[_p] = "bungalow"
for _p in CLINIC:
    TABLE[_p] = "clinic"
REPS = [877, 1621, 285]

ROAD_PTS = [
    (0.29522, 51.62736), (0.29551, 51.62727), (0.29539, 51.62712), (0.29520, 51.62690),
    (0.29548, 51.62673), (0.29598, 51.62657), (0.29635, 51.62645), (0.29648, 51.62661),
    (0.29635, 51.62681), (0.29615, 51.62684), (0.29581, 51.62695),
    (0.29440, 51.62820), (0.29540, 51.62815), (0.29640, 51.62810), (0.29740, 51.62805),
]

BASE_MATS = {
    "Brick":      ((0.235, 0.068, 0.040), .95, 0),
    "BrickFlat":  ((0.310, 0.105, 0.058), .95, 0),
    "BrickBung":  ((0.200, 0.062, 0.042), .95, 0),
    "Cream":      ((0.640, 0.580, 0.490), .95, 0),
    "BrickDark":  ((0.145, 0.040, 0.024), .95, 0),
    "Stone":      ((0.74, 0.68, 0.58), .90, 0),
    "White":      ((0.820, 0.820, 0.800), .55, 0),
    "Glass":      ((0.030, 0.038, 0.046), .22, 0),
    "GlassLite":  ((0.100, 0.140, 0.180), .18, 0),
    "Slate":      ((0.060, 0.068, 0.082), .70, 0.05),
    "TileDark":   ((0.095, 0.085, 0.080), .85, 0),
    "DoorDark":   ((0.030, 0.035, 0.040), .60, 0),
    "PorchRoof":  ((0.200, 0.100, 0.060), .80, 0),
    "SignBlue":   ((0.050, 0.150, 0.440), .45, 0),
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


def edge_lens(raw):
    out = []
    for i in range(len(raw)):
        a = raw[i]
        b = raw[(i + 1) % len(raw)]
        out.append(math.hypot(b[0] - a[0], b[1] - a[1]))
    return out


def front_edge(raw, lon0, lat0):
    kx = 111320 * math.cos(math.radians(lat0))
    road = [((a - lon0) * kx, (b - lat0) * 110540) for a, b in ROAD_PTS]
    lens = edge_lens(raw)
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
    n = len(raw)
    C = Vector((sum(q[0] for q in raw) / n, sum(q[1] for q in raw) / n, 0.0))
    mats = dict(BASE_MATS)
    if typ == "flats":
        wallmat, roofmat, eaves, ridge = "BrickFlat", "Slate", 5.80, 8.20
    elif typ == "bungalow":
        wallmat = "Cream" if pid % 2 else "BrickBung"
        roofmat, eaves, ridge = "TileDark", 2.90, 4.70
    else:
        wallmat, roofmat, eaves, ridge = "Brick", "Slate", 6.40, 9.20
    m = Model(mats)

    def wall(i):
        return m.wall(raw[i], raw[(i + 1) % n])

    def sash(w_, s, wd, z0, z1, rows=3):
        w_.window(s, wd, z0, z1, glass="Glass", frame="White", trim="Stone",
                  cols=2, rows=rows, t=0.06, depth=0.08, sill=True)

    def gable_pts(ei):
        a = Vector((raw[ei][0], raw[ei][1], 0.0))
        b = Vector((raw[(ei + 1) % n][0], raw[(ei + 1) % n][1], 0.0))
        d = (b - a).normalized()
        nrm = Vector((d.y, -d.x, 0.0))
        mid = (a + b) / 2
        inward = -nrm
        apex_xy = mid + inward * (C - mid).dot(inward)
        p0 = a - d * 0.15 + nrm * 0.30
        p1 = b + d * 0.15 + nrm * 0.30
        return (Vector((p0.x, p0.y, eaves - 0.05)), Vector((p1.x, p1.y, eaves - 0.05)),
                Vector((apex_xy.x, apex_xy.y, ridge)))

    # gable axis: front-back for flats/clinics, side-to-side (ridge parallel to
    # the frontage) for bungalows
    if typ == "bungalow":
        e1, e2 = (fe - 1) % n, (fe + 1) % n
    else:
        e1 = fe
        e2, bd = None, -1.0
        fa = Vector((raw[fe][0], raw[fe][1], 0.0))
        fb = Vector((raw[(fe + 1) % n][0], raw[(fe + 1) % n][1], 0.0))
        fmid = (fa + fb) / 2
        fl = (fb - fa).length
        for i in range(n):
            if i == fe:
                continue
            a = Vector((raw[i][0], raw[i][1], 0.0))
            b = Vector((raw[(i + 1) % n][0], raw[(i + 1) % n][1], 0.0))
            if (b - a).length > 0.72 * fl and ((a + b) / 2 - fmid).length > bd:
                e2, bd = i, ((a + b) / 2 - fmid).length
    m.prism(wallmat, raw, 0.0, eaves)
    prof1 = gable_pts(e1)
    prof2 = gable_pts(e2)
    if (prof2[0] - prof1[0]).length > (prof2[1] - prof1[0]).length:
        prof2 = (prof2[1], prof2[0], prof2[2])
    m.loft(roofmat, list(prof1), list(prof2))
    if typ != "bungalow":  # side gable plates fin out on bungalows; slate ends read fine
        for ei in (e1, e2):
            w_ = wall(ei)
            gc = w_.len / 2
            w_.poly(wallmat, [(0.9, eaves - 0.05), (w_.len - 0.9, eaves - 0.05),
                              (gc, ridge - 0.55)], 0.30, 0.35)
    rp = prof1[2].lerp(prof2[2], 0.20)
    m.box(wallmat, rp.x - 0.42, rp.x + 0.42, rp.y - 0.26, rp.y + 0.26, ridge - 0.8, ridge + 1.0)
    m.box("Stone", rp.x - 0.5, rp.x + 0.5, rp.y - 0.34, rp.y + 0.34, ridge + 1.0, ridge + 1.16)
    for ei in range(n):
        wall(ei).rect("BrickDark", 0.0, wall(ei).len, 0.0, 0.45, 0, 0.05)

    fw = wall(fe)
    if typ == "flats":
        fw.rect(wallmat, fw.len * 0.52, fw.len * 0.52 + 1.7, 0.0, 2.35, 0, 0.80)
        fw.rect("PorchRoof", fw.len * 0.52 - 0.08, fw.len * 0.52 + 1.78, 2.35, 2.52, 0, 0.92)
        fw.rect("DoorDark", fw.len * 0.52 + 0.35, fw.len * 0.52 + 1.35, 0.05, 2.30, 0.80, 0.88)
        for sf in (0.18, 0.82):
            sash(fw, fw.len * sf, 1.5, 1.15, 2.95, rows=2)
            sash(fw, fw.len * sf, 1.4, 3.90, 5.20)
        sash(fw, fw.len * 0.50, 1.4, 3.90, 5.20)
        # small square window high in the front gable (round window in SV)
        fw.rect("White", fw.len / 2 - 0.5, fw.len / 2 + 0.5, 6.35, 7.35, 0.38, 0.46)
        fw.rect("GlassLite", fw.len / 2 - 0.38, fw.len / 2 + 0.38, 6.47, 7.23, 0.46, 0.50)
        fw.rect("Stone", 0.2, fw.len - 0.2, 3.10, 3.28, 0, 0.06)
    elif typ == "bungalow":
        fw.rect(wallmat, fw.len * 0.58, fw.len * 0.58 + 1.5, 0.0, 2.20, 0, 0.72)
        fw.rect("PorchRoof", fw.len * 0.58 - 0.08, fw.len * 0.58 + 1.58, 2.20, 2.36, 0, 0.84)
        fw.rect("DoorDark", fw.len * 0.58 + 0.30, fw.len * 0.58 + 1.20, 0.05, 2.15, 0.72, 0.80)
        sash(fw, fw.len * 0.26, 2.0, 1.05, 2.30, rows=2)
    else:  # clinic
        fw.rect("SignBlue", fw.len * 0.34, fw.len * 0.70, 2.75, 3.30, 0, 0.09)
        fw.rect(wallmat, fw.len / 2 - 0.85, fw.len / 2 + 0.85, 0.0, 2.40, 0, 0.80)
        fw.rect("PorchRoof", fw.len / 2 - 0.93, fw.len / 2 + 0.93, 2.40, 2.56, 0, 0.92)
        fw.rect("DoorDark", fw.len / 2 - 0.5, fw.len / 2 + 0.5, 0.05, 2.35, 0.80, 0.88)
        for sf in (0.16, 0.84):
            sash(fw, fw.len * sf, 1.6, 1.15, 2.95, rows=2)
            sash(fw, fw.len * sf, 1.4, 4.10, 5.60)
        sash(fw, fw.len * 0.50, 1.4, 4.10, 5.60)
    # side and rear windows
    for ei in range(n):
        if ei == fe:
            continue
        w_ = wall(ei)
        if w_.len < 3.6:
            continue
        zrows = [(1.05, 2.30)] if typ == "bungalow" else [(1.15, 2.95), (3.90, 5.20)]
        for sf in (0.35, 0.68):
            for z0, z1 in zrows:
                sash(w_, w_.len * sf, 1.25, z0, z1, rows=2 if z1 - z0 < 1.6 else 3)
    ob = m.finish(f"Regent2_{pid}", f"RG{pid}_", anchor)
    return ob, (fe, raw)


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
for pid in sorted(TABLE):
    ob, info = build_one(pid, TABLE[pid])
    out = os.path.join(OUT_DIR, f"regentway_{pid}.glb")
    export_ob(ob, out)
    print("EXPORTED", pid, TABLE[pid], os.path.getsize(out))
    if pid in REPS:
        kept[pid] = (ob, info)
    else:
        bpy.data.objects.remove(ob, do_unlink=True)

world = bpy.data.worlds.new("World3")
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
cam_data = bpy.data.cameras.new("PreviewCam3")
cam = bpy.data.objects.new("PreviewCam3", cam_data)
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
for pid, (ob, (fe, raw)) in kept.items():
    for o in list(bpy.data.objects):
        if o is not None and o.type == "MESH":
            o.hide_render = o is not ob
    a = Vector((raw[fe][0], raw[fe][1], 0.0))
    b = Vector((raw[(fe + 1) % len(raw)][0], raw[(fe + 1) % len(raw)][1], 0.0))
    mid = (a + b) / 2
    d = (b - a).normalized()
    nrm = Vector((d.y, -d.x, 0.0))
    target = Vector((mid.x, mid.y, 3.0))
    cam.location = target + nrm * 15.0 + d * 7.0 + Vector((0, 0, 5.0))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = 38
    sc.render.resolution_x = 900
    sc.render.resolution_y = 650
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(PREV_DIR, f"regent2_preview_{pid}.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", pid)
print("DONE regent2", len(TABLE))
