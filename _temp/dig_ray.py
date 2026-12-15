import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(1); cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get()
fr = cam.data.view_frame(scene=sc); mw = cam.matrix_world
tl, bl = mw @ fr[3], mw @ fr[2]; tr = mw @ fr[0]
def ray(u, v):  # u,v in 0..1 from top-left
    p = tl + (tr - tl) * u + (bl - tl) * v; o = mw.translation; d = (p - o).normalized()
    hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, o, d); return (ob.name if ob else None, tuple(round(x, 3) for x in loc) if hit else None)
for v in (0.668, 0.671, 0.674, 0.677, 0.68, 0.685):
    print("RY|", v, [ray(u, v) for u in (0.3, 0.5)])
