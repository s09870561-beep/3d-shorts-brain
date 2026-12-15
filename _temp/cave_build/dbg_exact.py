import bpy, bmesh
o = bpy.data.objects["Earth_Cutaway_Block"]
bm = bmesh.new(); bm.from_mesh(o.data); print("RES base nonmanifold", sum(1 for e in bm.edges if not e.is_manifold)); bm.free()
def cnt():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return len(o.evaluated_get(dg).data.polygons)
for m in o.modifiers: m.show_viewport = False
print("RES base", cnt())
for solver in ("EXACT",):
    for m in o.modifiers:
        m.solver = solver; m.show_viewport = True; print("RES", solver, "+", m.name, cnt())
