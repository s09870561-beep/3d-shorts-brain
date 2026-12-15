import bpy, math
sc = bpy.context.scene; O = bpy.data.objects
for f in (800, 1065, 1095, 1125, 1725, 1760, 1775, 1935, 1995):
    sc.frame_set(f)
    d = O["DOOR_Oak"]
    hid = [o.name for o in O if o.name.startswith(("SHELF_", "FIREWOOD_", "RUG_Wool", "PROP_Kettle")) and o.hide_render]
    sc_ = [ (o.name, round(o.scale.x, 3)) for o in O if o.name.startswith("SHELF_") and abs(o.scale.x) < 0.02]
    print("F", f, "door_rotZ", round(math.degrees(d.rotation_euler.z), 2), "door_hidden", d.hide_render, "| hidden props", hid[:6], "| zero-scale", sc_[:4])
print("DOOR fcurves", [(fc.data_path, fc.array_index, [(round(k.co.x), round(math.degrees(k.co.y), 1)) for k in fc.keyframe_points]) for fc in (d.animation_data.action.fcurves if hasattr(d.animation_data.action, "fcurves") else [c for l in d.animation_data.action.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]) if fc.data_path == "rotation_euler"])
