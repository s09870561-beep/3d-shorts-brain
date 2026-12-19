# Extras for s_shots: cut wipe height (cut_z) + per-object "fade" in NG_CUT; cap alpha follows the wipe; SLICE_LINE;
# 3D labels LBL_4CM / LBL_44 (object prop "a" = alpha); FX_CARD (camera-parented flash card, scene prop a_card);
# garden HDRI rotation to match the garden sun; s_load.py.
import bpy, bmesh, math
from mathutils import Vector as V, Matrix
D = bpy.data; S = bpy.context.scene
for k, v in (("cut_z", 99.0), ("a_card", 0.0)):
    if k not in S: S[k] = v
# ---- NG_CUT: clip only above cut_z; object "fade" -> transparent
g = D.node_groups["NG_CUT"]; N, L = g.nodes.new, g.links.new
if not g.nodes.get("CUT_Z"):
    gt = next(n for n in g.nodes if n.type == "MATH" and n.operation == "GREATER_THAN")
    sp = gt.inputs[0].links[0].from_node
    az = N("ShaderNodeAttribute"); az.attribute_type = "VIEW_LAYER"; az.attribute_name = "cut_z"; az.name = "CUT_Z"
    gz = N("ShaderNodeMath"); gz.operation = "GREATER_THAN"; L(sp.outputs["Z"], gz.inputs[0]); L(az.outputs["Fac"], gz.inputs[1])
    mm = N("ShaderNodeMath"); mm.operation = "MULTIPLY"; L(gt.outputs[0], mm.inputs[0]); L(gz.outputs[0], mm.inputs[1])
    of = N("ShaderNodeAttribute"); of.attribute_type = "OBJECT"; of.attribute_name = "fade"
    mx = N("ShaderNodeMath"); mx.operation = "MAXIMUM"; L(mm.outputs[0], mx.inputs[0]); L(of.outputs["Fac"], mx.inputs[1])
    ms = next(l.to_node for l in gt.outputs[0].links if l.to_node.type == "MIX_SHADER")
    L(mx.outputs[0], ms.inputs[0])
# ---- cap alpha follows the wipe (z > cut_z)
m = D.materials["M_SECTION"]; nt = m.node_tree
if not nt.nodes.get("CAP_Z"):
    gt = next(n for n in nt.nodes if n.type == "MATH" and n.operation == "GREATER_THAN")
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    az = nt.nodes.new("ShaderNodeAttribute"); az.attribute_type = "VIEW_LAYER"; az.attribute_name = "cut_z"; az.name = "CAP_Z"
    gz = nt.nodes.new("ShaderNodeMath"); gz.operation = "GREATER_THAN"; nt.links.new(sp.outputs["Z"], gz.inputs[0]); nt.links.new(az.outputs["Fac"], gz.inputs[1])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; nt.links.new(gt.outputs[0], mm.inputs[0]); nt.links.new(gz.outputs[0], mm.inputs[1])
    ms = next(l.to_node for l in gt.outputs[0].links if l.to_node.type == "MIX_SHADER"); nt.links.new(mm.outputs[0], ms.inputs[0])
# ---- SLICE_LINE: glowing bar along Y in the cut plane
def emit(name, col, st, prop=None, objprop=None):
    mt = D.materials.get(name) or D.materials.new(name); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); n, l = t.nodes.new, t.links.new
    em = n("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = st
    out = n("ShaderNodeOutputMaterial"); sh = em.outputs[0]
    if prop or objprop:
        at = n("ShaderNodeAttribute"); at.attribute_type = "VIEW_LAYER" if prop else "OBJECT"; at.attribute_name = prop or objprop
        tr = n("ShaderNodeBsdfTransparent"); mx = n("ShaderNodeMixShader"); l(at.outputs["Fac"], mx.inputs[0]); l(tr.outputs[0], mx.inputs[1]); l(em.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
    l(sh, out.inputs["Surface"]); mt.surface_render_method = "DITHERED"; return mt
def mkobj(name, me, mat, col="05_FX"):
    o = D.objects.get(name)
    if o: D.objects.remove(o)
    o = D.objects.new(name, me); D.collections[col].objects.link(o); me.materials.clear(); me.materials.append(mat); o.visible_shadow = False
    o.hide_render = True; o.hide_viewport = True; return o
bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(.0008, .36, .0012), verts=r["verts"])
me = D.meshes.new("SLICE_LINE"); bm.to_mesh(me); bm.free(); mkobj("SLICE_LINE", me, emit("M_SLICE", (.75, .9, 1.0), 6.0))
# ---- labels (3D text, Montserrat ExtraBold, yellow), in the YZ plane facing +X
font = D.fonts.load(r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf", check_existing=True)
def label(name, text, size, prop=None, objprop=None):
    cu = D.curves.new(name, "FONT"); cu.body = text; cu.font = font; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = size * .04
    o = mkobj(name, cu, emit("M_" + name, (1.0, .70, .08), 2.2, prop, objprop))
    return o
lb = label("LBL_4CM", "4 CM", .018, prop="a_bracket"); lb.rotation_euler = (math.radians(90), 0, math.radians(90))
LC = D.objects["LAB_C"].location
l4 = label("LBL_44", "44 MM", .045, objprop="a"); l4.location = LC + V((.0, -.06, .085)); l4.rotation_euler = (math.radians(90), 0, math.radians(22)); l4["a"] = 0.0
# ---- FX_CARD: plane 4 cm in front of the camera (clip 3 mm), fills the frame
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.05)
me = D.meshes.new("FX_CARD"); bm.to_mesh(me); bm.free()
fc = mkobj("FX_CARD", me, emit("M_FX_CARD", (1.0, .86, .62), 3.0, prop="a_card"))
fc.parent = D.objects["CAM"]; fc.location = (0, 0, -.02); fc.rotation_euler = (0, 0, 0)
# ---- garden HDRI rotated so its sun sits where the garden SUN lamp is (dir (.55, -.83), az -56.5 deg)
D.worlds["W_VEST"].node_tree.nodes["MAP_GARDEN"].inputs["Rotation"].default_value = (0, 0, math.radians(200.5))
open(r"D:\3d shorts\vest\scripts\s_load.py", "w").write('''# (Re)load s_shots.py as module "vest" in bpy.app.driver_namespace and register its frame handler.
import bpy, types
m = types.ModuleType("vest"); m.__dict__["__builtins__"] = __builtins__
exec(compile(open(r"D:\\\\3d shorts\\\\vest\\\\scripts\\\\s_shots.py", encoding="utf8").read(), "s_shots", "exec"), m.__dict__)
bpy.app.driver_namespace["vest"] = m; m.register()
vest = m
''')
print("EXTRAS OK")
