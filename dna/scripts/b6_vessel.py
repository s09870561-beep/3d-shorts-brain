"""S06-S08 vessel set at X=-3000: glass-blue vessel tube, flowing red cells (GN instances of RBC_UNIT, cut from the
Sketchfab CC BY red-cell model), and the hero young red cell that spits out its nucleus (S07).
exec in Blender. build(): tube(), rbc_material(), flow(), hero_cell(), bubbles(), lights()."""
import bpy, bmesh, math, random, mathutils
V = mathutils.Vector

C = V((-3000.0, 0.0, 0.0))   # vessel centre; axis = +X, flow towards +X
RV = 1.7                     # vessel inner radius (m, set scale)
LEN = 80.0
CELL = 0.62                  # red cell diameter in set metres
SPEED = 0.055                # flow m/frame
COLN = "09_Micro"


def _col():
    return bpy.data.collections[COLN]


def _link(ob):
    if ob.name not in _col().objects:
        _col().objects.link(ob)
    return ob


def tube():
    name = "VESSEL"
    ob = bpy.data.objects.get(name)
    if ob is None:
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=RV, radius2=RV, depth=LEN)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        ob = _link(bpy.data.objects.new(name, me))
        ob.rotation_euler = (0, math.pi / 2, 0)
    ob.location = C
    m = bpy.data.materials.get("M_VesselGlass") or bpy.data.materials.new("M_VesselGlass")
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pr = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pr.inputs["Base Color"].default_value = (0.35, 0.62, 0.80, 1); pr.inputs["Roughness"].default_value = 0.18
    pr.inputs["Coat Weight"].default_value = 0.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.80, 0.92, 1.0, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.10; mr.inputs["To Max"].default_value = 0.75
    # soft wall texture so the tube reads as tissue, not plastic
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.6
    ns.inputs["Detail"].default_value = 6
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"]); nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], pr.inputs["Normal"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    try: m.use_backface_culling = False
    except Exception: pass
    ob.data.materials.clear(); ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def rbc_material():
    m = bpy.data.materials.get("M_RBC") or bpy.data.materials.new("M_RBC")
    m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.62, 0.06, 0.05, 1); b.inputs["Roughness"].default_value = 0.42
    b.inputs["Subsurface Weight"].default_value = 0.25; b.inputs["Subsurface Radius"].default_value = (0.6, 0.15, 0.1)
    b.inputs["Coat Weight"].default_value = 0.25
    u = bpy.data.objects["RBC_UNIT"]
    u.data.materials.clear(); u.data.materials.append(m)
    return m


def flow(count=420, seed=7):
    """point cloud with x0/yz/rot0/spin attributes; GN moves x with the frame (wrapping) and instances cells."""
    rnd = random.Random(seed)
    name = "RBC_FLOW"
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name)
    me.clear_geometry()
    pts, x0, yz, rot, spin = [], [], [], [], []
    for i in range(count):
        r = RV * 0.88 * math.sqrt(rnd.random()); a = rnd.uniform(0, 2 * math.pi)
        pts.append((0, 0, 0)); x0.append(rnd.uniform(-LEN / 2, LEN / 2))
        yz.append((0.0, r * math.cos(a), r * math.sin(a)))
        rot.append((rnd.uniform(0, 6.3), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)))
        spin.append((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05)))
    me.from_pydata(pts, [], [])
    for nm, typ, data in (("x0", "FLOAT", x0), ("yz", "FLOAT_VECTOR", yz), ("rot0", "FLOAT_VECTOR", rot), ("spin", "FLOAT_VECTOR", spin)):
        at = me.attributes.get(nm) or me.attributes.new(nm, typ, "POINT")
        for d, v in zip(at.data, data):
            if typ == "FLOAT": d.value = v
            else: d.vector = v
    ob = bpy.data.objects.get(name) or _link(bpy.data.objects.new(name, me))
    ob.location = C
    t = bpy.data.node_groups.get("RBC_Flow_GN")
    if t: bpy.data.node_groups.remove(t)
    t = bpy.data.node_groups.new("RBC_Flow_GN", "GeometryNodeTree"); t.is_modifier = True
    t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    s = t.interface.new_socket("Speed", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = SPEED
    s = t.interface.new_socket("Clear Radius", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 0.0
    N, L = t.nodes, t.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    def named(n, typ):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = n; return a
    st = N.new("GeometryNodeInputSceneTime")
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L.new(st.outputs["Frame"], mul.inputs[0]); L.new(gi.outputs["Speed"], mul.inputs[1])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"
    L.new(named("x0", "FLOAT").outputs["Attribute"], add.inputs[0]); L.new(mul.outputs[0], add.inputs[1])
    wr = N.new("ShaderNodeMath"); wr.operation = "WRAP"
    L.new(add.outputs[0], wr.inputs[0]); wr.inputs[1].default_value = LEN / 2; wr.inputs[2].default_value = -LEN / 2
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(named("yz", "FLOAT_VECTOR").outputs["Attribute"], sep.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(wr.outputs[0], comb.inputs[0]); L.new(sep.outputs[1], comb.inputs[1]); L.new(sep.outputs[2], comb.inputs[2])
    sp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs["Geometry"], sp.inputs["Geometry"]); L.new(comb.outputs[0], sp.inputs["Position"])
    # keep a clear bubble around the hero cell (S07) so flow cells never clip it
    dl = N.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
    t.interface.new_socket("Clear Center", in_out="INPUT", socket_type="NodeSocketVector")
    pos = N.new("GeometryNodeInputPosition"); vl = N.new("ShaderNodeVectorMath"); vl.operation = "LENGTH"
    sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"
    L.new(pos.outputs[0], sub.inputs[0]); L.new(gi.outputs["Clear Center"], sub.inputs[1]); L.new(sub.outputs[0], vl.inputs[0])
    cmp = N.new("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "LESS_THAN"
    L.new(vl.outputs["Value"], cmp.inputs[0]); L.new(gi.outputs["Clear Radius"], cmp.inputs[1])
    L.new(sp.outputs[0], dl.inputs["Geometry"]); L.new(cmp.outputs[0], dl.inputs["Selection"])
    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = bpy.data.objects["RBC_UNIT"]
    oi.transform_space = "ORIGINAL"
    rv = N.new("ShaderNodeVectorMath"); rv.operation = "MULTIPLY_ADD"
    L.new(named("spin", "FLOAT_VECTOR").outputs["Attribute"], rv.inputs[0])
    fr = N.new("ShaderNodeCombineXYZ"); L.new(st.outputs["Frame"], fr.inputs[0]); L.new(st.outputs["Frame"], fr.inputs[1]); L.new(st.outputs["Frame"], fr.inputs[2])
    L.new(fr.outputs[0], rv.inputs[1]); L.new(named("rot0", "FLOAT_VECTOR").outputs["Attribute"], rv.inputs[2])
    e2r = N.new("FunctionNodeEulerToRotation"); L.new(rv.outputs[0], e2r.inputs[0])
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(dl.outputs[0], inst.inputs["Points"]); L.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    L.new(e2r.outputs[0], inst.inputs["Rotation"]); inst.inputs["Scale"].default_value = (CELL, CELL, CELL)
    L.new(inst.outputs[0], go.inputs[0])
    md = ob.modifiers.get("Flow") or ob.modifiers.new("Flow", "NODES"); md.node_group = t
    return ob


def hero_cell():
    """young red cell: RBC_UNIT copy inflated to a ball by a Cast modifier (factor 1 = round young cell, 0 = donut)
    + purple nucleus inside. Both parented to HERO_ROOT, which drifts with the flow."""
    root = bpy.data.objects.get("HERO_ROOT") or _link(bpy.data.objects.new("HERO_ROOT", None))
    root.location = C
    cell = bpy.data.objects.get("HERO_CELL")
    if cell is None:
        cell = _link(bpy.data.objects.new("HERO_CELL", bpy.data.objects["RBC_UNIT"].data.copy()))
        cell.data.name = "HERO_CELL"
        sub = cell.modifiers.new("Sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
        cast = cell.modifiers.new("Cast", "CAST"); cast.cast_type = "SPHERE"; cast.factor = 1.0
        cast.use_x = cast.use_y = cast.use_z = True
    cell.parent = root; cell.location = (0, 0, 0); cell.scale = (1.0, 1.0, 1.0)
    m = bpy.data.materials.get("M_HeroCell") or bpy.data.materials.new("M_HeroCell")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.70, 0.30, 0.30, 1); b.inputs["Roughness"].default_value = 0.4
    b.inputs["Alpha"].default_value = 0.55; b.inputs["Coat Weight"].default_value = 0.3
    m.surface_render_method = "DITHERED"   # BLENDED mis-sorts its own faces once alpha > ~0.7 (square cut-outs)
    cell.data.materials.clear(); cell.data.materials.append(m)
    nuc = bpy.data.objects.get("HERO_NUCLEUS")
    if nuc is None:
        me = bpy.data.meshes.new("HERO_NUCLEUS"); bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.17); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        nuc = _link(bpy.data.objects.new("HERO_NUCLEUS", me))
        d = nuc.modifiers.new("Lumpy", "DISPLACE")
        tx = bpy.data.textures.get("T_lumpy") or bpy.data.textures.new("T_lumpy", "CLOUDS"); tx.noise_scale = 0.08
        d.texture = tx; d.strength = 0.03
    nuc.parent = root; nuc.location = (0.02, 0.0, 0.02)
    mn = bpy.data.materials.get("M_Nucleus") or bpy.data.materials.new("M_Nucleus")
    mn.use_nodes = True
    b = next(n for n in mn.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.36, 0.14, 0.62, 1); b.inputs["Roughness"].default_value = 0.45
    b.inputs["Emission Color"].default_value = (0.45, 0.2, 0.9, 1); b.inputs["Emission Strength"].default_value = 0.4
    nuc.data.materials.clear(); nuc.data.materials.append(mn)
    return root, cell, nuc


def bubbles(n=26, seed=3):
    rnd = random.Random(seed); out = []
    m = bpy.data.materials.get("M_O2") or bpy.data.materials.new("M_O2")
    m.use_nodes = True
    b = next(nn for nn in m.node_tree.nodes if nn.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.55, 0.80, 0.95, 1); b.inputs["Emission Color"].default_value = (0.6, 0.9, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 2.5; b.inputs["Roughness"].default_value = 0.1
    root = bpy.data.objects["HERO_ROOT"]
    me = bpy.data.meshes.get("O2_BUBBLE")
    if me is None:
        me = bpy.data.meshes.new("O2_BUBBLE"); bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.035); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(m)
    for i in range(n):
        name = f"O2_{i:02d}"
        ob = bpy.data.objects.get(name) or _link(bpy.data.objects.new(name, me))
        ob.parent = root
        a = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(-0.9, 0.9); r = rnd.uniform(0.9, 1.6)
        ob["start"] = (r * math.cos(a) * math.cos(e), r * math.sin(a) * math.cos(e), r * math.sin(e))
        ob["delay"] = rnd.uniform(0, 9)
        out.append(ob)
    return out


def lights():
    out = []
    for name, off, energy, size, col in (("VESSEL_KEY", V((-4, -6, 7)), 2200, 5.0, (1.0, 0.95, 0.9)),
                                         ("VESSEL_RIM", V((6, 5, -3)), 1400, 4.0, (0.7, 0.85, 1.0))):
        ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
        ld.energy = energy; ld.size = size; ld.color = col
        ob = bpy.data.objects.get(name) or _link(bpy.data.objects.new(name, ld))
        ob.location = C + off; ob.rotation_euler = (-off).to_track_quat("-Z", "Y").to_euler()
        out.append(ob)
    return out


def build():
    tube(); rbc_material(); flow(); hero_cell(); bubbles(); lights()
    return "ok"
