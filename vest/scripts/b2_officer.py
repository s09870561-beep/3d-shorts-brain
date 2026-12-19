# Officer lookdev + shared deformers.
#  - Fabric materials: metallic off, navy tint (vest/shirt/pants were near-black), roughness 0.55-0.92.
#  - NG_CUT: shader-level cutaway (transparent where world x > scene["cut_x"]), inserted into every officer material.
#  - GN "DENT": Gaussian push along +Y around DENT_CTRL (loc = impact, scale = (amp, sigma, depth falloff)),
#    added after the Armature modifier on the vest and shirt (and later on section caps / weave layers).
import bpy, math
from mathutils import Vector as V
D = bpy.data; S = bpy.context.scene
OFF = [o for o in D.collections["Police officer character rigged"].all_objects if o.type == "MESH"]
if "cut_x" not in S: S["cut_x"] = 99.0

def tint(mn, navy, gain, mix=.6, metal_off=True):
    m = D.materials[mn]; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if nt.nodes.get("TINT_HSV"): return
    lk = b.inputs["Base Color"].links[0]; src = lk.from_socket
    hs = N("ShaderNodeHueSaturation"); hs.name = "TINT_HSV"; hs.inputs["Value"].default_value = gain; L(src, hs.inputs["Color"])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "COLOR"; mx.inputs[0].default_value = mix
    cs = [s for s in mx.inputs if s.type == "RGBA"]; L(hs.outputs[0], cs[0]); cs[1].default_value = (*navy, 1)
    L(next(o for o in mx.outputs if o.type == "RGBA"), b.inputs["Base Color"])
    if metal_off:
        for l in list(b.inputs["Metallic"].links): nt.links.remove(l)
        b.inputs["Metallic"].default_value = 0
    if b.inputs["Roughness"].links:
        r = b.inputs["Roughness"].links[0].from_socket; mr = N("ShaderNodeMapRange"); mr.inputs[3].default_value = .55; mr.inputs[4].default_value = .92
        L(r, mr.inputs[0]); L(mr.outputs[0], b.inputs["Roughness"])
tint("Vest", (.10, .16, .32), 2.2, .55)
tint("Shirt", (.12, .20, .40), 2.0, .6)
tint("Pant", (.08, .11, .20), 1.8, .5)
for mn in ("Head", "Boots", "Gloves", "Cap Hat", "Walkie"):
    m = D.materials.get(mn)
    if m:
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        if mn in ("Head", "Cap Hat", "Gloves"):
            for l in list(b.inputs["Metallic"].links): m.node_tree.links.remove(l)
            b.inputs["Metallic"].default_value = 0

# ---------- NG_CUT (shader group): Shader in -> Shader out, transparent beyond the cut plane
g = D.node_groups.get("NG_CUT")
if g is None:
    g = D.node_groups.new("NG_CUT", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    N, L = g.nodes.new, g.links.new
    gi = N("NodeGroupInput"); go = N("NodeGroupOutput")
    geo = N("ShaderNodeNewGeometry"); sp = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sp.inputs[0])
    at = N("ShaderNodeAttribute"); at.attribute_type = "VIEW_LAYER"; at.attribute_name = "cut_x"
    gt = N("ShaderNodeMath"); gt.operation = "GREATER_THAN"; L(sp.outputs["X"], gt.inputs[0]); L(at.outputs["Fac"], gt.inputs[1])
    tr = N("ShaderNodeBsdfTransparent"); ms = N("ShaderNodeMixShader")
    L(gt.outputs[0], ms.inputs[0]); L(gi.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2]); L(ms.outputs[0], go.inputs[0])
def add_cut(m):
    nt = m.node_tree
    if any(n.type == "GROUP" and n.node_tree == g for n in nt.nodes): return
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    lk = out.inputs["Surface"].links
    if not lk: return
    src = lk[0].from_socket; gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = g
    nt.links.new(src, gn.inputs[0]); nt.links.new(gn.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = "DITHERED"
    except Exception: pass
mats = {s.material for o in OFF for s in o.material_slots if s.material}
for m in mats: add_cut(m)

# ---------- DENT geometry nodes
ctrl = D.objects.get("DENT_CTRL")
if ctrl is None:
    ctrl = D.objects.new("DENT_CTRL", None); D.collections["05_FX"].objects.link(ctrl); ctrl.empty_display_size = .03
ctrl.location = (.07, -.128, 1.27); ctrl.scale = (0.0001, .03, .08)
dg = D.node_groups.get("DENT")
if dg is None:
    dg = D.node_groups.new("DENT", "GeometryNodeTree")
    dg.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    dg.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    s = dg.interface.new_socket("Stiffness", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 1.0
    N, L = dg.nodes.new, dg.links.new
    gi = N("NodeGroupInput"); go = N("NodeGroupOutput")
    oi = N("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = ctrl; oi.transform_space = "RELATIVE"
    pos = N("GeometryNodeInputPosition")
    sub = N("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; L(pos.outputs[0], sub.inputs[0]); L(oi.outputs["Location"], sub.inputs[1])
    sp = N("ShaderNodeSeparateXYZ"); L(sub.outputs[0], sp.inputs[0])
    ssc = N("ShaderNodeSeparateXYZ"); L(oi.outputs["Scale"], ssc.inputs[0])
    def m2(op, a, b):
        n = N("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    r2 = m2("ADD", m2("MULTIPLY", sp.outputs["X"], sp.outputs["X"]), m2("MULTIPLY", sp.outputs["Z"], sp.outputs["Z"]))
    sig2 = m2("MULTIPLY", m2("MULTIPLY", ssc.outputs["Y"], ssc.outputs["Y"]), 2.0)
    gau = m2("EXPONENT", m2("MULTIPLY", m2("DIVIDE", r2, sig2), -1.0), 0)
    depth = m2("MAXIMUM", sp.outputs["Y"], 0.0)
    att = m2("EXPONENT", m2("MULTIPLY", m2("DIVIDE", depth, ssc.outputs["Z"]), -1.0), 0)
    att = m2("POWER", att, gi.outputs["Stiffness"])
    amp = m2("MULTIPLY", m2("MULTIPLY", ssc.outputs["X"], gau), att)
    off = N("ShaderNodeCombineXYZ"); L(amp, off.inputs["Y"])
    setp = N("GeometryNodeSetPosition"); L(gi.outputs["Geometry"], setp.inputs["Geometry"]); L(off.outputs[0], setp.inputs["Offset"])
    L(setp.outputs[0], go.inputs[0])
def add_dent(o, stiff=1.0):
    md = o.modifiers.get("DENT") or o.modifiers.new("DENT", "NODES"); md.node_group = dg
    for it in dg.interface.items_tree:
        if it.item_type == "SOCKET" and it.in_out == "INPUT" and it.name == "Stiffness":
            setattr(getattr(md.properties.inputs, it.identifier), "value", stiff)
for n in ("Group63731", "Navy_Shirt_Low002", "zip_bag_small019", "zip_bag_small014", "zip_bag_small013"):
    if n in D.objects: add_dent(D.objects[n])
print("OFFICER OK", len(mats), "mats cut-enabled")
