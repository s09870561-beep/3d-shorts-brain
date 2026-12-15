import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise
from bpy_extras.anim_utils import action_get_channelbag_for_slot
def log(*a): print("P5|", *a, flush=True)
sc = bpy.context.scene
def principled(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def fcurve(idb, path, idx=0, create=False):
    ad = idb.animation_data
    if create and (not ad or not ad.action):
        idb.keyframe_insert(path, index=idx, frame=1); ad = idb.animation_data
    cb = action_get_channelbag_for_slot(ad.action, ad.action_slot)
    fc = next((f for f in cb.fcurves if f.data_path == path and f.array_index == idx), None)
    if fc is None and create: fc = cb.fcurves.new(path, index=idx)
    return fc
def setkey(fc, f, v, ip=None, ease=None):
    k = next((k for k in fc.keyframe_points if abs(k.co[0] - f) < 0.5), None)
    if k is None: k = fc.keyframe_points.insert(f, v)
    k.co[1] = v
    if ip: k.interpolation = ip
    if ease: k.easing = ease
    return k
def K(obj, path, f, vals, ip="BEZIER", ease="AUTO"):
    for i, v in enumerate(vals):
        fc = fcurve(obj, path, i, create=True); setkey(fc, f, v, ip, ease)
def wipe_anim(obj):
    if obj.animation_data: obj.animation_data_clear()

# ---------------------------------------------------------------- 1. brighter hook
w = sc.world.node_tree; sun = bpy.data.objects["LGT_Sun_Overcast"].data
fw = fcurve(w, 'nodes["Background"].inputs[1].default_value'); fs = fcurve(sun, "energy")
HOOK_W, HOOK_S, STORM_W, STORM_S, DEEP_W, DEEP_S = 0.42, 1.20, 0.198, 0.887, 0.165, 0.74
for fc, hk, st, dp in ((fw, HOOK_W, STORM_W, DEEP_W), (fs, HOOK_S, STORM_S, DEEP_S)):
    setkey(fc, 1, hk, "LINEAR"); setkey(fc, 90, hk, "SINE", "EASE_IN_OUT")
    setkey(fc, 140, st, "LINEAR"); setkey(fc, 425, st, "SINE", "EASE_IN_OUT")
    setkey(fc, 490, dp, "LINEAR"); setkey(fc, 1328, dp)  # 1340+ (storm dip / night / basement) untouched
    fc.update()
    log("light keys", fc.data_path, [(int(k.co[0]), round(k.co[1], 3)) for k in fc.keyframe_points])

# ---------------------------------------------------------------- 3. messy mud slumps
def tex(name, typ, **kw):
    t = bpy.data.textures.get(name) or bpy.data.textures.new(name, typ)
    for k, v in kw.items(): setattr(t, k, v)
    return t
for side in ("L", "R"):
    o = bpy.data.objects["Mud_Slump_" + side]; me = o.data
    vg = o.vertex_groups.get("MudDisp") or o.vertex_groups.new(name="MudDisp")
    for v in me.vertices:
        wgt = sstep(-1.0, -0.62, v.co.z) * sstep(0.04, 0.32, abs(v.co.x))
        vg.add([v.index], wgt, "REPLACE")
    for p in me.polygons: p.use_smooth = True
    for md in list(o.modifiers):
        if md.name.startswith("P5_"): o.modifiers.remove(md)
    sub = o.modifiers.new("P5_Sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 2; sub.render_levels = 2
    s = 1.0 if side == "L" else 1.17
    for nm, typ, sz, st, mid, extra in (("Big", "CLOUDS", 0.55 * s, 0.34, 0.5, {"noise_depth": 2}),
                                       ("Chunk", "VORONOI", 0.22 * s, 0.16, 0.35, {}),
                                       ("Fine", "CLOUDS", 0.06 * s, 0.035, 0.5, {"noise_depth": 1})):
        t = tex(f"TX_Mud_{nm}_{side}", typ, noise_scale=sz, **extra)
        d = o.modifiers.new("P5_Disp" + nm, "DISPLACE"); d.texture = t; d.strength = st; d.mid_level = mid
        d.direction = "NORMAL"; d.texture_coords = "LOCAL"; d.vertex_group = "MudDisp"
    log("mud slump", o.name, [m.name for m in o.modifiers])

def clod_mat():
    m = bpy.data.materials.get("Mat_Mud_Clod") or bpy.data.materials.new("Mat_Mud_Clod")
    m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], out.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0
    nz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.35, (0.085, 0.052, 0.034, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.68, (0.17, 0.105, 0.062, 1)
    L.new(ramp.outputs[0], p.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); L.new(nz.outputs["Fac"], rr.inputs[0])
    rr.inputs[1].default_value, rr.inputs[2].default_value, rr.inputs[3].default_value, rr.inputs[4].default_value = 0.3, 0.7, 0.22, 0.55
    L.new(rr.outputs[0], p.inputs["Roughness"])
    bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.35; bmp.inputs["Distance"].default_value = 0.01
    L.new(nz.outputs["Fac"], bmp.inputs["Height"]); L.new(bmp.outputs[0], p.inputs["Normal"])
    p.inputs["Specular IOR Level"].default_value = 0.6
    return m
for o in [o for o in bpy.data.objects if o.name.startswith(("FX_Mud_Clod_", "FX_Mud_Puddle"))]:
    me = o.data; bpy.data.objects.remove(o, do_unlink=True)
    if me and me.users == 0: bpy.data.meshes.remove(me)
cm = clod_mat(); terr = bpy.data.collections["01_Terrain"]; rng = random.Random(51)
FLOOR = -2.9
for i in range(18):
    name = f"FX_Mud_Clod_{i + 1:02d}"; seed = Vector((rng.uniform(0, 40), rng.uniform(0, 40), rng.uniform(0, 40)))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized(); v.co = n * (1 + 0.30 * noise.noise(n * 1.2 + seed) + 0.11 * noise.noise(n * 3.4 + seed * 1.7) + 0.04 * noise.noise(n * 8 + seed))
    r = rng.uniform(0.07, 0.17) if i % 4 else rng.uniform(0.17, 0.23)
    sx, sy, sz = r * rng.uniform(1.0, 1.35), r * rng.uniform(0.85, 1.15), r * rng.uniform(0.6, 0.85)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(bpy.data.materials["Mat_Mud_Wet"])
    o = bpy.data.objects.new(name, me); terr.objects.link(o)
    sd = -1 if i % 2 == 0 else 1
    s = 125 + int(i * 1.15) + rng.randint(0, 2)
    y0 = 0.45 + (i // 2) / 8 * 4.9 + rng.uniform(-0.2, 0.2); x0 = sd * 3.86; z0 = rng.uniform(-0.85, -0.25)
    x1 = sd * rng.uniform(0.65, 2.05); y1 = min(5.5, max(0.3, y0 + rng.uniform(-0.4, 0.4))); z1 = FLOOR + sz * 0.55
    xl = x1 + sd * 0.24
    r0 = Vector((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)))
    spin = Vector((rng.uniform(-2, 2), -sd * rng.uniform(3.0, 5.5), rng.uniform(-1.5, 1.5)))
    o.location = (x0, y0, z0); o.rotation_euler = r0
    K(o, "scale", 1, (0, 0, 0), "CONSTANT"); K(o, "scale", s, (0.4, 0.4, 0.4), "QUAD", "EASE_OUT"); K(o, "scale", s + 4, (1, 1, 1), "LINEAR")
    K(o, "scale", 186, (1, 1, 1), "QUAD", "EASE_IN"); K(o, "scale", 198, (0, 0, 0), "CONSTANT")
    K(o, "location", 1, (x0, y0, z0), "CONSTANT"); K(o, "location", s, (x0, y0, z0), "QUAD", "EASE_IN")
    K(o, "location", s + 14, (xl, (y0 + y1) / 2, z1), "QUAD", "EASE_OUT")
    K(o, "location", s + 17, (xl - sd * 0.12, y1, z1 + 0.06 + 0.2 * sz), "QUAD", "EASE_IN")
    K(o, "location", s + 20, (x1 + sd * 0.03, y1, z1 - 0.004), "SINE", "EASE_IN_OUT"); K(o, "location", s + 24, (x1, y1, z1), "CONSTANT")
    K(o, "rotation_euler", 1, r0, "CONSTANT"); K(o, "rotation_euler", s, r0, "QUAD", "EASE_IN")
    K(o, "rotation_euler", s + 14, r0 + spin, "QUAD", "EASE_OUT"); K(o, "rotation_euler", s + 20, r0 + spin * 1.12, "SINE", "EASE_IN_OUT")
    K(o, "rotation_euler", s + 24, r0 + spin * 1.14, "CONSTANT")
log("clods 18 made, start frames 125..", 125 + int(17 * 1.15) + 2, "settle by", 125 + int(17 * 1.15) + 2 + 24)

pm = bpy.data.materials.get("Mat_Mud_Puddle") or bpy.data.materials.new("Mat_Mud_Puddle")
pm.use_nodes = True; nt = pm.node_tree; N = nt.nodes; L = nt.links; N.clear()
out = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], out.inputs[0])
p.inputs["Base Color"].default_value = (0.12, 0.078, 0.05, 1); p.inputs["Specular IOR Level"].default_value = 1.0
p.inputs["Coat Weight"].default_value = 1.0; p.inputs["Coat Roughness"].default_value = 0.04
tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
L.new(tc.outputs["Object"], nz.inputs["Vector"]); rr = N.new("ShaderNodeMapRange"); L.new(nz.outputs["Fac"], rr.inputs[0])
rr.inputs[1].default_value, rr.inputs[2].default_value, rr.inputs[3].default_value, rr.inputs[4].default_value = 0.35, 0.65, 0.15, 0.22
L.new(rr.outputs[0], p.inputs["Roughness"])
rip = N.new("ShaderNodeTexNoise"); rip.inputs["Scale"].default_value = 22; L.new(tc.outputs["Object"], rip.inputs["Vector"])
bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.2; L.new(rip.outputs["Fac"], bmp.inputs["Height"]); L.new(bmp.outputs[0], p.inputs["Normal"])
bm = bmesh.new()
for cx, cy, rx, ry, sd in ((0.0, 0.0, 1.25, 1.0, 3.1), (-1.45, -1.35, 0.45, 0.32, 8.7), (1.5, 1.45, 0.5, 0.38, 14.2), (0.95, -1.5, 0.3, 0.22, 21.0)):
    vs = []
    for k in range(56):
        a = 2 * math.pi * k / 56; c, s_ = math.cos(a), math.sin(a)
        f = 1 + 0.2 * noise.noise(Vector((c * 1.4 + sd, s_ * 1.4, sd))) + 0.07 * noise.noise(Vector((c * 4 + sd, s_ * 4, 1.0)))
        vs.append(bm.verts.new((cx + rx * f * c, cy + ry * f * s_, 0)))
    bm.faces.new(vs)
outer = set(bm.verts)
ins = bmesh.ops.inset_region(bm, faces=bm.faces[:], thickness=0.16, depth=0.0, use_even_offset=True)
bmesh.ops.triangulate(bm, faces=bm.faces[:], ngon_method="EAR_CLIP")
el_ = bm.verts.layers.float.new("pud_edge")
for v in bm.verts: v[el_] = 0.0 if v in outer else 1.0
me = bpy.data.meshes.new("FX_Mud_Puddle"); bm.to_mesh(me); bm.free(); me.materials.append(pm)
ea = N.new("ShaderNodeAttribute"); ea.attribute_type = "GEOMETRY"; ea.attribute_name = "pud_edge"
tb = N.new("ShaderNodeBsdfTransparent"); ms = N.new("ShaderNodeMixShader")
L.new(ea.outputs["Fac"], ms.inputs[0]); L.new(tb.outputs[0], ms.inputs[1]); L.new(p.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
pm.surface_render_method = "BLENDED"
pud = bpy.data.objects.new("FX_Mud_Puddle", me); terr.objects.link(pud); pud.location = (0.15, 2.45, FLOOR + 0.004)
K(pud, "scale", 1, (0, 0, 0), "CONSTANT"); K(pud, "scale", 132, (0.05, 0.05, 1), "SINE", "EASE_IN_OUT")
K(pud, "scale", 168, (1, 1, 1), "LINEAR"); K(pud, "scale", 186, (1, 1, 1), "QUAD", "EASE_IN"); K(pud, "scale", 198, (0, 0, 0), "CONSTANT")
log("puddle made at", tuple(pud.location))

# ---------------------------------------------------------------- 4a. caramel fabric couch
m = bpy.data.materials["sofa_02"]; nt = m.node_tree; N = nt.nodes; L = nt.links; p = principled(m)
if "P5_Caramel" not in N:
    for s in ("Base Color", "Metallic", "Roughness"):
        for l in list(p.inputs[s].links): L.remove(l)
    bw = N.new("ShaderNodeRGBToBW"); L.new(N["Image Texture"].outputs["Color"], bw.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.clamp = True; L.new(bw.outputs[0], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0.0, 0.012, 0.66, 1.16
    mx = N.new("ShaderNodeMix"); mx.name = "P5_Caramel"; mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    mx.inputs[6].default_value = (0.30, 0.145, 0.07, 1); L.new(mr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], p.inputs["Base Color"])
p.inputs["Metallic"].default_value = 0.0; p.inputs["Roughness"].default_value = 0.88
p.inputs["Specular IOR Level"].default_value = 0.35; p.inputs["Coat Weight"].default_value = 0.0
p.inputs["Sheen Weight"].default_value = 0.4; p.inputs["Sheen Roughness"].default_value = 0.45; p.inputs["Sheen Tint"].default_value = (0.95, 0.8, 0.65, 1)
log("couch -> caramel fabric")

# ---------------------------------------------------------------- 4b. jam jars: clear glass + jewel fills
g = bpy.data.materials.get("Mat_JarGlass") or bpy.data.materials.new("Mat_JarGlass")
g.use_nodes = True; nt = g.node_tree; N = nt.nodes; L = nt.links; N.clear()
out = N.new("ShaderNodeOutputMaterial"); tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.8, 0.79, 0.76, 1)
gp = N.new("ShaderNodeBsdfPrincipled"); gp.inputs["Base Color"].default_value = (0.03, 0.03, 0.03, 1)
gp.inputs["Roughness"].default_value = 0.05; gp.inputs["Specular IOR Level"].default_value = 1.0; gp.inputs["IOR"].default_value = 1.5
add = N.new("ShaderNodeAddShader"); L.new(tr.outputs[0], add.inputs[0]); L.new(gp.outputs[0], add.inputs[1]); L.new(add.outputs[0], out.inputs[0])
g.surface_render_method = "BLENDED"; g.use_backface_culling = False
if hasattr(g, "use_transparent_shadow"): g.use_transparent_shadow = True
jm = bpy.data.objects["PROP_JamJar_01"].data
if "Mat_JarGlass" not in [x.name for x in jm.materials if x]: jm.materials.append(g)
gi = [x.name if x else "" for x in jm.materials].index("Mat_JarGlass")
bm = bmesh.new(); bm.from_mesh(jm); bm.faces.ensure_lookup_table()
fid = {}; comps = []
for f in bm.faces:
    if f.index in fid: continue
    st = [f]; fid[f.index] = len(comps); c = []
    while st:
        x = st.pop(); c.append(x)
        for e in x.edges:
            for h in e.link_faces:
                if h.index not in fid: fid[h.index] = len(comps); st.append(h)
    comps.append(c)
inner = None; nglass = 0
for c in comps:
    vz = [v.co.z for f in c for v in f.verts]; mz = sum(vz) / len(vz)
    rmin = min((v.co.x ** 2 + v.co.y ** 2) ** .5 for f in c for v in f.verts); nzm = sum(f.normal.z for f in c) / len(c)
    lid = mz > 0.1287 or (rmin < 0.001 and nzm < -0.9 and mz > 0.127)
    if not lid:
        nglass += 1
        for f in c: f.material_index = gi
    nr = sum(f.normal.x * f.calc_center_median().x + f.normal.y * f.calc_center_median().y for f in c) / len(c)
    if not lid and nr < -0.01 and len(c) > 300: inner = [v.co.copy() for f in c for v in f.verts]
bm.to_mesh(jm); bm.free(); log("jar glass islands", nglass, "of", len(comps), "inner verts", len(inner))
prof = {}
for v in inner:
    b = round(v.z / 0.0025); rr_ = (v.x ** 2 + v.y ** 2) ** .5; prof[b] = min(prof.get(b, 9), rr_)
def rad_at(z):
    ks = sorted(prof); b = min(ks, key=lambda k: abs(k * 0.0025 - z)); return prof[b] - 0.0013
fm = bpy.data.materials.get("Mat_JamFill") or bpy.data.materials.new("Mat_JamFill")
fm.use_nodes = True; nt = fm.node_tree; N = nt.nodes; L = nt.links; N.clear()
out = N.new("ShaderNodeOutputMaterial"); fp = N.new("ShaderNodeBsdfPrincipled"); L.new(fp.outputs[0], out.inputs[0])
at = N.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "jam_rgb"
L.new(at.outputs["Color"], fp.inputs["Base Color"]); L.new(at.outputs["Color"], fp.inputs["Emission Color"])
fp.inputs["Emission Strength"].default_value = 0.35; fp.inputs["Roughness"].default_value = 0.2
fp.inputs["Subsurface Weight"].default_value = 0.5; fp.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.15)
fp.inputs["Subsurface Scale"].default_value = 0.02; fp.inputs["Coat Weight"].default_value = 0.4; fp.inputs["Coat Roughness"].default_value = 0.08
RED, CHERRY, AMBER, APRICOT, PLUM, BLACKB = (0.42, 0.03, 0.045), (0.33, 0.03, 0.04), (0.65, 0.30, 0.04), (0.70, 0.38, 0.06), (0.22, 0.03, 0.13), (0.17, 0.03, 0.11)
cols = [RED, AMBER, PLUM, APRICOT, CHERRY, BLACKB, AMBER, RED, PLUM]
for o in [o for o in bpy.data.objects if o.name.startswith("PROP_JamFill_")]:
    me = o.data; bpy.data.objects.remove(o, do_unlink=True)
    if me.users == 0: bpy.data.meshes.remove(me)
frng = random.Random(9)
for i in range(9):
    jar = bpy.data.objects[f"PROP_JamJar_{i + 1:02d}"]; top = frng.uniform(0.088, 0.112); z0 = 0.0108
    zs = [z0 + (top - z0) * k / 10 for k in range(11)]; SEG = 32
    bm = bmesh.new(); rings = []
    for z in zs:
        rr_ = rad_at(z); rings.append([bm.verts.new((rr_ * math.cos(2 * math.pi * k / SEG), rr_ * math.sin(2 * math.pi * k / SEG), z)) for k in range(SEG)])
    for a, b in zip(rings, rings[1:]):
        for k in range(SEG): bm.faces.new((a[k], a[(k + 1) % SEG], b[(k + 1) % SEG], b[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(f"PROP_JamFill_{i + 1:02d}"); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(fm)
    o = bpy.data.objects.new(me.name, me); jar.users_collection[0].objects.link(o)
    o.parent = jar; o.matrix_parent_inverse = Matrix.Identity(4); o["jam_rgb"] = cols[i]
log("jam fills 9 made")

# ---------------------------------------------------------------- 4c. mute pale clay stripes ~40%
ramp = next(n for n in bpy.data.materials["Mat_Soil_Strata"].node_tree.nodes if n.type == "VALTORGB")
el = ramp.color_ramp.elements
for idx, col in ((2, (0.45, 0.30, 0.17)), (3, (0.43, 0.29, 0.16)), (6, (0.43, 0.29, 0.16)), (7, (0.41, 0.28, 0.155))):
    old = tuple(round(c, 3) for c in el[idx].color[:3]); el[idx].color = (*col, 1); log("strata el", idx, old, "->", col)

# ---------------------------------------------------------------- 5. grass lip (GN instances of the PH clumps)
src = bpy.data.collections.get("GRASS_LIP_SRC") or bpy.data.collections.new("GRASS_LIP_SRC")
for n in ("mid_b", "mid_c", "small_a", "small_b", "tall_a", "tall_b", "tall_c"):   # low-poly variants only (render cost)
    ob = bpy.data.objects["grass_medium_01_%s_LOD0" % n]
    if ob.name not in src.objects: src.objects.link(ob)
old = bpy.data.objects.get("Grass_Lip_Strip")
if old:
    me = old.data; bpy.data.objects.remove(old, do_unlink=True); bpy.data.meshes.remove(me)
bm = bmesh.new(); dl = bm.verts.layers.float.new("dens")
def lip_grid(xs, ys, dfun):
    grid = [[None] * len(xs) for _ in ys]
    for j, y in enumerate(ys):
        for i_, x in enumerate(xs):
            v = bm.verts.new((x, y, 0.0)); cl = sstep(-0.25, 0.35, noise.noise(Vector((x * 1.5, y * 1.5, 7.3)))) * 0.8 + 0.2
            v[dl] = dfun(x, y) * cl; grid[j][i_] = v
    for j in range(len(ys) - 1):
        for i_ in range(len(xs) - 1):
            bm.faces.new((grid[j][i_], grid[j][i_ + 1], grid[j + 1][i_ + 1], grid[j + 1][i_]))
def side_d(x, y):
    ax = abs(x); d = (0.22 + 0.78 * (1 - sstep(0.3, 2.5, y))) * (1.35 if y < 0.35 else 1.0)
    return d * sstep(4.25, 4.5, ax) * sstep(0.45, 0.75, math.hypot(x - 6.22, y)) * (1 - sstep(15.3, 15.6, ax))  # pit/house edge + sump outlet clear
def back_d(x, y):                                                                                         # lawn lip behind the pit rim
    return (0.3 + 0.7 * (1 - sstep(6.1, 7.7, y))) * (1.3 if y < 6.3 else 1.0) * sstep(5.95, 6.05, y)
lip_grid([-15.6 + 0.1 * k for k in range(115)], [0.1 * k for k in range(26)], side_d)
lip_grid([4.25 + 0.1 * k for k in range(115)], [0.1 * k for k in range(26)], side_d)
lip_grid([-4.5 + 0.1 * k for k in range(91)], [5.9 + 0.1 * k for k in range(19)], back_d)
gmat = bpy.data.materials["grass_medium_01"]; gN = gmat.node_tree.nodes; gL = gmat.node_tree.links
grp = next(n for n in gN if n.type == "GROUP")
for sock_name in ("Diffuse", "Diffuse Dead"):
    lk = grp.inputs[sock_name].links
    if lk and lk[0].from_node.type != "HUE_SAT":
        src_s = lk[0].from_socket; hs = gN.new("ShaderNodeHueSaturation"); hs.name = "P5_GrassBright_" + sock_name
        hs.inputs["Value"].default_value = 2.0; hs.inputs["Saturation"].default_value = 1.08
        gL.new(src_s, hs.inputs["Color"]); gL.new(hs.outputs[0], grp.inputs[sock_name])
log("grass albedo x2.0")
gme = bpy.data.meshes.new("Grass_Lip_Strip"); bm.to_mesh(gme); bm.free()
glo = bpy.data.objects.new("Grass_Lip_Strip", gme); bpy.data.collections["T_Vegetation"].objects.link(glo); glo.location = (0, 0, 0.06)
ng = bpy.data.node_groups.get("GN_GrassLip")
if ng: bpy.data.node_groups.remove(ng)
ng = bpy.data.node_groups.new("GN_GrassLip", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
N = ng.nodes; L = ng.links
def sock(socks, name, typ=None):
    return next(s for s in socks if s.name == name and (typ is None or s.type == typ) and getattr(s, "enabled", True))
gin = N.new("NodeGroupInput"); gout = N.new("NodeGroupOutput")
dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
sock(dist.inputs, "Seed").default_value = 11
na = N.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; sock(na.inputs, "Name").default_value = "dens"
dm = N.new("ShaderNodeMath"); dm.operation = "MULTIPLY"; dm.inputs[1].default_value = 38.0
L.new(gin.outputs[0], sock(dist.inputs, "Mesh")); L.new(sock(na.outputs, "Attribute"), dm.inputs[0]); L.new(dm.outputs[0], sock(dist.inputs, "Density"))
ci = N.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"
sock(ci.inputs, "Collection").default_value = src; sock(ci.inputs, "Separate Children").default_value = True; sock(ci.inputs, "Reset Children").default_value = True
iop = N.new("GeometryNodeInstanceOnPoints"); sock(iop.inputs, "Pick Instance").default_value = True
L.new(sock(dist.outputs, "Points"), sock(iop.inputs, "Points")); L.new(sock(ci.outputs, "Instances"), sock(iop.inputs, "Instance"))
ri = N.new("FunctionNodeRandomValue"); ri.data_type = "INT"; sock(ri.inputs, "Min", "INT").default_value = 0
sock(ri.inputs, "Max", "INT").default_value = len(src.objects) - 1; sock(ri.inputs, "Seed", "INT").default_value = 3
L.new(sock(ri.outputs, "Value", "INT"), sock(iop.inputs, "Instance Index"))
rv = N.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"
sock(rv.inputs, "Min", "VECTOR").default_value = (-0.12, -0.12, 0); sock(rv.inputs, "Max", "VECTOR").default_value = (0.12, 0.12, 6.283)
sock(rv.inputs, "Seed", "INT").default_value = 5
L.new(sock(rv.outputs, "Value", "VECTOR"), sock(iop.inputs, "Rotation"))
rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"
sock(rs.inputs, "Min", "VALUE").default_value = 1.4; sock(rs.inputs, "Max", "VALUE").default_value = 2.6; sock(rs.inputs, "Seed", "INT").default_value = 8
L.new(sock(rs.outputs, "Value", "VALUE"), sock(iop.inputs, "Scale"))
L.new(sock(iop.outputs, "Instances"), gout.inputs[0])
mod = glo.modifiers.new("GN_GrassLip", "NODES"); mod.node_group = ng
dg = bpy.context.evaluated_depsgraph_get(); ev = glo.evaluated_get(dg)
ninst = sum(1 for d in dg.object_instances if d.is_instance and d.parent and d.parent.original == glo)
log("grass lip instances", ninst)

# ---------------------------------------------------------------- 2. kill rim-light grass hotspot (light-link exclude ground + grass)
rim = bpy.data.objects["LGT_Rim_Cool"]
cx = bpy.data.collections.get("LL_RimCool_Exclude") or bpy.data.collections.new("LL_RimCool_Exclude")
ex = [o for o in bpy.data.objects if o.name in ("Lawn_Top", "Ground_Far", "Ground_Far_Sides_L", "Ground_Far_Sides_R", "Grass_Lip_Strip")
      or o.name.startswith(("Lawn_Backfill", "Grass_Clump_"))]
for o in ex:
    if o.name not in cx.objects: cx.objects.link(o)
rim.light_linking.receiver_collection = cx
for co in cx.collection_objects: co.light_linking.link_state = "EXCLUDE"   # collection holds only ground + grass
log("rim link states", sorted({co.light_linking.link_state for co in cx.collection_objects}))
log("rim light excludes", len(ex), "objects")

# ---------------------------------------------------------------- 6. production settings
e = sc.eevee; r = sc.render
e.taa_render_samples = 24; e.volumetric_samples = 64; e.volumetric_tile_size = "8"
e.ray_tracing_options.resolution_scale = "2"; e.use_raytracing = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"
r.image_settings.color_management = "FOLLOW_SCENE"
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError as er: log("look enum", er)
os.makedirs("D:/3d shorts/basement/frames", exist_ok=True)
r.filepath = "D:/3d shorts/basement/frames/frame_####.png"; r.use_file_extension = True
r.use_overwrite = False; r.use_placeholder = False
log("SETTINGS spp", e.taa_render_samples, "vsamp", e.volumetric_samples, "vtile", e.volumetric_tile_size, "rt", e.use_raytracing, e.ray_tracing_options.resolution_scale,
    "mb", r.use_motion_blur, r.motion_blur_shutter, "res", r.resolution_x, r.resolution_y, r.resolution_percentage, "view", sc.view_settings.view_transform, sc.view_settings.look,
    "cm", r.image_settings.color_management, "out", r.filepath, "overwrite", r.use_overwrite, "placeholder", r.use_placeholder, "frames", sc.frame_start, sc.frame_end)
bpy.ops.wm.save_mainfile(); log("SAVED", bpy.data.filepath)
