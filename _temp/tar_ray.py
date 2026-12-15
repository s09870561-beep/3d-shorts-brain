import bpy
sc = bpy.context.scene; sc.frame_set(861); cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get()
fr = cam.data.view_frame(scene=sc); mw = cam.matrix_world; tl, tr, bl = mw @ fr[3], mw @ fr[0], mw @ fr[2]
for u, v in ((0.55, 0.45), (0.6, 0.53), (0.65, 0.6), (0.52, 0.62), (0.7, 0.4)):
    p = tl + (tr - tl) * u + (bl - tl) * v; o = mw.translation; d = (p - o).normalized()
    hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, o, d)
    print("TR|", (u, v), ob.name if ob else None, tuple(round(x, 2) for x in loc) if hit else None, tuple(round(x, 2) for x in nrm) if hit else None, ob.active_material.name if ob and ob.active_material else None)
