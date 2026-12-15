import bpy
sc = bpy.context.scene; sc.frame_set(1660); dg = bpy.context.evaluated_depsgraph_get()
sp = bpy.data.objects.get("PROP_spear")
print("SPEAR exists:", sp is not None)
if sp:
    e = sp.evaluated_get(dg); vs = [e.matrix_world @ v.co for v in e.data.vertices]
    print("SPEAR bbox", [round(min(v[i] for v in vs), 2) for i in range(3)], [round(max(v[i] for v in vs), 2) for i in range(3)],
          "| hide", sp.hide_render, "| cons", [(c.type, c.target.name if c.target else None, c.subtarget) for c in sp.constraints],
          "| scale", [round(x, 3) for x in e.matrix_world.to_scale()])
d = bpy.data.objects["CH_Defender"]; print("DEFENDER ctl", [round(x, 2) for x in d.matrix_world.translation])
