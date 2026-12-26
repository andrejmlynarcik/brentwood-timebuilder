"""Billericay outlying places (groceries, busy places, parks and open spaces).

Run: blender --background --factory-startup --python build_btp.py [-- id id ...]

Raw GLBs are written to the directory in BTP_RAW (default ./raw); optimise them
into public/models/btp_<id>.glb with gltf-transform (see check.md).
"""
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from btp_core import Site
from btp_reg import FUN

RAW = os.environ.get("BTP_RAW") or os.path.join(HERE, "raw")

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else sorted(FUN)
    os.makedirs(RAW, exist_ok=True)
    info_path = os.path.join(HERE, "build_info.json")
    info = {}
    if os.path.exists(info_path) and len(ids) != len(FUN):
        try:
            info = json.load(open(info_path, encoding="utf8"))
        except Exception:
            info = {}
    bad = []
    for pid in ids:
        if pid not in FUN:
            continue
        try:
            b = Site(pid)
            FUN[pid](b)
            ob = b.finish("btp_%d" % pid, "BTP_")
            me = ob.data
            me.calc_loop_triangles()
            v = [q.co for q in me.vertices]
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            out = os.path.join(RAW, "btp_%d.glb" % pid)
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
    if len(ids) == len(FUN):
        json.dump(info, open(info_path, "w", encoding="utf8"), indent=1)
        try:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAW, "billericay_places.blend"), compress=True)
        except Exception:
            traceback.print_exc()
    print("INFO", json.dumps(info))
    print("BAD", bad)
    if bad:
        raise SystemExit(1)
