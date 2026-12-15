import bpy, sys, os, json, math
from mathutils import Vector
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_cam as CM
sc = bpy.context.scene; rig = bpy.data.objects["CAM_RIG_MASTER"]; cam = bpy.data.objects["CAM_Main"]
ov = json.load(open(r"D:\3d shorts\_temp\cave_build\cam_overrides.json"))
for f in (812, 813, 817):
    sc.frame_set(f)
    print("CAM", f, [round(v, 3) for v in rig.location], [round(math.degrees(v), 2) for v in rig.rotation_euler], round(cam.location.y, 3), round(cam.data.lens, 2), [round(math.degrees(v), 2) for v in cam.rotation_euler])
    for n in ("WINDOW_Frame", "DOOR_Frame", "WINDOW_Glass"):
        o = bpy.data.objects[n]
        pr = CM.project([o.matrix_world @ Vector(c) for c in o.bound_box])
        print("   ", n, "hide", o.hide_render, "box", [round(min(p[0] for p in pr), 3), round(max(p[0] for p in pr), 3), round(min(p[1] for p in pr), 3), round(max(p[1] for p in pr), 3)])
print("OVR s05d", ov.get("s05d"))
