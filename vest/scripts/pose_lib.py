"""Pose Eric (Renderpeople glTF rig) by aiming limb segments in WORLD directions.
The glTF bone axes don't follow the limbs, so aim(bone, child, dir) rotates `bone` so that the
segment bone.head -> child.head points along `dir` (world), keeping the smallest rotation.
exec in Blender; then pose(P) with P = {bone: (child, (x,y,z))}, key(frame, bones)."""
import bpy, mathutils

V = mathutils.Vector
RIG = "ERIC_RIG"
# limb chain: bone -> the child whose head defines the segment direction
CHILD = {
    "upperarm_r_049": "lowerarm_r_050", "lowerarm_r_050": "hand_r_051", "hand_r_051": "middle_01_r_060",
    "upperarm_l_024": "lowerarm_l_025", "lowerarm_l_025": "hand_l_026", "hand_l_026": "middle_01_l_035",
    "index_01_r_056": "index_02_r_057", "index_02_r_057": "index_03_r_058", "index_03_r_058": "index_end_r_059",
    "middle_01_r_060": "middle_02_r_061", "middle_02_r_061": "middle_03_r_062", "middle_03_r_062": "middle_end_r_063",
    "ring_01_r_064": "ring_02_r_065", "ring_02_r_065": "ring_03_r_066", "ring_03_r_066": "ring_end_r_067",
    "pinky_01_r_068": None, "thumb_01_r_052": "thumb_02_r_053", "thumb_02_r_053": "thumb_03_r_054",
    "thumb_03_r_054": "thumb_end_r_055",
    "neck_06": "head_07", "head_07": "head_end_08", "spine_03_05": "neck_06",
}


def rig():
    return bpy.data.objects[RIG]


def child_of(name):
    c = CHILD.get(name)
    if c:
        return c
    b = rig().data.bones[name]
    return b.children[0].name if b.children else None


def head_w(name):
    a = rig(); return a.matrix_world @ a.pose.bones[name].head


def tail_w(name):
    a = rig(); return a.matrix_world @ a.pose.bones[name].tail


def _arm_dir(d):
    return (rig().matrix_world.inverted().to_3x3() @ V(d)).normalized()


def _rotate_pb(pb, q):
    """rotate pose bone by armature-space quaternion q about its own head, keep scale."""
    M = pb.matrix.copy(); loc, rot, sca = M.decompose()
    R = (q @ rot).to_matrix().to_4x4(); R.translation = loc
    pb.matrix = R @ mathutils.Matrix.Diagonal(sca.to_4d())
    bpy.context.view_layer.update()


def aim(name, d, child=None):
    a = rig(); pb = a.pose.bones[name]; c = child or child_of(name)
    bpy.context.view_layer.update()
    end = a.pose.bones[c].head if (c and "_end" not in c) else pb.tail   # glTF *_end leaves sit at the origin
    v = (end - pb.head).normalized()
    _rotate_pb(pb, v.rotation_difference(_arm_dir(d)))


def twist(name, deg, axis_world=None):
    """extra rotation about the segment axis, degrees"""
    import math
    a = rig(); pb = a.pose.bones[name]; c = child_of(name)
    bpy.context.view_layer.update()
    end = a.pose.bones[c].head if (c and "_end" not in c) else pb.tail
    ax = (end - pb.head).normalized() if axis_world is None else _arm_dir(axis_world)
    _rotate_pb(pb, mathutils.Quaternion(ax, math.radians(deg)))


def rest(names=None):
    for pb in rig().pose.bones:
        if names is None or pb.name in names:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.rotation_axis_angle = (0, 0, 1, 0)
            pb.location = (0, 0, 0); pb.scale = (1, 1, 1)   # full reset: finger curls used to pile up (Euler bones, scale drift)
    bpy.context.view_layer.update()


def pose(P):
    """P: ordered list of (bone, dir) or (bone, dir, twist_deg); parents first."""
    for item in P:
        aim(item[0], item[1])
        if len(item) > 2 and item[2]:
            twist(item[0], item[2])


def key(frame, names=None):
    a = rig()
    for pb in a.pose.bones:
        if names is None or pb.name in names:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)


# ---- poses (character faces -Y; his right = -X) ----
CURL = (0.0, 0.55, -0.35)     # finger segment curled toward the palm (refined by look)

def P_fingertip():
    """S01: right hand raised in front of the chest, index finger pointing up."""
    return [
        ("upperarm_r_049", (-0.30, -0.30, -0.90)),
        ("lowerarm_r_050", (0.18, -0.55, 0.82)),
        ("hand_r_051", (0.05, -0.20, 1.0)),
        ("index_01_r_056", (0.0, -0.08, 1.0)), ("index_02_r_057", (0.0, -0.05, 1.0)), ("index_03_r_058", (0.0, -0.03, 1.0)),
        ("middle_01_r_060", (0.0, -0.45, 0.6)), ("middle_02_r_061", (0.0, 0.3, -0.4)), ("middle_03_r_062", (0.0, 0.5, -0.8)),
        ("ring_01_r_064", (0.02, -0.45, 0.6)), ("ring_02_r_065", (0.02, 0.3, -0.4)), ("ring_03_r_066", (0.02, 0.5, -0.8)),
        ("thumb_01_r_052", (0.35, -0.45, 0.3)), ("thumb_02_r_053", (0.55, -0.35, 0.2)),
        ("upperarm_l_024", (0.13, 0.02, -1.0)),
        ("lowerarm_l_025", (0.04, -0.18, -1.0)),
    ]
