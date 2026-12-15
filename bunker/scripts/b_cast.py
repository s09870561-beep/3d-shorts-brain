import faulthandler, sys; faulthandler.enable(file=sys.stderr, all_threads=False)
"""CAST v1: real rigged characters + their retargeted actions from assets/bunker/bunker_assets.blend.
Gives helpers for the chunk scripts:
    CAST[role] = dict(root=..., arm=..., hips=bone name, base_rot=Euler)
    hips_at(role, action, clip_frame, rot_z) -> hips world position with the root at the origin
    seq(role, [dict(act, start, a0, a1, scale=1, blend_in=0, blend_out=0, repeat=1, hold=False)])
    key_root(role, frame, loc, rot_z, interp)
exec'd from b_blockout.py."""
import bpy, math
from mathutils import Vector, Euler

AS = r"D:\3d shorts\assets\bunker\bunker_assets.blend"
ROLES = {"DAD": "DAD", "MOM": "MOM", "KID": "KID", "NEIGHBOUR": "NEIGHBOUR", "DOG": "Collection"}

with bpy.data.libraries.load(AS, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c in ROLES.values()]
    dst.actions = [a for a in src.actions if a.split("_")[0] in ("DAD", "MOM", "KID", "NEIGHBOUR") or a == "Take 001"]
C_CAST = bpy.data.collections.new("CAST"); sc.collection.children.link(C_CAST)
for c in dst.collections:
    if c: C_CAST.children.link(c)

# hide the capsule stand-ins of the blockout
for n in ("Dad", "Mom", "Kid", "Neighbour", "Dog"):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = o.hide_viewport = True

def top(o):
    while o.parent: o = o.parent
    return o

CAST = {}
for role, cname in ROLES.items():
    coll = next(c for c in dst.collections if c and (c.name == cname or c.name.startswith(cname + ".")))
    arm = next(o for o in coll.all_objects if o.type == "ARMATURE")
    root = top(arm)
    hips = next(b.name for b in arm.data.bones if b.name.endswith(("_hip", "CC_Base_Hip", "Hips_00")))
    if root.animation_data: root.animation_data_clear()
    if arm.animation_data: arm.animation_data_clear()
    root.location = (0, 0, 0)
    CAST[role] = dict(root=root, arm=arm, hips=hips, base_rot=root.rotation_euler.copy(), coll=coll)
    for o in list(coll.all_objects):        # copy: toggling visibility rebuilds all_objects mid-iteration (crash)
        if o.type == "MESH":
            o.hide_render = o.hide_viewport = False
print("CAST:", {r: (c["root"].name, c["arm"].name, c["hips"]) for r, c in CAST.items()})

def _assign(arm, act):
    arm.animation_data_create(); arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass

def hips_at(role, act_name, clip_frame, rot_z=0.0):
    """Hips world position for this clip frame with the root at the origin (rotated by rot_z degrees).
    Call before any root/NLA animation exists on this character."""
    c = CAST[role]; root, arm = c["root"], c["arm"]
    root.location = (0, 0, 0); root.rotation_euler = c["base_rot"].copy(); root.rotation_euler.z = math.radians(rot_z)
    _assign(arm, bpy.data.actions[act_name])
    sc.frame_set(int(clip_frame))
    p = arm.matrix_world @ arm.pose.bones[c["hips"]].head
    arm.animation_data.action = None
    return Vector(p)

def clip_track(role, act_name, f0, f1, step=1):
    """[(clip_frame, hips world)] with the root at the origin."""
    return [(f, hips_at(role, act_name, f)) for f in range(int(f0), int(f1) + 1, step)]

ROOT_KEYS = {r: [] for r in CAST}
def key_root(role, frame, loc, rot_z=0.0, interp="BEZIER"):
    c = CAST[role]; root = c["root"]
    root.location = loc; root.rotation_euler = c["base_rot"].copy(); root.rotation_euler.z = math.radians(rot_z)
    root.keyframe_insert("location", frame=frame); root.keyframe_insert("rotation_euler", frame=frame)
    ROOT_KEYS[role].append((frame, interp))

def finish_root_interp(role):
    root = CAST[role]["root"]
    modes = dict(ROOT_KEYS[role])
    for fc in fcurves(root):
        for k in fc.keyframe_points:
            m = modes.get(int(round(k.co.x)), "BEZIER")
            k.interpolation = "QUAD" if m == "FALL" else m
            if m == "FALL": k.easing = "EASE_IN"
            if k.interpolation == "BEZIER": k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

def seq(role, items):
    """One NLA track per clip, stacked in time order: each later clip sits on top, holds forward,
    fades in over blend_in and fully replaces everything below it."""
    arm = CAST[role]["arm"]; arm.animation_data_create(); arm.animation_data.action = None
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    tracks = []
    for i, it in enumerate(items):
        act = bpy.data.actions[it["act"]]
        tr = arm.animation_data.nla_tracks.new(); tr.name = f"{role}_{i:02d}"; tracks.append(tr)
        st = tr.strips.new(f"{it['act']}_{i}", int(it["start"]), act)
        try:
            if act.slots: st.action_slot = act.slots[0]
        except Exception: pass
        st.action_frame_start = it.get("a0", act.frame_range[0]); st.action_frame_end = it.get("a1", act.frame_range[1])
        st.scale = it.get("scale", 1.0); st.repeat = it.get("repeat", 1.0)
        st.blend_in = it.get("blend_in", 0); st.blend_out = it.get("blend_out", 0)
        st.use_auto_blend = False
        st.use_reverse = it.get("reverse", False)
        st.extrapolation = "HOLD" if i == 0 else "HOLD_FORWARD"
    return tracks
