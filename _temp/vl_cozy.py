# ---- 4. lived-in basement: structure on B14/B17 (ducts, pipes, breaker panel), cozy props on B22 (rug, table, mug, lamp, boxes, pillows, motes)
sc.frame_set(2150); bpy.context.view_layer.update()
kill(("COZY_", "STRUCT_", "LGT_Accent", "FX_DustMotes"))
for o in [o for o in OB if o.name.startswith(("PH_", ))]: pass
CZ = coll("P_Cozy", "03_Props"); HD = OB["HOUSE_DROP"]
GALV = mat("Mat_Duct_Galv", (0.5, 0.52, 0.53), 0.42, metal=0.85)
PVC = bpy.data.materials["Mat_PVC_White"]; COPPER = mat("Mat_Copper", (0.62, 0.34, 0.2), 0.32, metal=1.0)
STEEL_P = mat("Mat_Panel_GreySteel", (0.36, 0.37, 0.38), 0.45, metal=0.55)
STEEL = bpy.data.materials["Mat_Steel_Stainless"]
def bev(o, w=0.003, seg=2):
    b = o.modifiers.new("Bevel", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; return o
# ---------------- structure (arrives with the house at B14): duct trunk + branch, PVC drain, copper lines, hangers
bm = bmesh.new()
bm_box(bm, 1.12, 1.48, 0.03, 4.95, 0.08, 0.29)                                  # rect trunk duct
for yy in (0.6, 1.8, 3.0, 4.2): bm_box(bm, 1.1, 1.5, yy, yy + 0.03, 0.075, 0.295)   # seams
bm_cyl(bm, (0.55, 2.4, 0.2), 0.09, 0.09, 1.1, segs=20, axis="X")                 # round branch
bm_cyl(bm, (0.0, 2.4, 0.07), 0.07, 0.11, 0.05, segs=20)                          # register boot
duct = obj_from_bm("STRUCT_Duct", bm, CZ, [GALV], smooth=False, parent=HD); bev(duct, 0.004)
bm = bmesh.new(); bm_cyl(bm, (-1.72, 2.48, 0.21), 0.045, 0.045, 4.9, segs=20, axis="Y")
for yy in (0.9, 2.5, 4.1): bm_cyl(bm, (-1.72, yy, 0.21), 0.05, 0.05, 0.06, segs=20, axis="Y")
pvc = obj_from_bm("STRUCT_DrainPVC", bm, CZ, [PVC], smooth=True, parent=HD)
bm = bmesh.new()
for xx in (-1.5, -1.44): bm_cyl(bm, (xx, 1.95, 0.25), 0.011, 0.011, 3.8, segs=12, axis="Y")
cu = obj_from_bm("STRUCT_Copper", bm, CZ, [COPPER], smooth=True, parent=HD)
bm = bmesh.new()
for yy in (0.8, 2.0, 3.2):
    bm_box(bm, -1.79, -1.65, yy - 0.012, yy + 0.012, 0.155, 0.165); bm_box(bm, -1.79, -1.78, yy - 0.012, yy + 0.012, 0.155, 0.3); bm_box(bm, -1.66, -1.65, yy - 0.012, yy + 0.012, 0.155, 0.3)
    bm_box(bm, -1.53, -1.41, yy - 0.01, yy + 0.01, 0.228, 0.236)
hang = obj_from_bm("STRUCT_Hangers", bm, CZ, [STEEL], parent=HD)
# breaker panel on the back wall (pops at B17 before the lamp)
bm = bmesh.new(); bm_box(bm, 2.53, 2.91, 4.9, 5.0, -1.32, -0.72); bm_box(bm, 2.55, 2.89, 4.893, 4.9, -1.30, -0.74, 0)
bm_box(bm, 2.84, 2.86, 4.885, 4.893, -1.06, -0.98, 1); bm_box(bm, 2.6, 2.75, 4.892, 4.894, -0.82, -0.78, 2)
bm_cyl(bm, (2.72, 4.95, -0.21), 0.016, 0.016, 1.0, segs=12); bm_cyl(bm, (2.62, 4.95, -0.21), 0.012, 0.012, 1.0, segs=12)
LABEL = mat("Mat_Panel_Label", (0.7, 0.66, 0.5), 0.7)
panel = obj_from_bm("STRUCT_BreakerPanel", bm, CZ, [STEEL_P, STEEL, LABEL]); bev(panel, 0.003); set_origin(panel, (2.72, 4.95, -1.02))
pop(panel, 1396, 1404)
log("structure: galvanized trunk duct + branch, PVC drain, copper lines, hangers (with house B14); breaker panel pops f1396-1404 (B17)")

# ---------------- cozy B22: woven rug (unrolls), side table + mug + accent lamp, boxes/crate under stairs, pillows, dust motes
RUG_W, RUG_D, RX0, RY0 = 2.7, 2.05, -2.95, 1.22
bm = bmesh.new(); bm_box(bm, 0, RUG_W, 0, RUG_D, 0.0, 0.012)
rm = bpy.data.materials.get("Mat_Rug_Woven") or bpy.data.materials.new("Mat_Rug_Woven"); rm.use_nodes = True
nt = rm.node_tree; N = nt.nodes; L = nt.links; N.clear()
out = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], out.inputs[0])
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
def M(op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    (L.new(a, n.inputs[0]) if not isinstance(a, (int, float)) else n.inputs[0].__setattr__("default_value", a))
    if b is not None: (L.new(b, n.inputs[1]) if not isinstance(b, (int, float)) else n.inputs[1].__setattr__("default_value", b))
    return n.outputs[0]
u, v = sep.outputs["X"], sep.outputs["Y"]
bu = M("MINIMUM", u, M("SUBTRACT", 1.0, u)); bv = M("MINIMUM", v, M("SUBTRACT", 1.0, v))
border = M("MINIMUM", M("MULTIPLY", bu, RUG_W), M("MULTIPLY", bv, RUG_D))              # metres from edge
dia = M("ADD", M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", u, 0.5), RUG_W)), M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", v, 0.5), RUG_D)))
field = M("FRACT", M("MULTIPLY", dia, 2.2))
br = N.new("ShaderNodeValToRGB"); L.new(border, br.inputs[0]); e = br.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.06, 0.07, 0.12, 1); e[1].position, e[1].color = 0.06, (0.55, 0.47, 0.36, 1)
for pos, col in ((0.09, (0.36, 0.11, 0.06, 1)), (0.17, (0.46, 0.3, 0.08, 1)), (0.21, (0.36, 0.11, 0.06, 1))): x_ = e.new(pos); x_.color = col
br.color_ramp.interpolation = "CONSTANT"
fr = N.new("ShaderNodeValToRGB"); L.new(field, fr.inputs[0]); f_ = fr.color_ramp.elements; fr.color_ramp.interpolation = "CONSTANT"
f_[0].position, f_[0].color = 0.0, (0.34, 0.1, 0.055, 1); f_[1].position, f_[1].color = 0.55, (0.5, 0.33, 0.09, 1)
for pos, col in ((0.7, (0.52, 0.45, 0.34, 1)), (0.82, (0.09, 0.1, 0.16, 1))): x_ = f_.new(pos); x_.color = col
inner = M("GREATER_THAN", border, 0.26)
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(inner, mx.inputs[0]); L.new(br.outputs[0], mx.inputs[6]); L.new(fr.outputs[0], mx.inputs[7])
wear = N.new("ShaderNodeTexNoise"); wear.inputs["Scale"].default_value = 6; wear.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], wear.inputs["Vector"])
wr = N.new("ShaderNodeMapRange"); wr.inputs[3].default_value, wr.inputs[4].default_value = 0.8, 1.08; L.new(wear.outputs["Fac"], wr.inputs[0])
mw_ = N.new("ShaderNodeMix"); mw_.data_type = "RGBA"; mw_.blend_type = "MULTIPLY"; mw_.inputs[0].default_value = 1.0
L.new(mx.outputs[2], mw_.inputs[6]); L.new(wr.outputs[0], mw_.inputs[7]); L.new(mw_.outputs[2], p.inputs["Base Color"])
fold = os.path.join(ASSET, "tex", "fabric_pattern_07"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3, 3, 3); L.new(tc.outputs["Object"], mp.inputs[0])
tn = N.new("ShaderNodeTexImage"); tn.image = img(os.path.join(fold, "fabric_pattern_07_nor_gl_1k.jpg"), "Non-Color"); L.new(mp.outputs[0], tn.inputs[0])
nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.2; L.new(tn.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], p.inputs["Normal"])
p.inputs["Roughness"].default_value = 0.92; p.inputs["Sheen Weight"].default_value = 0.5; p.inputs["Specular IOR Level"].default_value = 0.25
rug = obj_from_bm("COZY_Rug", bm, CZ, [rm]); rug.location = (RX0, RY0, -2.5 + 0.001); bev(rug, 0.004)
K(rug, "scale", 1, (0, 1, 1), ip="CONSTANT"); K(rug, "scale", 1950, (0, 1, 1), ip="CUBIC", ease="EASE_OUT"); K(rug, "scale", 1961, (1, 1, 1), ip="CONSTANT")
# side table (Poly Haven CC0) + mug + accent lamp
def ph_import(mid, name, target_h=None, loc=(0, 0, 0), rotz=0.0, scale=None):
    objs = import_gltf(os.path.join(ASSET, mid, f"{mid}_1k.gltf"), CZ)
    meshes = [o for o in objs if o.type == "MESH"]
    for o in objs:
        if o.type != "MESH": pass
    bpy.context.view_layer.update()
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        for m in o.data.materials:
            if m: fix_roughness(m)
        for pl in o.data.polygons: pl.use_smooth = True
    for o in objs:
        if o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new(name, None); CZ.objects.link(root)
    bb = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in bb) for i in range(3)]); mx_ = Vector([max(p[i] for p in bb) for i in range(3)])
    s = scale if scale else (target_h / (mx_.z - mn.z) if target_h else 1.0)
    root.location = ((mn.x + mx_.x) / 2, (mn.y + mx_.y) / 2, mn.z)
    for o in meshes: keep_parent(o, root); o.name = f"{name}_{o.name}"[:60]
    root.location = loc; root.rotation_euler = (0, 0, rotz); root.scale = (s, s, s)
    bpy.context.view_layer.update(); return root, meshes, (mx_ - mn) * s
tbl, tmesh, tdim = ph_import("side_table_01", "COZY_SideTable", target_h=0.56, loc=(-0.42, 2.7, -2.5), rotz=0.25)
top_z = -2.5 + tdim.z
CER = mat("Mat_Mug_Glaze", (0.5, 0.17, 0.09), 0.22, coat=0.4); CREAM = mat("Mat_Lamp_Ceramic", (0.62, 0.55, 0.44), 0.3, coat=0.3)
SHD = mat("Mat_Accent_Shade", (0.68, 0.52, 0.36), 0.85, emit=(1.0, 0.64, 0.34), estr=3.0)
bm = bmesh.new(); bm_cyl(bm, (-0.3, 2.62, top_z + 0.048), 0.04, 0.04, 0.095, segs=24, mi=0)
bm_torus(bm, (-0.255, 2.62, top_z + 0.05), 0.026, 0.007, segs=16, rsegs=6, axis="Y")
mug = obj_from_bm("COZY_Mug", bm, CZ, [CER], smooth=True)
bm = bmesh.new(); bm_cyl(bm, (-0.52, 2.78, top_z + 0.09), 0.07, 0.05, 0.18, segs=24, mi=0); bm_cyl(bm, (-0.52, 2.78, top_z + 0.2), 0.012, 0.012, 0.06, segs=10, mi=0)
bm_cyl(bm, (-0.52, 2.78, top_z + 0.3), 0.15, 0.11, 0.17, segs=32, mi=1, cap=False)
alamp = obj_from_bm("COZY_AccentLamp", bm, CZ, [CREAM, SHD], smooth=True)
sh_ = alamp.modifiers.new("Solid", "SOLIDIFY"); sh_.thickness = 0.004
ld = bpy.data.lights.new("LGT_Accent_Lamp", "POINT"); ld.color = (1.0, 0.66, 0.38); ld.shadow_soft_size = 0.06; ld.use_custom_distance = True; ld.cutoff_distance = 3.0
la = bpy.data.objects.new("LGT_Accent_Lamp", ld); bpy.data.collections["06_Lighting"].objects.link(la); la.location = (-0.52, 2.78, top_z + 0.3)
K(ld, "energy", 1, 0.0, ip="CONSTANT"); K(ld, "energy", 1986, 0.0, ip="QUAD", ease="EASE_OUT"); K(ld, "energy", 1992, 18.0, ip="CONSTANT")
SHD_p = principled(SHD); K(SHD.node_tree, 'nodes["%s"].inputs["Emission Strength"].default_value' % SHD_p.name, 1, 0.0, ip="CONSTANT")
K(SHD.node_tree, 'nodes["%s"].inputs["Emission Strength"].default_value' % SHD_p.name, 1986, 0.0, ip="QUAD", ease="EASE_OUT")
K(SHD.node_tree, 'nodes["%s"].inputs["Emission Strength"].default_value' % SHD_p.name, 1992, 3.0, ip="CONSTANT")
origin_base(mug); origin_base(alamp)
pop(tbl, 1977, 1984); pop(mug, 1984, 1989); pop(alamp, 1982, 1988)
# boxes + crate tucked under the stairs
b1, _, bd = ph_import("cardboard_box_01", "COZY_Box_A", target_h=0.42, loc=(-0.85, 4.5, -2.5), rotz=0.12)
b2, _, _ = ph_import("cardboard_box_01", "COZY_Box_B", target_h=0.36, loc=(-0.88, 4.5, -2.5 + bd.z - 0.005), rotz=-0.2)
b3, _, _ = ph_import("cardboard_box_01", "COZY_Box_C", target_h=0.38, loc=(-1.42, 4.48, -2.5), rotz=0.35)
cr, _, _ = ph_import("wooden_crate_02", "COZY_Crate", target_h=0.42, loc=(-2.05, 4.5, -2.5), rotz=-0.1)
for o, f in ((b1, 1990), (b3, 1993), (b2, 1996), (cr, 1998)): pop(o, f, f + 7)
# throw pillows on the couch (ride the couch drop/pop)
pl_, pmesh, pdim = ph_import("throw_pillows_01", "COZY_Pillows", target_h=None, loc=(-1.72, 2.7, -2.09), rotz=0.0, scale=0.9)
cpl = OB["PROP_Couch"]; bpy.context.view_layer.update(); keep_parent(pl_, cpl)
log("cozy: rug", tuple(round(v, 2) for v in (RUG_W, RUG_D)), "| side table h", round(tdim.z, 2), "| box", tuple(round(v, 2) for v in bd), "| pillows", tuple(round(v, 2) for v in pdim))
# warm floating dust motes inside the 2700K shop-lamp cone (GN, drift with scene time), visible from B22
rng = random.Random(3); bm = bmesh.new()
for _ in range(40):
    h = rng.uniform(0.0, 1.0); z = -0.8 - h * 1.65; r = 0.08 + h * 1.0; a = rng.uniform(0, 6.283); rr = r * math.sqrt(rng.random())
    bm.verts.new((-0.4 + rr * math.cos(a), 2.2 + rr * math.sin(a), z))
motes = obj_from_bm("FX_DustMotes", bm, CZ, [])
ng = bpy.data.node_groups.get("GN_DustMotes")
if ng: bpy.data.node_groups.remove(ng)
ng = bpy.data.node_groups.new("GN_DustMotes", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
GN = ng.nodes; GL = ng.links
gi = GN.new("NodeGroupInput"); go = GN.new("NodeGroupOutput"); m2p = GN.new("GeometryNodeMeshToPoints"); GL.new(gi.outputs[0], m2p.inputs[0])
st = GN.new("GeometryNodeInputSceneTime"); pos = GN.new("GeometryNodeInputPosition")
vm = GN.new("ShaderNodeVectorMath"); vm.operation = "ADD"; cmb = GN.new("ShaderNodeCombineXYZ"); GL.new(st.outputs["Seconds"], cmb.inputs["Z"])
sc_ = GN.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 0.08; GL.new(cmb.outputs[0], sc_.inputs[0])
GL.new(pos.outputs[0], vm.inputs[0]); GL.new(sc_.outputs[0], vm.inputs[1])
nzt = GN.new("ShaderNodeTexNoise"); nzt.inputs["Scale"].default_value = 1.6; GL.new(vm.outputs[0], nzt.inputs["Vector"])
sub = GN.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0.5); GL.new(nzt.outputs["Color"], sub.inputs[0])
amp = GN.new("ShaderNodeVectorMath"); amp.operation = "SCALE"; amp.inputs["Scale"].default_value = 0.35; GL.new(sub.outputs[0], amp.inputs[0])
spn = GN.new("GeometryNodeSetPosition"); GL.new(m2p.outputs[0], spn.inputs["Geometry"]); GL.new(amp.outputs[0], spn.inputs["Offset"])
ico = GN.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1.0; ico.inputs["Subdivisions"].default_value = 1
iop = GN.new("GeometryNodeInstanceOnPoints"); GL.new(spn.outputs[0], iop.inputs["Points"]); GL.new(ico.outputs[0], iop.inputs["Instance"])
rv = GN.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT"
next(s for s in rv.inputs if s.name == "Min" and s.type == "VALUE").default_value = 0.0015; next(s for s in rv.inputs if s.name == "Max" and s.type == "VALUE").default_value = 0.0039
GL.new(next(s for s in rv.outputs if s.type == "VALUE"), iop.inputs["Scale"])
DM = mat("Mat_DustMote", (0.4, 0.33, 0.24), 0.9, emit=(1.0, 0.8, 0.6), estr=0.62)
smt = GN.new("GeometryNodeSetMaterial"); smt.inputs["Material"].default_value = DM; GL.new(iop.outputs[0], smt.inputs["Geometry"]); GL.new(smt.outputs[0], go.inputs[0])
md = motes.modifiers.new("GN_DustMotes", "NODES"); md.node_group = ng; motes.visible_shadow = False
K(motes, "hide_render", 1, True, ip="CONSTANT"); K(motes, "hide_render", 1952, False, ip="CONSTANT")
log("dust motes: 40 drifting warm specks in the lamp cone from f1952")
