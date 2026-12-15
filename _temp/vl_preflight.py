# ---- PRE-FLIGHT fixes: bite-1 front cut, parked mud-slump sliver, behind-fence horizon (rolling ground, hedges/tree clumps, closer mist)
# 1. pit cutter reaches well past the Y=0 cut face from bite 1 (no lawn/earth sliver survives on the front edge)
cutp = OB["Cutter_Pit"]; n = 0
for v in cutp.data.vertices:
    if v.co.y < cutp.data.vertices[0].co.y + 99 and (cutp.matrix_world @ v.co).y < 0.0: v.co.y = (cutp.matrix_world.inverted() @ Vector((0, -0.6, 0))).y; n += 1
log("Cutter_Pit front verts pushed to y=-0.6:", n)
# 2. mud slumps are parked at x-scale 0.001 all film; their displacement poked a thin dark vertical sliver out of the cut face -> render only f149-200
for nm in ("Mud_Slump_L", "Mud_Slump_R"):
    o = OB[nm]
    for f, v in ((1, True), (149, False), (201, True)): o.hide_render = v; o.keyframe_insert("hide_render", frame=f)
    for fc in fcurves(o):
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
# 3a. rolling far ground (flat at the lawn seam y=14, rising gently with distance)
gf = OB["Ground_Far"]; mw = gf.matrix_world; inv = mw.inverted(); old = gf.data
bm = bmesh.new(); NXg, NYg = 150, 110; rows = []
for j in range(NYg + 1):
    yw = 14.0 + (400.0 - 14.0) * (j / NYg) ** 1.6; row = []
    for i in range(NXg + 1):
        xw = -250 + 500 * i / NXg
        amp = sstep(15.0, 45.0, yw) * 1.6 + sstep(45.0, 160.0, yw) * 3.5
        h = amp * (0.55 * noise.noise(Vector((xw * 0.022, yw * 0.022, 1.7))) + 0.25 * noise.noise(Vector((xw * 0.07, yw * 0.07, 4.2))) + 0.25)
        row.append(bm.verts.new(inv @ Vector((xw, yw, 0.05 + max(h, -0.1)))))
    rows.append(row)
for j in range(NYg):
    for i in range(NXg): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
me = bpy.data.meshes.new("Ground_Far_Rolling"); bm.to_mesh(me); bm.free()
for pl in me.polygons: pl.use_smooth = True
for m in old.materials: me.materials.append(m)
gf.data = me
if old.users == 0: bpy.data.meshes.remove(old)
log("Ground_Far -> rolling terrain", len(me.vertices), "verts (flat at y14, +1.6 m by y45, +5 m far)")
# 3b. hedge rows + taller clumps behind the fence (y 12.5-28) built from scaled linked copies of the real Poly Haven shrub meshes, no shadows
kill(("BG_Hedge",))
shrubs = sorted({OB[f"Bush_0{i}"].data for i in range(1, 9)}, key=lambda m: m.name)
def native_h(me): return max(v.co.z for v in me.vertices) - min(v.co.z for v in me.vertices)
HC_ = coll("P_Yard", "03_Props"); rng = random.Random(88); trunks = [(-10.5, 10.0), (11.0, 12.5)]; nh = 0; x = -46.0
def put(xx, yy, h):
    global nh
    me = rng.choice(shrubs); s = h / native_h(me)
    o = bpy.data.objects.new(f"BG_Hedge_{nh:03d}", me); HC_.objects.link(o); nh += 1
    o.location = (xx, yy, 0.05); o.rotation_euler = (0, 0, rng.uniform(0, 6.283)); o.scale = (s * rng.uniform(0.9, 1.25), s * rng.uniform(0.9, 1.25), s)
    o.visible_shadow = False
while x < 46:
    y = rng.uniform(12.6, 15.5) if rng.random() < 0.55 else rng.uniform(15.5, 28.0)
    if any(math.hypot(x - tx, y - ty) < 2.0 for tx, ty in trunks): x += 1.5; continue
    if rng.random() < 0.65:
        L_ = rng.uniform(2.5, 6.0); h_ = rng.uniform(1.1, 1.9)
        for k in range(int(L_ / 1.4) + 1): put(x + k * 1.4 + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.3, 0.3), h_ * rng.uniform(0.85, 1.15))
        x += L_ + rng.uniform(1.0, 4.0)
    else:
        H = rng.uniform(2.6, 4.2)
        for k in range(rng.randint(2, 3)): put(x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.6, 0.6), H * rng.uniform(0.75, 1.0))
        x += rng.uniform(2.5, 6.0)
for o in [o for o in OB if o.name.startswith("BG_Hedge_")]:
    if o.name not in bpy.data.collections["LL_RimCool_Exclude"].objects: pass
log("behind-fence: replaced dome hedges with", nh, "scaled Poly Haven shrub instances (linked meshes, no shadows)")
# 3c. pull the soft mist transition closer and let it reach the ground gradually (no razor line)
mc = OB["FX_Mist_Card_Near"]; mc.location.y += 30.0 - 48.0
mn = bpy.data.materials["Mat_FX_Mist_Card_Near"].node_tree.nodes
bf = mn["BaseFade"]; bf.inputs[1].default_value, bf.inputs[2].default_value = -0.6, 2.2
mn["Math.001"].inputs[1].default_value = 1.9
log("near mist card y48 -> y30, base fade -0.6..2.2 m, density x1.9")
# 4. light_threshold 0.03 dimmed the B19 radon mist ~1.9 % (not animatable) -> during B19-B20 (f1532-1839) give every non-sun light an explicit
#    influence radius equal to its 0.01-threshold radius (sqrt(max(color)*E_peak/100/0.01); area lights x1.3) -> radon region back to 0.01 brightness
for o in [o for o in OB if o.type == "LIGHT" and o.data.type != "SUN" and not o.data.use_custom_distance]:
    Ld = o.data; emax = 0.0
    for f in range(1532, 1840, 2): sc.frame_set(f); emax = max(emax, Ld.energy)
    Ld.cutoff_distance = max(0.5, math.sqrt(max(Ld.color) * emax * max(Ld.diffuse_factor, Ld.specular_factor, Ld.volume_factor) / 100.0 / 0.01)) * (1.3 if Ld.type == "AREA" else 1.0)
    for f, v in ((1, False), (1531, False), (1532, True), (1839, True), (1840, False)):
        Ld.use_custom_distance = v; Ld.keyframe_insert("use_custom_distance", frame=f)
    for fc in fcurves(Ld):
        if fc.data_path == "use_custom_distance":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
log("radon beats f1532-1839: 0.01-equivalent light reach restored on", len([o for o in OB if o.type == "LIGHT" and o.data.type != "SUN"]), "lights (keyed custom distance)")

# 5. tar: deep jet-black, low specular, mid roughness, no mirror coat, brush/trowel stroke bump
tm = bpy.data.materials["Mat_Tar"]; nt = tm.node_tree; N = nt.nodes; L = nt.links; p = principled(tm)
p.inputs["Base Color"].default_value = (0.02, 0.02, 0.021, 1); p.inputs["Specular IOR Level"].default_value = 0.2
p.inputs["Roughness"].default_value = 0.35; p.inputs["Coat Weight"].default_value = 0.0
for l in list(p.inputs["Roughness"].links): L.remove(l)
if "P_TarStroke" not in N:
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.name = "P_TarStroke"; wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 22.0; wv.inputs["Distortion"].default_value = 9.0; wv.inputs["Detail"].default_value = 4.0; wv.inputs["Detail Scale"].default_value = 2.5
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 140.0; nz.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "FLOAT"; mx.inputs[0].default_value = 0.35; L.new(wv.outputs["Fac"], mx.inputs[2]); L.new(nz.outputs["Fac"], mx.inputs[3])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.32; bp.inputs["Distance"].default_value = 0.004
    L.new(mx.outputs[0], bp.inputs["Height"])
    for l in list(p.inputs["Normal"].links): L.remove(l)
    L.new(bp.outputs[0], p.inputs["Normal"])
    rv = N.new("ShaderNodeMapRange"); rv.inputs[3].default_value, rv.inputs[4].default_value = 0.31, 0.39; L.new(nz.outputs["Fac"], rv.inputs[0]); L.new(rv.outputs[0], p.inputs["Roughness"])
N["P_TarStroke"].inputs["Scale"].default_value = 10.0
bpn = next(n for n in N if n.type == "BUMP"); bpn.inputs["Strength"].default_value = 0.6
outn = next(n for n in N if n.type == "OUTPUT_MATERIAL")
if "P_TarGraze" not in N:   # at the 3/4 grazing angle Fresnel turned any spec into a sky mirror -> fade to matte jet-black at grazing only
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; L.new(bpn.outputs[0], lw.inputs["Normal"])
    gm_ = N.new("ShaderNodeMapRange"); gm_.name = "P_TarGraze"; L.new(lw.outputs["Facing"], gm_.inputs[0])
    gm_.inputs[1].default_value, gm_.inputs[2].default_value, gm_.inputs[3].default_value, gm_.inputs[4].default_value = 0.5, 0.95, 0.0, 0.75
    dfn = N.new("ShaderNodeBsdfDiffuse"); dfn.inputs["Color"].default_value = (0.015, 0.015, 0.016, 1); L.new(bpn.outputs[0], dfn.inputs["Normal"])
    msn = N.new("ShaderNodeMixShader"); L.new(gm_.outputs[0], msn.inputs[0]); L.new(p.outputs[0], msn.inputs[1]); L.new(dfn.outputs[0], msn.inputs[2]); L.new(msn.outputs[0], outn.inputs[0])
log("tar: base 0.02, spec 0.20, rough 0.31-0.39, coat 0, brush-stroke + trowel bump, grazing -> matte jet-black (no sky mirror)")
# 6. old exterior PVC rings above the roofline go with the moved/removed straps
for nm in ("Radon_Strap_Ext_4.6", "Radon_Strap_Ext_3.6"):
    if nm in OB: OB[nm].hide_render = True; OB[nm].hide_viewport = True
log("radon stack straps now at z 1.05 / 2.4 / 3.3 (below roofline); old 3.6 + 4.6 rings hidden")
