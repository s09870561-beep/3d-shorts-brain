"""HOOK v2 (f1-157): intact hillside -> pick strike + sparks -> hillside slices open in a dust burst ->
tunnel bores in -> flaming arrow volley + rack focus -> family dives in -> raiders' torch shadows flood the chamber.
Executed from d_blockout.py (shares its namespace: box, cyl, person, path, mat, srgb, ease_all, C_* collections, K, focus)."""
import bpy, bmesh, math, random
from mathutils import Vector
random.seed(11)

M_SPARK = mat("spark", srgb("#FFB347"), 0.4, emit=25)
M_FIRE = mat("fire", srgb("#FF7A1A"), 0.4, emit=18)
M_ARROW = mat("arrow_shaft", srgb("#5A3E28"), 0.8)

def dust_mat(name, hexc, density):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*srgb(hexc), 1); v.inputs["Density"].default_value = density
    nt.links.new(v.outputs[0], out.inputs["Volume"]); return m
M_DUST = dust_mat("dust_volume", "#D2A877", 0.22)

# ---------------------------------------------------------------- 1) the intact hillside wedge (hides the cut face at f1)
bm = bmesh.new()
X0, X1 = -28.0, 16.0
prof = [(-0.03, 0.0), (-0.03, -16.0), (-16.0, -16.0), (-16.0, -11.0)]   # (y, z) profile: top slopes from z0@y0 to z-11@y-16
vs = [bm.verts.new((x, y, z)) for x in (X0, X1) for (y, z) in prof]
n = len(prof)
bm.faces.new([vs[i] for i in range(n)][::-1]); bm.faces.new([vs[n + i] for i in range(n)])
for i in range(n):
    j = (i + 1) % n; bm.faces.new([vs[i], vs[j], vs[n + j], vs[n + i]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("HillWedge"); bm.to_mesh(me); bm.free()
wedge = bpy.data.objects.new("HillWedge", me); C_SET.objects.link(wedge); me.materials.append(M_TUFF)
# grass/ground colour on the sloped top face (material slot 1)
M_SLOPE = mat("hill_grass_blockout", srgb("#8E9A55"), 0.95); me.materials.append(M_SLOPE)
for poly in me.polygons:
    if poly.normal.z > 0.3: poly.material_index = 1
# collapse: holds still to f11, then drops away (gravity ease-in) with a slight forward tilt, gone by f40
wedge.location = (0, 0, 0); wedge.rotation_euler = (0, 0, 0)
wedge.keyframe_insert("location", frame=11); wedge.keyframe_insert("rotation_euler", frame=11)
wedge.location = (0, -5.0, -34.0); wedge.rotation_euler = (math.radians(-18), 0, 0)
wedge.keyframe_insert("location", frame=34); wedge.keyframe_insert("rotation_euler", frame=34)
for fc in (wedge.animation_data.action.fcurves if hasattr(wedge.animation_data.action, "fcurves") else
           [fc for l in wedge.animation_data.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]):
    for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.easing = "EASE_IN"; k.handle_left_type = k.handle_right_type = "AUTO"
    fc.keyframe_points[0].interpolation = "QUAD"
wedge.keyframe_insert("hide_render", frame=34); wedge.hide_render = True; wedge.keyframe_insert("hide_render", frame=40)
wedge.hide_viewport = False

# ---------------------------------------------------------------- 2) dust burst along the cut line (FIX 3: denser, brighter, sunlit, rising)
M_DUST = dust_mat("dust_volume_bright", "#F0D4AC", 0.16)
_dv = next(n for n in M_DUST.node_tree.nodes if n.type == "PRINCIPLED_VOLUME")
_dv.inputs["Emission Strength"].default_value = 0.06; _dv.inputs["Emission Color"].default_value = (*srgb("#FFE2B8"), 1)
_dv.inputs["Anisotropy"].default_value = 0.35                          # forward-scatter: glows when backlit by the sun
for i in range(36):
    x = random.uniform(-19, -2); z = random.uniform(-14, -4); f0 = 11 + int(random.uniform(0, 8))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(x, -0.8, z))
    p = bpy.context.object; p.name = f"DustPuff_{i:02d}"; p.data.materials.append(M_DUST); link(p, C_FX)
    p.scale = (0.01,) * 3; p.keyframe_insert("scale", frame=f0)
    s_ = random.uniform(1.6, 2.8); p.scale = (s_, s_ * 0.8, s_); p.location.z = z + 1.8; p.location.y = -1.2
    p.keyframe_insert("scale", frame=f0 + 12); p.keyframe_insert("location", frame=f0 + 12)
    p.scale = (s_ * 1.15,) * 3; p.location.z = z + 3.8; p.location.y = -1.6
    p.keyframe_insert("scale", frame=f0 + 26); p.keyframe_insert("location", frame=f0 + 26)
    p.scale = (0.01,) * 3; p.location.z = z + 5.0; p.keyframe_insert("scale", frame=f0 + 42); p.keyframe_insert("location", frame=f0 + 42)
    p.location = (x, -0.8, z); p.keyframe_insert("location", frame=f0)
    ease_all(p)

# ---------------------------------------------------------------- 3) pick strike: sparks + rock chips (particle bursts)
def burst(name, loc, frame, count, mat_, size, speed, life=26):
    bpy.ops.mesh.primitive_plane_add(size=0.6, location=loc, rotation=(math.radians(90), 0, 0))
    em = bpy.context.object; em.name = name; link(em, C_FX); em.hide_render = True
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(0, 0, -500))
    inst = bpy.context.object; inst.name = name + "_inst"; inst.data.materials.append(mat_); link(inst, C_FX)
    ps = em.modifiers.new(name, "PARTICLE_SYSTEM").particle_system.settings
    ps.count = count; ps.frame_start = frame; ps.frame_end = frame + 2; ps.lifetime = life; ps.lifetime_random = 0.5
    ps.emit_from = "FACE"; ps.normal_factor = -speed; ps.factor_random = speed * 0.6
    ps.render_type = "OBJECT"; ps.instance_object = inst; ps.particle_size = size; ps.size_random = 0.6
    ps.use_rotations = True; ps.angular_velocity_factor = 4.0
    em.show_instancer_for_render = False
    return em
for f, loc in ((10, (-13.45, 0.4, 0.05)), (42, (-13.3, 0.4, -0.4))):        # "dig" f10, "rock" f42 = pickaxe impact at the ramp mouth
    burst(f"Sparks_f{f}", loc, f - 1, 70, M_SPARK, 0.035, 6.0, life=14)
    burst(f"Chips_f{f}", loc, f - 1, 45, M_TUFF, 0.09, 4.0, life=30)
# continuous chip stream while the tunnel bores in (f20-60)
em = burst("Chips_bore", (-7.0, -0.2, -3.8), 20, 160, M_TUFF, 0.07, 3.0, life=24)
em.particle_systems[0].settings.frame_end = 60

# ---------------------------------------------------------------- 4) ridge + 6 raiders with torches (lit, long shadows)
ridge = box("Ridge", -36, -2, 7, 30, -1, 3.2, M_GRND)
TORCH_LIGHTS = []
raider_objs = [bpy.data.objects[f"Raider_{i}"] for i in range(3)] + [person(f"Raider_{i}", M_RAIDER) for i in range(3, 6)]
# FIX 2: raiders line up on the FRONT edge of the ridge, in frame (x -17..-10.5), then come down the ramp.
# FIX 1: lead raiders reach the chamber threshold (x -8.5, outside the future door line) by f150, the rest queue on the ramp.
ramp_z = lambda x: max(-5.5, min(0.0, (x + 13.5) * (-5.5 / 6.1)))      # real ramp floor
for i, r in enumerate(raider_objs):
    r.animation_data_clear()
    x_line = -17.0 + i * 1.3; x_end = (-8.75 if i == 0 else -8.15 - i * 1.0); d = i * 6   # lead raider clear of the door disc
    path(r, [(1, x_line - 3.5, 9.6, 3.2, True), (56, x_line, 7.6, 3.2, True), (84 + d, x_line, 7.6, 3.2),
             (104 + d, -13.3, 0.4, 0.0), (150 + d // 2, x_end, 0.4, ramp_z(x_end)),
             (470, x_end, 0.4, ramp_z(x_end), True), (476, x_end, 0.4, ramp_z(x_end), False)])
for i, r in enumerate(raider_objs):
    t = cyl(f"Torch_{i}", 0.12, 0.35, (0.35, 0.0, 1.95), (0, 0, 0), M_FIRE, C_FX, 8)
    t.parent = r
    ld = bpy.data.lights.new(f"TorchLight_{i}", "POINT"); ld.color = (1.0, 0.55, 0.22); ld.shadow_soft_size = 0.08
    lo = bpy.data.objects.new(f"TorchLight_{i}", ld); C_LGT.objects.link(lo); lo.parent = r; lo.location = (0.35, 0.0, 2.15)
    for f, e in [(1, 260), (8, 300), (15, 240), (104, 300), (130, 900), (157, 1100), (200, 700), (250, 300), (470, 300), (476, 0)]:
        ld.energy = e; ld.keyframe_insert("energy", frame=f)
    TORCH_LIGHTS.append(lo)

# ---------------------------------------------------------------- 5) flaming arrow volley on "raiders" (f62-80)
targets = [(-10.8, 0.6, 0.0), (-9.4, 1.4, 0.0), (-11.6, 2.2, 0.0), (-8.6, 0.9, 0.0), (-12.4, 1.0, 0.0)]
for i, tgt in enumerate(targets):
    shaft = cyl(f"Arrow_{i}", 0.035, 1.3, (0, 0, 0), (0, 0, 0), M_ARROW, C_FX, 6)
    tip = cyl(f"Arrow_{i}_fire", 0.13, 0.42, (0, 0, 0.7), (0, 0, 0), M_FIRE, C_FX, 8); tip.parent = shaft
    al = bpy.data.lights.new(f"ArrowLight_{i}", "POINT"); al.color = (1, 0.5, 0.2); al.energy = 120
    alo = bpy.data.objects.new(f"ArrowLight_{i}", al); C_LGT.objects.link(alo); alo.parent = shaft; alo.location = (0, 0, 0.5)
    f0 = 60 + i * 3; f1 = f0 + 18
    start = Vector((-16.6 + i * 1.3, 7.4, 5.0)); end = Vector(tgt)      # FIX 2: launched from the raiders in frame
    for k in range(0, 9):
        t = k / 8; f = f0 + (f1 - f0) * t
        p = start.lerp(end, t); p.z += 3.6 * 4 * t * (1 - t)                 # lower arc: stays in frame
        nxt = start.lerp(end, min(1, t + 0.05)); nxt.z += 3.6 * 4 * min(1, t + 0.05) * (1 - min(1, t + 0.05))
        shaft.location = p
        shaft.rotation_euler = (nxt - p).to_track_quat("Z", "Y").to_euler() if k < 8 else shaft.rotation_euler
        shaft.keyframe_insert("location", frame=f); shaft.keyframe_insert("rotation_euler", frame=f)
    shaft.scale = (0.001,) * 3; shaft.keyframe_insert("scale", frame=f0 - 1)
    shaft.scale = (1, 1, 1); shaft.keyframe_insert("scale", frame=f0)
    for f, e in [(f0 - 1, 0), (f0, 260), (f1, 320), (f1 + 40, 160), (160, 0)]:
        al.energy = e; al.keyframe_insert("energy", frame=f)
    burst(f"ArrowHit_{i}", (tgt[0], tgt[1] - 0.3, 0.05), f1, 25, M_SPARK, 0.03, 3.0, life=12)

# ---------------------------------------------------------------- 6) warm lamp flare when the family dives in (f91)
lamp0 = bpy.data.objects["Lamp_00"].data
for f, e in [(1, 0), (88, 0), (93, 90), (100, 30)]:
    lamp0.energy = e; lamp0.keyframe_insert("energy", frame=f)

# ---------------------------------------------------------------- 7) camera: new B1/B2 keys (replace f1-160) + rack focus
def clear_keys(ob, f_lo, f_hi):
    act = ob.animation_data.action
    curves = act.fcurves if hasattr(act, "fcurves") else [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in curves:
        for kp in [kp for kp in fc.keyframe_points if f_lo <= kp.co.x <= f_hi][::-1]:
            fc.keyframe_points.remove(kp)
for ob in (cam, focus, cam.data):
    if ob.animation_data and ob.animation_data.action: clear_keys(ob, 1, 160)
_prev_eul[0] = None
K(1, -10.8, -1.2, 19, yaw=-20, pitch=26, roll=-1, ty=3, fstop=5.6)   # high 3/4: landscape + raiders top half, hill bottom half
K(9, -10.7, -1.3, 18.6, yaw=-19.5, pitch=26, roll=-1, ty=3)
K(11, -10.5, -1.1, 18.4, yaw=-19, pitch=26.6, roll=0.8, ty=3)           # strike shake
K(13, -10.8, -1.5, 18.2, yaw=-19.6, pitch=25.5, roll=-1.4, ty=3)
K(15, -10.7, -1.3, 18.0, yaw=-19.3, pitch=26, roll=-0.6, ty=3)
K(36, -9.4, -2.6, 15.5, yaw=-14, pitch=21, roll=0, ty=1.5)               # follow the collapse + the bore
K(58, -10.6, -0.8, 16.5, yaw=-10, pitch=20, roll=1.5, ty=3.5)
K(80, -12.6, 0.6, 16.0, yaw=-8, pitch=19, roll=1.5, ty=4.0, fstop=2.8)  # rack focus to the raiders
K(102, -5.8, -4.2, 9.6, yaw=-3, pitch=9, roll=0, fstop=4)          # push into the hideout
K(150, -6.0, -3.9, 14.0, yaw=4, pitch=8, roll=-3.5)                 # dutch tilt, torch shadows pour in
# focus target overrides: family -> raiders -> chamber
def fkey(f, loc): focus.location = loc; focus.keyframe_insert("location", frame=f)
fkey(1, (-10.5, 0.8, 0.5)); fkey(58, (-10.2, 0.8, 0.0)); fkey(70, (-17.0, 8.6, 4.4)); fkey(84, (-16.0, 8.2, 4.2))
fkey(96, (-5.5, 1.2, -4.6)); fkey(150, (-6.0, 1.6, -4.6))
ease_all(cam); ease_all(focus); ease_all(cam.data)
print("HOOK v2 built: wedge, dust x14, bursts, ridge, 6 raiders with torches, 5 flaming arrows, camera re-keyed f1-150")
