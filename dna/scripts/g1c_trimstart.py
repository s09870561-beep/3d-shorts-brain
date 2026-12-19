"""Add a 'Trim Start' input (factor) to DNA_Helix_GN in place, keeping the helix phase locked to the
untrimmed curve (no crawling twist when the start moves). Lets a 9 km ride rope keep only a short window
of geometry. Default 0 = no change. Idempotent."""
import bpy


def add_trim_start(tree_name="DNA_Helix_GN"):
    t = bpy.data.node_groups[tree_name]
    if any(getattr(i, "name", "") == "Trim Start" for i in t.interface.items_tree):
        return "already"
    s = t.interface.new_socket("Trim Start", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0; s.min_value = 0.0; s.max_value = 1.0
    N, L = t.nodes, t.links
    gi = next(n for n in N if n.bl_idname == "NodeGroupInput")
    trim = next(n for n in N if n.bl_idname == "GeometryNodeTrimCurve")
    start_sock = [i for i in trim.inputs if i.name == "Start" and i.enabled][0]
    L.new(gi.outputs["Trim Start"], start_sock)
    # phase offset = TrimStart * full length, added to Spline Parameter Length before the turns multiply
    full = N.new("GeometryNodeCurveLength"); full.location = (-1600, -1700)
    L.new(gi.outputs["Geometry"], full.inputs[0])
    off = N.new("ShaderNodeMath"); off.operation = "MULTIPLY"; off.location = (-1400, -1700)
    L.new(gi.outputs["Trim Start"], off.inputs[0]); L.new(full.outputs[0], off.inputs[1])
    sp = next(n for n in N if n.bl_idname == "GeometryNodeSplineParameter")
    th = next(n for n in N if n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY"
              and n.inputs[0].links and n.inputs[0].links[0].from_socket == sp.outputs["Length"])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; add.location = (-1100, -1700)
    L.new(sp.outputs["Length"], add.inputs[0]); L.new(off.outputs[0], add.inputs[1])
    L.new(add.outputs[0], th.inputs[0])
    return "added"
