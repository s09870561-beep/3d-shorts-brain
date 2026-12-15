import bpy
o = bpy.data.objects["Earth_Cutaway_Block"]
mods = list(o.modifiers)
def count():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    return len(o.evaluated_get(dg).data.polygons)
for m in mods: m.show_viewport = False
print("base", count())
for m in mods:
    m.show_viewport = True; print(m.name, m.solver, count()); m.show_viewport = False
for m in mods: m.show_viewport = True
print("all", count())
for c in bpy.data.collections["02_Cutters"].objects:
    me = c.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me)
    nm = sum(1 for e in bm.edges if not e.is_manifold); print(c.name, "nonmanifold edges", nm, "faces", len(bm.faces)); bm.free()
