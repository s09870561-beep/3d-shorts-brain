"""Pose helpers for the Renderpeople Eric glTF/FBX rig (world-space aiming, analytic two-bone reach).
All functions take the armature object and pose-bone names; each change updates the view layer
so children read their parent's new pose.
"""
import bpy, math
from mathutils import Vector, Matrix, Quaternion


CHILD = {
    'hip_02': 'spine_01_03', 'spine_01_03': 'spine_02_04', 'spine_02_04': 'spine_03_05',
    'spine_03_05': 'neck_06', 'neck_06': 'head_07', 'head_07': ('eye_l_011', 'eye_r_013'),
    'shoulder_l_023': 'upperarm_l_024', 'upperarm_l_024': 'lowerarm_l_025', 'lowerarm_l_025': 'hand_l_026',
    'hand_l_026': 'middle_01_l_035',
    'shoulder_r_048': 'upperarm_r_049', 'upperarm_r_049': 'lowerarm_r_050', 'lowerarm_r_050': 'hand_r_051',
    'hand_r_051': 'middle_01_r_060',
    'upperleg_l_074': 'lowerleg_l_075', 'lowerleg_l_075': 'foot_l_076', 'foot_l_076': 'ball_l_077',
    'upperleg_r_081': 'lowerleg_r_082', 'lowerleg_r_082': 'foot_r_083', 'foot_r_083': 'ball_r_084',
}


def upd():
    bpy.context.view_layer.update()


def rest(arm):
    """Reset every pose bone (rotation in all modes, location AND scale)."""
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.rotation_axis_angle = (0, 0, 1, 0)
        pb.scale = (1, 1, 1)
    upd()


def wmat(arm, name):
    return arm.matrix_world @ arm.pose.bones[name].matrix


def head(arm, name):
    return wmat(arm, name).translation.copy()


def tail(arm, name):
    pb = arm.pose.bones[name]
    return arm.matrix_world @ (pb.matrix @ Vector((0, pb.bone.length, 0)))


def cjoint(arm, name):
    c = CHILD[name]
    if isinstance(c, tuple):
        return sum((head(arm, k) for k in c), Vector()) / len(c)
    return head(arm, c)


def axis(arm, name):
    """Joint-chain axis of a bone: its head -> its child joint (not the bone's own Y axis)."""
    return (cjoint(arm, name) - head(arm, name)).normalized()


yaxis = axis


def set_world_rot(arm, name, q):
    M = wmat(arm, name)
    loc, _, sca = M.decompose()
    Mn = Matrix.LocRotScale(loc, q, sca)
    arm.pose.bones[name].matrix = arm.matrix_world.inverted() @ Mn
    upd()


def point(arm, name, direction, twist=0.0):
    """Turn bone so its Y axis points along world `direction` (minimal rotation), then twist (rad) about it."""
    d = Vector(direction).normalized()
    M = wmat(arm, name)
    q0 = M.to_quaternion()
    y = axis(arm, name)
    q = y.rotation_difference(d) @ q0
    if twist:
        q = Quaternion(d, twist) @ q
    set_world_rot(arm, name, q)


def turn(arm, name, axis, angle):
    """Rotate bone about a world axis by angle (rad)."""
    M = wmat(arm, name)
    q = Quaternion(Vector(axis).normalized(), angle) @ M.to_quaternion()
    set_world_rot(arm, name, q)


def blen(arm, name):
    return (cjoint(arm, name) - head(arm, name)).length


def reach(arm, upper, lower, target, pole, end=None):
    """Two-bone analytic IK: lower bone's tail (or `end` bone's head) to `target`, elbow toward `pole`."""
    S = head(arm, upper)
    a = blen(arm, upper)
    b = blen(arm, lower)
    T = Vector(target)
    d = T - S
    L = max(min(d.length, a + b - 1e-4), abs(a - b) + 1e-4)
    dn = d.normalized()
    # elbow distance along d and its offset
    x = (a * a - b * b + L * L) / (2 * L)
    h = math.sqrt(max(a * a - x * x, 0.0))
    p = Vector(pole) - S
    pn = (p - dn * p.dot(dn))
    if pn.length < 1e-6:
        pn = dn.orthogonal()
    pn.normalize()
    E = S + dn * x + pn * h
    point(arm, upper, E - S)
    tgt_end = S + dn * L
    point(arm, lower, tgt_end - head(arm, lower))
    return E


def bend_fingers(arm, side, curl=0.9, thumb=0.5):
    """Curl finger bones about their local X (closed grip)."""
    for f in ('index', 'middle', 'ring', 'pinky'):
        for k, n in enumerate((1, 2, 3)):
            for pb in arm.pose.bones:
                if pb.name.startswith('%s_0%d_%s_' % (f, n, side)):
                    pb.rotation_mode = 'XYZ'
                    pb.rotation_euler = (curl * (0.8 if k == 0 else 1.0), 0, 0)
    for pb in arm.pose.bones:
        if pb.name.startswith('thumb_0') and ('_%s_' % side) in pb.name:
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (thumb * 0.5, 0, 0)
    upd()


def keyframe_pose(arm, frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert('rotation_quaternion', frame=frame)
        pb.keyframe_insert('location', frame=frame)
