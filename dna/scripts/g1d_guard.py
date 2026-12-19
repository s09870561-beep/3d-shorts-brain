"""DNA_Helix_GN: output nothing when the trimmed curve is shorter than 3 mm.
(Trim End = 0 otherwise leaves a degenerate, frame-less stub that renders as a big white bar.) Idempotent."""
import bpy


def add_guard(tree_name="DNA_Helix_GN"):
    t = bpy.data.node_groups[tree_name]; N, L = t.nodes, t.links
    if "EmptyGuard" in N:
        return "already"
    go = next(n for n in N if n.bl_idname == "NodeGroupOutput")
    src = go.inputs[0].links[0].from_socket
    clen = next(n for n in N if n.bl_idname == "GeometryNodeCurveLength" and n.inputs[0].links
                and n.inputs[0].links[0].from_node.bl_idname == "GeometryNodeTrimCurve")
    cmp = N.new("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "LESS_THAN"; cmp.name = "EmptyGuardCmp"
    L.new(clen.outputs[0], cmp.inputs[0]); cmp.inputs[1].default_value = 0.003
    sw = N.new("GeometryNodeSwitch"); sw.input_type = "GEOMETRY"; sw.name = "EmptyGuard"
    L.new(cmp.outputs[0], sw.inputs["Switch"]); L.new(src, sw.inputs["False"])
    L.new(sw.outputs[0], go.inputs[0])
    return "added"
