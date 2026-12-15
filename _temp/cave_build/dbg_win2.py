import bpy, sys, math
from mathutils import Vector
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_cam as CM
sc = bpy.context.scene; rig, cam = CM.rig()
pose = ((-2.389, 1.467, 0.693), -14, 8, 5.677, 34.0)
for f in (812, 820):
    sc.frame_set(f); CM.set_pose(pose); cam.rotation_euler = (math.radians(90), 0, 0); bpy.context.view_layer.update()
    for n in ("WINDOW_Frame", "DOOR_Frame"):
        o = bpy.data.objects[n]; pr = CM.project([o.matrix_world @ Vector(c) for c in o.bound_box])
        print("F", f, n, [round(v, 3) for v in o.matrix_world.translation], [round(min(p[0] for p in pr), 3), round(max(p[0] for p in pr), 3), round(min(p[1] for p in pr), 3), round(max(p[1] for p in pr), 3)])
    print("F", f, "rig", [round(v, 3) for v in rig.matrix_world.translation], "cam", [round(v, 3) for v in cam.matrix_world.translation])
