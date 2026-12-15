import bpy, os, time
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
D = r"D:\3d shorts\_temp"; sc = bpy.context.scene; cam = sc.camera
tf = bpy.data.objects["FX_Tornado_Funnel"]; tm = bpy.data.objects["FX_Tornado_Mist"]
def tops():
    dg = bpy.context.evaluated_depsgraph_get(); ev = tf.evaluated_get(dg)
    bb = [ev.matrix_world @ Vector(c) for c in ev.bound_box]; zt = max(p.z for p in bb)
    xs = [p.x for p in bb]; ys = [p.y for p in bb]
    return [Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, zt))], zt
for f in (1, 15, 24, 30, 45):
    sc.frame_set(f); t, zt = tops(); print("P2| f", f, "funnel top z", round(zt, 1), "loc", tuple(round(v, 1) for v in tf.matrix_world.translation), "scale", tuple(round(v, 2) for v in tf.scale))
src = open(os.path.join(D, "vl_cam.py"), encoding="utf-8").read()
for crane in (10, 4, 0, -3):
    g = {"__name__": "vl"}; exec(open(os.path.join(D, "vl_common.py"), encoding="utf-8").read(), g); g["log"] = lambda *a: None
    exec(src.replace("24: (14, 10, PIT_B, None)", f"24: (14, {crane}, PIT_B, None)"), g); g["apply_interp"]()
    res = []
    for f in range(1, 46):
        sc.frame_set(f); t, _ = tops(); res.append((round(1 - w2c(sc, cam, t[0]).y, 3), f))
    print("P2| crane24", crane, "min top-y f15-35", min(r for r in res if 15 <= r[1] <= 35), "f1-45", min(res))
