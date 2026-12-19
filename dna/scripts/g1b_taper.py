"""Add a 'Taper Start' input to DNA_Helix_GN in place (keeps socket ids + keyframes).
From factor Taper Start to the end of the (trimmed) thread, strand thickness and helix radius shrink to 12 %,
so a running-out thread ends in a fine point. Taper Start = 1.0 means no taper. Idempotent."""
import bpy


def add_taper(tree_name="DNA_Helix_GN"):
    t = bpy.data.node_groups[tree_name]
    if any(getattr(i, "name", "") == "Taper Start" for i in t.interface.items_tree):
        return "already"
    s = t.interface.new_socket("Taper Start", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0; s.min_value = 0.0; s.max_value = 1.0
    N, L = t.nodes, t.links
    gi = next(n for n in N if n.bl_idname == "NodeGroupInput")
    sp = next(n for n in N if n.bl_idname == "GeometryNodeSplineParameter")
    mr = N.new("ShaderNodeMapRange"); mr.location = (-900, -1500); mr.clamp = True
    L.new(sp.outputs["Factor"], mr.inputs["Value"])
    L.new(gi.outputs["Taper Start"], mr.inputs["From Min"])
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.12
    # smooth the taper (ease) : x^0.6
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 0.6; pw.location = (-700, -1500)
    L.new(mr.outputs["Result"], pw.inputs[0])
    # 1) helix radius: every 'Helix Radius' SCALE node gets multiplied by taper
    for n in list(N):
        if n.bl_idname == "ShaderNodeVectorMath" and n.operation == "SCALE":
            lk = n.inputs["Scale"].links
            if lk and lk[0].from_socket == gi.outputs["Helix Radius"]:
                m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.location = (n.location.x - 150, n.location.y - 120)
                L.new(gi.outputs["Helix Radius"], m.inputs[0]); L.new(pw.outputs[0], m.inputs[1])
                L.new(m.outputs[0], n.inputs["Scale"])
    # 2) strand thickness: Curve to Mesh 'Scale' field
    for n in N:
        if n.bl_idname == "GeometryNodeCurveToMesh" and "Scale" in n.inputs:
            L.new(pw.outputs[0], n.inputs["Scale"])
    return "added"
