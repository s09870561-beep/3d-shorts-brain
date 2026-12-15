import bpy
sc = bpy.context.scene; sc.frame_set(1)
for o in bpy.data.objects:
    if o.type == "MESH" and not o.hide_render:
        for m in o.modifiers:
            if m.type == "BOOLEAN" and m.show_render and (m.object and m.object.name == "Cutter_Pit" or (m.collection and "Cutter_Pit" in m.collection.objects)):
                print("RB|", o.name, m.name, m.operation, m.solver)
mats = bpy.data.objects["Lawn_Top"].material_slots[0].material
print("RB| lawn disp", mats.displacement_method if hasattr(mats,'displacement_method') else None)
