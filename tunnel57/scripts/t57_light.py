exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math
from mathutils import Vector
sc = bpy.context.scene
O = bpy.data.objects
L = coll("Lights")
bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
key_sun = O["KeySun"]; rim = O["WarmRim"]; fill = O["CutFill"]
fill.data.energy = 1800; fill.data.color = (1.0, 0.88, 0.75); fill.location = (0, -40, -5); fill.data.size = 90


def kv(socket_owner, attr, f, v):
    setattr(socket_owner, attr, v); socket_owner.keyframe_insert(attr, frame=f)


def world(f, strength):
    bg.inputs['Strength'].default_value = strength
    bg.inputs['Strength'].keyframe_insert("default_value", frame=f)


def sun(f, energy, col, pitch, yaw):
    kv(key_sun.data, "energy", f, energy)
    key_sun.data.color = col; key_sun.data.keyframe_insert("color", frame=f)
    key_sun.rotation_euler = (math.radians(pitch), 0, math.radians(yaw)); key_sun.keyframe_insert("rotation_euler", frame=f)


DUSK = (0.72, 0.8, 1.0); DAY = (1.0, 0.93, 0.82); MOON = (0.55, 0.68, 1.0)
# dusk opening
world(1, 1.0); sun(1, 2.2, DUSK, 55, -30)
world(C("months", -0.2), 1.0); sun(C("months", -0.2), 2.2, DUSK, 55, -30)
# time-lapse: 3 fast day/night cycles
f0, f1 = C("months"), C("east", -0.6)
n = 3
for i in range(n):
    a = f0 + (f1 - f0) * i / n; b = a + (f1 - f0) / (2 * n)
    world(int(a), 0.25); sun(int(a), 0.4, MOON, 30, -60 + i * 120)
    world(int(b), 2.4); sun(int(b), 5.0, DAY, 50, 0 + i * 120)
world(f1, 0.8); sun(f1, 1.6, DUSK, 40, 60)
# night for the escape
world(C("night", -0.6), 0.8); sun(C("night", -0.6), 1.6, DUSK, 40, 60)
world(C("night"), 0.22); sun(C("night"), 0.9, MOON, 60, -20)
world(F(54), 0.22); sun(F(54), 0.9, MOON, 60, -20)
for f, e in ((1, 1.4), (C("night", -0.6), 1.4), (C("night"), 0.3)):
    kv(rim.data, "energy", f, e)
for f, e in ((1, 1800), (C("night", -0.6), 1800), (C("night"), 900), (C("tunnel"), 700)):
    kv(fill.data, "energy", f, e)
# window/lamp emission brighter at night
for mn, d_, n_ in (("WindowWarm", 4.0, 9.0), ("LampSodium", 15, 30)):
    b = next(x for x in bpy.data.materials[mn].node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    for f, e in ((1, d_), (C("night", -0.6), d_), (C("night"), n_)):
        b.inputs['Emission Strength'].default_value = e; b.inputs['Emission Strength'].keyframe_insert("default_value", frame=f)

# ---- searchlight on the watchtower (spot + visible beam)
sd = bpy.data.lights.get("Searchlight") or bpy.data.lights.new("Searchlight", 'SPOT')
sd.energy = 25000; sd.spot_size = math.radians(9); sd.spot_blend = 0.3; sd.color = (0.95, 0.97, 1.0)
sl = O.get("Searchlight") or bpy.data.objects.new("Searchlight", sd)
if sl.name not in L.objects: L.objects.link(sl)
sl.location = (12.6, 4.2, 11.7); sl.rotation_mode = 'XYZ'
beam_m = mat("BeamFake", (1, 1, 1), 0.5, emit=(0.85, 0.9, 1.0), estr=1.2, alpha=0.08)
me = bpy.data.meshes.new("Beam"); bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.25, radius2=3.2, depth=40)
bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -20)); bm.to_mesh(me); bm.free(); me.materials.append(beam_m)
beam = O.get("SearchBeam") or bpy.data.objects.new("SearchBeam", me)
if beam.name not in L.objects: L.objects.link(beam)
beam.parent = sl; beam.location = (0, 0, 0); beam.rotation_euler = (0, 0, 0)
# sweep: pitch down toward the strip, yaw swinging; converges on the outhouse on the second night
sl.animation_data_clear()
for f in range(1, F(54), 45):
    sw = math.sin(f / 45 * 1.3)
    sl.rotation_euler = (math.radians(62), math.radians(18 * sw), math.radians(-90 + 40 * sw))
    sl.keyframe_insert("rotation_euler", frame=f)
# point at the outhouse (36.2, 2, 1) from the second night on
tgt = Vector((36.2, 2.0, 1.0)) - sl.location
rq = tgt.to_track_quat('-Z', 'Y').to_euler()
for f in (C("second", -0.1), C("tunnel", -0.1)):
    sl.rotation_euler = rq; sl.keyframe_insert("rotation_euler", frame=f)
set_interp(sl, 'BEZIER')
# ---- red alarm lights flashing on the second night
for i, loc in enumerate(((12.6, 5.0, 11.6), (30.0, 3.0, 4.0), (36.0, 0.5, 3.0))):
    ad = bpy.data.lights.get(f"Alarm{i}") or bpy.data.lights.new(f"Alarm{i}", 'POINT'); ad.color = (1.0, 0.05, 0.02)
    ao = O.get(f"Alarm{i}") or bpy.data.objects.new(f"Alarm{i}", ad)
    if ao.name not in L.objects: L.objects.link(ao)
    ao.location = loc; ad.animation_data_clear()
    ad.energy = 0; ad.keyframe_insert("energy", frame=1); ad.keyframe_insert("energy", frame=C("second", -0.25))
    f = C("second", -0.2)
    while f < C("too", -0.05):
        ad.energy = 6000; ad.keyframe_insert("energy", frame=f)
        ad.energy = 300; ad.keyframe_insert("energy", frame=f + 5)
        f += 10
    ad.energy = 0; ad.keyframe_insert("energy", frame=C("too"))
    set_interp(ad, 'CONSTANT')
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
bpy.ops.wm.save_mainfile()
print("light ok")
