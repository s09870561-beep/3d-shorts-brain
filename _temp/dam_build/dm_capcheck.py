"""read-only: project per-beat hero points (dm_check.HERO) every frame -> screen y (px from top) for the caption-band check"""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, r"D:\3d shorts\_temp\dam_build")
src = open(r"D:\3d shorts\_temp\dam_build\dm_check.py", encoding="utf-8").read()
HERO = eval(src[src.index("HERO = [") + 7: src.index("]\n\n\ndef bvh_of") + 1])
sc = bpy.context.scene; cam = bpy.data.objects["CAM_Main"]; out = {}
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f); pts = []
    for f0, f1, label, P in HERO:
        if not (f0 <= f <= f1): continue
        if isinstance(P, str): P = [tuple(bpy.data.objects[P].matrix_world.translation)]
        for p in P:
            v = world_to_camera_view(sc, cam, Vector(p))
            if v.z > 0: pts.append((label, round(v.x * 1080), round((1 - v.y) * 1920)))
    out[f] = pts
json.dump(out, open(r"D:\3d shorts\_temp\g5_capcheck.json", "w"))
print("CAPCHECK done", len(out))
