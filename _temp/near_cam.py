import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(10)
cam = sc.camera; cp = cam.matrix_world.translation; fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
dg = bpy.context.evaluated_depsgraph_get()
print("CAM", tuple(round(x, 2) for x in cp), "fwd", tuple(round(x, 2) for x in fwd))
for o in sc.objects:
    if o.type not in ("MESH", "CURVE") or o.hide_render: continue
    e = o.evaluated_get(dg)
    pts = [e.matrix_world @ Vector(c) for c in e.bound_box]
    ctr = sum(pts, Vector()) / 8
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    q = Vector([min(max(cp[i], mn[i]), mx[i]) for i in range(3)])   # closest bbox point
    d = (q - cp).length
    if d < 1.0 and (ctr - cp).dot(fwd) > 0: print("NEAR", o.name, round(d, 2), tuple(round(x, 2) for x in ctr), tuple(round(x, 2) for x in o.dimensions))
