import bpy, sys, os, faulthandler
faulthandler.enable()
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST, cv_cam as CM
print("A", flush=True); bpy.context.scene.frame_set(15); print("B frame_set", flush=True)
ST.apply("hook"); print("C state", flush=True)
CM.set_pose("hook"); print("D pose", flush=True)
dg = bpy.context.evaluated_depsgraph_get(); dg.update(); print("E dg", flush=True)
