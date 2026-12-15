"""S10a: 1945 foggy Manhattan set far from the tower: Empire State (real scale), skyline, fog cards, B-25 approach + smoke."""
import bpy, math, random
from mathutils import Vector, Matrix
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene; vl = bpy.context.view_layer
random.seed(45)
NY = clear_coll("NY1945")
P = Vector((900.0, 900.0, 0.0))
F0, F1 = 922, 1028
def inst(name, cname, loc, s, rotz=0.0):
    c = D.collections[cname]
    roots = [o for o in c.all_objects if o.parent is None]
    import mathutils
    pts = [o.matrix_world @ mathutils.Vector(v) for o in c.all_objects if o.type == 'MESH' for v in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    c.instance_offset = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    e = D.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.scale = (s, s, s); e.rotation_euler = (0, 0, rotz); NY.objects.link(e)
    return e, (mx.z - mn.z)
# need asset collections evaluated for bounds
for lc in vl.layer_collection.children['_ASSETS'].children:
    if lc.name in ('ASSET_EmpireState', 'ASSET_bg_office_bldg', 'ASSET_bg_tower', 'ASSET_B25'): lc.exclude = False
vl.update()
esb, h = inst("NY_ESB", "ASSET_EmpireState", P, 1.0)
esb.scale = (380 / h,) * 3
for i in range(14):
    a = random.uniform(0, 2 * math.pi); d = random.uniform(140, 420)
    loc = P + Vector((d * math.cos(a), d * math.sin(a) + 120, 0))
    if (loc - P).length < 120: continue
    nm = random.choice(["ASSET_bg_office_bldg", "ASSET_bg_tower"])
    b, hb = inst(f"NY_Bldg{i}", nm, loc, 1.0, random.uniform(0, 6.28))
    b.scale = (random.uniform(90, 230) / hb,) * 3
# B-25 as a real object (instance) we can animate
plane, hp = inst("NY_B25", "ASSET_B25", P, 1.0)
plane.scale = (1.0, 1.0, 1.0)
for lc in vl.layer_collection.children['_ASSETS'].children: lc.exclude = True
# ground haze plane
M_FOG = D.materials.get("E_Fog") or D.materials.new("E_Fog"); M_FOG.use_nodes = True
t = M_FOG.node_tree; t.nodes.clear()
o = t.nodes.new('ShaderNodeOutputMaterial'); em = t.nodes.new('ShaderNodeEmission'); tr = t.nodes.new('ShaderNodeBsdfTransparent')
mx_ = t.nodes.new('ShaderNodeMixShader'); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 4
cr = t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.75
cr.color_ramp.elements[1].color = (0.55, 0.55, 0.55, 1)
em.inputs[0].default_value = (0.78, 0.76, 0.72, 1); em.inputs[1].default_value = 0.9
t.links.new(nz.outputs['Fac'], cr.inputs[0]); t.links.new(cr.outputs[0], mx_.inputs[0])
t.links.new(tr.outputs[0], mx_.inputs[1]); t.links.new(em.outputs[0], mx_.inputs[2]); t.links.new(mx_.outputs[0], o.inputs[0])
try: M_FOG.surface_render_method = 'BLENDED'
except Exception: pass
CAM_LOC = P + Vector((0, -760, 250))
for i, d in enumerate((-480, -330, -200, -60, 90)):
    me = D.meshes.new(f"Fog{i}"); import bmesh
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=600); bm.to_mesh(me); bm.free()
    f = D.objects.new(f"NY_Fog{i}", me); NY.objects.link(f); me.materials.append(M_FOG)
    f.location = P + Vector((random.uniform(-60, 60), d, 230 + random.uniform(-40, 40))); f.rotation_euler = (math.radians(90), 0, 0)
    # drift
    for k, fr in ((0, F0), (1, F1)):
        f.location.x += (-1) ** i * 25 * k; f.keyframe_insert("location", frame=fr)
# plane flight: from right-front into the 79th floor (~278 m)
hit = P + Vector((0, -22, 278))
start = P + Vector((520, -330, 300))
fh = C("empire") + 18
for fr in range(C("bomber") - 6, fh + 1):
    u = (fr - (C("bomber") - 6)) / (fh - (C("bomber") - 6))
    pos = start.lerp(hit, u) + Vector((0, 0, 10 * math.sin(u * math.pi)))
    d = (hit - start).normalized()
    plane.location = pos
    plane.rotation_euler = (math.radians(-4), math.radians(-12), math.atan2(d.y, d.x) + math.radians(90))
    plane.keyframe_insert("location", frame=fr); plane.keyframe_insert("rotation_euler", frame=fr)
plane.scale = (1, 1, 1)
def vis(obj, f0, f1):
    for p in ("hide_render", "hide_viewport"):
        setattr(obj, p, True); obj.keyframe_insert(p, frame=1)
        setattr(obj, p, False); obj.keyframe_insert(p, frame=f0)
        setattr(obj, p, True); obj.keyframe_insert(p, frame=f1 + 1)
    set_interp(obj, 'CONSTANT', path="hide_render"); set_interp(obj, 'CONSTANT', path="hide_viewport")
vis(plane, C("bomber") - 6, fh)
# smoke burst at impact (dark billows + fire core)
M_SMK = D.materials.get("E_Smoke") or D.materials.new("E_Smoke"); M_SMK.use_nodes = True
t = M_SMK.node_tree; t.nodes.clear()
o = t.nodes.new('ShaderNodeOutputMaterial'); pb = t.nodes.new('ShaderNodeBsdfPrincipled')
pb.inputs['Base Color'].default_value = (0.22, 0.21, 0.2, 1); pb.inputs['Roughness'].default_value = 1
nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 8
bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0
t.links.new(nz.outputs['Fac'], bp.inputs['Height']); t.links.new(bp.outputs[0], pb.inputs['Normal']); t.links.new(pb.outputs[0], o.inputs[0])
for i in range(12):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=hit)
    s_ = bpy.context.active_object; s_.name = f"NY_Smoke{i}"
    for c in list(s_.users_collection): c.objects.unlink(s_)
    NY.objects.link(s_); s_.data.materials.append(M_SMK)
    dsp = s_.modifiers.new("d", 'DISPLACE'); tx = D.textures.new(f"smk{i}", 'CLOUDS'); tx.noise_scale = 0.6; dsp.texture = tx; dsp.strength = 1.1
    off = Vector((random.uniform(-18, 18), random.uniform(-25, -5), random.uniform(-6, 14)))
    s_.location = hit + off * 0.2; s_.scale = (0.1,) * 3; s_.keyframe_insert("scale", frame=fh); s_.keyframe_insert("location", frame=fh)
    r = random.uniform(6, 16); s_.scale = (r,) * 3; s_.location = hit + off + Vector((0, 0, 10)); s_.keyframe_insert("scale", frame=F1); s_.keyframe_insert("location", frame=F1)
    vis(s_, fh, F1)
fire = D.objects.new("NY_Fire", D.lights.new("NY_Fire", 'POINT')); NY.objects.link(fire)
fire.location = hit + Vector((0, -15, 0)); fire.data.color = (1.0, 0.45, 0.12)
for fr, en in ((fh - 1, 0), (fh, 3.2e6), (fh + 8, 1.2e6), (F1, 4.8e5)):
    fire.data.energy = en; fire.data.keyframe_insert("energy", frame=fr)
# camera
cam = D.objects.get("CAM_S10a")
cam.data.lens = 70; cam.parent = None
cam.animation_data_clear()
for fr in range(F0, F1 + 1):
    u = (fr - F0) / (F1 - F0)
    loc = CAM_LOC + Vector((40 * u, 60 * u, -6 * u))
    tgt = P + Vector((25 - 20 * u, 0, 262))
    d = (tgt - loc).normalized(); q = d.to_track_quat('-Z', 'Y')
    cam.location = loc; cam.rotation_euler = q.to_euler()
    if fr >= fh: cam.location += Vector((math.sin(fr * 2.1), 0, math.cos(fr * 2.7))) * 1.2 * math.exp(-(fr - fh) / 8)
    cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_euler", frame=fr)
    cam.data.lens = 70 + 50 * max(0.0, min(1.0, (fr - 935) / 55.0)) ** 1.5; cam.data.keyframe_insert("lens", frame=fr)
set_interp(cam, 'LINEAR')
# the 1945 set only renders in S10a; the tower is hidden there (it is far away anyway)
for ob in NY.objects:
    if ob.name.startswith(("NY_ESB", "NY_Bldg", "NY_Fog")): vis(ob, F0, F1)
print("1945 set built; impact frame", fh)
