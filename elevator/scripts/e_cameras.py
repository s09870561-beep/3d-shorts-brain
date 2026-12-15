"""Shot cameras + timeline markers (camera binding). Follow cams are baked per frame from car_z()."""
import bpy, math
from mathutils import Vector, Euler, Matrix
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
exec(open(r"D:\3d shorts\elevator\scripts\e_timeline.py").read().split("rig = D.objects[\"CarRig\"]")[0])
D = bpy.data; sc = bpy.context.scene
CC = coll("Cameras")
rig = D.objects["CarRig"]

def cam(name, lens=35, parent=None, fstop=None, focus=None):
    o = D.objects.get(name)
    if o:
        o.animation_data_clear(); o.data.animation_data_clear()
    else:
        o = D.objects.new(name, D.cameras.new(name)); CC.objects.link(o)
    o.data.lens = lens; o.data.sensor_fit = 'AUTO'; o.data.sensor_width = 36
    o.data.clip_start = 0.05; o.data.clip_end = 2000
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4)
    if fstop:
        o.data.dof.use_dof = True; o.data.dof.aperture_fstop = fstop
        if focus: o.data.dof.focus_object = focus
    else:
        o.data.dof.use_dof = False
    return o

def look_rot(loc, target, roll=0.0):
    d = (Vector(target) - Vector(loc)).normalized()
    q = d.to_track_quat('-Z', 'Y')
    e = q.to_euler(); e.rotate_axis('Z', math.radians(roll)) if False else None
    m = q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    return m.to_euler()

def shake(f, amp, freq=1.0, seed=0.0):
    return Vector((amp * (math.sin(f * 1.31 * freq + seed) + 0.5 * math.sin(f * 3.7 * freq + seed * 2)),
                  0.0,
                  amp * (math.sin(f * 1.73 * freq + seed * 3) + 0.5 * math.sin(f * 4.3 * freq + seed))))

def bake(o, f0, f1, fn):
    for f in range(f0, f1 + 1):
        loc, rot, lens = fn(f)
        o.location = loc; o.rotation_euler = rot
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        if lens is not None:
            o.data.lens = lens; o.data.keyframe_insert("lens", frame=f)

def sm(u):  # smoothstep
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

hero_head = D.objects.get("HeroFocus") or D.objects.new("HeroFocus", None)
if hero_head.name not in CC.objects: CC.objects.link(hero_head)
hero_head.parent = D.objects["HeroRig"]; hero_head.location = (0, 0, 1.45)

CAR = Vector((CAR_X, CAR_Y, 0))
# ---------------- S1 / S12: inside the cabin, low angle toward the doors + floor display
c1 = cam("CAM_S1", 20, parent=rig, fstop=2.8, focus=hero_head)
def f_s1(f):
    base = Vector((0.10, -2.15, 0.32))
    tgt = Vector((0.05, 1.0, 1.75))
    lens = 20.0
    if 36 <= f <= 48: lens = 20 + 7 * sm((f - 36) / 12)          # crash zoom on the jump
    elif 48 < f <= 99: lens = 27
    if f >= 1218: lens = 20 + 3 * sm((f - 1218) / 70)
    sh = shake(f, 0.006 + (0.03 if C("bonk") <= f <= C("bonk") + 6 else 0), 1.0, 1.0)
    loc = base + sh
    return loc, look_rot(loc, tgt, roll=-3.0), lens
bake(c1, 1, 99, f_s1); bake(c1, 1218, sc.frame_end, f_s1)
# ---------------- S2a: machine room close-up on the ropes leaving the sheave
c2a = cam("CAM_S2a", 32, fstop=4.0)
def f_s2a(f):
    u = (f - 100) / 31
    loc = Vector((-1.75 + 0.2 * u, -2.7 + 0.3 * u, 37.55 + 0.1 * u)) + shake(f, 0.004 + (0.035 if f >= C("snapped") else 0), 1.4, 2.0)
    return loc, look_rot(loc, (-0.15, 0.0, 37.75), roll=3.0), None
bake(c2a, 100, 131, f_s2a)
c2a.data.dof.focus_distance = 2.4
# ---------------- S2b: wide tower, dolly zoom onto the dropping car
c2b = cam("CAM_S2b", 50)
def f_s2b(f):
    u = sm((f - 132) / 42)
    zc = car_z(f) + 1.4
    d = 46 - 30 * u
    lens = 50 * d / 46 * (1.0 - 0.35 * u)
    loc = Vector((CAR_X, -d, zc + 2.0 - 1.0 * u))
    return loc, look_rot(loc, (CAR_X, 0, zc - 2.5 * u)), lens
bake(c2b, 132, 174, f_s2b)
# ---------------- S3: follow cam beside the falling car, dutch tilt, growing shake
c3 = cam("CAM_S3", 26, fstop=4.0, focus=hero_head)
def f_s3(f):
    zc = car_z(max(175, f - 3))
    u = (f - 175) / 117
    loc = Vector((CAR_X + 1.6, -5.6, zc + 2.2)) + shake(f, 0.01 + 0.04 * u, 1.6, 3.0)
    return loc, look_rot(loc, (CAR_X, CAR_Y, car_z(f) + 1.0), roll=4.0 + 2 * u), None
bake(c3, 175, 292, f_s3)
# ---------------- S4: slow glide around the hanging car (freeze-time)
c4 = cam("CAM_S4", 32, fstop=5.6, focus=hero_head)
def f_s4(f):
    u = (f - 293) / 123
    a = math.radians(-28 + 36 * sm(u))
    zc = car_z(f)
    loc = Vector((CAR_X + 6.2 * math.sin(a), CAR_Y - 6.2 * math.cos(a), zc + 1.6))
    return loc, look_rot(loc, (CAR_X, CAR_Y, zc + 1.2), roll=1.5), None
bake(c4, 293, 416, f_s4)
# ---------------- S5: weightless medium shot (pulled back so the head stays under the timer)
c5 = cam("CAM_S5", 38, fstop=2.8, focus=hero_head)
def f_s5(f):
    u = (f - 417) / 88
    a = math.radians(-10 + 16 * u)
    zc = car_z(f)
    loc = Vector((CAR_X + 4.4 * math.sin(a), CAR_Y - 4.4 * math.cos(a), zc + 1.05))
    return loc, look_rot(loc, (CAR_X, CAR_Y, zc + 1.30), roll=-2.0), None
bake(c5, 417, 505, f_s5)
# ---------------- S6: 75-degree slow-mo arc rising with the hero, snap + shake on impact
c6 = cam("CAM_S6", 30, fstop=2.8, focus=hero_head)
def f_s6(f):
    u = sm((f - 506) / (C("ceiling") - 506))
    a = math.radians(-40 + 75 * u)
    zc = car_z(f)
    loc = Vector((CAR_X + 3.0 * math.sin(a), CAR_Y - 3.0 * math.cos(a), zc + 1.0 + 1.3 * u))
    if f >= C("ceiling"):
        k = f - C("ceiling"); loc += shake(f, 0.06 * math.exp(-k / 6), 3.0, 4.0)
    return loc, look_rot(loc, (CAR_X, CAR_Y, zc + 1.9), roll=0), None
bake(c6, 506, 570, f_s6)
# ---------------- S7a: side view of the shaft bottom, the car slams into the pit on "over"
c7a = cam("CAM_S7a", 22)
def f_s7a(f):
    u = (f - 571) / 28
    loc = Vector((CAR_X + 1.2, -6.2, 2.2 - 0.6 * u)) + shake(f, 0.004 + 0.02 * u, 2.0, 5.0)
    return loc, look_rot(loc, (CAR_X, CAR_Y, 1.6 - 0.6 * u)), None
bake(c7a, 571, 605, f_s7a)
# ---------------- S7b: inside the dark, closed cab (after the black): medium on the terrified hero
c7b = cam("CAM_S7b", 15, parent=rig)
def f_s7b(f):
    u = (f - 606) / 52
    loc = Vector((0.62, -0.62, 1.95 - 0.08 * u)) + shake(f, 0.003, 1.0, 6.0)
    return loc, look_rot(loc, (-0.05, 0.25, 0.75 - 0.25 * u), roll=-5), None
bake(c7b, 606, 658, f_s7b)
# ---------------- S8: looking ~40 deg down into the stacked cabins (ghost standing above, real lying below)
c8 = cam("CAM_S8", 21)
def f_s8(f):
    zc = car_z(f); u = (f - 659) / 141
    loc = Vector((CAR_X + 0.15, -5.9 + 0.3 * u, zc + 5.6))
    return loc, look_rot(loc, (CAR_X, CAR_Y + 0.2, zc + 1.55)), None
bake(c8, 659, 800, f_s8)
# ---------------- S9: crane pull-back to the full X-ray tower, then push into the brake
c9 = cam("CAM_S9", 30)
def f_s9(f):
    zc = car_z(f)
    near = Vector((CAR_X + 0.6, -4.5, zc + 1.6)); far = Vector((2.0, -58.0, 20.0))
    if f < C("brakes") - 6:
        u = sm((f - 801) / (C("brakes") - 6 - 801))
        loc = near.lerp(far, u); tgt = Vector((CAR_X, 0, zc + 1.2)).lerp(Vector((0, 0, 19)), u)
        lens = 30 - 8 * u
    else:
        u = sm((f - (C("brakes") - 6)) / 14)
        close = Vector((CAR_X - 0.6, -1.9, zc + 0.35))
        loc = far.lerp(close, u); tgt = Vector((0, 0, 19)).lerp(Vector((CAR_X - 1.2, CAR_Y - 0.1, zc - 0.1)), u)
        lens = 22 + 28 * u
        if f >= C("brakes") + 4: loc += shake(f, 0.02 * math.exp(-(f - C("brakes") - 4) / 8), 3.0, 7.0)
    return loc, look_rot(loc, tgt), lens
bake(c9, 801, 921, f_s9)
# ---------------- S10b: 1945 sepia X-ray shaft, the operator's car rides down, cables snap
c10b = cam("CAM_S10b", 35)
def f_s10b(f):
    zc = car_z(f); u = (f - 1029) / 90
    loc = Vector((CAR_X + 3.5, -12.0 + 2 * u, zc + 3.0))
    return loc, look_rot(loc, (CAR_X, CAR_Y, zc + 1.0)), None
bake(c10b, 1029, 1119, f_s10b)
# ---------------- S11: slow push down to the pit, ending at coil height (car resting on the coiled cable)
c11 = cam("CAM_S11", 40, fstop=3.5)
def f_s11(f):
    u = sm((f - 1120) / 97)
    loc = Vector((CAR_X + 1.2, -6.0, 3.5)).lerp(Vector((CAR_X + 1.5, -2.4, PIT_Z + 0.45)), u)
    tgt = Vector((CAR_X, CAR_Y, 0.4)).lerp(Vector((CAR_X, CAR_Y, PIT_Z + 0.45)), u)
    return loc, look_rot(loc, tgt), None
bake(c11, 1120, 1217, f_s11)
c11.data.dof.focus_distance = 2.6

for o in CC.objects:
    if o.type == 'CAMERA': set_interp(o, 'LINEAR'); set_interp(o.data, 'LINEAR')
# ---------------- markers
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
BIND = [(1, "CAM_S1"), (100, "CAM_S2a"), (132, "CAM_S2b"), (175, "CAM_S3"), (293, "CAM_S4"), (417, "CAM_S5"),
        (506, "CAM_S6"), (571, "CAM_S7a"), (606, "CAM_S7b"), (659, "CAM_S8"), (801, "CAM_S9"),
        (922, "CAM_S10a"), (1029, "CAM_S10b"), (1120, "CAM_S11"), (1218, "CAM_S1")]
for f, cn in BIND:
    if not D.objects.get(cn):
        cam(cn, 35)
    m = sc.timeline_markers.new(cn, frame=f); m.camera = D.objects[cn]
sc.camera = D.objects["CAM_S1"]
print("cameras + markers set:", len(BIND))
