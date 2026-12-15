import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(1865); dg = bpy.context.evaluated_depsgraph_get()
cam = sc.camera; fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]   # tr, br, bl, tl
o = cam.matrix_world.translation
from collections import Counter
c = Counter()
for i in range(12):
    for j in range(12):
        u = 0.46 + 0.10 * i / 11; v = 0.70 + 0.16 * j / 11
        p = fr[2] + (fr[1] - fr[2]) * u + (fr[3] - fr[2]) * v
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, o, (p - o).normalized())
        if hit:
            mi = ob.data.polygons[idx].material_index if idx < len(ob.data.polygons) else -1
            mn = ob.material_slots[mi].material.name if 0 <= mi < len(ob.material_slots) and ob.material_slots[mi].material else None
            c[(ob.name, mn)] += 1
            if i % 4 == 0 and j % 4 == 0: print("HIT", round(u,2), round(v,2), ob.name, mn, [round(x,2) for x in loc], [round(x,2) for x in nrm])
for k, n in c.most_common(): print("CNT", n, k)
