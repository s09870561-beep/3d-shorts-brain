import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
g = bpy.data.objects["Grass_Lip_Strip"]; src = bpy.data.collections["GRASS_LIP_SRC"]
ng = bpy.data.node_groups["GN_GrassLip"]
ri = next(n for n in ng.nodes if n.bl_idname == "FunctionNodeRandomValue" and n.data_type == "INT")
dm = next(n for n in ng.nodes if n.bl_idname == "ShaderNodeMath")
def run(tag):
    sc.frame_set(2150); r.filepath = "D:/3d shorts/_temp/bench/g_%s.png" % tag; t = time.time()
    bpy.ops.render.render(write_still=True)
    dg = bpy.context.evaluated_depsgraph_get()
    n = sum(1 for d in dg.object_instances if d.is_instance and d.parent and d.parent.original == g)
    print("TM2|", tag, round(time.time() - t, 1), "inst", n, flush=True)
run("warm")
g.visible_shadow = False; run("noshadow")
for nm in ("large_a", "large_b", "large_c", "mid_a"):
    src.objects.unlink(bpy.data.objects["grass_medium_01_%s_LOD0" % nm])
ri.inputs[1].default_value = len(src.objects) - 1
run("noshadow_lowpoly")
g.visible_shadow = True; run("shadow_lowpoly")
