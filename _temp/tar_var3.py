import bpy, numpy as np
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; sc.frame_set(861)
r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.40, 0.55, 0.30, 0.70
tm = bpy.data.materials["Mat_Tar"]; nt = tm.node_tree; N = nt.nodes; L = nt.links
p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); bp = next(n for n in N if n.type == "BUMP")
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; L.new(bp.outputs[0], lw.inputs["Normal"])
mr = N.new("ShaderNodeMapRange"); L.new(lw.outputs["Facing"], mr.inputs[0])
df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.015, 0.015, 0.016, 1); L.new(bp.outputs[0], df.inputs["Normal"])
ms = N.new("ShaderNodeMixShader"); L.new(mr.outputs[0], ms.inputs[0]); L.new(p.outputs[0], ms.inputs[1]); L.new(df.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
N["P_TarStroke"].inputs["Scale"].default_value = 10.0
for tag, a, b, mx, bs in (("g3", 0.5, 0.95, 0.75, 0.6),):
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = a, b, 0.0, mx
    bp.inputs["Strength"].default_value = bs
    r.filepath = f"D:/3d shorts/_temp/bench/tar2_{tag}.png"; bpy.ops.render.render(write_still=True); print("TV2|", tag, flush=True)
