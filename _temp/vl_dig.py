# ---- DIG FX: B01 stepped scoop bites + erupting clods/turf + growing spoil mound + sunlit dust; B11 sump chunks + puff
kill(("DIG_",))
DG = coll("P_DigFX", "05_FX")
rng = random.Random(2024)
cam_ob = sc.camera
# -------- 1. stepped pit cutter: 3 punchy bites with ease-out settles (full depth by f26, "hole" lands f24)
cut = OB["Cutter_Pit"]; drop_fc(cut, "scale")
K(cut, "scale", 1, (1, 1, 0.001), ip="CONSTANT"); K(cut, "scale", 6, (1, 1, 0.001), ip="BACK", ease="EASE_OUT")
K(cut, "scale", 11, (1, 1, 0.30), ip="LINEAR"); K(cut, "scale", 12, (1, 1, 0.30), ip="BACK", ease="EASE_OUT")
K(cut, "scale", 18, (1, 1, 0.67), ip="LINEAR"); K(cut, "scale", 19, (1, 1, 0.67), ip="QUART", ease="EASE_OUT")
K(cut, "scale", 26, (1, 1, 1.0), ip="CONSTANT")
apply_interp()
for fc in fcurves(cut):
    for k in fc.keyframe_points:
        if k.interpolation == "BACK": k.back = 0.7
    fc.update()
fcz = fc_of(cut, "scale", 2)
def floor_z(t): return 0.3 - 3.2 * max(0.02, fcz.evaluate(t))
log("pit cutter: bites f6-11 (0.30) f12-18 (0.67) f19-26 (1.0) | floor z @f11/18/26:", round(floor_z(11), 2), round(floor_z(18), 2), round(floor_z(26), 2))

# -------- materials
def dirt_mat():
    m = bpy.data.materials.get("Mat_Dirt_Dry") or bpy.data.materials.new("Mat_Dirt_Dry"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], out.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5; nz.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], rp.inputs[0]); e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.38, (0.085, 0.056, 0.036, 1); e[1].position, e[1].color = 0.66, (0.31, 0.2, 0.11, 1)
    L.new(rp.outputs[0], p.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value, rr.inputs[4].default_value = 0.82, 0.95; L.new(nz.outputs["Fac"], rr.inputs[0]); L.new(rr.outputs[0], p.inputs["Roughness"])
    fn = N.new("ShaderNodeTexNoise"); fn.inputs["Scale"].default_value = 40; fn.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], fn.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.01; L.new(fn.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Specular IOR Level"].default_value = 0.35
    return m
DIRT = dirt_mat()
TURF = mat("Mat_Turf_Top", (0.12, 0.2, 0.055), 0.9, spec=0.3)
GRAVEL = bpy.data.materials["Mat_Gravel_Wet"]; WETCLAY = bpy.data.materials["Mat_Mud_Wet"]
def chunk_bm(sx, sy, sz, seed, cuts=(3, 5), sub=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); s = Vector((seed, seed * 1.7, seed * 0.3))
    for v in bm.verts:
        n = v.co.normalized(); v.co = n * (1 + 0.36 * noise.noise(n * 1.1 + s) + 0.15 * abs(noise.noise(n * 3.3 + s)) + 0.06 * noise.noise(n * 7 + s))
    for f in bm.faces: f.smooth = True
    for _ in range(rng.randint(*cuts)):
        no = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * rng.uniform(0.45, 0.8), plane_no=no, clear_outer=True)
        cutk = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cutk:
            for f in bmesh.ops.holes_fill(bm, edges=cutk, sides=0)["faces"]: f.smooth = False
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return bm

# -------- 2. spoil mound on the left-rear lawn (in frame for the whole hook), grows f12-34, clears f1160-1185
MC, MRX, MRY, MH = Vector((-4.4, 8.1, 0.06)), 1.8, 1.5, 1.0
def mound_h(x, y):
    r2 = ((x - MC.x) / MRX) ** 2 + ((y - MC.y) / MRY) ** 2
    if r2 >= 1: return 0.0
    base = MH * (1 - r2) ** 1.25
    return max(0.0, base * (1 + 0.22 * noise.noise(Vector((x * 0.9, y * 0.9, 3.3)))) + 0.06 * noise.noise(Vector((x * 4, y * 4, 1.1))) * (1 - r2))
bm = bmesh.new(); NX, NY = 46, 40; grid = []
for j in range(NY + 1):
    row = []
    for i in range(NX + 1):
        x = MC.x - MRX * 1.08 + 2 * MRX * 1.08 * i / NX; y = MC.y - MRY * 1.08 + 2 * MRY * 1.08 * j / NY
        row.append(bm.verts.new((x - MC.x, y - MC.y, mound_h(x, y) - 0.012)))
    grid.append(row)
for j in range(NY):
    for i in range(NX):
        q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
        if max(v.co.z for v in q) > -0.01: bm.faces.new(q)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
mound = obj_from_bm("DIG_SpoilMound", bm, DG, [DIRT], smooth=True); mound.location = MC
K(mound, "hide_render", 1, True, ip="CONSTANT"); K(mound, "hide_render", 12, False, ip="CONSTANT"); K(mound, "hide_render", 1186, True, ip="CONSTANT")
K(mound, "scale", 1, (0.35, 0.35, 0.0), ip="CONSTANT"); K(mound, "scale", 12, (0.35, 0.35, 0.0), ip="SINE", ease="EASE_IN_OUT")
K(mound, "scale", 34, (1, 1, 1), ip="CONSTANT"); K(mound, "scale", 1160, (1, 1, 1), ip="SINE", ease="EASE_IN_OUT"); K(mound, "scale", 1185, (1.04, 1.04, 0.0), ip="CONSTANT")
apply_interp()
msz = fc_of(mound, "scale", 2); msx = fc_of(mound, "scale", 0)
def surf(x, y, t):
    k = max(msx.evaluate(t), 0.05); return MC.z + mound_h(MC.x + (x - MC.x) / k, MC.y + (y - MC.y) / k) * msz.evaluate(t)

# -------- 3. 28 jagged clods + 5 turf chunks on parabolic arcs out of the pit, tumbling; landed ones ride the growing mound
bites = [(7, 11, 9, True), (12, 18, 11, False), (19, 26, 13, False)]
n = 0
for b0, b1, cnt, turf_bite in bites:
    for k in range(cnt):
        t0 = rng.randint(b0, b1); dur = rng.randint(9, 13); t1 = min(t0 + dur, 36); dur = t1 - t0
        is_turf = turf_bite and k < 5
        if is_turf: sx, sy, sz = rng.uniform(0.13, 0.17), rng.uniform(0.1, 0.13), rng.uniform(0.035, 0.05)
        else:
            r = rng.choice((rng.uniform(0.05, 0.09), rng.uniform(0.08, 0.14), rng.uniform(0.12, 0.2)))
            sx, sy, sz = r * rng.uniform(1.0, 1.3), r * rng.uniform(0.8, 1.1), r * rng.uniform(0.6, 0.85)
        bm = chunk_bm(sx, sy, sz, rng.uniform(0, 60), cuts=(1, 2) if is_turf else (3, 5))
        if is_turf:
            for f in bm.faces: f.material_index = 1 if f.normal.z > 0.45 else 0
        o = obj_from_bm(f"DIG_{'Turf' if is_turf else 'Clod'}_{n:02d}", bm, DG, [DIRT, TURF]); n += 1
        p0 = Vector((rng.uniform(-3.1, 3.1), rng.uniform(0.9, 5.1), floor_z(t0) + 0.12))
        if rng.random() < 0.8:
            a = rng.uniform(0, 6.283); rr_ = math.sqrt(rng.random()) * 0.8 * msx.evaluate(t1); x1, y1 = MC.x + MRX * rr_ * math.cos(a), MC.y + MRY * rr_ * math.sin(a)
            on_mound = True; z1 = surf(x1, y1, t1) + sz * 0.45
        else:
            x1, y1 = rng.uniform(-3.6, 0.2), rng.uniform(6.05, 6.7); on_mound = False; z1 = 0.06 + sz * 0.55
        p1 = Vector((x1, y1, z1)); apex = max(p0.z, p1.z) + rng.uniform(1.3, 2.7); hx = apex - (p0.z + p1.z) / 2
        r0 = Vector((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)))
        spin = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized() * rng.uniform(0.5, 0.95)
        K(o, "hide_render", 1, True, ip="CONSTANT"); K(o, "hide_render", t0 - 1, False, ip="CONSTANT"); K(o, "hide_render", 1186, True, ip="CONSTANT")
        K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", t0 - 1, (0.2, 0.2, 0.2), ip="QUAD", ease="EASE_OUT"); K(o, "scale", t0 + 1, (1, 1, 1), ip="CONSTANT")
        for t in range(t0, t1 + 1):
            s = (t - t0) / dur; pos = p0.lerp(p1, s); pos.z = (1 - s) * p0.z + s * p1.z + 4 * hx * s * (1 - s)
            K(o, "location", t, tuple(pos), ip="LINEAR"); K(o, "rotation_euler", t, tuple(r0 + spin * (t - t0)), ip="LINEAR")
        K(o, "location", 1, tuple(p0), ip="CONSTANT")
        rest = r0 + spin * dur
        K(o, "location", t1 + 2, tuple(p1 + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0.07))), ip="QUAD", ease="EASE_IN")
        K(o, "rotation_euler", t1 + 4, tuple(rest + spin * 1.5), ip="CONSTANT")
        last = t1 + 4
        if on_mound:
            for t in range(t1 + 4, 35, 2):
                K(o, "location", t, (x1, y1, surf(x1, y1, t) + sz * 0.45 - 0.01), ip="LINEAR"); last = t
            K(o, "location", 36, (x1, y1, surf(x1, y1, 34) + sz * 0.4), ip="CONSTANT")
        else:
            K(o, "location", t1 + 4, (x1, y1, z1 - 0.01), ip="CONSTANT")
        zrest = (surf(x1, y1, 34) if on_mound else 0.06) + sz * 0.4
        K(o, "location", 1160, (x1, y1, zrest), ip="SINE", ease="EASE_IN_OUT"); K(o, "location", 1185, (x1, y1, 0.0), ip="CONSTANT")
        K(o, "scale", 1160, (1, 1, 1), ip="SINE", ease="EASE_IN_OUT"); K(o, "scale", 1185, (0, 0, 0), ip="CONSTANT")
log("dig chunks:", n, "(5 turf) launched f7-26, landed by f36, parabolic + tumbling; mound", tuple(round(v, 2) for v in MC), "grows f12-34")

# -------- 4. soft sunlit tan dust: billboard cards (radial x noise alpha, no hard edges), f10-52, gone by f62
dm = bpy.data.materials.get("Mat_Dust_Dig") or bpy.data.materials.new("Mat_Dust_Dig"); dm.use_nodes = True
nt = dm.node_tree; N = nt.nodes; L = nt.links; N.clear()
out = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], out.inputs[0])
p.inputs["Base Color"].default_value = (0.62, 0.52, 0.38, 1); p.inputs["Roughness"].default_value = 1.0; p.inputs["Specular IOR Level"].default_value = 0.0
tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo")
sub_ = N.new("ShaderNodeVectorMath"); sub_.operation = "SUBTRACT"; sub_.inputs[1].default_value = (0.5, 0.5, 0.5); L.new(tc.outputs["Generated"], sub_.inputs[0])
ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(sub_.outputs[0], ln.inputs[0])
rad = N.new("ShaderNodeMapRange"); rad.interpolation_type = "SMOOTHSTEP"; rad.inputs[1].default_value, rad.inputs[2].default_value, rad.inputs[3].default_value, rad.inputs[4].default_value = 0.5, 0.08, 0.0, 1.0
L.new(ln.outputs["Value"], rad.inputs[0])
nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 4
L.new(tc.outputs["Generated"], nz.inputs["Vector"]); L.new(oi.outputs["Random"], nz.inputs["W"])
nm_ = N.new("ShaderNodeMapRange"); nm_.inputs[1].default_value, nm_.inputs[2].default_value = 0.35, 0.75; L.new(nz.outputs["Fac"], nm_.inputs[0])
m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(rad.outputs[0], m1.inputs[0]); L.new(nm_.outputs[0], m1.inputs[1])
m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.use_clamp = True; L.new(m1.outputs[0], m2.inputs[0]); L.new(oi.outputs["Alpha"], m2.inputs[1])
em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.66, 0.56, 0.42, 1); em.inputs["Strength"].default_value = 0.9   # unlit sunlit-tan (same look, ~1/3 the cost)
tr = N.new("ShaderNodeBsdfTransparent"); mxs = N.new("ShaderNodeMixShader")
L.new(m2.outputs[0], mxs.inputs[0]); L.new(tr.outputs[0], mxs.inputs[1]); L.new(em.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], out.inputs[0])
N.remove(p); dm.surface_render_method = "BLENDED"
def dust_card(name, loc, size, f0, f_peak, f_end, peak, rise, grow):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    for v in bm.verts: v.co = Vector((v.co.x, 0, v.co.y))
    o = obj_from_bm(name, bm, DG, [dm]); o.location = loc; o.visible_shadow = False
    c = o.constraints.new("TRACK_TO"); c.target = cam_ob; c.track_axis = "TRACK_NEGATIVE_Y"; c.up_axis = "UP_Z"
    K(o, "hide_render", 1, True, ip="CONSTANT"); K(o, "hide_render", f0, False, ip="CONSTANT"); K(o, "hide_render", f_end + 1, True, ip="CONSTANT")
    K(o, "color", 1, (1, 1, 1, 0), ip="CONSTANT"); K(o, "color", f0, (1, 1, 1, 0), ip="SINE", ease="EASE_OUT"); K(o, "color", f_peak, (1, 1, 1, peak), ip="SINE", ease="EASE_IN_OUT")
    K(o, "color", f_end, (1, 1, 1, 0), ip="CONSTANT")
    K(o, "location", f0, tuple(loc), ip="QUAD", ease="EASE_OUT"); K(o, "location", f_end, tuple(Vector(loc) + Vector((rng.uniform(-0.3, 0.3), 0.3, rise))), ip="CONSTANT")
    K(o, "scale", f0, (0.55, 0.55, 0.55), ip="QUAD", ease="EASE_OUT"); K(o, "scale", f_end, (grow, grow, grow), ip="CONSTANT")
    return o
for i in range(7):
    f0 = 10 + i * 4 + rng.randint(0, 2); f_end = min(f0 + rng.randint(18, 24), 62); f_pk = f0 + rng.randint(5, 8)
    side = rng.random()
    if side < 0.5: loc = (rng.uniform(-3.4, 3.4), rng.uniform(5.3, 6.1), rng.uniform(0.1, 0.5))
    elif side < 0.75: loc = (rng.uniform(-4.1, -3.6), rng.uniform(1.0, 5.5), rng.uniform(0.1, 0.5))
    else: loc = (rng.uniform(-2.5, 2.5), rng.uniform(1.5, 4.5), floor_z(f0) + 0.6)
    dust_card(f"DIG_Dust_{i:02d}", loc, rng.uniform(2.0, 3.0), f0, f_pk, f_end, rng.uniform(0.22, 0.34), rng.uniform(0.7, 1.3), rng.uniform(1.5, 1.9))
log("dig dust: 7 soft unlit billboard cards f10-52, all faded by f62")

# -------- 5. B11 sump dig: 11 wet clay / gravel chunks pop out over f958-974 + tiny puff
fsz = fc_of(OB["Cutter_SumpPit"], "scale", 2)
for i in range(11):
    t0 = 958 + int(i * 1.4) + rng.randint(0, 1); dur = rng.randint(6, 9); t1 = t0 + dur
    r = rng.uniform(0.018, 0.045); gravel = i % 3 == 0
    bm = chunk_bm(r * 1.2, r, r * 0.8, rng.uniform(0, 60), cuts=(2, 4), sub=1 if gravel else 2)
    o = obj_from_bm(f"DIG_SumpChunk_{i:02d}", bm, DG, [GRAVEL if gravel else WETCLAY])
    depth = -2.45 - 0.75 * max(0.05, fsz.evaluate(t0))
    p0 = Vector((2.45 + rng.uniform(-0.2, 0.2), rng.uniform(0.08, 0.28), depth + 0.05))
    p1 = Vector((rng.uniform(2.0, 2.95), rng.uniform(0.42, 0.95), -2.5 + r * 0.5)); hx = rng.uniform(0.28, 0.55)
    r0 = Vector((rng.uniform(0, 6.28),) * 3); spin = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.7
    K(o, "hide_render", 1, True, ip="CONSTANT"); K(o, "hide_render", t0 - 1, False, ip="CONSTANT"); K(o, "hide_render", 1035, True, ip="CONSTANT")
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", t0 - 1, (0.3, 0.3, 0.3), ip="QUAD", ease="EASE_OUT"); K(o, "scale", t0 + 1, (1, 1, 1), ip="CONSTANT")
    for t in range(t0, t1 + 1):
        s = (t - t0) / dur; pos = p0.lerp(p1, s); pos.z = (1 - s) * p0.z + s * p1.z + 4 * hx * s * (1 - s)
        K(o, "location", t, tuple(pos), ip="LINEAR"); K(o, "rotation_euler", t, tuple(r0 + spin * (t - t0)), ip="LINEAR")
    K(o, "location", 1, tuple(p0), ip="CONSTANT"); K(o, "location", t1 + 2, tuple(p1 + Vector((0, 0, 0.012))), ip="QUAD", ease="EASE_IN")
    K(o, "location", t1 + 4, tuple(p1), ip="CONSTANT")
    K(o, "scale", 1028, (1, 1, 1), ip="QUAD", ease="EASE_IN"); K(o, "scale", 1034, (0, 0, 0), ip="CONSTANT")
for i, (dx, f0) in enumerate(((-0.05, 958), (0.08, 963))):
    dust_card(f"DIG_SumpPuff_{i}", (2.45 + dx, 0.18, -2.42), 0.65, f0, f0 + 5, f0 + 22, 0.2, 0.35, 1.6)
apply_interp()
for o in [o for o in OB if o.name.startswith("DIG_")]:
    for fc in fcurves(o):
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
sc.frame_set(1); v1 = [o.name for o in OB if o.name.startswith("DIG_") and not o.hide_render and max(o.scale) > 1e-4]
sc.frame_set(2200); v2 = [o.name for o in OB if o.name.startswith("DIG_") and not o.hide_render and max(o.scale) > 1e-4]
log("sump: 11 chunks f958-974 (cleared f1028-1034) + 2 puffs | visible DIG objects at f1:", len(v1), " f2200:", len(v2))

# frame-1 cleanliness: LGT_Interior_Rim_Cool (5.6 m area light at the pit's front edge, meant for the basement interior) washed the
# undug lawn strip above it bright green on f1-6 under the hook -> light-link it to EXCLUDE the lawn surfaces + grass (interior rim untouched)
irl = OB["LGT_Interior_Rim_Cool"]
cx_ = bpy.data.collections.get("LL_InteriorRim_Exclude") or bpy.data.collections.new("LL_InteriorRim_Exclude")
exo = [o for o in OB if o.name in ("Lawn_Top", "Ground_Far", "Ground_Far_Sides_L", "Ground_Far_Sides_R", "Grass_Lip_Strip") or o.name.startswith(("Lawn_Backfill", "Grass_Clump_"))]
for o in exo:
    if o.name not in cx_.objects: cx_.objects.link(o)
irl.light_linking.receiver_collection = cx_
for co in cx_.collection_objects: co.light_linking.link_state = "EXCLUDE"
log("interior rim light excludes", len(exo), "lawn/grass objects (f1 strip fix)")
