"""Mixamo FBX clip -> any humanoid rig (Mixamo / Mixamo-prefixed / UE-style), baked to a new action.
World-space rotation transfer with rest-direction alignment (handles T-pose vs A-pose):
    R_tgt = R_src(f) @ R_src_rest^-1 @ C @ R_tgt_rest,   C = rotation taking tgt rest bone dir onto src rest bone dir
Runs inside a throw-away scene so the heavy main scene is never evaluated."""
import bpy, re, os
from mathutils import Matrix, Quaternion, Vector

MIXAMO = ["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head",
          "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "RightShoulder", "RightArm", "RightForeArm", "RightHand",
          "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase", "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase"]
UE = {"Hips": "pelvis", "Spine": "spine_01", "Spine1": "spine_02", "Spine2": "spine_03", "Neck": "neck_01", "Head": "head",
      "LeftShoulder": "clavicle_l", "LeftArm": "upperarm_l", "LeftForeArm": "lowerarm_l", "LeftHand": "hand_l",
      "RightShoulder": "clavicle_r", "RightArm": "upperarm_r", "RightForeArm": "lowerarm_r", "RightHand": "hand_r",
      "LeftUpLeg": "thigh_l", "LeftLeg": "calf_l", "LeftFoot": "foot_l", "LeftToeBase": "ball_l",
      "RightUpLeg": "thigh_r", "RightLeg": "calf_r", "RightFoot": "foot_r", "RightToeBase": "ball_r"}

def canon(n): return re.sub(r"_\d+$", "", n.split(":")[-1])

def bone_map(src_arm, tgt_arm):
    """mixamo canonical -> (src bone name, tgt bone name)"""
    s = {canon(b.name): b.name for b in src_arm.data.bones}
    t = {canon(b.name): b.name for b in tgt_arm.data.bones}
    ue = "pelvis" in t
    out = {}
    for k in MIXAMO:
        tk = UE[k] if ue else k
        if k in s and tk in t: out[k] = (s[k], t[tk])
    return out

def _rot(m): return m.to_3x3().normalized().to_quaternion()

def load_clip(path):
    bo, ba = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=path)
    arm = next(o for o in bpy.data.objects if o not in bo and o.type == "ARMATURE")
    act = next(a for a in bpy.data.actions if a not in ba)
    extra = [o for o in bpy.data.objects if o not in bo and o is not arm]
    return arm, act, extra

def retarget(src_arm, src_act, tgt_arm, name, hips_scale=None):
    """Bake src_act (on src_arm) onto tgt_arm as a new action called `name` (fake user). Returns the action."""
    old_scene = bpy.context.window.scene
    tmp = bpy.data.scenes.new("_retarget"); tmp.render.fps = 30
    tmp.collection.objects.link(src_arm)
    if tgt_arm.name not in tmp.collection.objects: tmp.collection.objects.link(tgt_arm)
    bpy.context.window.scene = tmp
    try:
        src_arm.animation_data_create(); src_arm.animation_data.action = src_act
        try:
            if src_act.slots: src_arm.animation_data.action_slot = src_act.slots[0]
        except Exception: pass
        f0, f1 = (int(round(v)) for v in src_act.frame_range)
        bm = bone_map(src_arm, tgt_arm)
        Sw, Tw = src_arm.matrix_world.copy(), tgt_arm.matrix_world.copy()
        Tw_rot_inv = _rot(Tw).inverted()
        # rest data (world)
        sb, tb = src_arm.data.bones, tgt_arm.data.bones
        C, Rs_rest_inv, Rt_rest = {}, {}, {}
        for k, (s, t) in bm.items():
            ds = (Sw @ sb[s].tail_local) - (Sw @ sb[s].head_local)
            dt = (Tw @ tb[t].tail_local) - (Tw @ tb[t].head_local)
            C[k] = dt.normalized().rotation_difference(ds.normalized())
            Rs_rest_inv[k] = _rot(Sw @ sb[s].matrix_local).inverted()
            Rt_rest[k] = _rot(Tw @ tb[t].matrix_local)
        # leg-length ratio for hips translation
        def leg(arm, bones, up, low):
            return (bones[up].head_local - bones[low].head_local).length * arm.matrix_world.to_scale()[0]
        if hips_scale is None:
            try:
                hips_scale = leg(tgt_arm, tb, bm["LeftUpLeg"][1], bm["LeftFoot"][1]) / leg(src_arm, sb, bm["LeftUpLeg"][0], bm["LeftFoot"][0])
            except Exception: hips_scale = 1.0
        hips_src_rest_w = Sw @ sb[bm["Hips"][0]].head_local
        t_of = {t: k for k, (s, t) in bm.items()}
        # target bones in hierarchy order
        order = []
        def walk(b):
            order.append(b)
            for c in b.children: walk(c)
        for b in tb:
            if b.parent is None: walk(b)
        act = bpy.data.actions.new(name); act.use_fake_user = True
        tgt_arm.animation_data_create(); tgt_arm.animation_data.action = act
        for pb in tgt_arm.pose.bones: pb.rotation_mode = "QUATERNION"
        prev_q = {}
        for f in range(f0, f1 + 1):
            tmp.frame_set(f)
            pose_arm = {}
            for b in order:
                rest = b.matrix_local
                if b.parent:
                    par_pose, par_rest = pose_arm[b.parent.name], b.parent.matrix_local
                    chain = par_pose @ par_rest.inverted() @ rest
                else:
                    chain = rest.copy()
                k = t_of.get(b.name)
                if k:
                    s = bm[k][0]
                    Rs = _rot(Sw @ src_arm.pose.bones[s].matrix)
                    Rt_w = Rs @ Rs_rest_inv[k] @ C[k] @ Rt_rest[k]
                    Rt_a = Tw_rot_inv @ Rt_w
                    loc = chain.to_translation()
                    if k == "Hips":
                        hw = Sw @ src_arm.pose.bones[s].head
                        d_world = (hw - hips_src_rest_w) * hips_scale
                        loc = loc + (Tw.inverted().to_3x3() @ d_world)
                    pose_arm[b.name] = Matrix.Translation(loc) @ Rt_a.to_matrix().to_4x4()
                else:
                    pose_arm[b.name] = chain
                basis = chain.inverted() @ pose_arm[b.name]
                pb = tgt_arm.pose.bones[b.name]
                q = basis.to_quaternion()
                if b.name in prev_q: q.make_compatible(prev_q[b.name])
                prev_q[b.name] = q
                if k or b.parent is None:
                    pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f - f0 + 1)
                    if k == "Hips":
                        pb.location = basis.to_translation(); pb.keyframe_insert("location", frame=f - f0 + 1)
        tgt_arm.animation_data.action = None
        for pb in tgt_arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        return act
    finally:
        bpy.context.window.scene = old_scene
        bpy.data.scenes.remove(tmp)
