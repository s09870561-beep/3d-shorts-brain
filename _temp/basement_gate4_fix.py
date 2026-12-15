"""Gate 4 prep (headless): tree reduction, cutter/haze check, cat smoothing, LookDev rules, compositor, hero cameras. Saves basement.blend."""
import bpy, bmesh, math, time, random
import numpy as np
from mathutils import Vector
sc = bpy.context.scene
T0 = time.time()
def log(*a): print("G4|", *a, flush=True)

# ------------------------------------------------------------------ 1. TREE: collapse wood, thin leaf cards
src_obj = bpy.data.objects["Tree_Yard_01"]; me = src_obj.data
nF = len(me.polygons); nV = len(me.vertices); nL = len(me.loops)
co = np.empty(nV * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ls = np.empty(nF, np.int32); me.polygons.foreach_get("loop_start", ls)
lt = np.empty(nF, np.int32); me.polygons.foreach_get("loop_total", lt)
mi = np.empty(nF, np.int32); me.polygons.foreach_get("material_index", mi)
lv = np.empty(nL, np.int32); me.loops.foreach_get("vertex_index", lv)
uv = np.empty(nL * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
mats = list(me.materials)
leaf_idx = next(i for i, m in enumerate(mats) if m and "leaves" in m.name)
face_of_loop = np.repeat(np.arange(nF), lt)

def build_mesh(name, face_mask, vscale=None):
    fids = np.nonzero(face_mask)[0]
    lmask = face_mask[face_of_loop]
    sel_lv = lv[lmask]; sel_uv = uv[lmask]
    used, inv = np.unique(sel_lv, return_inverse=True)
    vco = co[used].copy()
    if vscale is not None: vco = vscale(used, vco)
    m = bpy.data.meshes.new(name)
    m.vertices.add(len(used)); m.vertices.foreach_set("co", vco.ravel())
    m.loops.add(len(sel_lv)); m.loops.foreach_set("vertex_index", inv.astype(np.int32))
    tot = lt[fids]; st = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
    m.polygons.add(len(fids)); m.polygons.foreach_set("loop_start", st); m.polygons.foreach_set("loop_total", tot)
    m.polygons.foreach_set("material_index", mi[fids])
    m.uv_layers.new(name="UVMap").data.foreach_set("uv", sel_uv.ravel())
    for mm in mats: m.materials.append(mm)
    m.update(calc_edges=True); m.validate(clean_customdata=False)
    m.polygons.foreach_set("use_smooth", np.ones(len(fids), bool))
    return m

# wood (trunk + branches) -> Decimate Collapse, applied
wood_mask = mi != leaf_idx
wood = build_mesh("Tree_Wood_tmp", wood_mask)
wo = bpy.data.objects.new("Tree_Wood_tmp", wood); sc.collection.objects.link(wo)
ratio = 0.019; wood_dec = None
for attempt in range(4):
    for md in list(wo.modifiers): wo.modifiers.remove(md)
    dm = wo.modifiers.new("Decimate", "DECIMATE"); dm.decimate_type = "COLLAPSE"; dm.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get()
    if wood_dec: bpy.data.meshes.remove(wood_dec)
    wood_dec = bpy.data.meshes.new_from_object(wo.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    log("wood", len(wood.polygons), "-> ratio", round(ratio, 4), "->", len(wood_dec.polygons), f"{time.time()-T0:.0f}s")
    if len(wood_dec.polygons) <= 44000: break
    ratio *= 40000 / len(wood_dec.polygons)

# leaves: island labels via vectorised min-label propagation over leaf edges
leaf_faces = np.nonzero(mi == leaf_idx)[0]
lmask = (mi == leaf_idx)[face_of_loop]
fl = face_of_loop[lmask]; lvl = lv[lmask]
nxt = np.empty_like(lvl);
starts = ls[leaf_faces]; tots = lt[leaf_faces]
# next loop vertex within each face
pos = np.arange(len(lvl)); fstart = np.repeat(np.concatenate([[0], np.cumsum(tots)[:-1]]), tots)
ftot = np.repeat(tots, tots); nxt = lvl[fstart + (pos - fstart + 1) % ftot]
lab = np.arange(nV, dtype=np.int64)
for it in range(200):
    a = lab[lvl]; b = lab[nxt]; m_ = np.minimum(a, b)
    old = lab.copy(); np.minimum.at(lab, lvl, m_); np.minimum.at(lab, nxt, m_)
    lab = lab[lab]  # pointer jumping
    if np.array_equal(old, lab): break
face_lab = lab[lv[ls[leaf_faces]]]
islands, f_isl = np.unique(face_lab, return_inverse=True)
rng = np.random.default_rng(7)
target_leaf_faces = 36000
keep_p = min(1.0, target_leaf_faces / len(leaf_faces))
keep_isl = rng.random(len(islands)) < keep_p
leaf_keep = np.zeros(nF, bool); leaf_keep[leaf_faces[keep_isl[f_isl]]] = True
log("leaf faces", len(leaf_faces), "islands", len(islands), "iters", it, "keep p", round(keep_p, 4))
# per-island centroid for card scale-up
vert_isl_lab = lab
def scale_cards(used, vco, s=2.5):
    labs = vert_isl_lab[used]
    u, inv = np.unique(labs, return_inverse=True)
    cnt = np.bincount(inv); cen = np.stack([np.bincount(inv, vco[:, k]) / cnt for k in range(3)], 1)
    return cen[inv] + (vco - cen[inv]) * s
leaves = build_mesh("Tree_Leaves_tmp", leaf_keep, scale_cards)
log("leaves kept faces", len(leaves.polygons))

# merge wood_dec + leaves into one mesh (same material order, same UV layer)
def mi_counts(m):
    a = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("material_index", a)
    return np.bincount(a, minlength=len(mats)).tolist()
log("pre-merge counts wood_dec", mi_counts(wood_dec), "leaves", mi_counts(leaves), "wood_dec mats", [m.name for m in wood_dec.materials])
final = bpy.data.meshes.new("jacaranda_tree_LOD_reduced")
for mm in mats: final.materials.append(mm)          # slots FIRST so indices survive
bm = bmesh.new(); bm.from_mesh(wood_dec); bm.from_mesh(leaves)
bm.to_mesh(final); bm.free()
cnt = mi_counts(final); log("merged material counts", cnt)
assert cnt[leaf_idx] > 20000 and sum(cnt) - cnt[leaf_idx] > 10000, "material indices lost in merge"
old_me = me
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.data == old_me: o.data = final
for tmp in (wo,):
    bpy.data.objects.remove(tmp, do_unlink=True)
for m_ in (wood, wood_dec, leaves):
    if m_.users == 0: bpy.data.meshes.remove(m_)
if old_me.users == 0: bpy.data.meshes.remove(old_me)
for n in ("Tree_Yard_01", "Tree_Yard_02"): bpy.data.objects[n].display_type = "TEXTURED"
log("TREE FINAL faces", len(final.polygons), "uv layers", [u.name for u in final.uv_layers], f"{time.time()-T0:.0f}s")

# ------------------------------------------------------------------ 2. cutters + haze
for o in bpy.data.collections["02_Cutters"].objects:
    o.hide_render = True; o.visible_camera = False; o.visible_shadow = False
hz = bpy.data.objects["FX_Haze_Basement"]; hm = hz.data.materials[0]
out = next(n for n in hm.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
for l in list(out.inputs["Surface"].links): hm.node_tree.links.remove(l)
pv = next(n for n in hm.node_tree.nodes if n.type == "PRINCIPLED_VOLUME")
pv.inputs["Density"].default_value = 0.009; pv.inputs["Anisotropy"].default_value = 0.6
log("cutters hide_render:", all(o.hide_render for o in bpy.data.collections["02_Cutters"].objects),
    "| haze surface links:", len(out.inputs["Surface"].links), "volume:", pv.inputs["Density"].default_value)

# ------------------------------------------------------------------ 3. cat smoothing
for o in [o for o in bpy.data.objects if o.name.startswith("CHAR_Cat")]:
    s = o.modifiers.get("Subdivision") or o.modifiers.new("Subdivision", "SUBSURF")
    s.levels, s.render_levels = 1, 2; s.uv_smooth = "PRESERVE_BOUNDARIES"
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    for m in o.data.materials:
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p:
            for l in list(p.inputs["Roughness"].links): m.node_tree.links.remove(l)
            p.inputs["Roughness"].default_value = 0.88
            if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = 0.3
sc["gate5_notes"] = "B22: keep cat as MEDIUM shot (couch+jars+cat), no tight close-up on the stylized cat."
log("cat smoothed")

# ------------------------------------------------------------------ 4. LookDev rules
def principled(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None
# 4a. box/object projection audit
audit = {}
for mn in ("Mat_Concrete_PH", "Mat_Gravel_PH", "Mat_Wood_Pine_PH", "Mat_Lawn_PH", "Mat_Soil_Strata", "Mat_Mud_Wet"):
    m = bpy.data.materials[mn]; N = m.node_tree.nodes
    imgs = [n for n in N if n.type == "TEX_IMAGE"]
    ok = all(n.projection == "BOX" for n in imgs)
    srcs = set()
    for n in imgs:
        for l in n.inputs["Vector"].links:
            mp = l.from_node
            for l2 in mp.inputs["Vector"].links: srcs.add(l2.from_socket.name)
    audit[mn] = (ok, sorted(srcs))
log("projection audit:", audit)
# 4b. cavity AO (0.4 m) multiplied into base colour: concrete + soil
for mn in ("Mat_Concrete_PH",):
    m = bpy.data.materials[mn]; N = m.node_tree.nodes; L = m.node_tree.links; p = principled(m)
    if not any(n.type == "AMBIENT_OCCLUSION" for n in N):
        src = p.inputs["Base Color"].links[0].from_socket
        ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.4; ao.samples = 8
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.4
        L.new(src, mx.inputs[6]); L.new(ao.outputs["AO"], mx.inputs[7]); L.new(mx.outputs[2], p.inputs["Base Color"])
for mn in ("Mat_Soil_Strata", "Mat_Mud_Wet"):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == "AMBIENT_OCCLUSION": n.inputs["Distance"].default_value = 0.4
# 4c. roughness: dry dirt matte, wet/tar/water glossy
def rough_range(mn, lo, hi):
    m = bpy.data.materials[mn]; p = principled(m)
    for n in m.node_tree.nodes:
        if n.type == "MAP_RANGE" and any(l.to_socket == p.inputs["Roughness"] for l in n.outputs[0].links):
            n.inputs[3].default_value, n.inputs[4].default_value = lo, hi
rough_range("Mat_Soil_Strata", 0.90, 0.95); rough_range("Mat_Mud_Wet", 0.35, 0.45)
principled(bpy.data.materials["Mat_Tar"]).inputs["Roughness"].default_value = 0.3
principled(bpy.data.materials["Mat_Water"]).inputs["Roughness"].default_value = 0.25
# 4d. albedo clamp 0.03-0.80 on every unlinked base colour
clamped = []
for m in bpy.data.materials:
    p = principled(m)
    if not p or p.inputs["Base Color"].links: continue
    c = list(p.inputs["Base Color"].default_value)
    nc = [min(0.8, max(0.03, v)) for v in c[:3]]
    if nc != c[:3]: p.inputs["Base Color"].default_value = (*nc, c[3]); clamped.append(m.name)
log("albedo clamped:", clamped)
# 4e. faint cool interior rim so dark walls never crush + warmer practical
def light(name, kind, loc, rot, energy, temp, size=None):
    ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.use_temperature = True; ld.temperature = temp
    if size: ld.shape = "RECTANGLE"; ld.size, ld.size_y = size
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
    if o.name not in bpy.data.collections["06_Lighting"].objects: bpy.data.collections["06_Lighting"].objects.link(o)
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
light("LGT_Interior_Rim_Cool", "AREA", (0.0, 0.35, 0.15), (-62, 0, 0), 45, 8500, (5.6, 0.4))
bpy.data.lights["LGT_ShopLamp"].energy = 110
bpy.data.lights["LGT_Basement_Bounce_Warm"].energy = 70

# ------------------------------------------------------------------ 5. compositor (Blender 5.x node-group API)
ng = bpy.data.node_groups.get("CMP_Basement_Polish") or bpy.data.node_groups.new("CMP_Basement_Polish", "CompositorNodeTree")
ng.nodes.clear()
if not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree):
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
N = ng.nodes; L = ng.links
rl = N.new("CompositorNodeRLayers"); rl.location = (-900, 0)
def set_menu(sock, opts):
    for o in opts:
        try: sock.default_value = o; return o
        except Exception: pass
    return None
gl = N.new("CompositorNodeGlare"); gl.location = (-650, 0)
log("glare type:", set_menu(gl.inputs["Type"], ["Fog Glow", "FOG_GLOW", "Bloom", "BLOOM"]),
    "quality:", set_menu(gl.inputs["Quality"], ["Medium", "MEDIUM"]))
gl.inputs["Threshold"].default_value = 1.75
gl.inputs["Strength"].default_value = 0.15
try: gl.inputs["Size"].default_value = 0.5
except Exception: pass
ld_ = N.new("CompositorNodeLensdist"); ld_.location = (-400, 0)
ld_.inputs["Distortion"].default_value = 0.0; ld_.inputs["Dispersion"].default_value = 0.004
el = N.new("CompositorNodeEllipseMask"); el.location = (-400, -300)
el.inputs["Value"].default_value = 1.0
try: el.inputs["Size"].default_value = (0.92, 0.95)
except Exception: pass
bl = N.new("CompositorNodeBlur"); bl.location = (-200, -300)
try: bl.inputs["Size"].default_value = (260, 260)
except Exception: bl.inputs["Size"].default_value = 260
vg = N.new("ShaderNodeMix"); vg.data_type = "RGBA"; vg.blend_type = "MULTIPLY"; vg.location = (0, 0)
vg.inputs[0].default_value = 0.12
cb = N.new("CompositorNodeColorBalance"); cb.location = (250, 0)
log("cb type:", set_menu(cb.inputs["Type"], ["Lift/Gamma/Gain", "LIFT_GAMMA_GAIN"]))
rgba = [s for s in cb.inputs if s.type == "RGBA" and s.name in ("Lift", "Gamma", "Gain")]
for s in rgba:
    if s.name == "Lift": s.default_value = (0.985, 0.995, 1.025, 1)   # cool shadows
    if s.name == "Gamma": s.default_value = (1.025, 1.0, 0.975, 1)   # warm mids
    if s.name == "Gain": s.default_value = (1.0, 1.0, 1.0, 1)
go = N.new("NodeGroupOutput"); go.location = (500, 0)
L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], ld_.inputs["Image"])
L.new(ld_.outputs["Image"], vg.inputs[6]); L.new(el.outputs["Mask"], bl.inputs["Image"]); L.new(bl.outputs["Image"], vg.inputs[7])
L.new(vg.outputs[2], cb.inputs["Image"]); L.new(cb.outputs["Image"], go.inputs[0])
sc.compositing_node_group = ng
try: sc.render.use_compositing = True
except Exception: pass
log("compositor nodes:", [n.bl_idname for n in N])

# ------------------------------------------------------------------ 6. render quality + hero cameras
ee = sc.eevee
ee.taa_render_samples = 64; ee.use_raytracing = True; ee.use_shadows = True
ee.ray_tracing_options.resolution_scale = "2"; ee.ray_tracing_options.use_denoise = True
try: ee.volumetric_tile_size = "4"
except Exception: pass
cams = bpy.data.collections["07_Cameras"]
def hero_cam(name, lens, loc, target, fstop, focus_d):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cd.lens = lens; cd.sensor_fit = "AUTO"; cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 600
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = focus_d
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, cd)
    if o.name not in cams.objects: cams.objects.link(o)
    o.location = loc; d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); return o
hero_cam("CAM_HERO_A_Sump", 75, (3.05, -9.2, -1.75), (3.05, 0.0, -2.05), 5.6, 9.2)
hero_cam("CAM_HERO_B_Wide", 35, (0.55, -14.8, 1.9), (0.55, 2.0, 0.75), 11, 14.8)
bpy.ops.wm.save_mainfile()
log("SAVED", bpy.data.filepath, f"{time.time()-T0:.0f}s")
