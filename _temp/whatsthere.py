import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(60)
dg = bpy.context.evaluated_depsgraph_get()
for p in (Vector((3.0, 0.3, 0.05)), Vector((-4.0, 0.5, 0.05)), Vector((0.0, 1.0, 0.05))):
    hits = []
    for o in sc.objects:
        if o.type != 'MESH' or o.hide_render: continue
        e = o.evaluated_get(dg)
        pts = [e.matrix_world @ Vector(c) for c in e.bound_box]
        mn = Vector([min(v[i] for v in pts) for i in range(3)]); mx = Vector([max(v[i] for v in pts) for i in range(3)])
        if all(mn[i] - 0.02 <= p[i] <= mx[i] + 0.02 for i in range(3)): hits.append((o.name, [m.name for m in o.data.materials][:2]))
    print("AT", tuple(p), hits)
