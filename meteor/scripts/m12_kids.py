# Meteor reel - kid factory. make_kid() copies the KID_SRC hierarchy (meshes shared, own armature
# object + action), places/scales it, and optional window pose: IK hands on the glass, head tracks the sky.
import bpy, math, random
from mathutils import Vector, Matrix

D = bpy.data
SRC = D.objects['KID_SRC']
SRC_RIG = D.objects['KID_SRC_Rig']
KC = D.collections.get('KIDS') or D.collections.new('KIDS')
if KC.name not in D.collections['05_Characters'].children:
    D.collections['05_Characters'].children.link(KC)

def bone(rig, key):
    return next(b.name for b in rig.data.bones if b.name.rsplit('_', 1)[0] == 'mixamorig:' + key)

def set_action(rig, act_name, offset=0):
    rig.animation_data_create()
    act = D.actions[act_name]
    rig.animation_data.action = act
    try:
        if len(act.slots): rig.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    # offset via NLA-free trick: shift with a time offset on the action is global, so use a strip instead
    if offset:
        rig.animation_data.action = None
        tr = rig.animation_data.nla_tracks.new(); tr.name = 'base'
        st = tr.strips.new(act_name, int(1 - offset), act)
        st.extrapolation = 'HOLD_FORWARD'; st.repeat = 6.0

def kill_kid(name):
    root = D.objects.get(name)
    if not root: return
    objs = []
    def walk(o):
        objs.append(o)
        for c in o.children: walk(c)
    walk(root)
    for o in objs:
        if o.name.startswith(name + '_IK') or True:
            D.objects.remove(o, do_unlink=True)

def make_kid(name, loc, rot_deg=180.0, height=1.38, action='KID_idle', offset=0, lean=0.0):
    kill_kid(name)
    for o in list(D.objects):
        if o.name.startswith(name + '_T'):
            D.objects.remove(o, do_unlink=True)
    mp = {}
    def copy(o, parent):
        n = o.copy()
        n.name = f'{name}_{o.name}' if o != SRC else name
        mp[o] = n
        KC.objects.link(n)
        n.parent = parent
        n.hide_render = False; n.hide_viewport = False
        for c in o.children: copy(c, n)
    copy(SRC, None)
    for o, n in mp.items():
        if n.type == 'MESH':
            for md in n.modifiers:
                if md.type == 'ARMATURE' and md.object in mp: md.object = mp[md.object]
    root = mp[SRC]; rig = mp[SRC_RIG]
    s = SRC.scale.x * height / 1.38
    root.scale = (s, s, s)
    root.location = loc
    # glTF roots are QUATERNION and carry the Y-up -> Z-up turn: compose world yaw/lean on top of it
    q0 = SRC.rotation_quaternion.copy() if SRC.rotation_mode == 'QUATERNION' else SRC.rotation_euler.to_quaternion()
    R = (Matrix.Rotation(math.radians(rot_deg), 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'X')).to_quaternion()
    root.rotation_mode = 'QUATERNION'
    root.rotation_quaternion = R @ q0
    rig.animation_data_clear()
    set_action(rig, action, offset)
    return root, rig

def window_pose(name, rig, hand_l, hand_r, look_at, head_inf=0.65):
    """IK both hands to world points (on the glass), head damped-tracks a sky point."""
    for side, tgt in (('Left', hand_l), ('Right', hand_r)):
        e = D.objects.new(f'{name}_T{side}', None); KC.objects.link(e)
        e.location = tgt; e.empty_display_size = 0.05
        p = D.objects.new(f'{name}_P{side}', None); KC.objects.link(p)
        bpy.context.view_layer.update()
        sh = rig.matrix_world @ rig.pose.bones[bone(rig, side + 'Arm')].head
        nk = rig.matrix_world @ rig.pose.bones[bone(rig, 'Neck')].head
        out = Vector((sh.x - nk.x, sh.y - nk.y, 0)).normalized()
        p.location = sh + out * 0.45 + Vector((0, 0, -0.45))
        pb = rig.pose.bones[bone(rig, side + 'ForeArm')]
        for c in list(pb.constraints): pb.constraints.remove(c)
        ik = pb.constraints.new('IK'); ik.target = e; ik.chain_count = 2
        ik.pole_target = p; ik.pole_angle = math.radians(-90)
        hb = rig.pose.bones[bone(rig, side + 'Hand')]
        for c in list(hb.constraints): hb.constraints.remove(c)
    lt = D.objects.new(f'{name}_TLook', None); KC.objects.link(lt); lt.location = look_at
    hb = rig.pose.bones[bone(rig, 'Head')]
    for c in list(hb.constraints): hb.constraints.remove(c)
    dt = hb.constraints.new('DAMPED_TRACK'); dt.target = lt; dt.track_axis = 'TRACK_Z'; dt.influence = head_inf
    nb = rig.pose.bones[bone(rig, 'Neck')]
    for c in list(nb.constraints): nb.constraints.remove(c)
    dn = nb.constraints.new('DAMPED_TRACK'); dn.target = lt; dn.track_axis = 'TRACK_Z'; dn.influence = head_inf * 0.4

SRC.hide_viewport = True
for o in SRC.children_recursive: o.hide_render = True; o.hide_viewport = True
print('kid factory ready')

def flat_hands(rig, sides=('Left', 'Right'), curl=0.12):
    """override the idle fists: fingers go to their rest (open) pose with a slight natural curl"""
    for side in sides:
        for f in ('Index', 'Middle', 'Ring', 'Pinky'):
            for j in (1, 2, 3):
                try: pb = rig.pose.bones[bone(rig, f'{side}Hand{f}{j}')]
                except StopIteration: continue
                for c in list(pb.constraints):
                    if c.name == 'FLAT': pb.constraints.remove(c)
                lr = pb.constraints.new('LIMIT_ROTATION'); lr.name = 'FLAT'; lr.owner_space = 'LOCAL'
                lr.use_limit_x = lr.use_limit_y = lr.use_limit_z = True
                lr.min_x = lr.max_x = curl * (0.6 + 0.4 * j)
                lr.min_y = lr.max_y = lr.min_z = lr.max_z = 0.0


def duck_pose(name, root, rig, yaw_deg, desk_xy, crown=0.50, drop=0.12, head_elev=12.0):
    """Duck and cover UNDER a desk (box underside 0.61 m): hips drop with the feet planted, spine folds flat,
    head tucked, hands laced over the back of the skull. The root is moved so the skull ends up at desk_xy.
    Uses joint HEADS only: glTF bone tails are not real positions."""
    up = bpy.context.view_layer.update
    for o in [o for o in D.objects if o.name.startswith(name + '_T') or o.name.startswith(name + '_P')]:
        D.objects.remove(o, do_unlink=True)
    pb = lambda k: rig.pose.bones[bone(rig, k)]
    J = lambda k: rig.matrix_world @ pb(k).head
    def empty(tag, loc):
        e = D.objects.new(f'{name}_{tag}', None); KC.objects.link(e); e.location = loc; e.empty_display_size = 0.04
        return e
    for k in ('Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftForeArm', 'RightForeArm', 'LeftLeg', 'RightLeg'):
        for c in list(pb(k).constraints): pb(k).constraints.remove(c)
    up()
    fwd = Matrix.Rotation(math.radians(yaw_deg), 3, 'Z') @ Vector((0, -1, 0))
    left = Vector((0, 0, 1)).cross(fwd)
    aim = lambda elev: fwd * math.cos(math.radians(elev)) + Vector((0, 0, math.sin(math.radians(elev))))
    feet = {s: J(s + 'Foot').copy() for s in ('Left', 'Right')}
    knees = {s: J(s + 'Leg').copy() for s in ('Left', 'Right')}
    root.location.z -= drop; up()
    # fold the spine: far targets -> pure directions
    tg = []
    for k, elev in (('Spine', 22), ('Spine1', 10), ('Spine2', 2), ('Neck', 0), ('Head', head_elev)):
        e = empty('T' + k, J(k) + aim(elev) * 50.0); tg.append(e)
        c = pb(k).constraints.new('DAMPED_TRACK'); c.target = e; c.track_axis = 'TRACK_Y'; c.influence = 1.0
        up()
    # slide the whole kid so the skull is centred under the desk
    mid = (J('Head') + J('HeadTop_End')) / 2
    d = Vector((desk_xy[0] - mid.x, desk_xy[1] - mid.y, 0))
    root.location += d
    for e in tg: e.location += d
    up()
    for s in ('Left', 'Right'):
        t = empty('TFoot' + s, feet[s] + d + Vector((0, 0, 0.05)))
        c = pb(s + 'Leg').constraints.new('IK'); c.target = t; c.chain_count = 2
    up()
    hj, ht = J('Head').copy(), J('HeadTop_End').copy()
    ax = (ht - hj).normalized()
    back = (Vector((0, 0, 1)) - ax * ax.z).normalized()         # skull is tipped forward: its back faces up
    for s, sg in (('Left', 1), ('Right', -1)):
        t = empty('T' + s, hj.lerp(ht, 0.30) + back * 0.085 + left * sg * 0.125)
        sh = J(s + 'Arm')
        p = empty('P' + s, sh + left * sg * 0.45 + fwd * 0.25 + Vector((0, 0, -0.10)))
        c = pb(s + 'ForeArm').constraints.new('IK'); c.target = t; c.chain_count = 2
        c.pole_target = p; c.pole_angle = math.radians(-90)
        # hand lies over the skull: fingers (+Y) point across the crown, palm (+Z) presses on it
        hb = pb(s + 'Hand')
        for c in list(hb.constraints): hb.constraints.remove(c)
        a = empty('TFing' + s, hj.lerp(ht, 0.62) + back * 0.150 - left * sg * 0.06)
        n = empty('TPalm' + s, hj.lerp(ht, 0.50) - back * 0.05)
        c = hb.constraints.new('DAMPED_TRACK'); c.target = a; c.track_axis = 'TRACK_Y'
        c = hb.constraints.new('LOCKED_TRACK'); c.target = n; c.track_axis = 'TRACK_Z'; c.lock_axis = 'LOCK_Y'
    up()
    return {k: tuple(round(x, 3) for x in J(k)) for k in ('Hips', 'Head', 'HeadTop_End', 'LeftForeArm', 'LeftHand', 'RightHand', 'LeftHandMiddle3', 'RightHandMiddle3')}
