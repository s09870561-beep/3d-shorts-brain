"""S05 burst: thousands of hair-thin glowing DNA threads shoot out of Eric's whole body (f229, staggered),
arc up and braid into one rope above his head (240-270), then fade into THREAD_RIDE as the knot snaps (275-290).
GN on an empty mesh object BURST reads Object_6 (posed, world space). Scene props drive it:
burst_t0 (start frame), braid (0-1), fade (0-1). exec in Blender: build()."""
import bpy, math

BASE = (-0.05, 0.0, 2.9)     # braid point above the head = ride path control point 1


def jitter(N, L, r):
    """per-thread random p1 offset (v1 arcs were all parallel): x,y in +-0.45 m, z 0.35 +- 0.25"""
    def m(op, a, b):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    cx = m("MULTIPLY", m("SINE", m("MULTIPLY", r, 91.7), 0), 0.45)
    cy = m("MULTIPLY", m("COSINE", m("MULTIPLY", r, 53.3), 0), 0.45)
    cz = m("ADD", m("MULTIPLY", m("SINE", m("MULTIPLY", r, 37.1), 0), 0.25), 0.35)
    cb = N.new("ShaderNodeCombineXYZ")
    for i, s in enumerate((cx, cy, cz)): L.new(s, cb.inputs[i])
    return cb.outputs[0]


def patch_jitter():
    """apply jitter to the live tree: link it into the ADD whose 2nd input is the constant (0,0,0.35)"""
    t = bpy.data.node_groups["DNA_Burst_GN"]
    add = next((n for n in t.nodes if n.bl_idname == "ShaderNodeVectorMath" and n.operation == "ADD"
                and not n.inputs[1].is_linked and abs(n.inputs[1].default_value[2] - 0.35) < 1e-4), None)
    if add is None: return "already"
    r = next(n for n in t.nodes if n.bl_idname == "GeometryNodeInputNamedAttribute" and n.inputs["Name"].default_value == "r")
    t.links.new(jitter(t.nodes, t.links, r.outputs["Attribute"]), add.inputs[1])
    return "patched"


def build(count_density=420.0, seed=11):
    t = bpy.data.node_groups.get("DNA_Burst_GN")
    if t: bpy.data.node_groups.remove(t)
    t = bpy.data.node_groups.new("DNA_Burst_GN", "GeometryNodeTree"); t.is_modifier = True
    t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    for nm, dv in (("Grow", 0.0), ("Braid", 0.0), ("Fade", 0.0), ("Density", count_density), ("Radius", 0.0022)):
        s = t.interface.new_socket(nm, in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = dv
    s = t.interface.new_socket("Material", in_out="INPUT", socket_type="NodeSocketMaterial")
    N, L = t.nodes, t.links
    def node(tp, **kw):
        n = N.new(tp)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def math_(op, a=None, b=None, c=None):
        n = node("ShaderNodeMath", operation=op)
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    def vmath(op, a=None, b=None, scale=None):
        n = node("ShaderNodeVectorMath", operation=op)
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, tuple): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        if scale is not None:
            if isinstance(scale, (int, float)): n.inputs["Scale"].default_value = scale
            else: L.new(scale, n.inputs["Scale"])
        return n.outputs["Vector"] if op != "LENGTH" else n.outputs["Value"]
    gi = node("NodeGroupInput"); go = node("NodeGroupOutput")
    oi = node("GeometryNodeObjectInfo"); oi.transform_space = "RELATIVE"
    oi.inputs["Object"].default_value = bpy.data.objects["Object_6"]
    dist = node("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
    L.new(oi.outputs["Geometry"], dist.inputs["Mesh"]); L.new(gi.outputs["Density"], dist.inputs["Density"])
    dist.inputs["Seed"].default_value = seed
    # per-point random r
    rnd = node("FunctionNodeRandomValue"); rnd.data_type = "FLOAT"
    # store p0, n, r on the points, then instance a 24-point line per point
    store = []
    geo = dist.outputs["Points"]
    for nm, typ, sock in (("p0", "FLOAT_VECTOR", node("GeometryNodeInputPosition").outputs[0]),
                          ("nrm", "FLOAT_VECTOR", dist.outputs["Normal"]),
                          ("r", "FLOAT", next(o for o in rnd.outputs if o.enabled and o.type == "VALUE"))):
        sn = node("GeometryNodeStoreNamedAttribute"); sn.data_type = typ; sn.domain = "POINT"
        sn.inputs["Name"].default_value = nm
        L.new(geo, sn.inputs["Geometry"]); L.new(sock, sn.inputs["Value"]); geo = sn.outputs[0]
    line = node("GeometryNodeCurvePrimitiveLine")
    rs = node("GeometryNodeResampleCurve"); rs.inputs["Count"].default_value = 24
    L.new(line.outputs[0], rs.inputs["Curve"])
    inst = node("GeometryNodeInstanceOnPoints"); L.new(geo, inst.inputs["Points"]); L.new(rs.outputs[0], inst.inputs["Instance"])
    real = node("GeometryNodeRealizeInstances"); L.new(inst.outputs[0], real.inputs[0])
    def named(nm, typ):
        a = node("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = nm
        return a.outputs["Attribute"]
    p0 = named("p0", "FLOAT_VECTOR"); nrm = named("nrm", "FLOAT_VECTOR"); r = named("r", "FLOAT")
    t_ = node("GeometryNodeSplineParameter").outputs["Factor"]
    # control point p1 = p0 + n*0.45 + up*0.5 ; p2 = braid point + spiral offset shrinking with Braid
    # shoot outward first (normal, 0.7-1.5 m by r), then curve up into the braid
    outd = math_("MULTIPLY_ADD", r, 0.8, 0.7)
    p1 = vmath("ADD", vmath("ADD", p0, vmath("SCALE", nrm, scale=outd)), jitter(N, L, r))
    ang = math_("MULTIPLY", r, 6.2832 * 7.0)
    rad = math_("MULTIPLY_ADD", math_("SUBTRACT", 1.0, gi.outputs["Braid"]), 0.55, 0.025)
    cx = math_("MULTIPLY", math_("COSINE", ang), rad); cy = math_("MULTIPLY", math_("SINE", ang), rad)
    hz = math_("MULTIPLY", r, math_("MULTIPLY_ADD", gi.outputs["Braid"], 0.6, 0.0))   # braid stacks up a short rope
    off = node("ShaderNodeCombineXYZ"); L.new(cx, off.inputs[0]); L.new(cy, off.inputs[1]); L.new(hz, off.inputs[2])
    p2 = vmath("ADD", off.outputs[0], BASE)
    # quadratic Bezier
    omt = math_("SUBTRACT", 1.0, t_)
    w0 = math_("MULTIPLY", omt, omt); w1 = math_("MULTIPLY", math_("MULTIPLY", omt, t_), 2.0); w2 = math_("MULTIPLY", t_, t_)
    pos = vmath("ADD", vmath("ADD", vmath("SCALE", p0, scale=w0), vmath("SCALE", p1, scale=w1)), vmath("SCALE", p2, scale=w2))
    setp = node("GeometryNodeSetPosition"); L.new(real.outputs[0], setp.inputs["Geometry"]); L.new(pos, setp.inputs["Position"])
    # growth: each thread trims to clamp(Grow*1.6 - r*0.6)
    trim = node("GeometryNodeTrimCurve"); trim.mode = "FACTOR"
    L.new(setp.outputs[0], trim.inputs["Curve"])
    g = math_("SUBTRACT", math_("MULTIPLY", gi.outputs["Grow"], 1.6), math_("MULTIPLY", r, 0.6))
    gcl = node("ShaderNodeClamp"); L.new(g, gcl.inputs["Value"])
    endsock = [i for i in trim.inputs if i.name == "End" and i.enabled][0]
    L.new(gcl.outputs[0], endsock)
    # tube: radius * (1 - Fade) ; empty when faded
    prof = node("GeometryNodeCurvePrimitiveCircle"); prof.inputs["Resolution"].default_value = 4
    rr = math_("MULTIPLY", gi.outputs["Radius"], math_("SUBTRACT", 1.0, gi.outputs["Fade"]))
    L.new(rr, prof.inputs["Radius"])
    c2m = node("GeometryNodeCurveToMesh"); L.new(trim.outputs[0], c2m.inputs["Curve"]); L.new(prof.outputs[0], c2m.inputs["Profile Curve"])
    sm = node("GeometryNodeSetMaterial"); L.new(c2m.outputs[0], sm.inputs["Geometry"]); L.new(gi.outputs["Material"], sm.inputs["Material"])
    sh = node("GeometryNodeSetShadeSmooth"); L.new(sm.outputs[0], sh.inputs["Geometry"])
    L.new(sh.outputs[0], go.inputs[0])
    ob = bpy.data.objects.get("BURST")
    if ob is None:
        me = bpy.data.meshes.new("BURST"); ob = bpy.data.objects.new("BURST", me)
        bpy.data.collections["04_DNA_Thread"].objects.link(ob)
    md = ob.modifiers.get("Burst") or ob.modifiers.new("Burst", "NODES"); md.node_group = t
    ids = {it.name: it.identifier for it in t.interface.items_tree if it.item_type == "SOCKET" and it.in_out == "INPUT"}
    getattr(md.properties.inputs, ids["Material"]).value = hair_material()
    getattr(md.properties.inputs, ids["Density"]).value = count_density
    return ob, ids


def hair_material():
    """thin glowing hair: pale blue core, modest emission so thousands of strands stay readable, not a white wall"""
    m = bpy.data.materials.get("DNA_Hair") or bpy.data.materials.new("DNA_Hair")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.25, 0.55, 0.85, 1); b.inputs["Roughness"].default_value = 0.4
    b.inputs["Emission Color"].default_value = (0.45, 0.78, 1.0, 1); b.inputs["Emission Strength"].default_value = 2.2
    return m
