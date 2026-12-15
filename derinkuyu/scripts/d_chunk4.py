"""CHUNK 4 (B15-B17, f1099-1481): animals outside -> stables carved, animals walk down their own ramp -> city carved deeper
with kitchen / wine press / chapel props landing on their words -> 85 m dimension line + stats -> real villager crowd fills
every room. Runs after d_chunk3.py (shared namespace: load_prop, cast, path, person, lamp, sched, burst, reveal, ...)."""
import bpy, math, json, random
from mathutils import Vector, Matrix
random.seed(44)

def pop_in(ob, f_on, f_off=None, arc=0.8):
    """arc-and-settle entrance: drops in from above with a 5% overshoot (STUDY sec. 6)."""
    base = ob.location.copy()
    keys = [(1, base + Vector((0, 0, arc)), 0.001), (f_on - 1, base + Vector((0, 0, arc)), 0.001),
            (f_on + 6, base - Vector((0, 0, 0.04)), 1.05), (f_on + 10, base, 1.0)]
    if f_off: keys += [(f_off, base, 1.0), (f_off + 5, base, 0.001)]
    s0 = ob.scale.copy()
    for f, p_, s_ in keys:
        ob.location = p_; ob.scale = s0 * s_; ob.keyframe_insert("location", frame=f); ob.keyframe_insert("scale", frame=f)
    ease_all(ob)

def prop(name, loc, rot_z=0.0, f_on=None, scale=1.0, coll=None):
    o = load_prop(name, coll or C_SET); o.location = loc; o.rotation_euler = (0, 0, math.radians(rot_z)); o.scale = (scale,) * 3
    if f_on: pop_in(o, f_on)
    return o

def load_prop_copy(name):
    with bpy.data.libraries.load(rf"D:\3d shorts\assets\derinkuyu\props\{name.lower()}.blend", link=False) as (s_, d_):
        d_.objects = [n for n in s_.objects if n.startswith(name)][:1]
    return d_.objects[0]

# ---------------------------------------------------------------- 1) stable ramp (surface -> stables floor), carved with the stables
_A, _B = Vector((-26.0, 0.0, 0.0)), Vector((-19.2, 0.0, -6.0))
_L = (_B - _A).length; _ang = math.atan2(-(_B.z - _A.z), _B.x - _A.x)
bpy.ops.mesh.primitive_cube_add(size=1)
sr = bpy.context.object; sr.name = "CUT_stable_ramp"
for v in sr.data.vertices:
    v.co = Vector((0.0 if v.co.x < 0 else _L + 0.8, PASS_Y[0] if v.co.y < 0 else 3.2, -0.4 if v.co.z < 0 else 2.6))
sr.data.materials.append(M_CUT); link(sr, C_CUT); sr.display_type = "WIRE"; sr.hide_render = True
sr.location = _A; sr.rotation_euler = (0, _ang, 0)
sr.scale = (0.001, 1, 1); sr.keyframe_insert("scale", frame=1160)
sr.scale = (1, 1, 1); sr.keyframe_insert("scale", frame=1186); ease_all(sr)
burst("Stable_carve_chips", (-16.0, -0.2, -4.4), 1172, 60, M_TUFF, 0.08, 3.5, life=26)
ramp_z2 = lambda x: max(-6.0, min(0.0, (x - _A.x) * (_B.z - _A.z) / (_B.x - _A.x)))

# stables furniture: hay + trough pop in after the carve (on "stables" f1174 -> settle by ~1200)
prop("PROP_hay", (-17.4, 3.6, -6.0), 90, f_on=1192, scale=0.6)
prop("PROP_hay", (-13.6, 4.0, -6.0), 85, f_on=1196, scale=0.6)
prop("PROP_trough", (-15.2, 1.6, -6.0), 0, f_on=1200)

# ---------------------------------------------------------------- 2) animals from the user's pack (rigged + Walk/Idle), led down the ramp
def animal(fbx, name, height, keys, walk_spans):
    bo, ba = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=rf"D:\3d shorts\assets\derinkuyu\animals\{fbx}.fbx")
    new = [o for o in bpy.data.objects if o not in bo]; acts = [a for a in bpy.data.actions if a not in ba]
    arm = next(o for o in new if o.type == "ARMATURE"); meshes = [o for o in new if o.type == "MESH"]
    for o in new: link(o, C_CAST)
    for m in meshes:                                   # the pack's FBX materials import with alpha 0 (invisible) -> opaque
        for sl in m.material_slots:
            if sl.material and sl.material.node_tree:
                b = next((n for n in sl.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if b: b.inputs["Alpha"].default_value = 1.0
                try: sl.material.surface_render_method = "DITHERED"
                except Exception: pass
                # 4) fur-like look instead of flat colour: keep the base hue, add fine noise variation + high roughness
                if b and not b.inputs["Base Color"].is_linked:
                    nt = sl.material.node_tree; base = tuple(b.inputs["Base Color"].default_value)
                    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180.0; nz.inputs["Detail"].default_value = 6.0
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.55
                    mx.inputs["A"].default_value = base
                    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (0.55, 0.52, 0.48, 1); rp.color_ramp.elements[1].color = (1.15, 1.1, 1.05, 1)
                    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
                    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.004
                    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
                    b.inputs["Roughness"].default_value = 0.85
                    try: b.inputs["Sheen Weight"].default_value = 0.4
                    except KeyError: pass
    import re
    base = lambda a: re.sub(r"\.\d+$", "", a.name)
    walk = next(a for a in acts if base(a).endswith("|Walk")); idle = next(a for a in acts if base(a).endswith("|Idle"))
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = [m.evaluated_get(dg).matrix_world @ v.co for m in meshes for v in m.evaluated_get(dg).data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    k = height / (mx.z - mn.z)
    head = next((b for b in arm.pose.bones if "head" in b.name.lower()), None)
    hp = arm.matrix_world @ head.head if head else Vector((0, mx.y, 0))
    fwd = math.atan2(hp.y - (mn.y + mx.y) / 2, hp.x - (mn.x + mx.x) / 2)        # where the head points (rest)
    ctl = bpy.data.objects.new("AN_" + name, None); C_CAST.objects.link(ctl)
    arm.parent = ctl; arm.location = arm.location - Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    ctl.scale = (k,) * 3
    # path + heading
    prev = None
    for f, x, y, z, vis in keys:
        ctl.location = (x, y, z); ctl.keyframe_insert("location", frame=f)
        if prev is not None and (Vector((x, y)) - Vector(prev[1:3])).length > 0.05:
            h = math.atan2(y - prev[2], x - prev[1]); ctl.rotation_euler = (0, 0, h - fwd)
            ctl.keyframe_insert("rotation_euler", frame=prev[0]); ctl.keyframe_insert("rotation_euler", frame=f)
        ctl.scale = (k,) * 3 if vis else (0.0001,) * 3; ctl.keyframe_insert("scale", frame=f)
        prev = (f, x, y, z)
    for fc in fcurves(ctl.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "scale" else "LINEAR"
    # NLA: idle everywhere, walk loops inside walk spans
    arm.animation_data_create(); arm.animation_data.action = None
    t = arm.animation_data.nla_tracks.new(); s_ = t.strips.new("idle", 1, idle)
    try: s_.action_slot = idle.slots[0]
    except Exception: pass
    s_.repeat = 2100 / max(1, idle.frame_range[1] - idle.frame_range[0])
    for (f0, f1) in walk_spans:
        tw = arm.animation_data.nla_tracks.new(); w_ = tw.strips.new("walk", f0, walk)
        try: w_.action_slot = walk.slots[0]
        except Exception: pass
        w_.repeat = (f1 - f0) / max(1, walk.frame_range[1] - walk.frame_range[0]); w_.blend_in = w_.blend_out = 4
    return ctl

# B15: outside on the surface at the stable ramp mouth (f1099-1188); B16: walk down into the stables (f1190-1250)
def down_ramp(f0, f1, x0, x1, y):
    n = 10; out = []
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t
        out.append((round(f0 + (f1 - f0) * t), x, y, ramp_z2(x), True))
    return out
animal("Donkey", "donkey", 1.35,
       [(1, -28.5, 1.6, 0.0, False), (1096, -28.5, 1.6, 0.0, False), (1099, -28.5, 1.6, 0.0, True), (1190, -28.5, 1.6, 0.0, True),
        (1198, -26.2, 1.6, 0.0, True)] + down_ramp(1200, 1246, -26.0, -19.4, 1.6) + [(1262, -16.6, 2.4, -6.0, True)],
       [(1188, 1266)])
animal("Cow", "cow", 1.4,
       [(1, -31.0, 2.6, 0.0, False), (1096, -31.0, 2.6, 0.0, False), (1099, -31.0, 2.6, 0.0, True), (1204, -31.0, 2.6, 0.0, True),
        (1214, -26.2, 2.4, 0.0, True)] + down_ramp(1216, 1262, -26.0, -19.6, 2.4) + [(1280, -18.0, 3.4, -6.0, True)],
       [(1202, 1284)])
for o in [o for o in bpy.data.objects if o.name.startswith("Animal_")]: o.hide_render = True; o.hide_viewport = True

# villager leading them (walks ahead of the donkey with a rope-pull pose at the top of the ramp)
ld = bpy.data.objects["Villager_leader"]; ld.animation_data_clear()
path(ld, [(1, -27.0, 1.0, 0.0, False), (1096, -27.0, 1.0, 0.0, False), (1099, -27.0, 1.0, 0.0, True), (1186, -27.0, 1.0, 0.0),
          (1196, -25.6, 1.0, 0.0), (1240, -19.0, 1.0, ramp_z2(-19.0)), (1256, -15.0, 1.6, -6.0),
          (1834, -15.0, 1.6, -6.0, True), (1840, -15.0, 1.6, -6.0, False)])
cast("Villager_leader", "man", f1=1300, specials=((1150, 1188, "man|pull_rope", 1, None, 1.0),),
     yaw={f: 180.0 for f in range(1099, 1188)})

# the raider eyeing them (B15, "still outside")
ry = person("Raider_eyeing", M_RAIDER)
path(ry, [(1, -33.5, 7.0, 0.0, False), (1096, -33.5, 7.0, 0.0, False), (1099, -33.5, 7.0, 0.0, True), (1160, -31.5, 5.6, 0.0),
          (1186, -31.5, 5.6, 0.0, True), (1190, -31.5, 5.6, 0.0, False)])
cast("Raider_eyeing", "raider", f1=1200, yaw={f: -60.0 for f in range(1160, 1200)})

# ---------------------------------------------------------------- 3) kitchen / wine press / chapel land on their words
# kitchen (L4 floor -35) on "kitchens" f1309: cauldron over a hearth fire + amphoras
prop("PROP_cauldron", (-6.0, 2.6, L4[0]), 0, f_on=1307, scale=1.4)
bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.35, radius2=0.0, depth=0.7, location=(-6.0, 2.6, L4[0] + 0.32))
hf = bpy.context.object; hf.name = "Hearth_fire"; link(hf, C_FX); hf.data.materials.append(M_FIRE); pop_in(hf, 1309, arc=0.0)
hl = bpy.data.lights.new("Hearth_light", "POINT"); hl.color = (1.0, 0.5, 0.2); hl.shadow_soft_size = 0.2
hlo = bpy.data.objects.new("Hearth_light", hl); hlo.location = (-6.0, 2.0, L4[0] + 0.9); C_LGT.objects.link(hlo)
for f, e in [(1, 0), (1308, 0), (1312, 160), (1835, 160), (1842, 0)]: hl.energy = e; hl.keyframe_insert("energy", frame=f)
for j, x in enumerate((-9.6, -8.9, -2.6)): prop("PROP_amphora", (x, 4.3, L4[0]), random.uniform(0, 360), f_on=1311 + j * 3)
# wine (L5 floor -47) on "wine presses" f1330: press + amphora rows
prop("PROP_winepress", (5.0, 3.0, L5[0]), 20, f_on=1328, scale=1.1)
for j in range(5): prop("PROP_amphora", (0.2 + j * 0.55, 4.7, L5[0]), random.uniform(0, 360), f_on=1332 + j * 2)
# chapel (L6 floor -59) on "chapel" f1357: stone altar + two candles + the warm lamp already in the plan
bpy.ops.mesh.primitive_cube_add(size=1, location=(-2.0, 4.6, L6[0] + 0.5))
alt = bpy.context.object; alt.name = "Chapel_altar"; alt.scale = (1.6, 0.8, 1.0); link(alt, C_SET); alt.data.materials.append(M_DOOR)
bv = alt.modifiers.new("bev", "BEVEL"); bv.width = 0.05; bv.segments = 2
pop_in(alt, 1355)
for j, x in enumerate((-2.55, -1.45)): lamp(f"Chapel_candle_{j}", x, L6[0] + 1.25, sched(1358 + j * 2, 20 + j), y=4.6)

# room highlights on their words (peach outline, like the reference's "This is a..." outline)
outline_rect("Outline_kitchen", -12.0, 6.0, L4[0], L4[1], 1309, 1322, 1352, width=0.32)
outline_rect("Outline_wine", -4.0, 12.0, L5[0], L5[1], 1330, 1343, 1372, width=0.32)
outline_rect("Outline_chapel", -8.0, 4.0, L6[0], L6[1] + 1.6, 1357, 1370, 1394, width=0.32)

# ---------------------------------------------------------------- 4) 85 m dimension line down the right edge (draws on f1384-1400)
DX = 15.0
cu = bpy.data.curves.new("Dim85", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY")
pts = [(DX - 0.8, -0.3, 0.0), (DX, -0.3, 0.0), (DX, -0.3, -85.0), (DX - 0.8, -0.3, -85.0)]
sp.points.add(len(pts) - 1)
for p_, c in zip(sp.points, pts): p_.co = (*c, 1)
cu.bevel_depth = 0.28; cu.bevel_resolution = 2
M_DIM = mark_mat("dim_yellow", "#FFD23F"); cu.materials.append(M_DIM)
dim = bpy.data.objects.new("Dim85", cu); C_FX.objects.link(dim)
reveal(dim, [(1, 0.0), (1384, 0.0), (1402, 1.0)])
for f, s_ in [(1, 0.001), (1383, 0.001), (1384, 1.0), (1478, 1.0), (1484, 0.001)]:
    dim.scale = (s_,) * 3; dim.keyframe_insert("scale", frame=f)
for fc in fcurves(dim.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "scale" else "LINEAR"

# ---------------------------------------------------------------- 5) crowd: real villagers (posed, static, light) replace the capsules
def bake_pose(tag, frame, name):
    cap = person("_bake_" + name, M_FAMILY); ctl, rig = instance(tag, "_bake_" + name)
    act = bpy.data.actions[f"{tag}|breathing_idle"]; rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    sc.frame_set(frame); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    meshes = [c for c in ctl.children_recursive if c.type == "MESH"]
    out = []
    for m in meshes:
        e = m.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
        me.transform(m.matrix_world); out.append(me)
    joined = bpy.data.objects.new(name, out[0]); C_SET.objects.link(joined)
    for me in out[1:]:
        o2 = bpy.data.objects.new(name + "_p", me); C_SET.objects.link(o2)
        bpy.ops.object.select_all(action="DESELECT"); joined.select_set(True); o2.select_set(True)
        bpy.context.view_layer.objects.active = joined; bpy.ops.object.join()
    vs = [v.co for v in joined.data.vertices]
    c = Vector(((min(v.x for v in vs) + max(v.x for v in vs)) / 2, (min(v.y for v in vs) + max(v.y for v in vs)) / 2, min(v.z for v in vs)))
    joined.data.transform(Matrix.Translation(-c)); joined.hide_render = joined.hide_viewport = True
    for o in [ctl] + list(ctl.children_recursive) + [cap]: bpy.data.objects.remove(o, do_unlink=True)
    return joined.data
POSED = [bake_pose("man", 10, "CrowdSrc_man"), bake_pose("woman", 10, "CrowdSrc_woman"), bake_pose("woman", 60, "CrowdSrc_woman2")]
for cap in [o for o in bpy.data.objects if o.name.startswith("Crowd_")]:
    cap.hide_render = True; cap.hide_viewport = True
    i = int(cap.name.split("_")[1]); me = POSED[i % 3]
    o = bpy.data.objects.new("CrowdP_%02d" % i, me); C_CAST.objects.link(o)
    o.parent = cap; o.matrix_parent_inverse = Matrix.Identity(4)
    o.rotation_euler = (0, 0, math.radians(random.uniform(-160, -20)))     # roughly facing the camera
    o.scale = (1.0 / 1.0,) * 3 if i % 3 == 0 else (0.97,) * 3
    if i % 7 == 3: o.scale = (0.7,) * 3                                       # a few children

# ---------------------------------------------------------------- 1) glowing beehive: warm light pours out of every room
ROOMS = [("L1", L1, -7.6, 8.0, 520), ("L2", L2, -10.0, 6.0, 512), ("L3", L3, -6.0, 10.0, 528), ("L4", L4, -12.0, 6.0, 1292),
         ("L5", L5, -4.0, 12.0, 1314), ("L6", L6, -8.0, 4.0, 1336), ("L7", L7, -14.0, 2.0, 1358), ("L8", L8, -6.0, 12.0, 1380)]
for nm, (zf, zc), x0, x1, f_on in ROOMS:
    for j, xx in enumerate((x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7)):
        ld_ = bpy.data.lights.new(f"Glow_{nm}_{j}", "POINT"); ld_.color = (1.0, 0.62, 0.3); ld_.shadow_soft_size = 0.6
        lo_ = bpy.data.objects.new(f"Glow_{nm}_{j}", ld_); lo_.location = (xx, 2.4, zf + 1.6); C_LGT.objects.link(lo_)
        for f, e in [(1, 0), (max(2, f_on), 0), (f_on + 8, 450), (641, 450 if f_on < 600 else 0), (645, 0 if f_on < 600 else 0),
                     (740, 0), (752, 450 if f_on < 700 else 0), (1840 + 5 * j, 450 if f_on < 1840 else 0), (1846 + 5 * j, 0),
                     (1984, 0), (1992, 450)]:
            ld_.energy = e; ld_.keyframe_insert("energy", frame=f)
        for fc in fcurves(ld_.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# 1) "twenty thousand": the L2 room is packed (pops in from f1428, empties with everyone else at f1835)
for i in range(26):
    me = POSED[i % 3]; x = random.uniform(-9.4, 5.4); y = random.uniform(1.4, 4.8)
    o = bpy.data.objects.new("CrowdL2_%02d" % i, me); C_CAST.objects.link(o)
    o.location = (x, y, L2[0]); o.rotation_euler = (0, 0, math.radians(random.uniform(-150, -30)))
    sz = 0.7 if i % 8 == 5 else random.uniform(0.95, 1.03); f = 1426 + (i % 10); fl = 1834 + (i % 6) * 4
    for ff, s_ in [(1, 0.0001), (f - 1, 0.0001), (f + 4, sz), (fl, sz), (fl + 5, 0.0001)]:
        o.scale = (s_,) * 3; o.keyframe_insert("scale", frame=ff)

# 5) every new level is carved with a dust burst + chips (cutter f0+6 .. f0+24)
for nm, (zf, zc), x0, x1, f_on in ROOMS[3:]:
    burst(f"Carve_{nm}", ((x0 + x1) / 2, -0.25, zf + 1.6), f_on - 16, 70, M_TUFF, 0.09, 4.0, life=28)
    burst(f"CarveB_{nm}", ((x0 + x1) / 2 - 3.0, -0.25, zf + 1.0), f_on - 12, 50, M_TUFF, 0.12, 3.0, life=30)

# 6) 85 m line: end caps + a tick every 10 m (pop in as the line finishes drawing)
for k in range(0, 9):
    z = -k * 10.0 if k < 9 else -85.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(DX - 0.35, -0.3, z))
    tk = bpy.context.object; tk.name = f"Dim85_tick_{k}"; tk.scale = (0.7, 0.2, 0.18); link(tk, C_FX); tk.data.materials.append(M_DIM)
    fo = 1386 + k * 2
    for f, s_ in [(1, 0.0001), (fo, 0.0001), (fo + 3, 1.0), (1478, 1.0), (1484, 0.0001)]:
        tk.scale = (0.7 * s_, 0.2 * s_, 0.18 * s_); tk.keyframe_insert("scale", frame=f)
for zc_, nm in ((0.0, "top"), (-85.0, "bot")):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(DX - 0.6, -0.3, zc_))
    cp = bpy.context.object; cp.name = f"Dim85_cap_{nm}"; link(cp, C_FX); cp.data.materials.append(M_DIM)
    for f, s_ in [(1, 0.0001), (1384 if nm == "top" else 1401, 0.0001), (1387 if nm == "top" else 1404, 1.0), (1478, 1.0), (1484, 0.0001)]:
        cp.scale = (1.6 * s_, 0.24 * s_, 0.3 * s_); cp.keyframe_insert("scale", frame=f)
cu.bevel_depth = 0.34

# glitch fix: fast camera moves stay crisp (lower shutter only on the whip + the big pull-out)
try:
    if sc.animation_data and sc.animation_data.action:
        for fc in [fc for fc in fcurves(sc.animation_data.action) if "motion_blur_shutter" in fc.data_path]:
            while fc.keyframe_points: fc.keyframe_points.remove(fc.keyframe_points[0])
    for f, sh in [(1, 0.5), (1094, 0.5), (1098, 0.12), (1122, 0.12), (1128, 0.5), (1256, 0.5), (1262, 0.1), (1452, 0.1),
                  (1458, 0.5)]:
        sc.render.motion_blur_shutter = sh; sc.keyframe_insert(data_path="render.motion_blur_shutter", frame=f)
    for fc in fcurves(sc.animation_data.action):
        if "motion_blur_shutter" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
            print("shutter keys:", [(int(k.co[0]), k.co[1]) for k in fc.keyframe_points])
except Exception as e:
    print("shutter keys failed:", e)

# ---------------------------------------------------------------- 6) stats + camera (pull-out reveals L4-L6 as they are carved)
stats = json.load(open(ROOT + r"\vo\stats.json"))
stats = [s for s in stats if s["text"] not in ("85 M", "20,000")] + [{"text": "85 M", "f0": 1396, "f1": 1430}, {"text": "20,000", "f0": 1433, "f1": 1478}]
json.dump(stats, open(ROOT + r"\vo\stats.json", "w"), indent=1)
print("CHUNK 4: stable ramp + props, donkey + cow + leader + raider, kitchen/wine/chapel, 85 m line, crowd", len(POSED), "poses, stats")
