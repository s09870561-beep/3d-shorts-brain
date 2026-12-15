"""CHUNK 3 (B12-B14, f864-1096): real surface well, raider pours poison from a clay jug (green stream down the shaft),
villager digs the well from inside, clean water rises, hauls up a bucket. Runs after d_chunk2.py (shared namespace)."""
import bpy, math
from mathutils import Vector, Matrix

def load_prop(name, coll=None):
    with bpy.data.libraries.load(rf"D:\3d shorts\assets\derinkuyu\props\{name.lower()}.blend", link=False) as (s_, d_):
        d_.objects = [n for n in s_.objects if n.startswith(name)][:1]
    o = d_.objects[0]; o.name = name; (coll or C_SET).objects.link(o); return o

# ---------------------------------------------------------------- real well on the surface (over the open shaft)
well = load_prop("PROP_well"); well.location = (16.6, 1.35, 0.0); well.rotation_euler = (0, 0, math.radians(15))
bpy.data.objects["WellRing"].hide_render = True; bpy.data.objects["WellRing"].hide_viewport = True

# poison: brighter, slightly glowing so it reads in the shaft
bp = next(n for n in M_POISON.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bp.inputs["Emission Color"].default_value = (*srgb("#8FD14F"), 1); bp.inputs["Emission Strength"].default_value = 0.6

# ---------------------------------------------------------------- the poisoner: raider tips a jug over the well (pour lands on "poison" f886)
pois = bpy.data.objects["Raider_poisoner"]; pois.animation_data_clear()
path(pois, [(1, 18.4, 1.3, 0.0, False), (862, 18.4, 1.3, 0.0, False), (866, 18.4, 1.3, 0.0, True), (942, 18.4, 1.3, 0.0, True),
            (946, 18.4, 1.3, 0.0, False)])
ctl_p, rig_p = cast("Raider_poisoner", "raider", f1=960, specials=((866, 940, "raider|pour", 1, None, 1.0),),
                    yaw={f: 180.0 for f in range(1, 961)})
jug = load_prop("PROP_jug", C_CAST)
hand_p = next(b.name for b in rig_p.data.bones if b.name.split(":")[-1].rsplit("_", 1)[0] == "RightHand")
attach(jug, rig_p, hand_p, 870, lambda hw: Matrix.Translation(hw.to_translation() + Vector((0, 0, -0.12))))
for f, s_ in [(1, 0.001), (865, 0.001), (866, 1.0), (942, 1.0), (943, 0.001)]:
    jug.scale = (s_,) * 3; jug.keyframe_insert("scale", frame=f)
# green stream falling down the open shaft into the surface well water (f886-918)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.1, depth=1.0, location=(0, 0, -0.5))
st = bpy.context.object; st.name = "PoisonStream"; link(st, C_FX); st.data.materials.append(M_POISON)
st.data.transform(Matrix.Translation((0, 0, 0)))
st.location = (16.75, 1.0, 0.9)                              # origin at the top: scale Z = length of the fall
for f, L in [(1, 0.001), (885, 0.001), (895, 8.8), (912, 8.8), (920, 0.001)]:
    st.scale = (1, 1, L); st.keyframe_insert("scale", frame=f)
ease_all(st)

# ---------------------------------------------------------------- level-3 villager: walks to the bottom, digs the well from inside, hauls water
m3 = bpy.data.objects["L3_villager_0"]
for o in [o for o in bpy.data.objects if o.name.startswith("CH_L3_villager_0")]:
    for c in [o] + list(o.children_recursive): bpy.data.objects.remove(c, do_unlink=True)
m3.animation_data_clear()
path(m3, [(1, -1.2, 2.6, L3[0], False), (520, -1.2, 2.6, L3[0], False), (528, -1.2, 2.6, L3[0], True),
          (930, -1.2, 2.6, L3[0]), (960, 9.5, 0.8, L3[0]), (975, 15.1, 0.8, -24.0), (1100, 15.1, 0.8, -24.0),
          (1834, 15.1, 0.8, -24.0, True), (1840, 15.1, 0.8, -24.0, False)])
ctl_m, rig_m = cast("L3_villager_0", "man", f1=1100,
                    specials=((976, 1000, "man|dig_pickaxe", 14, 60, 1.0), (1056, 1096, "man|pull_rope", 1, None, 1.0)),
                    yaw={**{f: -90.0 for f in range(1, 930)}, **{f: 0.0 for f in range(975, 1101)}})
# bucket of clean water hauled up from the new well (f1058-1092)
bk = load_prop("PROP_bucket", C_CAST)
for f, p_, s_ in [(1, (16.6, 0.8, -25.2), 0.001), (1050, (16.6, 0.8, -25.2), 0.001), (1054, (16.6, 0.8, -25.2), 1.0),
                  (1092, (15.75, 0.8, -23.15), 1.0)]:
    bk.location = p_; bk.scale = (s_,) * 3; bk.keyframe_insert("location", frame=f); bk.keyframe_insert("scale", frame=f)
ease_all(bk)
# ---------------------------------------------------------------- liquids fill their wells FROM THE BOTTOM (columns, not floating slabs)
for old in ("Water_deep", "Poison_surface"):
    bpy.data.objects[old].hide_render = True; bpy.data.objects[old].hide_viewport = True
def liquid(name, z_bottom, height, f0, f1, m):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object; ob.name = name; link(ob, C_FX); ob.data.materials.append(m)
    for v in ob.data.vertices: v.co = Vector((16.02 if v.co.x < 0 else 17.18, 0.02 if v.co.y < 0 else 1.58, 0.0 if v.co.z < 0 else 1.0))   # flush with the cut face
    ob.location = (0, 0, z_bottom)
    for f, sxy, h in [(1, 0.001, 0.001), (f0 - 1, 0.001, 0.001), (f0, 1.0, 0.001), (f1, 1.0, height)]:
        ob.scale = (sxy, sxy, h); ob.keyframe_insert("scale", frame=f)
    ease_all(ob)
    for fc in fcurves(ob.animation_data.action):
        if fc.array_index < 2:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    return ob
bw = next(n for n in M_WATER.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bw.inputs["Base Color"].default_value = (*srgb("#7FB8D8"), 1); bw.inputs["Roughness"].default_value = 0.08
liquid("Poison_column", -8.0, 1.3, 889, 920, M_POISON)
liquid("Water_column", -27.0, 2.7, 998, 1045, M_WATER)
print("CHUNK 3: well prop, poisoner + jug + stream, L3 villager dig + bucket, liquid columns")

# ======================================================================== IMPROVEMENTS (review of chunk 3)
from mathutils import Euler
# 1+2) liquids: murky glossy poison, dark clear water, both with animated ripples
def liquid_look(m, base, rough, transmission, emit_hex=None, emit=0.0):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(base), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = 1.33
    try: b.inputs["Transmission Weight"].default_value = transmission
    except KeyError: pass
    if emit_hex: b.inputs["Emission Color"].default_value = (*srgb(emit_hex), 1); b.inputs["Emission Strength"].default_value = emit
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    for f, z in [(1, 0.0), (2088, 40.0)]:                       # drifting ripples
        mp.inputs["Location"].default_value[2] = z; mp.inputs["Location"].keyframe_insert("default_value", index=2, frame=f)
    bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.35; bm_.inputs["Distance"].default_value = 0.02
    nt.links.new(nz.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], b.inputs["Normal"])
liquid_look(M_POISON, "#5A7A26", 0.06, 0.15, "#7FB536", 0.55)
liquid_look(M_WATER, "#1F4A5E", 0.03, 0.75)

# 3) dive: handled in d_blockout camera keys (further from the face)

# 4) poisoner in FRONT of the well, tipping the jug in full view
pois_ctl = bpy.data.objects["CH_Raider_poisoner"]
for fc in fcurves(pois_ctl.animation_data.action):
    if fc.data_path == "location":
        for kp in fc.keyframe_points: kp.co[1] = {0: 17.75, 1: 0.35, 2: 0.0}[fc.array_index]; kp.handle_left[1] = kp.handle_right[1] = kp.co[1]
    if fc.data_path == "rotation_euler" and fc.array_index == 2:
        for kp in fc.keyframe_points: kp.co[1] = math.radians(150 - 90); kp.handle_left[1] = kp.handle_right[1] = kp.co[1]

# 5) wobbling stream + splash where it lands
nz_tex = bpy.data.textures.get("stream_wobble") or bpy.data.textures.new("stream_wobble", "CLOUDS"); nz_tex.noise_scale = 0.35
flow = bpy.data.objects.new("StreamFlow", None); C_FX.objects.link(flow)
for f, z in [(880, 0.0), (925, -12.0)]:
    flow.location = (0, 0, z); flow.keyframe_insert("location", frame=f)
for fc in fcurves(flow.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
stm = bpy.data.objects["PoisonStream"]
sb = stm.modifiers.new("seg", "SUBSURF"); sb.levels = sb.render_levels = 2
dw = stm.modifiers.new("wobble", "DISPLACE"); dw.texture = nz_tex; dw.texture_coords = "OBJECT"; dw.texture_coords_object = flow
dw.strength = 0.08; dw.direction = "X"
burst("Poison_splash", (16.6, 0.8, -6.6), 893, 50, M_POISON, 0.045, 2.5, life=16)

# 6) oil lamp in the new tunnel so the villager reads
lamp("Lamp_well", 13.4, -22.0, sched(940, 15), y=1.1)

# 7) red X on the poisoned well, green tick on the clean one ("Now they cannot touch your water", f1051-1096)
def mark_mat(name, hexc):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*srgb(hexc), 1); b.inputs["Emission Color"].default_value = (*srgb(hexc), 1)
    b.inputs["Emission Strength"].default_value = 4.0; return m
def bar(name, L, w, rot_deg, m, off=(0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name
    o.scale = (L, 0.12, w); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = (0, math.radians(rot_deg), 0); o.location = (off[0], 0, off[1]); o.data.materials.append(m)
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.08; bv.segments = 3; return o
def mark(name, parts, loc, f_on):
    root = bpy.data.objects.new(name, None); C_FX.objects.link(root); root.location = loc
    for p_ in parts: p_.parent = root; link(p_, C_FX)
    for f, s_ in [(1, 0.001), (f_on - 1, 0.001), (f_on + 5, 1.15), (f_on + 9, 1.0), (1096, 1.0), (1100, 0.001)]:
        root.scale = (s_,) * 3; root.keyframe_insert("scale", frame=f)
    ease_all(root); return root
M_RED, M_GREEN = mark_mat("mark_red", "#FF3B30"), mark_mat("mark_green", "#34C759")
mark("Mark_poisoned", [bar("X_a", 1.7, 0.36, 45, M_RED), bar("X_b", 1.7, 0.36, -45, M_RED)], (19.0, -0.4, -5.6), 1058)
# tick: short stroke down-right into the vertex, long stroke up-right out of it (vertex at 0,0)
mark("Mark_clean", [bar("V_a", 0.80, 0.36, 45, M_GREEN, (-0.28, 0.28)), bar("V_b", 1.62, 0.36, -55, M_GREEN, (0.46, 0.66))], (19.0, -0.4, -25.1), 1068)

# 8) rock chips from the pickaxe at the bottom (clip impact frame 34 -> scene f996)
burst("WellDig_chips", (16.0, 0.6, -23.9), 995, 45, M_TUFF, 0.08, 3.0, life=26)

# 9) rope from the villager's hands to the bucket while he hauls (f1054-1094)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.015, depth=1.0)
rope = bpy.context.object; rope.name = "BucketRope"; link(rope, C_FX)
M_ROPE = mat("rope", srgb("#8A6A44"), 0.9); rope.data.materials.append(M_ROPE)
grip = Vector((15.55, 0.8, -22.75))
for f in range(1050, 1097, 2):
    sc.frame_set(f); bpy.context.view_layer.update()
    top = bk.matrix_world.translation + Vector((0, 0, 0.36))
    d = grip - top; L = max(0.02, d.length)
    rope.location = (grip + top) / 2; rope.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    rope.scale = (1, 1, L) if f >= 1054 else (0.001, 0.001, 0.001)
    rope.keyframe_insert("location", frame=f); rope.keyframe_insert("rotation_euler", frame=f); rope.keyframe_insert("scale", frame=f)
for f in (1, 1098):
    rope.scale = (0.001,) * 3; rope.keyframe_insert("scale", frame=f)
print("CHUNK 3 improvements: liquids, poisoner in front, wobble stream + splash, tunnel lamp, X/tick marks, dig chips, rope")
