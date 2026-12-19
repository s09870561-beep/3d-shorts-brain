# LUCAS b5: X-ray shell material (object-level override on Jack's meshes) + scan-line plane.
import bpy
D = bpy.data
m = D.materials.get("M_XRAY") or D.materials.new("M_XRAY")
m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
try: m.surface_render_method = "BLENDED"
except Exception: pass
m.use_backface_culling = True
out = nt.nodes.new("ShaderNodeOutputMaterial")
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .55
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
nt.links.new(lw.outputs["Facing"], pw.inputs[0])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (.25, .62, 1.0, 1)
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 3.2
nt.links.new(pw.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs["Strength"])
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
mx = nt.nodes.new("ShaderNodeMixShader")
a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .75; a.inputs[2].default_value = .12
nt.links.new(pw.outputs[0], a.inputs[0])
nt.links.new(a.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs["Surface"])
m.use_fake_user = True
# scan line: thin glowing plane across the body (YZ plane), moved along X by the shot code
o = D.objects.get("XRAY_SCAN")
if not o:
    me = D.meshes.new("XRAY_SCAN"); h = .5
    me.from_pydata([(0, -h, -.25), (0, h, -.25), (0, h, .45), (0, -h, .45)], [], [(0, 1, 2, 3)])
    o = D.objects.new("XRAY_SCAN", me); D.collections["05_FX"].objects.link(o)
ms = D.materials.get("M_XSCAN") or D.materials.new("M_XSCAN"); ms.use_nodes = True; n2 = ms.node_tree; n2.nodes.clear()
try: ms.surface_render_method = "BLENDED"
except Exception: pass
o2 = n2.nodes.new("ShaderNodeOutputMaterial"); e2 = n2.nodes.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (.35, .75, 1, 1); e2.inputs["Strength"].default_value = 6
t2 = n2.nodes.new("ShaderNodeBsdfTransparent"); m2 = n2.nodes.new("ShaderNodeMixShader")
gr = n2.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "QUADRATIC_SPHERE"
tc = n2.nodes.new("ShaderNodeTexCoord"); mp = n2.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1.8, 2.2)
n2.links.new(tc.outputs["Object"], mp.inputs["Vector"]); n2.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
n2.links.new(gr.outputs["Fac"], m2.inputs[0]); n2.links.new(t2.outputs[0], m2.inputs[1]); n2.links.new(e2.outputs[0], m2.inputs[2])
n2.links.new(m2.outputs[0], o2.inputs["Surface"])
o.data.materials.clear(); o.data.materials.append(ms)
o.location = (0, 0, -500); o.hide_render = o.hide_viewport = True
print("xray ok")
