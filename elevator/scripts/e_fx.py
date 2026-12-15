"""FX pass: cab lighting (cool-white key + pulsing red emergency rim, dark closed cab in S7b),
steel brake clamps biting the rails + orange spark spray (S9), soft volumetric smoke plume (S10a)."""
import bpy, math, random, bmesh
from mathutils import Vector, Matrix
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene
random.seed(11)
FX = clear_coll("FX")
rig = D.objects["CarRig"]
END = sc.frame_end
FALL = [(1, 99), (175, 658), (1218, END)]
def in_fall(f): return any(a <= f <= b for a, b in FALL)
def light(name, kind, col, loc, size=None, parent=rig):
    L = D.objects.new(name, D.lights.new(name, kind)); FX.objects.link(L)
    L.data.color = col; L.parent = parent; L.matrix_parent_inverse = Matrix.Identity(4); L.location = loc
    if size and kind == 'AREA': L.data.size = size
    if kind in ('POINT', 'SPOT'): L.data.shadow_soft_size = 0.08
    return L
# ---- cab key (cool-white fluorescent) and red emergency rim
key = light("Cab_Key", 'AREA', (0.86, 0.93, 1.0), (0.0, 0.05, 2.55), size=1.3)
key.rotation_euler = (0, 0, 0)
red1 = light("Cab_RedRim_L", 'POINT', PAL["alarm"], (-0.85, 0.75, 2.35))
red2 = light("Cab_RedRim_R", 'POINT', PAL["alarm"], (0.85, -0.6, 2.35))
S7B = range(606, 659)
for f in range(1, END + 1):
    fall = in_fall(f)
    flick = 1.0 - (0.55 if (fall and (f * 7919) % 23 == 0) else 0.0)
    kv = 70.0 * flick
    if f in S7B: kv = 3.0 + (8.0 if (f * 31) % 17 == 0 else 0.0)
    if 922 <= f <= 1217: kv = 55.0
    key.data.energy = kv; key.data.keyframe_insert("energy", frame=f)
    pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 1.5 * f / 30.0)
    rv = (35.0 + 95.0 * pulse ** 2) if fall else 0.0
    if f in S7B: rv = 20.0 + 140.0 * pulse ** 3
    for L in (red1, red2):
        L.data.energy = rv; L.data.keyframe_insert("energy", frame=f)
for L in (key, red1, red2):
    for fc in fcurves(L.data):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# cabin ceiling-light emission dims in the dark closed cab
lm = D.materials.get("Light_M")
if lm:
    b = next(n for n in lm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    s_in = b.inputs['Emission Strength']; base = s_in.default_value or 5.0
    for f, v in ((605, base), (606, 0.15), (658, 0.15), (659, base)):
        s_in.default_value = v; s_in.keyframe_insert("default_value", frame=f)
    for fc in fcurves(lm.node_tree):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ---- brake clamps (replace the old tan safety-gear blocks) + spark spray on "brakes"
CUE_B = C("brakes")
for n in ("SafetyGear_L", "SafetyGear_R"):
    o = D.objects.get(n)
    if o: o.hide_render = True; o.hide_set(True)
M_HOUSE = mat("E_ClampHousing", (0.10, 0.11, 0.12), 0.4, 1.0)
M_JAW = mat("E_ClampJaw", (0.75, 0.76, 0.78), 0.22, 1.0, emit=(1.0, 0.45, 0.08), estr=0.0)
jb = next(n for n in M_JAW.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for f, v in ((1, 0.0), (CUE_B - 1, 0.0), (CUE_B + 1, 12.0), (CUE_B + 14, 4.0), (CUE_B + 40, 0.0)):
    jb.inputs['Emission Strength'].default_value = v; jb.inputs['Emission Strength'].keyframe_insert("default_value", frame=f)
RAIL_LX = 1.28 * 0.81 + 0.1          # rail distance from the car centre (local)
RY = -0.15
def child_box(name, x0, x1, y0, y1, z0, z1, m):
    o = box(name, x0, x1, y0, y1, z0, z1, m, FX); o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4); return o
spark_src = []
for side, sx in (("L", -1), ("R", 1)):
    rx = sx * RAIL_LX
    child_box(f"Clamp_House_{side}", rx - sx * 0.13 - 0.05, rx - sx * 0.13 + 0.05, RY - 0.16, RY + 0.16, -0.40, 0.0, M_HOUSE)
    for k, sy in ((0, -1), (1, 1)):
        j = child_box(f"Clamp_Jaw_{side}{k}", rx - sx * 0.09 - 0.07, rx + 0.03, -0.035, 0.035, -0.36, -0.04, M_JAW)
        j.location = (0, 0, 0)
        for f, gap in ((1, 0.11), (CUE_B - 2, 0.11), (CUE_B + 2, 0.035), (END, 0.035)):
            j.location.y = RY + sy * gap; j.keyframe_insert("location", index=1, frame=f)
        for fc in fcurves(j):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    e = D.objects.new(f"Spark_Emit_{side}", D.meshes.new(f"Spark_Emit_{side}")); FX.objects.link(e)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.05); bm.to_mesh(e.data); bm.free()
    e.parent = rig; e.matrix_parent_inverse = Matrix.Identity(4); e.location = (rx, RY, -0.2); e.rotation_euler = (math.radians(90), 0, 0)
    spark_src.append(e)
# spark particle: tiny emissive stretched sphere
M_SPK = mat("E_Spark", (1, 0.5, 0.1), 0.5, emit=(1.0, 0.55, 0.12), estr=60.0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=6, ring_count=4, radius=0.006)
spk = bpy.context.active_object; spk.name = "Spark_Instance"; spk.scale = (1, 1, 4)
for c in list(spk.users_collection): c.objects.unlink(spk)
FX.objects.link(spk); spk.data.materials.append(M_SPK); spk.hide_render = True; spk.location = (0, 0, -50)
for e in spark_src:
    ps = e.modifiers.new("sparks", 'PARTICLE_SYSTEM').particle_system
    st = ps.settings; st.name = "SparkSettings_" + e.name
    st.count = 420; st.frame_start = CUE_B; st.frame_end = CUE_B + 22; st.lifetime = 14; st.lifetime_random = 0.6
    st.emit_from = 'FACE'; st.normal_factor = 3.5; st.factor_random = 2.5; st.object_align_factor[2] = -1.0
    st.render_type = 'OBJECT'; st.instance_object = spk; st.particle_size = 1.0; st.size_random = 0.5
    st.use_rotations = True; st.rotation_mode = 'VEL'; st.effector_weights.gravity = 1.0
    st.physics_type = 'NEWTON'
flash = light("Brake_Flash", 'POINT', (1.0, 0.55, 0.15), (0, RY - 0.3, -0.2))
for f, v in ((CUE_B - 1, 0), (CUE_B + 1, 400), (CUE_B + 12, 150), (CUE_B + 30, 0)):
    flash.data.energy = v; flash.data.keyframe_insert("energy", frame=f)

# ---- 1945: soft volumetric smoke plume instead of the solid balls
for o in list(D.objects):
    if o.name.startswith("NY_Smoke"): D.objects.remove(o, do_unlink=True)
NY = D.collections["NY1945"]
P = Vector((900.0, 900.0, 0.0)); hit = P + Vector((0, -22, 278))
fh = C("empire") + 18; F1 = 1028
M_VOL = D.materials.get("E_SmokeVol") or D.materials.new("E_SmokeVol"); M_VOL.use_nodes = True
t = M_VOL.node_tree; t.nodes.clear()
out = t.nodes.new('ShaderNodeOutputMaterial'); pv = t.nodes.new('ShaderNodeVolumePrincipled')
pv.inputs['Color'].default_value = (0.16, 0.15, 0.145, 1)
tc = t.nodes.new('ShaderNodeTexCoord'); nz = t.nodes.new('ShaderNodeTexNoise')
nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = 0.6
t.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
# radial falloff in generated space (soft edges) * noise
sep = t.nodes.new('ShaderNodeVectorMath'); sep.operation = 'SUBTRACT'; sep.inputs[1].default_value = (0.5, 0.5, 0.5)
t.links.new(tc.outputs['Generated'], sep.inputs[0])
ln = t.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; t.links.new(sep.outputs[0], ln.inputs[0])
fall = t.nodes.new('ShaderNodeMapRange'); fall.inputs[1].default_value = 0.5; fall.inputs[2].default_value = 0.15
t.links.new(ln.outputs['Value'], fall.inputs[0])
mul = t.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; t.links.new(nz.outputs['Fac'], mul.inputs[0]); t.links.new(fall.outputs[0], mul.inputs[1])
dens = t.nodes.new('ShaderNodeMath'); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = 0.6
t.links.new(mul.outputs[0], dens.inputs[0]); t.links.new(dens.outputs[0], pv.inputs['Density'])
t.links.new(pv.outputs[0], out.inputs['Volume'])
for i in range(3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=hit)
    v = bpy.context.active_object; v.name = f"NY_SmokeVol{i}"
    for c in list(v.users_collection): c.objects.unlink(v)
    NY.objects.link(v); v.data.materials.append(M_VOL)
    off = Vector((random.uniform(-8, 8), random.uniform(-10, 0), 0))
    v.scale = (2, 2, 2); v.location = hit + off; v.keyframe_insert("scale", frame=fh); v.keyframe_insert("location", frame=fh)
    v.scale = (38 + 10 * i, 30, 70 + 20 * i); v.location = hit + off + Vector((6 * i, 0, 30 + 10 * i))
    v.keyframe_insert("scale", frame=F1); v.keyframe_insert("location", frame=F1)
    for p in ("hide_render", "hide_viewport"):
        setattr(v, p, True); v.keyframe_insert(p, frame=1); setattr(v, p, False); v.keyframe_insert(p, frame=fh)
        setattr(v, p, True); v.keyframe_insert(p, frame=F1 + 1)
    set_interp(v, 'CONSTANT', path="hide_render"); set_interp(v, 'CONSTANT', path="hide_viewport")
e = sc.eevee
for a, val in (("volumetric_start", 300.0), ("volumetric_end", 1200.0), ("volumetric_tile_size", '8'), ("volumetric_samples", 48)):
    try: setattr(e, a, val)
    except Exception as ex: print("vol", a, ex)
# rails keep a solid steel look (excluded from the X-ray swap) so the clamp visibly bites them
M_RAIL = mat("RailSteel", (0.70, 0.72, 0.75), 0.25, 1.0)
for o in D.objects:
    if o.name.startswith("Rail_"):
        o.data.materials.clear(); o.data.materials.append(M_RAIL)
# bake particle caches so renders don't depend on live simulation
for e in [o for o in FX.objects if o.name.startswith("Spark_Emit_")]:
    ps = e.particle_systems[0]
    ps.point_cache.frame_start = C("brakes") - 2; ps.point_cache.frame_end = C("brakes") + 40
with bpy.context.temp_override(scene=sc):
    try: bpy.ops.ptcache.bake_all(bake=True)
    except Exception as ex: print("bake", ex)

# ---- S7b blackout: no sun / world ambient / office light leaking into the closed cab
w = sc.world; bgl = w.node_tree.nodes.get("W_light")
sun = D.objects.get("Sun_Key")
for f, v in ((605, 1.0), (606, 0.0), (658, 0.0), (659, 1.0)):
    if bgl: bgl.inputs[1].default_value = 0.9 * v + 0.02; bgl.inputs[1].keyframe_insert("default_value", frame=f)
    if sun: sun.data.energy = 4.0 * v; sun.data.keyframe_insert("energy", frame=f)
for o in D.collections["OfficeLights"].objects:
    o.animation_data_clear()
    for f, v in ((605, False), (606, True), (658, True), (659, False)):
        o.hide_render = v; o.keyframe_insert("hide_render", frame=f)
    set_interp(o, 'CONSTANT', path="hide_render")
for idb in [w.node_tree] + ([sun.data] if sun else []):
    for fc in fcurves(idb):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
print("fx done")
