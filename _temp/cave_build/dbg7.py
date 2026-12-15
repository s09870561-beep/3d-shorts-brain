import bpy, sys
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_cam as CM, cv_states as ST
from mathutils import Vector
ST.apply("hook"); r, cam = CM.set_pose("hook")
dg = bpy.context.evaluated_depsgraph_get(); cp = cam.matrix_world.translation
print("CAM", [round(v, 2) for v in cp])
for inst in dg.object_instances:
    o = inst.object; M = inst.matrix_world
    pts = [M @ Vector(c) for c in o.bound_box]
    ymin = min(p.y for p in pts)
    if ymin < -0.2 and o.type == "MESH" and not o.name.startswith(("VOL_", "FX_Sun", "_blk")):
        print("FRONT", o.name, inst.is_instance, inst.parent.name if inst.parent else "-", round(ymin, 2), [round(v, 2) for v in M.translation])
