# (re)install the frame handler that drives the whole reel from sh.go(frame)
import bpy
def lucas_go(scene, depsgraph=None):
    sh = bpy.app.driver_namespace.get("sh")
    if sh: sh.go(scene.frame_current + scene.frame_subframe)
for h in list(bpy.app.handlers.frame_change_pre):
    if getattr(h, "__name__", "") == "lucas_go": bpy.app.handlers.frame_change_pre.remove(h)
bpy.app.handlers.frame_change_pre.append(lucas_go)
print("handler ok")
