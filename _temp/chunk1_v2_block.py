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

def climb(role, act, start, edge_xy, floor_xy, speed=1.0, blend_in=5):
    """Crouch on the trench edge -> legs over -> drop to the floor. Root adds the extra depth our trench has."""
    a_ = bpy.data.actions[act]; f0, f1 = int(a_.frame_range[0]), int(a_.frame_range[1])
    tr = {f: hips_at(role, act, f) for f in range(f0, f1 + 1)}
    z0 = tr[f0].z
    T = next(f for f in sorted(tr) if tr[f].z < z0 - 0.08)
    L = next((f for f in sorted(tr) if f > T and f + 1 in tr and tr[f].z < z0 - 0.2 and tr[f + 1].z - tr[f].z > -0.006), T + 20)
    d0 = (tr[L] - tr[f0]).to_2d()
    want = Vector((floor_xy[0] - edge_xy[0], floor_xy[1] - edge_xy[1]))
    rot = math.degrees(math.atan2(want.y, want.x) - math.atan2(d0.y, d0.x)) if d0.length > 0.05 else 0.0
    ledge = foot_z(role, act, f0, rot)
    pre = anchor(role, act, f0, edge_xy, -ledge, rot)
    post = anchor(role, act, L, floor_xy, FLOOR, rot)
    sc_T = round(start + (T - f0) * speed); sc_L = round(start + (L - f0) * speed)
    return dict(item=dict(act=act, start=start, a0=f0, a1=f1, scale=speed, blend_in=blend_in),
                rot=rot, pre=pre, post=post, T=sc_T, L=sc_L, end=round(start + (f1 - f0) * speed))

# ------------------------------------------------------------------ marks (trench floor y 0..1.2, back edge y 1.2)
DIG_XY = (-1.55, 1.75)
D_EDGE, D_FLOOR = (-0.35, 1.45), (-0.35, 0.65)
M0, M_EDGE, M_FLOOR = (-2.6, 3.2), (0.6, 1.5), (0.62, 0.72)
K_EDGE, K_FLOOR = (0.1, 1.45), (0.1, 0.55)
HUDDLE_AT = 152

# ------------------------------------------------------------------ DAD: dig -> FREEZE + look back at the flash -> climb down first -> reach up for the kid -> shield
D_DIG = hips_at("DAD", "DAD_digging", 44)
CD = climb("DAD", "DAD_climb_down", 76, D_EDGE, D_FLOOR, speed=0.7)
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
                  (75, react_root, 0, "LINEAR"), (76, CD["pre"], CD["rot"], "LINEAR"),
                  (CD["T"], CD["pre"], CD["rot"], "FALL"), (CD["L"], CD["post"], CD["rot"], "BEZIER"),
                  (HELP_AT, CD["post"], CD["rot"], "BEZIER"), (HELP_AT + 8, help_root, 180, "BEZIER"),
                  (HUDDLE_AT, help_root, 180, "BEZIER"), (HUDDLE_AT + 8, cover_root, 0, "BEZIER")])

# ------------------------------------------------------------------ MOM: idle -> FREEZE + look back -> runs -> climbs down -> ducks over the kid
CM = climb("MOM", "MOM_climb_down", 94, M_EDGE, M_FLOOR, speed=0.75)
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
                  (74, m_run0, MOM_RUN_ROT, "LINEAR"), (93, m_run1, MOM_RUN_ROT, "LINEAR"), (94, CM["pre"], CM["rot"], "LINEAR"),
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

