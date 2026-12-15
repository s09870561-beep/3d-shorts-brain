import bpy
o = bpy.data.objects["Earth_Cutaway_Block"]; mods = list(o.modifiers)
def count():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return len(o.evaluated_get(dg).data.polygons)
for m in mods: m.show_viewport = False
for m in mods:
    m.show_viewport = True; print("cum +", m.name, count())
