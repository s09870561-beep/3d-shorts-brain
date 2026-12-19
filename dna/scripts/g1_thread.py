"""DNA thread: Geometry Nodes double helix along any curve object.
exec in Blender: ns={}; exec(open(r"D:\\3d shorts\\dna\\scripts\\g1_thread.py").read(), ns); ns["make_thread"](curve_obj)
Inputs (modifier): Helix Radius, Strand Radius, Turns per Metre, Trim End (0-1 growth), Rung Spacing, Resolution per Metre.
Two glowing strands (Position + (N cos t + B sin t) R, t = 2 pi L turns) + base-pair rungs between them."""
import bpy, math

GN_NAME = "DNA_Helix_GN"


def _sock(tree, name, typ, default=None, mn=None, mx=None):
    s = tree.interface.new_socket(name, in_out="INPUT", socket_type=typ)
    if default is not None:
        s.default_value = default
    if mn is not None:
        s.min_value = mn
    if mx is not None:
        s.max_value = mx
    return s


def build_tree():
    t = bpy.data.node_groups.get(GN_NAME)
    if t:
        bpy.data.node_groups.remove(t)
    t = bpy.data.node_groups.new(GN_NAME, "GeometryNodeTree")
    t.is_modifier = True
    t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    _sock(t, "Helix Radius", "NodeSocketFloat", 0.012, 0.0)
    _sock(t, "Strand Radius", "NodeSocketFloat", 0.0025, 0.0)
    _sock(t, "Turns per Metre", "NodeSocketFloat", 14.0, 0.0)
    _sock(t, "Trim End", "NodeSocketFloat", 1.0, 0.0, 1.0)
    _sock(t, "Rung Spacing", "NodeSocketFloat", 0.007, 0.0005)
    _sock(t, "Resolution per Metre", "NodeSocketFloat", 400.0, 1.0)
    _sock(t, "Strand Material", "NodeSocketMaterial")
    _sock(t, "Rung Material", "NodeSocketMaterial")
    N, L = t.nodes, t.links
    def node(tp, x, y, **kw):
        n = N.new(tp); n.location = (x, y)
        for k, v in kw.items():
            setattr(n, k, v)
        return n
    gi = node("NodeGroupInput", -1800, 0)
    go = node("NodeGroupOutput", 1600, 0)
    o = lambda name: gi.outputs[name]

    trim = node("GeometryNodeTrimCurve", -1600, 200)
    trim.mode = "FACTOR"
    L.new(o("Geometry"), trim.inputs["Curve"])
    L.new(o("Trim End"), trim.inputs[3])  # End (factor) socket
    # curve length -> resample count
    clen = node("GeometryNodeCurveLength", -1600, -100)
    L.new(trim.outputs[0], clen.inputs[0])
    cnt = node("ShaderNodeMath", -1400, -100, operation="MULTIPLY")
    L.new(clen.outputs[0], cnt.inputs[0]); L.new(o("Resolution per Metre"), cnt.inputs[1])
    cntmax = node("ShaderNodeMath", -1250, -100, operation="MAXIMUM")
    L.new(cnt.outputs[0], cntmax.inputs[0]); cntmax.inputs[1].default_value = 4
    res = node("GeometryNodeResampleCurve", -1250, 200)
    L.new(trim.outputs[0], res.inputs["Curve"])
    L.new(cntmax.outputs[0], res.inputs["Count"])

    # frame vectors
    sp = node("GeometryNodeSplineParameter", -1100, -300)
    nrm = node("GeometryNodeInputNormal", -1100, -450)
    tan = node("GeometryNodeInputTangent", -1100, -550)
    binm = node("ShaderNodeVectorMath", -900, -500, operation="CROSS_PRODUCT")
    L.new(tan.outputs[0], binm.inputs[0]); L.new(nrm.outputs[0], binm.inputs[1])
    # theta = Length * turns * 2pi
    th = node("ShaderNodeMath", -900, -250, operation="MULTIPLY")
    L.new(sp.outputs["Length"], th.inputs[0]); L.new(o("Turns per Metre"), th.inputs[1])
    th2 = node("ShaderNodeMath", -750, -250, operation="MULTIPLY")
    L.new(th.outputs[0], th2.inputs[0]); th2.inputs[1].default_value = 2 * math.pi

    def offset(phase, x, y):
        a = node("ShaderNodeMath", x, y, operation="ADD")
        L.new(th2.outputs[0], a.inputs[0]); a.inputs[1].default_value = phase
        c = node("ShaderNodeMath", x + 150, y + 60, operation="COSINE"); L.new(a.outputs[0], c.inputs[0])
        s = node("ShaderNodeMath", x + 150, y - 60, operation="SINE"); L.new(a.outputs[0], s.inputs[0])
        vn = node("ShaderNodeVectorMath", x + 300, y + 60, operation="SCALE")
        L.new(nrm.outputs[0], vn.inputs[0]); L.new(c.outputs[0], vn.inputs["Scale"])
        vb = node("ShaderNodeVectorMath", x + 300, y - 60, operation="SCALE")
        L.new(binm.outputs[0], vb.inputs[0]); L.new(s.outputs[0], vb.inputs["Scale"])
        ad = node("ShaderNodeVectorMath", x + 450, y, operation="ADD")
        L.new(vn.outputs[0], ad.inputs[0]); L.new(vb.outputs[0], ad.inputs[1])
        r = node("ShaderNodeVectorMath", x + 600, y, operation="SCALE")
        L.new(ad.outputs[0], r.inputs[0]); L.new(o("Helix Radius"), r.inputs["Scale"])
        return r, ad

    prof = node("GeometryNodeCurvePrimitiveCircle", 200, 450)
    prof.inputs["Resolution"].default_value = 8
    L.new(o("Strand Radius"), prof.inputs["Radius"])
    join = node("GeometryNodeJoinGeometry", 1100, 0)
    dirs = []
    for k, ph in enumerate((0.0, math.pi * 0.78)):  # minor/major groove offset like real B-DNA
        off, unit = offset(ph, -700, 200 - 260 * k)
        dirs.append(off)
        setp = node("GeometryNodeSetPosition", 0, 200 - 260 * k)
        L.new(res.outputs[0], setp.inputs["Geometry"]); L.new(off.outputs[0], setp.inputs["Offset"])
        c2m = node("GeometryNodeCurveToMesh", 400, 200 - 260 * k)
        L.new(setp.outputs[0], c2m.inputs["Curve"]); L.new(prof.outputs[0], c2m.inputs["Profile Curve"])
        c2m.inputs["Fill Caps"].default_value = True
        sm = node("GeometryNodeSetMaterial", 650, 200 - 260 * k)
        L.new(c2m.outputs[0], sm.inputs["Geometry"]); L.new(o("Strand Material"), sm.inputs["Material"])
        sh = node("GeometryNodeSetShadeSmooth", 850, 200 - 260 * k)
        L.new(sm.outputs[0], sh.inputs["Geometry"]); L.new(sh.outputs[0], join.inputs[0])

    # rungs: points every Rung Spacing along trimmed curve, positioned at midpoint of the two strands
    c2p = node("GeometryNodeCurveToPoints", -400, -800)
    c2p.mode = "LENGTH"
    L.new(trim.outputs[0], c2p.inputs["Curve"]); L.new(o("Rung Spacing"), c2p.inputs["Length"])
    # vector strand A - strand B evaluated on the points (fields re-evaluate on point domain: normal/tangent come from c2p outputs)
    # rebuild frame from Curve to Points outputs
    rot2vec = node("ShaderNodeVectorMath", 0, -900, operation="SUBTRACT")
    L.new(dirs[0].outputs[0], rot2vec.inputs[0]); L.new(dirs[1].outputs[0], rot2vec.inputs[1])
    mid = node("ShaderNodeVectorMath", 0, -1050, operation="ADD")
    L.new(dirs[0].outputs[0], mid.inputs[0]); L.new(dirs[1].outputs[0], mid.inputs[1])
    midh = node("ShaderNodeVectorMath", 150, -1050, operation="SCALE")
    L.new(mid.outputs[0], midh.inputs[0]); midh.inputs["Scale"].default_value = 0.5
    # capture fields on the resampled curve, then sample onto rung points by nearest? simpler: compute on res curve and convert to points
    cap = node("GeometryNodeCaptureAttribute", -200, -650)
    L.new(res.outputs[0], cap.inputs[0])
    try:
        cap.capture_items.new("VECTOR", "D"); cap.capture_items.new("VECTOR", "M")
    except Exception:
        pass
    L.new(rot2vec.outputs[0], cap.inputs["D"]); L.new(midh.outputs[0], cap.inputs["M"])
    # rung points = resampled curve points thinned by spacing: use Curve to Points (LENGTH) on the captured curve
    L.remove(c2p.inputs["Curve"].links[0])
    L.new(cap.outputs["Geometry"], c2p.inputs["Curve"])
    setp2 = node("GeometryNodeSetPosition", 350, -700)
    L.new(c2p.outputs["Points"], setp2.inputs["Geometry"]); L.new(cap.outputs["M"], setp2.inputs["Offset"])
    align = node("FunctionNodeAlignRotationToVector", 350, -900)
    align.axis = "Z"
    L.new(cap.outputs["D"], align.inputs["Vector"])
    vlen = node("ShaderNodeVectorMath", 350, -1100, operation="LENGTH")
    L.new(cap.outputs["D"], vlen.inputs[0])
    cyl = node("GeometryNodeMeshCylinder", 350, -1300)
    cyl.inputs["Vertices"].default_value = 6
    cyl.inputs["Depth"].default_value = 1.0
    rr = node("ShaderNodeMath", 150, -1300, operation="MULTIPLY")
    L.new(o("Strand Radius"), rr.inputs[0]); rr.inputs[1].default_value = 0.45
    L.new(rr.outputs[0], cyl.inputs["Radius"])
    sxyz = node("ShaderNodeCombineXYZ", 550, -1100)
    sxyz.inputs[0].default_value = 1; sxyz.inputs[1].default_value = 1
    L.new(vlen.outputs["Value"], sxyz.inputs[2])
    inst = node("GeometryNodeInstanceOnPoints", 750, -800)
    L.new(setp2.outputs[0], inst.inputs["Points"]); L.new(cyl.outputs["Mesh"], inst.inputs["Instance"])
    L.new(align.outputs[0], inst.inputs["Rotation"]); L.new(sxyz.outputs[0], inst.inputs["Scale"])
    sm2 = node("GeometryNodeSetMaterial", 950, -800)
    L.new(inst.outputs[0], sm2.inputs["Geometry"]); L.new(o("Rung Material"), sm2.inputs["Material"])
    L.new(sm2.outputs[0], join.inputs[0])
    L.new(join.outputs[0], go.inputs[0])
    return t


def materials():
    def emis(name, base, strength, emit):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*base, 1)
        b.inputs["Roughness"].default_value = 0.35
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
        return m
    strand = emis("DNA_Strand", (0.55, 0.78, 0.80), 6.0, (0.62, 0.85, 1.0))   # pale blue-white glow (#9FD8FF)
    rung = emis("DNA_Rung", (0.70, 0.72, 0.78), 3.0, (0.90, 0.95, 1.0))
    return strand, rung


def make_thread(curve_obj, **kw):
    tree = bpy.data.node_groups.get(GN_NAME) or build_tree()
    strand, rung = materials()
    md = curve_obj.modifiers.get("DNA") or curve_obj.modifiers.new("DNA", "NODES")
    md.node_group = tree
    vals = dict(kw)
    for it in tree.interface.items_tree:
        if it.item_type != "SOCKET" or it.in_out != "INPUT" or it.socket_type == "NodeSocketGeometry":
            continue
        slot = getattr(md.properties.inputs, it.identifier)
        if it.name == "Strand Material":
            slot.value = strand
        elif it.name == "Rung Material":
            slot.value = rung
        elif it.name in vals:
            slot.value = vals[it.name]
    return md


def socket_path(md, name):
    """data path for keyframing a modifier input in 5.2 (see blender52 gotchas)."""
    it = next(i for i in md.node_group.interface.items_tree if getattr(i, "name", "") == name and i.in_out == "INPUT")
    return f'modifiers["{md.name}"].properties.inputs.{it.identifier}.value', it.identifier
