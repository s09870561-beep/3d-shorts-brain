"""CAST layer (hook f1-157 first). Appends rigged characters + retargeted actions from assets/derinkuyu/characters/derinkuyu_cast.blend,
makes an instance per stand-in capsule, follows the capsule's path, faces the direction of travel, and plays clips via NLA
(auto walk/idle from speed + hand-placed special clips). Capsules are hidden from render."""
import bpy, math
from mathutils import Vector, Matrix

LIB = r"D:\3d shorts\assets\derinkuyu\characters\derinkuyu_cast.blend"
FWD = {"man": -90.0, "woman": -90.0, "modern": -90.0, "raider": 90.0}     # rest-pose facing (deg, world XY)
WALK_MPS = 1.35                                                           # Mixamo walk speed at 1x

# ---------------------------------------------------------------- load masters (objects every rebuild, actions only if missing)
C_CAST = bpy.data.collections.new("CAST"); sc.collection.children.link(C_CAST)
C_MASTER = bpy.data.collections.new("CAST_masters"); sc.collection.children.link(C_MASTER)
with bpy.data.libraries.load(LIB, link=False) as (src, dst):
    dst.objects = list(src.objects)
    dst.actions = [a for a in src.actions if a not in bpy.data.actions]
MASTERS = {}
for o in dst.objects:
    if o is None: continue
    C_MASTER.objects.link(o)
    if "cast_tag" in o.keys() and o.parent is None: MASTERS[o["cast_tag"]] = o
lc = bpy.context.view_layer.layer_collection.children[C_MASTER.name]; lc.exclude = True
print("CAST masters:", {k: v.name for k, v in MASTERS.items()})

def fcurves(act):
    try: return list(act.fcurves)
    except AttributeError: return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]

def instance(tag, name, scale=1.0):
    root = MASTERS[tag]; objs = [root] + list(root.children_recursive); mp = {}
    for o in objs:
        c = o.copy(); C_CAST.objects.link(c); mp[o] = c
        c.animation_data_clear() if c.type != "ARMATURE" else None
    for o, c in mp.items():
        if o.parent in mp: c.parent = mp[o.parent]
        if c.type == "MESH":
            for md in c.modifiers:
                if md.type == "ARMATURE" and md.object in mp: md.object = mp[md.object]
    rig = next(c for o, c in mp.items() if o.type == "ARMATURE")
    rig.animation_data_create(); rig.animation_data.action = None
    for t in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(t)
    ctl = bpy.data.objects.new("CH_" + name, None); C_CAST.objects.link(ctl); ctl.empty_display_size = 0.4
    r = mp[root]; r.parent = ctl
    r.scale = tuple(s * scale for s in root.scale)
    r.location = (0, 0, 0)
    # centre the FEET on the controller: some downloads carry their geometry offset inside the file
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for c in mp.values():
        if c.type == "MESH":
            e = c.evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.data.vertices]
    if pts:
        cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2; cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
        r.location = (-cx, -cy, -min(p.z for p in pts))
    return ctl, rig

def attach(ob, rig, bone, frame, place):
    """Pin `ob` to rig/bone with a Child Of constraint. place(hand_world_matrix) -> desired world matrix at `frame`."""
    sc.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get()
    re_ = rig.evaluated_get(dg); hw = re_.matrix_world @ re_.pose.bones[bone].matrix
    ob.parent = None; ob.matrix_world = place(hw)
    con = ob.constraints.new("CHILD_OF"); con.target = rig; con.subtarget = bone
    con.inverse_matrix = hw.inverted()
    return con

def loc_at(o, f):
    v = [0.0, 0.0, 0.0]
    for fc in fcurves(o.animation_data.action):
        if fc.data_path == "location": v[fc.array_index] = fc.evaluate(f)
    return Vector(v)
def vis_at(o, f):
    for fc in fcurves(o.animation_data.action):
        if fc.data_path == "scale" and fc.array_index == 0: return fc.evaluate(f) > 0.5
    return True

def follow(ctl, cap, tag, f0, f1, yaw_override=None):
    """Controller follows the capsule (location + visibility) and faces the travel direction."""
    head = None; segs = []
    for f in range(f0, f1 + 1):
        p = loc_at(cap, f); ctl.location = p; ctl.keyframe_insert("location", frame=f)
        vis = vis_at(cap, f); ctl.scale = (1, 1, 1) if vis else (0.001,) * 3; ctl.keyframe_insert("scale", frame=f)
        d = loc_at(cap, min(f + 3, f1 + 3)) - loc_at(cap, max(f - 3, f0 - 3)); d.z = 0
        spd = d.length / 6.0
        if yaw_override and f in yaw_override: head = yaw_override[f]
        elif spd > 0.006: head = math.degrees(math.atan2(d.y, d.x))
        if head is not None:
            ctl.rotation_euler = (0, 0, math.radians(head - FWD[tag])); ctl.keyframe_insert("rotation_euler", frame=f)
        segs.append(spd)
    for fc in fcurves(ctl.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
        if fc.data_path == "rotation_euler":                      # unwrap heading jumps
            prev = None
            for k in fc.keyframe_points:
                if prev is not None:
                    while k.co[1] - prev > math.pi: k.co[1] -= 2 * math.pi
                    while k.co[1] - prev < -math.pi: k.co[1] += 2 * math.pi
                prev = k.co[1]
        if fc.data_path == "scale":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
    return segs

def nla(rig, plan):
    """plan: list of (start_frame, end_frame, action_name, action_from, action_to or None, speed)"""
    for i, (s, e, an, a0, a1, spd) in enumerate(plan):
        act = bpy.data.actions[an]; t = rig.animation_data.nla_tracks.new()
        st = t.strips.new(f"{an}_{i}", int(s), act)
        try: st.action_slot = act.slots[0]
        except Exception: pass
        st.action_frame_start = a0; st.action_frame_end = a1 if a1 else act.frame_range[1]
        st.scale = 1.0 / max(0.4, spd)
        length = (st.action_frame_end - st.action_frame_start) * st.scale
        st.repeat = max(0.1, (e - s + 6) / max(1.0, length))     # never runs past its segment
        st.blend_in = st.blend_out = 5 if i > 0 else 0
        st.use_auto_blend = False
        st.extrapolation = "HOLD_FORWARD" if i == len(plan) - 1 else "NOTHING"

def auto_plan(tag, speeds, f0, specials=()):
    """walk where moving, idle where still; specials (s, e, action, a0, a1, speed) override."""
    plan, cur, start = [], None, f0
    for i, v in enumerate(speeds + [0]):
        f = f0 + i; kind = "walk" if v > 0.006 else "idle"
        if kind != cur:
            if cur: plan.append([start, f - 1, cur])
            cur, start = kind, f
    plan.append([start, f0 + len(speeds) - 1, cur])
    out = []
    for s, e, kind in plan:
        if any(not (e < ss or s > se) for ss, se, *_ in specials):
            # trim around specials
            pass
        mean = sum(speeds[s - f0:e - f0 + 1]) / max(1, e - s + 1)
        if kind == "walk": out.append((s, e, f"{tag}|walk", 1, None, min(1.8, max(0.6, mean * 30 / WALK_MPS))))
        else: out.append((s, e, f"{tag}|breathing_idle", 1, None, 1.0))
    # specials replace overlapping auto segments
    final = []
    for seg in out:
        s, e = seg[0], seg[1]
        for ss, se, *_ in specials:
            if s <= se and e >= ss:
                if s < ss: final.append((s, ss - 1) + seg[2:])
                s = se + 1
        if s <= e: final.append((s, e) + seg[2:])
    final += list(specials)
    return sorted(final, key=lambda x: x[0])

# ---------------------------------------------------------------- the hook cast (f1-160)
HOOK_END = 580   # hook + chunk 1 (B3-B7)     # raiders stay until they vanish at f476; family until the cut to B3 framing
# man digs at the ramp mouth: re-key his capsule (stand still f1-46 facing +X, then down the ramp, into the chamber)
fam0 = bpy.data.objects["Family_0"]; fam0.animation_data_clear()
path(fam0, [(1, -14.4, 0.4, 0.0), (44, -14.4, 0.4, 0.0), (50, -13.3, 0.4, 0.0), (60, -11.0, 0.4, -2.1), (92, -6.0, 0.9, L1[0]), (128, -4.2, 3.4, L1[0]), (150, -4.0, 3.6, L1[0]),
            (262, -4.0, 3.6, L1[0]), (300, -6.95, 1.0, L1[0]), (366, -6.95, 1.0, L1[0]), (420, -4.0, 3.4, L1[0]),
            (1834, -4.0, 3.6, L1[0], True), (1840, -4.0, 3.6, L1[0], False)])
# FIX 1: mother + daughter back into the far corner beside him and stay in frame
for i in (1, 2):
    fm = bpy.data.objects[f"Family_{i}"]; fm.animation_data_clear()
    path(fm, [(1, -13.6 - i * 0.8, 0.9, 0.0), (48 + i * 4, -13.4, 0.4, 0.0), (64 + i * 4, -11.0, 0.4, -2.1), (98, -6.2 + i * 0.5, 0.9, L1[0]),
              (130, -3.6 + i * 0.6, 3.9 - i * 0.6, L1[0]), (150, -3.5 + i * 0.6, 4.0 - i * 0.6, L1[0]),
              (1834, -3.5 + i * 0.6, 4.0 - i * 0.6, L1[0], True), (1840, -3.5 + i * 0.6, 4.0 - i * 0.6, L1[0], False)])
FACE_ENTRANCE = {f: 180.0 for f in range(132, HOOK_END + 1)}           # turn to watch the raiders at the threshold
cast_inst = []
def cast(cap_name, tag, scale=1.0, specials=(), f1=HOOK_END, yaw=None):
    cap = bpy.data.objects[cap_name]; ctl, rig = instance(tag, cap_name, scale)
    spd = follow(ctl, cap, tag, 1, f1, yaw)
    nla(rig, auto_plan(tag, spd, 1, specials))
    cap.hide_render = True; cap.display_type = "WIRE"
    kids = list(cap.children)
    if kids:                                    # torches etc. -> onto the character's right hand, keeping real-world size
        hand = next((b.name for b in rig.data.bones if b.name.split(":")[-1].rsplit("_", 1)[0] == "RightHand"), None)
        for ch in kids:
            if hand:
                up = 0.22 if ch.type == "MESH" else 0.42          # torch head / flame light just above the fist
                attach(ch, rig, hand, 1, lambda hw, up=up: Matrix.Translation(hw.to_translation() + Vector((0, 0, up))))
    cast_inst.append((cap_name, ctl, rig)); return ctl, rig

# man: two pickaxe strikes landing on "dig" (f10) and "rock" (f42): clip impact = clip frame 34
cast("Family_0", "man", specials=((1, 21, "man|dig_pickaxe", 25, 45, 1.0), (22, 46, "man|dig_pickaxe", 14, 60, 1.0),
                                  (300, 366, "man|push", 1, None, 1.0)),                 # B4: one person rolls it shut
     yaw={**{f: 0.0 for f in range(1, 47)}, **{f: 180.0 for f in list(range(132, 263)) + list(range(300, 367))}})
_, man_rig = cast_inst[-1][1], cast_inst[-1][2]
# pickaxe in the father's right hand (handle across the fist = hand bone X axis)
with bpy.data.libraries.load(r"D:\3d shorts\assets\derinkuyu\props\prop_pickaxe.blend", link=False) as (s_, d_):
    d_.objects = [n for n in s_.objects if n.startswith("PROP_pickaxe")][:1]
pick = d_.objects[0]; pick.name = "PROP_pickaxe"; C_CAST.objects.link(pick)
hand = next(b.name for b in man_rig.data.bones if b.name.split(":")[-1] == "RightHand")
def pick_place(hm):
    hx, hy, hz = (hm.to_3x3().normalized() @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    rot = Matrix((hy.cross(hx).normalized(), hy.normalized(), hx.normalized())).transposed()   # local Z (handle) -> hand X
    return Matrix.Translation(hm.to_translation() + hy * 0.06) @ rot.to_4x4()
attach(pick, man_rig, hand, 1, pick_place)
cast("Family_1", "woman", yaw=FACE_ENTRANCE)
cast("Family_2", "woman", scale=0.72, yaw=FACE_ENTRANCE)         # the daughter
# raiders face the family (-Y) on the ridge while they hurl the volley: strike lands as each arrow leaves (f60 + 3i)
for i in range(6):
    rel = 60 + i * 3
    sp = ((rel - 12, rel + 10, "raider|strike", 1, None, 1.0),) if i < 5 else ()
    yw = {f: -90.0 for f in range(56, 85 + i * 6)}
    if i == 0:                                   # B5: hammers on the closed door from outside - it does not move
        sp += ((376, 424, "raider|strike", 1, None, 1.0),); yw.update({f: 0.0 for f in range(356, 441)})
    cast(f"Raider_{i}", "raider", specials=sp, yaw=yw)
bpy.data.objects["Villager_pusher"].hide_render = True       # the father does the push now
print("CAST hook+chunk1:", len(cast_inst), "characters placed")
