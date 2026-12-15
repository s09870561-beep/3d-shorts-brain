"""POLISH 1 (chunk 1 review notes): camera follows the action with tighter framing, a dug-looking trench
(irregular walls, loose clods, spoil pile), soil detail with depth, long-shadow lighting + rim, dig clod burst,
horizon shock ring. exec'd after b_chunk1.py."""
import bpy, math, random
from mathutils import Vector

random.seed(11)

def darker(m, name, k):
    d = m.copy(); d.name = name; nt = d.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ln = b.inputs["Base Color"].links[0]; src = ln.from_socket
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.remove(ln); nt.links.new(src, mx.inputs["A"]); mx.inputs["B"].default_value = (*k, 1); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return d

# ------------------------------------------------------------------ 1. camera: follow the action, soil <= ~35% of frame
def clear_keys(obj_or_data, f0, f1):
    for fc in fcurves(obj_or_data):
        for k in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]:
            fc.keyframe_points.remove(k)
for o in (cam, focus, cam_d): clear_keys(o, 58, 205)
K(64, -1.2, 0.35, 4.6, yaw=-10, pitch=11, roll=2, fstop=4)        # the freeze: dad + mom looking back at the flash
K(78, -0.6, -0.3, 4.4, yaw=-7, pitch=10, roll=1)                  # follow dad over the edge
K(92, -0.3, -0.75, 4.4, yaw=-4, pitch=9, roll=-1)                 # dad lands
K(106, 0.15, -0.55, 4.6, yaw=0, pitch=10, roll=-2)                # mom + kid at the edge, dad reaching
K(124, 0.15, -0.85, 4.2, yaw=2, pitch=9, roll=0)                  # kid in, family together
K(150, 0.2, 0.9, 7.6, yaw=4, pitch=7, roll=-3, fstop=5.6)         # B2: rise to see the dust falling from the sky
K(172, 0.2, 1.2, 8.2, yaw=5, pitch=6, roll=-2)
K(200, 0.15, -1.0, 4.4, yaw=2, pitch=10, roll=0, fstop=3.5)       # back down onto the huddle ("lands right on you")
ease_all(cam); ease_all(focus); ease_all(cam_d)

# ------------------------------------------------------------------ 2. a dug trench: irregular skins on walls/floor, loose clods, spoil pile
M_SOIL = bpy.data.materials.get("SOIL_layers")
def skin(name, verts_fn, nu, nv, strength, normal_axis, show_from=50):
    me = bpy.data.meshes.new(name); vs = []; fs = []
    for j in range(nv + 1):
        for i in range(nu + 1): vs.append(verts_fn(i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; fs.append((a, a + 1, a + nu + 2, a + nu + 1))
    me.from_pydata(vs, [], fs); me.materials.append(M_SOIL)
    o = bpy.data.objects.new(name, me); C_SET.objects.link(o)
    tx = bpy.data.textures.new(name + "_n", "CLOUDS"); tx.noise_scale = 0.22; tx.noise_depth = 3
    d = o.modifiers.new("Rough", "DISPLACE"); d.texture = tx; d.strength = strength; d.direction = normal_axis; d.texture_coords = "GLOBAL"
    for p in me.polygons: p.use_smooth = True
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.hide_render = False; o.keyframe_insert("hide_render", frame=show_from)
    return o
M_EARTH = darker(M_SOIL, "SOIL_dug_earth", (0.42, 0.36, 0.3))
M_FLOOR = darker(M_SOIL, "SOIL_trench_floor", (0.5, 0.42, 0.36))
X0, X1, YB, ZF = -2.0, 2.5, 1.2, -1.9
skin("Trench_backwall", lambda u, v: (X0 + (X1 - X0) * u, YB - 0.03, ZF + 1.92 * v), 60, 26, 0.07, "Y")
FL = skin("Trench_floor", lambda u, v: (X0 + (X1 - X0) * u, 0.02 + (YB - 0.05) * v, ZF + 0.02), 60, 16, 0.05, "Z"); FL.data.materials[0] = M_FLOOR
skin("Trench_endL", lambda u, v: (X0 + 0.03, 0.0 + YB * u, ZF + 1.92 * v), 16, 26, 0.06, "X")
skin("Trench_endR", lambda u, v: (X1 - 0.03, 0.0 + YB * u, ZF + 1.92 * v), 16, 26, 0.06, "X")
# loose clods on the floor (fallen while digging)
clod_me = bpy.data.meshes.new("clod"); import bmesh
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.05); bm.to_mesh(clod_me); bm.free()
clod_me.materials.append(M_EARTH)
for i in range(55):
    o = bpy.data.objects.new(f"Clod_{i:02d}", clod_me); C_SET.objects.link(o)
    o.location = (random.uniform(X0 + 0.1, X1 - 0.1), random.uniform(0.25, YB - 0.05), ZF + 0.02)
    s_ = random.uniform(0.5, 1.6); o.scale = (s_, s_ * random.uniform(0.7, 1.1), s_ * random.uniform(0.5, 0.8))
    o.rotation_euler = (random.random() * 3, random.random() * 3, random.random() * 3)
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.hide_render = False; o.keyframe_insert("hide_render", frame=50)
# spoil pile: the dug earth heaped on the lawn behind-right of the trench, growing while dad digs
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(1.7, 2.35, -0.05))
PILE = bpy.context.object; PILE.name = "SpoilPile"; PILE.data.materials.append(M_EARTH)
for c in list(PILE.users_collection): c.objects.unlink(PILE)
C_SET.objects.link(PILE)
sm = PILE.modifiers.new("Smooth", "SUBSURF"); sm.levels = 3; sm.render_levels = 3
tx = bpy.data.textures.new("pile_n", "CLOUDS"); tx.noise_scale = 0.045; tx.noise_depth = 2; tx.noise_type = "HARD_NOISE"
d = PILE.modifiers.new("Lumps", "DISPLACE"); d.texture = tx; d.strength = 0.12
tx2 = bpy.data.textures.new("pile_n2", "CLOUDS"); tx2.noise_scale = 0.45
d2 = PILE.modifiers.new("Heaps", "DISPLACE"); d2.texture = tx2; d2.strength = 0.3
for p_ in PILE.data.polygons: p_.use_smooth = True
for i in range(40):
    o = bpy.data.objects.new(f"PileClod_{i:02d}", clod_me); C_SET.objects.link(o)
    a_ = random.uniform(0, 6.283); r_ = random.uniform(0.3, 1.5)
    o.location = (1.7 + math.cos(a_) * r_ * 1.25, 2.35 + math.sin(a_) * r_ * 0.85, 0.02); s2 = random.uniform(0.6, 1.8); o.scale = (s2, s2, s2 * 0.7)
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.hide_render = False; o.keyframe_insert("hide_render", frame=40)
for f, sxy, sz in ((14, 0.001, 0.001), (30, 0.8, 0.35), (50, 1.45, 0.55)):
    PILE.scale = (sxy * 1.25, sxy * 0.85, sz); PILE.keyframe_insert("scale", frame=f)
ease_all(PILE)

# ------------------------------------------------------------------ 3. soil: darker + stonier with depth, roots near the top
def soil_detail(m):
    nt = m.node_tree; bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base_link = bsdf.inputs["Base Color"].links[0]; base = base_link.from_socket
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    depth = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(sep.outputs["Z"], depth.inputs["Value"])
    depth.inputs["From Min"].default_value = -7.0; depth.inputs["From Max"].default_value = 0.0
    depth.inputs["To Min"].default_value = 0.45; depth.inputs["To Max"].default_value = 1.0
    dark = nt.nodes.new("ShaderNodeMix"); dark.data_type = "RGBA"; dark.blend_type = "MULTIPLY"; dark.inputs["Factor"].default_value = 1.0
    nt.links.new(base, dark.inputs["A"]); nt.links.new(depth.outputs["Result"], dark.inputs["B"])
    # stones: voronoi cells in the loam/clay, pale grey-brown
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 7.0; vor.feature = "F1"
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(vor.outputs["Distance"], st.inputs["Value"])
    st.inputs["From Min"].default_value = 0.08; st.inputs["From Max"].default_value = 0.05
    below = nt.nodes.new("ShaderNodeMath"); below.operation = "LESS_THAN"; below.inputs[1].default_value = -0.4
    nt.links.new(sep.outputs["Z"], below.inputs[0])
    stm = nt.nodes.new("ShaderNodeMath"); stm.operation = "MULTIPLY"; nt.links.new(st.outputs["Result"], stm.inputs[0]); nt.links.new(below.outputs[0], stm.inputs[1])
    stone = nt.nodes.new("ShaderNodeMix"); stone.data_type = "RGBA"
    nt.links.new(stm.outputs[0], stone.inputs["Factor"]); nt.links.new(dark.outputs["Result"], stone.inputs["A"]); stone.inputs["B"].default_value = (0.32, 0.29, 0.25, 1)
    # roots: thin dark wavy streaks in the top 0.6 m
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 9
    wv.inputs["Distortion"].default_value = 14; wv.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    rt = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(wv.outputs["Fac"], rt.inputs["Value"])
    rt.inputs["From Min"].default_value = 0.97; rt.inputs["From Max"].default_value = 1.0
    top = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(sep.outputs["Z"], top.inputs["Value"])
    top.inputs["From Min"].default_value = -0.7; top.inputs["From Max"].default_value = -0.1
    rm = nt.nodes.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; nt.links.new(rt.outputs["Result"], rm.inputs[0]); nt.links.new(top.outputs["Result"], rm.inputs[1])
    root = nt.nodes.new("ShaderNodeMix"); root.data_type = "RGBA"
    nt.links.new(rm.outputs[0], root.inputs["Factor"]); nt.links.new(stone.outputs["Result"], root.inputs["A"]); root.inputs["B"].default_value = (0.05, 0.035, 0.02, 1)
    nt.links.remove(base_link); nt.links.new(root.outputs["Result"], bsdf.inputs["Base Color"])
if M_SOIL: soil_detail(M_SOIL)

# ------------------------------------------------------------------ 4. lighting: lower sun from front-left (long shadows), softer trench fill, warm rim
SUN = bpy.data.objects.get("Sun")
if SUN:
    for fc in [fc for fc in fcurves(SUN) if fc.data_path == "rotation_euler"]:
        for k in fc.keyframe_points:
            if k.co.x < 1900:
                if fc.array_index == 0: k.co.y = math.radians(58)
                if fc.array_index == 2: k.co.y = math.radians(-58)
    SUN.rotation_euler = (math.radians(58), 0, math.radians(-58))
FILL = bpy.data.objects.get("Trench_fill")
if FILL:
    for fc in fcurves(FILL.data):
        for k in fc.keyframe_points: k.co.y *= 0.45
rim_d = bpy.data.lights.new("Rim_family", "AREA"); rim_d.size = 4.0; rim_d.color = (1.0, 0.86, 0.68); rim_d.energy = 0
rim = bpy.data.objects.new("Rim_family", rim_d); C_LGT.objects.link(rim)
rim.location = (0.2, 3.2, 1.6); rim.rotation_euler = (math.radians(-120), 0, 0)
for f, e in ((1, 0), (60, 0), (80, 220), (1150, 220), (1162, 0)):
    rim_d.energy = e; rim_d.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ 5. hook impact: clod burst on "dig" (f9) + dust shock ring on the horizon after the flash
burst_me = bpy.data.meshes.new("burst"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.025); bm.to_mesh(burst_me); bm.free()
burst_me.materials.append(M_EARTH)
BLADE = Vector((-1.45, 1.35, 0.02))          # where the shovel bites (in front of dad)
for i in range(28):
    o = bpy.data.objects.new(f"DigClod_{i:02d}", burst_me); C_FX.objects.link(o)
    v = Vector((random.choice((-1, 1)) * random.uniform(0.5, 1.4), random.uniform(-0.6, 0.4), random.uniform(1.8, 3.0)))   # spray up and sideways
    s_ = random.uniform(0.5, 1.1)
    for f in range(8, 30):
        t = (f - 9) / 30.0
        if f < 9:
            o.scale = (0.001,) * 3; o.location = BLADE
        else:
            p = BLADE + v * t + Vector((0, 0, -4.9 * t * t))
            if p.z < 0.02: p.z = 0.02
            o.location = p; o.scale = (s_,) * 3
            o.rotation_euler = (t * 9 * s_, t * 7, t * 5)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f)
ring_m = bpy.data.materials.new("ShockRing"); ring_m.use_nodes = True
rb = next(n for n in ring_m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
rb.inputs["Base Color"].default_value = (0.75, 0.7, 0.62, 1); rb.inputs["Alpha"].default_value = 0.55; rb.inputs["Roughness"].default_value = 1
try: ring_m.surface_render_method = "BLENDED"
except Exception: pass
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.18, location=(90, 700, 2))
RING = bpy.context.object; RING.name = "ShockRing"; RING.data.materials.append(ring_m)
for c in list(RING.users_collection): c.objects.unlink(RING)
C_FX.objects.link(RING)
for f, s_, a in ((57, 0.01, 0.55), (62, 40, 0.5), (110, 260, 0.0)):
    RING.scale = (s_, s_, s_ * 0.25); RING.keyframe_insert("scale", frame=f)
    rb.inputs["Alpha"].default_value = a; rb.inputs["Alpha"].keyframe_insert("default_value", frame=f)
ease_all(RING)
print("POLISH1 applied")

# keep the lens clear: no tufts within 0.65 m of the hook camera's path (foreground grass frames the edges, never the middle)
ng = bpy.data.node_groups.get("GN_grass_slice")
if ng:
    N, L = ng.nodes, ng.links
    dist = next(n for n in N if n.bl_idname == "GeometryNodeDistributePointsOnFaces")
    inst = next(n for n in N if n.bl_idname == "GeometryNodeInstanceOnPoints")
    pos = N.new("GeometryNodeInputPosition")
    d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (-0.9, -0.2, 0.04)
    L.new(pos.outputs[0], d.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
    # distance in XY only: flatten Z by measuring to a point at the same height
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.65
    L.new(d.outputs["Value"], lt.inputs[0])
    de = N.new("GeometryNodeDeleteGeometry"); L.new(dist.outputs["Points"], de.inputs["Geometry"]); L.new(lt.outputs[0], de.inputs["Selection"])
    L.new(de.outputs["Geometry"], inst.inputs["Points"])
    print("lens window cleared in slice grass")

# ------------------------------------------------------------------ kid: natural lips (desaturate only strongly red skin areas)
for o in list(CAST["KID"]["coll"].all_objects):
    if o.type != "MESH": continue
    for slot in o.material_slots:
        m = slot.material
        if not m or not m.use_nodes or m.get("lips_fixed"): continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b or not b.inputs["Base Color"].links: continue
        ln = b.inputs["Base Color"].links[0]; src = ln.from_socket
        sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(src, sp.inputs[0])
        gb = nt.nodes.new("ShaderNodeMath"); gb.operation = "MAXIMUM"; nt.links.new(sp.outputs[1], gb.inputs[0]); nt.links.new(sp.outputs[2], gb.inputs[1])
        red = nt.nodes.new("ShaderNodeMath"); red.operation = "SUBTRACT"; nt.links.new(sp.outputs[0], red.inputs[0]); nt.links.new(gb.outputs[0], red.inputs[1])
        mk = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(red.outputs[0], mk.inputs["Value"])
        mk.inputs["From Min"].default_value = 0.26; mk.inputs["From Max"].default_value = 0.42
        hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.7; hs.inputs["Value"].default_value = 0.95
        nt.links.new(src, hs.inputs["Color"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(mk.outputs["Result"], mx.inputs["Factor"]); nt.links.new(src, mx.inputs["A"]); nt.links.new(hs.outputs["Color"], mx.inputs["B"])
        nt.links.remove(ln); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"]); m["lips_fixed"] = 1

# ------------------------------------------------------------------ the flash: whole-frame exposure spike that lights houses + trees, then a hot afterglow
vs = sc.view_settings
for f, ev in ((55, 0.0), (56, 2.6), (57, 1.8), (59, 0.9), (66, 0.35), (90, 0.0)):
    vs.exposure = ev; vs.keyframe_insert("exposure", frame=f)
for fc in fcurves(sc):
    if fc.data_path == "view_settings.exposure":
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
FL = bpy.data.objects.get("Flash_nuke")
if FL:
    FL.rotation_euler = (math.radians(70), 0, math.radians(170))     # from the cloud direction (behind the houses)
    FL.data.color = (1.0, 0.93, 0.8)
    for fc in fcurves(FL.data): FL.data.animation_data.action = None
    for f, e in ((1, 0), (55, 0), (56, 60), (58, 18), (64, 5), (80, 0)):
        FL.data.energy = e; FL.data.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ fallout you can see: a dense first wave of bigger, brighter grains (B2)
EMI = bpy.data.objects.get("Fallout_emitter")
GRN = bpy.data.objects.get("Grain")
if EMI and GRN:
    gm = GRN.data.materials[0]; gb_ = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb_.inputs["Emission Strength"].default_value = 3.5
    gb_.inputs["Base Color"].default_value = (0.82, 0.74, 0.48, 1); gb_.inputs["Emission Color"].default_value = (0.82, 0.74, 0.48, 1)
    ps2 = EMI.modifiers.new("FalloutWave", "PARTICLE_SYSTEM").particle_system; p2 = ps2.settings; p2.name = "FalloutWave"
    p2.count = 12000; p2.frame_start = 100; p2.frame_end = 260; p2.lifetime = 120; p2.emit_from = "FACE"
    p2.normal_factor = 0; p2.object_align_factor[2] = -5.0; p2.factor_random = 0.8
    p2.effector_weights.gravity = 0.15; p2.render_type = "OBJECT"; p2.instance_object = GRN
    p2.particle_size = 1.5; p2.size_random = 0.6; p2.use_rotations = True
print("POLISH1b: lips, flash, fallout wave")

# dense fallout curtain right over the trench (the wide emitter is too sparse inside a 5 m frame)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.2, 0.9, 4.6)); EC = bpy.context.object; EC.name = "Fallout_close"
EC.scale = (7.5, 5.0, 1); EC.hide_render = True
for c in list(EC.users_collection): c.objects.unlink(EC)
C_FX.objects.link(EC)
ps3 = EC.modifiers.new("FalloutClose", "PARTICLE_SYSTEM").particle_system; p3 = ps3.settings; p3.name = "FalloutClose"
p3.count = 16000; p3.frame_start = 104; p3.frame_end = 320; p3.lifetime = 90; p3.emit_from = "FACE"
p3.normal_factor = 0; p3.object_align_factor[2] = -2.2; p3.factor_random = 0.5
p3.effector_weights.gravity = 0.12; p3.render_type = "OBJECT"; p3.instance_object = GRN
p3.particle_size = 1.2; p3.size_random = 0.6; p3.use_rotations = True
gb_.inputs["Emission Strength"].default_value = 5.0
gb_.inputs["Emission Color"].default_value = (1.0, 0.9, 0.55, 1)

# emitters must stay renderable (a hidden emitter hides its particles too); hide only the emitter plane itself
for n in ("Fallout_emitter", "Fallout_close"):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = False; o.show_instancer_for_render = False

# fallout = fine dusty grit, not snow: small, dull yellow-grey, sparse enough to read as particles
if GRN:
    GRN.scale = (0.32, 0.32, 0.32)
    gb_.inputs["Emission Strength"].default_value = 0.6
    gb_.inputs["Base Color"].default_value = (0.55, 0.5, 0.36, 1); gb_.inputs["Emission Color"].default_value = (0.75, 0.68, 0.45, 1)
    gb_.inputs["Roughness"].default_value = 0.9
p3.count = 4500; p2.count = 3500
