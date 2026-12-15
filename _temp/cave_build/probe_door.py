import bpy, sys
sys.path.insert(0, "D:/3d shorts/_temp/cave_build")
import cv_cam as CM
sc = bpy.context.scene; d = bpy.data.objects["DOOR_Oak"]
for f in (770, 780, 785, 790, 793, 797, 799, 805):
    sc.frame_set(f); b = CM.obj_screen_box([d]); print("DOOR", f, [round(v, 3) for v in b] if b else None, "rotz", round(d.rotation_euler.z, 3))
