"""DNA v5 camera (2026-12-19, user: yes to redoing "taller than you"). The v4 S03 move was keyed EXPO ease-out, so ~90 % of
it happened in f64-70 and the shot sat still after that. v5: a real orbit around Eric, 50 deg and 3.3 -> 2.1 m in 0.9 s,
LINEAR out of f64 (moving from the first frame), BEZIER into the unchanged f91 key (the hand-off to S04 stays).
Re-render 64-90 (render_v5_frames.json). Saves dna.blend.   blender -b dna.blend -P scripts/o3_arc.py [-- dry]"""
import bpy, sys, json
from mathutils import Vector as V, Matrix
DRY = "dry" in sys.argv
def fcs(idb):
    a = idb.animation_data.action if idb.animation_data else None
    if not a: return []
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
rg = bpy.data.objects["CAM_RIG_MASTER"]; cd = bpy.data.objects["CAM_MAIN"].data
F = {(fc.data_path, fc.array_index): fc for fc in fcs(rg) + fcs(cd)}
def kval(path, n, f): return next(k.co.y for k in F[(path, n)].keyframe_points if round(k.co.x) == f)
def loc(f): return V([kval("location", i, f) for i in range(3)])
def quat(f): return [kval("rotation_quaternion", i, f) for i in range(4)]
def look_q(pos, tgt): return (V(tgt) - V(pos)).to_track_quat("-Z", "Y")              # a1_opening.look
def basis_q(pos, tgt, up=(0, 0, 1)):                                                  # anim.cam_key/basis
    f = (V(tgt) - V(pos)).normalized(); r = f.cross(V(up)).normalized(); u = r.cross(f)
    return Matrix((r, u, -f)).transposed().to_quaternion()
def setkey(f, pos, q, lens=None, interp=None, easing=None):
    prev = None
    for path, vals in (("location", list(pos)), ("rotation_quaternion", list(q))):
        for i, v in enumerate(vals):
            fc = F[(path, i)]
            k = next((k for k in fc.keyframe_points if round(k.co.x) == f), None)
            if k is None: k = fc.keyframe_points.insert(f, v)
            else: k.co.y = v
            if interp: k.interpolation = interp
            if easing: k.easing = easing
    if lens is not None:
        fc = F[("lens", 0)]; k = next((k for k in fc.keyframe_points if round(k.co.x) == f), None) or fc.keyframe_points.insert(f, lens)
        k.co.y = lens
        if interp: k.interpolation = interp
def sign_fix(q, ref):
    return q if sum(a * b for a, b in zip(q, ref)) >= 0 else -q

import math
C = V((-0.10, 0, 0)); TG = V((-0.10, 0, 1.55))
def orb(a, r, z): return V((C.x + r * math.cos(math.radians(a)), C.y + r * math.sin(math.radians(a)), z))
p91 = loc(91); r91 = (p91.xy - C.xy).length; a91 = math.degrees(math.atan2(p91.y - C.y, p91.x - C.x))
print("f91 orbit angle", round(a91, 1), "r", round(r91, 2), "| old f64", [round(x, 2) for x in loc(64)])
p64 = orb(a91 + 49, 3.3, 0.18); p77 = orb(a91 + 24, 2.6, 0.28)
q64 = sign_fix(look_q(p64, TG), quat(91)); q77 = sign_fix(look_q(p77, V((-0.10, 0, 1.58))), q64)
print("new f64", [round(x, 2) for x in p64], "f77", [round(x, 2) for x in p77])
if DRY: sys.exit()
setkey(64, p64, q64, 24, "LINEAR")
setkey(77, p77, q77, 24, "BEZIER")
for fc in F.values(): fc.update()
json.dump(list(range(64, 91)), open(r"D:\3d shorts\dna\render_v5_frames.json", "w"))
bpy.ops.wm.save_mainfile(); print("saved")
