"""Review fixes: escapee stagger, smoother NLA blends, bucket dragged by digger, contained burst,
geological soil strata, tunnel headroom, lantern dust motes."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, bmesh, math
from mathutils import Vector
O = bpy.data.objects
sc = bpy.context.scene

# ---------- 1. stagger escapees entering the outhouse (+3 frames each on top of the 4.5 they had)
for i in range(9):
    r = O[f"Escapee{i}"]; extra = i * 3
    for fc in fcurves(r):
        if fc.data_path not in ("location", "rotation_euler"): continue
        kp = sorted(fc.keyframe_points, key=lambda k: k.co[0])
        if len(kp) < 8: continue
        for k in kp[1:7]:           # fs-30 .. fc+3 (into yard, outhouse, down the shaft)
            for pt in (k.co, k.handle_left, k.handle_right): pt[0] += extra
        fc.update()

# ---------- 2. bucket dragged behind the digger during "every bucket of sand"
bk = O["wooden_bucket_01"]
a, b = C("bucket", -0.2), C("months", -0.3)
for fc in fcurves(bk):
    if fc.data_path != "location": continue
    kp = fc.keyframe_points
    for i in reversed(range(len(kp))):
        if a <= kp[i].co[0] <= b: kp.remove(kp[i])
    fc.update()
for f in (a, b):
    bk.location = (-1.0, 0.55, -9.64); bk.keyframe_insert("location", frame=f)
for fc in fcurves(bk):
    for k in fc.keyframe_points:
        if a <= k.co[0] <= b: k.interpolation = 'CONSTANT'
for c in [c for c in bk.constraints if c.name == "DragFollow"]: bk.constraints.remove(c)
cl = bk.constraints.new('COPY_LOCATION'); cl.name = "DragFollow"; cl.target = O["Digger"]
cl.use_y = cl.use_z = False; cl.use_offset = True
cl.influence = 0; cl.keyframe_insert("influence", frame=a - 1)
cl.influence = 1; cl.keyframe_insert("influence", frame=a)
cl.influence = 1; cl.keyframe_insert("influence", frame=b)
cl.influence = 0; cl.keyframe_insert("influence", frame=b + 1)
for fc in fcurves(bk):
    if "influence" in fc.data_path:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
rope = O.get("BucketRope")
if rope: rope.hide_render = rope.hide_viewport = True; rope.animation_data_clear(); rope.hide_render = True

# ---------- 3. contained breakthrough burst (outhouse stays readable)
for ps in bpy.data.particles:
    if ps.name == "BreakCrumbs": ps.count = 260; ps.normal_factor = 5.0; ps.particle_size = 1.2
    if ps.name == "BreakDust": ps.count = 50; ps.normal_factor = 1.6; ps.particle_size = 1.0

# ---------- 4. geological strata in the soil
t = bpy.data.materials["SoilTerracotta"].node_tree
ramp = next(n for n in t.nodes if n.type == 'VALTORGB')
els = ramp.color_ramp.elements
while len(els) > 2: els.remove(els[1])
STRATA = [(0.0, (0.30, 0.15, 0.08)),   # dark topsoil
          (0.035, (0.36, 0.18, 0.09)),
          (0.055, (0.80, 0.46, 0.22)),  # sandy middle layer
          (0.20, (0.74, 0.40, 0.18)),
          (0.27, (0.56, 0.27, 0.11)),   # clay band
          (0.33, (0.42, 0.19, 0.08)),   # damp clay near 9 m
          (0.55, (0.28, 0.12, 0.055)),
          (1.0, (0.13, 0.055, 0.025))]  # dark depths -> tunnel glow pops
els[0].position, els[0].color = STRATA[0][0], (*STRATA[0][1], 1)
els[-1].position, els[-1].color = STRATA[-1][0], (*STRATA[-1][1], 1)
for pos, col in STRATA[1:-1]:
    e = els.new(pos); e.color = (*col, 1)
ramp.color_ramp.interpolation = 'EASE'

# ---------- 5. tunnel headroom (+0.18 m)
rough = O["Rough_Cut_Tunnel"]
for v in rough.data.vertices:
    if v.co.z > -9.15: v.co.z += 0.18
rough.data.update()
for o in bpy.data.collections["Bracing"].objects:
    if o.name.startswith(("TunnelCap", "TunnelBoard")): o.location.z += 0.18
    elif o.name.startswith("TunnelPost"):
        for v in o.data.vertices:
            if v.co.z > -9.2: v.co.z += 0.18
for n in ("PE_TunnelFace",):
    if n in O: O[n].location.z += 0.09

# ---------- 6. dust motes floating in the lantern light (follow the digger underground)
PX = bpy.data.collections["Particles"]
em = O.get("PE_LanternDust")
if not em:
    me = bpy.data.meshes.new("PE_LanternDust"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    em = bpy.data.objects.new("PE_LanternDust", me); PX.objects.link(em)
em.parent = O["Digger"]; em.location = (0.4, 0, 0.4); em.scale = (1.6, 0.9, 0.7)
em.visible_camera = False; em.visible_shadow = False; em.display_type = 'WIRE'
mote_m = mat("DustMote", (1.0, 0.85, 0.6), 0.5, emit=(1.0, 0.75, 0.45), estr=2.5)
mote = O.get("P_Mote")
if not mote:
    mm = bpy.data.meshes.new("P_Mote"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.006); bm.to_mesh(mm); bm.free()
    mm.materials.append(mote_m); mote = bpy.data.objects.new("P_Mote", mm); PX.objects.link(mote); mote.location = (0, -200, -200)
for m_ in list(em.modifiers): em.modifiers.remove(m_)
ps = em.modifiers.new("Motes", 'PARTICLE_SYSTEM').particle_system; s = ps.settings
s.count = 220; s.frame_start = C("crawl", -0.5); s.frame_end = C("east", -1.0); s.lifetime = 70; s.lifetime_random = 0.5
s.emit_from = 'VOLUME'; s.normal_factor = 0.0; s.effector_weights.gravity = 0.0; s.brownian_factor = 0.06
s.render_type = 'OBJECT'; s.instance_object = mote; s.particle_size = 1.0; s.size_random = 0.7
s.use_parent_particles = False
pc = ps.point_cache; pc.frame_start = max(1, int(s.frame_start) - 1); pc.frame_end = int(s.frame_end + s.lifetime) + 2
# softer lantern falloff
ll = bpy.data.lights["LanternLight"]; ll.shadow_soft_size = 0.35
bpy.ops.wm.save_mainfile()
print("fixes v5 ok")
