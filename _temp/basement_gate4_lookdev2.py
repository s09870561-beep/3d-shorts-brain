import bpy, math, numpy as np
from mathutils import Vector
sc = bpy.context.scene
def log(*a): print("LD2|", *a, flush=True)
def principled(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
earth = bpy.data.objects["Earth_Cutaway_Block"]

# 1. soil: one shared texture space (no seams between earth / backfill / slumps) + stronger strata contrast
stops = [(0.00,(0.20,0.10,0.06)),(0.455,(0.24,0.12,0.07)),(0.468,(0.56,0.46,0.32)),(0.492,(0.52,0.42,0.29)),(0.505,(0.30,0.15,0.08)),
         (0.755,(0.33,0.17,0.09)),(0.764,(0.50,0.42,0.31)),(0.776,(0.48,0.40,0.29)),(0.787,(0.52,0.34,0.19)),(0.935,(0.50,0.33,0.18)),
         (0.947,(0.11,0.07,0.045)),(0.988,(0.09,0.06,0.04)),(1.0,(0.07,0.09,0.035))]
for mn in ("Mat_Soil_Strata", "Mat_Mud_Wet"):
    m = bpy.data.materials[mn]; N = m.node_tree.nodes
    for tc in [n for n in N if n.type == "TEX_COORD"]: tc.object = earth
    r = next(n for n in N if n.type == "VALTORGB").color_ramp
    while len(r.elements) > 1: r.elements.remove(r.elements[-1])
    r.elements[0].position, r.elements[0].color = stops[0][0], (*stops[0][1], 1)
    for pos, col in stops[1:]: e = r.elements.new(pos); e.color = (*col, 1)
    for n in N:   # stronger fine colour breakup
        if n.type == "MIX" and n.blend_type == "MULTIPLY" and not n.inputs[0].links and abs(n.inputs[0].default_value - 0.22) < 1e-3:
            n.inputs[0].default_value = 0.3
log("soil shared space ->", earth.name)

# 2. water: clearer, bluer
wm = bpy.data.materials["Mat_Water"]; p = principled(wm)
p.inputs["Base Color"].default_value = (0.32, 0.55, 0.78, 1); p.inputs["Alpha"].default_value = 0.34; p.inputs["Roughness"].default_value = 0.25

# 3. storm mood: darker, cooler world; weaker sun; fill only on soil (light linking); stronger warm practicals
w = sc.world; WN = w.node_tree.nodes; WL = w.node_tree.links
bg = next(n for n in WN if n.type == "BACKGROUND"); bg.inputs["Strength"].default_value = 0.22
if not any(n.name == "StormTint" for n in WN):
    src = bg.inputs["Color"].links[0].from_socket
    tint = WN.new("ShaderNodeMix"); tint.name = "StormTint"; tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 1.0; tint.inputs[7].default_value = (0.70, 0.80, 0.98, 1)
    WL.new(src, tint.inputs[6]); WL.new(tint.outputs[2], bg.inputs["Color"])
L = bpy.data.lights
L["LGT_Sun_Overcast"].energy = 1.1; L["LGT_Sun_Overcast"].temperature = 7800
L["LGT_Face_Fill_Cool"].energy = 260; L["LGT_Rim_Cool"].energy = 700
L["LGT_ShopLamp"].energy = 170; L["LGT_Basement_Bounce_Warm"].energy = 120; L["LGT_Interior_Rim_Cool"].energy = 30
ff = bpy.data.objects["LGT_Face_Fill_Cool"]
rc = bpy.data.collections.get("LL_FaceFill_Receivers") or bpy.data.collections.new("LL_FaceFill_Receivers")
for o in list(rc.objects): rc.objects.unlink(o)
recv = [o for o in bpy.data.collections["01_Terrain"].all_objects if o.type == "MESH" and not o.name.startswith(("Tree_", "Bush_", "Grass_"))]
recv += [bpy.data.objects[n] for n in ("Footing_L", "Footing_R", "Gravel_Trench_L", "Gravel_Trench_R", "SubSlab_Gravel", "Tar_Coat_L", "Tar_Coat_R", "Sump_Pit_Liner", "French_Drain_Pipe")]
for o in recv:
    if o.name not in rc.objects: rc.objects.link(o)
ff.light_linking.receiver_collection = rc
bm = bpy.data.materials["Mat_Lamp_Bulb"]; principled(bm).inputs["Emission Strength"].default_value = 25
log("light linking receivers", len(rc.objects))

# 4. greener lawn
lm = bpy.data.materials["Mat_Lawn_PH"]; N = lm.node_tree.nodes; Lk = lm.node_tree.links; p = principled(lm)
if not any(n.name == "LawnTint" for n in N):
    src = p.inputs["Base Color"].links[0].from_socket
    t = N.new("ShaderNodeMix"); t.name = "LawnTint"; t.data_type = "RGBA"; t.blend_type = "MULTIPLY"; t.inputs[0].default_value = 0.85
    t.inputs[7].default_value = (0.42, 0.78, 0.30, 1)
    Lk.new(src, t.inputs[6]); Lk.new(t.outputs[2], p.inputs["Base Color"])

# 5. tornado: darker, base fades out (no hard stripes)
tm = bpy.data.materials["Mat_Tornado"]; p = principled(tm)
p.inputs["Base Color"].default_value = (0.13, 0.14, 0.16, 1)
for n in tm.node_tree.nodes:
    if n.type == "MAP_RANGE": n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = 2.0, 18.0, 0.0, 0.9

# 6. fuller canopy: scale remaining leaf cards up 1.6x about their own centres
me = bpy.data.meshes["jacaranda_tree_LOD_reduced"]; mats = list(me.materials)
leaf_idx = next(i for i, m in enumerate(mats) if m and "leaves" in m.name)
if not me.get("leaf_scaled_v2"):
    nF, nV, nL = len(me.polygons), len(me.vertices), len(me.loops)
    ls = np.empty(nF, np.int32); me.polygons.foreach_get("loop_start", ls); lt = np.empty(nF, np.int32); me.polygons.foreach_get("loop_total", lt)
    mi = np.empty(nF, np.int32); me.polygons.foreach_get("material_index", mi); lv = np.empty(nL, np.int32); me.loops.foreach_get("vertex_index", lv)
    co = np.empty(nV * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    pos = np.arange(nL); fst = np.repeat(ls, lt); ftot = np.repeat(lt, lt); nxt = lv[fst + (pos - fst + 1) % ftot]
    lab = np.arange(nV, dtype=np.int64)
    for it in range(100):
        old = lab.copy(); m_ = np.minimum(lab[lv], lab[nxt]); np.minimum.at(lab, lv, m_); np.minimum.at(lab, nxt, m_); lab = lab[lab]
        if np.array_equal(old, lab): break
    leaf_loops = np.repeat(mi == leaf_idx, lt); lverts = np.unique(lv[leaf_loops])
    u, inv = np.unique(lab[lverts], return_inverse=True); cnt = np.bincount(inv)
    cen = np.stack([np.bincount(inv, co[lverts, k]) / cnt for k in range(3)], 1)
    co[lverts] = cen[inv] + (co[lverts] - cen[inv]) * 1.6
    me.vertices.foreach_set("co", co.ravel()); me.update(); me["leaf_scaled_v2"] = True
    log("leaf cards scaled", len(u))

# 7. hero A: aim lower so sump + trench sit above the caption band
ca = bpy.data.objects["CAM_HERO_A_Sump"]; loc = Vector((3.05, -9.2, -2.35)); tgt = Vector((3.05, 0.0, -2.75))
ca.location = loc; ca.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
bpy.ops.wm.save_mainfile(); log("SAVED")
