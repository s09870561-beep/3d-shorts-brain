"""Machine room: traction sheave (Sketchfab pulley, scaled), motor, governor; 8 hoist ropes + 6 CW ropes.
Ropes are 3-point bezier curves hooked to empties whose positions are baked per frame
(taut before the snap, whipping/falling after)."""
import bpy, math, random, bmesh
from mathutils import Vector
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
exec(open(r"D:\3d shorts\elevator\scripts\e_timeline.py").read().split("rig = D.objects[\"CarRig\"]")[0])  # car_z, shot_at
D = bpy.data; sc = bpy.context.scene; vl = bpy.context.view_layer
random.seed(7)
MC = clear_coll("Machine")
RC = clear_coll("Ropes")
SHV = Vector((0.45, 0.0, 38.25)); R_SHV = 0.8
CW_X = 1.28
M_DARK = D.materials["E_DarkSteel"]; M_GUN = D.materials["E_Gunmetal"]; M_CABLE = mat("E_Cable", (0.55, 0.56, 0.58), 0.3, 1.0)
M_MOTOR = mat("E_MotorGreen", (0.12, 0.30, 0.22), 0.45, 0.3)

# ---- sheave + governor share the pulley mesh (axis along y, faces the camera)
src = D.meshes[D.objects["PULLEYSMD_0"].data.name]
vs = [v.co for v in src.vertices]
mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
cen = (mn + mx) / 2; ext = mx - mn
# find the axis = the smallest extent
ax = 1   # pulley axis is mesh-local y (round cross-section in x/z)
def place_pulley(name, centre, diameter, thickness):
    o = D.objects.new(name, src); MC.objects.link(o)
    s = diameter / ext.x
    o.rotation_euler = (0, 0, 0); o.scale = (s, thickness / ext.y, s)
    vl.update()
    c_w = o.matrix_world @ cen
    o.location = centre - (c_w - o.location)
    return o
sheave = place_pulley("Sheave", SHV, 2 * R_SHV, 0.42)
gov = place_pulley("Governor", Vector((-1.25, -0.3, 37.6)), 0.45, 0.1)
# spin: sheave turns with rope speed before the snap, free-wheels after
fs = C("snapped")
for o, gain in ((sheave, 1.0 / R_SHV), (gov, 1.0 / 0.22)):
    o.animation_data_clear()
    axis_idx = 1  # world y after rotation
    ang = 0.0; prev = car_z(1)
    for f in range(1, sc.frame_end + 1):
        z = car_z(f); dz = z - prev; prev = z
        if abs(dz) > 1.0: dz = 0.0         # hard cuts
        ang += dz * gain
        o.rotation_euler[ax] = ang; o.keyframe_insert("rotation_euler", index=ax, frame=f)
    set_interp(o, 'LINEAR')
# ---- motor, bedplate, pedestals (housings)
box("MR_Bedplate", -1.5, 1.6, -0.9, 0.9, 36.9, 37.05, M_DARK, MC)
mot = D.objects.new("Motor", D.meshes.new("Motor")); MC.objects.link(mot)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.45, radius2=0.45, depth=1.1)
bm.to_mesh(mot.data); bm.free(); mot.data.materials.append(M_MOTOR)
for p in mot.data.polygons: p.use_smooth = True
mot.location = (SHV.x, 1.05, SHV.z - 0.05); mot.rotation_euler = (math.radians(90), 0, 0)
box("Motor_Base", SHV.x - 0.5, SHV.x + 0.5, 0.5, 1.6, 37.05, SHV.z - 0.5, M_GUN, MC)
box("Sheave_Pedestal", SHV.x - 0.2, SHV.x + 0.2, 0.25, 0.5, 37.05, SHV.z + 0.1, M_GUN, MC)
box("Governor_Stand", -1.33, -1.17, -0.4, -0.2, 37.05, 37.6, M_GUN, MC)
for i in range(3):
    box(f"Motor_Rib{i}", SHV.x - 0.47, SHV.x + 0.47, 0.65 + i * 0.3, 0.7 + i * 0.3, SHV.z - 0.52, SHV.z + 0.42, M_MOTOR, MC)

# ---- ropes
def rope(name, r=0.022):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    cu.resolution_u = 16
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for p in sp.bezier_points:
        p.handle_left_type = p.handle_right_type = 'AUTO'; p.co = (0, 0, 0)
    ob = D.objects.new(name, cu); RC.objects.link(ob); cu.materials.append(M_CABLE)
    emps = []
    for i in range(3):
        e = D.objects.new(f"{name}_h{i}", None); e.empty_display_size = 0.05; RC.objects.link(e); emps.append(e)
        hm = ob.modifiers.new(f"h{i}", 'HOOK'); hm.object = e
        hm.vertex_indices_set([i * 3, i * 3 + 1, i * 3 + 2]); hm.center = (0, 0, 0)
    return ob, emps
NR = 8
hoist = [rope(f"Rope_{i}") for i in range(NR)]
cwr = [rope(f"CWRope_{i}") for i in range(6)]
cw = D.objects["Counterweight"]
cw_fc = next(fc for fc in fcurves(cw) if fc.data_path == "location" and fc.array_index == 2)
whip = [(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.6, 1.4)) for _ in range(NR)]
HT = 1.28 * 2.17 + 0.3
def kl(e, f, p): e.location = p; e.keyframe_insert("location", frame=f)
for f in range(1, sc.frame_end + 1):
    zc = car_z(f); s_ = shot_at(f)
    if s_ in ("S10b", "S11"):
        fsn = C("snap"); snapped = f >= fsn or s_ == "S11"
    elif s_ in ("S2a", "S2b", "S3", "S4", "S5", "S6", "S7a", "S7b"):
        fsn = fs; snapped = f >= fs
    else:
        fsn = fs; snapped = False
    k = f - fsn
    for i, (ob, emps) in enumerate(hoist):
        yo = (i - (NR - 1) / 2) * 0.05
        top = Vector((SHV.x - R_SHV, yo, SHV.z))
        bot = Vector((CAR_X - 0.30 + i * 0.06, CAR_Y + yo * 0.3, zc + HT + (3.35 if s_ == "S8" else 0.0)))
        if snapped:
            wx, wy, ws = whip[i]
            if s_ == "S2a":
                # close-up: cut ends spring up out of the groove and whip sideways
                top = Vector((SHV.x - R_SHV - wx * 0.05 * k, yo + wy * 0.03 * k, SHV.z - 0.35 + 1.2 * (1 - math.exp(-k / 5))))
                bot = Vector((bot.x + wx * 0.4 * math.sin(k * 0.3), bot.y, SHV.z - 4.0 - k * 0.05))
            else:
                L = max(0.8, 4.0 - k * 0.015)
                top = bot + Vector((wx * 0.7 * math.sin(k * 0.22 * ws), wy * 0.35 * math.cos(k * 0.17 * ws), L * (0.9 + 0.2 * math.sin(k * 0.15 * ws))))
            mid = (top + bot) / 2 + Vector((wx * 0.4, wy * 0.2, -0.3)) * (1 if snapped else 0)
        else:
            mid = (top + bot) / 2
        kl(emps[0], f, top); kl(emps[1], f, mid); kl(emps[2], f, bot)
    czt = cw_fc.evaluate(f) + 2.6
    for i, (ob, emps) in enumerate(cwr):
        yo = (i - 2.5) * 0.06
        top = Vector((SHV.x + R_SHV, yo, SHV.z)); bot = Vector((CW_X, yo * 0.6, czt))
        if snapped:
            bot = Vector((CW_X, yo * 0.6, czt)); top = bot + Vector((0.2 * math.sin(k * 0.2 + i), 0, 2.5))
        kl(emps[0], f, top); kl(emps[1], f, (top + bot) / 2); kl(emps[2], f, bot)
for ob, emps in hoist + cwr:
    for e in emps: set_interp(e, 'LINEAR')
print("machine room + ropes baked; pulley axis idx", ax)
