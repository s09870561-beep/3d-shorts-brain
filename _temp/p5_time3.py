import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
g = bpy.data.objects["Grass_Lip_Strip"]; src = bpy.data.collections["GRASS_LIP_SRC"]
ng = bpy.data.node_groups["GN_GrassLip"]
ri = next(n for n in ng.nodes if n.bl_idname == "FunctionNodeRandomValue" and n.data_type == "INT")
dm = next(n for n in ng.nodes if n.bl_idname == "ShaderNodeMath")
def setsrc(names):
    for o in list(src.objects): src.objects.unlink(o)
    for nm in names: src.objects.link(bpy.data.objects["grass_medium_01_%s_LOD0" % nm])
    ri.inputs[1].default_value = len(src.objects) - 1
def run(tag, f=2150):
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/h_%s.png" % tag; t = time.time()
    bpy.ops.render.render(write_still=True)
    dg = bpy.context.evaluated_depsgraph_get()
    n = sum(1 for d in dg.object_instances if d.is_instance and d.parent and d.parent.original == g)
    print("TM3|", tag, f, round(time.time() - t, 1), "inst", n, flush=True)
g.hide_render = True; run("warm_nograss"); run("nograss"); g.hide_render = False
setsrc(["small_a", "small_b", "tall_a", "tall_b", "tall_c"]); run("smalltall_d55")
setsrc(["mid_b", "mid_c", "small_a", "small_b", "tall_a", "tall_b", "tall_c"]); dm.inputs[1].default_value = 38; run("lowpoly_d38")
setsrc(["small_a", "small_b", "tall_a", "tall_b", "tall_c"]); dm.inputs[1].default_value = 45; run("smalltall_d45")
run("smalltall_d45_f45", 45)
