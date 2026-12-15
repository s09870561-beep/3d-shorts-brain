# ---- 2. crisp sunny hook -> storm, de-striped lawn, hazier hills, tree silhouettes, backyard fence + shrubs
HOOK_W, HOOK_S = 0.565, 3.88
PAY_LIFT = 1.32          # tuned by luma test (mean ~92-100 at f45, no clipping)
w = sc.world; wt = w.node_tree; WN = wt.nodes; WL = wt.links
# -- sunny sky crossfade (clamped so the HDRI sun spike never becomes a second light), aligned to the sun lamp
if "SkySunny" not in WN:
    env2 = WN.new("ShaderNodeTexEnvironment"); env2.name = "SkySunny"
    env2.image = img(os.path.join(ASSET, "hdri", "kloofendal_48d_partly_cloudy_puresky_2k.hdr"), "Linear Rec.709")
    mp2 = WN.new("ShaderNodeMapping"); mp2.name = "SkySunnyMap"; WL.new(WN["Texture Coordinate"].outputs["Generated"], mp2.inputs[0]); WL.new(mp2.outputs[0], env2.inputs[0])
    clampn = WN.new("ShaderNodeVectorMath"); clampn.operation = "MINIMUM"; clampn.inputs[1].default_value = (6.0, 6.0, 6.0)
    WL.new(env2.outputs["Color"], clampn.inputs[0])
    mix = WN.new("ShaderNodeMix"); mix.name = "SkyMix"; mix.data_type = "RGBA"; mix.inputs[0].default_value = 0.0
    WL.new(WN["StormTint"].outputs[2], mix.inputs[6]); WL.new(clampn.outputs[0], mix.inputs[7]); WL.new(mix.outputs[2], WN["Background"].inputs["Color"])
sunobj = OB["LGT_Sun_Overcast"]; sund = sunobj.data
to_sun = sunobj.matrix_world.to_3x3() @ Vector((0, 0, 1))
phi = (0.5947 - 0.5) * 2 * math.pi; az_hdr = math.atan2(math.sin(phi), -math.cos(phi)); az_sun = math.atan2(to_sun.y, to_sun.x)
WN["SkySunnyMap"].inputs["Rotation"].default_value = (0, 0, az_hdr - az_sun)
w.sun_threshold = 1e6   # no auto-extracted world sun (the lamp is the sun)
def rekey(fc, keys):
    keep = [(k.co[0], k.co[1], k.interpolation, k.easing) for k in fc.keyframe_points if k.co[0] >= 1328]
    while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
    for f, v, ip, ea in keys + [k for k in keep if k[0] < 1847]:
        kp = fc.keyframe_points.insert(f, v); kp.interpolation = ip; kp.easing = ea
    fc.update()
fw = fc_of(wt, 'nodes["Background"].inputs[1].default_value', 0); fs = fc_of(sund, "energy", 0)
rekey(fw, [(1, HOOK_W, "LINEAR", "AUTO"), (90, HOOK_W, "SINE", "EASE_IN_OUT"), (145, 0.198, "LINEAR", "AUTO"),
           (425, 0.198, "SINE", "EASE_IN_OUT"), (490, 0.165, "LINEAR", "AUTO"), (1847, 0.198, "SINE", "EASE_IN_OUT"), (1934, 0.145, "LINEAR", "AUTO"), (1940, 0.145, "SINE", "EASE_IN_OUT"), (1962, 0.145 * PAY_LIFT, "LINEAR", "AUTO")])
rekey(fs, [(1, HOOK_S, "LINEAR", "AUTO"), (90, HOOK_S, "SINE", "EASE_IN_OUT"), (145, 0.887, "LINEAR", "AUTO"),
           (425, 0.887, "SINE", "EASE_IN_OUT"), (490, 0.74, "LINEAR", "AUTO"), (1847, 0.887, "SINE", "EASE_IN_OUT"), (1934, 0.62, "LINEAR", "AUTO"), (1940, 0.62, "SINE", "EASE_IN_OUT"), (1962, 0.62 * PAY_LIFT, "LINEAR", "AUTO")])
fix = {1328: (0.165, 0.74)}
for fc, idx in ((fw, 0), (fs, 1)):
    for k in fc.keyframe_points:
        if round(k.co[0]) in fix: k.co[1] = fix[round(k.co[0])][idx]
    fc.update()
K(wt, 'nodes["SkyMix"].inputs[0].default_value', 1, 1.0, ip="LINEAR"); K(wt, 'nodes["SkyMix"].inputs[0].default_value', 90, 1.0, ip="SINE", ease="EASE_IN_OUT")
K(wt, 'nodes["SkyMix"].inputs[0].default_value', 145, 0.0, ip="CONSTANT")
WARM = (1.0, 0.855, 0.72)            # ~4800 K
K(sund, "color", 1, WARM, ip="LINEAR"); K(sund, "color", 90, WARM, ip="SINE", ease="EASE_IN_OUT"); K(sund, "color", 145, (1.0, 1.0, 1.0), ip="CONSTANT")
K(sund, "angle", 1, 0.012, ip="LINEAR"); K(sund, "angle", 90, 0.012, ip="SINE", ease="EASE_IN_OUT"); K(sund, "angle", 145, 0.105, ip="CONSTANT")
log("sunny hook: HDRI", HOOK_W, "sun", HOOK_S, "4800K angle 0.7deg -> storm by f145; deepen f425-490 and f1847-1934")

# -- lawn: 3-sample detile + multi-scale colour/roughness patches (kills mowing stripes)
def lawn_fix(m, far):
    nt = m.node_tree; N = nt.nodes; L = nt.links
    if "P_Detile" in N: return
    tc = N["Texture Coordinate"]; t0 = N["Image Texture"]; mr = N["Map Range"]
    samples = [t0]
    for k, (scl, rot) in enumerate(((0.37, 0.58), (0.23, 1.24))):
        mpk = N.new("ShaderNodeMapping"); mpk.inputs["Scale"].default_value = (scl, scl, scl); mpk.inputs["Rotation"].default_value = (0, 0, rot)
        mpk.inputs["Location"].default_value = (3.7 * (k + 1), 1.9 * (k + 1), 0); L.new(tc.outputs["Object"], mpk.inputs[0])
        tk = N.new("ShaderNodeTexImage"); tk.image = t0.image; tk.interpolation = t0.interpolation; L.new(mpk.outputs[0], tk.inputs[0]); samples.append(tk)
    acc = samples[0].outputs["Color"]
    for k, tk in enumerate(samples[1:]):
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.09 + 0.05 * k; nz.inputs["Detail"].default_value = 2
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        mk = N.new("ShaderNodeMapRange"); mk.inputs[1].default_value, mk.inputs[2].default_value = 0.35, 0.65
        mk.inputs[3].default_value, mk.inputs[4].default_value = 0.15, 0.85; L.new(nz.outputs["Fac"], mk.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mk.outputs[0], mx.inputs[0]); L.new(acc, mx.inputs[6]); L.new(tk.outputs["Color"], mx.inputs[7])
        acc = mx.outputs[2]
    vin = next(s for s in mr.inputs if s.name == "Vector" and s.enabled)
    for l in list(vin.links): L.remove(l)
    L.new(acc, vin)
    det = N.new("ShaderNodeValue"); det.name = "P_Detile"
    # patches after the tint
    lt = N["LawnTint"]; p = principled(m); geo = N.new("ShaderNodeNewGeometry")
    big = N.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.035; big.inputs["Detail"].default_value = 3; L.new(geo.outputs["Position"], big.inputs["Vector"])
    mid = N.new("ShaderNodeTexNoise"); mid.inputs["Scale"].default_value = 0.45; mid.inputs["Detail"].default_value = 4; L.new(geo.outputs["Position"], mid.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB"); L.new(big.outputs["Fac"], rp.inputs[0])
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.35, (0.78, 0.86, 0.74, 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.68, (1.12, 1.06, 0.78, 1)
    mm = N.new("ShaderNodeMapRange"); mm.inputs[1].default_value, mm.inputs[2].default_value, mm.inputs[3].default_value, mm.inputs[4].default_value = 0.3, 0.7, 0.9, 1.1
    L.new(mid.outputs["Fac"], mm.inputs[0])
    m1 = N.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"; m1.inputs[0].default_value = 1.0
    L.new(lt.outputs[2], m1.inputs[6]); L.new(rp.outputs[0], m1.inputs[7])
    m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = 1.0
    L.new(m1.outputs[2], m2.inputs[6]); L.new(mm.outputs[0], m2.inputs[7]); L.new(m2.outputs[2], p.inputs["Base Color"])
    if far:
        nmn = next((n for n in N if n.type == "NORMAL_MAP"), None)
        if nmn: nmn.inputs["Strength"].default_value = 0.25
        rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value, rr.inputs[4].default_value = 0.8, 1.0; L.new(big.outputs["Fac"], rr.inputs[0])
        for l in list(p.inputs["Roughness"].links): L.remove(l)
        L.new(rr.outputs[0], p.inputs["Roughness"])
for mn, far in (("Mat_Lawn_PH", False), ("Mat_Lawn_Far", True)): lawn_fix(bpy.data.materials[mn], far)
log("lawn detiled + patch breakup")

# -- deeper atmosphere on the backdrop: hazier, graded hills/treeline + stronger mist
def graded(mn, top, bot, z0, z1, nscale):
    m = bpy.data.materials[mn]; nt = m.node_tree; N = nt.nodes; L = nt.links; p = principled(m)
    if "P_Grade" in N: return
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    g = N.new("ShaderNodeMapRange"); g.name = "P_Grade"; g.inputs[1].default_value, g.inputs[2].default_value = z0, z1; L.new(sep.outputs["Z"], g.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 5; L.new(geo.outputs["Position"], nz.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.use_clamp = True; ad.inputs[1].default_value = 0.35
    L.new(nz.outputs["Fac"], ad.inputs[0]); L.new(g.outputs[0], ad.inputs[2])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*bot, 1); mx.inputs[7].default_value = (*top, 1)
    L.new(ad.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 1.0
graded("Mat_BG_Hills_Far", (0.2, 0.22, 0.26), (0.3, 0.33, 0.38), -2, 12, 0.03)
graded("Mat_BG_Treeline_Near", (0.09, 0.115, 0.115), (0.2, 0.23, 0.26), -1, 6, 0.12)
for mn, k in (("Mat_FX_Mist_Card_Near", 2.3), ("Mat_FX_Mist_Card_Far", 2.2)):
    bpy.data.materials[mn].node_tree.nodes["Math.001"].inputs[1].default_value = k
# -- varied tree-line silhouettes: two matte layers (rounded crowns + conifer spikes) behind the near mist card
kill(("BG_TreeSil",))
def crown(x, rng_, feats):
    h = 0.0
    for cx, w_, hh, kind in feats:
        d = abs(x - cx) / w_
        if d < 1: h = max(h, hh * (math.sqrt(1 - d * d) if kind == 0 else (1 - d)))
    return h
for li, (yy, base_h, top_h, step, seed, hz) in enumerate(((52.0, 3.2, 4.3, 0.12, 3, 0.0), (75.0, 3.8, 4.8, 0.15, 9, 1.0))):
    rng = random.Random(seed); feats = []; x = -130.0
    while x < 130:
        kind = 0; w_ = rng.uniform(2.2, 4.2)
        feats.append((x, w_, rng.uniform(base_h + 0.5, top_h), kind)); x += rng.uniform(1.2, 2.6)
    bm = bmesh.new(); xs = [-130 + step * i for i in range(int(260 / step) + 1)]; prev = None
    for xv in xs:
        hv = max(base_h, crown(xv, rng, feats)) + noise.noise(Vector((xv * 0.9, li * 7.0, 0))) * 0.22 + noise.noise(Vector((xv * 2.4, li * 3.0, 1.0))) * 0.06
        b0 = bm.verts.new((xv, yy, -3.0)); t0 = bm.verts.new((xv, yy, hv))
        if prev: bm.faces.new((prev[0], b0, t0, prev[1]))
        prev = (b0, t0)
    tm = bpy.data.materials["Mat_BG_Treeline_Near"].copy(); tm.name = f"Mat_BG_TreeSil_{li}"
    pt = principled(tm); g = tm.node_tree.nodes["P_Grade"]; g.inputs[1].default_value, g.inputs[2].default_value = -1, top_h
    mx = next(n for n in tm.node_tree.nodes if n.type == "MIX" and n.data_type == "RGBA")
    mx.inputs[7].default_value = (0.15 + 0.06 * hz, 0.175 + 0.06 * hz, 0.19 + 0.07 * hz, 1); mx.inputs[6].default_value = (0.2 + 0.04 * hz, 0.23 + 0.04 * hz, 0.27 + 0.04 * hz, 1)
    o = obj_from_bm(f"BG_TreeSil_{li}", bm, bpy.data.collections["01_Terrain"], [tm]); o.visible_shadow = False
log("tree-line silhouette layers y52 / y75")

# -- weathered wooden privacy fence at y=11.2 (dog-ear boards, rails, posts) + shrubs along it
kill(("Yard_Fence", "Yard_Shrub_"))
fc_ = coll("P_Yard", "03_Props"); FY = 11.2; bm = bmesh.new(); tl = bm.faces.layers.float.new("board_tint")
rng = random.Random(11); x = -15.85
while x < 15.8:
    bw = 0.14; h = 1.8 + rng.uniform(-0.015, 0.015); lean = rng.uniform(-0.006, 0.006); tint = rng.uniform(0.72, 1.12)
    x0, x1 = x, x + bw; y0, y1 = FY, FY + 0.018; xm = (x0 + x1) / 2
    prof = [(x0, 0.02), (x1, 0.02), (x1, h - 0.05), (xm, h), (x0, h - 0.05)]
    fv = [bm.verts.new((px + lean * pz, y0, pz)) for px, pz in prof]; bv = [bm.verts.new((px + lean * pz, y1, pz)) for px, pz in prof]
    faces = [bm.faces.new(list(reversed(fv))), bm.faces.new(bv)]
    for i in range(5): faces.append(bm.faces.new((fv[i], fv[(i + 1) % 5], bv[(i + 1) % 5], bv[i])))
    for f in faces: f[tl] = tint
    x += bw + rng.uniform(0.008, 0.016)
for z in (0.35, 1.45):
    for f in bm_box(bm, -15.9, 15.9, FY + 0.018, FY + 0.058, z, z + 0.09): pass
px = -15.8
while px <= 15.9:
    bm_box(bm, px - 0.045, px + 0.045, FY + 0.058, FY + 0.148, 0.0, 1.88); px += 2.4
for f in bm.faces:
    if f[tl] == 0.0: f[tl] = 0.85
fm = pbr_mat("Mat_Fence_Weathered", os.path.join(ASSET, "tex", "weathered_planks"), "weathered_planks", rough_range=(0.7, 0.95), scale=0.6)
nt = fm.node_tree; N = nt.nodes; L = nt.links; pf = principled(fm)
at = N.new("ShaderNodeAttribute"); at.attribute_type = "GEOMETRY"; at.attribute_name = "board_tint"
src = pf.inputs["Base Color"].links[0].from_socket
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
L.new(src, mx.inputs[6]); L.new(at.outputs["Fac"], mx.inputs[7]); L.new(mx.outputs[2], pf.inputs["Base Color"])
fence = obj_from_bm("Yard_Fence", bm, fc_, [fm])
bpy.context.view_layer.update()
rng = random.Random(5); bsrc = [OB[f"Bush_0{i}"] for i in range(1, 9)]
for i, (xx, yy) in enumerate([(-14.2, 10.5), (-12.6, 10.3), (-8.1, 10.6), (-6.4, 10.35), (-2.2, 10.5), (1.6, 10.4), (6.3, 10.55), (8.4, 10.3), (13.1, 10.5), (14.8, 10.4), (-4.4, 10.6), (4.2, 10.45)]):
    sb = rng.choice(bsrc); o = bpy.data.objects.new(f"Yard_Shrub_{i:02d}", sb.data); fc_.objects.link(o)
    s = sb.scale[0] * rng.uniform(1.0, 1.45); o.scale = (s, s, s * rng.uniform(0.9, 1.25)); o.location = (xx, yy, 0.06); o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
log("fence boards+rails+posts", len(fence.data.polygons), "faces; 12 shrubs along fence")
