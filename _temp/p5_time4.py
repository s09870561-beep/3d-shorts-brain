import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
g = bpy.data.objects["Grass_Lip_Strip"]; src = bpy.data.collections["GRASS_LIP_SRC"]
ng = bpy.data.node_groups["GN_GrassLip"]; N = ng.nodes; L = ng.links
ri = next(n for n in N if n.bl_idname == "FunctionNodeRandomValue" and n.data_type == "INT")
dm = next(n for n in N if n.bl_idname == "ShaderNodeMath")
iop = next(n for n in N if n.bl_idname == "GeometryNodeInstanceOnPoints"); gout = next(n for n in N if n.bl_idname == "NodeGroupOutput")
rz = N.new("GeometryNodeRealizeInstances"); L.new(iop.outputs[0], rz.inputs[0]); L.new(rz.outputs[0], gout.inputs[0])
def setsrc(names):
    for o in list(src.objects): src.objects.unlink(o)
    for nm in names: src.objects.link(bpy.data.objects["grass_medium_01_%s_LOD0" % nm])
    ri.inputs[1].default_value = len(src.objects) - 1
def run(tag, f=2150):
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/k_%s.png" % tag; t = time.time()
    bpy.ops.render.render(write_still=True)
    ev = g.evaluated_get(bpy.context.evaluated_depsgraph_get()); print("TM4|", tag, f, round(time.time() - t, 1), "verts", len(ev.data.vertices), flush=True)
setsrc(["small_a", "small_b", "tall_a", "tall_b", "tall_c"]); dm.inputs[1].default_value = 45; run("warm"); run("realize_smalltall_d45")
setsrc(["mid_b", "mid_c", "small_a", "small_b", "tall_a", "tall_b", "tall_c"]); dm.inputs[1].default_value = 45; run("realize_lowpoly_d45")
