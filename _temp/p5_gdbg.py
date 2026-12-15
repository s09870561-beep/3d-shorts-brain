import bpy
sc = bpy.context.scene; sc.frame_set(45)
dg = bpy.context.evaluated_depsgraph_get()
g = bpy.data.objects["Grass_Lip_Strip"]
ins = [(d.object.name, d.matrix_world.translation.copy(), d.matrix_world.to_scale()) for d in dg.object_instances if d.is_instance and d.parent and d.parent.original == g]
print("GD| n", len(ins)); [print("GD|", n, tuple(round(v,2) for v in t), tuple(round(v,2) for v in s)) for n,t,s in ins[:8]]
for o in bpy.data.collections["GRASS_LIP_SRC"].objects: print("GD| src", o.name, tuple(round(v,3) for v in o.scale), tuple(round(v,2) for v in o.rotation_euler), o.hide_render, o.visible_get())
lc = bpy.data.collections["LL_FaceFill_Receivers"]; print("GD| LLFF hide_render", lc.hide_render, "in scene", lc.name in [c.name for c in sc.collection.children_recursive])
print("GD| strip vis", g.hide_render, g.visible_get(), g.users_collection[0].name, g.users_collection[0].hide_render)
c1 = bpy.data.objects["Grass_Clump_001"]; print("GD| clump001 scale", tuple(c1.scale), "mat", c1.active_material.name, c1.active_material.surface_render_method)
