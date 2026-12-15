import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
dm = bpy.data.materials["Mat_Dust_Dig"]; nt = dm.node_tree; N = nt.nodes; L = nt.links
p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
a_src = p.inputs["Alpha"].links[0].from_socket
def rend(tag, f=30):
    sc.frame_set(f); r.filepath = f"D:/3d shorts/_temp/bench/dr_{tag}.png"; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
rend("warm"); res = ["principled %.1f" % rend("pr")]
em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.66, 0.56, 0.42, 1)
tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
L.new(a_src, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
for s in (0.9, 1.3):
    em.inputs["Strength"].default_value = s; res.append("emit%.1f %.1f" % (s, rend("em%.1f" % s)))
print("DR|", " | ".join(res))
