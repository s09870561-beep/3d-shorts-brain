# LUCAS character library. exec'd into module "lc" (s_load.py). Armature-space posing for the Mixamo-rigged marine.
# Our rig (MAR_RIG, glTF): armature space Z up, +X = character's left, faces -Y, units ~cm (object scale .0043).
# A pose is {bone: Quaternion} = rotation RELATIVE TO THE PARENT, expressed in rest armature axes
# (so in T-pose terms: LeftArm about Y by -70 deg lowers the left arm). Mixamo clips are sampled from their fcurves
# (no scene evaluation) and converted into the same form. Root motion comes from the character's ROOT empty.
import bpy, math, re
from mathutils import Matrix as M, Vector as V, Quaternion as Q, Euler as E
D = bpy.data
C = M.Rotation(math.radians(90), 4, "X")          # source (FBX Y-up) armature space -> ours
CI = C.inverted()
SOLE = .958                                         # MARINE_SRC z offset that puts the soles on z = 0

def order(arm):
    out = []
    def rec(b):
        out.append(b)
        for c in b.children: rec(c)
    for b in arm.data.bones:
        if b.parent is None: rec(b)
    return out

# ------------------------------------------------------------------ copies of the marine
def make_marine(name, src_root="MARINE_SRC", src_rig="MAR_RIG"):
    """Duplicate the marine (own armature + objects sharing mesh data). Returns ROOT empty."""
    if D.objects.get(name + "_ROOT"): return D.objects[name + "_ROOT"]
    col = D.collections.get(name) or D.collections.new(name)
    if col.name not in D.collections["03_Characters"].children: D.collections["03_Characters"].children.link(col)
    sr = D.objects[src_root]
    root = D.objects.new(name + "_ROOT", None); root.empty_display_size = .3; col.objects.link(root)
    mp = {}
    for o in [sr] + list(sr.children_recursive):
        n = o.copy()
        if o.type == "ARMATURE": n.data = o.data.copy()
        n.name = name + "_" + o.name.replace("MAR_", "").replace("MARINE_SRC", "OFS")
        col.objects.link(n); mp[o] = n
    for o, n in mp.items():
        n.parent = mp.get(o.parent, root) if o.parent else root
        if o is sr: n.location = (0, 0, SOLE); n.parent = root
        for md in n.modifiers:
            if md.type == "ARMATURE": md.object = mp[D.objects[src_rig]]
    rig = mp[D.objects[src_rig]]; rig.name = name + "_RIG"
    root["rig"] = rig.name
    return root

def rig_of(root): return D.objects[root["rig"]]

# ------------------------------------------------------------------ posing
_cache = {}
def rest_info(arm):
    k = arm.data.name
    if k not in _cache:
        bones = order(arm)
        _cache[k] = [(b.name, b.parent.name if b.parent else None, b.matrix_local.copy(), b.head_local.copy()) for b in bones]
    return _cache[k]

def apply_pose(arm, pose, hips=V((0, 0, 0)), hips_rot=None):
    """pose: {bone: Quaternion (parent-relative, rest axes)}. hips: armature-space offset of the hips head (cm).
    hips_rot: extra Quaternion on the root bone chain (applied to Hips)."""
    info = rest_info(arm); P = {}; Qc = {}; Dm = {}
    for name, par, R, h in info:
        q = pose.get(name, Q())
        if name == "Hips" and hips_rot is not None: q = hips_rot @ q
        qc = (Qc[par] @ q) if par else q
        hp = (Dm[par] @ h) if par else h.copy()
        if name == "Hips": hp = hp + hips
        Dm[name] = M.Translation(hp) @ qc.to_matrix().to_4x4() @ M.Translation(-h)
        Qc[name] = qc; P[name] = Dm[name] @ R
    rl = {n: R for n, _, R, _ in info}; pars = {n: p for n, p, _, _ in info}
    for name, par, R, h in info:
        pb = arm.pose.bones[name]
        if par: pb.matrix_basis = (rl[par].inverted() @ R).inverted() @ (P[par].inverted() @ P[name])
        else: pb.matrix_basis = R.inverted() @ P[name]
    return P

_rel = {}
def bone_world(root, bone, P):
    """World matrix of a posed bone, without a depsgraph update (root transform just set by set_char)."""
    rig = rig_of(root)
    rm_ = rel(root)
    rm = M.Translation(root.location) @ root.rotation_euler.to_matrix().to_4x4()
    return rm @ _rel[root.name] @ P[bone]

def rot(axis, deg):
    a = {"X": V((1, 0, 0)), "Y": V((0, 1, 0)), "Z": V((0, 0, 1))}[axis] if isinstance(axis, str) else V(axis)
    return Q(a, math.radians(deg))
def P(**kw):
    """P(LeftArm=[("Y",-70)], Spine=[("X",20)]) -> pose dict. Multiple rotations apply left to right (each after the previous)."""
    out = {}
    for b, rs in kw.items():
        q = Q()
        for ax, d in rs: q = rot(ax, d) @ q
        out[b] = q
    return out
def mix(a, b, t):
    keys = set(a) | set(b); return {k: a.get(k, Q()).slerp(b.get(k, Q()), t) for k in keys}
def add(a, b):          # apply b after a (b in parent-relative rest axes)
    keys = set(a) | set(b); return {k: b.get(k, Q()) @ a.get(k, Q()) for k in keys}

# ------------------------------------------------------------------ Mixamo sampling
_mx = {}
def mixamo(clip, frame, loop=True):
    """Pose dict (+ hips offset in our armature cm) of a Mixamo clip at frame (float, clip frames)."""
    arm = D.objects["MX_" + clip]
    if clip not in _mx:
        act = arm.animation_data.action
        fcs = {}
        try: curves = list(act.fcurves)
        except AttributeError: curves = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in curves:
            m_ = re.match(r'pose\.bones\["(.+)"\]\.(\w+)', fc.data_path)
            if m_: fcs[(m_.group(1).replace("mixamorig:", ""), m_.group(2), fc.array_index)] = fc
        info = [(b.name.replace("mixamorig:", ""), b.parent.name.replace("mixamorig:", "") if b.parent else None, b.matrix_local.copy()) for b in order(arm)]
        _mx[clip] = (fcs, info, act.frame_range[:])
    fcs, info, (f0, f1) = _mx[clip]
    if loop: frame = f0 + (frame - f0) % (f1 - f0)
    else: frame = min(max(frame, f0), f1)
    Ps = {}; rl = {}
    for n, par, R in info:
        rl[n] = R
        loc = V([fcs[(n, "location", i)].evaluate(frame) if (n, "location", i) in fcs else 0 for i in range(3)])
        if (n, "rotation_quaternion", 0) in fcs: q = Q([fcs[(n, "rotation_quaternion", i)].evaluate(frame) for i in range(4)])
        elif (n, "rotation_euler", 0) in fcs: q = E([fcs[(n, "rotation_euler", i)].evaluate(frame) for i in range(3)]).to_quaternion()
        else: q = Q()
        q.normalize()
        basis = M.Translation(loc) @ q.to_matrix().to_4x4()
        Ps[n] = (Ps[par] @ (rl[par].inverted() @ R) @ basis) if par else (R @ basis)
    pose = {}; Qc = {}
    for n, par, R in info:
        qc = (C @ (Ps[n] @ R.inverted()) @ CI).to_quaternion()
        Qc[n] = qc; pose[n] = (Qc[par].inverted() @ qc) if par else qc
    hips = C @ (Ps["Hips"].translation - rl["Hips"].translation)
    return pose, hips

def set_char(root, loc, yaw_deg=0, pose=None, hips=V(), visible=True, hips_rot=None, pitch_deg=0, roll_deg=0):
    root.location = loc; root.rotation_mode = "XYZ"
    root.rotation_euler = (math.radians(pitch_deg), math.radians(roll_deg), math.radians(yaw_deg))
    rig = rig_of(root)
    Pm = apply_pose(rig, pose or {}, hips, hips_rot)
    for o in [root] + list(root.children_recursive):
        o.hide_render = not visible; o.hide_viewport = not visible
    return Pm

# ------------------------------------------------------------------ forward kinematics + tiny arm IK (cached key poses)
def fk(arm, pose, hips=V((0, 0, 0)), hips_rot=None):
    info = rest_info(arm); P = {}; Qc = {}; Dm = {}
    for name, par, R, h in info:
        q = pose.get(name, Q())
        if name == "Hips" and hips_rot is not None: q = hips_rot @ q
        qc = (Qc[par] @ q) if par else q
        hp = (Dm[par] @ h) if par else h.copy()
        if name == "Hips": hp = hp + hips
        Dm[name] = M.Translation(hp) @ qc.to_matrix().to_4x4() @ M.Translation(-h)
        Qc[name] = qc; P[name] = Dm[name] @ R
    return P

def root_mat(loc, yaw, pitch=0, roll=0):
    return M.Translation(V(loc)) @ E((math.radians(pitch), math.radians(roll), math.radians(yaw))).to_matrix().to_4x4()

def world_of(o):
    "world matrix from the parent chain (no depsgraph): background renders can hold stale matrix_world at load"
    m = o.matrix_basis.copy() if o.parent is None else world_of(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
    return m
def rel(root):
    if root.name not in _rel:
        _rel[root.name] = world_of(root).inverted() @ world_of(rig_of(root))
    return _rel[root.name]

def hand_world(root, P, side="Right", loc=(0, 0, 0), yaw=0, pitch=0, roll=0, frac=.55):
    rig = rig_of(root); b = rig.data.bones[side + "Hand"]
    return root_mat(loc, yaw, pitch, roll) @ rel(root) @ P[side + "Hand"] @ V((0, b.length * frac, 0))

_ik = {}
def reach(root, base, side, target, loc, yaw, pitch=0, roll=0, hips=V(), key=None, iters=90):
    """Arm angles (Arm X/Y/Z + ForeArm bend) so the hand palm reaches target (world). Cached by key."""
    if key is not None and key in _ik: return _ik[key]
    rig = rig_of(root); s = 1 if side == "Right" else -1
    x = [0., 0., 0., 40.]
    def build(x):
        p = dict(base)
        p[side + "Arm"] = rot("X", x[0]) @ rot("Y", x[1]) @ rot("Z", x[2]) @ base.get(side + "Arm", Q())
        p[side + "ForeArm"] = rot("Z", s * max(0, min(150, x[3])))
        return p
    def err(x):
        P = fk(rig, build(x), hips)
        h = hand_world(root, P, side, loc, yaw, pitch, roll)
        return (h - V(target)).length + .0004 * sum(abs(a) for a in x[:3])
    e = err(x); step = 30.
    for _ in range(iters):
        imp = False
        for i in range(4):
            for d in (step, -step):
                y = list(x); y[i] += d; ey = err(y)
                if ey < e: x, e, imp = y, ey, True
        if not imp:
            step *= .5
            if step < .2: break
    out = build(x)
    if key is not None: _ik[key] = out
    return out
