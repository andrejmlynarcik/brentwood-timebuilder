"""Billericay High Street shops and landmarks, Billericay. Run: blender --background --python build_billericayhs.py [-- id id ...]"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bh_core import *
import bhs_left, bhs_right, bhs_right2, bhs_right3
from bhs_reg import FUN

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ids = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else sorted(FUN)
    info, bad = {}, []
    lon0, lat0 = .4170, 51.6245
    for pid in ids:
        if pid not in FUN:
            continue
        try:
            b = B(pid); FUN[pid](b); b.prune()
            print(pid, end=" ")
            ob = b.finish("bhs_%d" % pid, "BHS_", b.anchor, cleanup=())
            me = ob.data; me.calc_loop_triangles(); v = [q.co for q in me.vertices]
            ox, oy = zip(*B(pid).o)
            info[pid] = {"triangles": len(me.loop_triangles), "height": round(max(q.z for q in v), 1), "min_z": round(min(q.z for q in v), 3),
                         "outside": round(max(min(ox) - min(q.x for q in v), max(q.x for q in v) - max(ox), min(oy) - min(q.y for q in v), max(q.y for q in v) - max(oy)), 2)}
            bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, ob.name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                                      export_apply=True, export_cameras=False, export_lights=False, export_animations=False)
            lo, la = PLOTS[pid]["c"]
            ob.location = ((lo - lon0) * 111320 * math.cos(math.radians(lat0)), (la - lat0) * 110540, 0)
        except Exception:
            import traceback; traceback.print_exc(); bad.append(pid)
    if len(ids) == len(FUN):
        json.dump({str(k): v for k, v in info.items()}, open(os.path.join(HERE, "build_info.json"), "w"), indent=1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "billericayhs.blend"), compress=True)
    print("INFO", {k: tuple(x.values()) for k, x in info.items()})
    print("BAD", bad)
