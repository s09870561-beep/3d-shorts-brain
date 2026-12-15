# ---- 3. hero details: cast-iron sump pump + fittings, ribbed radon fan, jagged mud + murky puddle, house exterior, rooms, torn roof
sc.frame_set(1850); bpy.context.view_layer.update()
CI = bpy.data.materials["Mat_Pump_CastIron"]; cp = principled(CI)
cp.inputs["Base Color"].default_value = (0.055, 0.06, 0.058, 1); cp.inputs["Metallic"].default_value = 0.55
if "P_Breakup" not in CI.node_tree.nodes:
    N = CI.node_tree.nodes; L = CI.node_tree.links; tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.name = "P_Breakup"
    nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value, mr.inputs[4].default_value = 0.42, 0.78; L.new(nz.outputs["Fac"], mr.inputs[0]); L.new(mr.outputs[0], cp.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.002; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], cp.inputs["Normal"])
STEEL = mat("Mat_Steel_Stainless", (0.62, 0.62, 0.6), 0.28, metal=1.0)
BRASS = bpy.data.materials["Mat_Brass"]
RUBBER = mat("Mat_Rubber_Black", (0.035, 0.035, 0.035), 0.72, spec=0.3)
FLOAT = bpy.data.materials["Mat_Float_Orange"]
def bev(o, w=0.003, seg=2):
    b = o.modifiers.new("Bevel", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; return o
kill(("PUMP2_", "FAN2_", "HOUSE2_", "ROOM_", "LGT_Room_", "SHG_"))
PS = coll("P_Sump_Battery", "03_Props")
# -------- sump pump (rebuilt around the old pump origin; old primitives hidden, animation inherited by parenting)
cx, cy, z0 = 2.45, 0.17, -3.14
bm = bmesh.new()
bm_cyl(bm, (cx, cy, z0 + 0.006), 0.105, 0.105, 0.012, segs=32)                         # foot plate
for i in range(18):                                                                     # slotted intake cage bars
    a = 2 * math.pi * i / 18; r = 0.097
    v = bm_box(bm, -0.006, 0.006, -0.004, 0.004, z0 + 0.012, z0 + 0.058)
    for vv in v: vv.co = Matrix.Rotation(a, 3, "Z") @ (vv.co + Vector((r, 0, 0))) + Vector((cx, cy, 0))
bm_cyl(bm, (cx, cy, z0 + 0.064), 0.108, 0.108, 0.012, segs=32)                         # cage top ring
bm_cyl(bm, (cx, cy, z0 + 0.12), 0.112, 0.118, 0.1, segs=32)                              # volute
bm_cyl(bm, (cx, cy, z0 + 0.172), 0.1, 0.112, 0.012, segs=32)
bm_cyl(bm, (cx, cy, z0 + 0.27), 0.088, 0.088, 0.19, segs=32)                             # motor can
for i in range(20):                                                                     # cooling fins
    a = 2 * math.pi * i / 20
    v = bm_box(bm, 0.085, 0.104, -0.0035, 0.0035, z0 + 0.185, z0 + 0.355)
    for vv in v: vv.co = Matrix.Rotation(a, 3, "Z") @ vv.co + Vector((cx, cy, 0))
bm_cyl(bm, (cx, cy, z0 + 0.372), 0.098, 0.098, 0.022, segs=32)                           # top cap
bm_cyl(bm, (cx + 0.06, cy, z0 + 0.41), 0.026, 0.026, 0.06, segs=20)                       # discharge boss
pump = obj_from_bm("PUMP2_Body", bm, PS, [CI], smooth=True, parent=OB["Sump_Pump_Body"]); bev(pump, 0.002)
bm = bmesh.new()
for i in range(6):
    a = 2 * math.pi * i / 6 + 0.3; bm_cyl(bm, (cx + 0.082 * math.cos(a), cy + 0.082 * math.sin(a), z0 + 0.387), 0.008, 0.008, 0.008, segs=6)
for i in range(8):
    a = 2 * math.pi * i / 8; bm_cyl(bm, (cx + 0.109 * math.cos(a), cy + 0.109 * math.sin(a), z0 + 0.172), 0.006, 0.006, 0.016, segs=6)
hb = bmesh.new()
pts = [Vector((cx - 0.07 + 0.14 * t, cy, z0 + 0.383 + 0.07 * math.sin(math.pi * t))) for t in [k / 12 for k in range(13)]]
for a_, b_ in zip(pts, pts[1:]):
    d = b_ - a_; res = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.007, radius2=0.007, depth=d.length)
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix()
    for v in res["verts"]: v.co = rot @ v.co + (a_ + b_) / 2
hb.free()
bolts = obj_from_bm("PUMP2_Bolts_Handle", bm, PS, [STEEL], smooth=True, parent=OB["Sump_Pump_Body"])
# tethered float bulb + tether cable (follows the old float's rise keys by parenting)
fo = OB["Sump_Pump_Float"]; fl = fo.matrix_world.translation.copy()
bm = bmesh.new(); res = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.034)
for v in res["verts"]: v.co = Vector((v.co.x, v.co.y, v.co.z * 1.35)) + fl + Vector((0.02, 0.03, 0.0))
bulb = obj_from_bm("PUMP2_FloatBulb", bm, PS, [FLOAT], smooth=True, parent=fo)
cv = bpy.data.curves.new("PUMP2_Tether", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = 0.004; cv.bevel_resolution = 2
sp = cv.splines.new("BEZIER"); sp.bezier_points.add(1)
a0 = Vector((cx + 0.09, cy + 0.02, z0 + 0.3)); a1 = fl + Vector((0.02, 0.03, 0.045))
for bp_, co in zip(sp.bezier_points, (a0, a1)): bp_.co = co; bp_.handle_left_type = bp_.handle_right_type = "AUTO"
teth = bpy.data.objects.new("PUMP2_Tether", cv); PS.objects.link(teth); teth.data.materials.append(RUBBER); keep_parent(teth, fo)
for n in ("Sump_Pump_Body", "Sump_Pump_Motor", "Sump_Pump_Float", "Sump_Float_Rod"): OB[n].hide_render = True; OB[n].hide_viewport = True
# check valve couplings, steel clamps, wall straps on the discharge line (inherit the valve pop)
vv_ = OB["Sump_Check_Valve"]; vz0, vz1 = -1.75, -1.60; X, Y = 2.64, 0.17
bm = bmesh.new()
for z in (vz0 - 0.03, vz1 + 0.03): bm_cyl(bm, (X, Y, z), 0.044, 0.044, 0.055, segs=24)
for z in (vz0 - 0.012, vz1 + 0.012): bm_cyl(bm, (X, Y, z), 0.052, 0.052, 0.014, segs=6)
coup = obj_from_bm("PUMP2_Couplings", bm, PS, [BRASS], smooth=False, parent=vv_); bev(coup, 0.002)
bm = bmesh.new()
for z in (vz0 - 0.045, vz0 - 0.015, vz1 + 0.015, vz1 + 0.045, -2.62): bm_torus(bm, (X, Y, z), 0.047, 0.0045, segs=28, rsegs=6)
for z in (-2.3, -1.2, -0.85):
    bm_torus(bm, (X, Y, z), 0.038, 0.006, segs=24, rsegs=6); bm_box(bm, X + 0.03, X + 0.36, Y - 0.016, Y + 0.016, z - 0.012, z + 0.012); bm_box(bm, 2.99, 3.0, Y - 0.04, Y + 0.04, z - 0.04, z + 0.04)
clamps = obj_from_bm("PUMP2_Clamps", bm, PS, [STEEL], smooth=True, parent=vv_)
log("sump pump rebuilt: finned motor, slotted cage, bolts/handle, tethered float, brass couplings, steel clamps")

# -------- radon fan: ribbed housing, Fernco sleeves + hose clamps, wall straps, top flange
PR = bpy.data.collections["P_Radon"]; hous = OB["Radon_Fan_Housing"]; FX_, FY_, fz0, fz1 = 3.5, 1.0, 1.45, 1.75
FM = bpy.data.materials["Mat_Radon_Fan"]
bm = bmesh.new()
bm_cyl(bm, (FX_, FY_, (fz0 + fz1) / 2), 0.14, 0.14, fz1 - fz0 - 0.04, segs=40)
bm_cyl(bm, (FX_, FY_, fz0 + 0.01), 0.075, 0.14, 0.03, segs=40); bm_cyl(bm, (FX_, FY_, fz1 - 0.01), 0.14, 0.075, 0.03, segs=40)
for z in (fz0 + 0.06, fz0 + 0.1, fz1 - 0.1, fz1 - 0.06): bm_torus(bm, (FX_, FY_, z), 0.142, 0.006, segs=40, rsegs=6)
for i in range(16):
    a = 2 * math.pi * i / 16; v = bm_box(bm, 0.136, 0.148, -0.006, 0.006, fz0 + 0.03, fz1 - 0.03)
    for vv in v: vv.co = Matrix.Rotation(a, 3, "Z") @ vv.co + Vector((FX_, FY_, 0))
fan = obj_from_bm("FAN2_Housing", bm, PR, [FM], smooth=True, parent=hous); bev(fan, 0.002)
bm = bmesh.new()
for zc in (fz0 - 0.045, fz1 + 0.045): bm_cyl(bm, (FX_, FY_, zc), 0.066, 0.066, 0.09, segs=32)
fern = obj_from_bm("FAN2_Fernco", bm, PR, [RUBBER], smooth=True, parent=hous)
bm = bmesh.new()
for zc in (fz0 - 0.075, fz0 - 0.02, fz1 + 0.02, fz1 + 0.075):
    bm_cyl(bm, (FX_, FY_, zc), 0.069, 0.069, 0.013, segs=32, cap=False); bm_box(bm, FX_ + 0.06, FX_ + 0.085, FY_ - 0.012, FY_ + 0.012, zc - 0.009, zc + 0.009)
hcl = obj_from_bm("FAN2_HoseClamps", bm, PR, [STEEL], smooth=True, parent=hous)
for o in (OB["Radon_Fan_Coupler_Hi"], OB["Radon_Fan_Coupler_Lo"], hous, OB["Radon_Fan_Rotor_Band"]): o.hide_render = True
bm = bmesh.new()
for z in (2.4, 3.3, 1.05):          # 4.6 strap sat above the eave in thin air; 3.6 moved below the roofline
    bm_torus(bm, (FX_, FY_, z), 0.056, 0.006, segs=24, rsegs=6); bm_box(bm, 3.25, FX_ - 0.05, FY_ - 0.018, FY_ + 0.018, z - 0.006, z + 0.006)
    bm_box(bm, 3.25, 3.262, FY_ - 0.04, FY_ + 0.04, z - 0.035, z + 0.035)
bm_cyl(bm, (FX_, FY_, 5.14), 0.075, 0.075, 0.02, segs=32); bm_cyl(bm, (FX_, FY_, 5.18), 0.058, 0.058, 0.06, segs=32, cap=False)
straps = obj_from_bm("FAN2_Straps_Flange", bm, PR, [STEEL], smooth=True, parent=OB["Radon_Pipe_Exterior"] if False else None)
pop(straps, 1257, 1266)
log("radon fan detailed: ribs, Fernco sleeves, 4 hose clamps, wall straps, top flange")

# -------- jagged wet mud chunks (keep each clod's tumble animation, swap the mesh)
rng = random.Random(23)
def jagged(sx, sy, sz, seed):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); s = Vector((seed, seed * 1.7, seed * 0.3))
    for v in bm.verts:
        n = v.co.normalized(); v.co = n * (1 + 0.38 * noise.noise(n * 1.1 + s) + 0.16 * abs(noise.noise(n * 3.1 + s)) + 0.07 * noise.noise(n * 7 + s))
    for f in bm.faces: f.smooth = True
    for _ in range(rng.randint(3, 5)):
        no = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized(); co = no * rng.uniform(0.45, 0.8)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            fr = bmesh.ops.holes_fill(bm, edges=cut, sides=0)
            for f in fr["faces"]:
                f.smooth = False
                for v in f.verts: v.co += no * rng.uniform(-0.03, 0.03)
    for f in bm.faces:
        if not hasattr(f, "smooth"): pass
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return bm
for o in sorted([o for o in OB if o.name.startswith("FX_Mud_Clod_")], key=lambda o: o.name):
    d = o.data; dims = [max(v.co[i] for v in d.vertices) - min(v.co[i] for v in d.vertices) for i in range(3)]
    k = rng.uniform(0.75, 1.35); bm = jagged(dims[0] / 2 * k, dims[1] / 2 * k * rng.uniform(0.8, 1.2), dims[2] / 2 * k * rng.uniform(0.7, 1.0), rng.uniform(0, 50))
    me = bpy.data.meshes.new(o.name + "_jag"); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        if p.use_smooth is False and len(p.vertices) > 3: pass
    me.materials.append(bpy.data.materials["Mat_Mud_Wet"]); o.data = me
    if d.users == 0: bpy.data.meshes.remove(d)
# extra small chunks riding with random clods (multi-scale)
kill(("FX_Mud_Chip_",))
clods = sorted([o for o in OB if o.name.startswith("FX_Mud_Clod_")], key=lambda o: o.name)
for i in range(14):
    host = clods[i % len(clods)]; r = rng.uniform(0.025, 0.06)
    bm = jagged(r * 1.2, r, r * 0.75, rng.uniform(0, 50))
    ch = obj_from_bm(f"FX_Mud_Chip_{i:02d}", bm, bpy.data.collections["01_Terrain"], [bpy.data.materials["Mat_Mud_Wet"]])
    ch.parent = host; ch.matrix_parent_inverse = Matrix.Identity(4)
    ch.location = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.2))).normalized() * 2.2 * r / max(host.scale[0], 1e-3) + Vector((0, 0, 0))
    ch.location = Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.25, 0.25), rng.uniform(-0.05, 0.05)))
log("mud: 18 jagged bisected chunks + 14 small chips")
# -------- murky organic puddle: dark wet mud rim -> murky brown storm water (no cyan sky glow)
pud = OB["FX_Mud_Puddle"]; old = pud.data
bm = bmesh.new()
for cx_, cy_, rx, ry, sd in ((0.0, 0.0, 1.3, 1.0, 3.1), (-1.4, -1.25, 0.5, 0.36, 8.7), (1.45, 1.4, 0.55, 0.42, 14.2), (0.95, -1.45, 0.34, 0.25, 21.0), (-0.9, 1.2, 0.4, 0.3, 30.0)):
    vs = []
    for k in range(72):
        a = 2 * math.pi * k / 72; c_, s_ = math.cos(a), math.sin(a)
        f = 1 + 0.26 * noise.noise(Vector((c_ * 1.2 + sd, s_ * 1.2, sd))) + 0.12 * noise.noise(Vector((c_ * 3.5 + sd, s_ * 3.5, 1.0))) + 0.05 * noise.noise(Vector((c_ * 9 + sd, s_ * 9, 2.0)))
        vs.append(bm.verts.new((cx_ + rx * f * c_, cy_ + ry * f * s_, 0)))
    bm.faces.new(vs)
outer = set(bm.verts)
bmesh.ops.inset_region(bm, faces=bm.faces[:], thickness=0.22, depth=0.0, use_even_offset=True)
bmesh.ops.triangulate(bm, faces=bm.faces[:], ngon_method="EAR_CLIP")
el_ = bm.verts.layers.float.new("pud_edge")
for v in bm.verts: v[el_] = 0.0 if v in outer else 1.0
me = bpy.data.meshes.new("FX_Mud_Puddle_v2"); bm.to_mesh(me); bm.free()
pm = bpy.data.materials["Mat_Mud_Puddle"]; me.materials.append(pm); pud.data = me
if old.users == 0: bpy.data.meshes.remove(old)
nt = pm.node_tree; N = nt.nodes; L = nt.links; N.clear()
out = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled")
ea = N.new("ShaderNodeAttribute"); ea.attribute_type = "GEOMETRY"; ea.attribute_name = "pud_edge"
tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0; nz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
wet = N.new("ShaderNodeMath"); wet.operation = "MULTIPLY_ADD"; wet.use_clamp = True; wet.inputs[1].default_value = 1.3; wet.inputs[2].default_value = -0.45
L.new(ea.outputs["Fac"], wet.inputs[0])
ad2 = N.new("ShaderNodeMath"); ad2.operation = "ADD"; ad2.use_clamp = True; L.new(wet.outputs[0], ad2.inputs[0])
nm_ = N.new("ShaderNodeMapRange"); nm_.inputs[3].default_value, nm_.inputs[4].default_value = -0.25, 0.25; L.new(nz.outputs["Fac"], nm_.inputs[0]); L.new(nm_.outputs[0], ad2.inputs[1])
cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; L.new(ad2.outputs[0], cr.inputs[0])
cr.inputs[6].default_value = (0.05, 0.034, 0.022, 1); cr.inputs[7].default_value = (0.1, 0.07, 0.043, 1); L.new(cr.outputs[2], p.inputs["Base Color"])
rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value, rr.inputs[4].default_value = 0.45, 0.16; L.new(ad2.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], p.inputs["Roughness"])
p.inputs["Specular IOR Level"].default_value = 0.22; p.inputs["Specular Tint"].default_value = (0.55, 0.4, 0.27, 1)
rip = N.new("ShaderNodeTexNoise"); rip.inputs["Scale"].default_value = 26; L.new(tc.outputs["Object"], rip.inputs["Vector"])
bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.12; L.new(rip.outputs["Fac"], bmp.inputs["Height"]); L.new(bmp.outputs[0], p.inputs["Normal"])
al = N.new("ShaderNodeMapRange"); al.inputs[1].default_value, al.inputs[2].default_value = 0.0, 0.35; L.new(ea.outputs["Fac"], al.inputs[0])
tb = N.new("ShaderNodeBsdfTransparent"); ms = N.new("ShaderNodeMixShader"); L.new(al.outputs[0], ms.inputs[0]); L.new(tb.outputs[0], ms.inputs[1]); L.new(p.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
pm.surface_render_method = "BLENDED"
log("puddle: organic multi-lobe, wet dark rim -> murky brown water, brown-tinted reflections")

# -------- house exterior: rake fascia, back fascia, gutters, downspouts, deep trim, muntins, sills
HD = OB["HOUSE_DROP"]; HC = bpy.data.collections["P_House"]
TRIM = bpy.data.materials["Mat_Trim_White"]; GUT = mat("Mat_Gutter_Alu", (0.66, 0.66, 0.64), 0.38, metal=0.3)
def quad_strip(bm, pts_a, pts_b):
    va = [bm.verts.new(p) for p in pts_a]; vb = [bm.verts.new(p) for p in pts_b]
    for i in range(len(va) - 1): bm.faces.new((va[i], va[i + 1], vb[i + 1], vb[i]))
bm = bmesh.new()
for sx in (-1, 1):                                             # rake boards along both gables (front + back slopes)
    x0, x1 = sx * 3.40, sx * 3.435
    for (ya, za), (yb, zb) in (((-0.42, 2.985), (2.625, 4.57)), ((2.625, 4.57), (5.67, 2.985))):
        d = Vector((0, yb - ya, zb - za)).normalized(); nrm = Vector((0, -d.z, d.y)) * (1 if yb > ya else -1)
        if nrm.z < 0: nrm = -nrm
        lo_a = Vector((0, ya, za)) - nrm * 0.17; lo_b = Vector((0, yb, zb)) - nrm * 0.17
        hi_a = Vector((0, ya, za)) + nrm * 0.02; hi_b = Vector((0, yb, zb)) + nrm * 0.02
        vs = [bm.verts.new((x, p.y, p.z)) for x in (x0, x1) for p in (lo_a, lo_b, hi_b, hi_a)]
        for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([vs[i] for i in f])
bm_box(bm, -3.42, 3.42, 5.66, 5.70, 2.85, 3.0)                 # back fascia
fas = obj_from_bm("HOUSE2_RakeFascia", bm, HC, [TRIM], parent=HD); bev(fas, 0.004)
bm = bmesh.new()
for y0, sgn in ((-0.44, -1), (5.70, 1)):                       # K-style gutters (open trough) front + back
    prof = [(0, 0.10), (0, 0.0), (0.10, 0.0), (0.125, 0.06), (0.13, 0.115)]
    ring_a = [bm.verts.new((-3.46, y0 + sgn * py, 2.83 + pz)) for py, pz in prof]
    ring_b = [bm.verts.new((3.46, y0 + sgn * py, 2.83 + pz)) for py, pz in prof]
    for i in range(len(prof) - 1): bm.faces.new((ring_a[i], ring_a[i + 1], ring_b[i + 1], ring_b[i]))
    for ring in (ring_a, ring_b): bm.faces.new(ring)
gut = obj_from_bm("HOUSE2_Gutters", bm, HC, [GUT], parent=HD)
sol = gut.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.004
def tube(name, pts, r, m):
    cv = bpy.data.curves.new(name, "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = r; cv.bevel_resolution = 3; cv.use_fill_caps = True
    sp = cv.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p_, c_ in zip(sp.points, pts): p_.co = (*c_, 1)
    o = bpy.data.objects.new(name, cv); HC.objects.link(o); o.data.materials.append(m); keep_parent(o, HD); return o
tube("HOUSE2_Downspout_L", [(-3.36, -0.52, 2.86), (-3.36, -0.52, 2.62), (-3.33, 0.22, 2.38), (-3.33, 0.22, 0.32), (-3.33, 0.22, 0.2), (-3.75, 0.22, 0.12)], 0.034, GUT)
tube("HOUSE2_Downspout_R", [(3.36, 5.78, 2.86), (3.36, 5.78, 2.62), (3.33, 4.95, 2.38), (3.33, 4.95, 0.32), (3.33, 4.95, 0.2), (3.75, 4.95, 0.12)], 0.034, GUT)
bm = bmesh.new()
for x0, x1 in ((-2.62, -1.28), (1.28, 2.62)):
    bm_box(bm, x0 - 0.06, x1 + 0.06, -0.10, 0.03, 1.33, 1.385)            # sill with overhang
    bm_box(bm, x0 - 0.05, x1 + 0.05, -0.075, 0.03, 2.67, 2.73)            # head casing
    bm_box(bm, x0 - 0.06, x1 + 0.06, -0.09, 0.03, 2.73, 2.755)            # drip cap
    bm_box(bm, x0 + 0.07, x1 - 0.07, 0.035, 0.065, 2.005, 2.035)          # horizontal muntin
    for xx in (x0 + 0.07, x1 - 0.07): bm_box(bm, xx - 0.0, xx + 0.0001, 0.0, 0.0001, 0, 0.0001) if False else None
    for xx, sgn in ((x0, 1), (x1, -1)): bm_box(bm, min(xx, xx + sgn * 0.12), max(xx, xx + sgn * 0.12), 0.02, 0.07, 1.385, 2.67)   # deep jamb returns
trim = obj_from_bm("HOUSE2_WindowTrim", bm, HC, [TRIM], parent=HD); bev(trim, 0.004)
log("house: rake + back fascia, K gutters, 2 downspouts, sills/heads/drip caps/muntins/jamb returns")

# -------- shallow lit rooms behind both front windows (light-linked warm lamps, faint curtains, see-through glass)
gm = bpy.data.materials["Mat_Window_Glass"]; nt = gm.node_tree; N = nt.nodes; L = nt.links
if "P_GlassAdd" not in N:
    p = principled(gm); out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    p.inputs["Alpha"].default_value = 1.0; p.inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1); p.inputs["Roughness"].default_value = 0.04
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.62, 0.6, 0.56, 1)
    ad = N.new("ShaderNodeAddShader"); ad.name = "P_GlassAdd"; L.new(tr.outputs[0], ad.inputs[0]); L.new(p.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs[0])
    gm.surface_render_method = "BLENDED"
for n in ("Window_Glow_L", "Window_Glow_R"): OB[n].hide_render = True
WALLP = mat("Mat_Room_Wall", (0.46, 0.36, 0.26), 0.85); FLOOR_W = mat("Mat_Room_Floor", (0.22, 0.13, 0.07), 0.55)
CURT = mat("Mat_Room_Curtain", (0.62, 0.48, 0.34), 0.9); cpp = principled(CURT); cpp.inputs["Subsurface Weight"].default_value = 0.4
cpp.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.35); cpp.inputs["Subsurface Scale"].default_value = 0.05
SHADE = mat("Mat_Room_LampShade", (0.7, 0.55, 0.38), 0.8, emit=(1.0, 0.62, 0.32), estr=4.0)
WOOD = bpy.data.materials["Mat_Wood_Pine_PH"]
LLR = bpy.data.collections.get("LL_Rooms") or bpy.data.collections.new("LL_Rooms")
for side, x0, x1 in (("L", -2.95, -0.75), ("R", 0.75, 2.95)):
    bm = bmesh.new()
    bm_box(bm, x0, x1, 1.55, 1.6, 0.55, 3.2, 0); bm_box(bm, x0 - 0.05, x0, 0.15, 1.6, 0.55, 3.2, 0); bm_box(bm, x1, x1 + 0.05, 0.15, 1.6, 0.55, 3.2, 0)
    bm_box(bm, x0, x1, 0.15, 1.6, 3.15, 3.2, 0); bm_box(bm, x0, x1, 0.15, 1.6, 0.55, 0.57, 1)
    bm_box(bm, x0 + 0.1, x1 - 0.1, 1.5, 1.55, 0.57, 0.7, 2)                                     # baseboard
    room = obj_from_bm(f"ROOM_{side}_Shell", bm, HC, [WALLP, FLOOR_W, WOOD], parent=HD)
    wx0, wx1 = (-2.55, -1.35) if side == "L" else (1.35, 2.55)
    bm = bmesh.new()
    for cxx, sgn in ((wx0 + 0.16, -1), (wx1 - 0.16, 1)):                                      # gathered curtain panels
        ptsA, ptsB = [], []
        for k in range(17):
            t = k / 16; xx = cxx - 0.18 + 0.36 * t; yy = 0.24 + 0.025 * math.sin(t * math.pi * 6)
            ptsA.append((xx, yy, 1.32)); ptsB.append((xx, yy, 2.78))
        quad_strip(bm, ptsA, ptsB)
    bm_box(bm, wx0 - 0.25, wx1 + 0.25, 0.2, 0.22, 2.8, 2.82, 1)
    curt = obj_from_bm(f"ROOM_{side}_Curtains", bm, HC, [CURT, GUT], smooth=True, parent=HD)
    lx = x1 - 0.35 if side == "L" else x0 + 0.35
    bm = bmesh.new(); bm_cyl(bm, (lx, 1.3, 0.92), 0.13, 0.13, 0.7, segs=16, mi=1)                 # side table + lamp
    bm_cyl(bm, (lx, 1.3, 1.33), 0.035, 0.05, 0.12, segs=16, mi=1); bm_cyl(bm, (lx, 1.3, 1.47), 0.13, 0.09, 0.16, segs=24, mi=0, cap=False)
    lamp = obj_from_bm(f"ROOM_{side}_Lamp", bm, HC, [SHADE, WOOD], smooth=True, parent=HD)
    ld = bpy.data.lights.new(f"LGT_Room_{side}", "POINT"); ld.energy = 22.0; ld.color = (1.0, 0.68, 0.4); ld.shadow_soft_size = 0.12
    ld.use_shadow = False; ld.use_custom_distance = True; ld.cutoff_distance = 2.4
    lo = bpy.data.objects.new(f"LGT_Room_{side}", ld); bpy.data.collections["06_Lighting"].objects.link(lo); lo.location = (lx, 1.25, 1.5); keep_parent(lo, HD)
    lo.light_linking.receiver_collection = LLR
    for o in (room, curt, lamp):
        if o.name not in LLR.objects: LLR.objects.link(o)
log("rooms: 2 shallow rooms, wallpaper, wood floor, gathered curtains, glowing lamps (light-linked, no shadow cost)")

# -------- B21 roof: 3 jagged wind-torn patches (shingle cells of the brick texture) exposing weathered plywood decking
kill(("Shingle_Detach_", "Shingle_Patch_"))
SC = bpy.data.collections.get("P_House_Shingles_Detach") or coll("P_House_Shingles_Detach", "03_Props")
PLY = pbr_mat("Mat_Roof_Plywood_Weathered", os.path.join(ASSET, "tex", "plywood"), "plywood", tint=(0.42, 0.37, 0.31), rough_range=(0.72, 0.95), scale=1.4)
LOOSE = mat("Mat_Shingle_Loose", (0.105, 0.105, 0.115), 0.82)
FELT = mat("Mat_Roof_Felt_Torn", (0.035, 0.034, 0.033), 0.75)
P0, N0 = Vector((0, -0.4, 2.994)), Vector((0, -0.457, 0.889)).normalized()
def zon(x, y): return 2.994 + (y + 0.4) * (4.55 - 2.994) / 3.025
def cell(r, k):
    off = 0.25 if r % 2 == 0 else 0.0; x0 = 0.5 * k - off; return x0, x0 + 0.5, 0.2 * r, 0.2 * r + 0.2
rng = random.Random(41)
def grow(seed, n):
    cl = [seed]; cs = {seed}
    while len(cl) < n:
        r, k = rng.choice(cl); r2 = r + rng.choice((-1, 0, 0, 1));
        xc = (cell(r, k)[0] + cell(r, k)[1]) / 2 + rng.choice((-0.5, -0.25, 0.25, 0.5))
        off = 0.25 if r2 % 2 == 0 else 0.0; k2 = math.floor((xc + off) / 0.5); c2 = (r2, k2); x0, x1, y0, y1 = cell(*c2)
        if c2 not in cs and -3.3 < x0 and x1 < 3.3 and -0.35 < y0 and y1 < 2.55: cl.append(c2); cs.add(c2)
    return cl
clusters = [(grow((9, -4), 14), 1861), (grow((5, 3), 10), 1866), (grow((11, 4), 6), 1871)]
pbm = bmesh.new(); fbm = bmesh.new(); nfly = nflap = 0
for cells, f0 in clusters:
    cs = set(cells)
    for (r, k) in cells:
        x0, x1, y0, y1 = cell(r, k); fs = f0 + rng.randint(0, 9)
        q = [Vector((x, y, zon(x, y))) + N0 * 0.004 for x, y in ((x0 - 0.01, y0 - 0.01), (x1 + 0.01, y0 - 0.01), (x1 + 0.01, y1 + 0.01), (x0 - 0.01, y1 + 0.01))]
        pbm.faces.new([pbm.verts.new(v) for v in q])
        for (ea, eb) in (((x0, y1), (x1, y1)),):                                                 # torn felt strip on upper edge
            if rng.random() < 0.6:
                a_ = Vector((ea[0], ea[1] - 0.03, zon(ea[0], ea[1] - 0.03))) + N0 * 0.006; b_ = Vector((eb[0], eb[1] - 0.03, zon(eb[0], eb[1] - 0.03))) + N0 * 0.006
                c_ = Vector((eb[0], eb[1], zon(*eb))) + N0 * 0.006; d_ = Vector((ea[0], ea[1], zon(*ea))) + N0 * 0.006
                fbm.faces.new([fbm.verts.new(v) for v in (a_, b_, c_, d_)])
        edge = sum(1 for dr in (-1, 0, 1) for dk in (-1, 0, 1) if (r + dr, k + dk) in cs) < 5
        flap = edge and rng.random() < 0.35
        bm = bmesh.new(); ctr = Vector(((x0 + x1) / 2, (y0 + y1) / 2, zon((x0 + x1) / 2, (y0 + y1) / 2)))
        hinge = Vector(((x0 + x1) / 2, y1, zon((x0 + x1) / 2, y1))) if flap else ctr
        for xx in (x0 + 0.006, x1 - 0.006):
            for yy in (y0 + 0.004, y1 - 0.004):
                for dz in (0.002, 0.014): bm.verts.new(Vector((xx, yy, zon(xx, yy))) + N0 * dz - hinge)
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        sh = obj_from_bm(f"SHG_{'Flap' if flap else 'Fly'}_{nfly + nflap:02d}", bm, SC, [LOOSE]); sh.location = hinge
        keep_parent(sh, HD)
        R0 = Vector(sh.rotation_euler); L0 = Vector(sh.location)
        K(sh, "rotation_euler", 1, tuple(R0), ip="CONSTANT"); K(sh, "location", 1, tuple(L0), ip="CONSTANT")
        if flap:
            ax = rng.uniform(0.45, 0.8); nflap += 1
            K(sh, "rotation_euler", fs, tuple(R0), ip="BACK", ease="EASE_OUT"); K(sh, "rotation_euler", fs + 5, tuple(R0 + Vector((-ax, 0, 0))), ip="SINE", ease="EASE_IN_OUT")
            for j in range(4): K(sh, "rotation_euler", fs + 9 + 5 * j, tuple(R0 + Vector((-ax * (0.7 if j % 2 == 0 else 1.0), 0, 0))), ip="SINE", ease="EASE_IN_OUT")
            pf_ = bpy.data.objects.get("SHG_dummy")
        else:
            nfly += 1; fly = L0 + Vector((rng.uniform(9, 15), rng.uniform(1, 4), rng.uniform(13, 18)))
            K(sh, "location", fs, tuple(L0), ip="SINE", ease="EASE_IN"); K(sh, "location", fs + 4, tuple(L0 + Vector((0.06, 0.04, 0.14))), ip="QUAD", ease="EASE_IN")
            K(sh, "location", fs + 30, tuple(fly), ip="CONSTANT")
            K(sh, "rotation_euler", fs + 2, tuple(R0), ip="QUAD", ease="EASE_IN")
            K(sh, "rotation_euler", fs + 30, tuple(R0 + Vector((rng.uniform(4, 9), rng.uniform(-6, 6), rng.uniform(-6, 6)))), ip="CONSTANT")
            K(sh, "scale", 1, (1, 1, 1), ip="CONSTANT"); K(sh, "scale", fs + 30, (1, 1, 1), ip="CONSTANT"); K(sh, "scale", fs + 31, (0, 0, 0), ip="CONSTANT")
patch = obj_from_bm("SHG_Decking_Patches", pbm, SC, [PLY], parent=HD)
felt = obj_from_bm("SHG_Torn_Felt", fbm, SC, [FELT], parent=HD)
for o, f in ((patch, 1862), (felt, 1862)):
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", f, (1, 1, 1), ip="CONSTANT")
log("roof: 3 jagged torn patches,", nfly, "shingles fly,", nflap, "flaps flutter; plywood decking + torn felt from f1862")
