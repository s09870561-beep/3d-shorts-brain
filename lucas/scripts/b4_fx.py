# LUCAS FX kit (re-runnable). Point-cloud objects whose points are written per frame by s_shots (positions + "scale"
# + "alpha" attributes); a shared GN group instances an icosphere on every point. Materials read "alpha"/"heat"
# from the instancer, so one object can hold puffs that fade independently.
import bpy, math
D = bpy.data
col = D.collections["05_FX"]

def gn_group():
    g = D.node_groups.get("GN_FXPOINTS")
    if g: return g
    g = D.node_groups.new("GN_FXPOINTS", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Subdiv", in_out="INPUT", socket_type="NodeSocketInt")
    g.interface.new_socket("Material", in_out="INPUT", socket_type="NodeSocketMaterial")
    N, L = g.nodes.new, g.links.new
    gi = N("NodeGroupInput"); go = N("NodeGroupOutput")
    mp = N("GeometryNodeMeshToPoints"); L(gi.outputs[0], mp.inputs["Mesh"])
    ico = N("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1; L(gi.outputs["Subdiv"], ico.inputs["Subdivisions"])
    sm = N("GeometryNodeSetShadeSmooth"); L(ico.outputs[0], sm.inputs[0])
    ip = N("GeometryNodeInstanceOnPoints"); L(mp.outputs[0], ip.inputs["Points"]); L(sm.outputs[0], ip.inputs["Instance"])
    sc = N("GeometryNodeInputNamedAttribute"); sc.data_type = "FLOAT"; sc.inputs["Name"].default_value = "scale"; L(sc.outputs[0], ip.inputs["Scale"])
    rt = N("GeometryNodeInputNamedAttribute"); rt.data_type = "FLOAT_VECTOR"; rt.inputs["Name"].default_value = "rot"; L(rt.outputs[0], ip.inputs["Rotation"])
    stm = N("GeometryNodeSetMaterial"); L(ip.outputs[0], stm.inputs[0]); L(gi.outputs["Material"], stm.inputs["Material"])
    L(stm.outputs[0], go.inputs[0])
    return g

def puff_mat(name, color, opaque=False, emit=None, rough=1.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial"); b = N("ShaderNodeBsdfPrincipled"); L(b.outputs[0], out.inputs[0])
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    at = N("ShaderNodeAttribute"); at.attribute_type = "INSTANCER"; at.attribute_name = "alpha"
    if not opaque:
        # soft edge: facing ratio so spheres read as puffs, not balls
        lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .55
        inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L(lw.outputs["Facing"], inv.inputs[1])
        pw = N("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; L(inv.outputs[0], pw.inputs[0])
        mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(pw.outputs[0], mu.inputs[0]); L(at.outputs["Fac"], mu.inputs[1])
        nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3; nz.inputs["Detail"].default_value = 4
        tc = N("ShaderNodeTexCoord"); L(tc.outputs["Object"], nz.inputs["Vector"])
        mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; L(nz.outputs[0], mr.inputs[0])
        mu2 = N("ShaderNodeMath"); mu2.operation = "MULTIPLY"; L(mu.outputs[0], mu2.inputs[0]); L(mr.outputs[0], mu2.inputs[1])
        L(mu2.outputs[0], b.inputs["Alpha"])
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
        b.inputs["Specular IOR Level"].default_value = 0
    if emit:
        ht = N("ShaderNodeAttribute"); ht.attribute_type = "INSTANCER"; ht.attribute_name = "heat"
        b.inputs["Emission Color"].default_value = (*emit, 1); L(ht.outputs["Fac"], b.inputs["Emission Strength"])
    return m

def fx_obj(name, mat, subdiv=2):
    o = D.objects.get(name)
    if o is None:
        me = D.meshes.new(name); o = D.objects.new(name, me); col.objects.link(o)
    me = o.data
    for a in ("scale", "alpha", "heat"):
        if a not in me.attributes: me.attributes.new(a, "FLOAT", "POINT")
    if "rot" not in me.attributes: me.attributes.new("rot", "FLOAT_VECTOR", "POINT")
    md = o.modifiers.get("FX") or o.modifiers.new("FX", "NODES"); md.node_group = gn_group()
    ids = {i.name: i.identifier for i in md.node_group.interface.items_tree if getattr(i, "in_out", "") == "INPUT"}
    getattr(md.properties.inputs, ids["Subdiv"]).value = subdiv; getattr(md.properties.inputs, ids["Material"]).value = mat
    return o

fx_obj("FX_SMOKE", puff_mat("M_FuseSmoke", (.62, .62, .60)), 2)
fx_obj("FX_DUST", puff_mat("M_AshDust", (.20, .19, .18)), 2)
fx_obj("FX_DEBRIS", puff_mat("M_Debris", (.09, .085, .08), opaque=True, rough=.9), 1)
fx_obj("FX_FRAG", puff_mat("M_Frag", (.35, .30, .26), opaque=True, emit=(1.0, .45, .12), rough=.4), 1)
fx_obj("FX_FIRE", puff_mat("M_BlastFire", (.9, .6, .3), emit=(1.0, .55, .18)), 2)
l = D.objects.get("FX_FLASH")
if l is None:
    ld = D.lights.new("FX_FLASH", "POINT"); ld.color = (1, .72, .42); ld.shadow_soft_size = .15
    l = D.objects.new("FX_FLASH", ld); col.objects.link(l)
l.data.energy = 0
print("fx ok")
