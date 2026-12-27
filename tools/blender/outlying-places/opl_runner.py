"""Shared Blender build loop for the outlying settlement places folders.

Each tools/blender/<settlement>-places/build_<settlement>.py defines FUN = {plot id: builder}
and calls run(HERE, FUN, tag, prefix) under Blender:

    blender --background --factory-startup --python build_ingatestone.py [-- id id ...]

Raw GLBs go to OPL_RAW (default ./raw) as <tag>_<id>.glb; build_info.json and
<tag>_places.blend are written beside the build script after a full run.
"""
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
from opl_core import OplSite


def run(here, fun, tag, prefix):
    raw = os.environ.get("OPL_RAW") or os.path.join(here, "raw")
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = [int(x) for x in args] if args else sorted(fun)
    full = set(ids) >= set(fun)
    os.makedirs(raw, exist_ok=True)
    info_path = os.path.join(here, "build_info.json")
    info = {}
    if not full and os.path.exists(info_path):
        try:
            info = json.load(open(info_path, encoding="utf8"))
        except Exception:
            info = {}
    bad = []
    for pid in ids:
        if pid not in fun:
            continue
        try:
            b = OplSite(pid)
            fun[pid](b)
            ob = b.finish("%s_%d" % (tag, pid), prefix)
            me = ob.data
            me.calc_loop_triangles()
            v = [q.co for q in me.vertices]
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            out = os.path.join(raw, "%s_%d.glb" % (tag, pid))
            bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True,
                                      export_apply=True, export_cameras=False, export_lights=False,
                                      export_animations=False)
            bx = b.bbox()
            info[str(pid)] = {
                "name": b.name,
                "tile": b.tid,
                "lon": b.lon, "lat": b.lat,
                "triangles": len(me.loop_triangles),
                "materials": len(me.materials),
                "height": round(max(q.z for q in v), 1),
                "min_z": round(min(q.z for q in v), 3),
                "bbox": [round(min(p.x for p in v), 2), round(max(p.x for p in v), 2),
                         round(min(p.y for p in v), 2), round(max(p.y for p in v), 2)],
                "plot_bbox": [round(x, 2) for x in bx],
                "bytes": os.path.getsize(out),
            }
            print("BUILT", pid, info[str(pid)]["triangles"], "tris", info[str(pid)]["bytes"], "bytes")
        except Exception:
            traceback.print_exc()
            bad.append(pid)
    json.dump(info, open(info_path, "w", encoding="utf8"), indent=1)
    if full:
        try:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(raw, "%s_places.blend" % tag), compress=True)
        except Exception:
            traceback.print_exc()
    print("INFO", json.dumps(info))
    print("BAD", bad)
    if bad:
        raise SystemExit(1)
