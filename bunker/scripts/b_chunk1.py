"""CHUNK 1 (B1-B2, f1-200): the hook. Dad digs (bite on "dig" @f9), the yard slice drops, flash + distant cloud
on "nuclear" @f56, the family runs and jumps TOWARD THE LENS into the trench (dad, mom, kid; dog peeks then hops),
then dust falls on them (B2). Requires b_props.py and b_cast.py to have run (PIVOTS, SHOVEL, CAST, seq, ...)."""
import bpy, math
from mathutils import Vector, Matrix

FLOOR = -1.9

def stand_z(role, act, f=1):
    return hips_at(role, act, f).z

def jump_info(role, act):
    a = bpy.data.actions[act]; f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
    tr = dict(clip_track(role, act, f0, min(f1, f0 + 70)))
    z0 = tr[f0].z
    T = next(f for f in sorted(tr) if tr[f].z < z0 - 0.08)
    fs = sorted(tr)
    # landing = first frame after a real drop where the hips stop falling (not the deepest crouch afterwards)
    L = next((f for f in fs if f > T and f + 1 in tr and tr[f].z < z0 - 0.25 and tr[f + 1].z - tr[f].z > -0.008),
             min((f for f in tr if T <= f <= T + 45), key=lambda f: tr[f].z))
    return dict(f0=f0, f1=f1, T=T, L=L, tr=tr)

def face(dx, dy):
    """root Z rotation (deg) so a character that faces -Y faces along (dx, dy)."""
    return math.degrees(math.atan2(dx, -dy))

def jump(role, act, scene_takeoff, start_xy, land_xy, standing_z, lead=6, tail=40, blend_in=3, speed=1.0):
    """Lay a jump-down clip so takeoff lands on scene_takeoff, feet start on the lawn and land on the trench floor."""
    J = jump_info(role, act); a0 = max(J["f0"], J["T"] - lead); a1 = min(J["f1"], J["L"] + tail)
    S = round(scene_takeoff - (J["T"] - a0) * speed); land = round(scene_takeoff + (J["L"] - J["T"]) * speed)
    ledge = J["tr"][a0].z - standing_z
    h0 = J["tr"][a0]; hL = J["tr"][J["L"]]
    pre = Vector((start_xy[0] - h0.x, start_xy[1] - h0.y, -ledge))
    post = Vector((land_xy[0] - hL.x, land_xy[1] - hL.y, FLOOR))
    return dict(item=dict(act=act, start=S, a0=a0, a1=a1, blend_in=blend_in, scale=speed), S=S, takeoff=scene_takeoff,
                land=land, end=round(S + (a1 - a0) * speed), pre=pre, post=post)

def root_keys(role, keys):
    """keys: [(frame, Vector loc, rot_z, interp)]"""
    for f, loc, rz, it in keys: key_root(role, f, loc, rz, it)
    finish_root_interp(role)

# ------------------------------------------------------------------ v2 staging helpers
FOOT = ("_foot_l", "_foot_r", "_ball_l", "_ball_r", "_L_Foot", "_R_Foot", "_L_ToeBase", "_R_ToeBase")
def foot_z(role, act, f, rot_z=0.0):
    c = CAST[role]; root, arm = c["root"], c["arm"]
    root.location = (0, 0, 0); root.rotation_euler = c["base_rot"].copy(); root.rotation_euler.z = math.radians(rot_z)
    _assign(arm, bpy.data.actions[act]); sc.frame_set(int(f))
    z = min((arm.matrix_world @ pb.head).z for pb in arm.pose.bones if pb.name.endswith(FOOT))
    arm.animation_data.action = None
    return z

def anchor(role, act, clip_f, xy, z, rot_z=0.0):
    """root location so that the hips at clip frame clip_f sit over xy (root height z)."""
    h = hips_at(role, act, clip_f, rot_z)
    return Vector((xy[0] - h.x, xy[1] - h.y, z))

def climb(role, act, start, edge_xy, floor_xy, speed=1.0, blend_in=5, lead=12):
    """Crouch on the trench edge -> legs over -> drop to the floor. Root adds the extra depth our trench has."""
    a_ = bpy.data.actions[act]; f0, f1 = int(a_.frame_range[0]), int(a_.frame_range[1])
    tr = {f: hips_at(role, act, f) for f in range(f0, f1 + 1)}
    z0 = tr[f0].z
    T = next(f for f in sorted(tr) if tr[f].z < z0 - 0.08)
    L = next((f for f in sorted(tr) if f > T and f + 1 in tr and tr[f].z < z0 - 0.2 and tr[f + 1].z - tr[f].z > -0.006), T + 20)
    d0 = (tr[L] - tr[f0]).to_2d()
    want = Vector((floor_xy[0] - edge_xy[0], floor_xy[1] - edge_xy[1]))
    rot = math.degrees(math.atan2(want.y, want.x) - math.atan2(d0.y, d0.x)) if d0.length > 0.05 else 0.0
    a0 = max(f0, T - lead)
    ledge = foot_z(role, act, a0, rot)
    pre = anchor(role, act, a0, edge_xy, -ledge, rot)
    post = anchor(role, act, L, floor_xy, FLOOR, rot)
    sc_T = round(start + (T - a0) * speed); sc_L = round(start + (L - a0) * speed)
    return dict(item=dict(act=act, start=start, a0=a0, a1=f1, scale=speed, blend_in=blend_in),
                rot=rot, pre=pre, post=post, T=sc_T, L=sc_L, end=round(start + (f1 - a0) * speed))

# ------------------------------------------------------------------ marks (trench floor y 0..1.2, back edge y 1.2)
DIG_XY = (-1.55, 1.75)
D_EDGE, D_FLOOR = (-0.35, 1.45), (-0.35, 0.65)
M0, M_EDGE, M_FLOOR = (-2.6, 3.2), (0.6, 1.5), (0.62, 0.72)
K_EDGE, K_FLOOR = (0.1, 1.45), (0.1, 0.55)
HUDDLE_AT = 152

# ------------------------------------------------------------------ DAD: dig -> FREEZE + look back at the flash -> climb down first -> reach up for the kid -> shield
D_DIG = hips_at("DAD", "DAD_digging", 44)
CD = climb("DAD", "DAD_climb_down", 72, D_EDGE, D_FLOOR, speed=0.7)
HELP_AT = CD["L"] + 6
seq("DAD", [dict(act="DAD_digging", start=1, a0=44, a1=99),
            dict(act="DAD_react_look_behind", start=56, a0=1, a1=40, blend_in=3),
            CD["item"],
            dict(act="DAD_helping_out", start=HELP_AT, a0=40, a1=200, blend_in=8),
            dict(act="DAD_cover_to_stand", start=HUDDLE_AT, a0=1, a1=43, blend_in=8, reverse=True)])
dig_root = anchor("DAD", "DAD_digging", 44, DIG_XY, 0)
react_root = anchor("DAD", "DAD_react_look_behind", 1, DIG_XY, 0)
help_root = anchor("DAD", "DAD_helping_out", 40, D_FLOOR, FLOOR, 180)
cover_root = anchor("DAD", "DAD_cover_to_stand", 43, (-0.3, 0.7), FLOOR, 0)
root_keys("DAD", [(1, dig_root, 0, "BEZIER"), (55, dig_root, 0, "LINEAR"), (58, react_root, 0, "BEZIER"),
                  (71, react_root, 0, "LINEAR"), (72, CD["pre"], CD["rot"], "LINEAR"),
                  (CD["T"], CD["pre"], CD["rot"], "FALL"), (CD["L"], CD["post"], CD["rot"], "BEZIER"),
                  (HELP_AT, CD["post"], CD["rot"], "BEZIER"), (HELP_AT + 8, help_root, 180, "BEZIER"),
                  (HUDDLE_AT, help_root, 180, "BEZIER"), (HUDDLE_AT + 8, cover_root, 0, "BEZIER")])

# ------------------------------------------------------------------ MOM: idle -> FREEZE + look back -> runs -> climbs down -> ducks over the kid
CM = climb("MOM", "MOM_climb_down", 92, M_EDGE, M_FLOOR, speed=0.75)
MOM_RUN_ROT = face(M_EDGE[0] - M0[0], M_EDGE[1] - M0[1])
seq("MOM", [dict(act="MOM_yawn", start=1, a0=1, a1=57),
            dict(act="MOM_react_look_behind", start=56, a0=1, a1=40, blend_in=3),
            dict(act="MOM_run_mom", start=72, a0=1, a1=22, repeat=1.0, blend_in=4),
            CM["item"],
            dict(act="MOM_cover_to_stand", start=HUDDLE_AT + 4, a0=1, a1=43, blend_in=8, reverse=True)])
m_idle = anchor("MOM", "MOM_yawn", 1, M0, 0)
m_react = anchor("MOM", "MOM_react_look_behind", 1, M0, 0)
m_run0 = anchor("MOM", "MOM_run_mom", 1, M0, 0, MOM_RUN_ROT)
m_run1 = anchor("MOM", "MOM_run_mom", 1, M_EDGE, 0, MOM_RUN_ROT)
m_cover = anchor("MOM", "MOM_cover_to_stand", 43, (0.55, 0.72), FLOOR, 0)
root_keys("MOM", [(1, m_idle, 0, "BEZIER"), (55, m_idle, 0, "LINEAR"), (58, m_react, 0, "BEZIER"), (71, m_react, 0, "LINEAR"),
                  (74, m_run0, MOM_RUN_ROT, "LINEAR"), (91, m_run1, MOM_RUN_ROT, "LINEAR"), (92, CM["pre"], CM["rot"], "LINEAR"),
                  (CM["T"], CM["pre"], CM["rot"], "FALL"), (CM["L"], CM["post"], CM["rot"], "BEZIER"),
                  (HUDDLE_AT + 4, CM["post"], CM["rot"], "BEZIER"), (HUDDLE_AT + 12, m_cover, 0, "BEZIER")])

# ------------------------------------------------------------------ swing: copy the blockout swing curve onto the real pivots
SEAT_BO = bpy.data.objects.get("SwingSeat")
for side, piv in PIVOTS.items():
    amp = 1.0 if side == "R" else 0.45
    for f in range(1, 81, 2):
        piv.rotation_euler.x = fcurves(SEAT_BO)[0].evaluate(f) * amp if SEAT_BO and fcurves(SEAT_BO) else 0
        piv.keyframe_insert("rotation_euler", frame=f)
KPIV = PIVOTS.get("R") or next(iter(PIVOTS.values()))
pts = [KPIV.matrix_world.inverted() @ (c.matrix_world @ Vector(b)) for c in KPIV.children for b in c.bound_box]
SEAT_LOCAL = Vector((sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), min(p.z for p in pts) + 0.06))

# ------------------------------------------------------------------ KID: swing -> hops off -> runs -> climbs down last (dad reaches for him) -> scared crouch between mom and dad
K_SIT = hips_at("KID", "KID_sit_chair", 1)
KID_SEAT = []
for f in range(1, 62, 2):
    sc.frame_set(f); seat = KPIV.matrix_world @ SEAT_LOCAL
    KID_SEAT.append((f, Vector((seat.x - K_SIT.x, seat.y - K_SIT.y, seat.z + 0.08 - K_SIT.z))))
ground0 = (KPIV.matrix_world.translation.x, KPIV.matrix_world.translation.y - 0.4)
KID_RUN_ROT = face(K_EDGE[0] - ground0[0], K_EDGE[1] - ground0[1])
CK = climb("KID", "KID_climb_down", 100, K_EDGE, K_FLOOR, speed=0.75)
SCARED_AT = CK["L"] + 10
seq("KID", [dict(act="KID_sit_chair", start=1, a0=1, a1=64),
            dict(act="KID_run_dad_kid", start=62, a0=1, a1=20, repeat=1.9, blend_in=4),
            CK["item"],
            dict(act="KID_scared_kid", start=SCARED_AT, a0=1, a1=200, blend_in=10)])
k_run0 = anchor("KID", "KID_run_dad_kid", 1, ground0, 0, KID_RUN_ROT)
k_run1 = anchor("KID", "KID_run_dad_kid", 1, K_EDGE, 0, KID_RUN_ROT)
k_scared = anchor("KID", "KID_scared_kid", 1, K_FLOOR, FLOOR, 0)
root_keys("KID", [(f, loc, 0, "LINEAR") for f, loc in KID_SEAT] +
          [(63, k_run0, KID_RUN_ROT, "LINEAR"), (99, k_run1, KID_RUN_ROT, "LINEAR"), (100, CK["pre"], CK["rot"], "LINEAR"),
           (CK["T"], CK["pre"], CK["rot"], "FALL"), (CK["L"], CK["post"], CK["rot"], "BEZIER"),
           (SCARED_AT, CK["post"], CK["rot"], "BEZIER"), (SCARED_AT + 10, k_scared, 0, "BEZIER")])

# ------------------------------------------------------------------ DOG: paws at the ground beside dad -> trots to the edge -> peeks -> hops in
DOG_FWD_ROT = 0.0          # extra yaw if the model's nose is not along -Y (checked in the test frames)
seq("DOG", [dict(act="Take 001", start=1, scale=2.4),
            dict(act="Take 001", start=57, scale=0.55, blend_in=4),
            dict(act="Take 001", start=104, scale=3.0, repeat=2, blend_in=6)])
dz = Vector((0, 0, 0))
root_keys("DOG", [(1, Vector((-2.45, 1.25, 0)), DOG_FWD_ROT, "BEZIER"), (56, Vector((-2.45, 1.25, 0)), DOG_FWD_ROT + 90, "LINEAR"),
                  (100, Vector((1.25, 1.75, 0)), DOG_FWD_ROT + 90, "BEZIER"), (102, Vector((1.25, 1.75, 0)), DOG_FWD_ROT, "BEZIER"),
                  (110, Vector((1.25, 1.75, 0)), DOG_FWD_ROT, "BEZIER"),                  # peeks over the edge
                  (114, Vector((1.25, 1.3, 0.3)), DOG_FWD_ROT, "FALL"), (121, Vector((1.25, 0.62, FLOOR)), DOG_FWD_ROT, "BEZIER")])

# ------------------------------------------------------------------ SHOVEL in dad's hands (grip = upper hand, handle aims at the lower hand)
DARM = CAST["DAD"]["arm"]
hand_r = next(b.name for b in DARM.data.bones if b.name.endswith("_hand_r"))
hand_l = next(b.name for b in DARM.data.bones if b.name.endswith("_hand_l"))
cl = SHOVEL.constraints.new("COPY_LOCATION"); cl.target = DARM; cl.subtarget = hand_r
dt = SHOVEL.constraints.new("DAMPED_TRACK"); dt.target = DARM; dt.subtarget = hand_l; dt.track_axis = "TRACK_NEGATIVE_Z"
sc.frame_set(57); held = SHOVEL.matrix_world.copy()
for c in (cl, dt):
    c.influence = 1.0; c.keyframe_insert("influence", frame=57); c.influence = 0.0; c.keyframe_insert("influence", frame=58)
SHOVEL.matrix_world = held
SHOVEL.keyframe_insert("location", frame=58); SHOVEL.keyframe_insert("rotation_euler", frame=58)
SHOVEL.location = (-2.1, 2.05, 0.05); SHOVEL.rotation_euler = (math.radians(92), 0, math.radians(35))
SHOVEL.keyframe_insert("location", frame=64); SHOVEL.keyframe_insert("rotation_euler", frame=64)
for fc in fcurves(SHOVEL):
    for k in fc.keyframe_points: k.interpolation = "QUAD"; k.easing = "EASE_IN"

# ------------------------------------------------------------------ hook camera, re-aimed at the real dad (behind the trench line)
K(1, pos=(-0.85, -0.35, 0.24), T=(-1.5, 1.7, 1.05), fstop=2.8, lens=24)
K(8, pos=(-0.9, -0.2, 0.26), T=(-1.5, 1.7, 0.95))
K(10, pos=(-0.92, -0.16, 0.30), T=(-1.5, 1.7, 0.9), roll=1.5)
K(12, pos=(-0.9, -0.14, 0.26), T=(-1.5, 1.7, 0.9), roll=-1.0)
K(14, pos=(-0.92, -0.1, 0.28), T=(-1.5, 1.7, 0.85))
ease_all(cam); ease_all(focus)

# ------------------------------------------------------------------ mushroom cloud: billowing, warm-lit base, far on the horizon
CLD = bpy.data.objects.get("MushroomCloud")
if CLD:
    CLD.location = (90, 700, -6)
    for fc in fcurves(CLD):
        if fc.data_path == "scale":
            for k in fc.keyframe_points: k.co.y *= 0.55; k.handle_left.y *= 0.55; k.handle_right.y *= 0.55
CAP, STEM = bpy.data.objects.get("Cloud_cap"), bpy.data.objects.get("Cloud_stem")
mc = bpy.data.materials.new("CLOUD_billow"); mc.use_nodes = True; nt = mc.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (0.55, 0.53, 0.52, 1); b.inputs["Roughness"].default_value = 1.0
b.inputs["Alpha"].default_value = 0.82
try: mc.surface_render_method = "BLENDED"
except Exception: pass
b.inputs["Emission Color"].default_value = (1.0, 0.42, 0.12, 1)
b.inputs["Emission Strength"].default_value = 6.0; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=57)
b.inputs["Emission Strength"].default_value = 0.15; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=110)
for o in (CAP, STEM):
    if not o: continue
    o.data.materials.clear(); o.data.materials.append(mc)
    o.modifiers.new("Sub", "SUBSURF").levels = 2
    tx = bpy.data.textures.new(o.name + "_billow", "CLOUDS"); tx.noise_scale = 0.35
    d = o.modifiers.new("Billow", "DISPLACE"); d.texture = tx
    ext = max(max(v[i] for v in o.bound_box) - min(v[i] for v in o.bound_box) for i in range(3)); d.strength = 0.09 * ext
print("CHUNK1 v2: dad climb", CD["T"], CD["L"], "rot", round(CD["rot"]), "| mom", CM["T"], CM["L"], "| kid", CK["T"], CK["L"])

# ------------------------------------------------------------------ memory budget for the 4 GB GPU
for o in list(CAST["NEIGHBOUR"]["coll"].all_objects):     # not on screen until chunk 4
    o.hide_render = True
def _budget(im):
    if im.size[0] <= 0: return None
    return 4096 if im.name.startswith("rp_") and "_dif" in im.name else 2048
shrunk = []
for im in list(bpy.data.images):
    cap = _budget(im)
    if cap and max(im.size) > cap:
        w, h = im.size; k = cap / max(w, h)
        try:
            im.scale(max(1, int(w * k)), max(1, int(h * k)))
            if im.packed_file or im.source == "FILE": im.pack()
            shrunk.append(f"{im.name[:24]} {w}->{int(w * k)}")
        except Exception as e: print("scale fail", im.name, e)
print("TEXTURE BUDGET:", len(shrunk), "images reduced")

# props that belong to later beats stay hidden until their beat (crate -> B15 jar scene)
for n, f_on in (("Crate", 1290),):
    o = bpy.data.objects.get(n)
    if o:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=f_on)

# 3D grass tufts only serve the grass-level hook shot; in the wide cutaway shots they read as a dark band
G = bpy.data.objects.get("GrassNear")
if G:
    G.hide_render = False; G.keyframe_insert("hide_render", frame=1)
    G.hide_render = True; G.keyframe_insert("hide_render", frame=44)
