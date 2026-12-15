import bpy
sc = bpy.context.scene; sc.frame_set(861); cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get()
fr = cam.data.view_frame(scene=sc); mw = cam.matrix_world; tl, tr, bl = mw @ fr[3], mw @ fr[0], mw @ fr[2]
for v in (0.45, 0.6):
    row = []
    for i in range(0, 41):
        u = i / 40; p = tl + (tr - tl) * u + (bl - tl) * v; o = mw.translation; d = (p - o).normalized()
        hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, o, d); row.append(f"{u:.3f}:{ob.name[:14] if ob else '-'}")
    print("TR2| v", v, " ".join(row))
