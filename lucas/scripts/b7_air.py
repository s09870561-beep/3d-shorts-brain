# LUCAS b7: camera cloud card (white-out for the set swap) + parachute rigging lines.
import bpy, bmesh, math
D = bpy.data
def kill(n):
    o = D.objects.get(n)
    if o: D.objects.remove(o, do_unlink=True)
kill("CLOUD_CARD")
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.8)
me = D.meshes.new("CLOUD_CARD"); bm.to_mesh(me); bm.free()
cc = D.objects.new("CLOUD_CARD", me); D.collections["05_FX"].objects.link(cc)
cc.parent = D.objects["CAM"]; cc.location = (0, 0, -.25); cc["fade"] = 0.0
m = D.materials.get("M_CloudCard") or D.materials.new("M_CloudCard"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
try: m.surface_render_method = "BLENDED"
except Exception: pass
N = nt.nodes.new; L = nt.links.new
out = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (.92, .94, .97, 1); em.inputs["Strength"].default_value = 1.15
tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3; nz.inputs["Detail"].default_value = 6
L(tc.outputs["Object"], nz.inputs["Vector"])
at = N("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "fade"
# alpha = clamp((noise - 1 + 2*fade) * 3)
a1 = N("ShaderNodeMath"); a1.operation = "MULTIPLY_ADD"; a1.inputs[1].default_value = 2; a1.inputs[2].default_value = -1; L(at.outputs["Fac"], a1.inputs[0])
a2 = N("ShaderNodeMath"); a2.operation = "ADD"; L(nz.outputs["Fac"], a2.inputs[0]); L(a1.outputs[0], a2.inputs[1])
a3 = N("ShaderNodeMath"); a3.operation = "MULTIPLY"; a3.use_clamp = True; a3.inputs[1].default_value = 3; L(a2.outputs[0], a3.inputs[0])
L(a3.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
cc.data.materials.append(m); cc.hide_render = cc.hide_viewport = True
cc.visible_shadow = False
# rigging lines: 4 thin tubes, vertices moved per frame (8 verts per ring, 2 rings per line)
kill("CHUTE_LINES")
bm = bmesh.new(); seg = 6
for k in range(4):
    r0 = [bm.verts.new((math.cos(2 * math.pi * i / seg) * .004, math.sin(2 * math.pi * i / seg) * .004, 0)) for i in range(seg)]
    r1 = [bm.verts.new((math.cos(2 * math.pi * i / seg) * .004, math.sin(2 * math.pi * i / seg) * .004, 1)) for i in range(seg)]
    for i in range(seg): j = (i + 1) % seg; bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
me = D.meshes.new("CHUTE_LINES"); bm.to_mesh(me); bm.free()
cl = D.objects.new("CHUTE_LINES", me); D.collections["04_Props"].objects.link(cl)
ml = D.materials.get("M_Lines") or D.materials.new("M_Lines"); ml.use_nodes = True
b = next(n for n in ml.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.55, .55, .5, 1); b.inputs["Roughness"].default_value = .8
cl.data.materials.append(ml); cl.location = (0, 0, -500)
print("air ok")
