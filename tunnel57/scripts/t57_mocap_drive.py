"""Drive every toon character with retargeted Mixamo actions (TOON_*) via NLA, placed along the mannequin paths."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math
from mathutils import Vector, Matrix, Euler
O = bpy.data.objects
GIRL_RIGS = {"TOONFamily1.Rig", "TOONFamily2.Rig", "TOONEscapee1.Rig", "TOONEscapee3.Rig", "TOONEscapee5.Rig", "TOONEscapee7.Rig"}
A = lambda n, rig=None: bpy.data.actions[("GIRL_" if rig is not None and rig.name in GIRL_RIGS else "TOON_") + n]
END = F(53.8) + 2


def root_fc(root):
    d = {}
    for fc in fcurves(root):
        d[(fc.data_path, fc.array_index)] = fc
    def ev(path, i, f):
        fc = d.get((path, i))
        return fc.evaluate(f) if fc else getattr(root, path)[i]
    return ev


def place(tag, climb_ranges=()):
    root = O[tag]; rig = O[f"TOON{tag}.Rig"]
    ev = root_fc(root)
    for pb in rig.pose.bones:
        for c in list(pb.constraints): pb.constraints.remove(c)
        pb.rotation_mode = 'QUATERNION'; pb.matrix_basis = Matrix.Identity(4)
    rig.parent = None; rig.animation_data_clear(); rig.animation_data_create()
    s = root.scale[0]; rig.scale = (s, s, s)
    rig.rotation_mode = 'XYZ'
    frames = list(range(1, END, 2))
    data = {k: [] for k in ("lx", "ly", "lz", "rz")}
    prev = None
    for f in frames:
        loc = Vector([ev("location", i, f) for i in range(3)])
        R = Euler([ev("rotation_euler", i, f) for i in range(3)]).to_matrix()
        up = R @ Vector((0, 0, 1))
        prone = abs(up.z) < 0.5
        fwd = (R @ Vector((0, 0, 1))) if prone else (R @ Vector((1, 0, 0)))
        climbing = any(a <= f <= b for a, b in climb_ranges)
        if climbing:
            fwd = Vector((0, 1, 0))
        th = math.atan2(fwd.x, -fwd.y)
        if prev is not None:
            while th - prev > math.pi: th -= 2 * math.pi
            while th - prev < -math.pi: th += 2 * math.pi
        prev = th
        gz = loc.z - (0.22 if prone else 0.98) * s
        y = loc.y - (0.32 if climbing else 0.0)
        data["lx"].append(loc.x); data["ly"].append(y); data["lz"].append(gz); data["rz"].append(th)
    rig.location = (0, 0, 0); rig.keyframe_insert("location", frame=1); rig.keyframe_insert("rotation_euler", frame=1)
    for fc in fcurves(rig):
        key = {("location", 0): "lx", ("location", 1): "ly", ("location", 2): "lz", ("rotation_euler", 2): "rz"}.get((fc.data_path, fc.array_index))
        fc.keyframe_points.clear()
        vals = data[key] if key else [0.0] * len(frames)
        fc.keyframe_points.add(len(frames))
        co = []
        for f, v in zip(frames, vals): co += [f, v]
        fc.keyframe_points.foreach_set("co", co)
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.update()
    return rig


def schedule(rig, segs, blend=9):
    """segs: list of (clip, f0, f1, reverse) in time order; gaps get Breathing Idle."""
    ad = rig.animation_data
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    filled = []
    t = 1
    for clip, a, b, rev in sorted(segs, key=lambda s: s[1]):
        a, b = int(a), int(b)
        if a > t + 2: filled.append(("Breathing Idle", t, a, False))
        filled.append((clip, max(a, t), b, rev)); t = max(t, b)
    if t < END: filled.append(("Breathing Idle", t, END, False))
    for i, (clip, a, b, rev) in enumerate(filled):
        if b - a < 2: continue
        act = A(clip, rig); L = act.frame_range[1] - act.frame_range[0] + 1
        tr = ad.nla_tracks.new()
        a0 = a - (blend if i else 0); b0 = b + blend
        st = tr.strips.new(f"{clip}_{a}", int(a0), act)
        try: st.action_slot = act.slots[0]
        except Exception: pass
        st.repeat = max(0.1, (b0 - a0) / L)
        st.use_reverse = rev
        st.blend_in = blend if i else 0; st.blend_out = blend
        st.extrapolation = 'NOTHING'; st.blend_type = 'REPLACE'; st.use_auto_blend = False
    return len(filled)


def climb(a, b): return (a, b)

CUT = {}
# ---------------- digger
fA, fB, fC = C("west"), C("breakin", -0.3), C("straight", -0.15)
dig_climb = [(C("deeper", -0.2), C("nine", 0.45)), (C("until", 0.1), C("east", 0.05))]
r = place("Digger", dig_climb)
schedule(r, [("Running", fA, fB, False), ("Walking", fB, fB + 9, False), ("Digging", fC, C("caves", -0.3), False),
             ("Terrified", C("caves", -0.25), C("caves", 0.5), False), ("Working On Device", C("caves", 0.5), C("deeper", -0.3), False),
             ("Climbing Ladder", C("deeper", -0.2), C("nine", 0.45), True), ("Digging", C("nine", 0.45), C("crawl", -0.5), False),
             ("Crawling", C("crawl", -0.4), C("until", 0.1), False), ("Climbing Ladder", C("until", 0.1), C("east", 0.1), False),
             ("Terrified", C("east", 0.1), C("outhouse1", 0.4), False)])
# ---------------- guards & soldiers
r = place("Guard1")
schedule(r, [("Walking", C("guards", -1.0), C("crawl"), False), ("Walking", C("death", -0.5), C("east", -0.5), False),
             ("Terrified", C("second", -0.6), C("second", -0.3), False), ("Running", C("second", -0.3), C("too", -0.1), False),
             ("Terrified", C("too", -0.1), END, False)])
r = place("Guard2")
schedule(r, [("Terrified", C("second", -0.3), END, False)])
for i in range(3):
    r = place(f"Soldier{i}")
    schedule(r, [("Running", C("second", -0.35), C("too", -0.1), False), ("Terrified", C("too", -0.1), END, False)])
# ---------------- escapees
for i in range(9):
    _fx = next(fc_ for fc_ in fcurves(O[f"Escapee{i}"]) if fc_.data_path == "location" and fc_.array_index == 0)
    _k = sorted(int(round(k.co[0])) for k in _fx.keyframe_points)     # 1, fs-30, fs-29, fs, fd, fc, fc+3, fe, ...
    fs, fd, fc, fe = _k[3], _k[4], _k[5], _k[7]
    r = place(f"Escapee{i}", [(fd, fc + 2), (fe + 4, fe + 30)])
    schedule(r, [("Running", fs - 29, fd, False), ("Climbing Ladder", fd, fc + 3, True), ("Crawling", fc + 3, fe + 4, False),
                 ("Climbing Ladder", fe + 4, fe + 30, False), ("Walking", fe + 30, fe + 40, False)])
# ---------------- family + pedestrians
for i in range(3):
    r = place(f"Family{i}")
    schedule(r, [("Waving", C("thats", -1.0), END, False)] if i == 2 else [])
for i in range(4):
    if f"Ped{i}" in O:
        r = place(f"Ped{i}")
        schedule(r, [("Walking", 1, C("breakin", 0.5), False)])
# ---------------- props follow the toon digger's hand
sp = O["rusted_spade_01"]; dg = O["TOONDigger.Rig"]
hand = next(b.name for b in dg.data.bones if b.name.startswith("CC_Base_R_Hand") and "scaleComp" not in b.name)
mw = sp.matrix_world.copy()
sp.parent = dg; sp.parent_type = 'BONE'; sp.parent_bone = hand
sp.matrix_parent_inverse = Matrix.Identity(4)
sp.location = (0, -0.05, 0.0); sp.rotation_euler = (math.radians(90), 0, 0); sp.scale = (1.15 / dg.scale[0],) * 3
bpy.ops.wm.save_mainfile()
print("mocap drive ok")
