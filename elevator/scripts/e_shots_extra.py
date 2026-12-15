"""Per-shot extras: S7b closed cabin, S8 ghost cabin + hotspot/ripples, S9 X-ray + rope glow + brake flash,
S10b/S11 1945 operator + coiled cable + modern offices hidden, floor-display digits (handler)."""
import bpy, math
from mathutils import Vector, Matrix
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene; vl = bpy.context.view_layer
X = clear_coll("ShotExtras")

def vis_keys(obj, ranges, prop_list=("hide_render", "hide_viewport")):
    """visible only inside [(f0,f1),...]"""
    obj.animation_data_create()
    for p in prop_list:
        setattr(obj, p, True); obj.keyframe_insert(p, frame=1)
        for f0, f1 in ranges:
            setattr(obj, p, False); obj.keyframe_insert(p, frame=f0)
            setattr(obj, p, True); obj.keyframe_insert(p, frame=f1 + 1)
    set_interp(obj, 'CONSTANT', path="hide_render"); set_interp(obj, 'CONSTANT', path="hide_viewport")

def hide_in(obj, ranges):
    obj.animation_data_create()
    for p in ("hide_render",):
        setattr(obj, p, False); obj.keyframe_insert(p, frame=1)
        for f0, f1 in ranges:
            setattr(obj, p, True); obj.keyframe_insert(p, frame=f0)
            setattr(obj, p, False); obj.keyframe_insert(p, frame=f1 + 1)
    set_interp(obj, 'CONSTANT', path="hide_render")

# ---------- S7b: closed cabin (front walls visible only there)
for n in ("elevator_car_wall_par_7", "elevator_car_wall_par_2", "elevator_car_part_4"):
    o = D.objects[n]; o.hide_set(False)
    vis_keys(o, [(606, 658)], ("hide_render",))

# ---------- counterweight out of the Car collection (so the ghost instance doesn't duplicate it)
CWC = coll("Counterweight")
for o in [D.objects["Counterweight"]] + [o for o in D.objects if o.name.startswith("CW_Plate")]:
    for c in list(o.users_collection): c.objects.unlink(o)
    CWC.objects.link(o)

# ---------- S8: ghost cabin 3.3 m above the real one (collection instance of Car), standing ghost hero
GH = 3.35
gi = D.objects.new("Ghost_CarInst", None); gi.instance_type = 'COLLECTION'; gi.instance_collection = D.collections["Car"]
gi.location = (0, 0, GH); X.objects.link(gi); vis_keys(gi, [(659, 800)])
rig = D.objects["CarRig"]
tpl = D.objects["BG_PersonMesh"]; harm = D.objects["HeroArm"]
ga = harm.copy(); ga.data = harm.data; ga.animation_data_clear(); X.objects.link(ga); ga.name = "Ghost_HeroArm"
ga.parent = rig; ga.matrix_parent_inverse = Matrix.Identity(4); ga.location = (0, 0.1, GH + 0.08); ga.rotation_euler = (0, 0, 0)
ga.animation_data_create(); act = D.actions["HERO_idle"]; ga.animation_data.action = act
try: ga.animation_data.action_slot = act.slots[0]
except Exception: pass
gm = D.objects.new("Ghost_HeroMesh", tpl.data); X.objects.link(gm); gm.parent = ga
md = gm.modifiers.new("arm", 'ARMATURE'); md.object = ga
hm = D.materials["Hero_Body"]
gm.material_slots[0].link = 'OBJECT'; gm.material_slots[0].material = hm
vis_keys(ga, [(659, 800)]); vis_keys(gm, [(659, 800)])
M_HOT = mat("E_Hotspot", PAL["hotred"], 0.5, emit=PAL["hotred"], estr=8.0, alpha=0.85)
M_GRN = mat("E_Spread", PAL["lime"], 0.5, emit=PAL["lime"], estr=6.0, alpha=0.8)
def disc(name, r, m, parent, loc):
    me = D.meshes.new(name); import bmesh
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=r); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); X.objects.link(o); me.materials.append(m)
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.location = loc; return o
hot = disc("Ghost_Hotspot", 0.22, M_HOT, rig, (0, 0.1, GH + 0.09))
vis_keys(hot, [(C("spread") - 30, 800)])
for f, s in ((C("spread") - 30, 0.2), (C("spread") - 22, 1.15), (C("spread") - 16, 1.0)):
    hot.scale = (s, s, s); hot.keyframe_insert("scale", frame=f)
# green ripples spreading along the lying body (3 rings, staggered loop)
for i in range(3):
    ring = disc(f"Spread_Ring{i}", 0.5, M_GRN, rig, (0, 0.1, 0.09))
    ring.scale = (1.0, 0.45, 1)
    vis_keys(ring, [(C("spread"), 800)])
    for cyc in range(4):
        f0 = C("spread") + i * 10 + cyc * 30
        ring.scale = (0.2, 0.09, 1); ring.keyframe_insert("scale", frame=f0)
        ring.scale = (2.2, 0.95, 1); ring.keyframe_insert("scale", frame=f0 + 28)
    # hollow the disc into a ring with a solidify-free trick: inner hole via boolean is costly -> use emission falloff
# ---------- S9: X-ray switch for building/shaft materials (driver on scene["xray"])
sc["xray"] = 0.0
sc.keyframe_insert('["xray"]', frame=801); sc["xray"] = 0.0; sc.keyframe_insert('["xray"]', frame=806)
sc["xray"] = 1.0; sc.keyframe_insert('["xray"]', frame=822); sc["xray"] = 1.0; sc.keyframe_insert('["xray"]', frame=921)
sc["xray"] = 0.0; sc.keyframe_insert('["xray"]', frame=922)
XR_MATS = [m for m in D.materials if m.name.startswith("E_") and m.name not in ("E_Cable", "E_Hotspot", "E_Spread", "E_SafetyYellow")]
for m in XR_MATS:
    t = m.node_tree; N = t.nodes
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    if any(n.name == "XR_mix" for n in N): continue
    src_link = out.inputs[0].links[0] if out.inputs[0].links else None
    if not src_link: continue
    src = src_link.from_socket
    fr = N.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = 0.25
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*PAL["cyan"], 1)
    mth = N.new('ShaderNodeMath'); mth.operation = 'MULTIPLY'; mth.inputs[1].default_value = 3.0
    t.links.new(fr.outputs['Facing'], mth.inputs[0]); t.links.new(mth.outputs[0], em.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent')
    add = N.new('ShaderNodeAddShader'); t.links.new(em.outputs[0], add.inputs[0]); t.links.new(tr.outputs[0], add.inputs[1])
    val = N.new('ShaderNodeValue'); val.name = "XR_val"
    dr = val.outputs[0].driver_add("default_value").driver; dr.type = 'AVERAGE'
    v = dr.variables.new(); v.type = 'SINGLE_PROP'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = '["xray"]'
    mix = N.new('ShaderNodeMixShader'); mix.name = "XR_mix"
    t.links.new(val.outputs[0], mix.inputs[0]); t.links.new(src, mix.inputs[1]); t.links.new(add.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
# offices + people + plants hidden during the X-ray (keeps the tower readable)
for cname in ("Offices", "BGPeople", "OfficeLights"):
    for o in D.collections[cname].objects: hide_in(o, [(801, 921), (1029, 1217)])
# ropes: each gets its own glowing material, lighting up one-by-one on "...up to eight cables"
for i in range(8):
    o = D.objects[f"Rope_{i}"]
    m = D.materials.get(f"E_RopeGlow{i}") or D.materials["E_Cable"].copy(); m.name = f"E_RopeGlow{i}"
    o.data.materials.clear(); o.data.materials.append(m)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = (*PAL["cyan"], 1)
    s_in = b.inputs['Emission Strength']
    f_on = C("elevators") + 8 + i * int((C("eight") - C("elevators") - 8) / 8)
    for f, v in ((1, 0.0), (f_on - 1, 0.0), (f_on, 14.0), (f_on + 5, 5.0), (C("brakes") + 20, 5.0), (C("brakes") + 30, 0.0)):
        s_in.default_value = v; s_in.keyframe_insert("default_value", frame=f)
# brake: safety-gear wedges flash at the clamp
for n in ("SafetyGear_L", "SafetyGear_R"):
    o = D.objects[n]
    m = mat(f"E_Brake_{n}", (0.9, 0.62, 0.02), 0.5, emit=(1.0, 0.55, 0.1), estr=0.0)
    o.data.materials.clear(); o.data.materials.append(m)
    b = next(nn for nn in m.node_tree.nodes if nn.type == 'BSDF_PRINCIPLED'); s_in = b.inputs['Emission Strength']
    for f, v in ((1, 0.0), (C("brakes") - 1, 0.0), (C("brakes"), 25.0), (C("brakes") + 10, 8.0), (C("brakes") + 30, 0.0)):
        s_in.default_value = v; s_in.keyframe_insert("default_value", frame=f)

# ---------- S10b/S11: 1945 operator (uniform, seen from behind) + coiled cable in the pit
op_a = harm.copy(); op_a.data = harm.data; op_a.animation_data_clear(); X.objects.link(op_a); op_a.name = "Op_Arm"
op_a.parent = rig; op_a.matrix_parent_inverse = Matrix.Identity(4); op_a.location = (0.0, 0.0, 0.08); op_a.rotation_euler = (0, 0, math.pi)
op_a.animation_data_create(); act = D.actions["HERO_idle"]; op_a.animation_data.action = act
try: op_a.animation_data.action_slot = act.slots[0]
except Exception: pass
op_m = D.objects.new("Op_Mesh", tpl.data); X.objects.link(op_m); op_m.parent = op_a
md = op_m.modifiers.new("arm", 'ARMATURE'); md.object = op_a
um = D.materials.get("Op_Uniform") or D.materials["BG_Body"].copy(); um.name = "Op_Uniform"
cr = next(n for n in um.node_tree.nodes if n.type == 'VALTORGB')
for e in cr.color_ramp.elements: e.color = (0.05, 0.06, 0.10, 1)
op_m.material_slots[0].link = 'OBJECT'; op_m.material_slots[0].material = um
vis_keys(op_a, [(1029, 1217)]); vis_keys(op_m, [(1029, 1217)])
# coil
cu = D.curves.new("CableCoil", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.022; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); N_ = 14 * 36; sp.points.add(N_ - 1)
import random; random.seed(3)
for i in range(N_):
    a = i / 36 * 2 * math.pi; r = 0.55 + 0.08 * math.sin(i * 0.37) + random.uniform(-0.02, 0.02)
    sp.points[i].co = (CAR_X + r * math.cos(a), CAR_Y + r * 0.8 * math.sin(a), PIT_Z + 0.03 + 0.045 * i / 36, 1)
coil = D.objects.new("CableCoil", cu); X.objects.link(coil); cu.materials.append(D.materials["E_Cable"])
vis_keys(coil, [(C("snap") + 10, 1217)])

# ---------- floor display: red LED digits on the cabin panel, driven by car height
M_LED = mat("E_LED", (0.05, 0, 0), 0.4, emit=(1.0, 0.05, 0.02), estr=18.0)
FONT = D.fonts.load(r"C:\Windows\Fonts\consolab.ttf", check_existing=True)
tcu = D.curves.new("FloorDisplay", 'FONT'); tcu.body = "10"; tcu.font = FONT; tcu.size = 0.085
tcu.align_x = 'CENTER'; tcu.align_y = 'CENTER'
disp = D.objects.new("FloorDisplay", tcu); X.objects.link(disp); tcu.materials.append(M_LED)
panel = D.objects["elevator_control_panel_part_3"]
pc = sum((panel.matrix_world @ Vector(v) for v in panel.bound_box), Vector()) / 8
disp.parent = rig; disp.matrix_parent_inverse = Matrix.Identity(4)
disp.location = rig.matrix_world.inverted() @ (pc + Vector((0, -0.012, 0)))
disp.rotation_euler = (math.radians(90), 0, math.radians(180))
txt = D.texts.get("e_handlers.py") or D.texts.new("e_handlers.py")
txt.from_string('''import bpy
def e_floor_display(scene, depsgraph=None):
    d = bpy.data.objects.get("FloorDisplay"); r = bpy.data.objects.get("CarRig")
    if not d or not r: return
    fl = max(0, min(12, int(r.location.z // 3.0 + 0.5)))
    arrow = "\\u25bc" if scene.frame_current < 1218 or True else ""
    s = ("L" if fl == 0 else str(fl))
    if d.data.body != s: d.data.body = s
for h in list(bpy.app.handlers.frame_change_pre):
    if getattr(h, "__name__", "") == "e_floor_display": bpy.app.handlers.frame_change_pre.remove(h)
bpy.app.handlers.frame_change_pre.append(e_floor_display)
''')
txt.use_module = True
exec(txt.as_string())
print("shot extras done")
