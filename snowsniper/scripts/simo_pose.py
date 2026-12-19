"""Simo's prone aiming pose, parametric (used per frame by the shot handler).
pose(arm, root, rifle, **prm)
  arch      : spine arch scale (1 = aiming)
  head_low  : extra head drop in metres (S14 'head lower'), body follows by lowering the arch
  head_yaw, head_pitch, head_roll : extra head turn (rad)
  r_hand, l_hand : None = on the rifle anchors, or a world Vector to reach to (e.g. snow scoop, mouth)
  l_dir, l_curl : left hand direction (world, before facing) and finger curl, for scoop/mouth gestures
  eye_lock  : True = shift the body so the right eye sits on RIFLE_*_EYE
"""
import bpy, math, sys
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import pose_lib as P

DEG = math.pi / 180.0
BASE_ROOT = Matrix.Translation((0, -1.60, -0.05)) @ (Matrix.Rotation(-90 * DEG, 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z'))


def yz(angle_deg, yaw_deg=0.0):
    a = angle_deg * DEG
    v = Vector((0.0, math.cos(a), math.sin(a)))
    return Quaternion((0, 0, 1), yaw_deg * DEG) @ v


def pose(arm, root, rifle, arch=1.0, head_low=0.0, head_yaw=0.0, head_pitch=0.0, head_roll=0.0,
         r_hand=None, l_hand=None, l_dir=None, l_curl=0.7, eye_lock=True, chest_yaw=-6.0, legs=1.0, breathe=0.0, facing=0.0, base_loc=None):
    """facing = yaw (rad) of the body's forward from +Y; base_loc = world offset of the layout origin."""
    Rz = Matrix.Rotation(facing, 4, 'Z')
    R3 = Rz.to_3x3()
    root.matrix_world = Matrix.Translation(Vector(base_loc) if base_loc is not None else Vector()) @ Rz @ BASE_ROOT
    P.rest(arm)
    a = arch
    _point = P.point

    class _PW:
        pass
    PW = _PW()
    PW.point = lambda arm_, n, d, twist=0.0: _point(arm_, n, R3 @ Vector(d), twist)
    PW.turn = P.turn
    PW.yaxis = P.yaxis
    PW.reach = P.reach
    PW.upd = P.upd
    PW.head = P.head
    PW.bend_fingers = P.bend_fingers
    P_ = P
    globals()['P'] = PW
    # spine arch (angles up from +Y), slight yaw toward the shooter's right shoulder
    P.point(arm, 'hip_02', yz(2 * a, 0))
    P.point(arm, 'spine_01_03', yz(7 * a + breathe, chest_yaw * 0.3))
    P.point(arm, 'spine_02_04', yz(14 * a + breathe, chest_yaw * 0.6))
    P.point(arm, 'spine_03_05', yz(20 * a + breathe, chest_yaw))
    P.point(arm, "neck_06", yz(40 * a - head_low * 120, chest_yaw * 0.5 + head_yaw * 0.4 / DEG))
    # head: skull axis ~ 72 deg up; face looks ~15 deg below forward; roll onto the stock (cheek weld)
    hd = yz(32 + head_pitch / DEG - head_low * 60, head_yaw / DEG)
    P.point(arm, 'head_07', hd, twist=0.0)
    P.turn(arm, 'head_07', P.yaxis(arm, 'head_07'), (-14 * DEG) + head_roll)
    if eye_lock and rifle is not None:
        eye_t = bpy.data.objects[rifle.name + '_EYE'].matrix_world.translation.copy()
        eye_t.z -= head_low
        e = P.head(arm, 'eye_r_013')
        d = eye_t - e
        root.matrix_world = Matrix.Translation(d) @ root.matrix_world
        P.upd()
    # arms
    sx = 1.0
    if rifle is not None:
        RG = bpy.data.objects[rifle.name + '_R_GRIP'].matrix_world.translation
        LH = bpy.data.objects[rifle.name + '_L_HAND'].matrix_world.translation
    rt = Vector(r_hand) if r_hand is not None else RG + Vector((0.0, 0.0, -0.035))
    lt = Vector(l_hand) if l_hand is not None else LH + Vector((0.0, 0.0, -0.05))
    sh_r = P.head(arm, 'upperarm_r_049')
    sh_l = P.head(arm, 'upperarm_l_024')
    P.reach(arm, 'upperarm_r_049', 'lowerarm_r_050', rt, sh_r + R3 @ Vector((0.45, -0.1, -0.5)), end='hand_r_051')
    P.reach(arm, 'upperarm_l_024', 'lowerarm_l_025', lt, sh_l + R3 @ Vector((-0.35, 0.2, -0.6)), end='hand_l_026')
    # hands: fingers toward the grip / under the fore-end
    P.point(arm, 'hand_r_051', Vector((-0.35, 0.35, -0.85)))
    P.point(arm, 'hand_l_026', Vector(l_dir) if l_dir is not None else Vector((0.25, 0.85, -0.1)))
    P.bend_fingers(arm, 'r', curl=1.0, thumb=0.6)
    P.bend_fingers(arm, 'l', curl=l_curl, thumb=0.4)
    # legs: left straight back, right knee drawn out (classic prone)
    L = legs
    P.point(arm, 'upperleg_l_074', Vector((-0.16 * L, -1.0, -0.06)))
    P.point(arm, 'lowerleg_l_075', Vector((-0.12 * L, -1.0, -0.02)))
    P.point(arm, 'foot_l_076', Vector((-0.2, -0.8, -0.55)))     # toes dug in, not stabbed into the snow
    P.point(arm, 'upperleg_r_081', Vector((0.42 * L, -0.9, -0.05)))
    P.point(arm, 'lowerleg_r_082', Vector((0.05 * L, -1.0, 0.02)))
    P.point(arm, 'foot_r_083', Vector((0.25, -0.8, -0.55)))
    globals()['P'] = P_
    return root
