import bpy, sys, math
from mathutils import Vector
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_cam as CM
sc = bpy.context.scene; rig, cam = CM.rig()
sc.frame_set(820)
CM.set_pose(((-2.389, 1.467, 0.693), -14, 8, 5.677, 34.0)); bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.name.startswith(("WINDOW_Frame", "DOOR_Frame")) and not o.hide_render:
        pr = [p for p in CM.project([o.matrix_world @ Vector(c) for c in o.bound_box]) if p[2] > 0]
        print("H", o.name, o.type, [round(min(p[0] for p in pr), 3), round(max(p[0] for p in pr), 3), round(min(p[1] for p in pr), 3), round(max(p[1] for p in pr), 3)])
print("H cam", [round(v, 3) for v in cam.matrix_world.translation], sc.camera.name, cam.data.lens, cam.data.sensor_fit, sc.render.resolution_x, sc.render.resolution_y)
