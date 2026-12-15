import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
src = bpy.data.collections["GRASS_LIP_SRC"]; ng = bpy.data.node_groups["GN_GrassLip"]
ri = next(n for n in ng.nodes if n.bl_idname == "FunctionNodeRandomValue" and n.data_type == "INT")
dm = next(n for n in ng.nodes if n.bl_idname == "ShaderNodeMath")
for o in list(src.objects): src.objects.unlink(o)
for nm in ("mid_b", "mid_c", "small_a", "small_b", "tall_a", "tall_b", "tall_c"): src.objects.link(bpy.data.objects["grass_medium_01_%s_LOD0" % nm])
ri.inputs[1].default_value = len(src.objects) - 1; dm.inputs[1].default_value = 38
for f in (45, 46):
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/m_lowpoly_d38_%d.png" % f; t = time.time(); bpy.ops.render.render(write_still=True); print("TM5|", f, round(time.time() - t, 1))
