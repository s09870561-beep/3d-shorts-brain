import bpy
def principled(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
def log(*a): print("FX6B|", *a, flush=True)
# tornado: top fades into cloud base, much softer silhouette, rougher displacement
tm = bpy.data.materials["Mat_Tornado"]; N = tm.node_tree.nodes; L = tm.node_tree.links; p = principled(tm)
ef = N["EdgeFade"]; ef.inputs[1].default_value, ef.inputs[2].default_value = 0.10, 0.62
if "TopFade" not in N:
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    o = bpy.data.objects["FX_Tornado_Funnel"]
    z0 = o.location.z + 0.62 * 55 * o.scale.z; z1 = o.location.z + 0.97 * 55 * o.scale.z
    tf = N.new("ShaderNodeMapRange"); tf.name = "TopFade"; tf.interpolation_type = "SMOOTHSTEP"
    tf.inputs[1].default_value, tf.inputs[2].default_value, tf.inputs[3].default_value, tf.inputs[4].default_value = z0, z1, 1.0, 0.0
    L.new(sep.outputs["Z"], tf.inputs[0])
    src = p.inputs["Alpha"].links[0].from_socket
    m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.use_clamp = True
    L.new(src, m.inputs[0]); L.new(tf.outputs[0], m.inputs[1]); L.new(m.outputs[0], p.inputs["Alpha"])
    log("top fade z", round(z0, 1), "->", round(z1, 1))
fun = bpy.data.objects["FX_Tornado_Funnel"]; fun.modifiers["Displace"].strength = 2.6
bpy.data.textures["TX_Funnel_Noise"].noise_scale = 2.2
# windows: darker reflective glass, faint warm glow, no unlit curtain
for n in ("Window_Curtain_L", "Window_Curtain_R"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
gp = principled(bpy.data.materials["Mat_Window_Glass"]); gp.inputs["Alpha"].default_value = 0.78
gp.inputs["Base Color"].default_value = (0.03, 0.035, 0.045, 1)
if "Specular IOR Level" in gp.inputs: gp.inputs["Specular IOR Level"].default_value = 0.8
wg = principled(bpy.data.materials["Mat_Window_Glow"])
wg.inputs["Emission Strength"].default_value = 0.55; wg.inputs["Base Color"].default_value = (0.12, 0.08, 0.05, 1)
bpy.ops.wm.save_mainfile(); log("SAVED")
