"""CHUNK 2 (B8-B11, f560-860): real oil lamps + flicker, air runs out -> lamps die (smoke wisps) -> darkness,
air shaft breaks through with a daylight beam, peach outline, white air arrows (pale blue on "cool"), 50+ stat (post overlay).
Runs after d_chunk1.py (shares the build namespace)."""
import bpy, math, json, random
from mathutils import Vector
random.seed(31)

# ---------------------------------------------------------------- 1) real oil lamps + teardrop flames + flicker
with bpy.data.libraries.load(r"D:\3d shorts\assets\derinkuyu\props\prop_oil_lamp.blend", link=False) as (s_, d_):
    d_.objects = [n for n in s_.objects if n.startswith("PROP_oil_lamp")][:1]
LAMP_SRC = d_.objects[0]
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0)
tear = bpy.context.object; tear_me = tear.data
for v in tear_me.vertices:                                     # teardrop: pinch the top
    if v.co.z > 0: v.co.x *= (1 - v.co.z * 0.85); v.co.y *= (1 - v.co.z * 0.85); v.co.z *= 1.9
bpy.data.objects.remove(tear, do_unlink=True)
M_FLAME2 = mat("flame_teardrop", srgb("#FF9A3C"), 0.5, emit=6)
tear_me.materials.append(M_FLAME2)
lamp_objs = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("Lamp_")]
for lo in lamp_objs:
    fl = bpy.data.objects.get(lo.name + "_flame")
    if fl:
        fl.data = tear_me
        tz = [v.co.z for v in tear_me.vertices]; tx_ = [v.co.x for v in tear_me.vertices]
        sx = sy = 0.05 / (max(tx_) - min(tx_)); sz = 0.11 / (max(tz) - min(tz))      # real flame: 5 cm wide, 11 cm tall
        act = fl.animation_data.action if fl.animation_data else None
        if act:                                                   # keep on/off keys, but in the teardrop's proportions
            for fc in fcurves(act):
                if fc.data_path == "scale":
                    base = (sx, sy, sz)[fc.array_index]
                    for kp in fc.keyframe_points:
                        kp.co[1] = base if kp.co[1] > 0.5 else 0.001
                        kp.interpolation = "CONSTANT"           # on/off, no overshoot between keys
                    fc.update()
    holder = LAMP_SRC.copy(); C_FX.objects.link(holder)
    holder.location = lo.location - Vector((0, 0, 0.1)); holder.rotation_euler = (0, 0, random.uniform(0, 6.28))
    # flicker on every lamp; violent while the air runs out (f603-641)
    act = lo.data.animation_data.action if lo.data.animation_data else None
    if act:
        for fc in fcurves(act):
            if fc.data_path == "energy":
                n1 = fc.modifiers.new("NOISE"); n1.scale = 3.0; n1.strength = 5.0; n1.phase = random.uniform(0, 100)
                n2 = fc.modifiers.new("NOISE"); n2.scale = 1.5; n2.strength = 28.0; n2.phase = random.uniform(0, 100)
                n2.use_restricted_range = True; n2.frame_start = 600; n2.frame_end = 642; n2.blend_in = 8; n2.blend_out = 2

# ---------------------------------------------------------------- 2) smoke wisps when the lamps die (f645) + darkness beat
M_SMOKE = dust_mat("smoke_wisp", "#8A8680", 0.9)
for lo in lamp_objs:
    act = lo.data.animation_data.action if lo.data.animation_data else None
    dies = act and any(abs(kp.co[0] - 641) < 0.5 for fc in fcurves(act) for kp in fc.keyframe_points)
    if not dies: continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=lo.location)
    w = bpy.context.object; w.name = lo.name + "_smoke"; w.data.materials.append(M_SMOKE); link(w, C_FX)
    for f, s_, dz in [(1, 0.001, 0), (643, 0.001, 0), (650, 0.09, 0.15), (680, 0.22, 0.7), (705, 0.001, 1.1)]:
        w.scale = (s_, s_, s_ * 1.6); w.location = lo.location + Vector((0, 0, dz))
        w.keyframe_insert("scale", frame=f); w.keyframe_insert("location", frame=f)
    ease_all(w)
# darkness: the air is gone and the lamps are out (f645-706); light returns with the shaft (f709)
bgn = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
for f, s_ in [(600, 1.0), (645, 0.42), (706, 0.42), (716, 1.0)]:     # dark, not black: target luma ~30
    bgn.inputs["Strength"].default_value = s_; bgn.inputs["Strength"].keyframe_insert("default_value", frame=f)
for f, e in [(600, 4.5), (645, 1.1), (706, 1.1), (716, 4.5)]:
    sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)

# ---------------------------------------------------------------- 3) two villagers who live on level 3 (people in the room when it goes dark)
for i, (tag, x) in enumerate((("man", -1.2), ("woman", 1.4))):
    cap = person(f"L3_villager_{i}", M_FAMILY)
    path(cap, [(1, x, 2.6, L3[0], False), (520, x, 2.6, L3[0], False), (528, x, 2.6, L3[0], True), (1834, x, 2.6, L3[0], True),
               (1840, x, 2.6, L3[0], False)])
    cast(f"L3_villager_{i}", tag, f1=900, yaw={f: -90.0 for f in range(1, 901)})

# ---------------------------------------------------------------- 4) shaft breakthrough: dust at the surface + volumetric daylight beam
burst("Shaft_breakthrough", (4.4, 0.6, 0.1), 708, 60, M_TUFF, 0.08, 4.0, life=30)
M_BEAM = dust_mat("shaft_beam_haze", "#FFF2DC", 0.05)
beam_vol = box("ShaftBeamVolume", 4.0, 4.8, -0.95, 1.55, L3[1], 0.4, M_BEAM, C_FX)
for f, s_ in [(1, 0.001), (706, 0.001), (712, 1.0), (862, 1.0), (870, 0.001)]:
    beam_vol.scale = (1, 1, s_); beam_vol.keyframe_insert("scale", frame=f)
bpy.data.objects["ShaftBeam"].data.spot_size = math.radians(9)

# ---------------------------------------------------------------- 5) peach outline round the shaft (f725-745) + white air arrows (f720-860)
def outline_rect(name, x0, x1, z0, z1, f_on, f_full, f_off, width=0.13):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY")
    pts = [(x0, -0.06, z1), (x0, -0.06, z0), (x1, -0.06, z0), (x1, -0.06, z1), (x0, -0.06, z1)]
    sp.points.add(len(pts) - 1)
    for p_, c in zip(sp.points, pts): p_.co = (*c, 1)
    cu.bevel_depth = width; cu.bevel_resolution = 2
    ob = bpy.data.objects.new(name, cu); C_FX.objects.link(ob); cu.materials.append(M_OUT)
    reveal(ob, [(1, 0.0), (f_on, 0.0), (f_full, 1.0), (f_off - 8, 1.0), (f_off, 0.0)])     # draw on, then retract (no pop)
    for f, s_ in [(1, 0.001), (f_on - 1, 0.001), (f_on, 1.0), (f_off, 1.0), (f_off + 1, 0.001)]:
        ob.scale = (s_,) * 3; ob.keyframe_insert("scale", frame=f)
    for fc in fcurves(ob.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "scale" else "LINEAR"
    return ob
outline_rect("Outline_shaft", 3.92, 4.88, L3[1] - 0.1, 0.15, 725, 745, 762)
# arrows: bevelled white shaft + head, pointing down the shaft
M_ARW = mat("air_arrow", (1, 1, 1), 0.35, emit=0.6)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.07, depth=0.5, location=(0, 0, 0.25))
a_body = bpy.context.object
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.17, radius2=0.0, depth=0.3, location=(0, 0, -0.15), rotation=(math.pi, 0, 0))
a_head = bpy.context.object
for o in (a_body, a_head): o.select_set(True)
bpy.context.view_layer.objects.active = a_body; bpy.ops.object.join()
ARROW = bpy.context.object; ARROW.name = "AirArrow_src"; ARROW.data.materials.append(M_ARW); link(ARROW, C_FX)
bv = ARROW.modifiers.new("bev", "BEVEL"); bv.width = 0.02; bv.segments = 2
ARROW.hide_render = True; ARROW.location = (0, 0, -900); ARROW.data.transform(__import__("mathutils").Matrix.Scale(2.6, 4))   # readable in wide shots
def arrow_stream(x, z_top, z_bot, f0, f1, n=3, period=36, tag="a"):
    for k in range(n):
        ar = ARROW.copy(); C_FX.objects.link(ar); ar.hide_render = False; ar.name = f"AirArrow_{tag}_{k}"
        t = f0 + k * period // n
        ar.location = (x, -0.12, z_top); ar.scale = (0.001,) * 3; ar.keyframe_insert("location", frame=f0); ar.keyframe_insert("scale", frame=f0)
        while t < f1:
            ar.location = (x, -0.12, z_top); ar.scale = (0.001,) * 3; ar.keyframe_insert("location", frame=t); ar.keyframe_insert("scale", frame=t)
            ar.scale = (1, 1, 1); ar.keyframe_insert("scale", frame=t + 4)
            ar.location = (x, -0.12, z_bot); ar.keyframe_insert("location", frame=t + period - 2)
            ar.scale = (1, 1, 1); ar.keyframe_insert("scale", frame=t + period - 6)
            ar.scale = (0.001,) * 3; ar.keyframe_insert("scale", frame=t + period - 2)
            t += period
        for fc in fcurves(ar.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
arrow_stream(4.4, 0.2, L3[1] + 0.3, 722, 860, n=3, period=36, tag="main")
for j, x in enumerate((-0.5, 2.9, 7.1)):                                  # on "fifty": air pours down other shafts too
    arrow_stream(x, 0.2, L1[1] + 0.3, 800 + j * 4, 860, n=2, period=30, tag=f"s{j}")
# "cool all year" (f834): arrows tint pale blue
bsdf = next(n for n in M_ARW.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for f, h in [(1, "#FFFFFF"), (830, "#FFFFFF"), (842, "#BFE3FF")]:
    c = (*srgb(h), 1); bsdf.inputs["Base Color"].default_value = c; bsdf.inputs["Emission Color"].default_value = c
    bsdf.inputs["Base Color"].keyframe_insert("default_value", frame=f); bsdf.inputs["Emission Color"].keyframe_insert("default_value", frame=f)

# ---------------------------------------------------------------- 6) stat overlays (rendered in post so they stay crisp)
STATS = [{"text": "50+", "f0": 791, "f1": 852}]
json.dump(STATS, open(ROOT + r"\vo\stats.json", "w"), indent=1)
print("CHUNK 2: oil lamps x", len(lamp_objs), "| smoke wisps | darkness f645-706 | L3 villagers | shaft beam | outline | air arrows | stats.json")
