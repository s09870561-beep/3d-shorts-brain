"""Bake Mixamo clips (MX_<clip> armatures + MXA_<clip> actions) onto the CC toon rig -> actions TOON_<clip>.
World-space delta retarget: R_toon = (R_mx_pose * R_mx_rest^-1) * R_toon_rest ; hips pivot at pelvis, translation scaled."""
import bpy, math
from mathutils import Matrix, Vector, Quaternion

O = bpy.data.objects
TPL = O[globals().get("TPL_NAME", "Toon_Template")]
PREFIX = globals().get("ACT_PREFIX", "TOON_")
DUMMY = globals().get("DUMMY_NAME", "RETARGET_DUMMY")
P = "CC_Base_"

def find(arm, key):
    return next(b.name for b in arm.data.bones if b.name.startswith(P + key) and "scaleComp" not in b.name
                and ("Twist" not in b.name or "Twist" in key) and "Share" not in b.name)

MAP = {"Hips": "Hip_02", "Spine": "Waist", "Spine1": "Spine01", "Spine2": "Spine02", "Neck": "NeckTwist01", "Head": "Head_",
       "LeftShoulder": "L_Clavicle", "LeftArm": "L_Upperarm", "LeftForeArm": "L_Forearm", "LeftHand": "L_Hand",
       "RightShoulder": "R_Clavicle", "RightArm": "R_Upperarm", "RightForeArm": "R_Forearm", "RightHand": "R_Hand",
       "LeftUpLeg": "L_Thigh", "LeftLeg": "L_Calf", "LeftFoot": "L_Foot", "LeftToeBase": "L_ToeBase",
       "RightUpLeg": "R_Thigh", "RightLeg": "R_Calf", "RightFoot": "R_Foot", "RightToeBase": "R_ToeBase"}


def fc_list(act):
    try:
        return list(act.fcurves)
    except Exception:
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
        return out


def mx_basis_fn(act):
    curves = {}
    for fc in fc_list(act):
        if not fc.data_path.startswith('pose.bones["'): continue
        bn = fc.data_path.split('"')[1]; prop = fc.data_path.rsplit('.', 1)[1]
        curves.setdefault(bn, {}).setdefault(prop, {})[fc.array_index] = fc
    def basis(bn, f):
        c = curves.get(bn, {})
        loc = Vector([c.get("location", {}).get(i).evaluate(f) if c.get("location", {}).get(i) else 0.0 for i in range(3)])
        if "rotation_quaternion" in c:
            q = Quaternion([c["rotation_quaternion"].get(i).evaluate(f) if c["rotation_quaternion"].get(i) else (1.0 if i == 0 else 0.0) for i in range(4)]); q.normalize()
            R = q.to_matrix().to_4x4()
        elif "rotation_euler" in c:
            from mathutils import Euler
            R = Euler([c["rotation_euler"].get(i).evaluate(f) if c["rotation_euler"].get(i) else 0.0 for i in range(3)]).to_matrix().to_4x4()
        else:
            R = Matrix.Identity(4)
        return Matrix.Translation(loc) @ R
    return basis


def bake(clip, strip_xy=True, strip_z=False):
    mx = O["MX_" + clip]; act = bpy.data.actions["MXA_" + clip]
    basis = mx_basis_fn(act)
    A = mx.matrix_world.copy()
    Arot = A.to_quaternion()
    mb = mx.data.bones
    # mixamo armature-space poses for a frame
    order_m = [b for b in mb]   # bones are stored parents-first
    def mx_world(f):
        pose = {}
        for b in order_m:
            B = basis(b.name, f)
            pose[b.name] = (pose[b.parent.name] @ (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local) @ B
        return {k: A @ v for k, v in pose.items()}
    rest_w = {b.name: A @ b.matrix_local for b in mb}
    tb = TPL.data.bones
    tmap = {find(TPL, v): "mixamorig:" + k for k, v in MAP.items()}
    # height ratio from thighs
    m_th = (rest_w["mixamorig:LeftUpLeg"].translation + rest_w["mixamorig:RightUpLeg"].translation) / 2
    t_th = (tb[find(TPL, "L_Thigh")].head_local + tb[find(TPL, "R_Thigh")].head_local) / 2
    ratio = t_th.z / m_th.z
    m_hips_rest = rest_w["mixamorig:Hips"].translation
    f0, f1 = [int(x) for x in act.frame_range]
    first = mx_world(f0)["mixamorig:Hips"].translation; last = mx_world(f1)["mixamorig:Hips"].translation
    hip_bone = find(TPL, "Hip_02")
    new = bpy.data.actions.get(PREFIX + clip)
    if new: bpy.data.actions.remove(new)
    dummy = O.get(DUMMY)
    if not dummy:
        dummy = TPL.copy(); dummy.data = TPL.data.copy(); dummy.name = DUMMY
        bpy.context.scene.collection.objects.link(dummy); dummy.hide_render = True
        for pb in dummy.pose.bones:
            for c in list(pb.constraints): pb.constraints.remove(c)
    dummy.animation_data_clear(); dummy.animation_data_create()
    for pb in dummy.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.matrix_basis = Matrix.Identity(4)
    prevq = {}
    for f in range(f0, f1 + 1):
        W = mx_world(f)
        u = (f - f0) / max(1, f1 - f0)
        drift = (last - first) * u
        hip_d = W["mixamorig:Hips"].translation - m_hips_rest - Vector((drift.x if strip_xy else 0, drift.y if strip_xy else 0, drift.z if strip_z else 0))
        pose = {}
        for b in tb:
            rel = (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local
            base = pose[b.parent.name] @ rel if b.parent else rel
            if b.name in tmap:
                mn = tmap[b.name]
                d = W[mn].to_quaternion() @ rest_w[mn].to_quaternion().inverted()
                rq = (d @ b.matrix_local.to_quaternion()).to_matrix().to_4x4()
                if b.name == hip_bone:
                    piv = t_th
                    M = Matrix.Translation(piv + hip_d * ratio) @ d.to_matrix().to_4x4() @ Matrix.Translation(-piv) @ b.matrix_local
                else:
                    M = Matrix.Translation(base.translation) @ rq
                pose[b.name] = M
            else:
                pose[b.name] = base
        for b in tb:
            if b.name not in tmap: continue
            rel = (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local
            par = pose[b.parent.name] if b.parent else Matrix.Identity(4)
            Bm = rel.inverted() @ par.inverted() @ pose[b.name]
            pb = dummy.pose.bones[b.name]
            q = Bm.to_quaternion()
            if b.name in prevq and prevq[b.name].dot(q) < 0: q.negate()
            prevq[b.name] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f - f0 + 1, group=b.name)
            if b.name == hip_bone:
                pb.location = Bm.translation
                pb.keyframe_insert("location", frame=f - f0 + 1, group=b.name)
    a = dummy.animation_data.action; a.name = PREFIX + clip; a.use_fake_user = True
    dummy.animation_data.action = None
    return a.name, f1 - f0 + 1
