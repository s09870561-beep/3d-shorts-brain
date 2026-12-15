import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera; o = bpy.data.objects["OUT_RadonVent"]
for f in (1829, 1835, 1840, 1846, 1848, 1857, 1862, 1868, 1875):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    P = [w2c(sc, cam, ev.matrix_world @ v.co) for v in me.vertices]
    band = [p.x * 1080 for p in P if 0.49 <= 1 - p.y <= 0.59]
    print("OV3| f", f, "outline x-range px", round(min(p.x for p in P) * 1080), round(max(p.x for p in P) * 1080), "| y-range", round(min(1 - p.y for p in P), 3), round(max(1 - p.y for p in P), 3), "| x in caption band", (round(min(band)), round(max(band))) if band else None)
    ev.to_mesh_clear()
