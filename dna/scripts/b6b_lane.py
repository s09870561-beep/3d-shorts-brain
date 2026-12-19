"""RBC_Flow_GN: also delete cells inside a lane along the vessel axis (the S06 camera path), x < -1.6 only,
so no cell ever fills the lens. Sockets: Lane YZ (vector, uses y,z), Lane Radius. Idempotent, in place."""
import bpy


def add_lane(tree="RBC_Flow_GN"):
    t = bpy.data.node_groups[tree]; N, L = t.nodes, t.links
    if any(getattr(i, "name", "") == "Lane Radius" for i in t.interface.items_tree):
        return "already"
    t.interface.new_socket("Lane YZ", in_out="INPUT", socket_type="NodeSocketVector")
    s = t.interface.new_socket("Lane Radius", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 0.0
    gi = next(n for n in N if n.bl_idname == "NodeGroupInput")
    dl = next(n for n in N if n.bl_idname == "GeometryNodeDeleteGeometry")
    old = dl.inputs["Selection"].links[0].from_socket
    pos = N.new("GeometryNodeInputPosition")
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sp.inputs[0])
    sl = N.new("ShaderNodeSeparateXYZ"); L.new(gi.outputs["Lane YZ"], sl.inputs[0])
    dy = N.new("ShaderNodeMath"); dy.operation = "SUBTRACT"; L.new(sp.outputs["Y"], dy.inputs[0]); L.new(sl.outputs["Y"], dy.inputs[1])
    dz = N.new("ShaderNodeMath"); dz.operation = "SUBTRACT"; L.new(sp.outputs["Z"], dz.inputs[0]); L.new(sl.outputs["Z"], dz.inputs[1])
    cb = N.new("ShaderNodeCombineXYZ"); L.new(dy.outputs[0], cb.inputs[1]); L.new(dz.outputs[0], cb.inputs[2])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(cb.outputs[0], ln.inputs[0])
    c1 = N.new("FunctionNodeCompare"); c1.data_type = "FLOAT"; c1.operation = "LESS_THAN"
    L.new(ln.outputs["Value"], c1.inputs[0]); L.new(gi.outputs["Lane Radius"], c1.inputs[1])
    c2 = N.new("FunctionNodeCompare"); c2.data_type = "FLOAT"; c2.operation = "LESS_THAN"
    L.new(sp.outputs["X"], c2.inputs[0]); c2.inputs[1].default_value = -1.6
    a = N.new("FunctionNodeBooleanMath"); a.operation = "AND"; L.new(c1.outputs[0], a.inputs[0]); L.new(c2.outputs[0], a.inputs[1])
    o = N.new("FunctionNodeBooleanMath"); o.operation = "OR"; L.new(old, o.inputs[0]); L.new(a.outputs[0], o.inputs[1])
    L.new(o.outputs[0], dl.inputs["Selection"])
    return "added"
