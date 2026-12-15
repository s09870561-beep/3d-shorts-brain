import bpy
o = bpy.data.objects["FX_Tornado_Funnel"]; o.location = (-26.0, 130.0, -4.0)
m = bpy.data.objects["FX_Tornado_Mist"]; m.location.x += 6.0
tm = bpy.data.materials["Mat_Tornado"]; N = tm.node_tree.nodes
H = 55 * o.scale.z
N["TopFade"].inputs[1].default_value = o.location.z + 0.80 * H; N["TopFade"].inputs[2].default_value = o.location.z + 0.99 * H
N["EdgeFade"].inputs[1].default_value, N["EdgeFade"].inputs[2].default_value = 0.15, 0.80
for n in N:
    if n.type == "MATH" and n.operation == "MULTIPLY" and n.use_clamp and abs(n.inputs[1].default_value - 1.6) < 1e-3: n.inputs[1].default_value = 2.4
p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (0.10, 0.11, 0.13, 1)
bpy.ops.wm.save_mainfile(); print("FX6C funnel", tuple(o.location), "topfade", round(N["TopFade"].inputs[1].default_value, 1), flush=True)
