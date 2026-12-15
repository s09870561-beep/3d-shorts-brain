import bpy, os
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
D = r"D:\3d shorts\_temp"
o = bpy.data.objects["Earth_Cutaway_Block"]
print("PF| obj mb attrs", [a for a in dir(o) if "motion" in a.lower()], [a for a in dir(o.cycles) if "motion" in a.lower()] if hasattr(o, "cycles") else None)
print("PF| boolean users of Cutter_Pit", [(x.name, m.name) for x in bpy.data.objects for m in x.modifiers if m.type == "BOOLEAN" and m.object and m.object.name == "Cutter_Pit"])
tf = bpy.data.objects["FX_Tornado_Funnel"]; dg = bpy.context.evaluated_depsgraph_get()
me = tf.evaluated_get(dg).to_mesh(); zs = [tf.matrix_world @ v.co for v in me.vertices]; zmax = max(p.z for p in zs)
top = [p for p in zs if p.z > zmax - 3.0]; tops = [Vector((sum(p.x for p in top) / len(top), sum(p.y for p in top) / len(top), zmax))]
tops += [min(top, key=lambda p: p.x), max(top, key=lambda p: p.x)]
print("PF| tornado top", [tuple(round(c, 1) for c in t) for t in tops])
sc = bpy.context.scene; cam = sc.camera
src = open(os.path.join(D, "vl_cam.py"), encoding="utf-8").read()
for crane in (10, 6, 3, 0):
    g = {"__name__": "vl"}; exec(open(os.path.join(D, "vl_common.py"), encoding="utf-8").read(), g)
    s2 = src.replace("24: (14, 10, PIT_B, None)", f"24: (14, {crane}, PIT_B, None)")
    g["log"] = lambda *a: None; exec(s2, g); g["apply_interp"]()
    worst = []
    for f in range(1, 46):
        sc.frame_set(f); y = min(1 - w2c(sc, cam, t).y for t in tops); worst.append((round(y, 3), f))
    pit = []
    for f in (24,):
        sc.frame_set(f); pit.append(round(1 - w2c(sc, cam, Vector((0, 0, -3.35))).y, 2))
    print("PF| crane24", crane, "min tornado-top y (f15-35):", min(w for w in worst if 15 <= w[1] <= 35), "| f1-45:", min(worst), "| pit-floor-front y@24", pit)
