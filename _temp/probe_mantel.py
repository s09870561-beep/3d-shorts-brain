import bpy, sys, os
sys.path.insert(0, "D:/3d shorts/_temp/cave_build")
import cv_set as S
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(1865)
print("HX HY", S.HX, S.HY)
for o in bpy.data.objects:
    if o.hide_render or o.type != "MESH": continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    if lo.x < S.HX + 0.3 and hi.x > S.HX - 0.3 and lo.z < 2.3 and hi.z > 1.5 and lo.y < S.HY + 0.6 and hi.y > S.HY - 0.6:
        if (hi - lo).length < 6:
            mats = [m.name for m in o.data.materials if m]
            print("OBJ", o.name, [round(v,2) for v in lo], [round(v,2) for v in hi], mats, o.get("fade"))
